class_name TreeFactory
extends RefCounted
## Plants the town's trees, each with a trunk collider, from the models of
## assets/source/make_forest.py. Shared by the park and the town scatter so all
## trees match.
## Kinds: leafy (round, soft crown), pine (jagged, drooping tiers) and blossom
## (a leafy tree in pink or white).
## Materials are cached per colour.

const TRUNK := Color(0.42, 0.28, 0.17)
const LEAVES := [Color(0.3, 0.55, 0.25), Color(0.38, 0.62, 0.28), Color(0.25, 0.48, 0.22), Color(0.45, 0.65, 0.3)]
const PINES := [Color(0.2, 0.42, 0.25), Color(0.17, 0.37, 0.22), Color(0.24, 0.46, 0.28)]
const BLOSSOMS := [Color(1.0, 0.72, 0.8), Color(0.98, 0.84, 0.88), Color(0.96, 0.6, 0.72)]
const PINE_CHANCE := 0.28
const BLOSSOM_CHANCE := 0.1
## The models' own shading only darkens, so their colours start brighter.
const CROWN_BRIGHT := 1.4
const TRUNK_BRIGHT := 1.2

const TOWN_SHADER := preload("res://shaders/painted.gdshader")

## The forest's opens a see-through hole round the hero.
var shader: Shader = preload("res://shaders/forest_foliage.gdshader")
static var _models := {}  # model + part -> mesh
var _materials := {}


enum Kind { LEAFY, PINE, BLOSSOM }


## A random tree at `at` (parent-local) with a size in [min_size, max_size].
## Returns which kind was built (callers record it, e.g. for the minimap).
func random_tree(parent: Node3D, body: StaticBody3D, at: Vector3, rng: RandomNumberGenerator, min_size := 0.8, max_size := 1.35) -> Kind:
	var size := rng.randf_range(min_size, max_size)
	var roll := rng.randf()
	if roll < PINE_CHANCE:
		pine(parent, body, at, size, rng)
		return Kind.PINE
	if roll < PINE_CHANCE + BLOSSOM_CHANCE:
		round_tree(parent, body, at, size * 0.85, rng, BLOSSOMS)
		return Kind.BLOSSOM
	round_tree(parent, body, at, size, rng, LEAVES)
	return Kind.LEAFY


func round_tree(parent: Node3D, body: StaticBody3D, at: Vector3, size: float, rng: RandomNumberGenerator, palette := LEAVES) -> void:
	_tree(parent, at, size, leafy_model(at), palette[rng.randi() % palette.size()])
	_trunk_collider(body, at, 0.35 * size)


func pine(parent: Node3D, body: StaticBody3D, at: Vector3, size: float, rng: RandomNumberGenerator = null) -> void:
	_tree(parent, at, size, pine_model(at), PINES[rng.randi() % PINES.size()] if rng else PINES[0])
	_trunk_collider(body, at, 0.3 * size)


## The model is picked and turned by where it stands.
func _tree(parent: Node3D, at: Vector3, size: float, model: String, color: Color) -> void:
	for part in [["trunk", TRUNK * TRUNK_BRIGHT], ["crown", color * CROWN_BRIGHT]]:
		var key: String = model + part[0]
		if not _models.has(key):
			_models[key] = model_mesh(model, part[0])
		var material := _material(part[1])
		material.set_shader_parameter("use_instance_color", true)  # the model's own shading
		var piece := MeshInstance3D.new()
		piece.mesh = _models[key]
		piece.material_override = material
		piece.position = at
		piece.scale = Vector3.ONE * size
		piece.rotation.y = at.x * 7.0
		parent.add_child(piece)


static func leafy_model(at: Vector3) -> String:
	return ["leafy_a", "leafy_b", "leafy_c"][posmod(int(at.x * 10.0), 3)]


static func pine_model(at: Vector3) -> String:
	return "pine_a" if posmod(int(at.x * 10.0), 2) == 0 else "pine_b"


## A part of a model from assets/environments, free to be given a material; null if it has none.
static func model_mesh(model: String, part: String, place := "forest") -> Mesh:
	var scene: Node = load("res://assets/environments/%s/%s.glb" % [place, model]).instantiate()
	var piece: MeshInstance3D = scene.find_child(part, true, false)
	var mesh: Mesh = piece.mesh.duplicate() if piece else null
	scene.free()
	return mesh


func _trunk_collider(body: StaticBody3D, at: Vector3, radius: float) -> void:
	var shape := CollisionShape3D.new()
	var cylinder := CylinderShape3D.new()
	cylinder.radius = radius
	cylinder.height = 3.0
	shape.shape = cylinder
	shape.position = at + Vector3.UP * 1.5
	body.add_child(shape)


func _material(color: Color) -> ShaderMaterial:
	if not _materials.has(color):
		var material := ShaderMaterial.new()
		material.shader = shader
		material.set_shader_parameter("albedo", color)
		_materials[color] = material
	return _materials[color]
