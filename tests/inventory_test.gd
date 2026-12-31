extends Node
## Headless test for the inventory page (F2), driven by real key events in the real world scene.
## Run: Godot --headless res://tests/inventory_test.tscn

var _ok := true
var _page: CanvasLayer


func _ready() -> void:
	SaveManager.path = "user://inventory_test.json"
	var data := GameManager.player_data
	for id in ["rusty_sword", "reinforced_sword", "small_potion", "slime_gel", "bat_wing"]:
		data.add_item(PlayerData.find_item(id), 1 if id.ends_with("sword") else 4)
	data.equip_weapon(PlayerData.find_item("rusty_sword"))
	data.level = 30
	data.gold = 100
	data.hp = 40
	GameManager.zone = "store"  # where Mira buys things
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	_page = world.get_node("Inventory")
	var hero: Player = world.get_node("Player")
	hero.global_position = world.get_node("TownNPCs/Mira").global_position + Vector3(0, 0.8, 2)
	await _wait(0.3)

	await _tap(KEY_F2)
	_check(_page.is_open() and Player.input_locked, "F2 should open the bag and hold the hero")
	_check(_tiles() == ["reinforced_sword", "rusty_sword", "small_potion", "bat_wing", "slime_gel"], "all items by kind and price, got %s" % [_tiles()])
	await _tap(KEY_R)
	_check(_page.is_open() and Player.skill_wait(Skills.OF[data.character_id][2]) == 0.0, "R should not cast a skill")

	# Equip with F; the better weapon shows its gain first.
	_check(_page._gain(PlayerData.find_item("reinforced_sword")) == 60, "the better sword should gain 60 ATK")
	await _tap(KEY_F)
	_check(data.equipped_weapon().id == "reinforced_sword", "F should equip the chosen sword")

	# E and Q turn the tabs; F drinks.
	await _tap(KEY_E)
	_check(_tiles() == ["reinforced_sword", "rusty_sword"], "E should show the weapons, got %s" % [_tiles()])
	await _tap(KEY_E)
	await _tap(KEY_F)
	_check(data.item_qty("small_potion") == 3 and data.hp > 40, "F should drink the potion")
	data.hp = data.max_hp
	await _wait(0.1)
	await _tap(KEY_F)
	_check(data.item_qty("small_potion") == 3, "a full hero should not drink")
	await _tap(KEY_E)
	await _tap(KEY_F)
	_check(data.item_qty("bat_wing") == 4, "F should not sell a pile")
	_page._act()
	await _wait(0.1)
	_check(not data.has_item("bat_wing") and data.gold > 100 and _tiles() == ["slime_gel"], "the button should sell the pile")
	await _tap(KEY_Q)
	await _tap(KEY_Q)
	await _tap(KEY_Q)
	_check(_tiles().size() == 4, "Q should go back to everything")

	# Typing searches and does not press anything.
	_page._search.grab_focus()
	await _tap(KEY_F)
	_page._search.text = "SLIME"
	await _wait(0.1)
	_check(_tiles() == ["slime_gel"] and _page.is_open(), "the search should find the slime gel, got %s" % [_tiles()])
	_page._search.text = "xyz"
	await _wait(0.1)
	_check(_tiles().is_empty() and _page._main.is_empty(), "nothing should match xyz")
	_page._search.text = ""
	_page._select("slime_gel")
	await _wait(0.1)

	# Nothing is sold away from the store.
	hero.global_position = Player.WAKE_SPAWN
	await _wait(0.1)
	_check(_page._main[1] == false, "selling should wait for the General Store")

	await _tap(KEY_ESCAPE)
	_check(not _page.is_open() and not Player.input_locked and not get_viewport().disable_3d, "Esc should close the bag and free the hero")
	Player.input_locked = true
	await _tap(KEY_F2)
	_check(not _page.is_open(), "the bag should stay shut behind another window")
	Player.input_locked = false

	if FileAccess.file_exists(SaveManager.path):
		DirAccess.remove_absolute(SaveManager.path)
	if _ok:
		print("[TEST] PASS — the bag opens, sorts, searches, equips, drinks and sells")
	get_tree().quit(0 if _ok else 1)


func _tiles() -> Array:
	return _page._grid.get_children().map(func(tile: Node) -> String: return tile.name)


func _tap(key: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = key
		event.physical_keycode = key
		event.pressed = down
		Input.parse_input_event(event)
		await _wait(0.1)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout
