class_name CrystalCaves
extends ForestRegion
## The second zone, for heroes of about level 11–15: a dark cavern of glowing
## crystals, reached by the warp deep in Blackwood. Same building blocks as the
## forest, with pillars and crystals instead of trees.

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
const ROCK := Color(0.36, 0.35, 0.4)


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
	lair_stone = ROCK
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


## Rock pillars, big crystals and the cavern's edge.
func _build_trees() -> void:
	var rocks: Array[Transform3D] = []
	var crystals: Array[Transform3D] = []
	var colors: Array[Color] = []
	for i in 420:
		var p := _random_point()
		if _blocked(p, 1.0):
			continue
		var at := Vector3(p.x, 0, p.y)
		var size := _rng.randf_range(0.7, 1.4)
		if i % 3 > 0:
			rocks.append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3(1.0, 2.6, 1.0) * size), at))
		else:
			_crystals(at, size, crystals, colors)
		_collider_cylinder(at, 0.7 * size)
	# The edge hides the invisible walls.
	var step := 3.5
	for i in int(bounds.size.x / step) + 1:
		for z in [bounds.position.y, bounds.end.y]:
			_edge(Vector3(bounds.position.x + i * step, 0, z), rocks)
	for i in int(bounds.size.y / step) + 1:
		for x in [bounds.position.x, bounds.end.x]:
			_edge(Vector3(x, 0, bounds.position.y + i * step), rocks)
	var cone := CylinderMesh.new()
	cone.top_radius = 0.25
	cone.bottom_radius = 1.0
	cone.height = 2.0
	cone.radial_segments = 6
	var stone := StandardMaterial3D.new()
	stone.albedo_color = ROCK
	stone.roughness = 1.0
	add_child(_multimesh(cone, stone, rocks))
	_add_crystals(crystals, colors)
	for camp in camp_list:
		var light := OmniLight3D.new()
		light.light_color = CRYSTALS[_rng.randi() % CRYSTALS.size()]
		light.light_energy = 1.5
		light.omni_range = 16.0
		light.position = Vector3(camp[1].x, 6.0, camp[1].y)
		add_child(light)


func _build_undergrowth() -> void:
	var crystals: Array[Transform3D] = []
	var colors: Array[Color] = []
	for i in 160:
		var p := _random_point()
		if not _blocked(p, -1.0):
			_crystals(Vector3(p.x, 0, p.y), 0.3, crystals, colors)
	_add_crystals(crystals, colors)


func _edge(at: Vector3, rocks: Array[Transform3D]) -> void:
	var size := _rng.randf_range(2.2, 3.4)
	rocks.append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3(size, size, size)), at))


## A cluster of leaning shards.
func _crystals(at: Vector3, size: float, crystals: Array[Transform3D], colors: Array[Color]) -> void:
	var color: Color = CRYSTALS[_rng.randi() % CRYSTALS.size()]
	for n in 3:
		var turn := Basis(Vector3.UP, TAU * n / 3.0 + _rng.randf()) * Basis(Vector3.RIGHT, 0.15 + n * 0.2)
		var height := size * (1.6 - n * 0.35)
		crystals.append(Transform3D(turn.scaled_local(Vector3(size * 0.45, height, size * 0.45)), at + turn.y * height * 0.8))
		colors.append(color.darkened(n * 0.12))


func _add_crystals(crystals: Array[Transform3D], colors: Array[Color]) -> void:
	var shard := CylinderMesh.new()
	shard.top_radius = 0.0
	shard.bottom_radius = 0.8
	shard.height = 2.0
	shard.radial_segments = 5
	var material := _vertex_color_material()
	material.roughness = 0.2
	material.emission_enabled = true
	material.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
	material.emission = Color.WHITE
	material.emission_energy_multiplier = 0.7
	add_child(_multimesh(shard, material, crystals, colors))
