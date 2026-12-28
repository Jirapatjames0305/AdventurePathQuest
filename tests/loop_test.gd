extends Node
## Headless test for progression rules: kill rewards, shops, bag, equipment,
## level-up and guild quests. Fighting itself is covered by the other tests.
## Run: Godot --headless res://tests/loop_test.tscn

func _ready() -> void:
	var ok := true
	var p: PlayerData = GameManager.player_data
	var wolf: EnemyData = load("res://data/enemies/forest_wolf.tres")
	GameManager.apply_victory_rewards(wolf)
	if p.power != 115 or p.gold != 18 or p.experience != 40:
		printerr("[TEST] FAIL: a wolf should give 15 Power, 8 gold and 40 EXP, got Power %d, gold %d, EXP %d" % [p.power, p.gold, p.experience])
		ok = false
	# EXP by level gap (wolf is Lv.4): full up to 5 apart, then -10% per level.
	for case in [[1, 1.0], [9, 1.0], [10, 0.9], [12, 0.7], [40, 0.1]]:
		if not is_equal_approx(wolf.exp_factor(case[0]), case[1]):
			printerr("[TEST] FAIL: a Lv.%d hero should get %.1f of a wolf's EXP, not %.2f" % [case[0], case[1], wolf.exp_factor(case[0])])
			ok = false
	p.gold = 68
	p.take_damage(9)

	# Buy a potion (5 gold) and drink it (HP 91 -> capped at 100)
	var potion: ItemData = load("res://data/items/small_potion.tres")
	var gold_before_potion: int = p.gold
	if not ShopManager.buy(potion) or p.gold != gold_before_potion - 5 or p.item_qty("small_potion") != 1:
		printerr("[TEST] FAIL: buying a potion should cost 5 gold and add 1 to bag")
		ok = false
	if not p.use_potion() or p.hp != p.max_hp or p.item_qty("small_potion") != 0:
		printerr("[TEST] FAIL: potion should heal to full (91+30 capped) and be consumed")
		ok = false
	if p.use_potion():
		printerr("[TEST] FAIL: cannot drink a potion you don't have / at full HP")
		ok = false

	# Buy + equip the rusty sword: attack = base power + 10
	var sword: ItemData = load("res://data/equipment/rusty_sword.tres")
	if not ShopManager.buy(sword):
		printerr("[TEST] FAIL: should afford rusty sword (10 gold)")
		ok = false
	if ShopManager.buy(sword):
		printerr("[TEST] FAIL: weapons can only be owned once")
		ok = false
	p.equip_weapon(sword)
	if p.attack_power() != p.power + 10:
		printerr("[TEST] FAIL: equipped sword should add +10 ATK, got %d vs base %d" % [p.attack_power(), p.power])
		ok = false

	# Level up: 40 EXP + 60 more = 100 -> Lv.2, +20 max HP, +10 power, +2 speed, full heal
	var power_before_level: int = p.power
	var speed_before_level: int = p.speed
	var ups: int = p.gain_exp(60)
	if ups != 1 or p.level != 2 or p.experience != 0:
		printerr("[TEST] FAIL: 100 EXP should reach exactly Lv.2 (got Lv.%d, %d EXP, %d ups)" % [p.level, p.experience, ups])
		ok = false
	if p.max_hp != 120 or p.hp != 120 or p.power != power_before_level + 10 or p.speed != speed_before_level + 2:
		printerr("[TEST] FAIL: level-up growth wrong (HP %d/%d, Power %d, Speed %d)" % [p.hp, p.max_hp, p.power, p.speed])
		ok = false

	# --- Guild quests: accept, kills count only once accepted, claim pays out ---
	if QuestManager.state("wolf_cull") != QuestManager.State.AVAILABLE:
		printerr("[TEST] FAIL: wolf quest should start available (earlier kill must not count)")
		ok = false
	QuestManager.accept("wolf_cull")
	for i in 3:
		GameManager.apply_victory_rewards(wolf)
	if QuestManager.state("wolf_cull") != QuestManager.State.READY or QuestManager.progress("wolf_cull") != 3:
		printerr("[TEST] FAIL: 3 wolf kills should complete the wolf quest")
		ok = false
	var gold_before_claim: int = p.gold
	QuestManager.claim("wolf_cull")
	if p.gold != gold_before_claim + 25 or QuestManager.state("wolf_cull") != QuestManager.State.CLAIMED:
		printerr("[TEST] FAIL: claiming the wolf quest should pay 25 gold once")
		ok = false
	if ShopManager.get_stock("magic").size() != 2:
		printerr("[TEST] FAIL: magic shop should stock 2 potions")
		ok = false

	if ok:
		print("[TEST] PASS — rewards, shop, inventory, equipment, level-up, and quests all work")
		get_tree().quit(0)
	else:
		get_tree().quit(1)
