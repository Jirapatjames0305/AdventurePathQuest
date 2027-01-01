"""Tools for the heroes: one bare body, and clothes, armour and weapons cut to its measure, one part per equipment slot.

Metres before the game's 0.85 scale, Z up. The hero faces -Y (Godot's +Z); its left is +X. T-pose: arms along X, palms down.
Colours are sRGB vertex colours. What a surface is made of (`mat`, see MATERIALS) goes into the alpha of its colour: the game has one shader for all
(shaders/hero.gdshader), which adds weave, grain and strands, and tints skin, hair and eyes to the player's choice.
Solids are closed, but for `fit`, which is an outer face with a rim. Joint names are those of the KayKit skeleton, so that its
clips move this body (bones.py). Ours are "knee", which turns half as far as the shin, for plates over the knee, and the bones of what hangs or flies: see CLOTH.
"""
import bpy, bmesh, math, os, sys
import numpy as np
from contextlib import contextmanager
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "characters", "hero")
SLOTS = ("head", "chest", "hands", "legs", "feet", "back", "main", "off")
SKIN = ("skin_head", "skin_neck", "skin_torso", "skin_arms", "skin_hands", "skin_legs", "skin_feet")
MATERIALS = {"matte": (0.75, 0.0, 0.0), "metal": (0.32, 0.85, 0.0), "glow": (0.4, 0.0, 1.0),      # rough, metallic, light
             "cloth": (0.85, 0.0, 0.0), "skin": (0.6, 0.0, 0.0), "hair": (0.5, 0.0, 0.0), "eye": (0.25, 0.0, 0.0), "leather": (0.5, 0.0, 0.0), "fur": (0.9, 0.0, 0.0), "wood": (0.65, 0.0, 0.0)}
CODES = {"cloth": 1, "skin": 2, "hair": 3, "eye": 4, "leather": 5, "fur": 6, "wood": 7, "metal": 8, "glow": 9, "matte": 16}      # sixteenths of the alpha
EDGES = {"metal": .30, "wood": .16, "leather": .16, "matte": .10, "cloth": .06}      # how much lighter worn edges are
GRIP = V((.915, 0, 1.392))  # the middle of what the left fist holds; it runs along Y
# Everything is drawn on a body of 3.3 heads. At the very end `grown` gives it the build the game shows, 2.5 heads: a big head, short slim limbs, big shoes.
HEAD = 1.36              # the head, and all that is worn on or round it
HELD = .85               # weapons, wings and what floats: made smaller, but not bent
TALL = ((0, 0), (.13, .145), (.48, .36), (.82, .60), (1.20, .92), (1.50, 1.175), (1.60, 1.225))      # height as drawn -> as shown
SLIM, ARM = .92, ((.20, .184), (.80, .60), (1.0, .79))       # the width of body and legs; how far out a place on the arm is
SHOE = 1.22
STRING = .20             # a bow's string is this far from the middle of the grip, towards the elbow
ARROW, ARROW_WAY = (-.17, .25, 1.64), V((.36, .03, -.93)).normalized()      # the nock of the arrow that waits in the quiver, and where it points
# Left side; the right one is mirrored. name -> (head, parent)
JOINTS = {"hips": ((0, 0, .80), None), "spine": ((0, 0, .98), "hips"), "chest": ((0, 0, 1.20), "spine"), "head": ((0, .01, 1.58), "chest"),
          "upperarm": ((.225, 0, 1.42), "chest"), "lowerarm": ((.52, 0, 1.42), "upperarm"), "hand": ((.80, 0, 1.42), "lowerarm"), "handslot": (tuple(GRIP), "hand"),
          "upperleg": ((.11, 0, .82), "hips"), "lowerleg": ((.12, -.005, .48), "upperleg"), "knee": ((.12, -.005, .48), "upperleg"), "foot": ((.12, .01, .13), "lowerleg"),
          "cape1": ((0, .17, 1.46), "chest"), "cape2": ((0, .22, 1.08), "cape1"), "cape3": ((0, .28, .70), "cape2"), "apron1": ((0, -.19, .92), "hips"), "apron2": ((0, -.23, .62), "apron1"),
          "train1": ((0, .20, .92), "hips"), "train2": ((0, .24, .62), "train1"), "scarf1": ((0, .19, 1.48), "chest"), "scarf2": ((-.40, .35, 1.38), "scarf1"),
          "wing": ((.05, .17, 1.36), "chest"), "wingtip": ((.46, .33, 1.75), "wing"), "plume": ((0, 0, 2.18), "head"), "float": ((0, .38, 1.5), "chest"), "halo": ((0, .43, 1.86), "head"), "shield": (tuple(GRIP), "handslot"),
          "string": ((GRIP.x - STRING, 0, GRIP.z), "handslot"), "arrow": (ARROW, "chest")}
def sided(n): return JOINTS[n][0][0] > 0      # has a left and a right one
# What may be given as `bone` besides a joint; each spreads over its bones by place. cape: down the back; apron, train: a cloth hanging in front, behind;
# hair: grows with the head; robe: a long skirt all round; scarf: loose ends flying to the hero's right; wing: both sides; plume: soft tip on a hat or helm. "float" is a joint that bobs, "halo" one behind the head;
# "shield" is held in the hand but stays upright. "string" is the middle of a bow's string, which the clips draw; "arrow" the one arrow they take from the quiver to the string.
CLOTH = ("cape", "apron", "train", "robe", "scarf", "wing", "plume")

