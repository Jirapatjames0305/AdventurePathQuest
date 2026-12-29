extends Node
## Headless test for zones, offline: through the warp to the Crystal Caves,
## its monsters and chests, fainting there, and back through the warp.
## Run: Godot --headless res://tests/zone_test.tscn

var _ok := true


func _ready() -> void:
	await get_tree().process_frame
	get_tree().current_scene = null  # so zone changes don't free this test
	GameManager.goto_ravenfall()
	await _arrive("ravenfall")
	var hero := _hero()
	_check(hero.global_position.distance_to(Player.WAKE_SPAWN) < 1.0, "a game should start by the fountain")

	# Every warp leads somewhere safe: on the ground, clear of both warps.
	for zone in Zones.ALL:
		for warp in Zones.ALL[zone].warps:
			_check(Zones.ALL.has(warp.to) and Zones.warp_at(warp.to, warp.arrive).is_empty(), "the warp from %s is wrong" % zone)

	# Walk the last steps into the warp.
	hero.global_position = Vector3(265, 0.8, -92)
	await _wait(0.2)
	_check(GameManager.zone == "ravenfall", "standing beside a warp should do nothing")
	await _walk_to(hero, Vector3(268, 0, -92))
	await _arrive("caves")
	hero = _hero()
	var world := get_tree().current_scene
	_check(hero.global_position.distance_to(Vector3(1014, 1, 0)) < 1.0, "should arrive beside the warp, at %s" % hero.global_position)
	_check(not world.has_node("TownWall") and not world.has_node("ForestRegion") and not hero.in_town(), "the town should be gone")
	var monsters := get_tree().get_nodes_in_group("monster")
	_check(monsters.size() == 24, "24 monsters should live in the caves, not %d" % monsters.size())
	for monster: Monster in monsters:
		_check(monster.data.level >= 11 and monster.data.level <= 15, "%s has the wrong level" % monster.data.display_name)
		monster.set_physics_process(false)
	await _wait(1.0)
	_check(hero.global_position.y > 0.5 and hero.global_position.y < 1.2, "the caves need solid ground, hero at y %.2f" % hero.global_position.y)

	# Chests: the caves' own open once.
	var gold := GameManager.player_data.gold
	GameManager.act("chest", "crystal_vein")
	GameManager.act("chest", "crystal_vein")
	_check(GameManager.player_data.gold == gold + 120, "the crystal chest should pay 120 gold once")

	# Fainting leads home.
	hero.take_hit(9999)
	await _arrive("ravenfall")
	hero = _hero()
	_check(hero.global_position.distance_to(Player.WAKE_SPAWN) < 1.0 and not hero.fainted and GameManager.player_data.hp == 1, "a hero who faints in the caves should wake in town")

	# And the way back out of the caves.
	GameManager.goto_zone("caves", Vector3(1010, 1, 0))
	await _arrive("caves")
	await _walk_to(_hero(), Vector3(1006, 0, 0))
	await _arrive("ravenfall")
	_check(_hero().global_position.distance_to(Vector3(260, 1, -94)) < 1.5, "should come out in Blackwood")
	if _ok:
		print("[TEST] PASS — warps, the Crystal Caves and fainting there work")
	get_tree().quit(0 if _ok else 1)


func _hero() -> Player:
	return get_tree().current_scene.get_node("Player")


## Waits until the scene of a zone is up.
func _arrive(zone: String) -> void:
	var old := get_tree().current_scene
	var end := Time.get_ticks_msec() + 8000
	while (GameManager.zone != zone or get_tree().current_scene == old or get_tree().current_scene == null) and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	_check(GameManager.zone == zone, "should be in %s" % zone)
	await _wait(0.2)


func _walk_to(hero: Player, at: Vector3) -> void:
	var zone := GameManager.zone
	for i in 40:
		if GameManager.zone != zone:
			return
		var step := at - hero.global_position
		step.y = 0
		hero.global_position += step.limit_length(0.3)
		await get_tree().physics_frame


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
