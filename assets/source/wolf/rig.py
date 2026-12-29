"""Wolf, step 3: the game model. Takes the full sculpt that fur.py wrote, gives it chunkier proportions, reduces it, bakes colour
and fur relief into textures, and adds the bones and five clips.
blender -b --factory-startup --python rig.py -- OUT.glb [alpha]"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body as B, fur as F
from body import K, SOLE, MID
V = Vector; HERE = F.WORK; ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT, ALPHA = ARGS[0], "alpha" in ARGS
FPS, SIZE, TRIS = 30, 1024, 13000
HEEL, KNUCKLE, TIP = .04, .035, .11
LID_TURN = math.radians(100); TAIL_UP = {"tail1": 24, "tail2": 8, "tail3": 6}

def chunky(P):
    """Bigger head and paws, shorter legs: stands better beside the Knight."""
    P = np.array(P, float); y = SOLE - P[:, 2] / K; x = -P[:, 1] / K + MID; u, v = F.headuv(x, y); w = F.ease(-120, 40, u) * (x > 1050) * F.ease(-330, -200, v)
    for x0, s in B.PAWS:
        k = (np.abs(x - x0) < 110) * F.ease(1150, 1225, y); c = np.where(P[:, :1] > 0, 1, -1) * [s * K, 0, 0] + [0, -(x0 + 10 - MID) * K, 0]; P = P + (P - c) * (k * .20)[:, None]
    P = P + (P - B.P(1235, 330)) * (w * .16)[:, None]; z = P[:, 2]; P[:, 2] = np.where(z < .52, z * .86, z - .52 * .14); return P
def at(x, y, side=0): return V(chunky(B.P(x, y, side)[None])[0])
def head_at(u, v, side=0): return at(B.HEAD_O[0] + u * B.HEAD_A[0] + v * B.HEAD_A[1], B.HEAD_O[1] + u * B.HEAD_A[1] - v * B.HEAD_A[0], side)

LID_AXIS = {}
def bones():
    out = {"root": (V((0, 0, 0)), V((0, 0, .3)), None), "hips": (at(330, 470), at(620, 480), "root"), "chest": (at(620, 480), at(980, 470), "hips"), "ribs": (at(800, 520), at(800, 400), "chest"),
           "neck": (at(1000, 460), at(1225, 330), "chest"), "mane": (at(1040, 330), at(900, 280), "neck"), "bib": (at(1130, 520), at(1060, 740), "neck"), "head": (at(1225, 330), at(1500, 390), "neck"),
           "jaw": (head_at(186, -122), head_at(330, -95), "head"), "tail1": (at(222, 480), at(168, 640), "hips"), "tail2": (at(168, 640), at(178, 840), "tail1"), "tail3": (at(178, 840), at(222, 1106), "tail2")}
    legs = {}
    for s, side in ((1, "L"), (-1, "R")):
        out["ear." + side] = (at(*B.EAR["base"][:2], s * B.EAR["base"][2]), at(*B.EAR["tip"][:2], s * B.EAR["tip"][2]), "head")
        eye = head_at(B.EYE[0], B.EYE[1], s * B.EYE[2]); a = math.radians(B.LOOK); LID_AXIS["lid." + side] = V((math.cos(a), s * math.sin(a), 0)); out["lid." + side] = (eye, eye + V((0, 0, .05)), "head")
        for leg, up, pts in (("F", "chest", ((1000, 570, 108), (912, 765, 98), (882, 1085, 84), (892, 1275, 86))), ("H", "hips", ((330, 590, 92), (398, 785, 96), (268, 1030, 94), (352, 1275, 95)))):
            j = [at(x, y, s * w) for x, y, w in pts]; j[3].z = 0; n = leg + side; legs[n] = tuple(j)
            out["upper" + n] = (j[0], j[1], up); out["lower" + n] = (j[1], j[2], "upper" + n); out["paw" + n] = (j[2], j[3], "lower" + n); out["toe" + n] = (j[3] - V((0, KNUCKLE, 0)), j[3] - V((0, TIP, 0)), "paw" + n)
    return out, legs
BONES, LEGS = bones(); NAMES = list(BONES)

def weights(P, root, jaw):
    """Bone weights from where a point sits on the measured body. A lock follows the skin at its root."""
    n = len(P); W = np.zeros((n, len(NAMES))); I = NAMES.index
    if jaw: W[:, I("jaw")] = 1; return W
    e = F.ease; Q = P * .35 + root * .65; x, y, s = F.px(Q); x1, y1, _ = F.px(P); u, v = F.headuv(x, y); u1, v1 = F.headuv(x1, y1); left = P[:, 0] > 0
    def tube(rows):
        r = B.dense(rows, 6); c = r[:, 4] if r.shape[1] > 4 else 0; return (np.sqrt((x[:, None] - r[:, 0]) ** 2 + (y[:, None] - r[:, 1]) ** 2 + (s[:, None] - c) ** 2) - np.minimum(r[:, 2], 70)).min(1)
    chest = e(480, 760, x); body = {"hips": 1 - chest, "chest": chest}
    neck = e(985, 1130, x + .35 * (420 - y)); head = np.maximum(e(-75, 25, u) * (v > -230), 0) * e(1120, 1190, x)
    head = np.where((u1 > 60) & (v1 > -235), 1, head)
    ax = np.array(B.EAR["tip"][:2], float) - B.EAR["base"][:2]; et = ((x1 - B.EAR["base"][0]) * ax[0] + (y1 - B.EAR["base"][1]) * ax[1]) / ax.dot(ax); near = np.hypot(x1 - B.EAR["base"][0] - ax[0] * et, y1 - B.EAR["base"][1] - ax[1] * et)
    head = np.where((near < 92) & (et > .02) & (F.px(P)[2] > 40) & (v1 > 40), 1, head)          # the ears stand on the head, not on the neck
    fore, hind = (1 - e(12, 60, tube(B.FORE))) * e(585, 760, y) * (x < 1040), (1 - e(12, 60, tube(B.HIND))) * e(545, 740, y) * (x < 520)
    fore, hind = np.maximum(fore, e(820, 880, y) * (x > 620)), np.maximum(hind, e(860, 900, y) * (x < 620))          # below the belly all is leg
    rx, ry, rs = F.px(root); r = B.dense(B.TAIL, 6); td = (np.sqrt((rx[:, None] - r[:, 0]) ** 2 + (ry[:, None] - r[:, 1]) ** 2 + rs[:, None] ** 2) - r[:, 2]).min(1)
    tail = (1 - e(6, 26, td)) * e(470, 580, y) * (rx < 262) * (rs < 60); hind = hind * (1 - tail)
    ribs = .55 * np.exp(-((x - 800) / 170) ** 2) * e(330, 460, y) * (1 - np.maximum(fore, hind))
    mane = .6 * e(870, 960, x) * (1 - e(1090, 1180, x)) * (1 - e(330, 450, y)); bib = .6 * e(1000, 1080, x) * e(560, 700, y) * (1 - e(50, 110, s))
    rest = np.ones(n)
    def put(name, w): W[:, I(name)] += w
    for k, w in (("head", head),): put(k, rest * w); rest = rest * (1 - w)
    ear = e(.12, .4, et) * (near < 92) * (F.px(P)[2] > 45)
    for sd, m in (("L", left), ("R", ~left)): w = W[:, I("head")] * ear * m; W[:, I("ear." + sd)] += w; W[:, I("head")] -= w
    for nme, w in (("mane", mane), ("bib", bib), ("neck", neck)): put(nme, rest * w); rest = rest * (1 - w)
    t2, t3 = e(600, 690, y), e(800, 890, y); put("tail1", rest * tail * (1 - t2)); put("tail2", rest * tail * t2 * (1 - t3)); put("tail3", rest * tail * t3); rest = rest * (1 - tail)
    for leg, w, knee, foot, px0 in (("F", fore, (735, 800), (1050, 1120), 892), ("H", hind, (740, 830), (1000, 1065), 352)):
        a, b = e(*knee, y), e(*foot, y); c = e(px0 + 22, px0 + 48, x1) * e(1170, 1215, y1)
        for sd, m in (("L", left), ("R", ~left)):
            k = rest * w * m; put("upper" + leg + sd, k * (1 - a)); put("lower" + leg + sd, k * a * (1 - b)); put("paw" + leg + sd, k * a * b * (1 - c)); put("toe" + leg + sd, k * a * b * c)
        rest = rest * (1 - w)
    put("ribs", rest * ribs); rest = rest * (1 - ribs)
    for k, w in body.items(): put(k, rest * w)
    return W / W.sum(1, keepdims=True)

def coords(o): P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", P); return P.reshape(-1, 3)
def place(o, P): o.data.vertices.foreach_set("co", np.asarray(P, float).ravel()); o.data.update()
def only(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[-1]

def make_mesh():
    bpy.ops.wm.open_mainfile(filepath=HERE + ("/alpha_wolf.blend" if ALPHA else "/fur_wolf.blend"))
    for o in list(bpy.data.objects):
        if o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o)
    D = bpy.data.objects; high = [D["body"], D["jaw"]]; eyes = [o for o in D if o.name.startswith("Sphere")]; low = []
    uncut = D["uncut"]; uncut.matrix_world = Matrix(); place(uncut, chunky(coords(uncut)))
    for o in high:                                                                    # reduce
        o.matrix_world = Matrix(); P = coords(o); R = np.empty(len(P) * 3); o.data.attributes["Root"].data.foreach_get("vector", R); R = R.reshape(-1, 3)
        c = o.copy(); c.data = o.data.copy(); c.name = "low_" + o.name; bpy.context.collection.objects.link(c); jaw = o.name == "jaw"
        x, y, s = F.px(P); u, v = F.headuv(x, y); H0 = B.P(1225, 330); G = np.zeros(len(P)) if jaw else F.ease(-40, 90, u) * (x > 1130) * (y < 600) * .8; L = P + (P - H0) * G[:, None]
        place(c, L); m = c.modifiers.new("d", "DECIMATE"); m.ratio = (900 if jaw else TRIS) / (2 * len(P))                    # done on an enlarged head, so the face keeps more triangles
        only(c); bpy.ops.object.modifier_apply(modifier="d"); q = coords(c)
        tree = KDTree(len(P)); [tree.insert(p, i) for i, p in enumerate(L)]; tree.balance(); near = [tree.find(p)[1] for p in q]; q = P[near] + (q - L[near]) / (1 + G[near])[:, None]
        W = weights(q, R[near], jaw); E = np.array([e.vertices[:] for e in c.data.edges]); cnt = np.maximum(np.bincount(E.ravel(), minlength=len(q)), 1)[:, None]
        if not jaw:
            for _ in range(6): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); W = .5 * W + .5 * S / cnt
        low.append((c, W)); place(o, chunky(P)); place(c, chunky(q)); print("LOW", c.name, len(c.data.polygons))
    for i, o in enumerate(eyes):                                                      # eyeball and lid
        side = "R" if i == 0 else "L"; s = -1 if i == 0 else 1; r = B.EYE[3] * K * 1.16; c0 = np.array(BONES["lid." + side][0]); P = coords(o) * 1.16 + c0; o.matrix_world = Matrix(); place(o, P); high.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=c0); c = bpy.context.object; c.name = "low_eye" + side; bpy.ops.object.transform_apply(); W = np.zeros((len(c.data.vertices), len(NAMES))); W[:, NAMES.index("head")] = 1; low.append((c, W))
        ax = np.array(LID_AXIS["lid." + side]); out = np.array([s * math.sin(math.radians(B.LOOK)), -math.cos(math.radians(B.LOOK)), 0]); up = np.array([0, 0, 1.]); pts, faces = [], []
        for j in range(7):
            a = math.radians(47 + 105 * j / 6)
            for k in range(9): b = math.radians(-80 + 20 * k); pts.append(c0 + r * 1.055 * (math.sin(b) * ax + math.cos(b) * (math.cos(a) * out + math.sin(a) * up)))
        for j in range(6):
            for k in range(8): q = j * 9 + k; faces.append((q, q + 1, q + 10, q + 9))
        me = bpy.data.meshes.new("lid"); me.from_pydata([p.tolist() for p in pts], [], faces); d = bpy.data.objects.new("low_lid" + side, me); bpy.context.collection.objects.link(d); me.update()
        if np.dot(me.polygons[20].normal, out + up) < 0: me.flip_normals()
        W = np.zeros((len(pts), len(NAMES))); W[:, NAMES.index("lid." + side)] = 1; low.append((d, W))
    # --- one unwrap for all, with the face drawn larger ---
    kept = []
    for c, W in low:
        P = coords(c); kept.append(P); x, y, s = F.px(P); u, v = F.headuv(x, y); face = (u > 40) & (x > 1150) & (y < 560)
        place(c, P * np.where(face.mean() > .5, 1.7, 1) if c.name != "low_body" else P + (P - np.array(BONES["head"][0])) * (F.ease(-40, 90, u) * (x > 1130) * (y < 600) * .7)[:, None])
        for p in c.data.polygons: p.use_smooth = True
    only(*[c for c, _ in low]); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=.003, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    for (c, _), P in zip(low, kept): place(c, P)
    # --- bake ---
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.device = "CPU"
    raw = bpy.data.materials.new("raw"); raw.use_nodes = True; t = raw.node_tree; t.nodes.clear(); a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Col"; e = t.nodes.new("ShaderNodeEmission"); m = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(a.outputs["Color"], e.inputs["Color"]); t.links.new(e.outputs[0], m.inputs[0])
    for o in high + [uncut]: o.data.materials.clear(); o.data.materials.append(raw)
    name = "AlphaColor" if ALPHA else "WolfColor"
    color, relief = bpy.data.images.new(name, SIZE, SIZE), bpy.data.images.new(name.replace("Color", "Relief"), SIZE, SIZE); relief.colorspace_settings.name = "Non-Color"
    mats = {}
    for n, rough in (("Fur", .9), ("Eye", .3)):
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = rough; i = t.nodes.new("ShaderNodeTexImage"); i.image = color; t.links.new(i.outputs[0], b.inputs["Base Color"])
        j = t.nodes.new("ShaderNodeTexImage"); j.image = relief; k = t.nodes.new("ShaderNodeNormalMap"); k.inputs["Strength"].default_value = 1
        if n == "Fur": t.links.new(j.outputs[0], k.inputs["Color"]); t.links.new(k.outputs[0], b.inputs["Normal"])
        if n == "Eye" and ALPHA: b.inputs["Emission Color"].default_value = (1, .06, .02, 1); b.inputs["Emission Strength"].default_value = .7
        m.use_backface_culling = True; mats[n] = (m, i, j)
    H = {o.name: o for o in high}; first = True
    body = low[0][0]; k = int(np.linalg.norm(coords(body) - np.array(head_at(112, 92)), axis=1).argmin()); loop = next(l.index for l in body.data.loops if l.vertex_index == k); brow = body.data.uv_layers.active.data[loop].uv.copy()
    for c, _ in low:
        if "lid" in c.name:                                                           # the lids are plain, in the grey of the forehead
            c.data.materials.clear(); c.data.materials.append(mats["Fur"][0])
            for l in c.data.uv_layers.active.data: l.uv = brow
            continue
        eye = "eye" in c.name; c.data.materials.clear(); m, i, j = mats["Eye" if eye else "Fur"]; c.data.materials.append(m)
        src = H[c.name[4:]] if not eye else eyes[0 if c.name.endswith("R") else 1]
        for kind, node in (("EMIT", i), ("NORMAL", j)):
            for mm, ii, jj in mats.values(): mm.node_tree.nodes.active = ii if kind == "EMIT" else jj
            passes = [(src, .035, 0), (src, .02, .04)] + ([(uncut, .004, .007)] if kind == "NORMAL" and not eye else [])       # wide first, so that no spot is missed; then close
            for one, (s, cage, ray) in enumerate(passes):
                for o in high + [uncut]: o.hide_render = o is not s
                only(s, c); bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=ray, margin=6, use_clear=first and one == 0)
        first = False
    only(*[c for c, _ in low][::-1]); W = np.vstack([w for _, w in low]); bpy.ops.object.join()
    wolf = bpy.context.object                                                          # join keeps the active mesh first
    for o in high + [uncut]: bpy.data.objects.remove(o)
    for im in (color, relief): im.filepath_raw = "%s/%s.png" % (HERE, im.name); im.file_format = "PNG"; im.save()
    P = coords(wolf); parts = np.vstack(kept); assert np.abs(P - parts).max() < 1e-4, "order of the joined parts"
    wolf.name = "Wolf"; wolf.data.name = "Wolf"
    for n in NAMES: wolf.vertex_groups.new(name=n)
    for i, w in enumerate(W):
        top = np.argsort(w)[::-1][:4]; top = top[w[top] > .01]; total = w[top].sum()
        for b in top: wolf.vertex_groups[int(b)].add([i], float(w[b] / total), "REPLACE")
    return wolf

# --- Animation: every frame is computed, with the paws placed by IK so that they stay planted ---
# A pose is {bone: (x, y, z) degrees about the world axes, "move": hips offset, "lift": root offset,
# leg name: (x, y, z, toe-down degrees) paw offset, "lid.L": (0..1 closed,), "ribs": (extra size,)}.
# +X turns the nose down, the tail up, the toes down.

def turn(e):
    x, y, z = (math.radians(a) for a in e)
    return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")


def about(p, r):
    return Matrix.Translation(p) @ r @ Matrix.Translation(-V(p))


def swing(a, b):
    return a.rotation_difference(b).to_matrix().to_4x4()


def apply(arm, rest, pose, frame):
    world = {}
    for name, (head, _, parent) in BONES.items():
        if name[:5] in ("upper", "lower") or name[:3] in ("paw", "toe"):
            continue
        value = pose.get(name, (0, 0, 0))
        if name[:3] == "lid":
            m = Matrix.Rotation(LID_TURN * min(1, max(0, value[0])), 4, LID_AXIS[name])  # rolls down over the eye
        elif name == "ribs":
            m = Matrix.Diagonal((1 + value[0], 1, 1 + value[0] * .7, 1))
        else:
            if name[:4] == "tail":  # it hangs: sideways is about Y, and it is carried a little away from the legs
                value = (value[0] + TAIL_UP.get(name, 0), value[1] - .8 * value[2], .4 * value[2])
            m = turn(value)
        m = about(V(head), m)
        if name == "root":
            m = Matrix.Translation(pose.get("lift", (0, 0, 0))) @ m
        if name == "hips":
            m = Matrix.Translation(pose.get("move", (0, 0, 0))) @ m
        world[name] = world[parent] @ m if parent else m
    for n, (a, k, f, g) in LEGS.items():
        x, y, z, pitch = pose.get(n, (0, 0, 0, 0))
        base = world[BONES["upper" + n][2]]
        knuckle = V(BONES["toe" + n][0])
        planted = 1 - min(1, max(0, z / .05))  # planted toes stay flat; in the air they hang
        bend_toes = about(knuckle, turn((-max(pitch, 0) * planted + 16 * (1 - planted) + pose.get("toes", (0,))[0], 0, 0)))
        roll = about(knuckle, turn((pitch, 0, 0)))  # over the toes
        if "root" not in pose:  # keep heel and toe tips clear of the ground
            z -= min(0, z + (roll @ (g + V((0, HEEL, 0)))).z, z + (roll @ bend_toes @ (g - V((0, TIP, 0)))).z, z + (roll @ bend_toes @ (g - V((0, TIP + .01, -.02)))).z)
        paw = world["root"] @ Matrix.Translation((x, y, z)) @ roll
        t = base.inverted() @ (paw @ f)
        l1, l2 = (k - a).length, (f - k).length
        d = t - a
        r = min(max(d.length, abs(l1 - l2) + .01), l1 + l2 - .002)
        if d.length > l1 + l2 + .02:
            print("  leg %s overstretched by %.3f at frame %d" % (n, d.length - l1 - l2, frame))
        d.normalize()
        t = a + d * r
        along = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
        bend = V((0, 1 if n[0] == "F" else -1, 0))
        bend = (bend - d * bend.dot(d)).normalized()
        k2 = a + d * along + bend * math.sqrt(max(l1 * l1 - along * along, 0))
        world["upper" + n] = base @ Matrix.Translation(k2 - k) @ about(k, swing(k - a, k2 - a))
        world["lower" + n] = base @ Matrix.Translation(k2 - k) @ about(k, swing(f - k, t - k2))
        world["paw" + n] = Matrix.Translation(base @ t - paw @ f) @ paw
        world["toe" + n] = world["paw" + n] @ bend_toes
    for name, (_, _, parent) in BONES.items():
        local = world[parent].inverted() @ world[name] if parent else world[name]
        pb = arm.pose.bones[name]
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = rest[name].inverted() @ local @ rest[name]
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
        if name == "ribs":
            pb.keyframe_insert("scale", frame=frame)


def between(keys, t):
    """Smooth curve through key poses that never overshoots them."""
    names = {n: len(v) for _, p in keys for n, v in p.items()}
    times = [k[0] for k in keys]
    i = max(j for j in range(len(times) - 1) if times[j] <= t or j == 0)
    out = {}
    for n, size in names.items():
        val = [k[1].get(n, (0,) * size) for k in keys]

        def slope(j, c):
            if j in (0, len(keys) - 1):
                return 0
            a = (val[j][c] - val[j - 1][c]) / (times[j] - times[j - 1])
            b = (val[j + 1][c] - val[j][c]) / (times[j + 1] - times[j])
            return 0 if a * b <= 0 else 2 * a * b / (a + b)
        h = times[i + 1] - times[i]
        u = (t - times[i]) / h
        out[n] = tuple((2 * u**3 - 3 * u**2 + 1) * val[i][c] + (u**3 - 2 * u**2 + u) * h * slope(i, c)
                       + (3 * u**2 - 2 * u**3) * val[i + 1][c] + (u**3 - u**2) * h * slope(i + 1, c) for c in range(size))
    return out


def follow_through(poses, settle):
    """Mane, ears and tail lag behind the body on springs. With `settle` they are back at rest on the last frame."""
    def get(p, n, i):
        return p.get(n, (0, 0, 0))[i]

    def body(p):
        return get(p, "root", 0) + get(p, "hips", 0) + 150 * get(p, "move", 2) + 150 * get(p, "lift", 2) * (1 if settle else .3)

    def front(p):
        return body(p) + get(p, "chest", 0) + get(p, "neck", 0)
    springs = (("mane", front, 17, .30, .55, 20), ("bib", front, 15, .30, .5, 18), ("tail1", body, 15, .35, .5, 16), ("tail2", body, 12, .30, .7, 22), ("tail3", body, 10, .26, .9, 28),
               ("ear.L", lambda p: -.6 * front(p) - get(p, "head", 0) + 70 * get(p, "move", 1), 22, .28, .5, 12), ("ear.R", lambda p: -.6 * front(p) - get(p, "head", 0) + 70 * get(p, "move", 1), 19, .28, .5, 12))
    for bone, drive, omega, damp, gain, most in springs:
        x = drive(poses[0])
        v, y = 0, x
        for i, p in enumerate(poses):
            goal = drive(p)
            for _ in range(8):
                dt = 1 / FPS / 8
                v += (omega * omega * (goal - y) - 2 * damp * omega * v) * dt
                y += v * dt
            fade = min(1, (len(poses) - 1 - i) / 5) if settle else 1
            extra = most * math.tanh((y - goal) * gain / most) * fade
            old = p.get(bone, (0, 0, 0))
            p[bone] = (old[0] + extra, old[1], old[2])


def idle(t):
    a = t * math.tau
    s, late = math.sin(a), math.sin(a - .9)
    flick = max(0, math.sin((t - .55) * math.tau * 3)) if .55 < t < .72 else 0
    blink = max(0, 1 - abs(t - .30) / .045)
    return {"move": (0, 0, -.012 - .014 * s), "chest": (1.4 * s, 0, 0), "ribs": (.022 + .030 * math.sin(a + .5),), "neck": (-2.2 * s, 0, 0), "head": (2.5 * late, 0, 5 * math.sin(a + .6)),
            "mane": (3 * math.sin(a - .8), 0, 2 * math.sin(a + .1)), "bib": (3 * math.sin(a - .6), 0, 2 * math.sin(a)), "ear.L": (-24 * flick, 0, 10 * flick), "ear.R": (4 * late, 0, 0),
            "tail1": (3 * s, 0, 8 * s), "tail2": (3 * late, 0, 10 * late), "tail3": (4 * math.sin(a - 1.6), 0, 13 * math.sin(a - 1.8)), "lid.L": (blink,), "lid.R": (blink,)}


STRIDE, PLANTED = .50, .42  # metres a planted paw travels, and the share of the clip it is planted
# At speed 1 the clip fits a ground speed of STRIDE / (PLANTED * length) = 2.98 m/s.


def walk(t):
    a = t * math.tau
    bob = math.cos(2 * a - 1.3)  # lowest while a pair of legs carries the weight, highest between the pairs
    pose = {"move": (0, 0, -.035 - .035 * bob), "hips": (2 * math.sin(2 * a), 2 * math.sin(a), 4 * math.cos(a)), "chest": (-3 * math.sin(2 * a), -3 * math.sin(a), -7 * math.cos(a)),
            "neck": (8 + 3 * math.sin(2 * a - .6), 0, 3 * math.cos(a)), "head": (-7 - 3 * math.sin(2 * a - 1), 0, 0), "tail1": (10 + 6 * math.sin(2 * a - .8), 0, 6 * math.sin(a)),
            "tail2": (7 * math.sin(2 * a - 1.6), 0, 8 * math.sin(a - .8)), "tail3": (7 * math.sin(2 * a - 2.4), 0, 9 * math.sin(a - 1.6))}
    pose["mane"] = pose["bib"] = (5 * math.sin(2 * a - 2.0), 0, 3 * math.cos(a - .8))
    pose["ribs"] = (.02 + .02 * math.sin(2 * a),)
    for side in "LR":
        pose["ear." + side] = (-12 + 8 * math.sin(2 * a - 1.5), 0, 0)
    for n, phase in (("FL", 0), ("HR", 0), ("FR", .5), ("HL", .5)):
        u = (t + phase) % 1
        front = n[0] == "F"
        middle = 0 if front else -.03
        if u < PLANTED:  # straight back at the speed of the ground, heel rising at the end
            w = u / PLANTED
            pose[n] = (0, middle + STRIDE * (w - .5), 0, 30 * max(0, w - .6) / .4)
        else:
            w = (u - PLANTED) / (1 - PLANTED)
            pose[n] = (0, middle + STRIDE * (.5 - w * w * (3 - 2 * w)), (.15 if front else .06) * math.sin(math.pi * w), 30 + (90 if front else 50) * w * (1 - w) - 30 * w)
    return pose


EARS_BACK = {"ear.L": (-24, 0, 0), "ear.R": (-24, 0, 0)}
SQUINT = {"lid.L": (.28,), "lid.R": (.28,)}
COIL = {"move": (0, .16, -.15), "hips": (7, 0, 0), "chest": (7, 0, 0), "neck": (17, 0, 0), "head": (-28, 0, 0), "jaw": (10, 0, 0), "ribs": (.05,), **EARS_BACK, **SQUINT,
        "tail1": (20, 0, 0), "tail2": (10, 0, 0), "tail3": (8, 0, 0), "toes": (10,)}
COIL2 = {**COIL, "move": (0, .215, -.185), "hips": (9, 0, 0), "jaw": (16, 0, 0), "tongue": (6, 0, 0), "tail1": (26, 0, 0), "ribs": (.07,)}
WIGGLE = {**COIL2, "hips": (9, 0, 5), "move": (.02, .20, -.18), "tail1": (24, 0, -12)}
LEAP = {"move": (0, -.36, .07), "hips": (-8, 0, 0), "chest": (-4, 0, 0), "neck": (12, 0, 0), "head": (-16, 0, 0), "jaw": (46, 0, 0), "tongue": (-14, 0, 0), **EARS_BACK, "tail1": (-6, 0, 0), "tail2": (-8, 0, 0),
        "FL": (0, -.63, .30, -12), "FR": (0, -.57, .24, -12), "HL": (0, -.13, .02, 48), "HR": (0, -.08, .01, 52), "toes": (-14,)}
BITE = {"move": (0, -.52, -.09), "hips": (1, 0, 0), "chest": (8, 0, 0), "neck": (10, 0, 0), "head": (-8, 0, 0), "jaw": (-1, 0, 0), **EARS_BACK, "lid.L": (.45,), "lid.R": (.45,), "tail1": (18, 0, 0), "tail2": (6, 0, 0),
        "FL": (0, -.55, 0, 0), "FR": (0, -.49, 0, 0), "HL": (0, -.27, .05, 24), "HR": (0, -.23, .06, 28)}
SINK = {**BITE, "move": (0, -.50, -.165), "hips": (4, 0, 0), "chest": (9, 0, 0), "neck": (10, 0, 5), "head": (-10, 8, 14), "HL": (0, -.40, 0, 0), "HR": (0, -.36, 0, 0), "ribs": (.04,)}
SHAKE = {**SINK, "move": (0, -.47, -.10), "chest": (6, 0, 0), "head": (-6, -8, -14), "neck": (9, 0, -4), **SQUINT}
HOP = {"move": (0, -.24, .01), "neck": (4, 0, 0), "FL": (0, -.24, .09, 25), "FR": (0, -.20, .07, 25), "HL": (0, -.20, .04, 10), "HR": (0, -.16, .05, 10), "tail1": (6, 0, 0)}
SHUT = {"lid.L": (1,), "lid.R": (1,)}
DOWN = {"lift": (-.55, 0, .20), "root": (0, 88, 0), "move": (0, 0, -.04), "chest": (4, 0, 0), "neck": (8, 0, -17), "head": (6, -8, -5), "jaw": (12, 0, 0), "tongue": (10, 0, 0), "ear.L": (-20, 0, 0), "ear.R": (-24, 0, 0),
        "tail1": (-10, 0, 2), "tail2": (-6, 0, 0), "tail3": (0, 0, 4), **SHUT,  # on its left side
        "FL": (0, -.12, .06, 30), "FR": (.13, .02, .08, 40), "HL": (0, .10, .05, 30), "HR": (.13, -.04, .08, 40)}
HURT = {"move": (0, .10, -.06), "hips": (-3, 0, 4), "chest": (-6, 0, 8), "neck": (-14, 0, 8), "head": (14, 12, 10), "jaw": (18, 0, 0), **EARS_BACK, "tail1": (-24, 0, 0), "tail2": (-14, 0, 0), "lid.L": (.95,), "lid.R": (.95,)}
CLIPS = {  # name: (frames, pose at 0..1) for loops, or key poses at frames
    "Idle": (60, idle),
    "Walk": (12, walk),
    "Attack": [(0, {}), (6, COIL), (9, COIL2), (11, WIGGLE), (12, COIL2), (15, LEAP), (18, BITE), (20, SINK), (23, SHAKE), (29, HOP), (32, {"move": (0, 0, -.045), "chest": (2, 0, 0)}), (35, {})],
    "Hit": [(0, {}), (3, HURT), (7, {"move": (0, .05, -.06), "chest": (3, 0, 2), "neck": (6, 0, 0), "head": (4, 0, 0), "ear.L": (-20, 0, 0), "ear.R": (-20, 0, 0), "tail1": (-12, 0, 0), "lid.L": (.3,), "lid.R": (.3,)}), (13, {})],
    "Death": [(0, {}), (4, {"move": (0, .08, -.03), "chest": (-6, 0, 0), "neck": (-20, 0, 0), "head": (-8, 8, 0), "jaw": (22, 0, 0), **EARS_BACK, "lid.L": (.2,), "lid.R": (.2,)}),
              (10, {"lift": (.02, 0, .02), "root": (0, 4, 0), "move": (0, -.04, -.20), "hips": (4, 0, 0), "chest": (11, 0, 0), "neck": (12, 0, 0), "head": (4, 6, 0), "jaw": (8, 0, 0), **EARS_BACK, "tail1": (-20, 0, 0),
                    "FL": (0, -.10, 0, 0), "FR": (0, -.04, 0, 0), "lid.L": (.5,), "lid.R": (.5,)}),
              (18, {**DOWN, "root": (0, 90, 0), "neck": (6, 0, -30), "head": (4, -6, -16), "lid.L": (.65,), "lid.R": (.65,)}),
              (21, {**DOWN, "lift": (-.55, 0, .24), "root": (0, 84, 0), "neck": (8, 0, -12), "lid.L": (.7,), "lid.R": (.7,)}), (25, DOWN), (28, {**DOWN, "neck": (8, 0, -19), "tail1": (-10, 0, 8)}), (32, DOWN), (36, DOWN)],
}


def animate(arm, wolf):
    rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}

    def lowest():
        bpy.context.view_layer.update()
        return min(v.co.z for v in wolf.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)
    bpy.context.scene.render.fps = FPS
    anim = arm.animation_data_create()
    for name, clip in CLIPS.items():
        anim.action = bpy.data.actions.new(name)
        loop = isinstance(clip, tuple)
        last = clip[0] if loop else clip[-1][0]
        poses = [clip[1](i / last) if loop else between(clip, i) for i in range(last + 1)]
        if not loop:
            follow_through(poses, name != "Death")
        raised = []
        for i, p in enumerate(poses):
            apply(arm, rest, p, i)
            low = lowest()
            if low < -.0005:  # nothing goes below the ground
                x, y, z = p.get("lift", (0, 0, 0))
                p["lift"] = (x, y, z - low)
                apply(arm, rest, p, i)
            raised.append(-low)
        print("CLIP %s %.3f s; raised by at most %.3f; lowest after %.3f; floating at most %.3f" % (name, last / FPS, max(raised), lowest(), -min(raised)))
        track = anim.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, anim.action)
        strip.action_slot = anim.action_slot
        track.mute = True
        anim.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()



wolf = make_mesh(); arm = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature")); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
for name, (head, tail, parent) in BONES.items():
    b = arm.data.edit_bones.new(name); b.head, b.tail = head, tail
    if parent: b.parent = arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT"); wolf.parent = arm; wolf.modifiers.new("Armature", "ARMATURE").object = arm
animate(arm, wolf); only(wolf, arm)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=False, export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True)
print("WROTE", OUT, os.path.getsize(OUT), "bytes", len(wolf.data.polygons), "faces, height %.3f" % coords(wolf)[:, 2].max())
