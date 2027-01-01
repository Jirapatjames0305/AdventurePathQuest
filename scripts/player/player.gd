class_name Player
extends CharacterBody3D
## Hero movement and combat (OW2) in the isometric world.
## Input is rotated by the camera yaw so "up" moves up-screen.

const MOVE_SPEED := 6.0
## Hold Shift (the "sprint" action) to run faster.
const SPRINT_MULTIPLIER := 1.8
const CAMERA_YAW_DEGREES := 45.0

## When swinging, the hero turns to the nearest monster up to this far out of reach.
const TARGET_SLACK := 1.1
const SWING_MOVE_FACTOR := 0.4

const DODGE_SPEED := 12.0
const DODGE_TIME := 0.35
const DODGE_COOLDOWN := 0.9

const FAINT_TIME := 2.0
## By the fountain, where a fainted hero wakes up.
const WAKE_SPAWN := Vector3(4.5, 1.0, 0.0)

## Skill id -> when it can be used again (ms). Kept across zone changes.
static var skill_ready := {}
## Set while a shop / quest window is open so the hero stands still.
static var input_locked := false

## True during a dodge roll: monster attacks miss.
var invulnerable := false
## True from 0 HP until the hero wakes in town.
var fainted := false

var _was_in_town := true
var _attack_held := false
var _attack_buffered := false
var _dodge_buffered := false
var _swing_left := 0.0
var _impact_left := 0.0
var _swing_yaw := 0.0
## The move being played ("" = none yet) and the skill pressed.
var _skill := ""
var _skill_buffered := ""
var _dash_left := 0.0
## 1 = towards the target, -1 = away from it.
var _dash_sign := 1.0
## Where an area skill comes down, see Skills.aim().
var _aimed := {}
## Half damage until then (ms).
var _guard_until := 0
var _dodge_left := 0.0
var _dodge_wait := 0.0
var _dodge_direction := Vector3.ZERO

@onready var model: CharacterModel = $Model


func _ready() -> void:
	input_locked = false  # a window may have been open when the last world closed
	add_to_group("player")
	add_to_group("hero")
	GameManager.player_changed.connect(_on_player_changed)
	SkillVfx.warm_up.call_deferred(get_parent(), position - Vector3(0, 3, 0))


func _enter_tree() -> void:
	# Set before Model's _ready so it loads the chosen hero only once.
	$Model.character_id = GameManager.player_data.character_id
	$Model.look = GameManager.player_data.look
	$Model.rank = GameManager.player_data.rank
	$Model.weapon = GameManager.player_data.weapon_id()
	position = GameManager.spawn
	_sit_down()


## A window is open, or the hero sits at their stall.
func _is_held() -> bool:
	return input_locked or GameManager.player_data.is_selling()


## PlayerStall shows a hero who sells; this one waits at the same spot.
func _sit_down() -> void:
	var selling := GameManager.player_data.is_selling()
	$Model.visible = not selling
	if selling:
		var seat := Stalls.seat_of(GameManager.player_data.stall.place)
		position = Vector3(seat.x, position.y, seat.z)


## Unhandled, so clicks on buttons and panels don't swing the weapon.
func _unhandled_input(event: InputEvent) -> void:
	if _is_held() or fainted:
		return
	if event.is_action_pressed("attack"):
		_attack_held = true
		_attack_buffered = true
	elif event.is_action_pressed("dodge") and _dodge_wait <= 0.0:
		_dodge_buffered = true
	else:
		for id in Skills.bar(GameManager.player_data):
			if event.is_action_pressed("skill_%d" % Skills.ALL[id].slot):
				if GameManager.player_data.level < Skills.level(id):
					get_tree().call_group("toaster", "show_toast", "%s unlocks at Lv.%d" % [Skills.ALL[id].name, Skills.level(id)])
					Sound.play("ui_error")
				elif skill_wait(id) <= 0.0:
					_skill_buffered = id


