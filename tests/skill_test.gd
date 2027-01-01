extends Node
## Headless test for the skills on keys 1 to 5, offline, with real key events.
## Run: Godot --headless res://tests/skill_test.tscn

var _ok := true


func _ready() -> void:
	for id in CharacterModel.ids():
		var model := CharacterModel.new()
		model.character_id = id
		add_child(model)
		var kinds: Dictionary = Skills.BARS[id]
		for kind: String in kinds:
			_check(ShopManager.BLACKSMITH_STOCK.any(func(path: String) -> bool: return load(path).job == id and load(path).kind == kind), "%s can't buy a %s" % [id, kind])
			_check(model._anim.has_animation(ItemData.KINDS[kind].idle) and model._anim.has_animation(Skills.ALL[Skills.basic(kind)].anim), "%s can't stand or attack with a %s" % [id, kind])
			_check(kinds[kind].map(func(skill: String) -> int: return Skills.ALL[skill].slot) == ([1] if id == "beginner" else [1, 2, 3, 4, 5]), "%s with a %s has the wrong keys" % [id, kind])
			for skill_id: String in kinds[kind]:
				_check(model._anim.has_animation(Skills.ALL[skill_id].anim), "%s can't play %s" % [id, skill_id])
		model.free()
		var first := PlayerData.find_item(CharacterModel.info(id).weapon)
		for rank in CharacterModel.info(id).classes.size():
			_check(ResourceLoader.exists("%s%s_%d.glb" % [CharacterModel.BASE_PATH, id, rank + 1]), "%s has no outfit for class %d" % [id, rank + 1])
		_check(first.job == id and first.level == 1, "%s should be able to wear their first weapon" % id)

	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	var data := GameManager.player_data
	for creature in get_tree().get_nodes_in_group("monster"):
		creature.free()
	# A big monster in front, one behind, one 8 m away; none moves.
	_hold("knight", "greatsword")
	hero.global_position = Vector3(100, 0.8, 0)
	hero.rotation.y = PI / 2.0
	var front := _monster(world, Vector3(102, 0, 0))
	var back := _monster(world, Vector3(97.5, 0, 0))
	var far := _monster(world, Vector3(100, 0, 8))
	await _wait(0.3)

	# Locked at level 1.
	for key in [KEY_1, KEY_3, KEY_5]:
		await _tap(key)
	await _wait(1.0)
	_check(front.hp == 600 and back.hp == 600 and Player.skill_wait("sweep") == 0.0, "skills should be locked at level 1")

	# Q hits all round, even while attack is held; then it cools down.
	data.level = 22
	_key(KEY_J, true)
	await _wait(0.2)
	await _tap(KEY_1)
	_key(KEY_J, false)
	await _wait(0.6)
	_check(back.hp == 585 and front.hp == 585, "Q should cut the swing short and do 15 all round, left %d and %d" % [front.hp, back.hp])
	_check(far.hp == 600, "Q shouldn't reach 8 m")
	_check(Player.skill_wait("sweep") > 3.5 and Player.skill_wait("sweep") < 5.0, "Q should cool down for 5 s")
	await _tap(KEY_1)
	await _wait(0.7)
	_check(back.hp == 585, "Q shouldn't work during its cooldown")

	# R: heavy, forwards only.
	await _tap(KEY_5)
	await _wait(1.1)
	_check(front.hp == 525 and back.hp == 585, "R should do 60 in front only, left %d and %d" % [front.hp, back.hp])

	# E: dashes to the monster and hits it.
	front.free()
	back.free()
	await _tap(KEY_3)
	await _wait(0.7)
	_check(far.hp == 585, "E should do 15, left %d" % far.hp)
	data.hp = 100
	hero.take_hit(20)
	_check(data.hp == 90, "a Shoulder Charge that hits should halve damage, left %d HP" % data.hp)
	hero._guard_until = 0
	hero.take_hit(20)
	_check(data.hp == 70, "full damage once the guard is over, left %d HP" % data.hp)
	var gap := far.global_position.distance_to(hero.global_position)
	_check(gap > 0.8 and gap < 3.0, "E should end beside the monster, %.1f m away" % gap)

	# A dodge cancels the blow; typing or a shop window blocks skills.
	Player.skill_ready.clear()
	await _tap(KEY_5)
	await _tap(KEY_SPACE)
	await _wait(1.0)
	_check(far.hp == 585, "a dodge should cancel the finisher")
	Player.skill_ready.clear()
	Player.input_locked = true
	await _tap(KEY_1)
	await _wait(0.6)
	_check(Player.skill_wait("sweep") == 0.0, "no skills while a window is open")
	Player.input_locked = false

	far.free()
	await _test_points(world, hero)
	await _test_mage(world, hero)
	await _test_rogue(world, hero)
	await _test_barbarian(world, hero)
	await _test_archer(world, hero)
	await _test_beginner(world, hero)

	# Zone changes make a new hero; cooldowns stay.
	Player.skill_ready["finisher"] = Time.get_ticks_msec() + 20000
	world.free()
	world = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	_check(Player.skill_wait("finisher") > 19.0, "a cooldown should survive a zone change")

	if _ok:
		print("[TEST] PASS — the skills on keys 1 to 5 work")
	get_tree().quit(0 if _ok else 1)


