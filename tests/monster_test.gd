extends Node
## Headless test for monster AI (OW3) and rewards (OW4): notice, chase, strike,
## dodge, leash, death, rewards, respawn, faint, and resting only in town.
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
	wolf.take_hit(10, hero)
	_check(wolf.hp == 30, "a hit should cost the wolf 10 HP")
	wolf.global_position = home + Vector3(19, 0, 0)
	hero.global_position = home + Vector3(35, 0.8, 0)
	await _wait(0.2)
	_check(wolf.state == Monster.State.RETURN, "the wolf should give up past its leash")
	await _until(func() -> bool: return wolf.state == Monster.State.WANDER, 8.0)
	_check(wolf.hp == 40 and wolf.global_position.distance_to(home) < 1.0, "the wolf should be home at full HP")

	# Held up by a wall it doesn't let itself be shot from the other side.
	var wall := StaticBody3D.new()
	var box := CollisionShape3D.new()
	box.shape = BoxShape3D.new()
	box.shape.size = Vector3(0.2, 3, 12)
	wall.add_child(box)
	wall.position = home + Vector3(3, 1.5, 0)
	world.add_child(wall)
	hero.global_position = home + Vector3(6, 0.8, 0)
	wolf.take_hit(10, hero)
	await _until(func() -> bool: return wolf.state == Monster.State.RETURN, 5.0)
	_check(wolf.state == Monster.State.RETURN, "a wolf held up by a wall should go home")
	hero.global_position = home + Vector3(30, 0.8, 0)
	await _until(func() -> bool: return wolf.state == Monster.State.WANDER, 5.0)
	_check(wolf.hp == 40, "it should heal there")
	wall.free()

	# The hero kills it with real swings.
	hero.global_position = home + Vector3(2, 0.8, 0)
	QuestManager.accept("wolf_cull")
	wolf.respawn_time = 3.0
	_key(KEY_J, true)
	await _until(func() -> bool: return data.gold > 10, 10.0)
	_key(KEY_J, false)
	_check(wolf.state == Monster.State.DEAD, "holding attack should kill the wolf")
	_check(Player.nearest_monster(hero, 3.5) == null, "a dead monster should not be a target")
	_check(data.gold == 18 and data.experience == 40 and data.power == 115, "a wolf should give 8 gold, 40 EXP and 15 Power once")
	_check(QuestManager.progress("wolf_cull") == 1, "the kill should count for the guild quest")

	# A new wolf takes its place; a killed boss stays dead.
	hero.global_position = home + Vector3(30, 0.8, 0)
	await _until(func() -> bool: return get_tree().get_nodes_in_group("monster").size() == 1, 5.0)
	var respawned: Monster = hero.get_tree().get_first_node_in_group("monster")
	_check(respawned != null and respawned.hp == 40 and respawned.global_position.distance_to(home) < 1.0, "a full-HP wolf should respawn at home")
	if respawned:
		respawned.free()
	var boss := Monster.create(load("res://data/enemies/alpha_wolf.tres"), true)
	boss.position = home
	boss.respawn_time = 0.0
	world.add_child(boss)
	await _wait(0.1)
	boss.take_hit(999, hero)
	_check(data.level == 2, "the boss's EXP should level the hero up")
	await _wait(3.0)
	_check(get_tree().get_nodes_in_group("monster").is_empty(), "the boss should not respawn")

	GameManager.apply_victory_rewards(load("res://data/enemies/forest_wolf.tres"))
	_check(data.power == 125, "a second wolf should give no Power, and a boss 9 levels above none yet, got %d" % data.power)
	var later := PlayerData.new()
	later.from_dict(JSON.parse_string(JSON.stringify(data.to_dict())))
	later.gain_exp(200 + 300)
	_check(later.level == 4 and later.power == 145, "Lv. 4 is still too low for the boss's Power, got %d" % later.power)
	later.gain_exp(400)
	_check(later.level == 5 and later.power == 200 and later.owed_power.is_empty(), "Lv. 5 should bring the boss's Power, got %d" % later.power)
	later.level = 15
	_check(later.exp_to_next() == 1500, "Lv. 15 should need 1500 EXP")
	later.level = 20
	_check(later.exp_to_next() == 4000, "Lv. 20 should need twice as much as its level")

	# A bed is at the inn only: F does nothing in the wild, and opens it beside Tilda.
	data.hp = 50
	var talk = world.get_node("NpcInteraction")
	_check(talk._find_nearest() == null, "nobody should offer rest in the wild")
	hero.global_position = world.get_node("TownNPCs/Tilda").global_position + Vector3(2, 0.8, 0)
	_check(talk._find_nearest().service == "rest", "Tilda should be there to talk to")
	talk._open(talk._find_nearest())
	var bed: Button = talk._dialog_list.find_children("*", "Button", true, false)[0]
	bed.pressed.emit()
	talk._close()
	_check(data.hp == data.max_hp, "a bed at the inn should bring back all HP")
	hero.global_position = Player.WAKE_SPAWN

	# At 0 HP the hero faints and wakes in town with 1 HP.
	hero.take_hit(999)
	_check(hero.fainted, "the hero should faint at 0 HP")
	await _wait(Player.FAINT_TIME + 0.2)
	_check(not hero.fainted and data.hp == 1 and hero.global_position.distance_to(Player.WAKE_SPAWN) < 1.0, "the hero should wake by the fountain with 1 HP")

	if _ok:
		print("[TEST] PASS — monster AI, rewards, respawn, fainting and rest work")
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
