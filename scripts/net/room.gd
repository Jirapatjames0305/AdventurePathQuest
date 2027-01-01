class_name Room
extends SubViewport
## Server only: a town, shared by everyone in it, or one hero's (their party's)
## map of a zone. A viewport with its own 3D world, so heroes and monsters in
## different rooms never touch or see each other.

const TOWN := 0

## What every map of a zone starts with, worked out once, since building a region
## takes half a second: zone -> {shapes: [Shape3D, Transform3D] each,
## spawns: [EnemyData, position, yaw, boss] each}.
static var _plans := {}

var zone: String
## The account whose map this is, or TOWN.
var owner_account: int
var heroes := {}  # peer id -> NetHero
var monsters := {}  # id -> Monster
var empty_since := 0  # ms, if nobody is here
var _ground: RID


static func plan_all(parent: Node) -> void:
	for in_zone in Zones.ALL:
		if Zones.is_inside(in_zone):
			continue
		var region := Zones.create_region(in_zone)
		parent.add_child(region)
		var shapes := []
		for node: CollisionShape3D in region.find_children("*", "CollisionShape3D", true, false):
			shapes.append([node.shape, node.global_transform])
		_plans[in_zone] = {"shapes": shapes, "spawns": region.spawns}
		region.free()


func _init(in_zone: String, account: int) -> void:
	zone = in_zone
	owner_account = account
	own_world_3d = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED


func _ready() -> void:
	if owner_account == TOWN:
		return
	_ground = PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(_ground, PhysicsServer3D.BODY_MODE_STATIC)
	for shape in _plans[zone].shapes:
		PhysicsServer3D.body_add_shape(_ground, shape[0].get_rid(), shape[1])
	PhysicsServer3D.body_set_space(_ground, find_world_3d().space)
	for spawn in _plans[zone].spawns:
		var monster := Monster.create(spawn[0], spawn[3])
		monster.position = spawn[1]
		monster.rotation.y = spawn[2]
		add_child(monster)


func _exit_tree() -> void:
	if _ground.is_valid():
		PhysicsServer3D.free_rid(_ground)


## Nothing moves while nobody is here. The dead still come back in time.
func set_awake(awake: bool) -> void:
	PhysicsServer3D.space_set_active(find_world_3d().space, awake)
	for monster: Monster in monsters.values():
		monster.set_physics_process(awake)
		if not awake and monster.state != Monster.State.WANDER:
			monster.go_home()  # no wounded boss waits for its hunter


func title() -> String:
	var place: Dictionary = Zones.ALL[zone]
	return place.name if owner_account == TOWN else place.get("wild", place.name)