## One point per level, spent in the window; they come back with the first job.
func _test_points(world: Node3D, hero: Player) -> void:
	_become(hero, "knight", "greatsword")
	var data := GameManager.player_data
	data.level = 1
	data.experience = 0
	_check(data.skill_points() == 0 and not data.may_raise("sweep"), "no skill points at level 1")
	data.level = 15
	_check(data.skill_points() == 14 and data.may_raise("charge") and not data.may_raise("finisher") and not data.may_raise("fireball"), "14 points at Lv. 15, not for locked or foreign skills")
	await _tap(KEY_K)
	var window := world.get_node("SkillWindow")
	_check(window._window.visible and Player.input_locked, "K should open the skills")
	await _wait(0.1)
	for i in 2:
		window._cells.sweep.plus.pressed.emit()
		await _wait(0.1)
	_check(data.skills == {} and window._points.text.ends_with("12"), "nothing is spent before Apply: %s" % data.skills)
	window._reset.pressed.emit()
	await _wait(0.1)
	_check(window._points.text.ends_with("14") and window._cells.sweep_wide.plus == null, "Reset should take the points back; Wide Sweep needs Sweep first")
	for i in 2:
		window._cells.sweep.plus.pressed.emit()
		await _wait(0.1)
	window._apply.pressed.emit()
	await _wait(0.1)
	_check(data.skill_level("sweep") == 3 and data.skill_points() == 12 and window._points.text.ends_with("12"), "two points should go into Sweep: %s" % data.skills)
	GameManager.act("skill", "finisher")
	GameManager.act("skill", "nonsense")
	_check(data.skills == {"sweep": 2}, "only what is unlocked can be raised: %s" % data.skills)
	await _tap(KEY_K)
	_check(not window._window.visible and not Player.input_locked, "K should close the skills")
	var target := _monster(world, Vector3(102, 0, 0))
	await _tap(KEY_1)
	await _wait(0.7)
	_check(600 - target.hp == roundi(data.hit_damage() * 1.5 * 1.1), "Sweep Lv. 3 should do 10%% more, did %d" % (600 - target.hp))
	target.free()
	data.level = Skills.MAX_LEVEL + 10
	for i in 30:
		GameManager.act("skill", "sweep")
	_check(data.skill_level("sweep") == Skills.MAX_LEVEL and data.skill_points() == 10, "a skill should stop at Lv. 20, is %d" % data.skill_level("sweep"))
	_test_tree(world, hero)
	var copy := PlayerData.new()
	copy.from_dict(JSON.parse_string(JSON.stringify(data.to_dict())))
	_check(copy.skills == data.skills, "skill levels should be saved")
	var young := PlayerData.beginner("beginner_knife", Look.DEFAULT)
	young.level = 10
	young.raise_skill("heavy")
	young.take_job("mage")
	_check(young.skill_points() == 9, "the beginner's points should come back with the job")
	data.skills = {}
	data.level = 22


