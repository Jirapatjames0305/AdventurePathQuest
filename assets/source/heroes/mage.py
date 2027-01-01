"""The mage: apprentice, wizard, archmage of the stars. Motif: star, crescent moon, orbit rings.
  Blender -b --factory-startup --python assets/source/heroes/mage.py [-- 2 picture.png [all [size]]]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

PLUM, MAUVE, SLATE, LINEN = rgb("7452a8"), rgb("b09ad4"), rgb("3a4a92"), rgb("eadcc0")      # the apprentice's plain cloth
LILAC, VIOLET, DEEP, NIGHT, BRIGHT, MIDNIGHT = rgb("a78be0"), rgb("7048bc"), rgb("452a8c"), rgb("2450b8"), rgb("8a5cf0"), rgb("1b2f86")
GOLD, STRAW, WOOD, LEATHER, CREAM, SILVER = rgb("ffb557"), rgb("d8b878"), rgb("8a5c38"), rgb("7a4c30"), rgb("fff4d8"), rgb("c8d4f0")
ARCANE, CYAN, FIRE = rgb("6a42d8"), rgb("2c9fd0"), rgb("dc6a1c")      # these glow, so they are darker than they look
PALE = rgb("a8c0e8")      # and this is the light of far stars
NECK, THROAT = ((.100, 0, 1.505), (-.7, .25, 1)), ((0, 0, 1.582), (0, 0, 1))      # where collars end; where the robe ends
FOLDS = 180 / 20.625      # folds of a skirt, one in every 41 degrees
def fade(low, high, a, b): return lambda p: blend(low, high, ease(a, b, p.z))      # colour of `fit`: darker towards the hem
# ---------- plain cloth under the robe ----------
def tube(g, limb, rows, color, n=10):
    """Simple cloth round a limb, an outer face like that of `fit`; rows: (t, gap). Its ends turn in to the skin."""
    rows = [(rows[0][0], .002), *rows, (rows[-1][0], .002)]; m = len(rows)
    P = [g.body.on(limb, t, 360 * j / n, gap) for t, gap in rows for j in range(n)]
    turned = (1 if rows[1][0] < rows[-2][0] else -1) * (-1 if limb == "arm" else 1)
    g.solid(P, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::turned] for i in range(m - 1) for j in range(n)], color, 60, keep=True)
def trousers(g, color):
    tube(g, "torso", [(.765, .014), (.84, .010), (.905, .008)], color, 10)
    with g.use(both=True): tube(g, "leg", [(.105, .008), (.22, .012), (.40, .020), (.475, .020), (.55, .020), (.67, .018), (.79, .010)], color, 9)
def robe(g, color, co=None, no=None):
    """The robe's body and neck; (co, no) is the cut of a mantle, under which there is no robe."""
    low = [((0, 0, .885), (0, 0, -1)), ((.27, 0, 1.42), (1, 0, 0))]
    if not co: g.fit([*low, THROAT], color, .022, keep=.02); return
    no = V(no).normalized(); g.fit([*low, (V(co) - no * .035, -no)], color, .022, keep=.02); tube(g, "torso", [(1.44, .020), (1.51, .020), (1.578, .020)], color(V((0, 0, 1.4))), 12)
def glove(p): return .022 - .010 * ease(.80, .86, p.x)

# ---------- needlework: things laid on cloth that is there already ----------
class Ground:
    """All that `g` holds so far. The methods look at it from outside and give (point, normal) of what they meet: the places for signs, threads and stitches."""
    def __init__(s, g, at=None): s.tree = BVHTree.FromPolygons([V(p) for p in g.P], g.F); s.m = at or Matrix.Identity(4)
    def see(s, o, d):
        o, d = s.m @ V(o), (s.m.to_3x3() @ V(d)).normalized(); p, n, *_ = s.tree.ray_cast(o, d); assert p, "nothing to sew on at %s" % o[:]
        return p, -n if n.dot(d) > 0 else n
    def round(s, a, z): a = math.radians(a); return s.see((math.sin(a), -math.cos(a), z), (-math.sin(a), math.cos(a), 0))      # round the upright axis, 0 is forward
    def front(s, x, z): return s.see((x, -1, z), (0, 1, 0))
    def back(s, x, z): return s.see((x, 1.4, z), (0, -1, 0))
    def arm(s, x, a): d = Body.way("arm", a); return s.see(V((x, 0, 1.42)) + d * .5, -d)
def flat(spot, lift=0.0, spin=0.0):
    """`at` for a sign on a (point, normal): its face, -Y, looks along the normal."""
    p, n = spot; z = V((0, 0, 1)) if abs(n.z) < .9 else V((0, 1, 0)); z = (z - n * z.dot(n)).normalized(); x = (-n).cross(z); m = Matrix((x, -n, z)).transposed().to_4x4(); m.translation = p + n * lift; return m @ turn(y=spin)
def sign(g, outline, high, color):
    """A small embroidered or riveted sign: outline of (x, z) points seen whole from its middle, which stands out by `high`."""
    n = len(outline); g.solid([(x, .004, z) for x, z in outline] + [(0, -high, 0)], [[i, (i + 1) % n, n] for i in range(n)] + [list(range(n))[::-1]], [shade(color, .88)] * n + [shade(color, 1.12)], 0)
def stars(g, spots, color, mat, n=4, inner=.36):
    """spots: ((point, normal), size)."""
    with g.use(mat=mat):
        for spot, r in spots:
            with g.use(at=flat(spot)): sign(g, star(r, n, inner), r * .22 + .004, color)
def thread(g, spots, r, color, closed=False): g.sweep([p + n * r * .9 for p, n in spots], r, color, 3, 1, closed)
def stitches(g, spots, color=STRAW, r=.0055):
    """One stitch from each even place to the next."""
    for a, b in zip(spots[::2], spots[1::2]): g.sweep([a[0] + a[1] * .002, b[0] + b[1] * .002], r, color, 3, 1)
def patched(g, see, a, b, c, d, color, seam=STRAW):
    """A patch between a..b across and c..d up, sewn on with big stitches."""
    at = lambda u, v: see(lerp(a, b, u), lerp(c, d, v))
    g.sheet(lambda u, v: at(u, v)[0] + at(u, v)[1] * .005, 3, 3, color, .010); edge = [(i / 5, .0) for i in range(6)], [(1, i / 5) for i in range(6)], [(i / 5, 1) for i in range(6)], [(0, i / 5) for i in range(6)]
    for side in edge: stitches(g, [(p + n * .009, n) for p, n in (at(lerp(.10, .90, u), lerp(.10, .90, v)) for u, v in side)], seam)
