class_name Stalls
## The rules of players' stalls on the plaza of Ravenfall: where they stand,
## what may be sold and how goods and gold change hands. The server applies them;
## the client only reads them for its windows.
##
## PlayerData.stall of someone who sells: {place, sign, until (unix time),
## goods: {item id: {qty, price, plus}}, sold: [[buyer, item id, qty, income]], earned}.
## What is offered has left the bag, so nothing else can use it meanwhile. Once
## the stall is closed only `sold` and `earned` stay, until the seller has read them.

const KINDS := 8
const OPEN_SECONDS := 8 * 3600
## Takes gold out of the game, or prices would rise for ever.
const TAX_PERCENT := 5
## The highest price, in times ItemData.price.
const MAX_MARKUP := 100
const SIGN_LENGTH := 30
## How near a customer has to stand.
const REACH := 3.0
const SOLD_SHOWN := 20

## [distance from the fountain, its angles]: the inner ring faces outwards, the outer one
## inwards. Both leave room for the streets and for those who wake by the fountain, and no
## stall stands hidden behind the awning of a market stall.
const INNER := [5.0, [45, 75, 105, 135, 165, 195, 225, 255, 285, 315]]
const OUTER := [9.2, [84, 100, 116, 132, 148, 204, 220, 236, 318, 334]]
## The seller sits this far behind the middle of the table.
const SEAT := 0.85


static func count() -> int:
	return INNER[1].size() + OUTER[1].size()


static func position_of(place: int) -> Vector3:
	var ring: Array = INNER if place < INNER[1].size() else OUTER
	var angle := deg_to_rad(ring[1][place % INNER[1].size() if ring == INNER else place - INNER[1].size()])
	return Vector3(cos(angle), 0, sin(angle)) * ring[0]


## The customers' side is +Z.
static func yaw_of(place: int) -> float:
	var out := position_of(place) * (1.0 if place < INNER[1].size() else -1.0)
	return atan2(out.x, out.z)


static func seat_of(place: int) -> Vector3:
	return position_of(place) + Vector3(0, 0, -SEAT).rotated(Vector3.UP, yaw_of(place))


static func on_plaza(zone: String, at: Vector3) -> bool:
	return zone == "ravenfall" and maxf(absf(at.x), absf(at.z)) < TownSquare.SQUARE_HALF_SIZE


## The free place nearest to `at`, or -1.
static func free_place(taken: Dictionary, at: Vector3) -> int:
	var best := -1
	for place in count():
		if not taken.has(place) and (best < 0 or position_of(place).distance_to(at) < position_of(best).distance_to(at)):
			best = place
	return best


## Everything in the bag but the weapon in hand and the first weapons, which
## every hero is given.
static func may_offer(data: PlayerData, item: ItemData) -> bool:
	return item != data.equipped_weapon() and (item.type != "weapon" or not item.materials.is_empty())


static func max_price(item: ItemData) -> int:
	return item.price * MAX_MARKUP


## What the seller gets when `total` is paid.
static func income(total: int) -> int:
	return total - (total * TAX_PERCENT + 50) / 100


## Puts goods out. `offers` come from the player, [item id, how many, price of
## one] each, and may be anything. Returns what is wrong, or "".
static func open(data: PlayerData, place: int, sign: String, offers: Array) -> String:
	if data.level < PlayerData.JOB_LEVEL:
		return "You can open a stall from Lv. %d on" % PlayerData.JOB_LEVEL
	if offers.is_empty() or offers.size() > KINDS:
		return "Offer 1 to %d kinds of things" % KINDS
	var goods := {}
	for offer in offers:
		if not offer is Array or offer.size() != 3 or not offer[0] is String or not offer[1] is int or not offer[2] is int:
			return "That can't be sold"
		var id: String = offer[0]
		if goods.has(id) or offer[1] < 1 or data.item_qty(id) < offer[1]:
			return "You don't have that many"
		var item: ItemData = data.inventory[id].item
		if not may_offer(data, item):
			return "%s can't be sold" % item.display_name
		if offer[2] < 1 or offer[2] > max_price(item):
			return "%s costs 1 to %s gold" % [item.display_name, UiKit.number(max_price(item))]
		goods[id] = {"qty": offer[1], "price": offer[2], "plus": data.upgrades.get(id, 0)}
	for id in goods:
		data.take_item(id, goods[id].qty)
		data.upgrades.erase(id)
	data.stall = {"place": place, "sign": sign, "until": int(Time.get_unix_time_from_system()) + OPEN_SECONDS, "goods": goods, "sold": [], "earned": 0}
	return ""


## What is left goes back into the bag.
static func close(data: PlayerData) -> void:
	for id in data.stall.goods:
		_hand_over(data, id, data.stall.goods[id].qty, data.stall.goods[id].plus)
	data.stall = {"sold": data.stall.sold, "earned": data.stall.earned}


## Why this can't be bought, or "". `price` is the one the buyer saw.
static func problem(buyer: PlayerData, seller: PlayerData, id: String, qty: int, price: int) -> String:
	var ware: Dictionary = seller.stall.goods.get(id, {})
	if ware.is_empty() or qty < 1 or qty > ware.qty:
		return "That has just been sold"
	if price != ware.price:
		return "The price has changed"
	var item := PlayerData.find_item(id)
	if item.type == "weapon" and (buyer.has_item(id) or not buyer.can_wear(item)):
		return "You can't use that weapon" if not buyer.has_item(id) else "You have that weapon already"
	if buyer.gold < qty * price:
		return "You don't have enough gold"
	return ""


## Only after problem() found none.
static func sell(buyer: PlayerData, seller: PlayerData, buyer_name: String, id: String, qty: int) -> void:
	var ware: Dictionary = seller.stall.goods[id]
	var total: int = qty * ware.price
	buyer.gold -= total
	_hand_over(buyer, id, qty, ware.plus)
	seller.gold += income(total)
	seller.stall.earned += income(total)
	seller.stall.sold.append([buyer_name, id, qty, income(total)])
	if seller.stall.sold.size() > SOLD_SHOWN:
		seller.stall.sold.remove_at(0)
	ware.qty -= qty
	if ware.qty == 0:
		seller.stall.goods.erase(id)


static func _hand_over(data: PlayerData, id: String, qty: int, plus: int) -> void:
	data.add_item(PlayerData.find_item(id), qty)
	if plus > 0:
		data.upgrades[id] = plus
