extends Node
## SaveManager — autoload singleton. One save slot, written automatically:
## every minute, on quitting, and at key moments (level-up, first kill of a
## kind, quest claim, purchase, chest, entering town). Loading always starts
## the hero in town. Offline play only: online, the server keeps the hero.

const VERSION := 1
const AUTOSAVE_SECONDS := 60.0

## Tests point this at another file.
var path := "user://save.json"
## False until a game is started or continued, so nothing is saved before that.
var active := false

var _since_save := 0.0


func _process(delta: float) -> void:
	_since_save += delta
	if _since_save >= AUTOSAVE_SECONDS:
		save_game()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		save_game()


func save_game() -> void:
	_since_save = 0.0
	if not active:
		return
	var data := GameManager.player_data.to_dict()
	data["version"] = VERSION
	# Written beside the old save first, so a crash can't leave half a file.
	var file := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(data, "\t", false))
		file.close()
	if not file or DirAccess.rename_absolute(path + ".tmp", path) != OK:
		push_error("Could not write the save file %s" % path)
		get_tree().call_group("toaster", "show_toast", "⚠️ Could not save the game")


## The saved game, or {} if there is none. An unreadable file is set aside,
## not overwritten.
func read_save() -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) == OK and json.data is Dictionary and json.data.get("version") == VERSION:
		return json.data
	push_warning("Unreadable save file kept as %s.broken" % path)
	DirAccess.rename_absolute(path, path + ".broken")
	return {}


func load_game() -> bool:
	var data := read_save()
	if data.is_empty():
		return false
	GameManager.player_data = PlayerData.new()
	GameManager.player_data.from_dict(data)
	active = true
	return true


func start_new_game() -> void:
	active = true
	save_game()
