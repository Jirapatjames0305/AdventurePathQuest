class_name OfflineHunt
## Hunting while the player is logged out (online only: the time comes from the
## server). Nothing runs meanwhile; the next login works out the result.

## Kills by hand before a hero can be left to hunt a monster.
const KILLS_NEEDED := 20
## Part of the pace of a player hunting by hand.
const RATE := 0.25
const MAX_SECONDS := 8 * 3600
## Walking to the next monster and waiting for it, on top of the fight.
const SECONDS_BETWEEN := 16.0


## Every monster a hero can be sent after: all that live in camps, no bosses.
static func targets() -> Array[EnemyData]:
	var found: Array[EnemyData] = []
	for camp in ForestRegion.CAMPS + CrystalCaves.CAVE_CAMPS + GreenwaterCoast.SHORE_CAMPS:
		var enemy: EnemyData = load("res://data/enemies/%s.tres" % camp[0])
		if not enemy.boss and not enemy in found:
			found.append(enemy)
	return found


static func find(enemy_name: String) -> EnemyData:
	for enemy in targets():
		if enemy.display_name == enemy_name:
			return enemy
	return null


static func unlocked(data: PlayerData, enemy: EnemyData) -> bool:
	return data.kills.get(enemy.display_name, 0) >= KILLS_NEEDED


## What `seconds` of hunting bring: {enemy, seconds, exp, gold, items}, or {} if
## nothing. EXP is capped at one level for the full 8 hours and at the same share
## of a level for less, so logging in often brings no more than staying away.
static func result(data: PlayerData, seconds: int) -> Dictionary:
	var enemy := find(data.hunting)
	if not enemy:
		return {}
	seconds = clampi(seconds, 0, MAX_SECONDS)
	var swings := ceili(float(enemy.max_hp) / Skills.damage(Skills.basic(data.weapon_kind()), data))
	var kills := seconds * RATE / (SECONDS_BETWEEN + swings * data.swing_time())
	var each := enemy.exp_reward * enemy.exp_factor(data.level)
	var cap := float(data.exp_to_next()) * seconds / MAX_SECONDS
	var experience := int(minf(kills * each, cap))
	if experience == 0:
		return {}
	var paid := experience / each * enemy.exp_factor(data.level)  # kills; weak monsters pay less of everything
	var items := {}
	for id in enemy.drops:
		var count := int(paid * enemy.drops[id])
		if count > 0:
			items[id] = count
	return {"enemy": enemy.display_name, "seconds": seconds, "exp": experience,
		"gold": int(paid * enemy.gold_reward), "items": items}


## Adds the result to the hero. Never quest progress, Power or kill counts.
static func pay(data: PlayerData, seconds: int) -> Dictionary:
	var found := result(data, seconds)
	if found:
		data.gold += found.gold
		for id in found.items:
			data.add_item(PlayerData.find_item(id), found.items[id])
		found["level_ups"] = data.gain_exp(found.exp)
	return found
