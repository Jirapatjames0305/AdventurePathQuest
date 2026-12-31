extends CanvasLayer
## Ravenfall town UI overlay — stats, rest, shops.

@onready var rest_button: Button = %RestButton
@onready var potion_shop_button: Button = %PotionShopButton
@onready var blacksmith_button: Button = %BlacksmithButton
@onready var shop_panel: PanelContainer = %ShopPanel
@onready var shop_title: Label = %ShopTitle
@onready var shop_gold: Label = %ShopGold
@onready var shop_list: VBoxContainer = %ShopList
@onready var close_shop_button: Button = %CloseShopButton

## A long list scrolls, or it would cover the skills and its own Close button.
const LIST_HEIGHT := 440.0

## The shop shown in the panel.
var _open_panel := ""
var _stat_labels := {}


func _ready() -> void:
	rest_button.pressed.connect(_on_rest_pressed)
	potion_shop_button.pressed.connect(_open_shop.bind("potion"))
	blacksmith_button.pressed.connect(_open_shop.bind("smith"))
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
		_open_shop(_open_panel)


## Green heal glow round the hero in town (V10).
func _heal_effect() -> void:
	var hero: Node3D = get_tree().get_first_node_in_group("player")
	if hero:
		Vfx.heal_glow(hero.get_parent(), hero.global_position - Vector3(0, 0.8, 0))


func _refresh() -> void:
	var player := GameManager.player_data
	var weapon: ItemData = player.equipped_weapon()
	var values := {
		"star": "Lv. %d   (EXP %d / %d)" % [player.level, player.experience, player.exp_to_next()],
		"heart": "HP %d / %d" % [player.hp, player.max_hp],
		"sword": "Power %d   (own %d)" % [player.attack_power(), player.power],
		"speed": "Speed %d" % player.speed,
		"smith": player.item_name(weapon) if weapon else "No weapon",
		"bag": "%s gold" % UiKit.number(player.gold),
	}
	for icon in values:
		if not _stat_labels.has(icon):
			var chip := UiKit.chip(UiKit.icon(icon), "", UiKit.TEXT, UiKit.GOLD)
			%StatsList.add_child(chip)
			_stat_labels[icon] = chip.get_child(1)
		_stat_labels[icon].text = values[icon]


func _clear_shop_list() -> void:
	for child in shop_list.get_children():
		child.queue_free()


func _open_shop(shop: String) -> void:
	_open_panel = shop
	var player := GameManager.player_data
	shop_title.text = "Potion Shop" if shop == "potion" else "Blacksmith"
	shop_gold.text = "You have %s gold" % UiKit.number(player.gold)
	_clear_shop_list()
	for item in ShopManager.get_stock(shop):
		var owned := item.type == "weapon" and player.has_item(item.id)
		var details := [item.effect_text(player.upgrade_bonus(item)), UiKit.gold_chip(UiKit.number(item.price), player.gold >= item.price)]
		if item.type == "potion" and player.has_item(item.id):
			details.append("You have %d" % player.item_qty(item.id))
		shop_list.add_child(UiKit.row(UiKit.item_card(item), player.item_name(item), details,
			"Owned" if owned else "Buy", ShopManager.can_buy(item), _on_buy_pressed.bind(item)))
	if shop == "smith":
		shop_list.add_child(UiKit.upgrade_row())
	shop_panel.show()


func _on_buy_pressed(item: ItemData) -> void:
	GameManager.act("buy", item.id)
