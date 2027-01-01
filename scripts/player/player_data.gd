class_name PlayerData
extends Resource
## Player state. Initial values per README Phase 1; growth per Phase 2.

const LEVEL_UP_HP := 20
const LEVEL_UP_POWER := 10
const LEVEL_UP_SPEED := 2
## Damage per hit = attack power × 10%.
const DAMAGE_FACTOR := 0.1
const MAX_LEVEL := 80
## From here on a beginner may choose a job.
const JOB_LEVEL := 10
## Class -> the level at which its trial opens, see QuestManager.
const CLASS_LEVELS := {2: 30}
const NUMBERS := ["level", "experience", "power", "hp", "max_hp", "speed", "gold"]
const ITEM_FOLDERS := ["res://data/items/", "res://data/equipment/"]

## CharacterModel id: "beginner", or the job chosen later.
@export var character_id: String = "knight"
## Face, hair and colours, see Look.
@export var look := Look.DEFAULT.duplicate()
## The class within the job: Knight 1, Vanguard 2.
@export var rank: int = 1
@export var level: int = 1
@export var power: int = 100
@export var hp: int = 100
@export var max_hp: int = 100
@export var speed: int = 50
@export var gold: int = 10
@export var experience: int = 0

## item id -> {"item": ItemData, "qty": int}
var inventory: Dictionary = {}
## slot ("weapon") -> ItemData
var equipment: Dictionary = {}
## weapon id -> how often the smith has upgraded it
var upgrades: Dictionary = {}
## enemy display_name -> number defeated
var kills: Dictionary = {}
## hero level -> Power waiting for it, from first kills of monsters far above the hero
var owed_power: Dictionary = {}
## WorldChest id -> true
var opened_chests: Dictionary = {}
## quest id -> {"state": QuestManager.State, "progress": int}
var quests: Dictionary = {}
## skill id -> how many skill points are in it
var skills: Dictionary = {}
## The monster (display_name) to hunt while logged out, or "".
var hunting := ""
## The stall on the plaza, or what it brought; empty if there is none. See Stalls.
var stall: Dictionary = {}

var _roused_until := 0  # ms, never saved


## A new hero without a job, holding one of ShopManager's beginner weapons.
static func beginner(weapon: String, new_look: Dictionary) -> PlayerData:
	var data := PlayerData.new()
	data.character_id = "beginner"
	data.look = new_look
	data.add_item(find_item(weapon))
	data.equip_weapon(find_item(weapon))
	return data


## Sitting at the stall: the hero can do nothing else.
func is_selling() -> bool:
	return stall.has("place")


## Of the weapon in hand, else of the job's first one.
func weapon_kind() -> String:
	var weapon := equipped_weapon()
	return weapon.kind if weapon else Skills.BARS[character_id].keys()[0]


## For some seconds the hero deals more damage.
func rouse(seconds: float) -> void:
	_roused_until = Time.get_ticks_msec() + int(seconds * 1000)


func is_roused() -> bool:
	return Time.get_ticks_msec() < _roused_until


func may_choose_job() -> bool:
	return character_id == "beginner" and level >= JOB_LEVEL


## For good. The job's first weapon is a gift; the beginner's stays in the bag.
func take_job(job: String) -> void:
	character_id = job
	skills = {}  # the beginner's tree is gone, its points are not
	_give_first_weapon()


func _give_first_weapon() -> void:
	var gift := find_item(CharacterModel.info(character_id).weapon)
	if not has_item(gift.id):
		add_item(gift)
	equip_weapon(gift)


## What the CharacterModel holds, or "" for the job's first weapon.
func weapon_id() -> String:
	var weapon := equipped_weapon()
	return weapon.id if weapon else ""


## Everything worth keeping, as plain values for the save file, the database
## and the network.
func to_dict() -> Dictionary:
	var weapon := equipped_weapon()
	var dict := {
		"character": character_id, "rank": rank, "look": look.duplicate(), "items": {}, "weapon": weapon.id if weapon else "",
		"kills": kills.duplicate(), "owed_power": owed_power.duplicate(), "chests": opened_chests.keys(), "quests": quests.duplicate(true),
		"hunting": hunting, "upgrades": upgrades.duplicate(), "skills": skills.duplicate(), "stall": stall.duplicate(true),
	}
	for key in NUMBERS:
		dict[key] = get(key)
	for id in inventory:
		dict.items[id] = item_qty(id)
	return dict


