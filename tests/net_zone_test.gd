extends "res://tests/net_test.gd"
## Test for towns, everyone's own maps, skills and warps online, with a second
## player. Shares its helpers with net_test.gd.
## Run: Godot --headless res://tests/net_zone_test.tscn


func _ready() -> void:
	result_file = "user://test_maps_result.json"
	folder = "user://test_server_small"
	address = "127.0.0.1:24598"
	summary = "towns, own maps, skills and warps work through the server"
	_clean()
	await get_tree().process_frame
	get_tree().current_scene = null  # so zone changes don't free this test
	_spawn("res://tests/net_server.tscn", "--small")
	await _until(func() -> bool: return FileAccess.file_exists(folder + "/server.crt"), 20.0)
	await _wait(1.0)
	_check(await _join("Alice", "correct horse", true) == "", "should create an account: " + Net.last_error)
	await _test_maps()
	await _test_skills()
	await _test_drops()
	await _test_warp()
	await _test_magic_shop()
	Net.leave()
	GameManager.goto_ravenfall()
	await _wait(1.0)
	await _test_mage()
	Net.leave()
	await _wait(1.0)
	await _test_archer()
	Net.leave()
	_finish()


## Everyone meets in town. Outside each hero has a map of their own, unless they
## are in a party.
func _test_maps() -> void:
	await _until(func() -> bool: return get_tree().current_scene is Node3D, 5.0)
	_spawn("res://tests/net_bot.tscn", "--maps")
	await _until(func() -> bool: return Net.players.size() == 1, 15.0)
	_check(Net.players.size() == 1 and Net.monsters.is_empty(), "two players should meet in town, without monsters: %d, %d" % [Net.players.size(), Net.monsters.size()])
	if not _ok:
		return
	await _wait(1.0)
	var carol: int = Net.players.keys()[0]
	var world := get_tree().current_scene
	var hero: Player = get_tree().get_first_node_in_group("player")
	var out := []
	Net.chatted.connect(func(_channel: String, _name: String, text: String) -> void: out.append(text))
	for i in 60:
		if hero.global_position.x > 67.0:
			break
		hero.global_position.x += 0.2
		await _wait(0.03)
	await _until(func() -> bool: return Net.monsters.size() > 0, 3.0)
	_check(Net.players.is_empty() and Net.monsters.size() == 48, "outside a hero should be alone with the monsters: %d, %d" % [Net.players.size(), Net.monsters.size()])
	_check(get_tree().current_scene == world and hero.global_position.x > 65.0, "walking through the gate should not load anything")
	# Carol is still in town: a party that ends there takes nothing from Alice.
	var mine: int = Net.monsters.keys().min()
	Net.party_do("invite", carol)
	await _until(func() -> bool: return Net.party.size() == 2, 5.0)
	_check(Net.party.size() == 2 and Net.players.is_empty(), "Carol should join from town")
	await _wait(0.5)
	Net.party_do("leave")
	await _until(func() -> bool: return Net.party.is_empty(), 3.0)
	await _wait(0.5)
	_check(Net.monsters.size() == 48 and Net.monsters.keys().min() == mine, "a leader alone outside should keep the map after leaving the party")
	await _until(func() -> bool: return "out" in out, 10.0)
	_check(Net.players.is_empty(), "another hero outside should not be visible")
	Net.party_do("invite", carol)
	await _until(func() -> bool: return Net.players.size() == 1, 5.0)
	await _wait(0.5)
	_check(Net.players.has(carol) and Net.monsters.keys().min() == mine, "a party member should come into the leader's map")
	_check(get_tree().get_nodes_in_group("monster").size() == 48, "48 monsters should be drawn, not %d" % get_tree().get_nodes_in_group("monster").size())
	await _wait(1.5)  # Carol looks round
	Net.party_do("leave")
	await _until(func() -> bool: return Net.players.is_empty(), 3.0)
	await _wait(1.0)
	_check(Net.players.is_empty() and Net.monsters.size() == 48 and Net.monsters.keys().min() != mine, "without the party the map is another one")
	_check(get_tree().get_nodes_in_group("monster").size() == 48, "the other map's monsters should be gone")
	await _until(func() -> bool: return FileAccess.file_exists(result_file), 10.0)
	await _wait(0.2)
	var seen: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(result_file))
	_check(seen.town.players == 1.0 and seen.town.monsters == 0.0, "Carol should meet Alice in town: %s" % seen)
	_check(seen.alone.players == 0.0 and seen.alone.monsters == 48.0 and int(seen.alone.first) != mine, "Carol should have a map of her own: %s" % seen)
	_check(seen.party.players == 1.0 and int(seen.party.first) == mine, "Carol should be in Alice's map: %s" % seen)
	_check(seen.after.players == 0.0 and int(seen.after.first) == mine, "who leads next should keep the map: %s" % seen)
	Net.leave()
	await _wait(1.0)
	_check(await _join("Alice", "correct horse") == "", "should log in again: " + Net.last_error)
	GameManager.goto_ravenfall()
	await _wait(0.5)


