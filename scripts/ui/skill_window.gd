extends CanvasLayer
## The hero's skill tree (K), and where skill points go: see Skills.tree() and
## PlayerData.raise_skill(). One page for each kind of weapon of the job and one
## for what they share. Points are laid out first and only spent with Apply.
## While it is open the hero can't move; K or Esc closes it.

const CELL := Vector2(206, 126)
const GAP := Vector2(56, 18)
const SIDE := 330.0  # width of the words on the right

var _window: PanelContainer
var _title: Label
var _points: Label
var _tabs: HBoxContainer
var _page := ""
var _tree: Control
var _about: VBoxContainer
var _reset: Button
var _apply: Button
## What is in the tree: id -> {at, plus}
var _cells := {}
## The one the words on the right are about.
var _picked := ""
## Points laid out but not spent, in order.
var _planned: Array[String] = []
## The hero as they would be with those.
var _draft := PlayerData.new()
## What the window shows; when it no longer matches, it is filled again.
var _shown := 0


func _ready() -> void:
	layer = 22
	_window = PanelContainer.new()
	_window.set_anchors_preset(Control.PRESET_CENTER)
	_window.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_window.grow_vertical = Control.GROW_DIRECTION_BOTH
	_window.hide()
	add_child(_window)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	_window.add_child(box)
	_title = UiKit.label("", 30, UiKit.TEXT, HORIZONTAL_ALIGNMENT_CENTER)
	box.add_child(_title)
	_tabs = HBoxContainer.new()
	_tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	_tabs.add_theme_constant_override("separation", 12)
	box.add_child(_tabs)
	var middle := HBoxContainer.new()
	middle.add_theme_constant_override("separation", 26)
	box.add_child(middle)
	_tree = Control.new()
	_tree.draw.connect(_draw_lines)
	middle.add_child(_tree)
	var plate := PanelContainer.new()
	var back := UiKit.flat(Color(1, 1, 1, 0.045), [12, 12, 12, 12])
	back.set_content_margin_all(18)
	plate.add_theme_stylebox_override("panel", back)
	middle.add_child(plate)
	_about = VBoxContainer.new()
	_about.custom_minimum_size.x = SIDE
	_about.add_theme_constant_override("separation", 10)
	plate.add_child(_about)
	var below := HBoxContainer.new()
	below.add_theme_constant_override("separation", 14)
	box.add_child(below)
	_points = UiKit.label("", 22, UiKit.GOLD)
	_points.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	below.add_child(_points)
	_reset = _button(below, "Reset", _planned.clear)
	_apply = _button(below, "Apply", _spend)
	_apply.theme_type_variation = "PrimaryButton"
	_button(below, "Close  [K / Esc]", toggle)


