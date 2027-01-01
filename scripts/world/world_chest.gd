class_name WorldChest
extends TreasureChest
## A chest standing in the world (OW5), opened once with F; then it is gone for
## good. Which ones a hero has opened is kept in PlayerData.opened_chests.

var id := ""
## Enemy display_name that must be defeated first ("" = none).
var guardian := ""

var _body := StaticBody3D.new()


func _ready() -> void:
	super()
	add_to_group("chest")
	var cylinder := CylinderShape3D.new()
	cylinder.radius = 0.7
	cylinder.height = 3.0
	var shape := CollisionShape3D.new()
	shape.shape = cylinder
	shape.position.y = 1.5
	_body.add_child(shape)
	add_child(_body)
	GameManager.player_changed.connect(_on_player_changed)


func locked() -> bool:
	return guardian != "" and not GameManager.player_data.kills.has(guardian)


func prompt() -> String:
	return "Defeat the %s first" % guardian if locked() else "Open chest"


func _on_player_changed(_result: Dictionary) -> void:
	if not is_open and GameManager.player_data.opened_chests.has(id):
		open()
		Sound.play("chest_open")
		Vfx.chest_sparkle(get_parent(), position + Vector3(0, 0.7, 0))
		_body.queue_free()
		var tween := create_tween()
		tween.tween_property(self, "scale", Vector3.ONE * 0.01, 0.3).set_delay(1.2).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_BACK)
		tween.tween_callback(queue_free)
