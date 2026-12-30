"""The bare hero -> body.blend (what the clothes are measured on) and assets/characters/hero/body.glb
  Blender -b --factory-startup --python assets/source/heroes/body.py [-- picture.png]
Skin in six parts, so that clothes can hide what is under them; face, hair, and the linen every hero starts in."""
import sys, os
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
    s.add([h((0, -.055, 1.770), (.200, .205, .150)), h((0, -.14, 1.685), (.092, .105, .085))], "head", .10)
    s.add(h((0, -.305, 1.785), (.021, .026, .020)), "head", .03)
    s.add(h((.290, .018, 1.825), (.026, .048, .072), (0, 12, -14)), "head", .02).cut(h((.324, -.004, 1.826), (.016, .028, .046), (0, 12, -14)), .012)
    s.cut(clay.ball((0, 0, -.06), (2, 2, .064)), .004)
    return s

def region(c):
    x = abs(c.x)
    return "skin_head" if c.z > 1.585 else "skin_neck" if c.z > 1.44 and x < .12 else "skin_hands" if x > .80 else "skin_arms" if x > .245 and c.z > 1.2 else "skin_torso" if c.z > .80 else "skin_legs" if c.z > .13 else "skin_feet"

def skin():
    k = clay.Skin("body", sculpt(), lambda k: clay.flat((1, 1, 1), len(k.P)), "x", even=14); o = k.high; f = np.array([0, 0, 1.9]); P = np.array(k.P)
    tree = clay.KDTree(len(P)); [tree.insert(p, i) for i, p in enumerate(P)]; tree.balance()
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True); bm.to_mesh(o.data); bm.free()      # one half, then its mirror image
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = 2400 / len(o.data.polygons); m = o.modifiers.new("m", "MIRROR"); m.use_clip = True; m.merge_threshold = .004; bpy.context.view_layer.objects.active = o
    for n in ("d", "m"): bpy.ops.object.modifier_apply(modifier=n)
    me = o.data; normals = [V(k.N[tree.find(v.co)[1]]) for v in me.vertices]; parts = {n: {} for n in SKIN}; faces = {n: [] for n in SKIN}
    for p in me.polygons: n = region(p.center); q = parts[n]; faces[n].append([q.setdefault(i, len(q)) for i in p.vertices])
    out = []
    for n in SKIN:
        g = Part(n); ids = list(parts[n]); g.P = [me.vertices[i].co.copy() for i in ids]; g.F = faces[n]; g.M = ["matte"] * len(g.F); g.S = [180] * len(g.F); g.B = [None] * len(ids)
        for p in g.P:
            x, y, z = abs(p.x), p.y, p.z; z = 1.60 + (z - 1.60) / SMALL if z > 1.60 else z; x = x / SMALL if z > 1.60 else x; b = .55 * math.exp(-(((x - .165) / .055) ** 2 + ((z - 1.762) / .038) ** 2)) * (y < -.12) + .30 * ease(.27, .31, x) * (1.7 < z < 1.95) + .35 * ease(.93, .97, x) + .22 * math.exp(-((z - .49) / .05) ** 2) * (y < 0) + .3 * (1 - ease(.02, .06, z)); g.C.append(blend(TONE, BLUSH, min(b, .8)))
        out.append((g, [normals[i] for i in ids]))
    bpy.data.objects.remove(o); return out

def oval(w, h, n=14, tilt=0.0, square=2.0):
    t = math.radians(tilt); q = [(math.copysign(abs(math.cos(a)) ** (2 / square), math.cos(a)) * w, math.copysign(abs(math.sin(a)) ** (2 / square), math.sin(a)) * h) for a in (math.tau * i / n for i in range(n))]; return [(x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t)) for x, z in q]