## Numbers may arrive as floats (from JSON).
func from_dict(dict: Dictionary) -> void:
	character_id = dict.character
	rank = int(dict.get("rank", 1))  # missing in older saves
	look = Look.clean(dict.get("look"))  # missing in older saves
	hunting = dict.get("hunting", "")  # missing in older saves
	for key in NUMBERS:
		set(key, int(dict[key]))
	inventory = {}
	for id in dict.items:
		var item := find_item(id)
		if item:
			inventory[id] = {"item": item, "qty": int(dict.items[id])}
	equipment = {}
	if has_item(dict.weapon):
		equip_weapon(inventory[dict.weapon].item)
	upgrades = {}
	for id in dict.get("upgrades", {}):  # missing in older saves
		upgrades[id] = int(dict.upgrades[id])
	skills = {}
	for id in dict.get("skills", {}):  # missing in older saves
		skills[id] = int(dict.skills[id])
	kills = {}
	for kind in dict.kills:
		kills[kind] = int(dict.kills[kind])
	owed_power = {}
	for at in dict.get("owed_power", {}):  # missing in older saves
		owed_power[int(at)] = int(dict.owed_power[at])
	opened_chests = {}
	for id in dict.chests:
		opened_chests[id] = true
	quests = {}
	for id in dict.quests:
		quests[id] = {"state": int(dict.quests[id].state), "progress": int(dict.quests[id].progress)}
	stall = _whole(dict.get("stall", {}))  # missing in older saves
	if character_id != "beginner":
		_swap_old_swords()


## Every number in a stall is a whole one.
static func _whole(value: Variant) -> Variant:
	if value is float:
		return int(value)
	if value is Array:
		return value.map(_whole)
	if value is Dictionary:
		var whole := {}
		for key in value:
			whole[key] = _whole(value[key])
		return whole
	return value


## In saves from before 2027 every job carried the two swords, at any level: one
## that this hero can't wear becomes the job's first weapon and keeps its upgrades.
func _swap_old_swords() -> void:
	var own: String = CharacterModel.info(character_id).weapon
	for id: String in ["rusty_sword", "reinforced_sword"]:
		if not has_item(id) or can_wear(inventory[id].item):
			continue
		inventory.erase(id)
		if not has_item(own):
			add_item(find_item(own))
		if upgrades.has(id):
			upgrades[own] = maxi(upgrades.get(own, 0), upgrades[id])
			upgrades.erase(id)
	if not equipped_weapon():
		_give_first_weapon()


static func find_item(id: String) -> ItemData:
	if id.is_valid_identifier():
		for folder in ITEM_FOLDERS:
			if ResourceLoader.exists(folder + id + ".tres"):
				return load(folder + id + ".tres")
	return null


func is_alive() -> bool:
	return hp > 0


func heal(amount: int) -> void:
	hp = mini(hp + amount, max_hp)


func take_damage(amount: int) -> void:
	hp = maxi(hp - amount, 0)


## Power used in combat = base power + equipped weapon ATK with its upgrades.
func attack_power() -> int:
	var weapon: ItemData = equipment.get("weapon")
	return power + (weapon.value + upgrade_bonus(weapon) if weapon else 0)


func hit_damage() -> int:
	return maxi(1, roundi(attack_power() * DAMAGE_FACTOR))


## Seconds per swing: higher Speed swings faster (0.7 s at Speed 50).
func swing_time() -> float:
	return clampf(35.0 / speed, 0.35, 1.0) * pace() / (1.0 + bonus("haste"))


## See ItemData.pace.
func pace() -> float:
	var weapon := equipped_weapon()
	return weapon.pace if weapon else 1.0


## Past Lv. 15 each level takes a growing share more: twice as much at Lv. 20,
## four times at Lv. 30.
func exp_to_next() -> int:
	return level * 100 + level * 20 * maxi(level - 15, 0)


