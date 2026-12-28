class_name WorldChest
extends TreasureChest
## A chest standing in the world (OW5), opened once with F. Which chests are
## open is kept in PlayerData.opened_chests.

var id := ""
var gold := 0
var items: Array[ItemData] = []
## Enemy display_name that must be defeated first ("" = none).
var guardian := ""


func _ready() -> void:
	super()
	add_to_group("chest")
	if GameManager.player_data.opened_chests.has(id):
		open(true)


func locked() -> bool:
	return guardian != "" and not GameManager.player_data.kills.has(guardian)


func prompt() -> String:
	return "🔒 Defeat the %s first" % guardian if locked() else "Open chest"


## Gives the contents once. Returns what was found, or "" if nothing.
func collect() -> String:
	if is_open or locked():
		return ""
	var player := GameManager.player_data
	player.opened_chests[id] = true
	player.gold += gold
	var found := "+%d Gold" % gold
	for item in items:
		player.add_item(item)
		found += "   +1 %s %s" % [item.emoji, item.display_name]
	SaveManager.save_game()
	open()
	Vfx.chest_sparkle(self, Vector3(0, 0.7, 0))
	return found
