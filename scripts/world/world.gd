extends Node3D
## Root of main.tscn: the scene for every zone. It holds the town, the hero and
## the UI; in other zones the town makes way for that zone's region.

## What every zone needs. The rest of the scene is Ravenfall.
const SHARED := ["WorldEnvironment", "Sun", "Player", "TownNPCs", "CameraRig", "Inventory", "WorldMap", "MapGrid", "OcclusionFader",
	"MinimapLayer", "NpcInteraction", "NavBar", "HeroHud", "RemotePlayers", "RemoteMonsters", "SocialHud", "StallWindow", "SkillWindow"]

const TOWN_GRASS := [Color(0.38, 0.56, 0.28), Color(0.47, 0.64, 0.34)]

var _in_town := false


func _enter_tree() -> void:
	if GameManager.town_of != GameManager.player_data:
		GameManager.forget_town()  # another hero's: other chests and lairs are open
	if GameManager.zone == "ravenfall":
		_in_town = true
		$Player.add_child(AmbientMotes.create(Color(1.0, 0.85, 0.5)))
		if not GameManager.town.is_empty():
			_take_town_back()
			return
		$Floor/FloorMesh.material_override = GroundMaterial.create("grass", TOWN_GRASS[0], TOWN_GRASS[1])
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


## Building the town takes over a second, so it is kept for the way back. By now
## its parts have left the tree: they stand still until they return.
func _exit_tree() -> void:
	if not _in_town or $OcclusionFader._occluders.is_empty():  # or left before it was finished
		return
	GameManager.forget_town()
	GameManager.town_of = GameManager.player_data
	for part in _town_parts():
		remove_child(part)
		GameManager.town.append(part)


func _take_town_back() -> void:
	for part in _town_parts():
		part.free()
	for part in GameManager.town:
		add_child(part)
	GameManager.town.clear()


## The fader belongs to the town: it knows the buildings' shapes.
func _town_parts() -> Array[Node]:
	return get_children().filter(func(child: Node) -> bool: return not String(child.name) in SHARED or child.name == "OcclusionFader")


func _ready() -> void:
	if _in_town:
		get_tree().call_group("monster", "go_home")  # some were after the hero who left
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
