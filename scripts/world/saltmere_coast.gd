class_name SaltmereCoast
extends ForestRegion
## A bright sandy land with palms, wrecks and coral. Kept for later: it looks
## like a desert, so the sea's monsters moved to GreenwaterCoast and no warp
## leads here. Same building blocks as the forest. The models come from
## assets/source/make_coast.py.

const AREA := Rect2(2000, -80, 230, 160)
const COAST_CAMPS := [
	["sand_crab", Vector2(2040, -28), 5],
	["sand_crab", Vector2(2036, 50), 4],
	["drift_jelly", Vector2(2074, -38), 4],
	["barrel_hermit", Vector2(2078, 14), 4],
	["drift_jelly", Vector2(2076, 58), 3],
	["greedy_pelican", Vector2(2112, -34), 4],
	["barrel_hermit", Vector2(2116, 60), 4],
	["reef_turtle", Vector2(2120, 14), 4],
	["lantern_angler", Vector2(2154, -16), 4],
	["greedy_pelican", Vector2(2156, 36), 3],
	["old_walrus", Vector2(2186, 62), 4],
	["old_walrus", Vector2(2192, 10), 4],
	["lantern_angler", Vector2(2214, 40), 4],
	["kraken", Vector2(2198, -40), 1],
]
const COAST_TRAILS := [
	[Vector2(2006, 10), 0], [Vector2(2006, 10), 1], [Vector2(2006, 10), 3], [0, 2], [1, 4], [2, 5], [3, 7], [4, 6],
	[5, 8], [7, 8], [7, 9], [6, 9], [9, 10], [8, 11], [11, 12], [10, 12], [8, 13], [11, 13],
]
const COAST_CHESTS := [
	["crab_cove", Vector2(2040, -35), 150, ["greater_potion"], ""],
	["smugglers_camp", Vector2(2116, 67), 220, ["elixir"], ""],
	["walrus_rock", Vector2(2186, 69), 280, ["elixir"], ""],
	["kraken_hoard", Vector2(2212, -44), 500, ["elixir", "elixir"], "Kraken"],
]
## Big things to find: [model, position (x, z), yaw, radius of its collider].
const LANDMARKS := [
	["wreck_bow", Vector2(2170, -46), 0.9, 3.2],
	["wreck_stern", Vector2(2094, -52), 2.4, 2.8],
	["anchor_big", Vector2(2060, -4), 0.5, 0.9],
	["anchor_big", Vector2(2176, 26), 2.2, 0.9],
	["rowboat", Vector2(2024, -36), 0.6, 1.3],
	["rowboat", Vector2(2134, -42), 2.0, 1.3],
	["tent", Vector2(2106, 70), 0.4, 1.4],
	["crates", Vector2(2126, 70), 1.1, 1.2],
	["crates", Vector2(2014, 20), 0.2, 1.2],
	["crates", Vector2(2132, -13), 2.6, 1.2],
	["signpost_beach", Vector2(2015, 5), 0.8, 0.3],
	["signpost_beach", Vector2(2104, 34), 0.8, 0.3],
	["fence", Vector2(2100, 71), 0.2, 0.0],
]
const PALMS := ["palm_a", "palm_b", "palm_c"]
const BOULDERS := ["sea_rock_a", "sea_rock_b", "sea_rock_c"]
const CORALS := ["coral_a", "coral_b", "coral_c"]
const CLIFFS := ["cliff_a", "cliff_b", "cliff_c"]
const FRONDS := [Color(0.42, 0.72, 0.3), Color(0.52, 0.78, 0.32), Color(0.34, 0.65, 0.34)]
const STONES := [Color(0.72, 0.68, 0.64), Color(0.66, 0.66, 0.68), Color(0.78, 0.7, 0.6)]
const SANDSTONE := [Color(0.93, 0.76, 0.54), Color(0.9, 0.72, 0.5)]
const CORAL := [Color(1.0, 0.5, 0.55), Color(1.0, 0.75, 0.35), Color(0.75, 0.55, 1.0), Color(0.4, 0.85, 0.8)]
const GREENS := [Color(0.42, 0.6, 0.27), Color(0.52, 0.66, 0.3)]
const LAWN := Color(0.44, 0.52, 0.26)
const MEADOW := [Color(0.32, 0.46, 0.21), Color(0.4, 0.52, 0.24)]

