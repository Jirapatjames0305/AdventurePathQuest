class_name Monster
extends CharacterBody3D
## A living monster in the open world (OW3). Wanders round its camp spot,
## notices the hero, chases, winds up (red "!") and strikes, and walks home
## when led too far away. Stats come from EnemyData; Speed sets how fast it
## moves and attacks.

enum State { WANDER, CHASE, WINDUP, CHARGE, RETURN, DEAD }

const AGGRO_RANGE := 7.0
## Gives up the chase this far from home.
const LEASH := 18.0
const WANDER_RADIUS := 3.0
const WANDER_SPEED := 1.2
const WINDUP_TIME := 0.6
const STRIKE_HALF_ARC := deg_to_rad(60.0)
## Monsters idle while the hero is further away than this.
const SLEEP_RANGE := 45.0
const KNOCKBACK := 5.0
## Monsters have their own physics layer: they bump into the world, the hero
## and each other, but the hero can push past, so a pack can't box them in.
const LAYER := 2

var data: EnemyData
var boss := false
var hp := 0
var state := State.WANDER
## Seconds from death until a new one appears; the boss never comes back.
var respawn_time := randf_range(20.0, 30.0)

var _model: CreatureModel
var _radius := 0.55
var _home: Vector3
var _goal: Vector3
var _wait := 0.0
var _windup_left := 0.0
var _attack_wait := 0.0
var _knockback := Vector3.ZERO
var _hero: Player
var _bar: MeshInstance3D
var _alert: Label3D


static func create(enemy: EnemyData, is_boss := false) -> Monster:
	var monster: Monster = BossMonster.new() if is_boss else Monster.new()
	monster.data = enemy
	monster.boss = is_boss
	return monster


func _ready() -> void:
	add_to_group("monster")
	motion_mode = MOTION_MODE_FLOATING
	collision_layer = LAYER
	collision_mask = 1 | LAYER
	hp = data.max_hp
	_home = global_position
	_goal = _home
	_wait = randf_range(0.5, 4.0)
	var size := 1.4 if boss else 1.0
	_radius = 1.0 if boss else 0.55
	_model = CreatureModel.new()
	_model.kind = data.model
	_model.scale = Vector3.ONE * size
	add_child(_model)
	var cylinder := CylinderShape3D.new()
	cylinder.radius = _radius
	cylinder.height = 2.0
	var shape := CollisionShape3D.new()
	shape.shape = cylinder
	shape.position.y = 1.0
	add_child(shape)
	_build_overhead(1.6 * size * CreatureModel.KINDS[data.model].scale + 0.3)


func _physics_process(delta: float) -> void:
	if state == State.DEAD:
		return
	if not is_instance_valid(_hero):
		_hero = get_tree().get_first_node_in_group("player")
		if not _hero:
			return
	var to_hero := _flat(_hero.global_position - global_position)
	if state == State.WANDER and to_hero.length() > SLEEP_RANGE:
		return
	_attack_wait -= delta
	velocity = Vector3.ZERO
	match state:
		State.WANDER: _wander(delta, to_hero)
		State.CHASE: _chase(to_hero)
		State.WINDUP: _wind_up(delta, to_hero)
		State.CHARGE: _charge(delta, to_hero)
		State.RETURN: _return_home()
	velocity += _knockback
	_knockback = _knockback.move_toward(Vector3.ZERO, 25.0 * delta)
	if velocity != Vector3.ZERO:
		move_and_slide()
		global_position.y = _home.y


## Called when the hero's weapon lands.
func take_hit(damage: int, from: Vector3) -> void:
	if state == State.DEAD:
		return
	hp = maxi(hp - damage, 0)
	_bar.show()
	_bar.material_override.set_shader_parameter("fill", float(hp) / data.max_hp)
	# A blow doesn't interrupt the wind-up, or one monster could never fight back.
	_model.hit(state != State.WINDUP)
	if hp == 0:
		_die()
		return
	if state != State.WINDUP and not boss:
		_knockback = _flat(global_position - from).normalized() * KNOCKBACK
	if state == State.WANDER:
		state = State.CHASE


