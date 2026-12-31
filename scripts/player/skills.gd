class_name Skills
## The heroes' moves: each job has its own Q, E and R besides its normal
## attack, and a beginner only a Q. Cooldowns only, no MP.
## Player plays them; online the server checks class, level, cooldown, reach
## and damage (Net._swing).

const DASH_SPEED := 20.0
## What each key needs, the same for every job.
const KEYS := {
	"Q": {"action": "skill_q", "level": 10, "cooldown": 5.0},
	"E": {"action": "skill_e", "level": 15, "cooldown": 8.0},
	"R": {"action": "skill_r", "level": 22, "cooldown": 30.0},
}
## CharacterModel id -> its skills.
const OF := {
	"beginner": ["heavy"],
	"knight": ["sweep", "charge", "finisher"],
	"mage": ["fireball", "burst", "meteor"],
	"rogue": ["knives", "shadow", "assassinate"],
	"barbarian": ["whirlwind", "leap", "quake"],
	"archer": ["volley", "evade", "rain"],
}
## `damage` multiplies a normal hit; `half_arc` in degrees (180 = all round);
## `time` is the whole move, `impact` the part of it before the blow lands.
## Optional:
##   area     bursts this wide on the nearest monster within `reach`, not round the hero
##   targets  the most monsters it hits
##   dash     rushes up to this far to the nearest monster and lands on arrival,
##            so it has no `time`
##   retreat  jumps back this far after the blow
##   level    unlocks then, not at the level of its key
##   guard    if it hits, the hero takes half damage for this many seconds
##   second   what class 2 of the job changes, see spec()
## `anim` must differ within a class: other players' screens go by it.
const ALL := {
	# Normal attacks: see basic(). They have no key, and last PlayerData.swing_time().
	"strike": {"damage": 1.0, "reach": 2.4, "half_arc": 75.0, "anim": "1H_Melee_Attack_Slice_Horizontal", "impact": 0.45},
	"shot": {"damage": 0.85, "reach": 9.0, "half_arc": 20.0, "anim": "Bow_Shoot", "impact": 0.6, "targets": 1},

	"heavy": {"key": "Q", "name": "Heavy Blow", "level": 3,
		"damage": 1.8, "reach": 2.6, "half_arc": 75.0, "anim": "2H_Melee_Attack_Chop", "time": 0.8, "impact": 0.55},

	"sweep": {"key": "Q", "name": "Sweep",
		"damage": 1.5, "reach": 3.5, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spin", "time": 0.6, "impact": 0.45,
		"second": {"damage": 2.0, "reach": 4.2}},
	"charge": {"key": "E", "name": "Shoulder Charge",
		"damage": 1.5, "reach": 2.5, "half_arc": 180.0, "anim": "Block_Attack", "dash": 6.0, "guard": 3.0,
		"second": {"damage": 2.0, "guard": 5.0}},
	"finisher": {"key": "R", "name": "Finisher",
		"damage": 6.0, "reach": 4.0, "half_arc": 100.0, "anim": "2H_Melee_Attack_Chop", "time": 0.9, "impact": 0.55,
		"second": {"damage": 8.0, "reach": 5.0}},

	"fireball": {"key": "Q", "name": "Fireball",
		"damage": 1.5, "reach": 9.0, "area": 2.5, "anim": "Spellcast_Shoot", "time": 0.6, "impact": 0.7,
		"second": {"damage": 2.0, "area": 3.2}},
	"burst": {"key": "E", "name": "Arcane Burst",
		"damage": 2.0, "reach": 3.5, "half_arc": 180.0, "anim": "Dodge_Backward", "time": 0.4, "impact": 0.0, "retreat": 5.0,
		"second": {"damage": 2.6, "reach": 4.5}},
	"meteor": {"key": "R", "name": "Meteor",
		"damage": 5.0, "reach": 10.0, "area": 3.5, "anim": "Spellcast_Long", "time": 1.1, "impact": 0.75,
		"second": {"damage": 6.5, "area": 4.5}},

	"knives": {"key": "Q", "name": "Fan of Knives",
		"damage": 1.5, "reach": 7.0, "half_arc": 35.0, "anim": "Throw", "time": 0.6, "impact": 0.45,
		"second": {"damage": 2.0, "half_arc": 50.0}},
	"shadow": {"key": "E", "name": "Shadow Dash",
		"damage": 2.0, "reach": 2.5, "half_arc": 180.0, "anim": "1H_Melee_Attack_Stab", "dash": 9.0,
		"second": {"damage": 2.6, "dash": 11.0}},
	"assassinate": {"key": "R", "name": "Assassinate",
		"damage": 8.0, "reach": 3.5, "half_arc": 100.0, "anim": "Dualwield_Melee_Attack_Chop", "time": 0.6, "impact": 0.5, "targets": 1,
		"second": {"damage": 11.0}},

	"whirlwind": {"key": "Q", "name": "Whirlwind",
		"damage": 1.3, "reach": 4.5, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spinning", "time": 0.6, "impact": 0.45,
		"second": {"damage": 1.8, "reach": 5.2}},
	"leap": {"key": "E", "name": "Leap Slam",
		"damage": 1.6, "reach": 3.5, "half_arc": 180.0, "anim": "Jump_Full_Short", "dash": 6.0,
		"second": {"damage": 2.1, "reach": 4.5}},
	"quake": {"key": "R", "name": "Earthquake",
		"damage": 4.5, "reach": 6.0, "half_arc": 180.0, "anim": "2H_Melee_Attack_Chop", "time": 0.9, "impact": 0.55,
		"second": {"damage": 6.0, "reach": 7.0}},

	"volley": {"key": "Q", "name": "Arrow Fan",
		"damage": 1.4, "reach": 9.0, "half_arc": 28.0, "anim": "Bow_Fan", "time": 0.6, "impact": 0.6,
		"second": {"damage": 1.9, "half_arc": 38.0}},
	"evade": {"key": "E", "name": "Evasive Shot",
		"damage": 1.8, "reach": 8.0, "half_arc": 35.0, "anim": "Dodge_Backward", "time": 0.4, "impact": 0.25, "retreat": 5.0,
		"second": {"damage": 2.4, "half_arc": 45.0}},
	"rain": {"key": "R", "name": "Rain of Arrows",
		"damage": 4.5, "reach": 11.0, "area": 4.0, "anim": "Bow_Up", "time": 1.0, "impact": 0.85,
		"second": {"damage": 6.0, "area": 5.0}},
}

