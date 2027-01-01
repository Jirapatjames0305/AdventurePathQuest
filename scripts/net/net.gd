extends Node
## Net — autoload singleton. The online layer: players see each other and fight
## the same monsters, which only the server simulates.
## One dedicated server, many clients, all running this same project.
##   Server: Godot --headless --path . -- --server [--port=24565] [--bind=*] [--data=folder]
## The server keeps accounts and heroes in a database and is the only one that
## changes them; clients send requests. Traffic is encrypted (DTLS).
## Clients report where their hero is; the server checks each report and sends
## everyone a snapshot SEND_RATE times a second. Never trust client data here.

## The account is open. `hero` is what it plays (PlayerData), {} if nothing yet:
## then create_hero() goes on, else play().
signal logged_in(hero: Dictionary)
signal joined
signal failed(reason: String)
signal chatted(channel: String, player_name: String, text: String)
signal party_changed
signal party_invited(player_name: String)
signal stalls_changed
signal monster_event(id: int, event: String, value: Variant)

const PROTOCOL := 21
const DEFAULT_PORT := 24565
const MAX_PLAYERS := 4095  # the most ENet can take: no limit of our own yet
const SEND_RATE := 15.0
const NAME_LENGTH := 16
## Fastest legal movement (the dodge roll) plus some slack for lag.
const MAX_SPEED := 14.0
## Metres a hero can save up, so that a connection that stalls for two seconds
## may catch up. On average nobody is faster than MAX_SPEED.
const SPEED_CREDIT := 28.0
## Monsters further away than this aren't sent to a player.
const SIGHT := 50.0
const MAX_TARGETS := 12
## Who walks out of a town leaves its room this far outside, so nobody flickers
## between two rooms in the gate.
const GATE_SLACK := 3.0
## An empty map is kept this long. As long as a boss takes to come back, or
## leaving and returning would bring it back at once.
const KEEP_MAP_MS := int(Monster.BOSS_RESPAWN * 1000)
const REACH_SLACK := 2.0
## How far from a chest a player may open it, with slack for lag.
const CHEST_REACH := 5.0
const TOWN_ACTIONS := ["rest", "buy", "sell", "upgrade", "accept", "claim", "hunt", "job"]
const NAME_PATTERN := "^[\\p{L}\\p{M}\\p{N}_]{3,16}$"
const PASSWORD_MIN := 8
const PASSWORD_MAX := 128
## Logins (right or wrong) and new accounts allowed per address per minute.
const MAX_TRIES := 10
const TRY_WINDOW := 60000
## A connection that hasn't logged in by then is dropped.
const LOGIN_SECONDS := 20.0
## So is one that has logged in but still isn't playing by then.
const CHOOSE_SECONDS := 900.0
## A player who vanishes without a goodbye is out after this long. Loading a
## zone also keeps a client silent, so not too short.
const SILENCE_MS := 10000
const CERT_NAME := "the-frontier"
## The server's certificate, shipped with the game so clients know it's really
## the server they send a password to. Copied from the server's data folder.
const PUBLIC_CERT := "res://server.crt"
const CHAT_LENGTH := 120
const PARTY_SIZE := 4
const INVITE_SECONDS := 30.0
## Party members this close to a kill share its reward.
const SHARE_RANGE := 50.0
const LOOPS := ["Idle", "Running_A", "Running_B", "Death_A"]
const ACTIONS := ["1H_Melee_Attack_Slice_Horizontal", "Dodge_Forward",
	"2H_Melee_Attack_Spin", "Block_Attack", "2H_Melee_Attack_Chop",
	"Spellcast_Shoot", "Dodge_Backward", "Spellcast_Long",
	"Throw", "1H_Melee_Attack_Stab", "Dualwield_Melee_Attack_Chop",
	"2H_Melee_Attack_Spinning", "Jump_Full_Short",
	"Bow_Shoot", "Bow_Fan", "Bow_Up"]

## Everyone else in the same room (client) or everyone (server): peer id -> {name, character,
## rank, weapon, look, position, yaw, anim, action_id, action_time}
var players := {}
## Client: living monsters, id -> {enemy, position, yaw, hp, boss}
var monsters := {}
## Client: our party, leader first: {id, name, level, hp, max_hp,
## where}; `where` is empty for members in the same room. Empty if none.
var party: Array = []
## Client, in Ravenfall: place on the plaza -> {name, character, rank, weapon, look, sign, goods}, see Stalls.
var stalls := {}
## Client: what our stall had sold when it closed ({sold, earned}), until it has been shown.
var stall_report := {}
var zone := "ravenfall"
## Client: what the hero hunted while logged out, until it has been shown.
var hunted := {}
var last_error := ""
var is_server := false
var online := false

## Server only
var _heroes := {}  # peer id -> NetHero
var _rooms: Array[Room] = []
var _next_monster := 1
## Place on the plaza -> {account, name, data}, whether its owner is playing or not. While a stall is
## open everyone uses this one `data`, or a sale could be forgotten.
var _stalls := {}
var _world: Node

var _store_db := AccountStore.new()
var _logins := {}  # peer id -> WorkerThreadPool task hashing its password
var _tries := {}  # address -> [count, start of the window]
## Logged in but not playing yet: peer id -> {account, name, data}; `data` is
## null while the account has no hero.
var _waiting := {}

## What to send once connected: [create, name, password]
var _credentials := []
## Client: logged in, playing or not
var _known := false
var _moves := 0  # the server's count of our moves between rooms
var _send_wait := 0.0
var _party_wait := 0.0