func _button(line: HBoxContainer, text: String, on_press: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.custom_minimum_size = Vector2(170, 48)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(on_press)
	line.add_child(button)
	return button


func _process(_delta: float) -> void:
	if not _window.visible:
		return
	var state := _state()
	if state != _shown:
		_fill()
		_shown = _state()


func _state() -> int:
	var data := GameManager.player_data
	return hash([data.character_id, data.rank, data.level, data.skills, data.weapon_id(), data.attack_power(), _planned, _page])


## Every key stays here while the window is open.
func _unhandled_input(event: InputEvent) -> void:
	if not _window.visible or not event is InputEventKey:
		return
	get_viewport().set_input_as_handled()
	if event.pressed and not event.echo and (event.keycode == KEY_K or event.is_action_pressed("ui_cancel")):
		toggle()


## Stays shut while another window or the chat holds the hero.
func toggle() -> void:
	if not _window.visible and Player.input_locked:
		return
	_window.visible = not _window.visible
	_planned.clear()
	_page = ItemData.KINDS[GameManager.player_data.weapon_kind()].name
	Player.input_locked = _window.visible
	Sound.play("ui_open" if _window.visible else "ui_close")


func _plan(id: String) -> void:
	_planned.append(id)
	_picked = id


func _spend() -> void:
	GameManager.act("skill", ",".join(_planned))
	_planned.clear()


func _fill() -> void:
	var data := GameManager.player_data
	_draft.from_dict(data.to_dict())
	for id in _planned.duplicate():
		if _draft.may_raise(id):
			_draft.raise_skill(id)
		else:
			_planned.erase(id)
	for child in _tree.get_children():
		child.queue_free()
	_cells.clear()
	var pages := Skills.tree(data.character_id)
	if not pages.has(_page):
		_page = pages.keys()[0]
	_fill_tabs(pages.keys())
	var rows: Array = pages[_page]
	var columns := 0
	for row in rows.size():
		columns = maxi(columns, rows[row].size())
		for column in rows[row].size():
			_add_cell(rows[row][column], Vector2(column, row) * (CELL + GAP))
	_tree.custom_minimum_size = Vector2(columns, rows.size()) * (CELL + GAP) - GAP
	_tree.queue_redraw()
	_title.text = "%s skills" % CharacterModel.title(data.character_id, data.rank)
	_points.text = "Skill points: %d" % _draft.skill_points()
	_reset.disabled = _planned.is_empty()
	_apply.disabled = _planned.is_empty()
	if not _cells.has(_picked):
		_picked = rows[0][0]
	_tell_about(_picked)


func _fill_tabs(pages: Array) -> void:
	for child in _tabs.get_children():
		child.queue_free()
	for page: String in pages:
		var tab := Button.new()
		tab.text = page
		tab.custom_minimum_size = Vector2(190, 44)
		tab.focus_mode = Control.FOCUS_NONE
		if page == _page:
			tab.theme_type_variation = "PrimaryButton"
		tab.pressed.connect(func() -> void: _page = page)
		_tabs.add_child(tab)


## The picture, the level, what it is called and the button for one more level.
func _add_cell(id: String, at: Vector2) -> void:
	var level := _draft.skill_level(id)
	var most: int = Skills.info(id).max
	var open := _draft.level >= Skills.level(id) and _draft.has_needs(id)
	var plate := Panel.new()
	var back := UiKit.flat(Color(1, 1, 1, 0.07 if open else 0.025), [12, 12, 12, 12])
	if id in _planned:
		back.set_border_width_all(2)
		back.border_color = UiKit.GOLD
	plate.add_theme_stylebox_override("panel", back)
	plate.position = at
	plate.size = CELL
	plate.mouse_entered.connect(_tell_about.bind(id))
	_tree.add_child(plate)
	var picture := _picture(id, 72)
	picture.position = Vector2(12, 10)
	picture.modulate = Color.WHITE if level > 0 and open else Color(1, 1, 1, 0.75 if open else 0.3)
	plate.add_child(picture)
	var count := UiKit.label("%d / %d" % [level, most] if _draft.level >= Skills.level(id) else "Hero Lv. %d" % Skills.level(id), 20, UiKit.GOLD if id in _planned else (UiKit.TEXT if open else UiKit.MUTED), HORIZONTAL_ALIGNMENT_CENTER)
	count.position = Vector2(88, 10)
	count.size.x = CELL.x - 92
	plate.add_child(count)
	var name := UiKit.label(Skills.info(id).name, 16, UiKit.TEXT if open else UiKit.MUTED, HORIZONTAL_ALIGNMENT_CENTER)
	name.position = Vector2(4, 90)
	name.size.x = CELL.x - 8
	name.clip_text = true
	name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	plate.add_child(name)
	var plus: Button = null
	if _draft.may_raise(id):
		plus = Button.new()
		plus.text = "+"
		plus.add_theme_font_size_override("font_size", 20)
		plus.theme_type_variation = "PrimaryButton"
		plus.focus_mode = Control.FOCUS_NONE
		plus.position = Vector2(118, 38)
		plus.size = Vector2(58, 40)
		plus.mouse_entered.connect(_tell_about.bind(id))
		plus.pressed.connect(_plan.bind(id))
		plate.add_child(plus)
	_cells[id] = {"at": at, "plus": plus}


## The simplest weapon of this kind.
func _mastered(kind: String) -> ItemData:
	return ShopManager.get_stock("smith").filter(func(item: ItemData) -> bool: return item.kind == kind)[0]


## An upgrade wears the picture of its skill, with a sign of what it changes.
func _picture(id: String, side: int) -> TextureRect:
	var parts := id.split("_")
	var picture := UiKit.picture(_mastered(id).icon() if ItemData.KINDS.has(id) else UiKit.skill_icon(parts[0]), side)
	if parts.size() > 1:
		var badge := Panel.new()
		var round := side / 4
		badge.add_theme_stylebox_override("panel", UiKit.flat(UiKit.INK, [round, round, round, round]))
		badge.size = Vector2.ONE * side * 0.5
		badge.position = Vector2.ONE * side * 0.58
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var sign := UiKit.picture(UiKit.icon(parts[1]), roundi(side * 0.36), UiKit.GOLD)
		sign.position = Vector2.ONE * side * 0.07
		badge.add_child(sign)
		picture.add_child(badge)
	return picture


## From each to what it opens, gold once that is far enough, with the level needed.
func _draw_lines() -> void:
	for id in _cells:
		var before: Dictionary = Skills.needs(_draft.character_id)[id]
		for other in before:
			var done: bool = _draft.skill_level(other) >= before[other]
			var colour := UiKit.GOLD if done else Color(UiKit.MUTED, 0.5)
			var from: Vector2 = _cells[other].at + CELL / 2.0
			var to: Vector2 = _cells[id].at + CELL / 2.0
			var way := (to - from).normalized()
			from += way * (CELL / 2.0).dot(way)
			to -= way * ((CELL / 2.0).dot(way) + 3.0)
			_tree.draw_line(from, to - way * 8.0, colour, 3.0, true)
			var side := Vector2(-way.y, way.x) * 7.0
			_tree.draw_colored_polygon([to, to - way * 11.0 + side, to - way * 11.0 - side], colour)
			if way.x > 0.5 and not done:
				_tree.draw_string(_title.get_theme_default_font(), from + Vector2(0, -10), "Lv. %d" % before[other], HORIZONTAL_ALIGNMENT_CENTER, GAP.x - 4, 15, UiKit.MUTED)


func _tell_about(id: String) -> void:
	_picked = id
	for child in _about.get_children():
		child.free()
	var info := Skills.info(id)
	var level := _draft.skill_level(id)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 16)
	head.add_child(_picture(id, 96))
	_about.add_child(head)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(words)
	_wrapped(words, info.name, 24, UiKit.TEXT)
	words.add_child(UiKit.label("Lv. %d / %d" % [level, info.max], 18, UiKit.GOLD))
	_wrapped(_about, info.about, 18, UiKit.TEXT)
	_about.add_child(UiKit.label("Key %d" % info.slot if Skills.ALL.has(id) else "Always on", 18, UiKit.MUTED))
	if level > 0:
		_about.add_child(UiKit.label("Now", 16, UiKit.MUTED))
		_wrapped(_about, _effect(id), 20, UiKit.GOLD)
	if level < info.max:
		var points := _draft.skills.duplicate()
		_draft.skills[id] = points.get(id, 0) + 1
		_about.add_child(UiKit.label("Next level", 16, UiKit.MUTED))
		_wrapped(_about, _effect(id), 20, UiKit.BETTER)
		_draft.skills = points
	if _draft.level < Skills.level(id):
		_wrapped(_about, "Needs hero Lv. %d" % Skills.level(id), 18, UiKit.WORSE)
	var before: Dictionary = Skills.needs(_draft.character_id)[id]
	for other in before:
		if _draft.skill_level(other) < before[other]:
			_wrapped(_about, "Needs %s Lv. %d" % [Skills.info(other).name, before[other]], 18, UiKit.WORSE)


## What the draft's hero gets out of it.
func _effect(id: String) -> String:
	if Skills.ALL.has(id):
		var move := Skills.spec(id, _draft.rank, _draft.skills)
		var lines: Array[String] = []
		if not move.has("self"):
			lines.append("Damage %d" % Skills.damage(id, _draft))
		for what: String in move.get("does", {}):
			lines.append("%s %s s" % [what.capitalize(), _short(move.does[what])])
		if move.has("rouse"):
			lines.append("Damage +%d%% for %s s" % [Skills.ROUSED * 100, _short(move.rouse)])
		if move.has("guard"):
			lines.append("Guard %s s" % _short(move.guard))
		lines.append("Cooldown %s s" % _short(Skills.cooldown(id, _draft)))
		return "\n".join(lines)
	return Skills.info(id).effect % _short(Skills.gain(id, _draft.skills))


## 4.50 -> "4.5", 3.0 -> "3"
func _short(value: float) -> String:
	return ("%.1f" % value).trim_suffix(".0")


func _wrapped(box: VBoxContainer, text: String, font_size: int, colour: Color) -> void:
	var words := UiKit.label(text, font_size, colour)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(words)
