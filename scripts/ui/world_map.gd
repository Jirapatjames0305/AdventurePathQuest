extends CanvasLayer
## The big map (M, or a click on the small one): this place drawn from the live
## scene, the continent and the world as painted sheets. The wheel zooms; past
## the end of one sheet the next one opens. Drag to move about.

enum Sheet { PLACE, CONTINENT, WORLD }

const WINDOW := Vector2(1560, 900)
const PAINTINGS := {Sheet.CONTINENT: "res://assets/ui/maps/continent.jpg", Sheet.WORLD: "res://assets/ui/maps/world.jpg"}
const PAPER := Vector2(2560, 1440)
## Names on the paintings: [name, below it, place on the painting, the zone it stands for].
## A place without a zone is not in the game yet.
const NAMES := {
	Sheet.CONTINENT: [
		["Ravenfall", "The capital", Vector2(664, 561), "ravenfall"],
		["Blackwood", "Lv. 1–10", Vector2(1312, 709), "ravenfall"],
		["Crystal Caves", "Lv. 11–15", Vector2(1752, 758), "caves"],
		["Greenwater Coast", "Lv. 16–30", Vector2(1344, 1097), "coast"],
	],
	Sheet.WORLD: [
		["The Frontier", "Lv. 1–30", Vector2(1286, 673), "ravenfall"],
		["Unknown land", "Not yet discovered", Vector2(1358, 258), ""],
		["Unknown land", "Not yet discovered", Vector2(758, 745), ""],
		["Unknown land", "Not yet discovered", Vector2(1105, 1163), ""],
		["Unknown land", "Not yet discovered", Vector2(1723, 955), ""],
	],
}
const STEP := 1.2
const PLACE_MAX := 14.0  # pixels a metre
const PAINTING_MAX := 1.6

var _window: PanelContainer
var _view: Control
var _hero_layer: Control
var _tabs: Array[Button] = []
var _sheet := Sheet.PLACE
var _focus := Vector2.ZERO  # the point of the sheet in the middle of the view
var _zoom := 1.0
var _painting: Texture2D  # only the open one is kept in memory

@onready var _minimap = get_node("../MinimapLayer/Minimap")
@onready var _player: Node3D = get_node("../Player")


func _ready() -> void:
	layer = 24
	_build()


func _unhandled_input(event: InputEvent) -> void:
	if not _window.visible or not event is InputEventKey:
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("ui_cancel") or event.pressed and not event.echo and event.keycode == KEY_M:
		toggle()


func _process(_delta: float) -> void:
	if _window.visible:
		_hero_layer.queue_redraw()


## Stays shut while another window or the chat holds the hero.
func toggle() -> void:
	if not _window.visible and Player.input_locked:
		return
	_window.visible = not _window.visible
	Player.input_locked = _window.visible
	Sound.play("ui_open" if _window.visible else "ui_close")
	if _window.visible:
		_tabs[0].text = Zones.ALL[GameManager.zone].name
		_tabs[0].visible = not Zones.is_inside(GameManager.zone)
		_show(_least())


## Rooms have no map of their own: there it begins with the continent.
func _least() -> Sheet:
	return Sheet.CONTINENT if Zones.is_inside(GameManager.zone) else Sheet.PLACE


func _show(sheet: Sheet) -> void:
	_sheet = sheet
	_painting = load(PAINTINGS[sheet]) if PAINTINGS.has(sheet) else null
	for i in _tabs.size():
		_tabs[i].set_pressed_no_signal(i == sheet)
	var area := _area()
	if sheet == Sheet.PLACE and _player.in_town():
		area = _minimap.town_extent()
	_focus = area.get_center()
	_zoom = _fit(area)
	_move(Vector2.ZERO)


## The whole sheet, in its own measure: metres for the place, pixels for a painting.
func _area() -> Rect2:
	return _minimap.extent().grow(6.0) if _sheet == Sheet.PLACE else Rect2(Vector2.ZERO, PAPER)


## The scale that shows all of `area`; a painting fills the view instead.
func _fit(area: Rect2) -> float:
	var scale := _view.size / area.size
	return minf(scale.x, scale.y) if _sheet == Sheet.PLACE else maxf(scale.x, scale.y)


## `steps` of the wheel, keeping what is under `at` in its place.
func _zoom_by(steps: int, at: Vector2) -> void:
	var least := _fit(_area())
	var most := PLACE_MAX if _sheet == Sheet.PLACE else PAINTING_MAX
	if steps < 0 and _zoom <= least * 1.01:
		if _sheet < Sheet.WORLD:
			_show(_sheet + 1)
		return
	if steps > 0 and _zoom >= most * 0.99:
		if _sheet > _least():
			_show(_sheet - 1)
		return
	var from_middle := at - _view.size / 2.0
	var under := _focus + from_middle / _zoom
	_zoom = clampf(_zoom * pow(STEP, steps), least, most)
	_focus = under - from_middle / _zoom
	_move(Vector2.ZERO)