func _test_skills() -> void:
	await _wait(0.5)
	Net.request("accept", "wolf_cull")  # level 30 and a treant, see net_server.gd
	await _wait(0.4)
	var treant := 0
	for id in Net.monsters:
		if Net.monsters[id].position.x < 50.0:
			treant = id
	_check(treant != 0, "the treant should appear")
	# The key still refuses: this client doesn't know about level 30 yet.
	await _tap(KEY_1)
	await _wait(0.6)
	_check(Net.monsters[treant].hp == 120, "a locked skill should do nothing")
	Net.request("job", "beginner")  # not a job
	Net.request("job", "knight")
	Net.request("job", "mage")  # only once
	await _wait(0.4)
	var data := GameManager.player_data
	_check(data.character_id == "knight" and data.equipped_weapon().id == "rusty_sword" and data.item_qty("rusty_sword") == 1, "should become a Knight, once: %s" % data.character_id)
	Net.request("equip", "beginner_sword")
	await _wait(0.4)
	_check(data.equipped_weapon().id == "rusty_sword", "a Knight can't take up the beginner's sword again")
	await _tap(KEY_1)
	await _wait(0.7)
	_check(Net.monsters[treant].hp == 98, "Sword Flurry should do 22 damage, left %d HP" % Net.monsters[treant].hp)
	Net._swing.rpc_id(1, [treant], "flurry")
	Net._swing.rpc_id(1, [treant], "finisher")  # takes a greatsword
	Net._swing.rpc_id(1, [treant], "no such skill")
	Net._swing.rpc_id(1, [treant], "assassinate")  # another class's
	await _wait(0.4)
	_check(Net.monsters[treant].hp == 98, "the server should refuse a skill during its cooldown, of another weapon or of another class")
	await _tap(KEY_5)
	await _wait(1.0)
	_check(Net.monsters[treant].hp == 36, "Sword Storm should do 62 damage, left %d HP" % Net.monsters[treant].hp)
	# Dash from 7 m away.
	var hero: Player = get_tree().get_first_node_in_group("player")
	for i in 24:
		hero.global_position.x -= 0.2
		await _wait(0.03)
	await _tap(KEY_3)
	await _wait(0.8)
	_check(Net.monsters[treant].hp == 16, "Shoulder Charge should do 20 damage, left %d HP" % Net.monsters[treant].hp)
	var hp := GameManager.player_data.hp
	Net.request("accept", "boar_trouble")  # struck for 20, see net_server.gd
	await _wait(0.5)
	_check(GameManager.player_data.hp == hp - 10, "the server should halve damage after a Shoulder Charge, took %d" % (hp - GameManager.player_data.hp))


