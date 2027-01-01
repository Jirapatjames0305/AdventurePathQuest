class_name GreenwaterCoast
extends SaltmereCoast
## The third zone, for heroes of about level 16–30: green meadows and groves on
## a mainland and four islands in a turquoise sea, joined by boardwalks, reached
## where the road from Ravenfall ends. The monsters of the sea live along its
## beaches. Models: assets/source/make_green_coast.py and make_coast.py.

const LAND := Rect2(3000, -90, 235, 180)
## The land: circles [x, z, radius] that flow into each other.
const CIRCLES := [
	[2980, -28, 50], [2980, 28, 50], [3028, 0, 40], [3036, -50, 25], [3038, 50, 27], [3060, -26, 21], [3062, 28, 23],  # mainland
	[3110, -52, 20], [3126, -46, 17], [3142, -38, 20],  # lighthouse island
	[3124, 8, 20], [3148, 26, 21], [3110, 44, 20], [3130, 32, 20],  # lotus island
	[3182, 60, 21], [3212, 40, 20], [3190, 12, 20], [3198, 38, 20],  # walrus island
	[3198, -20, 19], [3178, -38, 10], [3219, -38, 10],  # the Kraken's cove
]
## Water inside the land: [x, z, radius].
const LAGOONS := [[3034, -20, 9], [3128, 27, 7.5]]
## On the waterline, so that a camp is half beach and half shallows.
const SHORE_CAMPS := [
	["sand_crab", Vector2(3038, -69), 5],
	["sand_crab", Vector2(3042, 73), 4],
	["drift_jelly", Vector2(3075, -36), 4],
	["barrel_hermit", Vector2(3045, -17), 4],
	["drift_jelly", Vector2(3078, 39), 3],
	["greedy_pelican", Vector2(3102, -65), 4],
	["barrel_hermit", Vector2(3102, 59), 4],
	["reef_turtle", Vector2(3116, -7), 4],
	["lantern_angler", Vector2(3157, -44), 4],
	["greedy_pelican", Vector2(3157, 12), 3],
	["old_walrus", Vector2(3183, 76), 4],
	["old_walrus", Vector2(3206, 6), 4],
	["lantern_angler", Vector2(3226, 45), 4],
	["kraken", Vector2(3198, -46), 1],
]
const SHORE_TRAILS := [
	[Vector2(3006, 10), 0], [Vector2(3006, 10), 1], [Vector2(3006, 10), Vector2(3060, 6)], [3, Vector2(3060, 6)], [3, 2], [Vector2(3060, 6), 4],
	[1, 4], [2, 5], [Vector2(3060, 6), 7], [4, 6], [5, 8], [8, 7], [7, 9], [6, 9], [9, 11], [9, 10], [10, 12], [11, 12], [8, 13], [11, 13],
	[Vector2(3012, -58), 0],
]
const SHORE_CHESTS := [
	["crab_cove", Vector2(3038, -61.5), 150, ["greater_potion"], ""],
	["smugglers_camp", Vector2(3102, 51.5), 220, ["elixir"], ""],
	["walrus_rock", Vector2(3183, 68.5), 280, ["elixir"], ""],
	["kraken_hoard", Vector2(3214, -35), 500, ["elixir", "elixir"], "Kraken"],
]
const SIGHTS := [
	["lighthouse", Vector2(3127, -66), 0.8, 2.4],
	["stilt_hut", Vector2(3020, -67), 0.8, 2.5],
	["stilt_hut", Vector2(3134, 48), 0.8, 2.5],
	["stilt_hut", Vector2(3202, 58), 0.8, 2.5],
	["net_rack", Vector2(3028, -70), 0.5, 1.2],
	["net_rack", Vector2(3140, 44), 1.0, 1.2],
	["rowboat", Vector2(3020, -76), 0.6, 1.3],
	["rowboat", Vector2(3098, 36), 2.0, 1.3],
	["crates", Vector2(3118, 58), 1.1, 1.2],
	["crates", Vector2(3014, 20), 0.2, 1.2],
	["anchor_big", Vector2(3176, -28), 0.5, 0.9],
	["signpost_beach", Vector2(3015, 5), 0.8, 0.3],
	["signpost_beach", Vector2(3136, 14), 0.8, 0.3],
	["wreck_bow", Vector2(3222, -54), 0.9, 3.2],
]
## Scenery out at sea: [position (x, z), yaw].
const ARCHES := [[Vector2(3078, -84), 0.5], [Vector2(3170, -66), 0.9], [Vector2(3088, 78), 0.7], [Vector2(3162, -2), 0.8]]
## On the signpost where the trails part.
const ADVICE := "East and west: Lv. 16\nSouth, over the bridge: Lv. 24"
## Where the jetty's platform lies; its boardwalk comes from the south.
const JETTY := Vector2(3012, -92)
## Wading further out than this isn't possible, but in the Kraken's cove.
const WADE := 4.0
const COVE := 16.0
## No boardwalk starts nearer to a camp than this: its railings would split it.
const CAMP_ROOM := 5.0
const PLANK := 4.0
const SAND := [Color(0.7, 0.61, 0.45), Color(0.74, 0.65, 0.49)]
const CHALK := [Color(0.9, 0.91, 0.9), Color(0.82, 0.85, 0.86)]
const PEBBLES := [Color(0.72, 0.75, 0.78), Color(0.8, 0.82, 0.82), Color(0.64, 0.68, 0.72)]
const HYDRANGEAS := [Color(0.6, 0.68, 1.0), Color(1.0, 0.68, 0.82), Color(0.8, 0.62, 1.0), Color(1.0, 1.0, 1.0)]
const CELL := 2.0  # metres between two values of _map

