extends Node
## ShopManager — autoload singleton
## Shop stock and purchase rules for Ravenfall (Phase 2 gold economy).

const POTION_SHOP_STOCK: Array[String] = [
	"res://data/items/small_potion.tres",
]

const BEGINNER_WEAPONS := ["beginner_knife", "beginner_sword", "beginner_club"]
const BLACKSMITH_STOCK: Array[String] = [
	"res://data/equipment/beginner_knife.tres",
	"res://data/equipment/beginner_sword.tres",
	"res://data/equipment/beginner_club.tres",
	"res://data/equipment/rusty_sword.tres",
	"res://data/equipment/staff_common.tres",
	"res://data/equipment/dagger_common.tres",
	"res://data/equipment/axe_common.tres",
	"res://data/equipment/bow_common.tres",
	"res://data/equipment/greatsword_common.tres",
	"res://data/equipment/tidestaff_common.tres",
	"res://data/equipment/stormstaff_common.tres",
	"res://data/equipment/katar_common.tres",
	"res://data/equipment/hammer_common.tres",
	"res://data/equipment/crossbow_common.tres",
	"res://data/equipment/reinforced_sword.tres",
	"res://data/equipment/staff_rare.tres",
	"res://data/equipment/dagger_rare.tres",
	"res://data/equipment/axe_rare.tres",
	"res://data/equipment/bow_rare.tres",
	"res://data/equipment/greatsword_rare.tres",
	"res://data/equipment/tidestaff_rare.tres",
	"res://data/equipment/stormstaff_rare.tres",
	"res://data/equipment/katar_rare.tres",
	"res://data/equipment/hammer_rare.tres",
	"res://data/equipment/crossbow_rare.tres",
]

const MAGIC_SHOP_STOCK: Array[String] = [
	"res://data/items/greater_potion.tres",
	"res://data/items/elixir.tres",
]


## ATK for each upgrade of a weapon, by rarity.
const UPGRADE_ATK := {"common": 8, "rare": 14}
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


## shop: "potion" (general store), "smith" (the weapons of this hero's job) or "magic".
func get_stock(shop: String) -> Array[ItemData]:
	var paths: Array[String] = BLACKSMITH_STOCK
	match shop:
		"potion": paths = POTION_SHOP_STOCK
		"magic": paths = MAGIC_SHOP_STOCK
	var stock: Array[ItemData] = []
	for path in paths:
		var item: ItemData = load(path)
		if item.type != "weapon" or item.job == GameManager.player_data.character_id:
			stock.append(item)
	return stock


## A weapon can only be owned once; potions stack.
func can_buy(item: ItemData) -> bool:
	var player := GameManager.player_data
	if player.gold < item.price:
		return false
	if item.type == "weapon" and (player.has_item(item.id) or not player.can_wear(item)):
		return false
	return item.materials.keys().all(func(id: String) -> bool: return player.item_qty(id) >= item.materials[id])


func sells(item: ItemData) -> bool:
	return item.resource_path in POTION_SHOP_STOCK + BLACKSMITH_STOCK + MAGIC_SHOP_STOCK


## The hero's materials, `id` or all but the epic ones (""): {item id: gold for the pile}.
func offers(id := "") -> Dictionary:
	var found := {}
	for entry in GameManager.player_data.inventory.values():
		if entry.item.type == "material" and (id == entry.item.id or id == "" and entry.item.rarity != "epic"):
			found[entry.item.id] = entry.item.price * entry.qty
	return found


## Sells every piece of one material, or of all but the epic ones with "". Returns the gold.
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


## The equipped weapon's next upgrade, or {} without a weapon, at the top or
## for a beginner's.
func next_upgrade() -> Dictionary:
	var player := GameManager.player_data
	var weapon := player.equipped_weapon()
	var done: int = player.upgrades.get(weapon.id, 0) if weapon else UPGRADES.size()
	return UPGRADES[done] if done < UPGRADES.size() and weapon.job != "beginner" else {}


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


func buy(item: ItemData) -> bool:
	if not sells(item) or not can_buy(item):
		return false
	var player := GameManager.player_data
	player.gold -= item.price
	for id: String in item.materials:
		player.take_item(id, item.materials[id])
		if player.upgrades.has(id):
			player.upgrades[item.id] = player.upgrades[id]
			player.upgrades.erase(id)
		if player.weapon_id() == id:
			player.equip_weapon(item)
	player.add_item(item)
	SaveManager.save_game()
	return true
