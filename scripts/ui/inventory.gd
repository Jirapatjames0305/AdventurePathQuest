extends CanvasLayer
## The inventory (F2), a page over the whole screen: the hero with weapon and
## stats, everything in the bag as tiles, and the chosen item next to the
## equipped one. While it is open the hero can't move.

const TABS := [["All", ""], ["Weapons", "weapon"], ["Potions", "potion"], ["Materials", "material"]]
const SORTS := ["Kind", "Rarity", "Name", "Amount", "Price"]
const KINDS := {"weapon": "Weapon", "potion": "Potion", "material": "Material"}
const COLUMNS := 5
const TILE := Vector2(122, 142)
const STRIP := 32.0
const SIDE := 540.0

var _page: Control
var _coins: Label
var _count: Label
var _level: Label
var _weapon_slot: VBoxContainer
var _stats: VBoxContainer
var _hero: CharacterModel
var _job: Label
var _tab_buttons: Array[Button] = []
var _search: LineEdit
var _sort: OptionButton
var _grid: GridContainer
var _detail: VBoxContainer
var _tab := 0
var _chosen := ""
## What the big button does with the chosen item: [text, enabled, action].
var _main := []
## What the page shows; when it no longer matches, the page is filled again.
var _shown := 0


func _ready() -> void:
	layer = 25


func _exit_tree() -> void:
	if is_open():
		get_viewport().disable_3d = false


func _process(_delta: float) -> void:
	if not is_open():
		return
	var state := hash([GameManager.player_data.to_dict(), _with("store"), _with("smith"), _tab, _chosen, _search.text, _sort.selected])
	if state != _shown:
		_shown = state
		_refresh()


## Every key stays here, or Q would drink a potion.
func _unhandled_input(event: InputEvent) -> void:
	if not is_open() or not event is InputEventKey:
		return
	get_viewport().set_input_as_handled()
	if event.is_action_pressed("use_potion"):
		_show_tab(posmod(_tab - 1, TABS.size()))
	elif event.is_action_pressed("next_tab"):
		_show_tab((_tab + 1) % TABS.size())
	elif event.is_action_pressed("interact"):
		var item := PlayerData.find_item(_chosen)
		if item and item.type != "material":  # a whole pile is not sold by a slip of the finger
			_act()
	elif event.is_action_pressed("ui_cancel") or event.pressed and not event.echo and event.keycode == KEY_F2:
		toggle()


func is_open() -> bool:
	return _page != null


## Stays shut while another window or the chat holds the hero.
func toggle() -> void:
	if is_open():
		_page.queue_free()
		_page = null
	elif Player.input_locked:
		return
	else:
		_build()
	Player.input_locked = is_open()
	get_viewport().disable_3d = is_open()  # nothing of the world shows behind the page
	Sound.play("ui_open" if is_open() else "ui_close")


func _leave_for(window: Callable) -> void:
	toggle()
	window.call()


func _with(service: String) -> bool:
	return Npc.is_near(get_tree(), service)


func _show_tab(index: int) -> void:
	_tab = index
	_search.release_focus()


func _select(id: String) -> void:
	_chosen = id
	_search.release_focus()


func _act() -> void:
	if _main and _main[1]:
		_main[2].call()


# --- Filling ---

