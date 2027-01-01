class_name Cottage
extends Node3D
## A timber-framed home, one of three models (assets/source/make_homes.py) in
## colours of its own. Local +Z is the front (door side).

const MODELS := ["home_a", "home_b", "home_c"]
const BEAM := Color(0.36, 0.24, 0.15)
const STONE := Color(0.6, 0.58, 0.54)
## Where each model's lantern hangs, beside the door.
const LANTERNS := [Vector3(0.95, 2.1, 2.25), Vector3(-0.25, 2.3, 2.2), Vector3(0.2, 2.2, 1.55)]

@export var model := 0
@export var wall_color := Color(0.93, 0.88, 0.76)
@export var roof_color := Color(0.62, 0.3, 0.22)


func _ready() -> void:
	BuildingModel.add(self, MODELS[model], {"wall": wall_color, "roof": roof_color, "timber": BEAM, "stone": STONE.lightened(0.15), "stone2": STONE, "planks": BEAM.lightened(0.15)})
	DecorProps.wall_lantern(self, LANTERNS[model], Vector3(0, 0, 1))
	BuildingModel.solid(self, [[Vector3(6.4, 4.0, 5.4), Vector3(0, 2.0, 0)]])
