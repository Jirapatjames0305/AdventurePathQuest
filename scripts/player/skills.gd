class_name Skills
## The heroes' moves. Keys 1 to 5 hold the five skills of the weapon in hand:
## three of its own (1, 2 and 5) and two that the whole job shares (3 and 4). A
## beginner has one. Cooldowns only, no MP.
## Player plays them; online the server checks weapon, level, cooldown, reach
## and damage (Net._swing).

const DASH_SPEED := 20.0
## A skill starts at level 1 and is raised with skill points, one per hero level;
## see PlayerData.raise_skill(). Each level adds this part of its first damage.
const MAX_LEVEL := 20
const LEVEL_DAMAGE := 0.05
## What a class 2 hero's skill multiplies its damage by, if it has no `second`.
const SECOND_DAMAGE := 1.3
## More damage while roused (Battle Cry).
const ROUSED := 0.25
## A burn costs this part of the blow every second.
const BURN := 0.15
## What each of the five keys needs, the same for every job.
const SLOTS := [
	{"level": 10, "cooldown": 5.0},
	{"level": 12, "cooldown": 7.0},
	{"level": 15, "cooldown": 8.0},
	{"level": 18, "cooldown": 18.0},
	{"level": 22, "cooldown": 30.0},
]
## CharacterModel id -> kind of weapon (ItemData.kind) -> the skills on keys 1 to 5.
## The first kind is that of the job's first weapon.
const BARS := {
	"beginner": {"": ["heavy"]},
	"knight": {
		"sword": ["flurry", "thrust", "charge", "warcry", "swordstorm"],
		"greatsword": ["sweep", "cleave", "charge", "warcry", "finisher"]},
	"mage": {
		"fire": ["fireball", "flamewave", "burst", "ward", "meteor"],
		"water": ["waterorb", "geyser", "burst", "ward", "tidal"],
		"lightning": ["bolt", "chain", "burst", "ward", "thunder"]},
	"rogue": {
		"dagger": ["knives", "venom", "shadow", "smoke", "knifestorm"],
		"katar": ["cross", "frenzy", "shadow", "smoke", "assassinate"]},
	"barbarian": {
		"axe": ["whirlwind", "axethrow", "leap", "roar", "bloodstorm"],
		"hammer": ["smash", "tremor", "leap", "roar", "quake"]},
	"archer": {
		"bow": ["volley", "pin", "evade", "snare", "rain"],
		"crossbow": ["rapid", "firebolt", "evade", "snare", "barrage"]},
}
## The passives beside a job's two shared skills, and the row of its own below them.
const COMMON := {
	"knight": ["armour", "leech", ["might", "tough", "basic", "boss"]],
	"mage": ["opener", "leech", ["might", "mind", "tough", "boss"]],
	"rogue": ["feet", "gold", ["might", "haste", "opener", "finish"]],
	"barbarian": ["leech", "armour", ["might", "tough", "haste", "fury"]],
	"archer": ["feet", "opener", ["might", "basic", "haste", "boss"]],
}
## What changes one skill, "sweep_wide". `each` is what one level adds.
const UPGRADES := {
	"wide": {"name": "Wide %s", "about": "Hits monsters further away", "effect": "Range +%s%%", "each": 6.0, "max": 5},
	"quick": {"name": "Quick %s", "about": "Ready again sooner", "effect": "Cooldown -%s%%", "each": 6.0, "max": 5},
	"far": {"name": "Far %s", "about": "Rushes at monsters further away", "effect": "Dash +%s m", "each": 0.5, "max": 5},
	"guard": {"name": "Steady %s", "about": "You take half damage for longer", "effect": "Guard +%s s", "each": 0.6, "max": 5},
	"pierce": {"name": "Twin %s", "about": "Strikes more monsters at once", "effect": "Monsters hit +%s", "each": 1.0, "max": 2},
	"linger": {"name": "Lasting %s", "about": "Burning, slowing or stunning lasts longer", "effect": "Lasts +%s%%", "each": 12.0, "max": 5},
}
## What always works. Those named like a kind of weapon count while it is in hand.
const PASSIVES := {
	"might": {"name": "Might", "about": "You hit harder with everything", "effect": "All damage +%s%%", "each": 1.5, "max": 10},
	"basic": {"name": "Weapon Mastery", "about": "Stronger normal attacks", "effect": "Normal attacks +%s%%", "each": 4.0, "max": 10},
	"haste": {"name": "Swift Hands", "about": "Faster normal attacks", "effect": "Attack speed +%s%%", "each": 2.0, "max": 10},
	"mind": {"name": "Clear Mind", "about": "All skills are ready again sooner", "effect": "All cooldowns -%s%%", "each": 1.5, "max": 10},
	"tough": {"name": "Toughness", "about": "You can take more", "effect": "Max HP +%s", "each": 30.0, "max": 10},
	"armour": {"name": "Iron Skin", "about": "Monsters hurt you less", "effect": "Damage taken -%s%%", "each": 2.0, "max": 10},
	"leech": {"name": "Second Wind", "about": "Every kill heals you", "effect": "%s%% of your HP per kill", "each": 0.5, "max": 10},
	"boss": {"name": "Giant Slayer", "about": "Stronger against bosses", "effect": "Damage to bosses +%s%%", "each": 2.0, "max": 10},
	"opener": {"name": "First Strike", "about": "Stronger against monsters nobody has hurt yet", "effect": "Damage at full HP +%s%%", "each": 4.0, "max": 10},
	"finish": {"name": "Executioner", "about": "Stronger against monsters below 30% HP", "effect": "Damage to the weakened +%s%%", "each": 3.0, "max": 10},
	"fury": {"name": "Fury", "about": "Stronger while you are below half your HP", "effect": "Damage when hurt +%s%%", "each": 3.0, "max": 10},
	"feet": {"name": "Light Feet", "about": "You walk and run faster", "effect": "Move speed +%s%%", "each": 1.0, "max": 10},
	"gold": {"name": "Scavenger", "about": "More gold from monsters", "effect": "Gold +%s%%", "each": 2.0, "max": 10},
	"sword": {"name": "Sword Mastery", "about": "Stronger with a sword in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"greatsword": {"name": "Greatsword Mastery", "about": "Stronger with a greatsword in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"fire": {"name": "Fire Mastery", "about": "Stronger with a fire staff in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"water": {"name": "Water Mastery", "about": "Stronger with a water staff in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"lightning": {"name": "Lightning Mastery", "about": "Stronger with a lightning staff in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"dagger": {"name": "Dagger Mastery", "about": "Stronger with daggers in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"katar": {"name": "Katar Mastery", "about": "Stronger with katars in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"axe": {"name": "Axe Mastery", "about": "Stronger with an axe in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"hammer": {"name": "Hammer Mastery", "about": "Stronger with a hammer in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"bow": {"name": "Bow Mastery", "about": "Stronger with a bow in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
	"crossbow": {"name": "Crossbow Mastery", "about": "Stronger with crossbows in hand", "effect": "Damage +%s%%", "each": 2.0, "max": 10},
}
## `damage` multiplies a normal hit; `half_arc` in degrees (180 = all round);
## `time` is the whole move, `impact` the part of it before the blow lands;
## `ups` the two UPGRADES it can have.
## Optional:
##   area     bursts this wide on the nearest monster within `reach`, not round the hero
##   targets  the most monsters it hits, the nearest first
##   dash     rushes up to this far to the nearest monster and lands on arrival,
##            so it has no `time`
##   retreat  jumps back this far after the blow
##   level    unlocks then, not at the level of its slot
##   guard    if it hits, the hero takes half damage for this many seconds
##   does     burn, slow or stun, and for how many seconds: see Monster.afflict()
##   self     hits nobody: `guard` and `rouse` (more damage) come at once, and
##            last longer with each level
##   second   what class 2 of the job changes, see spec()
const ALL := {
	# Normal attacks: see basic(). They have no slot, and last PlayerData.swing_time().
	"strike": {"damage": 1.0, "reach": 2.4, "half_arc": 75.0, "anim": "1H_Melee_Attack_Slice_Horizontal", "impact": 0.45},
	"hew": {"damage": 1.0, "reach": 3.0, "half_arc": 75.0, "anim": "2H_Melee_Attack_Chop", "impact": 0.5},
	"claw": {"damage": 1.0, "reach": 2.4, "half_arc": 75.0, "anim": "Dualwield_Melee_Attack_Chop", "impact": 0.45},
	"shot": {"damage": 0.85, "reach": 9.0, "half_arc": 20.0, "anim": "Bow_Shoot", "impact": 0.6, "targets": 1},
	"dart": {"damage": 0.85, "reach": 8.0, "half_arc": 20.0, "anim": "Spellcast_Shoot", "impact": 0.5, "targets": 1},

	"heavy": {"slot": 1, "name": "Heavy Blow", "about": "Strikes all in front of you", "level": 3, "ups": ["quick"],
		"damage": 1.8, "reach": 2.6, "half_arc": 75.0, "anim": "2H_Melee_Attack_Chop", "time": 0.8, "impact": 0.55},

	# --- Knight
	"charge": {"slot": 3, "name": "Shoulder Charge", "about": "Dashes at a monster; a hit halves the damage you take", "ups": ["guard", "quick"],
		"damage": 1.5, "reach": 2.5, "half_arc": 180.0, "anim": "Block_Attack", "dash": 6.0, "guard": 3.0,
		"second": {"damage": 2.0, "guard": 5.0}},
	"warcry": {"slot": 4, "name": "Battle Cry", "about": "You deal 25% more damage for a while", "ups": ["linger", "quick"],
		"damage": 0.0, "reach": 0.0, "anim": "Cheer", "time": 0.7, "impact": 0.4, "self": true, "rouse": 8.0},
	"flurry": {"slot": 1, "name": "Sword Flurry", "about": "Three quick cuts at all in front of you", "ups": ["wide", "quick"],
		"damage": 1.7, "reach": 3.2, "half_arc": 80.0, "anim": "1H_Melee_Attack_Slice_Horizontal", "time": 0.45, "impact": 0.45},
	"thrust": {"slot": 2, "name": "Piercing Thrust", "about": "A lunge through everything in a line", "ups": ["far", "quick"],
		"damage": 2.0, "reach": 4.5, "half_arc": 35.0, "anim": "1H_Melee_Attack_Stab", "dash": 3.0},
	"swordstorm": {"slot": 5, "name": "Sword Storm", "about": "Blades of light fly out all round you", "ups": ["wide", "quick"],
		"damage": 4.8, "reach": 6.0, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spin", "time": 0.8, "impact": 0.5},
	"sweep": {"slot": 1, "name": "Sweep", "about": "Cuts everything around you", "ups": ["wide", "quick"],
		"damage": 1.5, "reach": 3.5, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spin", "time": 0.6, "impact": 0.45,
		"second": {"damage": 2.0, "reach": 4.2}},
	"cleave": {"slot": 2, "name": "Ground Cleaver", "about": "Splits the ground far ahead and slows", "ups": ["wide", "linger"],
		"damage": 1.9, "reach": 7.0, "half_arc": 22.0, "anim": "2H_Melee_Attack_Chop", "time": 0.8, "impact": 0.55, "does": {"slow": 2.0}},
	"finisher": {"slot": 5, "name": "Finisher", "about": "A huge blow to all in front of you", "ups": ["wide", "quick"],
		"damage": 6.0, "reach": 4.0, "half_arc": 100.0, "anim": "2H_Melee_Attack_Chop", "time": 0.9, "impact": 0.55,
		"second": {"damage": 8.0, "reach": 5.0}},

	# --- Mage
	"burst": {"slot": 3, "name": "Arcane Burst", "about": "Blasts all around you, then jumps back", "ups": ["wide", "quick"],
		"damage": 2.0, "reach": 3.5, "half_arc": 180.0, "anim": "Dodge_Backward", "time": 0.4, "impact": 0.0, "retreat": 5.0,
		"second": {"damage": 2.6, "reach": 4.5}},
	"ward": {"slot": 4, "name": "Mana Shield", "about": "You take half damage for a while", "ups": ["guard", "quick"],
		"damage": 0.0, "reach": 0.0, "anim": "Cheer", "time": 0.6, "impact": 0.3, "self": true, "guard": 5.0},
	"fireball": {"slot": 1, "name": "Fireball", "about": "Explodes on a monster and burns all beside it", "ups": ["wide", "linger"],
		"damage": 1.5, "reach": 9.0, "area": 2.5, "anim": "Spellcast_Shoot", "time": 0.6, "impact": 0.7, "does": {"burn": 3.0},
		"second": {"damage": 2.0, "area": 3.2}},
	"flamewave": {"slot": 2, "name": "Flame Wave", "about": "A wall of fire rolls out ahead and burns", "ups": ["wide", "linger"],
		"damage": 1.8, "reach": 6.5, "half_arc": 50.0, "anim": "1H_Melee_Attack_Slice_Horizontal", "time": 0.7, "impact": 0.45, "does": {"burn": 4.0}},
	"meteor": {"slot": 5, "name": "Meteor", "about": "Falls on a monster and burns all around it", "ups": ["wide", "quick"],
		"damage": 5.0, "reach": 10.0, "area": 3.5, "anim": "Spellcast_Long", "time": 1.1, "impact": 0.75, "does": {"burn": 4.0},
		"second": {"damage": 6.5, "area": 4.5}},
	"waterorb": {"slot": 1, "name": "Water Orb", "about": "Bursts on a monster and slows all beside it", "ups": ["wide", "linger"],
		"damage": 1.6, "reach": 9.0, "area": 2.8, "anim": "Spellcast_Shoot", "time": 0.6, "impact": 0.7, "does": {"slow": 2.5}},
	"geyser": {"slot": 2, "name": "Geyser", "about": "Water shoots up under a monster and slows", "ups": ["wide", "quick"],
		"damage": 2.1, "reach": 9.0, "area": 3.0, "anim": "Spellcast_Long", "time": 0.8, "impact": 0.65, "does": {"slow": 3.0}},
	"tidal": {"slot": 5, "name": "Tidal Wave", "about": "A great wave sweeps away all ahead of you", "ups": ["wide", "linger"],
		"damage": 4.8, "reach": 10.0, "half_arc": 50.0, "anim": "Spellcast_Long", "time": 1.0, "impact": 0.6, "does": {"slow": 4.0}},
	"bolt": {"slot": 1, "name": "Lightning Bolt", "about": "Strikes the nearest monster and stuns it", "ups": ["pierce", "quick"],
		"damage": 2.4, "reach": 10.0, "half_arc": 180.0, "anim": "Spellcast_Shoot", "time": 0.5, "impact": 0.6, "targets": 1, "does": {"stun": 0.6}},
	"chain": {"slot": 2, "name": "Chain Lightning", "about": "Leaps between four monsters", "ups": ["pierce", "wide"],
		"damage": 2.0, "reach": 9.0, "area": 5.0, "anim": "Spellcast_Shoot", "time": 0.6, "impact": 0.6, "targets": 4},
	"thunder": {"slot": 5, "name": "Thunderstorm", "about": "Lightning rains on a monster and stuns all around it", "ups": ["wide", "linger"],
		"damage": 4.6, "reach": 10.0, "area": 4.5, "anim": "Spellcast_Long", "time": 1.1, "impact": 0.7, "does": {"stun": 1.2}},

	# --- Rogue
	"shadow": {"slot": 3, "name": "Shadow Dash", "about": "Dashes far to a monster and cuts", "ups": ["far", "quick"],
		"damage": 2.0, "reach": 2.5, "half_arc": 180.0, "anim": "1H_Melee_Attack_Stab", "dash": 9.0,
		"second": {"damage": 2.6, "dash": 11.0}},
	"smoke": {"slot": 4, "name": "Smoke Bomb", "about": "Slows all around you; a hit halves the damage you take", "ups": ["linger", "quick"],
		"damage": 0.8, "reach": 4.5, "half_arc": 180.0, "anim": "Throw", "time": 0.5, "impact": 0.4, "guard": 3.0, "does": {"slow": 4.0}},
	"knives": {"slot": 1, "name": "Fan of Knives", "about": "Throws knives in a wide fan", "ups": ["wide", "quick"],
		"damage": 1.5, "reach": 7.0, "half_arc": 35.0, "anim": "Throw", "time": 0.6, "impact": 0.45,
		"second": {"damage": 2.0, "half_arc": 50.0}},
	"venom": {"slot": 2, "name": "Venom Stab", "about": "Poisons the nearest monster for a long time", "ups": ["linger", "quick"],
		"damage": 2.2, "reach": 3.0, "half_arc": 100.0, "anim": "1H_Melee_Attack_Stab", "time": 0.45, "impact": 0.45, "targets": 1, "does": {"burn": 6.0}},
	"knifestorm": {"slot": 5, "name": "Storm of Knives", "about": "Knives fly out all round you", "ups": ["wide", "quick"],
		"damage": 4.5, "reach": 6.5, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spin", "time": 0.7, "impact": 0.45},
	"cross": {"slot": 1, "name": "Cross Claws", "about": "Two crossing cuts at all in front of you", "ups": ["wide", "quick"],
		"damage": 1.8, "reach": 3.0, "half_arc": 80.0, "anim": "Dualwield_Melee_Attack_Chop", "time": 0.5, "impact": 0.45},
	"frenzy": {"slot": 2, "name": "Frenzy", "about": "A storm of cuts at the nearest monster", "ups": ["pierce", "quick"],
		"damage": 3.0, "reach": 3.0, "half_arc": 100.0, "anim": "Dualwield_Melee_Attack_Chop", "time": 0.6, "impact": 0.5, "targets": 1},
	"assassinate": {"slot": 5, "name": "Assassinate", "about": "One deadly blow to the nearest monster", "ups": ["pierce", "quick"],
		"damage": 8.0, "reach": 3.5, "half_arc": 100.0, "anim": "Dualwield_Melee_Attack_Chop", "time": 0.6, "impact": 0.5, "targets": 1,
		"second": {"damage": 11.0}},

	# --- Barbarian
	"leap": {"slot": 3, "name": "Leap Slam", "about": "Leaps at a monster and hits all around", "ups": ["far", "wide"],
		"damage": 1.6, "reach": 3.5, "half_arc": 180.0, "anim": "Jump_Full_Short", "dash": 6.0,
		"second": {"damage": 2.1, "reach": 4.5}},
	"roar": {"slot": 4, "name": "Savage Roar", "about": "Stuns every monster around you", "ups": ["wide", "linger"],
		"damage": 0.6, "reach": 5.0, "half_arc": 180.0, "anim": "Cheer", "time": 0.7, "impact": 0.4, "does": {"stun": 1.5}},
	"whirlwind": {"slot": 1, "name": "Whirlwind", "about": "Spins through everything around you", "ups": ["wide", "quick"],
		"damage": 1.3, "reach": 4.5, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spinning", "time": 0.6, "impact": 0.45,
		"second": {"damage": 1.8, "reach": 5.2}},
	"axethrow": {"slot": 2, "name": "Flying Axe", "about": "An axe of light cuts through a line", "ups": ["wide", "quick"],
		"damage": 2.1, "reach": 8.0, "half_arc": 18.0, "anim": "Throw", "time": 0.6, "impact": 0.45},
	"bloodstorm": {"slot": 5, "name": "Blood Storm", "about": "A red storm of blades; all it cuts keep bleeding", "ups": ["wide", "linger"],
		"damage": 4.4, "reach": 5.0, "half_arc": 180.0, "anim": "2H_Melee_Attack_Spinning", "time": 0.9, "impact": 0.5, "does": {"burn": 4.0}},
	"smash": {"slot": 1, "name": "Hammer Smash", "about": "Crushes all in front of you and stuns", "ups": ["wide", "linger"],
		"damage": 1.7, "reach": 3.2, "half_arc": 75.0, "anim": "2H_Melee_Attack_Chop", "time": 0.75, "impact": 0.55, "does": {"stun": 0.8}},
	"tremor": {"slot": 2, "name": "Tremor", "about": "A wave of broken ground runs ahead and slows", "ups": ["wide", "linger"],
		"damage": 1.9, "reach": 7.5, "half_arc": 28.0, "anim": "2H_Melee_Attack_Chop", "time": 0.8, "impact": 0.55, "does": {"slow": 3.0}},
	"quake": {"slot": 5, "name": "Earthquake", "about": "Breaks the ground far around you", "ups": ["wide", "quick"],
		"damage": 4.5, "reach": 6.0, "half_arc": 180.0, "anim": "2H_Melee_Attack_Chop", "time": 0.9, "impact": 0.55,
		"second": {"damage": 6.0, "reach": 7.0}},

	# --- Archer
	"evade": {"slot": 3, "name": "Evasive Shot", "about": "Shoots ahead while jumping back", "ups": ["wide", "quick"],
		"damage": 1.8, "reach": 8.0, "half_arc": 35.0, "anim": "Dodge_Backward", "time": 0.4, "impact": 0.25, "retreat": 5.0,
		"second": {"damage": 2.4, "half_arc": 45.0}},
	"snare": {"slot": 4, "name": "Snare Trap", "about": "Catches a monster and all beside it", "ups": ["wide", "linger"],
		"damage": 0.8, "reach": 9.0, "area": 3.0, "anim": "Throw", "time": 0.6, "impact": 0.6, "does": {"stun": 2.0}},
	"volley": {"slot": 1, "name": "Arrow Fan", "about": "Five arrows in a fan", "ups": ["wide", "quick"],
		"damage": 1.4, "reach": 9.0, "half_arc": 28.0, "anim": "Bow_Fan", "time": 0.6, "impact": 0.6,
		"second": {"damage": 1.9, "half_arc": 38.0}},
	"pin": {"slot": 2, "name": "Piercing Arrow", "about": "One arrow through everything in its way", "ups": ["wide", "quick"],
		"damage": 2.3, "reach": 11.0, "half_arc": 9.0, "anim": "Bow_Shoot", "time": 0.7, "impact": 0.55},
	"rain": {"slot": 5, "name": "Rain of Arrows", "about": "Arrows fall on a monster and all around it", "ups": ["wide", "quick"],
		"damage": 4.5, "reach": 11.0, "area": 4.0, "anim": "Bow_Up", "time": 1.0, "impact": 0.85,
		"second": {"damage": 6.0, "area": 5.0}},
	"rapid": {"slot": 1, "name": "Rapid Bolts", "about": "Three bolts at the nearest monster", "ups": ["pierce", "quick"],
		"damage": 2.4, "reach": 9.0, "half_arc": 30.0, "anim": "Spellcast_Shoot", "time": 0.5, "impact": 0.5, "targets": 1},
	"firebolt": {"slot": 2, "name": "Explosive Bolt", "about": "Blows up on a monster and burns", "ups": ["wide", "linger"],
		"damage": 1.9, "reach": 9.0, "area": 3.0, "anim": "Spellcast_Shoot", "time": 0.6, "impact": 0.6, "does": {"burn": 3.0}},
	"barrage": {"slot": 5, "name": "Bolt Barrage", "about": "Countless bolts at everything ahead", "ups": ["wide", "quick"],
		"damage": 4.6, "reach": 9.0, "half_arc": 45.0, "anim": "Spellcast_Shoot", "time": 0.9, "impact": 0.5},
}

static var _trees := {}
static var _needs := {}  # job -> id -> see needs()


## The normal attack with this kind of weapon.
static func basic(kind: String) -> String:
	return ItemData.KINDS[kind].basic


## The skills on keys 1 to 5.
static func bar(data: PlayerData) -> Array:
	return BARS[data.character_id][data.weapon_kind()]


## What a job can put points in, as the skill window shows it: its pages, each
## with rows that open from left to right. Every skill is followed by its `ups`.
static func tree(job: String) -> Dictionary:
	if _trees.has(job):
		return _trees[job]
	var pages := {}
	if job == "beginner":
		pages["Beginner"] = [["heavy", "heavy_quick"], ["might", "haste"]]
	else:
		for kind: String in BARS[job]:
			var ids: Array = BARS[job][kind]
			var rows := [_row(ids[0]), _row(ids[1]), _row(ids[4])]
			rows[2].append(kind)
			pages[ItemData.KINDS[kind].name] = rows
			pages["All weapons"] = [_row(ids[2]) + [COMMON[job][0]], _row(ids[3]) + [COMMON[job][1]], COMMON[job][2]]
		var shared: Array = pages["All weapons"]
		pages.erase("All weapons")
		pages["All weapons"] = shared  # the last page
	_trees[job] = pages
	return pages


static func _row(id: String) -> Array:
	return [id] + ALL[id].ups.map(func(up: String) -> String: return "%s_%s" % [id, up])


## A move as a hero of this class makes it, with the points put into it (`skills`
## of PlayerData; not known of other players).
static func spec(id: String, rank: int, skills := {}) -> Dictionary:
	var move: Dictionary = ALL[id].duplicate(true)
	if rank > 1:
		move.merge(move.get("second", {"damage": move.damage * SECOND_DAMAGE} if move.has("slot") else {}), true)
	var wider := "area" if move.has("area") else "reach"
	move[wider] *= 1.0 + gain(id + "_wide", skills) / 100.0
	if move.has("dash"):
		move.dash += gain(id + "_far", skills)
	if move.has("targets"):
		move.targets += int(gain(id + "_pierce", skills))
	var lasts := 1.0 + gain(id + "_linger", skills) / 100.0
	for what in move.get("does", {}):
		move.does[what] *= lasts
	if move.has("self"):
		lasts *= power(1 + skills.get(id, 0))
	if move.has("rouse"):
		move.rouse *= lasts
	if move.has("guard"):
		move.guard = move.guard * (lasts if move.has("self") else 1.0) + gain(id + "_guard", skills)
	return move


## What the points in an upgrade or a passive add up to.
static func gain(id: String, skills: Dictionary) -> float:
	return skills[id] * info(id).each if skills.has(id) else 0.0


## Seconds until a skill can be used again.
static func cooldown(id: String, data: PlayerData) -> float:
	return SLOTS[ALL[id].slot - 1].cooldown * (1.0 - gain(id + "_quick", data.skills) / 100.0) * (1.0 - data.bonus("mind"))


## The name, `max` level and the rest of anything in a tree.
static func info(id: String) -> Dictionary:
	if ALL.has(id):
		return ALL[id].merged({"max": MAX_LEVEL})
	if PASSIVES.has(id):
		return PASSIVES[id]
	var upgrade: Dictionary = UPGRADES[id.get_slice("_", 1)]
	return upgrade.merged({"name": upgrade.name % ALL[id.get_slice("_", 0)].name}, true)


## Everything in a job's tree -> what must be raised before it, and how far: the
## one to its left to half its levels, at most 5. The last passive of a job also
## needs the one above it.
static func needs(job: String) -> Dictionary:
	if _needs.has(job):
		return _needs[job]
	var found := {}
	for rows: Array in tree(job).values():
		for row in rows.size():
			for column in rows[row].size():
				var before := {}
				if column > 0:
					before[rows[row][column - 1]] = 0
				if row == 2 and column == 3 and rows[1].size() == 4:
					before[rows[1][3]] = 0
				for other in before:
					before[other] = ceili(mini(info(other).max, 10) / 2.0)
				found[rows[row][column]] = before
	_needs[job] = found
	return found


static func damage(id: String, data: PlayerData) -> int:
	var factor := power(data.skill_level(id)) if ALL[id].has("slot") else data.pace() * (1.0 + data.bonus("basic"))
	return roundi(data.hit_damage() * spec(id, data.rank).damage * factor * (1.0 + data.bonus("might") + data.bonus(data.weapon_kind())))


## To this monster, as it stands now.
static func damage_to(monster: Monster, id: String, data: PlayerData) -> int:
	var more := ROUSED if data.is_roused() else 0.0
	if monster.data.boss:
		more += data.bonus("boss")
	if monster.hp == monster.data.max_hp:
		more += data.bonus("opener")
	if monster.hp < monster.data.max_hp * 0.3:
		more += data.bonus("finish")
	if data.hp < data.max_hp * 0.5:
		more += data.bonus("fury")
	return roundi(damage(id, data) * (1.0 + more))


## A blow lands on a monster: its damage, then what it leaves behind.
static func strike(monster: Monster, id: String, move: Dictionary, data: PlayerData, hero: Node3D) -> void:
	var hurt := damage_to(monster, id, data)
	monster.take_hit(hurt, hero)
	for what: String in move.get("does", {}):
		monster.afflict(what, move.does[what], maxi(1, roundi(hurt * BURN)), hero)


## What a skill of this level multiplies its first damage by.
static func power(skill_level: int) -> float:
	return 1.0 + LEVEL_DAMAGE * (skill_level - 1)


## The hero level at which a skill unlocks; the rest of a tree waits for needs() only.
static func level(id: String) -> int:
	if not ALL.has(id):
		return 1
	return ALL[id].get("level", SLOTS[ALL[id].slot - 1].level)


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


## What is seen before the blow lands, `impact` seconds from now.
static func show_start(id: String, move: Dictionary, hero: Node3D, aimed: Dictionary, impact: float) -> void:
	var world := hero.get_parent()
	match id:
		"fireball": SkillVfx.missile(world, hero.global_position + hero.global_basis.z * 0.6, spot.bind(aimed), aimed, impact, 0.45, 0.45, SkillVfx.FIRE)
		"meteor":
			SkillVfx.omen(world, aimed, move.area, SkillVfx.FIRE, impact)
			SkillVfx.missile(world, spot(aimed) + Vector3(-4, 11, -4), spot.bind(aimed), aimed, impact, 0.6, 1.3, SkillVfx.FIRE, true)
		"charge": SkillVfx.trail(hero, 0.5, SkillVfx.STEEL, impact)
		"shadow": SkillVfx.trail(hero, 0.6, SkillVfx.ARCANE, impact)
		"leap": SkillVfx.trail(hero, 0.5, SkillVfx.FIRE, impact)
		"waterorb": SkillVfx.missile(world, hero.global_position + hero.global_basis.z * 0.6, spot.bind(aimed), aimed, impact, 0.4, 0.5, SkillVfx.WATER)
		"geyser": SkillVfx.omen(world, aimed, move.area, SkillVfx.WATER, impact)
		"thunder": SkillVfx.omen(world, aimed, move.area, SkillVfx.STORM, impact)
		"thrust": SkillVfx.trail(hero, 0.4, SkillVfx.STEEL, impact)
		"snare": SkillVfx.omen(world, aimed, move.area, SkillVfx.WIND, impact)
		"firebolt":
			Vfx.arrow(hero, func() -> Vector3: return spot(aimed) + Vector3.UP * 0.6, aimed, impact, 0.2)
			SkillVfx.missile(world, hero.global_position + hero.global_basis.z * 0.6, spot.bind(aimed), aimed, impact, 0.2, 0.2, SkillVfx.FIRE)
		"rapid":
			for i in 3:
				Vfx.arrow(hero, func() -> Vector3: return spot(aimed) + Vector3(0, 0.5 + i * 0.25, 0), aimed, impact + i * 0.07, 0.12)
		"pin": Vfx.arrow(hero, func() -> Vector3: return hero.global_position + Vector3(sin(hero.rotation.y), 0, cos(hero.rotation.y)) * move.reach, aimed, impact + 0.1, 0.16)
		"barrage":
			for i in 15:
				var to: Vector3 = hero.global_position + _way(hero.global_basis.z, move, i % 5) * move.reach * (0.6 + 0.2 * (i % 3))
				Vfx.arrow(hero, func() -> Vector3: return to, aimed, impact + i * 0.025, 0.14)
		"shot", "dart": Vfx.arrow(hero, func() -> Vector3: return spot(aimed) + Vector3.UP * 0.8, aimed, impact, 0.12)
		"volley", "evade":
			for i in 5:
				var to: Vector3 = hero.global_position + _way(hero.global_basis.z, move, i) * move.reach
				Vfx.arrow(hero, func() -> Vector3: return to, aimed, impact + 0.05, 0.14)
		"rain":
			SkillVfx.omen(world, aimed, move.area, SkillVfx.WIND, impact)
			for i in 16:
				var off: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * move.area * sqrt(i / 16.0)
				Vfx.arrow(hero, func() -> Vector3: return spot(aimed) + off, aimed, impact + (i % 4) * 0.05, 0.25, Vector3(-3, 9, -3))


## The way of the `i`-th of the five arrows of a fan.
static func _way(ahead: Vector3, move: Dictionary, i: int) -> Vector3:
	return ahead.rotated(Vector3.UP, deg_to_rad(move.half_arc) * (i - 2) / 2.0)


## The look of a blow landing, for this hero and for other players' heroes.
static func show_impact(id: String, move: Dictionary, hero: Node3D, aimed: Dictionary) -> void:
	var world := hero.get_parent()
	var at := hero.global_position
	var feet := at - Vector3(0, 0.8, 0)
	var ahead := hero.global_basis.z
	match id:
		"heavy":
			SkillVfx.slash(world, at, ahead, 2.2, 0.5, 70.0, SkillVfx.GOLD)
			SkillVfx.blast(world, feet + ahead * 1.5, 1.4, SkillVfx.GOLD)
			SkillVfx.rocks(world, feet + ahead * 1.5, 7, 1.0)
			SkillVfx.shake(hero, 0.12)
		"sweep":
			SkillVfx.slash(world, at - Vector3(0, 0.2, 0), ahead, move.reach, 1.0, 0.0, SkillVfx.STEEL, 0.45)
			SkillVfx.slash(world, at + Vector3(0, 0.2, 0), ahead, move.reach * 0.75, 1.0, 22.0, SkillVfx.STEEL, 0.4)
			SkillVfx.light(world, feet, SkillVfx.RING, move.reach * 1.1, SkillVfx.STEEL, 0.5)
			SkillVfx.pops_round(world, feet, move.reach * 0.85, 0.9, 14, SkillVfx.STEEL)
			SkillVfx.sparks(world, at, move.reach, 24, SkillVfx.STEEL)
			Sound.play_at("blast", at)
			SkillVfx.shake(hero, 0.1)
		"charge":
			SkillVfx.slash(world, at, ahead, 2.4, 0.45, 0.0, SkillVfx.STEEL)
			SkillVfx.blast(world, feet + ahead * 1.3, move.reach * 0.75, SkillVfx.STEEL)
			SkillVfx.shake(hero, 0.15)
		"finisher":
			Sound.play_at("skill_finisher", at)
			SkillVfx.slash(world, at, ahead, move.reach * 0.9, 0.55, 72.0, SkillVfx.GOLD, 0.45)
			SkillVfx.great_blast(world, feet + ahead * move.reach * 0.5, move.reach * 0.6, SkillVfx.GOLD)
			SkillVfx.shake(hero, 0.35)
		"fireball":
			SkillVfx.blast(world, spot(aimed), move.area, SkillVfx.FIRE)
			SkillVfx.shake(hero, 0.12)
		"burst":
			Sound.play_at("skill_magic", at)
			SkillVfx.light(world, feet, SkillVfx.CIRCLE, move.reach, SkillVfx.ARCANE, 0.9)
			SkillVfx.blast(world, feet, move.reach * 0.8, SkillVfx.ARCANE)
			SkillVfx.pillar(world, feet, 1.1, 6.0, SkillVfx.ARCANE, 0.6)
			SkillVfx.lightning(world, at, move.reach, 7, SkillVfx.ARCANE)
			SkillVfx.shake(hero, 0.15)
		"meteor":
			Sound.play_at("skill_finisher", spot(aimed))
			SkillVfx.great_blast(world, spot(aimed), move.area, SkillVfx.FIRE)
			SkillVfx.pops_round(world, spot(aimed), move.area * 0.9, 1.1, 12, SkillVfx.FIRE, 0.35)
			SkillVfx.shake(hero, 0.45)
		"knives":
			SkillVfx.knives(world, at, ahead, move.reach, move.half_arc, SkillVfx.TEAL)
			SkillVfx.slash(world, at, ahead, 2.2, 0.4, 0.0, SkillVfx.TEAL)
		"shadow":
			for steep in [40.0, -40.0]:
				SkillVfx.slash(world, at + ahead * 0.5, ahead, move.reach, 0.55, steep, SkillVfx.ARCANE, 0.4)
			SkillVfx.blast(world, feet + ahead, move.reach * 0.7, SkillVfx.ARCANE)
			SkillVfx.shake(hero, 0.12)
		"assassinate":
			Sound.play_at("skill_finisher", at)
			for steep in [50.0, -50.0]:
				SkillVfx.slash(world, at, ahead, 3.2, 0.6, steep, SkillVfx.BLOOD, 0.5)
			SkillVfx.shake(hero, 0.3)
			SkillVfx.later(world, 0.12, func() -> void: SkillVfx.great_blast(world, feet + ahead * 1.5, 1.8, SkillVfx.BLOOD))
		"whirlwind":
			SkillVfx.twister(world, feet, move.reach * 0.75, 4.5, SkillVfx.GOLD, 0.9)
			SkillVfx.slash(world, at - Vector3(0, 0.3, 0), ahead, move.reach, 1.0, 0.0, SkillVfx.GOLD, 0.45)
			SkillVfx.pops_round(world, feet, move.reach * 0.8, 0.9, 12, SkillVfx.FIRE, 0.35)
			SkillVfx.rocks(world, feet, 14, move.reach)
			SkillVfx.smoke(world, feet, move.reach * 0.8)
			Sound.play_at("blast", at)
			SkillVfx.shake(hero, 0.15)
		"leap":
			Sound.play_at("golem_slam", at)
			SkillVfx.blast(world, feet, move.reach * 0.8, SkillVfx.FIRE)
			SkillVfx.rocks(world, feet, 14, move.reach)
			SkillVfx.shake(hero, 0.25)
		"quake":
			Sound.play_at("golem_slam", at)
			SkillVfx.great_blast(world, feet + ahead * 1.2, move.reach * 0.4, SkillVfx.FIRE)
			SkillVfx.light(world, feet, SkillVfx.CRACKS, move.reach * 1.1, SkillVfx.FIRE, 2.2)
			SkillVfx.pops_round(world, feet, move.reach * 0.55, 1.1, 10, SkillVfx.FIRE, 0.2)
			SkillVfx.later(world, 0.18, func() -> void:
				SkillVfx.pops_round(world, feet, move.reach * 0.9, 1.3, 16, SkillVfx.FIRE, 0.35)
				SkillVfx.rocks(world, feet, 24, move.reach * 1.6)
				Sound.play_at("blast", feet))
			SkillVfx.shake(hero, 0.45)
		"volley", "evade":
			if id == "evade":
				SkillVfx.blast(world, feet, 1.6, SkillVfx.WIND)
			SkillVfx.slash(world, at, ahead, 1.8, 0.4, 0.0, SkillVfx.WIND)
			SkillVfx.later(world, 0.05, func() -> void:
				for i in 5:
					SkillVfx.pop(world, at + _way(ahead, move, i) * move.reach * (0.6 if i % 2 else 0.9) - Vector3(0, 0.4, 0), 1.2, SkillVfx.WIND))
		"rain":
			SkillVfx.great_blast(world, spot(aimed), move.area * 0.7, SkillVfx.WIND)
			SkillVfx.pops_round(world, spot(aimed), move.area * 0.8, 0.9, 14, SkillVfx.WIND, 0.4)
			SkillVfx.shake(hero, 0.3)
		"flurry":
			for i in 3:
				SkillVfx.later(world, 0.01 + i * 0.07, func() -> void:
					SkillVfx.slash(world, at, ahead, move.reach * 0.9, 0.45, [25.0, -35.0, 70.0][i], SkillVfx.STEEL, 0.35)
					SkillVfx.pop(world, feet + ahead * (1.2 + i * 0.5), 0.9, SkillVfx.STEEL))
			SkillVfx.shake(hero, 0.1)
		"thrust":
			_run_ahead(world, feet, ahead, 0.0, move.reach, 1.1, SkillVfx.STEEL)
			SkillVfx.slash(world, at, ahead, 2.2, 0.25, 0.0, SkillVfx.STEEL)
			SkillVfx.shake(hero, 0.15)
		"swordstorm":
			Sound.play_at("skill_finisher", at)
			SkillVfx.light(world, feet, SkillVfx.CIRCLE, move.reach, SkillVfx.STEEL, 1.0)
			for turn in 2:
				SkillVfx.later(world, 0.01 + turn * 0.14, func() -> void:
					SkillVfx.knives(world, at, ahead.rotated(Vector3.UP, turn * 0.45), move.reach, 180.0, SkillVfx.STEEL if turn == 0 else SkillVfx.GOLD))
			SkillVfx.slash(world, at, ahead, move.reach * 0.6, 1.0, 0.0, SkillVfx.STEEL, 0.5)
			SkillVfx.great_blast(world, feet, move.reach * 0.35, SkillVfx.STEEL)
			SkillVfx.shake(hero, 0.35)
		"cleave":
			SkillVfx.slash(world, at, ahead, 3.0, 0.55, 75.0, SkillVfx.GOLD, 0.45)
			_run_ahead(world, feet, ahead, 0.0, move.reach, 1.5, SkillVfx.GOLD)
			SkillVfx.rocks(world, feet + ahead * move.reach * 0.5, 14, 2.0)
			SkillVfx.shake(hero, 0.25)
		"warcry":
			Sound.play_at("skill_shield", at)
			SkillVfx.pillar(world, feet, 1.3, 7.0, SkillVfx.GOLD, 0.9)
			for i in 3:
				SkillVfx.later(world, 0.01 + i * 0.12, func() -> void: SkillVfx.light(world, feet, SkillVfx.RING, 2.0 + i, SkillVfx.GOLD, 0.6))
			SkillVfx.trail(hero, 0.25, SkillVfx.GOLD, move.rouse)
		"ward":
			Sound.play_at("skill_magic", at)
			SkillVfx.light(world, feet, SkillVfx.CIRCLE, 2.4, SkillVfx.ARCANE, 1.2)
			SkillVfx.pillar(world, feet, 1.2, 5.0, SkillVfx.ARCANE, 0.7)
		"flamewave":
			Sound.play_at("skill_fire", at)
			SkillVfx.slash(world, feet + Vector3.UP * 0.4, ahead, move.reach * 0.8, move.half_arc / 180.0, 0.0, SkillVfx.FIRE, 0.5)
			for side in [-0.7, 0.0, 0.7]:
				_run_ahead(world, feet, ahead, side * move.half_arc, move.reach, 1.3, SkillVfx.FIRE)
			SkillVfx.shake(hero, 0.2)
		"waterorb":
			SkillVfx.blast(world, spot(aimed), move.area, SkillVfx.WATER)
			Vfx.geyser(world, spot(aimed), move.area * 0.6)
			SkillVfx.shake(hero, 0.12)
		"geyser":
			Sound.play_at("geyser", spot(aimed))
			SkillVfx.blast(world, spot(aimed), move.area * 0.8, SkillVfx.WATER)
			SkillVfx.pillar(world, spot(aimed), move.area * 0.5, 6.0, SkillVfx.WATER, 0.9)
			Vfx.geyser(world, spot(aimed), move.area)
			SkillVfx.shake(hero, 0.2)
		"tidal":
			Sound.play_at("geyser", at)
			for i in 4:
				SkillVfx.later(world, 0.01 + i * 0.1, func() -> void:
					var far: float = move.reach * (i + 1) / 4.0
					SkillVfx.slash(world, feet + Vector3.UP * 0.6, ahead, far, move.half_arc / 180.0, 0.0, SkillVfx.WATER, 0.5)
					for side in [-0.8, -0.27, 0.27, 0.8]:
						Vfx.geyser(world, feet + ahead.rotated(Vector3.UP, deg_to_rad(side * move.half_arc)) * far * 0.9, 1.4))
			SkillVfx.great_blast(world, feet + ahead * move.reach * 0.5, move.reach * 0.3, SkillVfx.WATER)
			SkillVfx.shake(hero, 0.4)
		"bolt": _thunderbolt(world, spot(aimed), 1.6)
		"chain":
			Sound.play_at("skill_magic", spot(aimed))
			_thunderbolt(world, spot(aimed), 1.4)
			SkillVfx.light(world, spot(aimed), SkillVfx.CIRCLE, move.area * 0.6, SkillVfx.STORM, 0.6)
			SkillVfx.lightning(world, spot(aimed) + Vector3.UP, move.area * 0.9, 12, SkillVfx.STORM)
			SkillVfx.pops_round(world, spot(aimed), move.area * 0.7, 0.7, 8, SkillVfx.STORM, 0.3)
		"thunder":
			var middle := spot(aimed)
			SkillVfx.great_blast(world, middle, move.area * 0.6, SkillVfx.STORM)
			for i in 6:
				SkillVfx.later(world, 0.01 + i * 0.09, func() -> void:
					_thunderbolt(world, middle + Vector3.RIGHT.rotated(Vector3.UP, i * 2.4) * move.area * (0.35 + 0.1 * i), 1.1))
			SkillVfx.shake(hero, 0.45)
		"venom":
			SkillVfx.slash(world, at, ahead, 2.2, 0.35, 30.0, SkillVfx.WIND)
			SkillVfx.blast(world, spot(aimed), 1.3, SkillVfx.WIND)
		"knifestorm":
			Sound.play_at("skill_finisher", at)
			for turn in 2:
				SkillVfx.later(world, 0.01 + turn * 0.12, func() -> void:
					SkillVfx.knives(world, at, ahead.rotated(Vector3.UP, turn * 0.45), move.reach, 180.0, SkillVfx.TEAL if turn == 0 else SkillVfx.ARCANE))
			SkillVfx.twister(world, feet, move.reach * 0.5, 4.0, SkillVfx.TEAL, 0.8)
			SkillVfx.great_blast(world, feet, move.reach * 0.35, SkillVfx.TEAL)
			SkillVfx.shake(hero, 0.35)
		"cross":
			for steep in [45.0, -45.0]:
				SkillVfx.slash(world, at + ahead * 0.3, ahead, move.reach * 0.9, 0.5, steep, SkillVfx.TEAL, 0.4)
			SkillVfx.blast(world, feet + ahead * 1.5, 1.5, SkillVfx.TEAL)
			SkillVfx.shake(hero, 0.12)
		"frenzy":
			for i in 6:
				SkillVfx.later(world, 0.01 + i * 0.045, func() -> void:
					SkillVfx.slash(world, at + ahead * 0.5, ahead, 2.4, 0.45, i * 53.0 - 120.0, SkillVfx.BLOOD if i % 2 else SkillVfx.ARCANE, 0.3))
			SkillVfx.blast(world, spot(aimed), 1.4, SkillVfx.BLOOD)
			SkillVfx.shake(hero, 0.2)
		"smoke":
			for i in 3:
				SkillVfx.later(world, 0.01 + i * 0.15, func() -> void: SkillVfx.smoke(world, feet, move.reach))
			SkillVfx.blast(world, feet, move.reach * 0.6, SkillVfx.ARCANE)
		"axethrow":
			SkillVfx.slash(world, at, ahead, 2.2, 0.5, 20.0, SkillVfx.GOLD)
			for i in 5:
				SkillVfx.later(world, 0.01 + i * 0.05, func() -> void:
					SkillVfx.slash(world, at + ahead * move.reach * (i + 1) / 5.5, ahead.rotated(Vector3.UP, i * 2.0), 1.3, 1.0, 0.0, SkillVfx.GOLD, 0.25)
					SkillVfx.sparks(world, at + ahead * move.reach * (i + 1) / 5.5, 1.0, 8, SkillVfx.FIRE))
			SkillVfx.later(world, 0.28, func() -> void: SkillVfx.blast(world, feet + ahead * move.reach * 0.9, 1.4, SkillVfx.FIRE))
		"bloodstorm":
			Sound.play_at("skill_finisher", at)
			SkillVfx.twister(world, feet, move.reach * 0.85, 5.5, SkillVfx.BLOOD, 1.1)
			for i in 4:
				SkillVfx.later(world, 0.01 + i * 0.1, func() -> void:
					SkillVfx.slash(world, at + Vector3.UP * (i * 0.4 - 0.5), ahead.rotated(Vector3.UP, i * 1.6), move.reach * (1.0 - i * 0.12), 1.0, 0.0, SkillVfx.BLOOD, 0.4))
			SkillVfx.great_blast(world, feet, move.reach * 0.5, SkillVfx.BLOOD)
			SkillVfx.shake(hero, 0.4)
		"smash":
			Sound.play_at("golem_slam", at)
			SkillVfx.blast(world, feet + ahead * 1.7, move.reach * 0.6, SkillVfx.GOLD)
			SkillVfx.light(world, feet + ahead * 1.7, SkillVfx.CRACKS, move.reach * 0.8, SkillVfx.GOLD, 1.5)
			SkillVfx.rocks(world, feet + ahead * 1.7, 12, 1.5)
			SkillVfx.shake(hero, 0.25)
		"tremor":
			Sound.play_at("golem_slam", at)
			_run_ahead(world, feet, ahead, 0.0, move.reach, 1.7, SkillVfx.FIRE)
			for i in 3:
				SkillVfx.later(world, 0.05 + i * 0.1, func() -> void: SkillVfx.rocks(world, feet + ahead * move.reach * (i + 1) / 3.5, 9, 1.4))
			SkillVfx.shake(hero, 0.3)
		"roar":
			Sound.play_at("wolf_attack", at)
			for i in 4:
				SkillVfx.later(world, 0.01 + i * 0.09, func() -> void: SkillVfx.light(world, feet, SkillVfx.RING, move.reach * (0.5 + 0.2 * i), SkillVfx.FIRE, 0.6))
			SkillVfx.smoke(world, feet, move.reach * 0.8)
			SkillVfx.sparks(world, at, move.reach, 30, SkillVfx.GOLD)
			SkillVfx.shake(hero, 0.35)
		"pin":
			_run_ahead(world, feet, ahead, 0.0, move.reach, 0.9, SkillVfx.WIND)
			SkillVfx.slash(world, at, ahead, 1.8, 0.3, 0.0, SkillVfx.WIND)
		"rapid":
			for i in 3:
				SkillVfx.later(world, 0.01 + i * 0.07, func() -> void: SkillVfx.pop(world, spot(aimed) + Vector3(0, 0.5, 0), 1.0, SkillVfx.GOLD))
		"firebolt":
			SkillVfx.blast(world, spot(aimed), move.area, SkillVfx.FIRE)
			SkillVfx.rocks(world, spot(aimed), 8, 1.5)
			SkillVfx.shake(hero, 0.15)
		"barrage":
			Sound.play_at("skill_finisher", at)
			SkillVfx.slash(world, at, ahead, 2.4, 0.5, 0.0, SkillVfx.GOLD, 0.5)
			for i in 15:
				SkillVfx.later(world, 0.01 + i * 0.025, func() -> void:
					SkillVfx.pop(world, feet + _way(ahead, move, i % 5) * move.reach * (0.6 + 0.2 * (i % 3)) + Vector3.UP * 0.3, 1.2, SkillVfx.GOLD if i % 2 else SkillVfx.WIND))
			SkillVfx.shake(hero, 0.35)
		"snare":
			SkillVfx.light(world, spot(aimed), SkillVfx.CIRCLE, move.area, SkillVfx.WIND, move.does.stun)
			SkillVfx.blast(world, spot(aimed), move.area * 0.6, SkillVfx.WIND)


## Explosions running out over the ground, `side` degrees off straight ahead.
static func _run_ahead(world: Node, feet: Vector3, ahead: Vector3, side: float, reach: float, size: float, colours: Array) -> void:
	var way := ahead.rotated(Vector3.UP, deg_to_rad(side))
	var steps := ceili(reach / (size * 1.3))
	for i in steps:
		SkillVfx.later(world, 0.01 + i * 0.04, func() -> void:
			var at := feet + way * reach * (i + 1) / steps
			SkillVfx.pop(world, at, size, colours)
			SkillVfx.light(world, at, SkillVfx.CRACKS, size, colours, 1.2))


static func _thunderbolt(world: Node, at: Vector3, radius: float) -> void:
	Sound.play_at("blast", at)
	SkillVfx.pillar(world, at, radius * 0.3, 11.0, SkillVfx.STORM, 0.35)
	for height in 3:
		SkillVfx.lightning(world, at + Vector3.UP * (0.8 + height * 2.2), 1.8, 2, SkillVfx.STORM)
	SkillVfx.light(world, at, SkillVfx.RING, radius, SkillVfx.STORM, 0.4)
	SkillVfx.light(world, at, SkillVfx.CRACKS, radius, SkillVfx.STORM, 1.0)
	SkillVfx.sparks(world, at + Vector3.UP * 0.3, radius, 14, SkillVfx.STORM)
