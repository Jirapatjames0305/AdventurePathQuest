extends Node
## Test server for net_test: a normal server plus one treant beside the
## fountain (not with "--small"). Whoever accepts "boar_trouble" is struck
## down on the spot (with "--small": loses 20 HP). The
## first party gets a second treant, killed by its second member alone.
## Accepting "alpha_hunt" puts a hero near the warp; the Crystal
## Golem then waits for them in the caves, and three seconds there strike them down. The trial of class 2 is passed as soon as it is accepted.
## With "--small", "wolf_cull" gives level 30, what a first
## weapon upgrade costs and a still treant
## that always drops its bark. With "-- --small" a channel holds one player.

var _party_kill := false
var _in_caves := 0.0


func _ready() -> void:
	var small := "--small" in OS.get_cmdline_user_args()
	if small:
		Net.channel_size = 1
	get_tree().set_deferred("current_scene", null)  # so the server keeps this scene
	Net._start_server(24598 if small else 24599, "127.0.0.1", "user://test_server_small" if small else "user://test_server")
	if small:
		return
	var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
	treant.position = Vector3(6.5, 0, 0)
	Net._rooms[0].add_child(treant)


func _process(delta: float) -> void:
	for hero: NetHero in Net._heroes.values():
		if hero.data.quests.get("wolf_cull", {}).get("state", 0) == QuestManager.State.ACTIVE and hero.data.level < 30 and Net.channel_size == 1:
			hero.data.level = 30
			hero.data.gold += 100
			hero.data.add_item(PlayerData.find_item("slime_gel"), 3)
			var target := Monster.create(load("res://data/enemies/treant_sapling.tres"))
			target.position = Vector3(6.5, 0, 0)
			hero.room.add_child(target)
			target.set_physics_process(false)
			target.data.drops = {"treant_bark": 1.0}
		if hero.party.size() == 2 and not _party_kill:
			_party_kill = true
			var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
			treant.position = Vector3(6.5, 0, 3)
			Net._rooms[0].add_child(treant)
			treant.take_hit(9999, hero.party[1])
		if hero.data.quests.get("trial_2", {}).get("state", 0) == QuestManager.State.ACTIVE:
			GameManager.run_as(hero.data, QuestManager.record_kill.bind("Crystal Golem"))
		if hero.data.quests.get("alpha_hunt", {}).get("state", 0) == QuestManager.State.ACTIVE:
			hero.data.quests.erase("alpha_hunt")
			Net._put(hero, hero.room, Vector3(262, 1, -92))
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
			hero.take_hit(20 if Net.channel_size == 1 else 9999)
