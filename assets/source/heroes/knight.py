"""The Knight's outfits -> assets/characters/hero/knight_1..3.glb. See run() in tailor.py for the arguments.
One line from squire to paladin-king: steel, royal blue, and a rising sun that grows from paint to gold to light."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *
BLUE, NAVY, SKY = rgb("1d66d6"), rgb("1c4cae"), rgb("4a9af0")      # the warm light of the game pulls blue towards violet
IRON, STEEL, WHITE = rgb("98a2b0"), rgb("bcc8da"), rgb("e9edf7")
GOLD, PALE, SNOW, LIGHT = rgb("f5bd3e"), rgb("ffe08a"), rgb("f6f7ff"), rgb("e08a00")
WOOD, LEATHER, DARK, BROWN = rgb("cf9250"), rgb("8a5632"), rgb("54382a"), rgb("6a5240")
HIP = move(.225, 0, 1.42) @ turn(y=-62)      # stands upright at the left shoulder once the arm hangs down

# ---------- shapes the knight needs ----------
def star(n, R, r, low=0, high=360, long=1.0):
    """Outline of a sun; every other ray is `long` times as long. low..high: only the rays between these angles, 0 is up."""
    full = high - low == 360; out = []
    for i in range(n * 2 if full else n * 2 + 1): a = math.radians(low + (high - low) * i / (n * 2)); q = r if i % 2 == (0 if not full else 1) else R * (long if i // 2 % 2 else 1); out.append((math.sin(a) * q, math.cos(a) * q))
    return out
def rays(lengths, r):
    """A sun whose rays differ, mirrored: lengths from the top one round to the lowest."""
    n = len(lengths) - 1; full = lengths + lengths[-2:0:-1]; return [(math.sin(math.pi * i / 2 / n) * q, math.cos(math.pi * i / 2 / n) * q) for i in range(4 * n) for q in [r if i % 2 else full[i // 2]]]
def bowed(g, outline, thick, color, y=0.0, bow=.6, rings=(1, .55), smooth=30, puff=0.0, back=DARK):
    """A plate curved round Z like a shield. outline: (x, z), seen whole from the origin; y: how far its back lies in front (-Y)."""
    n = len(outline); P, F, C = [], [], []
    for side, dy in ((1, -y), (-1, -y - thick)):
        for i, s in enumerate(rings): P += [(x * s, dy + bow * (x * s) ** 2 - (puff * (1 - s * s) if side < 0 else 0), z * s) for x, z in outline]; C += [color if side < 0 else back] * n
        P.append((0, dy - (puff if side < 0 else 0), 0)); C.append(color if side < 0 else back)
    m = n * len(rings) + 1
    for o in (0, m):
        for i in range(len(rings)):
            for j in range(n): k = (j + 1) % n; a, b = o + i * n + j, o + i * n + k; F.append([a, b, o + m - 1] if i == len(rings) - 1 else [a, b, b + n, a + n])
    F += [[j, (j + 1) % n, m + (j + 1) % n, m + j] for j in range(n)]; g.solid(P, F, C, smooth)
def badge(g, outline, z, gap):
    """The knight's sun on the breast."""
    with g.use(mat="matte", at=move(0, -g.body.radius("torso", z, 0) - gap, z)): bowed(g, outline, .014, GOLD, bow=2.3, rings=(1,), back=GOLD)
def shell(g, rows, n, color, thick=.014, smooth=45):
    """Part of an egg-shaped wall round the head or hips. rows: (height, half width, half depth, middle y, from angle, to angle); angles as in Body."""
    def f(u, v): z, w, d, y, a, b = rows[round(v * (len(rows) - 1))]; q = math.radians(lerp(a, b, u)); return (math.sin(q) * w, y - math.cos(q) * d, z)
    g.sheet(f, n, len(rows) - 1, color, thick, smooth)
def plate(g, limb, rows, color, n, trim=None, row=0, thick=.014, r=.016):
    """wrap() with a gold rim that follows the corners of its first (row 0) or last (-1) edge."""
    g.wrap(limb, rows, color, thick, n)
    if trim: t, gap, a, b = (*rows[row], 0, 360)[:4]; g.trim(limb, [(t, a + (b - a) * j / n, gap + thick / 2) for j in range(n + (b - a < 360))], r, trim, 4, 1, b - a == 360)
