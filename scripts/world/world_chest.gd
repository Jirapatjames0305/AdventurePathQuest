class_name WorldChest
extends TreasureChest
## A chest standing in the world (OW5), opened once with F. Which chests are
## open is kept in PlayerData.opened_chests.

var id := ""
## Enemy display_name that must be defeated first ("" = none).
var guardian := ""


func _ready() -> void:
	super()
	add_to_group("chest")
	if GameManager.player_data.opened_chests.has(id):
		open(true)
	GameManager.player_changed.connect(_on_player_changed)


func locked() -> bool:
	return guardian != "" and not GameManager.player_data.kills.has(guardian)


func prompt() -> String:
	return "🔒 Defeat the %s first" % guardian if locked() else "Open chest"


func _on_player_changed(_result: Dictionary) -> void:
	if not is_open and GameManager.player_data.opened_chests.has(id):
		open()
		Sound.play("chest_open")
		Vfx.chest_sparkle(self, Vector3(0, 0.7, 0))
