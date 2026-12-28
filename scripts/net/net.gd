extends Node
## Net — autoload singleton. The online layer: players see each other and fight
## the same monsters, which only the server simulates.
## One dedicated server, many clients, all running this same project.
##   Server: Godot --headless --path . -- --server [--port=24565] [--bind=*]
## Clients report where their hero is; the server checks each report and sends
## everyone a snapshot SEND_RATE times a second. Never trust client data here.
## Hero stats, HP and saves still belong to each client until there are accounts.

signal joined
signal failed(reason: String)
signal monster_event(id: int, event: String, value: Variant)

const PROTOCOL := 2
const DEFAULT_PORT := 24565
const MAX_PLAYERS := 50
const SEND_RATE := 15.0
const NAME_LENGTH := 16
## Fastest legal movement (the dodge roll) plus some slack for lag.
const MAX_SPEED := 14.0
const SPEED_SLACK := 3.0
## Monsters further away than this aren't sent to a player.
const SIGHT := 50.0
const MAX_TARGETS := 12
const REACH_SLACK := 2.0
## Sanity limit on the damage a client may claim, until stats live on the server.
const MAX_DAMAGE := 500
const LOOPS := ["Idle", "Running_A", "Running_B", "Death_A"]
const ACTIONS := ["1H_Melee_Attack_Slice_Horizontal", "Dodge_Forward"]

## Everyone else (client) or everyone (server): peer id -> {name, character,
## position, yaw, anim, action_id, action_time}
var players := {}
## Client: living monsters, id -> {enemy, position, yaw, hp, boss}
var monsters := {}
var last_error := ""
var is_server := false
var online := false

## Server only
var _heroes := {}  # peer id -> NetHero
var _server_monsters := {}  # id -> Monster
var _next_monster := 1
var _world: Node3D

var _my_name := ""
var _sent_stats := []
var _send_wait := 0.0


func _ready() -> void:
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected)
	multiplayer.connection_failed.connect(func() -> void: _end("Could not reach the server"))
	multiplayer.server_disconnected.connect(func() -> void: _end("Lost the connection to the server"))
	var args := OS.get_cmdline_user_args()
	if "--server" in args:
		_start_server(int(_arg(args, "--port", str(DEFAULT_PORT))), _arg(args, "--bind", "127.0.0.1"))


func _process(delta: float) -> void:
	if not is_server and not online:
		return
	_send_wait -= delta
	if _send_wait > 0.0:
		return
	_send_wait = 1.0 / SEND_RATE
	if is_server:
		_send_snapshot()
	else:
		_send_state()


# --- Client ---

func join_server(address: String, player_name: String) -> void:
	leave()
	last_error = ""
	_my_name = player_name
	var parts := address.strip_edges().split(":")
	var port := int(parts[1]) if parts.size() > 1 else DEFAULT_PORT
	var peer := ENetMultiplayerPeer.new()
	if peer.create_client(parts[0], port) != OK:
		failed.emit("That server address doesn't work")
		return
	multiplayer.multiplayer_peer = peer


func leave() -> void:
	online = false
	players.clear()
	monsters.clear()
	_sent_stats = []
	if multiplayer.multiplayer_peer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = null


func _on_connected() -> void:
	_join.rpc_id(1, PROTOCOL, _my_name, GameManager.player_data.character_id)


func _end(reason: String) -> void:
	var was_online := online
	leave()
	last_error = reason
	failed.emit(reason)
	if was_online:
		SaveManager.save_game()
		SaveManager.active = false
		get_tree().change_scene_to_file("res://scenes/ui/character_select.tscn")


func _send_state() -> void:
	var hero: Player = get_tree().get_first_node_in_group("player")
	var data := GameManager.player_data
	var stats := [data.hit_damage(), data.swing_time()]
	if stats != _sent_stats:
		_sent_stats = stats
		_stats.rpc_id(1, stats[0], stats[1])
	if hero:
		_report.rpc_id(1, hero.global_position, hero.rotation.y, hero.model.current, hero.model.action_id, hero.model.action_time)


@rpc("authority", "reliable")
func _welcome() -> void:
	online = true
	joined.emit()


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


## The local hero's weapon landed on these monsters; the server decides.
func swing(struck: Array[Monster]) -> void:
	if not struck.is_empty():
		_swing.rpc_id(1, struck.map(func(monster: Monster) -> int: return monster.net_id))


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


@rpc("authority", "reliable")
func _hurt(damage: int) -> void:
	var hero: Player = get_tree().get_first_node_in_group("player")
	if hero:
		hero.take_hit(damage)


@rpc("authority", "reliable")
func _reward(enemy: String, share: float) -> void:
	var hero: Player = get_tree().get_first_node_in_group("player")
	if hero:
		hero.collect_reward(load(enemy), share)


# --- Server ---

func _start_server(port: int, bind: String) -> void:
	var peer := ENetMultiplayerPeer.new()
	peer.set_bind_ip(bind)
	if peer.create_server(port, MAX_PLAYERS) != OK:
		printerr("[Net] Could not open port %d" % port)
		get_tree().quit(1)
		return
	multiplayer.multiplayer_peer = peer
	is_server = true
	Engine.max_fps = 30
	# The server has no screen; drop the start screen the project opens with.
	get_tree().unload_current_scene.call_deferred()
	# Only the wilderness matters here: monsters never reach the town.
	_world = Node3D.new()
	_world.name = "ServerWorld"
	_world.add_child(ForestRegion.new())
	get_tree().root.add_child.call_deferred(_world)
	print("[Net] Server listening on %s:%d" % [bind, port])


