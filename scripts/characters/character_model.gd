class_name CharacterModel
extends Node3D
## Visual model for a playable character: one skeleton with three meshes, which
## are the outfit and the weapon joined with the bare skin, the face and the hair (see Look). Plays looping/one-shot animations.

const BASE_PATH := "res://assets/characters/hero/"
const MATERIAL := preload("res://materials/hero.tres")

## id -> display data, the names of its classes and the first weapon
## (item id). The outfit is <id>_<class>.glb, until heroes have more equipment than a weapon.
const CHARACTERS := {
	"beginner": {
		"name": "Beginner",
		"icon": "star",
		"blurb": "No job yet, but every road is open.",
		"classes": ["Beginner"],
		"weapon": "beginner_sword",
	},
	"knight": {
		"name": "Knight",
		"icon": "sword",
		"blurb": "A steady swordsman who holds the line.",
		"classes": ["Knight", "Vanguard"],
		"weapon": "rusty_sword",
	},
	"mage": {
		"name": "Mage",
		"icon": "staff",
		"blurb": "A curious scholar of arcane staves.",
		"classes": ["Mage", "Runeweaver"],
		"weapon": "staff_common",
	},
	"rogue": {
		"name": "Rogue",
		"icon": "dagger",
		"blurb": "A quick shadow with twin knives.",
		"classes": ["Rogue", "Shadowblade"],
		"weapon": "dagger_common",
	},
	"barbarian": {
		"name": "Barbarian",
		"icon": "axe",
		"blurb": "A cheerful brute with axe and shield.",
		"classes": ["Barbarian", "Ravager"],
		"weapon": "axe_common",
	},
	"archer": {
		"name": "Archer",
		"icon": "bow",
		"blurb": "A keen eye who strikes from afar and never stands still.",
		"classes": ["Archer", "Strider"],
		"weapon": "bow_common",
	},
}

const LOOPING := ["Idle", "Idle_Staff", "Idle_Bow", "Running_A", "Running_B", "Walking_A", "2H_Melee_Idle", "Sit_Floor_Idle"]
const BLEND_TIME := 0.2
## How fast the running clips play, so that the feet keep up with the ground.
const RUN_RATE := {"Running_A": 1.6, "Running_B": 2.6}
## Heard as these start. The heavy blows are heard when they land (Skills).
const ACTION_SOUNDS := {"1H_Melee_Attack_Slice_Horizontal": "swing", "Dodge_Forward": "dodge",
	"2H_Melee_Attack_Spin": "skill_sweep", "2H_Melee_Attack_Spinning": "skill_sweep",
	"1H_Melee_Attack_Stab": "skill_dash", "Jump_Full_Short": "dodge", "Block_Attack": "skill_shield",
	"Spellcast_Shoot": "skill_fire", "Spellcast_Long": "skill_fire", "Dodge_Backward": "dodge",
	"Throw": "skill_arrow", "Dualwield_Melee_Attack_Chop": "swing",
	"Bow_Shoot": "skill_arrow", "Bow_Fan": "skill_arrow", "Bow_Up": "skill_arrow"}
## The part of the running animations at which the first foot lands; the other
## one lands half a round later.
const FOOTFALL := 0.12

@export var character_id := "knight"
## Face, hair and colours: see Look.
var look := Look.DEFAULT
## The class within the job, whose outfit is worn.
var rank := 1
## The clothes of a townsperson (npc_<outfit>.glb) instead of those of a job; no weapon.
var outfit := ""
## Item id of the weapon in hand; empty for the job's first one.
var weapon := ""
## False takes off whatever covers the hair.
var headgear := true
## Half the points, for everyone but the player's own hero: each point is moved by
## the bones in every frame, and that is what a crowd costs.
var simple := false

## What is playing, for showing this hero on other players' screens. action_id
## goes up with every timed action, so a repeated swing can be told apart.
var current := "Idle"
var action_id := 0
var action_time := 0.5

