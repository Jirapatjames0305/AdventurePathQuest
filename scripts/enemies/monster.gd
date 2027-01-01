class_name Monster
extends CharacterBody3D
## A living monster in the open world (OW3). Wanders round its camp spot,
## notices the hero, chases, winds up (red "!") and strikes, and walks home
## when led too far away. Stats come from EnemyData; Speed sets how fast it
## moves and attacks.
## Online, only the server simulates monsters; clients show puppets that follow
## the server. Everything visible goes through show_event(), so both look alike.

enum State { WANDER, CHASE, WINDUP, CHARGE, RETURN, DEAD }

const AGGRO_RANGE := 7.0
## Gives up the chase this far from home.
const LEASH := 18.0
## Comes at least this near, or a big one would stay out of the hero's reach (2.4 m).
const CLOSE := 2.1
## Gives up the chase after this long against a railing, a wall or a tree, or it
## could be killed from the other side without ever hitting back.
const HELD_TIME := 1.5
const WANDER_RADIUS := 3.0
const WANDER_SPEED := 1.2
const WINDUP_TIME := 0.6
const STRIKE_HALF_ARC := deg_to_rad(60.0)
## Monsters idle while the hero is further away than this.
const SLEEP_RANGE := 45.0
const BOSS_RESPAWN := 300.0
const KNOCKBACK := 5.0
## Monsters have their own physics layer: they bump into the world, the hero
## and each other, but the hero can push past, so a pack can't box them in.
const LAYER := 2
## How fast a slowed monster still is; a boss only loses half as much, and can't be stunned.
const SLOWED := 0.5

var data: EnemyData
var boss := false
var leash := LEASH
var hp := 0
var state := State.WANDER
## Seconds from death until a new one appears. Offline the boss never comes back.
var respawn_time := randf_range(20.0, 30.0)
## Online: the server's id for this monster, and on clients its entry in
## Net.monsters (empty for a simulated monster).
var net_id := 0
var puppet := {}

var _model: CreatureModel
var _radius := 0.55
var _home: Vector3
var _goal: Vector3
var _wait := 0.0
var _asleep := 0.0
var _windup_left := 0.0
var _attack_wait := 0.0
var _held := 0.0
var _held_at := Vector3.ZERO
var _knockback := Vector3.ZERO
var _target: Node3D
## Hero -> damage dealt since the monster was last at full HP.
var _damage_by := {}
var _slow_left := 0.0
var _stun_left := 0.0
## Burning, poisoned or bleeding: {left, next (seconds), damage, hero}, or empty.
var _burn := {}
var _bar: MeshInstance3D
var _alert: Label3D
var _tag: MonsterTag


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
	hp = puppet.hp if puppet else data.max_hp
	_home = global_position
	_goal = _home
	_wait = randf_range(0.5, 4.0)
	var size := 1.4 if boss else 1.0
	var look: Dictionary = CreatureModel.KINDS[data.model]
	_radius = look.get("radius", 1.0 if boss else 0.55)
	var cylinder := CylinderShape3D.new()
	cylinder.radius = _radius
	cylinder.height = 2.0
	var shape := CollisionShape3D.new()
	shape.shape = cylinder
	shape.position.y = 1.0
	add_child(shape)
	if Net.is_server:  # nobody watches it there
		set_process(false)
		if boss:
			respawn_time = BOSS_RESPAWN
		Net.add_monster(self)
		return
	_model = CreatureModel.new()
	_model.kind = data.model
	_model.scale = Vector3.ONE * size
	add_child(_model)
	_build_overhead(look.get("top", 1.6) * size * look.scale + 0.3)
	if puppet:
		_refresh_bar()


func _process(delta: float) -> void:
	if puppet and state != State.DEAD:
		var weight := 1.0 - exp(-12.0 * delta)
		if global_position.distance_to(puppet.position) > 8.0:
			weight = 1.0
		global_position = global_position.lerp(puppet.position, weight)
		rotation.y = lerp_angle(rotation.y, puppet.yaw, weight)


func _physics_process(delta: float) -> void:
	if state == State.DEAD or puppet:
		return
	_suffer(delta)
	if state == State.DEAD:
		return
	if state == State.WANDER:
		_asleep -= delta
		if _asleep > 0.0:
			return
		if not _hero_within(SLEEP_RANGE):
			_asleep = randf_range(0.4, 0.6)  # not every frame: the server has a map for everyone
			return
	if state == State.WANDER or state == State.CHASE:
		_target = _pick_target()
	var to_hero := _flat(_target.global_position - global_position) if is_instance_valid(_target) else Vector3.INF
	_attack_wait -= delta
	velocity = Vector3.ZERO
	match state if _stun_left <= 0.0 else -1:
		State.WANDER: _wander(delta)
		State.CHASE: _chase(to_hero)
		State.WINDUP: _wind_up(delta, to_hero)
		State.CHARGE: _charge(delta)
		State.RETURN: _return_home()
	velocity += _knockback
	_knockback = _knockback.move_toward(Vector3.ZERO, 25.0 * delta)
	if velocity != Vector3.ZERO:
		move_and_slide()
		global_position.y = _home.y


