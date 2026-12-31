class_name Blacksmith
extends Node3D
## The blacksmith's workshop (assets/source/make_smithy.py): a broad low house
## under a slate roof, and in front of it an open yard hall with the forge,
## whose flickering light, embers and chimney smoke are made here.
## Local +Z is the front (forge yard).

const STONE := Color(0.6, 0.57, 0.53)
const STONE_DARK := Color(0.47, 0.45, 0.43)
const WALL := Color(0.9, 0.84, 0.72)
const BEAM := Color(0.33, 0.21, 0.13)
const ROOF := Color(0.36, 0.37, 0.42)
const WOOD := Color(0.5, 0.34, 0.2)
const COALS := Color(1.0, 0.45, 0.12)

const FORGE := Vector3(-3.4, 1.1, 4.75)
const CHIMNEY_TOP := Vector3(-3.4, 11.1, 4.5)

var _forge_light: OmniLight3D
var _time := 0.0


func _ready() -> void:
	BuildingModel.add(self, "smithy", {"wall": WALL, "roof": ROOF, "timber": BEAM, "stone": STONE, "stone2": STONE_DARK, "planks": WOOD})
	DecorProps.wall_lantern(self, Vector3(3.55, 2.75, 2.9), Vector3(0, 0, 1))
	_forge_light = OmniLight3D.new()
	_forge_light.light_color = COALS
	_forge_light.light_energy = 3.0
	_forge_light.omni_range = 7.0
	_forge_light.position = FORGE + Vector3(0, 0.6, 0.5)
	add_child(_forge_light)
	add_child(_embers(FORGE + Vector3.UP * 0.1))
	add_child(_smoke(CHIMNEY_TOP))
	BuildingModel.solid(self, [
		[Vector3(10.3, 4.0, 7.3), Vector3(0, 2.0, 0)],
		[Vector3(2.6, 3.0, 1.8), Vector3(-3.4, 1.5, 4.9)],
		[Vector3(1.4, 2.0, 1.4), Vector3(-4.4, 1.0, 7.1)],
	])


func _process(delta: float) -> void:
	_time += delta
	_forge_light.light_energy = 2.8 + sin(_time * 11.0) * 0.5 + sin(_time * 23.0) * 0.3


func _smoke(at: Vector3) -> GPUParticles3D:
	var smoke := GPUParticles3D.new()
	smoke.amount = 30
	smoke.lifetime = 4.0
	smoke.position = at
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 12.0
	process.initial_velocity_min = 0.8
	process.initial_velocity_max = 1.3
	process.gravity = Vector3(0.25, 0.1, 0.0)
	process.scale_min = 0.6
	process.scale_max = 1.4
	var fade := Gradient.new()
	fade.set_color(0, Color(0.6, 0.6, 0.6, 0.55))
	fade.set_color(1, Color(0.8, 0.8, 0.8, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	process.color_ramp = ramp
	smoke.process_material = process
	var puff := SphereMesh.new()
	puff.radius = 0.45
	puff.height = 0.9
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.vertex_color_use_as_albedo = true
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	puff.material = material
	smoke.draw_pass_1 = puff
	return smoke


func _embers(at: Vector3) -> GPUParticles3D:
	var embers := GPUParticles3D.new()
	embers.amount = 24
	embers.lifetime = 1.8
	embers.position = at
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 30.0
	process.initial_velocity_min = 0.6
	process.initial_velocity_max = 1.3
	process.gravity = Vector3.ZERO
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(0.8, 0.1, 0.5)
	embers.process_material = process
	var spark := SphereMesh.new()
	spark.radius = 0.04
	spark.height = 0.08
	spark.radial_segments = 6
	spark.rings = 3
	var material := StandardMaterial3D.new()
	material.albedo_color = COALS
	material.emission_enabled = true
	material.emission = COALS
	material.emission_energy_multiplier = 3.0
	spark.material = material
	embers.draw_pass_1 = spark
	return embers
