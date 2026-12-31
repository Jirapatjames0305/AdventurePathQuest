"""The Barbarian: tribesman, warchief, titan of the volcano -> assets/characters/hero/barbarian_<n>.glb
Bear and mountain: brown fur, leather and red war paint over bare skin; then dark iron and bone; then basalt with fire in its cracks."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *
import random
FUR, FUR2, FUR3 = [[rgb(h) for h in q.split()] for q in ("6a452c 96643a c08c50", "7a5030 a06a38 d0a066", "541a12 86260e b8441a")]     # what lies under the locks, dark locks, light locks
LEATHER, DARK, RED, CORD, WOOD, BONE = rgb("8f4e2c"), rgb("50301f"), rgb("b8302a"), rgb("d9a25a"), rgb("a8703c"), rgb("efe0bd")
STEEL, IRON, EDGE, BRONZE, ROCK, LAVA = rgb("9aa3b0"), rgb("5d6474"), rgb("cfd8e4"), rgb("c98a3c"), rgb("284860"), rgb("d84000")

# ---------- fur, straps, stone ----------
def cling(g, p, gap): q = g.body.tree.find_nearest(V(p)); return q[0] + q[1] * gap, q[1]
def round_(g, limb, t, n, gap, a=0, b=360):
    """n places round a limb, as (point, outward). Between the legs the fur has to lie flat."""
    W = [(lerp(a, b, i / (n if b - a == 360 else n - 1))) for i in range(n)]; out = [(g.body.on(limb, t, q, gap), g.body.way(limb, q)) for q in W]
    return [(p, V((o.x * .15, o.y, o.z)) if limb == "leg" and o.x < 0 else o) for p, o in out]
def tuft(g, p, d, up, l, w, c):
    """One thick lock of fur from p towards d: a broad root, a round ridge towards up, a point that hangs."""
    d = d.normalized(); s = d.cross(up).normalized() * w; m = p + d * l * .38; P = [p - s * .9, p + s * .9, p + up * w * .45, m - s, m + s, m + up * w * .60, p + d * l - up * w * .15]
    if g.slot == "feet": P = [V((max(q.x, .006), q.y, q.z)) for q in P]      # each foot keeps to its own side
    g.solid(P, [[0, 1, 2], [0, 2, 5, 3], [1, 4, 5, 2], [3, 5, 6], [4, 6, 5], [0, 3, 4, 1], [3, 6, 4]], [shade(c, .78)] * 3 + [shade(c, .95)] * 2 + [c, shade(c, 1.12)], 100)
def fur(g, places, d, l, w, c, lift=.25, seed=1):
    """A lock of one colour at each (point, outward), all combed towards d."""
    r = random.Random(seed)
    for q, n in places:
        e = V(d) - n * n.dot(V(d)); side = e.cross(n).normalized(); tuft(g, q, e.normalized() + n * lift + side * r.uniform(-.10, .10), n, l * r.uniform(.88, 1.12), w * r.uniform(.9, 1.1), c)
def strap(g, points, w, color, gap=.008, thick=.012, k=4):
    """A flat band laid over the skin along rough points."""
    path = [V(q) for q in curve(points, k)]; n = len(path) - 1
    def f(u, v): i = round(u * n); d = path[min(i + 1, n)] - path[max(i - 1, 0)]; q, m = cling(g, path[i], 0); return cling(g, q + d.cross(m).normalized() * w * (v - .5), gap)[0]
    g.sheet(f, n, 2, color, thick)
def crust(g, r, n, color, cut=0.0, crack=.07, seed=3):
    """Broken stone shell over a glowing ball: the cells round n scattered directions, shrunk so that fire shows between them."""
    rnd = random.Random(seed); low = math.asin(cut); S = []
    for i in range(n):
        z = 1 - (1 - cut) * (i + .4) / n; a = i * 2.4 + rnd.uniform(-.25, .25); S.append(V((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)))
    for s in S:
        u = s.orthogonal().normalized(); w = s.cross(u); poly = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
        for x, y, c in [(u.dot(t), w.dot(t), 1 - s.dot(t)) for t in S if t is not s] + [(-u.z, -w.z, s.z - cut + crack / 2)]:
            m = math.hypot(x, y); c -= crack / 2 * m; out = []
            for (a, b), (d, e) in zip(poly, poly[1:] + poly[:1]):
                h, j = c - a * x - b * y, c - d * x - e * y
                if h >= 0: out.append((a, b))
                if h * j < 0: q = h / (h - j); out.append((lerp(a, d, q), lerp(b, e, q)))
            poly = out
        if len(poly) < 3: continue
        ray = lambda q: (s + u * q[0] + w * q[1]).normalized()
        poly = [q for a, b in zip(poly, poly[1:] + poly[:1]) for q in ([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)] if ray(a).dot(ray(b)) < .72 else [a])]      # long edges follow the ball
        big = rnd.uniform(.98, 1.08); k = len(poly); mid = (sum(p[0] for p in poly) / k, sum(p[1] for p in poly) / k)
        at = lambda a, b, h: V([q * z for q, z in zip((s + u * a + w * b).normalized() * h, r)])
        P = [at(*p, .72) for p in poly] + [at(*p, big * .97) for p in poly] + [at(*mid, big * 1.08)]; tone = shade(color, rnd.uniform(.85, 1.2))
        F = [list(range(k))] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)] + [[k + i, k + (i + 1) % k, 2 * k] for i in range(k)]; g.solid(P, F, [shade(tone, .6)] * k + [tone] * k + [shade(tone, 1.25)], 0)
    with g.use(mat="glow"): g.ball([q * .82 for q in r], LAVA, 10, 3, cut)
    with g.use(at=Matrix.Diagonal((*r, 1))): g.lathe([(.88, cut - .06), (.88, cut + .03)], shade(color, .6), 8)
def paw(g, k, color, thick=.012):
    """The bear's print, his emblem: flat in x-z, facing -y."""
    g.slab([(x * k, z * k) for x, z in ((-.42, -.32), (-.16, -.46), (.16, -.46), (.42, -.32), (.36, .0), (.0, .14), (-.36, .0))], thick, color, .003)
    for x, z, a in ((-.52, .16, 24), (-.19, .38, 8), (.19, .38, -8), (.52, .16, -24)):
        with g.use(at=move(x * k, 0, z * k) @ turn(y=-a)): g.slab([(-.12 * k, -.1 * k), (.12 * k, -.1 * k), (.12 * k, .10 * k), (0, .42 * k), (-.12 * k, .10 * k)], thick, color, .003)

