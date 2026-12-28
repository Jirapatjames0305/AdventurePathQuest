extends Node
## GameManager — autoload singleton
## Holds the player's state and pays out kill rewards.

const SCENE_RAVENFALL := "res://scenes/main.tscn"

## Part of the damage needed for a kill to count for quests and Power.
const KILL_SHARE := 0.2
const BOSS_KILL_SHARE := 0.05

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


## Pays the player for a kill. `share` is their part of the damage dealt: EXP
## and gold are split by it, and EXP also drops when the levels are far apart.
## Quest progress and Power need a fair share, so a single tap isn't enough.
## Power (50% of the enemy's) comes only with the first kill of each kind.
func apply_victory_rewards(enemy: EnemyData, share := 1.0) -> Dictionary:
	var counts := share >= (BOSS_KILL_SHARE if enemy.model == "alpha" else KILL_SHARE)
	var kills: int = player_data.kills.get(enemy.display_name, 0)
	var reward := {
		"power": enemy.power_reward() if counts and kills == 0 else 0,
		"gold": maxi(1, roundi(enemy.gold_reward * share)),
		"exp": maxi(1, roundi(enemy.exp_reward * share * enemy.exp_factor(player_data.level))),
	}
	player_data.power += reward.power
	player_data.gold += reward.gold
	reward["level_ups"] = player_data.gain_exp(reward.exp)
	if counts:
		player_data.kills[enemy.display_name] = kills + 1
		QuestManager.record_kill(enemy.display_name)
		enemy_defeated.emit(enemy)
	if (counts and kills == 0) or reward.level_ups > 0:
		SaveManager.save_game()
	return reward


func rest() -> void:
	player_data.heal(player_data.max_hp)