func _ready() -> void:
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.connection_failed.connect(func() -> void: _end("Could not reach the server"))
	multiplayer.server_disconnected.connect(func() -> void: _end("Lost the connection to the server"))
	var args := OS.get_cmdline_user_args()
	if "--server" in args:
		_start_server(int(_arg(args, "--port", str(DEFAULT_PORT))), _arg(args, "--bind", "127.0.0.1"), _arg(args, "--data", "user://server"))


func _exit_tree() -> void:
	if not is_server:
		leave()


func _process(delta: float) -> void:
	if not is_server and not online:
		return
	_send_wait -= delta
	if _send_wait > 0.0:
		return
	_send_wait = 1.0 / SEND_RATE
	if is_server:
		_send_snapshot()
		_party_wait -= 1.0 / SEND_RATE
		if _party_wait <= 0.0:
			_party_wait = 0.5
			_close_empty_maps()
			_close_old_stalls()
			for hero: NetHero in _heroes.values():
				_send_party(hero)
	else:
		_send_state()


# --- Client ---

## Opens an account, or creates it. logged_in or failed follows.
func join_server(address: String, player_name: String, password: String, create := false) -> void:
	leave()
	last_error = ""
	var problem := _login_problem(player_name, password)
	if problem != "":
		_end(problem)
		return
	_credentials = [create, player_name, password]
	var parts := address.strip_edges().split(":")
	var port := int(parts[1]) if parts.size() > 1 else DEFAULT_PORT
	var peer := ENetMultiplayerPeer.new()
	if peer.create_client(parts[0], port) != OK:
		_end("That server address doesn't work")
		return
	# Without the certificate the server could be anyone, so then only a server
	# on this computer is allowed.
	var tls := TLSOptions.client_unsafe()
	if ResourceLoader.exists(PUBLIC_CERT):
		tls = TLSOptions.client(load(PUBLIC_CERT))
	elif not parts[0] in ["127.0.0.1", "localhost"]:
		peer.close()
		_end("This copy of the game has no certificate for that server")
		return
	if peer.host.dtls_client_setup(CERT_NAME, tls) != OK:
		peer.close()
		_end("Could not start an encrypted connection")
		return
	multiplayer.multiplayer_peer = peer


func leave() -> void:
	if _known and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		_say_goodbye()
	online = false
	_known = false
	players.clear()
	monsters.clear()
	stalls.clear()
	stall_report = {}
	party = []
	_moves = 0
	_credentials = []
	if multiplayer.multiplayer_peer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = null


## Closing sends a single packet; if it is lost, the hero stands there and gets
## hit. So say it a few times, and close after those had time to arrive.
func _say_goodbye() -> void:
	for i in 3:
		_goodbye.rpc_id(1)
		(multiplayer.multiplayer_peer as ENetMultiplayerPeer).host.flush()
	OS.delay_msec(50)


func _on_connected() -> void:
	_login.rpc_id(1, PROTOCOL, _credentials[0], _credentials[1], _credentials[2])
	_credentials = []


## Makes the account's hero and enters the world with it: joined follows.
func create_hero(weapon: String, look: Dictionary) -> void:
	_create_hero.rpc_id(1, weapon, look)


## Enters the world with the account's hero: joined follows.
func play() -> void:
	_play.rpc_id(1)


@rpc("authority", "reliable")
func _account(hero: Dictionary) -> void:
	_known = true
	logged_in.emit(hero)


func _end(reason: String) -> void:
	var was_online := online
	leave()
	last_error = reason
	failed.emit(reason)
	if was_online:
		get_tree().change_scene_to_file("res://scenes/ui/character_select.tscn")


func _send_state() -> void:
	var hero: Player = get_tree().get_first_node_in_group("player")
	if hero:
		_report.rpc_id(1, _moves, hero.global_position, hero.rotation.y, hero.model.current, hero.model.action_id, hero.model.action_time)


@rpc("authority", "reliable")
func _welcome(data: Dictionary, hunt: Dictionary) -> void:
	hunted = hunt
	SaveManager.active = false
	GameManager.player_data = PlayerData.new()
	GameManager.player_data.from_dict(data)
	online = true
	joined.emit()


## The server put our hero in a zone: at login, through a warp, or on waking up
## in town.
@rpc("authority", "reliable")
func _entered(new_zone: String, at: Vector3, moves: int) -> void:
	zone = new_zone
	players.clear()
	monsters.clear()
	stalls.clear()
	var first := _moves == 0
	_moves = moves
	if not first:  # the start screen opens the world after a login
		GameManager.goto_zone(zone, at)


## Our hero walked on into another room of the same zone: through a town's gate,
## or into or out of the party's map. The place stays, the people and monsters change.
@rpc("authority", "reliable")
func _switched() -> void:
	players.clear()
	monsters.clear()
	stalls.clear()


@rpc("authority", "reliable")
func _refuse(reason: String) -> void:
	_end(reason)


@rpc("authority", "reliable")
func _player_joined(id: int, info: Dictionary) -> void:
	players[id] = info


@rpc("authority", "reliable")
func _player_left(id: int) -> void:
	players.erase(id)


@rpc("authority", "unreliable_ordered")
func _snapshot(states: Array) -> void:
	for state in states:
		if players.has(state[0]):
			_store(players[state[0]], state.slice(1))