## Moves the sheet by `pixels`, but never off the view.
func _move(pixels: Vector2) -> void:
	var area := _area()
	var slack := (area.size - _view.size / _zoom).max(Vector2.ZERO) / 2.0
	_focus = (_focus - pixels / _zoom).clamp(area.get_center() - slack, area.get_center() + slack)
	_view.queue_redraw()


func _on_view_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom_by(1, event.position)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom_by(-1, event.position)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_move(event.relative)
	_view.accept_event()


# --- Drawing ---

func _draw_sheet() -> void:
	var middle := _view.size / 2.0
	if _sheet == Sheet.PLACE:
		_view.draw_rect(Rect2(Vector2.ZERO, _view.size), _minimap.backdrop)
		_minimap.paint(_view, middle, _focus, _zoom, true)
		return
	_view.draw_texture_rect(_painting, Rect2(middle - _focus * _zoom, PAPER * _zoom), false)
	for place in NAMES[_sheet]:
		var known: bool = place[3] != ""
		_write(place[0], middle + (place[2] - _focus) * _zoom, 30 if known else 24, UiKit.CREAM if known else UiKit.MUTED.lightened(0.5))
		_write(place[1], middle + (place[2] - _focus) * _zoom + Vector2(0, 26), 19, UiKit.GOLD if known else UiKit.MUTED.lightened(0.5))


func _write(text: String, at: Vector2, font_size: int, colour: Color) -> void:
	var font := _view.get_theme_default_font()
	var from := at - Vector2(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x / 2.0, 0)
	_view.draw_string_outline(font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 9, UiKit.INK)
	_view.draw_string(font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, colour)


## The hero: an arrow on the place, a hopping pin on the paintings.
func _draw_hero() -> void:
	var middle := _view.size / 2.0
	if _sheet == Sheet.PLACE:
		_minimap.draw_player(_hero_layer, middle + (_minimap.uv(_player.global_position) - _focus) * _zoom)
		return
	for place in NAMES[_sheet]:
		if place == _here():
			var tip: Vector2 = middle + (place[2] - _focus) * _zoom - Vector2(0, 40 + 5 * absf(sin(Time.get_ticks_msec() / 350.0)))
			for ring in [[17.0, UiKit.INK], [14.0, Color(0.9, 0.27, 0.22)]]:
				_hero_layer.draw_circle(tip - Vector2(0, 26), ring[0], ring[1])
				_hero_layer.draw_colored_polygon(PackedVector2Array([tip - Vector2(ring[0] * 0.8, 17), tip - Vector2(-ring[0] * 0.8, 17), tip + Vector2(0, ring[0] - 14)]), ring[1])
			_hero_layer.draw_circle(tip - Vector2(0, 26), 5.5, UiKit.CREAM)


## The name on this painting where the hero is.
func _here() -> Array:
	if _sheet == Sheet.CONTINENT and GameManager.zone == "ravenfall" and not _player.in_town():
		return NAMES[_sheet][1]
	for place in NAMES[_sheet]:
		if place[3] == Zones.ALL[GameManager.zone].get("inside", GameManager.zone) or _sheet == Sheet.WORLD:
			return place
	return []


func _build() -> void:
	_window = PanelContainer.new()
	_window.set_anchors_preset(Control.PRESET_CENTER)
	_window.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_window.grow_vertical = Control.GROW_DIRECTION_BOTH
	_window.custom_minimum_size = WINDOW
	_window.hide()
	add_child(_window)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	_window.add_child(box)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	box.add_child(head)
	for sheet in Sheet.values():
		var tab := _button(["", "Continent", "World"][sheet], _show.bind(sheet))
		tab.toggle_mode = true
		tab.custom_minimum_size.x = 170
		head.add_child(tab)
		_tabs.append(tab)
	var hint := UiKit.label("Wheel to zoom   ·   drag to move", 17, UiKit.MUTED, HORIZONTAL_ALIGNMENT_CENTER)
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(hint)
	head.add_child(_button("−", func() -> void: _zoom_by(-1, _view.size / 2.0)))
	head.add_child(_button("+", func() -> void: _zoom_by(1, _view.size / 2.0)))
	head.add_child(_button("Close  [M / Esc]", toggle))
	_view = Control.new()
	_view.clip_contents = true
	_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_view.draw.connect(_draw_sheet)
	_view.gui_input.connect(_on_view_input)
	_view.resized.connect(func() -> void: if _window.visible: _show(_sheet))
	box.add_child(_view)
	_hero_layer = Control.new()
	_hero_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hero_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hero_layer.draw.connect(_draw_hero)
	_view.add_child(_hero_layer)


func _button(text: String, action: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(52, 48)
	button.pressed.connect(action)
	return button
