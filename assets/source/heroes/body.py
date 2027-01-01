"""The bare hero -> body.blend (what the clothes are measured on) and assets/characters/hero/body.glb
  Blender -b --factory-startup --python assets/source/heroes/body.py [-- picture.png]
Skin in seven parts, so that clothes can hide what is under them; 8 faces, 8 hairstyles in three pieces each (their numbers are
those of scripts/characters/look.gd), and the linen every hero starts in. All painted in the first colours of look.gd, which the game multiplies."""
import sys, os, shutil, tempfile
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "creatures")]
from tailor import *
import tailor
SIZE = tailor.HEAD
import kit as clay
TONE, BLUSH, HAIR, LINEN, CLOTH, CORD = rgb("f2c39c"), rgb("e99a7c"), rgb("6b4128"), rgb("efe3c8"), rgb("8a7358"), rgb("6a4a30")

SMALL = .87      # the head as it is drawn; tailor.HEAD makes it larger at the end
def up(z): return 1.60 + (z - 1.60) * SMALL

def sculpt():
    s = clay.Sculpt((-1.05, -.40, -.02), (1.05, .40, 2.30), .0085)
    s.add(clay.tube([(0, .005, .77, .118, .158), (0, .008, .86, .125, .168), (0, 0, 1.02, .112, .154), (0, -.006, 1.18, .126, .176), (0, -.004, 1.32, .130, .212), (0, .012, 1.43, .092, .182), (0, .014, 1.50, .066, .092)]), "torso", .03)
    s.add(clay.tube([(0, .016, 1.44, .072), (0, .008, 1.66, .066)]), "torso", .05)
    s.add([clay.ball((.085, -.080, 1.32), (.095, .042, .066)), clay.ball((.09, .085, .84), (.088, .062, .085))], "torso", .05)
    s.add(clay.tube([(.20, .004, 1.41, .086), (.27, .002, 1.42, .088), (.38, 0, 1.42, .075), (.52, 0, 1.42, .060), (.61, 0, 1.42, .068), (.80, 0, 1.42, .048)]), "arms", .05)
    s.add(clay.ball((.862, 0, 1.425), (.070, .066, .042)), "hands", .03)
    for y in (-.045, -.015, .015, .045): s.add(clay.tube([(.905, y * 1.1, 1.440, .0215), (.955, y * 1.15, 1.430, .022), (.975, y * 1.12, 1.390, .0215), (.948, y * 1.1, 1.356, .020)], 4), "hands", .012)
    s.add(clay.tube([(.845, -.050, 1.41, .025), (.885, -.092, 1.392, .024), (.930, -.084, 1.362, .021)], 4), "hands", .015)
    s.add(clay.tube([(.098, .004, .84, .118, .112), (.112, 0, .68, .102, .098), (.119, -.006, .49, .078), (.121, .014, .35, .086, .078), (.121, .012, .15, .053), (.121, .012, .07, .053)]), "legs", .04)
    s.add([clay.ball((.122, .03, .048), (.054, .060, .052)), clay.ball((.127, -.062, .044), (.066, .108, .048))], "feet", .05)
    for i, r in enumerate((.026, .020, .019, .018, .016)): s.add(clay.ball((.084 + .0245 * i + .003 * (i > 0), -.160 + .009 * i * i * .35, .026), (r * .85, r * 1.45, r * 1.1)), "feet", .008)
    def h(c, r, rot=(0, 0, 0), p=2): return clay.ball((c[0] * SMALL, c[1] * SMALL, up(c[2])), [q * SMALL for q in r], rot, p)
    s.add(h((0, .012, 1.925), (.286, .290, .300), p=2.15), "head", .05)
    s.add([h((0, -.035, 1.785), (.268, .238, .182)), h((0, -.11, 1.700), (.155, .135, .095))], "head", .10)
    s.add(h((0, -.288, 1.765), (.012, .016, .011)), "head", .02)
    s.add(h((.290, .018, 1.825), (.026, .048, .072), (0, 12, -14)), "head", .02).cut(h((.324, -.004, 1.826), (.016, .028, .046), (0, 12, -14)), .012)
    s.cut(clay.ball((0, 0, -.06), (2, 2, .064)), .004)
    return s

def region(c):
    x = abs(c.x)
    return "skin_head" if c.z > 1.585 else "skin_neck" if c.z > 1.44 and x < .12 else "skin_hands" if x > .80 else "skin_arms" if x > .245 and c.z > 1.2 else "skin_torso" if c.z > .80 else "skin_legs" if c.z > .13 else "skin_feet"

def mold(p):
    """The face, a little finer than the sculpt: sockets, cheeks, lips and chin."""
    x, z = abs(p.x) / SMALL, 1.60 + (p.z - 1.60) / SMALL; bump = lambda a, b, w, h, d: d * math.exp(-((x - a) / w) ** 2 - ((z - b) / h) ** 2)
    return p + V((0, -1, 0)) * (bump(.130, 1.850, .060, .050, -.006) + bump(.165, 1.752, .050, .036, .005) + bump(0, 1.712, .040, .016, .0045) + bump(0, 1.694, .040, .008, -.0025) + bump(0, 1.668, .045, .022, .005) + bump(0, 1.840, .020, .040, .003))
def finer(g, normals, k, tree):
    """Four times the triangles on the face and the ears; the rest of the head, and its edge to the neck, stay as they are."""
    def fine(p): return p.z > 1.615 and (p.y < -.12 and p.z < 1.96 or abs(p.x) > .225 and 1.70 < p.z < 1.89 and -.06 < p.y < .08)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in g.P]; [bm.faces.new([vs[i] for i in f]) for f in g.F]; bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if not e.is_boundary and all(fine(v.co) for v in e.verts)], cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.verts.index_update()
    new = [i for i, v in enumerate(bm.verts) if fine(v.co)]; bm.verts.ensure_lookup_table()
    for i in new: v = bm.verts[i]; _, j, _ = tree.find(v.co); n = V(k.N[j]); v.co = mold(v.co - n * (v.co - V(k.P[j])).dot(n))
    bm.normal_update(); near = {i for i in new if bm.verts[i].co.y < -.12}; N = [v.normal.copy() if i in near else V(k.N[tree.find(v.co)[1]]) for i, v in enumerate(bm.verts)]
    g.P = [v.co.copy() for v in bm.verts]; g.F = [[v.index for v in f.verts] for f in bm.faces]; g.M = ["skin"] * len(g.F); g.S = [180] * len(g.F); g.B = [None] * len(g.P); bm.free(); return N
def skin():
    k = clay.Skin("body", sculpt(), lambda k: clay.flat((1, 1, 1), len(k.P)), "x", even=14); o = k.high; f = np.array([0, 0, 1.9]); P = np.array(k.P)
    tree = clay.KDTree(len(P)); [tree.insert(p, i) for i, p in enumerate(P)]; tree.balance()
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True); bm.to_mesh(o.data); bm.free()      # one half, then its mirror image
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = 2400 / len(o.data.polygons); m = o.modifiers.new("m", "MIRROR"); m.use_clip = True; m.merge_threshold = .004; bpy.context.view_layer.objects.active = o
    for n in ("d", "m"): bpy.ops.object.modifier_apply(modifier=n)
    me = o.data; normals = [V(k.N[tree.find(v.co)[1]]) for v in me.vertices]; parts = {n: {} for n in SKIN}; faces = {n: [] for n in SKIN}
    for p in me.polygons: n = region(p.center); q = parts[n]; faces[n].append([q.setdefault(i, len(q)) for i in p.vertices])
    flat = k.P
    for _ in range(14): flat = flat + (k.near(flat) - flat) * .5
    crease = np.clip(((flat - k.P) * k.N).sum(1) / .0022, 0, 1); out = []      # how deep a point lies between its neighbours
    for n in SKIN:
        g = Part(n); ids = list(parts[n]); g.P = [me.vertices[i].co.copy() for i in ids]; g.F = faces[n]; g.M = ["skin"] * len(g.F); g.S = [180] * len(g.F); g.B = [None] * len(ids); N = [normals[i] for i in ids]
        if n == "skin_head": N = finer(g, N, k, tree)
        for p in g.P:
            x, y, z = abs(p.x), p.y, p.z; z = 1.60 + (z - 1.60) / SMALL if z > 1.60 else z; x = x / SMALL if z > 1.60 else x; b = .55 * math.exp(-(((x - .165) / .055) ** 2 + ((z - 1.762) / .038) ** 2)) * (y < -.12) + .30 * ease(.27, .31, x) * (1.7 < z < 1.95) + .35 * ease(.93, .97, x) + .22 * math.exp(-((z - .49) / .05) ** 2) * (y < 0) + .3 * (1 - ease(.02, .06, z)) + .30 * ease(.13, .17, -y) * (z < .1) + .16 * math.exp(-((abs(p.x) - .53) / .04) ** 2) * (y > .03) * (z > 1.3) + .25 * math.exp(-((abs(p.x) - .915) / .014) ** 2) * (z > 1.44); c = blend(TONE, BLUSH, min(b, .8)); d = crease[tree.find(p)[1]] * (n in ("skin_hands", "skin_feet") or x > .27 and z > 1.6); g.C.append(blend(shade(c, 1 + .05 * (n == "skin_hands" and x > .88 and p.z > 1.435)), rgb("a85f48"), .55 * d))
        out.append((g, N))
    bpy.data.objects.remove(o); return out