## The local hero's swing or skill landed on these monsters; the server decides.
func swing(struck: Array[Monster], skill: String) -> void:
	if not struck.is_empty():
		_swing.rpc_id(1, struck.map(func(monster: Monster) -> int: return monster.net_id), skill)


@rpc("authority", "reliable")
func _monster_added(id: int, info: Dictionary) -> void:
	monsters[id] = info


@rpc("authority", "reliable")
func _monster_did(id: int, event: String, value: Variant) -> void:
	if not monsters.has(id):
		return
	match event:
		"hurt": monsters[id].hp = value[0]
		"heal": monsters[id].hp = value
		"die": monsters.erase(id)
	monster_event.emit(id, event, value)


@rpc("authority", "unreliable_ordered")
func _monster_snapshot(states: Array) -> void:
	for state in states:
		if monsters.has(state[0]):
			monsters[state[0]].position = state[1]
			monsters[state[0]].yaw = state[2]


## Puts goods out: [item id, how many, price of one] each. player_changed follows.
func open_stall(sign: String, offers: Array) -> void:
	_open_stall.rpc_id(1, sign, offers)


func close_stall() -> void:
	_close_stall.rpc_id(1)


## `price` is what was shown for one; if it is another one by now, nothing is bought.
func buy_from_stall(place: int, id: String, qty: int, price: int) -> void:
	_buy_from_stall.rpc_id(1, place, id, qty, price)


## A stall opened, sold something or closed ({}).
@rpc("authority", "reliable")
func _stall(place: int, info: Dictionary) -> void:
	if info:
		stalls[place] = info
	else:
		stalls.erase(place)
	stalls_changed.emit()


@rpc("authority", "reliable")
func _stall_closed(report: Dictionary) -> void:
	stall_report = report


## Asks the server to do something with our hero: see GameManager.perform().
func request(action: String, id: String) -> void:
	_act.rpc_id(1, action, id)


func say(text: String, to_party: bool) -> void:
	_say.rpc_id(1, text, to_party)


## "invite" or "remove" a player; "accept", "decline" or "leave".
func party_do(action: String, id := 0) -> void:
	_party_do.rpc_id(1, action, id)


@rpc("authority", "reliable")
func _chat(channel: String, player_name: String, text: String) -> void:
	chatted.emit(channel, player_name, text)


@rpc("authority", "reliable")
func _party(members: Array) -> void:
	party = members
	party_changed.emit()


@rpc("authority", "reliable")
func _invited(player_name: String) -> void:
	party_invited.emit(player_name)


@rpc("authority", "reliable")
func _changed(data: Dictionary, result: Dictionary) -> void:
	GameManager.player_data.from_dict(data)
	GameManager.player_changed.emit(result)


@rpc("authority", "reliable")
func _hurt(damage: int, hp: int, faints: bool) -> void:
	GameManager.player_data.hp = hp
	var hero: Player = get_tree().get_first_node_in_group("player")
	if hero:
		hero.show_hurt(damage, faints)


@rpc("authority", "reliable")
func _reward(enemy: String, reward: Dictionary, data: Dictionary) -> void:
	GameManager.player_data.from_dict(data)
	if reward.counts:
		GameManager.enemy_defeated.emit(load(enemy))
	var hero: Player = get_tree().get_first_node_in_group("player")
	if hero:
		hero.show_reward(reward)


# --- Server ---

func _start_server(port: int, bind: String, folder: String) -> void:
	if not _store_db.open(folder.path_join("server.db")):
		printerr("[Net] Could not open the database in %s" % folder)
		get_tree().quit(1)
		return
	# Players may only talk to the server, never straight to each other.
	(multiplayer as SceneMultiplayer).server_relay = false
	var peer := ENetMultiplayerPeer.new()
	peer.set_bind_ip(bind)
	if peer.create_server(port, MAX_PLAYERS) != OK:
		printerr("[Net] Could not open port %d" % port)
		get_tree().quit(1)
		return
	if peer.host.dtls_server_setup(_server_tls(folder)) != OK:
		printerr("[Net] Could not set up encryption")
		get_tree().quit(1)
		return
	_bring_back_stalls()
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.multiplayer_peer = peer
	is_server = true
	Engine.max_fps = 30
	# The server has no screen; drop the start screen the project opens with.
	get_tree().unload_current_scene.call_deferred()
	_world = Node.new()
	_world.name = "Rooms"
	get_tree().root.add_child.call_deferred(_world)
	Room.plan_all.call_deferred(_world)
	for in_zone in Zones.ALL:
		if Zones.ALL[in_zone].has("town"):
			_open_room(in_zone, Room.TOWN)
	print("[Net] Server listening on %s:%d" % [bind, port])


## The server's own key and certificate, made on its first start.
func _server_tls(folder: String) -> TLSOptions:
	var key_path := folder.path_join("server.key")
	var cert_path := folder.path_join("server.crt")
	var key := CryptoKey.new()
	var cert := X509Certificate.new()
	if FileAccess.file_exists(key_path) and FileAccess.file_exists(cert_path):
		key.load(key_path)
		cert.load(cert_path)
	else:
		var crypto := Crypto.new()
		key = crypto.generate_rsa(3072)
		cert = crypto.generate_self_signed_certificate(key, "CN=" + CERT_NAME)
		key.save(key_path)
		FileAccess.set_unix_permissions(key_path, FileAccess.UNIX_READ_OWNER | FileAccess.UNIX_WRITE_OWNER)
		cert.save(cert_path)
	return TLSOptions.server(key, cert)


