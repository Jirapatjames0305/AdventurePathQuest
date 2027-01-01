extends Node
## Test server for net_test: a normal server plus one treant beside the
## fountain (not with "--small"). Whoever accepts "boar_trouble" is struck
## down on the spot (with "--small": loses 20 HP). The
## first party gets a second treant, killed by its second member alone.
## Accepting "alpha_hunt" puts a hero near the warp; the Crystal
## Golem then waits for them in the caves, and three seconds there strike them down. The trial of class 2 is passed as soon as it is accepted.
## All townspeople but Elowen stand by the fountain, where the heroes begin.
## With "--small", "wolf_cull" gives level 30, what a first
## weapon upgrade costs and a still treant
## that always drops its bark, and Alice and Carol first appear inside the town gate.
## With "--stalls" it is a plain server.

var _small := "--small" in OS.get_cmdline_user_args()
var _at_gate := ["Alice", "Carol"]
var _party_kill := false
var _in_caves := 0.0


func _ready() -> void:
	get_tree().set_deferred("current_scene", null)  # so the server keeps this scene
	if "--stalls" in OS.get_cmdline_user_args():  # for stall_test: nothing added
		Net._start_server(24597, "127.0.0.1", "user://test_server_stalls")
		set_process(false)
		return
	Net._start_server(24598 if _small else 24599, "127.0.0.1", "user://test_server_small" if _small else "user://test_server")
	for entry in TownNpcs.NPCS:
		if entry.service != "magic":
			entry.zone = "ravenfall"
			entry.at = Vector2(3, 4)
	if _small:
		return
	var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
	treant.position = Vector3(6.5, 0, 0)
	Net._rooms[0].add_child(treant)


func _process(delta: float) -> void:
	for hero: NetHero in Net._heroes.values():
		if _small and Net.players[hero.peer].name in _at_gate:
			_at_gate.erase(Net.players[hero.peer].name)
			Net._put(hero, "ravenfall", Vector3(57, 1, 0))
		if hero.data.quests.get("wolf_cull", {}).get("state", 0) == QuestManager.State.ACTIVE and hero.data.level < 30 and _small:
			hero.data.level = 30
			hero.data.gold += 100
			hero.data.add_item(PlayerData.find_item("slime_gel"), 3)
			for old: Monster in hero.room.monsters.values():  # the last player's
				Net.tell_monster(old, "die", null)
				old.queue_free()
			var target := Monster.create(load("res://data/enemies/treant_sapling.tres"))
			target.position = Vector3(6.5, 0, 0)
			target.respawn_time = 9999.0
			hero.room.add_child(target)
			target.set_physics_process(false)
			target.data.drops = {"treant_bark": 1.0}
			if hero.data.character_id == "beginner" and Net.players[hero.peer].name == "Robin":  # who must not hit both
				var second := Monster.create(target.data)
				second.position = Vector3(6.5, 0, -3)
				hero.room.add_child(second)
				second.set_physics_process(false)
		if hero.party.size() == 2 and not _party_kill and not _small:
			_party_kill = true
			var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
			treant.position = Vector3(6.5, 0, 3)
			Net._rooms[0].add_child(treant)
			treant.take_hit(9999, hero.party[1])
		if hero.data.quests.get("trial_2", {}).get("state", 0) == QuestManager.State.ACTIVE:
			GameManager.run_as(hero.data, QuestManager.record_kill.bind("Crystal Golem"))
		if hero.data.quests.get("alpha_hunt", {}).get("state", 0) == QuestManager.State.ACTIVE:
			hero.data.quests.erase("alpha_hunt")
			Net._put(hero, "ravenfall", Vector3(262, 1, -92))
		if hero.room.zone == "caves" and not hero.fainted:
			if _in_caves == 0.0:
				for monster: Monster in hero.room.monsters.values():
					if monster.boss:
						monster.global_position = Vector3(hero.global_position.x, 0, 6.5)
						monster._home = monster.global_position
			_in_caves += delta
			if _in_caves > 3.0:
				hero.take_hit(9999)
		if hero.data.quests.get("boar_trouble", {}).get("state", 0) == QuestManager.State.ACTIVE:
			hero.data.quests.erase("boar_trouble")
			hero.take_hit(20 if _small else 9999)