# ---------- pieces that every class has in its own way ----------
def skirt(g, a, b, z0, z1, color, n=4, rows=3, out=0.0, point=0.0, thick=.012):
    """One hanging panel between two angles, following the hips; point makes its middle longer."""
    def f(u, v):
        q = math.radians(lerp(a, b, u)); t = (.95 - lerp(z0, z1, v)) / .35; return (math.sin(q) * (lerp(.190, .262, t) + out), -math.cos(q) * (lerp(.158, .205, t) + out) + .012, lerp(z0, z1, v) - point * v * (1 - abs(2 * u - 1)))
    g.sheet(f, n, rows, color, thick)
def shorts(g, color):
    g.wrap("torso", [(.945, .031), (.80, .022)], color, .010, 16)
    with g.use(both=True): g.wrap("leg", [(.83, .004), (.70, .012)], color, .010, 10)
def pelt_belt(g, cs, gap):
    """Two rows of fur hanging from the waist."""
    for a, n, c in ((0, 12, cs[1]), (15, 11, cs[2])): fur(g, round_(g, "torso", .90 + a * .0015, n, gap, a, a + 360), (0, 0, -1), .165, .060, c, .14, n)
def boots(g, color, sole, top, cs, gap=.018):
    with g.use(both=True):
        with g.use(bone="foot"):
            with g.use(at=move(.126, -.058, .052)): g.ball((.082, .142, .078), color, 10, 4, -.55)
            with g.use(at=move(.126, -.052, 0) @ Matrix.Scale(1.75, 4, (0, 1, 0))): g.lathe([(.078, .001), (.086, .008), (.080, .030)], sole, 12, 30)
        g.wrap("leg", [(.05, .016), (.14, gap), (top, gap)], color, .010, 9)
        fur(g, round_(g, "leg", top + .005, 6, gap + .004), (0, 0, -1), .16, .062, cs[1], .16, 5); fur(g, round_(g, "leg", top + .035, 6, gap + .004, 30, 390), (0, 0, -1), .12, .060, cs[2], .20, 6)
def axe_head(g, w, h, neck, color, edge, thick=.045, sag=.30, rim=.035, glow=False):
    """One blade towards +x of `at`, its cutting edge a second, thinner and brighter shape."""
    T = [i / 4 - 1 for i in range(9)]; arc = lambda k, x: [(x - sag * w * t * t, h * k * t) for t in T]
    g.slab([(0, -neck), (w * .30, -neck * 1.05), *arc(.92, w - rim), (w * .30, neck * 1.05), (0, neck)], thick, color, .010)
    with g.use(mat="glow" if glow else None): g.slab([*arc(1.0, w), *arc(.90, w - rim * 1.5)[::-1]], thick * .5, edge, .006)