# ---------- small maths ----------
def ease(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def shade(c, k): return tuple(min(1.0, q * k) for q in c)
def blend(a, b, t): return tuple(lerp(p, q, t) for p, q in zip(a, b))
def turn(x=0, y=0, z=0): return Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")
def move(x, y, z): return Matrix.Translation(V((x, y, z)))
def curve(rows, k=5):
    """Smooth run through rows of numbers (Catmull-Rom), k steps between two rows."""
    r = [list(map(float, q)) for q in rows]; out = []
    for i in range(len(r) - 1):
        a, b, c, d = r[max(i - 1, 0)], r[i], r[i + 1], r[min(i + 2, len(r) - 1)]
        for s in range(k):
            t = s / k; out.append([.5 * (2 * q + (s_ - p) * t + (2 * p - 5 * q + 4 * s_ - w) * t * t + (3 * q - p - 3 * s_ + w) * t ** 3) for p, q, s_, w in zip(a, b, c, d)])
    return out + [r[-1]]

# ---------- measuring the bare body ----------
class Body:
    """Rays from the middle of a limb to the skin. Limbs: torso (t is the height, .74 to 1.50), head (height, 1.60 to 2.12),
    arm (t is x, .24 to .84), leg (height, .10 to .84). Angles in degrees: 0 is forward, 90 the hero's left, 180 the back;
    round the arm 0 is forward, 90 up."""
    def __init__(s):
        with bpy.data.libraries.load(os.path.join(HERE, "body.blend")) as (src, dst): dst.objects = list(src.objects)
        s.parts = {o.name: o for o in dst.objects}
        P, F = [], []
        for o in s.parts.values():
            if o.name.startswith("skin_"):
                n = len(P); P += [v.co.copy() for v in o.data.vertices]; F += [[n + i for i in f.vertices] for f in o.data.polygons]
        s.P, s.F, s.tree, s.near = P, F, BVHTree.FromPolygons(P, F), None
    def wear(s, every=False):
        """The bare hero as objects in the scene, the head at its real size, with one face and one hairstyle: FACE=2 HAIR=5 Blender ... every: with all of them, under their own names."""
        out = []; face, hair = os.environ.get("FACE", "0"), os.environ.get("HAIR", "0")
        for n, o in list(s.parts.items()):
            o.name = n + "_small"
            if not every and n.startswith(("face_", "hair_")) and n.split("_")[1] != (face if n.startswith("face") else hair): continue
            c = o.copy(); c.data = o.data.copy(); c.name = n if every else "face" if n.startswith("face") else "hair_" + n.split("_")[2] if n.startswith("hair") else n; bpy.context.collection.objects.link(c); out.append(c)
            for v in c.data.vertices: v.co = grown(v.co, "head" if c.name.startswith(("face", "skin_head", "hair")) else None)
        return out
    def axis(s, limb, t):
        if limb == "torso": return V((0, 0, t))
        if limb == "head": return V((0, 0, t))
        if limb == "arm": return V((t, 0, 1.42))
        return V((.118, 0, t))
    @staticmethod
    def way(limb, a):
        a = math.radians(a)
        return V((0, -math.cos(a), math.sin(a))) if limb == "arm" else V((math.sin(a), -math.cos(a), 0))
    MOST = {"torso": .235, "head": .40, "arm": .115, "leg": .15}
    def radius(s, limb, t, a):
        o, d = s.axis(limb, t), s.way(limb, a); far, p, most = 0.0, o.copy(), s.MOST[limb]; inner = limb == "leg" and d.x < 0
        if inner: most = min(most, (o.x - .004) / -d.x)       # not over to the other leg
        for _ in range(4):          # the last skin met within reach
            hit = s.tree.ray_cast(p, d, most - far)
            if hit[0] is None: break
            far = (hit[0] - o).length; p = hit[0] + d * .002
        return far or (most if inner else most * .8)
    def on(s, limb, t, a, gap=0.0): return s.axis(limb, t) + s.way(limb, a) * (s.radius(limb, t, a) + gap)

def clay_tree(points): t = KDTree(len(points)); [t.insert(p, i) for i, p in enumerate(points)]; t.balance(); return t

# ---------- one part ----------
class Part:
    """Everything worn in one slot. Solids keep the current `at` (a matrix), `mat` and `bone`.
    bone: None bends with the body; a joint name ("chest", "upperarm") moves stiffly with it; arms, hands, legs and feet take their own side."""
    def __init__(s, slot, body=None, hides=()):
        s.slot, s.body, s.hides = slot, body, list(hides); s.at, s.mat, s.bone, s._twin = Matrix.Identity(4), "matte", None, False
        s.P, s.F, s.C, s.M, s.B, s.S = [], [], [], [], [], []; s.thin = set()      # thin: faces too slight to throw a shade on what is under them
    @contextmanager
    def use(s, at=None, mat=None, bone=None, both=False):
        """with g.use(mat="metal", both=True): ... -- `at` goes on top of the current one; both also makes the mirror image."""
        keep = s.at, s.mat, s.bone, s._twin
        if at is not None: s.at = s.at @ at
        s.mat, s.bone, s._twin = mat or s.mat, bone or s.bone, both or s._twin
        yield s
        s.at, s.mat, s.bone, s._twin = keep
    def solid(s, P, F, C, smooth=40, keep=False):
        """Any closed mesh. C: one colour, or one per point. smooth: edges sharper than this many degrees stay sharp (0 = faceted)."""
        P = [s.at @ V(p) for p in P]; C = [C] * len(P) if not isinstance(C[0], (tuple, list, V)) else C
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in P]
        for f in F:
            if len(set(f)) > 2:
                try: bm.faces.new([vs[i] for i in f])
                except ValueError: pass
        
        if not keep: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.verts.index_update(); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        for side in ((1, -1) if s._twin else (1,)):
            n = len(s.P); s.P += [V((p.x * side, p.y, p.z)) for p in P]; s.C += [tuple(c)[:3] for c in C]; s.B += [s.bone] * len(P)
            s.F += [[n + i for i in (f if side > 0 else f[::-1])] for f in F]; s.M += [s.mat] * len(F); s.S += [smooth] * len(F)
    # -- on the body --
    def wrap(s, limb, rows, color, thick=.018, n=20, smooth=40, k=1, edge=None):
        """Cloth or plate round a limb. rows: (t, gap[, from angle, to angle]); without angles it goes all round. gap: how far its
        inside is from the skin. k > 1 smooths between rows. color may be a function (row 0..1, across 0..1) -> colour. edge: colour of the rim."""
        rows = [tuple(r) if len(r) > 2 else (*r, 0, 360) for r in rows]; rows = curve(rows, k) if k > 1 else rows; full = all(abs(r[3] - r[2] - 360) < .01 for r in rows); m = n if full else n + 1; I, O, C = [], [], []
        for i, (t, gap, a, b) in enumerate(rows):
            for j in range(m):
                q = a + (b - a) * j / n; o, d = s.body.axis(limb, t), s.body.way(limb, q); r = s.body.radius(limb, t, q) + gap
                I.append(o + d * r); O.append(o + d * (r + thick)); C.append(color(i / max(len(rows) - 1, 1), j / n) if callable(color) else color)
        N, w, F = len(I), len(rows), []
        for i in range(w - 1):
            for j in range(m if full else n):
                a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j; F += [[a, b, c, d], [N + a, N + d, N + c, N + b]]
        for j in range(m if full else n):
            for i in (0, w - 1): a, b = i * m + j, i * m + (j + 1) % m; F.append([a, b, N + b, N + a])
        if not full:
            for i in range(w - 1):
                for j in (0, n): a, b = i * m + j, (i + 1) * m + j; F.append([a, b, N + b, N + a])
        s.solid(I + O, F, [edge or shade(c, .7) for c in C] + C, smooth)
    def trim(s, limb, points, r, color, sides=6, k=4, closed=False, flat=1.0):
        """Cord, belt edge or gold rim along the body. points: (t, angle, gap)."""
        s.sweep([s.body.on(limb, t, a, g) for t, a, g in (curve(points, k) if k > 1 else points)], r, color, sides, closed=closed, k=1, flat=flat)
    def patch(s, outline, color, lift=.004, thick=.006, x=0.0, z=0.0, back=False):
        """A flat shape (x, z points) laid on whatever skin is in front of it: eyes, badges, seams."""
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((px + x, 0, pz + z)) for px, pz in outline]); bmesh.ops.triangulate(bm, faces=[f]); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .05], cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); d = V((0, -1 if back else 1, 0)); I = []
        for v in bm.verts: hit = s.body.tree.ray_cast(V((v.co.x, -d.y, v.co.z)), d); I.append((hit[0] if hit[0] else V((v.co.x, 0, v.co.z))) - d * lift)
        n = len(I); F = [[v.index for v in f.verts] for f in bm.faces]; F += [[n + i for i in f[::-1]] for f in F] + [[e.verts[0].index, e.verts[1].index, n + e.verts[1].index, n + e.verts[0].index] for e in bm.edges if e.is_boundary]; bm.free(); s.solid(I + [p - d * thick for p in I], F, color, 50)
    def fit(s, cuts, color, gap=.012, smooth=60, keep=.45):
        """Close-fitting cloth: the skin itself, moved outwards, with no gap at the shoulders or between the legs. Always both sides.
        cuts: planes (point, direction to throw away), on the left half, as ((0, 0, .87), (0, 0, -1)) = nothing below .87. gap and color may be functions of the point.
        keep: share of the triangles left between the joints; the joints keep all of theirs."""
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in s.body.P]; [bm.faces.new([vs[i] for i in f]) for f in s.body.F]; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update()
        for co, no in [((0, 0, 0), (-1, 0, 0)), *cuts]: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        whole = bmesh.new(); vs = [whole.verts.new(p) for p in s.body.P]; [whole.faces.new([vs[i] for i in f]) for f in s.body.F]; bmesh.ops.remove_doubles(whole, verts=whole.verts, dist=1e-5); whole.normal_update(); whole.verts.ensure_lookup_table(); near = s.body.near or clay_tree([v.co for v in whole.verts]); s.body.near = near; N = [whole.verts[near.find(v.co)[1]].normal.copy() for v in bm.verts]; whole.free()
        bm.verts.index_update(); I = [v.co.copy() for v in bm.verts]; O = []
        for p, n in zip(I, N): q = p + n * (gap(p) if callable(gap) else gap); q.x = 0 if p.x < 1e-4 else max(q.x, 0); O.append(q)
        F = [[v.index for v in f.verts] for f in bm.faces]; m = len(I)
        for e in bm.edges:
            if e.is_boundary and max(v.co.x for v in e.verts) > 1e-4: f = e.link_faces[0]; ids = [v.index for v in f.verts]; a, b = (v.index for v in e.verts); a, b = (a, b) if ids[(ids.index(a) + 1) % len(ids)] == b else (b, a); F.append([b, a, m + a, m + b])
        bm.free(); P = O + I
        if keep < 1:
            me = bpy.data.meshes.new("fit"); me.from_pydata(P, [], F); o = bpy.data.objects.new("fit", me); bpy.context.collection.objects.link(o); w = o.vertex_groups.new(name="free")
            def held(i): x, _, z = P[i]; return i >= m or x < 1e-4 or z > 1.2 and (.15 < x < .30 or .46 < x < .58 or .76 < x < .86) or x < .25 and (.41 < z < .56 or .74 < z < .90)
            fast = [held(i) for i in range(len(P))]; [w.add([i], 0.0 if h else 1.0, "REPLACE") for i, h in enumerate(fast)]
            d = o.modifiers.new("d", "DECIMATE"); d.vertex_group = "free"; d.ratio = 1 - (1 - keep) * sum(not any(fast[i] for i in f) for f in F) / len(F)
            e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = [V((0 if v.co.x < .002 else v.co.x, v.co.y, v.co.z)) for v in e.vertices]; F = [list(f.vertices) for f in e.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        with s.use(both=True): s.solid(P, F, [color(p) if callable(color) else color for p in P], smooth, keep=True)
    # -- free shapes --
    def sweep(s, path, r, color, sides=8, k=4, closed=False, flat=1.0, up=(0, 0, 1), smooth=50, ends=True):
        """A tube along points. r: one radius or one per point; a small one at the end makes a tip. flat < 1 squashes it along `up`
        (hair locks, straps, horns, feathers). color: one, or a list from start to end."""
        r = [r] * len(path) if not isinstance(r, (list, tuple)) else r; rows = [(*p, q) for p, q in zip(path, r)]; rows = curve(rows, k) if k > 1 else rows; n = len(rows); P, F, C = [], [], []; cs = [color] if not isinstance(color[0], (tuple, list)) else color; last = None
        for i, row in enumerate(rows):
            p = V(row[:3]); a, b = rows[(i - 1) % n if closed else max(i - 1, 0)], rows[(i + 1) % n if closed else min(i + 1, n - 1)]; d = (V(b[:3]) - V(a[:3])).normalized(); u = V(up); u = u - d * u.dot(d)
            if last is not None and (u.length < .12 or u.dot(last) < 0): u = last - d * last.dot(d)     # no twist where the path passes `up`
            elif u.length < .05: u = V((0, 1, 0)) - d * d.y
            u.normalize(); last = u; w = d.cross(u); q = i / (n - 1) * (len(cs) - 1); j = min(int(q), max(len(cs) - 2, 0)); c = blend(cs[j], cs[j + 1], q - j) if len(cs) > 1 else cs[0]
            for g in range(sides): t = math.tau * (g + .5) / sides; P.append(p + (w * math.cos(t) + u * math.sin(t) * flat) * max(row[3], .0008)); C.append(c)
        for i in range(n if closed else n - 1):
            for g in range(sides): h = (g + 1) % sides; m = (i + 1) % n; F.append([i * sides + g, i * sides + h, m * sides + h, m * sides + g])
        if ends and not closed: F += [list(range(sides))[::-1], [(n - 1) * sides + g for g in range(sides)]]
        s.solid(P, F, C, smooth)
    def lathe(s, profile, color, sides=16, smooth=35, squash=1.0, lobes=0.0):
        """Turned round the Z axis of `at`. profile: (radius, height[, colour]) from one end to the other. Give a ring its thickness: end the profile where it began.
        squash narrows it along Y; lobes makes every other corner stick out."""
        ring = profile[0][:2] == profile[-1][:2] and len(profile) > 3; pr = profile[:-1] if ring else profile; P, F, C = [], [], []; n = len(pr)
        for q, z, *c in pr:
            for g in range(sides): t = math.tau * (g + .5) / sides; w = 1 + lobes * (1 if g % 2 else -1); P.append((math.cos(t) * q * w, math.sin(t) * q * w * squash, z)); C.append(c[0] if c else color)
        for i in range(n if ring else n - 1):
            for g in range(sides): h = (g + 1) % sides; m = (i + 1) % n; F.append([i * sides + g, i * sides + h, m * sides + h, m * sides + g])
        if not ring: F += [list(range(sides))[::-1], [(n - 1) * sides + g for g in range(sides)]]
        s.solid(P, F, C, smooth)
    def ball(s, r, color, sides=14, rings=9, cut=-1.0, smooth=60):
        """Ellipsoid round the origin of `at`, r one radius or three. cut: flat underside at this height (-1 none, 0 a dome). color may be a function of the height -1..1."""
        r = (r, r, r) if not isinstance(r, (tuple, list)) else r; P, F, C = [], [], []; low = math.asin(max(cut, -.999))
        for i in range(rings + 1):
            a = low + (math.pi / 2 - .02 - low) * i / rings
            for g in range(sides): t = math.tau * g / sides; P.append((math.cos(t) * math.cos(a) * r[0], math.sin(t) * math.cos(a) * r[1], math.sin(a) * r[2])); C.append(color(math.sin(a)) if callable(color) else color)
        for i in range(rings):
            for g in range(sides): h = (g + 1) % sides; F.append([i * sides + g, i * sides + h, (i + 1) * sides + h, (i + 1) * sides + g])
        F += [list(range(sides))[::-1], [rings * sides + g for g in range(sides)]]; s.solid(P, F, C, smooth)
    def slab(s, outline, thick, color, bevel=.006, smooth=20, dome=0.0):
        """A shape cut from a sheet: outline of (x, z) points, may be hollow-sided, `thick` along Y, edges bevelled. dome lifts its middle (both faces)."""
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -thick / 2, z)) for x, z in outline]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, thick, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); caps = [f for f in bm.faces if abs(f.normal.y) > .9]
        if bevel: bmesh.ops.bevel(bm, geom=[e for f in caps for e in f.edges], offset=min(bevel, thick * .45), segments=1, affect="EDGES", profile=.5)
        if dome:
            for f in [f for f in bm.faces if abs(f.normal.y) > .99 and len(f.verts) > 3]: y = 1 if f.normal.y > 0 else -1; bmesh.ops.poke(bm, faces=[f], offset=dome)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); P = [v.co.copy() for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); s.solid(P, F, color, smooth)
    def box(s, size, color, bevel=.008): x, y, z = (q / 2 for q in size); s.slab([(-x, -z), (x, -z), (x, z), (-x, z)], y * 2, color, bevel)
    def blade(s, rows, color, edge=None, smooth=10):
        """Diamond-shaped blade along +Z. rows: (height, half width, thickness[, sideways]); edge: colour of the cutting edge."""
        P, F, C = [], [], []; edge = edge or shade(color, 1.25)
        for z, w, t, *x in rows: x = x[0] if x else 0; P += [(x - w, 0, z), (x, -t / 2, z), (x + w, 0, z), (x, t / 2, z)]; C += [edge, color, edge, color]
        for i in range(len(rows) - 1):
            for g in range(4): h = (g + 1) % 4; F.append([i * 4 + g, i * 4 + h, i * 4 + 4 + h, i * 4 + 4 + g])
        n = len(P) - 4; F += [[3, 2, 1, 0], [n, n + 1, n + 2, n + 3]]; s.solid(P, F, C, smooth)
    def gem(s, r, length, color, sides=6, tail=.35):
        """Cut stone standing on the origin of `at`, point up; tail is how much of it lies below."""
        a, b = shade(color, .75), shade(color, 1.25); s.lathe([(.001, -length * tail, a), (r, 0, color), (r * .8, length * .3, color), (.001, length, b)], color, sides, 0)
    def sheet(s, f, nu, nv, color, thick=.012, smooth=50):
        """Cloth: f(u, v) -> point, u and v from 0 to 1 (capes, skirts, banners). color may be a function (u, v) -> colour."""
        P = [[V(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; A, B, C = [], [], []; at = lambda i, j: P[min(max(i, 0), nu)][min(max(j, 0), nv)]
        for i in range(nu + 1):
            for j in range(nv + 1):
                n = (at(i + 1, j) - at(i - 1, j)).cross(at(i, j + 1) - at(i, j - 1)); n = n.normalized() if n.length > 1e-9 else V((0, 1, 0)); A.append(P[i][j] + n * thick / 2); B.append(P[i][j] - n * thick / 2); C.append(color(i / nu, j / nv) if callable(color) else color)
        N, m, F = len(A), nv + 1, []
        for i in range(nu):
            for j in range(nv): a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j; F += [[a, b, c, d], [N + a, N + d, N + c, N + b]]
        for i in range(nu): F += [[i * m + j, (i + 1) * m + j, N + (i + 1) * m + j, N + i * m + j] for j in (0, nv)]
        for j in range(nv): F += [[i * m + j, i * m + j + 1, N + i * m + j + 1, N + i * m + j] for i in (0, nu)]
        s.solid(A + B, F, C + C, smooth)
    def hand(s, side="right", tilt=0.0):
        """`at` for something held: +Z runs out of the front of the fist (a blade points forward, and up once the arm bends), X is up/down. Use: with g.use(at=g.hand()):"""
        x = -GRIP.x if side == "right" else GRIP.x; return move(x, GRIP.y, GRIP.z) @ turn(y=tilt) @ Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))

# ---------- skin weights by place, and a simple pose for the pictures ----------
def weigh(p, spec):
    side = ".l" if p.x >= 0 else ".r"
    if spec in CLOTH: return drape(p, spec, side)
    if spec == "hair":       # long hair of an outfit: as loosen() in body.py, from the neck on it goes with the chest in front and like a cape behind
        q = V((p.x, p.y, 1.60 + (p.z - 1.60) * HEAD / .85)); h = ease(1.42, 1.64, q.z); back = ease(-.06, .08, p.y); out = {n: (1 - h) * w * back for n, w in drape(q, "cape", "").items()}; out["head"] = h; out["chest"] = out.get("chest", 0) + (1 - h) * (1 - back); return out
    if spec == "gown": out = {n: w * .35 for n, w in drape(p, "robe", side).items()}; out["hips"] = out.get("hips", 0) + .65; return out      # the skirt of one who only stands: hangs down, whatever the legs do
    if spec: return {spec + (side if sided(spec) else ""): 1.0}
    x, z = abs(p.x), p.z; out = {}
    def chain(names, w):
        for n, t in names: out[n] = out.get(n, 0) + w * t; 
    arm = ease(.17, .28, x) * ease(1.16, 1.28, z) * (1 - ease(1.56, 1.64, z)); leg = (1 - ease(.74, .88, z)) * (1 - arm)
    e, h = ease(.46, .58, x), ease(.77, .83, x); chain([("upperarm" + side, 1 - e), ("lowerarm" + side, e * (1 - h)), ("hand" + side, e * h)], arm)
    k, f = 1 - ease(.41, .55, z), 1 - ease(.09, .17, z); mid = ease(0, .05, x); other = ".r" if side == ".l" else ".l"
    chain([("upperleg" + side, (1 - k) * (.5 + .5 * mid)), ("upperleg" + other, (1 - k) * (.5 - .5 * mid)), ("lowerleg" + side, k * (1 - f)), ("foot" + side, k * f)], leg)
    a, b, c = ease(.90, 1.06, z), ease(1.12, 1.28, z), ease(1.54, 1.62, z); chain([("hips", 1 - a), ("spine", a * (1 - b)), ("chest", a * b * (1 - c)), ("head", a * b * c)], max(0.0, 1 - arm - leg)); return out
def drape(p, spec, side):
    x, y, z = abs(p.x), p.y, p.z
    def hang(n, w): a = 1 - ease(.86, .95, z); b = 1 - ease(.50, .74, z); return {"hips": w * (1 - a), n + "1": w * a * (1 - b), n + "2": w * a * b}
    if spec in ("apron", "train"): return hang(spec, 1.0)
    if spec == "cape": a, b, c = 1 - ease(1.34, 1.47, z), 1 - ease(.98, 1.18, z), 1 - ease(.60, .80, z); return {"chest": 1 - a, "cape1": a * (1 - b), "cape2": a * b * (1 - c), "cape3": a * b * c}
    if spec == "robe":       # its sides go with the thighs and knees, front and back are cloth
        f = V((p.x, y - .02)).normalized().y; q = ease(.35, .90, abs(f)); out = hang("apron" if f < 0 else "train", q); a = 1 - ease(.86, .95, z); out["hips"] += (1 - q) * (1 - a); k = 1 - ease(.32, .58, z); out["upperleg" + side] = (1 - q) * a * (1 - k); out["knee" + side] = (1 - q) * a * k; return out
    if spec == "scarf": a, b = ease(.06, .20, x), ease(.30, .50, x); return {"chest": 1 - a, "scarf1": a * (1 - b), "scarf2": a * b}
    if spec == "wing": b = ease(.36, .56, x); return {"wing" + side: 1 - b, "wingtip" + side: b}
    q = ease(.10, .45, (p - V((0, -.05, 2.12))).length) * ease(2.08, 2.25, z + max(0, y - .2)); return {"head": 1 - q, "plume": q}
POSES = {"T": {}, "stand": {"upperarm.l": (0, 66, 0), "upperarm.r": (0, -66, 0), "lowerarm.l": (-18, 0, -8), "lowerarm.r": (-18, 0, 8), "upperleg.l": (0, -4, 0), "upperleg.r": (0, 4, 0)},
         "fight": {"chest": (6, 0, -14), "upperarm.r": (0, -48, -30), "lowerarm.r": (0, 0, 0), "hand.r": (-65, 0, 0), "upperarm.l": (0, 58, 30), "lowerarm.l": (0, 0, -62), "upperleg.l": (-32, -6, 0), "lowerleg.l": (34, 0, 0), "upperleg.r": (22, 8, 0), "lowerleg.r": (18, 0, 0), "head": (0, 0, 10)}}
def joint(name): n, _, s = name.partition("."); x, y, z = JOINTS[n][0]; return V((-x if s == "r" else x, y, z))
def pose(name):
    M = {}
    for side in (".l", ".r"):
        for n, (h, up) in JOINTS.items():
            k = n + (side if sided(n) else ""); 
            if k in M: continue
            q = rest(k); pr = up and M[up + (side if sided(up) else "")]
            a = POSES[name].get(k, (0, 0, 0)) if n != "knee" else [w / 2 for w in POSES[name].get("lowerleg" + side, (0, 0, 0))]
            M[k] = (pr if pr else Matrix.Identity(4)) @ Matrix.Translation(q) @ turn(*a) @ Matrix.Translation(-q)
    return M

# ---------- making meshes ----------
def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    rough, metal, light = MATERIALS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); a = t.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; g = t.nodes.new("ShaderNodeGamma"); g.inputs[1].default_value = 2.2
    t.links.new(a.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if light: t.links.new(g.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = light
    return m
RAYS = [V((math.cos(i * 2.4) * math.sqrt(1 - z * z), math.sin(i * 2.4) * math.sqrt(1 - z * z), z)) for i in range(26) for z in [1 - (i + .5) / 26]]
def steps(rows, x):
    """Straight lines through rows of (x, y), going on beyond both ends, with their corners rounded."""
    def at(x): (a, p), (b, q) = next((r for r in zip(rows, rows[1:]) if x < r[1][0]), rows[-2:]); return p + (q - p) * (x - a) / (b - a)
    return (at(x - .03) + 2 * at(x) + at(x + .03)) / 4
HANGS = {"wing": "wing", "wingtip": "wing", "float": "float", "handslot": "handslot", "shield": "handslot", "string": "handslot", "arrow": "arrow"}      # stiff things, and the joint they shrink towards
NOCK = V((-.19, .26, 1.16))      # where the arrow in the quiver ends up: lower, under the big head
def grown(p, bone=None):
    """From the body as drawn to the one shown. bone: what the point is fixed to; None goes by place."""
    if HEAD == 1: return V(p)        # body.blend stays as drawn
    p = V(p); side = -1 if p.x < 0 else 1; x, y, z = abs(p.x), p.y, p.z; neck = steps(TALL, 1.60)
    if bone in ("head", "halo", "plume", "hair"): return V((p.x * HEAD, y * HEAD, neck + (z - 1.60) * HEAD))
    if bone in HANGS:
        n = HANGS[bone]; a = V(JOINTS[n][0]); b = NOCK if n == "arrow" else grown(a, "hand" if n == "handslot" else None)
        if side < 0 and sided(n): a.x, b.x = -a.x, -b.x
        return b + (p - a) * HELD
    arm = 1.0 if bone in ("upperarm", "lowerarm", "hand") else ease(1.0, 1.2, z); up = lerp(1, 0, 1.0 if bone in ("upperarm", "lowerarm", "hand") else 1 - ease(1.50, 1.62, z))
    X = lerp(x * SLIM, steps(ARM, x) if x > .23 else x * SLIM, arm); Y = y * lerp(SLIM, .86, arm * ease(.15, .30, x)); Z = steps(TALL, min(z, 1.60)) + max(z - 1.60, 0) * lerp(.85, HEAD, up)
    X, Y = lerp(X, x * HEAD, up), lerp(Y, y * HEAD, up)
    if z < .90:          # legs: slim, but for the shoes
        w = 1.0 if bone in ("upperleg", "lowerleg", "knee", "foot") else (1 - ease(.74, .90, z)) * (1 - ease(.17, .28, math.hypot(x - .118, y))); k = lerp(SHOE, SLIM, ease(.10, .24, z)); X, Y = lerp(X, .118 * SLIM + (x - .118) * k, w), lerp(Y, y * k, w)
    return V((X * side, Y, Z))
def make(part, body=None, dark=.50):
    """Part -> Blender object, with the head at its real size. Folds and undersides are darkened by looking how much sky each point sees."""
    if part.slot in ("main", "off"): part.B = [b if b in ("shield", "string", "arrow", "chest") else "handslot" for b in part.B]     # the clips turn weapons apart from the hand
    if part.slot in ("chest", "legs"): part.hides.append("under_belt")     # linen that would cut through at the waist
    me = bpy.data.meshes.new(part.slot); me.from_pydata(part.P, [], part.F); names = sorted(set(part.M)); [me.materials.append(material(n)) for n in names]
    me.polygons.foreach_set("material_index", [names.index(m) for m in part.M]); me.polygons.foreach_set("use_smooth", [bool(s) for s in part.S]); me.update()
    ef = {}
    for f in me.polygons:
        for k in f.edge_keys: ef.setdefault(k, []).append(f)
    sharp = [False] * len(me.edges)
    for e in me.edges: fs = ef.get(e.key, []); sharp[e.index] = len(fs) == 2 and fs[0].normal.angle(fs[1].normal, 0) > math.radians(min(part.S[fs[0].index], part.S[fs[1].index]))
    me.attributes.new("sharp_edge", "BOOLEAN", "EDGE").data.foreach_set("value", sharp)
    P, F = list(part.P), [list(f) for i, f in enumerate(part.F) if i not in part.thin]
    if body and part.slot not in ("main", "off"): n = len(P); P += body.P; F += [[n + i for i in f] for f in body.F]
    tree = BVHTree.FromPolygons(P, F); glow = {i for f, m in zip(part.F, part.M) if m == "glow" for i in f}; col = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); C = np.ones((len(me.loops), 4), np.float32); cache = {}
    for f in me.polygons:
        for li in f.loop_indices:
            vi = me.loops[li].vertex_index; n = me.corner_normals[li].vector; key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in cache:
                q = n.to_track_quat("Z", "Y"); o = me.vertices[vi].co + n * .004; seen = sum(1.0 if (h := tree.ray_cast(o, q @ r, .30))[0] is None else min(1, h[3] / .30) ** 1.5 for r in RAYS) / len(RAYS); cache[key] = 1.0 if vi in glow else lerp(dark, 1.0, seen) * lerp(.90, 1.04, n.z * .5 + .5)
            C[li, :3] = np.clip(np.array(part.C[vi]) * cache[key], 0, 1)
    # worn edges catch the light
    lit = {}
    for e in me.edges:
        fs = ef.get(e.key, [])
        if sharp[e.index] and (fs[1].center - fs[0].center).dot(fs[0].normal) < 0:
            for f in fs:
                for i in e.vertices: lit[(f.index, i)] = 1 + EDGES.get(names[f.material_index], 0)
    for f in me.polygons:
        code = CODES[names[f.material_index]] / 16
        for li in f.loop_indices: C[li, :3] = np.clip(C[li, :3] * lit.get((f.index, me.loops[li].vertex_index), 1), 0, 1); C[li, 3] = code
    col.data.foreach_set("color", C.ravel()); o = bpy.data.objects.new(part.slot, me); bpy.context.collection.objects.link(o)
    W = [weigh(v.co, b) for v, b in zip(me.vertices, part.B)]; [o.vertex_groups.new(name=n) for n in sorted({n for w in W for n in w})]
    for i, w in enumerate(W):
        for n, x in w.items():
            if x > .002: o.vertex_groups[n].add([i], x, "REPLACE")
    if part.hides: o["hides"] = ",".join(part.hides)
    for v, b in zip(me.vertices, part.B): v.co = grown(v.co, "arrow" if part.slot in ("main", "off") and b == "chest" else b)      # a quiver goes with its arrow
    return o
def triangles(o): return sum(len(f.vertices) - 2 for f in o.data.polygons)
def rest(b):
    """Where a bone begins on the body the game shows."""
    n = b.partition(".")[0]; return grown(joint(b), "hand" if n == "hand" else n if n in HANGS or n in ("plume", "halo") else None)
def skeleton():
    """The bones all parts and clips share. None is turned at rest: a bone's turn is how far it has left the T-pose."""
    arm = bpy.data.objects.new("Skeleton", bpy.data.armatures.new("Skeleton")); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
    for n, (_, up) in JOINTS.items():
        for s in (".l", ".r") if sided(n) else ("",):
            b = arm.data.edit_bones.new(n + s); b.head = rest(n + s); b.tail = b.head + V((0, .1, 0)); b.roll = 0
            if up: b.parent = arm.data.edit_bones[up + (s if sided(up) else "")]
    bpy.ops.object.mode_set(mode="OBJECT"); return arm
def export(name, objects):
    arm = skeleton(); names = [o.name for o in objects]
    for o in objects:
        if o.name in SLOTS: o.name = "worn_" + o.name      # "head" and "chest" are bones: Godot would rename one of the two
        o.parent = arm; o.modifiers.new("Skeleton", "ARMATURE").object = arm
    for o in bpy.data.objects: o.select_set(o in objects or o == arm)
    os.makedirs(OUT, exist_ok=True); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), use_selection=True, export_extras=True, export_yup=True, export_animations=False, export_skins=True, export_def_bones=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    print("CHECK", name, {o.name.split(".")[0].replace("worn_", ""): triangles(o) for o in objects}, "total", sum(map(triangles, objects)))
    for o, n in zip(objects, names): o.modifiers.clear(); o.parent = None; o.name = n
    bpy.data.objects.remove(arm)