# ---------- faces: thin coloured sheets on the skin. Places are given as if the head were not drawn SMALL ----------
INK, WHITE, IRIS = rgb("2b1a1c"), rgb("ffffff"), rgb("3f9df0")
class Face:
    """x: 0 is the middle of the face, or of an eye when one is being drawn (its outer side is +); lift: how far a sheet stands off the skin."""
    def __init__(s, n, body): s.g = Part("face_%d" % n, body); s.g.bone = "head"; s.side, s.eye = 1, V((0, 0))
    def at(s, x, z, lift):
        x, z = (x + s.eye.x) * s.side * SMALL, up(z + s.eye.y); hit = s.g.body.tree.ray_cast(V((x, -1, z)), V((0, 1, 0))); return (hit[0] if hit[0] else V((x, 0, z))) - V((0, lift, 0))
    def grid(s, rows, color, mat="matte", ring=False):
        """rows of (x, z, lift); color(i, j) or one colour. ring: every row is closed."""
        n, m = len(rows), len(rows[0]); P = [s.at(*q) for r in rows for q in r]; C = [color(i, j) for i in range(n) for j in range(m)] if callable(color) else color
        F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m if ring else m - 1)]; turned = sum(((P[f[1]] - P[f[0]]).cross(P[f[2]] - P[f[0]]) + (P[f[2]] - P[f[0]]).cross(P[f[3]] - P[f[0]])).y for f in F) > 0
        with s.g.use(mat=mat): s.g.solid(P, [f[::-1] if turned else f for f in F], C, 80, keep=True)
    def stroke(s, points, color, mat="skin", lift=.003, k=3, high=.6):
        """A brush stroke through (x, z, half width), a little raised in its middle. color: one, or a list from start to end."""
        r = curve(points, k); n = len(r); rows = []; cs = color if isinstance(color[0], (tuple, list)) else [color] * 2
        for i, (x, z, w) in enumerate(r): d = V((r[min(i + 1, n - 1)][0] - r[max(i - 1, 0)][0], r[min(i + 1, n - 1)][1] - r[max(i - 1, 0)][1])).normalized() * max(w, .0002); rows.append([(x - d.y * q, z + d.x * q, lift + max(w, 0) * high * (q == 0)) for q in (-1, 0, 1)])
        def tone(i, j): q = i / (n - 1) * (len(cs) - 1); a = min(int(q), len(cs) - 2); return blend(cs[a], cs[a + 1], q - a)
        s.grid(rows, tone, mat)
    def dot(s, x, z, r, color, mat="skin", lift=.0025, n=8, flat=1.0): s.grid([[(x + math.cos(math.tau * a / n) * r * q, z + math.sin(math.tau * a / n) * r * q * flat, lift) for a in range(n)] for q in (.02, 1)], color, mat, True)
    def eyes(s, w=.060, top=.058, low=.058, x=.137, z=1.836, tilt=0.0, round=(2.3, 2.2), lean=0.0, iris=(.040, .050), look=(-.004, -.003), lash=(.006, .017), wing=(.018, .010), under=.0028, crease=.016, lid=.90, shadow=None, tips=0, ink=INK, pupil=.42):
        """w, top, low: half width, height over and under the corners; tilt: how much higher the outer corner is; round: how square top and bottom are;
        lean: where the top is highest (-1 at the nose, 1 outside). lash: thickness at the nose and outside. tips: single lashes. crease: height of the fold over the eye."""
        def arc(u, p): return max(0.0, 1 - abs(u) ** p) ** (1 / p)
        def over(u): q = max(-1, min(1, u)); return tilt * q / 2 + top * arc(q - lean * (1 - q * q) * .5, round[0])
        def below(u): q = max(-1, min(1, u)); return tilt * q / 2 - low * arc(q + .1 * (1 - q * q), round[1])
        x, z, w, top, low, iris = x + .006, z - .022, w * 1.10, top * 1.16, low * 1.14, (iris[0] * 1.26, iris[1] * 1.30)
        U = [-math.cos(math.pi * i / 16) for i in range(17)]; cx, cz = look; rx, rz = iris; mid_z = (over(0) + below(0)) / 2
        for side in (1, -1):
            s.side, s.eye = side, V((x, z))
            s.grid([[(u * w, lerp(below(u), over(u), v), .0016 + .002 * v * (1 - v)) for u in U] for v in (0, .5, .8, 1)], lambda i, j: (rgb("fdfaf6"), rgb("fdfaf6"), rgb("e4e6f2"), rgb("b9bdd6"))[i])
            def inside(px, pz, lift): u = max(-1, min(1, px / w)); return (px, max(below(u) + .001, min(over(u) - .001, pz)), lift)
            def disc(px, pz, a, b, rings, color, mat, lift, n=16): s.grid([[inside(px + math.cos(math.tau * q / n) * a * r, pz + math.sin(math.tau * q / n) * b * r, lift) for q in range(n)] for r in rings], color, mat, True)
            def glow(i, j): h = math.sin(math.tau * j / 16) * (.02, .62, .84, .90, 1)[i]; return shade(IRIS, .34 if i > 3 else lerp(1.30, .50, ease(-.75, .55, h)) * (1.0 if i > 1 else .9))
            disc(cx, cz + mid_z, rx, rz, (.02, .62, .84, .90, 1), glow, "eye", .0045); disc(cx, cz + mid_z + .003, rx * pupil, rz * pupil * 1.1, (.02, 1), rgb("17121f"), "matte", .0062)
            disc(cx * 1.0 - .36 * rx * side, cz + mid_z + .40 * rz, rx * .33, rz * .30, (.02, 1), WHITE, "matte", .0080); disc(cx + .40 * rx * side, cz + mid_z - .46 * rz, rx * .16, rz * .14, (.02, 1), rgb("eef6ff"), "matte", .0080, 12)
            L = [q / 14 * 2 - 1 for q in range(15)]; thick = [lerp(*lash, ease(-1, .75, u)) * (.35 + .65 * ease(-1, -.6, u)) for u in L]
            a = [(u * w * 1.02, over(u) - .003, .0060) for u in L] + [(w + wing[0], tilt / 2 + wing[1], .003)]; b = [(u * w * 1.06, over(u) + t, .0035) for u, t in zip(L, thick)] + [(w + wing[0], tilt / 2 + wing[1] + .001, .003)]
            s.grid([a, [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, .0095 if i < 15 else .003) for i, (p, q) in enumerate(zip(a, b))], b], lambda i, j: shade(ink, (1, 1.25, 1.0)[i]))
            for i in range(tips): u = .98 - .30 * i; px, pz = u * w, over(u) + .006; s.stroke([(px, pz, .0055), (px + .016 - .004 * i, pz + .010 + .005 * i, .0035), (px + .026 - .008 * i, pz + .022 + .005 * i, 0)], ink, "matte", .005, 3)
            if under: s.stroke([(u * w * 1.01, below(u) - .001, under * (.2 + .8 * ease(-.7, .8, u))) for u in (-.75, -.35, .1, .5, .8, .97)], shade(ink, 1.6), "matte", .004, 2)
            if crease:
                B = [(u * w * 1.04, over(u) + t + crease * (.30 + .70 * arc(u * .97, 2)), .0025) for u, t in zip(L, thick)]
                s.grid([[(q[0], q[1] - .004, .0028) for q in b[:15]], B], lambda i, j: shade(shadow or blend(TONE, BLUSH, .22), lid + .05 - (.05 if i else 0)), "skin")
                s.stroke([(q[0], q[1], .0032 * (.25 + .75 * arc(u, 2))) for q, u in list(zip(B, L))[::2]], shade(TONE, .82), lift=.0035, k=1)
        s.side, s.eye = 1, V((0, 0))
    def brows(s, points, color=.60, lift=.004, other=None):
        """points for the hero's left brow, from the nose outwards; other: (up, turn) of the right one."""
        for side in (1, -1):
            s.side = side; q = points if side > 0 or not other else [(x, z + other[0] + (x - .06) * other[1], w) for x, z, w in points]; s.stroke(q, [shade(HAIR, color * .92), shade(HAIR, color * 1.1), shade(HAIR, color)], "hair", lift, 3, .45)
        s.side = 1
    def both(s, f): f(); s.side = -1; f(); s.side = 1
    def nose(s, w=.014, tone=.74, z=1.757): w, tone, z = w * .55, tone + .08, z - .006; s.stroke([(-w, z + .004, .0005), (-w * .5, z - .001, .0032), (w * .5, z - .001, .0032), (w, z + .004, .0005)], shade(TONE, tone), k=3, lift=.0015)
    def lips(s, line, tone=.50, under=.018, full=None):
        """A closed mouth. line: strokes points; full: (upper, lower) heights of painted lips."""
        line = [(x * .74, z, q * .85) for x, z, q in line]; rose = rgb("de7c6e"); xs = [p[0] for p in line]; a, b = min(xs), max(xs)
        def h(x): return next((lerp(p[1], q[1], (x - p[0]) / (q[0] - p[0])) for p, q in zip(line, line[1:]) if p[0] <= x <= q[0]), line[-1][1])
        if full:
            X = [lerp(a, b, i / 12) for i in range(13)]; v = lambda x: (x - (a + b) / 2) / ((b - a) / 2)
            s.grid([[(x, h(x) - full[1] * math.sqrt(max(0, 1 - v(x) ** 2)) * q, .002 + .004 * (q == .5)) for x in X] for q in (0, .5, 1)], lambda i, j: shade(rose, (.92, 1.12, 1.0)[i]), "skin")
            s.grid([[(x, h(x) + full[0] * (1 - abs(v(x)) ** 1.5) * (1 - .30 * math.exp(-(v(x) / .16) ** 2)) * q, .002 + .003 * (q == .5)) for x in X] for q in (0, .5, 1)], shade(rose, .88), "skin")
        elif under: m = (a + b) / 2; s.stroke([(m - .016, h(m) - under + .002, .0005), (m, h(m) - under, .0032), (m + .016, h(m) - under + .002, .0005)], shade(TONE, .82), k=3, lift=.0015)
        s.stroke([(x * 1.18, z, q * 1.2) for x, z, q in line], blend(shade(TONE, tone), rgb("8a3a30"), .45), lift=.0065 if full else .0025, k=3)
    def grin(s, w=.050, h=.036, z=1.728, lift=.012, teeth=.36, turn=0.0):
        """An open mouth: its corners are `lift` higher than the middle of the upper lip."""
        w, h = w * .84, h * .90; X = [-math.cos(math.pi * i / 14) for i in range(15)]; t = lambda x: z + lift * x * x + turn * x; b = lambda x: t(x) - h * max(0.0, 1 - abs(x) ** 2.4) ** .6
        def part(lo, hi, c, up_, mat="matte"): s.grid([[(x * w, lerp(b(x), t(x), q), up_) for x in X] for q in (lo, (lo + hi) / 2, hi)], c, mat)
        part(-.10, 1.08, shade(TONE, .62), .0015, "skin"); part(0, 1, rgb("6b2230"), .0030); part(1 - teeth, .99, rgb("fffaf2"), .0045)
        s.grid([[(x * w * .62, max(b(x * .62) + .001, z - h * (1 - q * (.42 - .30 * x * x))), .0045) for x in X] for q in (.02, .5, 1)], lambda i, j: shade(rgb("e5727a"), .9 + .08 * i), "matte")
        s.both(lambda: s.stroke([(w * 1.02 - .004, z + lift - .006 + turn * s.side, .0012), (w * 1.08, z + lift + .001 + turn * s.side, .0034), (w * 1.10, z + lift + .008 + turn * s.side, .0006)], shade(TONE, .66), k=3))
    def blush(s, x=.178, z=1.762, n=3, tone=.5, size=1.0):
        for i in range(n): d = (i - (n - 1) / 2) * .019 * size; s.both(lambda: s.stroke([(x + d - .006 * size, z - .013 * size, .0005), (x + d, z, .0042 * size), (x + d + .006 * size, z + .013 * size, .0005)], blend(TONE, rgb("e0705c"), tone), k=2, lift=.0015, high=0))

