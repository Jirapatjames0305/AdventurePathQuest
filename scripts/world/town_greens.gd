class_name TownGreens
extends Node3D
## The small places on Ravenfall's lawns: allotments, the green with the well,
## the guild's garden, the churchyard, the inn's cart yard and the guard post.
## All of it is listed here; the models are assets/buildings/greens_*.glb
## (assets/source/make_greens.py). Trees, lamps and grass keep off them.

const EAST := PI / 2.0  # turned to +x
const WEST := -PI / 2.0
const ROOF := Color(0.62, 0.3, 0.22)
const GUARD_ROOF := Color(0.32, 0.36, 0.58)
const FENCE_HEIGHT := 0.9

## Size of each piece's collider; what is not named here can be walked over.
const BLOCKS := {
	"cabbages": Vector3(1.4, 0.6, 3.0), "carrots": Vector3(1.4, 0.6, 3.0), "pumpkins": Vector3(1.4, 0.6, 3.0),
	"wheat": Vector3(1.4, 1.0, 3.0), "beans": Vector3(1.4, 1.8, 3.0),
	"flowers_warm": Vector3(2.5, 0.5, 1.1), "flowers_soft": Vector3(2.5, 0.5, 1.1), "hedge": Vector3(2.0, 0.7, 0.5),
	"scarecrow": Vector3(0.5, 2.0, 0.5), "well": Vector3(2.0, 2.6, 2.0), "washing": Vector3(4.2, 1.9, 0.7), "statue": Vector3(1.7, 2.2, 1.7),
	"hives": Vector3(1.7, 1.1, 0.7), "haystack": Vector3(2.0, 1.9, 2.0), "trough": Vector3(2.2, 1.0, 1.4), "wheels": Vector3(1.6, 0.9, 1.2),
	"barrow": Vector3(1.0, 0.9, 2.0), "guard_post": Vector3(2.0, 2.6, 2.0), "spear_rack": Vector3(1.5, 1.6, 0.8),
	"bench": Vector3(2.0, 1.0, 0.7), "cart": Vector3(1.6, 1.2, 2.6), "barrels": Vector3(1.7, 1.0, 1.7), "crates": Vector3(1.8, 1.2, 1.6),
}
## These come from assets/environments/town.
const STREET_THINGS := ["bench", "cart", "barrels", "crates"]
## High enough to hide the hero, so they fade like the buildings.
const TALL := ["well", "guard_post"]

## name -> ground it takes (x/z), fences [model, corners …], pieces [model, (x, z), turn]
const GREENS := {
	"Allotments": {
		"area": Rect2(12, 17, 14.5, 9),
		"fences": [
			["fence", Vector2(12, 20.5), Vector2(12, 17), Vector2(26.5, 17), Vector2(26.5, 20.5)],
			["fence", Vector2(12, 22.5), Vector2(12, 26), Vector2(26.5, 26), Vector2(26.5, 22.5)],
		],
		"pieces": [
			["cabbages", Vector2(13.8, 19), 0.0], ["carrots", Vector2(16.15, 19), 0.0], ["beans", Vector2(18.5, 19), 0.0],
			["pumpkins", Vector2(20.85, 19), 0.0], ["cabbages", Vector2(23.2, 19), PI],
			["pumpkins", Vector2(13.8, 24), PI], ["cabbages", Vector2(16.15, 24), 0.0], ["carrots", Vector2(18.5, 24), 0.0],
			["wheat", Vector2(20.85, 24), 0.0], ["scarecrow", Vector2(22.0, 23.9), 0.5], ["wheat", Vector2(23.2, 24), PI],
			["barrow", Vector2(25.1, 18.9), 0.3], ["barrels", Vector2(25.3, 24.8), 0.6],
			["stones", Vector2(13.6, 21.5), 0.0], ["stones", Vector2(16.6, 21.5), 0.0], ["stones", Vector2(19.6, 21.5), 0.0],
			["stones", Vector2(22.6, 21.5), 0.0], ["stones", Vector2(25.6, 21.5), 0.0],
		],
	},
	"WellGreen": {
		"area": Rect2(-37.3, -36.5, 10.3, 6),
		"pieces": [
			["well", Vector2(-30.5, -33), 0.0], ["bench", Vector2(-27.6, -33), WEST],
			["washing", Vector2(-34.8, -31.8), 0.0], ["washing", Vector2(-34.4, -35.2), PI],
			["stones", Vector2(-30.5, -30.4), EAST],
		],
	},
	"GuildGarden": {
		"area": Rect2(-26.5, -16, 9, 6),
		"fences": [["hedge", Vector2(-26.2, -11.7), Vector2(-26.2, -15.7), Vector2(-17.8, -15.7), Vector2(-17.8, -11.7)]],
		"pieces": [
			["statue", Vector2(-22, -13.2), 0.0], ["stones", Vector2(-22, -10.6), EAST],
			["flowers_warm", Vector2(-24.4, -14.4), 0.0], ["flowers_warm", Vector2(-19.6, -14.4), PI],
			["flowers_soft", Vector2(-24.4, -11.4), PI], ["flowers_soft", Vector2(-19.6, -11.4), 0.0],
		],
	},
	"Churchyard": {
		"area": Rect2(-11.8, -38.2, 4.8, 8.4),
		"fences": [["pickets", Vector2(-11.6, -35), Vector2(-11.6, -38), Vector2(-7.2, -38), Vector2(-7.2, -30), Vector2(-11.6, -30), Vector2(-11.6, -33)]],
		"pieces": [
			["hives", Vector2(-9.9, -37.2), 0.0], ["bench", Vector2(-7.9, -34), WEST], ["stones", Vector2(-10.1, -34), 0.0],
			["flowers_soft", Vector2(-8.1, -36.4), EAST], ["flowers_warm", Vector2(-8.1, -31.6), EAST],
		],
	},
	"CartYard": {
		"area": Rect2(-14, 20, 8, 8),
		"fences": [["fence", Vector2(-6, 20), Vector2(-14, 20), Vector2(-14, 28)]],
		"pieces": [
			["haystack", Vector2(-12.2, 21.8), 0.0], ["cart", Vector2(-9, 22.4), 0.7], ["wheels", Vector2(-12.9, 25.6), EAST],
			["trough", Vector2(-8.4, 27), 0.0],
		],
	},
	"GuardPost": {
		"area": Rect2(49, -11, 3.6, 3.5),
		"pieces": [["guard_post", Vector2(50.2, -9.8), 0.0], ["spear_rack", Vector2(52.1, -9.4), EAST]],
	},
}


