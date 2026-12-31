extends "res://tests/zone_test.gd"
## Test for the rooms inside Ravenfall's buildings: through every door, to the one
## who works there, and out again; at the inn a conversation leads to a bed.
## Shares its helpers with zone_test.gd.
## Run: Godot --headless res://tests/rooms_test.tscn


func _ready() -> void:
	await get_tree().process_frame
	get_tree().current_scene = null  # so zone changes don't free this test
	GameManager.goto_ravenfall()
	await _arrive("ravenfall")
	var hero: Player
	GameManager.player_data.hp = 50
	for door in Zones.ALL.ravenfall.warps.filter(func(warp: Dictionary) -> bool: return warp.has("door")):
		hero = _hero()
		hero.global_position = door.at + Vector3(0, 0.8, 0) + (Zones.ALL[door.to].warps[0].arrive - door.at).normalized() * 2.0
		await _walk_to(hero, door.at)
		await _arrive(door.to)
		hero = _hero()
		await _wait(0.5)
		_check(hero.in_town() and hero.global_position.y > 0.5 and hero.global_position.y < 1.2, "the %s needs solid ground" % door.to)
		var npcs := get_tree().get_nodes_in_group("npc")
		_check(npcs.size() == 1, "one should work in the %s, not %d" % [door.to, npcs.size()])
		var near := _walkable_from(hero).keys().any(func(at: Vector2i) -> bool: return Vector2(at).distance_to(Vector2(npcs[0].global_position.x, npcs[0].global_position.z)) < 2.6)
		_check(near, "nobody can come near %s" % npcs[0].display_name)
		if door.to == "tavern":
			await _talk_for_bed(hero, npcs[0])
		await _walk_to(hero, Zones.ALL[door.to].warps[0].at)
		await _arrive("ravenfall")
		_check(Vector2(_hero().global_position.x - door.at.x, _hero().global_position.z - door.at.z).length() < 4.5, "should come out before the %s" % door.to)
	if _ok:
		print("[TEST] PASS — the rooms, their doors and a conversation work")
	get_tree().quit(0 if _ok else 1)


## F, F, F: hello, the whole line, and the first answer, which is a bed.
func _talk_for_bed(hero: Player, tilda: Npc) -> void:
	hero.global_position = tilda.global_position + Vector3(0, 0.8, 2.4)
	await _wait(0.1)
	var talk = get_tree().current_scene.get_node("NpcInteraction")
	await _press_f()
	_check(talk._talk.visible and Player.input_locked and not talk._dialog.visible, "F should begin a conversation")
	await _press_f()
	_check(talk._talk._answers.visible, "F should show the whole line and the answers")
	await _press_f()
	_check(talk._dialog.visible and not talk._talk.visible, "the first answer should open the inn's window")
	var bed: Button = talk._dialog_list.find_children("*", "Button", true, false)[0]
	bed.pressed.emit()
	_check(GameManager.player_data.hp == GameManager.player_data.max_hp, "a bed at the inn should bring back all HP")
	await _press_f()
	_check(not Player.input_locked and not talk.is_open(), "F should close the window")


func _press_f() -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = KEY_F
		event.pressed = pressed
		Input.parse_input_event(event)
		await _wait(0.05)
