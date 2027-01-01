extends CanvasLayer
## Hero HUD. Bottom-left: level, HP bar, EXP bar and the potion hotkey (Q).
## Bottom middle: the skills of the weapon in hand (1 to 5) with their cooldowns.

var _level: Label
var _bar: ProgressBar
var _hp: Label
var _exp: ProgressBar
var _potions: Label
var _skill_row: HBoxContainer
var _slots := {}  # skill id -> {icon, shade, text}
var _level_seen: int = GameManager.player_data.level

@onready var _npc_window = get_node("../NpcInteraction")


func _ready() -> void:
	layer = 15
	_build()
	_build_skills()
	GameManager.player_changed.connect(_on_player_changed)


## A new job or kind of weapon brings new skills; a rest or a potion glows.
func _on_player_changed(result: Dictionary) -> void:
	var hero: Node3D = get_tree().get_first_node_in_group("player")
	if hero and result.get("healed", false):
		Vfx.heal_glow(hero.get_parent(), hero.global_position - Vector3(0, 0.8, 0))
	if _slots.keys() != Skills.bar(GameManager.player_data):
		_skill_row.queue_free()
		_slots.clear()
		_build_skills()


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
	_potions.text = "×%d" % count
	_skill_row.visible = not _npc_window.is_open()  # a long window reaches down here
	if _level_seen < player.level:
		get_tree().call_group("toaster", "show_toast", "+%d skill point%s  [K]" % [player.level - _level_seen, "s" if player.level - _level_seen > 1 else ""])
	for id in _slots:
		_update_slot(id, player.level)
	if player.may_choose_job() and _level_seen < PlayerData.JOB_LEVEL:
		get_tree().call_group("toaster", "show_toast", "Captain Astrid in the Guild Hall can teach you a job now")
	if QuestManager.is_open("trial_2") and _level_seen < PlayerData.CLASS_LEVELS[2]:
		get_tree().call_group("toaster", "show_toast", "Captain Astrid in the Guild Hall has a trial for you now")
	_level_seen = player.level


func _update_slot(id: String, level: int) -> void:
	var skill: Dictionary = Skills.ALL[id]
	var slot: Dictionary = _slots[id]
	var unlock := Skills.level(id)
	var locked := level < unlock
	var wait := Player.skill_wait(id)
	slot.shade.anchor_top = 0.0 if locked else 1.0 - wait / Skills.cooldown(id, GameManager.player_data)
	slot.icon.modulate.a = 0.35 if locked else 1.0
	slot.text.text = "Lv.%d" % unlock if locked else ("%d" % ceili(wait) if wait > 0.0 else "")
	if not locked and _level_seen < unlock:
		get_tree().call_group("toaster", "show_toast", "New skill: %s  [%d]" % [skill.name, skill.slot])


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("use_potion") and not Player.input_locked:
		GameManager.act("drink")


func _build_skills() -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.anchor_left = 0.5
	row.anchor_right = 0.5
	row.anchor_top = 1.0
	row.anchor_bottom = 1.0
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	row.offset_bottom = -20
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(row)
	_skill_row = row
	for id in Skills.bar(GameManager.player_data):
		var slot := Panel.new()
		slot.custom_minimum_size = Vector2(80, 80)
		slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(slot)
		var card := UiKit.picture(UiKit.skill_icon(id), 72)
		card.position = Vector2(4, 4)
		slot.add_child(card)
		var shade := Panel.new()
		shade.add_theme_stylebox_override("panel", UiKit.flat(Color(0.03, 0.05, 0.1, 0.72), [10, 10, 10, 10]))
		shade.set_anchors_preset(Control.PRESET_FULL_RECT)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(shade)
		var text := _slot_label(slot, "", 26, HORIZONTAL_ALIGNMENT_CENTER, VERTICAL_ALIGNMENT_CENTER)
		var key := UiKit.key_cap(str(Skills.ALL[id].slot), 16)
		key.position = Vector2(-4, -6)
		slot.add_child(key)
		_slots[id] = {"icon": card, "shade": shade, "text": text}


func _slot_label(slot: Panel, text: String, size: int, horizontal: HorizontalAlignment, vertical: VerticalAlignment) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 6)
	label.horizontal_alignment = horizontal
	label.vertical_alignment = vertical
	label.set_anchors_preset(Control.PRESET_FULL_RECT)
	slot.add_child(label)
	return label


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
	row.add_child(UiKit.key_cap("Q", 14))
	row.add_child(UiKit.picture(preload("res://assets/icons/items/small_potion.png"), 28))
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
