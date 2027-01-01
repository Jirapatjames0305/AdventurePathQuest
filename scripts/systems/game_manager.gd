extends Node
## GameManager — autoload singleton
## Holds the player's state and pays out kill rewards.

const SCENE_WORLD := "res://scenes/main.tscn"

## Part of the damage needed for a kill to count for quests and Power.
const KILL_SHARE := 0.2
const BOSS_KILL_SHARE := 0.05
## Extra EXP per additional party member sharing a kill.
const PARTY_BONUS := 0.1

signal enemy_defeated(enemy: EnemyData)
## The player's data changed through act() or, online, on the server.
## `result` says what to show: see perform().
signal player_changed(result: Dictionary)

## Created at declaration so scenes entering the tree before _ready can read it.
var player_data := PlayerData.new()
## The zone the world scene shows, and where in it the hero appears.
var zone := "ravenfall"
var spawn := Player.WAKE_SPAWN
## Ravenfall as `town_of` left it, for the way back. See world.gd.
var town: Array[Node] = []
var town_of: PlayerData


func _ready() -> void:
	print("[GameManager] Ready — Player Lv.%d | Power %d | HP %d/%d | Speed %d | Gold %d" % [
		player_data.level,
		player_data.power,
		player_data.hp,
		player_data.max_hp,
		player_data.speed,
		player_data.gold,
	])


func _exit_tree() -> void:
	forget_town()


func forget_town() -> void:
	for part in town:
		part.free()
	town.clear()


func goto_ravenfall() -> void:
	goto_zone("ravenfall", Player.WAKE_SPAWN)


func goto_zone(new_zone: String, at: Vector3) -> void:
	if new_zone != zone:
		Sound.play("warp")
	zone = new_zone
	spawn = at
	get_tree().change_scene_to_file(SCENE_WORLD)


## Pays the player for a kill. `share` is their part of the damage dealt: EXP
## and gold are split by it, and EXP also drops when the levels are far apart.
## A party shares one `share` between `people`, with a little extra EXP.
## Quest progress and Power need a fair share, so a single tap isn't enough.
## Each drop's chance is multiplied by the same part, so sharing makes no more of them.
## Power (50% of the enemy's) comes only with the first kill of each kind. If the
## enemy is more than LEVEL_GAP levels above the hero, it waits until they catch up.
func apply_victory_rewards(enemy: EnemyData, share := 1.0, people := 1) -> Dictionary:
	var counts := share >= (BOSS_KILL_SHARE if enemy.boss else KILL_SHARE)
	var part := share / people
	var kills: int = player_data.kills.get(enemy.display_name, 0)
	var power := enemy.power_reward() if counts and kills == 0 else 0
	var power_level := enemy.level - EnemyData.LEVEL_GAP
	if power > 0 and player_data.level < power_level:
		player_data.owed_power[power_level] = player_data.owed_power.get(power_level, 0) + power
		power = 0
	var reward := {
		"counts": counts,
		"power": power,
		"gold": maxi(1, roundi(enemy.gold_reward * part * (1.0 + player_data.bonus("gold")))),
		"exp": maxi(1, roundi(enemy.exp_reward * part * (1.0 + PARTY_BONUS * (people - 1)) * enemy.exp_factor(player_data.level))),
		"drops": enemy.drops.keys().filter(func(id: String) -> bool: return randf() < enemy.drops[id] * part),
	}
	for id in reward.drops:
		player_data.add_item(PlayerData.find_item(id))
	player_data.power += reward.power
	player_data.gold += reward.gold
	reward["level_ups"] = player_data.gain_exp(reward.exp)
	if counts:
		player_data.heal(ceili(player_data.max_hp * player_data.bonus("leech")))
		player_data.kills[enemy.display_name] = kills + 1
		QuestManager.record_kill(enemy.display_name)
		enemy_defeated.emit(enemy)
	if (counts and kills == 0) or reward.level_ups > 0:
		SaveManager.save_game()
	return reward


## Everything a player can do from a menu or hotkey goes through here. Offline
## it happens at once; online it is a request, and the server's answer arrives
## later. Either way player_changed follows.
func act(action: String, id := "") -> void:
	if Net.online:
		Net.request(action, id)
	else:
		player_changed.emit(perform(action, id))


## The rules for each action, applied to player_data. Returns what to show:
## "healed", "level_ups", "found" (a line for a chest or an upgrade) and "sound".
func perform(action: String, id: String) -> Dictionary:
	match action:
		"rest":
			player_data.heal(player_data.max_hp)
			return {"healed": true, "sound": "skill_heal"}
		"drink":
			var healed := player_data.use_best_potion() if id == "" else player_data.use_potion(id)
			return {"healed": healed, "sound": "potion" if healed else ""}
		"buy":
			var item := PlayerData.find_item(id)
			if item and ShopManager.buy(item):
				return {"sound": "coins"}
		"sell":
			if ShopManager.sell(id) > 0:
				return {"sound": "coins"}
		"upgrade":
			if ShopManager.upgrade():
				return {"found": "Upgraded: %s" % player_data.item_name(player_data.equipped_weapon()), "sound": "equip"}
		"equip":
			if player_data.has_item(id) and player_data.can_wear(player_data.inventory[id].item):
				player_data.equip_weapon(player_data.inventory[id].item)
				return {"sound": "equip"}
		"skill":
			# One name for each point, in the order they are spent: "sweep,sweep,might"
			var raised := false
			for skill in id.split(","):
				if not player_data.may_raise(skill):
					break
				player_data.raise_skill(skill)
				raised = true
			if raised:
				SaveManager.save_game()
				return {"sound": "equip"}
		"job":
			if player_data.may_choose_job() and id in CharacterModel.jobs():
				player_data.take_job(id)
				SaveManager.save_game()
				return {"found": "You are %s now!   +1 %s" % [CharacterModel.a_name(id), player_data.equipped_weapon().display_name], "sound": "quest_done"}
		"hunt":
			var prey := OfflineHunt.find(id)
			if prey and OfflineHunt.unlocked(player_data, prey):
				player_data.hunting = id
		"accept":
			QuestManager.accept(id)
			return {"sound": "quest_accept"}
		"claim":
			var rank := player_data.rank
			var result := {"level_ups": QuestManager.claim(id), "sound": "quest_done"}
			if player_data.rank > rank:
				result["found"] = "You are a %s now! Your skills are stronger" % CharacterModel.title(player_data.character_id, player_data.rank)
			return result
		"chest":
			return {"found": _open_chest(id)}
	return {}


## Runs a rule for someone else's data: how the server acts for each player.
func run_as(data: PlayerData, rule: Callable) -> Variant:
	var mine := player_data
	player_data = data
	var result: Variant = rule.call()
	player_data = mine
	return result


func _open_chest(id: String) -> String:
	var spec := ForestRegion.chest_spec(id)
	if spec.is_empty() or player_data.opened_chests.has(id):
		return ""
	if spec[4] != "" and not player_data.kills.has(spec[4]):
		return ""
	player_data.opened_chests[id] = true
	player_data.gold += spec[2]
	var found := "+%d Gold" % spec[2]
	for item_id in spec[3]:
		var item := PlayerData.find_item(item_id)
		player_data.add_item(item)
		found += "   +1 %s" % item.display_name
	SaveManager.save_game()
	return found
