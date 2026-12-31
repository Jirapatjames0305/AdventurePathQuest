class_name NetHero
extends CharacterBody3D
## The server's copy of a connected player's hero: its real stats and HP, and
## what monsters see, chase and hit.

const ROLL_COOLDOWN := 0.8
## Chat messages and invitations allowed per TALK_WINDOW seconds.
const TALK_LIMIT := 5
const TALK_WINDOW := 10.0

var peer := 0
var account := 0
var data: PlayerData
var fainted := false
var room: Room
## Counts moves between rooms, so reports sent before a move are ignored.
var moves := 0
## Metres it may still move at once, see Net.SPEED_CREDIT.
var credit := 3.0
## NetHeroes, leader first; one array shared by all members. Empty if none.
var party: Array = []
var inviter: NetHero
var invulnerable: bool:
	get: return _now() < _roll_until

var _roll_until := 0.0
var _next_roll := 0.0
var _next_swing := 0.0
var _skill_ready := {}  # skill id -> time
var _guard_until := 0.0
var _invite_until := 0.0
var _talked: Array[float] = []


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


## True if the hero knows the skill and its cooldown is over (with a little
## slack for uneven lag).
func may_use(skill: String) -> bool:
	if fainted or skill not in Skills.OF[data.character_id] or data.level < Skills.level(skill) or _now() < _skill_ready.get(skill, 0.0):
		return false
	_skill_ready[skill] = _now() + Skills.KEYS[Skills.ALL[skill].key].cooldown - 0.5
	return true


## Takes half damage for a while.
func guard(seconds: float) -> void:
	_guard_until = _now() + seconds


func take_hit(amount: int) -> void:
	if invulnerable or fainted:
		return
	if _now() < _guard_until:
		amount = ceili(amount / 2.0)
	data.take_damage(amount)
	if not data.is_alive():
		fainted = true
		data.hp = 1
	Net.hurt_hero(self, amount)
	if fainted:
		get_tree().create_timer(Player.FAINT_TIME).timeout.connect(_wake)


func _wake() -> void:
	fainted = false
	Net.wake_hero(self)


func may_talk() -> bool:
	_talked = _talked.filter(func(time: float) -> bool: return _now() - time < TALK_WINDOW)
	if _talked.size() >= TALK_LIMIT:
		return false
	_talked.append(_now())
	return true


func invite(by: NetHero, seconds: float) -> void:
	inviter = by
	_invite_until = _now() + seconds


## Has an open invitation from someone still here.
func invited() -> bool:
	return is_instance_valid(inviter) and not inviter.is_queued_for_deletion() and _now() < _invite_until


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