def faces(body):
    out = []
    def new(): out.append(Face(len(out), body)); return out[-1]
    f = new()       # 0 Bold: wide open, brows drawn down to the nose, one corner of the mouth up
    f.eyes(tilt=.010, lash=(.007, .021), wing=(.020, .014), lean=.15); f.brows([(.062, 1.925, .007), (.095, 1.939, .0135), (.140, 1.953, .012), (.196, 1.946, .002)]); f.nose(); f.lips([(-.040, 1.724, .0008), (-.018, 1.716, .0042), (.012, 1.715, .0044), (.036, 1.725, .0036), (.047, 1.735, .0010)])
    f = new()       # 1 Gentle: big round eyes, soft high brows
    f.eyes(w=.060, top=.066, low=.058, tilt=-.010, round=(2.1, 2.1), iris=(.044, .056), lash=(.005, .013), wing=(.012, -.002), tips=2, crease=.014, ink=rgb("38211f")); f.brows([(.072, 1.957, .004), (.105, 1.973, .0075), (.150, 1.972, .0065), (.195, 1.950, .001)], .70); f.nose(.010, .80); f.blush(tone=.38); f.lips([(-.028, 1.726, .0008), (-.012, 1.718, .0034), (.012, 1.718, .0034), (.028, 1.726, .0008)], .58, .015)
    f = new()       # 2 Sharp: narrow, rising outwards, a scar on the cheek
    f.eyes(w=.063, top=.040, low=.036, tilt=.034, round=(1.9, 1.8), lean=.25, iris=(.034, .043), look=(-.004, .002), lash=(.006, .019), wing=(.026, .020), crease=.013, pupil=.36); f.brows([(.056, 1.898, .005), (.090, 1.920, .0105), (.145, 1.951, .009), (.204, 1.966, .001)]); f.nose(.012, .70); f.lips([(-.036, 1.720, .0008), (-.012, 1.719, .0038), (.016, 1.722, .0040), (.038, 1.734, .0034), (.047, 1.744, .0008)], under=.016)
    f.side = -1; f.stroke([(.146, 1.792, .0008), (.166, 1.762, .0050), (.180, 1.730, .0008)], rgb("fbdcc8"), k=3, lift=.003); [f.stroke([(x - .011, z - .005, .0005), (x, z, .0022), (x + .011, z + .005, .0005)], rgb("d98d74"), k=2, lift=.0035) for x, z in ((.158, 1.773), (.171, 1.751))]; f.side = 1
    f = new()       # 3 Sleepy: heavy lids half way down
    f.eyes(w=.062, top=.024, low=.052, tilt=-.012, round=(3.2, 2.2), iris=(.041, .050), look=(-.002, -.004), lash=(.006, .013), wing=(.012, -.008), crease=.036, lid=.96); f.brows([(.070, 1.941, .005), (.105, 1.950, .010), (.150, 1.946, .009), (.198, 1.926, .001)], .66); f.nose(.012, .78); f.lips([(-.026, 1.720, .0008), (-.010, 1.722, .0034), (.008, 1.718, .0034), (.026, 1.722, .0008)], under=.014)
    f.both(lambda: f.stroke([(.104, 1.764, .0004), (.135, 1.756, .0026), (.166, 1.762, .0004)], shade(TONE, .78), k=3, lift=.0015))
    f = new()       # 4 Cheerful: laughing
    f.eyes(w=.060, top=.066, low=.046, tilt=.002, round=(2.1, 2.6), iris=(.043, .054), look=(-.004, .001), lash=(.006, .015), wing=(.016, .004), tips=1, crease=.014); f.brows([(.068, 1.966, .005), (.103, 1.989, .0105), (.150, 1.987, .009), (.196, 1.960, .001)], .66); f.nose(.012, .76, 1.762); f.grin(); f.blush(z=1.768, tone=.55, size=1.1)
    f = new()       # 5 Stern: heavy straight brows, short stubble
    f.eyes(w=.060, top=.038, low=.042, tilt=.012, round=(2.8, 2.0), iris=(.034, .043), look=(-.004, .002), lash=(.008, .015), wing=(.010, .004), crease=.010, lid=.84, under=.002); f.brows([(.050, 1.893, .010), (.085, 1.906, .0165), (.140, 1.924, .0150), (.200, 1.921, .003)], .56, .005); f.nose(.018, .68); f.lips([(-.038, 1.712, .0008), (-.018, 1.719, .0042), (.018, 1.719, .0042), (.038, 1.712, .0008)], under=.019)
    f.both(lambda: f.stroke([(.018, 1.900, .0004), (.014, 1.918, .0024), (.017, 1.934, .0004)], shade(TONE, .74), k=2, lift=.0015)); beard(f)
    f = new()       # 6 Freckled: a crooked grin, one brow up
    f.eyes(w=.060, top=.060, low=.056, tilt=.004, round=(2.2, 2.2), iris=(.041, .052), lash=(.006, .015), wing=(.015, .006), tips=1); f.brows([(.066, 1.938, .005), (.100, 1.956, .011), (.148, 1.958, .0095), (.196, 1.936, .001)], .66, other=(.014, .10)); f.nose(.012, .74); f.grin(.038, .020, 1.722, .010, .55, .005)
    for x, z, r in ((.096, 1.757, .0052), (.120, 1.766, .0044), (.142, 1.752, .0055), (.166, 1.768, .0045), (.186, 1.752, .0050), (.118, 1.742, .0040), (.160, 1.738, .0042), (.202, 1.772, .0038)): f.both(lambda: f.dot(x + .003 * f.side, z + .002 * f.side, r, rgb("c98962"), n=6))
    f = new()       # 7 Elegant: almond eyes, long lashes, full lips, a beauty mark
    f.eyes(w=.064, top=.052, low=.040, tilt=.026, round=(1.9, 1.9), lean=.2, iris=(.038, .048), look=(-.003, .001), lash=(.005, .018), wing=(.028, .020), tips=3, crease=.016, lid=.92, shadow=rgb("e3a08c"), under=.0022); f.brows([(.064, 1.931, .0035), (.100, 1.951, .0072), (.150, 1.969, .0062), (.204, 1.956, .001)], .62); f.nose(.010, .78); f.lips([(-.033, 1.727, .0008), (-.014, 1.722, .0026), (0, 1.7205, .0028), (.014, 1.722, .0026), (.033, 1.727, .0008)], .42, full=(.013, .017)); f.dot(.064, 1.708, .0052, rgb("6b3a2c"), n=8, lift=.003); f.blush(n=2, tone=.28)
    return [f.g for f in out]