func _physics_process(delta: float) -> void:
	if fainted:
		return
	if not Net.online:  # online the server moves heroes between zones
		var warp := Zones.warp_at(GameManager.zone, global_position)
		if warp:
			set_physics_process(false)
			GameManager.goto_zone(warp.to, warp.arrive)
			return
	if in_town() != _was_in_town:
		_was_in_town = not _was_in_town
		if _was_in_town:
			SaveManager.save_game()
	var input_dir := Vector2.ZERO if _is_held() else Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var direction := Vector3(input_dir.x, 0.0, input_dir.y).rotated(
		Vector3.UP, deg_to_rad(CAMERA_YAW_DEGREES)
	)

	var sprinting := Input.is_action_pressed("sprint") and not _is_held()
	var speed := MOVE_SPEED * (SPRINT_MULTIPLIER if sprinting else 1.0) * (1.0 + GameManager.player_data.bonus("feet"))
	_update_combat(delta, direction)
	if _dodge_left > 0.0:
		direction = _dodge_direction
		speed = DODGE_SPEED
	elif _dash_left > 0.0:
		direction = Vector3(sin(_swing_yaw), 0.0, cos(_swing_yaw)) * _dash_sign
		speed = Skills.DASH_SPEED
	elif _swing_left > 0.0:
		speed = MOVE_SPEED * SWING_MOVE_FACTOR
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed

	if not is_on_floor():
		velocity.y -= 20.0 * delta
	else:
		velocity.y = 0.0

	move_and_slide()

	if _dodge_left > 0.0:
		rotation.y = atan2(direction.x, direction.z)
		return
	if _swing_left > 0.0:
		rotation.y = lerp_angle(rotation.y, _swing_yaw, 0.4)
		return
	var moving := direction.length_squared() > 0.001
	model.play(("Running_B" if sprinting else "Running_A") if moving else "Idle")
	if moving:
		var target_yaw := atan2(direction.x, direction.z)
		rotation.y = lerp_angle(rotation.y, target_yaw, 0.2)


# --- Combat ---

func _update_combat(delta: float, direction: Vector3) -> void:
	_swing_left -= delta
	_dodge_left -= delta
	_dash_left -= delta
	_dodge_wait -= delta
	invulnerable = _dodge_left > 0.0
	if _is_held() or not Input.is_action_pressed("attack"):
		_attack_held = false
	if _is_held():
		_attack_buffered = false
		_dodge_buffered = false
		_skill_buffered = ""
	if _impact_left > 0.0:
		_impact_left -= delta
		if _impact_left <= 0.0:
			_land_blow()
	if _dodge_buffered:
		_dodge_buffered = false
		_start_dodge(direction)
	elif _skill_buffered != "" and _dodge_left <= 0.0 and (_is_basic() or _swing_left <= 0.0):
		_start_skill(_skill_buffered, direction)
		_skill_buffered = ""
	elif (_attack_held or _attack_buffered) and _swing_left <= 0.0 and _dodge_left <= 0.0:
		_attack_buffered = false
		_start_swing(direction)


## Rolls the way the hero is moving (or facing), cancelling any swing.
func _start_dodge(direction: Vector3) -> void:
	_swing_left = 0.0
	_impact_left = 0.0
	_dash_left = 0.0
	_aimed.clear()
	_dodge_left = DODGE_TIME
	_dodge_wait = DODGE_COOLDOWN
	invulnerable = true
	_dodge_direction = direction.normalized() if direction.length_squared() > 0.001 else global_basis.z
	model.play_timed("Dodge_Forward", DODGE_TIME)


func _start_swing(direction: Vector3) -> void:
	_skill = Skills.basic(GameManager.player_data.weapon_kind())
	var spec := _spec()
	_swing_left = GameManager.player_data.swing_time()
	_impact_left = _swing_left * spec.impact
	_aim(nearest_monster(self, spec.reach + TARGET_SLACK), direction)
	_show_start()
	model.play_timed(spec.anim, _swing_left, _skill)