func _on_peer_connected(id: int) -> void:
	(multiplayer.multiplayer_peer as ENetMultiplayerPeer).get_peer(id).set_timeout(0, SILENCE_MS / 2, SILENCE_MS)
	await get_tree().create_timer(LOGIN_SECONDS).timeout
	if _waiting.has(id):
		await get_tree().create_timer(CHOOSE_SECONDS).timeout
	if not players.has(id) and id in multiplayer.get_peers():
		multiplayer.multiplayer_peer.disconnect_peer(id)


@rpc("any_peer", "reliable")
func _login(protocol: int, create: bool, player_name: String, password: String) -> void:
	var id := multiplayer.get_remote_sender_id()
	if not is_server or players.has(id) or _waiting.has(id) or _logins.has(id):
		return
	if protocol != PROTOCOL:
		_refuse.rpc_id(id, "This game version doesn't match the server")
		return
	var problem := _login_problem(player_name, password)
	if problem == "" and not _may_try((multiplayer.multiplayer_peer as ENetMultiplayerPeer).get_peer(id).get_remote_address()):
		problem = "Too many tries. Wait a minute."
	var account := _store_db.find(player_name)
	if problem == "" and create and not account.is_empty():
		problem = "That name is taken"
	if problem != "":
		_refuse.rpc_id(id, problem)
		return
	# An unknown name takes as long as a wrong password, so timing gives nothing away.
	var salt: PackedByteArray = Crypto.new().generate_random_bytes(16) if account.is_empty() else account.salt
	var iterations: int = AccountStore.ITERATIONS if account.is_empty() else account.iterations
	_logins[id] = WorkerThreadPool.add_task(func() -> void:
		var password_hash := AccountStore.hash_password(password, salt, iterations)
		_finish_login.call_deferred(id, create, player_name, account, salt, password_hash))


func _finish_login(id: int, create: bool, player_name: String, account: Dictionary, salt: PackedByteArray, password_hash: PackedByteArray) -> void:
	WorkerThreadPool.wait_for_task_completion(_logins[id])
	_logins.erase(id)
	if not id in multiplayer.get_peers():
		return
	var data: PlayerData = null
	var account_id := 0
	if create:
		account_id = _store_db.create(player_name, salt, password_hash)
		if account_id == 0:
			_refuse.rpc_id(id, "That name is taken")
			return
	else:
		if account.is_empty() or not Crypto.new().constant_time_compare(account.hash, password_hash):
			_refuse.rpc_id(id, "Wrong name or password")
			return
		account_id = account.id
		player_name = account.name
		if _heroes.values().any(func(hero: NetHero) -> bool: return hero.account == account_id) or _waiting.values().any(func(other: Dictionary) -> bool: return other.account == account_id):
			_refuse.rpc_id(id, "This account is already playing. After a lost connection, wait ten seconds.")
			return
		if _store_db.has_hero(account_id):
			var saved := _store_db.load_hero(account_id)
			if saved.is_empty():
				printerr("[Net] Account %d has no readable hero" % account_id)
				_refuse.rpc_id(id, "The server could not load your hero")
				return
			data = PlayerData.new()
			data.from_dict(saved)
			for stall: Dictionary in _stalls.values():
				if stall.account == account_id:
					data = stall.data
	_waiting[id] = {"account": account_id, "name": player_name, "data": data}
	_account.rpc_id(id, data.to_dict() if data else {})


## Only for an account without a hero; `look` is made valid by Look.clean().
@rpc("any_peer", "reliable")
func _create_hero(weapon: String, look: Dictionary) -> void:
	var id := multiplayer.get_remote_sender_id()
	if not _waiting.has(id) or _waiting[id].data or weapon not in ShopManager.BEGINNER_WEAPONS:
		return
	var data := PlayerData.beginner(weapon, Look.clean(look))
	_waiting[id].data = data
	_store_db.save_hero(_waiting[id].account, data.to_dict())
	_enter(id, {})


@rpc("any_peer", "reliable")
func _play() -> void:
	var id := multiplayer.get_remote_sender_id()
	if not _waiting.has(id) or not _waiting[id].data:
		return
	var account: int = _waiting[id].account
	var data: PlayerData = _waiting[id].data
	var hunt := OfflineHunt.pay(data, _store_db.seconds_away(account))
	# Saved at once, so the same hours are never paid twice.
	_store_db.save_hero(account, data.to_dict())
	_enter(id, hunt)


func _enter(id: int, hunt: Dictionary) -> void:
	var account_id: int = _waiting[id].account
	var data: PlayerData = _waiting[id].data
	var info := {
		"name": _waiting[id].name, "character": data.character_id, "rank": data.rank, "weapon": data.weapon_id(), "look": data.look,
		"position": Player.WAKE_SPAWN, "yaw": 0.0, "anim": "Idle", "action_id": 0, "action_time": 0.5,
	}
	var at := Player.WAKE_SPAWN
	var report := {}
	if data.is_selling():
		at = Stalls.seat_of(data.stall.place)
	elif data.stall:  # closed while they were away
		report = data.stall
		data.stall = {}
		_store_db.save_hero(account_id, data.to_dict())
	_welcome.rpc_id(id, data.to_dict(), hunt)
	if report:
		_stall_closed.rpc_id(id, report)
	_waiting.erase(id)
	info["seen"] = 0
	players[id] = info
	var hero := NetHero.new()
	hero.peer = id
	hero.account = account_id
	hero.data = data
	_heroes[id] = hero
	_put(hero, "ravenfall", at)
	print("[Net] %s joined (%d online)" % [info.name, players.size()])


