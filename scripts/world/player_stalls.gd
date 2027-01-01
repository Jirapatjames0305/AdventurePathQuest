extends Node3D
## Shows every open stall on the plaza, following Net.stalls, and the way to the
## one that the hero looks for.

## The arrow goes this far from the hero, and is gone this near to the stall.
const ARROW_OUT := 1.5
const ARRIVED := 2.5

var _shown := {}  # place -> PlayerStall
var _sought := -1
var _arrow: MeshInstance3D


func _ready() -> void:
	add_to_group("player_stalls")
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 0.22
	cone.height = 0.6
	cone.radial_segments = 4
	var material := StandardMaterial3D.new()
	material.albedo_color = UiKit.GOLD
	material.emission_enabled = true
	material.emission = UiKit.GOLD
	material.emission_energy_multiplier = 1.2
	cone.material = material
	_arrow = MeshInstance3D.new()
	_arrow.mesh = cone
	_arrow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_arrow.hide()
	add_child(_arrow)


## Points the hero to a stall.
func seek(place: int) -> void:
	_sought = place


func _process(_delta: float) -> void:
	for place in _shown.keys():
		if not Net.stalls.has(place) or Net.stalls[place].name != _shown[place].info.name:
			_shown[place].queue_free()
			_shown.erase(place)
	for place in Net.stalls:
		if not _shown.has(place):
			var stall := PlayerStall.new()
			stall.info = Net.stalls[place]
			stall.position = Stalls.position_of(place)
			stall.rotation.y = Stalls.yaw_of(place)
			add_child(stall)
			_shown[place] = stall
		elif not is_same(_shown[place].info, Net.stalls[place]):
			_shown[place].lay_out(Net.stalls[place])
	_point()


func _point() -> void:
	var hero: Node3D = get_tree().get_first_node_in_group("player")
	if not Net.stalls.has(_sought):
		_sought = -1
	_arrow.visible = _sought >= 0
	if _sought < 0:
		return
	var way := Stalls.position_of(_sought) - hero.global_position
	way.y = 0.0
	if way.length() < ARRIVED:
		_sought = -1
		return
	way = way.normalized()
	_arrow.global_position = hero.global_position + way * ARROW_OUT + Vector3.UP * 0.3
	# The cone's tip is +Y: lay it down along the way.
	_arrow.global_basis = Basis(way.cross(Vector3.UP).normalized(), way, Vector3.UP)