def shield(g, r, planks, rim, rimmat):
    """A round plank shield on the back of the left hand."""
    n = len(planks); step = 2 * r / n
    for i, c in enumerate(planks):
        a, b = -r + step * i + .002, -r + step * (i + 1) - .002; X = [lerp(a, b, t / 2) for t in range(3)]; arc = [(x, math.sqrt(max(r * r - x * x, 1e-5))) for x in X]; g.slab(arc + [(x, -z) for x, z in arc[::-1]], .026, c, .004)
    with g.use(at=turn(x=90), mat=rimmat): g.lathe([(r - .022, -.026), (r + .014, -.022), (r + .014, .022), (r - .022, .026), (r - .022, -.026)], rim, 18)
    g.sweep([(-.09, 0, -.055), (-.07, .133, -.055), (.07, .133, -.055), (.09, 0, -.055)], .014, DARK, 5, 1)      # the grip
def emblem(g, k, color):
    with g.use(at=move(0, -.022, 0)): paw(g, k, color)
ON_ARM = move(.86, 0, GRIP.z) @ turn(x=45) @ move(0, 0, .135) @ turn(x=-90) @ turn(y=-90)      # a shield lies in x-z here, facing half outwards, half forwards
def haft(g, side="right"): k = 1 if side == "right" else -1; return g.hand(side) @ turn(x=20 * k) @ turn(z=-45 * k)      # an axe lies aslant in the fist, its flat turned half upwards; its blade is +x

# ---------- class 1: tribesman ----------
def one(b):
    h = Part("head", b); h.bone = "head"      # headband; paint on the cheeks
    def band(u, v): a = 197 + 360 * u; t = 1.945 + .05 * v; return b.on("head", t, a, .066 + .022 * (1 - math.cos(math.radians(a))) / 2)
    h.sheet(band, 18, 1, RED, .016)
    with h.use(at=move(0, -.328, 1.965)): h.slab([(-.030, 0), (0, -.036), (.030, 0), (0, .036)], .02, BONE, .005)
    with h.use(at=move(-.10, .328, 1.965)):
        h.ball((.035, .03, .032), shade(RED, .85), 6, 4)
        for x, l in ((-.05, .26), (.02, .32)): h.sweep([(0, 0, 0), (x, .05, -l * .5), (x * 1.6, .035, -l)], [.02, .034, .022], RED, 4, 2, flat=.3, up=(0, 1, 0))
    with h.use(both=True):
        for z in (1.733, 1.703): h.patch([(.112, z), (.188, z + .018), (.188, z + .034), (.112, z + .018)], RED, .003, .003)

    c = Part("chest", b, ("under_chest",))      # a strap with fur on one shoulder, a belt, bear teeth, war paint
    strap(c, [(-.17, -.03, 1.00), (-.10, -.16, 1.10), (.02, -.18, 1.24), (.12, -.13, 1.38), (.155, -.02, 1.50), (.12, .12, 1.38), (.0, .16, 1.22), (-.10, .13, 1.08), (-.17, -.01, 1.00)], .062, LEATHER)
    c.wrap("arm", [(.21, .008, -25, 205), (.36, .010, -40, 220)], FUR[0], .012, 8)
    with c.use(bone="upperarm"):
        for t, n, a, q in ((.335, 6, -40, 1), (.26, 5, -20, 2), (.21, 4, 0, 1)): fur(c, round_(c, "arm", t, n, .022, a, 180 - a), (1, 0, 0), .21, .072, FUR[q], .24, int(t * 99))
    fur(c, [cling(c, q, .02) for q in ((.15, -.12, 1.45), (.15, .11, 1.45))], (.6, 0, -1), .16, .075, FUR[2], .2, 4)
    c.wrap("torso", [(.910, .046), (.965, .040), (.985, .008)], DARK, .016, 16)
    with c.use(at=move(0, -.196, .943)): c.slab([(-.045, -.036), (.045, -.036), (.045, .036), (-.045, .036)], .02, CORD, .008)
    c.trim("torso", [(1.475, -100, .012), (1.42, -40, .012), (1.375, 0, .014), (1.42, 40, .012), (1.475, 100, .012)], .007, DARK, 4, 3)
    for a, z in ((-26, 1.40), (0, 1.375), (26, 1.40)):
        with c.use(at=Matrix.Translation(b.on("torso", z, a, .016))): c.sweep([(0, 0, .012), (0, -.012, -.025), (0, .004, -.062)], [.013, .012, .001], BONE, 5, 1, up=(0, 1, 0))
    for z in (1.20, 1.155, 1.11): c.patch([(.035, z), (.115, z + .030), (.115, z + .048), (.035, z + .022)], RED, .002, .003)
    c.patch([(-.045, 1.31), (-.145, 1.35), (-.145, 1.372), (-.045, 1.336)], RED, .002, .003); c.patch([(-.045, 1.27), (-.14, 1.30), (-.14, 1.322), (-.045, 1.296)], RED, .002, .003)
    with c.use(at=Matrix.Scale(-1, 4, (1, 0, 0))): c.wrap("arm", [(.355, .002), (.378, .002)], RED, .004, 14); c.wrap("arm", [(.395, .002), (.408, .002)], RED, .004, 14)

    w = Part("hands", b)      # leather wrapped round the wrists
    with w.use(both=True):
        w.wrap("arm", [(.665, .008), (.785, .008)], LEATHER, .012, 10)
        for x in (.70, .75): w.trim("arm", [(x + .008 * math.sin(math.radians(a)), a, .025) for a in range(0, 360, 36)], .007, CORD, 3, 1, True)

    k = Part("legs", b, ("under_legs",))      # leather kilt in ragged panels over short trousers
    shorts(k, DARK)
    for i, q in enumerate(range(0, 360, 45)): skirt(k, q - 25, q + 25, .95, .66 - .02 * (i % 2), lambda u, v, i=i: shade(LEATHER, (1.0 if i % 2 else 1.18) * (1 - .15 * v)), 3, 2, .010 * (i % 2), .035)
    pelt_belt(k, FUR, .036)

    f = Part("feet", b, ("skin_feet",)); boots(f, LEATHER, DARK, .27, FUR)      # fur boots
    with f.use(both=True):
        for z in (.13, .185): f.trim("leg", [(z + .012 * math.cos(math.radians(a * 2)), a, .036) for a in range(0, 360, 60)], .008, CORD, 3, 1, True)

    m = Part("main", b)      # hatchet
    with m.use(at=haft(m), bone="hand"):
        m.sweep([(0, 0, -.20), (.008, 0, .1), (0, 0, .50)], [.022, .019, .021], WOOD, 6, 2)
        m.sweep([(0, 0, -.06), (0, 0, .06)], .025, DARK, 6, 1)
        with m.use(mat="metal"):
            with m.use(at=move(0, 0, .40)): axe_head(m, .336, .224, .060, STEEL, EDGE, .046); m.box((.07, .055, .085), IRON)
        m.sweep([(-.03, 0, .37), (.03, 0, .43)], .034, CORD, 5, 1); m.sweep([(-.03, 0, .43), (.03, 0, .37)], .034, CORD, 5, 1)

    o = Part("off", b)      # wooden shield with a painted paw
    with o.use(at=ON_ARM, bone="shield"): shield(o, .25, [shade(WOOD, q) for q in (.9, 1.12, .98, 1.15, .92)], LEATHER, "matte"); emblem(o, .17, RED)
    return [h, c, w, k, f, m, o]

