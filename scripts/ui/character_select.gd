extends Node3D
## Character select — first screen. Shows every hero in a row; the chosen one
## cheers on a glowing ring. Choice is stored in PlayerData.character_id.
## With a saved game it also offers Continue; a new game then asks first.
## Online heroes live on the server: log in, or create an account for the
## chosen hero.

const SPACING := 2.0

var _models: Array[CharacterModel] = []
var _index := 0
var _continue: Button
var _confirm: ConfirmationDialog
var _name_field: LineEdit
var _address_field: LineEdit
var _password_field: LineEdit
var _online_buttons: Array[Button] = []
var _online_status: Label

@onready var lineup: Node3D = $Lineup
@onready var ring: MeshInstance3D = $Ring
@onready var name_label: Label = %NameLabel
@onready var blurb_label: Label = %BlurbLabel
@onready var choice_bar: HBoxContainer = %ChoiceBar
@onready var start_button: Button = %StartButton


func _ready() -> void:
	var ids := CharacterModel.ids()
	for i in ids.size():
		var model := CharacterModel.new()
		model.character_id = ids[i]
		model.position.x = (i - (ids.size() - 1) / 2.0) * SPACING
		lineup.add_child(model)
		_models.append(model)

		var info := CharacterModel.info(ids[i])
		var button := Button.new()
		button.text = "%s %s" % [info.emoji, info.name]
		button.custom_minimum_size = Vector2(200, 56)
		button.add_theme_font_size_override("font_size", 22)
		button.toggle_mode = true
		button.pressed.connect(_select.bind(i))
		choice_bar.add_child(button)

	start_button.pressed.connect(_on_start_pressed)
	var save := SaveManager.read_save()
	if not save.is_empty():
		_build_continue(save)
	_build_online()
	_build_sound_button()
	Net.joined.connect(_on_joined)
	Net.failed.connect(_on_join_failed)
	_online_status.text = Net.last_error
	_select(ids.find(save.get("character", GameManager.player_data.character_id)))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("move_left"):
		_select(wrapi(_index - 1, 0, _models.size()))
	elif event.is_action_pressed("move_right"):
		_select(wrapi(_index + 1, 0, _models.size()))
	elif event.is_action_pressed("ui_accept"):
		if _continue:
			_on_continue_pressed()
		else:
			_on_start_pressed()


func _select(index: int) -> void:
	_index = maxi(index, 0)
	var model := _models[_index]
	model.play("Cheer")
	ring.position.x = model.position.x
	for i in choice_bar.get_child_count():
		(choice_bar.get_child(i) as Button).set_pressed_no_signal(i == _index)
	var info := CharacterModel.info(model.character_id)
	name_label.text = "%s %s" % [info.emoji, info.name]
	var skills: Array = Skills.OF[model.character_id].map(func(id: String) -> String:
		return "[%s] %s %s" % [Skills.ALL[id].key, Skills.ALL[id].icon, Skills.ALL[id].name])
	blurb_label.text = info.blurb + "\n" + "   ".join(skills)


func _build_continue(save: Dictionary) -> void:
	_continue = Button.new()
	_continue.text = "▶️ Continue — %s Lv.%d" % [CharacterModel.info(save.character).name, int(save.level)]
	_continue.custom_minimum_size = start_button.custom_minimum_size
	_continue.add_theme_font_size_override("font_size", 26)
	_continue.pressed.connect(_on_continue_pressed)
	start_button.add_sibling(_continue)
	start_button.get_parent().move_child(_continue, 0)
	start_button.text = "🌟 New Game"
	_confirm = ConfirmationDialog.new()
	_confirm.title = "New Game"
	_confirm.dialog_text = "This replaces your saved Lv.%d game for good." % int(save.level)
	_confirm.ok_button_text = "Start over"
	_confirm.confirmed.connect(_start_new_game)
	add_child(_confirm)


func _build_online() -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	start_button.get_parent().add_sibling(row)
	_name_field = _field("Your name", "", Net.NAME_LENGTH)
	row.add_child(_name_field)
	_password_field = _field("Password", "", Net.PASSWORD_MAX)
	_password_field.secret = true
	_password_field.text_submitted.connect(func(_text: String) -> void: _on_online_pressed(false))
	row.add_child(_password_field)
	_address_field = _field("Server address", "127.0.0.1", 64)
	row.add_child(_address_field)
	for create in [false, true]:
		var button := Button.new()
		button.text = "✨ Create account" if create else "🌐 Log in"
		button.custom_minimum_size = Vector2(180, 48)
		button.pressed.connect(_on_online_pressed.bind(create))
		row.add_child(button)
		_online_buttons.append(button)
	_online_status = Label.new()
	_online_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	row.add_sibling(_online_status)


func _build_sound_button() -> void:
	var button := Button.new()
	button.text = "🔊 Sound  [F12]"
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


func _on_online_pressed(create: bool) -> void:
	if _online_buttons[0].disabled:
		return
	_set_online_disabled(true)
	_online_status.text = "Connecting…"
	Net.join_server(_address_field.text, _name_field.text, _password_field.text, create, _models[_index].character_id)


func _on_joined() -> void:
	GameManager.goto_ravenfall()


func _on_join_failed(reason: String) -> void:
	_set_online_disabled(false)
	_online_status.text = reason


func _set_online_disabled(disabled: bool) -> void:
	for button in _online_buttons:
		button.disabled = disabled


func _on_continue_pressed() -> void:
	if SaveManager.load_game():
		GameManager.goto_ravenfall()


func _on_start_pressed() -> void:
	if _confirm:
		_confirm.popup_centered()
	else:
		_start_new_game()


func _start_new_game() -> void:
	# Coming back here after an online game leaves the old hero in memory.
	GameManager.player_data = PlayerData.new()
	GameManager.player_data.character_id = _models[_index].character_id
	SaveManager.start_new_game()
	GameManager.goto_ravenfall()
