class_name BossMonster
extends Monster
## The Alpha Wolf's fight (OW5): claw strikes mixed with two telegraphed
## moves shown in red on the ground. SLAM hits everything round it; CHARGE
## dashes along a straight lane. Below half HP it pauses less between moves.

enum Move { CLAW, SLAM, CHARGE }

const PATTERN := [Move.CLAW, Move.CLAW, Move.SLAM, Move.CLAW, Move.CHARGE]
const SLAM_RADIUS := 4.0
const SLAM_WINDUP := 1.1
const SLAM_DAMAGE := 2.0
const CHARGE_LENGTH := 9.0
const CHARGE_WINDUP := 0.9
const CHARGE_SPEED := 16.0
const CHARGE_DAMAGE := 1.5
const ENRAGED_PAUSE := 0.6

var _step := 0
var _move := Move.CLAW
var _charge_left := 0.0
var _slam_mark: MeshInstance3D
var _charge_mark: MeshInstance3D


func _ready() -> void:
	super()
	var disc := CylinderMesh.new()
	disc.top_radius = SLAM_RADIUS
	disc.bottom_radius = SLAM_RADIUS
	disc.height = 0.02
	_slam_mark = _mark(disc, Vector3(0, 0.05, 0))
	var lane := BoxMesh.new()
	lane.size = Vector3(_radius * 2.0 + 0.8, 0.02, CHARGE_LENGTH)
	_charge_mark = _mark(lane, Vector3(0, 0.05, CHARGE_LENGTH / 2.0))


func _start_attack() -> void:
	_move = PATTERN[_step % PATTERN.size()]
	_step += 1
	match _move:
		Move.CLAW: _begin_windup(WINDUP_TIME)
		Move.SLAM: _begin_windup(SLAM_WINDUP)
		Move.CHARGE: _begin_windup(CHARGE_WINDUP)
	_tell("mark", _move)


func _land_attack(to_hero: Vector3) -> void:
	match _move:
		Move.CLAW:
			super(to_hero)
		Move.SLAM:
			_tell("slam")
			_hit_heroes(SLAM_RADIUS, SLAM_DAMAGE)
		Move.CHARGE:
			_tell("charge")
			state = State.CHARGE
			_charge_left = CHARGE_LENGTH / CHARGE_SPEED
	if hp * 2 < data.max_hp:
		_attack_wait *= ENRAGED_PAUSE


func _charge(delta: float) -> void:
	_charge_left -= delta
	velocity = global_basis.z * CHARGE_SPEED
	if _hit_heroes(_radius + 0.8, CHARGE_DAMAGE):
		_charge_left = 0.0
	if _charge_left <= 0.0:
		state = State.CHASE


## Strikes every hero within `reach`. Returns whether there was one.
func _hit_heroes(reach: float, factor: float) -> bool:
	var any := false
	for hero in _heroes_here():
		if _flat(hero.global_position - global_position).length() < reach:
			hero.take_hit(roundi(data.hit_damage() * factor))
			any = true
	return any


func show_event(event: String, value: Variant) -> void:
	super(event, value)
	match event:
		"mark":
			_slam_mark.visible = value == Move.SLAM
			_charge_mark.visible = value == Move.CHARGE
			if value != Move.CLAW:
				Sound.play_at("alpha_roar", global_position)
		"slam":
			_model.attack()
			Vfx.shockwave(get_parent(), global_position, SLAM_RADIUS)
			Sound.play_at("golem_slam", global_position)
		"charge":
			Sound.play_at("wolf_attack", global_position)
		"die":
			var hero: Player = get_tree().get_first_node_in_group("player")
			if hero and hero.global_position.distance_to(global_position) < Sound.BOSS_RANGE:
				Sound.victory()
	if event in ["slam", "charge", "attack", "die"]:
		_alert.hide()
		_slam_mark.hide()
		_charge_mark.hide()


func _mark(mesh: Mesh, at: Vector3) -> MeshInstance3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(1.0, 0.12, 0.08, 0.35)
	var mark := MeshInstance3D.new()
	mark.mesh = mesh
	mark.material_override = material
	mark.position = at
	mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mark.hide()
	add_child(mark)
	return mark
