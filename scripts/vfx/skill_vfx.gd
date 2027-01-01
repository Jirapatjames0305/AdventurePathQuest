class_name SkillVfx
extends RefCounted
## What the skills look like, built from a few parts that Skills puts together:
## explosions of fire lumps, light on the ground, arcs of blades, pillars of
## light, rocks. All are one-shot, spawn under `world` and free themselves.
## A palette is [hottest, middle, smoke].

const FIRE := [Color(1.0, 0.82, 0.35), Color(1.0, 0.32, 0.04), Color(0.35, 0.05, 0.03)]
const GOLD := [Color(1.0, 0.95, 0.65), Color(1.0, 0.6, 0.1), Color(0.55, 0.22, 0.05)]
const STEEL := [Color(0.65, 0.9, 1.0), Color(0.12, 0.42, 1.0), Color(0.05, 0.12, 0.5)]
const ARCANE := [Color(0.95, 0.65, 1.0), Color(0.5, 0.12, 1.0), Color(0.18, 0.04, 0.5)]
const TEAL := [Color(0.6, 1.0, 0.92), Color(0.03, 0.65, 0.65), Color(0.02, 0.25, 0.32)]
const BLOOD := [Color(1.0, 0.55, 0.45), Color(1.0, 0.04, 0.12), Color(0.35, 0.0, 0.07)]
const WATER := [Color(0.8, 1.0, 1.0), Color(0.05, 0.6, 0.95), Color(0.03, 0.25, 0.5)]
const STORM := [Color(1.0, 1.0, 0.75), Color(0.75, 0.55, 1.0), Color(0.25, 0.15, 0.55)]
const WIND := [Color(0.85, 1.0, 0.5), Color(0.15, 0.8, 0.22), Color(0.03, 0.35, 0.14)]

enum {RING, CIRCLE, CRACKS, SLASH, PILLAR, TWISTER}

const LIGHT := preload("res://shaders/skill_light.gdshader")
const FLAMES := preload("res://shaders/skill_fire.gdshader")
const NOISE := preload("res://assets/vfx/noise.png")

static var _made := {}  # what the effects share: meshes and materials, by what they are


## Draws every part once, out of sight, as a hero enters their first world: the
## first use is what takes long (0.5 s), and that must not be in a fight.
static func warm_up(world: Node, under: Vector3) -> void:
	if _made.has("warm"):
		return
	_made["warm"] = null
	for shape in [RING, PILLAR]:
		var part := _glow(shape, _tube(1.0, 1.0) if shape == PILLAR else _flat(), FIRE, 1.0)
		part.position = under
		_play(world, part, 1.0)
	fire(world, under, 0.5, 1, 0.1, FIRE, 0.5)
	fire(world, under, 0.5, 1, 0.1, FIRE, 0.5, 0.2)
	sparks(world, under, 1.0, 1, FIRE)
	smoke(world, under, 1.0)
	rocks(world, under, 1, 0.1)
	lightning(world, under, 1.0, 1, ARCANE)


# --- Whole explosions ---

## The full thing, `radius` metres wide on the ground.
static func blast(world: Node, at: Vector3, radius: float, colours: Array) -> void:
	Sound.play_at("blast", at)
	fire(world, at + Vector3.UP * radius * 0.15, radius * 0.42, 12, radius * 0.4, colours, 0.65)
	light(world, at, RING, radius * 1.15, colours, 0.5)
	light(world, at, CRACKS, radius, colours, 1.6)
	sparks(world, at + Vector3.UP * 0.3, radius, 28, colours)
	smoke(world, at, radius)
	Vfx._flash_light(world, at + Vector3.UP * 1.5, colours[1], 4.0, 0.45)


## The big one of the fifth skills: also a pillar of light, rocks and a shaking ground.
static func great_blast(world: Node, at: Vector3, radius: float, colours: Array) -> void:
	Sound.play_at("blast_great", at)
	blast(world, at, radius, colours)
	pillar(world, at, radius * 0.5, 9.0, colours, 0.7)
	rocks(world, at, 16, radius)
	later(world, 0.12, func() -> void: light(world, at, RING, radius * 1.5, colours, 0.6))