# ---------- class 2: warchief ----------
def mantle(g, cs, big=1.0):
    """Fur over both shoulders and round the neck."""
    def f(u, v): a = math.pi * u; k = lerp(.30, 1, v); return cling(g, (math.sin(a) * .31 * k, -math.cos(a) * .20 * k, 1.53 - .11 * v * v * abs(math.cos(a))), .026)[0] if 0 < u < 1 else cling(g, (0, -math.cos(a) * .2 * k, 1.53 - .11 * v * v), .026)[0]
    with g.use(both=True):
        g.sheet(f, 10, 3, cs[0], .022)
        with g.use(bone="upperarm"):
            for t, n, a, q in ((.35, 6, -45, 1), (.26, 5, -25, 2)): fur(g, round_(g, "arm", t, n, .032, a, 180 - a), (1, 0, 0), .25 * big, .098 * big, cs[q], .20, int(t * 99))
        g.bone = "chest"
        fur(g, [cling(g, (x, y, 1.445), .032) for y in (-.2, .2) for x in (.05, .15)], (.25, 0, -1), .14 * big, .088 * big, cs[1], .20, 8)
        fur(g, [cling(g, (x, y, 1.50), .040) for y in (-.13, .13) for x in (.045, .13)], (.2, 0, -1), .17 * big, .080 * big, cs[2], .22, 7)
    g.bone = None
