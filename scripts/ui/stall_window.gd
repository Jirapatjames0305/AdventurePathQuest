extends CanvasLayer
## The windows of players' stalls, see Stalls: putting goods out, buying at
## someone's stall, one's own open stall with what it has sold, what it brought
## once it is closed, and the search through all stalls on the plaza.
## While one is open the hero can't move; F or Esc closes it.

enum Show { NOTHING, SET_UP, STALL, OWN, REPORT, SEARCH }

const SIZE := Vector2(900, 430)
const FOUND_SHOWN := 40

var _show := Show.NOTHING
var _place := -1  # of the stall one buys at
var _report := {}
## Setting up: item id -> [SpinBox how many, SpinBox price]
var _offers := {}
## Buying: item id -> how many
var _wanted := {}
## What the window shows; when it no longer matches, it is filled again.
var _shown := 0

var _window: PanelContainer
var _title: Label
var _purse: HBoxContainer
var _field: LineEdit
var _list: VBoxContainer
var _note: Label
var _buttons: HBoxContainer


func _ready() -> void:
	layer = 22
	_build()
	if GameManager.player_data.is_selling():  # logged in while the stall is open
		_open(Show.OWN)


func _process(_delta: float) -> void:
	if Net.stall_report and (_show == Show.OWN or not Player.input_locked):
		_report = Net.stall_report
		Net.stall_report = {}
		_open(Show.REPORT)
	var selling := GameManager.player_data.is_selling()
	if _show == Show.SET_UP and selling:
		_open(Show.OWN)
	elif _show == Show.OWN and not selling or _show == Show.STALL and not Net.stalls.has(_place):
		close()
	elif _show == Show.SET_UP:
		_count_up()
	elif _show != Show.NOTHING:
		var state := hash([_show, _place, Net.stalls, GameManager.player_data.to_dict(), _minutes_left(), _field.text])
		if state != _shown:
			_shown = state
			_fill()


## Every key stays here while a window is open, or Q and E would cast skills.
func _unhandled_input(event: InputEvent) -> void:
	if _show == Show.NOTHING or not event is InputEventKey:
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("interact") or event.is_action_pressed("ui_cancel"):
		close()


## What the hero can do here: "" off the plaza or offline.
static func offer_of(hero: Node3D) -> String:
	if not Net.online or not Stalls.on_plaza(GameManager.zone, hero.global_position):
		return ""
	return "Your stall" if GameManager.player_data.is_selling() else "Open a stall"


func open_own() -> void:
	_open(Show.OWN if GameManager.player_data.is_selling() else Show.SET_UP)


func open_search() -> void:
	_field.clear()
	_open(Show.SEARCH)


func open_stall(place: int) -> void:
	_place = place
	_wanted = {}
	_open(Show.STALL)


func close() -> void:
	_show = Show.NOTHING
	_window.hide()
	Player.input_locked = false
	Sound.play("ui_close")


func _open(what: Show) -> void:
	_show = what
	_shown = 0
	Player.input_locked = true
	_field.visible = what in [Show.SET_UP, Show.SEARCH]
	_field.placeholder_text = "Search all stalls by name" if what == Show.SEARCH else "Words on your sign (or leave it empty)"
	_field.max_length = Stalls.SIGN_LENGTH
	if what == Show.SET_UP:
		_field.clear()
		_fill()
	_window.show()
	Sound.play("ui_open")


# --- Filling ---

func _fill() -> void:
	for box in [_list, _buttons, _purse]:
		for child in box.get_children():
			child.free()
	_note.text = ""
	_purse.add_child(UiKit.gold_chip(UiKit.number(GameManager.player_data.gold)))
	match _show:
		Show.SET_UP: _fill_set_up()
		Show.STALL: _fill_stall()
		Show.OWN: _fill_own()
		Show.REPORT: _fill_report()
		Show.SEARCH: _fill_search()
	_add_button("Back  [F / Esc]" if _show == Show.OWN else "Close  [F / Esc]", close)