def run(job, tiers, weapons={}):
    """The end of every outfit file. tiers: 1, 2, 3 (or a name) -> function(body) -> list of Parts. Writes <job>_<tier>.glb.
    weapons: tier -> (item id, slots...): these parts are what the hero holds and go to <item id>.glb instead.
      Blender -b --factory-startup --python knight.py -- 2 picture.png [slot,slot|all [size]]   one tier, with a picture (only these slots worn; size: metres shown, 2.9)
      Blender -b --factory-startup --python knight.py                                all tiers"""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in [n for n in tiers if str(n) == args[0]] if args else tiers:
        bpy.ops.wm.read_factory_settings(use_empty=True); body = Body(); skin = body.wear()
        parts = tiers[n](body); assert len({g.slot for g in parts}) == len(parts) and all(g.slot in SLOTS for g in parts), "one Part per slot"
        worn = [make(g, body) for g in parts]; item, *held = weapons.get(n, ("",)); clothes = [o for o in worn if o.name not in held]
        if clothes: export("%s_%s" % (job, n), clothes)
        if held: export(item, [o for o in worn if o.name in held])
        if len(args) > 1:
            only = args[2].split(",") if len(args) > 2 and args[2] != "all" else SLOTS; on = [o for o in worn if o.name in only]; hidden = {h for o in on for h in o.get("hides", "").split(",")}
            picture(args[1], [o for o in skin if o.name not in hidden] + on, size=float(args[3]) if len(args) > 3 else 2.9)