func _refresh() -> void:
	var data := GameManager.player_data
	var items := _listed()
	if not items.any(func(item: ItemData) -> bool: return item.id == _chosen):
		_chosen = items[0].id if items else ""
	_coins.text = UiKit.number(data.gold)
	_count.text = "%d kinds of items" % data.inventory.size()
	_level.text = "Lv. %d   ·   %s / %s EXP" % [data.level, UiKit.number(data.experience), UiKit.number(data.exp_to_next())]
	for i in _tab_buttons.size():
		_tab_buttons[i].set_pressed_no_signal(i == _tab)
	_clear(_grid)
	for item in items:
		_grid.add_child(_tile(item, item.id == _chosen))
	_job.text = CharacterModel.title(data.character_id, data.rank)
	if _hero.weapon != data.weapon_id() or _hero.rank != data.rank:
		_hero.rank = data.rank
		_hero.weapon = data.weapon_id()
		_hero.set_character(data.character_id)
	_clear(_weapon_slot)
	var weapon := data.equipped_weapon()
	if weapon:
		_weapon_slot.add_child(_tile(weapon, false))
		var name_plate := UiKit.label("Weapon", 16, UiKit.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
		name_plate.add_theme_stylebox_override("normal", UiKit.flat(Color(0.07, 0.098, 0.165, 0.8), [8, 8, 8, 8]))
		_weapon_slot.add_child(name_plate)
	var item := PlayerData.find_item(_chosen)
	_fill_stats(item)
	_fill_detail(item)


func _listed() -> Array[ItemData]:
	var found: Array[ItemData] = []
	var wanted := _search.text.strip_edges()
	for entry in GameManager.player_data.inventory.values():
		if TABS[_tab][1] in ["", entry.item.type] and (wanted == "" or entry.item.display_name.containsn(wanted)):
			found.append(entry.item)
	found.sort_custom(_before)
	return found


func _before(a: ItemData, b: ItemData) -> bool:
	var data := GameManager.player_data
	var kinds := KINDS.keys()
	var rarities := UiKit.RARITY_COLOURS.keys()
	match SORTS[_sort.selected]:
		"Rarity" when a.rarity != b.rarity:
			return rarities.find(a.rarity) > rarities.find(b.rarity)
		"Kind" when a.type != b.type:
			return kinds.find(a.type) < kinds.find(b.type)
		"Amount" when data.item_qty(a.id) != data.item_qty(b.id):
			return data.item_qty(a.id) > data.item_qty(b.id)
		"Kind", "Price" when a.price != b.price:
			return a.price > b.price
	return a.display_name < b.display_name


## ATK that `item` would give over the weapon in hand; 0 for anything else.
func _gain(item: ItemData) -> int:
	var data := GameManager.player_data
	if not item or not data.can_wear(item):
		return 0
	var weapon := data.equipped_weapon()
	return _attack(item) - (_attack(weapon) if weapon else 0)


func _attack(weapon: ItemData) -> int:
	return weapon.value + GameManager.player_data.upgrade_bonus(weapon)


func _fill_stats(item: ItemData) -> void:
	var data := GameManager.player_data
	var gain := _gain(item)
	_clear(_stats)
	var power := HBoxContainer.new()
	power.add_theme_constant_override("separation", 12)
	power.add_child(UiKit.label("Power", 20, UiKit.GOLD))
	power.add_child(UiKit.label(UiKit.number(data.attack_power()), 34))
	power.add_child(_change(gain, 20))
	_stats.add_child(power)
	_stats.add_child(HSeparator.new())
	var columns := GridContainer.new()
	columns.columns = 2
	columns.add_theme_constant_override("h_separation", 32)
	columns.add_theme_constant_override("v_separation", 8)
	_stats.add_child(columns)
	columns.add_child(_line("HP", "%s / %s" % [UiKit.number(data.hp), UiKit.number(data.max_hp)]))
	columns.add_child(_line("Own power", UiKit.number(data.power)))
	columns.add_child(_line("Hit damage", UiKit.number(_hit_with(data.equipped_weapon())), _hit_change(item)))
	columns.add_child(_line("Speed", UiKit.number(data.speed)))


## Damage of a normal hit with this weapon, or with none.
func _hit_with(weapon: ItemData) -> int:
	var power := GameManager.player_data.power + (_attack(weapon) if weapon else 0)
	return roundi(maxi(1, roundi(power * PlayerData.DAMAGE_FACTOR)) * (weapon.pace if weapon else 1.0))


func _hit_change(item: ItemData) -> int:
	var data := GameManager.player_data
	return _hit_with(item) - _hit_with(data.equipped_weapon()) if item and data.can_wear(item) else 0


func _fill_detail(item: ItemData) -> void:
	_clear(_detail)
	_main = []
	if not item:
		_detail.add_child(UiKit.label("Nothing here yet." if _search.text == "" else "Nothing by that name.", 22, UiKit.MUTED, HORIZONTAL_ALIGNMENT_CENTER))
		return
	_detail.add_child(_head(item))
	var body := VBoxContainer.new()
	body.add_theme_constant_override("separation", 12)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var margin := MarginContainer.new()
	margin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for side in ["left", "right", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 22)
	margin.add_theme_constant_override("margin_top", 8)
	margin.add_child(body)
	_detail.add_child(margin)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	match item.type:
		"weapon": _fill_weapon(item, body, buttons)
		"potion": _fill_potion(item, body)
		"material": _fill_material(item, body)
	body.add_child(HSeparator.new())
	var words := UiKit.label(item.description, 18, UiKit.MUTED)
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(words)
	var button := _button(_main[0], _act)
	button.theme_type_variation = "PrimaryButton"
	button.disabled = not _main[1]
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.add_child(button)
	body.add_child(buttons)


func _fill_weapon(item: ItemData, body: VBoxContainer, buttons: HBoxContainer) -> void:
	var data := GameManager.player_data
	var done: int = data.upgrades.get(item.id, 0)
	var equipped := item == data.equipped_weapon()
	if item.job != "beginner":
		body.add_child(_line("Upgrade level", "%d / %d" % [done, ShopManager.UPGRADES.size()]))
	var bar := ProgressBar.new()
	bar.max_value = ShopManager.UPGRADES.size()
	bar.value = done
	bar.show_percentage = false
	bar.custom_minimum_size.y = 10
	var fill := StyleBoxFlat.new()
	fill.bg_color = UiKit.GOLD
	fill.set_corner_radius_all(5)
	bar.add_theme_stylebox_override("fill", fill)
	bar.visible = item.job != "beginner"
	body.add_child(bar)
	body.add_child(_title("Stats", "" if equipped else "compared with your weapon"))
	var gain := _gain(item)
	body.add_child(_line("ATK", "+%d" % _attack(item), gain))
	body.add_child(_line("Power with it", UiKit.number(data.attack_power() + gain), gain))
	body.add_child(_line("Hit damage", UiKit.number(_hit_with(item)), _hit_change(item)))
	if item.kind:
		body.add_child(_line("Kind", ItemData.KINDS[item.kind].name))
	body.add_child(_line("One swing takes", "%.2f s" % (data.swing_time() / data.pace() * item.pace)))
	_main = ["Equipped" if equipped else "Equip" if data.can_wear(item) else "Needs Lv. %d" % item.level if item.job == data.character_id else "Only for %s" % CharacterModel.a_name(item.job), not equipped and data.can_wear(item), GameManager.act.bind("equip", item.id)]
	var cost := ShopManager.next_upgrade()
	if not equipped or cost.is_empty():
		return
	body.add_child(_title("Next upgrade", "ATK +%d" % ShopManager.UPGRADE_ATK[item.rarity]))
	body.add_child(_need("Gold", data.gold, cost.gold))
	for id: String in cost.items:
		body.add_child(_need(PlayerData.find_item(id).display_name, data.item_qty(id), cost.items[id]))
	var upgrade := _button("Upgrade" if _with("smith") else "Upgrade at the smith", GameManager.act.bind("upgrade"))
	upgrade.disabled = not (_with("smith") and ShopManager.can_upgrade())
	upgrade.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.add_child(upgrade)


func _fill_potion(item: ItemData, body: VBoxContainer) -> void:
	var data := GameManager.player_data
	var healed := mini(item.value, data.max_hp - data.hp)
	body.add_child(_title("Effect", ""))
	body.add_child(_line("Restores", "%s HP" % UiKit.number(item.value)))
	body.add_child(_line("Your HP after it", "%s / %s" % [UiKit.number(data.hp + healed), UiKit.number(data.max_hp)], healed))
	body.add_child(_line("In the bag", "×%d" % data.item_qty(item.id)))
	_main = ["Use" if healed > 0 else "HP is full", healed > 0, GameManager.act.bind("drink", item.id)]


func _fill_material(item: ItemData, body: VBoxContainer) -> void:
	var gold: int = ShopManager.offers(item.id)[item.id]
	body.add_child(_title("Worth", ""))
	body.add_child(_line("In the bag", "×%d" % GameManager.player_data.item_qty(item.id)))
	body.add_child(_line("One sells for", "%s gold" % UiKit.number(item.price)))
	body.add_child(_line("All together", "%s gold" % UiKit.number(gold)))
	var uses: Array[int] = []
	for i in ShopManager.UPGRADES.size():
		if ShopManager.UPGRADES[i].items.has(item.id):
			uses.append(i)
	var forged := ShopManager.get_stock("smith").filter(func(weapon: ItemData) -> bool: return weapon.materials.has(item.id))
	if uses or forged:
		body.add_child(_title("The smith needs it", ""))
	for weapon: ItemData in forged:
		body.add_child(_line(weapon.display_name, "×%d" % weapon.materials[item.id]))
	for i in uses:
		body.add_child(_line("Weapon to +%d" % (i + 1), "×%d" % ShopManager.UPGRADES[i].items[item.id]))
	_main = ["Sell all for %s gold" % UiKit.number(gold) if _with("store") else "Sell at the General Store", _with("store"), GameManager.act.bind("sell", item.id)]


# --- Pieces ---

## The coloured top of the detail card.
func _head(item: ItemData) -> Control:
	var head := UiKit.card(UiKit.RARITY_COLOURS[item.rarity], Vector2(SIDE - 2, 230), Vector2(0.74, 0.5))
	var picture := UiKit.picture(item.icon(), 190)
	picture.position = Vector2(SIDE - 232, 20)
	head.add_child(picture)
	var box := VBoxContainer.new()
	box.position = Vector2(24, 24)
	box.size.x = 290
	head.add_child(box)
	var data := GameManager.player_data
	box.add_child(UiKit.label(KINDS[item.type] + "   ·   " + item.rarity.capitalize() + ("   ·   equipped" if item == data.equipped_weapon() else ""), 18, UiKit.CREAM))
	var title := UiKit.label(data.item_name(item), 32, Color.WHITE)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(title)
	return head


func _tile(item: ItemData, chosen: bool) -> Button:
	var data := GameManager.player_data
	var tile := Button.new()
	tile.name = item.id
	tile.custom_minimum_size = TILE
	tile.focus_mode = Control.FOCUS_NONE
	tile.tooltip_text = data.item_name(item)
	for state in ["normal", "hover", "pressed"]:
		tile.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	tile.pressed.connect(_select.bind(item.id))
	var card := UiKit.card(UiKit.RARITY_COLOURS[item.rarity], TILE)
	tile.add_child(card)
	var picture := UiKit.picture(item.icon(), 94)
	picture.position = Vector2((TILE.x - 94) / 2.0, 10)
	tile.add_child(picture)
	var strip := Panel.new()
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.position = Vector2(0, TILE.y - STRIP)
	strip.size = Vector2(TILE.x, STRIP)
	strip.add_theme_stylebox_override("panel", UiKit.flat(UiKit.CREAM, [0, 0, 10, 10]))
	tile.add_child(strip)
	var words := UiKit.label("ATK +%d" % _attack(item) if item.type == "weapon" else "×%s" % UiKit.number(data.item_qty(item.id)), 18, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	words.set_anchors_preset(Control.PRESET_FULL_RECT)
	strip.add_child(words)
	if item == data.equipped_weapon():
		var tag := UiKit.label(" Equipped ", 14, UiKit.INK)
		tag.add_theme_stylebox_override("normal", UiKit.flat(UiKit.GOLD, [10, 0, 8, 0]))
		tile.add_child(tag)
	if data.upgrades.has(item.id):
		var plus := UiKit.label("+%d" % data.upgrades[item.id], 20, Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT)
		plus.add_theme_constant_override("outline_size", 6)
		plus.position = Vector2(TILE.x - 48, TILE.y - STRIP - 30)
		plus.size.x = 40
		tile.add_child(plus)
	if chosen:
		var frame := Panel.new()
		var line := UiKit.flat(Color(0, 0, 0, 0), [13, 13, 13, 13])
		line.border_color = UiKit.CREAM
		line.set_border_width_all(3)
		frame.add_theme_stylebox_override("panel", line)
		frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
		frame.position = Vector2(-5, -5)
		frame.size = TILE + Vector2(10, 10)
		tile.add_child(frame)
	return tile


func _button(text: String, on_press: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size.y = 50
	button.add_theme_font_size_override("font_size", 20)
	button.pressed.connect(on_press)
	return button


## "HP ........ 210 / 340  ▲ 20"
func _line(text: String, value: String, change := 0) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var label := UiKit.label(text, 18, UiKit.MUTED)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(label)
	line.add_child(UiKit.label(value, 18))
	if change != 0:
		line.add_child(_change(change, 16))
	return line


func _change(change: int, font_size: int) -> Label:
	return UiKit.label("" if change == 0 else "%s %d" % ["▲" if change > 0 else "▼", absi(change)], font_size, UiKit.BETTER if change > 0 else UiKit.WORSE)


## What an upgrade costs, red while there is too little of it.
func _need(text: String, have: int, need: int) -> HBoxContainer:
	var line := _line(text, "%s / %s" % [UiKit.number(have), UiKit.number(need)])
	line.get_child(1).add_theme_color_override("font_color", UiKit.BETTER if have >= need else UiKit.WORSE)
	return line


func _title(text: String, note: String) -> PanelContainer:
	var plate := PanelContainer.new()
	var box := UiKit.flat(Color(1, 1, 1, 0.06), [6, 6, 6, 6])
	box.set_content_margin_all(6)
	box.content_margin_left = 12
	box.content_margin_right = 12
	plate.add_theme_stylebox_override("panel", box)
	var line := HBoxContainer.new()
	plate.add_child(line)
	var label := UiKit.label(text, 18, UiKit.GOLD)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(label)
	line.add_child(UiKit.label(note, 16, UiKit.MUTED))
	return plate


func _clear(box: Node) -> void:
	for child in box.get_children():
		child.free()


# --- The page ---

func _build() -> void:
	_tab = 0
	_shown = 0
	_tab_buttons = []
	_page = Control.new()
	_page.set_anchors_preset(Control.PRESET_FULL_RECT)
	_page.theme = Theme.new()
	_page.theme.set_constant("outline_size", "Label", 0)  # nothing bright lies behind the words here
	add_child(_page)
	var sky := ColorRect.new()
	sky.set_anchors_preset(Control.PRESET_FULL_RECT)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://shaders/moonlit.gdshader")
	sky.material = paint
	sky.resized.connect(func() -> void: paint.set_shader_parameter("size", sky.size))
	_page.add_child(sky)
	var margin := MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 40)
	for side in ["top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 22)
	_page.add_child(margin)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 16)
	margin.add_child(rows)
	rows.add_child(_build_header())
	var panes := HBoxContainer.new()
	panes.add_theme_constant_override("separation", 22)
	panes.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rows.add_child(panes)
	panes.add_child(_build_hero())
	panes.add_child(_build_bag())
	var card := PanelContainer.new()
	var glass: StyleBoxFlat = card.get_theme_stylebox("panel").duplicate()
	glass.set_content_margin_all(1)
	card.add_theme_stylebox_override("panel", glass)
	card.custom_minimum_size.x = SIDE
	panes.add_child(card)
	_detail = VBoxContainer.new()
	card.add_child(_detail)
	var hints := HBoxContainer.new()
	hints.alignment = BoxContainer.ALIGNMENT_END
	hints.add_theme_constant_override("separation", 10)
	rows.add_child(hints)
	for hint in [["Q", ""], ["E", "Tabs"], ["F", "Equip / Use"], ["Esc", "Close"]]:
		hints.add_child(UiKit.key_cap(hint[0], 16))
		if hint[1] != "":
			hints.add_child(UiKit.label(hint[1] + "   ", 16))


func _build_header() -> HBoxContainer:
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 16)
	header.add_child(UiKit.label("Inventory", 34))
	_count = UiKit.label("", 18, UiKit.MUTED)
	_count.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_count.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	header.add_child(_count)
	var window := get_node_or_null("../StallWindow")
	var stall: String = window.offer_of(get_tree().get_first_node_in_group("player")) if window else ""
	if stall:
		header.add_child(_button("Search stalls", _leave_for.bind(window.open_search)))
		header.add_child(_button(stall, _leave_for.bind(window.open_own)))
	var purse := PanelContainer.new()
	var pill := UiKit.flat(Color(0.05, 0.07, 0.12, 0.85), [24, 24, 24, 24])
	pill.content_margin_left = 14
	pill.content_margin_right = 20
	purse.add_theme_stylebox_override("panel", pill)
	header.add_child(purse)
	var row := HBoxContainer.new()
	purse.add_child(row)
	row.add_child(UiKit.picture(preload("res://assets/icons/items/gold.png"), 38))
	_coins = UiKit.label("", 22)
	row.add_child(_coins)
	var close := _button("✕", toggle)
	close.theme_type_variation = "PrimaryButton"
	close.custom_minimum_size = Vector2(50, 50)
	header.add_child(close)
	return header


## The hero before the moon, the weapon beside them and the stats below.
func _build_hero() -> VBoxContainer:
	var data := GameManager.player_data
	var pane := VBoxContainer.new()
	pane.custom_minimum_size.x = SIDE
	_job = UiKit.label("", 36)
	pane.add_child(_job)
	_level = UiKit.label("", 18, UiKit.CREAM)
	pane.add_child(_level)
	var stage := SubViewportContainer.new()
	stage.stretch = true
	stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pane.add_child(stage)
	var view := SubViewport.new()
	view.own_world_3d = true
	view.transparent_bg = true
	view.msaa_3d = Viewport.MSAA_4X
	stage.add_child(view)
	_hero = CharacterModel.new()
	_hero.character_id = data.character_id
	_hero.look = data.look
	_hero.rank = data.rank
	_hero.weapon = data.weapon_id()
	_hero.rotation.y = 0.35
	view.add_child(_hero)
	var camera := Camera3D.new()
	camera.fov = 24.0
	view.add_child(camera)
	camera.look_at_from_position(Vector3(0, 1.35, 6.8), Vector3(0, 1.04, 0))
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.95, 0.85)
	sun.rotation_degrees = Vector3(-35, 35, 0)
	view.add_child(sun)
	var air := WorldEnvironment.new()
	air.environment = Environment.new()
	air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.environment.ambient_light_color = Color(0.72, 0.78, 0.95)
	air.environment.ambient_light_energy = 0.8
	view.add_child(air)
	_weapon_slot = VBoxContainer.new()
	_weapon_slot.position = Vector2(0, 150)
	stage.add_child(_weapon_slot)
	var plate := PanelContainer.new()
	pane.add_child(plate)
	_stats = VBoxContainer.new()
	_stats.add_theme_constant_override("separation", 8)
	plate.add_child(_stats)
	return pane


