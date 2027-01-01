class_name DecorProps
extends RefCounted
## The town's modelled props, and the potted plants and wall lanterns that
## buildings add near their doors. Positions are in the parent's local space.

const GLOW := Color(1.0, 0.75, 0.4)
const POTS := ["pot_a", "pot_b", "pot_c"]

static var _materials := {}
static var _meshes := {}  # model -> {part: mesh}


## One of the models of assets/environments/town (assets/source/make_town.py).
## `cloth` colours the striped awning of a market stall or a player's booth.
static func model(parent: Node3D, name: String, at: Vector3, yaw := 0.0, size := 1.0, cloth := Color.WHITE) -> void:
	if not _meshes.has(name):
		_meshes[name] = {}
		for part in {"stall": ["body", "cloth"], "booth": ["body", "cloth"], "lamp_post": ["body", "glow"], "wall_lantern": ["body", "glow"]}.get(name, ["body"]):
			_meshes[name][part] = TreeFactory.model_mesh(name, part, "town")
	for part in _meshes[name]:
		var instance := MeshInstance3D.new()
		instance.mesh = _meshes[name][part]
		instance.material_override = _glow() if part == "glow" else painted(cloth if part == "cloth" else Color.WHITE)
		instance.position = at
		instance.rotation.y = yaw
		instance.scale = Vector3.ONE * size
		parent.add_child(instance)


## Clay pot with a round shrub, flowering or not.
static func potted_plant(parent: Node3D, at: Vector3, rng: RandomNumberGenerator, size := 1.0) -> void:
	model(parent, POTS[rng.randi() % POTS.size()], at, rng.randf() * TAU, size)


## Iron bracket lantern on a wall; `facing` points out of the wall.
static func wall_lantern(parent: Node3D, at: Vector3, facing: Vector3) -> void:
	model(parent, "wall_lantern", at, atan2(facing.x, facing.z))
	lamplight(parent, at + facing * 0.62 + Vector3.DOWN * 0.25)


static func lamplight(parent: Node3D, at: Vector3) -> void:
	var light := OmniLight3D.new()
	light.light_color = GLOW
	light.light_energy = 0.9
	light.omni_range = 4.5
	light.position = at
	parent.add_child(light)


## For models whose vertex colours are their real colours.
static func painted(tint: Color) -> ShaderMaterial:
	if not _materials.has(tint):
		var material := ShaderMaterial.new()
		material.shader = TreeFactory.TOWN_SHADER
		material.set_shader_parameter("albedo", tint)
		material.set_shader_parameter("use_instance_color", true)
		material.set_shader_parameter("roughness", 0.8)
		_materials[tint] = material
	return _materials[tint]


static func _glow() -> StandardMaterial3D:
	if not _materials.has("glow"):
		var material := StandardMaterial3D.new()
		material.albedo_color = GLOW
		material.emission_enabled = true
		material.emission = GLOW
		material.emission_energy_multiplier = 3.0
		_materials["glow"] = material
	return _materials["glow"]