var _area := LAND.grow(70.0)
var _map: Image
var _bridges := []  # [from, to] each


func _init() -> void:
	zone = "coast"
	bounds = LAND
	walkable = LAND.grow_individual(0, 8, 0, 4)
	camp_list = SHORE_CAMPS
	trail_list = SHORE_TRAILS
	chest_list = SHORE_CHESTS
	landmarks = SIGHTS
	lair = "kraken"
	lair_key = {}
	lair_guard = ""
	floor_colors = [Color(0.33, 0.53, 0.22), Color(0.42, 0.62, 0.28)]
	trail_color = Color(0.68, 0.57, 0.4)
	trail_texture = "sand"
	trail_curve = 0.0  # boardwalks are straight
	_survey()


## Works out for every place how far it is from the sea.
func _survey() -> void:
	var wobble := FastNoiseLite.new()
	wobble.seed = SEED
	wobble.frequency = 0.05
	_map = Image.create(int(_area.size.x / CELL), int(_area.size.y / CELL), false, Image.FORMAT_RF)
	for iy in _map.get_height():
		for ix in _map.get_width():
			var p := _area.position + (Vector2(ix, iy) + Vector2.ONE * 0.5) * CELL
			var inland := -40.0
			for circle in CIRCLES:
				var d: float = circle[2] - p.distance_to(Vector2(circle[0], circle[1]))
				if d > inland - 8.0:  # a soft maximum, so that circles flow together
					var h := maxf(8.0 - absf(d - inland), 0.0) / 8.0
					inland = maxf(d, inland) + h * h * 2.0
			inland += wobble.get_noise_2dv(p) * 5.0
			for lagoon in LAGOONS:
				inland = minf(inland, p.distance_to(Vector2(lagoon[0], lagoon[1])) - lagoon[2] + wobble.get_noise_2dv(p * 2.0) * 1.5)
			_map.set_pixel(ix, iy, Color(inland, 0, 0))


func _inland(p: Vector2) -> float:
	var at := (p - _area.position) / CELL - Vector2.ONE * 0.5
	var i := Vector2i(at.floor()).clamp(Vector2i.ZERO, _map.get_size() - Vector2i(2, 2))
	var t := (at - Vector2(i)).clampf(0.0, 1.0)
	return lerpf(lerpf(_map.get_pixel(i.x, i.y).r, _map.get_pixel(i.x + 1, i.y).r, t.x),
			lerpf(_map.get_pixel(i.x, i.y + 1).r, _map.get_pixel(i.x + 1, i.y + 1).r, t.x), t.y)


func _is_water(p: Vector2) -> bool:
	return _inland(p) < 0.5