## Every tree can be filled, in its order only, and everything in it does something.
func _test_tree(world: Node3D, hero: Player) -> void:
	var mine := GameManager.player_data
	for job: String in Skills.BARS:
		var data := PlayerData.new()
		data.character_id = job
		data.level = 900
		GameManager.player_data = data
		var ids := Skills.needs(job)
		for kind: String in Skills.BARS[job]:
			if kind:
				_hold(job, kind)
			_check(Skills.bar(data).all(func(id: String) -> bool: return ids.has(id)), "%s misses a skill of the %s in the tree" % [job, kind])
			for rows in Skills.tree(job).values():
				for id: String in rows.reduce(func(all: Array, row: Array) -> Array: return all + row, []):
					if data.skills.has(id) or ItemData.KINDS.has(id) and id != kind or Skills.ALL.has(id.get_slice("_", 0)) and not id.get_slice("_", 0) in Skills.bar(data):
						continue
					_check(ItemData.KINDS.has(id) or ResourceLoader.exists("res://assets/icons/skills/%s.png" % id.get_slice("_", 0)), "%s has no picture" % id)
					_check(not "_" in id or ResourceLoader.exists("res://assets/icons/ui/%s.svg" % id.get_slice("_", 1)), "%s has no sign" % id)
					_check(not data.may_raise(id) or data.has_needs(id), "%s should wait" % id)
					while not data.has_needs(id):  # the one above the last
						for other in ids[id]:
							GameManager.act("skill", other)
					var was := _sheet(data)
					GameManager.act("skill", ",".join(range(30).map(func(_i: int) -> String: return id)))
					_check(data.skill_level(id) == Skills.info(id).max, "%s should fill up, is %d" % [id, data.skill_level(id)])
					_check(id in ["leech", "boss", "opener", "finish", "fury", "feet", "gold", "armour"] or _sheet(data) != was, "%s changes nothing" % id)
		_check(data.skills.size() == ids.size(), "%s: everything in the tree should be reachable, %d of %d" % [job, data.skills.size(), ids.size()])
	# What counts only now and then.
	var data := PlayerData.new()
	data.power = 1000
	data.max_hp = 1000
	data.hp = 1000
	GameManager.player_data = data
	var boss := _monster(world, Vector3(130, 0, 0))
	data.skills = {"boss": 5, "opener": 5}
	_check(Skills.damage_to(boss, "strike", data) == 130, "a fresh boss should take 30%% more, takes %d" % Skills.damage_to(boss, "strike", data))
	boss.hp -= 1
	_check(Skills.damage_to(boss, "strike", data) == 110, "a hurt one only 10% more")
	data.skills = {"finish": 10, "fury": 10}
	boss.hp = 100
	_check(Skills.damage_to(boss, "strike", data) == 130, "a weakened boss should take 30% more")
	data.hp = 400
	_check(Skills.damage_to(boss, "strike", data) == 160, "and 30% more from a furious hero")
	data.skills = {"armour": 10, "leech": 10, "gold": 10}
	hero.take_hit(100)
	_check(data.hp == 320, "Iron Skin should take 20%% off, left %d" % data.hp)
	var reward := GameManager.apply_victory_rewards(boss.data)
	_check(reward.level_ups > 0 or data.hp == 370, "a kill should heal 50, now %d" % data.hp)
	_check(reward.gold == roundi(boss.data.gold_reward * 1.2), "Scavenger should bring 20%% more gold, brought %d" % reward.gold)
	boss.free()
	GameManager.player_data = mine


