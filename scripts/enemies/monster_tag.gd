class_name MonsterTag
extends Node3D
## "Lv.4 Forest Wolf" over a monster, coloured for the local player: red ▲ far
## above their level, green about right, grey ▼ too weak (EXP drops for red and
## grey). A dark plate behind keeps the text readable on grass, dirt and shade.

## Darker than they look on screen: the scene's tone mapping brightens them.
const RED := Color("d3262d")
const GREEN := Color("2fa344")
const GREY := Color("7d8288")
const VISIBLE_RANGE := 12.0
const REFRESH := 0.2
const PLATE_HEIGHT := 0.36

var enemy: EnemyData

var _label: Label3D
var _plate: MeshInstance3D
var _wait := 0.0


func _ready() -> void:
	_plate = MeshInstance3D.new()
	_plate.mesh = QuadMesh.new()
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	material.no_depth_test = true
	material.albedo_color = Color(0.0, 0.0, 0.0, 0.85)
	material.disable_fog = true
	material.render_priority = 1
	_plate.material_override = material
	_plate.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_plate)
	_label = Label3D.new()
	_label.font_size = 40
	_label.pixel_size = 0.007
	_label.outline_size = 8
	_label.outline_modulate = Color(0.02, 0.02, 0.03)
	_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_label.no_depth_test = true
	_label.render_priority = 3
	_label.outline_render_priority = 2
	add_child(_label)
	hide()


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = REFRESH
	var hero: Node3D = get_tree().get_first_node_in_group("player")
	visible = hero != null and hero.global_position.distance_to(global_position) < VISIBLE_RANGE
	if visible:
		_refresh(GameManager.player_data.level)


func _refresh(hero_level: int) -> void:
	var gap := enemy.level - hero_level
	var mark := ""
	_label.modulate = GREEN
	if gap > EnemyData.LEVEL_GAP:
		mark = "▲ "
		_label.modulate = RED
	elif gap < -EnemyData.LEVEL_GAP:
		mark = "▼ "
		_label.modulate = GREY
	_label.text = "%sLv.%d %s" % [mark, enemy.level, enemy.display_name]
	# A billboard label reports a cube, so only its width is usable.
	(_plate.mesh as QuadMesh).size = Vector2(_label.get_aabb().size.x + 0.16, PLATE_HEIGHT)
