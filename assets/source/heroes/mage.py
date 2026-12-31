"""The mage: apprentice, wizard, archmage of the stars. Motif: star, crescent moon, orbit rings.
  Blender -b --factory-startup --python assets/source/heroes/mage.py [-- 2 picture.png [all [size]]]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

PLUM, MAUVE, SLATE = rgb("6d529e"), rgb("a994cc"), rgb("34479a")      # the apprentice's plain cloth
LILAC, VIOLET, DEEP, NIGHT, BRIGHT = rgb("9a7fd0"), rgb("6a45b0"), rgb("45298a"), rgb("2048b0"), rgb("8a5cf0")
GOLD, STRAW, WOOD, LEATHER, CREAM = rgb("ffc956"), rgb("d8b878"), rgb("8a5c38"), rgb("7a4c30"), rgb("fff4d8")
ARCANE, CYAN, FIRE = rgb("6a42d8"), rgb("2c9fd0"), rgb("dc6a1c")      # these glow, so they are darker than they look
NECK, THROAT = ((.100, 0, 1.505), (-.7, .25, 1)), ((0, 0, 1.582), (0, 0, 1))      # where collars end; where the robe ends
# ---------- plain cloth under the robe ----------
def tube(g, limb, rows, color, n=10):
    """Simple cloth round a limb, an outer face like that of `fit`; rows: (t, gap). Its ends turn in to the skin."""
    rows = [(rows[0][0], .002), *rows, (rows[-1][0], .002)]; m = len(rows)
    P = [g.body.on(limb, t, 360 * j / n, gap) for t, gap in rows for j in range(n)]
    turned = 1 if rows[1][0] < rows[-2][0] else -1
    g.solid(P, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::turned] for i in range(m - 1) for j in range(n)], color, 60, keep=True)
def trousers(g, color):
    tube(g, "torso", [(.765, .014), (.84, .010), (.905, .008)], color, 10)
    with g.use(both=True): tube(g, "leg", [(.105, .008), (.22, .012), (.40, .020), (.475, .020), (.55, .020), (.67, .018), (.79, .010)], color, 9)
def robe(g, color, co=None, no=None):
    """The robe's body and neck; (co, no) is the cut of a mantle, under which there is no robe."""
    low = [((0, 0, .885), (0, 0, -1)), ((.27, 0, 1.42), (1, 0, 0))]
    if not co: g.fit([*low, THROAT], color, .022, keep=.02); return
    no = V(no).normalized(); g.fit([*low, (V(co) - no * .035, -no)], color, .022, keep=.02); tube(g, "torso", [(1.44, .020), (1.51, .020), (1.578, .020)], color, 12)
def glove(p): return .022 - .010 * ease(.80, .86, p.x)

# ---------- shapes the mage keeps using ----------
def star(r, n=5, inner=.45, long=1.0):
    """Outline of a star; long stretches the points up and down."""
    q = [(r * (1 if i % 2 == 0 else inner), math.pi / 2 + math.pi * i / n) for i in range(2 * n)]
    return [(math.cos(a) * w, math.sin(a) * w * (long if i % n == 0 and n % 2 == 0 else 1)) for i, (w, a) in enumerate(q)]
def moon(r, off=.38, inner=.80, n=12):
    """Outline of a crescent, horns up; off and inner place the bite, as parts of r."""
    a = math.acos((1 + off * off - inner * inner) / (2 * off)); b = math.acos((off * off + inner * inner - 1) / (2 * off * inner)); up = math.pi / 2
    out = [(math.cos(t) * r, math.sin(t) * r) for t in (up + a + (math.tau - 2 * a) * i / n for i in range(n + 1))]
    bite = [(math.cos(t) * r * inner, (off + math.sin(t) * inner) * r) for t in (up + math.pi - b + 2 * b * i / n for i in range(n + 1))]
    q = [up + (math.pi - b) * -1 - (math.tau - 2 * (math.pi - b)) * i / n for i in range(1, n)]
    return out + [(math.cos(t) * r * inner, (off + math.sin(t) * inner) * r) for t in q]