def strap(g, points, gap, r, color):
    """A belt lying on the body wherever these points come nearest to it."""
    g.sweep([q[0] + q[1] * gap for q in (g.body.tree.find_nearest(V(p)) for p in curve(points, 2))], r, color, 4, 1, flat=.6)
def rim(g, rows, r, color, **k): g.sweep([(math.sin(math.radians(a)) * w, y - math.cos(math.radians(a)) * d, z) for z, w, d, y, a in rows], r, color, 4, 1, **k)
DOME = ((1, 0), (.985, .24), (.90, .52), (.71, .76), (.43, .94), (.16, 1.06), (.001, 1.12))      # a pointed skull
def helm(g, w, d, h, color, trim, keel):
    """Skull with a keel, a peaked brow plate and a flared guard over the neck; the walls are drawn with shell()."""
    with g.use(at=move(0, .010, 1.915)): g.lathe([(r * w, z * h) for r, z in DOME], color, 12, 50, d / w)
    g.sweep([(0, .010 - r * d, 1.915 + z * h) for r, z in DOME[1:]] + [(0, .010 + r * d, 1.915 + z * h) for r, z in DOME[-2:0:-1]], keel, trim, 4, 1)
    def brow(u, v): q = math.radians(lerp(-80, 80, u)); return (math.sin(q) * (w + .016), .010 - math.cos(q) * (d + .018), lerp(1.905, 1.955 + .075 * (1 - abs(2 * u - 1)), v))
    g.sheet(brow, 10, 1, trim, .024); shell(g, [(1.600, .315, .335, .025, 118, 242), (1.670, .296, .306, .015, 118, 242), (1.750, .300, .310, .010, 118, 242)], 7, color, .016)
    rim(g, [(1.600, .315, .335, .025, 118 + 124 * i / 7) for i in range(8)], .016, trim)
def feather(g, L, w, color, tip=None, bend=.0): g.blade([(0, w * .5, w * .5), (L * .35, w, w * .6, bend * .3), (L * .75, w * .75, w * .45, bend * .8), (L, .001, .001, bend * 1.5)], color, tip)
def mitten(g, color, cuff, trim):
    """An armoured fist with a wide cuff."""
    with g.use(both=True, bone="hand", mat="metal"):
        with g.use(at=move(.885, 0, 1.408) @ turn(y=8)): g.ball((.102, .084, .070), color, 8, 4)
        with g.use(at=move(.948, 0, 1.391)): g.ball((.052, .088, .064), color, 8, 3)
        g.sweep([(.835, -.055, 1.41), (.885, -.100, 1.392), (.940, -.090, 1.358)], [.030, .029, .022], color, 6, 1)
        with g.use(at=move(.885, 0, 1.447) @ turn(x=90, y=0, z=90)): g.slab([(-.062, -.012), (.062, -.012), (.050, .012), (-.050, .012)], .11, cuff, .010)
    tube(g, "arm", [(t, .012, DARK) for t in (.74, .79, .82, .865)], 8)
    with g.use(both=True, bone="lowerarm", mat="metal"):
        plate(g, "arm", [(.64, .052), (.72, .026), (.815, .018)], cuff, 9, trim)
def shoe(g, color, w=.080, toe=.0, sole=DARK, cap=None):
    """A plain shoe over the foot; toe lengthens it to a point."""
    rows = [(.108, .35, .036), (.088, .78, .070), (.02, .95, .100), (-.05, .98, .110), (-.12, 1.05, .088), (-.125, 1.05, .087), (-.18, .92, .072), (-.215 - toe * .5, .55, .052), (-.225 - toe, .06, .026)]; N = 8; P, F, C = [], [], []
    for n, (y, k, h) in enumerate(rows):
        for i in range(N + 1): t = math.pi * i / N; P.append((.124 + math.cos(t) * w * k, y, .004 + h * math.sin(t) ** .75)); C.append(sole if i in (0, N) and n else cap if cap and n > 4 else color)
    m = N + 1
    for i in range(len(rows) - 1): F += [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for j in range(m)]
    F += [list(range(m)), [(len(rows) - 1) * m + j for j in range(m)]]
    with g.use(both=True, bone="foot"): g.solid(P, F, C, 40)
