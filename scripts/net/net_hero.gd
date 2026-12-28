class_name NetHero
extends CharacterBody3D
## The server's stand-in for a connected player's hero: what monsters see,
## chase and hit.

const ROLL_COOLDOWN := 0.8

var peer := 0
var damage := 1
var swing_time := 0.7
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


func follow(at: Vector3, is_fainted: bool, rolled: bool) -> void:
	global_position = at
	fainted = is_fainted
	if rolled and _now() >= _next_roll:
		_roll_until = _now() + Player.DODGE_TIME
		_next_roll = _now() + ROLL_COOLDOWN


## True at most once per swing time (with a little slack for uneven lag).
func may_swing() -> bool:
	if fainted or _now() < _next_swing:
		return false
	_next_swing = _now() + swing_time * 0.75
	return true


func take_hit(amount: int) -> void:
	if not invulnerable and not fainted:
		Net.hurt_hero(peer, amount)


func collect_reward(enemy: EnemyData, share: float) -> void:
	Net.reward_hero(peer, enemy, share)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