def pelt(g, cs, width, low, rows=4, n=4):
    """A bearskin down the back, lock over lock."""
    def f(u, v): x = (u - .5) * 2; return V((x * lerp(.20, width, v ** .7), .120 + .175 * v + .03 * (1 - x * x) * (1 - v) + .02 * math.cos(x * 7) * v, lerp(1.47, low, v) + .05 * x * x * v))
    g.sheet(f, 6, 5, cs[0], .02); r = random.Random(4); H = (1.47 - low) / rows
    with g.use(both=True, bone="chest"): strap(g, [(.15, .12, 1.45), (.145, 0, 1.52), (.12, -.13, 1.40)], .045, DARK, .034, .012, 2)
    for j in range(rows):
        for i in range(n + j % 2):
            v = (j + .45) / rows; u = (i + .5) / (n + j % 2); p = f(u, v - .06); d = f(u, min(v + .1, 1.1)) - p; tuft(g, p + V((0, .008, 0)), d.normalized() + V((r.uniform(-.08, .08), .08, 0)), V((0, 1, .1)).normalized(), H * r.uniform(1.75, 2.1), width / n * r.uniform(1.15, 1.35), cs[1 + j % 2])
def two(b):
    h = Part("head", b, ("hair",)); h.bone = "head"      # horned helm, open in front, lined with fur
    h.wrap("head", [(1.72, .014, 82, 278), (1.80, .022, 70, 290), (1.90, .028, 60, 300), (1.97, .030, 52, 308)], DARK, .016, 12)
    fur(h, round_(h, "head", 1.77, 9, .034, 84, 276), (0, 0, -1), .22, .088, FUR2[1], .22, 3); fur(h, round_(h, "head", 1.88, 7, .040, 98, 262), (0, 0, -1), .20, .095, FUR2[2], .22, 4)
    with h.use(both=True): h.patch([(.112, 1.712), (.188, 1.732), (.188, 1.754), (.112, 1.734)], RED, .003, .003)
    with h.use(mat="metal"):
        with h.use(at=move(0, .010, 1.883)): h.ball((.288, .292, .300), IRON, 14, 5, .30)
        h.wrap("head", [(1.945, .036), (2.000, .034)], BRONZE, .022, 16)
        h.sweep([(0, -.268, 2.0), (0, -.20, 2.12), (0, .01, 2.192), (0, .20, 2.12), (0, .28, 2.0)], .022, BRONZE, 4, 2)
        with h.use(at=move(0, -.302, 1.972)): h.slab([(-.032, .030), (.032, .030), (.020, -.045), (0, -.075), (-.020, -.045)], .022, BRONZE, .006)
        with h.use(both=True):
            h.wrap("head", [(1.73, .032, 60, 86), (1.80, .038, 55, 92), (1.95, .042, 57, 94)], IRON, .018, 3)
            h.sweep([(.262, 0, 2.03), (.315, 0, 2.05)], [.070, .062], BRONZE, 8, 1)
    with h.use(both=True): h.sweep([(.29, 0, 2.04), (.40, .0, 2.06), (.475, -.02, 2.17), (.455, -.05, 2.33)], [.056, .052, .036, .002], [shade(BONE, .62), BONE, BONE, shade(BONE, 1.06)], 6, 3, up=(0, 1, 0))

    c = Part("chest", b, ("under_chest",)); mantle(c, FUR2)      # fur mantle, iron shoulder caps, studded girdle, war paint
    c.wrap("torso", [(.955, .020), (1.105, .014)], LEATHER, .014, 16); c.wrap("torso", [(.905, .042), (.975, .034)], DARK, .020, 16)
    c.trim("torso", [(1.095, a, .030) for a in range(0, 360, 30)], .010, BRONZE, 4, 1, True)
    with c.use(mat="metal"):
        with c.use(bone="chest", at=move(0, -.166, 1.285) @ turn(x=90)): c.lathe([(.074, -.02), (.074, .010), (.060, .018), (.054, .010), (.001, .010)], BRONZE, 10)
        with c.use(bone="chest", at=move(0, -.180, 1.283)): paw(c, .062, EDGE, .016)
        with c.use(at=move(0, -.194, .94)): c.slab([(-.062, .030), (-.03, .048), (.03, .048), (.062, .030), (.045, -.03), (0, -.056), (-.045, -.03)], .024, BRONZE, .008)
        with c.use(both=True):
            for a in (32, 66, 100, 134):
                with c.use(at=Matrix.Translation(b.on("torso", .94, a, .056))): c.ball(.016, BRONZE, 5, 2)
    for x in (.030, .070, .110): c.patch([(x, 1.225 + x * .2), (x + .020, 1.23 + x * .2), (x + .004, 1.13), (x - .020, 1.115)], RED, .002, .003)
    with c.use(both=True, bone="upperarm", at=move(.30, 0, 1.475) @ turn(y=20)):      # iron shoulder caps riding on the fur
        with c.use(mat="metal"): c.ball((.166, .160, .146), IRON, 12, 3, .10); c.lathe([(.160, .0), (.180, .0), (.176, .032), (.158, .032), (.160, .0)], BRONZE, 10)
        with c.use(at=move(.060, 0, .115) @ turn(y=24)): c.sweep([(0, 0, -.01), (0, 0, .09), (-.035, 0, .19)], [.045, .034, .001], [shade(BONE, .65), BONE, BONE], 6, 2, up=(0, 1, 0))

    w = Part("hands", b)      # iron bracers with fur cuffs
    with w.use(both=True):
        w.wrap("arm", [(.60, .014), (.70, .015), (.80, .014)], DARK, .010, 10)
        with w.use(mat="metal", bone="lowerarm"):
            w.wrap("arm", [(.625, .026, -20, 200), (.70, .022, -20, 200), (.79, .022, -20, 200)], IRON, .014, 6)
            w.trim("arm", [(.785, a, .042) for a in range(-20, 201, 44)], .010, BRONZE, 4, 1)
        fur(w, round_(w, "arm", .645, 6, .024), (-1, 0, 0), .14, .066, FUR2[2], .28, 3)

    k = Part("legs", b, ("under_legs",))      # iron plates on a leather kilt, red cloth with the paw, fur over the hips
    shorts(k, DARK)
    for q in range(60, 301, 40): skirt(k, q - 23, q + 23, .95, .64, lambda u, v: shade(LEATHER, 1.1 - .25 * v), 3, 2, .0, .03)
    with k.use(bone="apron"): skirt(k, -24, 24, .95, .56, RED, 2, 3, .006, .05)
    with k.use(bone="train"): skirt(k, 156, 204, .95, .56, RED, 2, 3, .010, .05)
    with k.use(mat="metal", both=True):
        for q in (52, 92): skirt(k, q - 17, q + 17, .90, .73, IRON, 2, 2, .022, .03, .016)
    pelt_belt(k, FUR2, .046)
    with k.use(at=move(0, -.194, .70) @ turn(x=-9), bone="apron"): paw(k, .075, CORD, .010)

    f = Part("feet", b, ("skin_feet",)); boots(f, DARK, shade(DARK, .7), .32, FUR2)      # fur boots shod with iron
    with f.use(both=True, mat="metal"):
        with f.use(bone="foot", at=move(.126, -.075, .052)): f.ball((.088, .137, .086), IRON, 10, 3, .10)
        with f.use(bone="lowerleg"): f.wrap("leg", [(.14, .036, -55, 55), (.22, .036, -60, 60), (.315, .042, -45, 45)], IRON, .014, 4); f.trim("leg", [(.14, a, .054) for a in range(-55, 56, 22)], .010, BRONZE, 4, 1)

    a = Part("back", b); a.bone = "cape"; pelt(a, FUR2, .30, .62)      # bearskin

    m = Part("main", b)      # double-bitted axe
    with m.use(at=haft(m), bone="hand"):
        m.sweep([(0, 0, -.32), (0, 0, .72)], .022, DARK, 8, 1)
        for z in (-.07, .07): m.sweep([(0, 0, z - .055), (0, 0, z + .055)], .028, RED, 7, 1)
        with m.use(mat="metal"):
            with m.use(at=move(0, 0, .56)):
                for q in (0, 180):
                    with m.use(at=turn(z=q)): axe_head(m, .27, .20, .055, IRON, EDGE, .05, .30, .045)
                m.box((.085, .075, .15), BRONZE, .012)
            with m.use(at=move(0, 0, .72)): m.gem(.03, .10, BRONZE, 4)
            with m.use(at=move(0, 0, -.34)): m.ball(.036, BRONZE, 6, 3)

    o = Part("off", b)      # iron-bound shield with the paw
    with o.use(at=ON_ARM, bone="shield"):
        shield(o, .29, [shade(RED, q) for q in (.8, .95, .84, 1.0)], IRON, "metal")
        with o.use(mat="metal"): emblem(o, .20, BRONZE)
    return [h, c, w, k, f, a, m, o]

