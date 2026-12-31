class_name Zones
## The game's zones and the warps between them. Each zone has its own stretch
## of coordinates, so a position alone tells which zone it is in.

const WARP_RADIUS := 2.0
## `arrive` is outside the other side's warp, or the hero would bounce back.
const ALL := {
	"ravenfall": {
		"name": "Ravenfall",
		"town": TownWall.BOUNDS,
		"wild": "Blackwood",  # what lies outside the town
		"warps": [{"at": Vector3(268, 0, -92), "to": "caves", "arrive": Vector3(1014, 1, 0), "label": "Crystal Caves\nLv. 11–15"},
			{"at": Vector3(149, 0, 0), "to": "coast", "arrive": Vector3(3014, 1, 10), "label": "Greenwater Coast\nLv. 16–30"}],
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
}


## The wilderness of a zone: ground, camps, chests and warps.
static func create_region(zone: String) -> ForestRegion:
	match zone:
		"caves": return CrystalCaves.new()
		"coast": return GreenwaterCoast.new()
		"desert": return SaltmereCoast.new()
	return ForestRegion.new()


## Whether a place is in the zone's town, or less than `slack` metres outside.
static func is_town(zone: String, position: Vector3, slack := 0.0) -> bool:
	return ALL[zone].has("town") and ALL[zone].town.grow(slack).has_point(Vector2(position.x, position.z))


## The warp a hero at `position` is standing in, or {}.
static func warp_at(zone: String, position: Vector3) -> Dictionary:
	for warp in ALL[zone].warps:
		if Vector2(position.x - warp.at.x, position.z - warp.at.z).length() < WARP_RADIUS:
			return warp
	return {}
