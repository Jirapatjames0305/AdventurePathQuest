extends Node3D
## Root of main.tscn: the scene for every zone. It holds the town, the hero and
## the UI; in other zones the town makes way for that zone's region.

## What every zone needs. The rest of the scene is Ravenfall.
const SHARED := ["WorldEnvironment", "Sun", "Player", "CameraRig", "RavenfallUI", "MapGrid", "OcclusionFader",
	"MinimapLayer", "NpcInteraction", "NavBar", "HeroHud", "RemotePlayers", "RemoteMonsters", "SocialHud"]


func _enter_tree() -> void:
	if GameManager.zone == "ravenfall":
		return
	for child in get_children():
		if not String(child.name) in SHARED:
			child.free()
	var region := Zones.create_region(GameManager.zone)
	add_child(region)
	move_child(region, 0)
	_darken()


func _ready() -> void:
	var title: String = Zones.ALL[GameManager.zone].name
	if Net.online:
		title += "  ·  Channel %d" % Net.channel
	get_tree().call_group("toaster", "show_toast", title)


## Underground: no sky and little daylight.
func _darken() -> void:
	var environment: Environment = $WorldEnvironment.environment.duplicate()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.04, 0.04, 0.07)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.82, 0.82, 0.92)
	environment.ambient_light_energy = 0.9
	environment.fog_enabled = false
	$WorldEnvironment.environment = environment
	$Sun.light_color = Color(0.95, 0.92, 1.0)
	$Sun.light_energy = 0.9