## Joined meshes, shared by everyone with the same outfit and weapon, face or hairstyle.
static var _meshes := {}
## Outfit and weapon -> what they hide of the body
static var _hidden := {}
## Joined mesh -> the same with half the points, see `simple`
static var _light := {}
## Joined mesh -> {task, parts: those that wear it} until the lighter one is made
static var _waiting := {}
static var _body: Array[MeshInstance3D] = []
static var _skin: Skin

var _anim: AnimationPlayer
var _stand := "Idle"  # see ItemData.KINDS
var _dust: GPUParticles3D
var _foot := 0


func _ready() -> void:
	set_character(character_id)


func _exit_tree() -> void:
	for entry in _waiting.values():
		_wait_for(entry)


func _process(_delta: float) -> void:
	if not current.begins_with("Running"):
		return
	var part := _anim.current_animation_position / _anim.current_animation_length
	var foot := int(fposmod(part - FOOTFALL, 1.0) * 2.0)
	if foot != _foot:
		_foot = foot
		Sound.play_at("step", global_position)


static func ids() -> Array:
	return CHARACTERS.keys()


## "a Knight", "an Archer"
static func a_name(id: String) -> String:
	var name: String = info(id).name
	return ("an " if name[0] in "AEIOU" else "a ") + name


## Everything a beginner can become.
static func jobs() -> Array:
	return ids().filter(func(id: String) -> bool: return id != "beginner")


static func info(id: String) -> Dictionary:
	return CHARACTERS.get(id, CHARACTERS.knight)


## "Knight", or "Vanguard" in class 2
static func title(id: String, of_rank: int) -> String:
	return info(id).classes[of_rank - 1]


func set_character(id: String) -> void:
	character_id = id if CHARACTERS.has(id) else "knight"
	for child in get_children():
		child.queue_free()
	var data := info(character_id)
	var model: Node3D = load(BASE_PATH + "clips.glb").instantiate()
	add_child(model)
	var skeleton: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var file := "%s_%d" % [character_id, rank]
	var held: String = weapon if weapon else data.weapon
	_stand = ItemData.KINDS[PlayerData.find_item(held).kind].idle
	var worn := "%s %s%s" % [file, held, "" if headgear else " bare"]
	var files := [file, held]
	if outfit:
		files = ["npc_" + outfit]
		worn = files[0]
	if not _meshes.has(worn):
		_dress(worn, files, skeleton)
	_add_mesh(skeleton, _meshes[worn])
	_add_mesh(skeleton, _head_mesh("face", look.face, _hidden[worn], skeleton), false)
	_add_mesh(skeleton, _head_mesh("hair", look.hair, _hidden[worn], skeleton))
	_anim = model.find_child("AnimationPlayer", true, false)
	for anim_name in LOOPING:
		if _anim.has_animation(anim_name):
			_anim.get_animation(anim_name).loop_mode = Animation.LOOP_LINEAR
	_build_dust()
	play("Idle")


## Plays an animation; if it isn't looping, returns to Idle when it ends.
func play(anim_name: String) -> void:
	if not _anim or not _anim.has_animation(anim_name):
		return
	current = anim_name
	_dust.emitting = anim_name.begins_with("Running")
	if anim_name == "Idle":
		anim_name = _stand  # to everyone else it is "Idle"
	if _anim.current_animation == anim_name and anim_name in LOOPING:
		return
	_anim.play(anim_name, BLEND_TIME, RUN_RATE.get(anim_name, 1.0))
	if anim_name not in LOOPING and not anim_name.begins_with("Death"):
		_anim.queue(_stand)