def lean(x, y=.022): return move(0, y, 2.0) @ turn(x=x) @ move(0, 0, -2.0)      # a hat tipped back on the head
def curl(rows, side):
    """Hat tip: rows of (how far it hangs over, height), turned `side` degrees from straight back."""
    a = math.radians(side); return [(math.sin(a) * d, math.cos(a) * d, z) for d, z in rows]
def real(p):
    """Where to draw a point that must end up at p, though `make` enlarges all that is near the head."""
    z, k = p.z, 1.0
    for _ in range(8): k = grown(V((1, 0, z))).x; z = 1.60 + (p.z - 1.60) / k if p.z > 1.60 else p.z
    return V((p.x / k, p.y / k, z))
def ring(g, r, w, color, sides, tube=3): g.sweep([(math.cos(math.tau * i / sides) * r, math.sin(math.tau * i / sides) * r, 0) for i in range(sides)], w, color, tube, 1, True)
def border(g, co, no, r, color, gap, top, n=5):
    """A cord along the edge that `fit` cut with the plane (co, no) from the breast up to the height `top`, and the same behind."""
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in g.body.P]; [bm.faces.new([vs[i] for i in f]) for f in g.body.F]; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.normal_update()
    tree = clay_tree([v.co for v in bm.verts]); bm.verts.ensure_lookup_table(); N = [v.normal.copy() for v in bm.verts]
    cut = [v.co.copy() for v in bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)["geom_cut"] if isinstance(v, bmesh.types.BMVert) and v.co.x > -.001]; bm.free()
    for side in (-1, 1):
        edge = sorted((p + N[tree.find(p)[1]] * gap for p in cut if p.y * side > 0 and p.z < top), key=lambda p: p.z); L = [0.0]
        for a, b in zip(edge, edge[1:]): L.append(L[-1] + (b - a).length)
        path = [edge[min(range(len(edge)), key=lambda j: abs(L[j] - L[-1] * i / n))] for i in range(n + 1)]; path[0].x = 0
        with g.use(both=True): g.sweep(path, r, color, 4, 1)
def sleeve(g, x1, wide, color, edge):
    """A bell sleeve, both sides: close along the top of the arm, hanging open behind and below it."""
    def f(u, v, more=0.0):
        a, t = math.tau * u, v ** 1.6; c, q = math.cos(a), math.sin(a); r = lerp(.106, .092, min(1, v * 2)) + more
        return (lerp(.25, x1, v) + wide * .45 * t * max(0, c), c * (r + wide * .5 * t) + wide * .5 * t, 1.42 + q * (r + wide * .15 * t) - wide * .15 * t)
    with g.use(both=True): g.sheet(f, 9, 4, color, .014); g.sheet(lambda u, v: f(u, lerp(.93, 1.0, v), .006), 9, 1, edge, .018)
def bell(top, hem, wide, deep=.012, folds=180 / 20.625, waist=(.196, .170)):
    """The shape all layers of one robe skirt share: (angle, height, how far outside) -> point. wide: half width and half depth at the hem."""
    def f(q, z, out=0.0):
        q, d = math.radians(q), top - z; t = max(0.0, d / (top - hem)) ** .6; w = 1 + math.cos((q - math.pi) * folds) * deep / .2 * t + (.045 + .13 * math.sin(2 * q) ** 2) * ease(.03, .06, d) * (1 - t); o = out * (.4 + .6 * ease(0, .2, d))
        return (math.sin(q) * (lerp(waist[0], wide[0], t) * w + o), -math.cos(q) * (lerp(waist[1], wide[1], t) * w + o) + .025 * min(1, 14 * d), z)
    return f
def skirt(g, shape, a, b, zs, color, trim, mat, out=0.0):
    """One layer from angle a to b (0 is forward) with a row of points at each height; the last row is its trim, so that both bend alike."""
    nu, n = round((b - a) / 20.625), len(zs) - 1; f = lambda u, j: shape(lerp(a, b, u), zs[round(j)], out)
    with g.use(bone="robe"): g.sheet(lambda u, v: f(u, v * (n - 1)), nu, n - 1, color, .012)
    with g.use(mat=mat, bone="robe"): g.sheet(lambda u, v: f(u, n - 1 + v), nu, 1, trim, .020)
