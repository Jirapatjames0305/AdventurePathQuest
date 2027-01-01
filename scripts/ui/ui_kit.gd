class_name UiKit
## Pieces that the windows of the game share: coloured cards, icons, key caps
## and the rows of shops and quests. The rest of the look is the theme.

const CREAM := Color(0.945, 0.918, 0.843)
const INK := Color(0.11, 0.13, 0.2)
const TEXT := Color(0.955, 0.945, 0.91)
const MUTED := Color(0.66, 0.7, 0.79)
const GOLD := Color(0.93, 0.77, 0.46)
const BETTER := Color(0.55, 0.85, 0.5)
const WORSE := Color(0.95, 0.5, 0.45)
## From the least to the best.
const RARITY_COLOURS := {"common": Color(0.42, 0.5, 0.47), "rare": Color(0.27, 0.47, 0.76), "epic": Color(0.54, 0.38, 0.78), "legendary": Color(0.88, 0.62, 0.25)}
const JOB_COLOURS := {"beginner": Color(0.6, 0.5, 0.36), "knight": Color(0.3, 0.47, 0.76), "mage": Color(0.52, 0.38, 0.76), "rogue": Color(0.24, 0.5, 0.5),
	"barbarian": Color(0.76, 0.42, 0.28), "archer": Color(0.36, 0.56, 0.3)}

static var _cards := {}


static func icon(name: String) -> Texture2D:
	return load("res://assets/icons/ui/%s.svg" % name)


static func skill_icon(id: String) -> Texture2D:
	return load("res://assets/icons/skills/%s.svg" % id)


## A picture `side` pixels wide and high.
static func picture(texture: Texture2D, side: int, colour := Color.WHITE) -> TextureRect:
	var box := TextureRect.new()
	box.texture = texture
	box.modulate = colour
	box.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	box.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	box.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	box.custom_minimum_size = Vector2(side, side)
	box.size = Vector2(side, side)
	box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box


## A coloured card. Those of one colour and size share a material.
static func card(colour: Color, size: Vector2, glow := Vector2(0.5, 0.42)) -> ColorRect:
	var key := [colour, size]
	if not _cards.has(key):
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://shaders/item_card.gdshader")
		paint.set_shader_parameter("colour", colour)
		paint.set_shader_parameter("size", size)
		paint.set_shader_parameter("glow", glow)
		_cards[key] = paint
	var box := ColorRect.new()
	box.material = _cards[key]
	box.custom_minimum_size = size
	box.size = size
	box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return box


## A card with a picture in the middle.
static func picture_card(texture: Texture2D, colour: Color, side: int) -> ColorRect:
	var box := card(colour, Vector2(side, side))
	var inside := picture(texture, roundi(side * 0.8))
	inside.position = Vector2.ONE * side * 0.1
	box.add_child(inside)
	return box


static func skill_card(id: String, job: String, side: int) -> ColorRect:
	return picture_card(skill_icon(id), JOB_COLOURS[job], side)


## Corners: top left, top right, bottom right, bottom left.
static func flat(colour: Color, corners: Array) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = colour
	box.corner_radius_top_left = corners[0]
	box.corner_radius_top_right = corners[1]
	box.corner_radius_bottom_right = corners[2]
	box.corner_radius_bottom_left = corners[3]
	return box


