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

	# Buy + equip the rusty sword: attack = base power + 30
	var sword: ItemData = load("res://data/equipment/rusty_sword.tres")
	if not ShopManager.buy(sword):
		printerr("[TEST] FAIL: should afford rusty sword (10 gold)")
		ok = false
	if ShopManager.buy(sword):
		printerr("[TEST] FAIL: weapons can only be owned once")
		ok = false
	p.equip_weapon(sword)
	if p.attack_power() != p.power + 30:
		printerr("[TEST] FAIL: equipped sword should add +30 ATK, got %d vs base %d" % [p.attack_power(), p.power])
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

	# --- Drops: every one exists, chances hold, a share gets its part ---
	for file in DirAccess.get_files_at("res://data/enemies"):
		var enemy: EnemyData = load("res://data/enemies/" + file.trim_suffix(".remap"))
		for id in enemy.drops:
			var item := PlayerData.find_item(id)
			if item == null or item.type != "material" or item.price <= 0 or not ResourceLoader.exists("res://assets/props/drops/%s.glb" % id):
				printerr("[TEST] FAIL: %s drops %s, which isn't a proper material" % [enemy.display_name, id])
				ok = false
		if enemy.drops.is_empty():
			printerr("[TEST] FAIL: %s drops nothing" % enemy.display_name)
			ok = false
	seed(1)
	for case in [[1.0, 1, 700], [0.5, 1, 350], [1.0, 4, 175]]:
		var fresh := PlayerData.new()
		GameManager.run_as(fresh, func() -> void:
			for i in 2000:
				GameManager.apply_victory_rewards(wolf, case[0], case[1]))
		if absi(fresh.item_qty("wolf_pelt") - case[2]) > case[2] * 0.2:
			printerr("[TEST] FAIL: 2000 wolves at share %.1f, party of %d: expected about %d pelts, got %d" % [case[0], case[1], case[2], fresh.item_qty("wolf_pelt")])
			ok = false

	# --- Selling: only materials, one kind or all, never bought ---
	p.inventory = {}
	p.add_item(load("res://data/items/wolf_pelt.tres"), 3)
	p.add_item(load("res://data/items/slime_gel.tres"), 2)
	p.add_item(potion)
	p.gold = 1000
	GameManager.act("sell", "small_potion")
	GameManager.act("sell", "no_such_thing")
	GameManager.act("buy", "wolf_pelt")
	if p.gold != 1000 or p.item_qty("small_potion") != 1 or p.item_qty("wolf_pelt") != 3:
		printerr("[TEST] FAIL: potions can't be sold and pelts can't be bought")
		ok = false
	GameManager.act("sell", "wolf_pelt")
	if p.gold != 1036 or p.has_item("wolf_pelt") or p.item_qty("slime_gel") != 2:
		printerr("[TEST] FAIL: 3 pelts should bring 36 gold, have %d" % p.gold)
		ok = false
	p.add_item(load("res://data/items/wolf_pelt.tres"))
	p.add_item(load("res://data/items/tide_heart.tres"))
	GameManager.act("sell")
	GameManager.act("sell")
	if p.gold != 1056 or p.inventory.size() != 2 or not p.has_item("tide_heart"):
		printerr("[TEST] FAIL: selling all should bring 20 gold once and keep the epic, have %d" % p.gold)
		ok = false
	GameManager.act("sell", "tide_heart")
	if p.gold != 1956 or p.has_item("tide_heart"):
		printerr("[TEST] FAIL: an epic should sell on its own for 900, have %d" % p.gold)
		ok = false

	# --- Upgrades: the equipped weapon, for the exact price, up to +10 ---
	p.inventory = {}
	p.equipment = {}
	p.gold = 100000
	for cost in ShopManager.UPGRADES:
		for id in cost.items:
			if PlayerData.find_item(id) == null:
				printerr("[TEST] FAIL: an upgrade needs %s, which doesn't exist" % id)
				ok = false
	if ShopManager.upgrade():
		printerr("[TEST] FAIL: nothing to upgrade without a weapon")
		ok = false
	p.add_item(sword)
	p.equip_weapon(sword)
	p.add_item(load("res://data/items/slime_gel.tres"), 2)
	GameManager.act("upgrade")
	if p.upgrades.size() > 0 or p.gold != 100000:
		printerr("[TEST] FAIL: 2 of 3 gels should not be enough")
		ok = false
	p.add_item(load("res://data/items/slime_gel.tres"), 2)
	p.gold = 29
	GameManager.act("upgrade")
	if p.upgrades.size() > 0:
		printerr("[TEST] FAIL: 29 of 30 gold should not be enough")
		ok = false
	p.gold = 100000
	GameManager.act("upgrade")
	if p.attack_power() != p.power + 38 or p.gold != 99970 or p.item_qty("slime_gel") != 1 or p.item_name(sword) != "Iron Sword +1":
		printerr("[TEST] FAIL: +1 should give 8 ATK for 30 gold and 3 gels")
		ok = false
	for file in DirAccess.get_files_at("res://data/items"):
		p.add_item(load("res://data/items/" + file.trim_suffix(".remap")), 50)
	for i in 12:
		GameManager.act("upgrade")
	if p.upgrades != {"rusty_sword": 10} or p.attack_power() != p.power + 110 or p.gold != 100000 - 3810:
		printerr("[TEST] FAIL: upgrades should stop at +10 after 3810 gold: %s, %d gold" % [p.upgrades, p.gold])
		ok = false
	var steel: ItemData = load("res://data/equipment/reinforced_sword.tres")
	p.add_item(steel)
	p.level = 29
	p.equip_weapon(steel)
	if p.equipped_weapon() != sword:
		printerr("[TEST] FAIL: the Reinforced Sword needs Lv. 30")
		ok = false
	p.level = 30
	p.equip_weapon(steel)
	if p.attack_power() != p.power + 90:
		printerr("[TEST] FAIL: upgrades belong to one weapon")
		ok = false

	# --- A beginner: own weapons only, a job from level 10 on, once ---
	GameManager.player_data = PlayerData.beginner("beginner_knife", Look.DEFAULT)
	p = GameManager.player_data
	p.gold = 500
	var stock := ShopManager.get_stock("smith").map(func(item: ItemData) -> String: return item.id)
	if stock != ShopManager.BEGINNER_WEAPONS or ShopManager.can_buy(sword) or not ShopManager.next_upgrade().is_empty():
		printerr("[TEST] FAIL: the smith should offer a beginner only beginner weapons, not %s" % [stock])
		ok = false
	p.add_item(sword)
	GameManager.act("equip", "rusty_sword")
	if p.weapon_id() != "beginner_knife" or p.hit_damage() != 11 or Skills.damage("strike", p) != 9 or not is_equal_approx(p.swing_time(), 0.56):
		printerr("[TEST] FAIL: a beginner should keep the quick knife: %s, %d, %d, %.2f s" % [p.weapon_id(), p.hit_damage(), Skills.damage("strike", p), p.swing_time()])
		ok = false
	p.level = 9
	GameManager.act("job", "mage")
	if p.character_id != "beginner":
		printerr("[TEST] FAIL: no job before level 10")
		ok = false
	p.level = 10
	GameManager.act("job", "dragon")
	GameManager.act("job", "mage")
	GameManager.act("job", "rogue")
	GameManager.act("equip", "beginner_knife")
	GameManager.act("equip", "rusty_sword")
	stock = ShopManager.get_stock("smith").map(func(item: ItemData) -> String: return item.id)
	if p.character_id != "mage" or p.weapon_id() != "staff_common" or stock != ["staff_common", "tidestaff_common", "stormstaff_common", "staff_rare", "tidestaff_rare", "stormstaff_rare"]:
		printerr("[TEST] FAIL: should be a Mage with only staves, once: %s, %s" % [p.character_id, p.equipped_weapon().id])
		ok = false
	# --- Class 2: a trial from Lv. 30 on, stronger skills, a rare weapon out of the first one ---
	p.level = 29
	GameManager.act("accept", "trial_2")
	if QuestManager.state("trial_2") != QuestManager.State.AVAILABLE or ShopManager.can_buy(PlayerData.find_item("staff_rare")):
		printerr("[TEST] FAIL: no trial and no rare weapon before level 30")
		ok = false
	p.level = 30
	var meteor := Skills.damage("meteor", p)
	GameManager.act("accept", "trial_2")
	GameManager.act("claim", "trial_2")
	if p.rank != 1:
		printerr("[TEST] FAIL: the trial has to be passed first")
		ok = false
	QuestManager.record_kill("Crystal Golem")
	GameManager.act("claim", "trial_2")
	GameManager.act("claim", "trial_2")
	if p.rank != 2 or Skills.damage("meteor", p) <= meteor or Skills.spec("meteor", p.rank).area <= Skills.spec("meteor", 1).area or QuestManager.is_open("trial_2"):
		printerr("[TEST] FAIL: the trial should lead to class 2 and stronger skills: class %d, %d damage" % [p.rank, Skills.damage("meteor", p)])
		ok = false
	p.upgrades["staff_common"] = 3
	p.gold = 800
	p.add_item(PlayerData.find_item("golem_core"))
	p.add_item(PlayerData.find_item("crystal_shard"), 9)
	GameManager.act("buy", "staff_rare")
	if p.has_item("staff_rare"):
		printerr("[TEST] FAIL: 9 of 10 shards should not be enough")
		ok = false
	p.add_item(PlayerData.find_item("crystal_shard"), 2)
	GameManager.act("buy", "axe_rare")
	GameManager.act("buy", "staff_rare")
	if p.weapon_id() != "staff_rare" or p.has_item("staff_common") or p.upgrades != {"staff_rare": 3} or p.attack_power() != p.power + 90 + 42 or p.gold != 0 or p.has_item("golem_core") or p.item_qty("crystal_shard") != 1:
		printerr("[TEST] FAIL: the first staff should become the rare one with its upgrades: %s %s" % [p.weapon_id(), p.upgrades])
		ok = false
	p.from_dict(p.to_dict())
	if p.rank != 2 or p.weapon_id() != "staff_rare":
		printerr("[TEST] FAIL: class and weapon should survive saving")
		ok = false

	p.gain_exp(100000000)
	if p.level != PlayerData.MAX_LEVEL or p.experience != 0 or p.gain_exp(500) != 0 or p.experience != 0:
		printerr("[TEST] FAIL: levels should stop at 80: Lv.%d, %d EXP" % [p.level, p.experience])
		ok = false

	if ok:
		print("[TEST] PASS — rewards, shop, inventory, equipment, level-up, and quests all work")
		get_tree().quit(0)
	else:
		get_tree().quit(1)