## For the minimap: [outline in world XZ, whether it's a lagoon] each.
func outlines() -> Array:
	var found := []
	for water in [false, true]:
		var bits := BitMap.new()
		bits.create(_map.get_size())
		for iy in _map.get_height():
			for ix in _map.get_width():
				var p := _area.position + Vector2(ix, iy) * CELL
				var here := _map.get_pixel(ix, iy).r > 0.0
				if water:
					here = not here and LAGOONS.any(func(lagoon: Array) -> bool: return p.distance_to(Vector2(lagoon[0], lagoon[1])) < lagoon[2] + 4.0)
				bits.set_bit(ix, iy, here)
		for polygon in bits.opaque_to_polygons(Rect2i(Vector2i.ZERO, _map.get_size()), 0.8):
			found.append([PackedVector2Array(Array(polygon).map(func(p: Vector2) -> Vector2: return _area.position + p * CELL)), water])
	return found


# --- Ground and water ---

func _build_floor() -> void:
	var box := BoxShape3D.new()
	box.size = Vector3(walkable.size.x + 20, 1.0, walkable.size.y + 20)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = Vector3(walkable.get_center().x, -0.5, walkable.get_center().y)
	_body.add_child(shape)
	if Net.is_server:
		return
	var texture := ImageTexture.create_from_image(_map)
	var area := Vector4(_area.position.x, _area.position.y, _area.size.x, _area.size.y)
	var grass := GroundMaterial.create("grass", floor_colors[0], floor_colors[1])
	grass.set_shader_parameter("land_edge", 3.2)
	var sea := ShaderMaterial.new()
	sea.shader = preload("res://shaders/sea.gdshader")
	sea.set_shader_parameter("mapped", true)
	sea.render_priority = -2  # under the boss's red marks and the outlines of texts
	for material in [grass, sea]:
		material.set_shader_parameter("land_map", texture)
		material.set_shader_parameter("land_area", area)
	_plane(_area, GroundMaterial.create("sand", SAND[0], SAND[1]), 0.003)
	_plane(_area, grass, 0.006)
	_plane(_area, sea, 0.03)


## The trails, with a boardwalk wherever one crosses water, and the jetty.
func _build_trails() -> void:
	super()
	for trail in trails:
		var length: float = trail[0].distance_to(trail[1])
		var along: Vector2 = (trail[1] - trail[0]) / length
		var wet := []
		var deep := 0
		for step in int(length):
			var p: Vector2 = trail[0] + along * step
			if _inland(p) < 1.0 and not _near_camp(p):
				wet.append(step)
				deep += int(_inland(p) < 0.0)
		if deep < 6:  # only wet feet
			continue
		_bridge(trail[0] + along * (wet[0] + wet[-1]) / 2.0, along, ceili((wet[-1] - wet[0] + 1) / PLANK))
	_bridge(JETTY + Vector2(0, 2.0 + 3.0 * PLANK), Vector2.DOWN, 6)
	_bridges.append([JETTY + Vector2(0, 2), JETTY + Vector2(0, -2)])
	_place("jetty_end", Vector3(JETTY.x, 0, JETTY.y), PI, 1.0)
	_rail(JETTY + Vector2(-1.9, 0), Vector2.DOWN, 4.0)
	_rail(JETTY + Vector2(1.9, 0), Vector2.DOWN, 4.0)
	_rail(JETTY + Vector2(0, -1.9), Vector2.RIGHT, 4.0)
	_collider_cylinder(Vector3(JETTY.x + 1.1, 0, JETTY.y - 1.2), 0.7)  # post and rope
	_block_deep_water()


## In the lair the hero wades.
func _near_camp(p: Vector2) -> bool:
	return SHORE_CAMPS.any(func(camp: Array) -> bool: return p.distance_to(camp[1]) < (COVE + 4.0 if camp[0] == lair else CAMP_ROOM))


func _bridge(center: Vector2, along: Vector2, pieces: int) -> void:
	var half := along * pieces * PLANK / 2.0
	_bridges.append([center - half, center + half])
	for i in pieces:
		var p := center - half + along * PLANK * (i + 0.5)
		_place("boardwalk", Vector3(p.x, 0, p.y), atan2(along.x, along.y), 1.0)
	for side in [-1.35, 1.35]:
		_rail(center + along.orthogonal() * side, along, pieces * PLANK)


func _rail(center: Vector2, along: Vector2, length: float) -> void:
	_wall(center, Vector3(0.2, 3.0, length), atan2(along.x, along.y))