def brim(g, r0, r1, z, color, under, wave, edge=None, n=16):
    """Hat brim, shorter in front of the face; wave(angle) lifts its rim (angle 0 is forward)."""
    def f(u, v, low=0.0): a = math.tau * u; r = lerp(r0, r1 * (.92 - .08 * math.cos(a)), v); return (math.sin(a) * r, -math.cos(a) * r, z + wave(a) * v ** 1.6 - low)
    g.sheet(f, n, 2, color, .014); g.sheet(lambda u, v: f(u, lerp(0, .97, v), .013), n, 2, under, .008)
    if edge:
        with g.use(mat="metal"): g.sweep([f(i / n, 1) for i in range(n)], edge, GOLD, 4, 1, True)
def shoe(g, color, sole, toe=0.0, tall=.10):
    """Shoe on the foot joint, sole on the ground; toe: how far its tip curls up."""
    rows = [(.100, .030, .012, .060), (.075, .060, .004, tall), (.01, .070, .004, tall + .01), (-.06, .080, .004, .100), (-.13, .080, .004, .082), (-.19, .055, .004 + toe * .15, .066 + toe * .2), (-.225, .022, .012 + toe * .6, .048 + toe * .7)]
    if toe: rows += [(-.25, .010, .035 + toe, .055 + toe)]
    P, C, F, n = [], [], [], 8
    for y, w, lo, hi in rows:
        for i in range(n): t = math.tau * (i + .5) / n; s = math.sin(t); P.append((.124 + math.cos(t) * w, y, (lo + hi) / 2 + math.copysign(abs(s) ** .7, s) * (hi - lo) / 2)); C.append(sole if s < -.5 else color)
    for i in range(len(rows) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    with g.use(both=True, bone="foot"): g.solid(P, F + [list(range(n)), [(len(rows) - 1) * n + j for j in range(n)]], C, 60)
def book(g, w, h, thick, cover, emblem):
    """Closed book standing in the XZ plane, spine at -X: two boards, the pages between them, golden corners."""
    with g.use(at=move(.002, 0, 0)): g.box((w + .010, thick - .032, h + .010), CREAM, 0)
    with g.use(at=move(-w / 2, 0, 0)): g.box((.022, thick, h), cover, .006)
    for y in (-1, 1):
        with g.use(at=move(0, y * (thick / 2 - .008), 0)): g.box((w, .016, h), cover, 0)
        with g.use(at=move(0, y * thick / 2, 0), mat="metal"):
            g.slab(emblem, .012, GOLD, 0)
            for z in (-1, 1): g.slab([(w / 2 + .004, z * (h / 2 + .004)), (w / 2 - .070, z * (h / 2 + .004)), (w / 2 + .004, z * (h / 2 - .070))], .014, GOLD, 0)

def cloak(g, top, w0, y0, w1, y1, hem, color, lining, low=None):
    """Stiff cape behind the shoulders, its folds deeper towards the hem. Returns pin(u, v): where to put something on its outside."""
    def f(u, v, more=0.0):
        s = 2 * u - 1; w = lerp(w0, w1, v ** .7)
        return V((s * w, lerp(y0, y1, v ** 1.5) + (1 - s * s) * .04 + .035 * math.cos(s * 11) * v - .07 * s * s * (1 - v) + more, lerp(top - .05 * s * s, hem + .07 * abs(s) ** 3, v)))
    N, at = 66, lambda i, j: i * 6 + j; grid = [(i / 10, j / 5) for i in range(11) for j in range(6)]      # one closed cloth: outside, then the lining
    F = [q for i in range(10) for j in range(5) for a, b, c, d in [(at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j))] for q in ([a, b, c, d], [N + d, N + c, N + b, N + a])]
    rim = [at(i, 0) for i in range(11)] + [at(10, j) for j in range(1, 6)] + [at(i, 5) for i in range(9, -1, -1)] + [at(0, j) for j in range(4, 0, -1)]
    F += [[a, b, N + b, N + a] for a, b in zip(rim, rim[1:] + rim[:1])]
    g.solid([f(u, v, .006) for u, v in grid] + [f(u, v, -.008) for u, v in grid], F, [blend(color, low or color, ease(.35, 1, v)) for u, v in grid] + [lining] * N, 50)
    with g.use(mat="metal"): g.sweep([f(i / 8, .01) for i in range(9)], .016, GOLD, 5, 1)
    def pin(u, v, out=.014): a, b, c = f(u, v), f(u, v + .03), f(u + .03, v); return Matrix.Translation(a + V((0, out, 0))) @ turn(x=math.degrees(math.atan2(b.y - a.y, a.z - b.z)), z=math.degrees(math.atan2(c.y - a.y, c.x - a.x)))
    return pin

