extends Node3D
## The first screen, in three steps:
##   START   log in, create an account, or play offline (the saved hero, if any,
##           stands on the stage; a new game asks first)
##   CREATE  face, hair, colours and first weapon of a new hero, who has no job yet
##   HERO    the account's own hero, before entering the world
## Online heroes live on the server, which says after the login whether there is one.

enum Step { START, CREATE, HERO }

const SPACING := 1.7
const TURN_PER_PIXEL := 0.01
const TURN_SPEED := 2.5
## Camera: position and what it looks at, for everyone, one hero and a face.
const VIEWS := {
	"all": [Vector3(0, 2.3, 8.2), Vector3(0, 0.75, 0)],
	"hero": [Vector3(0, 1.6, 5.4), Vector3(0, 0.95, 0)],
	"face": [Vector3(0, 1.7, 2.9), Vector3(0, 1.58, 0)],
}
## Look key -> title, and the names or colours to choose from.
const CHOICES := {
	"face": ["Face", Look.FACES],
	"eyes": ["Eyes", Look.EYES],
	"hair": ["Hairstyle", Look.HAIRS],
	"hair_color": ["Hair colour", Look.HAIR_COLORS],
	"skin": ["Skin", Look.SKINS],
}

var _step := Step.START
## Creating or showing a hero of the server's, not of this computer
var _online := false
## Waiting for the server
var _busy := false
var _models: Array[CharacterModel] = []
var _weapon: String = ShopManager.BEGINNER_WEAPONS[1]
var _look := {}
var _turning := false
var _camera_move: Tween
var _view := ""

var _continue: Button
var _confirm: ConfirmationDialog
var _name_field: LineEdit
var _address_field: LineEdit
var _password_field: LineEdit
var _online_status: Label
var _hero_label: Label
var _weapon_label: Label
var _weapon_buttons := {}
var _look_rows := {}  # Look key -> its Label (names) or Array of buttons (colours)
var _screens := {}  # Step -> what is on screen then

@onready var stage: Node3D = $Lineup
@onready var ring: MeshInstance3D = $Ring
@onready var camera: Camera3D = $Camera3D
@onready var title: Label = %Title
@onready var ui: CanvasLayer = $UI


func _ready() -> void:
	_build_meadow()
	var save := SaveManager.read_save()
	_build_start(save)
	_build_create()
	_build_hero()
	_build_sound_button()
	Net.logged_in.connect(_on_logged_in)
	Net.joined.connect(_on_joined)
	Net.failed.connect(_on_failed)
	_online_status.text = Net.last_error
	_go(Step.START)


func _process(delta: float) -> void:
	if _step != Step.START:
		stage.rotation.y += Input.get_axis("move_left", "move_right") * TURN_SPEED * delta


## F12 opens the volumes. Dragging turns the hero, the wheel looks closer.
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F12:
		Sound.toggle_window()
	if _step == Step.START:
		return
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			_turning = event.pressed
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_look_at("face")
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_look_at("hero")
	elif event is InputEventMouseMotion and _turning:
		stage.rotation.y += event.relative.x * TURN_PER_PIXEL


## The stage lies in a clearing made of the world's own grass and trees.
func _build_meadow() -> void:
	$Stage.material_override = GroundMaterial.create_disc("cobble", Color(0.62, 0.56, 0.48), 5.2)
	var lawn := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(120, 120)
	lawn.mesh = plane
	lawn.position.y = -0.05
	lawn.material_override = GroundMaterial.create("grass", GroundCover.LAWN[0], GroundCover.LAWN[1])
	add_child(lawn)
	var cover := GroundCover.new()
	cover.lawn = true
	add_child(cover)
	cover.grow(Rect2(-22, -20, 44, 26), func(at: Vector2, radius: float) -> bool: return at.length() < 5.3 + radius)
	var factory := TreeFactory.new()
	factory.shader = TreeFactory.TOWN_SHADER
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var body := StaticBody3D.new()
	add_child(body)
	for i in 34:
		var away := Vector3.FORWARD.rotated(Vector3.UP, (i / 33.0 - 0.5) * 3.0) * (11.0 if i % 2 else 17.0)
		factory.random_tree(self, body, away + Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)), rng, 1.0, 1.5)


