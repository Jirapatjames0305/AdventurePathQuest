class_name MarketStall
extends Node3D
## A wooden market stall with a striped awning, goods on the counter and
## crates beside it.
## Local +Z is the customer side.

enum Goods { FRUIT, CLOTH, POTTERY }

const WIDTH := 2.6
const DEPTH := 1.4
const COUNTER_HEIGHT := 1.0
const WOOD_LIGHT := Color(0.62, 0.45, 0.28)

@export var awning_color := Color(0.85, 0.3, 0.28)
@export var goods := Goods.FRUIT
@export var seed := 0


func _ready() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	DecorProps.model(self, "stall", Vector3.ZERO, 0.0, 1.0, awning_color)
	_build_goods(rng)
	DecorProps.model(self, "crates", Vector3(WIDTH / 2.0 + 0.75, 0, -0.1), rng.randf_range(-0.4, 0.4), 0.75)

	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(WIDTH + 1.0, 2.0, DEPTH)
	shape.shape = box
	shape.position.y = 1.0
	body.add_child(shape)
	add_child(body)
	MeshMerger.merge(self)


func _build_goods(rng: RandomNumberGenerator) -> void:
	var top := COUNTER_HEIGHT
	match goods:
		Goods.FRUIT:
			var fruit_colors := [Color(0.85, 0.2, 0.15), Color(0.95, 0.65, 0.15), Color(0.55, 0.75, 0.2), Color(0.6, 0.25, 0.55)]
			for basket in 3:
				var bx := -0.8 + basket * 0.8
				_cylinder(0.3, 0.24, 0.18, _material(WOOD_LIGHT), Vector3(bx, top, 0.2))
				var fruit := _material(fruit_colors[rng.randi() % fruit_colors.size()])
				for n in 7:
					var ball := SphereMesh.new()
					ball.radius = 0.09
					ball.height = 0.18
					ball.radial_segments = 8
					ball.rings = 4
					_mesh(ball, fruit, Vector3(bx + rng.randf_range(-0.16, 0.16), top + 0.2 + rng.randf_range(0, 0.08), 0.2 + rng.randf_range(-0.16, 0.16)))
		Goods.CLOTH:
			var cloth_colors := [Color(0.3, 0.45, 0.8), Color(0.85, 0.75, 0.3), Color(0.7, 0.3, 0.4), Color(0.35, 0.65, 0.5), Color(0.9, 0.9, 0.85)]
			for n in 5:
				var bolt := _cylinder(0.11, 0.11, 0.7, _material(cloth_colors[n % cloth_colors.size()]), Vector3(-0.95 + n * 0.47, top + 0.11, 0.2))
				bolt.rotation.x = PI / 2.0
				bolt.position.y = top + 0.11
		Goods.POTTERY:
			var clay := [Color(0.72, 0.42, 0.28), Color(0.6, 0.35, 0.25), Color(0.8, 0.6, 0.45)]
			for n in 6:
				var height := rng.randf_range(0.25, 0.45)
				_cylinder(rng.randf_range(0.08, 0.12), rng.randf_range(0.12, 0.16), height, _material(clay[n % clay.size()]), Vector3(-1.0 + n * 0.4, top, 0.2 + rng.randf_range(-0.1, 0.1)))


func _material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.85
	return material


func _mesh(mesh: Mesh, material: Material, at: Vector3) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	instance.position = at
	add_child(instance)
	return instance


## Cylinder standing on `at` (its base sits at at.y).
func _cylinder(top: float, bottom: float, height: float, material: Material, at: Vector3) -> MeshInstance3D:
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = top
	cylinder.bottom_radius = bottom
	cylinder.height = height
	cylinder.radial_segments = 12
	return _mesh(cylinder, material, at + Vector3.UP * height / 2.0)