# ---------- class 1: apprentice ----------
def one(b):
    # Hat: soft, its tip fallen to one side
    hat = Part("head", b); hat.bone = "head"
    with hat.use(at=lean(-10)):
        brim(hat, .29, .47, 2.0, PLUM, shade(PLUM, .7), lambda a: .03 * math.cos(2 * a + .6) - .03)
        with hat.use(bone="plume"): hat.sweep([(0, 0, 1.996), (0, 0, 2.08), (0, .01, 2.19), (.02, .03, 2.31), (.07, .06, 2.42), (.15, .08, 2.49), (.23, .08, 2.47)], [.328, .332, .297, .195, .125, .075, .012], [PLUM, PLUM, MAUVE], 13, 2, up=(0, 1, 0))
        ring_at = [(math.sin(t) * .338, -math.cos(t) * .338, 2.04) for t in (math.tau * i / 18 for i in range(18))]; hat.sweep(ring_at, .022, STRAW, 3, 1, True)
        with hat.use(at=move(.12, -.332, 2.07) @ turn(z=20, y=12)): hat.slab(star(.055), .02, STRAW, 0, dome=.010)
    # Robe with a wide collar, rope belt, satchel
    c = Part("chest", b, ("under_chest", "skin_torso"))
    robe(c, PLUM)
    sleeve(c, .69, .05, PLUM, MAUVE)
    c.fit([((0, 0, 1.30), (.75, 0, -1)), NECK], MAUVE, .034, keep=.02)
    for z, r in ((.945, .015), (.918, .015)): c.trim("torso", [(z, a, .060) for a in range(0, 360, 24)], r, STRAW, 4, 1, True)
    with c.use(at=move(.05, -.184, .93)):
        c.ball(.026, STRAW, 6, 4); c.sweep([(0, 0, 0), (-.02, -.015, -.08), (-.015, -.02, -.17)], [.011, .011, .017], STRAW, 4, 1); c.sweep([(0, 0, 0), (.03, -.012, -.07), (.035, -.018, -.13)], [.011, .011, .017], STRAW, 4, 1)
    c.sweep([(-.10, .05, 1.46), (-.11, -.04, 1.46), tuple(b.on("torso", 1.36, -32, .046)), tuple(b.on("torso", 1.2, 5, .04)), tuple(b.on("torso", 1.04, 45, .04)), (.21, -.03, .92), (.21, .06, .92), tuple(b.on("torso", 1.04, 135, .04)), tuple(b.on("torso", 1.2, 180, .04)), tuple(b.on("torso", 1.36, 212, .046))], .024, LEATHER, 3, 2, True, .4)
    with c.use(at=move(.262, .02, .83) @ turn(z=90, x=0), bone="hips"):
        c.box((.20, .075, .17), LEATHER, 0)
        with c.use(at=move(0, -.042, .035)): c.box((.21, .018, .11), shade(LEATHER, 1.2), 0)
        with c.use(at=move(0, -.054, -.01)): c.box((.03, .012, .04), STRAW, 0)
    # Short skirt of the robe over plain trousers
    l = Part("legs", b, ("under_legs", "skin_legs"))
    trousers(l, SLATE)
    skirt(l, bell(.948, .50, (.285, .235)), 15, 345, (.948, .885, .74, .545, .50), PLUM, MAUVE, "matte")
    # Shoes
    f = Part("feet", b, ("skin_feet",)); shoe(f, LEATHER, shade(LEATHER, .6))
    with f.use(both=True): f.wrap("leg", [(.07, .012), (.20, .024)], LEATHER, .014, 8); f.trim("leg", [(0.200, a, 0.034) for a in range(0, 360, 45)], .017, STRAW, 4, 1, True)
    # Staff: a crooked branch holding a small stone
    m = Part("main", b)
    with m.use(at=m.hand(), bone="hand"):
        m.sweep([(0, 0, -.72), (.008, .006, -.35), (0, 0, 0), (-.008, .004, .35), (.004, 0, .62), (-.04, 0, .74), (-.13, 0, .83), (-.13, 0, .97), (-.03, 0, 1.03), (.07, 0, .97)], [.022, .027, .028, .030, .036, .038, .034, .030, .025, .009], [shade(WOOD, .8), WOOD, WOOD], 5, 2)
        m.sweep([(0, 0, .60), (.06, 0, .70), (.085, 0, .80)], [.024, .018, .005], WOOD, 5, 2)
        with m.use(at=move(-.022, 0, .86)): m.gem(.080, .115, rgb("5cb8e8"), 6, .9)
        m.sweep([(0, 0, -.07), (0, 0, .07)], .033, STRAW, 6, 1)
    return [hat, c, l, f, m]