## Whose room a hero at this place belongs in. A town is everyone's; outside,
## every hero has a map of their own, and a party plays in its leader's.
func _owner_of(hero: NetHero, in_zone: String, at: Vector3) -> int:
	var from_town := hero.room and hero.room.owner_account == Room.TOWN
	if Zones.is_town(in_zone, at, GATE_SLACK if from_town else 0.0):
		return Room.TOWN
	return hero.party[0].account if hero.party else hero.account


func _find_room(in_zone: String, owner_account: int) -> Room:
	for room in _rooms:
		if room.zone == in_zone and room.owner_account == owner_account:
			return room
	return _open_room(in_zone, owner_account)


func _open_room(in_zone: String, owner_account: int) -> Room:
	var room := Room.new(in_zone, owner_account)
	_rooms.append(room)
	_world.add_child(room)
	return room


func _close_empty_maps() -> void:
	for room in _rooms.duplicate():
		if room.owner_account != Room.TOWN and room.heroes.is_empty() and Time.get_ticks_msec() - room.empty_since > KEEP_MAP_MS:
			_rooms.erase(room)
			room.queue_free()


## Moves a hero to another place.
func _put(hero: NetHero, in_zone: String, at: Vector3) -> void:
	hero.moves += 1
	var player: Dictionary = players[hero.peer]
	player.position = at
	player.anim = "Idle"
	player.seen = Time.get_ticks_msec()
	_entered.rpc_id(hero.peer, in_zone, at, hero.moves)
	_enter_room(hero, _find_room(in_zone, _owner_of(hero, in_zone, at)))


## Puts a hero in the right room where they stand, if they aren't in it.
func _settle(hero: NetHero) -> void:
	var owner_account := _owner_of(hero, hero.room.zone, players[hero.peer].position)
	if owner_account != hero.room.owner_account:
		_switched.rpc_id(hero.peer)
		_enter_room(hero, _find_room(hero.room.zone, owner_account))


## Tells everyone concerned.
func _enter_room(hero: NetHero, room: Room) -> void:
	_take_out(hero)
	hero.room = room
	var player: Dictionary = players[hero.peer]
	for other in room.heroes:
		_player_joined.rpc_id(hero.peer, other, players[other])
		_player_joined.rpc_id(other, hero.peer, player)
	for id in room.monsters:
		_monster_added.rpc_id(hero.peer, id, _monster_info(room.monsters[id]))
	if _has_plaza(room):
		for place in _stalls:
			_stall.rpc_id(hero.peer, place, _stall_info(place))
	if room.heroes.is_empty():
		room.set_awake(true)
	room.heroes[hero.peer] = hero
	hero.position = player.position
	room.add_child(hero)


func _take_out(hero: NetHero) -> void:
	if not hero.room:
		return
	hero.room.remove_child(hero)
	hero.room.heroes.erase(hero.peer)
	if hero.room.heroes.is_empty():
		hero.room.empty_since = Time.get_ticks_msec()
		hero.room.set_awake(false)
	for other in hero.room.heroes:
		_player_left.rpc_id(other, hero.peer)


func _may_try(address: String) -> bool:
	var now := Time.get_ticks_msec()
	for known in _tries.keys():
		if now - _tries[known][1] > TRY_WINDOW:
			_tries.erase(known)
	var entry: Array = _tries.get_or_add(address, [0, now])
	entry[0] += 1
	return entry[0] <= MAX_TRIES


## A player's request. Only what their hero could do where it stands.
@rpc("any_peer", "reliable")
func _act(action: String, id: String) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero or hero.fainted or hero.data.is_selling() or action in TOWN_ACTIONS and not TownNpcs.serves(action, id, hero):
		return
	if action == "chest":
		var spec := ForestRegion.chest_spec(id)
		if spec.is_empty() or hero.global_position.distance_to(Vector3(spec[1].x, 0, spec[1].y)) > CHEST_REACH:
			return
	var result: Dictionary = GameManager.run_as(hero.data, GameManager.perform.bind(action, id))
	_store_db.save_hero(hero.account, hero.data.to_dict())
	_changed.rpc_id(hero.peer, hero.data.to_dict(), result)
	_show_change(hero)


## Others see a new job, class or weapon: they get the hero anew.
func _show_change(hero: NetHero) -> void:
	var player: Dictionary = players[hero.peer]
	if player.character == hero.data.character_id and player.rank == hero.data.rank and player.weapon == hero.data.weapon_id():
		return
	player.character = hero.data.character_id
	player.rank = hero.data.rank
	player.weapon = hero.data.weapon_id()
	for other in hero.room.heroes:
		if other != hero.peer:
			_player_joined.rpc_id(other, hero.peer, player)


@rpc("any_peer", "unreliable_ordered")
func _report(moves: int, position: Vector3, yaw: float, anim: String, action_id: int, action_time: float) -> void:
	var player: Dictionary = players.get(multiplayer.get_remote_sender_id(), {})
	if not is_server or player.is_empty():
		return
	if not position.is_finite() or not is_finite(yaw) or not is_finite(action_time) or not (anim in LOOPS or anim in ACTIONS):
		return
	var hero: NetHero = _heroes[multiplayer.get_remote_sender_id()]
	if hero.fainted or hero.data.is_selling() or moves != hero.moves:
		return
	# Too far for the time since the last good report: ignore it.
	var now := Time.get_ticks_msec()
	var left: float = hero.credit + MAX_SPEED * (now - player.seen) / 1000.0 - position.distance_to(player.position)
	if left < 0.0:
		return
	hero.credit = minf(left, SPEED_CREDIT)
	player.seen = now
	var rolled: bool = anim == "Dodge_Forward" and action_id != player.action_id
	_store(player, [position, yaw, anim, action_id, clampf(action_time, 0.1, 2.0)])
	hero.follow(position, rolled)
	var warp := Zones.warp_at(hero.room.zone, position)
	if warp:
		_put(hero, warp.to, warp.arrive)
	else:
		_settle(hero)