## A small one, for many at once.
static func pop(world: Node, at: Vector3, size: float, colours: Array) -> void:
	Sound.play_at("blast", at)
	fire(world, at, size * 0.55, 4, size * 0.3, colours, 0.5)
	sparks(world, at, size * 1.5, 8, colours)


## Explosions all along a circle, one after the other for `seconds`.
static func pops_round(world: Node, at: Vector3, radius: float, size: float, amount: int, colours: Array, seconds := 0.25) -> void:
	fire(world, at + Vector3.UP * size * 0.3, size * 0.6, amount, radius, colours, 0.55, seconds)


# --- Parts ---

## Lumps of fire within `spread` metres of `at`, or on a circle that wide when
## they go off over some `seconds`.
static func fire(world: Node, at: Vector3, size: float, amount: int, spread: float, colours: Array, lifetime: float, seconds := 0.0) -> void:
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 70.0
	process.initial_velocity_min = size * 0.8
	process.initial_velocity_max = size * 2.6
	process.damping_min = size * 2.0
	process.damping_max = size * 3.0
	process.gravity = Vector3(0, size * 1.5, 0)
	process.scale_min = size * 0.6
	process.scale_max = size * 1.15
	process.scale_curve = _swell()
	if seconds > 0.0:
		process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		process.emission_ring_axis = Vector3.UP
		process.emission_ring_height = 0.1
		process.emission_ring_radius = spread
		process.emission_ring_inner_radius = spread * 0.85
	else:
		process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
		process.emission_sphere_radius = spread
	_particles(world, at, process, _lump(colours), amount, lifetime, clampf(1.0 - seconds / lifetime, 0.0, 0.95))


## Streaks of light flying out and falling.
static func sparks(world: Node, at: Vector3, radius: float, amount: int, colours: Array) -> void:
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 80.0
	process.initial_velocity_min = 2.0 + radius
	process.initial_velocity_max = 4.0 + radius * 2.6
	process.gravity = Vector3(0, -11, 0)
	process.particle_flag_align_y = true
	process.scale_min = 0.5
	process.scale_max = 1.2
	process.scale_curve = _shrink()
	_particles(world, at, process, _streak(colours[0].lerp(colours[1], 0.35), 1.4), amount, 0.6, 0.95)


static func smoke(world: Node, at: Vector3, radius: float) -> void:
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 60.0
	process.initial_velocity_min = 0.6
	process.initial_velocity_max = 1.8
	process.gravity = Vector3(0, 0.6, 0)
	process.angle_max = 360.0
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = radius * 0.5
	process.scale_min = radius * 0.5
	process.scale_max = radius * 0.9
	process.color_ramp = _share("smoke ramp", func() -> Resource: return Vfx.fade_ramp([0.0, 0.3, 1.0], [0.0, 1.0, 0.0]))
	_particles(world, at + Vector3.UP * 0.5, process, _share("smoke", func() -> Resource: return Vfx.sprite_quad("smoke_04", 1.0, Color(0.32, 0.28, 0.3, 0.32), false)), 7, 1.3, 0.9)


## Chunks of the ground thrown up; they fall back and sink in.
static func rocks(world: Node, at: Vector3, amount: int, radius: float) -> void:
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 38.0
	process.initial_velocity_min = 4.5
	process.initial_velocity_max = 9.0
	process.gravity = Vector3(0, -17, 0)
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = radius * 0.45
	process.particle_flag_align_y = true  # they tumble as they turn over
	process.scale_min = 0.5
	process.scale_max = 1.6
	process.scale_curve = _shrink()
	_particles(world, at, process, _share("rock", func() -> Resource:
		var chunk := SphereMesh.new()
		chunk.radius = 0.17
		chunk.height = 0.3
		chunk.radial_segments = 5
		chunk.rings = 2
		var stone := StandardMaterial3D.new()
		stone.albedo_color = Color(0.36, 0.28, 0.23)
		stone.roughness = 1.0
		chunk.material = stone
		return chunk), amount, 1.0, 0.97)