## The current move, see Skills.spec().
func _spec() -> Dictionary:
	return Skills.spec(_skill, GameManager.player_data.rank, GameManager.player_data.skills)


func _is_basic() -> bool:
	return not Skills.ALL.get(_skill, {}).has("slot")


func _show_start() -> void:
	_aimed.clear()  # calls off the arrow of a swing cut short
	_aimed = Skills.aim(_spec(), self, Vector3(sin(_swing_yaw), 0.0, cos(_swing_yaw)))
	Skills.show_start(_skill, _spec(), self, _aimed, _impact_left)


## Turns to the target, else the way the hero is moving (or facing).
func _aim(target: Monster, direction: Vector3) -> void:
	_swing_yaw = rotation.y
	var toward := _flat_to(target) if target else direction
	if toward.length_squared() > 0.001:
		_swing_yaw = atan2(toward.x, toward.z)


## Seconds until a skill can be used again.
static func skill_wait(id: String) -> float:
	return maxf(0.0, (skill_ready.get(id, 0) - Time.get_ticks_msec()) / 1000.0)


## Skills cut a normal swing short; only a dodge cuts a skill short.
func _start_skill(id: String, direction: Vector3) -> void:
	_skill = id
	var spec := _spec()
	skill_ready[id] = Time.get_ticks_msec() + int(Skills.cooldown(id, GameManager.player_data) * 1000)
	_dash_sign = 1.0
	if spec.has("dash"):
		var target := nearest_monster(self, spec.dash + spec.reach)
		_aim(target, direction)
		# Stops just short of the target.
		var distance := clampf(_flat_to(target).length() - 1.2, 0.5, spec.dash) if target else spec.dash as float
		_dash_left = distance / Skills.DASH_SPEED
		_impact_left = _dash_left
		_swing_left = _dash_left + 0.2
	else:
		_aim(nearest_monster(self, spec.reach), direction)
		_swing_left = spec.time
		_impact_left = maxf(spec.time * spec.impact, 0.01)
		if spec.has("retreat"):
			_dash_left = spec.retreat / Skills.DASH_SPEED
			_dash_sign = -1.0
	_show_start()
	model.play_timed(spec.anim, _swing_left, id)


func _land_blow() -> void:
	var spec := _spec()
	var reach: float = spec.get("area", spec.reach)
	var half_arc := deg_to_rad(spec.get("half_arc", 180.0))
	var centre := Skills.spot(_aimed) if spec.has("area") else global_position
	Skills.show_impact(_skill, spec, self, _aimed)
	var facing := Vector3(sin(_swing_yaw), 0.0, cos(_swing_yaw))
	var struck: Array[Monster] = []
	for monster: Monster in get_tree().get_nodes_in_group("monster") if not spec.has("self") else []:
		var offset := monster.global_position - centre
		offset.y = 0.0
		if offset.length() > reach or offset.length() > 0.5 and facing.angle_to(offset) > half_arc:
			continue
		struck.append(monster)
	if struck.size() > spec.get("targets", INF):
		struck.sort_custom(func(a: Monster, b: Monster) -> bool: return _flat_to(a).length() < _flat_to(b).length())
		struck.resize(spec.targets)
	if spec.has("rouse"):
		GameManager.player_data.rouse(spec.rouse)
	if (struck or spec.has("self")) and spec.has("guard"):
		_guard_until = Time.get_ticks_msec() + int(spec.guard * 1000)
		Vfx.guard(self, spec.guard)
	if Net.online:
		Net.swing(struck, "" if _is_basic() else _skill)
		return
	for monster in struck:
		Skills.strike(monster, _skill, spec, GameManager.player_data, self)


