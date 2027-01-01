extends CanvasLayer
## The menu, tucked into the bottom-right corner: one button that folds out the
## bag, the skills, the map, the party and the settings, each with a key of its own. What
## the townspeople do (rest, shops, smith) is not here: go and see them.
## The settings window holds the volumes and what is shown on the screen.

## [key, what it opens (also its icon), tip]
const ITEMS := [
	[KEY_F2, "bag", "Hero and bag"],
	[KEY_K, "skills", "Skills"],
	[KEY_M, "minimap", "Map"],
	[KEY_F6, "party", "Players and party"],
	[KEY_F12, "settings", "Settings"],
]
## [name, words, shown at first] of what the settings show or hide.
const LAYERS := [["minimap", "Small map", true], ["compass", "Compass", true], ["coords", "Coordinates", false], ["grid", "Grid on the ground", false]]
const SIDE := 60.0

@onready var _inventory = get_node("../Inventory")
@onready var _social = get_node("../SocialHud")
@onready var _skills = get_node("../SkillWindow")
@onready var _map = get_node("../WorldMap")
@onready var _grid = get_node("../MapGrid")
@onready var _minimap: Control = get_node("../MinimapLayer/Minimap")
@onready var _compass: Control = get_node("../MinimapLayer/Compass")

var _buttons := {}
var _row: HBoxContainer
var _settings: PanelContainer
var _switches := {}
var _points: Array[Label] = []  # how many skill points wait, on two buttons
var _toast: Label
var _toast_time := 0.0


func _ready() -> void:
	layer = 15
	add_to_group("toaster")
	_build_menu()
	_build_settings()
	_build_toast()


func _process(delta: float) -> void:
	var points := GameManager.player_data.skill_points() if GameManager.player_data.can_raise_any() else 0
	for badge in _points:
		badge.text = str(points)
		badge.visible = points > 0
	if _toast_time > 0.0:
		_toast_time -= delta
		_toast.modulate.a = clampf(_toast_time / 0.4, 0.0, 1.0)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and _settings.visible:
		_run("settings")
		get_viewport().set_input_as_handled()
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	for item in ITEMS:
		if event.keycode == item[0]:
			_run(item[1])
			get_viewport().set_input_as_handled()


func _run(action: String) -> void:
	match action:
		"bag": _inventory.toggle()
		"skills": _skills.toggle()
		"minimap": _map.toggle()
		"party":
			if not Net.online:
				show_toast("Only available online")
			elif not Player.input_locked:
				_social.toggle_window()
		"settings":
			_toggle_settings()


## Stays shut while another window or the chat holds the hero.
func _toggle_settings() -> void:
	if not _settings.visible and Player.input_locked:
		return
	_settings.visible = not _settings.visible
	Player.input_locked = _settings.visible
	_switches["grid"].set_pressed_no_signal(_grid.visible)  # G turns it on too
	if _settings.visible:
		_social.close_window()
	Sound.play("ui_open" if _settings.visible else "ui_close")


func show_toast(text: String) -> void:
	_toast.text = text
	_toast_time = 2.0


func _show_layer(name: String, on: bool) -> void:
	match name:
		"minimap": _minimap.visible = on
		"compass": _compass.visible = on
		"coords": _grid.set_coords_visible(on)
		"grid": _grid.set_grid_visible(on)


# --- UI building ---

func _build_menu() -> void:
	var line := HBoxContainer.new()
	line.anchor_left = 1.0
	line.anchor_right = 1.0
	line.anchor_top = 1.0
	line.anchor_bottom = 1.0
	line.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	line.grow_vertical = Control.GROW_DIRECTION_BEGIN
	line.offset_right = -24
	line.offset_bottom = -20
	line.add_theme_constant_override("separation", 8)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(line)
	_row = HBoxContainer.new()
	_row.add_theme_constant_override("separation", 8)
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_row.hide()
	line.add_child(_row)
	for item in ITEMS:
		var button := _button(item[1], item[2])
		var key := UiKit.key_cap(OS.get_keycode_string(item[0]), 11)
		key.position = Vector2(-4, -5)
		button.add_child(key)
		button.pressed.connect(_run.bind(item[1]))
		_row.add_child(button)
		_buttons[item[1]] = button
	var menu := _button("menu", "Menu")
	menu.toggle_mode = true
	menu.toggled.connect(func(open: bool) -> void: _row.visible = open)
	line.add_child(menu)
	_buttons["menu"] = menu
	for name in ["skills", "menu"]:
		var badge := UiKit.key_cap("", 13)
		(badge.get_theme_stylebox("normal") as StyleBoxFlat).bg_color = UiKit.GOLD
		badge.position = Vector2(SIDE - 20, -6)
		_buttons[name].add_child(badge)
		_points.append(badge)


func _button(picture: String, tip: String) -> Button:
	var button := Button.new()
	button.icon = UiKit.icon(picture)
	button.tooltip_text = tip
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.add_theme_constant_override("icon_max_width", 30)
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(SIDE, SIDE)
	return button


func _build_settings() -> void:
	_settings = PanelContainer.new()
	_settings.set_anchors_preset(Control.PRESET_CENTER)
	_settings.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_settings.grow_vertical = Control.GROW_DIRECTION_BOTH
	_settings.hide()
	add_child(_settings)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	_settings.add_child(box)
	box.add_child(UiKit.label("Settings", 30, UiKit.TEXT, HORIZONTAL_ALIGNMENT_CENTER))
	box.add_child(UiKit.label("Sound", 20, UiKit.GOLD))
	Sound.add_volumes(box)
	box.add_child(UiKit.label("On the screen", 20, UiKit.GOLD))
	var saved := ConfigFile.new()
	saved.load(Sound.SETTINGS)  # not there until something is changed
	for spec in LAYERS:
		var name: String = spec[0]
		var check := CheckButton.new()
		check.text = spec[1]
		check.focus_mode = Control.FOCUS_NONE
		check.button_pressed = saved.get_value("screen", name, spec[2])
		_show_layer(name, check.button_pressed)
		check.toggled.connect(func(on: bool) -> void:
			_show_layer(name, on)
			Sound.save_setting("screen", name, on))
		box.add_child(check)
		_switches[name] = check
	var close := Button.new()
	close.text = "Close  [F12 / Esc]"
	close.focus_mode = Control.FOCUS_NONE
	close.pressed.connect(_run.bind("settings"))
	box.add_child(close)


func _build_toast() -> void:
	_toast = Label.new()
	_toast.add_theme_font_size_override("font_size", 26)
	_toast.add_theme_color_override("font_outline_color", Color.BLACK)
	_toast.add_theme_constant_override("outline_size", 8)
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.anchor_left = 0.5
	_toast.anchor_right = 0.5
	_toast.anchor_top = 1.0
	_toast.anchor_bottom = 1.0
	_toast.offset_left = -300
	_toast.offset_right = 300
	_toast.offset_top = -235  # above the skills and the prompt
	_toast.modulate.a = 0.0
	add_child(_toast)