## Light flat on the ground: RING, CIRCLE or CRACKS.
static func light(world: Node, at: Vector3, shape: int, radius: float, colours: Array, seconds: float) -> MeshInstance3D:
	var flat := _glow(shape, _flat(), colours, radius)
	flat.position = at + Vector3.UP * (0.05 if shape == CRACKS else 0.1)
	flat.scale = Vector3(radius, 1, radius)
	_play(world, flat, seconds)
	return flat


## The arc of a blade round `at`: `arc` is how much of a circle it passes,
## `steep` how far it is tipped from lying flat (degrees, as seen along `ahead`).
static func slash(world: Node, at: Vector3, ahead: Vector3, radius: float, arc: float, steep: float, colours: Array, seconds := 0.35, mirror := false) -> void:
	var blade := _glow(SLASH, _flat(), colours, radius)
	(blade.material_override as ShaderMaterial).set_shader_parameter("arc", arc)
	var side := Vector3.UP.cross(ahead)
	if side.dot(Vector3(1, 0, 1)) > 0.0:  # tipped towards the camera, and still from above to below
		steep = -steep
		mirror = not mirror
	# The shader's middle of the arc is at +X.
	blade.basis = Basis(ahead, Vector3.UP, -side * (-1.0 if mirror else 1.0)).scaled(Vector3.ONE * radius)
	blade.basis = Basis(ahead, deg_to_rad(steep)) * blade.basis
	blade.position = at
	_play(world, blade, seconds)


