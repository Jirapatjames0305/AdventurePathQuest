extends Node
## Headless test: every skill of every kind of weapon is cast once with its key,
## hits what it should and leaves behind what it should.
## Run: Godot --headless res://tests/weapon_test.tscn

var _ok := true


func _ready() -> void:
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	for creature in get_tree().get_nodes_in_group("monster"):
		creature.free()
	Engine.time_scale = 2.0
	for job: String in CharacterModel.jobs():
		for kind: String in Skills.BARS[job]:
			for rank in [1, 2]:
				_take_up(job, kind, rank)
				if rank == 1:
					await _try_all(world, hero)
	await _test_marks(world, hero)
	Engine.time_scale = 1.0
	if _ok:
		print("[TEST] PASS — every weapon's five skills work")
	get_tree().quit(0 if _ok else 1)


func _take_up(job: String, kind: String, rank: int) -> void:
	var data := PlayerData.new()
	data.character_id = job
	data.level = 30
	data.rank = rank
	GameManager.player_data = data
	for path in ShopManager.BLACKSMITH_STOCK:
		var weapon: ItemData = load(path)
		if weapon.job == job and weapon.kind == kind and (weapon.rarity == "rare") == (rank == 2):
			data.add_item(weapon)
			data.equip_weapon(weapon)
	GameManager.player_changed.emit({})
	_check(data.weapon_kind() == kind, "%s should hold a %s" % [job, kind])
	var model: CharacterModel = get_tree().get_first_node_in_group("player").model
	_check(model.weapon == data.weapon_id(), "the %s should be seen in the hand" % data.weapon_id())
	_check(data.equipped_weapon().icon() != null, "%s has no picture" % data.weapon_id())


func _try_all(world: Node3D, hero: Player) -> void:
	var data := GameManager.player_data
	await _wait(0.1)
	_check(world.get_node("HeroHud")._slots.keys() == Skills.bar(data), "the bar should show the %s's skills" % data.weapon_kind())
	for id: String in Skills.bar(data):
		var skill: Dictionary = Skills.ALL[id]
		hero.global_position = Vector3(100, 0.8, 0)
		hero.rotation.y = PI / 2.0
		Player.skill_ready.clear()
		hero._guard_until = 0
		var near := _monster(world, 2.0, 0.0)
		var next := _monster(world, 2.6, 0.2)
		await _tap(KEY_1 + skill.slot - 1)
		await _wait(1.4)
		if skill.has("self"):
			_check(near.hp == near.data.max_hp and (data.is_roused() or hero._guard_until > Time.get_ticks_msec()), "%s should help the hero and hurt nobody" % id)
			data.rouse(0.0)
		else:
			_check(near.data.max_hp - near.hp == Skills.damage(id, data), "%s should do %d, did %d" % [id, Skills.damage(id, data), near.data.max_hp - near.hp])
			_check((next.hp < next.data.max_hp) == (skill.get("targets", 9) > 1), "%s should hit %d" % [id, skill.get("targets", 9)])
			for what in skill.get("does", {}):
				_check({"burn": not near._burn.is_empty(), "slow": near._slow_left > 0.0, "stun": near._stun_left > 0.0}[what], "%s should %s" % [id, what])
		near.free()
		next.free()
	await _tap(KEY_J)
	await _wait(0.8)


## Burning takes HP every second and pays the hero; slow and stunned monsters are.
func _test_marks(world: Node3D, hero: Player) -> void:
	var wolf := _monster(world, 2.0, 0.0)
	wolf.afflict("burn", 2.5, 10, hero)
	for i in 30:
		wolf._suffer(0.1)
	_check(wolf.data.max_hp - wolf.hp == 20 and wolf._burn.is_empty(), "a burn of 2.5 s should cost 2 x 10, cost %d" % (wolf.data.max_hp - wolf.hp))
	var speed := wolf._move_speed()
	wolf.afflict("slow", 2.0, 0, hero)
	_check(is_equal_approx(wolf._move_speed(), speed * 0.5), "a slowed monster should be half as fast")
	wolf.boss = true
	wolf.afflict("stun", 2.0, 0, hero)
	_check(wolf._stun_left <= 0.0 and is_equal_approx(wolf._move_speed(), speed * 0.75), "a boss can't be stunned, only slowed a little")
	wolf.boss = false
	wolf.afflict("stun", 2.0, 0, hero)
	wolf.set_physics_process(true)
	var at := wolf.global_position
	await _wait(0.8)
	_check(wolf.global_position.distance_to(at) < 0.1, "a stunned monster should stand still")
	wolf.hp = 5
	wolf.afflict("burn", 2.0, 10, hero)
	var gold := GameManager.player_data.gold
	await _wait(1.5)
	_check(wolf.state == Monster.State.DEAD and GameManager.player_data.gold > gold, "a burn that kills should pay the hero")
	wolf.queue_free()


func _monster(world: Node3D, ahead: float, side: float) -> Monster:
	var monster := Monster.create(load("res://data/enemies/alpha_wolf.tres"))
	monster.position = Vector3(100 + ahead, 0, side)
	world.add_child(monster)
	monster.set_physics_process(false)
	return monster


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout


func _tap(code: int) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code as Key
		event.physical_keycode = code as Key
		event.pressed = pressed
		Input.parse_input_event(event)
		await _wait(0.06)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
