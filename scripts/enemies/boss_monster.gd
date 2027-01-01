class_name BossMonster
extends Monster
## A boss's fight: claw strikes mixed with telegraphed moves shown in red on
## the ground. SLAM hits everything round it, CHARGE dashes along a straight
## lane, SPIKES come up where each hero stood, WAVE hits all but those close to
## it. Below half HP it pauses less
## between moves.

enum Move { CLAW, SLAM, CHARGE, SPIKES, WAVE }

## CreatureModel kind -> how that boss fights.
const KITS := {
	"alpha": {"pattern": [Move.CLAW, Move.CLAW, Move.SLAM, Move.CLAW, Move.CHARGE], "roar": "alpha_roar",
		"slam_radius": 4.0, "slam_windup": 1.1, "slam_damage": 2.0},
	"golem": {"pattern": [Move.CLAW, Move.CLAW, Move.SLAM, Move.CLAW, Move.SPIKES], "roar": "golem_roar",
		"slam_radius": 5.0, "slam_windup": 1.3, "slam_damage": 2.5},
	"kraken": {"pattern": [Move.CLAW, Move.WAVE, Move.CLAW, Move.SLAM, Move.SPIKES], "roar": "kraken_roar",
		"slam_radius": 5.5, "slam_windup": 1.3, "slam_damage": 2.5},
}
const CHARGE_LENGTH := 9.0
const CHARGE_WINDUP := 0.9
const CHARGE_SPEED := 16.0
const CHARGE_DAMAGE := 1.5
## A boss that knows SPIKES uses them on a target further away than SPIKES_FAR
## instead of only walking after it, on every hero within SPIKES_RANGE. So it
## does if it has come no nearer for STUCK_MS, held up by a chest or a tree.
const SPIKES_FAR := 6.0
const SPIKES_RANGE := 14.0
const STUCK_MS := 1500
const SPIKES_RADIUS := 2.2
const SPIKES_WINDUP := 1.2
const SPIKES_DAMAGE := 1.5
## Within WAVE_INNER of its middle the wave passes over a hero.
const WAVE_INNER := 4.5
const WAVE_RADIUS := 10.0
const WAVE_WINDUP := 1.5
const WAVE_DAMAGE := 2.0
const DANGER := Color(0.95, 0.05, 0.06)
const SAFE := Color(0.6, 1.0, 1.0)
## Further than other monsters, or a hero who keeps jumping back leads it home.
const BOSS_LEASH := 26.0
const ENRAGED_PAUSE := 0.6

var kit: Dictionary

var _step := 0
var _nearest := INF  # to its target since its last move
var _nearest_at := 0  # ms
var _move := Move.CLAW
var _charge_left := 0.0
var _slam_mark: MeshInstance3D
var _charge_mark: MeshInstance3D
var _wave_mark: MeshInstance3D
var _spike_spots := []
var _spike_marks: Array[MeshInstance3D] = []


func _ready() -> void:
	super()
	leash = BOSS_LEASH
	kit = KITS[data.model]
	_slam_mark = _mark(_disc(kit.slam_radius), Vector3(0, 0.05, 0), [kit.slam_radius])
	var lane := BoxMesh.new()
	lane.size = Vector3(_radius * 2.0 + 0.8, 0.02, CHARGE_LENGTH)
	_charge_mark = _mark(lane, Vector3(0, 0.05, CHARGE_LENGTH / 2.0))
	_wave_mark = _mark(_ring(WAVE_INNER, WAVE_RADIUS), Vector3(0, 0.05, 0), [WAVE_RADIUS])
	_wave_mark.add_child(_rim(WAVE_INNER, SAFE))


func _chase(to_hero: Vector3) -> void:
	var distance := to_hero.length()
	if distance < _nearest - 0.3:
		_nearest = distance
		_nearest_at = Time.get_ticks_msec()
	if _target and _attack_wait <= 0.0 and Move.SPIKES in kit.pattern and distance < SPIKES_RANGE and global_position.distance_to(_home) <= leash:
		var stuck := Time.get_ticks_msec() - _nearest_at > STUCK_MS and distance > _reach()
		if stuck or distance > SPIKES_FAR:
			# A boss that also knows the WAVE takes turns, if it would reach.
			var turn: bool = Move.WAVE in kit.pattern and _move == Move.SPIKES and distance > WAVE_INNER and distance < WAVE_RADIUS
			_start_move(Move.WAVE if turn else Move.SPIKES)
			return
	super(to_hero)


func _start_attack() -> void:
	_step += 1
	_start_move(kit.pattern[(_step - 1) % kit.pattern.size()])


func _start_move(move: Move) -> void:
	_move = move
	_nearest = INF
	match _move:
		Move.CLAW: _begin_windup(WINDUP_TIME)
		Move.SLAM: _begin_windup(kit.slam_windup)
		Move.CHARGE: _begin_windup(CHARGE_WINDUP)
		Move.SPIKES: _begin_windup(SPIKES_WINDUP)
		Move.WAVE: _begin_windup(WAVE_WINDUP)
	_tell("mark", _move)
	if _move == Move.SPIKES:
		_spike_spots = []
		for hero in _heroes_here():
			var spot := Vector3(hero.global_position.x, _home.y, hero.global_position.z)
			if not hero.fainted and spot.distance_to(global_position) < SPIKES_RANGE:
				_spike_spots.append(spot)
		_tell("spikes", _spike_spots)