def beard(f):
    """Short strokes on the jaw and over the lip."""
    rows = [(1.752, .024, .060, 4), (1.700, .052, .150, 6), (1.684, .010, .140, 8), (1.668, .004, .125, 8), (1.652, .008, .105, 6)]
    for i, (z, a, b, n) in enumerate(rows):
        for j in range(n): x = lerp(a, b, (j + .5 * (i % 2)) / n) + .004 * math.sin(j * 7 + i); q = z + .003 * math.sin(j * 5 + i * 3) + (.05 * (x / .15) ** 2 if i else 0); f.both(lambda: f.stroke([(x, q + .0045, .0017), (x + .0012, q - .0050, .0003)], shade(HAIR, .92), "hair", .0018, 1, 0))

# ---------- hair ----------
MID, ROUND = V((0, .012 * SMALL, up(1.925))), V((.286, .290, .300)) * SMALL       # the skull
RIM, BROW = 1.95, 2.02       # hats begin here: what is higher belongs to the crown; on the brow a little more is shown
def way(az, el): a, e = math.radians(az), math.radians(el); return V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
def orb(az, el, gap=.02): return over(way(az, el), gap)
def over(d, gap): return MID + d * (max((SKULL.ray_cast(MID, d)[3] or 0) if d.z > -.75 else 0, 1 / math.sqrt(sum((q / r) ** 2 for q, r in zip(d, ROUND)))) + gap)
def hang(az, r, z): return V((math.sin(math.radians(az)) * r, .010 - math.cos(math.radians(az)) * r, z))
def comb(a, b, gaps, start=0.0):
    """The shortest way over the skull between two places (az, el), with a gap for every step."""
    a, b = way(*a), way(*b); L = a.angle(b); n = len(gaps) - 1; return [over((a * math.sin((1 - t) * L) + b * math.sin(t * L)) / math.sin(L), g) for t, g in ((lerp(start, 1, i / n), g) for i, g in enumerate(gaps))]
class Hair:
    def __init__(s, n, body): s.p = {k: Part("hair_%d_%s" % (n, k), body) for k in ("top", "low", "fringe")}; [(setattr(q, "bone", "head"), setattr(q, "mat", "hair")) for q in s.p.values()]
    def lock(s, path, w, tone=1.0, to=None, k=3, high=.42, back=False, colors=(.66, .86, 1.0, 1.06), up=None, twist=0.0):
        """A lock of hair: arched outside, open on the skull (back closes it). w: half widths along the path. to: its piece; without, it is cut in two at the brim of a hat."""
        tone, high, colors = 1 + (tone - 1) * .45, high * .72, [1 + (q - 1) * .45 for q in colors]      # smooth, doll-like masses
        w = [w * q for q in (.60, 1.12, 1.18, .95, 0)] if not isinstance(w, (list, tuple)) else w; m = len(path); W = [lerp(w[min(int(t), len(w) - 2)], w[min(int(t), len(w) - 2) + 1], t - min(int(t), len(w) - 2)) for t in (i / (m - 1) * (len(w) - 1) for i in range(m))]
        rows = curve([(*p, q) for p, q in zip(path, W)], k); n = len(rows); ring = []; last = None
        for i, r in enumerate(rows):
            p = V(r[:3]); d = (V(rows[min(i + 1, n - 1)][:3]) - V(rows[max(i - 1, 0)][:3])).normalized(); u = p - MID; u = V((u.x / ROUND.x ** 2, u.y / ROUND.y ** 2, max(u.z, u.z * .15) / ROUND.z ** 2)).normalized() if up is None else V(up); u = u - d * u.dot(d); u = u if u.length > .15 or last is None else last - d * last.dot(d); u.normalize(); last = u.copy()
            if twist: u = Matrix.Rotation(math.radians(twist) * i / (n - 1), 3, d) @ u
            t = i / (n - 1); q = t * (len(colors) - 1); a = min(int(q), len(colors) - 2); c = shade(HAIR, lerp(colors[a], colors[a + 1], q - a) * tone * 1.28); side = d.cross(u); h = max(r[3], .0006)
            ring.append((p.z, [(p + side * h - u * h * .12, shade(c, .90)), (p + side * h * .42 + u * h * high, shade(c, 1.0)), (p - side * h * .30 + u * h * high * 1.06, shade(c, 1.03)), (p - side * h - u * h * .12, shade(c, .93))]))
        def put(run, piece):
            if len(run) < 2: return
            P = [q for r in run for q, _ in r]; C = [c for r in run for _, c in r]; F = [[i * 4 + g, i * 4 + g + 1, i * 4 + g + 5, i * 4 + g + 4] for i in range(len(run) - 1) for g in range(3)] + ([[i * 4 + 3, i * 4, i * 4 + 4, i * 4 + 7] for i in range(len(run) - 1)] if back else [])
            s.p[piece].solid(P, F, C, 75, keep=True)
        if to: return put([r for _, r in ring], to)
        run, where = [], ring[0][0] > RIM
        for z, r in ring:
            if (z > RIM) != where: t = (RIM - old[0]) / (z - old[0]); m = [(p.lerp(q, t), blend(c, e, t)) for (p, c), (q, e) in zip(old[1], r)]; put(run + [m], "top" if where else "low"); run, where = [m], not where
            run.append(r); old = (z, r)
        put(run, "top" if where else "low")
    def scalp(s, line, gap=.015, tone=.80, wide=84):
        """What shows between the locks. line: (angle, elevation) of the hairline from the brow to the nape, on both sides."""
        n = 26; edge = lambda az: next(lerp(p[1], q[1], ease(p[0], q[0], az)) for p, q in zip(line, line[1:]) if p[0] <= min(az, 180) <= q[0]); rim, brow = (math.degrees(math.asin((h - MID.z) / ROUND.z)) for h in (RIM, BROW))
        for j in range(n):
            a, b = (-180 + 360 * (j + q) / n for q in (-.03, 1.03)); front = abs((a + b) / 2) < wide; c = brow if front else rim
            for piece, rows in (("top", [[(q, lerp(89.9, max(c, edge(abs(q))), t)) for q in (a, b)] for t in (0, .2, .4, .6, .8, 1)]), ("fringe" if front else "low", [[(q, lerp(c, min(c, edge(abs(q))), t)) for q in (a, b)] for t in (0, .5, 1)])):
                s.p[piece].solid([orb(*q, gap) for r in rows for q in r], [[i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1] for i in range(len(rows) - 1)], shade(HAIR, tone), 80, keep=True)
    def band(s, at, r, color, axis, to="low", thick=.011, mat="cloth"):
        """A tie round a tail."""
        m = Matrix.Translation(at) @ V(axis).to_track_quat("Z", "Y").to_matrix().to_4x4()
        with s.p[to].use(at=m, mat=mat): s.p[to].lathe([(r, -thick, shade(color, .8)), (r + .008, -thick * .5, color), (r + .010, thick * .3, shade(color, 1.1)), (r, thick, shade(color, .9))], color, 8, 60)
