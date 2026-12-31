class_name Tavern
extends Node3D
## The inn (assets/source/make_tavern.py): three storeys that step in under
## dark red roofs, a taproom wing, balconies, a porch with lanterns, a sign
## with a foaming mug, barrels and a beer garden. The lamplight, the chimney's
## smoke and the potted plants are added here.
## Local +Z is the front (entrance).

const STONE := Color(0.62, 0.59, 0.54)
const WALL := Color(0.94, 0.88, 0.74)
const BEAM := Color(0.32, 0.2, 0.12)
const ROOF := Color(0.42, 0.16, 0.14)
const WOOD := Color(0.52, 0.35, 0.2)
const WINDOW_GLOW := Color(1.0, 0.72, 0.36)
## The two porch lamps that give light.
const LAMPS := [Vector3(-1.9, 2.2, 7.6), Vector3(1.2, 2.2, 7.6)]
const POTS := [Vector3(-2.45, 0, 5.5), Vector3(1.7, 0, 5.5)]
const CHIMNEY_TOP := Vector3(2.3, 14.9, -0.6)


func _ready() -> void:
	BuildingModel.add(self, "tavern", {"wall": WALL, "roof": ROOF, "timber": BEAM, "stone": STONE, "stone2": STONE.darkened(0.12), "planks": WOOD})
	for at in LAMPS:
		var light := OmniLight3D.new()
		light.light_color = WINDOW_GLOW
		light.light_energy = 1.6
		light.omni_range = 6.0
		light.position = at
		add_child(light)
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	for at in POTS:
		DecorProps.potted_plant(self, at, rng)
	add_child(_smoke(CHIMNEY_TOP))
	BuildingModel.solid(self, [
		[Vector3(13.6, 4.0, 12.5), Vector3(0, 2.0, 1.3)],
		[Vector3(1.8, 3.0, 3.0), Vector3(-7.1, 1.5, 0.5)],
	])


func _smoke(at: Vector3) -> GPUParticles3D:
	var smoke := GPUParticles3D.new()
	smoke.amount = 24
	smoke.lifetime = 4.0
	smoke.position = at
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 12.0
	process.initial_velocity_min = 0.7
	process.initial_velocity_max = 1.1
	process.gravity = Vector3(0.2, 0.1, 0.0)
	process.scale_min = 0.6
	process.scale_max = 1.3
	var fade := Gradient.new()
	fade.set_color(0, Color(0.65, 0.65, 0.65, 0.5))
	fade.set_color(1, Color(0.85, 0.85, 0.85, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	process.color_ramp = ramp
	smoke.process_material = process
	var puff := SphereMesh.new()
	puff.radius = 0.4
	puff.height = 0.8
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.vertex_color_use_as_albedo = true
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	puff.material = material
	smoke.draw_pass_1 = puff
	return smoke