# --- Steps ---

func _go(step: Step) -> void:
	_step = step
	for other in _screens:
		_screens[other].visible = other == step
	match step:
		Step.START:
			title.text = "The Frontier"
			var save := SaveManager.read_save()
			_look_at("all")
			if save.is_empty():
				_line_up()
			else:
				_show_saved(save)
		Step.CREATE:
			title.text = "Create Your Hero"
			_look = Look.random()
			_look_at("hero")
			_choose_weapon(_weapon)
		Step.HERO:
			title.text = "Welcome Back"
			_look_at("hero")


## Everything a hero can become, side by side.
func _line_up() -> void:
	_clear_stage()
	var ids := CharacterModel.jobs()
	for i in ids.size():
		_add_model(ids[i], "", Look.random(), (i - (ids.size() - 1) / 2.0) * SPACING)
	ring.hide()


## A hero from the save file or the server.
func _show_saved(hero: Dictionary) -> void:
	var data := PlayerData.new()
	data.from_dict(hero)
	_show_hero(data.character_id, data.weapon_id(), data.look, data.rank)


func _show_hero(job: String, weapon: String, look: Dictionary, rank := 1) -> void:
	_clear_stage()
	_add_model(job, weapon, look, 0.0, rank)
	ring.show()


func _add_model(job: String, weapon: String, look: Dictionary, x: float, rank := 1) -> void:
	var model := CharacterModel.new()
	model.character_id = job
	model.rank = rank
	model.weapon = weapon
	model.look = look
	model.headgear = _view != "face"
	model.position.x = x
	stage.add_child(model)
	_models.append(model)


func _clear_stage() -> void:
	for model in _models:
		model.queue_free()
	_models.clear()