def held(out, face=28, roll=28):
    """Frame of a shield on the left fist: X across, Z up, its front towards -Y. face: degrees it looks outwards from straight ahead."""
    a = math.radians(face); s, c = math.sin(a), math.cos(a); n = V((0, -c, s)); at = GRIP + n * out
    return Matrix(((0, 0, -1, at.x), (s, c, 0, at.y), (c, -s, 0, at.z), (0, 0, 0, 1))) @ turn(y=roll)
def shaft(g, rows, color, trim, sides=9):
    """A boot leg or greave: (height, radius) from the ankle up, with a rim on top."""
    z, r = rows[-1]
    with g.use(both=True, bone="lowerleg", at=move(.121, .010, 0)): g.lathe([(q, h) for h, q in rows] + [(r - .016, z), (rows[0][1] - .016, rows[0][0]), (rows[0][1], rows[0][0])], color, sides, 42)
    with g.use(both=True, bone="lowerleg", at=move(.121, .010, z)): g.lathe([(r + .009, -.013), (r + .009, .010), (r - .014, .010), (r - .014, -.013), (r + .009, -.013)], trim, sides, 42)
def handle(g, out):
    with g.use(at=g.hand("left"), bone="hand"): g.sweep([(0, 0, -.07), (0, 0, out * 1.13)], .016, DARK, 6, 1)
def cloak(g, rows, color, folds, n=8, tail=.0, thick=.012):
    """Hangs from the shoulders. rows: (height, half width, y in the middle, how much the sides come forward). tail: how far the middle of the hem is drawn up."""
    pts = curve(rows, 2); m = len(pts) - 1
    def f(u, v): z, w, y, c = pts[round(v * m)]; x = u * 2 - 1; return (x * w, y - c * abs(x) ** 2.5 + folds * v * math.cos(x * math.pi * 3), z + tail * v ** 5 * (1 - abs(x)))
    with g.use(bone="cape"):
        g.sheet(f, n, m, color, thick); g.sweep([f(0, i / m) for i in range(m + 1)] + [f(i / n, 1) for i in range(1, n)] + [f(1, i / m) for i in range(m, -1, -1)], .017, GOLD, 4, 1, smooth=60)
def tube(g, limb, rows, n=10):
    """A sleeve or trouser leg over hidden skin, one layer closed at both ends: a third of what fit() costs. rows: (t, gap, colour)."""
    P = [g.body.on(limb, t, 360 * j / n, gap) for t, gap, _ in rows for j in range(n)]; k = len(rows) - 1
    F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(k) for j in range(n)] + [list(range(n)), [k * n + j for j in range(n)]]
    with g.use(both=True): g.solid(P, F, [c for *_, c in rows for _ in range(n)], 60)
def padding(g):
    """Blue cloth where the plates leave gaps: arms, shoulders and waist."""
    tube(g, "arm", [(t, .014, NAVY) for t in (.13, .20, .27, .36, .46, .52, .58, .70)] + [(.78, .015, NAVY), (.82, .020, NAVY)], 9); g.wrap("torso", [(.862, .030), (.905, .022), (.955, .012), (1.12, .004)], NAVY, .010, 12)
def trousers(g, color):
    """Cut wide enough at the waist for a shirt inside."""
    g.fit([((0, 0, .945), (0, 0, 1)), ((0, 0, .68), (0, 0, -1))], color, lambda p: .012 + .019 * ease(.89, .925, p.z), keep=.05); tube(g, "leg", [(t, .011, color) for t in (.71, .55, .48, .41, .30, .115)], 9)
def upto(p): return [((0, 0, p[0]), (0, 0, -1)), ((p[1], 0, 1.42), (1, 0, 0)), ((0, 0, p[2]), (0, 0, 1))]

