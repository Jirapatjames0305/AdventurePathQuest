class_name CrystalCaves
extends ForestRegion
## The second zone, for heroes of about level 11–15: a dark cavern of glowing
## crystals, reached by the warp deep in Blackwood. Same building blocks as the
## forest, with pillars and crystals instead of trees. The models come from
## assets/source/make_caves.py.

const AREA := Rect2(1000, -60, 150, 120)
const CAVE_CAMPS := [
	["crystal_slime", Vector2(1036, -28), 5],
	["cave_bat", Vector2(1040, 30), 4],
	["crystal_beetle", Vector2(1078, -4), 4],
	["crystal_slime", Vector2(1076, -44), 4],
	["cave_spider", Vector2(1096, 36), 4],
	["crystal_bear", Vector2(1128, -20), 2],
	["crystal_golem", Vector2(1131, 30), 1],
]
const CAVE_TRAILS := [[Vector2(1006, 0), 0], [Vector2(1006, 0), 1], [Vector2(1006, 0), 2], [0, 3], [1, 4], [2, 5], [4, 5], [4, 6], [5, 6]]
const CAVE_CHESTS := [
	["crystal_vein", Vector2(1076, -51), 120, ["greater_potion"], ""],
	["crystal_den", Vector2(1134, -20), 180, ["elixir"], ""],
	["golem_hoard", Vector2(1139, 30), 300, ["elixir"], "Crystal Golem"],
]
const CRYSTALS := [Color(0.35, 0.75, 1.0), Color(0.7, 0.45, 1.0), Color(0.35, 1.0, 0.8)]
const ROCKS := [Color(0.53, 0.51, 0.63), Color(0.5, 0.5, 0.61), Color(0.56, 0.52, 0.63)]
const PILLARS := ["pillar_a", "pillar_b", "pillar_c", "pillar_d", "pillar_b"]
const WALLS := ["wall_a", "wall_b", "wall_c"]
const RUBBLE := ["rubble_a", "rubble_b"]
const CLUSTERS := ["crystals_a", "crystals_b"]
## Where daylight falls through the roof (x, z). Beside the trails, so that no
## fight takes place in it.
const SHAFTS := [Vector2(1024, 15), Vector2(1052, -4), Vector2(1058, -40), Vector2(1060, 16), Vector2(1088, 16), Vector2(1106, -36), Vector2(1112, 10), Vector2(1144, 15)]
const DARK := Color(0.04, 0.04, 0.07)
const DAYLIGHT := Color(0.78, 0.9, 1.0)

## Model -> [transforms, colours], collected first and then drawn together.
var _rocks := {}
var _shards := {}


func _init() -> void:
	zone = "caves"
	bounds = AREA
	walkable = AREA
	camp_list = CAVE_CAMPS
	trail_list = CAVE_TRAILS
	chest_list = CAVE_CHESTS
	lair = "crystal_golem"
	lair_key = {}
	lair_guard = ""
	floor_colors = [Color(0.21, 0.21, 0.26), Color(0.29, 0.28, 0.35)]
	trail_color = Color(0.42, 0.39, 0.42)
	floor_texture = "cave_floor"
	trail_texture = "cave_floor"
	map_color = Color(0.24, 0.23, 0.33)


## The town's ground doesn't reach here, so the caves have their own.
func _build_floor() -> void:
	super()
	var box := BoxShape3D.new()
	box.size = Vector3(bounds.size.x + 20, 1.0, bounds.size.y + 20)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = Vector3(bounds.get_center().x, -0.5, bounds.get_center().y)
	_body.add_child(shape)
	# Darkness behind the cave walls.
	var dark := StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.albedo_color = DARK
	var inner := bounds.grow(2.5)
	var outer := bounds.grow(60.0)
	for strip in [Rect2(outer.position, Vector2(outer.size.x, 57.5)), Rect2(outer.position.x, inner.end.y, outer.size.x, 57.5),
			Rect2(outer.position.x, inner.position.y, 57.5, inner.size.y), Rect2(inner.end.x, inner.position.y, 57.5, inner.size.y)]:
		var plane := PlaneMesh.new()
		plane.size = strip.size
		var cover := MeshInstance3D.new()
		cover.mesh = plane
		cover.material_override = dark
		cover.position = Vector3(strip.get_center().x, 0.02, strip.get_center().y)
		add_child(cover)


## Rock pillars, big crystals and the cavern's edge.
func _build_trees() -> void:
	var placed := {}  # see _crowded()
	for i in 480:
		var p := _random_point()
		if _blocked(p, 1.0) or _crowded(placed, p):
			continue
		placed.get_or_add(Vector2i((p / 6.0).floor()), []).append(p)
		var at := Vector3(p.x, 0, p.y)
		var size := _rng.randf_range(0.7, 1.4)
		if i % 3 > 0:
			_rock(PILLARS, at, Vector3.ONE * size)
			if i % 2 == 0:
				_rock(RUBBLE, at + Vector3(_rng.randf_range(-1, 1), 0, _rng.randf_range(-1, 1)) * 1.8, Vector3.ONE * size)
		else:
			_crystal(CLUSTERS, at, size)
		_collider_cylinder(at, 0.7 * size)
	# The edge hides the invisible walls. It is low towards the camera, where it
	# would cover the cave behind it.
	var step := 3.6
	for i in int(bounds.size.x / step) + 1:
		_edge(Vector3(bounds.position.x + i * step, 0, bounds.position.y - 1.5), 0.0, 1.0)
		_edge(Vector3(bounds.position.x + i * step, 0, bounds.end.y + 1.5), PI, 0.4)
	for i in int(bounds.size.y / step) + 1:
		_edge(Vector3(bounds.position.x - 1.5, 0, bounds.position.y + i * step), PI / 2.0, 1.0)
		_edge(Vector3(bounds.end.x + 1.5, 0, bounds.position.y + i * step), -PI / 2.0, 0.4)