func _ready() -> void:
	for green_name in GREENS:
		var green := Node3D.new()
		green.name = green_name
		add_child(green)
		var tall: Array[Node3D] = []
		for piece in GREENS[green_name].pieces:
			var node := _put(green, piece[0], piece[1], piece[2])
			if piece[0] in TALL:
				tall.append(node)
		for fence in GREENS[green_name].get("fences", []):
			_fence(green, fence[0], fence.slice(1))
		for node in tall:  # the fader joins the meshes of these itself
			node.reparent(self)
			node.add_to_group("fade_occluder")
		MeshMerger.merge(green)


## Whether a place lies on one of the greens, or nearer to it than `margin`.
static func covers(at: Vector3, margin: float) -> bool:
	for green_name in GREENS:
		if GREENS[green_name].area.grow(margin).has_point(Vector2(at.x, at.z)):
			return true
	return false


## The ground (x/z) under every piece and fence, where no grass grows.
static func footprints() -> Array[Rect2]:
	var rects: Array[Rect2] = []
	for green_name in GREENS:
		for piece in GREENS[green_name].pieces:
			var size: Vector3 = BLOCKS.get(piece[0], Vector3(3.0, 0.1, 0.7))  # stepping stones
			var box := Transform3D(Basis(Vector3.UP, piece[2]), Vector3(piece[1].x, 0, piece[1].y)) * AABB(-size / 2.0, size)
			rects.append(Rect2(box.position.x, box.position.z, box.size.x, box.size.z))
		for fence in GREENS[green_name].get("fences", []):
			for i in range(1, fence.size() - 1):
				rects.append(Rect2(fence[i], fence[i + 1] - fence[i]).abs().grow(0.25))
	return rects


func _put(parent: Node3D, piece: String, at: Vector2, turn: float) -> Node3D:
	var node := Node3D.new()
	node.position = Vector3(at.x, 0, at.y)
	node.rotation.y = turn
	parent.add_child(node)
	if piece in STREET_THINGS:
		DecorProps.model(node, piece, Vector3.ZERO)
	else:
		BuildingModel.add(node, "greens_" + piece, {"roof": GUARD_ROOF if piece == "guard_post" else ROOF})
	if BLOCKS.has(piece):
		BuildingModel.solid(node, [[BLOCKS[piece], Vector3.UP * BLOCKS[piece].y / 2.0]])
	return node


## A run of 2 m pieces along `corners`, stretched a little to fit.
func _fence(parent: Node3D, model: String, corners: Array) -> void:
	for i in corners.size() - 1:
		var run: Vector2 = corners[i + 1] - corners[i]
		var count := maxi(1, roundi(run.length() / 2.0))
		for k in count:
			var piece := Node3D.new()
			var at: Vector2 = corners[i] + run * (k + 0.5) / count
			piece.position = Vector3(at.x, 0, at.y)
			piece.rotation.y = -run.angle()
			piece.scale.x = run.length() / count / 2.0
			parent.add_child(piece)
			BuildingModel.add(piece, "greens_" + model, {})
		var wall := Node3D.new()
		var middle: Vector2 = corners[i] + run / 2.0
		wall.position = Vector3(middle.x, 0, middle.y)
		wall.rotation.y = -run.angle()
		parent.add_child(wall)
		BuildingModel.solid(wall, [[Vector3(run.length() + 0.15, FENCE_HEIGHT, 0.5 if model == "hedge" else 0.2), Vector3.UP * FENCE_HEIGHT / 2.0]])
	if model == "fence":
		_put(parent, "post", corners[-1], 0.0)
	elif model == "pickets":
		_put(parent, "picket_post", corners[-1], 0.0)
