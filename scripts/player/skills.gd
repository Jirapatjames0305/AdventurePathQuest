class_name Skills
## The hero's three skills, the same for every class. Cooldowns only, no MP.
## Player plays them; online the server checks level, cooldown, reach and
## damage (Net._swing).

const DASH_SPEED := 20.0
const DASH_RANGE := 6.0
## `damage` multiplies a normal hit; `half_arc` in degrees (180 = all round);
## `time` is the whole move, `impact` the part of it before the blow lands.
## The dash lands when it arrives, so its times depend on the distance.
const ALL := {
	"sweep": {"action": "skill_q", "key": "Q", "name": "Sweep", "icon": "🌀", "level": 2, "cooldown": 5.0,
		"damage": 1.5, "reach": 3.5, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spin", "time": 0.6, "impact": 0.45},
	"dash": {"action": "skill_e", "key": "E", "name": "Dash Strike", "icon": "⚡", "level": 4, "cooldown": 8.0,
		"damage": 2.0, "reach": 2.5, "half_arc": 180.0, "anim": "1H_Melee_Attack_Stab"},
	"finisher": {"action": "skill_r", "key": "R", "name": "Finisher", "icon": "💥", "level": 7, "cooldown": 30.0,
		"damage": 6.0, "reach": 4.0, "half_arc": 100.0, "anim": "2H_Melee_Attack_Chop", "time": 0.9, "impact": 0.55},
}


static func damage(id: String, data: PlayerData) -> int:
	return roundi(data.hit_damage() * ALL[id].damage)


## The look of a blow landing, for this hero and for other players' heroes.
static func show_impact(id: String, hero: Node3D) -> void:
	var feet := hero.global_position - Vector3(0, 0.8, 0)
	match id:
		"sweep": Vfx.shockwave(hero.get_parent(), feet, ALL.sweep.reach, Color(0.5, 0.85, 1.0))
		"dash": Vfx.hit_spark(hero.get_parent(), hero.global_position + hero.global_basis.z, Color(0.6, 0.9, 1.0))
		"finisher":
			Sound.play_at("skill_finisher", hero.global_position)
			Vfx.shockwave(hero.get_parent(), feet + hero.global_basis.z * 1.5, 3.0, Vfx.GOLD)
			Vfx.hit_spark(hero.get_parent(), hero.global_position + hero.global_basis.z * 1.5)