@rpc("any_peer", "reliable")
func _swing(ids: Array, skill: String) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero or hero.data.is_selling() or ids.size() > MAX_TARGETS or not (hero.may_swing() if skill == "" else hero.may_use(skill)):
		return
	if skill == "":
		skill = Skills.basic(hero.data.character_id)
	var spec := Skills.spec(skill, hero.data.rank)
	var reach := Skills.full_reach(spec)
	var damage := Skills.damage(skill, hero.data)
	var first: Monster = null
	var struck := {}
	for id in ids.slice(0, spec.get("targets", MAX_TARGETS)):
		var monster: Monster = hero.room.monsters.get(id) if id is int else null
		if monster and not struck.has(id) and monster.global_position.distance_to(hero.global_position) < reach + REACH_SLACK:
			# An area skill can't hit monsters on opposite sides of the hero.
			if first and spec.has("area") and monster.global_position.distance_to(first.global_position) > spec.area * 2.0 + REACH_SLACK:
				continue
			first = first if first else monster
			struck[id] = true
			monster.take_hit(damage, hero)
	if struck and spec.has("guard"):
		hero.guard(spec.guard)


# --- Server: stalls on the plaza ---

## Those that were open when the server stopped.
func _bring_back_stalls() -> void:
	for row in _store_db.sellers():
		var data := PlayerData.new()
		data.from_dict(row.data)
		var place: int = data.stall.place
		if place >= Stalls.count() or _stalls.has(place):  # the plaza has changed since
			Stalls.close(data)
			_store_db.change_hero(row.id, data.to_dict())
		else:
			_stalls[place] = {"account": row.id, "name": row.name, "data": data}


func _close_old_stalls() -> void:
	for place in _stalls.keys():
		if _stalls[place].data.stall.until <= Time.get_unix_time_from_system():
			_end_stall(place)


func _has_plaza(room: Room) -> bool:
	return room.zone == "ravenfall" and room.owner_account == Room.TOWN


func _stall_info(place: int) -> Dictionary:
	var data: PlayerData = _stalls[place].data
	return {"name": _stalls[place].name, "character": data.character_id, "rank": data.rank, "weapon": data.weapon_id(), "look": data.look,
		"sign": data.stall.sign, "goods": data.stall.goods}


## Everyone in town sees it, and can search what it offers.
func _tell_stall(place: int) -> void:
	for room in _rooms:
		if _has_plaza(room):
			for id in room.heroes:
				_stall.rpc_id(id, place, _stall_info(place) if _stalls.has(place) else {})


## The playing hero of an account, or null.
func _hero_of(account: int) -> NetHero:
	for hero: NetHero in _heroes.values():
		if hero.account == account:
			return hero
	return null


## Answers a request: words to show, and how they sound.
func _answer(hero: NetHero, text: String, sound := "ui_error") -> void:
	_changed.rpc_id(hero.peer, hero.data.to_dict(), {"found": text, "sound": sound})


@rpc("any_peer", "reliable")
func _open_stall(sign: String, offers: Array) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero or hero.fainted or hero.data.is_selling() or not Stalls.on_plaza(hero.room.zone, hero.global_position):
		return
	if not hero.may_talk():
		_answer(hero, "Wait a moment")
		return
	var place := Stalls.free_place(_stalls, hero.global_position)
	var problem := "Every place on the plaza is taken" if place < 0 else Stalls.open(hero.data, place, _clean_chat(sign.left(Stalls.SIGN_LENGTH)), offers)
	if problem != "":
		_answer(hero, problem)
		return
	var player: Dictionary = players[hero.peer]
	_store_db.save_hero(hero.account, hero.data.to_dict())
	_stalls[place] = {"account": hero.account, "name": player.name, "data": hero.data}
	player.position = Stalls.seat_of(place)
	player.yaw = Stalls.yaw_of(place)
	player.anim = "Idle"
	hero.global_position = player.position
	_answer(hero, "Your stall is open", "coins")
	_tell_stall(place)


@rpc("any_peer", "reliable")
func _close_stall() -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if hero and hero.data.is_selling():
		_end_stall(hero.data.stall.place)


## Its owner gets the rest of the goods and hears what was sold, now or at the next login.
func _end_stall(place: int) -> void:
	var stall: Dictionary = _stalls[place]
	var data: PlayerData = stall.data
	_stalls.erase(place)
	Stalls.close(data)
	var hero := _hero_of(stall.account)
	if hero:
		var report := data.stall
		data.stall = {}
		_store_db.save_hero(stall.account, data.to_dict())
		players[hero.peer].seen = Time.get_ticks_msec()
		_changed.rpc_id(hero.peer, data.to_dict(), {})
		_stall_closed.rpc_id(hero.peer, report)
	else:
		_store_db.change_hero(stall.account, data.to_dict())
	_tell_stall(place)


