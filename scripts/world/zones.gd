class_name Zones
## The game's zones and the warps between them. Each zone has its own stretch
## of coordinates, so a position alone tells which zone it is in.

const WARP_RADIUS := 2.0
## `arrive` is outside the other side's warp, or the hero would bounce back.
const ALL := {
	"ravenfall": {
		"name": "Ravenfall",
		"warps": [{"at": Vector3(268, 0, -92), "to": "caves", "arrive": Vector3(1014, 1, 0), "label": "Crystal Caves\nLv. 11–15"}],
	},
	"caves": {
		"name": "Crystal Caves",
		"warps": [{"at": Vector3(1006, 0, 0), "to": "ravenfall", "arrive": Vector3(260, 1, -94), "label": "Blackwood\nLv. 1–10"}],
	},
}


## The wilderness of a zone: ground, camps, chests and warps.
static func create_region(zone: String) -> ForestRegion:
	return CrystalCaves.new() if zone == "caves" else ForestRegion.new()


## The warp a hero at `position` is standing in, or {}.
static func warp_at(zone: String, position: Vector3) -> Dictionary:
	for warp in ALL[zone].warps:
		if Vector2(position.x - warp.at.x, position.z - warp.at.z).length() < WARP_RADIUS:
			return warp
	return {}
