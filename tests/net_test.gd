extends Node
## Test for online step 1 with three real processes: this one is player A; it
## starts a server and a second player (net_bot.gd) and watches that player.
## Run: Godot --headless res://tests/net_test.tscn

const PORT := "24599"

var _ok := true
var _processes: Array[int] = []


func _ready() -> void:
	_spawn(["--", "--server", "--port=" + PORT])
	await _wait(2.0)
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	Net.join_server("127.0.0.1:" + PORT, "Alice")
	await _until(func() -> bool: return Net.online, 5.0)
	_check(Net.online, "should join the server")
	_check(Net.players.is_empty(), "nobody else should be online yet")

	_spawn(["res://tests/net_bot.tscn"])
	await _until(func() -> bool: return Net.players.size() == 1, 15.0)
	_check(Net.players.size() == 1, "the second player should appear")
	if not _ok:
		_finish()
		return
	var info: Dictionary = Net.players.values()[0]
	_check(info.name == "Bot of a very lo" and info.character == "mage", "name should be cleaned and the hero kept: '%s' %s" % [info.name, info.character])
	await _wait(0.3)
	var view := world.get_node("RemotePlayers")
	_check(view.get_child_count() == 1, "the second player should be drawn")
	var remote: RemotePlayer = view.get_child(0)

	var from := remote.global_position
	await _until(func() -> bool: return info.anim == "Running_A", 5.0)
	_check(info.anim == "Running_A", "their run should be visible")
	await _until(func() -> bool: return info.anim == "Idle", 5.0)
	await _wait(0.5)
	var walked := remote.global_position.distance_to(from)
	_check(walked > 2.0 and remote.global_position.distance_to(info.position) < 0.1, "they should walk, went %.1f m" % walked)

	await _until(func() -> bool: return info.action_id > 0, 5.0)
	_check(info.action_id == 1, "their swing should arrive")
	await _wait(0.1)
	_check(remote._model.action_id == 1, "their swing should be played")
	await _until(func() -> bool: return Net.players.is_empty(), 15.0)
	_check(info.position.x < 60.0, "the server should ignore a teleport, x = %.0f" % info.position.x)
	_check(Net.players.is_empty(), "they should disappear on leaving")
	await _wait(0.2)
	_check(view.get_child_count() == 0, "their hero should be removed")

	# The server goes down: this player carries on alone.
	OS.kill(_processes[0])
	Net.multiplayer.multiplayer_peer.get_peer(1).set_timeout(0, 500, 1000)
	await _until(func() -> bool: return not Net.online, 10.0)
	_check(not Net.online and is_instance_valid(world), "losing the server should not end the game")
	_finish()


func _spawn(args: Array) -> void:
	_processes.append(OS.create_process(OS.get_executable_path(), PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://")] + args)))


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
