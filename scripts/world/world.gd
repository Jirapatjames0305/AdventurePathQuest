extends Node3D
## Root of main.tscn: the scene for every zone. It holds the town, the hero and
## the UI; in other zones the town makes way for that zone's region.

## What every zone needs. The rest of the scene is Ravenfall.
const SHARED := ["WorldEnvironment", "Sun", "Player", "TownNPCs", "CameraRig", "Inventory", "WorldMap", "MapGrid", "OcclusionFader",
	"MinimapLayer", "NpcInteraction", "NavBar", "HeroHud", "RemotePlayers", "RemoteMonsters", "SocialHud"]

const TOWN_GRASS := [Color(0.38, 0.56, 0.28), Color(0.47, 0.64, 0.34)]


func _enter_tree() -> void:
	if GameManager.zone == "ravenfall":
		$Floor/FloorMesh.material_override = GroundMaterial.create("grass", TOWN_GRASS[0], TOWN_GRASS[1])
		$Player.add_child(AmbientMotes.create(Color(1.0, 0.85, 0.5)))
		return
	for child in get_children():
		if not String(child.name) in SHARED:
			child.free()
	if Zones.is_inside(GameManager.zone):
		var room := Interior.create(GameManager.zone)
		add_child(room)
		move_child(room, 0)
		$MinimapLayer.hide()
		_light_lamps()
		return
	var region := Zones.create_region(GameManager.zone)
	add_child(region)
	move_child(region, 0)
	if GameManager.zone == "caves":
		_darken()
		$Player.add_child(AmbientMotes.create(Color(0.45, 0.75, 1.0)))
	else:
		_brighten()
		$Player.add_child(AmbientMotes.create(Color(1.0, 0.98, 0.85)))


func _ready() -> void:
	get_tree().call_group("toaster", "show_toast", Zones.ALL[GameManager.zone].name)


## Underground: no sky and little daylight.
func _darken() -> void:
	var environment: Environment = $WorldEnvironment.environment.duplicate()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = CrystalCaves.DARK
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.82, 0.82, 0.92)
	environment.ambient_light_energy = 0.9
	environment.fog_enabled = false
	$WorldEnvironment.environment = environment
	$Sun.light_color = Color(0.95, 0.92, 1.0)
	$Sun.light_energy = 0.75


## In a building: no sky, a warm even light, and the lamps of the room.
func _light_lamps() -> void:
	var environment: Environment = $WorldEnvironment.environment.duplicate()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Interior.DARK
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(1.0, 0.88, 0.74)
	environment.ambient_light_energy = 0.7
	environment.fog_enabled = false
	$WorldEnvironment.environment = environment
	$Sun.rotation_degrees = Vector3(-62, 25, 0)
	$Sun.light_color = Color(1.0, 0.88, 0.7)
	$Sun.light_energy = 0.7


## The coast lies under a high sun, not in the evening light of the town.
func _brighten() -> void:
	$Sun.rotation_degrees = Vector3(-52, -70, 0)
	$Sun.light_color = Color(1.0, 0.95, 0.84)
	$Sun.light_energy = 1.2
