extends Interior
## Elowen's magic shop (assets/source/make_inside_magic.py): potions that glow,
## crooked bookcases, a telescope, a cauldron at work, and a few books and
## candles that float about on purpose.

const COLOURS := {
	"wall": Color(0.55, 0.52, 0.74),
	"planks": Color(0.43, 0.33, 0.33),
	"planks2": Color(0.36, 0.25, 0.44),
	"timber": Color(0.34, 0.22, 0.2),
	"stone2": Color(0.6, 0.57, 0.6),
	"cloth": Color(0.5, 0.3, 0.62),
}

var _floating: Array[Node3D] = []
var _time := 0.0


func _ready() -> void:
	BuildingModel.add(self, "inside_magic", COLOURS)
	for piece in get_children():  # only what floats has an origin off the floor
		if piece is MeshInstance3D and piece.position.y > 1.0:
			piece.set_meta("rest", piece.position)
			_floating.append(piece)
			var halo := MeshInstance3D.new()
			halo.mesh = Vfx.sprite_quad("light_01", 1.1, Color(1.0, 0.75, 0.45, 0.12), true)
			piece.add_child(halo)
	_lamp(Vector3(-0.4, 3.0, -2.2), 8.0, 1.2)
	_lamp(Vector3(-5.0, 2.6, 3.2), 7.0, 1.0)
	_lamp(Vector3(-4.9, 3.2, -2.6), 6.5, 0.9)
	_lamp(Vector3(4.4, 2.6, -4.0), 6.0, 0.8, Color(0.8, 0.6, 1.0))
	_lamp(Vector3(5.2, 1.9, 2.5), 5.5, 1.0, Color(0.4, 1.0, 0.75))
	add_child(_bubbles(Vector3(5.35, 0.95, 2.55), Color(0.45, 1.0, 0.7)))
	BuildingModel.solid(self, [
		[Vector3(4.6, 1.1, 0.86), Vector3(0, 0.55, -2.6)],  # counter
		[Vector3(4.6, 3.4, 0.6), Vector3(4.35, 1.7, -5.65)],  # potions
		[Vector3(2.8, 1.0, 0.65), Vector3(-2.1, 0.5, -5.65)],  # cabinet
		[Vector3(2.4, 2.0, 2.4), Vector3(-5.35, 1.0, -4.35)],  # telescope
		[Vector3(0.6, 3.2, 3.9), Vector3(-6.7, 1.6, -1.2)],  # bookcases
		[Vector3(0.9, 1.2, 0.7), Vector3(-5.95, 0.6, -0.25)],  # ladder
		[Vector3(0.5, 0.5, 0.5), Vector3(-2.75, 0.25, -2.75)],  # books on the floor
		[Vector3(0.75, 0.6, 2.0), Vector3(-6.63, 0.3, 2.0)],  # window seat
		[Vector3(1.4, 0.6, 1.4), Vector3(-4.75, 0.3, 3.75)],  # table of cards
		[Vector3(1.0, 1.4, 3.0), Vector3(6.3, 0.7, -1.7)],  # alchemy
		[Vector3(1.7, 1.2, 1.7), Vector3(5.35, 0.6, 2.55)],  # cauldron
		[Vector3(0.7, 0.8, 1.5), Vector3(6.45, 0.4, 1.4)],  # crate and sack
		[Vector3(1.8, 1.0, 1.0), Vector3(6.0, 0.5, 5.3)],  # crystals
		[Vector3(0.5, 1.6, 0.5), Vector3(2.95, 0.8, -3.55)],  # owl
	])


func _process(delta: float) -> void:
	_time += delta
	for piece in _floating:
		var rest: Vector3 = piece.get_meta("rest")
		piece.position.y = rest.y + 0.09 * sin(_time * 1.1 + rest.x * 2.0)
		piece.rotation.y = 0.12 * sin(_time * 0.6 + rest.z)


## Specks of light that rise from the brew.
func _bubbles(at: Vector3, colour: Color) -> GPUParticles3D:
	var bubbles := GPUParticles3D.new()
	bubbles.amount = 14
	bubbles.lifetime = 2.6
	bubbles.position = at
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = 0.32
	process.direction = Vector3.UP
	process.spread = 10.0
	process.initial_velocity_min = 0.25
	process.initial_velocity_max = 0.55
	process.gravity = Vector3.ZERO
	process.scale_min = 0.5
	process.scale_max = 1.3
	process.color_ramp = Vfx.fade_ramp([0.0, 0.2, 0.6, 1.0], [0.0, 1.0, 0.7, 0.0])
	bubbles.process_material = process
	bubbles.draw_pass_1 = Vfx.sprite_quad("light_01", 0.22, colour, true)
	return bubbles