func _wall(center: Vector2, size: Vector3, yaw := 0.0) -> void:
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = Vector3(center.x, 1.5, center.y)
	shape.rotation.y = yaw
	_body.add_child(shape)


## Invisible walls where the water gets deep, but not across a boardwalk.
func _block_deep_water() -> void:
	var cove := _camp_point(SHORE_CAMPS.size() - 1)
	for iz in int(walkable.size.y / 2.0):
		var run := 0
		for ix in int(walkable.size.x / 2.0) + 1:
			var p := walkable.position + Vector2(ix, iz) * 2.0 + Vector2.ONE
			var inland := _inland(p)
			var to_cove := p.distance_to(cove)
			var deep := inland < -WADE and inland > -WADE - 5.0 and to_cove > COVE or inland < -WADE and to_cove > COVE and to_cove < COVE + 5.0
			if deep and ix < int(walkable.size.x / 2.0) and not _on_bridge(p, 2.9):
				run += 1
			elif run > 0:
				_wall(Vector2(p.x - 1.0 - run, p.y), Vector3(run * 2.0, 3.0, 2.0))
				run = 0


func _on_bridge(p: Vector2, reach: float) -> bool:
	return _bridges.any(func(bridge: Array) -> bool: return p.distance_to(Geometry2D.get_closest_point_to_segment(p, bridge[0], bridge[1])) < reach)


func _blocked(p: Vector2, clearance: float) -> bool:
	return _on_bridge(p, 3.0 + clearance) or super(p, clearance)


## Not on a boardwalk's railing or in deep water, but nearer the camp's middle.
func _spawn(enemy: EnemyData, at: Vector3, yaw: float, is_boss := false) -> Monster:
	var p := Vector2(at.x, at.z)
	var middle := p
	for camp in SHORE_CAMPS:
		if p.distance_to(camp[1]) < CLEARING_RADIUS:
			middle = camp[1]
	while not is_boss and p.distance_to(middle) > 0.5 and (_on_bridge(p, 2.5) or _inland(p) < -2.5):
		p = p.move_toward(middle, 0.5)
	return super(enemy, Vector3(p.x, at.y, p.y), yaw, is_boss)


# --- Plants and scenery ---

func _build_trees() -> void:
	for mark in landmarks:
		_place(mark[0], Vector3(mark[1].x, -0.9 if mark[0] == "wreck_bow" else 0.0, mark[1].y), mark[2], 1.0)
		_collider_cylinder(Vector3(mark[1].x, 0, mark[1].y), mark[3])
	var advice := Label3D.new()
	advice.text = ADVICE
	advice.font_size = 36
	advice.pixel_size = 0.012
	advice.outline_size = 14
	advice.modulate = Color(1.0, 0.92, 0.75)
	advice.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	advice.position = Vector3(3015, 3.4, 5)
	add_child(advice)
	var groves := FastNoiseLite.new()
	groves.seed = SEED
	groves.frequency = 0.035
	var placed := {}  # see _crowded()
	var crowns := {}  # model -> [transforms, colours]
	for i in 2600:
		var p := _random_point()
		var inland := _inland(p)
		if inland < 6.5:
			if inland > 2.0 and i % 5 == 0:
				_palm(p, placed)
			continue
		if groves.get_noise_2dv(p) < -0.02 or _blocked(p, 1.0) or _crowded(placed, p) or _in_the_way(p):
			continue
		placed.get_or_add(Vector2i((p / 6.0).floor()), []).append(p)
		var at := Vector3(p.x, 0, p.y)
		var size := _rng.randf_range(0.8, 1.25)
		_leafy(crowns, at, size)
		_collider_cylinder(at, 0.35 * size)
		trees.append([at, TreeFactory.Kind.LEAFY])
	for i in 90:
		var p := _random_point()
		if not _blocked(p, 0.5) and not _crowded(placed, p):
			var size := _rng.randf_range(0.6, 1.3)
			_place(BOULDERS[_rng.randi() % 3], Vector3(p.x, 0, p.y), _rng.randf() * TAU, size, PEBBLES)
			_collider_cylinder(Vector3(p.x, 0, p.y), 0.7 * size)
	for i in 34:
		_cliff(Vector3(bounds.position.x - 1.5, 0, i * 4.2 - 70), PI / 2.0, 1.0)
	# No colliders from here on: _rng differs between server and game.
	if Net.is_server:
		return
	for i in 260:  # the hills behind the cliffs
		var p := Vector2(_rng.randf_range(bounds.position.x - 45, bounds.position.x - 7), _rng.randf_range(-75, 75))
		if _inland(p) > 4.0 and not _crowded(placed, p):
			placed.get_or_add(Vector2i((p / 6.0).floor()), []).append(p)
			_leafy(crowns, Vector3(p.x, 0, p.y), _rng.randf_range(0.9, 1.4))
	for model in crowns:
		var bark := _foliage_material(TRUNK * TreeFactory.TRUNK_BRIGHT)
		bark.set_shader_parameter("use_instance_color", true)  # the model's own shading
		add_child(_multimesh(TreeFactory.model_mesh(model, "trunk"), bark, crowns[model][0]))
		add_child(_multimesh(TreeFactory.model_mesh(model, "crown"), _foliage_material(), crowns[model][0], crowns[model][1]))


