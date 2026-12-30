class_name GableRoof
extends RefCounted
## A pitched roof: two thick tiled slopes over a gable in the wall's own
## material, with boards along its edges and a frame inside the triangle.

const THICKNESS := 0.16
## How far the slopes stick out past the gables, and past the eaves.
const OVERHANG := 0.3


## Same place and size as a PrismMesh: x across the slopes, y up, z along the ridge.
static func add(parent: Node3D, size: Vector3, at: Vector3, yaw: float, tiles: Material, wall: Material, trim: Material) -> void:
	var roof := Node3D.new()
	roof.position = at
	roof.rotation.y = yaw
	parent.add_child(roof)
	var half := size / 2.0
	var pitch := atan2(size.y, half.x)
	var slope := Vector2(half.x, size.y).length() + OVERHANG * 0.5
	var gable := PrismMesh.new()
	gable.size = Vector3(size.x - 0.4, size.y * (1.0 - 0.4 / size.x), size.z - OVERHANG * 2.0)
	_piece(roof, gable, wall, Vector3(0, (gable.size.y - size.y) / 2.0, 0), 0.0)
	for side: float in [-1.0, 1.0]:
		# Down the slope from the ridge; the tiles' surface is where the prism's would be.
		var down := Vector3(side * cos(pitch), -sin(pitch), 0.0)
		var out := Vector3(side * sin(pitch), cos(pitch), 0.0)
		var middle := Vector3(0, half.y, 0) + down * slope / 2.0
		_box(roof, Vector3(slope, THICKNESS, size.z), tiles, middle - out * THICKNESS / 2.0, -side * pitch)
		for end: float in [-1.0, 1.0]:
			_box(roof, Vector3(slope + 0.04, 0.26, 0.09), trim, middle - out * 0.1 + Vector3(0, 0, end * half.z), -side * pitch)
	_box(roof, Vector3(0.3, 0.16, size.z + 0.14), tiles, Vector3(0, half.y + 0.01, 0), 0.0)
	for end: float in [-1.0, 1.0]:
		var z := end * (gable.size.z / 2.0 + 0.02)
		_box(roof, Vector3(0.18, gable.size.y - 0.1, 0.1), trim, Vector3(0, -half.y + gable.size.y / 2.0, z), 0.0)
		_box(roof, Vector3(gable.size.x * 0.52, 0.16, 0.1), trim, Vector3(0, -half.y + gable.size.y * 0.42, z), 0.0)


static func _box(parent: Node3D, size: Vector3, material: Material, at: Vector3, roll: float) -> void:
	var box := BoxMesh.new()
	box.size = size
	_piece(parent, box, material, at, roll)


static func _piece(parent: Node3D, mesh: Mesh, material: Material, at: Vector3, roll: float) -> void:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position = at
	instance.rotation.z = roll
	parent.add_child(instance)