## A monster's strike connects.
func take_hit(damage: int) -> void:
	if invulnerable or fainted:
		return
	damage = GameManager.player_data.soften(damage)
	if Time.get_ticks_msec() < _guard_until:
		damage = ceili(damage / 2.0)
	GameManager.player_data.take_damage(damage)
	show_hurt(damage, not GameManager.player_data.is_alive())


func show_hurt(damage: int, faints: bool) -> void:
	var at := global_position + Vector3.UP * 0.4
	Vfx.hit_spark(get_parent(), at, Color(1.0, 0.45, 0.35))
	Vfx.damage_number(get_parent(), at + Vector3.UP * 0.9, "-%d" % damage, Color(1.0, 0.35, 0.3))
	Sound.play("faint" if faints else "hero_hurt")
	if faints:
		_faint()


## Offline kills. Online the server pays and Net calls show_reward().
func collect_reward(enemy: EnemyData, share := 1.0) -> void:
	show_reward(GameManager.apply_victory_rewards(enemy, share))


func _on_player_changed(result: Dictionary) -> void:
	var data := GameManager.player_data
	if model.character_id != data.character_id or model.rank != data.rank or model.weapon != data.weapon_id():
		model.rank = data.rank
		model.weapon = data.weapon_id()
		model.set_character(data.character_id)
	_sit_down()
	if result.get("level_ups", 0) > 0:
		_show_level_up()


func show_reward(reward: Dictionary) -> void:
	var at := global_position + Vector3.UP * 2.3  # clear of "LEVEL UP!"
	Vfx.damage_number(get_parent(), at, "+%d EXP" % reward.exp, Color(0.6, 0.85, 1.0))
	Vfx.damage_number(get_parent(), at + Vector3.UP * 0.6, "+%d Gold" % reward.gold, Vfx.GOLD)
	if reward.power > 0:
		Vfx.damage_number(get_parent(), at + Vector3.UP * 1.2, "+%d Power" % reward.power, Color(1.0, 0.6, 0.45))
	Sound.play("coins")
	for i in reward.drops.size():
		var item := PlayerData.find_item(reward.drops[i])
		Vfx.loot(self, item.id, i)
		Vfx.damage_number(get_parent(), global_position - Vector3.UP * (1.6 + i * 0.6), "+1 %s" % item.display_name, Color(0.85, 1.0, 0.7))
		var gem := item.id in ["crystal_shard", "golem_core", "pearl", "tide_heart"]
		Sound.play("gem_pickup" if gem else "item_pickup")
	if reward.level_ups > 0:
		_show_level_up()


func _show_level_up() -> void:
	Vfx.level_up(get_parent(), global_position - Vector3(0, 0.8, 0))
	Sound.play("level_up")


func in_town() -> bool:
	return Zones.is_town(GameManager.zone, global_position)


## Falls over, then wakes by the fountain with 1 HP.
func _faint() -> void:
	fainted = true
	_attack_held = false
	_attack_buffered = false
	_dodge_buffered = false
	_skill_buffered = ""
	_swing_left = 0.0
	_impact_left = 0.0
	_dash_left = 0.0
	_aimed.clear()
	GameManager.player_data.hp = 1
	model.play("Death_A")
	get_tree().create_timer(FAINT_TIME).timeout.connect(_wake)


func _wake() -> void:
	if GameManager.zone == "ravenfall":
		global_position = WAKE_SPAWN
		fainted = false
	elif not Net.online:  # online the server sends the hero home
		GameManager.goto_ravenfall()


static func nearest_monster(hero: Node3D, within: float) -> Monster:
	var best: Monster = null
	var best_distance := within
	for monster: Monster in hero.get_tree().get_nodes_in_group("monster"):
		var offset := monster.global_position - hero.global_position
		var distance := Vector2(offset.x, offset.z).length()
		if distance < best_distance:
			best_distance = distance
			best = monster
	return best


func _flat_to(node: Node3D) -> Vector3:
	var offset := node.global_position - global_position
	offset.y = 0.0
	return offset
