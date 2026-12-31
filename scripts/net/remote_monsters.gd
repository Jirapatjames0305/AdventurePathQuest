extends Node3D
## Shows the server's monsters in an online world, following Net.monsters.

var _shown := {}  # monster id -> Monster


func _ready() -> void:
	Net.monster_event.connect(_on_event)


func _process(_delta: float) -> void:
	for id in _shown.keys():
		# Left behind in another room, or here anew after leaving and coming back.
		if not Net.monsters.has(id) or not is_same(_shown[id].puppet, Net.monsters[id]):
			_shown[id].queue_free()
			_shown.erase(id)
	if not Net.online:
		return
	for id in Net.monsters:
		if not _shown.has(id):
			var info: Dictionary = Net.monsters[id]
			var monster := Monster.create(load(info.enemy), info.boss)
			monster.net_id = id
			monster.puppet = info
			monster.position = info.position
			monster.rotation.y = info.yaw
			add_child(monster)
			_shown[id] = monster


func _on_event(id: int, event: String, value: Variant) -> void:
	if _shown.has(id):
		_shown[id].show_event(event, value)
		if event == "die":
			_shown.erase(id)
