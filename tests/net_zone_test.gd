extends "res://tests/net_test.gd"
## Test for channels, skills and warps online, with a server that has one place per
## channel and a second player. Shares its helpers with net_test.gd.
## Run: Godot --headless res://tests/net_zone_test.tscn


func _ready() -> void:
	result_file = "user://test_channel_result.json"
	folder = "user://test_server_small"
	address = "127.0.0.1:24598"
	summary = "channels, skills and warps work through the server"
	_clean()
	await get_tree().process_frame
	get_tree().current_scene = null  # so zone changes don't free this test
	_spawn("res://tests/net_server.tscn", "--small")
	await _until(func() -> bool: return FileAccess.file_exists(folder + "/server.crt"), 20.0)
	await _wait(1.0)
	_check(await _join("Alice", "correct horse", true) == "", "should create an account: " + Net.last_error)
	await _test_channels()
	await _test_skills()
	await _test_drops()
	await _test_warp()
	Net.leave()
	await _wait(1.0)
	await _test_mage()
	Net.leave()
	await _wait(1.0)
	await _test_archer()
	Net.leave()
	_finish()


## This server has one place per channel.
func _test_channels() -> void:
	_spawn("res://tests/net_bot.tscn", "--channel")
	await _until(func() -> bool: return FileAccess.file_exists(result_file), 10.0)
	await _wait(0.2)
	var carol: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(result_file))
	_check(carol.get("channel") == 2.0 and carol.get("players") == 0.0 and carol.get("monsters", 0) > 40, "the next player should get a channel of their own: %s" % carol)
	_check(Net.channel == 1 and Net.players.is_empty(), "players in another channel shouldn't be visible")
	Net.ask_channels()
	await _until(func() -> bool: return not Net.channels.is_empty(), 3.0)
	_check(Net.channels == [[1, 1], [2, 1]], "both channels should be listed: %s" % [Net.channels])
	Net.change_channel(2)
	await _wait(0.5)
	_check(Net.channel == 1, "a full channel should refuse")
	await _wait(4.0)
	Net.change_channel(2)
	await _until(func() -> bool: return Net.channel == 2 and get_tree().current_scene is Node3D, 5.0)
	_check(Net.channel == 2 and Net.monsters.size() > 40, "should move to channel 2 once it has room")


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
	await _tap(KEY_Q)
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
	await _tap(KEY_Q)
	await _wait(0.7)
	_check(Net.monsters[treant].hp == 100, "Sweep should do 20 damage, left %d HP" % Net.monsters[treant].hp)
	Net._swing.rpc_id(1, [treant], "sweep")
	Net._swing.rpc_id(1, [treant], "no such skill")
	Net._swing.rpc_id(1, [treant], "assassinate")  # another class's
	await _wait(0.4)
	_check(Net.monsters[treant].hp == 100, "the server should refuse a skill during its cooldown or of another class")
	await _tap(KEY_R)
	await _wait(1.0)
	_check(Net.monsters[treant].hp == 22, "Finisher should do 78 damage, left %d HP" % Net.monsters[treant].hp)
	# Dash from 7 m away.
	var hero: Player = get_tree().get_first_node_in_group("player")
	for i in 24:
		hero.global_position.x -= 0.2
		await _wait(0.03)
	await _tap(KEY_E)
	await _wait(0.8)
	_check(Net.monsters[treant].hp == 2, "Shoulder Charge should do 20 damage, left %d HP" % Net.monsters[treant].hp)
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
	await _tap(KEY_Q)
	await _wait(0.9)
	_check(gap > 7.0 and target.hp == hp - 26, "Fireball of class 2 should do 26 from %.1f m, did %d" % [gap, hp - target.hp])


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