func _wander(delta: float, to_hero: Vector3) -> void:
	if to_hero.length() < AGGRO_RANGE and not _hero.fainted:
		state = State.CHASE
		return
	_wait -= delta
	if _wait > 0.0:
		return
	if not _walk_to(_goal, WANDER_SPEED) or get_slide_collision_count() > 0:
		_wait = randf_range(1.5, 5.0)
		_goal = _home + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * WANDER_RADIUS


func _chase(to_hero: Vector3) -> void:
	if _hero.fainted or global_position.distance_to(_home) > LEASH:
		state = State.RETURN
		collision_mask = 0  # walks straight home, never stuck behind a tree
		return
	_face(to_hero)
	if to_hero.length() > _reach() * 0.85:
		velocity = to_hero.normalized() * _move_speed()
	elif _attack_wait <= 0.0:
		_start_attack()


func _start_attack() -> void:
	_begin_windup(WINDUP_TIME)


func _begin_windup(time: float) -> void:
	state = State.WINDUP
	_windup_left = time
	_alert.show()
	_model.wind_up(time)


## Direction is locked when the wind-up starts, so stepping aside or rolling works.
func _wind_up(delta: float, to_hero: Vector3) -> void:
	_windup_left -= delta
	if _windup_left > 0.0:
		return
	state = State.CHASE
	_alert.hide()
	_attack_wait = clampf(60.0 / data.speed, 1.0, 2.5)
	_land_attack(to_hero)


func _land_attack(to_hero: Vector3) -> void:
	_model.attack()
	if to_hero.length() < _reach() + 0.3 and global_basis.z.angle_to(to_hero) < STRIKE_HALF_ARC:
		_hero.take_hit(data.hit_damage())


## Only bosses charge.
func _charge(_delta: float, _to_hero: Vector3) -> void:
	pass


func _return_home() -> void:
	if _walk_to(_home, _move_speed()):
		return
	state = State.WANDER
	collision_mask = 1 | LAYER
	hp = data.max_hp
	_bar.hide()
	_goal = _home


func _die() -> void:
	state = State.DEAD
	remove_from_group("monster")
	collision_layer = 0
	_alert.hide()
	_bar.hide()
	_model.die()
	_hero.collect_reward(data)
	var tween := create_tween()
	tween.tween_property(_model, "position:y", -2.5, 0.8).set_delay(1.2)
	if not boss:
		tween.tween_callback(_model.hide)
		tween.tween_interval(maxf(respawn_time - 2.0, 0.0))
		tween.tween_callback(_respawn)
	tween.tween_callback(queue_free)


## A fresh monster takes this one's place at its home spot.
func _respawn() -> void:
	var monster := Monster.create(data)
	monster.position = _home
	monster.rotation.y = randf() * TAU
	get_parent().add_child(monster)
	monster._model.scale = Vector3.ONE * 0.05
	monster.create_tween().tween_property(monster._model, "scale", Vector3.ONE, 0.4)


## Returns false once there.
func _walk_to(target: Vector3, speed: float) -> bool:
	var offset := _flat(target - global_position)
	if offset.length() < 0.3:
		return false
	_face(offset)
	velocity = offset.normalized() * speed
	return true


func _face(direction: Vector3) -> void:
	if direction.length_squared() > 0.001:
		rotation.y = lerp_angle(rotation.y, atan2(direction.x, direction.z), 0.15)


## Always slower than the hero's walk (6 m/s), so running away works.
func _move_speed() -> float:
	return minf(2.5 + data.speed * 0.05, 5.5)


## Centre-to-centre distance at which a strike connects.
func _reach() -> float:
	return _radius + 1.3


func _flat(offset: Vector3) -> Vector3:
	return Vector3(offset.x, 0.0, offset.z)


func _build_overhead(height: float) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(2.2, 0.22) if boss else Vector2(1.3, 0.16)
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/monster_hp_bar.gdshader")
	_bar = MeshInstance3D.new()
	_bar.mesh = quad
	_bar.material_override = material
	_bar.position.y = height
	_bar.hide()
	add_child(_bar)
	_alert = Label3D.new()
	_alert.text = "!"
	_alert.font_size = 110
	_alert.pixel_size = 0.01
	_alert.outline_size = 24
	_alert.modulate = Color(1.0, 0.25, 0.15)
	_alert.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_alert.no_depth_test = true
	_alert.position.y = height + 0.6
	_alert.hide()
	add_child(_alert)
