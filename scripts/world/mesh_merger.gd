class_name MeshMerger
extends RefCounted
## Joins still pieces that share a material into one mesh, so that a building
## or a clump of trees is drawn in a few calls instead of hundreds.


static var _known := {}  # shape -> its surfaces' arrays


## Joins what is under `root`. With `square` set, makes one mesh per square of
## land that size, so what is out of view costs nothing.
static func merge(root: Node3D, square := 0.0) -> void:
	var to_root := root.global_transform.affine_inverse()
	var groups := {}  # [material, square] -> [points, normals, colours, indices]
	for piece: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var material := piece.material_override
		if not material or piece.get_script() or piece.get_child_count() > 0:
			continue
		if material is ShaderMaterial and material.get_shader_parameter("round_tiles"):
			continue  # its shader needs the piece's own middle
		var at := piece.global_position
		var key := [material, Vector2i((Vector2(at.x, at.z) / square).floor()) if square > 0.0 else Vector2i.ZERO]
		if not groups.has(key):
			groups[key] = [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array()]
		for surface in surfaces(piece.mesh):
			_append(groups[key], surface, to_root * piece.global_transform)
		piece.free()
	for key in groups:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = groups[key][0]
		arrays[Mesh.ARRAY_NORMAL] = groups[key][1]
		arrays[Mesh.ARRAY_COLOR] = groups[key][2]
		arrays[Mesh.ARRAY_INDEX] = groups[key][3]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var instance := MeshInstance3D.new()
		instance.mesh = mesh
		instance.material_override = key[0]
		root.add_child(instance)


## The arrays of each surface. They have to be read back from the graphics card,
## which is slow, so each shape is asked once; boxes and balls are stretched
## from one of size 1.
static func surfaces(mesh: Mesh) -> Array:
	var key: Variant = mesh
	var stretch := Vector3.ONE
	if mesh is BoxMesh:
		key = "box"
		stretch = mesh.size
	elif mesh is SphereMesh:
		key = "ball %d %d" % [mesh.radial_segments, mesh.rings]
		stretch = Vector3(mesh.radius * 2.0, mesh.height, mesh.radius * 2.0)
	elif mesh is CylinderMesh:
		key = "cylinder %s %s %s %d %d" % [mesh.top_radius, mesh.bottom_radius, mesh.height, mesh.radial_segments, mesh.rings]
	if not _known.has(key):
		var shape := mesh
		if mesh is BoxMesh:
			shape = BoxMesh.new()
		elif mesh is SphereMesh:
			shape = SphereMesh.new()  # radius 0.5, height 1
			shape.radial_segments = mesh.radial_segments
			shape.rings = mesh.rings
		_known[key] = range(shape.get_surface_count()).map(shape.surface_get_arrays)
	if stretch == Vector3.ONE:
		return _known[key]
	var arrays: Array = _known[key][0].duplicate()
	var size := Basis.from_scale(stretch)
	arrays[Mesh.ARRAY_VERTEX] = Transform3D(size, Vector3.ZERO) * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	arrays[Mesh.ARRAY_NORMAL] = Transform3D(size.inverse(), Vector3.ZERO) * (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array)
	return [arrays]


static func _append(group: Array, arrays: Array, place: Transform3D) -> void:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var first: int = group[0].size()
	group[0].append_array(place * points)
	var turned: PackedVector3Array = Transform3D(place.basis.inverse().transposed(), Vector3.ZERO) * (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array)
	for i in turned.size():
		turned[i] = turned[i].normalized()
	group[1].append_array(turned)
	var colors := PackedColorArray()
	if arrays[Mesh.ARRAY_COLOR]:
		colors = arrays[Mesh.ARRAY_COLOR]
	else:
		colors.resize(points.size())
		colors.fill(Color.WHITE)
	group[2].append_array(colors)
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX].duplicate()  # the shape is used again
	for i in indices.size():
		indices[i] += first
	group[3].append_array(indices)