static func label(text: String, font_size: int, colour := TEXT, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var words := Label.new()
	words.text = text
	words.horizontal_alignment = align
	words.add_theme_font_size_override("font_size", font_size)
	words.add_theme_color_override("font_color", colour)
	return words


static func key_cap(key: String, font_size: int) -> Label:
	var cap := label(key, font_size, INK, HORIZONTAL_ALIGNMENT_CENTER)
	var box := flat(CREAM, [5, 5, 5, 5])
	box.content_margin_left = font_size * 0.45
	box.content_margin_right = font_size * 0.45
	cap.add_theme_stylebox_override("normal", box)
	cap.add_theme_constant_override("outline_size", 0)
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return cap


## A small picture with words behind it: a price, or what the hero has.
static func chip(texture: Texture2D, text: String, colour := TEXT, tint := Color.WHITE) -> HBoxContainer:
	var box := HBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	box.add_child(picture(texture, 26, tint))
	box.add_child(label(text, 18, colour))
	return box


static func gold_chip(text: String, enough := true) -> HBoxContainer:
	return chip(preload("res://assets/icons/items/gold.png"), text, TEXT if enough else WORSE)


## 12400 -> "12,400"
static func number(value: int) -> String:
	var text := str(value)
	for at in range(text.length() - 3, 0, -3):
		text = text.insert(at, ",")
	return text


## One line of a shop or quest board: a card (or null), a title, words or chips
## below it, and the button, unless `action` is "".
static func row(picture_box: Control, title: String, details: Array, action := "", enabled := false, on_press := Callable()) -> PanelContainer:
	var plate := PanelContainer.new()
	var back := flat(Color(1, 1, 1, 0.045), [12, 12, 12, 12])
	back.set_content_margin_all(8)
	back.content_margin_left = 12
	back.content_margin_right = 12
	plate.add_theme_stylebox_override("panel", back)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 16)
	plate.add_child(line)
	if picture_box:
		line.add_child(picture_box)
	var middle := VBoxContainer.new()
	middle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	middle.alignment = BoxContainer.ALIGNMENT_CENTER
	middle.add_theme_constant_override("separation", 2)
	middle.add_child(label(title, 22))
	var below := HBoxContainer.new()
	below.add_theme_constant_override("separation", 18)
	middle.add_child(below)
	for detail in details:
		below.add_child(detail if detail is Control else label(detail, 18, MUTED))
	line.add_child(middle)
	if action == "":
		return plate
	var button := Button.new()
	button.text = action
	button.theme_type_variation = "PrimaryButton"
	button.custom_minimum_size = Vector2(150, 48)
	button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	button.add_theme_font_size_override("font_size", 20)
	button.focus_mode = Control.FOCUS_NONE
	button.disabled = not enabled
	button.pressed.connect(on_press)
	line.add_child(button)
	return plate


static func item_card(item: ItemData, side := 60) -> ColorRect:
	return picture_card(item.icon(), RARITY_COLOURS[item.rarity], side)


## What a shop says about an item: its use, its price and what else it takes.
static func offer(item: ItemData) -> Array:
	var data := GameManager.player_data
	var details := [item.effect_text(data.upgrade_bonus(item))]
	if item.level > data.level:
		return details + ["Needs Lv. %d" % item.level]
	if item.materials and data.has_item(item.id):
		return details
	details.append(gold_chip(number(item.price), data.gold >= item.price))
	if item.type == "potion" and data.has_item(item.id):
		details.append("You have %d" % data.item_qty(item.id))
	return details + material_chips(item.materials)


## What the smith needs and how much of it the hero has.
static func material_chips(needed: Dictionary) -> Array:
	return needed.keys().map(func(id: String) -> Control:
		var item := PlayerData.find_item(id)
		var owned := GameManager.player_data.item_qty(id)
		return chip(item.icon(), "%s %d / %d" % [item.display_name, owned, needed[id]], TEXT if owned >= needed[id] else WORSE))


## The smith's offer for the weapon in hand.
static func upgrade_row() -> PanelContainer:
	var data := GameManager.player_data
	var weapon := data.equipped_weapon()
	if not weapon:
		return row(null, "Upgrade your weapon", ["Equip a weapon first."], "Upgrade", false, Callable())
	var cost := ShopManager.next_upgrade()
	var title := data.item_name(weapon)
	var details := ["A beginner's weapon can't be upgraded." if weapon.job == "beginner" else "As good as it gets."]
	if not cost.is_empty():
		title = "Upgrade %s to +%d   (ATK +%d)" % [weapon.display_name, data.upgrades.get(weapon.id, 0) + 1, ShopManager.UPGRADE_ATK[weapon.rarity]]
		details = [gold_chip(number(cost.gold), data.gold >= cost.gold)]
		details.append_array(material_chips(cost.items))
	return row(item_card(weapon), title, details, "Upgrade", ShopManager.can_upgrade(), GameManager.act.bind("upgrade"))