## Everything in numbers that a tree can change for good.
func _sheet(data: PlayerData) -> String:
	return str(Skills.bar(data).map(func(id: String) -> Array: return [Skills.damage(id, data), Skills.cooldown(id, data), Skills.spec(id, data.rank, data.skills)]),
		Skills.damage(Skills.basic(data.weapon_kind()), data), data.swing_time(), data.max_hp)


## A weapon that adds nothing to the numbers, for the skills it brings.
func _hold(job: String, kind: String) -> void:
	GameManager.player_data.character_id = job
	for path in ShopManager.BLACKSMITH_STOCK:
		var weapon: ItemData = load(path)
		if weapon.job == job and weapon.kind == kind and weapon.rarity == "common":
			weapon = weapon.duplicate()
			weapon.value = 0
			weapon.pace = 1.0
			GameManager.player_data.equipment["weapon"] = weapon


## Puts the hero back at the start as this class, facing +X.
func _become(hero: Player, id: String, kind := "") -> void:
	GameManager.player_data.equipment.clear()
	GameManager.player_data.character_id = id
	if kind:
		_hold(id, kind)
	hero.global_position = Vector3(100, 0.8, 0)
	hero.rotation.y = PI / 2.0
	Player.skill_ready.clear()


func _test_mage(world: Node3D, hero: Player) -> void:
	_become(hero, "mage")
	var near := _monster(world, Vector3(108, 0, 0))
	var beside := _monster(world, Vector3(110, 0, 0))
	var behind := _monster(world, Vector3(90.5, 0, 0))
	await _tap(KEY_1)
	# It follows its target until it lands.
	near.global_position.z = 2.0
	await _wait(0.6)
	_check(near.hp == 585 and beside.hp == 600 and behind.hp == 600, "Fireball should follow and hit only its target's surroundings: %s" % [[near.hp, beside.hp, behind.hp]])
	beside.global_position = Vector3(110, 0, 2)
	await _tap(KEY_5)
	await _wait(1.2)
	_check(near.hp == 535 and beside.hp == 550 and behind.hp == 600, "Meteor should do 50 around its target: %s" % [[near.hp, beside.hp, behind.hp]])
	Player.skill_ready.clear()
	await _tap(KEY_5)
	near.free()  # e.g. killed by someone else
	await _wait(1.2)
	_check(beside.hp == 500, "a Meteor should land where its target was, left %d" % beside.hp)
	behind.global_position = Vector3(102.5, 0, 0)
	hero.global_position = Vector3(100, 0.8, 0)
	await _tap(KEY_3)
	await _wait(0.6)
	_check(behind.hp == 580, "Arcane Burst should do 20, left %d" % behind.hp)
	_check(hero.global_position.x < 96.0 and hero.global_position.x > 94.0, "Arcane Burst should jump 5 m back, now at %.1f" % hero.global_position.x)
	beside.free()
	behind.free()


func _test_rogue(world: Node3D, hero: Player) -> void:
	_become(hero, "rogue", "dagger")
	var near := _monster(world, Vector3(102, 0, 0))
	var next := _monster(world, Vector3(102.6, 0, 0.8))
	var far := _monster(world, Vector3(106, 0, 1))
	var side := _monster(world, Vector3(100, 0, 5))
	await _tap(KEY_1)
	await _wait(0.6)
	_check(near.hp == 585 and far.hp == 585 and side.hp == 600, "Fan of Knives should hit everything ahead: %s" % [[near.hp, far.hp, side.hp]])
	_hold("rogue", "katar")
	await _tap(KEY_5)
	await _wait(0.6)
	_check(near.hp == 505 and next.hp == 585, "Assassinate should do 80 to the nearest only: %s" % [[near.hp, next.hp]])
	for monster in [near, next, side]:
		monster.free()
	far.global_position = Vector3(110, 0, 0)
	await _tap(KEY_3)
	await _wait(0.8)
	_check(far.hp == 565, "Shadow Dash should reach 10 m away and do 20, left %d" % far.hp)
	far.free()


