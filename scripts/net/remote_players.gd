extends Node3D
## Shows every other online player in the world, following Net.players.

var _shown := {}  # peer id -> RemotePlayer


func _process(_delta: float) -> void:
	for id in _shown.keys():
		if not Net.players.has(id) or not is_same(_shown[id].info, Net.players[id]):  # gone, or sent anew
			_shown[id].queue_free()
			_shown.erase(id)
	if not Net.online:
		return
	for id in Net.players:
		if not _shown.has(id):
			var remote := RemotePlayer.new()
			remote.info = Net.players[id]
			add_child(remote)
			_shown[id] = remote
