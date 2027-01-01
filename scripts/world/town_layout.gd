class_name TownLayout
extends Node3D
## The plan of Ravenfall: every street and building in one place. The plaza
## with the fountain (TownSquare), the park and the wall stand by themselves.
## The guild hall closes the west end of the axis that comes in at the gate,
## the church the north side, the shops line the avenue between gate and plaza,
## crafts and the inn Smith Lane, and homes fill the south and the Old Quarter.
## Fronts face +x or +z, the two sides the camera sees.

const WEST_FRONT := PI / 2.0  # turned to +x

## [name, width, corners as (x, z)]
const STREETS := [
	["ForestRoad", 5.0, [Vector2(140, 0), Vector2(62, 0)]],
	["HighStreet", 7.0, [Vector2(62, 0), Vector2(16, 0)]],
	["GuildWalk", 7.0, [Vector2(-16, 0), Vector2(-18, 0)]],
	["GuildCourt", 14.0, [Vector2(-17.6, 0), Vector2(-27.5, 0)]],
	["ChurchWalk", 7.0, [Vector2(0, -16), Vector2(0, -18)]],
	["ChurchCourt", 10.0, [Vector2(0, -17.6), Vector2(0, -25.8)]],
	["MarketStreet", 6.0, [Vector2(5, 16), Vector2(5, 42)]],
	["SouthStreet", 5.0, [Vector2(-42, 42), Vector2(56, 42)]],
	["SmithLane", 4.5, [Vector2(-20, 7), Vector2(-20, 42)]],
	["EastStreet", 5.0, [Vector2(40, 0), Vector2(40, 42)]],
	["GateLane", 3.5, [Vector2(56, 0), Vector2(56, 42)]],
	["OldStreet", 3.5, [Vector2(-5, -21), Vector2(-46, -21)]],
	["OldQuarter", 3.5, [Vector2(-46, -21), Vector2(-46, -40), Vector2(-14, -40), Vector2(-14, -21)]],
]
## [name, script, (x, z), turn, scale]
const LANDMARKS := [
	["GuildHall", preload("res://scripts/world/guild_hall.gd"), Vector2(-36, 0), WEST_FRONT, 1.0],
	["Church", preload("res://scripts/world/church.gd"), Vector2(0, -39), 0.0, 1.0],
	["Blacksmith", preload("res://scripts/world/blacksmith.gd"), Vector2(-32, 17.5), WEST_FRONT, 0.85],
	["Tavern", preload("res://scripts/world/tavern.gd"), Vector2(-34, 31.4), WEST_FRONT, 1.0],
	["GeneralStore", preload("res://scripts/world/general_store.gd"), Vector2(24.75, -12), 0.0, 1.0],
	["MagicShop", preload("res://scripts/world/magic_shop.gd"), Vector2(40, -12), 0.0, 1.0],
]
## Homes: [(x, z), turn]
const HOMES := [
	# East Street and Gate Lane.
	[Vector2(33.5, 10), WEST_FRONT], [Vector2(33.5, 18.5), WEST_FRONT],
	[Vector2(50, 11), WEST_FRONT], [Vector2(50, 21), WEST_FRONT], [Vector2(50, 31), WEST_FRONT],
	# South Street.
	[Vector2(-7.2, 34.5), 0.0], [Vector2(12.5, 35.5), 0.0], [Vector2(21, 34.5), 0.0], [Vector2(29.5, 35.5), 0.0],
	# The Old Quarter, round its green with the well.
	[Vector2(-39, -26.3), 0.0], [Vector2(-22, -26.3), 0.0],
	[Vector2(-41, -44.8), 0.0], [Vector2(-31, -46.3), 0.0], [Vector2(-21, -45.5), 0.0],
	# The yards along the south wall.
	[Vector2(-38, 48.8), WEST_FRONT], [Vector2(-22, 48.8), WEST_FRONT],
]
const HOME_WALLS := [Color(0.93, 0.88, 0.76), Color(0.95, 0.9, 0.82), Color(0.9, 0.84, 0.72), Color(0.88, 0.86, 0.8), Color(0.94, 0.85, 0.74)]
const HOME_ROOFS := [Color(0.62, 0.3, 0.22), Color(0.3, 0.42, 0.6), Color(0.35, 0.5, 0.32), Color(0.68, 0.42, 0.24), Color(0.46, 0.34, 0.5), Color(0.55, 0.26, 0.28), Color(0.28, 0.48, 0.5)]


func _ready() -> void:
	for street in STREETS:
		var road := StonePath.new()
		road.name = street[0]
		road.width = street[1]
		road.corners = PackedVector3Array(street[2].map(func(p: Vector2) -> Vector3: return Vector3(p.x, 0, p.y)))
		add_child(road)
	for landmark in LANDMARKS:
		var building: Node3D = landmark[1].new()
		building.name = landmark[0]
		building.scale = Vector3.ONE * landmark[4]
		_place(building, landmark[2], landmark[3])
	for i in HOMES.size():
		var home := Cottage.new()
		home.name = "Home%d" % (i + 1)
		home.model = i * 2 % 3
		home.wall_color = HOME_WALLS[i % HOME_WALLS.size()]
		home.roof_color = HOME_ROOFS[i % HOME_ROOFS.size()]
		_place(home, HOMES[i][0], HOMES[i][1])


func _place(building: Node3D, at: Vector2, turn: float) -> void:
	building.position = Vector3(at.x, 0, at.y)
	building.rotation.y = turn
	building.add_to_group("fade_occluder")
	building.add_to_group("house")
	add_child(building)
