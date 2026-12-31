class_name Warp
extends Node3D
## A glowing portal to another zone. Only the look: Zones.warp_at() decides who
## travels, on the server when online. The door of a building is only a warm
## light on the ground and a name.

const GLOW := Color(0.45, 0.75, 1.0)
const DOOR_GLOW := Color(1.0, 0.78, 0.4)

var _ring: MeshInstance3D


static func create(spec: Dictionary) -> Warp:
	var warp := Warp.new()
	warp.position = spec.at
	if spec.has("door"):
		warp._build_door(spec.label, 2.9 if Zones.is_inside(spec.to) else 1.5)
	else:
		warp._build(spec.label)
	return warp


func _process(delta: float) -> void:
	if _ring:
		_ring.rotate_y(delta * 1.5)


func _build(text: String) -> void:
	var glow := _glow(GLOW, 0.45)
	_add(_disc(Zones.WARP_RADIUS), glow, 0.06)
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
	_write(text, 0.012, Color(0.8, 0.92, 1.0), 4.4)


func _build_door(text: String, height: float) -> void:
	_add(_disc(Zones.DOOR_RADIUS), _glow(DOOR_GLOW, 0.14), 0.06)
	_add(_disc(Zones.DOOR_RADIUS * 0.6), _glow(DOOR_GLOW, 0.14), 0.08)
	_write(text, 0.008, Color(1.0, 0.92, 0.72), height)


func _glow(colour: Color, alpha: float) -> StandardMaterial3D:
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(colour, alpha)
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.emission_enabled = true
	glow.emission = colour
	glow.emission_energy_multiplier = 1.2
	return glow


func _disc(radius: float) -> CylinderMesh:
	var disc := CylinderMesh.new()
	disc.top_radius = radius
	disc.bottom_radius = radius
	disc.height = 0.08
	return disc


func _write(text: String, pixel_size: float, colour: Color, height: float) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 48
	label.pixel_size = pixel_size
	label.outline_size = 16
	label.modulate = colour
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position.y = height
	add_child(label)


func _add(mesh: Mesh, material: Material, height: float) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position.y = height
	add_child(instance)
	return instance
