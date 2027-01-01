class_name AmbientMotes
extends GPUParticles3D
## Soft specks of light drifting in the air round the hero. They stay where
## they are in the world while the hero walks through them.

const AREA := Vector3(16, 3, 16)


static func create(color: Color) -> AmbientMotes:
	var motes := AmbientMotes.new()
	motes.amount = 40
	motes.lifetime = 7.0
	motes.preprocess = 7.0
	motes.local_coords = false
	motes.position.y = 1.5
	motes.visibility_aabb = AABB(-AREA * 1.5, AREA * 3.0)
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = AREA
	process.gravity = Vector3(0.12, 0.03, 0.0)
	process.scale_min = 0.5
	process.scale_max = 1.3
	process.color_ramp = Vfx.fade_ramp([0.0, 0.3, 0.7, 1.0], [0.0, 1.0, 1.0, 0.0])
	motes.process_material = process
	motes.draw_pass_1 = Vfx.sprite_quad("light_01", 0.2, Color(color, 0.6), true)
	return motes