LINE = [(0, 18), (30, 17), (55, 11), (70, 2), (84, -2), (96, -5), (112, -24), (135, -40), (180, -46)]        # a hairline over the ears down to the nape
def spread(n, a, b): return [lerp(a, b, i / (n - 1)) for i in range(n)]

def tousled(s):
    s.scalp(LINE); top = (165, 66)
    for i, az in enumerate(spread(8, 108, 252)): s.lock(comb((az, 8), (az + 4, -40 - 5 * math.sin(math.radians((az - 108) * 1.25))), (.016, .034, .034, .020)), .050, .84 + .07 * (i % 2), "low")       # nape
    for i, az in enumerate(spread(10, 80, 280)): s.lock(comb(top, (az + 6, -10 - 9 * (i % 2)), (.030, .058, .062, .052, .046), .12), .060, .96 + .09 * (i % 2))
    for a, el, w in ((74, -16, .034), (88, -20, .030), (-74, -16, .034), (-88, -20, .030)): s.lock(comb((a * 1.05, 22), (a, el), (.012, .026, .022, .008)), w, .92, "low")
    for i, (az, el, w) in enumerate(((60, -3, .046), (40, 1, .050), (20, -1, .050), (2, 3, .046), (-15, -2, .050), (-36, 2, .052), (-58, -3, .046))): s.lock(comb((az * .7 + 12, 42), (az, el), (.006, .016, .022, .022, .018)), w, (1.0, 1.08, .96, 1.06, 1.0, 1.08, .98)[i], "fringe")
    for i, (az, el, w, g) in enumerate(((72, 4, .056, .040), (47, 10, .056, .042), (22, 16, .056, .046), (-2, 14, .054, .046), (-26, 17, .056, .046), (-50, 10, .056, .042), (-74, 4, .056, .040))): s.lock(comb(top, (az, el), (.030, .060, .068, .058, g), .10), w, 1.0 + .07 * (i % 2), "top")
    for az, el, w, tip, tone in ((22, 42, .050, .110, 1.10), (-38, 46, .050, .100, 1.06), (88, 34, .050, .095, 1.02), (-100, 36, .050, .100, 1.08), (150, 20, .050, .100, 1.0), (212, 24, .050, .100, 1.05)): s.lock(comb((165, 72), (az, el), (.045, .085, .092, tip), .0), w, tone, "top", back=True)

def swept(s):
    s.scalp(LINE, tone=.86)
    for i, az in enumerate(spread(8, 112, 248)): s.lock(comb((az, 14), (180 + (az - 180) * .80, -44), (.014, .030, .030, .012)), .050, .86 + .08 * (i % 2), "low")
    for m in (1, -1):
        for i, (az, el, to, e2, w) in enumerate(((58, 21, 158, 20, .040), (63, 13, 160, 8, .038), (69, 5, 162, -4, .036), (78, -2, 163, -15, .034), (92, -5, 164, -26, .032))): s.lock(comb((az * m, el), (to * m, e2), (.004, .022, .028, .028, .024, .020)), [w * .5, w, w * 1.15, w * 1.1, w * .7, 0], .92 + .08 * (i % 2), high=.32)
    line = lambda az: 14 + 8 * math.sin(math.radians(min(abs(az), 50) * 1.8))
    for i, az in enumerate((-58, -40, -20, 2, 24, 45, 62)): s.lock(comb((az, line(az) - 3), (az * .85 + 12, 50), (.004, .010, .017, .012)), [.020, .036, .044, .024], .92 + .12 * (i % 2), "fringe", high=.30)
    for i, (az, d, rise, w, t) in enumerate(((-58, 0, .056, .054, .94), (-40, 0, .068, .056, 1.04), (-20, 0, .072, .058, .96), (2, 0, .074, .060, 1.08), (24, 0, .072, .058, .98), (45, 0, .064, .054, 1.06), (62, 0, .050, .052, .94), (-30, 12, .088, .042, 1.12), (-8, 12, .092, .044, 1.02), (15, 12, .090, .042, 1.14), (36, 12, .084, .040, 1.04))):
        e = line(az) - 3; k = 1 - abs(az) / 90; s.lock([orb(az, e, .010), orb(az + 5 * k, e + 11, .014 + rise * .42), orb(az * .96 + 15 * k, 50, rise * 1.02), orb(az * .8 + 28 * k, 80, rise * .60 + .012), orb(180 - az * .80 + 4, 48, .050), orb(180 - az * .88, 14, .044), orb(180 - az * .8, -14 + 1.6 * d - 9 * (i % 2), .036)], [w * .40, w * .80, w, w * 1.15, w * 1.15, w * .85, 0], t, None, k=2, high=.30, colors=(.92, 1.10, 1.06, .94, .92, 1.0))
    for m in (1, -1): [s.lock(comb((a * m, el), (155 * m, e2), (.004, .026, .036, .038, .030)), [.02, .046, .054, .046, 0], t, None, 2, high=.32) for a, el, e2, t in ((62, 27, 20, 1.0), (66, 36, 34, 1.08), (64, 47, 50, .98))]
    for i, az in enumerate((140, 165, 190, 215)): s.lock(comb((az, 40), (az, -22 + 6 * (i % 2)), (.024, .036, .038, .032)), .050, .92 + .06 * (i % 2))
    s.lock([orb(-20, 30, .020), orb(-27, 17, .030), orb(-33, 4, .026), orb(-30, -7, .022)], [.010, .016, .012, 0], 1.04, "fringe"); s.lock([orb(-14, 30, .020), orb(-18, 18, .032), orb(-23, 8, .028), orb(-21, 1, .026)], [.008, .012, .009, 0], 1.10, "fringe")

def bangs(s, n=8, wide=50, low=2, part=0, tip=.55, w=.041):
    for i, az in enumerate(spread(n, -wide, wide)): s.lock(comb((az * .72 + part, 42), (az, low - 3 * (abs(az) / wide) ** 2 + 2 * (i % 2)), (.006, .017, .023, .021)), [w * .55, w * .95, w, w * tip], .98 + .08 * (i % 2), "fringe")

def bob(s):
    s.scalp(LINE); bangs(s); top = (180, 80)
    def curtain(az, r, z, w, tone, start=.10, g=.040): s.lock(comb(top, (az, 6), (.030, .066, .062, g + .012, g) if start < .5 else (.012, .018, .028, g - .006, g), start) + [hang(az, r + .012, 1.80), hang(az, r + .004, 1.725), hang(az * .985 + 2.7, r - .035, z)], [w * .55, w, w * 1.1, w * 1.08, w * 1.05, w * .95, w * .45], tone, k=2, colors=(.70, .86, 1.10, .98, .94, .84))
    for i, az in enumerate(spread(12, 66, 294)): curtain(az, .285, 1.665, .062, .90 + .06 * (i % 2), .60)
    for i, az in enumerate(spread(11, 76, 284)): curtain(az, .300, 1.69 + .012 * (i % 2), .050, 1.0 + .06 * (i % 2), .18, .046)
    for m in (1, -1): s.lock([orb(60 * m, 44, .02), orb(58 * m, 20, .030), hang(57 * m, .285, 1.86), hang(54 * m, .282, 1.76), hang(50 * m, .262, 1.675)], [.022, .040, .040, .036, .012], 1.06, back=True)
    for i, az in enumerate((-66, -44, -22, 0, 22, 44, 66)): s.lock(comb(top, (az, 24 - 8 * (abs(az) > 60)), (.030, .066, .064, .048, .026), .05), [.024, .046, .052, .052, .030], .98 + .08 * (i % 2), "top", colors=(.80, .95, 1.12, 1.0))

