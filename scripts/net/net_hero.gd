class_name NetHero
extends CharacterBody3D
## The server's copy of a connected player's hero: its real stats and HP, and
## what monsters see, chase and hit.

const ROLL_COOLDOWN := 0.8

var peer := 0
var account := 0
var data: PlayerData
var fainted := false
var invulnerable: bool:
	get: return _now() < _roll_until

var _roll_until := 0.0
var _next_roll := 0.0
var _next_swing := 0.0


func _ready() -> void:
	add_to_group("hero")
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.4
	capsule.height = 1.6
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	add_child(shape)


func follow(at: Vector3, rolled: bool) -> void:
	global_position = at
	if rolled and _now() >= _next_roll:
		_roll_until = _now() + Player.DODGE_TIME
		_next_roll = _now() + ROLL_COOLDOWN


func in_town() -> bool:
	return TownWall.BOUNDS.has_point(Vector2(global_position.x, global_position.z))


## True at most once per swing time (with a little slack for uneven lag).
func may_swing() -> bool:
	if fainted or _now() < _next_swing:
		return false
	_next_swing = _now() + data.swing_time() * 0.75
	return true


func take_hit(amount: int) -> void:
	if invulnerable or fainted:
		return
	data.take_damage(amount)
	if not data.is_alive():
		fainted = true
		data.hp = 1
	Net.hurt_hero(self, amount)
	if fainted:
		get_tree().create_timer(Player.FAINT_TIME).timeout.connect(_wake)


func _wake() -> void:
	fainted = false
	global_position = Player.WAKE_SPAWN
	Net.wake_hero(self)


func collect_reward(enemy: EnemyData, share: float) -> void:
	Net.reward_hero(self, enemy, share)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
