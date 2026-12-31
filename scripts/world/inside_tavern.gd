extends Interior
## The taproom of the inn (assets/source/make_inside_tavern.py): stairs to the
## bedrooms, Tilda's bar, a stage, and a hearth with a cat before it. The
## lamplight and the fire are added here.

const WALL := Color(0.8, 0.72, 0.6)
const STONE := Color(0.62, 0.59, 0.54)
const BEAM := Color(0.3, 0.2, 0.13)
const FLOOR := Color(0.46, 0.34, 0.25)
const PANEL := Color(0.4, 0.27, 0.18)
const FIRE := Color(1.0, 0.55, 0.22)
## Middle and turn of the round tables, as in the model.
const TABLES := [[Vector2(-4.4, 0.9), 0.3], [Vector2(-5.2, 4.7), 0.75], [Vector2(4.4, -0.2), 0.5]]


func _ready() -> void:
	BuildingModel.add(self, "inside_tavern", {"wall": WALL, "stone": STONE, "timber": BEAM, "planks": FLOOR, "planks2": PANEL})
	_lamp(Vector3(-8.2, 1.1, -2.2), 7.0, 2.4, FIRE)
	_lamp(Vector3(0, 2.9, -5.0), 7.5, 1.2)
	_lamp(Vector3(7.6, 2.9, -4.4), 7.0, 1.4)
	_lamp(Vector3(-5.6, 2.6, 3.2), 8.0, 1.2)
	_lamp(Vector3(5.2, 2.6, 2.4), 8.0, 1.2)
	add_child(_sparks(Vector3(-9.4, 0.5, -2.2)))
	var blocks := [
		[Vector3(7.2, 1.2, 0.9), Vector3(0, 0.6, -3.45)],  # the bar, round to the wall
		[Vector3(0.6, 1.2, 3.4), Vector3(-3.3, 0.6, -5.3)],
		[Vector3(0.6, 1.2, 3.4), Vector3(3.3, 0.6, -5.3)],
		[Vector3(5.3, 3.0, 1.7), Vector3(-7.35, 1.5, -6.15)],  # stairs
		[Vector3(1.9, 3.0, 3.6), Vector3(-9.05, 1.5, -2.2)],  # hearth
		[Vector3(0.8, 1.0, 1.0), Vector3(-9.6, 0.5, 0.05)],  # firewood
		[Vector3(1.1, 1.2, 1.0), Vector3(-7.35, 0.6, -4.15)],  # armchair
		[Vector3(0.75, 0.6, 3.0), Vector3(-9.65, 0.3, 2.7)],  # window seats
		[Vector3(2.0, 0.6, 0.75), Vector3(4.92, 0.3, -6.65)],
		[Vector3(1.0, 1.0, 1.7), Vector3(-8.1, 0.5, 2.7)],
		[Vector3(1.8, 1.0, 1.0), Vector3(-8.9, 0.5, 6.45)],
		[Vector3(3.7, 1.0, 2.8), Vector3(8.15, 0.5, -5.6)],  # stage
		[Vector3(3.2, 1.0, 2.05), Vector3(6.6, 0.5, 3.6)],  # long table
	]
	for x in [-2.85, -1.95, 1.95, 2.85]:
		blocks.append([Vector3(0.45, 0.8, 0.45), Vector3(x, 0.4, -2.42)])
	for table in TABLES:
		blocks.append([Vector3(1.4, 1.0, 1.4), Vector3(table[0].x, 0.5, table[0].y)])
		for i in 4:
			var stool: Vector2 = table[0] + Vector2.from_angle(-table[1] - i * PI / 2) * 1.18
			blocks.append([Vector3(0.45, 0.6, 0.45), Vector3(stool.x, 0.3, stool.y)])
	BuildingModel.solid(self, blocks)


func _sparks(at: Vector3) -> GPUParticles3D:
	var sparks := GPUParticles3D.new()
	sparks.amount = 14
	sparks.lifetime = 1.1
	sparks.position = at
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 18.0
	process.initial_velocity_min = 0.5
	process.initial_velocity_max = 0.9
	process.gravity = Vector3.ZERO
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(0.2, 0.05, 0.4)
	sparks.process_material = process
	var spark := SphereMesh.new()
	spark.radius = 0.025
	spark.height = 0.05
	spark.radial_segments = 6
	spark.rings = 3
	var material := StandardMaterial3D.new()
	material.albedo_color = FIRE
	material.emission_enabled = true
	material.emission = FIRE
	material.emission_energy_multiplier = 2.5
	spark.material = material
	sparks.draw_pass_1 = spark
	return sparks
