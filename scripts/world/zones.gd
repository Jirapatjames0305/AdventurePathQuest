class_name Zones
## The game's zones and the warps between them. Each zone has its own stretch
## of coordinates, so a position alone tells which zone it is in.

const WARP_RADIUS := 2.0
## A warp that is a "door": smaller, without the portal, and not on the maps.
const DOOR_RADIUS := 1.2
## `arrive` is outside the other side's warp, or the hero would bounce back.
const ALL := {
	"ravenfall": {
		"name": "Ravenfall",
		"town": TownWall.BOUNDS,
		"wild": "Blackwood",  # what lies outside the town
		"warps": [{"at": Vector3(268, 0, -92), "to": "caves", "arrive": Vector3(1014, 1, 0), "label": "Crystal Caves\nLv. 11–15"},
			{"at": Vector3(149, 0, 0), "to": "coast", "arrive": Vector3(3014, 1, 10), "label": "Greenwater Coast\nLv. 16–30"},
			{"at": Vector3(-26.4, 0, 0), "to": "guild", "arrive": Vector3(4000, 1, 4.2), "label": "Guild Hall", "door": true},
			{"at": Vector3(-25.6, 0, 31.75), "to": "tavern", "arrive": Vector3(4200, 1, 3.4), "label": "Inn", "door": true},
			{"at": Vector3(26.7, 0, -4.3), "to": "store", "arrive": Vector3(4600, 1, 2.4), "label": "General Store", "door": true},
			{"at": Vector3(39.55, 0, -6.0), "to": "magic", "arrive": Vector3(4400, 1, 2.4), "label": "Magic Shop", "door": true}],
	},
	"caves": {
		"name": "Crystal Caves",
		"warps": [{"at": Vector3(1006, 0, 0), "to": "ravenfall", "arrive": Vector3(260, 1, -94), "label": "Blackwood\nLv. 1–10"}],
	},
	"coast": {
		"name": "Greenwater Coast",
		"warps": [{"at": Vector3(3006, 0, 10), "to": "ravenfall", "arrive": Vector3(143, 1, 0), "label": "Blackwood\nLv. 1–10"}],
	},
	"desert": {  # kept for later: no warp leads here
		"name": "Saltmere Sands",
		"warps": [{"at": Vector3(2006, 0, 10), "to": "ravenfall", "arrive": Vector3(143, 1, 0), "label": "Blackwood\nLv. 1–10"}],
	},
	# Rooms inside Ravenfall's buildings: "inside" is where they stand, "town" the
	# floor, so everybody meets in them. The door is in the middle of the +z side.
	"guild": {
		"name": "Guild Hall", "inside": "ravenfall", "town": Rect2(3989, -8, 22, 16),
		"warps": [{"at": Vector3(4000, 0, 7.3), "to": "ravenfall", "arrive": Vector3(-23, 1, 0), "label": "Way out", "door": true}],
	},
	"tavern": {
		"name": "Inn", "inside": "ravenfall", "town": Rect2(4190, -7, 20, 14),
		"warps": [{"at": Vector3(4200, 0, 6.3), "to": "ravenfall", "arrive": Vector3(-22.6, 1, 31.75), "label": "Way out", "door": true}],
	},
	"magic": {
		"name": "Magic Shop", "inside": "ravenfall", "town": Rect2(4393, -6, 14, 12),
		"warps": [{"at": Vector3(4400, 0, 5.3), "to": "ravenfall", "arrive": Vector3(39.55, 1, -2.9), "label": "Way out", "door": true}],
	},
	"store": {
		"name": "General Store", "inside": "ravenfall", "town": Rect2(4592, -6, 16, 12),
		"warps": [{"at": Vector3(4600, 0, 5.3), "to": "ravenfall", "arrive": Vector3(26.7, 1, -1.4), "label": "Way out", "door": true}],
	},
}


## The wilderness of a zone: ground, camps, chests and warps.
static func create_region(zone: String) -> ForestRegion:
	match zone:
		"caves": return CrystalCaves.new()
		"coast": return GreenwaterCoast.new()
		"desert": return SaltmereCoast.new()
	return ForestRegion.new()


static func is_inside(zone: String) -> bool:
	return ALL[zone].has("inside")


## Whether a place is in the zone's town, or less than `slack` metres outside.
static func is_town(zone: String, position: Vector3, slack := 0.0) -> bool:
	return ALL[zone].has("town") and ALL[zone].town.grow(slack).has_point(Vector2(position.x, position.z))


## The warp a hero at `position` is standing in, or {}.
static func warp_at(zone: String, position: Vector3) -> Dictionary:
	for warp in ALL[zone].warps:
		if Vector2(position.x - warp.at.x, position.z - warp.at.z).length() < (DOOR_RADIUS if warp.has("door") else WARP_RADIUS):
			return warp
	return {}