def long(s):
    s.scalp(LINE); top = (180, 78)
    def fall(az, x, y, z, w, tone, start=.1, g=.036): s.lock(comb(top, (az, 4), (.030, .064, .060, g + .012, g) if start < .5 else (.012, .018, .028, g - .004, g), start) + [hang(az, .282, 1.78), V((lerp(math.sin(math.radians(az)) * .27, x, .55), lerp(.01 - math.cos(math.radians(az)) * .27, y, .6), 1.64)), V((x, y, 1.50)), V((x * .95, y + .012, 1.36)), V((x * .85, y - .004, z))], [w * .55, w, w * 1.1, w * 1.05, w * 1.0, w * .95, w * .9, w * .75, 0], tone, k=2, colors=(.70, .88, 1.12, .96, .92, .90, 1.0, 1.05))
    for i, az in enumerate(spread(8, 84, 276)): q = (180 - az) / 96; fall(az, q * .185, .205 + .025 * (1 - q * q), 1.24 + .06 * q * q + .02 * (i % 2), .062, .88 + .06 * (i % 2), .60)
    for i, az in enumerate(spread(8, 96, 264)): q = (180 - az) / 84; fall(az, q * .160, .232 + .020 * (1 - q * q), 1.20 + .07 * q * q + .025 * (i % 2), .050, 1.0 + .06 * (i % 2), .2, .050)
    for m in (1, -1):
        s.lock(comb((178, 80), (66 * m, 10), (.030, .062, .056, .038), .05) + [hang(66 * m, .285, 1.80), V((.232 * m, -.120, 1.68)), V((.190 * m, -.190, 1.55)), V((.168 * m, -.212, 1.44)), V((.150 * m, -.212, 1.33))], [.03, .05, .052, .046, .044, .042, .038, .030, 0], 1.0, k=2, back=True); s.lock([orb(74 * m, 40, .030), orb(76 * m, 12, .042), hang(76 * m, .292, 1.79), V((.246 * m, -.070, 1.67)), V((.206 * m, -.165, 1.55)), V((.196 * m, -.198, 1.44)), V((.186 * m, -.200, 1.38))], [.02, .045, .045, .040, .034, .026, 0], 1.08, k=2, back=True)
        for az, el, w, t in ((50, -10, .040, 1.02), (34, 3, .044, 1.08), (17, 10, .038, .98), (3, 17, .026, 1.04)): s.lock(comb((8 * m, 46), (az * m, el), (.006, .018, .024, .022, .018)), w, t, "fringe")
        for i, (az, el) in enumerate(((60, 14), (38, 21), (14, 27))): s.lock(comb((178, 80), (az * m, el), (.030, .064, .062, .048, .028), .05), [.024, .046, .052, .050, .022], 1.0 + .07 * (i % 2), "top", colors=(.82, .98, 1.12, 1.0))

TIE = (180, 5)
def ponytail(s):
    s.scalp(LINE, tone=.74); knot = orb(*TIE, .050)
    def pull(az, el, w, tone, g=.024, to=None): s.lock(comb((az, el), TIE, (.004, g, g + .008, g + .006, .028)), [w * .55, w, w * 1.1, w * .8, w * .4], tone, to, 2, high=.30, colors=(.86, 1.0, 1.08, .94, .74))
    for i, az in enumerate(spread(9, -52, 52)): pull(az, 26 - abs(az) * .14, .050, .96 + .10 * (i % 2), .034, "top")
    for m in (1, -1):
        for i, (az, el, w) in enumerate(((60, 13, .040), (68, 4, .038), (80, -2, .036), (96, -5, .036), (112, -23, .040), (130, -37, .040), (152, -44, .040))): pull(az * m, el, w, .92 + .09 * (i % 2))
        s.lock([orb(66 * m, 16, .012), orb(68 * m, 2, .028), hang(66 * m, .268, 1.80), hang(60 * m, .262, 1.72)], [.010, .018, .015, 0], 1.08, "low", back=True)
    s.lock(comb((180, -46), TIE, (.004, .022, .028)), [.02, .04, .02], .95, "low")
    for i, az in enumerate(spread(7, -54, 54)): s.lock(comb((az, 17 - abs(az) * .06), (az * .95, 46), (.003, .016, .022, .016)), [.022, .036, .038, .020], .92 + .08 * (i % 2), "fringe")
    for az, el, w, t in ((-46, -5, .040, 1.0), (-28, 2, .046, 1.10), (-8, 7, .040, 1.02), (12, 11, .030, 1.08)): s.lock([orb(24, 38, .016), orb(lerp(24, az, .5), 30, .026), orb(az * .95 + 2, (el + 24) / 2 + 2, .026), orb(az, el, .018)], [w * .5, w, w * .9, 0], t, "fringe", k=4)
    s.band(knot + V((0, .010, 0)), .046, rgb("b8443c"), (0, 1, .10), thick=.016)
    for i, (x, w, y, z, t) in enumerate(((0, .056, .345, 1.30, .92), (.045, .050, .330, 1.36, 1.0), (-.045, .050, .330, 1.34, .96), (.078, .040, .312, 1.44, 1.06), (-.078, .040, .312, 1.42, 1.04), (.026, .046, .372, 1.38, 1.08), (-.028, .046, .368, 1.41, 1.0), (0, .040, .300, 1.36, .84))):
        s.lock([knot + V((x * .2, .022, .002)), knot + V((x * .8, .066, .022 - abs(x) * .2)), V((x * 1.15, y + .010, knot.z - .055)), V((x * 1.35, y + .012, 1.68)), V((x * 1.1, y - .020, 1.54)), V((x * .5, y - .012, z))], [w * .45, w * .85, w * 1.1, w * 1.1, w * .85, 0], t, "low", back=True, up=(x * 5, 1, .35), colors=(.72, 1.0, 1.08, .94, .96, 1.06))