static func pillar(world: Node, at: Vector3, radius: float, height: float, colours: Array, seconds: float) -> void:
	var beam := _glow(PILLAR, _tube(1.0, 1.0), colours, radius)
	beam.position = at + Vector3.UP * height * 0.5
	beam.scale = Vector3(radius, height, radius)
	_play(world, beam, seconds)
	beam.create_tween().tween_property(beam, "scale", Vector3(radius * 0.25, height, radius * 0.25), seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


static func twister(world: Node, at: Vector3, radius: float, height: float, colours: Array, seconds: float) -> void:
	for part in [1.0, 0.6]:
		var wind := _glow(TWISTER, _tube(1.0, 0.45), colours, radius)
		wind.position = at + Vector3.UP * height * 0.5
		wind.scale = Vector3(radius * part * 0.5, height, radius * part * 0.5)
		_play(world, wind, seconds)
		wind.create_tween().tween_property(wind, "scale", Vector3(radius * part, height, radius * part), seconds * 0.5).set_ease(Tween.EASE_OUT)


## Forks of lightning round `at`.
static func lightning(world: Node, at: Vector3, radius: float, amount: int, colours: Array) -> void:
	var process := ParticleProcessMaterial.new()
	process.gravity = Vector3.ZERO
	process.angle_max = 360.0
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = radius * 0.6
	process.scale_min = radius * 0.5
	process.scale_max = radius
	process.color_ramp = _share("bolt ramp", func() -> Resource: return Vfx.fade_ramp([0.0, 0.2, 0.35, 0.5, 1.0], [1.0, 0.2, 1.0, 0.3, 0.0]))
	_particles(world, at, process, _share(["bolt", colours], func() -> Resource: return Vfx.sprite_quad("spark_05", 1.0, colours[0] * 1.6, true)), amount, 0.35, 0.4)


## Blades of light flying out in a fan, each ending in a small explosion.
static func knives(world: Node, at: Vector3, ahead: Vector3, reach: float, half_arc: float, colours: Array) -> void:
	for i in 7:
		var way := ahead.rotated(Vector3.UP, deg_to_rad(lerpf(-half_arc, half_arc, i / 6.0)))
		var blade := MeshInstance3D.new()
		blade.mesh = _streak(colours[0].lerp(colours[1], 0.35), 1.4)
		blade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		blade.basis = Basis(Vector3.UP.cross(way), way, Vector3.UP).scaled_local(Vector3(3.0, 2.2, 1.0))  # flat, point first
		blade.position = at + way * 0.6
		world.add_child(blade)
		trail(blade, 0.16, colours, 0.2)
		var tween := blade.create_tween()
		tween.tween_property(blade, "position", at + way * reach * (0.95 if i % 2 else 0.8), 0.22)
		tween.tween_callback(func() -> void: pop(world, blade.position, 0.9, colours))
		tween.tween_callback(blade.queue_free)


## Fire that `node` leaves behind for `seconds`.
static func trail(node: Node3D, size: float, colours: Array, seconds: float) -> void:
	var process := ParticleProcessMaterial.new()
	process.gravity = Vector3.ZERO
	process.direction = Vector3.UP
	process.spread = 180.0
	process.initial_velocity_max = size
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius = size * 0.3
	process.scale_min = size * 0.6
	process.scale_max = size
	process.scale_curve = _shrink()
	var flames := GPUParticles3D.new()
	flames.process_material = process
	flames.draw_pass_1 = _lump(colours)
	flames.amount = 36
	flames.lifetime = 0.4
	flames.local_coords = false
	flames.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(flames)
	var tween := flames.create_tween()
	tween.tween_interval(seconds)
	tween.tween_callback(flames.set_emitting.bind(false))
	tween.tween_interval(0.5)
	tween.tween_callback(flames.queue_free)


## A ball of fire, or a burning rock, that reaches the place `goal` returns
## `arrives` seconds from now, in view for the last `flight` of them. Emptying
## `aimed` calls it off.
static func missile(world: Node, from: Vector3, goal: Callable, aimed: Dictionary, arrives: float, flight: float, size: float, colours: Array, rock := false) -> void:
	flight = minf(flight, arrives)
	var ball := Node3D.new()
	ball.position = from
	var core := MeshInstance3D.new()
	var shape := SphereMesh.new()
	shape.radius = size * 0.7
	shape.height = size * 1.4
	var skin := StandardMaterial3D.new()
	if rock:
		shape.radial_segments = 7
		shape.rings = 4
		skin.albedo_color = Color(0.3, 0.16, 0.12)
		skin.emission_enabled = true
		skin.emission = colours[1]
		skin.emission_energy_multiplier = 0.5
	else:
		skin.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		skin.albedo_color = colours[0] * 1.3
	core.mesh = shape
	core.material_override = skin
	core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ball.add_child(core)
	ball.hide()
	world.add_child(ball)
	var tween := ball.create_tween()
	tween.tween_interval(maxf(arrives - flight, 0.01))
	tween.tween_callback(func() -> void:
		if not aimed.is_empty():
			ball.show()
			trail(ball, size, colours, flight))
	tween.tween_method(func(part: float) -> void:
		if aimed.is_empty():
			ball.hide()
		else:
			ball.position = from.lerp(goal.call() + Vector3(0, 0.6, 0), part)
			core.rotation = Vector3(part * 7.0, part * 4.0, 0), 0.0, 1.0, flight)
	tween.tween_callback(core.hide)
	tween.tween_interval(0.45)  # the last of its flames
	tween.tween_callback(ball.queue_free)


## A magic circle where a skill is about to come down, `seconds` from now.
static func omen(world: Node, aimed: Dictionary, radius: float, colours: Array, seconds: float) -> void:
	var circle := light(world, Skills.spot(aimed), CIRCLE, radius, colours, seconds * 1.15)
	circle.create_tween().tween_method(func(_part: float) -> void:
		if aimed.is_empty():
			circle.hide()
		else:
			circle.position = Skills.spot(aimed) + Vector3.UP * 0.1, 0.0, 1.0, seconds)


## Shakes the picture, only for the player whose skill it is.
static func shake(hero: Node3D, strength: float) -> void:
	var camera := hero.get_viewport().get_camera_3d()
	if not hero is Player or not camera:
		return
	camera.create_tween().tween_method(func(left: float) -> void:
		camera.h_offset = sin(left * 47.0) * strength * left * left
		camera.v_offset = sin(left * 61.0) * strength * left * left, 1.0, 0.0, 0.4)


static func later(world: Node, seconds: float, what: Callable) -> void:
	var tween := world.create_tween()
	tween.tween_interval(seconds)
	tween.tween_callback(what)


# --- Inside ---

static func _share(key: Variant, make: Callable) -> Resource:
	if not _made.has(key):
		_made[key] = make.call()
	return _made[key]


static func _curve(points: Array) -> CurveTexture:
	return _share(points, func() -> Resource:
		var curve := Curve.new()
		for point: Vector2 in points:
			curve.add_point(point)
		var texture := CurveTexture.new()
		texture.curve = curve
		return texture)


static func _swell() -> CurveTexture:
	return _curve([Vector2(0, 0.25), Vector2(0.18, 0.95), Vector2(1, 1)])


static func _shrink() -> CurveTexture:
	return _curve([Vector2(0, 1), Vector2(0.6, 0.85), Vector2(1, 0)])


static func _lump(colours: Array) -> Mesh:
	return _share(["lump", colours], func() -> Resource:
		var ball := SphereMesh.new()
		ball.radius = 1.0
		ball.height = 2.0
		ball.radial_segments = 32
		ball.rings = 16
		var flames := ShaderMaterial.new()
		flames.shader = FLAMES
		flames.set_shader_parameter("hot", colours[0])
		flames.set_shader_parameter("mid", colours[1])
		flames.set_shader_parameter("low", colours[2])
		flames.set_shader_parameter("noise", NOISE)
		ball.material = flames
		return ball)


static func _streak(colour: Color, bright: float) -> Mesh:
	return _share(["streak", colour], func() -> Resource:
		var needle := PrismMesh.new()
		needle.size = Vector3(0.07, 0.7, 0.07)
		var glow := StandardMaterial3D.new()
		glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		glow.albedo_color = colour * bright
		needle.material = glow
		return needle)


static func _flat() -> Mesh:
	return _share("flat", func() -> Resource:
		var plane := PlaneMesh.new()
		plane.size = Vector2(2, 2)
		return plane)


static func _tube(top: float, bottom: float) -> Mesh:
	return _share(["tube", top, bottom], func() -> Resource:
		var tube := CylinderMesh.new()
		tube.top_radius = top
		tube.bottom_radius = bottom
		tube.height = 1.0
		tube.cap_top = false
		tube.cap_bottom = false
		tube.radial_segments = 32
		tube.rings = 1
		return tube)


static func _glow(shape: int, mesh: Mesh, colours: Array, radius: float) -> MeshInstance3D:
	var material := ShaderMaterial.new()
	material.shader = LIGHT
	material.set_shader_parameter("shape", shape)
	material.set_shader_parameter("hot", colours[0])
	material.set_shader_parameter("mid", colours[1])
	material.set_shader_parameter("radius", radius)
	material.set_shader_parameter("age", 0.0)
	material.set_shader_parameter("noise", NOISE)
	var body := MeshInstance3D.new()
	body.mesh = mesh
	body.material_override = material
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return body


static func _play(world: Node, body: MeshInstance3D, seconds: float) -> void:
	world.add_child(body)
	var tween := body.create_tween()
	tween.tween_property(body.material_override, "shader_parameter/age", 1.0, seconds)
	tween.tween_callback(body.queue_free)


static func _particles(world: Node, at: Vector3, process: ParticleProcessMaterial, mesh: Mesh, amount: int, lifetime: float, explosiveness: float) -> void:
	var particles := GPUParticles3D.new()
	particles.one_shot = true
	particles.explosiveness = explosiveness
	particles.amount = amount
	particles.lifetime = lifetime
	particles.process_material = process
	particles.draw_pass_1 = mesh
	particles.position = at
	particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(particles)
	particles.emitting = true
	particles.finished.connect(particles.queue_free)