## Close up, whatever covers the hair comes off.
func _look_at(view: String) -> void:
	if view == _view:
		return
	_view = view
	for model in _models:
		if model.headgear == (view == "face"):
			model.headgear = view != "face"
			model.set_character(model.character_id)
	if view == "all":
		stage.rotation.y = 0.0
	var at := Transform3D(Basis(), VIEWS[view][0]).looking_at(VIEWS[view][1])
	if _camera_move:
		_camera_move.kill()
	_camera_move = create_tween()
	_camera_move.tween_property(camera, "transform", at, 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


# --- Start ---

func _build_start(save: Dictionary) -> void:
	var box := _panel(Step.START, Control.PRESET_CENTER_BOTTOM)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	var row := _row(box)
	_name_field = _field("Your name", "", Net.NAME_LENGTH)
	row.add_child(_name_field)
	_password_field = _field("Password", "", Net.PASSWORD_MAX)
	_password_field.secret = true
	_password_field.text_submitted.connect(func(_text: String) -> void: _on_online_pressed(false))
	row.add_child(_password_field)
	_address_field = _field("Server address", ProjectSettings.get_setting("frontier/server_address"), 64)
	row.add_child(_address_field)
	row = _row(box)
	row.add_child(_main_button("Log in", _on_online_pressed.bind(false), 300))
	row.add_child(_button("Create account", _on_online_pressed.bind(true), 300))
	_online_status = _text(box, 20)
	box.add_child(HSeparator.new())
	row = _row(box)
	var caption := _text(row, 20)
	caption.text = "Play offline:"
	if not save.is_empty():
		_continue = _button("Continue — %s Lv.%d" % [CharacterModel.title(save.character, int(save.get("rank", 1))), int(save.level)], _on_continue_pressed, 340)
		row.add_child(_continue)
		_confirm = ConfirmationDialog.new()
		_confirm.title = "New Game"
		_confirm.dialog_text = "This replaces your saved Lv.%d game for good." % int(save.level)
		_confirm.ok_button_text = "Start over"
		_confirm.confirmed.connect(_create_offline)
		add_child(_confirm)
	row.add_child(_button("New Game", _on_start_pressed, 220))


func _on_online_pressed(create: bool) -> void:
	if _busy:
		return
	_busy = true
	_online_status.text = "Connecting…"
	Net.join_server(_address_field.text, _name_field.text, _password_field.text, create)


func _on_logged_in(hero: Dictionary) -> void:
	_busy = false
	_online_status.text = ""
	_online = true
	if hero.is_empty():
		_go(Step.CREATE)
		return
	_hero_label.text = "%s\n%s  ·  Lv.%d" % [_name_field.text, CharacterModel.title(hero.character, int(hero.get("rank", 1))), int(hero.level)]
	_go(Step.HERO)
	_show_saved(hero)
	_models[0].play("Cheer")


func _on_joined() -> void:
	GameManager.goto_ravenfall()


func _on_failed(reason: String) -> void:
	_busy = false
	_online_status.text = reason
	if _step != Step.START:
		_go(Step.START)


func _on_continue_pressed() -> void:
	if not _busy and SaveManager.load_game():
		GameManager.goto_ravenfall()


func _on_start_pressed() -> void:
	if _busy:
		return
	if _confirm:
		_confirm.popup_centered()
	else:
		_create_offline()


func _create_offline() -> void:
	_online = false
	_go(Step.CREATE)


## Back to the start, logging out.
func _on_back_pressed() -> void:
	Net.leave()
	_busy = false
	_go(Step.START)


# --- The account's hero ---

func _build_hero() -> void:
	var box := _panel(Step.HERO, Control.PRESET_CENTER_BOTTOM)
	_hero_label = _text(box, 32)
	var row := _row(box)
	row.add_child(_button("Log out", _on_back_pressed, 200))
	row.add_child(_main_button("Enter the World", _on_enter_pressed, 360))


func _on_enter_pressed() -> void:
	if not _busy:
		_busy = true
		Net.play()


# --- Creating a hero ---

func _build_create() -> void:
	var weapons := _panel(Step.CREATE, Control.PRESET_CENTER_LEFT)
	_text(weapons, 20).text = "First weapon"
	for id: String in ShopManager.BEGINNER_WEAPONS:
		var item := PlayerData.find_item(id)
		var button := _button(item.display_name, _choose_weapon.bind(id), 270)
		button.icon = item.icon()
		button.add_theme_constant_override("icon_max_width", 48)
		for state in ["normal", "hover", "pressed", "hover_pressed"]:
			button.add_theme_color_override("icon_%s_color" % state, Color.WHITE)
		button.add_theme_constant_override("h_separation", 12)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.toggle_mode = true
		weapons.add_child(button)
		_weapon_buttons[id] = button

	var looks := _panel(Step.CREATE, Control.PRESET_CENTER_RIGHT)
	for key in CHOICES:
		_text(looks, 20).text = CHOICES[key][0]
		var row := _row(looks)
		if key in ["face", "hair"]:
			row.add_child(_button("◀", _step_look.bind(key, -1), 52))
			var label := _text(row, 22)
			label.custom_minimum_size.x = 210
			label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(_button("▶", _step_look.bind(key, 1), 52))
			_look_rows[key] = label
		else:
			row.add_theme_constant_override("separation", 6)
			_look_rows[key] = []
			for i in Look.COUNTS[key]:
				var swatch := _swatch(Color(CHOICES[key][1][i]))
				swatch.pressed.connect(_set_look.bind(key, i))
				row.add_child(swatch)
				_look_rows[key].append(swatch)
	looks.add_child(HSeparator.new())
	looks.add_child(_button("Surprise me", _on_random_pressed, 0))

	var bottom := _panel(Step.CREATE, Control.PRESET_CENTER_BOTTOM)
	_weapon_label = _text(bottom, 20)
	bottom.add_child(HSeparator.new())
	_text(bottom, 18).text = "You start without a job. At Lv.%d you choose one:" % PlayerData.JOB_LEVEL
	var jobs := _row(bottom)
	jobs.add_theme_constant_override("separation", 22)
	for id in CharacterModel.jobs():
		var info := CharacterModel.info(id)
		jobs.add_child(UiKit.chip(UiKit.icon(info.icon), info.name))
	var buttons := _row(bottom)
	buttons.add_child(_button("Back", _on_back_pressed, 180))
	buttons.add_child(_main_button("Start Adventure", _on_create_pressed, 340))


func _choose_weapon(id: String) -> void:
	_weapon = id
	for other in _weapon_buttons:
		_weapon_buttons[other].set_pressed_no_signal(other == id)
	_weapon_label.text = PlayerData.find_item(id).description
	_look_at("hero")
	_update_look()
	_models[0].play("Cheer")


func _step_look(key: String, by: int) -> void:
	_set_look(key, wrapi(_look[key] + by, 0, Look.COUNTS[key]))


func _set_look(key: String, value: int) -> void:
	_look[key] = value
	if key != "skin":
		_look_at("face")
	_update_look()


func _on_random_pressed() -> void:
	_look = Look.random()
	_update_look()


func _update_look() -> void:
	for key in _look_rows:
		if key in ["face", "hair"]:
			_look_rows[key].text = CHOICES[key][1][_look[key]]
		else:
			for i in _look_rows[key].size():
				_look_rows[key][i].set_pressed_no_signal(i == _look[key])
	_show_hero("beginner", _weapon, _look)


func _on_create_pressed() -> void:
	if _busy:
		return
	if _online:
		_busy = true
		Net.create_hero(_weapon, _look)
		return
	# Coming back here after an online game leaves the old hero in memory.
	GameManager.player_data = PlayerData.beginner(_weapon, _look)
	SaveManager.start_new_game()
	GameManager.goto_ravenfall()


# --- Widgets ---

## A panel at one side of the screen, seen during that step.
func _panel(step: Step, side: Control.LayoutPreset) -> VBoxContainer:
	if not _screens.has(step):
		var screen := Control.new()
		screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ui.add_child(screen)
		screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_screens[step] = screen
	var panel := PanelContainer.new()
	_screens[step].add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	panel.add_child(box)
	panel.set_anchors_and_offsets_preset(side, Control.PRESET_MODE_MINSIZE, 36)
	panel.grow_horizontal = {Control.PRESET_CENTER_LEFT: Control.GROW_DIRECTION_END, Control.PRESET_CENTER_RIGHT: Control.GROW_DIRECTION_BEGIN}.get(side, Control.GROW_DIRECTION_BOTH)
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN if side == Control.PRESET_CENTER_BOTTOM else Control.GROW_DIRECTION_BOTH
	return box


func _row(box: Container) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	return row


func _text(box: Container, size: int) -> Label:
	var label := Label.new()
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", size)
	box.add_child(label)
	return label


func _main_button(text: String, pressed: Callable, width: int) -> Button:
	var button := _button(text, pressed, width)
	button.theme_type_variation = "PrimaryButton"
	return button


func _button(text: String, pressed: Callable, width: int) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(width, 52)
	button.add_theme_font_size_override("font_size", 22)
	button.focus_mode = Control.FOCUS_NONE  # A and D turn the hero
	button.pressed.connect(pressed)
	return button


func _swatch(color: Color) -> Button:
	var button := Button.new()
	button.toggle_mode = true
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(34, 34)
	for state in ["normal", "hover", "pressed", "hover_pressed"]:
		var box := StyleBoxFlat.new()
		box.bg_color = color
		box.set_corner_radius_all(8)
		box.set_border_width_all(4 if "pressed" in state else 2)
		box.border_color = Color.WHITE if state != "normal" else Color(0, 0, 0, 0.5)
		button.add_theme_stylebox_override(state, box)
	return button


func _build_sound_button() -> void:
	var button := Button.new()
	button.text = "Sound  [F12]"
	button.focus_mode = Control.FOCUS_NONE
	button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
	button.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	button.pressed.connect(Sound.toggle_window)
	$UI.add_child(button)


func _field(hint: String, text: String, length: int) -> LineEdit:
	var field := LineEdit.new()
	field.placeholder_text = hint
	field.text = text
	field.max_length = length
	field.custom_minimum_size = Vector2(220, 48)
	return field
