class_name Warp
extends Node3D
## A glowing portal to another zone. Only the look: Zones.warp_at() decides who
## travels, on the server when online.

const GLOW := Color(0.45, 0.75, 1.0)

var _ring: MeshInstance3D


static func create(spec: Dictionary) -> Warp:
	var warp := Warp.new()
	warp.position = spec.at
	warp._build(spec.label)
	return warp


func _process(delta: float) -> void:
	_ring.rotate_y(delta * 1.5)


func _build(text: String) -> void:
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(GLOW, 0.45)
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.emission_enabled = true
	glow.emission = GLOW
	glow.emission_energy_multiplier = 1.2
	var disc := CylinderMesh.new()
	disc.top_radius = Zones.WARP_RADIUS
	disc.bottom_radius = Zones.WARP_RADIUS
	disc.height = 0.08
	_add(disc, glow, 0.06)
	var torus := TorusMesh.new()
	torus.inner_radius = 1.25
	torus.outer_radius = 1.5
	_ring = _add(torus, glow, 1.8)
	_ring.rotation.x = PI / 2.0
	var light := OmniLight3D.new()
	light.light_color = GLOW
	light.light_energy = 2.0
	light.omni_range = 7.0
	light.position.y = 1.8
	add_child(light)
	var label := Label3D.new()
	label.text = text
	label.font_size = 48
	label.pixel_size = 0.012
	label.outline_size = 16
	label.modulate = Color(0.8, 0.92, 1.0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position.y = 4.4
	add_child(label)


func _add(mesh: Mesh, material: Material, height: float) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position.y = height
	add_child(instance)
	return instance
