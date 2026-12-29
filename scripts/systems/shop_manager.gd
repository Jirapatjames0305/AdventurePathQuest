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


func buy(item: ItemData) -> bool:
	if not sells(item) or not can_buy(item):
		return false
	var player := GameManager.player_data
	player.gold -= item.price
	player.add_item(item)
	SaveManager.save_game()
	return true
