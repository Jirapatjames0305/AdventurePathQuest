class_name TownProps
extends Node3D
## What stands about in Ravenfall's streets: lamps along the roads, resting
## places round the square, goods, carts and signposts; and what grows on its
## lawns. Runs deferred and after the trees, so it can keep clear of everything.

const LAMP_SPACING := 12.0
## Lamps stand this far outside a road's edge.
const LAMP_OFFSET := 1.0
const TREE_CLEARANCE := 1.3
## [place, turn] of a bench with a trough of flowers and a lamp beside it,
## on the edge of the square and facing the fountain.
const RESTS := [
	[Vector3(14.4, 0, -8.0), -PI / 2.0], [Vector3(14.4, 0, 7.6), -PI / 2.0], [Vector3(-14.4, 0, -8.2), PI / 2.0], [Vector3(-14.4, 0, 8.6), PI / 2.0],
	[Vector3(-7.4, 0, -14.4), 0.0], [Vector3(6.1, 0, -14.4), 0.0], [Vector3(-5.6, 0, 14.4), PI], [Vector3(10.6, 0, 14.4), PI],
]
## [model, place, turn, half size of its collider]
const THINGS := [
	["signpost", Vector3(18.2, 0, 5.0), PI / 4.0, Vector3(0.3, 1.2, 0.3)],
	["signpost", Vector3(-17.6, 0, 8.6), PI / 4.0, Vector3(0.3, 1.2, 0.3)],
	["barrels", Vector3(51.0, 0, 5.4), 2.6, Vector3(0.85, 0.5, 0.85)],
	["crates", Vector3(58.4, 0, -5.4), 0.5, Vector3(0.9, 0.6, 0.8)],
	["cart", Vector3(46.5, 0, 4.9), 1.2, Vector3(0.8, 0.6, 1.3)],
	["cart", Vector3(-24.4, 0, 10.4), 1.9, Vector3(0.8, 0.6, 1.3)],
	["crates", Vector3(-24.4, 0, 23.6), PI, Vector3(0.9, 0.6, 0.8)],
	["barrels", Vector3(0.6, 0, 24.0), 0.4, Vector3(0.85, 0.5, 0.85)],
	["crates", Vector3(-44.4, 0, 41.0), -0.8, Vector3(0.9, 0.6, 0.8)],
	["barrels", Vector3(-24.4, 0, 38.0), 0.7, Vector3(0.85, 0.5, 0.85)],
]

var _body := StaticBody3D.new()
var _footprints: Array[Rect2] = []


func _ready() -> void:
	add_child(_body)
	_furnish.call_deferred()


func _furnish() -> void:
	_footprints = TownTrees.building_footprints(get_tree(), 0.5)
	_footprints.append_array(TownGreens.footprints())
	for rest in RESTS:
		var turn := Basis(Vector3.UP, rest[1])
		_put("bench", rest[0] + turn * Vector3(-1.2, 0, 0), rest[1], Vector3(1.0, 0.5, 0.35))
		_put("planter", rest[0] + turn * Vector3(1.3, 0, 0), rest[1], Vector3(0.95, 0.4, 0.4))
		var lamp: Vector3 = rest[0] + turn * Vector3(0.1, 0, -0.5)
		_lamp(lamp, rest[1])
		DecorProps.lamplight(self, lamp + Vector3.UP * 2.8)
	for thing in THINGS:
		_put(thing[0], thing[1], thing[2], thing[3])
	for road: StonePath in get_tree().get_nodes_in_group("roads"):
		if road.get_parent() is Park:
			continue
		for i in road.corners.size() - 1:
			_light_street(road, road.corners[i], road.corners[i + 1])
	MeshMerger.merge(self, GroundCover.SQUARE)
	if not Net.is_server:
		var cover := GroundCover.new()
		cover.lawn = true
		add_child(cover)
		cover.grow(TownWall.BOUNDS.grow(-1.0), _is_bare)


## Lamps on alternating sides of a straight piece of road inside the walls.
func _light_street(road: StonePath, from: Vector3, to: Vector3) -> void:
	var along := (to - from).normalized()
	var side := Vector3(along.z, 0, -along.x)
	for i in int(from.distance_to(to) / LAMP_SPACING):
		var out := side * (1.0 if i % 2 == 0 else -1.0)
		var at := from + along * LAMP_SPACING * (i + 0.5) + out * (road.width / 2.0 + LAMP_OFFSET)
		if TownWall.BOUNDS.grow(-3.0).has_point(Vector2(at.x, at.z)) and _is_free(at):
			_lamp(at, atan2(-out.x, -out.z) + PI / 2.0)


func _is_free(at: Vector3) -> bool:
	if RoadKerbs.is_paved(get_tree(), at, null, 0.7) or _in_building(Vector2(at.x, at.z)) or TownGreens.covers(at, 0.5):
		return false
	for source in get_tree().get_nodes_in_group("tree_source"):
		for tree in source.trees:
			if tree[0].distance_to(at) < TREE_CLEARANCE:
				return false
	return true


func _in_building(p: Vector2) -> bool:
	for rect in _footprints:
		if rect.has_point(p):
			return true
	return false


## Where no grass grows, for GroundCover.
func _is_bare(p: Vector2, radius: float) -> bool:
	if _in_building(p):
		return true
	var at := Vector3(p.x, 0, p.y)
	for park: Park in get_tree().get_nodes_in_group("park"):
		if park.in_pond(at):
			return true
	return RoadKerbs.is_paved(get_tree(), at, null, 0.45 + radius)


func _lamp(at: Vector3, yaw: float) -> void:
	_put("lamp_post", at, yaw, Vector3(0.2, 1.5, 0.2))


func _put(model: String, at: Vector3, yaw: float, half: Vector3) -> void:
	DecorProps.model(self, model, at, yaw)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = half * 2.0
	shape.shape = box
	shape.position = at + Vector3.UP * half.y
	shape.rotation.y = yaw
	_body.add_child(shape)