func _test_barbarian(world: Node3D, hero: Player) -> void:
	_become(hero, "barbarian")
	var near := _monster(world, Vector3(104, 0, 0))
	var back := _monster(world, Vector3(94.5, 0, 0))
	await _tap(KEY_1)
	await _wait(0.6)
	_check(near.hp == 587 and back.hp == 600, "Whirlwind should do 13 within 4.5 m: %s" % [[near.hp, back.hp]])
	_hold("barbarian", "hammer")
	await _tap(KEY_5)
	await _wait(1.0)
	_check(near.hp == 542 and back.hp == 555, "Earthquake should do 45 within 6 m: %s" % [[near.hp, back.hp]])
	back.global_position = Vector3(108, 0, 0)
	near.global_position = Vector3(107, 0, 1)
	await _tap(KEY_3)
	await _wait(0.8)
	_check(near.hp == 526 and back.hp == 539, "Leap Slam should do 16 to all where it lands: %s" % [[near.hp, back.hp]])
	near.free()
	back.free()


func _test_archer(world: Node3D, hero: Player) -> void:
	_become(hero, "archer")
	var near := _monster(world, Vector3(106, 0, 0))
	var next := _monster(world, Vector3(108, 0, 0.5))
	var wide := _monster(world, Vector3(106, 0, 2.5))
	await _tap(KEY_J)
	await _wait(0.7)
	_check(near.hp == 591 and next.hp == 600 and wide.hp == 600, "a shot should do 9 to the first in line only: %s" % [[near.hp, next.hp, wide.hp]])
	await _tap(KEY_J)
	await _tap(KEY_SPACE)
	await _wait(1.0)
	_check(near.hp == 591, "a dodge should call off the arrow")
	hero.global_position = Vector3(100, 0.8, 0)
	await _tap(KEY_1)
	await _wait(0.7)
	_check(near.hp == 577 and next.hp == 586 and wide.hp == 586, "Arrow Fan should do 14 to all ahead: %s" % [[near.hp, next.hp, wide.hp]])
	await _tap(KEY_5)
	await _wait(1.1)
	_check(near.hp == 532 and next.hp == 541 and wide.hp == 541, "Rain of Arrows should do 45 round its target: %s" % [[near.hp, next.hp, wide.hp]])
	near.global_position = Vector3(104, 0, 0)
	await _tap(KEY_3)
	await _wait(0.6)
	_check(near.hp == 514 and hero.global_position.x < 96.0, "Evasive Shot should do 18 and jump back: %d HP, at %.1f" % [near.hp, hero.global_position.x])
	for monster in [near, next, wide]:
		monster.free()


func _test_beginner(world: Node3D, hero: Player) -> void:
	_become(hero, "beginner")
	var data := GameManager.player_data
	data.level = 2
	data.add_item(PlayerData.find_item("beginner_club"))
	data.equip_weapon(PlayerData.find_item("beginner_club"))
	GameManager.player_changed.emit({})
	await _wait(0.1)
	_check(hero.model.character_id == "beginner" and hero.model.weapon == "beginner_club", "the hero should hold the club")
	var near := _monster(world, Vector3(102, 0, 0))
	await _tap(KEY_1)
	await _wait(0.8)
	_check(near.hp == 600, "Heavy Blow should be locked at level 2")
	data.level = 3
	await _tap(KEY_1)
	await _wait(1.0)
	_check(near.hp == 580, "Heavy Blow should do 20 with the club, left %d" % near.hp)
	await _tap(KEY_J)
	await _wait(1.2)
	_check(near.hp == 566, "a swing of the club should do 14, left %d" % near.hp)
	near.free()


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
