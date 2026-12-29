"""Builds the models we made ourselves, and renders the item icons.

Run from the project folder:
  Blender --background --factory-startup --python assets/source/make_models.py -- [golem] [items]

golem -> assets/enemies/crystal_golem.glb   (rigged, 7 animations, faces +Z in Godot)
items -> assets/props/drops/*.glb and assets/icons/items/*.png
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WANTED = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["golem", "items"]
_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def mat(name, color, rough=0.85, glow=0.0, metal=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    _mats[name] = m
    return m


def obj(name, bm, material, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def place(bm, at, size, rot=(0, 0, 0)):
    m = Matrix.Translation(at)
    for i, a in enumerate("XYZ"):
        m = m @ Matrix.Rotation(rot[i], 4, a)
    s = size if hasattr(size, "__len__") else (size,) * 3
    bmesh.ops.transform(bm, matrix=m @ Matrix.Diagonal((*s, 1)), verts=bm.verts)


def rock(at, size, material, rot=(0, 0, 0), detail=2, rough=0.22, seed=0):
    """A faceted boulder."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    for v in bm.verts:
        v.co *= 1 + rough * noise.noise(v.co * 1.7 + Vector((seed * 7.3, seed, 0)))
    place(bm, at, size, rot)
    return obj("rock", bm, material)


def ball(at, size, material, rot=(0, 0, 0), seg=16, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 1, radius=1)
    place(bm, at, size, rot)
    return obj("ball", bm, material, smooth)


def tube(at, r1, r2, depth, material, rot=(0, 0, 0), seg=16, smooth=False, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    place(bm, at, scale, rot)
    return obj("tube", bm, material, smooth)


def crystal(at, r, height, material, rot=(0, 0, 0)):
    """Six-sided crystal standing on `at`."""
    bm = bmesh.new()
    rings = [(r * .75, 0), (r, height * .25), (r * .85, height * .72)]
    vs = [[bm.verts.new((math.cos(i * math.tau / 6) * q, math.sin(i * math.tau / 6) * q, z)) for i in range(6)] for q, z in rings]
    tip = bm.verts.new((r * .15, 0, height))
    for a, b in zip(vs, vs[1:]):
        for i in range(6):
            bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]))
    for i in range(6):
        bm.faces.new((vs[-1][i], vs[-1][(i + 1) % 6], tip))
    bm.faces.new(list(reversed(vs[0])))
    place(bm, at, 1, rot)
    return obj("crystal", bm, material)


