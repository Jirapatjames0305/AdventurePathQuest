extends Node
## Headless test for the skills Q, E and R, offline, with real key events.
## Run: Godot --headless res://tests/skill_test.tscn

var _ok := true


func _ready() -> void:
	for id in CharacterModel.ids():
		var model := CharacterModel.new()
		model.character_id = id
		add_child(model)
		for skill in Skills.ALL.values():
			_check(model._anim.has_animation(skill.anim) and skill.anim in Net.ACTIONS, "%s can't play %s" % [id, skill.name])
		model.free()

	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	var data := GameManager.player_data
	for creature in get_tree().get_nodes_in_group("monster"):
		creature.free()
	# A big monster in front, one behind, one 8 m away; none moves.
	hero.global_position = Vector3(100, 0.8, 0)
	hero.rotation.y = PI / 2.0
	var front := _monster(world, Vector3(102, 0, 0))
	var back := _monster(world, Vector3(97.5, 0, 0))
	var far := _monster(world, Vector3(100, 0, 8))
	await _wait(0.3)

	# Locked at level 1.
	for key in [KEY_Q, KEY_E, KEY_R]:
		await _tap(key)
	await _wait(1.0)
	_check(front.hp == 600 and back.hp == 600 and Player.skill_wait("sweep") == 0.0, "skills should be locked at level 1")

	# Q hits all round, even while attack is held; then it cools down.
	data.level = 7
	_key(KEY_J, true)
	await _wait(0.2)
	await _tap(KEY_Q)
	_key(KEY_J, false)
	await _wait(0.6)
	_check(back.hp == 585 and front.hp == 585, "Q should cut the swing short and do 15 all round, left %d and %d" % [front.hp, back.hp])
	_check(far.hp == 600, "Q shouldn't reach 8 m")
	_check(Player.skill_wait("sweep") > 3.5 and Player.skill_wait("sweep") < 5.0, "Q should cool down for 5 s")
	await _tap(KEY_Q)
	await _wait(0.7)
	_check(back.hp == 585, "Q shouldn't work during its cooldown")

	# R: heavy, forwards only.
	await _tap(KEY_R)
	await _wait(1.1)
	_check(front.hp == 525 and back.hp == 585, "R should do 60 in front only, left %d and %d" % [front.hp, back.hp])

	# E: dashes to the monster and hits it.
	front.free()
	back.free()
	await _tap(KEY_E)
	await _wait(0.7)
	_check(far.hp == 580, "E should do 20, left %d" % far.hp)
	var gap := far.global_position.distance_to(hero.global_position)
	_check(gap > 0.8 and gap < 3.0, "E should end beside the monster, %.1f m away" % gap)

	# A dodge cancels the blow; typing or a shop window blocks skills.
	Player.skill_ready.clear()
	await _tap(KEY_R)
	await _tap(KEY_SPACE)
	await _wait(1.0)
	_check(far.hp == 580, "a dodge should cancel the finisher")
	Player.skill_ready.clear()
	Player.input_locked = true
	await _tap(KEY_Q)
	await _wait(0.6)
	_check(Player.skill_wait("sweep") == 0.0, "no skills while a window is open")
	Player.input_locked = false

	# Zone changes make a new hero; cooldowns stay.
	Player.skill_ready["finisher"] = Time.get_ticks_msec() + 20000
	world.free()
	world = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	_check(Player.skill_wait("finisher") > 19.0, "a cooldown should survive a zone change")

	if _ok:
		print("[TEST] PASS — skills Q, E and R work")
	get_tree().quit(0 if _ok else 1)


func _monster(world: Node3D, at: Vector3) -> Monster:
	var monster := Monster.create(load("res://data/enemies/alpha_wolf.tres"), true)
	monster.position = at
	world.add_child(monster)
	monster.set_physics_process(false)
	return monster


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout


func _key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)


func _tap(code: Key) -> void:
	_key(code, true)
	await _wait(0.05)
	_key(code, false)
	await _wait(0.05)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
