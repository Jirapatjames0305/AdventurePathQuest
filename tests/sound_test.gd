extends Node
## Headless test for sound: every sound the game asks for exists, and the music
## follows the hero.
## Run: Godot --headless res://tests/sound_test.tscn

var _ok := true


func _ready() -> void:
	_check_files()
	# Sound only looks once this is the running scene, as in the game.
	await get_tree().process_frame
	Sound._follow()
	_playing("start screen", "town", "")

	GameManager.player_data.kills = {"Forest Wolf": 3, "Wild Boar": 2}  # opens the boss's lair
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	await _wait(0.2)
	Sound._follow()
	_playing("town", "town", "")
	_check(get_viewport().get_audio_listener_3d() != null, "nobody listens in the world")

	hero.global_position = Vector3(100, 0.8, 0)
	Sound._follow()
	_playing("forest", "forest", "forest")

	var bosses := get_tree().get_nodes_in_group("monster").filter(func(monster: Monster) -> bool: return monster.boss)
	_check(bosses.size() == 1, "no boss to fight")
	var boss: Monster = bosses[0]
	boss.set_physics_process(false)
	hero.set_physics_process(false)
	hero.global_position = boss.global_position + Vector3(6, 0.8, 0)
	Sound._follow()
	_playing("near a boss nobody fights", "forest", "forest")
	boss.take_hit(1, hero)
	Sound._follow()
	_playing("boss fight", "boss", "")
	boss.take_hit(boss.hp, hero)
	_playing("boss defeated", "victory", "")
	Sound._victory_until = 0

	# Only as often as is useful, and not from far away.
	var here: Vector3 = get_viewport().get_audio_listener_3d().global_position
	for i in 5:
		Sound.play_at("bear_die", here)
	_check(_heard("bear_die") == 1, "five sounds at once should be heard as one")
	Sound.play_at("boar_die", Vector3(-500, 0, 0))
	_check(_heard("boar_die") == 0, "a sound 500 m away was played")

	var results := [["rest", ""], ["accept", "wolf_cull"], ["buy", "small_potion"]]
	GameManager.player_data.gold = 1000
	for request in results:
		_check(GameManager.perform(request[0], request[1]).get("sound", "") != "", "%s is silent" % request[0])

	world.free()
	for place in [["caves", Vector3(1014, 1, 0)], ["coast", Vector3(3014, 1, 10)]]:
		GameManager.zone = place[0]
		GameManager.spawn = place[1]
		world = load("res://scenes/main.tscn").instantiate()
		add_child(world)
		await _wait(0.2)
		Sound._follow()
		_playing(place[0], place[0], place[0])
		world.free()

	print("[TEST] %s" % ("PASS — every sound exists and the music follows the hero" if _ok else "FAIL"))
	get_tree().quit(0 if _ok else 1)


## Every literal name in the scripts, plus those put together from parts.
func _check_files() -> void:
	var names := CharacterModel.ACTION_SOUNDS.values()
	var literal := RegEx.create_from_string("Sound\\.play(?:_at)?\\(([^)\\n]*)|\"sound\": ([^}\\n]*)")
	var quoted := RegEx.create_from_string("\"([a-z_]+)\"")
	for folder in DirAccess.get_directories_at("res://scripts"):
		for file in DirAccess.get_files_at("res://scripts/" + folder):
			if not file.ends_with(".gd"):
				continue
			for call in literal.search_all(FileAccess.get_file_as_string("res://scripts/%s/%s" % [folder, file])):
				for word in quoted.search_all(call.get_string(1) + call.get_string(2)):
					if not word.get_string(1).begins_with("_"):
						names.append(word.get_string(1))
	for file in DirAccess.get_files_at("res://data/enemies"):
		var monster := Monster.create(load("res://data/enemies/" + file.trim_suffix(".remap")))
		names.append(monster._voice() + "_attack")
		names.append(monster._voice() + "_die")
		monster.free()
	_check(names.size() > 50, "only %d sounds found in the scripts" % names.size())
	for sound: String in names:
		for take in range(1, Sound.TAKES.get(sound, 1) + 1):
			var path := "res://audio/sfx/%s.ogg" % ("%s_%d" % [sound, take] if Sound.TAKES.has(sound) else sound)
			_check(ResourceLoader.exists(path), "missing " + path)
	for track in Sound.TRACKS.values():
		_check(ResourceLoader.exists("res://audio/music/%s.ogg" % track[0]), "missing music " + track[0])
		_check(track[1] == "" or ResourceLoader.exists("res://audio/ambience/%s.ogg" % track[1]), "missing ambience " + track[1])
		for path in ["res://audio/music/%s.ogg" % track[0], "res://audio/ambience/%s.ogg" % track[1]]:
			if track[0] != "victory" and ResourceLoader.exists(path):
				_check(load(path).loop, path + " should start over at its end")


## How many players have this sound right now.
func _heard(sound: String) -> int:
	return Sound.get_children().filter(func(node: Node) -> bool:
		return "stream" in node and node.stream.resource_path.ends_with(sound + ".ogg")).size()


func _playing(place: String, music: String, ambience: String) -> void:
	_check(Sound._tracks == {"music": music, "ambience": ambience}, "%s plays %s" % [place, Sound._tracks])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(condition: bool, message: String) -> void:
	if not condition:
		_ok = false
		push_error(message)
		print("[TEST] FAILED: " + message)
