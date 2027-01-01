extends Node
## Headless test for the bosses: lair unlock, moves and permanent death, chests.
## Run: Godot --headless res://tests/boss_test.tscn

var _ok := true


func _ready() -> void:
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	var forest: ForestRegion = world.get_node("ForestRegion")
	var data := GameManager.player_data
	for other: Monster in get_tree().get_nodes_in_group("monster"):
		other.free()

	# The lair unlocks after 3 wolves and 2 boars.
	var wolf: EnemyData = load("res://data/enemies/forest_wolf.tres")
	var boar: EnemyData = load("res://data/enemies/wild_boar.tres")
	for i in 3:
		GameManager.apply_victory_rewards(wolf)
	GameManager.apply_victory_rewards(boar)
	_check(forest._boss == null and "Wild Boar 1/2" in forest._lair_sign.text, "the lair should still be locked: " + forest._lair_sign.text)
	GameManager.apply_victory_rewards(boar)
	var boss: BossMonster = forest._boss
	_check(boss != null, "the boss should appear after 3 wolves and 2 boars")
	if boss == null:
		get_tree().quit(1)
		return
	var hit := boss.data.hit_damage()
	data.max_hp = 1000

	# Slam: hits all round, but not from outside the circle.
	hero.global_position = boss.global_position + Vector3(0, 0.8, 3.5)
	data.hp = 1000
	await _force(boss, BossMonster.Move.SLAM)
	_check(boss._slam_mark.visible, "the slam should be marked on the ground")
	await _until(func() -> bool: return boss.state != Monster.State.WINDUP, 2.0)
	_check(data.hp == 1000 - hit * 2, "a slam should do double damage, HP %d" % data.hp)
	data.hp = 1000
	hero.global_position = boss.global_position + Vector3(0, 0.8, 5.0)
	await _force(boss, BossMonster.Move.SLAM)
	await _until(func() -> bool: return boss.state != Monster.State.WINDUP, 2.0)
	_check(data.hp == 1000, "a slam should miss outside the circle")

	# Charge: hits in the lane; stepping aside avoids it.
	for aside in [false, true]:
		boss.global_position = boss._home
		boss.rotation.y = 0.0
		hero.global_position = boss.global_position + Vector3(0, 0.8, 6.0)
		data.hp = 1000
		await _force(boss, BossMonster.Move.CHARGE)
		if aside:
			hero.global_position += Vector3(4.0, 0, 0)
		await _until(func() -> bool: return boss.state == Monster.State.CHARGE, 2.0)
		await _until(func() -> bool: return boss.state != Monster.State.CHARGE, 2.0)
		_check(data.hp == (1000 if aside else 1000 - roundi(hit * 1.5)), "charge (aside: %s) left HP %d" % [aside, data.hp])

	# The hoard stays locked until the boss dies, then opens once with F.
	var hoard: WorldChest
	for chest: WorldChest in get_tree().get_nodes_in_group("chest"):
		if chest.id == "alpha_hoard":
			hoard = chest
	boss.set_physics_process(false)
	hero.global_position = hoard.global_position + Vector3(-1.8, 0.8, 0)
	var gold := data.gold
	await _press_f()
	_check(not hoard.is_open and data.gold == gold, "the hoard should be locked while the boss lives")
	boss.take_hit(9999, hero)
	_check("defeated" in forest._lair_sign.text, "the lair sign should show the boss is defeated")
	gold = data.gold
	await _press_f()
	_check(hoard.is_open and data.gold == gold + 150 and data.item_qty("elixir") == 1, "F should open the hoard")
	await _press_f()
	_check(data.gold == gold + 150, "a chest should pay out once")
	var hoard_id := hoard.get_instance_id()
	await _until(func() -> bool: return not is_instance_id_valid(hoard_id), 3.0)
	_check(not is_instance_id_valid(hoard_id), "an opened chest should disappear")

	# Both stay that way when the world is loaded again.
	world.free()
	GameManager.forget_town()
	world = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	_check(world.get_node("ForestRegion")._boss == null, "a defeated boss should not come back")
	var left := get_tree().get_nodes_in_group("chest").map(func(chest: WorldChest) -> String: return chest.id)
	_check(left.size() == ForestRegion.CHESTS.size() - 1 and "alpha_hoard" not in left, "only the opened chest should be gone after a reload: %s" % [left])

	world.free()
	await _test_golem()
	await _test_kraken()

	if _ok:
		print("[TEST] PASS — lair unlock, boss moves and chests work")
	get_tree().quit(0 if _ok else 1)