@rpc("any_peer", "reliable")
func _buy_from_stall(place: int, id: String, qty: int, price: int) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero or hero.fainted or hero.data.is_selling():
		return
	if not _stalls.has(place):
		_answer(hero, "That stall has closed")
		return
	if hero.room.zone != "ravenfall" or hero.global_position.distance_to(Stalls.position_of(place)) > Stalls.REACH + REACH_SLACK:
		return
	var seller: PlayerData = _stalls[place].data
	var problem := Stalls.problem(hero.data, seller, id, qty, price)
	if problem != "":
		_answer(hero, problem)
		return
	var before := [hero.data.to_dict(), seller.to_dict()]
	var plus: int = seller.stall.goods[id].plus
	var buyer_name: String = players[hero.peer].name
	Stalls.sell(hero.data, seller, buyer_name, id, qty)
	var got := Stalls.income(qty * price)
	if not _store_db.trade(_stalls[place].account, seller.to_dict(), hero.account, hero.data.to_dict(), [id, plus, qty, price, qty * price - got]):
		hero.data.from_dict(before[0])
		seller.from_dict(before[1])
		_answer(hero, "The sale failed. Nothing was taken")
		return
	var item := PlayerData.find_item(id)
	_answer(hero, "+%d %s" % [qty, item.display_name], "coins")
	var owner := _hero_of(_stalls[place].account)
	if owner:
		_answer(owner, "%s bought %d × %s   +%d Gold" % [buyer_name, qty, item.display_name, got], "coins")
	if seller.stall.goods.is_empty():
		_end_stall(place)
	else:
		_tell_stall(place)


## Called by monsters as they appear on the server.
func add_monster(monster: Monster) -> void:
	monster.net_id = _next_monster
	_next_monster += 1
	var room: Room = monster.get_viewport()
	room.monsters[monster.net_id] = monster
	for id in room.heroes:
		_monster_added.rpc_id(id, monster.net_id, _monster_info(monster))


## Something visible happened to a monster: tell everyone in the room.
func tell_monster(monster: Monster, event: String, value: Variant) -> void:
	var room: Room = monster.get_viewport()
	for id in room.heroes:
		_monster_did.rpc_id(id, monster.net_id, event, value)
	if event == "die":
		room.monsters.erase(monster.net_id)


func hurt_hero(hero: NetHero, damage: int) -> void:
	if hero.fainted:
		players[hero.peer].anim = "Death_A"
	_hurt.rpc_id(hero.peer, damage, hero.data.hp, hero.fainted)


## A fainted hero got up by the fountain.
func wake_hero(hero: NetHero) -> void:
	if hero.room.zone != "ravenfall":
		_put(hero, "ravenfall", Player.WAKE_SPAWN)
		return
	hero.global_position = Player.WAKE_SPAWN
	var player: Dictionary = players[hero.peer]
	player.position = Player.WAKE_SPAWN
	player.anim = "Idle"
	player.seen = Time.get_ticks_msec()
	_settle(hero)


## Pays for a kill. A party counts as one fighter: its members' damage is added
## up and split equally between those who fought or are near.
func reward_kill(monster: Monster, damage_by: Dictionary) -> void:
	var damage := {}  # party leader or lone hero -> damage
	for hero in damage_by:
		if is_instance_valid(hero):  # they may have left the game
			var side: NetHero = hero.party[0] if hero.party else hero
			damage[side] = damage.get(side, 0) + damage_by[hero]
	for side: NetHero in damage:
		var people: Array = [side]
		if side.party:
			people = side.party.filter(func(member: NetHero) -> bool:
				return damage_by.has(member) or member.room == monster.get_viewport() and member.global_position.distance_to(monster.global_position) < SHARE_RANGE)
		for member: NetHero in people:
			_reward_hero(member, monster.data, float(damage[side]) / monster.data.max_hp, people.size())


func _reward_hero(hero: NetHero, enemy: EnemyData, share: float, people: int) -> void:
	var reward: Dictionary = GameManager.run_as(hero.data, GameManager.apply_victory_rewards.bind(enemy, share, people))
	_store_db.save_hero(hero.account, hero.data.to_dict())
	_reward.rpc_id(hero.peer, enemy.resource_path, reward, hero.data.to_dict())


@rpc("any_peer", "reliable")
func _say(text: String, to_party: bool) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero:
		return
	text = _clean_chat(text.left(CHAT_LENGTH))
	if text == "":
		return
	if not hero.may_talk():
		_tell(hero, "You're sending messages too fast")
	elif not to_party:
		for id in players:
			_chat.rpc_id(id, "all", players[hero.peer].name, text)
	elif hero.party.is_empty():
		_tell(hero, "You're not in a party")
	else:
		for member: NetHero in hero.party:
			_chat.rpc_id(member.peer, "party", players[hero.peer].name, text)


## A notice in one player's chat.
func _tell(hero: NetHero, text: String) -> void:
	_chat.rpc_id(hero.peer, "system", "", text)


@rpc("any_peer", "reliable")
func _party_do(action: String, id: int) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero:
		return
	var other: NetHero = _heroes.get(id)
	match action:
		"invite":
			if other and other != hero:
				_invite(hero, other)
		"accept":
			_accept(hero)
		"decline":
			if hero.invited():
				_tell(hero.inviter, "%s declined" % players[hero.peer].name)
				hero.inviter = null
		"leave":
			_leave_party(hero)
			_settle(hero)
		"remove":
			if other and other != hero and hero.party and hero.party[0] == hero and other in hero.party:
				_leave_party(other)
				_settle(other)


