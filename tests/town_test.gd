extends Node
## Headless test for Ravenfall: no building stands on a street or in another,
## every townsperson and every building's door can be walked to, the menu holds no service, and the big
## map opens and zooms from the town out to the world.
## Run: Godot --headless res://tests/town_test.tscn

var _ok := true


func _ready() -> void:
	GameManager.player_data = PlayerData.new()
	var world: Node3D = load("res://scenes/main.tscn").instantiate()
	add_child(world)
	var hero: Player = world.get_node("Player")
	await get_tree().create_timer(0.5).timeout

	var plots := {}  # building name -> Rect2 of its colliders
	for house: Node3D in get_tree().get_nodes_in_group("house"):
		for shape: CollisionShape3D in house.find_children("*", "CollisionShape3D", true, false):
			var box: AABB = shape.global_transform * shape.shape.get_debug_mesh().get_aabb()
			var rect := Rect2(box.position.x, box.position.z, box.size.x, box.size.z)
			plots[house.name] = plots[house.name].merge(rect) if plots.has(house.name) else rect
	_check(plots.size() == TownLayout.LANDMARKS.size() + TownLayout.HOMES.size(), "every building should be there, got %d" % plots.size())
	for green in TownGreens.GREENS:
		plots[green] = TownGreens.GREENS[green].area
	for name in plots:
		var plot: Rect2 = plots[name]
		_check(TownWall.BOUNDS.encloses(plot), "%s stands in the wall" % name)
		for other in plots:
			_check(name == other or not plot.intersects(plots[other]), "%s stands in %s" % [name, other])
		for street in TownLayout.STREETS:
			for i in street[2].size() - 1:
				var from: Vector2 = street[2][i]
				var to: Vector2 = street[2][i + 1]
				var half: Vector2 = Vector2(0, street[1]) / 2.0 if from.y == to.y else Vector2(street[1], 0) / 2.0
				_check(not plot.grow(-0.8).intersects(Rect2(from, to - from).abs().grow_individual(half.x, half.y, half.x, half.y)), "%s stands on %s" % [name, street[0]])

	var reached := _walkable_from(hero)
	for npc: Npc in get_tree().get_nodes_in_group("npc"):
		var near := false
		for x in range(-2, 3):
			for z in range(-2, 3):
				near = near or reached.has(Vector2i(int(npc.global_position.x) + x, int(npc.global_position.z) + z))
		_check(near, "nobody can walk to %s" % npc.display_name)
	for warp in Zones.ALL.ravenfall.warps:
		if warp.has("door"):
			for spot: Vector3 in [warp.at, Zones.ALL[warp.to].warps[0].arrive]:
				_check(reached.has(Vector2i(roundi(spot.x), roundi(spot.z))), "the door to the %s is blocked at %s" % [warp.to, spot])
	for street in TownLayout.STREETS:
		for corner: Vector2 in street[2]:
			if TownWall.BOUNDS.grow(-1.0).has_point(corner):
				_check(reached.has(Vector2i(corner)), "%s is blocked at %s" % [street[0], corner])

	var menu = world.get_node("NavBar")
	_check(menu._buttons.keys() == ["bag", "skills", "minimap", "party", "settings", "menu"], "the menu should hold no service, got %s" % [menu._buttons.keys()])
	_check(not menu._row.visible, "the menu should start folded")
	menu._buttons["menu"].button_pressed = true
	_check(menu._row.visible, "the menu button should fold it out")

	var map = world.get_node("WorldMap")
	var rig = world.get_node("CameraRig")
	var zoom: float = rig._zoom_target
	await _tap(KEY_F12)
	_check(menu._settings.visible and Player.input_locked, "F12 should open the settings")
	await _tap(KEY_M)
	await _tap(KEY_F2)
	_check(not map._window.visible and not world.get_node("Inventory").is_open(), "only one window should be open at a time")
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	wheel.position = Vector2(20, 500)
	Input.parse_input_event(wheel)
	await get_tree().create_timer(0.1).timeout
	_check(rig._zoom_target == zoom, "the wheel should leave the camera alone behind a window")
	await _tap(KEY_ESCAPE)
	_check(not menu._settings.visible and not Player.input_locked, "Esc should close the settings")
	await _tap(KEY_M)
	_check(map._window.visible and Player.input_locked, "the map should open and hold the hero")
	await get_tree().process_frame
	for i in 60:
		map._zoom_by(-1, map._view.size / 2.0)
	_check(map._sheet == map.Sheet.WORLD, "zooming out should end at the world")
	for i in 60:
		map._zoom_by(1, map._view.size / 2.0)
	_check(map._sheet == map.Sheet.PLACE and map._zoom > 13.0, "zooming in should end in the town")
	map.toggle()
	_check(not Player.input_locked, "closing the map should free the hero")

	if _ok:
		print("[TEST] PASS — the town's plan, the menu and the big map work")
	get_tree().quit(0 if _ok else 1)


## Every whole metre of the town that the hero can walk to.
func _walkable_from(hero: Player) -> Dictionary:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = SphereShape3D.new()
	query.shape.radius = 0.4
	query.collision_mask = 1
	query.exclude = [hero.get_rid()]
	var space := hero.get_world_3d().direct_space_state
	var found := {Vector2i(int(hero.global_position.x), int(hero.global_position.z)): true}
	var open := found.keys()
	while not open.is_empty():
		var at: Vector2i = open.pop_back()
		for step in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			query.transform.origin = Vector3(at.x + step.x, 0.8, at.y + step.y)
			if TownWall.BOUNDS.has_point(at + step) and not found.has(at + step) and space.intersect_shape(query, 1).is_empty():
				found[at + step] = true
				open.append(at + step)
	return found


func _tap(keycode: Key) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.keycode = keycode
		event.physical_keycode = keycode
		event.pressed = pressed
		Input.parse_input_event(event)
		await get_tree().create_timer(0.05).timeout


func _check(condition: bool, message: String) -> void:
	if not condition:
		_ok = false
		push_error("[TEST] " + message)
