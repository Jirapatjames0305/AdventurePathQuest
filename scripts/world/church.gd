class_name Church
extends Node3D
## The stone church (assets/source/make_church.py): a nave with a transept and
## an apse, stair turrets, and the bell tower with its spire over the entrance.
## Local +Z is the front (entrance).

const STONE := Color(0.82, 0.79, 0.73)
const TRIM := Color(0.9, 0.87, 0.8)
const ROOF := Color(0.34, 0.39, 0.5)
const WOOD := Color(0.36, 0.23, 0.13)
## The tower's face, where the lanterns hang and the plants stand.
const FRONT := 11.95


func _ready() -> void:
	BuildingModel.add(self, "church", {"stone": STONE, "wall": TRIM, "roof": ROOF, "timber": WOOD, "planks": WOOD.lightened(0.15)})
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	for x in [-2.6, 2.6]:
		DecorProps.potted_plant(self, Vector3(x, 0, FRONT + 0.9), rng, 1.2)
	for x in [-1.6, 1.6]:
		DecorProps.wall_lantern(self, Vector3(x, 3.0, FRONT + 0.83), Vector3(0, 0, 1))
	BuildingModel.solid(self, [
		[Vector3(9.6, 4.0, 17.0), Vector3(0, 2.0, -0.6)],
		[Vector3(4.6, 4.0, 5.8), Vector3(0, 2.0, 10.1)],
	])