def outline(points, thick, material, bevel=0.02, at=(0, 0, 0), rot=(0, 0, 0)):
    """A flat shape drawn in X/Z, given some thickness."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, -thick / 2, z)) for x, z in points])
    ret = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, thick, 0), verts=[g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES")
    place(bm, at, 1, rot)
    return obj("shape", bm, material)


def bent(points, radii, material, seg=8, smooth=False):
    """A tube along `points`."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        q = d.to_track_quat("Z", "Y")
        rings.append([bm.verts.new(p + q @ Vector((math.cos(a * math.tau / seg) * radii[i], math.sin(a * math.tau / seg) * radii[i], 0))) for a in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return obj("bent", bm, material, smooth)


def join(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = name
    return parts[0]


def export(path, **more):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, **more)
    print("WROTE", os.path.relpath(path, ROOT), os.path.getsize(path))


# --- Crystal Golem: 2.6 m tall at scale 1 ---

BONES = {  # name: (head, tail, parent)
    "root": ((0, 0, 0), (0, 0, .4), None),
    "body": ((0, 0, .95), (0, 0, 1.9), "root"),
    "head": ((0, -.25, 2.0), (0, -.25, 2.5), "body"),
    "arm.L": ((.85, 0, 1.85), (1.15, 0, 1.15), "body"),
    "fist.L": ((1.15, 0, 1.15), (1.2, -.1, .4), "arm.L"),
    "arm.R": ((-.85, 0, 1.85), (-1.15, 0, 1.15), "body"),
    "fist.R": ((-1.15, 0, 1.15), (-1.2, -.1, .4), "arm.R"),
    "leg.L": ((.4, 0, .9), (.45, 0, .1), "root"),
    "leg.R": ((-.4, 0, .9), (-.45, 0, .1), "root"),
}


def golem():
    reset()
    random.seed(4)
    stone = mat("Stone", (.13, .14, .2))
    pale = mat("StoneLight", (.24, .25, .34))
    blue = mat("CrystalBlue", (.06, .4, 1.0), .2, .7)
    violet = mat("CrystalViolet", (.36, .1, 1.0), .2, .6)
    parts = []

    def add(bone, *objects):
        for o in objects:
            o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1.0, "REPLACE")
            parts.append(o)

    add("body", rock((0, .02, 1.55), (.88, .66, .7), stone, seed=1), rock((0, 0, 1.0), (.58, .48, .36), pale, seed=2),
        rock((.62, 0, 1.95), (.42, .42, .34), pale, seed=3), rock((-.62, 0, 1.95), (.42, .42, .34), pale, seed=4),
        crystal((0, -.5, 1.38), .17, .5, blue, (.35, 0, 0)))
    for x, y, r, h, m, tilt in [(-.5, .28, .17, .95, blue, -.35), (.46, .3, .19, 1.1, violet, .35), (0, .42, .22, 1.35, blue, 0),
                                (-.2, .5, .12, .75, violet, -.15), (.24, .52, .12, .7, blue, .2), (.78, .1, .1, .55, blue, .6), (-.78, .1, .1, .5, violet, -.6)]:
        add("body", crystal((x, y, 1.9), r, h, m, (-.45, tilt, 0)))
    add("head", rock((0, -.36, 2.16), (.4, .36, .34), pale, seed=5), rock((0, -.62, 1.99), (.28, .16, .12), stone, seed=6),
        rock((0, -.62, 2.33), (.36, .14, .09), stone, seed=7),
        ball((.15, -.7, 2.2), (.075, .05, .055), blue, seg=8), ball((-.15, -.7, 2.2), (.075, .05, .055), blue, seg=8),
        crystal((0, -.3, 2.4), .1, .42, violet, (.2, 0, 0)))
    for s, side in ((1, "L"), (-1, "R")):
        add("arm." + side, rock((s * 1.02, 0, 1.52), (.27, .27, .42), stone, (0, s * -.35, 0), seed=8 + s))
        add("fist." + side, rock((s * 1.2, -.06, .8), (.4, .42, .5), pale, seed=12 + s), rock((s * 1.2, -.32, .5), (.32, .22, .2), stone, seed=15 + s),
            crystal((s * 1.42, .02, .95), .12, .5, blue, (0, s * 1.0, 0)), crystal((s * 1.36, .22, .8), .09, .38, violet, (-.6, s * .9, 0)))
        add("leg." + side, rock((s * .42, 0, .58), (.3, .3, .4), stone, seed=20 + s), rock((s * .46, -.1, .17), (.36, .44, .2), pale, seed=23 + s))
    body = join(parts, "CrystalGolem")
    for v in body.data.vertices:
        v.co.z = max(v.co.z, 0)

    arm = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature"))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (head, tail, parent) in BONES.items():
        b = arm.data.edit_bones.new(name)
        b.head, b.tail = head, tail
        if parent:
            b.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    body.parent = arm
    body.modifiers.new("Armature", "ARMATURE").object = arm

    rest = {n: b.matrix_local.to_3x3() for n, b in arm.data.bones.items()}

    def pose(frame, turns, move=(0, 0, 0)):
        """`turns`: bone -> degrees about the world X, Y, Z axes; `move`: root offset."""
        for n, pb in arm.pose.bones.items():
            pb.rotation_mode = "QUATERNION"
            x, y, z = (math.radians(a) for a in turns.get(n, (0, 0, 0)))
            world = Matrix.Rotation(z, 3, "Z") @ Matrix.Rotation(y, 3, "Y") @ Matrix.Rotation(x, 3, "X")
            pb.rotation_quaternion = (rest[n].inverted() @ world @ rest[n]).to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if n == "root":
                pb.location = rest[n].inverted() @ Vector(move)
                pb.keyframe_insert("location", frame=frame)

    # +X turns things toward the front (-Y) when they hang down, so arms swing back with it.
    clips = {
        "Idle": [(1, {}), (24, {"body": (3, 0, 0), "head": (-3, 0, 0), "arm.L": (0, -4, 0), "arm.R": (0, 4, 0)}, (0, 0, -.03)), (48, {})],
        "Walk": [(1, {"leg.L": (-26, 0, 0), "leg.R": (26, 0, 0), "arm.L": (22, 0, 0), "arm.R": (-22, 0, 0), "body": (6, 0, 5)}),
                 (9, {"body": (6, 0, 0)}, (0, 0, .08)),
                 (17, {"leg.L": (26, 0, 0), "leg.R": (-26, 0, 0), "arm.L": (-22, 0, 0), "arm.R": (22, 0, 0), "body": (6, 0, -5)}),
                 (25, {"body": (6, 0, 0)}, (0, 0, .08)),
                 (33, {"leg.L": (-26, 0, 0), "leg.R": (26, 0, 0), "arm.L": (22, 0, 0), "arm.R": (-22, 0, 0), "body": (6, 0, 5)})],
        "Punch": [(1, {}), (12, {"body": (-4, 0, -28), "arm.R": (45, 0, 0), "fist.R": (-60, 0, 0)}),
                  (17, {"body": (14, 0, 30), "arm.R": (-85, 0, 0), "fist.R": (-8, 0, 0), "leg.R": (-14, 0, 0)}, (0, -.25, 0)),
                  (22, {"body": (12, 0, 26), "arm.R": (-78, 0, 0)}, (0, -.22, 0)), (34, {})],
        "Slam": [(1, {}), (22, {"body": (-18, 0, 0), "head": (-10, 0, 0), "arm.L": (-165, 0, 0), "arm.R": (-165, 0, 0)}, (0, .05, .06)),
                 (28, {"body": (-20, 0, 0), "head": (-10, 0, 0), "arm.L": (-172, 0, 0), "arm.R": (-172, 0, 0)}, (0, .05, .08)),
                 (33, {"body": (38, 0, 0), "head": (-20, 0, 0), "arm.L": (-62, 0, 0), "arm.R": (-62, 0, 0), "leg.L": (-12, 0, 0), "leg.R": (12, 0, 0)}, (0, -.15, -.1)),
                 (42, {"body": (36, 0, 0), "head": (-20, 0, 0), "arm.L": (-60, 0, 0), "arm.R": (-60, 0, 0)}, (0, -.15, -.1)), (58, {})],
        "Roar": [(1, {}), (10, {"body": (14, 0, 0), "arm.L": (-20, 0, 0), "arm.R": (-20, 0, 0)}, (0, 0, -.06)),
                 (18, {"body": (-16, 0, 0), "head": (-22, 0, 0), "arm.L": (10, -48, 0), "arm.R": (10, 48, 0)}, (0, 0, .04)),
                 (24, {"body": (-16, 0, 4), "head": (-20, 0, 8), "arm.L": (10, -52, 0), "arm.R": (10, 52, 0)}, (0, 0, .04)),
                 (30, {"body": (-16, 0, -4), "head": (-20, 0, -8), "arm.L": (10, -48, 0), "arm.R": (10, 48, 0)}, (0, 0, .04)), (44, {})],
        "Hit": [(1, {}), (4, {"body": (-14, 0, 8), "head": (-12, 0, 0), "arm.L": (-14, 0, 0), "arm.R": (-14, 0, 0)}, (0, .1, 0)), (14, {})],
        "Death": [(1, {}), (10, {"body": (-12, 0, 6), "head": (-14, 0, 0)}, (0, .08, 0)),
                  (24, {"body": (32, 0, 0), "head": (24, 0, 0), "arm.L": (-24, 0, 0), "arm.R": (-24, 0, 0), "leg.L": (-40, 0, 0), "leg.R": (-40, 0, 0)}, (0, 0, -.32)),
                  (38, {"root": (84, 0, 0), "head": (8, 0, 0), "arm.L": (-30, -20, 0), "arm.R": (-30, 20, 0)}, (0, .5, .5)),
                  (42, {"root": (82, 0, 0), "head": (8, 0, 0), "arm.L": (-28, -22, 0), "arm.R": (-28, 22, 0)}, (0, .5, .53)),
                  (46, {"root": (84, 0, 0), "head": (8, 0, 0), "arm.L": (-30, -24, 0), "arm.R": (-30, 24, 0)}, (0, .5, .5))],
    }
    bpy.context.scene.render.fps = 30
    data = arm.animation_data_create()
    for name, keys in clips.items():
        data.action = bpy.data.actions.new(name)
        for key in keys:
            pose(*key)
        track = data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 1, data.action)
        strip.action_slot = data.action_slot
        track.mute = True
        data.action = None
    pose_clear(arm)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    body.select_set(True)
    export(ROOT + "/assets/enemies/crystal_golem.glb", export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True)


