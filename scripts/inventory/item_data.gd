class_name ItemData
extends Resource
## Data for one item (potion, weapon, ...). Phase 2 data-driven items.

## Kind of weapon -> its name, its normal attack (Skills.ALL) and how a hero stands with it.
const KINDS := {
	"": {"name": "Weapon", "basic": "strike", "idle": "Idle"},
	"sword": {"name": "Sword", "basic": "strike", "idle": "Idle"},
	"greatsword": {"name": "Greatsword", "basic": "hew", "idle": "2H_Melee_Idle"},
	"fire": {"name": "Fire staff", "basic": "strike", "idle": "Idle_Staff"},
	"water": {"name": "Water staff", "basic": "strike", "idle": "Idle_Staff"},
	"lightning": {"name": "Lightning staff", "basic": "strike", "idle": "Idle_Staff"},
	"dagger": {"name": "Daggers", "basic": "strike", "idle": "Idle"},
	"katar": {"name": "Katars", "basic": "claw", "idle": "Idle"},
	"axe": {"name": "Axe", "basic": "strike", "idle": "Idle"},
	"hammer": {"name": "Hammer", "basic": "hew", "idle": "2H_Melee_Idle"},
	"bow": {"name": "Bow", "basic": "shot", "idle": "Idle_Bow"},
	"crossbow": {"name": "Crossbows", "basic": "dart", "idle": "Idle"},
}

@export var id: String = ""
@export var display_name: String = "Item"
@export_enum("potion", "weapon", "material") var type: String = "potion"
## Only for the eye: the colour of the card behind it (UiKit.RARITY_COLOURS).
@export_enum("common", "rare", "epic", "legendary") var rarity: String = "common"
## potion: heal amount. weapon: ATK bonus.
@export var value: int = 0
## weapon: the only CharacterModel id that can wear it, and from which level on.
@export var job: String = ""
@export var level := 1
## weapon: which skills it brings, see KINDS and Skills.BARS.
@export var kind := ""
## A normal attack takes this many times as long and does this many times the damage.
@export var pace := 1.0
## What a shop asks; for a material, which no shop has, what it pays.
@export var price: int = 0
## What the smith needs besides, item id -> count. A weapon among them hands its upgrades on.
@export var materials := {}
@export_multiline var description: String = ""


## `bonus`: what upgrades add to a weapon.
func effect_text(bonus := 0) -> String:
	match type:
		"potion":
			return "+%d HP" % value
		"weapon":
			return "ATK +%d" % (value + bonus)
	return ""


func icon() -> Texture2D:
	return load("res://assets/icons/items/%s.png" % id)
