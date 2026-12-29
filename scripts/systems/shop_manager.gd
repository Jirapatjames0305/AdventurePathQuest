extends Node
## ShopManager — autoload singleton
## Shop stock and purchase rules for Ravenfall (Phase 2 gold economy).

const POTION_SHOP_STOCK: Array[String] = [
	"res://data/items/small_potion.tres",
]

const BLACKSMITH_STOCK: Array[String] = [
	"res://data/equipment/rusty_sword.tres",
	"res://data/equipment/reinforced_sword.tres",
]

const MAGIC_SHOP_STOCK: Array[String] = [
	"res://data/items/greater_potion.tres",
	"res://data/items/elixir.tres",
]


## ATK for each upgrade of a weapon.
const UPGRADE_ATK := 8
## What the smith needs for +1, +2, ... Always succeeds.
const UPGRADES := [
	{"gold": 30, "items": {"slime_gel": 3}},
	{"gold": 60, "items": {"bat_wing": 3, "mushroom_cap": 3}},
	{"gold": 100, "items": {"wolf_pelt": 4}},
	{"gold": 150, "items": {"beetle_shell": 4}},
	{"gold": 220, "items": {"boar_tusk": 4}},
	{"gold": 300, "items": {"spider_silk": 4}},
	{"gold": 400, "items": {"treant_bark": 4}},
	{"gold": 550, "items": {"bear_claw": 4}},
	{"gold": 800, "items": {"crystal_shard": 6}},
	{"gold": 1200, "items": {"crystal_shard": 6, "golem_core": 1}},
]


## shop: "potion" (general store), "smith" (weapons) or "magic".
func get_stock(shop: String) -> Array[ItemData]:
	var paths: Array[String] = BLACKSMITH_STOCK
	match shop:
		"potion": paths = POTION_SHOP_STOCK
		"magic": paths = MAGIC_SHOP_STOCK
	var stock: Array[ItemData] = []
	for path in paths:
		stock.append(load(path))
	return stock


## A weapon can only be owned once; potions stack.
func can_buy(item: ItemData) -> bool:
	var player := GameManager.player_data
	if player.gold < item.price:
		return false
	if item.type == "weapon" and player.has_item(item.id):
		return false
	return true


func sells(item: ItemData) -> bool:
	return item.resource_path in POTION_SHOP_STOCK + BLACKSMITH_STOCK + MAGIC_SHOP_STOCK


## The hero's materials, `id` or all of them (""): {item id: gold for the pile}.
func offers(id := "") -> Dictionary:
	var found := {}
	for entry in GameManager.player_data.inventory.values():
		if entry.item.type == "material" and id in ["", entry.item.id]:
			found[entry.item.id] = entry.item.price * entry.qty
	return found


## Sells every piece of one material, or of all with "". Returns the gold.
func sell(id := "") -> int:
	var player := GameManager.player_data
	var piles := offers(id)
	var gold := 0
	for pile in piles:
		gold += piles[pile]
		player.inventory.erase(pile)
	player.gold += gold
	if gold > 0:
		SaveManager.save_game()
	return gold


## The equipped weapon's next upgrade, or {} without a weapon or at the top.
func next_upgrade() -> Dictionary:
	var player := GameManager.player_data
	var weapon := player.equipped_weapon()
	var done: int = player.upgrades.get(weapon.id, 0) if weapon else UPGRADES.size()
	return UPGRADES[done] if done < UPGRADES.size() else {}


func can_upgrade() -> bool:
	var player := GameManager.player_data
	var cost := next_upgrade()
	return not cost.is_empty() and player.gold >= cost.gold and cost.items.keys().all(
		func(id: String) -> bool: return player.item_qty(id) >= cost.items[id])


## Upgrades the equipped weapon by one.
func upgrade() -> bool:
	if not can_upgrade():
		return false
	var player := GameManager.player_data
	var cost := next_upgrade()
	player.gold -= cost.gold
	for id in cost.items:
		player.take_item(id, cost.items[id])
	var weapon := player.equipped_weapon()
	player.upgrades[weapon.id] = player.upgrades.get(weapon.id, 0) + 1
	SaveManager.save_game()
	return true


## The smith's offer in words: [title, details].
func upgrade_text() -> Array[String]:
	var player := GameManager.player_data
	var weapon := player.equipped_weapon()
	if not weapon:
		return ["⚒️ Upgrade your weapon", "Equip a weapon first."]
	var cost := next_upgrade()
	if cost.is_empty():
		return ["⚒️ " + player.item_name(weapon), "As good as it gets."]
	var needs := PackedStringArray(["💰 %d / %d" % [player.gold, cost.gold]])
	for id in cost.items:
		var item := PlayerData.find_item(id)
		needs.append("%s %s %d / %d" % [item.emoji, item.display_name, player.item_qty(id), cost.items[id]])
	return ["⚒️ Upgrade %s to +%d   (ATK +%d)" % [weapon.display_name, player.upgrades.get(weapon.id, 0) + 1, UPGRADE_ATK], "   ·   ".join(needs)]


func buy(item: ItemData) -> bool:
	if not sells(item) or not can_buy(item):
		return false
	var player := GameManager.player_data
	player.gold -= item.price
	player.add_item(item)
	SaveManager.save_game()
	return true
