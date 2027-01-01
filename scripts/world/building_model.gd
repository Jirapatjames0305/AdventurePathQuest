class_name BuildingModel
extends RefCounted
## The town's buildings as modelled in assets/buildings (assets/source/town_kit.py).
## A model is a set of parts named <surface> or <surface>-<mass>; each surface
## gets one of the shared building materials here.

const GLOW := Color(1.0, 0.8, 0.45)
const GOLD := Color(0.92, 0.74, 0.32)

static var _meshes := {}  # model -> [[part, mesh, place], …]
static var _materials := {}


## `colours`: surface -> colour, for wall, stone, roof, round, timber and planks,
## and their second kinds (wall2, stone2 …).
static func add(parent: Node3D, model: String, colours: Dictionary) -> void:
	if not _meshes.has(model):
		_meshes[model] = []
		var scene: Node = load("res://assets/buildings/%s.glb" % model).instantiate()
		for piece: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			_meshes[model].append([String(piece.name).get_slice("-", 0), piece.mesh, piece.transform])
		scene.free()
	for part in _meshes[model]:
		var instance := MeshInstance3D.new()
		instance.mesh = part[1]
		instance.transform = part[2]
		instance.material_override = _material(part[0], colours.get(part[0], Color.WHITE))
		parent.add_child(instance)


## A solid block for walking into: size, middle.
static func solid(parent: Node3D, blocks: Array) -> void:
	var body := StaticBody3D.new()
	for block in blocks:
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = block[0]
		shape.shape = box
		shape.position = block[1]
		body.add_child(shape)
	parent.add_child(body)


static func _material(surface: String, colour: Color) -> Material:
	match surface.trim_suffix("2"):
		"wall": return BuildingMaterials.plaster(colour)
		"stone": return BuildingMaterials.stone(colour)
		"roof": return BuildingMaterials.roof(colour)
		"round": return BuildingMaterials.round_roof(colour)
		"timber": return BuildingMaterials.timber(colour)
		"planks": return BuildingMaterials.planks(colour)
		"cloth": return BuildingMaterials.cloth(colour)
		"paint": return DecorProps.painted(Color.WHITE)
	if not _materials.has(surface):
		var material := StandardMaterial3D.new()
		match surface:
			"gold":
				material.albedo_color = GOLD
				material.metallic = 0.8
				material.roughness = 0.35
			"glow":
				material.albedo_color = GLOW
				material.emission_enabled = true
				material.emission = GLOW
				material.emission_energy_multiplier = 1.3
			"glass":  # its own colours, lit from inside
				var shader := ShaderMaterial.new()
				shader.shader = preload("res://shaders/stained_glass.gdshader")
				_materials[surface] = shader
				return shader
		_materials[surface] = material
	return _materials[surface]
