class_name CreatureModel
extends Node3D
## A monster's body: a .glb facing +Z with the clips Idle, Walk, Attack, Hit and
## Death. The golem and the kraken have Punch, Slam and Roar instead of Attack,
## the kraken also Wave.

@export var kind := "wolf"

## Animation of the golem and the kraken -> the second at which its blow lands.
const BLOWS := {"Punch": 0.53, "Slam": 1.07, "Roar": 0.8, "Wave": 1.07}
## Second at which a modelled animal's "Attack" bites.
const BITE := 0.6

const KINDS := {
	# "model" = the .glb; "stride" = metres per second its Walk covers at scale 1,
	# none for the bats, which flap at one speed. "top" = its height at scale 1 if
	# far above 1.6. "radius" = how wide it is for collisions.
	"wolf": {"model": "wolf", "stride": 2.98, "scale": 1.0},
	"alpha": {"model": "alpha_wolf", "stride": 2.98, "scale": 1.45},
	"boar": {"model": "boar", "stride": 2.42, "scale": 1.05},
	"slime": {"model": "slime", "stride": 2.18, "scale": 1.0},
	"shroom": {"model": "shroom", "stride": 2.36, "scale": 1.0},
	"spider": {"model": "spider", "stride": 2.40, "scale": 1.1},
	"bear": {"model": "bear", "stride": 2.24, "scale": 1.5, "radius": 0.8},
	"treant": {"model": "treant", "stride": 2.17, "scale": 1.3, "top": 2.85, "radius": 0.9},
	"bat": {"model": "bat", "scale": 0.9, "top": 2.2},
	"beetle": {"model": "beetle", "stride": 2.18, "scale": 1.1},
	"crystal_slime": {"model": "crystal_slime", "stride": 2.18, "scale": 1.25},
	"cave_bat": {"model": "cave_bat", "scale": 1.1, "top": 2.2},
	"crystal_beetle": {"model": "crystal_beetle", "stride": 2.18, "scale": 1.3},
	"cave_spider": {"model": "cave_spider", "stride": 2.40, "scale": 1.3},
	"crystal_bear": {"model": "crystal_bear", "stride": 2.24, "scale": 1.7, "radius": 0.95},
	"golem": {"model": "crystal_golem", "model_scale": 1.6 / 2.6, "scale": 1.6, "radius": 1.4},
	"crab": {"model": "sand_crab", "stride": 2.25, "scale": 1.0, "radius": 0.7},
	"jelly": {"model": "drift_jelly", "scale": 1.0, "top": 2.0},
	"hermit": {"model": "hermit", "stride": 2.61, "scale": 1.0, "radius": 0.7},
	"pelican": {"model": "pelican", "stride": 3.04, "scale": 1.0, "radius": 0.65},
	"turtle": {"model": "reef_turtle", "stride": 2.2, "scale": 1.15, "radius": 0.95},
	"angler": {"model": "angler", "stride": 2.61, "scale": 1.1, "top": 2.0, "radius": 0.8},
	"walrus": {"model": "walrus", "stride": 2.45, "scale": 1.15, "radius": 1.0},
	"kraken": {"model": "kraken", "stride": 2.22, "scale": 1.1, "top": 2.75, "radius": 1.6},
}

var _body: Node3D
var _materials: Array[StandardMaterial3D] = []
var _dead := false
var _anim: AnimationPlayer
var _last_at := Vector3.ZERO
var _foot := 0


func _ready() -> void:
	var data: Dictionary = KINDS.get(kind, KINDS.wolf)
	_body = Node3D.new()
	add_child(_body)
	_build_model(data)
	_body.scale = Vector3.ONE * data.scale


func _process(delta: float) -> void:
	if not _dead:
		_walk(delta)


## Attacks so that the blow lands after `duration` seconds. The golem and the kraken have no
## "Attack": see start_move().
func wind_up(duration: float) -> void:
	if _anim.has_animation("Attack"):
		_anim.play("Attack", 0.1, BITE / duration)


## Flash red and, unless `recoil` is off, jerk back.
func hit(recoil := true) -> void:
	if recoil and _anim.current_animation != "Attack":
		_anim.play("Hit", 0.05)
		_anim.seek(0.0)
	for material in _materials:
		material.emission_enabled = true
		material.emission = Color(1.0, 0.15, 0.1)
		material.emission_energy_multiplier = 1.4
	get_tree().create_timer(0.16).timeout.connect(func():
		for material in _materials:
			material.emission_enabled = false)


func die() -> void:
	_dead = true
	_anim.play("Death", 0.1)


## Plays a boss move, if the model has it, so that its blow lands after `windup`
## seconds. The Alpha Wolf has none and leaps with its "Attack", see wind_up().
func start_move(move: String, windup: float) -> void:
	if _anim.has_animation(move):
		_anim.play(move, 0.1, BLOWS[move] / windup)


## Walks while it is being moved, unless it is in the middle of a move.
func _walk(delta: float) -> void:
	var speed := global_position.distance_to(_last_at) / delta
	_last_at = global_position
	if _anim.is_playing() and _anim.current_animation not in ["Idle", "Walk"]:
		return
	if speed > 0.5:
		var stride: float = KINDS[kind].get("stride", 0.0) * _body.global_basis.get_scale().y
		_anim.play("Walk", 0.2, speed / stride if stride > 0.0 else 1.0)
	else:
		_anim.play("Idle", 0.2)
	var foot := int(_anim.current_animation_position / _anim.current_animation_length * 2.0)
	if foot != _foot:
		_foot = foot
		if kind == "golem" and _anim.current_animation == "Walk":
			Sound.play_at("golem_step", global_position)


func _build_model(data: Dictionary) -> void:
	var model: Node3D = load("res://assets/enemies/%s.glb" % data.model).instantiate()
	model.scale = Vector3.ONE * data.get("model_scale", 1.0)
	_body.add_child(model)
	_anim = model.find_child("AnimationPlayer", true, false)
	for clip in ["Idle", "Walk"]:
		_anim.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_anim.play("Idle")
	_anim.seek(randf() * _anim.current_animation_length)  # a camp does not breathe in step
	_last_at = global_position
	# Its own copy of the materials, so a hit flashes only this one.
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var material: StandardMaterial3D = part.mesh.surface_get_material(i).duplicate()
			part.set_surface_override_material(i, material)
			if material.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
				material.next_pass = _nearest_only()
			if not material.emission_enabled:
				_materials.append(material)


## Invisible, drawn first: with it a see-through skin shows what is inside it
## but not its own folds and far side.
func _nearest_only() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color.a = 0.0
	material.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
	material.render_priority = -1
	return material
