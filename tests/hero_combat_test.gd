extends Node
## Headless test for OW2 hero combat, driven by real key events in the real world scene.
## Run: Godot --headless res://tests/hero_combat_test.tscn

var _ok := true
var _numbers := 0


func _ready() -> void:
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	world.child_entered_tree.connect(func(node: Node) -> void:
		if node is Label3D:
			_numbers += 1)
	var hero: Player = world.get_node("Player")
	var data := GameManager.player_data
	await _wait(0.5)

	# Only development builds may zoom out over the whole map.
	var rig: Node3D = world.get_node("CameraRig")
	_check(rig.zoom_max == rig.dev_zoom_max, "a development build should zoom out far")
	var players: Node3D = load("res://scripts/world/camera_rig.gd").new()
	rig.zoom_max = players.zoom_max
	players.free()
	for i in 20:
		rig.zoom_out()
	_check(rig._zoom_target == 20.0, "players should not zoom out past 20")
	rig._zoom_target = rig.zoom_min

	# A swing in the empty plaza hits nothing.
	await _tap(KEY_J)
	_check(hero._swing_left > 0.0, "J should start a swing")
	await _wait(1.0)
	_check(_numbers == 0, "a swing with no monster near should hit nothing")

	# Left click swings too, but not when the click is on a button.
	_click(Vector2(960, 540), true)
	await _wait(0.05)
	_check(hero._swing_left > 0.0, "left click should start a swing")
	_click(Vector2(960, 540), false)
	await _wait(1.0)
	var button: Button = world.get_node("NavBar")._buttons["compass"]
	_click(button.get_global_rect().get_center(), true)
	await _wait(0.05)
	_check(hero._swing_left <= 0.0, "clicking a button should not swing")
	_click(button.get_global_rect().get_center(), false)
	await _wait(0.1)

	# Next to the Alpha Wolf with every other monster removed, facing away: holding J turns
	# the hero and keeps swinging.
	for creature: Monster in get_tree().get_nodes_in_group("monster"):
		creature.free()
	var monster := Monster.create(load("res://data/enemies/alpha_wolf.tres"), true)
	monster.position = Vector3(276, 0, 0)
	world.add_child(monster)
	hero.global_position = monster.global_position + Vector3(-1.8, 0.8, 0)
	hero.rotation.y = -PI / 2.0
	monster.set_physics_process(false)
	_key(KEY_J, true)
	await _wait(1.8)
	_key(KEY_J, false)
	_check(_numbers >= 2, "holding J should land repeated hits, got %d" % _numbers)
	_check(hero.global_basis.z.dot(Vector3.RIGHT) > 0.5, "the hero should turn to the monster")
	await _wait(1.0)
	var after_release := _numbers
	await _wait(1.0)
	_check(_numbers == after_release, "releasing J should stop the swings")

	# Dodge: moves, invulnerable only during the roll, then a cooldown.
	hero.global_position = Vector3(80, 0.8, 0)
	hero.rotation.y = PI / 2.0
	await _wait(0.1)
	var from := hero.global_position
	await _tap(KEY_SPACE)
	_check(hero.invulnerable, "the hero should be invulnerable while rolling")
	await _wait(0.5)
	var rolled := hero.global_position.distance_to(from)
	_check(rolled > 3.0 and rolled < 5.5, "a roll should cover about 4 m, got %.1f" % rolled)
	_check(not hero.invulnerable, "invulnerability should end with the roll")
	from = hero.global_position
	await _tap(KEY_SPACE)
	await _wait(0.2)
	_check(hero.global_position.distance_to(from) < 0.2, "no second roll during the cooldown")

	# Potion key: picks the weakest potion that heals fully.
	data.add_item(load("res://data/items/small_potion.tres"))
	data.add_item(load("res://data/items/elixir.tres"))
	data.hp = 80
	await _tap(KEY_1)
	_check(data.hp == 100 and not data.has_item("small_potion") and data.has_item("elixir"), "1 should drink the small potion")
	await _tap(KEY_1)
	_check(data.has_item("elixir"), "no potion should be used at full HP")

	# Nothing happens while a shop / quest window is open.
	Player.input_locked = true
	data.hp = 50
	await _wait(1.0)
	await _tap(KEY_J)
	await _tap(KEY_SPACE)
	await _tap(KEY_1)
	_check(hero._swing_left <= 0.0 and not hero.invulnerable and data.hp == 50, "combat keys should be off while a window is open")
	Player.input_locked = false

	if _ok:
		print("[TEST] PASS — attack, dodge and potion key work")
	get_tree().quit(0 if _ok else 1)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout


func _key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)


func _click(at: Vector2, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = get_viewport().get_screen_transform() * at
	event.global_position = event.position
	event.pressed = pressed
	Input.parse_input_event(event)


func _tap(code: Key) -> void:
	_key(code, true)
	await _wait(0.05)
	_key(code, false)
	await _wait(0.05)