SKY = {"dipper": ([(-1, .42), (-.62, .52), (-.32, .30), (0, .12), (.10, -.36), (.62, -.40), (.72, .10)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]),
       "queen": ([(-1, .35), (-.5, -.35), (0, .18), (.5, -.40), (1, .30)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
       "swan": ([(0, 1), (0, .35), (0, -.9), (-.45, .22), (-.95, -.12), (.45, .25), (.95, .05)], [(0, 1), (1, 2), (1, 3), (3, 4), (1, 5), (5, 6)]),
       "hunter": ([(-.42, .80), (.40, .72), (-.24, .10), (0, 0), (.24, -.10), (-.36, -.80), (.44, -.72), (0, 1.06)], [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 7), (7, 1), (0, 1)])}
def constellation(g, name, see, x, y, w, h, r=.020, line=GOLD, light=PALE):
    """One of the SKY, its middle at (x, y) of what `see` takes, w and h its half sizes: golden thread between stars that shine."""
    P, L = SKY[name]; at = lambda q: see(x + q[0] * w, y + q[1] * h)
    with g.use(mat="metal"):
        for i, j in L: thread(g, [at((lerp(P[i][0], P[j][0], t), lerp(P[i][1], P[j][1], t))) for t in (0, .5, 1)], .0045, line)
    stars(g, [(at(q), r * (1.25 if i % 3 == 0 else .9)) for i, q in enumerate(P)], light, "glow")
def rope(g, path, r, color, closed=False, turns=.9):
    """Two strands laid round each other along a path; turns: per ten radii of length."""
    n = len(path); path = [V(p) for p in path]; A, B, L, last = [], [], 0.0, None
    for i, p in enumerate(path):
        d = (path[(i + 1) % n if closed else min(i + 1, n - 1)] - path[(i - 1) % n if closed else max(i - 1, 0)]).normalized(); u = V((0, 0, 1)) if last is None and abs(d.z) < .9 else last or V((0, 1, 0)); u = (u - d * u.dot(d)).normalized(); last = u; w = d.cross(u); L += (p - path[i - 1]).length if i else 0
        t = math.tau * L * turns / (10 * r); e = (w * math.cos(t) + u * math.sin(t)) * r * .55; A.append(p + e); B.append(p - e)
    g.sweep(A, r * .66, color, 3, 1, closed); g.sweep(B, r * .66, shade(color, .84), 3, 1, closed)

# ---------- shapes the mage keeps using ----------
def star(r, n=5, inner=.45, long=1.0):
    """Outline of a star; long stretches the points up and down."""
    q = [(r * (1 if i % 2 == 0 else inner), math.pi / 2 + math.pi * i / n) for i in range(2 * n)]
    return [(math.cos(a) * w, math.sin(a) * w * (long if i % n == 0 and n % 2 == 0 else 1)) for i, (w, a) in enumerate(q)]
def moon(r, off=.38, inner=.80, n=12):
    """Outline of a crescent, horns up; off and inner place the bite, as parts of r."""
    a = math.acos((1 + off * off - inner * inner) / (2 * off)); b = math.acos((off * off + inner * inner - 1) / (2 * off * inner)); up = math.pi / 2
    out = [(math.cos(t) * r, math.sin(t) * r) for t in (up + a + (math.tau - 2 * a) * i / n for i in range(n + 1))]
    q = [up + (math.pi - b) * -1 - (math.tau - 2 * (math.pi - b)) * i / n for i in range(1, n)]
    return out + [(math.cos(t) * r * inner, (off + math.sin(t) * inner) * r) for t in q]
def disc(r, n=8): return [(math.cos(math.tau * i / n) * r, math.sin(math.tau * i / n) * r) for i in range(n)]
def lean(x, y=.022): return move(0, y, 2.0) @ turn(x=x) @ move(0, 0, -2.0)      # a hat tipped back on the head
def curl(rows, side):
    """Hat tip: rows of (how far it hangs over, height), turned `side` degrees from straight back."""
    a = math.radians(side); return [(math.sin(a) * d, math.cos(a) * d, z) for d, z in rows]
def real(p):
    """Where to draw a point that must end up at p, though `make` enlarges all that is near the head."""
    z, k = p.z, 1.0
    for _ in range(8): k = lerp(1, 1.16, ease(1.50, 1.62, z)); z = 1.60 + (p.z - 1.60) / k if p.z > 1.60 else p.z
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
def veil(g, f, nu, nv, color, way=1, smooth=50):
    """One face of cloth, as `sheet` but without a back: for skirts and brims, whose rims are covered. way: -1 when it faces inside out."""
    P = [f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; m = nv + 1
    g.solid(P, [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1][::way] for i in range(nu) for j in range(nv)], [color(i / nu, j / nv) if callable(color) else color for i in range(nu + 1) for j in range(nv + 1)], smooth, keep=True)
def sleeve(g, x1, wide, color, edge, lining, mat="cloth"):
    """A bell sleeve, both sides: close along the top of the arm, hanging open behind and below it. Returns the place of (u, v) on it."""
    def f(u, v, more=0.0):
        a, t = math.tau * u, v ** 1.6; c, q = math.cos(a), math.sin(a); r = lerp(.106, .092, min(1, v * 2)) + more + .006 * math.cos(6 * a) * t
        return (lerp(.25, x1, v) + wide * .45 * t * max(0, c), c * (r + wide * .5 * t) + wide * .5 * t, 1.42 + q * (r + wide * .15 * t) - wide * .15 * t)
    with g.use(both=True):
        veil(g, f, 12, 4, lambda u, v: shade(blend(color, shade(color, .74), v), 1.04 + .08 * math.cos(6 * math.tau * u) * v)); veil(g, lambda u, v: f(u, lerp(.80, .99, v), -.014), 12, 1, lining, -1)
        with g.use(mat=mat): g.sheet(lambda u, v: f(u, lerp(.92, 1.0, v), .006), 12, 1, edge, .018)
    return f
def bell(top, hem, wide, deep=.012, waist=(.196, .170)):
    """The shape all layers of one robe skirt share: (angle, height, how far outside) -> point. wide: half width and half depth at the hem."""
    def f(q, z, out=0.0):
        q, d = math.radians(q), top - z; t = max(0.0, d / (top - hem)) ** .6; w = 1 + math.cos((q - math.pi) * FOLDS) * deep / .2 * t + (.045 + .13 * math.sin(2 * q) ** 2) * ease(.03, .06, d) * (1 - t); o = out * (.4 + .6 * ease(0, .2, d))
        return (math.sin(q) * (lerp(waist[0], wide[0], t) * w + o), -math.cos(q) * (lerp(waist[1], wide[1], t) * w + o) + .025 * min(1, 14 * d), z)
    return f
def about(shape, z, n=1):
    """The angles, seen from the upright axis, of a skirt's points at height z, without its open edges: every n-th."""
    P = [shape(15.8 if i == 0 else 344.2 if i == 32 else 15 + 10.3125 * i, z) for i in range(33)]; return [math.degrees(math.atan2(p[0], -p[1])) % 360 for p in P][::n]
def skirt(g, shape, a, b, zs, color, low, trim, mat, out=0.0, cord=None):
    """One layer from angle a to b (0 is forward) with a row of points at each height, from `color` to `low`, darker in its folds; the last row is its trim, so that both bend alike. cord: colour of the piping down its open edges."""
    nu, n = round((b - a) / 10.3125), len(zs) - 1; f = lambda u, j: shape(lerp(a, b, u), zs[round(j)], out)
    def paint(u, v): t = (zs[0] - zs[round(v * (n - 1))]) / (zs[0] - zs[-1]); return shade(blend(color, low, t), 1 + .17 * math.cos((math.radians(lerp(a, b, u)) - math.pi) * FOLDS) * min(1, t * 3))
    with g.use(bone="robe"):
        veil(g, lambda u, v: f(u, v * (n - 1)), nu, n - 1, paint, -1)
        with g.use(mat=mat): g.sheet(lambda u, v: f(u, n - 1 + v), nu, 1, trim, .020)
        if cord:
            with g.use(mat="metal"):
                for u in (0, 1): g.sweep([f(u, j) for j in range(1, n + 1)], .011, cord, 4, 1)
def brim(g, r0, r1, z, color, under, wave, edge=None, n=20):
    """Hat brim, short in front, where the head of the staff passes; wave(angle) lifts its rim (angle 0 is forward)."""
    def f(u, v, low=0.0): a = math.tau * u; r = lerp(r0, r1 * (.78 + .22 * ease(55, 115, math.degrees(min(a, math.tau - a)))), v); return (math.sin(a) * r, -math.cos(a) * r, z + wave(a) * v ** 1.6 - low)
    veil(g, lambda u, v: f(u, v, -.006), n, 3, lambda u, v: blend(shade(color, .72), shade(color, 1.1), v), -1); veil(g, lambda u, v: f(u, v, .010), n, 2, lambda u, v: shade(under, .7 + .3 * v))
    with g.use(mat="metal" if edge else g.mat): g.sweep([f(i / n, 1) for i in range(n)], edge or .012, GOLD if edge else shade(color, 1.15), 4, 1, True)
    return f
def shoe(g, color, sole, toe=0.0, tall=.10):
    """Shoe on the foot joint, sole on the ground; toe: how far its tip curls up."""
    rows = [(.100, .030, .012, .060), (.075, .060, .004, tall), (.01, .070, .004, tall + .01), (-.06, .080, .004, .100), (-.13, .080, .004, .082), (-.19, .055, .004 + toe * .15, .066 + toe * .2), (-.225, .022, .012 + toe * .6, .048 + toe * .7)]
    if toe: rows += [(-.25, .010, .035 + toe, .055 + toe)]
    P, C, F, n = [], [], [], 8
    for y, w, lo, hi in rows:
        for i in range(n): t = math.tau * (i + .5) / n; s = math.sin(t); P.append((.124 + math.cos(t) * w, y, (lo + hi) / 2 + math.copysign(abs(s) ** .7, s) * (hi - lo) / 2)); C.append(sole if s < -.5 else shade(color, .85 + .3 * max(0, s)))
    for i in range(len(rows) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    with g.use(both=True, bone="foot"): g.solid(P, F + [list(range(n)), [(len(rows) - 1) * n + j for j in range(n)]], C, 60)
def vial(g, liquid, s=1.0):
    """A little bottle, hung by its neck from the origin of `at`."""
    with g.use(mat="glow"): g.lathe([(.001, -.105 * s), (.026 * s, -.098 * s), (.031 * s, -.075 * s), (.028 * s, -.050 * s), (.011 * s, -.030 * s), (.011 * s, -.008 * s)], liquid, 7)
    with g.use(mat="wood"): g.lathe([(.015 * s, -.012 * s), (.015 * s, .014 * s)], STRAW, 6)
def scroll(g, r, long, ribbon):
    """Rolled paper along Z."""
    with g.use(mat="cloth"): g.lathe([(r * .45, -long / 2 + .006, LEATHER), (r, -long / 2, CREAM), (r * 1.04, 0, LINEN), (r, long / 2, CREAM), (r * .45, long / 2 - .006, LEATHER)], CREAM, 8); g.lathe([(r * 1.02, -.012), (r * 1.2, -.010), (r * 1.2, .010), (r * 1.02, .012), (r * 1.02, -.012)], ribbon, 8)
def book(g, w, h, thick, cover, emblem):
    """Closed book standing in the XZ plane, spine at -X: two boards, the pages between them, golden corners and clasps, ribs on the spine, a ribbon between the pages."""
    with g.use(mat="cloth"):
        for i, c in enumerate((shade(CREAM, .86), CREAM)):
            with g.use(at=move(-.003 * i, (i - .5) * (thick - .032) / 2, 0)): g.box((w + .010, (thick - .032) / 2, h - .024), c, 0)
        g.sweep([(.03, 0, -h / 2 + .02), (.035, .004, -h / 2 - .03), (.05, .010, -h / 2 - .085)], [.012, .012, .014], BRIGHT, 4, 2, flat=.35, up=(0, 1, 0))
    with g.use(at=move(-w / 2, 0, 0), mat="leather"):
        g.sweep([(0, 0, -h / 2), (0, 0, h / 2)], thick * .52, shade(cover, .8), 8, 1)
        with g.use(mat="metal"):
            for z in (-.30, 0, .30): g.lathe([(thick * .53, z * h - .010), (thick * .60, z * h), (thick * .53, z * h + .010), (thick * .53, z * h - .010)], GOLD, 8)
    for y in (-1, 1):
        with g.use(at=move(0, y * (thick / 2 - .008), 0), mat="leather"): g.box((w, .016, h), cover, .004)
        with g.use(at=move(0, y * thick / 2, 0), mat="metal"):
            g.slab(emblem, .014, GOLD, .003); g.sweep([(w * .36, 0, h * .38), (-w * .36, 0, h * .38), (-w * .36, 0, -h * .38), (w * .36, 0, -h * .38)], .005, GOLD, 3, 1, True)
            for z in (-1, 1): g.slab([(w / 2 + .004, z * (h / 2 + .004)), (w / 2 - .070, z * (h / 2 + .004)), (w / 2 + .004, z * (h / 2 - .070))], .014, GOLD, 0)
    with g.use(at=move(w / 2 + .006, 0, 0), mat="metal"):
        for z in (-.17, .17):
            with g.use(at=move(0, 0, z * h)): g.box((.012, thick + .006, .028), GOLD, .003)

def cloak(g, top, w0, y0, w1, y1, hem, paint, lining, points=0.0, nu=16, nv=7):
    """Stiff cape behind the shoulders, its folds deeper towards the hem; points: how far its hem is cut up between five tips. paint(u, v) -> colour of the outside. Returns the place of (u, v)."""
    def f(u, v, more=0.0):
        s = 2 * u - 1; w = lerp(w0, w1, v ** 1.15)
        return V((s * w, lerp(y0, y1, v ** 1.5) + (1 - s * s) * .04 + .035 * math.cos(s * 11) * v - .07 * s * s * (1 - v) + more, lerp(top - .05 * s * s, hem + .07 * abs(s) ** 3 + points * abs(math.sin(s * math.pi * 2.5)) ** 1.5, v)))
    m = nv + 1; N, at = (nu + 1) * m, lambda i, j: i * m + j; grid = [(i / nu, j / nv) for i in range(nu + 1) for j in range(m)]      # one closed cloth: outside, then the lining
    F = [q for i in range(nu) for j in range(nv) for a, b, c, d in [(at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j))] for q in ([a, b, c, d], [N + d, N + c, N + b, N + a])]
    rim = [at(i, 0) for i in range(nu + 1)] + [at(nu, j) for j in range(1, m)] + [at(i, nv) for i in range(nu - 1, -1, -1)] + [at(0, j) for j in range(nv - 1, 0, -1)]
    F += [[a, b, N + b, N + a] for a, b in zip(rim, rim[1:] + rim[:1])]; fold = lambda u, v: 1 + .16 * math.cos((2 * u - 1) * 11) * v
    g.solid([f(u, v, .006) for u, v in grid] + [f(u, v, -.008) for u, v in grid], F, [shade(paint(u, v), fold(u, v)) for u, v in grid] + [shade(lining, (1.05 - .3 * v) * (2 - fold(u, v))) for u, v in grid], 50)
    with g.use(mat="metal"):
        g.sweep([f(i / 10, .01) for i in range(11)], .017, GOLD, 5, 1); g.sweep([f(0, j / nv) for j in range(m)] + [f(i / nu, 1) for i in range(1, nu + 1)] + [f(1, j / nv) for j in range(nv - 1, -1, -1)], .010, GOLD, 4, 1)
        for u in (.02, .98):      # what holds it to the shoulders
            with g.use(at=move(*f(u, .0)) @ turn(x=-60)): g.slab(disc(.040, 8), .024, GOLD, .005); sign(g, star(.030, 4, .4), .026, SILVER)
    return f

# What the mage holds: the staff leans a little away from his face; its foot meets the ground in Idle_Staff
FOOT, AWAY = -.908, turn(x=4.0, y=-4.4)

# ---------- class 1: apprentice ----------
def one(b):
    # Hat: soft and creased, its tip fallen to one side, mended once
    tip = [(0, 0, 1.996, .328), (0, 0, 2.08, .334), (0, .005, 2.17, .300), (.005, .012, 2.235, .262), (.01, .02, 2.262, .268), (.03, .03, 2.35, .200), (.05, .04, 2.385, .206), (.085, .055, 2.46, .138), (.16, .07, 2.515, .108), (.25, .08, 2.50, .080), (.315, .08, 2.42, .052), (.34, .08, 2.33, .014)]
    hat = Part("head", b, ("hair_top",)); hat.bone, hat.mat = "head", "cloth"; L = lean(-10)
    with hat.use(at=L):
        f = brim(hat, .29, .50, 2.0, PLUM, shade(PLUM, .62), lambda a: .035 * math.cos(2 * a + .6) - .03 + .012 * math.cos(5 * a))
        with hat.use(bone="plume"): hat.sweep([q[:3] for q in tip], [q[3] for q in tip], [shade(PLUM, .85), PLUM, PLUM, blend(PLUM, MAUVE, .35), PLUM, blend(PLUM, MAUVE, .5), blend(PLUM, MAUVE, .4), MAUVE, MAUVE], 13, 2, up=(0, 1, 0))
        rope(hat, [(math.sin(t) * .345, -math.cos(t) * .345, 2.045) for t in (math.tau * i / 34 for i in range(34))], .024, STRAW, True)
        stitches(hat, [(V(f(i / 36, .90)) + V((0, 0, .008)), V((0, 0, 1))) for i in range(36)], MAUVE)
        with hat.use(at=move(.12, -.352, 2.075) @ turn(z=20, y=12), mat="metal"): hat.slab(star(.062), .022, GOLD, .004, dome=.012)
        with hat.use(at=move(.34, .08, 2.31), bone="plume"): hat.ball(.030, STRAW, 6, 4)
    with hat.use(bone="plume"): g = Ground(hat, L); patched(hat, g.round, -62, -28, 2.13, 2.27, SLATE)
    # Robe with a wide collar, rope belt, satchel
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    robe(c, fade(shade(PLUM, .72), shade(PLUM, 1.08), .92, 1.42)); g = Ground(c)
    thread(c, [g.front(0, z) for z in (.98, 1.06, 1.14, 1.22, 1.30)], .009, shade(PLUM, .5))
    for z in (1.02, 1.11, 1.20):      # wooden toggles
        thread(c, [g.front(x, z) for x in (-.045, 0, .045)], .007, STRAW)
        with c.use(at=flat(g.front(.012, z), .008), mat="wood"): c.sweep([(-.022, 0, 0), (0, -.004, 0), (.022, 0, 0)], [.006, .011, .006], WOOD, 5, 1)
    sleeve(c, .67, .07, PLUM, MAUVE, shade(PLUM, .55))
    with c.use(both=True): tube(c, "arm", [(.57, .008), (.66, .012), (.745, .014)], LINEN, 9)
    fold = ((0, 0, 1.30), (.75, 0, -1)); c.fit([fold, NECK], fade(shade(MAUVE, .85), shade(MAUVE, 1.08), 1.30, 1.45), .034, keep=.02)
    border(c, *fold, .010, shade(MAUVE, .72), .038, 1.46); g = Ground(c)
    with c.use(both=True): stitches(c, [g.front(x, 1.335 + .75 * x) for x in (.004, .022, .04, .058, .076, .094, .112, .130)], PLUM)
    with c.use(at=flat(g.front(0, 1.375), .010), mat="metal", bone="chest"): c.slab(star(.036), .016, GOLD, .003, dome=.008)
    rope(c, [sum((b.on("torso", .932, a + d, .050) for d in (-20, -10, 0, 10, 20)), V()) / 5 for a in range(0, 360, 10)], .025, STRAW, True, 1.3)
    with c.use(at=move(.05, -.190, .93)):
        c.ball(.030, STRAW, 8, 5)
        for path in ([(0, 0, 0), (-.02, -.015, -.08), (-.015, -.02, -.17)], [(0, 0, 0), (.03, -.012, -.07), (.035, -.018, -.13)]): c.sweep(path, .012, STRAW, 4, 1); x, y, z = path[-1]; c.sweep([(x, y, z + .01), (x, y, z - .015), (x, y, z - .055)], [.013, .018, .022], shade(STRAW, .85), 6, 1)
    strap = [(-.10, .05, 1.47), (-.11, -.04, 1.47), b.on("torso", 1.36, -32, .050), b.on("torso", 1.2, 5, .044), b.on("torso", 1.04, 45, .044), (.215, -.03, .95), (.225, .10, .93), b.on("torso", 1.04, 150, .046), b.on("torso", 1.2, 185, .046), b.on("torso", 1.36, 212, .050)]
    with c.use(mat="leather"): c.sweep([tuple(q) for q in strap], .026, LEATHER, 4, 2, True, .45)
    g = Ground(c)
    with c.use(at=flat(g.front(-.045, 1.255), .004, -38), mat="metal"): c.sweep([(-.030, 0, -.022), (.030, 0, -.022), (.030, 0, .022), (-.030, 0, .022)], .007, GOLD, 4, 1, True); c.sweep([(0, -.004, -.022), (0, -.004, .024)], .005, GOLD, 4, 1)
    with c.use(at=move(.165, .235, .835) @ turn(z=152), bone="hips"):      # behind the hand
        with c.use(mat="leather"):
            c.box((.21, .075, .17), LEATHER, .012); c.sheet(lambda u, v: (lerp(-.110, .110, u), -.046 - .010 * math.sin(v * 3.1), .092 - (.115 + .025 * math.sin(math.pi * u)) * v), 6, 3, shade(LEATHER, 1.25), .014)
            for x in (-.055, .055): c.box((.022, .10, .176), shade(LEATHER, .72), .003)
        stitches(c, [(V((lerp(-.095, .095, i / 13), -.056, -.012 - .022 * math.sin(math.pi * i / 13))), V((0, -1, 0))) for i in range(14)], STRAW)
        with c.use(at=move(0, -.062, -.022), mat="metal"): c.slab(star(.024), .012, GOLD, .002)
        with c.use(at=move(-.03, .01, .10) @ turn(y=62)): scroll(c, .026, .20, SLATE)
    with c.use(at=move(-.165, -.185, .885) @ turn(z=-42), bone="hips"): vial(c, CYAN)
    # Short skirt of the robe over plain trousers
    l = Part("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    trousers(l, SLATE)
    shape = bell(.948, .50, (.285, .235)); skirt(l, shape, 15, 345, (.948, .885, .75, .535, .50), PLUM, shade(PLUM, .72), MAUVE, "cloth"); g = Ground(l)
    with l.use(bone="robe"): stitches(l, [g.round(a, .552) for a in (q + d for q in about(shape, .552, 2)[:-1] for d in (3, 13))], MAUVE); patched(l, g.round, -52, -30, .60, .72, SLATE)
    # Soft shoes, linen wound round the shins
    f = Part("feet", b, ("skin_feet",)); f.mat = "leather"; shoe(f, LEATHER, shade(LEATHER, .5))
    with f.use(both=True):
        with f.use(mat="cloth"): f.wrap("leg", [(.13, .012), (.19, .020), (.24, .032), (.25, .022), (.31, .036), (.32, .020)], lambda i, u: shade(LINEN, .72 + .3 * i + .1 * math.sin(u * math.tau)), .008, 8)
        f.wrap("leg", [(.07, .012), (.135, .022)], LEATHER, .014, 8); f.wrap("leg", [(.178, .040), (.115, .034)], shade(LEATHER, 1.25), .014, 8)
        with f.use(mat="cloth"):
            for t0, t1 in ((.20, .30), (.30, .20)): f.trim("leg", [(lerp(t0, t1, i / 4), -40 + 28 * i, .050) for i in range(5)], .007, shade(LEATHER, .8), 3, 1)
        with f.use(bone="foot", mat="cloth"):
            for y, z in ((-.055, .106), (-.095, .098)): f.sweep([(.088, y, z - .006), (.124, y - .006, z + .003), (.160, y, z - .006)], .007, STRAW, 4, 1)
    # Staff: a crooked branch whose twigs hold a small stone
    m = Part("main", b); m.mat = "wood"; bark = [shade(WOOD, .62), shade(WOOD, .8), WOOD, WOOD, shade(WOOD, 1.1), WOOD]
    with m.use(at=m.hand() @ AWAY):
        m.sweep([(0, 0, FOOT), (.004, .004, -.80), (.012, .008, -.45), (0, 0, -.10), (0, 0, .10), (-.012, .006, .42), (.006, 0, .72), (-.004, 0, .90), (-.05, 0, 1.02), (-.135, 0, 1.12), (-.150, 0, 1.25), (-.085, 0, 1.37), (.015, 0, 1.385), (.075, 0, 1.31), (.060, 0, 1.245)], [.026, .034, .026, .025, .025, .030, .029, .042, .044, .040, .036, .032, .027, .020, .008], bark, 6, 2)
        m.sweep([(0, 0, .88), (.055, .0, 1.00), (.085, 0, 1.10), (.070, 0, 1.165)], [.032, .024, .016, .005], WOOD, 6, 2)
        for y in (-1, 1): m.sweep([(-.02, y * .012, .96), (-.02, y * .070, 1.06), (-.025, y * .060, 1.17)], [.022, .015, .005], WOOD, 5, 2)
        for z, x, y in ((-.55, .022, .010), (.36, -.026, -.012), (.62, .024, .012)): m.sweep([(0, 0, z - .03), (x, y, z), (x * 2.1, y * 2.1, z + .03)], [.022, .021, .011], shade(WOOD, .85), 6, 1)
        with m.use(at=move(-.028, 0, 1.165), mat="glow"): m.gem(.078, .150, CYAN, 7, .85)
        with m.use(mat="leather"): m.lathe([(.026, -.085), (.036, -.080), (.033, -.045), (.036, -.040), (.033, 0), (.036, .005), (.033, .045), (.036, .080), (.026, .085)], LEATHER, 8)
        with m.use(mat="cloth"):
            m.sweep([(math.cos(t) * .040, math.sin(t) * .040, .80 + .012 * t) for t in (i * .8 for i in range(17))], .010, STRAW, 3, 1); m.sweep([(-.10, 0, 1.36), (-.125, -.03, 1.30), (-.12, -.045, 1.20)], .006, STRAW, 4, 2)
        with m.use(at=move(-.12, -.045, 1.165), mat="metal"): m.slab(star(.038), .012, GOLD, .002, dome=.006)
        for x, z, a in ((.10, .705, 65), (.115, .655, 105)):
            with m.use(at=move(.045, .02, .66) @ turn(y=a), mat="cloth"): m.slab([(0, 0), (.020, .03), (.022, .06), (0, .105), (-.022, .06), (-.020, .03)], .008, rgb("7fae5a"), 0, dome=.006)
    return [hat, c, l, f, m]

# ---------- class 2: wizard ----------
def two(b):
    # Grand hat: gold rim, a sash with the moon in front, embroidered stars, a star hanging from its tip
    hat = Part("head", b, ("hair_top",)); hat.bone, hat.mat = "head", "cloth"; L = lean(-11)
    tip = curl([(0, 1.996), (0, 2.09), (.01, 2.20), (.018, 2.275), (.025, 2.30), (.04, 2.39), (.06, 2.42), (.11, 2.50), (.20, 2.565), (.32, 2.575), (.41, 2.49)], 42)
    with hat.use(at=L):
        brim(hat, .29, .56, 2.0, DEEP, LILAC, lambda a: .055 * math.cos(2 * a) + .01, .013)
        with hat.use(bone="plume"): hat.sweep(tip, [.330, .334, .300, .252, .258, .186, .190, .138, .100, .062, .012], [MIDNIGHT, DEEP, DEEP, VIOLET, VIOLET, VIOLET, VIOLET, LILAC], 13, 2, up=(1, 0, 0))
        hat.lathe([(.332, 2.004), (.350, 2.010), (.346, 2.050), (.350, 2.092), (.330, 2.098), (.332, 2.004)], VIOLET, 14)
        with hat.use(mat="metal"):
            for z in (2.016, 2.094): hat.lathe([(.346, z - .009), (.359, z), (.346, z + .009), (.346, z - .009)], GOLD, 14)
            with hat.use(at=move(0, -.368, 2.105) @ turn(x=-8)): hat.slab(moon(.098, n=9), .026, GOLD, .006); hat.slab([(x, z - .005) for x, z in disc(.112, 14)], .010, MIDNIGHT, 0)
            hat.sweep([(.274, .305, 2.49), (.285, .325, 2.42), (.29, .332, 2.36)], .006, GOLD, 4, 1)
            with hat.use(at=move(.29, .332, 2.31), bone="plume"): hat.slab(star(.062), .022, GOLD, .003, dome=.012)
        with hat.use(at=move(0, -.392, 2.128), mat="glow"): hat.gem(.028, .055, CYAN, 6, .9)
    with hat.use(bone="plume"): g = Ground(hat, L); stars(hat, [(g.round(a, z), q) for a, z, q in ((-38, 2.19, .034), (30, 2.24, .042), (-8, 2.31, .030), (75, 2.17, .030), (-85, 2.22, .038), (120, 2.24, .030), (-130, 2.18, .034), (165, 2.20, .040))], GOLD, "metal")
    # Robe with wide sleeves, a pointed mantle over the shoulders
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"; cape = ((0, 0, 1.17), (1.3, 0, -1))
    robe(c, fade(shade(MIDNIGHT, 1.1), NIGHT, .92, 1.3), *cape); g = Ground(c)
    c.sheet(lambda u, v: (lambda s: s[0] + s[1] * .008)(g.front(lerp(-.042, .042, u), lerp(1.16, .97, v))), 2, 4, VIOLET, .010)
    with c.use(both=True, mat="metal"): thread(c, [g.front(.046, z) for z in (.97, 1.03, 1.09, 1.15, 1.20)], .012, GOLD)
    with c.use(mat="metal"):
        for z in (1.02, 1.09):
            with c.use(at=flat(g.front(0, z), .016)): sign(c, disc(.017, 6), .014, GOLD)
    f = sleeve(c, .71, .15, NIGHT, GOLD, LILAC, "metal")
    with c.use(both=True):
        tube(c, "arm", [(.52, .010), (.62, .014), (.71, .014)], VIOLET, 10)
        with c.use(mat="metal"): c.sweep([f(i / 12, .80, .004) for i in range(12)], .008, GOLD, 3, 1, True)
    c.fit([cape, NECK], fade(shade(VIOLET, .82), shade(VIOLET, 1.1), 1.18, 1.44), .040, keep=.02); g = Ground(c)
    with c.use(mat="metal"):
        border(c, *cape, .016, GOLD, .044, 1.46); border(c, V(cape[0]) + V((0, 0, .055)), cape[1], .007, GOLD, .042, 1.44)
        with c.use(both=True): c.sweep([p + n * .012 for p, n in (g.front(x, z) for x, z in ((.045, 1.392), (.085, 1.375), (.125, 1.390), (.150, 1.425)))], .008, GOLD, 4, 1)
        with c.use(at=flat(g.front(0, 1.385), .008), bone="chest"): c.slab(disc(.056, 12), .012, MIDNIGHT, 0); c.slab(moon(.062, n=8), .026, GOLD, .005)
    with c.use(both=True): stars(c, [(g.front(.085, 1.315), .026), (g.back(.09, 1.35), .026), (g.back(.03, 1.29), .022)], GOLD, "metal")
    with c.use(at=flat(g.front(0, 1.397), .024), mat="glow", bone="chest"): c.gem(.021, .038, CYAN, 6, .9)
    def collar(u, v, more=0.0): a = math.radians(lerp(38, 322, u)); r = lerp(.118, .175, v) + more; return (math.sin(a) * r, .012 - math.cos(a) * r, lerp(1.485, 1.565 - .03 * abs(2 * u - 1) ** 2, v))
    c.sheet(collar, 12, 2, DEEP, .014)
    with c.use(mat="metal"): c.sweep([collar(i / 12, 1) for i in range(13)], .010, GOLD, 4, 1)
    # Two caps one over the other on each shoulder, a star on top
    with c.use(both=True, bone="upperarm", at=move(.265, 0, 1.445) @ turn(y=-6)):
        c.ball((.158, .158, .105), lambda h: shade(DEEP, .75 + .3 * h), 12, 2, -.15); c.ball((.128, .132, .148), lambda h: shade(VIOLET, .75 + .45 * h), 12, 3, .15)
        with c.use(mat="metal"):
            for rx, z, w in ((.160, -.014, .013), (.131, .026, .012)): c.sweep([(math.cos(math.tau * i / 12) * rx, math.sin(math.tau * i / 12) * rx, z) for i in range(12)], w, GOLD, 3, 1, True)
            with c.use(at=move(.055, 0, .134) @ turn(y=28) @ turn(x=-90)): c.slab(star(.052, 4, .4), .016, GOLD, .003, dome=.012)
    # A sash and belt; two potions, a scroll behind
    c.wrap("torso", [(.900, .040), (.940, .050), (.985, .038)], lambda i, u: shade(VIOLET, .75 + .35 * i), .012, 14)
    with c.use(mat="leather"): c.trim("torso", [(.932, a, .062) for a in range(0, 360, 20)], .026, LEATHER, 4, 1, True, .9)
    g = Ground(c)
    with c.use(at=flat(g.front(0, .935), .006), mat="metal"): c.slab(disc(.056, 8), .018, GOLD, .005); sign(c, star(.044, 8, .55), .030, SILVER)
    for a, q, s in ((-46, CYAN, 1.0), (50, FIRE, .9)):
        p, n = g.round(a, .925)
        with c.use(at=move(*(p + n * .024 + V((0, 0, -.028)))), bone="hips"): vial(c, q, s)
    with c.use(at=move(0, .255, .925) @ turn(y=80), bone="hips"): scroll(c, .034, .25, BRIGHT)
    # Two-layered robe skirt, open in front, stars sewn round it
    l = Part("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    trousers(l, shade(NIGHT, .75)); shape = bell(.95, .28, (.315, .27))
    skirt(l, shape, 15, 345, (.95, .885, .78, .64, .48, .325, .28), NIGHT, MIDNIGHT, GOLD, "metal", cord=GOLD); g = Ground(l)
    skirt(l, shape, 56.25, 303.75, (.95, .885, .78, .66, .535, .505), shade(VIOLET, 1.08), DEEP, GOLD, "metal", .035, GOLD); g2 = Ground(l)
    with l.use(bone="robe"):
        with l.use(mat="metal"): thread(l, [g.round(a, .375) for a in about(shape, .375)], .008, GOLD)
        stars(l, [(g.round(a, .435), .034 if i % 2 else .022) for i, a in enumerate(range(26, 340, 22))], GOLD, "metal"); stars(l, [(g2.round(a, .585), .030 if i % 2 else .018) for i, a in enumerate(range(65, 296, 19))], SILVER, "glow")
    # Boots, gloves
    f = Part("feet", b, ("skin_feet",)); f.mat = "leather"; boot = shade(DEEP, 1.1); shoe(f, boot, shade(DEEP, .5), .035)
    with f.use(both=True):
        f.wrap("leg", [(.07, .012), (.15, .018), (.31, .032)], boot, .014, 10); f.wrap("leg", [(.33, .032), (.255, .032)], VIOLET, .012, 10)
        g = Ground(f)
        with f.use(mat="metal"):
            for t, q in ((.330, .042), (.258, .044)): f.trim("leg", [(t, a, q) for a in range(0, 360, 36)], .012, GOLD, 3, 1, True)
            stars(f, [(g.front(.12, .295), .034)], GOLD, "metal", 5, .45); f.sweep([(.068, .02, .105), (.075, -.05, .112), (.124, -.075, .114), (.173, -.05, .112), (.180, .02, .105)], .012, GOLD, 4, 1)
    h = Part("hands", b, ("skin_hands",)); h.mat = "leather"; h.fit([((.70, 0, 1.42), (-1, 0, 0))], DEEP, glove, keep=.02); g = Ground(h)
    with h.use(both=True):
        h.wrap("arm", [(.665, .034), (.735, .024)], VIOLET, .012, 10)
        with h.use(mat="metal"):
            h.trim("arm", [(.668, a, .044) for a in range(0, 360, 36)], .012, GOLD, 3, 1, True)
            with h.use(at=flat(g.see((.865, 0, 1.8), (0, 0, -1)), .004), bone="hand"): h.slab(moon(.032, n=6), .012, GOLD, 0)
    # Cape with the moon and her phases on it
    k = Part("back", b); k.bone, k.mat = "cape", "cloth"
    cloak(k, 1.48, .24, .200, .50, .47, .26, lambda u, v: blend(DEEP, shade(VIOLET, 1.1), ease(.2, 1, v)), LILAC, .02, 14, 6); g = Ground(k)
    with k.use(mat="metal"):
        with k.use(at=flat(g.back(0, 1.14), .006)): k.slab(moon(.135, n=12), .030, GOLD, .006); k.slab(star(.055), .030, GOLD, 0, dome=.012)
        for x in (-.26, .26): thread(k, [g.back(x * (.55 + .45 * t), lerp(1.32, .46, t)) for t in (i / 5 for i in range(6))], .008, GOLD)
        for i, x in enumerate((-.16, 0, .16)):
            with k.use(at=flat(g.back(x, .50), .004)): k.slab(disc(.034, 10), .010, MIDNIGHT, 0); k.slab(disc(.036, 10) if i == 1 else moon(.038, .38, .80, 6), .020, GOLD, 0)
    stars(k, [(g.back(x, z), q) for x, z, q in ((-.13, 1.00, .034), (.14, .94, .028), (-.05, .86, .024), (.07, .76, .038), (-.17, .72, .028), (.20, 1.12, .022), (-.02, .64, .022), (.19, .66, .024), (-.15, 1.22, .020))], SILVER, "glow")
    # Staff: a crystal in a golden moon on a tall dark shaft
    m = Part("main", b); m.mat = "wood"; dark = rgb("5a3550")
    with m.use(at=m.hand() @ AWAY):
        m.sweep([(0, 0, FOOT + .05), (0, 0, -.40), (0, 0, .40), (0, 0, .92)], [.022, .025, .025, .022], [shade(dark, .7), dark, dark, shade(dark, 1.2)], 8, 1)
        with m.use(mat="leather"): m.lathe([(.026, -.105), (.033, -.095), (.031, -.05), (.034, -.045), (.031, 0), (.034, .005), (.031, .05), (.033, .095), (.026, .105)], VIOLET, 8)
        with m.use(mat="metal"):
            m.lathe([(.006, FOOT), (.030, FOOT + .035), (.034, FOOT + .10), (.026, FOOT + .13)], GOLD, 8)
            for z in (-.118, .118, .46, .74): m.lathe([(.022, z - .020), (.036, z - .008), (.036, z + .008), (.022, z + .020)], GOLD, 8)
            m.sweep([(math.cos(t) * .027, math.sin(t) * .027, .48 + .24 * t / 12.6) for t in (i * .7 for i in range(19))], .008, GOLD, 4, 1)
            m.lathe([(.022, .86), (.040, .885), (.026, .905), (.048, .955), (.020, .975)], GOLD, 8)
            with m.use(at=move(0, 0, 1.185)): m.slab(moon(.245, .36, .80, 12), .056, SILVER, .012); m.slab(moon(.252, .36, .87, 12), .040, GOLD, .008)
            for x in (-1, 1): m.sweep([(x * .035, 0, .94), (x * .10, 0, .925), (x * .135, 0, .965)], [.016, .012, .004], GOLD, 5, 2); m.sweep([(x * .163, 0, 1.36), (x * .163, 0, 1.30)], .005, GOLD, 3, 1)
        with m.use(mat="glow"):
            with m.use(at=move(0, 0, 1.235)): m.gem(.095, .20, rgb("c8242c"), 7, .85)
            for x in (-1, 1):
                with m.use(at=move(x * .163, 0, 1.275)): m.gem(.017, .032, rgb("c8242c"), 5, 1)
        with m.use(at=move(0, 0, 1.185)):
            for y in (-.028, .028): stars(m, [((V((math.sin(a) * .222, y, -math.cos(a) * .222)), V((0, math.copysign(1, y), 0))), .020) for a in (-.6, 0, .6)], SILVER, "metal")
    # Spellbook held by the spine
    o = Part("off", b)
    with o.use(at=o.hand("left") @ move(0, .14, .02) @ turn(z=90)):
        book(o, .28, .34, .10, VIOLET, [(x + .02, z) for x, z in moon(.080, n=9)])
        with o.use(mat="glow"):
            for y in (-1, 1):
                with o.use(at=move(.02, y * .058, .022)): o.gem(.020, .034, CYAN, 6, 1)
    return [hat, c, l, f, h, k, m, o]

# ---------- class 3: archmage of the stars ----------
def three(b):
    # Hat with a crown of golden points and a night sky, rings with planets turning round it
    hat = Part("head", b, ("hair_top",)); hat.bone, hat.mat = "head", "cloth"; L = lean(-12)
    tip = curl([(0, 1.996), (0, 2.09), (.01, 2.22), (.015, 2.31), (.022, 2.335), (.035, 2.44), (.055, 2.475), (.12, 2.59), (.23, 2.70), (.38, 2.73), (.49, 2.64), (.51, 2.54)], 42)
    with hat.use(at=L):
        f = brim(hat, .29, .59, 2.0, MIDNIGHT, VIOLET, lambda a: .10 * math.cos(2 * a) + .03, .016)
        with hat.use(bone="plume"): hat.sweep(tip, [.330, .336, .302, .258, .264, .198, .202, .146, .110, .076, .046, .010], [MIDNIGHT, MIDNIGHT, MIDNIGHT, DEEP, DEEP, DEEP, VIOLET, VIOLET, ARCANE, BRIGHT], 13, 2, up=(1, 0, 0))
        with hat.use(mat="metal"):
            hat.lathe([(.335, 2.018), (.356, 2.022), (.346, 2.032), (.346, 2.052), (.356, 2.066), (.335, 2.070), (.335, 2.018)], GOLD, 16)
            for a in range(0, 360, 45):
                big = a == 0; k = 1.0 if big else .66
                with hat.use(at=turn(z=a) @ move(0, -.348, 2.055) @ turn(x=-6 if big else -10)): hat.slab([(-.062, 0), (-.045, .05 * k), (-.075, .095 * k), (-.022, .085 * k), (0, .25 * k), (.022, .085 * k), (.075, .095 * k), (.045, .05 * k), (.062, 0)], .018, GOLD, 0, dome=.012)
            with hat.use(at=move(.36, .40, 2.45), bone="plume"): hat.slab(star(.070, 4, .36, 1.4), .022, GOLD, .003, dome=.014)
            hat.sweep([(.34, .378, 2.56), (.355, .395, 2.53)], .007, GOLD, 4, 1)
        with hat.use(mat="glow"):
            with hat.use(at=move(0, -.376, 2.115)): hat.gem(.036, .075, CYAN, 6, .9)
            for a in range(45, 360, 45):
                with hat.use(at=turn(z=a) @ move(0, -.366, 2.082)): hat.gem(.018, .030, ARCANE if a % 90 else CYAN, 5, .9)
        for t, r, w, spots in (((14, -12), .45, .022, ((200, .080, FIRE), (330, .064, CYAN), (80, .074, LILAC))), ((-20, 16), .36, .012, ((20, .036, PALE), (215, .044, ARCANE)))):
            with hat.use(at=move(0, .05, 2.42) @ turn(x=t[0], y=t[1])):
                with hat.use(mat="metal"): ring(hat, r, w, GOLD, 18, 3)
                for a, q, col in spots:
                    with hat.use(at=move(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, 0) @ turn(x=24)):
                        with hat.use(mat="matte" if col == LILAC else "glow"): hat.ball(q, (lambda h: blend(VIOLET, LILAC, .5 + .5 * math.sin(h * 7))) if col == LILAC else col, *((9, 6) if q > .05 else (6, 4)))
                        if col == LILAC:      # the one with rings
                            with hat.use(mat="metal"): hat.lathe([(q * 1.30, -.004), (q * 1.75, -.004), (q * 1.75, .004), (q * 1.30, .004), (q * 1.30, -.004)], GOLD, 14)
    with hat.use(bone="plume"):
        g = Ground(hat, L); constellation(hat, "queen", lambda x, y: g.round(x, y), -48, 2.245, 26, .045, .026); constellation(hat, "queen", lambda x, y: g.round(x, y), 52, 2.245, 26, .045, .026)
        stars(hat, [(g.round(a, z), q) for a, z, q in ((-15, 2.36, .022), (28, 2.40, .028), (-70, 2.38, .026), (95, 2.36, .022), (180, 2.24, .036), (150, 2.19, .024), (140, 2.38, .026), (-125, 2.22, .026), (-140, 2.38, .020), (110, 2.20, .022))], PALE, "glow")
    stars(hat, [((L @ (V(f(i / 8, .72)) + V((0, 0, .010))), L.to_3x3() @ V((0, 0, 1))), .032) for i in range(2, 7)], GOLD, "metal")
    # Robe, golden mantle with the swan on it, high collar
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"; cape = ((0, 0, 1.13), (1.0, 0, -1))
    robe(c, fade(MIDNIGHT, NIGHT, .92, 1.25), *cape)
    f = sleeve(c, .71, .21, NIGHT, GOLD, BRIGHT, "metal"); g = Ground(c)
    with c.use(both=True):
        tube(c, "arm", [(.52, .010), (.62, .014), (.70, .014)], DEEP, 10)
        with c.use(mat="metal"): c.sweep([f(i / 12, .78, .004) for i in range(12)], .009, GOLD, 3, 1, True)
    c.fit([cape, NECK], fade(shade(VIOLET, .72), shade(VIOLET, 1.12), 1.14, 1.42), .045, keep=.02); g = Ground(c)
    with c.use(mat="metal"):
        border(c, *cape, .021, GOLD, .056, 1.46, 7); border(c, V(cape[0]) + V((0, 0, .062)), cape[1], .008, GOLD, .048, 1.44)
        c.wrap("torso", [(.892, .060), (.906, .072), (.930, .064), (.954, .072), (.968, .058)], GOLD, .014, 14)
        with c.use(at=flat(g.front(0, 1.335), .006), bone="chest"):
            c.slab(star(.115, 8, .42), .014, GOLD, 0, dome=.006); c.slab(star(.125, 4, .30, 1.45), .030, GOLD, 0, dome=.012)
        with c.use(both=True): c.sweep([p + n * .012 for p, n in (g.front(x, z) for x, z in ((.05, 1.375), (.09, 1.355), (.13, 1.372), (.155, 1.41)))], .009, GOLD, 4, 1)
        with c.use(at=move(0, -.232, .935)):
            c.sweep([(math.cos(math.tau * i / 14) * .072, 0, math.sin(math.tau * i / 14) * .072) for i in range(14)], .012, GOLD, 4, 1, True); c.slab(disc(.066, 12), .010, MIDNIGHT, 0); c.slab(moon(.058, n=8), .030, GOLD, .005)
    with c.use(mat="glow", bone="chest"):
        with c.use(at=flat(g.front(0, 1.335), .024)): c.gem(.034, .060, CYAN, 6, 1.0)
        with c.use(at=move(0, -.250, .950)): c.gem(.020, .034, CYAN, 6, 1.0)
    for a in (-60, -34, 34, 60):      # stones set in the belt
        with c.use(at=flat((b.on("torso", .93, a, .078), Body.way("torso", a)))): sign(c, disc(.020, 6), .016, ARCANE)
    def collar(u, v, more=0.0): a = math.radians(lerp(60, 300, u)); s = abs(2 * u - 1); r = lerp(.125, .36, v ** .8) + more; return (math.sin(a) * r, .02 - math.cos(a) * r * .9, lerp(1.46, 1.69 + .15 * s ** 3 + .02 * math.cos(u * math.tau * 4), v))
    with c.use(bone="chest"):
        veil(c, collar, 14, 3, lambda u, v: blend(DEEP, BRIGHT, v)); veil(c, lambda u, v: collar(u, v, .022), 14, 3, lambda u, v: blend(NIGHT, MIDNIGHT, v), -1)
        with c.use(mat="metal"): c.sweep([collar(i / 14, 1) for i in range(15)], .014, GOLD, 4, 1); c.sweep([collar(0, j / 3) for j in range(4)], .010, GOLD, 4, 1); c.sweep([collar(1, j / 3) for j in range(4)], .010, GOLD, 4, 1)
    # Shoulders: a golden plate, a night dome, a lying moon with a stone between its horns
    with c.use(both=True, bone="upperarm", at=move(.265, 0, 1.45) @ turn(y=-14)):
        with c.use(mat="metal"):
            c.ball((.185, .180, .10), lambda h: shade(GOLD, .85 + .2 * h), 12, 2, -.25); c.ball((.158, .158, .150), lambda h: blend(NIGHT, MIDNIGHT, h), 12, 4, .0)
            c.sweep([(math.cos(math.tau * i / 12) * .160, math.sin(math.tau * i / 12) * .160, .014) for i in range(12)], .014, GOLD, 4, 1, True)
            with c.use(at=move(.02, 0, .165) @ turn(y=20)): c.slab(moon(.165, .42, .84, 7), .038, GOLD, .009)
        stars(c, [((V((math.cos(e) * math.cos(t) * .158, math.cos(e) * math.sin(t) * .158, math.sin(e) * .150)), V((math.cos(e) * math.cos(t), math.cos(e) * math.sin(t), math.sin(e)))), .026) for t, e in ((-1.2, .5), (0, .45), (1.2, .5))], PALE, "glow")
        with c.use(at=move(.045, 0, .225) @ turn(y=20), mat="glow"): c.gem(.040, .095, ARCANE, 6, .8)
    # Three layers of robe: short violet, long night blue with constellations, and a panel with the moon's phases in front
    l = Part("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    trousers(l, DEEP); shape = bell(.95, .13, (.375, .325), .014)
    skirt(l, shape, 15, 345, (.95, .885, .76, .58, .38, .175, .13), shade(NIGHT, 1.05), MIDNIGHT, GOLD, "metal", cord=GOLD); g = Ground(l)
    skirt(l, shape, 56.25, 303.75, (.95, .885, .78, .66, .55, .515), VIOLET, DEEP, GOLD, "metal", .038, GOLD); g2 = Ground(l)
    with l.use(bone="robe"):
        with l.use(mat="metal"): thread(l, [g.round(a, .215) for a in about(shape, .215)], .009, GOLD)
        for a, name, w, h in ((34, "swan", 11, .105), (80, "dipper", 21, .085), (280, "dipper", 21, .085), (326, "swan", 11, .105)): constellation(l, name, g.round, a, .37, w, h, .020)
        stars(l, [(g.round(a, .34), .034) for a in (130, 230)], PALE, "glow")
        stars(l, [(g2.round(a, .60 + .035 * (i % 2)), .034 if i % 2 else .024) for i, a in enumerate(range(66, 297, 23))], GOLD, "metal")
        with l.use(both=True): stars(l, [(g.round(a, z), q) for a, z, q in ((26, .70, .022), (40, .60, .030))], PALE, "glow")
    def panel(u, v): s = 2 * u - 1; return (s * (.062 + .022 * v), -lerp(.170, .335, v ** .8) + .02 * s * s, lerp(.93, .24 + .09 * abs(s), v))
    with l.use(bone="apron"):
        l.sheet(panel, 2, 6, lambda u, v: blend(BRIGHT, DEEP, v), .014); g = Ground(l)
        with l.use(mat="metal"):
            l.sweep([panel(0, i / 6) for i in range(1, 7)] + [panel(.5, 1)] + [panel(1, i / 6) for i in range(6, 0, -1)], .011, GOLD, 4, 1)
            for z, q in ((.74, .5), (.58, 1), (.42, .5)):
                with l.use(at=flat(g.front(0, z), .005, 90 if z > .5 else -90)): l.slab(disc(.036, 10), .008, MIDNIGHT, 0); l.slab(disc(.038, 10) if q == 1 else moon(.038, .30 if q else .55, .85 if q else .72, 6), .018, GOLD, 0)
        with l.use(at=move(0, -.348, .215), mat="glow"): l.gem(.026, .055, CYAN, 6, 1)
    # Boots, gloves
    f = Part("feet", b, ("skin_feet",)); f.mat = "leather"; shoe(f, NIGHT, GOLD, .06)
    with f.use(both=True):
        f.wrap("leg", [(.07, .012), (.15, .018), (.28, .026)], NIGHT, .014, 10)
        with f.use(mat="metal"):
            f.wrap("leg", [(.31, .040, -75, 75), (.24, .034, -62, 62), (.17, .034, -35, 35)], GOLD, .012, 6); f.trim("leg", [(.285, a, .042) for a in range(0, 360, 36)], .015, GOLD, 4, 1, True)
            f.sweep([(.066, .02, .105), (.075, -.05, .112), (.124, -.075, .114), (.173, -.05, .112), (.182, .02, .105)], .014, GOLD, 4, 1)
            with f.use(at=move(.124, -.262, .125), bone="foot"): f.ball(.018, GOLD, 6, 4)
        g = Ground(f)
        with f.use(at=flat(g.front(.12, .255), .008), mat="glow"): f.gem(.020, .034, CYAN, 6, 1)
    h = Part("hands", b, ("skin_hands",)); h.mat = "leather"; h.fit([((.68, 0, 1.42), (-1, 0, 0))], DEEP, glove, keep=.02); g = Ground(h)
    with h.use(both=True):
        with h.use(mat="metal"):
            h.wrap("arm", [(.65, .036), (.765, .022)], GOLD, .012, 9)
            with h.use(at=flat(g.see((.865, 0, 1.8), (0, 0, -1)), .003), bone="hand"): h.slab(star(.042, 4, .42), .012, GOLD, 0, dome=.006)
        with h.use(at=flat(g.see((.865, 0, 1.8), (0, 0, -1)), .012), mat="glow", bone="hand"): h.gem(.015, .022, CYAN, 6, 1)
    # A cape cut from the night sky, a great moon behind the shoulders and crystals floating out from it like wings
    k = Part("back", b); k.bone, k.mat = "cape", "cloth"
    def night(u, v):      # dusk at the hem, the milky way across it
        way = math.exp(-((u - .15 - .75 * v + .06 * math.sin(v * 9)) / .13) ** 2); return blend(blend(MIDNIGHT, ARCANE, ease(.45, 1, v)), LILAC, .55 * way)
    cloak(k, 1.48, .27, .18, .50, .54, .09, night, VIOLET, .07, 18, 6); g = Ground(k)
    constellation(k, "hunter", g.back, .0, .74, .20, .20, .034); constellation(k, "queen", g.back, 0, .36, .27, .055, .032)
    stars(k, [(g.back(x, z), q) for x, z, q in ((-.27, .98, .022), (.24, .96, .028), (.27, .72, .020), (-.24, .78, .030), (-.31, .52, .024), (.32, .50, .030), (-.12, .54, .018), (.15, .50, .020), (-.20, 1.28, .020), (.19, 1.28, .022), (.10, 1.02, .016), (0, .24, .022))], CREAM, "glow")
    with k.use(at=move(0, .38, 1.78), bone="float"):
        with k.use(mat="metal"):
            k.slab(moon(.80, .22, .88, 18), .045, GOLD, .012)
            for a in range(-75, 76, 25):      # marks of an astrolabe round the moon
                with k.use(at=turn(y=180 + a) @ move(0, 0, .80)): k.slab([(-.012, 0), (0, .075 if a % 50 else .13), (.012, 0)] if a else [(-.03, 0), (-.05, .06), (0, .20), (.05, .06), (.03, 0)], .020, GOLD, 0)
        with k.use(mat="cloth"): k.slab(moon(.768, .229, .955, 16), .056, DEEP, 0)
        for y in (-.028, .028): stars(k, [((V((math.sin(a) * r, y, -math.cos(a) * r)), V((0, math.copysign(1, y), 0))), q) for a, r, q in ((0, .64, .052), (-.35, .66, .030), (.35, .66, .030), (-.75, .69, .040), (.75, .69, .040), (-1.15, .725, .024), (1.15, .725, .024))], GOLD, "metal")
        with k.use(both=True):
            for a, s in ((50, .8), (78, 1.0), (106, .85)):
                with k.use(at=turn(y=a) @ move(0, .02, .97)):
                    with k.use(mat="glow"): k.gem(.064 * s, .28 * s, ARCANE, 6, .45)
                    with k.use(mat="metal"): k.lathe([(.050 * s, -.022), (.076 * s, 0), (.050 * s, .022)], GOLD, 6)
    k.P = [real(p) for p in k.P]
    # Staff: a small sun in a golden moon, its planets on their rings
    m = Part("main", b); m.mat = "metal"
    with m.use(at=m.hand() @ AWAY):
        with m.use(mat="wood"): m.sweep([(0, 0, FOOT + .15), (0, 0, -.40), (0, 0, .40), (0, 0, .90)], [.020, .025, .025, .021], [MIDNIGHT, NIGHT, NIGHT, VIOLET], 8, 1)
        with m.use(mat="leather"): m.lathe([(.026, -.105), (.033, -.095), (.031, -.05), (.034, -.045), (.031, 0), (.034, .005), (.031, .05), (.033, .095), (.026, .105)], VIOLET, 8)
        for z in (-.118, .118, .42, .72): m.lathe([(.022, z - .022), (.040, z - .008), (.040, z + .008), (.022, z + .022)], GOLD, 8)
        m.sweep([(math.cos(t) * .028, math.sin(t) * .028, .44 + .26 * t / 9.8) for t in (i * .7 for i in range(15))], .008, GOLD, 3, 1)
        for a in (0, 120, 240):      # claws round the stone at the foot
            with m.use(at=turn(z=a)): m.sweep([(.024, 0, FOOT + .17), (.044, 0, FOOT + .11), (.018, 0, FOOT + .025)], [.012, .012, .004], GOLD, 4, 1)
        m.lathe([(.022, .84), (.046, .87), (.028, .895), (.060, .945), (.024, .965)], GOLD, 8)
        with m.use(at=move(0, 0, 1.185)): m.slab(moon(.275, .36, .80, 14), .060, GOLD, .014)
        for x in (-1, 1): m.sweep([(x * .035, 0, .93), (x * .13, 0, .885), (x * .20, 0, .92), (x * .215, 0, .97)], [.018, .015, .010, .004], GOLD, 5, 2)
        with m.use(at=move(0, 0, 1.265) @ turn(x=24, y=-14)):
            ring(m, .205, .009, GOLD, 14, 4)
            for a, q, col in ((-60, .034, CYAN), (150, .026, BRIGHT)):
                with m.use(at=move(math.cos(math.radians(a)) * .205, math.sin(math.radians(a)) * .205, 0), mat="glow"): m.ball(q, col, 7, 5)
        with m.use(mat="glow"):
            with m.use(at=move(0, 0, 1.265)):
                m.ball(.115, lambda h: blend(FIRE, rgb("f0a030"), .5 + .5 * h), 11, 6)
                for i in range(8):
                    with m.use(at=turn(y=i * 45) @ move(0, 0, .105)): m.lathe([(.024, 0), (.002, .045 if i % 2 else .075)], FIRE, 4)
            with m.use(at=move(0, 0, FOOT + .075)): m.gem(.028, .075, ARCANE, 6, 1.0)
    # Open book of stars, floating before the hand
    o = Part("off", b)
    with o.use(at=o.hand("left") @ move(0, .05, .19) @ turn(z=180), bone="hand"):
        with o.use(mat="leather"): o.sweep([(0, -.012, -.17), (0, -.012, .17)], .018, shade(DEEP, .8), 6, 1)
        for s in (-1, 1):
            with o.use(at=turn(z=s * 18) @ move(s * .125, 0, 0)):
                with o.use(mat="leather"): o.box((.25, .018, .34), DEEP, .005)
                def page(u, v, more=0.0): x = lerp(-.116, .108, u); return (x, .026 + .022 * math.sin(math.pi * (u if s > 0 else 1 - u) ** .6) + more, lerp(-.148, .148, v))
                with o.use(mat="cloth"):
                    o.box((.226, .026, .300), shade(CREAM, .82), 0); veil(o, page, 6, 1, CREAM, -1)
                    for i, z in enumerate((.86, .14)): o.sweep([page(t, z, .005) for t in (.16, .5, .84 - .2 * (i % 2))], .005, DEEP, 3, 1)
                with o.use(at=move(.01 * s, -.012, 0), mat="metal"): o.slab(moon(.085, n=9) if s > 0 else star(.090, 4, .35), .016, GOLD, .003); o.sweep([(-.10, 0, -.14), (.10, 0, -.14), (.10, 0, .14), (-.10, 0, .14)], .006, GOLD, 3, 1, True)
                with o.use(at=move(0, .054, 0), mat="glow"): o.slab(star(.062, 4, .35), .010, ARCANE, 0, dome=.008)
                with o.use(mat="metal"):
                    for z in (-.15, .15):
                        with o.use(at=move(s * .108, 0, z)): o.box((.05, .032, .05), GOLD, 0)
        with o.use(mat="glow"):
            with o.use(at=move(0, .16, 0)): o.gem(.036, .085, CYAN, 6, .9)
            for x, z, q in ((-.10, .07, .026), (.09, -.08, .022), (.11, .09, .018)):
                with o.use(at=move(x, .15, z) @ turn(x=-90)): sign(o, star(q, 4, .4), .012, FIRE); sign(o, [(-x_, z_) for x_, z_ in star(q, 4, .4)], -.012, FIRE)
        with o.use(at=move(0, .16, .015) @ turn(x=70, y=12), mat="metal"): ring(o, .085, .006, GOLD, 14)
    return [hat, c, l, f, h, k, m, o]

run("mage", {1: one, 2: two, 3: three}, {1: ("staff_common", "main"), 2: ("staff_rare", "main")})
