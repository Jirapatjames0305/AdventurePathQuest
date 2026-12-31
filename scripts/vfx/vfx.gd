class_name Vfx
extends RefCounted
## One-shot visual effects (roadmap V10). Each spawns under `parent` at a
## local position and frees itself when done.
## hit_spark · damage_number · heal_glow · level_up · chest_sparkle · missile ·
## explosion · knives · arrow · guard · crystal_spikes · geyser · wave · loot

const SPARK := Color(1.0, 0.85, 0.45)
const HEAL := Color(0.45, 1.0, 0.55)
const WATER := Color(0.45, 0.85, 1.0)
const FOAM := Color(0.9, 0.98, 1.0)
const GOLD := Color(1.0, 0.8, 0.3)

static var _waters := {}  # rows of _water() -> its mesh, slow to build


## Burst of bright sparks, e.g. where a blow lands.
static func hit_spark(parent: Node, at: Vector3, color := SPARK) -> void:
	_burst(parent, at, color, 26, 0.45, 3.5, 6.0, 0.07, Vector3(0, -9.0, 0), 180.0)


## Number that floats up and fades, e.g. "-12".
static func damage_number(parent: Node, at: Vector3, text: String, color := Color(1.0, 0.55, 0.3)) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 72
	label.pixel_size = 0.008
	label.outline_size = 18
	label.modulate = color
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.position = at
	parent.add_child(label)
	var tween := label.create_tween()
	tween.set_parallel(true)
	tween.tween_property(label, "position", at + Vector3(0, 1.4, 0), 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(label, "modulate:a", 0.0, 0.5).set_delay(0.45)
	tween.chain().tween_callback(label.queue_free)


## Green motes spiralling up around a character, plus a soft light pulse.
static func heal_glow(parent: Node, at: Vector3) -> void:
	_burst(parent, at + Vector3(0, 0.2, 0), HEAL, 40, 1.2, 0.8, 1.6, 0.06, Vector3(0, 1.5, 0), 25.0, 0.6)
	_flash_light(parent, at + Vector3(0, 1.0, 0), HEAL, 3.0, 1.0)
	_ring(parent, at + Vector3(0, 0.05, 0), HEAL, 0.4, 1.6, 0.8)


## Golden ring + rising sparks + "LEVEL UP!" text.
static func level_up(parent: Node, at: Vector3) -> void:
	_ring(parent, at + Vector3(0, 0.05, 0), GOLD, 0.3, 3.0, 0.9)
	_burst(parent, at + Vector3(0, 0.3, 0), GOLD, 60, 1.4, 2.0, 4.5, 0.07, Vector3(0, 1.0, 0), 35.0, 0.5)
	_flash_light(parent, at + Vector3(0, 1.2, 0), GOLD, 5.0, 1.2)
	damage_number(parent, at + Vector3(0, 2.3, 0), "LEVEL UP!", GOLD)


## Ring racing outwards, for a ground slam.
static func shockwave(parent: Node, at: Vector3, radius: float, color := Color(1.0, 0.35, 0.2)) -> void:
	_ring(parent, at + Vector3(0, 0.1, 0), color, 0.5, radius, 0.35)


## Gold coins popping out plus twinkles, for opening a chest.
static func chest_sparkle(parent: Node, at: Vector3) -> void:
	_burst(parent, at, GOLD, 30, 1.0, 3.0, 5.0, 0.09, Vector3(0, -7.0, 0), 35.0)
	_burst(parent, at + Vector3(0, 0.4, 0), Color(1, 1, 0.85), 24, 1.6, 0.4, 1.2, 0.05, Vector3(0, 0.6, 0), 180.0, 0.9)
	_flash_light(parent, at + Vector3(0, 0.8, 0), GOLD, 4.0, 1.0)


## A ball of fire that reaches the place `goal` returns `arrives` seconds from
## now, in view for the last `flight` of them. Emptying `aimed` calls it off.
static func missile(parent: Node, from: Vector3, goal: Callable, aimed: Dictionary, arrives: float, flight: float, size: float) -> void:
	flight = minf(flight, arrives)
	var ball := MeshInstance3D.new()
	var core := SphereMesh.new()
	core.radius = size * 0.6
	core.height = size * 1.2
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color(1.0, 0.45, 0.08)
	core.material = material
	ball.mesh = core
	ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ball.position = from
	ball.hide()
	var trail := GPUParticles3D.new()
	trail.amount = 24
	trail.lifetime = 0.35
	trail.local_coords = false
	var process := ParticleProcessMaterial.new()
	process.gravity = Vector3.ZERO
	process.angle_max = 360.0
	process.color_ramp = fade_ramp([0.0, 1.0], [0.8, 0.0])
	trail.process_material = process
	trail.draw_pass_1 = sprite_quad("flame_04", size * 2.0, Color(1.0, 0.45, 0.15), true)
	ball.add_child(trail)
	parent.add_child(ball)
	var tween := ball.create_tween()
	tween.tween_interval(maxf(arrives - flight, 0.01))
	tween.tween_callback(ball.show)
	tween.tween_method(func(part: float) -> void:
		if aimed.is_empty():
			ball.hide()
		else:
			ball.position = from.lerp(goal.call() + Vector3(0, 0.6, 0), part), 0.0, 1.0, flight)
	tween.tween_callback(ball.queue_free)


## Flash, ring and flying sparks filling `radius` on the ground.
static func explosion(parent: Node, at: Vector3, radius: float, color: Color) -> void:
	_ring(parent, at + Vector3(0, 0.1, 0), color, 0.5, radius, 0.35)
	_burst(parent, at + Vector3(0, 0.4, 0), color, 50, 0.5, radius, radius * 2.0, 0.1, Vector3(0, -6.0, 0), 90.0, 0.4)
	_flash_light(parent, at + Vector3(0, 1.0, 0), color, 5.0, 0.4)


## Blades flying out in a fan.
static func knives(parent: Node, at: Vector3, ahead: Vector3, reach: float, half_arc: float) -> void:
	for i in 7:
		var way := ahead.rotated(Vector3.UP, deg_to_rad(lerpf(-half_arc, half_arc, i / 6.0)))
		var blade := MeshInstance3D.new()
		var shape := PrismMesh.new()
		shape.size = Vector3(0.16, 0.6, 0.04)
		var material := StandardMaterial3D.new()
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.albedo_color = Color(0.85, 0.95, 1.0)
		shape.material = material
		blade.mesh = shape
		blade.basis = Basis(Vector3.UP.cross(way), way, Vector3.UP)  # flat, point first
		blade.position = at + way * 0.6
		parent.add_child(blade)
		var tween := blade.create_tween()
		tween.tween_property(blade, "position", at + way * reach, 0.22)
		tween.tween_callback(blade.queue_free)


## An arrow that reaches the place `goal` returns `arrives` seconds from now, in
## view for the last `flight` of them. It comes from the hero's bow, or from
## `above` its goal. Emptying `aimed` calls it off.
static func arrow(hero: Node3D, goal: Callable, aimed: Dictionary, arrives: float, flight: float, above := Vector3.ZERO) -> void:
	var shaft := Node3D.new()
	var model: Node3D = preload("res://assets/props/weapons/arrow.gltf").instantiate()
	model.scale = Vector3.ONE * 1.6  # or it is lost at the game's distance
	model.rotation.x = PI / 2.0  # its point is down
	shaft.add_child(model)
	var streak := MeshInstance3D.new()
	var shape := PrismMesh.new()
	shape.size = Vector3(0.09, 1.3, 0.09)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.albedo_color = Color(0.75, 1.0, 0.7, 0.6)
	shape.material = material
	streak.mesh = shape
	streak.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	streak.rotation.x = PI / 2.0  # its point trails behind
	streak.position.z = 0.9
	shaft.add_child(streak)
	shaft.hide()
	hero.get_parent().add_child(shaft)
	var tween := shaft.create_tween()
	tween.tween_interval(maxf(arrives - flight, 0.01))
	tween.tween_callback(func() -> void:
		if aimed.is_empty() or not is_instance_valid(hero):
			shaft.queue_free()
			return
		var to: Vector3 = goal.call()
		var from: Vector3 = to + above if above else hero.global_position + hero.global_basis.z * 0.8 + Vector3.UP * 0.2
		if from.distance_to(to) > 0.1:
			shaft.look_at_from_position(from, to, Vector3.RIGHT if above else Vector3.UP)
		shaft.show()
		shaft.create_tween().tween_property(shaft, "global_position", to, flight))
	tween.tween_interval(flight)
	tween.tween_callback(shaft.queue_free)


## A shell of light round the hero while it takes less damage.
static func guard(hero: Node3D, seconds: float) -> void:
	var shell := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 1.1
	sphere.height = 2.2
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.albedo_color = Color(0.35, 0.65, 1.0, 0.22)
	sphere.material = material
	shell.mesh = sphere
	shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hero.add_child(shell)
	var tween := shell.create_tween()
	tween.tween_property(material, "albedo_color:a", 0.0, 0.3).set_delay(seconds - 0.3)
	tween.tween_callback(shell.queue_free)


## A column of sea water bursting out of the ground.
static func geyser(parent: Node, at: Vector3, radius: float) -> void:
	_burst(parent, at + Vector3(0, 0.2, 0), WATER, 50, 0.9, 6.0, 10.0, 0.16, Vector3(0, -18.0, 0), 12.0, radius * 0.4)
	_burst(parent, at + Vector3(0, 0.2, 0), FOAM, 60, 0.8, 3.0, 6.0, 0.12, Vector3(0, -14.0, 0), 50.0, radius * 0.7)
	var column := _water(parent, at, [[0.75, 0.0, 1.0], [0.55, 0.12, 0.2], [0.42, 0.5, 0.0], [0.5, 0.85, 0.5], [0.62, 1.0, 1.0], [0.0, 1.06, 1.0]])
	column.scale = Vector3(0.6, 0.2, 0.6)
	var tween := column.create_tween()
	tween.tween_property(column, "scale", Vector3(1.3, 4.0, 1.3), 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_interval(0.22)
	tween.tween_property(column, "scale", Vector3(1.9, 0.05, 1.9), 0.28).set_ease(Tween.EASE_IN)
	tween.tween_callback(column.queue_free)


## Sea water rolling outwards from `inner` to `outer` metres.
static func wave(parent: Node, at: Vector3, inner: float, outer: float) -> void:
	var roll := _water(parent, at, [[0.8, 0.0, 0.5], [0.88, 0.45, 0.0], [0.96, 0.9, 0.3], [1.02, 1.0, 1.0], [1.05, 0.86, 1.0], [1.0, 0.5, 0.0], [1.04, 0.0, 0.8]])
	roll.scale = Vector3(inner, 0.4, inner) * 0.96
	var tween := roll.create_tween()
	tween.tween_property(roll, "scale", Vector3(outer * 0.6, 1.7, outer * 0.6), 0.2)
	tween.tween_property(roll, "scale", Vector3(outer * 0.96, 1.3, outer * 0.96), 0.25)
	tween.tween_property(roll, "scale", Vector3(outer * 1.05, 0.02, outer * 1.05), 0.3)
	tween.tween_callback(roll.queue_free)
	for i in 14:
		var out := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 14.0)
		_burst(parent, at + out * (inner + outer) * 0.5 + Vector3(0, 0.4, 0), FOAM, 14, 0.8, 2.0, 5.0, 0.13, Vector3(0, -11.0, 0), 45.0, 1.6)


## A round body of water from rows of [radius, height, share of foam].
static func _water(parent: Node, at: Vector3, rows: Array) -> MeshInstance3D:
	if not _waters.has(rows):
		_waters[rows] = _water_mesh(rows)
	var body := MeshInstance3D.new()
	body.mesh = _waters[rows]
	body.position = at
	parent.add_child(body)
	return body


static func _water_mesh(rows: Array) -> ArrayMesh:
	const SIDES := 56
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for n in rows.size() - 1:
		for i in SIDES:
			for corner in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]:
				var row: Array = rows[n + corner[0]]
				var out := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + corner[1]) / SIDES)
				var foam: float = clampf(row[2] + 0.25 * sin((i + corner[1]) * 2.3 + n), 0.0, 1.0)
				st.set_color(Color(0.1, 0.55, 0.7, 0.85).lerp(FOAM, foam))
				st.add_vertex(out * row[0] + Vector3.UP * row[1])
	st.generate_normals()
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.roughness = 0.25
	st.set_material(material)
	return st.commit()