# ---------- class 1: the squire ----------
def one(b):
    # padded gambeson, a plain breastplate on straps, one shoulder plate
    c = Part("chest", b, ("under_chest", "skin_torso", "skin_arms"))
    c.fit(upto((.865, .33, 1.565)), BLUE, lambda p: .016 + .004 * (1 - ease(.88, .96, p.z)) + .012 * ease(1.50, 1.56, p.z), keep=.05)
    tube(c, "arm", [(.28, .008, BLUE)] + [q for t in (.33, .43, .52, .61, .70) for q in ((t, .006, NAVY), (t + .045, .024, BLUE))] + [(.79, .008, NAVY), (.822, .020, NAVY)], 9)
    c.trim("torso", [(.935, a, .036) for a in range(0, 360, 30)], .024, LEATHER, 4, 1, True)
    c.trim("torso", [(1.555, a, .030) for a in range(0, 360, 40)], .020, NAVY, 4, 1, True)
    with c.use(both=True):
        strap(c, [(.10, -.20, 1.36), (.105, -.12, 1.50), (.11, 0, 1.56), (.10, .12, 1.48), (.04, .2, 1.28), (-.10, .2, .95)], .026, .019, LEATHER)
    with c.use(mat="metal", bone="chest"):
        plate(c, "torso", [(1.06, .034, -78, 78), (1.18, .042, -80, 80), (1.31, .046, -62, 62), (1.41, .040, -40, 40)], IRON, 10, shade(IRON, .72), thick=.018)
        with c.use(at=Matrix.Scale(-1, 4, (1, 0, 0)) @ HIP @ move(.045, 0, .0), bone="upperarm"): c.ball((.125, .130, .115), IRON, 10, 4, -.15); c.lathe([(.118, -.03), (.138, -.03), (.138, -.012), (.118, -.012), (.118, -.03)], shade(IRON, .75), 10)
    # quilted skirt, trousers with knee patches
    l = Part("legs", b, ("under_legs", "skin_legs"))
    trousers(l, BROWN)
    skirt = [(.925, .206, .160, .020, 12, 348), (.84, .252, .200, .020, 10, 350), (.70, .272, .215, .015, 14, 346)]; shell(l, skirt, 12, lambda u, v: shade(BLUE, .82 if round(u * 12) % 2 else 1.05), .020, 60)
    rim(l, [(.70, .272, .215, .015, lerp(14, 346, i / 12)) for i in range(13)], .018, NAVY); l.trim("torso", [(.915, a, .024) for a in range(0, 360, 36)], .013, LEATHER, 4, 1, True)
    with l.use(both=True): l.wrap("leg", [(.42, .016, -50, 50), (.48, .022, -60, 60), (.54, .016, -50, 50)], LEATHER, .012, 4)
    # boots
    f = Part("feet", b, ("skin_feet",)); shoe(f, LEATHER)
    shaft(f, [(.065, .080), (.15, .078), (.24, .098), (.33, .106)], LEATHER, DARK)
    # iron sword
    m = Part("main", b)
    with m.use(at=m.hand(), bone="hand"):
        m.sweep([(0, 0, -.12), (0, 0, .07)], .018, DARK, 6, 1)
        with m.use(mat="metal"):
            m.box((.23, .036, .036), IRON, 0); m.blade([(.02, .036, .026), (.62, .032, .022), (.76, .001, .001)], STEEL)
            with m.use(at=move(0, 0, -.135)): m.ball(.030, IRON, 6, 4)
    # round shield of five planks with a painted sun
    o = Part("off", b); handle(o, .10); R = .235
    with o.use(at=held(.10), bone="shield"):
        for i in range(5):
            x0, x1 = (-R + R * .4 * i + .003, -R + R * .4 * (i + 1) - .003); z = lambda x: math.sqrt(max(R * R - x * x, .0004)); xs = [x0, (x0 + x1) / 2, x1]
            o.slab([(x, -z(x)) for x in xs] + [(x, z(x)) for x in xs[::-1]], .030, shade(BLUE if i in (1, 3) else WOOD, (1, .92, 1.08, 1, .9)[i]), 0)
        with o.use(at=move(0, -.018, 0)): o.slab(star(8, .150, .085), .008, PALE, 0)
        with o.use(mat="metal", at=turn(x=90)): o.lathe([(R - .012, -.022), (R + .014, -.022), (R + .014, .024), (R - .012, .024), (R - .012, -.022)], IRON, 16); o.lathe([(.066, .014), (.060, .034), (.034, .058), (.004, .064)], IRON, 10)
    return [c, l, f, m, o]

# ---------- class 2: the knight ----------
def sword(g, L, w, steel, guard, grip):
    g.sweep([(0, 0, -.14), (0, 0, .07)], .019, grip, 6, 1)
    with g.use(mat="metal"):
        g.blade([(.03, w, .032), (L * .12, w * .82, .030), (L * .82, w * .92, .024), (L, .001, .001)], steel)
        g.sweep([(-.17, 0, .055), (-.11, 0, .018), (0, 0, .005), (.11, 0, .018), (.17, 0, .055)], [.012, .021, .028, .021, .012], guard, 6, 2)