const FIRE := Color(1.0, 0.5, 0.15)
const ARCANE := Color(0.75, 0.5, 1.0)
const STEEL := Color(0.6, 0.9, 1.0)
const WIND := Color(0.6, 1.0, 0.7)


## The normal attack of a class.
static func basic(character: String) -> String:
	return "shot" if character == "archer" else "strike"


## A move as a hero of this class makes it.
static func spec(id: String, rank: int) -> Dictionary:
	return ALL[id].merged(ALL[id].get("second", {}), true) if rank > 1 else ALL[id]


static func damage(id: String, data: PlayerData) -> int:
	return roundi(data.hit_damage() * spec(id, data.rank).damage * (1.0 if ALL[id].has("key") else data.pace()))


## The level at which a skill unlocks.
static func level(id: String) -> int:
	return ALL[id].get("level", KEYS[ALL[id].key].level)


## The furthest a monster it hits can be from the hero.
static func full_reach(move: Dictionary) -> float:
	return move.reach + move.get("area", 0.0)


## Where an `area` skill comes down. It follows the monster until it lands.
static func aim(move: Dictionary, hero: Node3D, facing: Vector3) -> Dictionary:
	var ahead := hero.global_position + facing * 5.0 - Vector3(0, 0.8, 0)
	return {"target": Player.nearest_monster(hero, move.reach), "at": ahead}


static func spot(aimed: Dictionary) -> Vector3:
	if is_instance_valid(aimed.target):
		aimed.at = aimed.target.global_position
	return aimed.at


## What flies towards its target before the blow lands, `impact` seconds from now.
static func show_start(id: String, move: Dictionary, hero: Node3D, aimed: Dictionary, impact: float) -> void:
	match id:
		"fireball": Vfx.missile(hero.get_parent(), hero.global_position + hero.global_basis.z * 0.6, spot.bind(aimed), aimed, impact, 0.45, 0.35)
		"meteor": Vfx.missile(hero.get_parent(), spot(aimed) + Vector3(-4, 11, -4), spot.bind(aimed), aimed, impact, 0.6, 0.9)
		"shot": Vfx.arrow(hero, func() -> Vector3: return spot(aimed) + Vector3.UP * 0.8, aimed, impact, 0.12)
		"volley", "evade":
			for i in 5:
				var way := hero.global_basis.z.rotated(Vector3.UP, deg_to_rad(move.half_arc) * (i - 2) / 2.0)
				var to: Vector3 = hero.global_position + way * move.reach
				Vfx.arrow(hero, func() -> Vector3: return to, aimed, impact + 0.05, 0.14)
		"rain":
			for i in 16:
				var off: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * move.area * sqrt(i / 16.0)
				Vfx.arrow(hero, func() -> Vector3: return spot(aimed) + off, aimed, impact + (i % 4) * 0.05, 0.25, Vector3(-3, 9, -3))


## The look of a blow landing, for this hero and for other players' heroes.
static func show_impact(id: String, move: Dictionary, hero: Node3D, aimed: Dictionary) -> void:
	var world := hero.get_parent()
	var at := hero.global_position
	var feet := at - Vector3(0, 0.8, 0)
	var ahead := hero.global_basis.z
	match id:
		"sweep", "whirlwind": Vfx.shockwave(world, feet, move.reach, Color(0.5, 0.85, 1.0))
		"heavy":
			Sound.play_at("golem_slam", at)
			Vfx.hit_spark(world, at + ahead * 1.2)
		"charge", "shadow": Vfx.hit_spark(world, at + ahead, STEEL)
		"finisher":
			Sound.play_at("skill_finisher", at)
			Vfx.shockwave(world, feet + ahead * 1.5, move.reach * 0.75, Vfx.GOLD)
			Vfx.hit_spark(world, at + ahead * 1.5)
		"fireball": Vfx.explosion(world, spot(aimed), move.area, FIRE)
		"burst":
			Sound.play_at("skill_magic", at)
			Vfx.explosion(world, feet, move.reach, ARCANE)
		"meteor":
			Sound.play_at("skill_finisher", spot(aimed))
			Vfx.explosion(world, spot(aimed), move.area, FIRE)
		"knives": Vfx.knives(world, at, ahead, move.reach, move.half_arc)
		"rain": Vfx.explosion(world, spot(aimed), move.area, WIND)
		"assassinate":
			Sound.play_at("skill_finisher", at)
			Vfx.hit_spark(world, at + ahead * 1.2, Color(1.0, 0.3, 0.45))
		"leap":
			Sound.play_at("golem_slam", at)
			Vfx.shockwave(world, feet, move.reach, FIRE)
		"quake":
			Sound.play_at("golem_slam", at)
			Vfx.shockwave(world, feet, move.reach * 0.6, FIRE)
			Vfx.explosion(world, feet, move.reach, FIRE)
