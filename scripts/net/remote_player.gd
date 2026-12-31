class_name RemotePlayer
extends Node3D
## Another player's hero: glides to the latest position from the server and
## plays the same animations.

const SMOOTHING := 12.0
## Further away than this it jumps instead of gliding (waking up in town).
const JUMP_DISTANCE := 8.0

## This player's entry in Net.players, updated in place.
var info: Dictionary

var _model: CharacterModel
var _anim := "Idle"
var _action_id := 0


func _ready() -> void:
	_model = CharacterModel.new()
	_model.character_id = info.character
	_model.look = info.look
	_model.rank = info.rank
	_model.weapon = info.weapon
	_model.simple = true
	# Same size and foot height as the local hero in main.tscn.
	_model.scale = Vector3.ONE * 0.85
	_model.position.y = -0.8
	add_child(_model)
	var label := Label3D.new()
	label.text = info.name
	label.font_size = 40
	label.pixel_size = 0.01
	label.outline_size = 14
	label.modulate = Color(0.7, 0.9, 1.0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position.y = 1.5
	add_child(label)
	global_position = info.position
	rotation.y = info.yaw
	_action_id = info.action_id


func _show_impact(id: String, spec: Dictionary, aimed: Dictionary) -> void:
	Skills.show_impact(id, spec, self, aimed)


func _process(delta: float) -> void:
	var weight := 1.0 - exp(-SMOOTHING * delta)
	if global_position.distance_to(info.position) > JUMP_DISTANCE:
		weight = 1.0
	global_position = global_position.lerp(info.position, weight)
	rotation.y = lerp_angle(rotation.y, info.yaw, weight)
	if info.action_id != _action_id:
		_action_id = info.action_id
		if info.anim in Net.ACTIONS:
			_model.play_timed(info.anim, info.action_time)
			for id in Skills.OF[info.character] + [Skills.basic(info.character)]:
				var spec: Dictionary = Skills.spec(id, info.rank)
				if spec.anim == info.anim:
					# Their dash lands as it arrives, 0.2 s before the end.
					var impact: float = maxf(info.action_time - 0.2 if spec.has("dash") else info.action_time * spec.impact, 0.05)
					var aimed := Skills.aim(spec, self, global_basis.z)
					Skills.show_start(id, spec, self, aimed, impact)
					get_tree().create_timer(impact).timeout.connect(_show_impact.bind(id, spec, aimed))
	elif info.anim != _anim and info.anim in Net.LOOPS:
		_model.play(info.anim)
	_anim = info.anim