def two(b):
    # open helm with a plume
    h = Part("head", b, ("hair",)); wall = [(1.655, .262, .262, .02, 62, 298), (1.72, .285, .292, .01, 50, 310), (1.82, .296, .306, .010, 48, 312), (1.925, .292, .302, .010, 48, 312)]
    with h.use(mat="metal", bone="head"):
        shell(h, wall, 12, STEEL)
        helm(h, .298, .308, .295, STEEL, GOLD, .026)
        rim(h, [(z, w + .006, d + .006, y, a) for z, w, d, y, a, _ in wall] , .014, GOLD); rim(h, [(z, w + .006, d + .006, y, b_) for z, w, d, y, _, b_ in wall], .014, GOLD)
        rim(h, [(1.925, .298, .308, .010, a) for a in range(80, 281, 25)], .017, GOLD)
        with h.use(both=True, at=move(.300, .02, 1.850) @ turn(y=90)): h.ball((.060, .060, .030), GOLD, 8, 2, 0)
        with h.use(mat="matte", at=move(0, -.336, 1.950) @ turn(x=-6)): h.slab(star(5, .095, .050, -100, 100), .016, PALE, .004)
    with h.use(bone="plume"):
        for x in (-.075, .075, 0): q = abs(x); h.sweep([(x * .5, -.13 - q * .3, 2.19 - q * .3), (x * 1.3, .02, 2.40 - q), (x * 1.9, .24, 2.39 - q * 1.6), (x * 2.2, .40, 2.20 - q * 1.6), (x * 2.2, .46 - q * .6, 1.98 - q)], [.030, .070, .085, .068, .004], [SKY, BLUE, BLUE if x else NAVY], 5, 2, flat=.5)
    # breastplate over blue, gorget, two-layered shoulders, belt
    c = Part("chest", b, ("under_chest", "skin_torso", "skin_arms"))
    padding(c)
    with c.use(mat="metal"):
        plate(c, "torso", [(.99, .024), (1.10, .016)], shade(STEEL, .86), 14)
        with c.use(bone="chest"):
            plate(c, "torso", [(1.06, .046), (1.18, .048), (1.32, .052), (1.41, .042), (1.46, .024)], STEEL, 14, GOLD, thick=.018)
            plate(c, "torso", [(1.44, .040), (1.51, .030), (1.56, .042)], STEEL, 10, GOLD, -1)
            badge(c, star(7, .135, .075, -100, 100), 1.215, .070)
        with c.use(both=True, bone="upperarm"):
            plate(c, "arm", [(.33, .032, -40, 220), (.43, .050, -40, 220)], BLUE, 7, GOLD, -1)
            with c.use(at=HIP @ move(.035, 0, .015)): c.ball((.155, .155, .130), STEEL, 10, 4, -.1); rim(c, [(-.014, .158, .158, 0, a) for a in range(0, 360, 36)], .013, GOLD, closed=True)
    c.trim("torso", [(.955, a, .036) for a in range(0, 360, 36)], .024, LEATHER, 4, 1, True)
    with c.use(mat="metal", at=move(0, -.170, .955)): c.slab(star(8, .048, .040), .02, GOLD, 0)
    # gauntlets
    a = Part("hands", b, ("skin_hands",)); mitten(a, shade(STEEL, .8), STEEL, GOLD)
    # trousers, thigh and knee plates, tassets, a blue panel in front
    l = Part("legs", b, ("under_legs", "skin_legs"))
    trousers(l, NAVY)
    with l.use(mat="metal", both=True):
        with l.use(bone="upperleg"):
            plate(l, "leg", [(.56, .020, -60, 120), (.68, .026, -50, 130)], shade(STEEL, .9), 7)
            plate(l, "torso", [(.70, .070, 34, 112), (.80, .050, 34, 112), (.90, .044, 38, 108)], STEEL, 5, GOLD)
        with l.use(bone="knee", at=move(.122, -.072, .485) @ turn(x=90)): l.ball((.076, .082, .050), GOLD, 8, 3, 0)
    tabard(l, .115, .47, BLUE, GOLD)
    # greaves
    f = Part("feet", b, ("skin_feet",))
    with f.use(mat="metal"): greaves(f, STEEL, shade(STEEL, .8), GOLD, .02)
    # cape with the rising sun
    k = Part("back", b); cloak(k, [(1.485, .175, .150, .10), (1.36, .235, .205, .06), (1.00, .270, .250, .03), (.62, .315, .285, .02), (.30, .345, .335, .02)], lambda u, v: blend(BLUE, NAVY, .7 * v), .020); clasp(k, GOLD)
    with k.use(bone="cape", at=move(0, .266, 1.02) @ turn(x=-4, z=180)): k.slab(star(7, .20, .110, -90, 90), .012, GOLD, 0)
    # knightly sword
    m = Part("main", b)
    with m.use(at=m.hand(), bone="hand"):
        sword(m, .98, .050, STEEL, GOLD, NAVY)
        with m.use(mat="metal"): m.blade([(.05, .014, .038), (.55, .010, .034), (.62, .001, .02)], BLUE, BLUE)
        with m.use(mat="metal", at=move(0, 0, -.165)): m.ball(.036, GOLD, 7, 4)
    # kite shield
    o = Part("off", b); handle(o, .15); kite = [(0, .30), (.12, .29), (.215, .235), (.235, .13), (.195, -.06), (.11, -.27), (0, -.44)]; kite += [(-x, z) for x, z in kite[-2:0:-1]]
    with o.use(at=held(.15), bone="shield", mat="metal"):
        bowed(o, kite, .026, GOLD); bowed(o, [(x * .90, z * .92) for x, z in kite], .012, STEEL, .022); bowed(o, [(x * .74, z * .80) for x, z in kite], .012, BLUE, .030, puff=.012)
        with o.use(mat="matte"): bowed(o, star(12, .160, .088, long=.8), .012, GOLD, .048, rings=(1,))
        with o.use(at=move(0, -.058, 0) @ turn(x=90)): o.ball((.062, .062, .030), PALE, 8, 2, 0)
    return [h, c, a, l, f, k, m, o]