## Finishes the treant and sells what it drops.
func _test_drops() -> void:
	var data := GameManager.player_data
	for i in 8:
		if data.has_item("treant_bark"):
			break
		await _tap(KEY_J)
		await _wait(0.8)
	_check(data.item_qty("treant_bark") == 1, "the treant should drop its bark, bag: %s" % [data.inventory.keys()])
	# The smith: materials and gold for +1 come from net_server.gd, for +2 not.
	Net.request("upgrade", "")
	Net.request("upgrade", "")
	await _wait(0.5)
	_check(data.upgrades == {"rusty_sword": 1} and not data.has_item("slime_gel") and data.attack_power() == data.power + 38, "the smith should upgrade once: %s" % [data.upgrades])
	var gold := data.gold
	Net.request("sell", "elixir")
	Net.request("sell", "treant_bark")
	Net.request("sell", "treant_bark")
	await _wait(0.5)
	_check(data.gold == gold + 24 and not data.has_item("treant_bark"), "the bark should sell once for 24 gold, got %d" % (data.gold - gold))


## The server serves a hero only beside the one they ask, and Elowen is in her shop.
func _test_magic_shop() -> void:
	var data := GameManager.player_data
	var gold := data.gold
	Net.request("buy", "greater_potion")
	await _wait(0.4)
	_check(gold >= 30 and data.gold == gold and not data.has_item("greater_potion"), "nobody should sell potions across the town")
	await _stride(Vector3(39.55, 0, 2))
	await _stride(Zones.ALL.ravenfall.warps.filter(func(warp: Dictionary) -> bool: return warp.to == "magic")[0].at)
	await _wait(1.0)
	_check(Net.zone == "magic" and Net.monsters.is_empty(), "the door should lead into the shop: %s" % Net.zone)
	_check(get_tree().current_scene.has_node("SkillWindow"), "the skills should open there too")
	await _stride(Vector3(4400, 0, -1.2))
	Net.request("accept", "wolf_cull")
	Net.request("buy", "greater_potion")
	await _wait(0.4)
	_check(data.item_qty("greater_potion") == 1 and data.gold < gold, "Elowen should sell a potion at her counter")
	await _stride(Vector3(4400, 0, 5.3))
	await _wait(1.0)
	_check(Net.zone == "ravenfall", "the way out should lead back into town: %s" % Net.zone)


func _stride(to: Vector3) -> void:
	var hero: Player = get_tree().get_first_node_in_group("player")
	var start := Net.zone
	for i in 300:
		if Net.zone != start:
			return
		var step := Vector3(to.x - hero.global_position.x, 0, to.z - hero.global_position.z)
		if step.length() < 0.1:
			return
		hero.global_position += step.limit_length(0.2)
		await _wait(0.03)


## A second account: hits from further away than any Knight.
func _test_mage() -> void:
	var target := await _stand_off("Merlin", "mage")
	var hero: Player = get_tree().get_first_node_in_group("player")
	var hp := target.hp
	var gap := hero.global_position.distance_to(target.global_position)
	Net.request("claim", "trial_2")  # nothing to claim yet
	Net.request("accept", "trial_2")  # passed at once, see net_server.gd
	await _wait(0.4)
	_check(GameManager.player_data.rank == 1, "the trial should only count once it is claimed")
	Net.request("claim", "trial_2")
	await _wait(0.4)
	_check(GameManager.player_data.rank == 2 and hero.model.rank == 2, "the Mage should be a Runeweaver now")
	var marks := []  # the target itself stands still, so it doesn't burn down
	var on_event := func(_id: int, event: String, value: Variant) -> void:
		if event == "afflict":
			marks.append(value)
	Net.monster_event.connect(on_event)
	await _tap(KEY_1)
	await _wait(0.9)
	var left := target.hp  # before the burn
	var data := GameManager.player_data
	var points := data.skill_points()
	Net.request("skill", "fireball,fireball_wide,fireball")  # the second isn't open yet: the rest waits
	Net.request("skill", "sweep")  # a Knight's
	await _wait(0.7)
	Net.monster_event.disconnect(on_event)
	_check(marks == [["burn", 3.0]], "the server should tell of the burn: %s" % [marks])
	_check(data.skills == {"fireball": 1} and data.skill_points() == points - 1, "the server should raise Fireball only: %s, %d points" % [data.skills, data.skill_points()])
	_check(gap > 7.0 and left == hp - 26, "Fireball of class 2 should do 26 from %.1f m, did %d" % [gap, hp - left])