## The Crystal Golem: always in its lair, slow, with crystals for those who
## keep away.
func _test_golem() -> void:
	GameManager.zone = "caves"
	GameManager.spawn = Vector3(1131, 1, 20)
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	var data := GameManager.player_data
	var golem: BossMonster = null
	for other: Monster in get_tree().get_nodes_in_group("monster"):
		if other.boss:
			golem = other
		else:
			other.free()
	_check(golem != null and golem.data.display_name == "Crystal Golem", "the golem should be in its lair without a condition")
	var hit := golem.data.hit_damage()
	data.level = 15
	golem.take_hit(1, hero)

	# From 10 m it strikes with crystals; standing still hurts, walking on doesn't.
	for walks in [false, true]:
		golem.global_position = golem._home
		golem._attack_wait = 0.0
		hero.global_position = golem._home + Vector3(-10, 0.8, 0)
		data.hp = 1000
		await _until(func() -> bool: return golem.state == Monster.State.WINDUP, 1.0)
		_check(golem._move == BossMonster.Move.SPIKES and golem._spike_marks.size() == 1, "the golem should mark the hero's spot from afar")
		if walks:
			hero.global_position += Vector3(0, 0, 3.0)
		await _until(func() -> bool: return golem.state != Monster.State.WINDUP, 2.0)
		_check(data.hp == (1000 if walks else 1000 - roundi(hit * 1.5)), "crystals (walks: %s) left HP %d" % [walks, data.hp])
		_check(golem._spike_marks.is_empty(), "the marks should go once the crystals are up")

	# Its slam is wider and harder than the Alpha's.
	golem.global_position = golem._home
	hero.global_position = golem._home + Vector3(0, 0.8, 4.5)
	data.hp = 1000
	await _force(golem, BossMonster.Move.SLAM)
	await _until(func() -> bool: return golem.state != Monster.State.WINDUP, 2.0)
	_check(data.hp == 1000 - roundi(hit * 2.5), "the golem's slam left HP %d" % data.hp)

	golem.take_hit(9999, hero)
	_check(data.kills.get("Crystal Golem") == 1 and "Crystal Golem" not in OfflineHunt.targets().map(func(enemy: EnemyData) -> String: return enemy.display_name), "a boss counts as a kill but can't be hunted offline")
	var gold := data.gold
	GameManager.act("chest", "golem_hoard")
	_check(data.gold == gold + 300, "the golem's hoard should open once it is defeated")
	world.free()


## The Kraken: a slam to run from, and a wave that spares those close to it.
func _test_kraken() -> void:
	GameManager.zone = "coast"
	GameManager.spawn = Vector3(3198, 1, -20)
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	var data := GameManager.player_data
	var kraken: BossMonster = null
	for other: Monster in get_tree().get_nodes_in_group("monster"):
		if other.boss:
			kraken = other
		else:
			other.free()
	_check(kraken != null and kraken.data.display_name == "Kraken", "the Kraken should be in its cove without a condition")
	var hit := kraken.data.hit_damage()
	data.level = 30
	kraken.take_hit(1, hero)
	for spot in [[3.5, 0.0], [7.0, 2.0], [11.0, 0.0]]:
		kraken.global_position = kraken._home
		hero.global_position = kraken._home + Vector3(0, 0.8, spot[0])
		data.hp = 1000
		await _force(kraken, BossMonster.Move.WAVE)
		_check(kraken._wave_mark.visible and not kraken._slam_mark.visible, "the wave should be marked as a ring")
		await _until(func() -> bool: return kraken.state != Monster.State.WINDUP, 2.0)
		_check(data.hp == 1000 - roundi(hit * spot[1]), "the wave at %s m left HP %d" % [spot[0], data.hp])
		_check(not kraken._wave_mark.visible, "the ring should go once the wave has rolled")

	# On a hero it can't get at, geysers and waves take turns.
	kraken.global_position = kraken._home
	hero.global_position = kraken._home + Vector3(0, 0.8, 8.0)
	data.hp = 1000
	await _force(kraken, BossMonster.Move.SPIKES)
	await _until(func() -> bool: return kraken.state != Monster.State.WINDUP, 2.0)
	hero.global_position = kraken.global_position + Vector3(0, 0.8, 8.0)
	kraken._attack_wait = 0.0
	await _until(func() -> bool: return kraken.state == Monster.State.WINDUP, 1.0)
	_check(kraken._move == BossMonster.Move.WAVE, "a wave should follow the geysers")

	# One held up closer by gets them too.
	await _until(func() -> bool: return kraken.state != Monster.State.WINDUP, 2.0)
	hero.global_position = kraken.global_position + Vector3(0, 0.8, 5.0)
	kraken._attack_wait = 0.0
	kraken._nearest = 0.0
	kraken._nearest_at = Time.get_ticks_msec() - BossMonster.STUCK_MS - 1
	await _until(func() -> bool: return kraken.state == Monster.State.WINDUP, 1.0)
	_check(kraken._move in [BossMonster.Move.SPIKES, BossMonster.Move.WAVE], "a boss that is stuck should strike from where it is")
	kraken.take_hit(99999, hero)
	var gold := data.gold
	GameManager.act("chest", "kraken_hoard")
	_check(data.gold == gold + 500, "the Kraken's hoard should open once it is defeated")
	world.free()


## Makes the boss start a given move now.
func _force(boss: BossMonster, move: BossMonster.Move) -> void:
	boss._step = boss.kit.pattern.find(move)
	boss._start_attack()
	await get_tree().physics_frame


func _press_f() -> void:
	await get_tree().create_timer(0.1).timeout
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = KEY_F
		event.pressed = pressed
		Input.parse_input_event(event)
		await get_tree().create_timer(0.05).timeout


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false


func _until(done: Callable, limit: float) -> void:
	var end := Time.get_ticks_msec() + int(limit * 1000)
	while not done.call() and Time.get_ticks_msec() < end:
		await get_tree().physics_frame
