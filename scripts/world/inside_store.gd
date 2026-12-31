extends Interior
## Mira's general store (assets/source/make_inside_store.py): cream plaster over
## green boards. Potions and pots on the left of the counter, cloth and tools on
## the right, greens under an awning, and a table of what adventurers sell her.

const COLOURS := {
	"wall": Color(0.9, 0.84, 0.72),
	"timber": Color(0.43, 0.3, 0.2),
	"stone2": Color(0.62, 0.58, 0.52),
	"planks": Color(0.58, 0.46, 0.35),
	"planks2": Color(0.36, 0.5, 0.38),
}


func _ready() -> void:
	BuildingModel.add(self, "inside_store", COLOURS)
	_lamp(Vector3(0, 3.6, -3.4), 8.0, 0.9)
	_lamp(Vector3(-5.2, 3.4, -3.0), 7.0, 0.65)
	_lamp(Vector3(-4.6, 3.4, 2.6), 8.0, 0.65)
	_lamp(Vector3(5.4, 3.4, -3.0), 7.0, 0.65)
	_lamp(Vector3(4.4, 3.6, 2.6), 8.0, 0.65)
	BuildingModel.solid(self, [
		[Vector3(5.5, 1.2, 0.9), Vector3(0, 0.6, -2.5)],  # counter
		[Vector3(16, 3, 0.7), Vector3(0, 1.5, -5.65)],  # shelves
		[Vector3(0.6, 3, 0.5), Vector3(-3.1, 1.5, -5.05)],  # ladder
		[Vector3(1.55, 1.2, 4.7), Vector3(-7.2, 0.6, 0.15)],  # greens
		[Vector3(1.7, 1.2, 2.5), Vector3(-7.15, 0.6, -3.75)],  # flour
		[Vector3(0.7, 1.0, 0.7), Vector3(-5.95, 0.5, -3.85)],
		[Vector3(0.9, 2, 0.7), Vector3(-7.4, 1, 3.35)],  # cloak
		[Vector3(1.0, 1.2, 1.9), Vector3(-7.4, 0.6, 4.9)],  # barrels
		[Vector3(0.75, 0.9, 0.75), Vector3(-6.45, 0.45, 5.15)],
		[Vector3(2.8, 1.2, 1.1), Vector3(6.5, 0.6, -5.35)],  # crates
		[Vector3(0.75, 1.2, 0.75), Vector3(7.35, 0.6, -4.25)],
		[Vector3(1.2, 1.2, 2.9), Vector3(5.75, 0.6, 0.55)],  # what she bought
		[Vector3(1.8, 1.0, 0.9), Vector3(6.95, 0.5, 5.25)],  # pumpkins
		[Vector3(1.2, 0.6, 0.8), Vector3(7.1, 0.3, 4.3)],
	])
