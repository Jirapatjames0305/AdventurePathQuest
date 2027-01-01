class_name Look
## What a player chooses when creating a hero: numbers into the lists below.
## Kept in PlayerData.look and sent to the other players.

const DEFAULT := {"face": 0, "eyes": 0, "hair": 0, "hair_color": 0, "skin": 0}
const FACES := ["Bold", "Gentle", "Sharp", "Sleepy", "Cheerful", "Stern", "Freckled", "Elegant"]
const HAIRS := ["Tousled", "Swept back", "Bob", "Long", "Ponytail", "Braids", "Spiky", "Wavy"]
## The first of each is the colour the models are painted in.
const SKINS := ["f2c39c", "fbdcc4", "e6ad7f", "cf9063", "a96c45", "7f4c30", "5a3524"]
## The last two hair colours are Elowen's and Borin's, beyond what COUNTS offers the players.
const HAIR_COLORS := ["6b4128", "2a2226", "a8683a", "f2c266", "fdeccb", "b8432b", "9aa3ad", "4868b8", "c86a96", "4b8a62", "b3a6e0", "a9502a"]
const EYES := ["3f9df0", "7a4a2a", "3fa45c", "d8952c", "8b5ad0", "d04a4a", "6f7f90"]
const COUNTS := {"face": 8, "eyes": 7, "hair": 8, "hair_color": 10, "skin": 7}


## Any value from outside -> a look that exists.
static func clean(raw: Variant) -> Dictionary:
	var look := DEFAULT.duplicate()
	if raw is Dictionary:
		for key in look:
			var value: Variant = raw.get(key)
			if (value is int or value is float) and value >= 0 and value < COUNTS[key]:
				look[key] = int(value)
	return look


static func random() -> Dictionary:
	var look := {}
	for key in DEFAULT:
		look[key] = randi() % COUNTS[key]
	return look


## What to multiply the painted colour of "skin", "hair" or "eyes" by.
static func tint(what: String, look: Dictionary) -> Vector3:
	var colors: Array = {"skin": SKINS, "hair": HAIR_COLORS, "eyes": EYES}[what]
	var chosen := Color(colors[look["hair_color" if what == "hair" else what]])
	var painted := Color(colors[0])
	return Vector3(chosen.r / painted.r, chosen.g / painted.g, chosen.b / painted.b)