## Crystals shooting up out of the ground and sinking back.
static func crystal_spikes(parent: Node, at: Vector3, radius: float) -> void:
	var color := Color(0.4, 0.7, 1.0)
	_ring(parent, at + Vector3(0, 0.1, 0), color, 0.5, radius, 0.35)
	_burst(parent, at + Vector3(0, 0.3, 0), color, 30, 0.6, 3.0, 6.0, 0.08, Vector3(0, -9.0, 0), 50.0, radius * 0.5)
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.2
	material.emission_enabled = true
	material.emission = Color(0.25, 0.45, 1.0)
	for i in 7:
		var shape := CylinderMesh.new()
		shape.top_radius = 0.0
		shape.bottom_radius = 0.35
		shape.height = 2.4 if i == 0 else 1.6
		shape.radial_segments = 5
		shape.material = material
		var shard := MeshInstance3D.new()
		shard.mesh = shape
		var out := Vector3.ZERO if i == 0 else Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 6.0)
		shard.rotation = Vector3(out.z, 0, -out.x) * 0.35  # leans outwards
		var up := at + out * radius * 0.65 + Vector3(0, shape.height * 0.4, 0)
		var down := up - Vector3(0, shape.height, 0)
		shard.position = down
		parent.add_child(shard)
		var tween := shard.create_tween()
		tween.tween_property(shard, "position", up, 0.1).set_ease(Tween.EASE_OUT)
		tween.tween_property(shard, "position", down, 0.35).set_delay(0.5)
		tween.tween_callback(shard.queue_free)