def face(body):
    g = Part("face", body); g.bone = "head"; at = (.114, 1.836); lay = g.patch
    g.patch = lambda o, c, lift, thick, x=0.0, z=0.0: lay([(q * SMALL, w * SMALL) for q, w in o], c, lift, thick, x * SMALL, up(z))
    def eye(o, c, lift, thick, x=0.0, z=0.0): g.patch([(q * 1.2, w * 1.14) for q, w in o], c, lift, thick, at[0] + x * 1.2, at[1] + z * 1.14)
    with g.use(both=True):
        eye(oval(.050, .054, 16, square=2.4), rgb("fdf8f0"), .0015, .003)
        eye(oval(.038, .049, 16), rgb("2c2350"), .0050, .002, -.004, -.002)
        eye(oval(.032, .042, 14), rgb("3f9df0"), .0072, .002, -.004, -.005)
        eye(oval(.017, .025, 12), rgb("17142a"), .0094, .002, -.004, .002)
        eye(oval(.0135, .015, 10), rgb("ffffff"), .0118, .002, -.016, .023)
        eye([(-.056, .020), (-.030, .042), (0, .052), (.030, .052), (.052, .038), (.078, .052), (.056, .072), (.030, .082), (0, .082), (-.036, .069), (-.062, .036)], rgb("3a2318"), .0060, .004)   # lashes
        eye([(-.050, -.010), (.0, .008), (.058, .012), (.054, .026), (.0, .032), (-.050, .015)], shade(HAIR, .72), .003, .007, 0, .098)
    g.patch([(-.036, .008), (-.016, -.002), (0, -.005), (.016, -.002), (.036, .008), (.031, -.001), (.014, -.013), (0, -.016), (-.014, -.013), (-.031, -.001)], rgb("8a3f34"), .0015, .003, 0, 1.722)
    return g

def hair(body):
    """A cap close to the skull, and thick pointed locks combed over it from a whorl at the back of the crown."""
    g = Part("hair", body); g.bone = "head"; H = [shade(HAIR, .66), HAIR, shade(HAIR, 1.30)]; mid = V((0, .012 * SMALL, up(1.925))); R = V((.286, .290, .300)) * SMALL
    def way(az, el): a, e = math.radians(az), math.radians(el); return V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    def out(d, gap): return mid + d * (1 / math.sqrt(sum((q / r) ** 2 for q, r in zip(d, R))) + gap)
    g.wrap("head", [(up(1.70), .000, 118, 242), (up(1.80), .010, 106, 254), (up(1.90), .012, 92, 268), (up(1.99), .014, 74, 286), (up(2.06), .014, 30, 330)], shade(HAIR, .82), .014, 12)
    with g.use(at=Matrix.Translation(mid)): g.ball([q + .022 for q in R], shade(HAIR, .88), 12, 3, .36)
    whorl = way(165, 66)
    def lock(az, el, w, lift=.05, tip=.03, tone=1.0, start=.10, flat=.45):
        a, b = whorl, way(az, el); L = a.angle(b); path = []
        for t in (start, start + (1 - start) * .36, start + (1 - start) * .72, 1.0): d = (a * math.sin((1 - t) * L) + b * math.sin(t * L)) / math.sin(L); path.append(out(d, lerp(.022, lift, math.sin(t * 2.2)) if t < 1 else tip))
        mid_d = (path[1] - mid).normalized(); g.sweep(path, [w * .55, w, w * .92, .0015], [shade(c, tone) for c in H], 5, 2, flat=flat, up=mid_d)
    for i, (az, el, w) in enumerate(((112, -34, .060), (138, -44, .062), (163, -48, .064), (188, -46, .064), (213, -46, .064), (238, -40, .062), (260, -28, .058))): lock(az, el, w, .030, .036, .86 + .05 * (i % 2))      # the nape
    for i, (az, el, w) in enumerate(((98, -4, .064), (124, -12, .068), (150, -20, .068), (176, -16, .070), (202, -22, .068), (228, -12, .068), (256, -4, .064))): lock(az, el, w, .052, .066, .98 + .08 * (i % 2))   # the back, standing off a little
    for az, el, w, tip, tone in ((84, -20, .042, .008, .95), (-84, -20, .042, .008, .95), (66, 6, .058, .036, 1.02), (-70, 4, .058, .036, 1.0), (44, 3, .062, .036, 1.10), (-50, 4, .060, .036, 1.06), (24, 6, .060, .034, 1.0), (-28, 2, .058, .034, 1.12), (-2, 3, .054, .032, 1.05)): lock(az, el, w, .058, tip, tone)   # sides and fringe
    for az, el, w, tip, tone in ((20, 44, .058, .120, 1.15), (-34, 48, .054, .105, 1.10), (80, 40, .056, .100, 1.05), (-96, 42, .056, .105, 1.08), (150, 22, .056, .110, 1.02), (215, 26, .056, .105, 1.05)): lock(az, el, w, .070, tip, tone, .0, .5)      # the top, tousled
    return g

