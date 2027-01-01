class_name GroundCover
extends Node3D
## Plants on the forest floor: grass, flowers, ferns, bushes and fallen logs.
## Only for looks: no colliders, so nothing here can stop a hero. Dirt, where
## the fights are, stays bare. One MultiMesh per kind and per square of land,
## so the squares out of view cost nothing.

enum Kind { GRASS, FERN, FLOWER, BUSH, LOG }

const SEED := 4242
## Metres between plants, before each is moved a little at random.
const SPACING := 1.15
const SQUARE := 24.0
## Zoomed out further than this, the small plants are specks: they are hidden.
const SMALL_PLANTS_ZOOM := 45.0
const GRASS := [Color(0.3, 0.46, 0.2), Color(0.36, 0.52, 0.23), Color(0.27, 0.42, 0.2)]
const LAWN := [Color(0.37, 0.56, 0.26), Color(0.44, 0.62, 0.30), Color(0.33, 0.51, 0.24)]
const FERN := [Color(0.25, 0.44, 0.15), Color(0.3, 0.48, 0.17)]
const BUSH := [Color(0.27, 0.48, 0.2), Color(0.33, 0.54, 0.24), Color(0.24, 0.44, 0.23)]
const PETALS := [Color(0.95, 0.93, 0.85), Color(0.95, 0.78, 0.35), Color(0.72, 0.6, 0.92), Color(0.95, 0.62, 0.68)]

## A tended lawn: only tufts of grass and patches of flowers.
var lawn := false

var _rng := RandomNumberGenerator.new()
var _small := Node3D.new()  # grass, ferns and flowers
var _plants := {}  # [Kind, square] -> [transforms, colours]


func _ready() -> void:
	add_child(_small)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	_small.visible = camera == null or camera.size < SMALL_PLANTS_ZOOM


## Covers `area` (world XZ). `is_bare` tells where nothing may grow, given a
## point and the plant's radius.
func grow(area: Rect2, is_bare: Callable) -> void:
	_rng.seed = SEED
	var patches := FastNoiseLite.new()  # above 0 = lush, below = thin
	patches.seed = SEED
	patches.frequency = 0.045
	for ix in int(area.size.x / SPACING):
		for iz in int(area.size.y / SPACING):
			var p := area.position + Vector2(ix + _rng.randf(), iz + _rng.randf()) * SPACING
			var lush := patches.get_noise_2d(p.x, p.y)
			var roll := _rng.randf()
			if lawn:
				roll = maxf(roll, 0.26)  # past the logs, bushes and ferns
			if roll < 0.004:
				_plant(Kind.LOG, p, _rng.randf_range(0.8, 1.2), Color.WHITE, is_bare, 1.6)
			elif roll < 0.016 + maxf(lush, 0.0) * 0.06:
				_plant(Kind.BUSH, p, _rng.randf_range(0.7, 1.25), _pick(BUSH), is_bare, 1.0)
			elif roll < 0.05 + maxf(lush, 0.0) * 0.2:
				_plant(Kind.FERN, p, _rng.randf_range(0.7, 1.15), _pick(FERN), is_bare, 0.6)
			elif patches.get_noise_2d(p.x * 2.0 + 500.0, p.y * 2.0) > 0.28 and roll < 0.55:
				# One colour to a patch.
				var color: Color = PETALS[int(absf(patches.get_noise_2d(p.x * 0.3, p.y * 0.3 + 900.0)) * 20.0) % PETALS.size()]
				_plant(Kind.FLOWER, p, _rng.randf_range(0.8, 1.2), color, is_bare, 0.3)
			elif roll < 0.62 + lush * 0.8:
				_plant(Kind.GRASS, p, _rng.randf_range(0.7, 1.3), _pick(LAWN if lawn else GRASS), is_bare, 0.1)
	var meshes := {Kind.GRASS: _grass(), Kind.FERN: _fern(), Kind.FLOWER: _flower(), Kind.BUSH: bush(), Kind.LOG: _log()}
	for key in _plants:
		var instance := ForestRegion.multimesh_of(meshes[key[0]], _plants[key][0], _plants[key][1])
		if key[0] != Kind.LOG:
			instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(self if key[0] in [Kind.BUSH, Kind.LOG] else _small).add_child(instance)
	_plants.clear()


func _plant(kind: Kind, p: Vector2, size: float, color: Color, is_bare: Callable, radius: float) -> void:
	if is_bare.call(p, radius):
		return
	var key := [kind, Vector2i((p / SQUARE).floor())]
	if not _plants.has(key):
		_plants[key] = [[] as Array[Transform3D], [] as Array[Color]]
	_plants[key][0].append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * size), Vector3(p.x, 0, p.y)))
	_plants[key][1].append(color.lightened(_rng.randf() * 0.08))


func _pick(colors: Array) -> Color:
	return colors[_rng.randi() % colors.size()]


# --- Meshes. Vertex colours are multiplied by each plant's own colour. ---

static func _start() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st


static func _finish(st: SurfaceTool) -> ArrayMesh:
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/ground_cover.gdshader")
	st.set_material(material)
	return st.commit()


## A leaf from `root` along `out`, `length` long and bending down by `droop`
## at its tip; `dark` at the root and `light` at the tip.
static func _leaf(st: SurfaceTool, root: Vector3, out: Vector3, length: float, width: float, droop: float, dark: float, light: float, normal := Vector3.UP) -> void:
	var side := out.cross(Vector3.UP).normalized() * width / 2.0
	var middle := root + out * length * 0.5
	var tip := root + out * length + Vector3.DOWN * droop
	var half := (dark + light) / 2.0
	for corner in [[root, dark], [middle - side, half], [middle + side, half], [middle + side, half], [middle - side, half], [tip, light]]:
		st.set_normal(normal)
		st.set_color(Color.WHITE * corner[1])
		st.add_vertex(corner[0])


