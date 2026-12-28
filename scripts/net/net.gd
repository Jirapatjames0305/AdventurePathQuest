extends Node
## Net — autoload singleton. The online layer (step 1: players see each other).
## One dedicated server, many clients, all running this same project.
##   Server: Godot --headless --path . -- --server [--port=24565] [--bind=*]
## Clients report where their hero is; the server checks each report and sends
## everyone a snapshot SEND_RATE times a second. Never trust client data here.
## Monsters, rewards and saves are still local to each client.

signal joined
signal failed(reason: String)

const PROTOCOL := 1
const DEFAULT_PORT := 24565
const MAX_PLAYERS := 50
const SEND_RATE := 15.0
const NAME_LENGTH := 16
## Fastest legal movement (the dodge roll) plus some slack for lag.
const MAX_SPEED := 14.0
const SPEED_SLACK := 3.0
const LOOPS := ["Idle", "Running_A", "Running_B", "Death_A"]
const ACTIONS := ["1H_Melee_Attack_Slice_Horizontal", "Dodge_Forward"]

## Everyone else (client) or everyone (server): peer id -> {name, character,
## position, yaw, anim, action_id, action_time}
var players := {}
var is_server := false
var online := false

var _my_name := ""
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
	if multiplayer.multiplayer_peer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = null


func _on_connected() -> void:
	_join.rpc_id(1, PROTOCOL, _my_name, GameManager.player_data.character_id)


func _end(reason: String) -> void:
	var was_online := online
	leave()
	failed.emit(reason)
	if was_online:
		get_tree().call_group("toaster", "show_toast", "🔌 " + reason)


func _send_state() -> void:
	var hero: Player = get_tree().get_first_node_in_group("player")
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
	_store(player, [position, yaw, anim, action_id, clampf(action_time, 0.1, 2.0)])


func _send_snapshot() -> void:
	for id in players:
		var states := []
		for other in players:
			if other != id:
				var p: Dictionary = players[other]
				states.append([other, p.position, p.yaw, p.anim, p.action_id, p.action_time])
		if not states.is_empty():
			_snapshot.rpc_id(id, states)


func _on_peer_disconnected(id: int) -> void:
	if not is_server or not players.has(id):
		return
	print("[Net] %s left (%d online)" % [players[id].name, players.size() - 1])
	players.erase(id)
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
