extends Node
## Test for online play with three real processes: this one is player A; it
## starts a server (net_server.gd) and a second player (net_bot.gd). They see
## each other, fight one treant and split its reward by damage. Player B tries
## to cheat, and player A's hero survives a server crash.
## Run: Godot --headless res://tests/net_test.tscn

## One value too high, one missing: both become the first choice.
const LOOK := {"face": 3, "eyes": 99, "hair": 5, "skin": 2}

var result_file := "user://test_bot_result.json"
var folder := "user://test_server"
var address := "127.0.0.1:24599"

var summary := "accounts, cheats and shared fights work through the server"

var _ok := true
var _processes: Array[int] = []


func _ready() -> void:
	_clean()
	await get_tree().process_frame
	get_tree().current_scene = null  # losing the server changes the scene
	_spawn("res://tests/net_server.tscn")
	await _until(func() -> bool: return FileAccess.file_exists(folder + "/server.crt"), 20.0)
	await _wait(1.0)
	_check(await _join("Al ice", "correct horse", true) != "", "a name with a space should be refused")
	_check(await _join("Alice", "short", true) != "", "a short password should be refused")
	_check(await _join("Alice", "correct horse") == "Wrong name or password", "an unknown account should be refused")
	_check(await _join("Alice", "correct horse", true) == "", "should create an account: " + Net.last_error)
	_check(Net.online and Net.players.is_empty(), "should join an empty server")
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var data := GameManager.player_data
	_check(data.look == {"face": 3, "eyes": 0, "hair": 5, "hair_color": 0, "skin": 2}, "the server should keep a valid look: %s" % data.look)
	_check(data.character_id == "beginner" and data.weapon_id() == "beginner_sword", "a new hero should be a beginner with the chosen weapon")
	Net.request("job", "mage")  # too early
	var chat := []
	Net.chatted.connect(func(channel: String, player_name: String, text: String) -> void:
		if channel != "system":
			chat.append([channel, player_name, text]))

	# Player A does 44 of the treant's 120 HP.
	await _wait(0.5)
	var treant := 0
	for id in Net.monsters:
		if Net.monsters[id].position.x < 50.0:
			treant = id
	_check(treant != 0 and Net.monsters.size() > 40, "the server's monsters should arrive, got %d" % Net.monsters.size())
	for i in 12:
		if not Net.monsters.has(treant) or Net.monsters[treant].hp <= 76:
			break
		await _tap(KEY_J)
		await _wait(0.8)
	_check(Net.monsters[treant].hp == 76, "four swings should leave 76 HP, not %d" % Net.monsters[treant].hp)
	await _until(func() -> bool: return data.hp < 100, 6.0)
	_check(data.hp < 100, "the server's monster should hurt the hero")

	# The same account can't play twice.
	_spawn("res://tests/net_bot.tscn", "--twice")
	await _until(func() -> bool: return FileAccess.file_exists(result_file), 10.0)
	await _wait(0.2)
	_check("already playing" in FileAccess.get_file_as_string(result_file), "a second login should be refused: " + FileAccess.get_file_as_string(result_file))
	DirAccess.remove_absolute(result_file)

	# Player B arrives, walks about and kills it.
	_spawn("res://tests/net_bot.tscn")
	await _until(func() -> bool: return Net.players.size() == 1, 10.0)
	_check(Net.players.size() == 1, "the second player should appear")
	if not _ok:
		_finish()
		return
	await _until(func() -> bool: return Net.players.values()[0].weapon != "beginner_sword", 5.0)
	var info: Dictionary = Net.players.values()[0]
	_check(info.weapon == "beginner_club", "B's new club should be visible: %s" % info.weapon)
	_check(info.look == {"face": 1, "eyes": 2, "hair": 3, "hair_color": 4, "skin": 5}, "B's look should arrive: %s" % [info.look])
	_check(info.name == "บอท_2" and info.character == "beginner", "name and hero should arrive: '%s' %s" % [info.name, info.character])
	await _wait(0.2)
	var view := world.get_node("RemotePlayers")
	_check(view.get_child_count() == 1, "the second player should be drawn")
	var remote: RemotePlayer = view.get_child(0)
	_check(remote._model.weapon == "beginner_club", "B should hold the club")
	var from := remote.global_position
	await _until(func() -> bool: return info.anim == "Running_A", 5.0)
	await _until(func() -> bool: return info.anim == "Idle", 5.0)
	await _wait(0.4)
	_check(remote.global_position.distance_to(from) > 2.0, "their walk should be visible")
	await _until(func() -> bool: return info.action_id > 0, 5.0)
	await _wait(0.1)
	_check(remote._model.action_id > 0, "their swing should be played")
	await _until(func() -> bool: return not Net.monsters.has(treant), 14.0)
	_check(not Net.monsters.has(treant), "the treant should die for everyone")
	await _wait(0.3)
	# 100 EXP and 18 gold; a Lv.1 hero is 7 levels below, so EXP is 80%.
	_check(data.experience == 29 and data.gold == 17, "A did 44 of 120: expected 29 EXP and 17 gold, got %d and %d" % [data.experience, data.gold])

	# B chats, joins A's party and kills another treant: both get half, plus 10% EXP.
	await _until(func() -> bool: return chat.size() > 0, 5.0)
	_check(chat == [["all", "บอท_2", "สวัสดี[b]A[/b]"]], "B's greeting should arrive cleaned, and only that: %s" % [chat])
	Net.party_do("invite", Net.players.keys()[0])
	await _until(func() -> bool: return data.experience != 29, 8.0)
	_check(data.experience == 73 and data.gold == 26, "a shared kill should add 44 EXP and 9 gold, got %d and %d" % [data.experience, data.gold])
	_check(Net.party.size() == 2 and Net.party[0].name == "Alice" and Net.party[1].name == "บอท_2", "the party should be known: %s" % [Net.party])
	await _until(func() -> bool: return Net.party.is_empty(), 5.0)
	_check(Net.party.is_empty(), "the party should end when B leaves it")
	_check(["party", "บอท_2", "ไปกันเลย"] in chat, "party chat should arrive: %s" % [chat])
	_check(chat.count(["all", "บอท_2", "spam"]) == 2, "spam should be stopped after five messages: %s" % [chat])
	await _until(func() -> bool: return info.anim == "Death_A", 5.0)
	_check(info.anim == "Death_A", "B's faint should be visible")
	_check(info.position.x < 60.0, "the server should ignore a teleport, x = %.0f" % info.position.x)
	await _until(func() -> bool: return Net.players.is_empty(), 10.0)
	_check(Net.players.is_empty(), "they should disappear on leaving")
	_check(info.position.distance_to(Player.WAKE_SPAWN) > 2.0 and info.position.distance_to(Player.WAKE_SPAWN) < 12.0, "B should walk on from the fountain, at %s" % info.position)
	var bot: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(result_file))
	_check(bot.get("exp") == 51.0 and bot.get("gold") == 16.0, "B did 76 of 120: expected 51 EXP and 16 gold, got %s" % bot)
	_check(bot.get("shared") == {"exp": 95.0, "gold": 25.0}, "B should get the same share: %s" % bot)
	_check(bot.get("cheated") == {"gold": 25.0, "items": 0.0, "armed": false, "chests": 0.0, "accepted": true}, "cheats should change nothing: %s" % bot)
	_check(bot.get("fainted") == true and bot.get("woke") == true, "B should faint and wake: %s" % bot)

	# A shops, then the server crashes: back to the start screen with the reason.
	GameManager.act("buy", "small_potion")
	await _until(func() -> bool: return data.has_item("small_potion"), 3.0)
	_check(data.item_qty("small_potion") == 1, "A should be able to buy a potion")
	_check(data.character_id == "beginner", "no job at level 1")
	var before := data.to_dict()
	OS.kill(_processes[0])
	Net.multiplayer.multiplayer_peer.get_peer(1).set_timeout(0, 500, 1000)
	await _until(func() -> bool: return get_tree().current_scene != null, 8.0)
	_check(not Net.online and get_tree().current_scene != null and "Lost" in get_tree().current_scene._online_status.text, "losing the server should lead to the start screen")
	world.free()

	# Progress is on the server, not here.
	GameManager.player_data = PlayerData.new()
	_spawn("res://tests/net_server.tscn")
	await _wait(3.0)
	_check(await _join("Alice", "wrong horse") == "Wrong name or password", "a wrong password should be refused")
	_check(await _join("ALICE", "correct horse") == "", "should log in again: " + Net.last_error)
	var after := GameManager.player_data.to_dict()
	before.erase("hp")  # saved when a player leaves, so lost in a crash
	after.erase("hp")
	_check(after == before, "the hero should survive a restart:\n%s\n%s" % [before, after])
	_check(Net.hunted.is_empty(), "nothing hunted without a target")
	Net.leave()
	await _wait(1.0)
	await _test_screens()

	# An hour away, set to hunt wolves: an eighth of a level.
	var store := AccountStore.new()
	store.open(folder + "/server.db")
	var account: int = store.find("alice").id
	var hero := store.load_hero(account)
	hero.hunting = "Forest Wolf"
	hero.kills["Forest Wolf"] = 20
	store.save_hero(account, hero)
	store._db.query("UPDATE heroes SET updated = updated - 3600;")
	store.close()
	_check(await _join("Alice", "correct horse") == "", "should log in after an hour: " + Net.last_error)
	var hunted: Dictionary = Net.hunted
	_check(hunted.get("exp") == 12 and hunted.get("gold") == 2 and hunted.get("seconds", 0) >= 3600, "an hour's hunt should bring 12 EXP and 2 gold: %s" % hunted)
	var home := GameManager.player_data
	_check(home.level == 1 and home.experience == 85 and home.gold == before.gold + 2, "the hunt should be paid: Lv.%d, %d EXP, %d gold" % [home.level, home.experience, home.gold])
	Net.leave()
	await _wait(1.0)
	_check(await _join("Alice", "correct horse") == "", "should log in once more: " + Net.last_error)
	_check(Net.hunted.is_empty() and GameManager.player_data.gold == before.gold + 2, "the same hour must not be paid twice: %s" % Net.hunted)
	Net.leave()
	_check(not "correct horse" in FileAccess.get_file_as_bytes(folder + "/server.db").get_string_from_ascii(), "no plain password in the database")
	_finish()