# ---------- class 3: titan of the volcano ----------
def shard(g, l, w):
    """A splinter of the mountain, split down the middle by fire."""
    for k, O in ((1, ((.28, -.32), (.75, -.24), (1, -.02), (.72, .10), (.80, .26), (.22, .66), (.08, .42), (.30, .12), (.12, -.02))), (-1, ((.05, -.36), (.62, -.20), (.80, .02), (1, .12), (.60, .32), (.18, .50), (.10, .10), (.28, -.06)))): g.slab([(x * w * k, z * l) for x, z in O], w * .9, ROCK, w * .30, 0)
    with g.use(mat="glow"): g.slab([(w * .36, -l * .28), (w * .22, -l * .02), (w * .40, l * .12), (w * .18, l * .44), (0, l * .54), (-w * .28, l * .34), (-w * .20, l * .10), (-w * .36, -l * .06), (-w * .12, -l * .32)], w * .5, LAVA, 0)
def great_axe(g, k, blade):
    g.sweep([(0, 0, -.40 * k), (0, 0, .80 * k)], .026, DARK, 7, 1)
    for z in (-.07, .07): g.sweep([(0, 0, z - .05), (0, 0, z + .05)], .031, shade(BONE, .9), 6, 1)
    with g.use(at=move(0, 0, .80 * k)): g.sweep([(0, 0, -.03), (0, 0, .06), (0, 0, .20 * k)], [.045, .035, .001], BONE, 6, 1)
    with g.use(at=move(0, 0, .60 * k)):
        for q in (0, 180):
            with g.use(at=turn(z=q), mat="metal"): axe_head(g, blade, blade * .85, .07, ROCK, LAVA, .07, .34, .075, True)
            with g.use(at=turn(z=q) @ turn(x=90)): crust(g, (blade * .30, blade * .30, .085), 3, ROCK, 0, .40, 5)
