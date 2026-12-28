extends Node
## Second player for net_test: joins, walks, swings, tries to cheat, leaves.

func _ready() -> void:
	SaveManager.path = "user://test_bot_save.json"
	GameManager.player_data.character_id = "mage"
	add_child(load("res://scenes/main.tscn").instantiate())
	Net.failed.connect(func(reason: String) -> void:
		printerr("[BOT] " + reason)
		get_tree().quit(1))
	Net.join_server("127.0.0.1:24599", "  Bot\n of a very long name  ")
	await Net.joined
	var hero: Player = get_tree().get_first_node_in_group("player")
	await _wait(1.5)
	_key(KEY_D, true)
	await _wait(1.0)
	_key(KEY_D, false)
	await _wait(1.5)
	_key(KEY_J, true)
	await _wait(0.05)
	_key(KEY_J, false)
	await _wait(1.5)
	hero.global_position = Vector3(270, 0.8, 60)  # a teleport cheat
	await _wait(1.0)
	get_tree().quit()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)
