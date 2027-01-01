extends Interior
## The hall of the Adventurers' Guild: Captain Astrid's desk under the crest, the
## quest board, a table with a map of the land, a hearth, and trophies on the walls.
## Modelled in assets/source/make_inside_guild.py.

const PLASTER := Color(0.74, 0.65, 0.53)
const TRIM := Color(0.42, 0.27, 0.17)
const FLOOR := Color(0.42, 0.33, 0.26)
const BLUE := Color(0.2, 0.3, 0.54)
const RED := Color(0.42, 0.12, 0.13)
const GOLD := Color(0.78, 0.57, 0.24)
const FLAME := Color(1.0, 0.55, 0.2)
const FIRE := Vector3(-10.45, 0.4, -2)

var _blaze: OmniLight3D
var _time := 0.0


func _ready() -> void:
	BuildingModel.add(self, "inside_guild", {"wall": PLASTER, "timber": TRIM, "planks": FLOOR, "planks2": BLUE.lightened(0.08), "cloth": BLUE, "cloth2": RED, "timber2": GOLD})
	_lamp(Vector3(0.6, 2.6, -4.6), 8.0, 0.9)
	_lamp(Vector3(5.2, 2.6, -5.2), 8.0, 0.9)
	_lamp(Vector3(-5.5, 2.6, 3.4), 8.0, 0.9)
	_lamp(Vector3(6.6, 2.6, 2.4), 8.0, 0.9)
	_fire()
	BuildingModel.solid(self, [
		[Vector3(4.9, 1.6, 0.8), Vector3(0, 0.8, -4)],
		[Vector3(0.7, 1.6, 1.3), Vector3(-2.1, 0.8, -5)],
		[Vector3(0.7, 1.6, 1.3), Vector3(2.1, 0.8, -5)],
		[Vector3(3.8, 2, 0.7), Vector3(4.42, 1, -7.65)],  # quest board
		[Vector3(3.7, 2, 0.6), Vector3(-8.75, 1, -7.7)],  # books
		[Vector3(3.6, 2, 1.0), Vector3(8.7, 1, -7.4)],  # armour, chest, barrel
		[Vector3(1.0, 1.6, 0.9), Vector3(2.75, 0.8, -7.5)],
		[Vector3(1.0, 1.6, 0.9), Vector3(-5.75, 0.8, -7.5)],
		[Vector3(1.9, 2, 4.4), Vector3(-10.05, 1, -2.2)],  # hearth and its wood
		[Vector3(0.9, 1.6, 0.9), Vector3(-7.25, 0.8, -3.35)],
		[Vector3(0.9, 1.6, 0.9), Vector3(-7.25, 0.8, -0.75)],
		[Vector3(1.0, 1.6, 1.0), Vector3(-9.7, 0.8, -5.5)],
		[Vector3(0.8, 2, 3.0), Vector3(-10.6, 1, 2)],  # weapons
		[Vector3(1.0, 1.6, 2.9), Vector3(-10.5, 0.8, 6)],  # window seat
		[Vector3(2.8, 1.6, 2.1), Vector3(-5.5, 0.8, 3.2)],  # map table
		[Vector3(2.1, 1.6, 2.8), Vector3(-5.5, 0.8, 3.2)],
		[Vector3(2.4, 1.6, 3.5), Vector3(7, 0.8, 1.6)],  # long table and benches
		[Vector3(0.8, 1.6, 0.8), Vector3(10.3, 0.8, 7.2)],
	])


func _process(delta: float) -> void:
	_time += delta
	_blaze.light_energy = 2.0 + sin(_time * 9.0) * 0.25 + sin(_time * 21.0) * 0.15


## The fire on the hearth.
func _fire() -> void:
	var fire := GPUParticles3D.new()
	fire.amount = 26
	fire.lifetime = 0.75
	fire.position = FIRE
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 8.0
	process.initial_velocity_min = 0.5
	process.initial_velocity_max = 1.0
	process.gravity = Vector3.ZERO
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(0.12, 0.04, 0.38)
	process.scale_min = 0.6
	process.scale_max = 1.2
	var fade := Gradient.new()
	fade.set_color(0, Color(1.0, 0.62, 0.18, 1.0))
	fade.set_color(1, Color(0.9, 0.18, 0.03, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	process.color_ramp = ramp
	fire.process_material = process
	var flame := SphereMesh.new()
	flame.radius = 0.12
	flame.height = 0.34
	flame.radial_segments = 10
	flame.rings = 5
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	flame.material = material
	fire.draw_pass_1 = flame
	add_child(fire)
	_lamp(FIRE + Vector3(1.3, 0.8, 0), 7.0, 2.0, FLAME)
	_blaze = get_child(-1)
