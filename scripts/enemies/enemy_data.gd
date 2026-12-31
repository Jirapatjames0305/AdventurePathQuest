class_name EnemyData
extends Resource
## Data for one enemy type (Phase 1 / Phase 3 data-driven content).

## Levels apart before EXP drops and the name tag changes colour.
const LEVEL_GAP := 5

@export var display_name: String = "Enemy"
## CreatureModel kind.
@export_enum("wolf", "alpha", "boar", "slime", "shroom", "spider", "bear", "treant", "bat", "beetle", "crystal_slime", "cave_bat", "crystal_beetle", "cave_spider", "crystal_bear", "golem", "crab", "jelly", "hermit", "pelican", "turtle", "angler", "walrus", "kraken") var model: String = "wolf"
## Lives in a lair, one at a time; see BossMonster.
@export var boss := false
@export var level: int = 1
@export var power: int = 10
@export var max_hp: int = 30
@export var speed: int = 20
@export var gold_reward: int = 5
@export var exp_reward: int = 20
## Material id -> chance for whoever did all the damage.
@export var drops: Dictionary = {}
@export_multiline var description: String = ""


## Share of the EXP a hero of `hero_level` gets: all of it up to 5 levels apart
## (either way), then 10% less per level, never below 10%.
func exp_factor(hero_level: int) -> float:
	return clampf(1.0 - 0.1 * (absi(level - hero_level) - LEVEL_GAP), 0.1, 1.0)


func hit_damage() -> int:
	return maxi(1, roundi(power * PlayerData.DAMAGE_FACTOR))


## README rule: default Power reward = Enemy Power × 50%
func power_reward() -> int:
	return int(power * 0.5)
