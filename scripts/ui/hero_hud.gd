extends CanvasLayer
## Hero HUD, bottom-left: level, HP bar, EXP bar and the potion hotkey (1).

var _level: Label
var _bar: ProgressBar
var _hp: Label
var _exp: ProgressBar
var _potions: Label

@onready var _town_ui = get_node("../RavenfallUI")


func _ready() -> void:
	layer = 15
	_build()


func _process(_delta: float) -> void:
	var player := GameManager.player_data
	var count := 0
	for item in player.potions():
		count += player.item_qty(item.id)
	_level.text = "Lv.%d" % player.level
	_bar.max_value = player.max_hp
	_bar.value = player.hp
	_exp.max_value = player.exp_to_next()
	_exp.value = player.experience
	_hp.text = "%d / %d" % [player.hp, player.max_hp]
	_potions.text = "[1] 🧪 ×%d" % count


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("use_potion") and not Player.input_locked:
		_town_ui.quick_potion()


func _build() -> void:
	var panel := PanelContainer.new()
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	panel.offset_left = 24
	panel.offset_right = 314
	panel.offset_bottom = -14
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(panel)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(box)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(row)
	_level = Label.new()
	_level.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_level)
	_potions = Label.new()
	row.add_child(_potions)
	_bar = ProgressBar.new()
	_bar.custom_minimum_size = Vector2(0, 30)
	_bar.show_percentage = false
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(_bar)
	_hp = Label.new()
	_hp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hp.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_hp.set_anchors_preset(Control.PRESET_FULL_RECT)
	_bar.add_child(_hp)
	_exp = ProgressBar.new()
	_exp.custom_minimum_size = Vector2(0, 10)
	_exp.show_percentage = false
	_exp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color(0.4, 0.7, 1.0)
	fill.set_corner_radius_all(4)
	_exp.add_theme_stylebox_override("fill", fill)
	box.add_child(_exp)
