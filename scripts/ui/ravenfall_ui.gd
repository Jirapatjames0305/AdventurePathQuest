extends CanvasLayer
## Ravenfall town UI overlay — stats, rest, shops, bag.

@onready var stats_label: Label = %StatsLabel
@onready var rest_button: Button = %RestButton
@onready var potion_shop_button: Button = %PotionShopButton
@onready var blacksmith_button: Button = %BlacksmithButton
@onready var bag_button: Button = %BagButton
@onready var shop_panel: PanelContainer = %ShopPanel
@onready var shop_title: Label = %ShopTitle
@onready var shop_gold: Label = %ShopGold
@onready var shop_list: VBoxContainer = %ShopList
@onready var close_shop_button: Button = %CloseShopButton

## A full bag scrolls, or it would cover the skills and its own Close button.
const LIST_HEIGHT := 440.0

## What the shared panel shows: "bag" or a shop key.
var _open_panel := "bag"


func _ready() -> void:
	rest_button.pressed.connect(_on_rest_pressed)
	potion_shop_button.pressed.connect(_open_shop.bind("potion"))
	blacksmith_button.pressed.connect(_open_shop.bind("smith"))
	bag_button.pressed.connect(_open_bag)
	close_shop_button.pressed.connect(shop_panel.hide)
	shop_list.minimum_size_changed.connect(func() -> void:
		%ShopScroll.custom_minimum_size.y = minf(shop_list.get_combined_minimum_size().y, LIST_HEIGHT))
	shop_panel.hide()
	GameManager.player_changed.connect(_on_player_changed)
	_refresh()


## Fights change the stats while the panel is open.
func _process(_delta: float) -> void:
	if status_visible():
		_refresh()


# --- Used by the F1–F10 navbar ---

func toggle_status() -> bool:
	var on: bool = not $StatsPanel.visible
	$StatsPanel.visible = on
	$TownTitle.visible = on
	_refresh()
	return on


func status_visible() -> bool:
	return $StatsPanel.visible


func open_shop(shop: String) -> void:
	_open_shop(shop)


func open_bag() -> void:
	_open_bag()


func close_panel() -> void:
	shop_panel.hide()


func panel_visible() -> bool:
	return shop_panel.visible


func rest() -> void:
	_on_rest_pressed()


func quick_potion() -> void:
	GameManager.act("drink")


func _on_rest_pressed() -> void:
	GameManager.act("rest")


func _on_player_changed(result: Dictionary) -> void:
	if result.get("healed", false):
		_heal_effect()
	_refresh()
	if shop_panel.visible:
		if _open_panel == "bag":
			_open_bag()
		else:
			_open_shop(_open_panel)


## Green heal glow round the hero in town (V10).
func _heal_effect() -> void:
	var hero: Node3D = get_tree().get_first_node_in_group("player")
	if hero:
		Vfx.heal_glow(hero.get_parent(), hero.global_position - Vector3(0, 0.8, 0))


func _refresh() -> void:
	var player := GameManager.player_data
	var weapon: ItemData = player.equipped_weapon()
	var weapon_text: String = "%s %s" % [weapon.emoji, player.item_name(weapon)] if weapon else "—"
	stats_label.text = "🧙 Hero  Lv.%d  (EXP %d/%d)\n❤️ HP %d/%d\n⚔️ Power %d (base %d)\n💨 Speed %d\n💰 Gold %d\n🗡️ Weapon: %s\n🧪 Potions: %d" % [
		player.level, player.experience, player.exp_to_next(),
		player.hp, player.max_hp,
		player.attack_power(), player.power,
		player.speed, player.gold,
		weapon_text,
		player.item_qty("small_potion"),
	]


func _clear_shop_list() -> void:
	for child in shop_list.get_children():
		child.queue_free()


func _make_row(text: String, action_text: String, enabled: bool, on_press: Callable) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.custom_minimum_size = Vector2(0, 44)
	var label := Label.new()
	label.text = text
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(label)
	var button := Button.new()
	button.text = action_text
	button.custom_minimum_size = Vector2(120, 0)
	button.disabled = not enabled
	button.pressed.connect(on_press)
	row.add_child(button)
	return row


func _open_shop(shop: String) -> void:
	_open_panel = shop
	var player := GameManager.player_data
	shop_title.text = "🧪 Potion Shop" if shop == "potion" else "⚒️ Blacksmith"
	shop_gold.text = "💰 Your gold: %d" % player.gold
	_clear_shop_list()
	for item in ShopManager.get_stock(shop):
		var owned := item.type == "weapon" and player.has_item(item.id)
		var text := "%s %s   %s   —   %d Gold" % [
			item.emoji, player.item_name(item), item.effect_text(player.upgrade_bonus(item)), item.price
		]
		if owned:
			text += "   (owned)"
		shop_list.add_child(_make_row(
			text,
			"Buy",
			ShopManager.can_buy(item),
			_on_buy_pressed.bind(item)
		))
	if shop == "smith":
		shop_list.add_child(_make_row("\n".join(ShopManager.upgrade_text()), "Upgrade", ShopManager.can_upgrade(), GameManager.act.bind("upgrade")))
	shop_panel.show()


func _on_buy_pressed(item: ItemData) -> void:
	GameManager.act("buy", item.id)


func _open_bag() -> void:
	_open_panel = "bag"
	var player := GameManager.player_data
	shop_title.text = "🎒 Bag"
	shop_gold.text = "💰 Gold: %d" % player.gold
	_clear_shop_list()
	if player.inventory.is_empty():
		var empty_label := Label.new()
		empty_label.text = "Your bag is empty. Visit the shops!"
		shop_list.add_child(empty_label)
	var hero: Player = get_tree().get_first_node_in_group("player")
	for item_id in player.inventory:
		var entry: Dictionary = player.inventory[item_id]
		var item: ItemData = entry.item
		match item.type:
			"potion":
				shop_list.add_child(_make_row(
					"%s %s ×%d   %s" % [item.emoji, item.display_name, entry.qty, item.effect_text()],
					"Use",
					player.hp < player.max_hp,
					_on_use_potion_pressed.bind(item)
				))
			"weapon":
				var equipped := player.equipped_weapon() == item
				shop_list.add_child(_make_row(
					"%s %s   %s%s" % [
						item.emoji, player.item_name(item), item.effect_text(player.upgrade_bonus(item)),
						"   ✅ equipped" if equipped else ""
					],
					"Equip",
					not equipped,
					_on_equip_pressed.bind(item)
				))
			"material":
				shop_list.add_child(_make_row(
					"%s %s ×%d   💰 %d" % [item.emoji, item.display_name, entry.qty, item.price * entry.qty],
					"Sell",
					hero.in_town(),
					GameManager.act.bind("sell", item.id)
				))
	shop_panel.show()


func _on_use_potion_pressed(item: ItemData) -> void:
	GameManager.act("drink", item.id)


func _on_equip_pressed(item: ItemData) -> void:
	GameManager.act("equip", item.id)