## The start screen: a new account goes on to create a hero, a known one sees its own.
func _test_screens() -> void:
	var start: Node3D = load("res://scenes/ui/character_select.tscn").instantiate()
	add_child(start)
	Net.joined.disconnect(start._on_joined)
	start._address_field.text = address
	for player_name in ["Dora", "Alice"]:
		start._name_field.text = player_name
		start._password_field.text = "correct horse"
		start._on_online_pressed(player_name == "Dora")
		await _until(func() -> bool: return not start._busy, 10.0)
		_check(start._step == (start.Step.CREATE if player_name == "Dora" else start.Step.HERO), "%s should come to the right screen: %s" % [player_name, start._online_status.text])
		_check(not Net.online, "nobody should be in the world before pressing the button")
		if player_name == "Alice":
			_check(start._models.size() == 1 and start._models[0].look == GameManager.player_data.look, "Alice should see her own hero")
			break
		start._on_back_pressed()
		await _wait(0.5)
	start._on_enter_pressed()
	await _until(func() -> bool: return Net.online, 5.0)
	_check(Net.online and GameManager.player_data.weapon_id() == "beginner_sword", "Alice should enter with her hero")
	Net.leave()
	start.free()
	await _wait(1.0)


## Returns the reason it failed, or "".
func _join(player_name: String, password: String, create := false) -> String:
	var got := []
	var heard := func(hero: Dictionary) -> void: got.append(hero)
	Net.logged_in.connect(heard)
	Net.join_server(address, player_name, password, create)
	await _until(func() -> bool: return got.size() > 0 or Net.last_error != "", 15.0)
	Net.logged_in.disconnect(heard)
	if got:
		_check(got[0].is_empty() == create, "only a new account should have no hero: %s" % [got[0]])
		if create:
			Net.play()  # nothing to play yet
			Net.create_hero("rusty_sword", {})  # not for beginners
			Net.create_hero("beginner_sword", LOOK)
		else:
			Net.create_hero("beginner_knife", {})  # there is one already
			Net.play()
		await _until(func() -> bool: return Net.online or Net.last_error != "", 5.0)
	return "" if Net.online else Net.last_error + ("" if Net.last_error != "" else "no answer")


func _clean() -> void:
	if FileAccess.file_exists(result_file):
		DirAccess.remove_absolute(result_file)
	if not DirAccess.dir_exists_absolute(folder):
		return
	for file in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder + "/" + file)
	DirAccess.remove_absolute(folder)


func _spawn(scene: String, arg := "") -> void:
	_processes.append(OS.create_process(OS.get_executable_path(), PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), scene, "--", arg])))


func _tap(code: Key) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)
		await _wait(0.05)


func _finish() -> void:
	for id in _processes:
		if OS.is_process_running(id):
			OS.kill(id)
	_clean()
	if _ok:
		print("[TEST] PASS — " + summary)
	get_tree().quit(0 if _ok else 1)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(done: Callable, limit: float) -> void:
	var end := Time.get_ticks_msec() + int(limit * 1000)
	while not done.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