# ---------- class 2: wizard ----------
def two(b):
    # Grand hat: gold rim and band, moon in front, tip swept back with a star on it
    hat = Part("head", b); hat.bone = "head"
    with hat.use(at=lean(-11)):
        brim(hat, .29, .56, 2.0, DEEP, LILAC, lambda a: .055 * math.cos(2 * a) + .01, .012)
        with hat.use(bone="plume"): hat.sweep(curl([(0, 1.996), (0, 2.09), (.01, 2.21), (.03, 2.36), (.09, 2.45), (.20, 2.55), (.34, 2.56), (.42, 2.47)], 42), [.330, .334, .297, .195, .150, .112, .062, .008], [DEEP, DEEP, VIOLET, VIOLET], 13, 2, up=(1, 0, 0))
        with hat.use(mat="metal"):
            hat.lathe([(.335, 2.005), (.348, 2.005), (.348, 2.075), (.335, 2.075), (.335, 2.005)], GOLD, 16)
            with hat.use(at=move(0, -.360, 2.10) @ turn(x=-8)): hat.slab(moon(.085), .022, GOLD, .005)
            with hat.use(at=move(.285, .315, 2.41), bone="plume"): hat.slab(star(.055), .02, GOLD, 0, dome=.010)
        with hat.use(at=move(0, -.364, 2.125), mat="glow"): hat.gem(.026, .045, CYAN, 6, 1.0)
    # Robe with wide sleeves, a pointed mantle over the shoulders
    c = Part("chest", b, ("under_chest", "skin_torso")); cape = ((0, 0, 1.17), (1.3, 0, -1))
    robe(c, NIGHT, *cape)
    sleeve(c, .71, .14, NIGHT, GOLD)
    c.fit([cape, NECK], VIOLET, .040, keep=.02)
    with c.use(mat="metal"):
        border(c, *cape, .016, GOLD, .044, 1.46)
        c.trim("torso", [(.93, a, .060) for a in range(0, 360, 24)], .028, LEATHER, 4, 1, True, .9)
        with c.use(at=move(0, -.198, .93)): c.slab(star(.062, 8, .7), .02, GOLD, 0, dome=.010)
        with c.use(at=move(0, -.195, 1.40) @ turn(x=8)): c.slab(moon(.055), .018, GOLD, .004)
    with c.use(at=move(0, -.196, 1.418), mat="glow", bone="chest"): c.gem(.018, .03, CYAN, 6, 1.0)
    with c.use(both=True, bone="upperarm", at=move(.265, 0, 1.445) @ turn(y=-6)):
        c.ball((.145, .150, .125), DEEP, 10, 3, .0)
        with c.use(mat="metal"): c.sweep([(math.cos(math.tau * i / 10) * .148, math.sin(math.tau * i / 10) * .153, 0) for i in range(10)], .021, GOLD, 3, 1, True)
    # Two-layered robe skirt, open in front
    l = Part("legs", b, ("under_legs", "skin_legs"))
    trousers(l, shade(NIGHT, .8))
    shape = bell(.95, .30, (.315, .27))
    skirt(l, shape, 15, 345, (.95, .885, .74, .535, .33, .30), NIGHT, GOLD, "metal"); skirt(l, shape, 56.25, 303.75, (.95, .885, .74, .535, .50), VIOLET, GOLD, "metal", .035)
    # Boots, gloves
    f = Part("feet", b, ("skin_feet",)); shoe(f, DEEP, shade(DEEP, .6), .035)
    with f.use(both=True):
        f.wrap("leg", [(.07, .012), (.15, .018), (.30, .028)], DEEP, .014, 8)
        with f.use(mat="metal"): f.trim("leg", [(0.188, a, 0.034) for a in range(0, 360, 45)], .017, GOLD, 4, 1, True)
    h = Part("hands", b, ("skin_hands",)); h.fit([((.70, 0, 1.42), (-1, 0, 0))], DEEP, glove, keep=.02)
    with h.use(both=True, mat="metal"): h.trim("arm", [(.71, a, .030) for a in range(0, 360, 40)], .016, GOLD, 4, 1, True)
    # Cape with the moon on it
    k = Part("back", b); k.bone = "cape"; pin = cloak(k, 1.48, .25, .185, .54, .42, .28, DEEP, LILAC)
    with k.use(mat="metal"):
        with k.use(at=pin(.5, .32, .024)): k.slab(moon(.12), .03, GOLD, .004)
        with k.use(at=pin(.5, .27, .024)): k.slab(star(.045), .03, GOLD, 0, dome=.010)
    # Staff: a crystal in a golden moon
    m = Part("main", b)
    with m.use(at=m.hand(), bone="hand"):
        m.sweep([(0, 0, -.29), (0, 0, .74)], .021, WOOD, 6, 1); m.sweep([(0, 0, -.08), (0, 0, .08)], .027, DEEP, 6, 1)
        with m.use(mat="metal"):
            for z in (-.09, .09, .70): m.lathe([(.020, z - .016), (.034, z), (.020, z + .016)], GOLD, 6)
            with m.use(at=move(0, 0, -.29)): m.gem(.028, .06, GOLD, 6, 1.5)
            with m.use(at=move(0, 0, .95)): m.slab(moon(.25, .36, .80), .054, GOLD, .010)
        with m.use(at=move(0, 0, 1.01), mat="glow"): m.gem(.082, .19, CYAN, 6, .9)
    # Spellbook held by the spine
    o = Part("off", b)
    with o.use(at=o.hand("left") @ move(0, .14, .02) @ turn(z=90)): book(o, .28, .34, .10, VIOLET, [(x + .02, z) for x, z in moon(.075)])
    return [hat, c, l, f, h, k, m, o]

