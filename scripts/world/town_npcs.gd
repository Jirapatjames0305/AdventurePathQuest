extends Node3D
## The townspeople who do something for the hero, each in front of the
## building they work in. The plaza is left to the players.

## [(x, z), turn, character, name, role, marker colour, service, look]
const NPCS := [
	[Vector2(-25.5, -5.5), PI / 2.0, "knight", "Captain Aldric", "Guild Quests", Color(0.98, 0.8, 0.3), "quests", {"face": 5, "eyes": 6, "hair": 1, "hair_color": 6, "skin": 2}],
	[Vector2(26.8, -4.4), 0.0, "rogue", "Mira", "General Store", Color(0.45, 0.85, 0.5), "store", {"face": 6, "eyes": 2, "hair": 5, "hair_color": 5, "skin": 1}],
	[Vector2(42, -4.4), 0.0, "mage", "Elowen", "Magic Shop", Color(0.75, 0.55, 1.0), "magic", {"face": 7, "eyes": 4, "hair": 3, "hair_color": 4, "skin": 4}],
	[Vector2(-23.6, 15.5), PI / 2.0, "barbarian", "Borin", "Weapon Upgrades", Color(1.0, 0.55, 0.28), "smith", {"face": 0, "eyes": 1, "hair": 6, "hair_color": 1, "skin": 3}],
	[Vector2(-24.4, 32.2), PI / 2.0, "archer", "Tilda", "Inn", Color(0.95, 0.5, 0.45), "rest", {"face": 2, "eyes": 3, "hair": 4, "hair_color": 2, "skin": 1}],
]


func _ready() -> void:
	for entry in NPCS:
		var npc := Npc.new()
		npc.name = String(entry[3]).replace(" ", "")
		npc.position = Vector3(entry[0].x, 0.0, entry[0].y)
		npc.rest_yaw = entry[1]
		npc.character_id = entry[2]
		npc.display_name = entry[3]
		npc.role = entry[4]
		npc.marker_color = entry[5]
		npc.service = entry[6]
		npc.look = entry[7]
		add_child(npc)