## The hero who has hurt it most, else the nearest one it notices. While
## chasing it keeps after its current target.
func _pick_target() -> Node3D:
	var best: Node3D = null
	var best_damage := -1
	var best_distance := INF
	for hero in _heroes_here():
		var distance := _flat(hero.global_position - global_position).length()
		var damage: int = _damage_by.get(hero, 0)
		if hero.fainted or distance > leash or damage == 0 and distance > AGGRO_RANGE and hero != _target:
			continue
		if damage > best_damage or damage == best_damage and distance < best_distance:
			best = hero
			best_damage = damage
			best_distance = distance
	return best


## The server runs several worlds at once; only heroes in this one count.
func _heroes_here() -> Array:
	return (get_viewport() as Room).heroes.values() if Net.is_server else get_tree().get_nodes_in_group("hero")


func _hero_within(distance: float) -> bool:
	for hero in _heroes_here():
		if hero.global_position.distance_to(global_position) < distance:
			return true
	return false


## Called when a hero's weapon lands.
func take_hit(damage: int, hero: Node3D, push := true) -> void:
	if state == State.DEAD:
		return
	# Damage beyond the HP left doesn't count toward the reward.
	_damage_by[hero] = _damage_by.get(hero, 0) + mini(damage, hp)
	hp = maxi(hp - damage, 0)
	# A blow doesn't interrupt the wind-up, or one monster could never fight back.
	_tell("hurt", [hp, damage, push and state != State.WINDUP])
	if hp == 0:
		_die()
		return
	if push and state != State.WINDUP and not boss:
		_knockback = _flat(global_position - hero.global_position).normalized() * KNOCKBACK
	if state == State.WANDER:
		_target = hero
		state = State.CHASE


## Left behind by a skill: "burn" costs `damage` every second, "slow" and "stun"
## explain themselves. A new one replaces the old one if it lasts longer.
func afflict(what: String, seconds: float, damage: int, hero: Node3D) -> void:
	if state == State.DEAD:
		return
	if boss and what == "stun":
		what = "slow"
	match what:
		"burn":
			if _burn and _burn.left > seconds and _burn.damage >= damage:
				return
			_burn = {"left": seconds, "next": 1.0, "damage": damage, "hero": hero}
		"slow": _slow_left = maxf(_slow_left, seconds)
		"stun": _stun_left = maxf(_stun_left, seconds)
	_tell("afflict", [what, seconds])


func _suffer(delta: float) -> void:
	_slow_left -= delta
	_stun_left -= delta
	if not _burn:
		return
	_burn.left -= delta
	_burn.next -= delta
	if _burn.next <= 0.0:
		_burn.next += 1.0
		if not is_instance_valid(_burn.hero):
			_burn = {}
			return
		take_hit(_burn.damage, _burn.hero, false)
	if _burn and _burn.left <= 0.0:
		_burn = {}


## Shows something here or, from the server, on every player's screen.
func _tell(event: String, value: Variant = null) -> void:
	if Net.is_server:
		Net.tell_monster(self, event, value)
	else:
		show_event(event, value)


func show_event(event: String, value: Variant) -> void:
	match event:
		"windup":
			_alert.show()
			_model.wind_up(value)
		"attack":
			_alert.hide()
			Sound.play_at(_voice() + "_attack", global_position)
		"hurt":
			hp = value[0]
			_refresh_bar()
			_model.hit(value[2])
			var at := global_position + Vector3.UP
			Sound.play_at("hit", at)
			Vfx.hit_spark(get_parent(), at)
			Vfx.damage_number(get_parent(), at + Vector3.UP * 0.8, "-%d" % value[1])
		"afflict":
			SkillVfx.trail(self, 0.3, {"burn": SkillVfx.FIRE, "slow": SkillVfx.WATER, "stun": SkillVfx.STORM}[value[0]], value[1])
		"heal":
			_alert.hide()
			hp = value
			_refresh_bar()
		"die":
			_fall()
			_alert.hide()
			_bar.hide()
			if _tag:
				_tag.queue_free()
			_model.die()
			Sound.play_at(_voice() + "_die", global_position)
			var tween := create_tween()
			tween.tween_property(_model, "position:y", -2.5, 0.8).set_delay(1.2)
			if puppet:
				tween.tween_callback(queue_free)


