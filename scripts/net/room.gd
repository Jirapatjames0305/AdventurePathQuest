class_name Room
extends SubViewport
## Server only: one channel of one zone. A viewport with its own 3D world, so
## heroes and monsters in different rooms never touch or see each other.

var zone: String
var channel: int
var heroes := {}  # peer id -> NetHero
var monsters := {}  # id -> Monster


func _init(in_zone: String, number: int) -> void:
	zone = in_zone
	channel = number
	name = "%s_%d" % [zone, channel]
	own_world_3d = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(Zones.create_region(zone))