## A normal shot hits from there too, but the server allows it only one target.
func _test_archer() -> void:
	var target := await _stand_off("Robin", "archer")
	var hp := target.hp
	await _tap(KEY_J)
	await _wait(0.9)
	_check(target.hp == hp - 11, "a shot should do 11 from afar, did %d" % (hp - target.hp))
	var other := 0
	for id in Net.monsters:
		if id != target.net_id:
			other = id
	Net._swing.rpc_id(1, [target.net_id, other], "")
	await _wait(0.4)
	_check(target.hp == hp - 22 and Net.monsters[other].hp == load(Net.monsters[other].enemy).max_hp, "a shot should hit one monster, the first")


## A new hero of this class, 7.5 m from a monster that stands still.
func _stand_off(player_name: String, character: String) -> Monster:
	_check(await _join(player_name, "correct horse", true) == "", "should create a %s: %s" % [character, Net.last_error])
	await _wait(1.0)
	Net.request("accept", "wolf_cull")
	await _wait(0.4)
	Net.request("job", character)
	await _wait(0.4)
	_check(GameManager.player_data.weapon_id() == CharacterModel.info(character).weapon, "the %s should get their own weapon" % character)
	var hero: Player = get_tree().get_first_node_in_group("player")
	var target := Player.nearest_monster(hero, 50.0)
	_check(target != null, "the %s should see a monster" % character)
	for i in 60:
		var gap: Vector3 = hero.global_position - target.global_position
		if gap.length() > 7.5:
			break
		hero.global_position.z += 0.2  # the fountain is to the west
		await _wait(0.03)
	return target


func _test_warp() -> void:
	await _wait(0.5)
	Net.request("accept", "alpha_hunt")  # puts us near the warp, see net_server.gd
	await _until(func() -> bool: return GameManager.spawn.x > 200.0, 3.0)
	await _wait(1.0)
	var hero: Player = get_tree().get_first_node_in_group("player")
	var seen := {}
	Net.monster_event.connect(func(_id: int, event: String, _value: Variant) -> void: seen[event] = true)
	for i in 60:
		if Net.zone == "caves":
			break
		hero.global_position += (Vector3(268, hero.global_position.y, -92) - hero.global_position).limit_length(0.2)
		await _wait(0.03)
	await _wait(0.8)
	hero = get_tree().get_first_node_in_group("player")
	var full := GameManager.player_data.hp
	_check(Net.zone == "caves" and hero.global_position.x > 1000.0 and Net.monsters.size() == 24, "the warp should lead to the caves: %s, %d monsters" % [Net.zone, Net.monsters.size()])
	_check(get_tree().get_nodes_in_group("monster").size() == 24, "the caves' monsters should be drawn")
	# The test server put the Crystal Golem 6.5 m away: its crystals reach.
	await _until(func() -> bool: return seen.has("erupt"), 2.5)
	await _wait(0.2)
	_check(seen.has("spikes") and seen.has("erupt"), "the golem's crystals should be shown, saw %s" % [seen.keys()])
	_check(GameManager.player_data.hp == full - 27, "the crystals should do 27 damage, did %d" % (full - GameManager.player_data.hp))
	await _until(func() -> bool: return Net.zone == "ravenfall", 8.0)
	await _wait(0.8)
	hero = get_tree().get_first_node_in_group("player")
	_check(Net.zone == "ravenfall" and not hero.fainted and hero.global_position.distance_to(Player.WAKE_SPAWN) < 2.0, "fainting in the caves should lead home")