## Adds EXP, applies level-ups. Returns how many levels were gained.
func gain_exp(amount: int) -> int:
	experience += amount
	var level_ups := 0
	while level < MAX_LEVEL and experience >= exp_to_next():
		experience -= exp_to_next()
		level += 1
		level_ups += 1
		max_hp += LEVEL_UP_HP
		power += LEVEL_UP_POWER + owed_power.get(level, 0)
		owed_power.erase(level)
		speed += LEVEL_UP_SPEED
		hp = max_hp
	if level == MAX_LEVEL:
		experience = 0
	return level_ups


# --- Skills ---

## Skills are known from level 1; upgrades and passives start at 0.
func skill_level(id: String) -> int:
	return skills.get(id, 0) + (1 if Skills.ALL.has(id) else 0)


## What a passive adds, as a part: 0.15 for 15%.
func bonus(passive: String) -> float:
	return Skills.gain(passive, skills) / 100.0


## What is left of a monster's blow.
func soften(damage: int) -> int:
	return ceili(damage * (1.0 - bonus("armour")))


## Points not spent yet: every level after the first brings one.
func skill_points() -> int:
	return skills.values().reduce(func(left: int, spent: int) -> int: return left - spent, level - 1)


func may_raise(id: String) -> bool:
	return skill_points() > 0 and Skills.needs(character_id).has(id) \
		and level >= Skills.level(id) and skill_level(id) < Skills.info(id).max and has_needs(id)


func has_needs(id: String) -> bool:
	var before: Dictionary = Skills.needs(character_id)[id]
	return before.keys().all(func(other: String) -> bool: return skill_level(other) >= before[other])


func can_raise_any() -> bool:
	return skill_points() > 0 and Skills.needs(character_id).keys().any(may_raise)


func raise_skill(id: String) -> void:
	skills[id] = skills.get(id, 0) + 1
	if id == "tough":
		var more := int(Skills.PASSIVES.tough.each)
		max_hp += more
		hp += more


# --- Inventory ---

func add_item(item: ItemData, count := 1) -> void:
	if inventory.has(item.id):
		inventory[item.id].qty += count
	else:
		inventory[item.id] = {"item": item, "qty": count}


func item_qty(item_id: String) -> int:
	return inventory[item_id].qty if inventory.has(item_id) else 0


func take_item(item_id: String, count: int) -> void:
	inventory[item_id].qty -= count
	if inventory[item_id].qty <= 0:
		inventory.erase(item_id)


func has_item(item_id: String) -> bool:
	return item_qty(item_id) > 0


## Uses one potion by id. Returns true if consumed.
func use_potion(item_id: String = "small_potion") -> bool:
	if not has_item(item_id):
		return false
	var item: ItemData = inventory[item_id].item
	if item.type != "potion" or hp >= max_hp:
		return false
	heal(item.value)
	take_item(item_id, 1)
	return true


func potions() -> Array[ItemData]:
	var owned: Array[ItemData] = []
	for entry in inventory.values():
		if entry.item.type == "potion":
			owned.append(entry.item)
	owned.sort_custom(func(a: ItemData, b: ItemData) -> bool: return a.value < b.value)
	return owned


## Hotkey: drinks the weakest potion that heals fully, else the strongest owned.
func use_best_potion() -> bool:
	var owned := potions()
	for item in owned:
		if item.value >= max_hp - hp:
			return use_potion(item.id)
	return not owned.is_empty() and use_potion(owned.back().id)


# --- Equipment ---

func can_wear(item: ItemData) -> bool:
	return item.type == "weapon" and item.job == character_id and level >= item.level


func equip_weapon(item: ItemData) -> void:
	if can_wear(item):
		equipment["weapon"] = item


func upgrade_bonus(item: ItemData) -> int:
	return upgrades.get(item.id, 0) * ShopManager.UPGRADE_ATK.get(item.rarity, 0)


## "Iron Sword +3"
func item_name(item: ItemData) -> String:
	return item.display_name + (" +%d" % upgrades[item.id] if upgrades.has(item.id) else "")


func equipped_weapon() -> ItemData:
	return equipment.get("weapon")
