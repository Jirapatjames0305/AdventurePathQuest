extends "res://tests/net_test.gd"
## Test for players' stalls through a real server: Alice sells to Bob while she
## is logged out, the server crashes in between, and neither goods nor gold are
## lost or doubled. Shares its helpers with net_test.gd.
## Run: Godot --headless res://tests/stall_test.tscn

const GOLD := {"Alice": 50, "Bob": 930}

var _world: Node3D


func _ready() -> void:
	folder = "user://test_server_stalls"
	address = "127.0.0.1:24597"
	summary = "stalls open, sell while their owner is away, survive a crash and close"
	_clean()
	await get_tree().process_frame
	get_tree().current_scene = null
	_check_rules()
	var store := AccountStore.new()
	store.open(folder + "/server.db")
	_create(store, "Alice", {"rusty_sword": 1, "reinforced_sword": 1, "slime_gel": 10, "small_potion": 5})
	_create(store, "Bob", {"rusty_sword": 1})
	store.close()
	_spawn("res://tests/net_server.tscn", "--stalls")
	await _until(func() -> bool: return FileAccess.file_exists(folder + "/server.crt"), 20.0)
	await _wait(1.0)

	# Alice opens a stall with the window, after tries that the server must refuse.
	await _enter("Alice")
	var data := GameManager.player_data
	for bad in [[["rusty_sword", 1, 5]], [["slime_gel", 11, 5]], [["slime_gel", 1, 0]], [["slime_gel", 1, 401]], [["slime_gel", -1, 5]], [["slime_gel", 1, 5], ["slime_gel", 1, 5]], [7, "x"], []]:
		await _wait(2.1)  # five in ten seconds are allowed
		Net.open_stall("bad", bad)
		await _wait(0.3)
		_check(not data.is_selling() and data.item_qty("slime_gel") == 10 and Net.stalls.is_empty(), "the server should refuse %s" % [bad])
	await _wait(2.1)
	var window := _world.get_node("StallWindow")
	window.open_own()
	_check(window._offers.keys() == ["reinforced_sword", "small_potion", "slime_gel"], "the window should list what can be sold: %s" % [window._offers.keys()])
	window._field.text = "Cheap\u202e gel"
	for offer in [["slime_gel", 10, 7], ["reinforced_sword", 1, 900], ["small_potion", 5, 3]]:
		window._offers[offer[0]][0].value = offer[1]
		window._offers[offer[0]][1].value = offer[2]
	window._put_out()
	await _until(data.is_selling, 3.0)
	await _wait(0.3)
	var place: int = data.stall.get("place", -1)
	_check(data.inventory.keys() == ["rusty_sword"] and data.upgrades.is_empty(), "what is offered should leave the bag: %s" % [data.inventory.keys()])
	_check(Net.stalls.has(place) and Net.stalls[place].sign == "Cheap gel", "everyone should see the stall: %s" % [Net.stalls])
	_check(window._show == window.Show.OWN, "her own stall should be shown")
	var hero: Player = get_tree().get_first_node_in_group("player")
	_check(hero.global_position.distance_to(Stalls.seat_of(place)) < 1.3 and not hero.model.visible, "she should sit at the stall")
	_check(_world.get_node("PlayerStalls")._shown.size() == 1, "the stall should be drawn")
	window.close()
	var spot := hero.global_position
	for key in [KEY_W, KEY_J]:
		await _tap(key)
	_check(hero.global_position.distance_to(spot) < 0.1, "nobody walks away from their stall")
	Net.request("accept", "wolf_cull")
	await _wait(0.3)
	_check(data.quests.is_empty(), "a seller can do nothing else")
	await _exit()

	# Bob buys from her while she is gone.
	await _enter("Bob")
	data = GameManager.player_data
	hero = get_tree().get_first_node_in_group("player")
	_check(Net.stalls.has(place) and Net.players.is_empty(), "the stall should stay without Alice")
	await _walk(hero, Vector3(0, 0, 14))
	Net.buy_from_stall(place, "slime_gel", 1, 7)
	await _wait(0.3)
	_check(data.gold == GOLD.Bob, "nobody buys across the plaza")
	window = _world.get_node("StallWindow")
	window.open_search()
	await _wait(0.1)
	_check(window._list.get_child_count() == 3, "the search should find three things: %d" % window._list.get_child_count())
	window._field.text = "GEL"
	await _wait(0.1)
	_check(window._list.get_child_count() == 1, "and one by its name: %d" % window._list.get_child_count())
	window._seek(place)
	await _wait(0.1)
	_check(_world.get_node("PlayerStalls")._arrow.visible, "an arrow should show the way")
	await _walk(hero, Stalls.position_of(place) + Vector3(0, 0, 1.6).rotated(Vector3.UP, Stalls.yaw_of(place)))
	_check(not _world.get_node("PlayerStalls")._arrow.visible, "until he is there")
	_check(_world.get_node("NpcInteraction")._stall == place, "F should open the stall")
	for bad in [["slime_gel", 1, 6], ["slime_gel", 11, 7], ["slime_gel", -3, 7], ["slime_gel", 0, 7], ["elixir", 1, 1]]:
		Net.buy_from_stall(place, bad[0], bad[1], bad[2])
	await _wait(0.4)
	_check(data.gold == GOLD.Bob and data.inventory.size() == 1, "the server should refuse a wrong price or number")
	window.open_stall(place)
	await _wait(0.1)
	_check(window._list.get_child_count() == 3, "three things should be for sale")
	window.close()
	Net.buy_from_stall(place, "slime_gel", 3, 7)
	Net.buy_from_stall(place, "reinforced_sword", 1, 900)
	Net.buy_from_stall(place, "slime_gel", 7, 7)  # 9 gold left
	await _wait(0.5)
	_check(data.gold == 9 and data.item_qty("slime_gel") == 3, "Bob should pay 921 for three gels and the sword: %d gold, %d gels" % [data.gold, data.item_qty("slime_gel")])
	_check(data.upgrades == {"reinforced_sword": 3}, "the sword should keep its upgrades: %s" % data.upgrades)
	_check(Net.stalls[place].goods.size() == 2 and Net.stalls[place].goods.slime_gel.qty == 7, "the stall should have the rest: %s" % [Net.stalls[place].goods])

	# The server crashes: the stall, the sale and the goods are all still there.
	OS.kill(_processes[0])
	await _exit()
	_spawn("res://tests/net_server.tscn", "--stalls")
	await _wait(3.0)
	await _enter("Alice")
	data = GameManager.player_data
	hero = get_tree().get_first_node_in_group("player")
	_check(data.is_selling() and data.stall.goods.slime_gel.qty == 7, "the stall should survive a crash: %s" % [data.stall])
	_check(data.gold == GOLD.Alice + 20 + 855, "Alice should get 921 less 5%%, has %d" % data.gold)
	_check(data.stall.sold == [["Bob", "slime_gel", 3, 20], ["Bob", "reinforced_sword", 1, 855]], "and read who bought what: %s" % [data.stall.sold])
	_check(_world.get_node("StallWindow")._show == _world.get_node("StallWindow").Show.OWN, "her stall should be shown after the login")
	Net.close_stall()
	await _until(func() -> bool: return not data.is_selling(), 3.0)
	await _wait(0.3)
	_check(data.item_qty("slime_gel") == 7 and data.item_qty("small_potion") == 5 and data.stall.is_empty() and Net.stalls.is_empty(), "the rest should be back in the bag: %s" % [data.to_dict()])
	_check(_world.get_node("StallWindow")._show == _world.get_node("StallWindow").Show.REPORT, "what it brought should be shown")
	_world.get_node("StallWindow").close()
	spot = hero.global_position
	await _walk(hero, hero.global_position + Vector3(0, 0, 1))
	_check(hero.model.visible and hero.global_position.distance_to(spot) > 0.5, "she should be free again")

	# Time runs out while she is away.
	Net.open_stall("", [["small_potion", 4, 2]])
	await _until(data.is_selling, 3.0)
	_check(data.is_selling(), "she should open another")
	await _exit()
	OS.kill(_processes.back())
	await _wait(0.5)
	store.open(folder + "/server.db")
	var account: int = store.find("alice").id
	var saved := store.load_hero(account)
	saved.stall["until"] = 1000
	store.save_hero(account, saved)
	_check(_count(store, "sales") == 2, "both sales should be written down")
	store.close()
	_spawn("res://tests/net_server.tscn", "--stalls")
	await _wait(3.0)
	await _enter("Alice")
	data = GameManager.player_data
	_check(not data.is_selling() and data.item_qty("small_potion") == 5 and Net.stalls.is_empty(), "an old stall should close by itself: %s" % [data.stall])
	_check(_world.get_node("StallWindow")._show == _world.get_node("StallWindow").Show.REPORT, "and say so at the login")
	Net.open_stall("", [["small_potion", 1, 2]])
	await _until(data.is_selling, 3.0)
	place = data.stall.get("place", -1)
	await _exit()

	# The last thing sold closes the stall.
	await _enter("Bob")
	hero = get_tree().get_first_node_in_group("player")
	await _walk(hero, Stalls.position_of(place) + Vector3(0, 0, 1.6).rotated(Vector3.UP, Stalls.yaw_of(place)))
	Net.buy_from_stall(place, "small_potion", 1, 2)
	await _wait(0.5)
	_check(Net.stalls.is_empty() and GameManager.player_data.item_qty("small_potion") == 1, "an empty stall should close: %s" % [Net.stalls])
	await _exit()
	_finish()