var landmarks := LANDMARKS
## Model -> [transforms, colours], collected first and then drawn together.
var _models := {}


func _init() -> void:
	zone = "desert"
	bounds = AREA
	walkable = AREA.grow_individual(0, -8, 0, 0)  # a few steps into the sea
	camp_list = COAST_CAMPS
	trail_list = COAST_TRAILS
	chest_list = COAST_CHESTS
	lair = "kraken"
	lair_key = {}
	lair_guard = ""
	floor_colors = [Color(0.71, 0.57, 0.37), Color(0.73, 0.6, 0.41)]
	trail_color = Color(0.62, 0.47, 0.3)
	floor_texture = "sand"
	trail_texture = "sand"
	map_color = Color(0.86, 0.76, 0.54)


## Where the sea begins (z) at this x; shaders/sea.gdshader draws the same line.
static func shore(x: float) -> float:
	return -62.0 + 3.5 * sin(x * 0.075) + 2.0 * sin(x * 0.19 + 1.0) + 26.0 * exp(-pow((x - 2200.0) / 20.0, 2.0))


func _build_floor() -> void:
	super()
	var box := BoxShape3D.new()
	box.size = Vector3(bounds.size.x + 20, 1.0, bounds.size.y + 20)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = Vector3(bounds.get_center().x, -0.5, bounds.get_center().y)
	_body.add_child(shape)
	if Net.is_server:
		return
	var sea := ShaderMaterial.new()
	sea.shader = preload("res://shaders/sea.gdshader")
	sea.render_priority = -2  # under the boss's red marks and the outlines of texts
	_plane(Rect2(bounds.position.x - 70, -200, bounds.size.x + 140, 190), sea, 0.03)
	_plane(Rect2(bounds.position.x - 75, -205, bounds.size.x + 150, 360), GroundMaterial.create("sand", floor_colors[0], floor_colors[1]), 0.003)
	# Meadows above the cliffs.
	var meadow := GroundMaterial.create("grass", MEADOW[0], MEADOW[1])
	_plane(Rect2(bounds.position.x - 70, -56, 68, 206), meadow, 0.02)
	_plane(Rect2(bounds.end.x + 2, -56, 68, 206), meadow, 0.02)
	_plane(Rect2(bounds.position.x - 2, bounds.end.y + 2, bounds.size.x + 4, 68), meadow, 0.02)


func _plane(area: Rect2, material: Material, height: float) -> void:
	var plane := PlaneMesh.new()
	plane.size = area.size
	var piece := MeshInstance3D.new()
	piece.mesh = plane
	piece.material_override = material
	piece.position = Vector3(area.get_center().x, height, area.get_center().y)
	piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(piece)


## Metres from the sea, below 0 in it.
func _inland(p: Vector2) -> float:
	return p.y - shore(p.x)


## The sea counts as blocked, and so does the ground round a landmark.
func _blocked(p: Vector2, clearance: float) -> bool:
	if _inland(p) < 2.0 + clearance:
		return true
	for mark in landmarks:
		if p.distance_to(mark[1]) < mark[3] + 1.5 + clearance:
			return true
	return super(p, clearance)


