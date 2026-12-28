extends Node
## GameManager — autoload singleton
## Holds global game state and drives the core loop:
## Ravenfall -> Blackwood -> Enemy Selection -> Auto Combat -> Reward -> Ravenfall

const SCENE_RAVENFALL := "res://scenes/main.tscn"
const SCENE_BLACKWOOD := "res://scenes/world/forest/blackwood.tscn"
const SCENE_COMBAT := "res://scenes/combat/combat.tscn"
const SCENE_WORLD_MAP := "res://scenes/world/world_map.tscn"

signal enemy_defeated(enemy: EnemyData)

## Where the hero appears when Ravenfall loads: "" = by the fountain,
## "gate" = just inside the town gate (coming back from the world map).
var town_entry := ""

## Created at declaration so scenes entering the tree before _ready can read it.
var player_data := PlayerData.new()

## Enemy chosen in Blackwood, consumed by the combat scene.
var current_enemy: EnemyData


func _ready() -> void:
	print("[GameManager] Ready — Player Lv.%d | Power %d | HP %d/%d | Speed %d | Gold %d" % [
		player_data.level,
		player_data.power,
		player_data.hp,
		player_data.max_hp,
		player_data.speed,
		player_data.gold,
	])


func goto_ravenfall(entry := "") -> void:
	town_entry = entry
	get_tree().change_scene_to_file(SCENE_RAVENFALL)


func goto_world_map() -> void:
	get_tree().change_scene_to_file(SCENE_WORLD_MAP)


func goto_blackwood() -> void:
	get_tree().change_scene_to_file(SCENE_BLACKWOOD)


func start_combat(enemy: EnemyData, node_id: String = "") -> void:
	current_enemy = enemy
	MapManager.current_node_id = node_id
	get_tree().change_scene_to_file(SCENE_COMBAT)


## Gold and EXP for every kill; Power (50% of the enemy's) only for the first
## kill of each kind, so farming can't raise it without limit.
func apply_victory_rewards(enemy: EnemyData) -> Dictionary:
	var kills: int = player_data.kills.get(enemy.display_name, 0)
	player_data.kills[enemy.display_name] = kills + 1
	var reward := {
		"power": enemy.power_reward() if kills == 0 else 0,
		"gold": enemy.gold_reward,
		"exp": enemy.exp_reward,
	}
	player_data.power += reward.power
	player_data.gold += reward.gold
	reward["level_ups"] = player_data.gain_exp(enemy.exp_reward)
	QuestManager.record_kill(enemy.display_name)
	enemy_defeated.emit(enemy)
	if kills == 0 or reward.level_ups > 0:
		SaveManager.save_game()
	return reward


func rest() -> void:
	player_data.heal(player_data.max_hp)
