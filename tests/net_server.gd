extends Node
## Test server for net_test: a normal server plus one treant beside the
## fountain. Whoever accepts "boar_trouble" is struck down on the spot. The
## first party gets a second treant, killed by its second member alone.

const FOLDER := "user://test_server"

var _party_kill := false


func _ready() -> void:
	get_tree().set_deferred("current_scene", null)  # so the server keeps this scene
	Net._start_server(24599, "127.0.0.1", FOLDER)
	var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
	treant.position = Vector3(6.5, 0, 0)
	Net._world.add_child(treant)


func _process(_delta: float) -> void:
	for hero: NetHero in Net._heroes.values():
		if hero.party.size() == 2 and not _party_kill:
			_party_kill = true
			var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
			treant.position = Vector3(6.5, 0, 3)
			Net._world.add_child(treant)
			treant.take_hit(9999, hero.party[1])
		if hero.data.quests.get("boar_trouble", {}).get("state", 0) == QuestManager.State.ACTIVE:
			hero.data.quests.erase("boar_trouble")
			hero.take_hit(9999)