func _check_rules() -> void:
	var spots := range(Stalls.count()).map(Stalls.position_of)
	for a in spots.size():
		_check(Stalls.on_plaza("ravenfall", spots[a]) and spots[a].distance_to(Player.WAKE_SPAWN * Vector3(1, 0, 1)) > 2.4, "place %d is in the way" % a)
		for b in a:
			_check(spots[a].distance_to(spots[b]) > 2.3, "places %d and %d are too close" % [a, b])
	_check(Stalls.income(100) == 95 and Stalls.income(1) == 1 and Stalls.income(7) == 7 and Stalls.income(10) == 9, "5% tax, rounded")
	var young := PlayerData.beginner("beginner_sword", {})
	young.add_item(PlayerData.find_item("slime_gel"))
	_check(Stalls.open(young, 0, "", [["slime_gel", 1, 4]]) != "" and not young.is_selling(), "no stalls below Lv. 10")


func _create(store: AccountStore, player_name: String, items: Dictionary) -> void:
	var salt := Crypto.new().generate_random_bytes(16)
	var account := store.create(player_name, salt, AccountStore.hash_password("correct horse", salt, AccountStore.ITERATIONS))
	var data := PlayerData.new()
	data.level = 30
	data.gold = GOLD[player_name]
	for id in items:
		data.add_item(PlayerData.find_item(id), items[id])
	data.equip_weapon(PlayerData.find_item("rusty_sword"))
	if data.has_item("reinforced_sword"):
		data.upgrades["reinforced_sword"] = 3
	store.save_hero(account, data.to_dict())


func _count(store: AccountStore, table: String) -> int:
	store._db.query("SELECT COUNT(*) AS n FROM %s;" % table)
	return store._db.query_result[0].n


func _enter(player_name: String) -> void:
	_check(await _join(player_name, "correct horse") == "", "%s should log in: %s" % [player_name, Net.last_error])
	_world = load("res://scenes/main.tscn").instantiate()
	add_child(_world)
	await _wait(0.5)


func _exit() -> void:
	Net.leave()
	_world.free()
	await _wait(0.5)


func _walk(hero: Player, to: Vector3) -> void:
	for i in 200:
		var step := Vector3(to.x - hero.global_position.x, 0, to.z - hero.global_position.z)
		if step.length() < 0.1:
			break
		hero.global_position += step.limit_length(0.25)
		await _wait(0.03)
	await _wait(0.2)