## Plays a one-shot from the start, sped up or slowed down to last `duration`.
## Others are told of the `move` (Skills.ALL) it belongs to, if any.
func play_timed(anim_name: String, duration: float, move := "") -> void:
	current = move if move else anim_name
	action_id += 1
	action_time = duration
	_dust.emitting = false
	Sound.play_at(ACTION_SOUNDS.get(anim_name, ""), global_position)
	_anim.play(anim_name, 0.08, _anim.get_animation(anim_name).length / duration)
	_anim.seek(0.0)


## The face lies on the head, whose shadow is enough.
func _add_mesh(skeleton: Skeleton3D, mesh: ArrayMesh, shadow := true) -> void:
	if mesh.get_surface_count() == 0:
		return
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.skin = _skin
	part.material_override = MATERIAL
	if not shadow:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for tint in ["skin", "hair", "eyes"]:
		part.set_instance_shader_parameter(tint + "_tint", Look.tint(tint, look))
	skeleton.add_child(part)
	part.skeleton = NodePath("..")
	if simple:
		_lighten(part)


## Joins the outfit and the weapon with the skin and underwear it leaves bare. Everything is
## one surface: drawing 20 or so parts one by one is slow in a crowd.
static func _dress(worn: String, files: Array, skeleton: Skeleton3D) -> void:
	if not _skin:
		_skin = Skin.new()
		for bone in skeleton.get_bone_count():
			_skin.add_bind(bone, skeleton.get_bone_global_rest(bone).affine_inverse())
	var hidden := PackedStringArray()
	var parts: Array[MeshInstance3D] = []
	var models := files.map(func(file: String) -> Node: return load(BASE_PATH + file + ".glb").instantiate())
	for model: Node in models:
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			var hides: PackedStringArray = part.get_meta("extras", {}).get("hides", "").split(",", false)
			if worn.ends_with(" bare") and "hair_top" in hides:
				continue
			hidden.append_array(hides)
			parts.append(part)
	for part in _body_parts():
		if (part.name.begins_with("skin_") or part.name.begins_with("under_")) and not String(part.name) in hidden:
			parts.append(part)
	_hidden[worn] = hidden
	_meshes[worn] = _join(parts, skeleton)
	for model: Node in models:
		model.free()


## One hairstyle without the pieces that a hat or hood covers, or one face.
static func _head_mesh(kind: String, index: int, hidden: PackedStringArray, skeleton: Skeleton3D) -> ArrayMesh:
	var pieces := ["top", "low", "fringe"].filter(func(piece: String) -> bool: return not "hair_" + piece in hidden) if kind == "hair" else [""]
	var key := "%s_%d %s" % [kind, index, pieces]
	if not _meshes.has(key):
		var parts: Array[MeshInstance3D] = []
		for part in _body_parts():
			for piece: String in pieces:
				if String(part.name) == ("%s_%d_%s" % [kind, index, piece]).trim_suffix("_"):
					parts.append(part)
		_meshes[key] = _join(parts, skeleton)
	return _meshes[key]


static func _body_parts() -> Array[MeshInstance3D]:
	if _body.is_empty():
		var model: Node = load(BASE_PATH + "body.glb").instantiate()
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			part.owner = null
			part.get_parent().remove_child(part)
			_body.append(part)
		model.free()
	return _body


## Every part numbers the bones in its own way. Where a point is before any
## movement goes into its texture coordinates, for the weave and grain.
static func _join(parts: Array[MeshInstance3D], skeleton: Skeleton3D) -> ArrayMesh:
	var to := []
	to.resize(Mesh.ARRAY_MAX)
	var count := 0
	for part in parts:
		for surface in part.mesh.get_surface_count():
			var from := part.mesh.surface_get_arrays(surface)
			var bones: PackedInt32Array = from[Mesh.ARRAY_BONES]
			for i in bones.size():
				bones[i] = skeleton.find_bone(part.skin.get_bind_name(bones[i]))
			from[Mesh.ARRAY_BONES] = bones
			var points: PackedVector3Array = from[Mesh.ARRAY_VERTEX]
			var uv := PackedVector2Array()
			var uv2 := PackedVector2Array()
			for point in points:
				uv.append(Vector2(point.x, point.y))
				uv2.append(Vector2(point.z, 0.0))
			from[Mesh.ARRAY_TEX_UV] = uv
			from[Mesh.ARRAY_TEX_UV2] = uv2
			var indices: PackedInt32Array = from[Mesh.ARRAY_INDEX]
			for i in indices.size():
				indices[i] += count
			from[Mesh.ARRAY_INDEX] = indices
			count += points.size()
			for kind in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS, Mesh.ARRAY_INDEX]:
				to[kind] = to[kind] + from[kind] if to[kind] else from[kind]
	var mesh := ArrayMesh.new()
	if count > 0:
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, to)
	return mesh


