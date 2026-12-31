class_name MagicShop
extends Node3D
## The magic shop (assets/source/make_magic_shop.py), the odd one of the town:
## a crooked purple house whose corner turret wears a witch's hat, with a
## copper-domed plant room, windows of glowing potions and a moon-and-star
## sign. Local +Z is the front.

const COLOURS := {
	"wall": Color(0.94, 0.89, 0.78),
	"roof": Color(0.4, 0.3, 0.53),
	"round": Color(0.42, 0.28, 0.56),
	"round2": Color(0.36, 0.62, 0.55),
	"timber": Color(0.36, 0.24, 0.15),
	"stone": Color(0.68, 0.65, 0.64),
	"stone2": Color(0.6, 0.57, 0.56),
}


func _ready() -> void:
	BuildingModel.add(self, "magic_shop", COLOURS)
	var rng := RandomNumberGenerator.new()
	rng.seed = 61
	for x in [-1.5, 0.6]:
		DecorProps.wall_lantern(self, Vector3(x, 2.7, 3.45), Vector3(0, 0, 1))
	for at in [Vector3(-2.3, 0, 5.35), Vector3(0.72, 0, 4.0)]:
		DecorProps.potted_plant(self, at, rng)
	BuildingModel.solid(self, [[Vector3(13.6, 4.0, 10.1), Vector3(0, 2.0, 0)]])