def tabard(g, w, low, color, trim, back=True):
    for y0, y1, s in ((-.160, -.200, 1), (.205, .235, -1))[:2 if back else 1]:
        def f(u, v): x = (u * 2 - 1); return (x * lerp(w * .85, w, v) * s, lerp(y0, y1, v ** .6) + s * .03 * x * x, lerp(.925, low + .05 * abs(x), v))
        with g.use(bone="apron" if s > 0 else "train"): g.sheet(f, 4, 4, color, .014); g.sweep([f(0, i / 4) for i in range(5)] + [f(i / 4, 1) for i in range(1, 4)] + [f(1, i / 4) for i in range(4, -1, -1)], .012, trim, 4, 1)
def greaves(g, shin, foot, trim, toe, rich=False):
    """rich: a golden toe cap and shin ridge."""
    rows = [(.065, .084), (.15, .080), (.26, .100), (.36, .106)]; shoe(g, foot, .084, toe, cap=trim if rich else None); shaft(g, rows, shin, trim)
    if rich:
        with g.use(both=True, bone="lowerleg"): g.sweep([(.121, .012 - r, z) for z, r in rows], .024, trim, 4, 1)
def clasp(g, metal):
    """What holds a cape: a cord in front of the neck with a brooch on each side."""
    with g.use(bone="chest", mat="metal"):
        g.sweep([(-.165, -.03, 1.475), (-.09, -.150, 1.43), (0, -.185, 1.405), (.09, -.150, 1.43), (.165, -.03, 1.475)], .012, metal, 5, 2)
        with g.use(both=True): g.sweep([(.160, -.08, 1.455), (.178, .0, 1.492), (.172, .065, 1.488)], .024, metal, 5, 2)

# ---------- class 3: the paladin-king ----------
def wing(g, lengths, w, a0, a1, step, color, tip, bend=.02, lift=.0):
    """A fan of feathers from the origin; angles from straight up towards +X."""
    for i, L in enumerate(lengths):
        a = lerp(a0, a1, i / (len(lengths) - 1))
        with g.use(at=move(step[0] * i, -.004 * i - lift, step[1] * i) @ turn(y=a)): feather(g, L, w, color, tip, bend)
