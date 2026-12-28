extends Node
## Test server for net_test: a normal server plus one treant beside the fountain.

func _ready() -> void:
	Net._start_server(24599, "127.0.0.1")
	var treant := Monster.create(load("res://data/enemies/treant_sapling.tres"))
	treant.position = Vector3(6.5, 0, 0)
	Net._world.add_child(treant)
