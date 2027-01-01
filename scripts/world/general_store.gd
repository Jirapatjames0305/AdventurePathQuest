class_name GeneralStore
extends Node3D
## The general store (assets/source/make_store.py): a blue-roofed hall with a
## loft gable and hoist, a low warehouse beside it, and a stall of fruit, pots
## and cloth under a striped awning. A flour sack with a coin hangs over the
## door. Local +Z is the front.

const COLOURS := {
	"wall": Color(0.96, 0.9, 0.78),
	"roof": Color(0.28, 0.42, 0.55),
	"timber": Color(0.4, 0.26, 0.15),
	"stone": Color(0.7, 0.66, 0.6),
	"stone2": Color(0.62, 0.58, 0.52),
	"planks": Color(0.6, 0.42, 0.25),
}


func _ready() -> void:
	BuildingModel.add(self, "general_store", COLOURS)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for x in [1.05, 2.85]:
		DecorProps.wall_lantern(self, Vector3(x, 2.5, 3.65), Vector3(0, 0, 1))
	for x in [0.85, 3.05]:
		DecorProps.potted_plant(self, Vector3(x, 0, 4.4), rng)
	BuildingModel.solid(self, [[Vector3(13.6, 4.0, 11.7), Vector3(0, 2.0, 0.8)]])