def braids(s):
    s.scalp(LINE, tone=.70)
    for m in (1, -1):
        gather = V((.240 * m, .030, 1.735))
        def down(az, el, a, w, tone, g=.026): s.lock(comb((182 * m if abs(az) > 90 else 3 * m, el), (a * m, 2), (.008, g, g + .010, g + .004)) + [hang(a * m, .268, 1.80), gather + V((0, (a - 98) * .0008, 0))], [w * .6, w, w * 1.1, w, w * .75, w * .45], tone, k=2, colors=(.78, 1.0, 1.10, .96, .88, .70))
        for i, (az, el, a) in enumerate(((0, 40, 62), (0, 56, 72), (0, 74, 86), (180, 76, 104), (180, 56, 122), (180, 34, 138))): down(az, el, a, .050, .96 + .08 * (i % 2), .026 + .006 * (i % 2))
        for i, (el, a) in enumerate(((20, 140), (2, 138), (-16, 134), (-33, 130))): s.lock(comb((182 * m, el), (a * m, el * .62 - 22), (.012, .028, .030)) + [hang(118 * m, .262, 1.70 + .012 * (3 - i)), gather + V((0, .012, -.01))], [.026, .044, .046, .040, .022], .90 + .10 * (i % 2), "low", 2)
        for az, el, w, t in ((54, -8, .036, 1.0), (40, 2, .040, 1.08), (22, 10, .036, 1.0), (4, 16, .028, 1.06)): s.lock(comb((5 * m, 44), (az * m, el), (.006, .018, .025, .024, .018)), w, t, "fringe")
        s.lock([orb(60 * m, 10, .016), orb(63 * m, -2, .028), hang(60 * m, .262, 1.78), hang(55 * m, .252, 1.70)], [.010, .017, .013, 0], 1.10, "low", back=True)
        run = curve([gather, (.246 * m, -.050, 1.655), (.222 * m, -.150, 1.565), (.192 * m, -.215, 1.45), (.176 * m, -.226, 1.33), (.172 * m, -.216, 1.25)], 8); n = len(run)
        for h in range(3):
            path = []
            for i, p in enumerate(run): p = V(p); d = (V(run[min(i + 1, n - 1)]) - V(run[max(i - 1, 0)])).normalized(); u = V((.35 * m, -1, .1)); u = (u - d * u.dot(d)).normalized(); t = i / (n - 1) * math.tau * 2.6 + h * math.tau / 3; a = lerp(1.08, .72, i / (n - 1)); path.append(p + d.cross(u) * math.sin(t) * .026 * a + u * math.sin(2 * t) * .013 * a)
            s.p["low"].sweep(path[::2], [.0225 * lerp(1.1, .70, i / (n // 2)) for i in range(len(path[::2]))], [shade(HAIR, q) for q in (.72, .90, .80, .94, .86)], 4, 1, up=(.35 * m, -1, .1), flat=.8)
        end = V(run[-1]); s.band(end + V((0, 0, .004)), .021, rgb("b8443c"), (0, 0, 1), thick=.013)
        for x, y, w in ((-.016, 0, .016), (.016, 0, .016), (0, -.012, .018)): s.lock([end, end + V((x * 1.3, y - .003, -.030)), end + V((x * 1.2, y, -.066)), end + V((x * .3, y * .5, -.100))], [w * .6, w * 1.1, w * .9, 0], 1.04, "low", back=True, up=(x * 20, -1, 0))

def spiky(s):
    s.scalp(LINE)
    def spike(az, el, tip_az, tip_el, tip, w, tone, to="top", g=.030): s.lock([orb(az, el, -.004), orb(lerp(az, tip_az, .35), lerp(el, tip_el, .35), g + tip * .22), orb(lerp(az, tip_az, .75), lerp(el, tip_el, .75), g + tip * .55), orb(tip_az, tip_el, tip)], [w * .85, w, w * .62, 0], tone, to, k=2, high=.62, back=True, colors=(.62, .90, 1.02, 1.10))
    for i, az in enumerate(spread(9, 104, 256)): spike(az, -4, 180 + (az - 180) * 1.06, -46 + 4 * (i % 2), .060, .052, .86 + .06 * (i % 2), "low", .012)
    for i, az in enumerate(spread(9, 92, 268)): spike(az, 24, az + 3, -12 + 7 * (i % 2), .115 + .02 * (i % 2), .060, .92 + .08 * (i % 2))
    for i, az in enumerate(spread(8, 84, 276)): spike(az, 46, az - 3, 14 + 8 * (i % 2), .165, .060, .98 + .08 * (i % 2))
    for i, az in enumerate(spread(6, 100, 260)): spike(az, 68, az + 4, 40 + 6 * (i % 2), .215, .058, 1.04 + .06 * (i % 2))
    for i, (az, el, a2, e2, t, w) in enumerate(((0, 46, -14, 80, .185, .058), (32, 44, 50, 70, .180, .056), (-34, 44, -60, 68, .190, .056), (62, 44, 76, 50, .175, .054), (-62, 44, -78, 48, .180, .054), (10, 68, 172, 76, .235, .060))): spike(az, el, a2, e2, t, w, 1.02 + .08 * (i % 2))
    for i, (az, el, a2, e2, t) in enumerate(((66, 28, 86, 16, .125), (-66, 28, -86, 16, .125), (24, 31, 36, 48, .115), (-24, 31, -36, 50, .120), (0, 30, 6, 52, .105), (48, 31, 64, 38, .125), (-48, 31, -64, 36, .125))): spike(az, el, a2, e2, t, .050, .98 + .08 * (i % 2))
    for m in (1, -1): [s.lock(comb((a * m, 18), (b * m, el), (.010, .026, .030, .024)), w, t, "low") for a, b, el, w, t in ((74, 72, -18, .034, .98), (90, 94, -20, .034, .90))]
    for i, (az, el, w) in enumerate(((56, -4, .042), (36, 5, .044), (17, -3, .046), (-4, 6, .042), (-22, -5, .046), (-41, 4, .044), (-59, -5, .042))): s.lock(comb((az * .8, 42), (az, el), (.004, .018, .026, .026)), [w * .7, w, w * .7, 0], (.98, 1.08)[i % 2], "fringe", high=.5)

def wavy(s):
    s.scalp(LINE); root = (30, 74)
    def wave(az, r, z, w, tone, start=.1, g=.044, ph=0.0):
        path = comb(root, (az, 8), (.030, .064, .064, g + .016, g + .004) if start < .5 else (.012, .018, .028, g - .006, g), start); L = 6
        for i in range(1, L + 1): t = i / L; zz = lerp(MID.z + .02, z, t); bend = math.sin(t * 8.0 + ph); path.append(hang(az + (7.5 + 2 * t) * bend, r + .020 * math.sin(t * 8.0 + ph + 1.3) - .055 * t * t + .030 * (i == L), zz))
        s.lock(path, [w * .5, w, w * 1.05, w, w * 1.1, w * .92, w * 1.05, w * .85, w * .60, 0], tone, k=2, colors=(.72, .88, 1.10, .92, 1.08, .88, 1.06, 1.0))
    for i, az in enumerate(spread(10, 72, 288)): wave(az, .290, 1.52 + .02 * (i % 2), .066, .88 + .07 * (i % 2), .6, ph=i * .8)
    for i, az in enumerate(spread(8, 84, 276)): wave(az, .314, 1.565 + .03 * (i % 2), .052, 1.0 + .08 * (i % 2), .12, .050, i * .9 + 1)
    for m, ph in ((1, .4), (-1, 1.0)): wave(60 * m, .286, 1.60, .044, 1.06, .2, .042, ph)
    for i, (az, el, w) in enumerate(((58, -8, .040), (44, 6, .042), (6, 13, .040), (-14, 7, .048), (-34, 0, .050), (-54, -9, .044))): s.lock([orb(26 + az * .10, 42, .008), orb(lerp(28, az, .45), 34 - 3 * (az < 0), .020), orb(az * 1.02, (el + 26) / 2 + 3, .026), orb(az * 1.07, el + 5, .025), orb(az * .98, el, .018)], [w * .5, w, w * 1.05, w * .7, 0], (1.0, 1.08)[i % 2], "fringe")
    for i, (az, el) in enumerate(((62, 18), (40, 25), (-4, 26), (-30, 22), (-60, 16))): s.lock(comb(root, (az, el), (.030, .060, .064, .050, .030), .02), [.026, .050, .054, .024], 1.0 + .07 * (i % 2), "top", colors=(.82, .98, 1.12, 1.0))

def hairs(body):
    global SKULL; SKULL = BVHTree.FromPolygons(body.P, [f for f in body.F if min(body.P[i].z for i in f) > 1.60 and max(body.P[i].y for i in f) > -.28]); out = []
    for n, style in enumerate((tousled, swept, bob, long, ponytail, braids, spiky, wavy)): h = Hair(n, body); style(h); out += [q for q in h.p.values() if q.F]
    return out
class Among:
    """Stands for the body in make(): the skin and the other pieces of the style, so that no light falls into the cut between them."""
    def __init__(s, body, g, all_):
        s.P, s.F = list(body.P), list(body.F)
        for q in all_:
            if q is not g and q.slot[:6] == g.slot[:6]: n = len(s.P); s.P += q.P; s.F += [[n + i for i in f] for f in q.F]
def smooth(o):
    """Turns the light on the locks towards that of the whole head, so that they read as one mass."""
    def out(p): d = p - MID; return V((d.x, d.y, max(d.z, d.z * .15))).normalized()
    def turned(p, n): d = out(p); k = lerp(.25, .65, ease(1.50, 1.66, p.z)); return (n * (1 - k if n.dot(d) >= 0 else k - 1) + d * k).normalized()
    me = o.data; me.normals_split_custom_set([turned(me.vertices[l.vertex_index].co, V(n.vector)) for l, n in zip(me.loops, me.corner_normals)]); return o
def loosen(o):
    """Long hair leaves the head at the neck: from there on it goes with the chest in front, and like a cape behind."""
    names = lambda n: o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
    for v in o.data.vertices:
        z = 1.60 + (v.co.z - 1.60) * SIZE / .85; h = ease(1.42, 1.64, z)
        if h < 1:
            back = ease(-.06, .08, v.co.y); w = {"head": h}
            for n, q in drape(V((v.co.x, v.co.y, z)), "cape", "").items(): w[n] = (1 - h) * q * back
            w["chest"] = w.get("chest", 0) + (1 - h) * (1 - back); [names(n).add([v.index], q, "REPLACE") for n, q in w.items() if q > .002]
    return o

def linen(body):
    """Undershirt laced at the neck, and short trousers with a drawstring."""
    SEAM = shade(LINEN, .70)
    def waves(p): a = math.atan2(p.x, -p.y); return math.cos(a * 9 + 6 * (p.z - .9)) * (1 - ease(1.02, 1.26, p.z)) if p.x < .24 else math.cos((p.x - .25) * 95 + 1.4 * math.sin(3 * math.atan2(p.z - 1.42, -p.y))) * .7
    def fold(p): t = .86 + .10 * ease(.92, 1.42, p.z) + .10 * waves(p) - .05 * math.exp(-((p.x - .235) / .02) ** 2) - .05 * math.exp(-((p.z - 1.30) / .03) ** 2) * ease(.06, .16, p.x) * (p.x < .24); return blend(shade(LINEN, t), rgb("cbb58c"), .30 * (1 - ease(.92, 1.02, p.z)) + .22 * ease(.33, .39, p.x))
    def loose(p): return .013 + .016 * (1 - ease(.87, .96, p.z)) + .014 * ease(.28, .39, p.x) + .0035 * waves(p)
    top = Part("under_chest", body); top.mat = "cloth"; belt = Part("under_belt", body); belt.mat = "cloth"; belt.fit([((0, 0, .872), (0, 0, -1)), ((0, 0, .935), (0, 0, 1))], fold, loose)
    top.fit([((0, 0, .925), (0, 0, -1)), ((.385, 0, 1.42), (1, 0, .12)), ((.100, 0, 1.505), (-.7, .25, 1))], fold, loose)
    def stitches(g, limb, points, color, r=.0030):       # every point starts a short thread
        for (t, a, gap), (dt, da) in points: g.trim(limb, [(t, a, gap), (t + dt, a + da, gap)], r, color, 3, 1)
    with top.use(both=True):
        top.trim("arm", [(.383, a, .027) for a in range(0, 360, 30)], .009, shade(LINEN, .84), 5, 1, True); stitches(top, "arm", [((.362, a, .026), (0, 20)) for a in range(0, 360, 40)], CORD)
    neck = []        # a binding along the cut of the neck
    for a in range(0, 181, 20):
        z = 1.46
        for _ in range(24): p = body.on("torso", z, a, .014); z = lerp(z, 1.505 + .7 * (p.x - .1) - .25 * p.y, .4)
        neck.append(body.on("torso", z, a, .015))
    with top.use(both=True): top.sweep(neck, .0085, shade(LINEN, .80), 5, 1, flat=.8)
    for m in (1, -1):        # the slit: two edges, eyelets, a crossed lace with loose ends
        top.trim("torso", [(1.452, 7 * m, .016), (1.38, 6 * m, .021), (1.295, 2.5 * m, .020)], .0075, shade(LINEN, .82), 5, 2, flat=.7)
        for z in (1.425, 1.385, 1.345): top.trim("torso", [(z - .003, 8.5 * m, .024), (z + .003, 8.5 * m, .024)], .0065, CORD, 5, 1)
        for z in (1.345, 1.385): top.trim("torso", [(z, -8.5 * m, .026), (z + .020, 0, .031), (z + .040, 8.5 * m, .026)], .0042, CORD, 4, 1)
        top.trim("torso", [(1.425, 8 * m, .027), (1.400, 13 * m, .032), (1.350, 15 * m, .028), (1.318, 12 * m, .026)], .0042, CORD, 4, 2); top.trim("torso", [(1.318, 12 * m, .026), (1.302, 11.5 * m, .026)], .0065, shade(CORD, .8), 4, 1)
    top.trim("torso", [(1.36, 0, .010), (1.29, 0, .012)], .012, shade(LINEN, .52), 4, 1, flat=.4)
    low = Part("under_legs", body); low.mat = "cloth"
    def dim(p): a = math.atan2(p.x - .12, -p.y); return shade(blend(CLOTH, rgb("6f5a45"), .55 * (1 - ease(.54, .70, p.z))), .97 + .09 * math.cos(a * 5 + 9 * p.z) + .08 * ease(.80, .90, p.z) - .10 * math.exp(-(p.x / .02) ** 2))
    def wide(p): return .016 + .018 * (1 - ease(.54, .70, p.z)) + .003 * math.cos(math.atan2(p.x - .12, -p.y) * 5 + 9 * p.z)
    low.fit([((0, 0, .895), (0, 0, 1)), ((0, 0, .545), (0, 0, -1))], dim, wide)
    belt.fit([((0, 0, .925), (0, 0, 1)), ((0, 0, .885), (0, 0, -1))], dim, wide)
    belt.trim("torso", [(.915, a, .024) for a in range(0, 360, 20)], .013, CORD, 5, 1, True, .8)
    THREAD = rgb("c9b088")
    with low.use(both=True): low.trim("leg", [(.552, a, .031) for a in range(0, 360, 30)], .010, shade(CLOTH, .74), 5, 1, True); stitches(low, "leg", [((.580, a, .034), (0, 18)) for a in range(20, 200, 36)], THREAD); low.trim("leg", [(.80, 92, .012), (.70, 92, .015), (.565, 92, .031)], .005, shade(CLOTH, .66), 4, 1)
    with low.use(mat="cloth"):         # a darned patch over the right leg
        at = -.135, .665; low.patch([(-.036, -.030), (.034, -.034), (.038, .030), (-.033, .035)], rgb("9a6b4a"), .024, .006, *at)
        for i in range(4): u = -.026 + i * .0175; [low.patch([(-.0022, -.008), (.0022, -.008), (.0022, .008), (-.0022, .008)], THREAD, .029, .003, at[0] + q, at[1] + w) for q, w in ((u, .031), (u, -.030))]
        for w in (-.016, .002, .019): [low.patch([(-.008, -.0022), (.008, -.0022), (.008, .0022), (-.008, .0022)], THREAD, .029, .003, at[0] + q, at[1] + w) for q in (-.034, .035)]
    for m in (1, -1): belt.trim("torso", [(.915, 3 * m, .034), (.925, 10 * m, .046), (.905, 17 * m, .046), (.897, 9 * m, .044), (.912, 2 * m, .038)], .0065, CORD, 4, 2); belt.trim("torso", [(.912, 2 * m, .038), (.87, 7 * m, .044), (.825, (12 if m > 0 else 9) * m, .040)], .0065, CORD, 4, 2); belt.trim("torso", [(.825, (12 if m > 0 else 9) * m, .040), (.806, (12.5 if m > 0 else 9) * m, .040)], .010, shade(CORD, .8), 5, 1)
    belt.trim("torso", [(.905, 0, .040), (.921, 0, .040)], .013, shade(CORD, 1.15), 5, 1)
    return top, low, belt

bpy.ops.wm.read_factory_settings(use_empty=True); home, tailor.HERE = tailor.HERE, tempfile.mkdtemp(); blend_file = os.path.join(tailor.HERE, "body.blend")
tailor.HEAD = 1.0; objects = []         # body.blend keeps the small head, which clothes are drawn on
for g, normals in skin(): o = make(g); o.data.normals_split_custom_set_from_vertices(normals); objects.append(o)
bpy.data.libraries.write(blend_file, set(objects), fake_user=True)
body = Body(); [bpy.data.objects.remove(o) for o in list(body.parts.values())]
objects += [make(g, body) for g in (*faces(body), *linen(body))]; locks = hairs(body); objects += [loosen(smooth(make(g, Among(body, g, locks)))) for g in locks]
bpy.data.libraries.write(blend_file, set(objects), fake_user=True)
shutil.copy(blend_file, os.path.join(home, "body.new")); os.replace(os.path.join(home, "body.new"), os.path.join(home, "body.blend")); shutil.rmtree(tailor.HERE); tailor.HERE = home        # others may be reading it
bpy.ops.wm.read_factory_settings(use_empty=True); tailor.HEAD = SIZE; objects = Body().wear()
if sys.argv[-1].endswith(".png"): picture(sys.argv[-1], objects); picture(sys.argv[-1][:-4] + "_face.png", objects, (("stand", 0, 0), ("stand", -40, 5), ("stand", 90, 0), ("stand", 150, 15)), 1.1, 1.90, game=False)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == "MESH"]; export("body", Body().wear(every=True))