## Groves of palms, boulders, landmarks, the cliffs round the land and coral in
## the shallows.
func _build_trees() -> void:
	for mark in LANDMARKS:
		var at := Vector3(mark[1].x, -0.9 if mark[0] == "wreck_bow" else 0.0, mark[1].y)
		_place(mark[0], at, mark[2], 1.0)
		if mark[3] > 0.0:
			_collider_cylinder(Vector3(at.x, 0, at.z), mark[3])
	var placed := {}  # see _crowded()
	var lawns: Array[Transform3D] = []
	for i in 260:
		var center := _random_point()
		if _blocked(center, 1.0) or lawns.any(func(lawn: Transform3D) -> bool: return Vector2(lawn.origin.x, lawn.origin.z).distance_to(center) < 13.0):
			continue
		if lawns.size() % 4 == 3:  # every fourth group is one of rocks
			for n in 4:
				var p := center + Vector2.from_angle(n * 2.2 + center.x) * (n * 1.7)
				var size := 1.5 - 0.25 * n
				if not _blocked(p, 1.0):
					_place(BOULDERS[_rng.randi() % 3], Vector3(p.x, 0, p.y), _rng.randf() * TAU, size, STONES)
					_collider_cylinder(Vector3(p.x, 0, p.y), 0.7 * size)
			lawns.append(Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(center.x, 0, center.y)))
			continue
		lawns.append(Transform3D(Basis().scaled(Vector3(_rng.randf_range(3.2, 4.2), 1, _rng.randf_range(3.0, 4.0))), Vector3(center.x, 0.0095, center.y)))
		for n in 7:
			_palm(center + Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(0.5, 5.0), placed)
		for n in 26:
			var p := center + Vector2.from_angle(_rng.randf() * TAU) * _rng.randf_range(0.5, 5.5)
			if not _blocked(p, -1.0):
				_place("beach_flowers" if n % 4 == 0 else "dune_grass", Vector3(p.x, 0, p.y), _rng.randf() * TAU, _rng.randf_range(0.8, 1.4), GREENS)
	for i in 160:
		_palm(_random_point(), placed)
	if not Net.is_server:
		var disc := CylinderMesh.new()
		disc.top_radius = 1.6
		disc.bottom_radius = 1.6
		disc.height = 0.002
		add_child(_multimesh(disc, GroundMaterial.create_disc("grass", LAWN, 1.6), lawns))
	_build_edges()
	for i in 130:
		var x := _rng.randf_range(bounds.position.x - 20, bounds.end.x + 20)
		var at := Vector3(x, 0, shore(x) - _rng.randf_range(2.5, 16.0))
		if at.z < walkable.position.y - 1.0:
			_place(BOULDERS[_rng.randi() % 3], at, _rng.randf() * TAU, _rng.randf_range(0.8, 1.8), STONES)
		elif i % 2 == 0 and Vector2(at.x, at.z).distance_to(_camp_point(COAST_CAMPS.size() - 1)) > 16.0:
			_place(CORALS[_rng.randi() % 3], at + Vector3.DOWN * 0.35, _rng.randf() * TAU, _rng.randf_range(0.6, 1.0), CORAL)


func _palm(p: Vector2, placed: Dictionary) -> void:
	if _blocked(p, 1.0) or _crowded(placed, p) or _in_the_way(p):
		return
	placed.get_or_add(Vector2i((p / 6.0).floor()), []).append(p)
	var at := Vector3(p.x, 0, p.y)
	_place(PALMS[_rng.randi() % 3], at, _rng.randf() * TAU, _rng.randf_range(0.8, 1.2), FRONDS)
	_collider_cylinder(at, 0.35)
	trees.append([at, TreeFactory.Kind.LEAFY])


## Whether a palm here would stand between the camera and a camp, a chest or a
## landmark: its crown hides the ground up to 12 m behind it.
func _in_the_way(p: Vector2) -> bool:
	for metres in [3.0, 6.0, 9.0, 12.0]:
		var hidden: Vector2 = p - Vector2.ONE.normalized() * metres
		for camp in camp_list:
			if hidden.distance_to(camp[1]) < CLEARING_RADIUS:
				return true
		for chest in chest_list:
			if hidden.distance_to(chest[1]) < 2.0:
				return true
		for mark in landmarks:
			if hidden.distance_to(mark[1]) < 2.0:
				return true
	return false