def linen(body):
    """Undershirt and short trousers."""
    top = Part("under_chest", body)
    def fold(p): a = math.atan2(p.x, -p.y); return shade(LINEN, .93 + .07 * math.cos(a * 9) * (p.x < .24))
    def loose(p): return .013 + .016 * (1 - ease(.87, .96, p.z)) + .014 * ease(.28, .39, p.x)
    belt = Part("under_belt", body); belt.fit([((0, 0, .872), (0, 0, -1)), ((0, 0, .935), (0, 0, 1))], fold, loose)
    top.fit([((0, 0, .925), (0, 0, -1)), ((.385, 0, 1.42), (1, 0, .12)), ((.100, 0, 1.505), (-.7, .25, 1))], fold, loose)
    with top.use(both=True): top.trim("arm", [(.383, a, .026) for a in range(0, 360, 36)], .008, CORD, 4, 1, True)
    top.trim("torso", [(1.43, 0, .014), (1.36, 0, .020), (1.28, 0, .018)], .006, CORD, 4, 2)
    for z in (1.40, 1.355, 1.31): top.trim("torso", [(z, -10, .018), (z + .012, 0, .022), (z, 10, .018)], .005, CORD, 4, 1)
    low = Part("under_legs", body)
    def dim(p): return shade(CLOTH, .92 + .08 * math.cos(math.atan2(p.x - .12, -p.y) * 5))
    def wide(p): return .016 + .018 * (1 - ease(.54, .70, p.z))
    low.fit([((0, 0, .895), (0, 0, 1)), ((0, 0, .545), (0, 0, -1))], dim, wide)
    belt.fit([((0, 0, .925), (0, 0, 1)), ((0, 0, .885), (0, 0, -1))], dim, wide)
    belt.trim("torso", [(.915, a, .024) for a in range(0, 360, 24)], .013, CORD, 5, 1, True, .8)
    with low.use(both=True): low.trim("leg", [(.550, a, .030) for a in range(0, 360, 36)], .009, shade(CLOTH, .7), 4, 1, True)
    with belt.use(both=True): belt.trim("torso", [(.915, 6, .034), (.87, 12, .036), (.83, 17, .034)], .008, CORD, 4, 2)
    return top, low, belt

bpy.ops.wm.read_factory_settings(use_empty=True); blend_file = os.path.join(HERE, "body.blend")
tailor.HEAD = 1.0; objects = []         # body.blend keeps the small head, which clothes are drawn on
for g, normals in skin(): o = make(g); o.data.normals_split_custom_set_from_vertices(normals); objects.append(o)
bpy.data.libraries.write(blend_file, set(objects), fake_user=True)
body = Body(); [bpy.data.objects.remove(o) for o in list(body.parts.values())]
objects += [make(g, body) for g in (face(body), hair(body), *linen(body))]
bpy.data.libraries.write(blend_file, set(objects), fake_user=True)
bpy.ops.wm.read_factory_settings(use_empty=True); tailor.HEAD = SIZE; objects = Body().wear()
if "--" in sys.argv: picture(sys.argv[-1], objects); picture(sys.argv[-1][:-4] + "_face.png", objects, (("stand", 0, 0), ("stand", -40, 5), ("stand", 90, 0), ("stand", 150, 15)), 1.1, 1.90, game=False)
export("body", objects)