static func _around(angle: float, up: float) -> Vector3:
	return Vector3(cos(angle), up, sin(angle)).normalized()


func _grass() -> ArrayMesh:
	var st := _start()
	for i in 14:
		var a := i * 2.4
		_leaf(st, _around(a * 1.7, 0.0) * 0.07 * (i % 5), _around(a, 1.0 + (i % 3) * 0.7), 0.32 + (i % 4) * 0.05, 0.11, 0.05, 0.8, 1.3)
	return _finish(st)


func _fern() -> ArrayMesh:
	var st := _start()
	for i in 7:
		# A frond: pairs of leaflets along a bent rib, shorter towards its tip.
		var out := _around(TAU * i / 7.0, 0.7 + (i % 2) * 0.4)
		var side := out.cross(Vector3.UP).normalized()
		for n in 5:
			var t := (n + 1) / 6.0
			var at := out * 0.95 * t + Vector3.DOWN * 0.4 * t * t
			for s in [-1.0, 1.0]:
				_leaf(st, at, (side * s + out * 0.5).normalized(), 0.34 * (1.15 - t), 0.17, 0.05, 0.75 + t * 0.35, 1.0 + t * 0.45)
	return _finish(st)


func _flower() -> ArrayMesh:
	var st := _start()
	for i in 4:
		var top := _around(i * 1.9, 0.0) * (0.08 + 0.1 * i) + Vector3.UP * (0.24 + 0.05 * (i % 3))
		for n in 5:
			_leaf(st, top, _around(TAU * n / 5.0 + i, 0.5), 0.14, 0.13, 0.02, 0.65, 1.05)
	return _finish(st)


## Soft lumps like the trees' crowns, with a few leaves sticking out.
static func bush() -> ArrayMesh:
	var st := _start()
	for lump in [[Vector3(0, 0.38, 0), 0.46, 1.0], [Vector3(0.42, 0.26, 0.1), 0.34, 0.9], [Vector3(-0.3, 0.27, 0.32), 0.36, 0.95],
			[Vector3(-0.22, 0.24, -0.36), 0.32, 0.85]]:
		_lump(st, lump[0], lump[1], lump[2])
		for i in 7:
			var out := _around(i * 2.4, 0.4 + (i % 3) * 0.6)
			_leaf(st, lump[0] + out * lump[1] * 0.8, out, 0.24, 0.17, 0.04, lump[2], lump[2] * 1.35, out)
	return _finish(st)


## The part of a ball above the ground, darker towards its foot.
static func _lump(st: SurfaceTool, center: Vector3, radius: float, shade: float) -> void:
	const SIDES := 7
	const RINGS := 4
	for ring in RINGS:
		for i in SIDES:
			for corner in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]:
				var tilt := lerpf(-0.6, PI / 2.0, float(ring + corner[0]) / RINGS)
				var a: float = TAU * (i + corner[1]) / SIDES
				var out := Vector3(cos(a) * cos(tilt), sin(tilt), sin(a) * cos(tilt))
				st.set_normal(out)
				st.set_color(Color.WHITE * shade * remap(out.y, -0.6, 1.0, 0.65, 1.2))
				st.add_vertex(center + out * radius)


## A fallen log: round bark with a patch of moss, pale cut ends, a broken branch.
func _log() -> ArrayMesh:
	var st := _start()
	_round(st, Vector3(-1.1, 0.24, 0), Vector3(1.1, 0.26, 0.05), 0.33, 0.27)
	_round(st, Vector3(0.35, 0.35, 0.1), Vector3(0.6, 0.72, 0.4), 0.11, 0.08)
	return _finish(st)


func _round(st: SurfaceTool, from: Vector3, to: Vector3, from_radius: float, to_radius: float) -> void:
	const SIDES := 9
	const BARK := Color(0.44, 0.31, 0.21)
	const MOSS := Color(0.38, 0.5, 0.24)
	const WOOD := Color(0.86, 0.68, 0.46)
	var along := (to - from).normalized()
	var u := along.cross(Vector3.BACK).normalized()
	var v := along.cross(u)
	for i in SIDES:
		var a := u * cos(TAU * i / SIDES) + v * sin(TAU * i / SIDES)
		var b := u * cos(TAU * (i + 1) / SIDES) + v * sin(TAU * (i + 1) / SIDES)
		var middle := from.lerp(to, 0.45 + 0.15 * (i % 3))
		var middle_radius := lerpf(from_radius, to_radius, 0.5)
		var bark := BARK.lightened(0.08 * (i % 2))
		for part in [[from, from_radius, middle, middle_radius, MOSS if a.y + b.y > 0.9 else bark], [middle, middle_radius, to, to_radius, bark]]:
			st.set_color(part[4])
			for corner in [[0, a], [2, a], [2, b], [0, a], [2, b], [0, b]]:
				st.set_normal(corner[1])
				st.add_vertex(part[corner[0]] + corner[1] * part[corner[0] + 1])
		st.set_color(WOOD.darkened(0.12 * (i % 2)))
		for cap in [[from, from_radius, -along], [to, to_radius, along]]:
			st.set_normal(cap[2])
			for corner in [Vector3.ZERO, a, b]:
				st.add_vertex(cap[0] + corner * cap[1])