## A dropped material hops up beside the hero and flies into their bag. The
## `index`-th of several goes to another side.
static func loot(hero: Node3D, id: String, index: int) -> void:
	var piece: Node3D = load("res://assets/props/drops/%s.glb" % id).instantiate()
	piece.scale = Vector3.ONE * 1.5
	hero.get_parent().add_child(piece)
	var side := Vector3(1.6, -0.7, 0).rotated(Vector3.UP, 0.8 - index * 1.6)
	var from := hero.global_position + side
	piece.global_position = from
	var tween := piece.create_tween()
	tween.tween_property(piece, "global_position", from + Vector3.UP * 1.3, 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.parallel().tween_property(piece, "rotation:y", TAU, 0.9)
	tween.tween_property(piece, "global_position", from, 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.tween_interval(0.35)
	tween.tween_property(piece, "scale", Vector3.ONE * 0.2, 0.25)
	tween.parallel().tween_method(func(part: float) -> void:
		if is_instance_valid(hero):
			piece.global_position = from.lerp(hero.global_position, part), 0.0, 1.0, 0.25)
	tween.tween_callback(piece.queue_free)


static func _burst(parent: Node, at: Vector3, color: Color, amount: int, lifetime: float,
		speed_min: float, speed_max: float, size: float, gravity: Vector3, spread: float, emit_radius := 0.15) -> void:
	var particles := GPUParticles3D.new()
	particles.one_shot = true
	particles.explosiveness = 0.9
	particles.amount = amount
	particles.lifetime = lifetime
	particles.position = at
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = spread
	process.initial_velocity_min = speed_min
	process.initial_velocity_max = speed_max
	process.gravity = gravity
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = emit_radius
	process.scale_min = 0.6
	process.scale_max = 1.3
	var fade := Gradient.new()
	fade.set_color(0, Color(color, 1.0))
	fade.set_color(1, Color(color, 0.0))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	process.color_ramp = ramp
	particles.process_material = process
	var dot := SphereMesh.new()
	dot.radius = size
	dot.height = size * 2.0
	dot.radial_segments = 6
	dot.rings = 3
	dot.material = _glow_material()
	particles.draw_pass_1 = dot
	parent.add_child(particles)
	particles.emitting = true
	particles.finished.connect(particles.queue_free)


static func _ring(parent: Node, at: Vector3, color: Color, from_radius: float, to_radius: float, time: float) -> void:
	var torus := TorusMesh.new()
	torus.inner_radius = 0.85
	torus.outer_radius = 1.0
	torus.rings = 48
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.albedo_color = color
	var ring := MeshInstance3D.new()
	ring.mesh = torus
	ring.material_override = material
	ring.position = at
	ring.scale = Vector3(from_radius, 0.15, from_radius)
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(ring)
	var tween := ring.create_tween()
	tween.set_parallel(true)
	tween.tween_property(ring, "scale", Vector3(to_radius, 0.15, to_radius), time).set_ease(Tween.EASE_OUT)
	tween.tween_property(material, "albedo_color:a", 0.0, time)
	tween.chain().tween_callback(ring.queue_free)


static func _flash_light(parent: Node, at: Vector3, color: Color, energy: float, time: float) -> void:
	var light := OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.omni_range = 5.0
	light.position = at
	parent.add_child(light)
	var tween := light.create_tween()
	tween.tween_property(light, "light_energy", 0.0, time)
	tween.tween_callback(light.queue_free)


## A camera-facing picture from assets/vfx, for particles.
static func sprite_quad(texture: String, size: float, color: Color, glows: bool) -> QuadMesh:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if glows:
		material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.vertex_color_use_as_albedo = true
	material.albedo_texture = load("res://assets/vfx/%s.png" % texture)
	material.albedo_color = color
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size
	quad.material = material
	return quad


## White, with this opacity at each time (0..1) of a particle's life.
static func fade_ramp(times: PackedFloat32Array, alphas: PackedFloat32Array) -> GradientTexture1D:
	var fade := Gradient.new()
	fade.offsets = times
	fade.colors = Array(alphas).map(func(alpha: float) -> Color: return Color(1, 1, 1, alpha))
	var ramp := GradientTexture1D.new()
	ramp.gradient = fade
	return ramp


static func _glow_material() -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	return material
