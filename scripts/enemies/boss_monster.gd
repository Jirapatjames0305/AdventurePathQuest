class_name BossMonster
extends Monster
## A boss's fight: claw strikes mixed with telegraphed moves shown in red on
## the ground. SLAM hits everything round it, CHARGE dashes along a straight
## lane, SPIKES come up where each hero stood. Below half HP it pauses less
## between moves.

enum Move { CLAW, SLAM, CHARGE, SPIKES }

## CreatureModel kind -> how that boss fights.
const KITS := {
	"alpha": {"pattern": [Move.CLAW, Move.CLAW, Move.SLAM, Move.CLAW, Move.CHARGE], "roar": "alpha_roar",
		"slam_radius": 4.0, "slam_windup": 1.1, "slam_damage": 2.0},
	"golem": {"pattern": [Move.CLAW, Move.CLAW, Move.SLAM, Move.CLAW, Move.SPIKES], "roar": "golem_roar",
		"slam_radius": 5.0, "slam_windup": 1.3, "slam_damage": 2.5},
}
const CHARGE_LENGTH := 9.0
const CHARGE_WINDUP := 0.9
const CHARGE_SPEED := 16.0
const CHARGE_DAMAGE := 1.5
## A boss that knows SPIKES uses them on a target further away than SPIKES_FAR
## instead of only walking after it, on every hero within SPIKES_RANGE.
const SPIKES_FAR := 6.0
const SPIKES_RANGE := 14.0
const SPIKES_RADIUS := 2.2
const SPIKES_WINDUP := 1.2
const SPIKES_DAMAGE := 1.5
const ENRAGED_PAUSE := 0.6

var kit: Dictionary

var _step := 0
var _move := Move.CLAW
var _charge_left := 0.0
var _slam_mark: MeshInstance3D
var _charge_mark: MeshInstance3D
var _spike_spots := []
var _spike_marks: Array[MeshInstance3D] = []


func _ready() -> void:
	super()
	kit = KITS[data.model]
	_slam_mark = _mark(_disc(kit.slam_radius), Vector3(0, 0.05, 0))
	var lane := BoxMesh.new()
	lane.size = Vector3(_radius * 2.0 + 0.8, 0.02, CHARGE_LENGTH)
	_charge_mark = _mark(lane, Vector3(0, 0.05, CHARGE_LENGTH / 2.0))


func _chase(to_hero: Vector3) -> void:
	if _target and _attack_wait <= 0.0 and Move.SPIKES in kit.pattern and to_hero.length() > SPIKES_FAR and to_hero.length() < SPIKES_RANGE and global_position.distance_to(_home) <= LEASH:
		_start_move(Move.SPIKES)
		return
	super(to_hero)


func _start_attack() -> void:
	_step += 1
	_start_move(kit.pattern[(_step - 1) % kit.pattern.size()])


func _start_move(move: Move) -> void:
	_move = move
	match _move:
		Move.CLAW: _begin_windup(WINDUP_TIME)
		Move.SLAM: _begin_windup(kit.slam_windup)
		Move.CHARGE: _begin_windup(CHARGE_WINDUP)
		Move.SPIKES: _begin_windup(SPIKES_WINDUP)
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
	if hp * 2 < data.max_hp:
		_attack_wait *= ENRAGED_PAUSE


func _charge(delta: float) -> void:
	_charge_left -= delta
	velocity = global_basis.z * CHARGE_SPEED
	if _hit_heroes([global_position], _radius + 0.8, CHARGE_DAMAGE):
		_charge_left = 0.0
	if _charge_left <= 0.0:
		state = State.CHASE


## Strikes every hero within `reach` of one of `spots`, once each. Returns
## whether there was one.
func _hit_heroes(spots: Array, reach: float, factor: float) -> bool:
	var any := false
	for hero in _heroes_here():
		if spots.any(func(spot: Vector3) -> bool: return _flat(hero.global_position - spot).length() < reach):
			hero.take_hit(roundi(data.hit_damage() * factor))
			any = true
	return any


func show_event(event: String, value: Variant) -> void:
	super(event, value)
	match event:
		"mark":
			_slam_mark.visible = value == Move.SLAM
			_charge_mark.visible = value == Move.CHARGE
			_model.start_move(["Punch", "Slam", "", "Roar"][value], [WINDUP_TIME, kit.slam_windup, CHARGE_WINDUP, SPIKES_WINDUP][value])
			if value != Move.CLAW:
				Sound.play_at(kit.roar, global_position)
		"spikes":
			for spot in value:
				var mark := _mark(_disc(SPIKES_RADIUS), Vector3.ZERO)
				mark.top_level = true  # stays where the hero was
				mark.global_position = spot + Vector3(0, 0.05, 0)
				mark.show()
				_spike_marks.append(mark)
		"erupt":
			_clear_spikes()
			for spot in value:
				Vfx.crystal_spikes(get_parent(), spot, SPIKES_RADIUS)
				Sound.play_at("skill_magic", spot)
		"slam":
			_model.attack()
			Vfx.shockwave(get_parent(), global_position, kit.slam_radius)
			Sound.play_at("golem_slam", global_position)
		"charge":
			Sound.play_at("wolf_attack", global_position)
		"die":
			var hero: Player = get_tree().get_first_node_in_group("player")
			if hero and hero.global_position.distance_to(global_position) < Sound.BOSS_RANGE:
				Sound.victory()
	if event == "die":
		_clear_spikes()
	if event in ["slam", "charge", "attack", "erupt", "die"]:
		_alert.hide()
		_slam_mark.hide()
		_charge_mark.hide()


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
