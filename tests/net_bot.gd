extends Node
## Second player for net_test: joins, walks, fights, tries to cheat, leaves.

const RESULT := "user://test_bot_result.json"

func _ready() -> void:
	SaveManager.path = "user://test_bot_save.json"
	GameManager.player_data.character_id = "mage"
	Net.failed.connect(func(reason: String) -> void:
		printerr("[BOT] " + reason)
		get_tree().quit(1))
	Net.join_server("127.0.0.1:24599", "  Bot\n of a very long name  ")
	await Net.joined
	add_child(load("res://scenes/main.tscn").instantiate())
	var hero: Player = get_tree().get_first_node_in_group("player")
	var data := GameManager.player_data
	await _wait(1.0)
	_key(KEY_D, true)
	await _wait(0.6)
	_key(KEY_D, false)
	await _wait(1.0)
	_key(KEY_A, true)
	await _wait(0.6)
	_key(KEY_A, false)
	# Finish off the treant player A has already hurt.
	_key(KEY_J, true)
	var end := Time.get_ticks_msec() + 12000
	while data.experience == 0 and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	_key(KEY_J, false)
	var file := FileAccess.open(RESULT, FileAccess.WRITE)
	file.store_string(JSON.stringify({"exp": data.experience, "gold": data.gold}))
	file.close()
	await _wait(0.5)
	hero.global_position = Vector3(270, 0.8, 60)  # a teleport cheat
	await _wait(0.8)
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)