# ---------- class 3: archmage of the stars ----------
def three(b):
    # Hat with a crown of golden points, a ring with planets turning round it
    hat = Part("head", b); hat.bone = "head"
    with hat.use(at=lean(-12)):
        brim(hat, .29, .58, 2.0, NIGHT, VIOLET, lambda a: .10 * math.cos(2 * a) + .03, .015, 20)
        with hat.use(bone="plume"): hat.sweep(curl([(0, 1.996), (0, 2.09), (.01, 2.22), (.02, 2.42), (.09, 2.56), (.23, 2.70), (.38, 2.73), (.49, 2.64), (.51, 2.54)], 42), [.330, .336, .300, .205, .158, .112, .072, .040, .008], [NIGHT, NIGHT, DEEP, VIOLET, ARCANE], 14, 2, up=(1, 0, 0))
        with hat.use(mat="metal"):
            hat.lathe([(.335, 2.005), (.350, 2.005), (.350, 2.07), (.335, 2.07), (.335, 2.005)], GOLD, 20)
            for a in range(0, 360, 45):
                big = a == 0
                with hat.use(at=turn(z=a) @ move(0, -.344, 2.06) @ turn(x=-6 if big else -10)): hat.slab([(-.055, 0), (-.03, .07), (0, .23 if big else .15), (.03, .07), (.055, 0)], .014, GOLD, 0, dome=.012)
        with hat.use(at=move(0, -.366, 2.12), mat="glow"): hat.gem(.034, .07, CYAN, 6, .9)
        with hat.use(at=move(0, .05, 2.42) @ turn(x=14, y=-12)):
            with hat.use(mat="metal"): ring(hat, .44, .024, GOLD, 22, 4)
            for a, r, col, mat in ((200, .078, FIRE, "glow"), (330, .064, CYAN, "glow"), (80, .080, LILAC, "matte")):
                with hat.use(at=move(math.cos(math.radians(a)) * .44, math.sin(math.radians(a)) * .44, 0), mat=mat): hat.ball(r, col, 9, 6)
    # Robe, golden mantle, high collar, shoulder plates
    c = Part("chest", b, ("under_chest", "skin_torso")); cape = ((0, 0, 1.13), (1.0, 0, -1))
    robe(c, NIGHT, *cape)
    sleeve(c, .71, .20, NIGHT, GOLD)
    c.fit([cape, NECK], VIOLET, .045, keep=.02)
    with c.use(mat="metal"):
        border(c, *cape, .022, GOLD, .056, 1.46, 7)
        c.wrap("torso", [(.895, .062), (.93, .068), (.96, .058)], GOLD, .018, 14)
        with c.use(at=move(0, -.205, 1.33) @ turn(x=6), bone="chest"): c.slab(star(.10, 4, .32, 1.35), .024, GOLD, 0, dome=.010)
        with c.use(at=move(0, -.215, .93)): c.slab(moon(.075), .022, GOLD, .005)
    with c.use(at=move(0, -.218, 1.33), mat="glow", bone="chest"): c.gem(.030, .05, CYAN, 6, 1.0)
    def collar(u, v, more=0.0): a = math.radians(lerp(62, 298, u)); s = abs(2 * u - 1); r = lerp(.125, .36, v ** .8) + more; return (math.sin(a) * r, .02 - math.cos(a) * r * .9, lerp(1.46, 1.70 + .12 * s ** 3, v))
    with c.use(bone="chest"):
        c.sheet(collar, 12, 2, VIOLET, .014); c.sheet(lambda u, v: collar(u, v, .012), 12, 2, NIGHT, .010)
        with c.use(mat="metal"): c.sweep([collar(i / 12, 1) for i in range(13)], .013, GOLD, 4, 1)
    with c.use(both=True, bone="upperarm", at=move(.265, 0, 1.45) @ turn(y=-14)):
        with c.use(mat="metal"):
            c.ball((.165, .165, .13), GOLD, 12, 3, -.12); c.ball((.150, .150, .158), NIGHT, 12, 4, .0)
            with c.use(at=move(.02, 0, .15) @ turn(y=20)): c.slab(moon(.15, .42, .84, 9), .034, GOLD, .008)
        with c.use(at=move(.04, 0, .20) @ turn(y=20), mat="glow"): c.gem(.036, .085, ARCANE, 6, .8)
    # Three layers of robe: short violet, long night blue, and a golden-edged panel in front
    l = Part("legs", b, ("under_legs", "skin_legs"))
    trousers(l, DEEP)
    shape = bell(.95, .15, (.36, .315), .014)
    skirt(l, shape, 15, 345, (.95, .885, .74, .50, .32, .18, .15), NIGHT, GOLD, "metal"); skirt(l, shape, 56.25, 303.75, (.95, .885, .74, .50, .46), VIOLET, GOLD, "metal", .038)
    def panel(u, v): s = 2 * u - 1; return (s * .07, -lerp(.165, .30, v ** .8) + .02 * s * s, lerp(.95, .30 + .08 * abs(s), v))
    with l.use(bone="apron"): l.sheet(panel, 2, 6, BRIGHT, .014)
    with l.use(mat="metal", bone="apron"): l.sweep([panel(0, i / 6) for i in range(1, 7)] + [panel(.5, 1)] + [panel(1, i / 6) for i in range(6, 0, -1)], .010, GOLD, 4, 1)
    # Boots, gloves
    f = Part("feet", b, ("skin_feet",)); shoe(f, NIGHT, GOLD, .06)
    with f.use(both=True):
        f.wrap("leg", [(.07, .012), (.15, .018), (.28, .026)], NIGHT, .014, 8)
        with f.use(mat="metal"): f.trim("leg", [(0.272, a, 0.040) for a in range(0, 360, 45)], .017, GOLD, 4, 1, True)
    h = Part("hands", b, ("skin_hands",)); h.fit([((.68, 0, 1.42), (-1, 0, 0))], DEEP, glove, keep=.02)
    with h.use(both=True, mat="metal"): h.wrap("arm", [(.67, .024), (.70, .028), (.76, .022)], GOLD, .012, 10)
    # Starry cape, a great moon behind the shoulders and crystals floating out from it like wings
    k = Part("back", b); k.bone = "cape"; pin = cloak(k, 1.48, .27, .18, .47, .54, .09, NIGHT, VIOLET, ARCANE)
    with k.use(mat="metal"):
        for u, v, r in ((.5, .56, .080), (.25, .50, .035), (.72, .42, .04), (.33, .70, .045), (.70, .68, .035), (.18, .82, .04), (.52, .84, .04), (.84, .84, .045)):
            with k.use(at=pin(u, v)): k.slab(star(r, 4, .35), .014, GOLD, 0, dome=.010)
    with k.use(at=move(0, .38, 1.78), mat="metal", bone="float"): k.slab(moon(.80, .22, .88, 24), .045, GOLD, .012)
    with k.use(at=move(0, .38, 1.78), bone="float"): k.slab(moon(.768, .229, .955, 20), .056, DEEP, 0)
    with k.use(both=True, mat="glow", bone="float"):
        for a, s in ((52, .8), (80, 1.0), (108, .85)):
            with k.use(at=move(0, .40, 1.78) @ turn(y=a) @ move(0, 0, .97)): k.gem(.062 * s, .27 * s, ARCANE, 6, .45)
    k.P = [real(p) for p in k.P]
    # Staff: a small sun in a golden moon
    m = Part("main", b)
    with m.use(at=m.hand(), bone="hand"):
        m.sweep([(0, 0, -.24), (0, 0, .70)], .021, NIGHT, 8, 1)
        with m.use(mat="metal"):
            for z in (-.10, .10, .40, .68): m.lathe([(.021, z - .02), (.038, z), (.021, z + .02)], GOLD, 8)
            with m.use(at=move(0, 0, .98)): m.slab(moon(.30, .30, .78, 14), .066, GOLD, .014)
        with m.use(mat="glow"):
            with m.use(at=move(0, 0, 1.05)): m.ball(.135, FIRE, 14, 8)
            with m.use(at=move(0, 0, -.255) @ turn(x=180)): m.gem(.036, .14, ARCANE, 6, .3)
    # Open book of stars, floating before the hand
    o = Part("off", b)
    with o.use(at=o.hand("left") @ move(0, .05, .19) @ turn(z=180), bone="hand"):
        for s in (-1, 1):
            with o.use(at=turn(z=s * 18) @ move(s * .125, 0, 0)):
                o.box((.25, .018, .33), DEEP, .005)
                with o.use(at=move(0, .024, 0)): o.box((.225, .034, .295), CREAM, .008)
                with o.use(at=move(.01 * s, -.012, 0), mat="metal"): o.slab(moon(.08) if s > 0 else star(.075, 4, .35), .014, GOLD, .003)
                with o.use(at=move(0, .044, 0), mat="glow"): o.slab(star(.07, 4, .35), .010, ARCANE, 0, dome=.010)
                with o.use(mat="metal"):
                    for z in (-.15, .15):
                        with o.use(at=move(s * .108, 0, z)): o.box((.05, .030, .05), GOLD, .004)
        with o.use(at=move(0, .15, 0), mat="glow"): o.gem(.035, .08, CYAN, 6, .9)
    return [hat, c, l, f, h, k, m, o]

run("mage", {1: one, 2: two, 3: three})
