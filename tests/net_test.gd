extends Node
## Test for online play with three real processes: this one is player A; it
## starts a server (net_server.gd) and a second player (net_bot.gd). They see
## each other, fight one treant and split its reward by damage.
## Run: Godot --headless res://tests/net_test.tscn

const RESULT := "user://test_bot_result.json"

var _ok := true
var _processes: Array[int] = []


func _ready() -> void:
	if FileAccess.file_exists(RESULT):
		DirAccess.remove_absolute(RESULT)
	await get_tree().process_frame
	get_tree().current_scene = null  # losing the server changes the scene
	_spawn("res://tests/net_server.tscn")
	await _wait(2.0)
	Net.join_server("127.0.0.1:24599", "Alice")
	await _until(func() -> bool: return Net.online, 5.0)
	_check(Net.online and Net.players.is_empty(), "should join an empty server")
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var data := GameManager.player_data

	# Player A does a third of the treant's 120 HP.
	await _wait(0.5)
	var treant := 0
	for id in Net.monsters:
		if Net.monsters[id].position.x < 50.0:
			treant = id
	_check(treant != 0 and Net.monsters.size() > 40, "the server's monsters should arrive, got %d" % Net.monsters.size())
	for i in 12:
		if not Net.monsters.has(treant) or Net.monsters[treant].hp <= 80:
			break
		await _tap(KEY_J)
		await _wait(0.8)
	_check(Net.monsters[treant].hp == 80, "four swings should leave 80 HP, not %d" % Net.monsters[treant].hp)
	await _until(func() -> bool: return data.hp < 100, 6.0)
	_check(data.hp < 100, "the server's monster should hurt the hero")

	# Player B arrives, walks about and kills it.
	_spawn("res://tests/net_bot.tscn")
	await _until(func() -> bool: return Net.players.size() == 1, 10.0)
	_check(Net.players.size() == 1, "the second player should appear")
	if not _ok:
		_finish()
		return
	var info: Dictionary = Net.players.values()[0]
	_check(info.name == "Bot of a very lo" and info.character == "mage", "name should be cleaned and the hero kept: '%s' %s" % [info.name, info.character])
	await _wait(0.2)
	var view := world.get_node("RemotePlayers")
	_check(view.get_child_count() == 1, "the second player should be drawn")
	var remote: RemotePlayer = view.get_child(0)
	var from := remote.global_position
	await _until(func() -> bool: return info.anim == "Running_A", 5.0)
	await _until(func() -> bool: return info.anim == "Idle", 5.0)
	await _wait(0.4)
	_check(remote.global_position.distance_to(from) > 2.0, "their walk should be visible")
	await _until(func() -> bool: return info.action_id > 0, 5.0)
	await _wait(0.1)
	_check(remote._model.action_id > 0, "their swing should be played")
	await _until(func() -> bool: return not Net.monsters.has(treant), 14.0)
	_check(not Net.monsters.has(treant), "the treant should die for everyone")
	await _wait(0.3)
	# 100 EXP and 18 gold; a Lv.1 hero is 7 levels below, so EXP is 80%.
	_check(data.experience == 27 and data.gold == 16, "A did 1/3: expected 27 EXP and 16 gold, got %d and %d" % [data.experience, data.gold])

	await _until(func() -> bool: return Net.players.is_empty(), 10.0)
	_check(info.position.x < 60.0, "the server should ignore a teleport, x = %.0f" % info.position.x)
	_check(Net.players.is_empty(), "they should disappear on leaving")
	var bot = JSON.parse_string(FileAccess.get_file_as_string(RESULT))
	_check(bot != null and int(bot.exp) == 53 and int(bot.gold) == 22, "B did 2/3: expected 53 EXP and 22 gold, got %s" % bot)
	DirAccess.remove_absolute(RESULT)

	# The server goes down: back to the start screen with the reason.
	OS.kill(_processes[0])
	Net.multiplayer.multiplayer_peer.get_peer(1).set_timeout(0, 500, 1000)
	await _until(func() -> bool: return get_tree().current_scene != null, 8.0)
	_check(not Net.online and get_tree().current_scene != null and "Lost" in get_tree().current_scene._online_status.text, "losing the server should lead to the start screen")
	_finish()


func _spawn(scene: String) -> void:
	_processes.append(OS.create_process(OS.get_executable_path(), PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), scene])))


func _tap(code: Key) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)
		await _wait(0.05)


func _finish() -> void:
	for id in _processes:
		if OS.is_process_running(id):
			OS.kill(id)
	if _ok:
		print("[TEST] PASS — two players see each other through the server")
	get_tree().quit(0 if _ok else 1)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(done: Callable, limit: float) -> void:
	var end := Time.get_ticks_msec() + int(limit * 1000)
	while not done.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
