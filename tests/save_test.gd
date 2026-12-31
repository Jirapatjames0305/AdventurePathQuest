extends Node
## Headless test for saving: round trip, autosave moments, start screen, broken file.
## Uses its own file, never the player's save.
## Run: Godot --headless res://tests/save_test.tscn

const PATH := "user://test_save.json"

var _ok := true


func _ready() -> void:
	SaveManager.path = PATH
	_clean()

	# Nothing is saved before a game starts.
	SaveManager.save_game()
	_check(SaveManager.read_save().is_empty(), "no save before a game starts")
	SaveManager.start_new_game()
	_check(int(SaveManager.read_save().level) == 1, "a new game should be saved")

	# Play a little: kills, quest, shop, chest.
	var data := GameManager.player_data
	data.character_id = "mage"
	data.look = Look.random()
	QuestManager.accept("wolf_cull")
	var wolf: EnemyData = load("res://data/enemies/forest_wolf.tres")
	for i in 3:
		GameManager.apply_victory_rewards(wolf)
	_check(int(SaveManager.read_save().level) == 2, "a level-up should save")
	QuestManager.claim("wolf_cull")
	_check(int(SaveManager.read_save().quests.wolf_cull.state) == QuestManager.State.CLAIMED, "claiming a quest should save")
	QuestManager.accept("boar_trouble")
	var sword: ItemData = load("res://data/equipment/staff_common.tres")
	ShopManager.buy(load("res://data/items/small_potion.tres"))
	ShopManager.buy(load("res://data/items/small_potion.tres"))
	ShopManager.buy(sword)
	_check(SaveManager.read_save().items.has("staff_common"), "a purchase should save")
	data.equip_weapon(sword)
	data.upgrades["staff_common"] = 2
	data.opened_chests["bear_den"] = true
	data.hp = 33
	SaveManager.notification(NOTIFICATION_WM_CLOSE_REQUEST)

	# Forget everything, then load.
	var before := _snapshot()
	GameManager.player_data = PlayerData.new()
	_check(_snapshot() != before, "the reset should change the state")
	_check(SaveManager.load_game(), "the save should load")
	_check(_snapshot() == before, "loading should restore everything:\n%s\n%s" % [before, _snapshot()])
	_check(GameManager.player_data.equipped_weapon() == sword, "the staff should still be equipped")
	var old := GameManager.player_data.to_dict()
	old.erase("upgrades")
	var older := PlayerData.new()
	older.from_dict(old)
	_check(older.upgrades == {} and older.attack_power() == older.power + 30, "a save from before upgrades should load")

	# A Mage from before weapons had jobs: the swords become a staff, upgrades and all.
	old.items = {"rusty_sword": 1, "reinforced_sword": 1, "small_potion": 2}
	old.weapon = "reinforced_sword"
	old.upgrades = {"rusty_sword": 2, "reinforced_sword": 4}
	older.from_dict(old)
	_check(older.weapon_id() == "staff_common" and older.upgrades == {"staff_common": 4} and older.inventory.size() == 2, "old swords should become a staff: %s %s" % [older.weapon_id(), older.upgrades])
	old.character = "knight"
	old.level = 30
	older.from_dict(old)
	_check(older.weapon_id() == "reinforced_sword" and older.upgrades.size() == 2, "a Knight of Lv. 30 should keep both swords")
	old.items = {}
	older.from_dict(old)
	_check(older.weapon_id() == "rusty_sword", "a Knight without a weapon should get one")

	# Walking back into town saves.
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	hero.global_position = Vector3(80, 0.8, 0)
	await get_tree().create_timer(0.2).timeout
	GameManager.player_data.gold = 777
	_check(int(SaveManager.read_save().gold) != 777, "gold alone should not have saved yet")
	hero.global_position = Vector3(50, 0.8, 0)
	await get_tree().create_timer(0.2).timeout
	_check(int(SaveManager.read_save().gold) == 777, "entering town should save")
	world.free()

	# The start screen offers Continue; New Game must not wipe the save by itself.
	var start: Node3D = load("res://scenes/ui/character_select.tscn").instantiate()
	add_child(start)
	_check(start._continue != null and "Mage Lv.2" in start._continue.text, "the start screen should offer Continue")
	_check(start._models.size() == 1 and start._models[0].character_id == "mage", "the saved hero should stand there")
	start._on_start_pressed()
	_check(start._confirm.visible and int(SaveManager.read_save().gold) == 777, "New Game should ask first")
	start._create_offline()
	start._choose_weapon("beginner_club")
	start._step_look("hair", -1)
	start._set_look("skin", 4)
	_check(start._models.size() == 1 and start._models[0].character_id == "beginner" and start._models[0].weapon == "beginner_club" and start._models[0].look.skin == 4, "the new hero should show what is chosen")
	_check(int(SaveManager.read_save().gold) == 777, "choosing a look must not touch the save")
	start.free()
	GameManager.player_data = PlayerData.beginner("beginner_knife", Look.DEFAULT)
	SaveManager.save_game()
	SaveManager.load_game()
	_check(GameManager.player_data.weapon_id() == "beginner_knife", "a beginner should load with their knife")

	# A damaged file counts as no save, but is kept.
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	file.store_string("{ broken")
	file.close()
	_check(SaveManager.read_save().is_empty() and FileAccess.file_exists(PATH + ".broken"), "a broken save should be set aside")

	_clean()
	if _ok:
		print("[TEST] PASS — saving, loading and the start screen work")
	get_tree().quit(0 if _ok else 1)


func _snapshot() -> String:
	var p := GameManager.player_data
	var items := {}
	for id in p.inventory:
		items[id] = p.item_qty(id)
	return str([p.character_id, p.look, p.level, p.experience, p.power, p.hp, p.max_hp, p.speed, p.gold, items, p.kills, p.opened_chests, p.quests, p.upgrades])


func _clean() -> void:
	for suffix in ["", ".tmp", ".broken"]:
		if FileAccess.file_exists(PATH + suffix):
			DirAccess.remove_absolute(PATH + suffix)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