func _fill_set_up() -> void:
	_title.text = "Open a stall"
	_offers = {}
	var data := GameManager.player_data
	var items := data.inventory.values().map(func(entry: Dictionary) -> ItemData: return entry.item).filter(func(item: ItemData) -> bool: return Stalls.may_offer(data, item))
	items.sort_custom(func(a: ItemData, b: ItemData) -> bool: return a.price > b.price)
	for item: ItemData in items:
		var owned := data.item_qty(item.id)
		var row := _row(item, data.item_name(item), ["You have %d" % owned, _usual(item)])
		var count := _number(0, owned, 0)
		var price := _number(1, Stalls.max_price(item), item.price)
		for part in [UiKit.label("Sell", 18, UiKit.MUTED), count, UiKit.label("for", 18, UiKit.MUTED), price, UiKit.label("gold each", 18, UiKit.MUTED)]:
			row.add_child(part)
		_offers[item.id] = [count, price]
	if items.is_empty():
		_say("You have nothing to sell. The weapon in your hand and first weapons can't be sold.")
	var button := _add_button("Open the stall", _put_out)
	button.theme_type_variation = "PrimaryButton"


## [item id, how many, price of one] of everything chosen.
func _chosen() -> Array:
	return _offers.keys().filter(func(id: String) -> bool: return _offers[id][0].value > 0).map(
		func(id: String) -> Array: return [id, int(_offers[id][0].value), int(_offers[id][1].value)])


func _count_up() -> void:
	var total := 0
	var chosen := _chosen()
	for offer in chosen:
		total += Stalls.income(offer[1] * offer[2])
	_note.text = "%d of %d kinds   ·   you get %s gold if all is sold, after %d%% tax" % [chosen.size(), Stalls.KINDS, UiKit.number(total), Stalls.TAX_PERCENT]
	_note.add_theme_color_override("font_color", UiKit.WORSE if chosen.size() > Stalls.KINDS else UiKit.MUTED)
	var problem := GameManager.player_data.level < PlayerData.JOB_LEVEL
	if problem:
		_note.text = "You can open a stall from Lv. %d on" % PlayerData.JOB_LEVEL
	(_buttons.get_child(0) as Button).disabled = problem or chosen.is_empty() or chosen.size() > Stalls.KINDS


func _put_out() -> void:
	Net.open_stall(_field.text, _chosen())


func _fill_stall() -> void:
	var stall: Dictionary = Net.stalls[_place]
	var data := GameManager.player_data
	_title.text = "%s's stall" % stall.name
	for id in stall.goods:
		var ware: Dictionary = stall.goods[id]
		var item := PlayerData.find_item(id)
		var can_use := item.type != "weapon" or data.can_wear(item) and not data.has_item(id)
		var details := [UiKit.gold_chip(UiKit.number(ware.price), data.gold >= ware.price), "%d left" % ware.qty, _usual(item)]
		if not can_use:
			details = [details[0], "You have one already" if data.has_item(id) else "Only for %s from Lv. %d on" % [CharacterModel.a_name(item.job), item.level]]
		var row := _row(item, _name_of(item, ware.plus), details)
		var most: int = clampi(data.gold / ware.price, 1, ware.qty)
		var count := _number(1, most, _wanted.get(id, 1))
		count.visible = most > 1
		row.add_child(count)
		var buy := _button("", func() -> void:
			Net.buy_from_stall(_place, id, int(count.value), ware.price))
		buy.theme_type_variation = "PrimaryButton"
		buy.custom_minimum_size.x = 190
		buy.disabled = not can_use or data.gold < ware.price
		var show_total := func(value: float) -> void:
			_wanted[id] = int(value)
			buy.text = "Buy for %s" % UiKit.number(int(value) * ware.price)
		count.value_changed.connect(show_total)
		show_total.call(count.value)
		row.add_child(buy)
	_note.text = stall.sign
	_add_button("Search all stalls", open_search)


func _fill_own() -> void:
	var stall := GameManager.player_data.stall
	_title.text = "Your stall"
	for id in stall.goods:
		var item := PlayerData.find_item(id)
		_row(item, _name_of(item, stall.goods[id].plus), [UiKit.gold_chip(UiKit.number(stall.goods[id].price)), "%d left" % stall.goods[id].qty])
	_fill_sold(stall)
	_note.text = "Open for another %d h %02d min. It stays open when you leave the game." % [_minutes_left() / 60, _minutes_left() % 60]
	_add_button("Close the stall", Net.close_stall)


func _fill_report() -> void:
	_title.text = "Your stall has closed"
	_fill_sold(_report)
	_note.text = "What was not sold is back in your bag."