## Gives a part its lighter mesh. The first time that takes a thread some 30 ms.
static func _lighten(part: MeshInstance3D) -> void:
	var mesh := part.mesh
	if _light.has(mesh):
		part.mesh = _light[mesh]
	elif _waiting.has(mesh):
		_waiting[mesh].parts.append(part)
	else:
		var arrays := mesh.surface_get_arrays(0)
		_waiting[mesh] = {"parts": [part], "task": WorkerThreadPool.add_task(
			func() -> void: _lightened.call_deferred(mesh, _simplify(arrays)))}


## A task that nobody has waited for crashes the game as it closes.
static func _wait_for(entry: Dictionary) -> void:
	if entry.task != -1:
		WorkerThreadPool.wait_for_task_completion(entry.task)
		entry.task = -1


static func _lightened(mesh: ArrayMesh, arrays: Array) -> void:
	_wait_for(_waiting[mesh])
	_light[mesh] = ArrayMesh.new()
	_light[mesh].add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	for part in _waiting[mesh].parts:
		if is_instance_valid(part):
			part.mesh = _light[mesh]
	_waiting.erase(mesh)


## The same shape with half the triangles, and only the points they need.
static func _simplify(from: Array) -> Array:
	var tool := ImporterMesh.new()
	tool.add_surface(Mesh.PRIMITIVE_TRIANGLES, from)
	tool.generate_lods(60, 25, [])
	if tool.get_surface_lod_count(0) == 0:
		return from
	var indices := tool.get_surface_lod_indices(0, 0)
	var kept := PackedInt32Array()
	var number := {}  # point -> its new number
	for i in indices.size():
		var point := indices[i]
		if not number.has(point):
			number[point] = kept.size()
			kept.append(point)
		indices[i] = number[point]
	var to := []
	to.resize(Mesh.ARRAY_MAX)
	var points: int = from[Mesh.ARRAY_VERTEX].size()
	for kind in Mesh.ARRAY_INDEX:
		if from[kind] == null:
			continue
		var each: int = from[kind].size() / points
		var values: Variant = from[kind].duplicate()
		values.resize(kept.size() * each)
		for i in kept.size():
			for k in each:
				values[i * each + k] = from[kind][kept[i] * each + k]
		to[kind] = values
	to[Mesh.ARRAY_INDEX] = indices
	return to


## Puffs behind the feet while running.
func _build_dust() -> void:
	_dust = GPUParticles3D.new()
	_dust.emitting = false
	_dust.amount = 10
	_dust.lifetime = 0.7
	_dust.local_coords = false
	_dust.position.y = 0.15
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3.UP
	process.spread = 60.0
	process.initial_velocity_min = 0.3
	process.initial_velocity_max = 0.8
	process.gravity = Vector3.ZERO
	process.angle_max = 360.0
	process.scale_min = 0.5
	process.color_ramp = Vfx.fade_ramp([0.0, 0.2, 1.0], [0.0, 1.0, 0.0])
	_dust.process_material = process
	_dust.draw_pass_1 = Vfx.sprite_quad("smoke_04", 0.9, Color(0.85, 0.74, 0.6, 0.35), false)
	add_child(_dust)