func _land_attack(to_hero: Vector3) -> void:
	match _move:
		Move.CLAW:
			super(to_hero)
		Move.SLAM:
			_tell("slam")
			_hit_heroes([global_position], kit.slam_radius, kit.slam_damage)
		Move.CHARGE:
			_tell("charge")
			state = State.CHARGE
			_charge_left = CHARGE_LENGTH / CHARGE_SPEED
		Move.SPIKES:
			_tell("erupt", _spike_spots)
			_hit_heroes(_spike_spots, SPIKES_RADIUS, SPIKES_DAMAGE)
		Move.WAVE:
			_tell("wave")
			_hit_heroes([global_position], WAVE_RADIUS, WAVE_DAMAGE, WAVE_INNER)
	if hp * 2 < data.max_hp:
		_attack_wait *= ENRAGED_PAUSE


func _charge(delta: float) -> void:
	_charge_left -= delta
	velocity = global_basis.z * CHARGE_SPEED
	if _hit_heroes([global_position], _radius + 0.8, CHARGE_DAMAGE):
		_charge_left = 0.0
	if _charge_left <= 0.0:
		state = State.CHASE


## Strikes every hero within `reach` of one of `spots`, but not nearer than
## `least`, once each. Returns whether there was one.
func _hit_heroes(spots: Array, reach: float, factor: float, least := 0.0) -> bool:
	var any := false
	for hero in _heroes_here():
		if spots.any(func(spot: Vector3) -> bool:
				var distance := _flat(hero.global_position - spot).length()
				return distance < reach and distance >= least):
			hero.take_hit(roundi(data.hit_damage() * factor))
			any = true
	return any


func show_event(event: String, value: Variant) -> void:
	super(event, value)
	match event:
		"mark":
			_slam_mark.visible = value == Move.SLAM
			_charge_mark.visible = value == Move.CHARGE
			_wave_mark.visible = value == Move.WAVE
			_model.start_move(["Punch", "Slam", "", "Roar", "Wave"][value], [WINDUP_TIME, kit.slam_windup, CHARGE_WINDUP, SPIKES_WINDUP, WAVE_WINDUP][value])
			if value != Move.CLAW:
				Sound.play_at(kit.roar, global_position)
		"spikes":
			for spot in value:
				var mark := _mark(_disc(SPIKES_RADIUS), Vector3.ZERO, [SPIKES_RADIUS])
				mark.top_level = true  # stays where the hero was
				mark.global_position = spot + Vector3(0, 0.05, 0)
				mark.show()
				_spike_marks.append(mark)
		"erupt":
			_clear_spikes()
			for spot in value:
				if data.model == "kraken":
					Vfx.geyser(get_parent(), spot, SPIKES_RADIUS)
					Sound.play_at("geyser", spot)
				else:
					Vfx.crystal_spikes(get_parent(), spot, SPIKES_RADIUS)
					Sound.play_at("skill_magic", spot)
		"slam":
			Vfx.shockwave(get_parent(), global_position, kit.slam_radius)
			Sound.play_at("golem_slam", global_position)
		"wave":
			Vfx.wave(get_parent(), global_position, WAVE_INNER, WAVE_RADIUS)
			Sound.play_at("wave", global_position)
		"charge":
			Sound.play_at("wolf_attack", global_position)
		"die":
			var hero: Player = get_tree().get_first_node_in_group("player")
			if hero and hero.global_position.distance_to(global_position) < Sound.BOSS_RANGE:
				Sound.victory()
	if event in ["die", "heal"]:
		_clear_spikes()
	if event in ["slam", "charge", "attack", "erupt", "wave", "die", "heal"]:
		_alert.hide()
		_slam_mark.hide()
		_charge_mark.hide()
		_wave_mark.hide()


func _clear_spikes() -> void:
	for mark in _spike_marks:
		mark.queue_free()
	_spike_marks.clear()


func _disc(radius: float) -> CylinderMesh:
	var disc := CylinderMesh.new()
	disc.top_radius = radius
	disc.bottom_radius = radius
	disc.height = 0.02
	return disc


## A flat ring.
func _ring(inner: float, outer: float) -> ArrayMesh:
	const SIDES := 64
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in SIDES:
		var a := Vector3.RIGHT.rotated(Vector3.UP, -TAU * i / SIDES)
		var b := Vector3.RIGHT.rotated(Vector3.UP, -TAU * (i + 1) / SIDES)
		for corner in [a * inner, a * outer, b * outer, a * inner, b * outer, b * inner]:
			st.set_normal(Vector3.UP)
			st.add_vertex(corner)
	return st.commit()


## A bright line at the edge of a mark.
func _rim(radius: float, color: Color) -> MeshInstance3D:
	return _flat_piece(_ring(radius - 0.18, radius), Color(color, 0.9))


## A red place on the ground, with a line along the circles in `rims`.
func _mark(mesh: Mesh, at: Vector3, rims := []) -> MeshInstance3D:
	var mark := _flat_piece(mesh, Color(DANGER, 0.42))
	for radius in rims:
		mark.add_child(_rim(radius, DANGER))
	mark.position = at
	mark.hide()
	add_child(mark)
	return mark


func _flat_piece(mesh: Mesh, color: Color) -> MeshInstance3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = color
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.material_override = material
	piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return piece
