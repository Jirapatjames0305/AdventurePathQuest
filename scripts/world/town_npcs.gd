class_name TownNpcs
extends Node3D
## The townspeople who do something for the hero, each in the building they
## work in; the smith works in the open. The plaza is left to the players.

## Each: zone, at (x, z), turn, character and look (the model), outfit if they have clothes of their own, name, role, marker
## colour, service (see NpcInteraction), portrait (assets/ui/portraits/<portrait>.png)
## and what they say: greeting, and [question, answer].
static var NPCS := [  # a variable only so that the test server can move them
	{"zone": "guild", "at": Vector2(4000, -5.0), "turn": 0.0, "character": "knight", "name": "Captain Astrid", "role": "Guild Quests",
		"color": Color(0.98, 0.8, 0.3), "service": "quests", "look": {"face": 7, "eyes": 6, "hair": 4, "hair_color": 1, "skin": 1}, "outfit": "astrid", "portrait": "astrid",
		"greeting": "Welcome to the Guild, adventurer. The board is full again, and I would rather send you than somebody I'd have to rescue.",
		"topic": ["What is the Guild?", "Everyone who walks out of that gate and means to come back. We share the work, the maps and the bad news. In return you get a job, a name and a drink next door."]},
	{"zone": "store", "at": Vector2(4600, -3.6), "turn": 0.0, "character": "rogue", "name": "Mira", "role": "General Store",
		"color": Color(0.45, 0.85, 0.5), "service": "store", "look": {"face": 4, "eyes": 2, "hair": 3, "hair_color": 0, "skin": 2}, "outfit": "mira", "portrait": "mira",
		"greeting": "There you are! Potions on the left, bargains on the right, and if your bag smells of slime, I'm buying.",
		"topic": ["Who buys all that slime?", "Lamp makers, glue makers, and one baker I will not name. Everything has a price, my friend. The trick is knowing it before the other side does."]},
	{"zone": "magic", "at": Vector2(4400, -3.6), "turn": 0.0, "character": "mage", "name": "Elowen", "role": "Magic Shop",
		"color": Color(0.75, 0.55, 1.0), "service": "magic", "look": {"face": 7, "eyes": 4, "hair": 3, "hair_color": 10, "skin": 1}, "outfit": "elowen", "portrait": "elowen",
		"greeting": "Ah. The cards said someone would come in with muddy boots. Do mind the floating books, they bite when they are startled.",
		"topic": ["What do you know of the Crystal Caves?", "The crystals hum at night, and each of them hums the same note. Something large down there is answering. Take more elixirs than you think you need."]},
	{"zone": "ravenfall", "at": Vector2(-23.6, 15.5), "turn": PI / 2.0, "character": "barbarian", "name": "Borin", "role": "Weapon Upgrades",
		"color": Color(1.0, 0.55, 0.28), "service": "smith", "look": {"face": 0, "eyes": 1, "hair": 1, "hair_color": 11, "skin": 2}, "outfit": "borin", "portrait": "borin",
		"greeting": "Ha! Let me see that blade. Hm. Nothing that heat, a hammer and a little honesty won't put right.",
		"topic": ["Why do you need claws and shells?", "Iron alone is stubborn. A bit of what tried to kill you, melted in, and the weapon remembers how to hit back. My grandmother's words, and she never lost a customer."]},
	{"zone": "tavern", "at": Vector2(4200, -4.4), "turn": 0.0, "character": "archer", "name": "Tilda", "role": "Inn",
		"color": Color(0.95, 0.5, 0.45), "service": "rest", "look": {"face": 6, "eyes": 1, "hair": 3, "hair_color": 3, "skin": 1}, "outfit": "tilda", "portrait": "tilda",
		"greeting": "Come in, come in, the fire is lit! You look like a long road, love. Sit down before you fall down.",
		"topic": ["Heard anything new?", "A fisherman swears the shells at Greenwater Coast walk about at low tide. He also swears he paid his bill, so make of that what you will."]},
]
## Service -> shop key for ShopManager.get_stock().
const SHOPS := {"store": "potion", "magic": "magic", "smith": "smith"}
## Who a request is made to; "buy" depends on the goods.
const SERVICES := {"rest": "rest", "sell": "store", "upgrade": "smith", "accept": "quests", "claim": "quests", "hunt": "quests", "job": "quests"}


func _ready() -> void:
	for entry in NPCS:
		if entry.zone != GameManager.zone:
			continue
		var npc := Npc.new()
		npc.name = entry.name.replace(" ", "")
		npc.position = Vector3(entry.at.x, 0.0, entry.at.y)
		npc.rest_yaw = entry.turn
		npc.character_id = entry.character
		npc.display_name = entry.name
		npc.role = entry.role
		npc.marker_color = entry.color
		npc.service = entry.service
		npc.look = entry.look
		npc.outfit = entry.get("outfit", "")
		npc.portrait = entry.portrait
		npc.greeting = entry.greeting
		npc.topic = entry.topic
		add_child(npc)


## Server: whether the hero stands with the one this request is made to.
static func serves(action: String, id: String, hero: NetHero) -> bool:
	for entry in NPCS:
		if entry.zone != hero.room.zone or Vector2(hero.global_position.x, hero.global_position.z).distance_to(entry.at) > Npc.TALK_RANGE + Net.REACH_SLACK:
			continue
		if entry.service == SERVICES.get(action, "") or action == "buy" and entry.service in SHOPS and _sells(entry.service, id, hero):
			return true
	return false


static func _sells(service: String, id: String, hero: NetHero) -> bool:
	return GameManager.run_as(hero.data, ShopManager.get_stock.bind(SHOPS[service])).any(func(item: ItemData) -> bool: return item.id == id)