func _build_bag() -> PanelContainer:
	var pane := PanelContainer.new()
	pane.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	pane.add_child(box)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 8)
	box.add_child(tabs)
	for i in TABS.size():
		var tab := _button(TABS[i][0], _show_tab.bind(i))
		tab.toggle_mode = true
		tab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tabs.add_child(tab)
		_tab_buttons.append(tab)
	var tools := HBoxContainer.new()
	tools.add_theme_constant_override("separation", 8)
	box.add_child(tools)
	_search = LineEdit.new()
	_search.placeholder_text = "Search by name"
	_search.add_theme_font_size_override("font_size", 18)
	_search.custom_minimum_size.y = 46
	_search.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tools.add_child(_search)
	_sort = OptionButton.new()
	_sort.focus_mode = Control.FOCUS_NONE
	_sort.custom_minimum_size.x = 190
	_sort.add_theme_font_size_override("font_size", 18)
	for sort in SORTS:
		_sort.add_item("Sort: " + sort)
	tools.add_child(_sort)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	var room := MarginContainer.new()  # for the frame round the chosen tile
	for side in ["left", "top", "bottom", "right"]:
		room.add_theme_constant_override("margin_" + side, 6)
	scroll.add_child(room)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 12)
	room.add_child(_grid)
	return pane
