extends Node
## Headless test for OW3 monster AI: notice, chase, strike, dodge, leash, faint, death.
## Run: Godot --headless res://tests/monster_test.tscn

var _ok := true


func _ready() -> void:
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	var data := GameManager.player_data
	# Test one wolf in the open; keep every other monster out of it.
	for other: Monster in get_tree().get_nodes_in_group("monster"):
		other.free()
	var home := Vector3(80, 0, 0)
	var wolf := Monster.create(load("res://data/enemies/forest_wolf.tres"))
	wolf.position = home
	world.add_child(wolf)

	# Far away it stays round home; close by it chases and hurts the hero.
	hero.global_position = home + Vector3(20, 0.8, 0)
	await _wait(3.0)
	_check(wolf.state == Monster.State.WANDER and wolf.global_position.distance_to(home) < 5.0, "the wolf should wander near home")
	hero.global_position = home + Vector3(6, 0.8, 0)
	await _until(func() -> bool: return wolf.state == Monster.State.WINDUP, 4.0)
	_check(wolf.state == Monster.State.WINDUP, "the wolf should chase and wind up")
	_check(data.hp == 100, "no damage before the strike lands")
	await _until(func() -> bool: return data.hp < 100, 1.5)
	_check(data.hp == 97, "a wolf strike should cost 3 HP, HP is %d" % data.hp)

	# A strike during a roll misses.
	hero.invulnerable = true
	hero.take_hit(50)
	_check(data.hp == 97, "strikes should miss during a roll")
	hero.invulnerable = false

	# Led too far away it goes home and heals.
	wolf.take_hit(10, hero.global_position)
	_check(wolf.hp == 30, "a hit should cost the wolf 10 HP")
	wolf.global_position = home + Vector3(19, 0, 0)
	hero.global_position = home + Vector3(35, 0.8, 0)
	await _wait(0.2)
	_check(wolf.state == Monster.State.RETURN, "the wolf should give up past its leash")
	await _until(func() -> bool: return wolf.state == Monster.State.WANDER, 8.0)
	_check(wolf.hp == 40 and wolf.global_position.distance_to(home) < 1.0, "the wolf should be home at full HP")

	# The hero kills it with real swings.
	hero.global_position = home + Vector3(2, 0.8, 0)
	var wolf_id := wolf.get_instance_id()
	_key(KEY_J, true)
	await _until(func() -> bool: return not is_instance_id_valid(wolf_id), 10.0)
	_key(KEY_J, false)
	_check(not is_instance_valid(wolf), "holding attack should kill the wolf")
	_check(hero._nearest_monster() == null, "a dead monster should not be a target")

	# At 0 HP the hero faints and wakes in town with 1 HP.
	hero.take_hit(999)
	_check(hero.fainted, "the hero should faint at 0 HP")
	await _wait(Player.FAINT_TIME + 0.2)
	_check(not hero.fainted and data.hp == 1 and hero.global_position.distance_to(Player.WAKE_SPAWN) < 1.0, "the hero should wake by the fountain with 1 HP")

	if _ok:
		print("[TEST] PASS — monsters wander, chase, strike, give up and die")
	get_tree().quit(0 if _ok else 1)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout


func _until(done: Callable, limit: float) -> void:
	var end := Time.get_ticks_msec() + int(limit * 1000)
	while not done.call() and Time.get_ticks_msec() < end:
		await get_tree().physics_frame


func _key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)
