extends Node
## Second player for net_test: joins, walks, fights, tries to cheat, leaves.
## With "-- --twice" it only tries to log in as player A, who is already playing.
## With "-- --maps" it leaves town after player A and joins their party outside.

var result_file := "user://test_bot_result.json"

func _ready() -> void:
	Net.failed.connect(func(reason: String) -> void:
		_report({"failed": reason})
		get_tree().quit())
	if "--twice" in OS.get_cmdline_user_args():
		Net.join_server("127.0.0.1:24599", "alice", "correct horse")
		return
	if "--maps" in OS.get_cmdline_user_args():
		await _walk_out_and_meet()
		return
	Net.join_server("127.0.0.1:24599", "บอท_2", "battery staple", true)
	await Net.logged_in
	Net.create_hero("beginner_sword", {"face": 1, "eyes": 2, "hair": 3, "hair_color": 4, "skin": 5})
	await Net.joined
	add_child(load("res://scenes/main.tscn").instantiate())
	var hero: Player = get_tree().get_first_node_in_group("player")
	var data := GameManager.player_data
	await _wait(0.5)
	Net.request("buy", "beginner_club")
	Net.request("equip", "beginner_club")
	await _wait(1.0)
	_key(KEY_D, true)
	await _wait(0.6)
	_key(KEY_D, false)
	await _wait(1.0)
	_key(KEY_A, true)
	await _wait(0.6)
	_key(KEY_A, false)
	# Finish off the treant player A has already hurt.
	_key(KEY_J, true)
	var end := Time.get_ticks_msec() + 12000
	while data.experience == 0 and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	_key(KEY_J, false)
	var result := {"exp": data.experience, "gold": data.gold}

	# Chat and a party with player A, who shares the next kill.
	Net.say("secret", true)  # not in a party yet: nobody may see this
	Net.say("  สวัสดี\n[b]A[/b]\u202e ", false)
	await Net.party_invited
	Net.party_do("accept")
	while data.experience == result.exp and Time.get_ticks_msec() < end + 10000:
		await get_tree().process_frame
	result["shared"] = {"exp": data.experience, "gold": data.gold}
	Net.say("ไปกันเลย", true)
	for i in 6:
		Net.say("spam", false)
	await _wait(0.5)
	Net.party_do("leave")

	# Cheats: a teleport, invented gold, things not owned, earned or in reach.
	hero.global_position = Vector3(270, 0.8, 60)
	data.gold = 99999
	Net.request("buy", "elixir")
	Net.request("equip", "reinforced_sword")
	Net.request("claim", "alpha_hunt")
	Net.request("chest", "bear_den")
	Net.request("nonsense", "../../secret")
	Net.request("accept", "wolf_cull")  # allowed; its answer brings the true state
	await _wait(0.8)
	result["cheated"] = {"gold": data.gold, "items": data.item_qty("elixir"), "armed": data.weapon_id() != "beginner_club", "chests": data.opened_chests.size(), "accepted": QuestManager.state("wolf_cull") == QuestManager.State.ACTIVE}

	# Struck down (see net_server.gd), then up by the fountain and walking again.
	Net.request("accept", "boar_trouble")
	await _wait(0.8)
	result["fainted"] = hero.fainted
	await _wait(2.0)
	result["woke"] = not hero.fainted and hero.global_position.distance_to(Player.WAKE_SPAWN) < 2.0 and data.hp == 1
	_key(KEY_S, true)
	await _wait(0.8)
	_key(KEY_S, false)
	await _wait(0.5)
	_report(result)
	get_tree().quit()


## Player A leaves town first. Reports who and what it saw at each point.
func _walk_out_and_meet() -> void:
	result_file = "user://test_maps_result.json"
	get_tree().set_deferred("current_scene", null)  # the server sends us to the gate
	Net.join_server("127.0.0.1:24598", "Carol", "battery staple", true)
	await Net.logged_in
	Net.create_hero("beginner_sword", {})
	await Net.joined
	var result := {}
	await _until(func() -> bool: return Net.players.size() == 1)
	result["town"] = _seen()
	await _until(func() -> bool: return Net.players.is_empty())
	await Net.party_invited
	Net.party_do("accept")
	await _until(func() -> bool: return Net.party.size() == 2)
	await _until(func() -> bool: return Net.party.is_empty())
	var hero: Player = get_tree().get_first_node_in_group("player")
	for i in 60:
		if hero.global_position.x > 67.0:
			break
		hero.global_position.x += 0.2
		await _wait(0.03)
	await _until(func() -> bool: return Net.monsters.size() > 0)
	await _wait(0.5)
	result["alone"] = _seen()
	Net.say("out", false)
	await Net.party_invited
	Net.party_do("accept")
	await _until(func() -> bool: return Net.players.size() == 1)
	await _wait(0.5)
	result["party"] = _seen()
	await _until(func() -> bool: return Net.party.is_empty())
	await _wait(1.0)
	result["after"] = _seen()
	_report(result)
	await _wait(1.0)
	Net.leave()
	get_tree().quit()


func _seen() -> Dictionary:
	return {"players": Net.players.size(), "monsters": Net.monsters.size(), "first": Net.monsters.keys().min()}


func _until(done: Callable) -> void:
	var end := Time.get_ticks_msec() + 15000
	while not done.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame


func _report(result: Dictionary) -> void:
	var file := FileAccess.open(result_file, FileAccess.WRITE)
	file.store_string(JSON.stringify(result))
	file.close()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _key(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = pressed
	Input.parse_input_event(event)