def three(b):
    h = Part("head", b, ("hair",)); h.bone = "head"      # a bear's skull with burning eyes, worn as a helm; giant horns; a hood of its fur
    h.wrap("head", [(1.70, .012, 84, 276), (1.80, .022, 72, 288), (1.90, .028, 62, 298), (2.00, .030, 45, 315)], FUR3[0], .02, 14)
    for z, l, a, n, q in ((1.77, .29, 78, 9, 1), (1.90, .27, 68, 8, 2)): fur(h, round_(h, "head", z, n, .034, a, 360 - a), (0, 0, -1), l, .100, FUR3[q], .20, int(z * 99))
    h.wrap("head", [(1.955, .036), (2.06, .030)], FUR3[1], .022, 16)
    with h.use(at=move(0, .01, 2.050) @ turn(x=-12)):
        h.ball((.290, .300, .200), BONE, 12, 5, -.40)
        h.sweep([(0, -.16, .055), (0, -.28, .03), (0, -.37, .01), (0, -.41, .005)], [.165, .125, .104, .068], [BONE, BONE, shade(BONE, .95)], 10, 2, flat=.62)
        with h.use(at=move(0, -.424, .034)): h.slab([(-.040, .026), (.040, .026), (0, -.030)], .03, DARK, .004)
        with h.use(both=True):
            h.sweep([(.040, -.330, .078), (.125, -.285, .108), (.240, -.17, .098)], [.020, .036, .018], shade(BONE, 1.05), 6, 2)
            with h.use(at=move(.135, -.262, .070) @ turn(z=28, y=-18)): h.ball((.068, .034, .040), DARK, 10, 4)
            with h.use(at=move(.135, -.284, .070) @ turn(z=28, y=-18), mat="glow"): h.ball((.046, .024, .024), LAVA, 8, 4)
            for x, y, l in ((.085, -.365, .085), (.235, -.165, .13)): h.sweep([(x, y, .0), (x * 1.05, y - .010, -l * .5), (x * .97, y - .005, -l)], [.032, .025, .001], shade(BONE, 1.05), 6, 1, up=(0, 1, 0))
        for y, z, l in ((.05, .18, .15), (.17, .145, .13)): h.sweep([(0, y, z - .03), (0, y + .02, z + l * .5), (0, y + .07, z + l)], [.045, .034, .001], [ROCK, ROCK, LAVA], 5, 1, up=(0, 1, 0))      # a stone crest
    with h.use(both=True):
        h.sweep([(.23, .03, 2.13), (.40, .04, 2.13), (.59, .0, 2.26), (.62, -.06, 2.47), (.52, -.09, 2.66)], [.088, .082, .064, .038, .002], [shade(ROCK, .8), ROCK, rgb("6a2c30"), LAVA], 7, 3, up=(0, 1, 0))
        with h.use(mat="glow"):
            for p, r in (((.34, .045, 2.118), .088), ((.45, .034, 2.15), .079)): h.sweep([p, V(p) + V((.020, 0, .004))], r, LAVA, 8, 1)

    c = Part("chest", b, ("under_chest",)); mantle(c, FUR3, .85)      # pauldrons of burning rock; fire runs from the stone heart over the bare skin
    with c.use(both=True, bone="upperarm", at=move(.32, 0, 1.475) @ turn(y=20)):
        crust(c, (.250, .235, .215), 5, ROCK, 0, .30)
        for x, y, z, l, t in ((.04, 0, .18, .30, 8), (.17, 0, .11, .22, 52)):
            with c.use(at=move(x, y, z) @ turn(y=t)): c.sweep([(0, 0, -.03), (.0, 0, l * .5), (-.04, 0, l)], [.052, .038, .001], [shade(BONE, .6), BONE, BONE], 6, 2, up=(0, 1, 0))
    c.wrap("torso", [(.905, .036), (1.00, .024), (1.06, .016)], DARK, .020, 16)
    with c.use(mat="metal"):
        for z in (1.05, .915): c.trim("torso", [(z, a, .046) for a in range(0, 360, 30)], .012, BRONZE, 4, 1, True)
    with c.use(bone="chest", at=move(0, -.160, 1.30) @ turn(x=90)): crust(c, (.082, .082, .055), 3, ROCK, 0, .46, 5)
    with c.use(bone="hips", at=move(0, -.180, .975) @ turn(x=90)): crust(c, (.100, .078, .055), 3, ROCK, 0, .46, 8)
    with c.use(mat="glow", both=True):
        for q in ([(.075, 1.330), (.135, 1.362), (.185, 1.335), (.135, 1.337)], [(.060, 1.255), (.112, 1.225), (.118, 1.105), (.088, 1.205)], [(.022, 1.225), (.055, 1.180), (.040, 1.080), (.024, 1.165)]): c.patch(q, LAVA, .001, .004)

    w = Part("hands", b)      # stone bracers and knuckles
    with w.use(both=True):
        fur(w, round_(w, "arm", .655, 6, .026), (-1, 0, 0), .15, .070, FUR3[2], .28, 3)
        w.wrap("arm", [(.62, .014), (.71, .015), (.80, .014)], DARK, .012, 10)
        with w.use(bone="lowerarm", at=move(.715, 0, 1.435)): crust(w, (.115, .098, .085), 4, ROCK, 0, .28, 4)
        with w.use(bone="hand", at=move(.870, 0, 1.458)): crust(w, (.066, .076, .045), 3, ROCK, 0, .34, 4)

    k = Part("legs", b, ("under_legs",)); shorts(k, DARK)      # cloth burning at its hem, stone on the hips
    flame = lambda u, v: blend(shade(RED, .80), LAVA, max(0, v - .5) * 1.6)
    for q in range(60, 301, 40): skirt(k, q - 23, q + 23, .95, .60, lambda u, v: shade(LEATHER, .85 - .25 * v), 3, 2, .0, .05)
    for bone, z0, z1 in ((None, .95, .80), ("upperleg", .84, .48)):      # split in the middle: each half swings with its own leg
        with k.use(both=True, bone=bone):
            for a, d, o in ((0, 25, .010), (180, -25, .014)): skirt(k, a + .5 * d / 25, a + d, z0, z1, lambda u, v: flame(u, v if bone else 0), 2, 3 if bone else 1, o, .05 if bone else 0)
    pelt_belt(k, FUR3, .046)
    with k.use(both=True, bone="upperleg", at=move(.235, -.02, .76) @ turn(y=84)): crust(k, (.155, .125, .065), 4, ROCK, 0, .28, 6)

    f = Part("feet", b, ("skin_feet",)); boots(f, DARK, shade(DARK, .7), .33, FUR3)      # stone boots
    with f.use(both=True):
        with f.use(bone="foot", at=move(.128, -.075, .045)): crust(f, (.100, .150, .098), 4, ROCK, .05, .26, 2)
        with f.use(bone="lowerleg", at=move(.12, -.050, .21) @ turn(x=84)): crust(f, (.085, .110, .075), 3, ROCK, 0, .30, 7)

    a = Part("back", b); a.bone = "cape"; pelt(a, FUR3, .40, .34, 4, 5)      # great bearskin, and splinters of the mountain hovering like wings
    with a.use(both=True, bone="float"):
        for q, r, l, t in ((48, .66, .60, .125), (84, .62, .50, .110)):
            with a.use(at=move(0, .30, 1.36) @ turn(y=q) @ move(0, 0, r)): shard(a, l, t)
    with a.use(at=move(0, .310, 1.00) @ turn(z=180) @ turn(x=9), mat="glow"): paw(a, .24, LAVA, .02)

    m = Part("main", b)      # the colossal axe, its edge still molten
    with m.use(at=haft(m), bone="hand"): great_axe(m, 1.0, .40)
    o = Part("off", b)      # its smaller sister
    with o.use(at=haft(o, "left"), bone="hand"): great_axe(o, .72, .26)
    return [h, c, w, k, f, a, m, o]

run("barbarian", {1: one, 2: two, 3: three})
