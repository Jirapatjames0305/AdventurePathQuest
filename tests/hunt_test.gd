extends Node
## Headless test for the rules of hunting while logged out.
## The login itself is covered by net_test.
## Run: Godot --headless res://tests/hunt_test.tscn

var _ok := true


func _ready() -> void:
	var data := GameManager.player_data
	var names := OfflineHunt.targets().map(func(enemy: EnemyData) -> String: return enemy.display_name)
	_check(names.size() == 21 and not "Alpha Wolf" in names, "21 monsters and no boss, got %s" % [names])

	# 20 kills by hand unlock a monster; bosses and nonsense never.
	data.kills = {"Forest Wolf": 19, "Alpha Wolf": 50}
	for id in ["Forest Wolf", "Alpha Wolf", "Nobody", ""]:
		GameManager.act("hunt", id)
		_check(data.hunting == "", "'%s' should be refused" % id)
	_check(OfflineHunt.pay(data, 8 * 3600).is_empty() and data.gold == 10, "no target, no reward")
	data.kills["Forest Wolf"] = 20
	GameManager.act("hunt", "Forest Wolf")
	_check(data.hunting == "Forest Wolf", "20 kills should unlock the wolf")

	# One level (100 EXP at level 1) in 8 hours: 1 EXP every 288 s. Gold follows, 8 for 40 EXP.
	_check(OfflineHunt.pay(data, 287).is_empty(), "287 s is too short")
	_check(OfflineHunt.pay(data, -500).is_empty(), "a clock set back should give nothing")
	var half := OfflineHunt.pay(data, 4 * 3600)
	_check(half.exp == 50 and half.gold == 10 and data.experience == 50 and data.gold == 20, "4 hours should bring half a level: %s" % half)

	var before := data.to_dict()
	var night := OfflineHunt.pay(data, 8 * 3600)
	_check(night.exp == 100 and night.gold == 20 and night.level_ups == 1 and data.level == 2 and data.experience == 50, "8 hours should bring one level: %s" % night)
	_check(half.items == {} and night.items == {}, "2.5 wolves are too few for a pelt")
	_check(data.kills == before.kills and data.quests == before.quests, "kills and quests should not change")
	_check(data.power == before.power + PlayerData.LEVEL_UP_POWER, "Power should only come from the level")

	# Logging in every 10 minutes brings no more than one long absence.
	var often := 0
	for i in 48:
		often += OfflineHunt.result(data, 600).get("exp", 0)
	_check(often > 0 and often <= OfflineHunt.result(data, 8 * 3600).exp, "short absences should not pay more, got %d" % often)

	# At a higher level more kills fit under the cap, and bring materials.
	data.level = 9
	var pelts: int = OfflineHunt.result(data, 8 * 3600).items.get("wolf_pelt", 0)
	_check(pelts == 7, "900 EXP is 22.5 wolves, so 7 pelts, got %d" % pelts)
	data.experience = 0
	OfflineHunt.pay(data, 8 * 3600)
	_check(data.item_qty("wolf_pelt") == 7, "the pelts should be in the bag")

	# A monster far too weak stays below the cap: its own pace decides.
	data.level = 60
	_check(OfflineHunt.result(data, 8 * 3600).exp < data.exp_to_next() / 2, "weak monsters should not bring a level")

	# At most 8 hours count.
	_check(OfflineHunt.result(data, 9 * 3600) == OfflineHunt.result(data, 8 * 3600), "only 8 hours should count")

	# The choice is saved, and older saves without one still load.
	var saved := data.to_dict()
	var copy := PlayerData.new()
	copy.from_dict(saved)
	_check(copy.hunting == "Forest Wolf", "the target should be saved")
	saved.erase("hunting")
	copy.from_dict(saved)
	_check(copy.hunting == "", "an older save should load")

	if _ok:
		print("[TEST] PASS — hunting while logged out follows its rules")
	get_tree().quit(0 if _ok else 1)


func _check(condition: bool, message: String) -> void:
	if not condition:
		printerr("[TEST] FAIL: " + message)
		_ok = false
