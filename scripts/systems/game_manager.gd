extends Node
## GameManager — autoload singleton
## Holds the player's state and pays out kill rewards.

const SCENE_RAVENFALL := "res://scenes/main.tscn"

signal enemy_defeated(enemy: EnemyData)

## Created at declaration so scenes entering the tree before _ready can read it.
var player_data := PlayerData.new()


func _ready() -> void:
	print("[GameManager] Ready — Player Lv.%d | Power %d | HP %d/%d | Speed %d | Gold %d" % [
		player_data.level,
		player_data.power,
		player_data.hp,
		player_data.max_hp,
		player_data.speed,
		player_data.gold,
	])


func goto_ravenfall() -> void:
	get_tree().change_scene_to_file(SCENE_RAVENFALL)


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