def pose_clear(arm):
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()


# --- Items: about 0.5 m, standing on the ground, front toward -Y ---

def drop_slime_gel():
    g = mat("Gel", (.18, .75, .16), .12, .15)
    return [ball((0, 0, .17), (.26, .24, .17), g), ball((.02, 0, .33), (.13, .12, .11), g), ball((-.08, -.17, .28), (.045, .02, .045), mat("Shine", (.85, 1, .8), .2, .6))]


def drop_wolf_pelt():
    """A rolled hide, tied with cord, tail hanging out."""
    f, l, c = mat("Fur", (.2, .21, .26), 1), mat("FurLight", (.55, .52, .48), 1), mat("Cord", (.4, .2, .07), .9)
    out = [tube((0, 0, .17), .165, .165, .5, f, (0, math.pi / 2, 0), 14)]
    for q in (1, -1):
        out += [tube((q * .252, 0, .17), .135 - i * .04, .135 - i * .04, .012 + i * .012, (l, f, l)[i], (0, math.pi / 2, 0), 14) for i in range(3)]
        out.append(bent([(q * .13, math.cos(a * math.tau / 14) * .172, .17 + math.sin(a * math.tau / 14) * .172) for a in range(15)], [.018] * 15, c, 6))
    out.append(outline([(-.27, 0), (.25, 0), (.27, .07), (.14, .1), (.02, .075), (-.12, .105), (-.25, .08)], .05, l, .01, (0, -.16, .2), (-.35, 0, 0)))
    out.append(bent([(.2, -.1, .1), (.32, -.16, .07), (.42, -.18, .1), (.49, -.18, .19)], [.05, .07, .06, .005], f, 8))
    return out