## The cliffs, low towards the camera, where they would cover the beach behind
## them, and the meadows beyond.
func _build_edges() -> void:
	var step := 4.2
	for i in int(bounds.size.x / step) + 2:
		_cliff(Vector3(bounds.position.x + i * step, 0, bounds.end.y + 1.5), PI, 0.4)
	for i in int((bounds.end.y + 58) / step) + 1:
		_cliff(Vector3(bounds.position.x - 1.5, 0, i * step - 58), PI / 2.0, 1.0)
		_cliff(Vector3(bounds.end.x + 1.5, 0, i * step - 58), -PI / 2.0, 0.4)
	for i in 15:  # along the sea
		_cliff(Vector3(bounds.position.x - 4 - i * step, 0, -57), PI, 1.0)
		_cliff(Vector3(bounds.end.x + 4 + i * step, 0, -57), PI, 0.6)
	# From here on _rng differs between server and game: no colliders after this.
	if Net.is_server:
		return
	var bushes: Array[Transform3D] = []
	var greens: Array[Color] = []
	for i in 1500:
		var p := Vector2(_rng.randf_range(bounds.position.x - 40, bounds.end.x + 40), _rng.randf_range(-50, bounds.end.y + 40))
		var out := maxf(maxf(bounds.position.x - p.x, p.x - bounds.end.x), p.y - bounds.end.y)
		if out < 5.0:
			continue
		var at := Vector3(p.x, 0, p.y)
		match i % 4:
			0:
				bushes.append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * _rng.randf_range(0.8, 1.6)), at))
				greens.append(GroundCover.BUSH[i % GroundCover.BUSH.size()])
			1:
				if out > (6.0 if p.x < bounds.position.x else 15.0):
					_place(PALMS[_rng.randi() % 3], at, _rng.randf() * TAU, _rng.randf_range(0.9, 1.3), FRONDS)
			_:
				_place("beach_flowers" if i % 8 == 2 else "dune_grass", at, _rng.randf() * TAU, _rng.randf_range(1.0, 1.6), GREENS)
	# The bush brings its own material, which _multimesh() would replace.
	var meadow := multimesh_of(GroundCover.bush(), bushes, greens)
	meadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(meadow)


## Sparse grass, and what the sea left behind along the shore.
func _build_undergrowth() -> void:
	for i in 500:
		var p := _random_point()
		if not _blocked(p, -1.5):
			_place("dune_grass", Vector3(p.x, 0, p.y), _rng.randf() * TAU, _rng.randf_range(0.8, 1.3), GREENS)
	for i in 260:
		var x := _rng.randf_range(bounds.position.x, bounds.end.x)
		var p := Vector2(x, shore(x) + _rng.randf_range(0.5, 14.0))
		if p.y < shore(x) + 2.0:
			_place("seaweed_pile", Vector3(p.x, 0, p.y), _rng.randf() * TAU, 1.0)
		elif not _blocked(p, -1.5):
			_place("driftwood" if i % 4 == 0 else "shells", Vector3(p.x, 0, p.y), _rng.randf() * TAU, _rng.randf_range(0.8, 1.3))
	_draw_models()


func _draw_models() -> void:
	if Net.is_server:
		return
	var paint := _foliage_material()
	var tint := _foliage_material()
	for model in _models:
		var white: Array[Color] = []
		white.resize(_models[model][0].size())
		white.fill(Color.WHITE)
		for part in [["paint", paint, white], ["tint", tint, _models[model][1]]]:
			var mesh := TreeFactory.model_mesh(model, part[0], "coast")
			if mesh:
				add_child(_multimesh(mesh, part[1], _models[model][0], part[2]))


## The ribs of a ship round the Kraken's cove.
func _build_lair_ring(center: Vector3) -> void:
	for i in 12:
		var a := TAU * i / 12.0
		_place("rib", center + Vector3(cos(a), 0, sin(a)) * 14.0, PI / 2.0 - a + PI, _rng.randf_range(0.8, 1.1))


func _cliff(at: Vector3, yaw: float, height: float) -> void:
	var size := _rng.randf_range(0.95, 1.2)
	at += Vector3(_rng.randf_range(-0.7, 0.7), 0, _rng.randf_range(-0.7, 0.7))
	_place(CLIFFS[_rng.randi() % 3], at, yaw + _rng.randf_range(-0.15, 0.15), size, SANDSTONE, height)


## `colors`: one of them is picked for the parts that take a colour.
func _place(model: String, at: Vector3, yaw: float, size: float, colors := [Color.WHITE], height := 1.0) -> void:
	if not _models.has(model):
		_models[model] = [[] as Array[Transform3D], [] as Array[Color]]
	_models[model][0].append(Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(size, size * height, size)), at))
	_models[model][1].append(colors[_rng.randi() % colors.size()])
