class_name PlayerStall
extends Node3D
## A player's stall on the plaza: a low table under a striped cloth with the
## wares on it, their owner sitting behind it and the sign above. It shows the
## owner whether they are playing or not. Customers stand on the +Z side.

const CLOTHS := [Color(0.85, 0.3, 0.28), Color(0.3, 0.5, 0.85), Color(0.95, 0.72, 0.28), Color(0.4, 0.7, 0.45), Color(0.85, 0.45, 0.65), Color(0.58, 0.45, 0.8)]
const TOP := 0.56

## This stall's entry in Net.stalls.
var info: Dictionary

var _wares: Node3D


func _ready() -> void:
	DecorProps.model(self, "booth", Vector3.ZERO, 0.0, 1.0, CLOTHS[info.name.hash() % CLOTHS.size()])
	var owner_model := CharacterModel.new()
	owner_model.character_id = info.character
	owner_model.look = info.look
	owner_model.rank = info.rank
	owner_model.weapon = info.weapon
	owner_model.simple = true
	owner_model.scale = Vector3.ONE * 0.85
	owner_model.position = Vector3(0, 0.12, -Stalls.SEAT)
	add_child(owner_model)
	owner_model.play("Sit_Floor_Idle")
	_add_words(info.sign if info.sign else "%s's stall" % info.name, 2.15, 40, UiKit.GOLD)
	if info.sign:
		_add_words(info.name, 1.88, 30, Color(0.7, 0.9, 1.0))
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.8, 1.2, 0.8)
	shape.shape = box
	shape.position.y = 0.6
	body.add_child(shape)
	add_child(body)
	lay_out(info)


## Puts on the table what there is now.
func lay_out(now: Dictionary) -> void:
	info = now
	if _wares:
		_wares.free()
	_wares = Node3D.new()
	add_child(_wares)
	var ids: Array = info.goods.keys()
	for i in ids.size():
		var ware := Sprite3D.new()
		ware.texture = PlayerData.find_item(ids[i]).icon()
		ware.pixel_size = 0.4 / ware.texture.get_width()
		ware.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		ware.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		ware.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
		ware.position = Vector3((i - (ids.size() - 1) / 2.0) * minf(0.42, 1.5 / ids.size()), TOP + 0.19, 0.14 if i % 2 == 0 else -0.14)
		_wares.add_child(ware)


func _add_words(text: String, height: float, font_size: int, colour: Color) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = font_size
	label.pixel_size = 0.006
	label.outline_size = 14
	label.modulate = colour
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position = Vector3(0, height, -0.4)
	add_child(label)