func _invite(hero: NetHero, other: NetHero) -> void:
	var other_name: String = players[other.peer].name
	if not hero.may_talk():
		_tell(hero, "You're sending invitations too fast")
	elif hero.party and hero.party[0] != hero:
		_tell(hero, "Only the party leader can invite")
	elif hero.party.size() >= PARTY_SIZE:
		_tell(hero, "The party is full")
	elif other.party:
		_tell(hero, "%s is already in a party" % other_name)
	elif other.invited():
		_tell(hero, "%s is still answering another invitation" % other_name)
	else:
		other.invite(hero, INVITE_SECONDS)
		_invited.rpc_id(other.peer, players[hero.peer].name)
		_tell(hero, "You invited %s" % other_name)


func _accept(hero: NetHero) -> void:
	if not hero.invited() or hero.party:
		return
	var leader := hero.inviter
	hero.inviter = null
	if leader.party and (leader.party[0] != leader or leader.party.size() >= PARTY_SIZE):
		_tell(hero, "That party can't take you any more")
		return
	if leader.party.is_empty():
		leader.party = [leader]
	leader.party.append(hero)
	hero.party = leader.party  # one array, shared by every member
	for member: NetHero in hero.party:
		_send_party(member)
		_tell(member, "%s joined the party" % players[hero.peer].name)
	_settle(hero)


## The next member leads if the leader goes; a party of one is no party. The
## others stay where they are: the next leader takes over the maps they are in.
func _leave_party(hero: NetHero) -> void:
	var members := hero.party
	if members.is_empty():
		return
	if members[0] == hero:
		for room: Room in _rooms.filter(func(r: Room) -> bool: return r.owner_account == hero.account):
			if members.any(func(member: NetHero) -> bool: return member != hero and member.room == room):
				for other in _rooms:
					if other.zone == room.zone and other.owner_account == members[1].account:
						other.owner_account = hero.account
				room.owner_account = members[1].account
	members.erase(hero)
	hero.party = []
	if hero.peer in multiplayer.get_peers():  # else the connection is lost
		_party.rpc_id(hero.peer, [])
		_tell(hero, "You left the party")
	for member: NetHero in members:
		_tell(member, "%s left the party" % players[hero.peer].name)
	if members.size() == 1:
		var last: NetHero = members[0]
		last.party = []
		_party.rpc_id(last.peer, [])
	else:
		for member: NetHero in members:
			_send_party(member)


func _send_party(hero: NetHero) -> void:
	if hero.party:
		_party.rpc_id(hero.peer, hero.party.map(func(member: NetHero) -> Dictionary:
			return {"id": member.peer, "name": players[member.peer].name, "level": member.data.level, "hp": member.data.hp, "max_hp": member.data.max_hp,
				"where": "" if member.room == hero.room else member.room.title()}))


func _monster_info(monster: Monster) -> Dictionary:
	return {"enemy": monster.data.resource_path, "position": monster.global_position, "yaw": monster.rotation.y, "hp": monster.hp, "boss": monster.boss}


func _send_snapshot() -> void:
	for room in _rooms:
		for id in room.heroes:
			var states := []
			for other in room.heroes:
				if other != id:
					var p: Dictionary = players[other]
					states.append([other, p.position, p.yaw, p.anim, p.action_id, p.action_time])
			if not states.is_empty():
				_snapshot.rpc_id(id, states)
			var near := []
			for monster_id in room.monsters:
				var monster: Monster = room.monsters[monster_id]
				if monster.global_position.distance_to(players[id].position) < SIGHT:
					near.append([monster_id, monster.global_position, monster.rotation.y])
			if not near.is_empty():
				_monster_snapshot.rpc_id(id, near)


@rpc("any_peer", "unreliable")
func _goodbye() -> void:
	_on_peer_disconnected(multiplayer.get_remote_sender_id())


func _on_peer_disconnected(id: int) -> void:
	_waiting.erase(id)
	if not is_server or not players.has(id):
		return
	print("[Net] %s left (%d online)" % [players[id].name, players.size() - 1])
	_leave_party(_heroes[id])
	players.erase(id)
	_store_db.save_hero(_heroes[id].account, _heroes[id].data.to_dict())
	_take_out(_heroes[id])
	_heroes[id].queue_free()
	_heroes.erase(id)


# --- Helpers ---

func _store(player: Dictionary, state: Array) -> void:
	player.position = state[0]
	player.yaw = state[1]
	player.anim = state[2]
	player.action_id = state[3]
	player.action_time = state[4]


## Why this name or password can't be used, or "".
func _login_problem(player_name: String, password: String) -> String:
	if RegEx.create_from_string(NAME_PATTERN).search(player_name) == null:
		return "Names have 3–16 letters, digits or _"
	if password.length() < PASSWORD_MIN or password.length() > PASSWORD_MAX:
		return "Passwords have %d–%d characters" % [PASSWORD_MIN, PASSWORD_MAX]
	return ""


## Drops control characters and marks that reverse the text around them.
func _clean_chat(text: String) -> String:
	return RegEx.create_from_string("[\\p{Cc}\\x{2028}-\\x{202E}\\x{2066}-\\x{2069}]").sub(text, "", true).strip_edges()


func _arg(args: PackedStringArray, key: String, fallback: String) -> String:
	for arg in args:
		if arg.begins_with(key + "="):
			return arg.trim_prefix(key + "=")
	return fallback
