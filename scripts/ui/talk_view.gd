class_name TalkView
extends Control
## A conversation: the world blurred and dark behind, the picture of the one who
## speaks, their words in a box at the bottom and the hero's answers beside it.
## Pictures are assets/ui/portraits/<portrait>.png, from the thighs up; who has
## none yet is shown as their 3D model. F or a click shows the whole line, then
## F takes the lit answer; W and S move the light.

signal chosen(answer: int)

const PORTRAIT := "res://assets/ui/portraits/%s.png"
const LETTERS_PER_SECOND := 55.0
const FADE := 0.2
const BOX_HEIGHT := 250.0

var _backdrop: ColorRect
var _portrait: TextureRect
var _stage: SubViewport
var _model: CharacterModel
var _name: Label
var _role: Label
var _words: Label
var _answers: VBoxContainer
var _more: Label
var _lit := 0
var _shown := 0.0


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build()
	hide()


func _process(delta: float) -> void:
	if not visible or _words.visible_ratio >= 1.0:
		return
	_shown += delta * LETTERS_PER_SECOND
	_words.visible_characters = int(_shown)
	if _shown >= _words.text.length():
		_finish()


func open(npc: Npc) -> void:
	_name.text = npc.display_name
	_name.add_theme_color_override("font_color", npc.marker_color.lightened(0.3))
	_role.text = npc.role
	var path := PORTRAIT % npc.portrait
	var painted := ResourceLoader.exists(path)
	_portrait.texture = load(path) if painted else _stage.get_texture()
	if not painted:
		_pose(npc)
	show()
	var fade := create_tween().set_parallel()
	fade.tween_method(func(value: float) -> void: _backdrop.material.set_shader_parameter("strength", value), 0.0, 1.0, FADE)
	_portrait.modulate.a = 0.0
	fade.tween_property(_portrait, "modulate:a", 1.0, FADE)


func close() -> void:
	hide()
	if _model:
		_model.queue_free()
		_model = null
	_stage.render_target_update_mode = SubViewport.UPDATE_DISABLED


func say(line: String, answers: Array) -> void:
	_words.text = line
	_words.visible_characters = 0
	_shown = 0.0
	_more.show()
	_answers.hide()
	for old in _answers.get_children():
		old.free()
	for i in answers.size():
		var button := Button.new()
		button.text = answers[i]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.custom_minimum_size = Vector2(430, 56)
		button.focus_mode = Control.FOCUS_NONE
		button.toggle_mode = true
		button.add_theme_font_size_override("font_size", 22)
		button.pressed.connect(func() -> void: chosen.emit(i))
		button.mouse_entered.connect(_light.bind(i))
		_answers.add_child(button)


## F: the rest of the line, then the lit answer.
func go_on() -> void:
	if _words.visible_ratio < 1.0:
		_finish()
	else:
		chosen.emit(_lit)


func move_light(by: int) -> void:
	if _answers.visible:
		_light(posmod(_lit + by, _answers.get_child_count()))


func _finish() -> void:
	_words.visible_ratio = 1.0
	_more.hide()
	_answers.show()
	_light(0)


func _light(index: int) -> void:
	_lit = index
	for i in _answers.get_child_count():
		_answers.get_child(i).set_pressed_no_signal(i == index)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and _words.visible_ratio < 1.0:
		_finish()
	accept_event()


## The 3D model on a small stage of its own, as long as there is no picture.
func _pose(npc: Npc) -> void:
	_model = CharacterModel.new()
	_model.character_id = npc.character_id
	_model.look = npc.look
	_model.outfit = npc.outfit
	_model.rotation.y = 0.25
	_stage.add_child(_model)
	_stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS


func _build() -> void:
	_backdrop = ColorRect.new()
	_backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	_backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_backdrop.material = ShaderMaterial.new()
	_backdrop.material.shader = preload("res://shaders/talk_backdrop.gdshader")
	add_child(_backdrop)
	_stage = SubViewport.new()
	_stage.size = Vector2i(1300, 1200)
	_stage.own_world_3d = true
	_stage.transparent_bg = true
	_stage.msaa_3d = Viewport.MSAA_4X
	_stage.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_stage)
	var eye := Camera3D.new()
	eye.fov = 27.0
	eye.position = Vector3(0, 1.3, 4.6)
	_stage.add_child(eye)
	for lamp in [[Vector3(-30, 35, 0), Color(1.0, 0.95, 0.88), 1.3], [Vector3(-15, 200, 0), Color(0.7, 0.8, 1.0), 0.9]]:
		var light := DirectionalLight3D.new()
		light.rotation_degrees = lamp[0]
		light.light_color = lamp[1]
		light.light_energy = lamp[2]
		_stage.add_child(light)
	var air := WorldEnvironment.new()
	air.environment = Environment.new()
	air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.environment.ambient_light_color = Color(0.85, 0.85, 1.0)
	air.environment.ambient_light_energy = 0.6
	_stage.add_child(air)
	_portrait = TextureRect.new()
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(_portrait, 0.1, 0.0, 0.72, 1.0)
	add_child(_portrait)
	_build_box()


## The box over the foot of the picture, and the answers above its right end.
func _build_box() -> void:
	var box := PanelContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var paper := UiKit.flat(Color(UiKit.INK, 0.86), [18, 18, 18, 18])
	paper.border_color = Color(UiKit.GOLD, 0.55)
	paper.set_border_width_all(2)
	paper.set_content_margin_all(28)
	box.add_theme_stylebox_override("panel", paper)
	_place(box, 0.12, 1.0, 0.88, 1.0)
	box.offset_top = -BOX_HEIGHT - 36
	box.offset_bottom = -36
	add_child(box)
	var column := VBoxContainer.new()
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_theme_constant_override("separation", 10)
	box.add_child(column)
	var head := HBoxContainer.new()
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	head.add_theme_constant_override("separation", 16)
	column.add_child(head)
	_name = UiKit.label("", 32)
	head.add_child(_name)
	_role = UiKit.label("", 20, UiKit.MUTED)
	_role.size_flags_vertical = Control.SIZE_SHRINK_END
	head.add_child(_role)
	_words = UiKit.label("", 26)
	_words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_words.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(_words)
	_more = UiKit.label("F  ▸", 20, UiKit.GOLD, HORIZONTAL_ALIGNMENT_RIGHT)
	_more.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	column.add_child(_more)
	_answers = VBoxContainer.new()
	_answers.add_theme_constant_override("separation", 12)
	_answers.anchor_left = 0.88
	_answers.anchor_right = 0.88
	_answers.anchor_top = 1.0
	_answers.anchor_bottom = 1.0
	_answers.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_answers.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_answers.offset_bottom = -BOX_HEIGHT - 60
	add_child(_answers)


func _place(what: Control, left: float, top: float, right: float, bottom: float) -> void:
	what.anchor_left = left
	what.anchor_top = top
	what.anchor_right = right
	what.anchor_bottom = bottom