def three(b):
    # winged crown helm
    h = Part("head", b, ("hair",)); wall = [(1.640, .272, .268, .02, 58, 302), (1.72, .290, .297, .01, 46, 314), (1.82, .299, .308, .010, 48, 312), (1.925, .294, .304, .010, 48, 312)]
    with h.use(mat="metal", bone="head"):
        with h.use(mat="matte"): shell(h, wall, 14, WHITE)
        with h.use(mat="matte"): helm(h, .300, .310, .310, WHITE, GOLD, .032)
        for i in (4, 5): rim(h, [(r[0], r[1] + .006, r[2] + .006, r[3], r[i]) for r in wall], .016, GOLD)
        rim(h, [(1.930, .302, .312, .010, a) for a in range(80, 281, 25)], .020, GOLD)
        for a, L in ((-64, .15), (-32, .19), (0, .28), (32, .19), (64, .15)):
            q = math.radians(a)
            with h.use(mat="matte", at=move(math.sin(q) * .316, .010 - math.cos(q) * .328, 1.94) @ turn(z=a) @ turn(x=6)): feather(h, L, .056 if a == 0 else .046, GOLD, PALE)
        with h.use(mat="matte", both=True, at=move(.300, .0, 1.90) @ turn(z=34)): wing(h, (.58, .48, .36), .092, 14, 66, (.012, -.040), SNOW, SNOW, .05)
        with h.use(both=True, at=move(.300, .0, 1.870) @ turn(y=90)): h.ball((.070, .070, .045), GOLD, 8, 2, 0)
    with h.use(bone="head", mat="glow", at=move(0, -.350, 1.965) @ turn(x=6)): h.gem(.034, .065, LIGHT, 6, .8)
    # breastplate with the winged sun, great shoulders
    c = Part("chest", b, ("under_chest", "skin_torso", "skin_arms"))
    padding(c)
    with c.use(mat="metal"):
        plate(c, "torso", [(.98, .030), (1.06, .024)], GOLD, 14); plate(c, "torso", [(1.05, .026), (1.12, .016)], BLUE, 14)
        with c.use(bone="chest"):
            with c.use(mat="matte"):
                c.wrap("torso", [(1.08, .046), (1.18, .052), (1.32, .058), (1.41, .046), (1.46, .024)], WHITE, .018, 16); c.wrap("torso", [(1.44, .044), (1.51, .040), (1.575, .064)], WHITE, .014, 12)
            c.trim("torso", [(1.08, 22.5 * i, .055) for i in range(16)], .018, GOLD, 4, 1, True); c.trim("torso", [(1.575, 30 * i, .071) for i in range(12)], .016, GOLD, 4, 1, True)
            badge(c, rays([.135, .095, .205, .185, .120, .085, .110], .062), 1.265, .078)
        with c.use(both=True, bone="upperarm"):
            plate(c, "arm", [(.38, .034, -40, 220), (.50, .062, -40, 220)], WHITE, 7, GOLD, -1)
            plate(c, "arm", [(.30, .050, -40, 220), (.42, .082, -40, 220)], BLUE, 7, GOLD, -1)
        with c.use(both=True, bone="chest"):     # these stay on the breastplate: the arm moves under them and leaves the head free
            with c.use(at=move(.315, 0, 1.455) @ turn(y=6)):
                with c.use(mat="matte"): c.ball((.235, .205, .150), WHITE, 14, 4, -.1)
                rim(c, [(-.016, .240, .210, 0, a) for a in range(0, 360, 30)], .020, GOLD, closed=True)
            def tier(u, v): q = math.radians(lerp(-95, 95, u)); r = lerp(.150, .270, v ** .8); return (.325 + math.cos(q) * r, math.sin(q) * r * .85, lerp(1.505, 1.56 + .175 * math.cos(q * .9) ** 1.5, v))
            with c.use(mat="matte"): c.sheet(tier, 10, 2, lambda u, v: BLUE, .018)
            c.sweep([tier(i / 10, 1) for i in range(11)], .021, GOLD, 4, 1)
    with c.use(mat="glow", bone="chest", at=move(0, -.224, 1.265) @ turn(x=90)): c.ball((.042, .042, .024), LIGHT, 8, 3, 0)
    with c.use(mat="metal", at=move(0, -.172, .955)): c.slab(star(10, .070, .050), .024, GOLD, .005)
    c.trim("torso", [(.955, a, .036) for a in range(0, 360, 36)], .024, GOLD, 4, 1, True)
    # gauntlets
    a = Part("hands", b, ("skin_hands",)); mitten(a, STEEL, WHITE, GOLD)
    with a.use(both=True, mat="metal", bone="lowerarm", at=move(.68, 0, 1.495) @ turn(y=-62)): feather(a, .17, .036, GOLD, PALE)
    # royal robe panels, two rows of tassets, thigh and knee plates
    l = Part("legs", b, ("under_legs", "skin_legs"))
    trousers(l, NAVY)
    with l.use(mat="metal", both=True):
        with l.use(bone="upperleg"):
            with l.use(mat="matte"): plate(l, "leg", [(.56, .022, -60, 120), (.68, .028, -50, 130)], WHITE, 7)
            for t, q, col in ((.62, .092, BLUE), (.70, .076, WHITE)):
                plate(l, "torso", [(t, q, 34, 125), (t + .10, q - .022, 34, 125), (.90, .044, 38, 120)], col, 5, GOLD)
        with l.use(bone="knee", at=move(.122, -.072, .485) @ turn(x=90)): l.ball((.084, .092, .058), GOLD, 8, 3, 0)
    tabard(l, .130, .34, BLUE, GOLD)
    # winged greaves
    f = Part("feet", b, ("skin_feet",)); greaves(f, STEEL, STEEL, GOLD, .045, True)
    with f.use(both=True, mat="matte", bone="lowerleg", at=move(.190, .02, .24) @ turn(z=84)): wing(f, (.18, .14, .11), .028, 14, 66, (.006, -.020), GOLD, PALE)
    # great cape, and the sun that stands behind the king
    k = Part("back", b); cloak(k, [(1.485, .185, .155, .10), (1.36, .260, .215, .06), (1.00, .390, .275, .03), (.58, .510, .330, .02), (.13, .620, .430, .03)], lambda u, v: blend(BLUE, NAVY, .7 * v), .030, 13, .17); clasp(k, GOLD)
    with k.use(bone="halo", at=move(0, .43, 1.86)):
        with k.use(mat="glow"): k.sweep([(math.sin(math.tau * i / 28) * .46, 0, math.cos(math.tau * i / 28) * .46) for i in range(28)], .042, LIGHT, 4, 1, True)
        for i in range(7):
            with k.use(mat="glow", at=turn(y=-84 + 28 * i) @ move(0, 0, .47)): k.blade([(0, .085, .036), (.33 if i % 2 else .20, .001, .001)], shade(LIGHT, .82), LIGHT)
    with k.use(bone="cape", at=move(0, .305, .94) @ turn(x=-6, z=180)): k.slab(star(9, .25, .140, -90, 90), .014, GOLD, 0)
    # the sun blade
    m = Part("main", b)
    with m.use(at=m.hand(), bone="hand"):
        sword(m, 1.24, .080, WHITE, GOLD, BLUE)
        with m.use(mat="glow"): m.blade([(.10, .020, .044), (.80, .016, .036), (.98, .001, .02)], LIGHT, LIGHT)
        with m.use(mat="metal"):
            for s in (1, -1):
                with m.use(at=move(.05 * s, 0, .03) @ turn(y=40 * s)): feather(m, .24, .034, GOLD, PALE)
            m.slab(star(10, .075, .052), .06, GOLD, .008)
            with m.use(at=move(0, 0, -.175)): m.ball(.042, GOLD, 8, 4)
    # grand shield
    o = Part("off", b); handle(o, .16); big = [(0, .40), (.09, .345), (.24, .36), (.285, .20), (.265, -.02), (.17, -.30), (0, -.56)]; big += [(-x, z) for x, z in big[-2:0:-1]]
    with o.use(at=held(.16), bone="shield", mat="metal"):
        bowed(o, big, .030, GOLD); bowed(o, [(x * .90, z * .92) for x, z in big], .014, STEEL, .026); bowed(o, [(x * .70, z * .76) for x, z in big], .012, BLUE, .036, puff=.014)
        for s in (1, -1):
            for i, (L, q) in enumerate(((.31, 30), (.27, 54), (.22, 78))):
                with o.use(mat="matte", at=move(.04 * s, -.075, .02) @ turn(y=q * s) @ turn(x=-8)): feather(o, L, .042, WHITE, SNOW, .02 * s)
        with o.use(mat="matte"): bowed(o, star(12, .165, .095, long=.8), .016, GOLD, .066, rings=(1,))
        with o.use(mat="glow", at=move(0, -.080, 0) @ turn(x=90)): o.ball((.062, .062, .032), LIGHT, 10, 3, 0)
    return [h, c, a, l, f, k, m, o]

run("knight", {1: one, 2: two, 3: three})