func _fill_sold(stall: Dictionary) -> void:
	_say("Sold for %s gold after tax" % UiKit.number(stall.earned) if stall.sold else "Nothing sold", UiKit.GOLD)
	for i in range(stall.sold.size() - 1, -1, -1):
		var sale: Array = stall.sold[i]
		_say("%s bought %d × %s   +%s gold" % [sale[0], sale[2], PlayerData.find_item(sale[1]).display_name, UiKit.number(sale[3])])


## Cheapest first.
func _fill_search() -> void:
	_title.text = "Stalls on the plaza"
	var found := []  # [price, place, item, goods]
	for place in Net.stalls:
		for id in Net.stalls[place].goods:
			var item := PlayerData.find_item(id)
			if _field.text.strip_edges() == "" or item.display_name.containsn(_field.text.strip_edges()):
				found.append([Net.stalls[place].goods[id].price, place, item, Net.stalls[place].goods[id]])
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for entry in found.slice(0, FOUND_SHOWN):
		var row := _row(entry[2], _name_of(entry[2], entry[3].plus), [UiKit.gold_chip(UiKit.number(entry[0])), "%d left" % entry[3].qty, "%s's stall" % Net.stalls[entry[1]].name])
		row.add_child(_button("Show me", _seek.bind(entry[1])))
	if found.is_empty():
		_say("No stall has that." if Net.stalls else "No stall is open right now.")
	elif found.size() > FOUND_SHOWN:
		_note.text = "The %d cheapest of %d. Type a name to find more." % [FOUND_SHOWN, found.size()]


func _seek(place: int) -> void:
	close()
	get_tree().call_group("player_stalls", "seek", place)


func _minutes_left() -> int:
	return maxi(0, ceili((GameManager.player_data.stall.get("until", 0) - Time.get_unix_time_from_system()) / 60.0))


static func _name_of(item: ItemData, plus: int) -> String:
	return item.display_name + (" +%d" % plus if plus > 0 else "")


## The price to compare with.
static func _usual(item: ItemData) -> String:
	match item.type:
		"material": return "the store pays %s" % UiKit.number(item.price)
		"weapon": return "the smith takes %s and materials" % UiKit.number(item.price)
	return "shop price %s" % UiKit.number(item.price)


# --- Pieces ---

## A line with an item; returns the box that takes what belongs at its right end.
func _row(item: ItemData, title: String, details: Array) -> HBoxContainer:
	var plate := UiKit.row(UiKit.item_card(item, 52), title, details)
	_list.add_child(plate)
	return plate.get_child(0)


func _say(text: String, colour := UiKit.MUTED) -> void:
	_list.add_child(UiKit.label(text, 18, colour))


func _number(least: int, most: int, value: int) -> SpinBox:
	var box := SpinBox.new()
	box.min_value = least
	box.max_value = most
	box.value = value
	box.select_all_on_focus = true
	box.update_on_text_changed = true
	box.custom_minimum_size.x = 120
	box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return box


func _button(text: String, on_press: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size.y = 48
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.add_theme_font_size_override("font_size", 20)
	button.pressed.connect(on_press)
	return button


func _add_button(text: String, on_press: Callable) -> Button:
	var button := _button(text, on_press)
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_buttons.add_child(button)
	return button


func _build() -> void:
	_window = PanelContainer.new()
	_window.set_anchors_preset(Control.PRESET_CENTER)
	_window.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_window.grow_vertical = Control.GROW_DIRECTION_BOTH
	_window.hide()
	add_child(_window)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	_window.add_child(box)
	var head := HBoxContainer.new()
	box.add_child(head)
	_title = UiKit.label("", 32)
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(_title)
	_purse = HBoxContainer.new()
	head.add_child(_purse)
	_field = LineEdit.new()
	_field.add_theme_font_size_override("font_size", 18)
	_field.custom_minimum_size.y = 46
	box.add_child(_field)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = SIZE
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 8)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_list)
	_note = UiKit.label("", 18, UiKit.MUTED, HORIZONTAL_ALIGNMENT_CENTER)
	box.add_child(_note)
	_buttons = HBoxContainer.new()
	_buttons.add_theme_constant_override("separation", 12)
	box.add_child(_buttons)
