class_name GuildHall
extends Node3D
## The Adventurers' Guild — a grand palace where heroes take on quests: white
## stone, blue roofs and gold, a keep with four round towers, and a red carpet
## up the stairs between two braziers. Modelled in assets/source/make_guild_hall.py;
## here are its colours, its fires and what is solid.
## Local +Z is the front (faces the plaza).

const PLASTER := Color(0.96, 0.95, 0.91)
const STONE := Color(0.88, 0.86, 0.81)
const STONE_DARK := Color(0.7, 0.68, 0.64)
const TRIM := Color(0.38, 0.25, 0.15)
const ROOF := Color(0.26, 0.36, 0.56)
const BANNER := Color(0.62, 0.14, 0.16)
const CARPET := Color(0.6, 0.1, 0.13)
const FLAME := Color(1.0, 0.55, 0.15)

const PLINTH := Vector3(18.0, 0.6, 13.0)
const BRAZIERS := [Vector3(-3.9, 0, 8.5), Vector3(3.9, 0, 8.5)]

var _flames: Array[OmniLight3D] = []
var _time := 0.0


func _ready() -> void:
	BuildingModel.add(self, "guild_hall", {"wall": PLASTER, "stone": STONE, "stone2": STONE_DARK, "roof": ROOF, "round": ROOF, "timber": TRIM, "planks": TRIM.lightened(0.1), "cloth": BANNER, "cloth2": CARPET})
	for at in BRAZIERS:
		_fire(at)
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	for x in [-5.4, 5.4]:
		DecorProps.potted_plant(self, Vector3(x, 0, PLINTH.z / 2.0 + 1.3), rng, 1.3)
	BuildingModel.solid(self, [
		[Vector3(PLINTH.x, 4.0, PLINTH.z), Vector3(0, 2.0, 0)],
		[Vector3(2.4, 3.0, 0.6), Vector3(7.4, 1.5, PLINTH.z / 2.0 + 1.0)],
		[Vector3(0.9, 2.0, 0.9), BRAZIERS[0] + Vector3.UP],
		[Vector3(0.9, 2.0, 0.9), BRAZIERS[1] + Vector3.UP],
	])


func _process(delta: float) -> void:
	_time += delta
	for i in _flames.size():
		_flames[i].light_energy = 2.2 + sin(_time * 9.0 + i * 2.0) * 0.4 + sin(_time * 21.0 + i) * 0.25


## The flickering fire in a brazier's bowl.
func _fire(at: Vector3) -> void:
	var fire := GPUParticles3D.new()
	fire.amount = 30
	fire.lifetime = 0.7
	fire.position = at + Vector3.UP * 1.45
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 15.0
	process.initial_velocity_min = 1.0
	process.initial_velocity_max = 1.8
	process.gravity = Vector3.ZERO
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = 0.25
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
	flame.radius = 0.16
	flame.height = 0.4
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	flame.material = material
	fire.draw_pass_1 = flame
	add_child(fire)
	var light := OmniLight3D.new()
	light.light_color = FLAME
	light.light_energy = 2.2
	light.omni_range = 6.0
	light.position = at + Vector3.UP * 1.9
	add_child(light)
	_flames.append(light)