# ---------- pictures ----------
def picture(path, objects, views=(("stand", -30, 12), ("stand", 0, 5), ("stand", 90, 5), ("stand", 180, 8), ("fight", -40, 14)), size=2.9, middle=1.15, cell=(520, 640), game=True):
    """One row of pictures: (pose, yaw, pitch). `game` adds the hero as small as the player sees it, enlarged 3 times."""
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"; w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree
    if "sky" not in t.nodes:
        bg = next(n for n in t.nodes if n.type == "BACKGROUND"); c = t.nodes.new("ShaderNodeTexCoord"); c.name = "sky"; x = t.nodes.new("ShaderNodeSeparateXYZ"); r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.16, .17, .16, 1); r.color_ramp.elements[1].color = (.75, .85, 1, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .7
        m = t.nodes.new("ShaderNodeMapRange"); m.inputs[1].default_value = -1; t.links.new(c.outputs["Generated"], x.inputs[0]); t.links.new(x.outputs[2], m.inputs[0]); t.links.new(m.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .75
        for rot, e in (((48, 0, -35), 3.0), ((60, 0, 130), 1.0)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = .1; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(q) for q in rot]; sc.collection.objects.link(o)
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.data.type = "ORTHO"; sc.collection.objects.link(cam); sc.camera = cam
    cam = sc.camera; rest = {o: [v.co.copy() for v in o.data.vertices] for o in objects}; [setattr(o, "hide_render", o not in objects) for o in bpy.data.objects if o.type == "MESH"]; shots, last = [], None
    for name, yaw, pitch, *small in list(views) + ([("stand", -45, 30, 1)] if game else []):
        if name != last:
            M = pose(name)
            for o in objects:
                g = [v.name for v in o.vertex_groups]
                for v, p in zip(o.data.vertices, rest[o]): q = [(g[e.group], e.weight) for e in v.groups]; s = sum(x for _, x in q) or 1; v.co = sum(((M[n] @ p) * (x / s) for n, x in q), V()) if q else p
                o.data.update()
            last = name
        y, p = math.radians(yaw), math.radians(pitch); way = V((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); cam.location = V((0, 0, middle)) + way * 8; cam.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = (cell[0] // 3, cell[1] // 3) if small else cell; cam.data.ortho_scale = cell[1] / 3 / 1080 * 20 / .7 if small else size * max(cell) / cell[1]
        f = "%s_%d.png" % (path[:-4], len(shots)); sc.render.filepath = f; bpy.ops.render.render(write_still=True); shots.append((f, bool(small)))
    for o in objects:
        for v, p in zip(o.data.vertices, rest[o]): v.co = p
        o.data.update()
    W = np.zeros((cell[1], cell[0] * len(shots), 4), np.float32)
    for i, (f, small) in enumerate(shots):
        im = bpy.data.images.load(f); a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4); a = np.kron(a, np.ones((3, 3, 1), np.float32)) if small else a; W[:a.shape[0], i * cell[0]:i * cell[0] + a.shape[1]] = a[:cell[1], :cell[0]]; bpy.data.images.remove(im); os.remove(f)
    im = bpy.data.images.new("sheet", W.shape[1], W.shape[0]); im.pixels.foreach_set(W.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im); print("PICTURE", path)