def drop_boar_tusk():
    i, g = mat("Ivory", (.85, .75, .55), .45), mat("Gum", (.35, .14, .1), .8)
    p = [(-.18, 0, .06), (-.02, 0, .08), (.12, 0, .17), (.18, 0, .32), (.15, 0, .48)]
    return [bent(p, [.09, .085, .07, .045, .004], i, 10, True), bent([(-.24, 0, .055), (-.15, 0, .063)], [.1, .098], g, 10)]


def drop_bat_wing():
    m, b = mat("Membrane", (.32, .14, .3), .8), mat("Bone", (.14, .1, .15), .8)
    pts = [(-.24, .1), (-.12, .42), (.02, .5), (.3, .36), (.2, .26), (.17, .13), (.07, .17), (-.02, .04), (-.1, .13)]
    out = [outline(pts, .025, m, .005)]
    for a in ((.3, .36), (.17, .13), (-.02, .04)):
        out.append(bent([(0.02, 0, .5), (a[0] * .5 + .02, -.01, (a[1] + .52) / 2), (a[0], 0, a[1])], [.02, .016, .006], b, 6))
    return out + [bent([(-.26, 0, .06), (-.13, 0, .4), (.02, 0, .51)], [.03, .027, .022], b, 6), ball((.02, 0, .52), .035, b, seg=8)]


def drop_spider_silk():
    s, w = mat("Silk", (.85, .87, .92), .6), mat("Wood", (.34, .19, .09), .8)
    out = [tube((0, 0, .03), .17, .17, .06, w, seg=12), tube((0, 0, .45), .17, .17, .06, w, seg=12), tube((0, 0, .24), .05, .05, .4, w)]
    for i in range(7):
        z, r = .09 + i * .05, .11 + .035 * math.sin(math.pi * (i + .5) / 7)
        out.append(bent([(math.cos(a * math.tau / 14) * r, math.sin(a * math.tau / 14) * r, z + a * .0035) for a in range(15)], [.03] * 15, s, 6, True))
    return out


def drop_mushroom_cap():
    r, c, w = mat("Cap", (.72, .07, .06), .5), mat("Stem", (.85, .76, .6), .8), mat("Dots", (.95, .9, .82), .7)
    out = [tube((0, 0, .13), .09, .07, .26, c, seg=12, smooth=True), ball((0, 0, .27), (.27, .27, .19), r), tube((0, 0, .235), .255, .2, .05, c, (math.pi, 0, 0), smooth=True)]
    for a, e, s in ((-1.5, .5, .05), (-.6, .75, .04), (-2.5, .8, .042), (-1.7, 1.15, .035), (.6, .5, .04), (2.6, .5, .04)):
        out.append(ball((math.cos(a) * math.cos(e) * .265, math.sin(a) * math.cos(e) * .265, .27 + math.sin(e) * .187), s, w, seg=8))
    return out