## Small crystals and loose stones; then everything is drawn.
func _build_undergrowth() -> void:
	for i in 460:
		var p := _random_point()
		if _blocked(p, -1.0):
			continue
		var at := Vector3(p.x, 0, p.y)
		if i % 3 == 0:
			_crystal(["sprout"], at, _rng.randf_range(0.5, 0.95))
		else:
			_rock(RUBBLE, at, Vector3.ONE * _rng.randf_range(0.6, 1.3))
	if Net.is_server:
		return
	var stone := _foliage_material()
	for model in _rocks:
		add_child(_multimesh(TreeFactory.model_mesh(model, "rock", "caves"), stone, _rocks[model][0], _rocks[model][1]))
	var crystal := _foliage_material()
	crystal.set_shader_parameter("roughness", 0.25)
	crystal.set_shader_parameter("glow", 0.9)
	for model in _shards:
		add_child(_multimesh(TreeFactory.model_mesh(model, "crystal", "caves"), crystal, _shards[model][0], _shards[model][1]))
	for shaft in SHAFTS:
		_shaft(Vector3(shaft.x, 0, shaft.y))


## Standing stones overgrown with crystal.
func _build_lair_ring(center: Vector3) -> void:
	for i in 12:
		var a := TAU * i / 12.0
		var at := center + Vector3(cos(a), 0, sin(a)) * 14.0
		var turn := Transform3D(Basis(Vector3.UP, PI / 2.0 - a + _rng.randf_range(-0.3, 0.3)).scaled(Vector3(1.0, _rng.randf_range(0.75, 1.15), 1.0)), at)
		var color: Color = CRYSTALS[i % CRYSTALS.size()]
		_add(_rocks, "monolith", turn, ROCKS[0])
		_add(_shards, "monolith", turn, color)
		if i % 2 == 0:
			_light(at + Vector3.UP * 2.0, color, 5.0, 1.0)


func _edge(at: Vector3, yaw: float, height: float) -> void:
	var size := _rng.randf_range(0.9, 1.25)
	at += Vector3(_rng.randf_range(-0.8, 0.8), 0, _rng.randf_range(-0.8, 0.8))
	_rock(WALLS, at, Vector3(size, size * height, size), yaw + _rng.randf_range(-0.25, 0.25))


func _rock(models: Array, at: Vector3, size: Vector3, yaw := _rng.randf() * TAU) -> void:
	_add(_rocks, models[_rng.randi() % models.size()], Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(size), at), ROCKS[_rng.randi() % ROCKS.size()])


## Crystals with the stones at their foot. The big ones light up the ground.
func _crystal(models: Array, at: Vector3, size: float) -> void:
	var model: String = models[_rng.randi() % models.size()]
	var color: Color = CRYSTALS[_rng.randi() % CRYSTALS.size()]
	var turn := Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * size), at)
	_add(_shards, model, turn, color)
	_add(_rocks, model, turn, ROCKS[0])
	if model != "sprout":
		_light(at + Vector3.UP * 1.6 * size, color, 6.5 * size, 2.2)


func _add(to: Dictionary, model: String, at: Transform3D, color: Color) -> void:
	if not to.has(model):
		to[model] = [[] as Array[Transform3D], [] as Array[Color]]
	to[model][0].append(at)
	to[model][1].append(color)


func _light(at: Vector3, color: Color, reach: float, energy: float) -> void:
	if Net.is_server:
		return
	var light := OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.light_specular = 0.2
	light.omni_range = reach
	light.position = at
	add_child(light)


## A beam of daylight and the bright spot where it lands.
func _shaft(at: Vector3) -> void:
	var beam := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 1.1
	cone.bottom_radius = 2.4
	cone.height = 14.0
	cone.radial_segments = 24
	cone.cap_top = false
	cone.cap_bottom = false
	beam.mesh = cone
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/light_shaft.gdshader")
	material.set_shader_parameter("color", DAYLIGHT)
	beam.material_override = material
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beam.position = at + Vector3.UP * 7.0
	add_child(beam)
	var spot := SpotLight3D.new()
	spot.light_color = DAYLIGHT
	spot.light_energy = 30.0
	spot.spot_range = 16.0
	spot.spot_angle = 13.0
	spot.spot_angle_attenuation = 0.6
	spot.position = at + Vector3.UP * 12.0
	spot.rotation.x = -PI / 2.0
	add_child(spot)