func _leafy(crowns: Dictionary, at: Vector3, size: float) -> void:
	var model := TreeFactory.leafy_model(at)
	if not crowns.has(model):
		crowns[model] = [[] as Array[Transform3D], [] as Array[Color]]
	crowns[model][0].append(Transform3D(Basis(Vector3.UP, at.x * 7.0).scaled(Vector3.ONE * size), at))
	crowns[model][1].append(TreeFactory.LEAVES[_rng.randi() % TreeFactory.LEAVES.size()] * TreeFactory.CROWN_BRIGHT)


## The cliffs are of pale rock here.
func _cliff(at: Vector3, yaw: float, height: float) -> void:
	_place(CLIFFS[_rng.randi() % 3], at + Vector3(_rng.randf_range(-0.7, 0.7), 0, 0), yaw + _rng.randf_range(-0.15, 0.15), _rng.randf_range(0.95, 1.2), CHALK, height)


## Lawn and flowers, reeds and lotus at the water, finds on the beach, rocks and
## arches out at sea.
func _build_undergrowth() -> void:
	if Net.is_server:
		return
	for i in 6000:
		var p := _area.position + Vector2(_rng.randf(), _rng.randf()) * _area.size
		var inland := _inland(p)
		var at := Vector3(p.x, 0, p.y)
		var yaw := _rng.randf() * TAU
		var size := _rng.randf_range(0.8, 1.25)
		if inland < -16.0:
			if i % 40 == 0:
				_place(BOULDERS[_rng.randi() % 3], at, yaw, size * 1.4, PEBBLES)
		elif inland > 4.5:
			if i % 5 == 0 and not _blocked(p, 0.5):
				_place("hydrangea", at, yaw, size, [HYDRANGEAS[int(absf(p.x * 0.05) + absf(p.y * 0.07)) % HYDRANGEAS.size()]])
		elif inland > 1.0:
			if i % 3 == 0 and not _blocked(p, -2.0):
				_place(["shells", "dune_grass", "driftwood", "beach_flowers"][i / 3 % 4], at, yaw, size, GREENS)
		elif not _on_bridge(p, 2.5) and not _blocked_by_camp(p):
			if inland > -1.6 and sin(p.x * 0.21) + sin(p.y * 0.17) > 0.3:
				_place("reeds", at, yaw, size)
			elif inland < -1.8 and inland > -7.0 and sin(p.x * 0.13 + 1.0) + sin(p.y * 0.11) > 0.5:
				_place("lilies", at, yaw, size)
	for arch in ARCHES:
		_place("sea_arch", Vector3(arch[0].x, 0, arch[0].y), arch[1], 1.0, CHALK)
	var cover := GroundCover.new()
	cover.lawn = true
	add_child(cover)
	cover.grow(bounds.grow_individual(40, 0, 0, 0), _is_bare)
	_draw_models()


func _blocked_by_camp(p: Vector2) -> bool:
	return camp_list.any(func(camp: Array) -> bool: return p.distance_to(camp[1]) < CLEARING_RADIUS + (6.0 if camp[0] == lair else 0.0))


func _is_bare(p: Vector2, radius: float) -> bool:
	if _inland(p) < 4.6 + radius:
		return true
	return landmarks.any(func(mark: Array) -> bool: return p.distance_to(mark[1]) < mark[3] + radius) or super(p, radius)