def drop_beetle_shell():
    s, d = mat("Shell", (.06, .36, .2), .25, 0, .3), mat("ShellDark", (.04, .06, .06), .6)
    out = [ball((0, .02, .24), (.21, .11, .26), d)]
    for q in (1, -1):
        out.append(ball((q * .1, -.03, .23), (.125, .1, .25), s, (0, q * -.12, 0)))
        out.append(tube((q * .17, -.05, .46), .035, .002, .13, s, (0, q * .5, 0), 6))
    return out


def drop_treant_bark():
    b, i, l = mat("Bark", (.2, .11, .055), 1), mat("Inner", (.62, .42, .22), .8), mat("Leaf", (.16, .42, .1), .8)
    out = []
    for x, z, h, t in ((-.11, .22, .42, .1), (.05, .25, .5, -.04), (.18, .19, .34, -.2)):
        out += [outline([(-.075, -h / 2), (.06, -h / 2 + .03), (.08, h / 2 - .05), (.02, h / 2), (-.06, h / 2 - .04)], .08, b, .012, (x, 0, z), (0, t, 0)),
                outline([(-.045, -h / 2 + .05), (.035, -h / 2 + .07), (.045, h / 2 - .1), (-.035, h / 2 - .09)], .02, i, .004, (x, -.045, z), (0, t, 0))]
    return out + [outline([(0, 0), (.07, .06), (.08, .15), (0, .24), (-.05, .14), (-.04, .05)], .02, l, .004, (.12, -.07, .3), (0, .6, 0))]


def drop_bear_claw():
    c, f = mat("Claw", (.09, .075, .07), .3), mat("Paw", (.27, .15, .08), 1)
    out = [rock((0, .02, .36), (.23, .13, .15), f, seed=3, rough=.12)]
    for x in (-.15, -.05, .05, .15):
        k = abs(x)
        out.append(bent([(x, -.05, .32 - k * .2), (x * 1.12, -.12, .2 - k * .2), (x * 1.16, -.11, .1 + k * .1), (x * 1.1, -.05, .03 + k * .2)], [.05, .042, .025, .002], c, 8, True))
    return out


def drop_crystal_shard():
    b, v = mat("CrystalBlue", (.06, .4, 1), .12, .3), mat("CrystalViolet", (.36, .1, 1), .12, .3)
    return [crystal((0, 0, 0), .1, .52, b, (0, .06, 0)), crystal((.08, -.02, 0), .07, .34, v, (0, .5, 0)), crystal((-.08, -.02, 0), .07, .36, b, (0, -.45, 0)), crystal((-.01, -.08, 0), .05, .22, v, (.4, 0, 0))]


def drop_golem_core():
    s, c = mat("Stone", (.13, .14, .2), .9), mat("Core", (.05, .5, 1), .15, .7)
    out = [rock((0, 0, .27), .17, c, detail=2, rough=.05)]
    for i in range(6):
        a = i * math.tau / 6 + .26
        out.append(rock((math.cos(a) * .19, .03, .27 + math.sin(a) * .19), (.085, .11, .085), s, seed=i, detail=1))
    return out


def _bottle(color, body, height):
    gl, cork = mat("Liquid", color, .08, .25), mat("Cork", (.5, .3, .14), .9)
    neck = mat("Glass", (.75, .88, .92), .08)
    return [ball((0, 0, body[2]), body, gl), tube((0, 0, body[2] * 1.9 + .02), .065, .055, height, neck, smooth=True), tube((0, 0, body[2] * 1.9 + .02 + height / 2), .08, .08, .03, neck, smooth=True),
            tube((0, 0, body[2] * 1.9 + .05 + height / 2), .05, .058, .08, cork, smooth=True), ball((-.35 * body[0], -.86 * body[1], body[2] * 1.3), (.03, .015, .05), mat("Shine", (1, 1, 1), .1, .9), seg=8)]


def small_potion():
    return _bottle((.8, .05, .05), (.15, .15, .15), .12)


def greater_potion():
    return _bottle((.85, .04, .22), (.21, .19, .2), .12) + [bent([(math.cos(a * math.tau / 16) * .075, math.sin(a * math.tau / 16) * .075, .42) for a in range(17)], [.014] * 17, mat("Gold", (.9, .6, .15), .3, 0, .8), 6, True)]