@rpc("any_peer", "reliable")
func _join(protocol: int, player_name: String, character: String) -> void:
	var id := multiplayer.get_remote_sender_id()
	if not is_server or players.has(id):
		return
	if protocol != PROTOCOL:
		_refuse.rpc_id(id, "This game version doesn't match the server")
		return
	var info := {
		"name": _clean_name(player_name),
		"character": character if character in CharacterModel.ids() else "knight",
		"position": Player.WAKE_SPAWN, "yaw": 0.0, "anim": "Idle", "action_id": 0, "action_time": 0.5,
	}
	_welcome.rpc_id(id)
	for other in players:
		_player_joined.rpc_id(id, other, players[other])
		_player_joined.rpc_id(other, id, info)
	info = info.duplicate()
	info["seen"] = Time.get_ticks_msec()
	players[id] = info
	for monster_id in _server_monsters:
		_monster_added.rpc_id(id, monster_id, _monster_info(_server_monsters[monster_id]))
	_heroes[id] = NetHero.new()
	_heroes[id].peer = id
	_heroes[id].position = info.position
	_world.add_child(_heroes[id])
	print("[Net] %s joined (%d online)" % [info.name, players.size()])


@rpc("any_peer", "unreliable_ordered")
func _report(position: Vector3, yaw: float, anim: String, action_id: int, action_time: float) -> void:
	var player: Dictionary = players.get(multiplayer.get_remote_sender_id(), {})
	if not is_server or player.is_empty():
		return
	if not position.is_finite() or not is_finite(yaw) or not is_finite(action_time) or not (anim in LOOPS or anim in ACTIONS):
		return
	# Too far for the time since the last good report: ignore it. Waking up by
	# the fountain is the one legal jump.
	var now := Time.get_ticks_msec()
	var allowed: float = MAX_SPEED * (now - player.seen) / 1000.0 + SPEED_SLACK
	if position.distance_to(player.position) > allowed and position.distance_to(Player.WAKE_SPAWN) > SPEED_SLACK:
		return
	player.seen = now
	var rolled: bool = anim == "Dodge_Forward" and action_id != player.action_id
	_store(player, [position, yaw, anim, action_id, clampf(action_time, 0.1, 2.0)])
	_heroes[multiplayer.get_remote_sender_id()].follow(position, anim == "Death_A", rolled)


@rpc("any_peer", "reliable")
func _stats(damage: int, swing_time: float) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if hero and is_finite(swing_time):
		hero.damage = clampi(damage, 1, MAX_DAMAGE)
		hero.swing_time = clampf(swing_time, 0.35, 1.0)


@rpc("any_peer", "reliable")
func _swing(ids: Array) -> void:
	var hero: NetHero = _heroes.get(multiplayer.get_remote_sender_id())
	if not hero or ids.size() > MAX_TARGETS or not hero.may_swing():
		return
	var struck := {}
	for id in ids:
		var monster: Monster = _server_monsters.get(id) if id is int else null
		if monster and not struck.has(id) and monster.global_position.distance_to(hero.global_position) < Player.SWING_REACH + REACH_SLACK:
			struck[id] = true
			monster.take_hit(hero.damage, hero)


## Called by monsters as they appear on the server.
func add_monster(monster: Monster) -> void:
	monster.net_id = _next_monster
	_next_monster += 1
	_server_monsters[monster.net_id] = monster
	for id in players:
		_monster_added.rpc_id(id, monster.net_id, _monster_info(monster))


## Something visible happened to a monster: tell everyone.
func tell_monster(monster: Monster, event: String, value: Variant) -> void:
	for id in players:
		_monster_did.rpc_id(id, monster.net_id, event, value)
	if event == "die":
		_server_monsters.erase(monster.net_id)


func hurt_hero(peer: int, damage: int) -> void:
	_hurt.rpc_id(peer, damage)


func reward_hero(peer: int, enemy: EnemyData, share: float) -> void:
	_reward.rpc_id(peer, enemy.resource_path, share)


func _monster_info(monster: Monster) -> Dictionary:
	return {"enemy": monster.data.resource_path, "position": monster.global_position, "yaw": monster.rotation.y, "hp": monster.hp, "boss": monster.boss}


func _send_snapshot() -> void:
	for id in players:
		var states := []
		for other in players:
			if other != id:
				var p: Dictionary = players[other]
				states.append([other, p.position, p.yaw, p.anim, p.action_id, p.action_time])
		if not states.is_empty():
			_snapshot.rpc_id(id, states)
		var near := []
		for monster_id in _server_monsters:
			var monster: Monster = _server_monsters[monster_id]
			if monster.global_position.distance_to(players[id].position) < SIGHT:
				near.append([monster_id, monster.global_position, monster.rotation.y])
		if not near.is_empty():
			_monster_snapshot.rpc_id(id, near)


func _on_peer_disconnected(id: int) -> void:
	if not is_server or not players.has(id):
		return
	print("[Net] %s left (%d online)" % [players[id].name, players.size() - 1])
	players.erase(id)
	_heroes[id].queue_free()
	_heroes.erase(id)
	for other in players:
		_player_left.rpc_id(other, id)


# --- Helpers ---

func _store(player: Dictionary, state: Array) -> void:
	player.position = state[0]
	player.yaw = state[1]
	player.anim = state[2]
	player.action_id = state[3]
	player.action_time = state[4]


func _clean_name(text: String) -> String:
	var clean := ""
	for c in text.strip_edges():
		if c.unicode_at(0) >= 32 and c.unicode_at(0) != 127:
			clean += c
	return clean.left(NAME_LENGTH) if clean != "" else "Hero"


func _arg(args: PackedStringArray, key: String, fallback: String) -> String:
	for arg in args:
		if arg.begins_with(key + "="):
			return arg.trim_prefix(key + "=")
	return fallback