func _fall() -> void:
	state = State.DEAD
	remove_from_group("monster")
	collision_layer = 0


## Cave monsters sound like their forest relatives, the Alpha like a wolf.
func _voice() -> String:
	return "wolf" if data.model == "alpha" else data.model.trim_prefix("crystal_").trim_prefix("cave_")


func _refresh_bar() -> void:
	_bar.visible = hp < data.max_hp
	_bar.material_override.set_shader_parameter("fill", float(hp) / data.max_hp)


func _wander(delta: float) -> void:
	if _target:
		state = State.CHASE
		return
	_wait -= delta
	if _wait > 0.0:
		return
	if not _walk_to(_goal, WANDER_SPEED) or get_slide_collision_count() > 0:
		_wait = randf_range(1.5, 5.0)
		_goal = _home + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * WANDER_RADIUS


func _chase(to_hero: Vector3) -> void:
	if _target == null or global_position.distance_to(_home) > leash or _is_held():
		_held = 0.0
		state = State.RETURN
		collision_mask = 0  # walks straight home, never stuck behind a tree
		return
	_face(to_hero)
	if to_hero.length() > minf(_reach() * 0.85, CLOSE):
		velocity = to_hero.normalized() * _move_speed()
	else:
		_held = 0.0
		if _attack_wait <= 0.0:
			_start_attack()


## Has it been pushing against the world for HELD_TIME without getting anywhere?
## Bosses have their own answer, see BossMonster.STUCK_MS.
func _is_held() -> bool:
	if global_position.distance_to(_held_at) > 1.0:
		_held_at = global_position
		_held = 0.0
	for i in get_slide_collision_count():
		if not get_slide_collision(i).get_collider() is CharacterBody3D:  # not a hero or another monster
			_held += get_physics_process_delta_time()
			break
	return _held > HELD_TIME and not boss


func _start_attack() -> void:
	_begin_windup(WINDUP_TIME)


func _begin_windup(time: float) -> void:
	state = State.WINDUP
	_windup_left = time
	_tell("windup", time)


## Direction is locked when the wind-up starts, so stepping aside or rolling works.
func _wind_up(delta: float, to_hero: Vector3) -> void:
	_windup_left -= delta
	if _windup_left > 0.0:
		return
	state = State.CHASE
	_attack_wait = clampf(60.0 / data.speed, 1.0, 2.5)
	_land_attack(to_hero)


func _land_attack(to_hero: Vector3) -> void:
	_tell("attack")
	if _target in _heroes_here() and to_hero.length() < _reach() + 0.3 and global_basis.z.angle_to(to_hero) < STRIKE_HALF_ARC:
		_target.take_hit(data.hit_damage())


## Only bosses charge.
func _charge(_delta: float) -> void:
	pass


func _return_home() -> void:
	if not _walk_to(_home, _move_speed()):
		_calm_down()


## At once, when the last hero has left its map.
func go_home() -> void:
	global_position = _home
	_target = null
	_calm_down()


func _calm_down() -> void:
	state = State.WANDER
	collision_mask = 1 | LAYER
	_damage_by.clear()
	_burn = {}
	hp = data.max_hp
	_tell("heal", hp)
	_goal = _home


func _die() -> void:
	_tell("die")
	if Net.is_server:
		_fall()
		Net.reward_kill(self, _damage_by)
	else:
		for hero in _damage_by:
			hero.collect_reward(data, float(_damage_by[hero]) / data.max_hp)
	if boss and not Net.is_server:
		create_tween().tween_callback(queue_free).set_delay(2.0)
		return
	var tween := create_tween()
	tween.tween_interval(maxf(respawn_time, 2.0))
	tween.tween_callback(_respawn)
	tween.tween_callback(queue_free)


## A fresh monster takes this one's place at its home spot.
func _respawn() -> void:
	var monster := Monster.create(data, boss)
	monster.position = _home
	monster.rotation.y = randf() * TAU
	get_parent().add_child(monster)
	if Net.is_server:
		return
	var full := monster._model.scale
	monster._model.scale = full * 0.05
	monster.create_tween().tween_property(monster._model, "scale", full, 0.4)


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
	return minf(2.5 + data.speed * 0.05, 5.5) * (1.0 if _slow_left <= 0.0 else SLOWED if not boss else (1.0 + SLOWED) / 2.0)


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
	_alert.position.y = height + 1.0
	_alert.hide()
	add_child(_alert)
	if not Net.is_server:
		_tag = MonsterTag.new()
		_tag.enemy = data
		_tag.position.y = height + 0.35
		add_child(_tag)
