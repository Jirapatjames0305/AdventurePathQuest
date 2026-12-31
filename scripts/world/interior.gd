class_name Interior
extends Node3D
## A room inside one of Ravenfall's buildings, a zone of its own. The two far
## walls (-X and -Z) are seen, the near sides are open to the camera. The model
## is assets/buildings/inside_<zone>.glb (assets/source/make_inside_<zone>.py),
## with the middle of the floor as its origin. Each room is a script of its own
## that adds the model, its lamps and what stands in the way.

const DARK := Color(0.055, 0.045, 0.05)
const LAMP := Color(1.0, 0.76, 0.42)


static func create(zone: String) -> Interior:
	var room: Interior = load("res://scripts/world/inside_%s.gd" % zone).new()
	room.name = "Interior"
	var floor_area: Rect2 = Zones.ALL[zone].town
	room.position = Vector3(floor_area.get_center().x, 0, floor_area.get_center().y)
	room._enclose(floor_area.size)
	for warp in Zones.ALL[zone].warps:
		var door := Warp.create(warp)
		door.position -= room.position
		room.add_child(door)
	return room


## The ground and four walls to walk against.
func _enclose(size: Vector2) -> void:
	BuildingModel.solid(self, [
		[Vector3(size.x + 4, 1, size.y + 4), Vector3(0, -0.5, 0)],
		[Vector3(1, 4, size.y + 2), Vector3(-size.x / 2 - 0.5, 2, 0)],
		[Vector3(1, 4, size.y + 2), Vector3(size.x / 2 + 0.5, 2, 0)],
		[Vector3(size.x + 2, 4, 1), Vector3(0, 2, -size.y / 2 - 0.5)],
		[Vector3(size.x + 2, 4, 1), Vector3(0, 2, size.y / 2 + 0.5)],
	])


func _lamp(at: Vector3, reach := 8.0, energy := 1.6, colour := LAMP) -> void:
	var light := OmniLight3D.new()
	light.position = at
	light.omni_range = reach
	light.light_energy = energy
	light.light_color = colour
	add_child(light)
