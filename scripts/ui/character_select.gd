extends Node3D
## Character select — first screen. Shows every hero in a row; the chosen one
## cheers on a glowing ring. Choice is stored in PlayerData.character_id.
## With a saved game it also offers Continue; a new game then asks first.

const SPACING := 2.0

var _models: Array[CharacterModel] = []
var _index := 0
var _continue: Button
var _confirm: ConfirmationDialog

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
	blurb_label.text = info.blurb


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


func _on_continue_pressed() -> void:
	if SaveManager.load_game():
		GameManager.goto_ravenfall()


func _on_start_pressed() -> void:
	if _confirm:
		_confirm.popup_centered()
	else:
		_start_new_game()


func _start_new_game() -> void:
	GameManager.player_data.character_id = _models[_index].character_id
	SaveManager.start_new_game()
	GameManager.goto_ravenfall()