def elixir():
    g = mat("Gold", (.9, .6, .15), .3, 0, .8)
    return _bottle((.95, .6, .06), (.18, .16, .23), .1) + [crystal((q * .17, 0, .3), .03, .17, g, (0, q * .55, 0)) for q in (1, -1)] + [tube((0, 0, .025), .13, .1, .05, g, seg=12)]


def _sword(blade, guard, width):
    g, w = mat("Guard", *guard), mat("Grip", (.24, .11, .05), .9)
    return [outline([(-width, .2), (width, .2), (width * .9, .72), (0, .86), (-width * .9, .72)], .045, mat("Blade", *blade), .018),
            outline([(-.14, .16), (.14, .16), (.16, .2), (.12, .22), (-.12, .22), (-.16, .2)], .07, g, .012), tube((0, 0, .1), .028, .028, .16, w, seg=8), ball((0, 0, .02), .045, g, seg=10)]


def rusty_sword():
    r = mat("Rust", (.42, .16, .05), 1)
    return _sword(((.42, .33, .28), .75, 0, .4), ((.3, .2, .13), .8, 0, .3), .05) + [ball((x, -.022, z), (.016, .006, s), r, seg=8) for x, z, s in ((.02, .34, .035), (-.015, .5, .045), (.015, .66, .03))]


def reinforced_sword():
    return _sword(((.62, .68, .76), .22, 0, .75), ((.85, .55, .14), .3, 0, .8), .062) + [outline([(-.012, .24), (.012, .24), (.008, .68), (-.008, .68)], .055, mat("Fuller", (.3, .36, .45), .3, 0, .7), .003), rock((0, -.03, .19), .032, mat("Gem", (.1, .45, 1), .1, .8), detail=1, rough=0)]


def gold():
    g, d = mat("Gold", (.95, .6, .1), .28, 0, .75), mat("GoldDark", (.6, .34, .05), .4, 0, .7)
    out = []
    for x, y, z, t in ((0, 0, .03, 0), (.02, .01, .08, 0), (-.01, 0, .13, 0), (-.2, -.06, .03, 0), (.2, -.08, .03, 0)):
        out += [tube((x, y, z), .12, .12, .045, g, seg=20), tube((x, y, z + .02), .085, .085, .02, d, seg=20)]
    return out + [tube((.06, -.15, .16), .13, .13, .045, g, (1.25, 0, .15), 20), tube((.057, -.172, .167), .092, .092, .02, d, (1.25, 0, .15), 20)]


ITEMS = [drop_slime_gel, drop_wolf_pelt, drop_boar_tusk, drop_bat_wing, drop_spider_silk, drop_mushroom_cap, drop_beetle_shell, drop_treant_bark,
         drop_bear_claw, drop_crystal_shard, drop_golem_core, small_potion, greater_potion, elixir, rusty_sword, reinforced_sword, gold]


def items():
    for make in ITEMS:
        reset()
        name = make.__name__.removeprefix("drop_")
        thing = join(make(), name)
        thing.select_set(True)
        export("%s/assets/props/drops/%s.glb" % (ROOT, name), export_animations=False)
        icon(thing, "%s/assets/icons/items/%s.png" % (ROOT, name), "sword" in name)


def icon(thing, path, tilted):
    scene = bpy.context.scene
    if tilted:
        thing.rotation_euler.y = math.radians(42)
        bpy.context.view_layer.update()
    pts = [thing.matrix_world @ v.co for v in thing.data.vertices]
    view = Vector((.25, -1, .42) if not tilted else (0, -1, .05)).normalized()
    turn = view.to_track_quat("Z", "Y")
    flat = [turn.inverted() @ p for p in pts]
    low = Vector([min(p[i] for p in flat) for i in range(3)])
    high = Vector([max(p[i] for p in flat) for i in range(3)])
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(high.x - low.x, high.y - low.y) * 1.12
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = turn
    cam.location = turn @ ((low + high) / 2) + view * 4
    scene.collection.objects.link(cam)
    scene.camera = cam
    for energy, rot, color in ((2.3, (.75, -.35, -.5), (1, .95, .85)), (.7, (1.2, 0, 1.1), (.7, .82, 1)), (.8, (-1.0, 0, .3), (.9, .95, 1))):
        light = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
        light.data.energy, light.data.color, light.rotation_euler = energy, color, rot
        scene.collection.objects.link(light)
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    back = next((n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if back:
        back.inputs[0].default_value = (.55, .6, .7, 1)
        back.inputs[1].default_value = .35
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


if "golem" in WANTED:
    golem()
if "items" in WANTED:
    items()
