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
	QuestManager.accept("wolf_cull")
	wolf.respawn_time = 3.0
	_key(KEY_J, true)
	await _until(func() -> bool: return data.gold > 10, 10.0)
	_key(KEY_J, false)
	_check(wolf.state == Monster.State.DEAD, "holding attack should kill the wolf")
	_check(hero._nearest_monster() == null, "a dead monster should not be a target")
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
	boss.take_hit(999, hero.global_position)
	_check(data.level == 2, "the boss's EXP should level the hero up")
	await _wait(3.0)
	_check(get_tree().get_nodes_in_group("monster").is_empty(), "the boss should not respawn")

	GameManager.apply_victory_rewards(load("res://data/enemies/forest_wolf.tres"))
	_check(data.power == 170, "a second wolf should give no Power, got %d" % data.power)

	# F3 rests and F4 / F5 open the shops in town only.
	data.hp = 50
	world.get_node("NavBar")._run("rest")
	world.get_node("NavBar")._run("potion")
	_check(data.hp == 50 and not world.get_node("RavenfallUI").panel_visible(), "rest and shops should not work in the wild")
	hero.global_position = Player.WAKE_SPAWN
	world.get_node("NavBar")._run("rest")
	world.get_node("NavBar")._run("potion")
	_check(data.hp == data.max_hp and world.get_node("RavenfallUI").panel_visible(), "rest and shops should work in town")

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
