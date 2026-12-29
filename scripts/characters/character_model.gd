class_name CharacterModel
extends Node3D
## Visual model for a playable character (KayKit Adventurers, CC0).
## Loads the .glb, hides unused gear, and plays looping/one-shot animations.

const BASE_PATH := "res://assets/characters/kaykit_adventurers/"

## id -> display data + which gear meshes to hide (each .glb ships every weapon).
const CHARACTERS := {
	"knight": {
		"name": "Knight",
		"emoji": "🛡️",
		"blurb": "A steady guardian with sword and shield.",
		"model": "Knight.glb",
		"hide": ["1H_Sword_Offhand", "Rectangle_Shield", "Round_Shield", "Spike_Shield", "2H_Sword"],
	},
	"mage": {
		"name": "Mage",
		"emoji": "🔮",
		"blurb": "A curious scholar of arcane staves.",
		"model": "Mage.glb",
		"hide": ["Spellbook", "Spellbook_open", "1H_Wand"],
	},
	"rogue": {
		"name": "Rogue",
		"emoji": "🗡️",
		"blurb": "A quick shadow with twin knives.",
		"model": "Rogue.glb",
		"hide": ["1H_Crossbow", "2H_Crossbow", "Throwable"],
	},
	"barbarian": {
		"name": "Barbarian",
		"emoji": "🪓",
		"blurb": "A cheerful brute with axe and shield.",
		"model": "Barbarian.glb",
		"hide": ["1H_Axe_Offhand", "2H_Axe", "Mug"],
	},
}

const LOOPING := ["Idle", "Running_A", "Running_B", "Walking_A", "2H_Melee_Idle"]
const BLEND_TIME := 0.2
## Heard as these start. The heavy blows are heard when they land (Skills).
const ACTION_SOUNDS := {"1H_Melee_Attack_Slice_Horizontal": "swing", "Dodge_Forward": "dodge",
	"2H_Melee_Attack_Spin": "skill_sweep", "2H_Melee_Attack_Spinning": "skill_sweep",
	"1H_Melee_Attack_Stab": "skill_dash", "Jump_Full_Short": "dodge", "Block_Attack": "skill_shield",
	"Spellcast_Shoot": "skill_fire", "Spellcast_Long": "skill_fire", "Dodge_Backward": "skill_magic",
	"Throw": "skill_arrow", "Dualwield_Melee_Attack_Chop": "swing"}
## The part of the running animations at which the first foot lands; the other
## one lands half a round later.
const FOOTFALL := 0.12

@export var character_id := "knight"

## What is playing, for showing this hero on other players' screens. action_id
## goes up with every timed action, so a repeated swing can be told apart.
var current := "Idle"
var action_id := 0
var action_time := 0.5

var _anim: AnimationPlayer
var _dust: GPUParticles3D
var _foot := 0


func _ready() -> void:
	set_character(character_id)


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


static func info(id: String) -> Dictionary:
	return CHARACTERS.get(id, CHARACTERS.knight)


func set_character(id: String) -> void:
	character_id = id if CHARACTERS.has(id) else "knight"
	for child in get_children():
		child.queue_free()
	var data := info(character_id)
	var model: Node3D = load(BASE_PATH + data.model).instantiate()
	add_child(model)
	for gear_name in data.hide:
		var gear := model.find_child(gear_name, true, false)
		if gear:
			gear.visible = false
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
	if _anim.current_animation == anim_name and anim_name in LOOPING:
		return
	_anim.play(anim_name, BLEND_TIME)
	if anim_name not in LOOPING and not anim_name.begins_with("Death"):
		_anim.queue("Idle")


## Plays a one-shot from the start, sped up or slowed down to last `duration`.
func play_timed(anim_name: String, duration: float) -> void:
	current = anim_name
	action_id += 1
	action_time = duration
	_dust.emitting = false
	Sound.play_at(ACTION_SOUNDS.get(anim_name, ""), global_position)
	_anim.play(anim_name, 0.08, _anim.get_animation(anim_name).length / duration)
	_anim.seek(0.0)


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
