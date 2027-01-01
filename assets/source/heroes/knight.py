"""The Knight's outfits -> assets/characters/hero/knight_1..3.glb. See run() in tailor.py for the arguments.
One line from squire to paladin-king: steel, royal blue, and a rising sun that grows from paint to gold to light. He carries a sword and no shield:
the left shoulder and fist are armoured to be looked at when he charges with them."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *
BLUE, NAVY, SKY = rgb("1d66d6"), rgb("1c4cae"), rgb("4a9af0")      # the warm light of the game pulls blue towards violet
IRON, STEEL, WHITE = rgb("bac3cf"), rgb("dbe4f1"), rgb("e9edf7")
GOLD, PALE, SNOW, LIGHT = rgb("f5bd3e"), rgb("ffe08a"), rgb("f6f7ff"), rgb("e08a00")
RAG = rgb("c8402e")
LEATHER, TAN, DARK, BROWN, LINEN = rgb("8a5632"), rgb("b07a48"), rgb("54382a"), rgb("6a5240"), rgb("d9ccb0")
HIP = move(.225, 0, 1.42) @ turn(y=-62)      # stands upright at the left shoulder once the arm hangs down
CLOSED = ("hair_top", "hair_low")            # what a helmet covers; the fringe shows under its brow

class Suit(Part):
    """Gold is never "metal": that mirrors the sky and turns olive."""
    def solid(s, P, F, C, *a, **k):
        c = C[0] if isinstance(C[0], (tuple, list, V)) else C
        with s.use(mat="matte" if s.mat == "metal" and c[0] > .7 and c[2] < .6 * c[0] else None): super().solid(P, F, C, *a, **k)

# ---------- shapes the knight needs ----------
def plate(g, f, nu, nv, color, thick=.014, smooth=45, lip=True, sewn=False):
    """sheet() without the side nobody sees: the outer face, and a rim that goes `thick` inwards (lip; not where a trim hides it). It must bulge; f(u, v) lies half of `thick` under its face.
    sewn: for quilts, folded from low to low corner."""
    P = [[V(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; at = lambda i, j: P[min(max(i, 0), nu)][min(max(j, 0), nv)]; m = nv + 1
    N = [(at(i + 1, j) - at(i - 1, j)).cross(at(i, j + 1) - at(i, j - 1)).normalized() for i in range(nu + 1) for j in range(m)]; Q = [q for r in P for q in r]; C = [color(i / nu, j / nv) if callable(color) else color for i in range(nu + 1) for j in range(m)]
    mid = sum(Q, V()) / len(Q); s = 1 if sum(n.dot(q - mid) for n, q in zip(N, Q)) > 0 else -1; edge = [i * m for i in range(nu)] + [nu * m + j for j in range(nv)] + [i * m + nv for i in range(nu, 0, -1)] + [j for j in range(nv, 0, -1)]; n = len(Q); k = len(edge)
    F = [t for i in range(nu) for j in range(nv) for a, b, c, d in [(i * m + j, i * m + m + j, i * m + m + j + 1, i * m + j + 1)] for t in (((a, b, c), (a, c, d)) if not sewn or (i + j) % 2 == 0 else ((b, c, d), (b, d, a)))]
    if lip: F += [[edge[(i + 1) % k], edge[i], n + i, n + (i + 1) % k] for i in range(k)]
    if (s < 0) != (g.at.determinant() < 0): F = [q[::-1] for q in F]
    g.solid([q + r * s * thick / 2 for q, r in zip(Q, N)] + [Q[i] - N[i] * s * thick / 2 for i in edge if lip], F, C + [shade(C[i], .7) for i in edge if lip], smooth, keep=True)
def star(n, R, r, low=0, high=360, long=1.0):
    """Outline of a sun; every other ray is `long` times as long. low..high: only the rays between these angles, 0 is up."""
    full = high - low == 360; out = []
    for i in range(n * 2 if full else n * 2 + 1): a = math.radians(low + (high - low) * i / (n * 2)); q = r if i % 2 == (0 if not full else 1) else R * (long if i // 2 % 2 else 1); out.append((math.sin(a) * q, math.cos(a) * q))
    return out
def rays(lengths, r):
    """A sun whose rays differ, mirrored: lengths from the top one round to the lowest."""
    n = len(lengths) - 1; full = lengths + lengths[-2:0:-1]; return [(math.sin(math.pi * i / 2 / n) * q, math.cos(math.pi * i / 2 / n) * q) for i in range(4 * n) for q in [r if i % 2 else full[i // 2]]]
def badge(g, outline, z, gap, color=GOLD, thick=.014, bow=2.3):
    """The knight's sun on the breast: a flat shape bent round the chest."""
    n = len(outline); P, C, F = [], [], []
    with g.use(mat="matte", at=move(0, -g.body.radius("torso", z, 0) - gap, z)):
        for dy in (0, -thick): P += [(x, dy + bow * x * x, q) for x, q in outline] + [(0, dy * 1.6, 0)]; C += [color] * n + [shade(color, 1.12)]
        for j in range(n): k = (j + 1) % n; F += [[j, k, n], [n + 1 + j, n + 1 + k, 2 * n + 1], [j, k, n + 1 + k, n + 1 + j]]
        g.solid(P, F, C, 30)
def spot(g, limb, t, a, gap=0.0):
    """A frame on the body: -Y looks away from it, Z is up (towards the hand on an arm it is the other way round it)."""
    return Matrix.Translation(g.body.on(limb, t, a, gap)) @ (turn(x=-a) if limb == "arm" else turn(z=a))
def stud(g, at, r, color, flat=.6):
    with g.use(at=at @ turn(x=90)): g.ball((r, r, r * flat), color, 5, 1, 0)
def studs(g, limb, places, r, color):
    for t, a, gap in places: stud(g, spot(g, limb, t, a, gap), r, color)
def buckle(g, at, w, h, metal, r=.007):
    with g.use(at=at, mat="metal"): g.sweep([(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], r, metal, 3, 1, True); g.sweep([(-w, -.004, 0), (w * 1.1, -.008, 0)], r * .8, metal, 3, 1)
def shaped(g, limb, rows, n, color, bump=None, thick=.016, trim=None, edges="", r=.013, k=1, smooth=45):
    """A plate moulded on the body, thicker or hollower where bump(t, angle) says so. rows: (t, gap, from angle, to angle).
    trim: a rim along `edges`: a the first row, z the last, o all round."""
    rows = curve(rows, k) if k > 1 else rows; m = len(rows) - 1
    def f(u, v, out=0.0): t, gap, a, b = rows[round(v * m)]; q = lerp(a, b, u); return g.body.on(limb, t, q, gap + out + (bump(t, q) if bump else 0))
    ring = rows[0][3] - rows[0][2] >= 360; plate(g, f, n, m, color, thick, smooth, not ring and edges != "o"); e = thick / 2
    if trim:
        for c in edges:
            if c == "o": g.sweep([f(i / n, 0, e) for i in range(n)] + [f(1, i / m, e) for i in range(m)] + [f(i / n, 1, e) for i in range(n, 0, -1)] + [f(0, i / m, e) for i in range(m, 0, -1)], r, trim, 3, 1, True)
            else: g.sweep([f(i / n, "az".index(c), e) for i in range(n if ring else n + 1)], r, trim, 3, 1, ring)
def quilt(g, limb, rows, n, colors, puff=.010, a=-180, b=180, thick=.012):
    """Padding stitched in lozenges; with small ones and two greys it is chain mail. rows: (t, gap); colors: of the stitches, of the cushions."""
    m = len(rows) - 1; odd = lambda u, v: (round(u * n) + round(v * m)) % 2
    plate(g, lambda u, v: g.body.on(limb, rows[round(v * m)][0], lerp(a, b, u), rows[round(v * m)][1] + puff * odd(u, v)), n, m, lambda u, v: colors[odd(u, v)], thick, 70, False, True)
def evenly(t0, t1, n, gap): return [(lerp(t0, t1, i / n), gap(i / n) if callable(gap) else gap) for i in range(n + 1)]
MAIL = (rgb("5d6877"), rgb("a9b5c6"))
def shell(g, rows, n, color, thick=.014, smooth=45, puff=0.0):
    """Part of an egg-shaped wall round the head or hips. rows: (height, half width, half depth, middle y, from angle, to angle); angles as in Body."""
    def f(u, v): i = round(v * (len(rows) - 1)); z, w, d, y, a, b = rows[i]; q = math.radians(lerp(a, b, u)); p = puff * ((round(u * n) + i) % 2); return (math.sin(q) * (w + p), y - math.cos(q) * (d + p), z)
    plate(g, f, n, len(rows) - 1, color, thick, smooth, not puff, puff > 0)
def rim(g, rows, r, color, **k): g.sweep([(math.sin(math.radians(a)) * w, y - math.cos(math.radians(a)) * d, z) for z, w, d, y, a in rows], r, color, 3, 1, **k)
def cap(g, r, lo, hi, color, a=-180, b=180, n=14, m=3, trim=None, thick=.014, rr=.012, wave=0.0):
    """A band of an egg round the origin of `at`: shoulder plates. lo, hi: degrees above its equator; a, b: from +X round towards +Y. wave: how far its edge is drawn down in the middle."""
    def f(u, v): q = math.radians(lerp(a, b, u)); e = math.radians(lerp(lo - wave * max(0, math.cos(q)) ** 3, hi, v)); return (math.cos(q) * math.cos(e) * r[0], math.sin(q) * math.cos(e) * r[1], math.sin(e) * r[2])
    full = b - a >= 360; plate(g, f, n, m, color, thick, 50, not full)
    if trim: g.sweep([V(f(i / n, 0)) * 1.02 for i in range(n if full else n + 1)], rr, trim, 3, 1, full)
    return f
def strap(g, points, gap, w, color, thick=.012):
    """A flat belt lying on the body wherever these points come nearest to it."""
    on = [g.body.tree.find_nearest(V(p))[:2] for p in curve(points, 2)]; m = len(on) - 1
    def f(u, v): i = round(u * m); q, r = on[max(i - 1, 0)], on[min(i + 1, m)]; n = (q[1] + on[i][1] + r[1]).normalized(); return on[i][0] + n * gap + n.cross(r[0] - q[0]).normalized() * w * (v * 2 - 1)
    with g.use(mat="leather"): g.sheet(f, m, 2, lambda u, v: color if v == .5 else shade(color, .82), thick)
def belt(g, z, gap, h, color, edge):
    """A flat belt with piped edges."""
    with g.use(mat="leather"):
        shaped(g, "torso", [(z - h, gap + .006, -180, 180), (z, gap + .009, -180, 180), (z + h, gap + .006, -180, 180)], 20, lambda u, v: color if v == .5 else shade(color, .85), None, .012, edge, "az", .007)
def feather(g, L, w, colors, bend=.0, thick=.24):
    """A soft plume along +Z with a quill, bent towards +X."""
    path = lambda s: (bend * s * s, 0, L * s); g.sweep([path(s) for s in (0, .20, .50, .84, 1)], [w * .35, w * .80, w, w * .74, .004], colors, 5, 1, flat=thick, up=(0, 1, 0), smooth=70)
def spike(g, L, w, thick, color, tip=None): g.blade([(0, w * .6, thick), (L * .22, w, thick), (L, .001, .002)], color, tip or shade(color, 1.2))
def tube(g, limb, rows, n=10):
    """A sleeve or trouser leg over hidden skin, one layer closed at both ends: a third of what fit() costs. rows: (t, gap, colour)."""
    P = [g.body.on(limb, t, 360 * j / n, gap) for t, gap, _ in rows for j in range(n)]; k = len(rows) - 1
    F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(k) for j in range(n)] + [list(range(n)), [k * n + j for j in range(n)]]
    with g.use(both=True): g.solid(P, F, [c for *_, c in rows for _ in range(n)], 60)
def upto(p): return [((0, 0, p[0]), (0, 0, -1)), ((p[1], 0, 1.42), (1, 0, 0)), ((0, 0, p[2]), (0, 0, 1))]

# ---------- head ----------
DOME = ((1.02, 0), (1.035, .26), (.965, .53), (.80, .78), (.52, .98), (.20, 1.09), (.001, 1.14))      # a pointed skull
def helm(g, w, d, h, color, trim, keel, band=None):
    """Skull with a keel, a peaked brow plate and a two-layered flared guard over the neck; the walls are drawn with shell()."""
    with g.use(at=move(0, .010, 1.940)): g.lathe([(r * w, z * h) for r, z in DOME], color, 14, 50, d / w)
    g.sweep([(0, .010 - r * d, 1.940 + z * h) for r, z in DOME[1:]] + [(0, .010 + r * d, 1.940 + z * h) for r, z in DOME[-2::-1]], keel, trim, 4, 1, up=(1, 0, 0), flat=.55)
    def brow(u, v, out=0.0): q = math.radians(lerp(-84, 84, u)); return (math.sin(q) * (w + .016 + out), .010 - math.cos(q) * (d + .018 + out), lerp(1.936 + .010 * (1 - abs(2 * u - 1)), 1.985 + .060 * (1 - abs(2 * u - 1)), v))
    plate(g, brow, 12, 3, band or trim, .022, 45, False); g.sweep([brow(i / 12, 0, .008) for i in range(13)], .011, shade(trim, .92), 3, 1)
    for a, b, k in ((1.690, 1.790, 0), (1.600, 1.705, .014)):
        shell(g, [(a, .318 + k, .340 + k, .025, 112, 248), (lerp(a, b, .5), .300 + k, .314 + k, .016, 112, 248), (b, .300, .310, .010, 112, 248)], 8, color, .014); rim(g, [(a, .320 + k, .342 + k, .025, 112 + 17 * i) for i in range(9)], .012, trim)

# ---------- hands and feet ----------
def mitten(g, color, cuff, trim, back, mat="metal"):
    """An armoured fist: plates over its back, four knuckles, and a wide cuff."""
    with g.use(both=True, bone="hand", mat="metal"):
        with g.use(at=move(.885, 0, 1.408) @ turn(y=8)): g.ball((.102, .084, .070), color, 8, 3)
        with g.use(at=move(.948, 0, 1.391)): g.ball((.052, .088, .064), color, 8, 2)
        g.sweep([(.835, -.055, 1.41), (.885, -.100, 1.392), (.940, -.090, 1.358)], [.030, .029, .022], color, 6, 1)
        for x, z, w, c in ((.838, 1.462, .062, cuff), (.880, 1.470, .070, back), (.920, 1.462, .072, cuff)):      # each lies on the one before the fingers
            plate(g, lambda u, v: (x + .052 * (v - .5), (u * 2 - 1) * w, z + .006 * v - .030 * abs(u * 2 - 1) ** 2.2), 4, 1, c, .012)
        for i in range(4):
            with g.use(at=move(.962, -.060 + .040 * i, 1.434) @ turn(y=38)): g.ball((.026, .018, .020), trim, 5, 1, -.2)
            g.sweep([(.978, -.060 + .040 * i, 1.418), (.998, -.060 + .040 * i, 1.385), (.982, -.060 + .040 * i, 1.350)], .0185, shade(color, .92), 4, 1)
    tube(g, "arm", [(t, .012, DARK) for t in (.74, .79, .82, .865)], 7)
    with g.use(both=True, bone="lowerarm", mat=mat):
        shaped(g, "arm", [(.63, .066, -180, 180), (.70, .040, -180, 180), (.76, .028, -180, 180), (.815, .026, -180, 180)], 10, cuff, lambda t, a: .012 * math.exp(-((a - 90) / 22) ** 2), .014, trim, "az")
        studs(g, "arm", [(.665, a, .062) for a in (50, 130)], .010, trim)
FOOT = [(.108, .35, .036), (.088, .78, .070), (.02, .95, .100), (-.05, .98, .110), (-.12, 1.05, .088), (-.125, 1.05, .087), (-.18, .92, .072), (-.215, .55, .052), (-.225, .06, .026)]
def longer(toe): return [(y - toe * (.5 if y == -.215 else 1 if y == -.225 else 0), k, h) for y, k, h in FOOT]
def shoe(g, color, w=.080, toe=.0, sole=DARK, cap=None):
    """A plain shoe over the foot, with a sole and a heel; toe lengthens it to a point."""
    rows = longer(toe); N = 8; P, F, C = [], [], []
    for n, (y, k, h) in enumerate(rows):
        for i in range(N + 1): t = math.pi * i / N; P.append((.124 + math.cos(t) * w * k, y, .016 + (h - .012) * math.sin(t) ** .75)); C.append(cap if cap and n > 4 else shade(color, .82) if i in (0, N) else color)
    m = N + 1
    for i in range(len(rows) - 1): F += [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for j in range(m)]
    F += [list(range(m)), [(len(rows) - 1) * m + j for j in range(m)]]
    with g.use(both=True, bone="foot"):
        g.solid(P, F, C, 40); half = [(w * k + .007, y) for y, k, _ in rows if y not in (.088, -.125)]; out = half + [(-x, y) for x, y in half[::-1]]
        with g.use(at=move(.124, 0, .010) @ turn(x=90), mat="leather"): g.slab([(x, -y) for x, y in out], .018, sole, 0)
def over(g, y0, y1, lift, color, w=.080, toe=.0, thick=.010, n=7, m=1, reach=.94):
    """A band across the foot: straps, and the plates of an iron shoe."""
    rows = longer(toe)[::-1]
    def f(u, v):
        y = lerp(y0, y1, v); i = max(j for j in range(len(rows) - 1) if rows[j][0] <= y + 1e-9 or j == 0); a, b = rows[i], rows[i + 1]; q = (y - a[0]) / (b[0] - a[0]); k, h = lerp(a[1], b[1], q), lerp(a[2], b[2], q); t = math.pi * lerp(1 - reach, reach, u); return (.124 + math.cos(t) * (w * k + lift), y, .014 + (h - .010 + lift) * math.sin(t) ** .75)
    with g.use(both=True, bone="foot"): plate(g, f, n, m, color, thick, 50)
def shaft(g, rows, color, trim, sides=9, r=.012):
    """A boot leg or greave: (height, radius) from the ankle up, with a rim on top."""
    z, q = rows[-1]
    with g.use(both=True, bone="lowerleg", at=move(.121, .010, 0)): g.lathe([(b, a) for a, b in rows] + [(q - .016, z), (rows[0][1] - .016, rows[0][0]), (rows[0][1], rows[0][0])], color, sides, 42); g.lathe([(q + r * .7, z - r), (q + r * .7, z + r * .8), (q - .014, z + r * .8), (q - .014, z - r), (q + r * .7, z - r)], trim, sides, 42)
def greaves(g, shin, foot, trim, toe, rich=False):
    """rich: a golden toe cap and shin ridge."""
    rows = [(.065, .088), (.11, .080), (.17, .086), (.26, .104), (.34, .108), (.385, .106)]; shoe(g, foot, .084, toe, cap=trim if rich else None); shaft(g, rows, shin, trim)
    for i, y in enumerate((-.165, -.105, -.045)): over(g, y - .036, y + .036, .008 + .003 * i, shade(shin, (.94, 1.0)[i % 2]), .084, toe, .010)
    with g.use(both=True, bone="lowerleg"):
        g.sweep([(.121, .008 - r, z) for z, r in rows], [.010, .013, .016, .018, .016, .012], trim, 4, 1)
        with g.use(mat="leather"):
            for z, r in ((.29, .109),): g.sweep([(.121 + math.sin(q) * r, .010 + math.cos(q) * r, z) for q in [math.radians(a) for a in range(-96, 97, 48)]], .011, DARK, 3, 1)
def poleyn(g, steel, trim):
    """Knee: a cup with a fan on its outer side, between two small plates."""
    with g.use(both=True, mat="metal"):
        with g.use(bone="knee", at=move(.122, -.072, .485) @ turn(x=90)): g.ball((.078, .084, .054), steel, 10, 2, 0); g.sweep([(math.cos(q) * .080, math.sin(q) * .086, 0) for q in [math.tau * i / 10 for i in range(10)]], .010, trim, 3, 1, True); g.sweep([(0, -.070, .026), (0, 0, .057), (0, .070, .026)], .009, trim, 3, 1)
        with g.use(bone="knee", at=move(.205, -.030, .485) @ turn(z=72)): g.slab([(-.050, .0), (-.036, .046), (0, .062), (.036, .046), (.050, 0), (.036, -.046), (0, -.062), (-.036, -.046)], .014, trim, 0); stud(g, move(0, -.007, 0), .024, steel)

# ---------- cloth ----------
def lined(g, f, nu, nv, color, lining, thick=.011):
    """Hanging cloth of two colours; its open edge is for a hem to cover. u runs so that the outside is on the left of v."""
    m = nv + 1; P = [[V(f(i / nu, j / nv, o)) for i in range(nu + 1) for j in range(m)] for o in (0, -thick)]; n = len(P[0]); F = [[i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j] for i in range(nu) for j in range(nv)]
    C = [c(i / nu, j / nv) for c in (color, lining) for i in range(nu + 1) for j in range(m)]; g.solid(P[0] + P[1], F + [[n + i for i in q[::-1]] for q in F], C, 60, keep=True)
def trousers(g, color, creased=False):
    """Cut wide enough at the waist for a shirt inside; creased behind the knee where no plates cover it."""
    g.fit([((0, 0, .865), (0, 0, 1)), ((0, 0, .70), (0, 0, -1))], color, lambda p: .012 + .019 * ease(.83, .865, p.z), keep=.02); tube(g, "leg", [(t, q, shade(color, c)) for t, q, c in (((.725, .011, 1), (.63, .012, 1.05), (.57, .010, .95), (.525, .012, .9), (.42, .018, 1), (.36, .010, .85), (.33, .017, 1), (.115, .011, .9)) if creased else ((.725, .011, 1), (.55, .012, 1), (.48, .013, .9), (.41, .012, 1), (.115, .011, 1)))], 8)
def tabard(g, w, low, color, trim, back=True):
    """Cloth hanging from the belt in front and behind: two folds, a border and a line inside it."""
    for y0, y1, s in ((-.160, -.200, 1), (.205, .235, -1))[:2 if back else 1]:
        def f(u, v, out=0.0): x = (u * 2 - 1); return (x * lerp(w * .85, w, v) * s, lerp(y0, y1, v ** .6) + s * (.03 * x * x - .009 * v * math.cos(x * 7) - out), lerp(.925, low + .05 * abs(x), v))
        with g.use(bone="apron" if s > 0 else "train", mat="cloth"):
            lined(g, f, 6, 5, lambda u, v: blend(color, shade(color, .74), v), lambda u, v: shade(color, .7))
            for x, r, out, c in ((0, .012, -.005, trim), (.13, .006, .008, shade(trim, .92))): g.sweep([f(x, i / 5 * (1 - x * .6), out) for i in range(6)] + [f(lerp(x, 1 - x, i / 6), 1 - x * .6, out) for i in range(1, 6)] + [f(1 - x, i / 5 * (1 - x * .6), out) for i in range(5, -1, -1)], r, c, 3, 1)
def cloak(g, rows, colors, lining, folds, n=12, tail=.0, waves=3):
    """Hangs from the shoulders, lined, with a golden hem and a line inside it. rows: (height, half width, y in the middle, how much the sides come forward). tail: how far the middle of the hem is drawn up."""
    pts = curve(rows, 2); m = len(pts) - 1
    def f(u, v, out=0.0): z, w, y, c = pts[round(v * m)]; x = 1 - u * 2; return (x * w, y - c * abs(x) ** 2.5 + folds * (.25 + v) * math.cos(x * math.pi * waves) + out, z + tail * v ** 5 * (1 - abs(x)))
    with g.use(bone="cape", mat="cloth"):
        lined(g, f, n, m, lambda u, v: shade(blend(*colors, v), 1.0 + .13 * math.cos((u * 2 - 1) * math.pi * waves)), lambda u, v: shade(lining, 1 - .25 * v))
        for d, r, out, c in ((0, .017, -.004, GOLD), (1, .008, .006, PALE)): g.sweep([f(d / n, i / m, out) for i in range(m + 1 - d)] + [f(i / n, 1 - d / m, out) for i in range(1 + d, n - d)] + [f(1 - d / n, i / m, out) for i in range(m - d, -1, -1)], r, c, 3, 1, smooth=60)
def clasp(g, metal, gem, mat="matte"):
    """What holds a cape: a cord in front of the neck with a brooch on each side."""
    with g.use(bone="chest", mat="metal"):
        g.sweep([(-.165, -.03, 1.475), (-.09, -.150, 1.43), (0, -.185, 1.405), (.09, -.150, 1.43), (.165, -.03, 1.475)], .010, metal, 5, 2)
        with g.use(both=True):
            g.sweep([(.160, -.08, 1.455), (.178, .0, 1.492), (.172, .065, 1.488)], .024, metal, 5, 2)
            with g.use(at=move(.135, -.128, 1.447) @ turn(z=34)):
                g.slab(star(8, .044, .034), .016, metal, 0)
                with g.use(mat=mat, at=move(0, -.008, 0) @ turn(x=90)): g.ball((.020, .020, .012), gem, 8, 2, 0)
def sunrise(g, R, y, z, tilt, bone, rich=True):
    """The rising sun embroidered on cloth: two rows of rays over a half disc. y: the outside of the cloth; tilt 180 looks to the back."""
    with g.use(bone=bone, mat="matte", at=move(0, y, z) @ turn(x=-4 if tilt else 0, z=tilt)):
        g.slab(star(8, R, R * .58, -90, 90), .010, GOLD, 0)
        if not rich: return
        with g.use(at=move(0, -.005, 0)): g.slab(star(7, R * .72, R * .44, -90, 90), .010, PALE, 0)
        with g.use(at=move(0, -.010, 0)): g.slab([(math.cos(math.radians(a)) * R * .40, math.sin(math.radians(a)) * R * .40) for a in range(0, 181, 20)], .010, GOLD, 0)
        for i, w in enumerate((.95, .55)):
            with g.use(at=move(0, 0, -R * (.14 + .16 * i))): g.box((R * w * 2, .010, R * .055), GOLD, 0)

# ---------- swords: Z runs from the pommel to the point, the fist is at 0 ----------
def forged(g, rows, steel, edge, groove, deep=.30, wide=.24):
    """Blade with ground edges and a hollow down the middle. rows: (height, half width, thickness[, how much is broken out of one edge])."""
    P, F, C = [], [], []; n = 14
    for z, w, t, *nick in rows:
        half = [(w - (nick[0] if nick else 0), 0, edge), (w * .62, .5, steel), (w * wide, .5, steel), (w * wide * .8, .5 * deep, groove), (-w * wide * .8, .5 * deep, groove), (-w * wide, .5, steel), (-w * .62, .5, steel), (-w, 0, edge)]
        for x, y, c in half + [(x, -y, c) for x, y, c in half[-2:0:-1]]: P.append((x, y * t, z)); C.append(c)
    for i in range(len(rows) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    g.solid(P, F + [list(range(n))[::-1], [(len(rows) - 1) * n + j for j in range(n)]], C, 18)
def grip(g, z0, z1, r, color, wrap, turns):
    """Leather with a cord wound round it."""
    with g.use(mat="leather"):
        g.sweep([(0, 0, z0), (0, 0, (z0 + z1) / 2), (0, 0, z1)], [r * .92, r * 1.08, r], color, 6, 1)
        g.sweep([(math.cos(q) * r * 1.02, math.sin(q) * r * 1.02, lerp(z0 + .01, z1 - .01, i / (turns * 5))) for i in range(turns * 5 + 1) for q in [math.tau * i / 5]], r * .30, wrap, 3, 1)

# ---------- class 1: the squire ----------
def breast(t, a):
    """The swell of a breastplate: a ridge, two rounds, and hollows where the arms begin."""
    return .014 * math.exp(-(a / 9) ** 2) * (1 - ease(1.36, 1.42, t)) - .085 * math.exp(-((abs(a) - 88) / 27) ** 2) * ease(1.29, 1.37, t) + .012 * math.exp(-((abs(a) - 30) / 17) ** 2 - ((t - 1.33) / .06) ** 2)
def one(b):
    # quilted gambeson, an old breastplate with a dent and a patch, one good shoulder, a neckerchief
    c = Suit("chest", b, ("under_chest", "skin_torso", "skin_arms")); c.mat = "cloth"; stitch = (shade(BLUE, .66), BLUE)
    c.fit(upto((1.12, .305, 1.565)), lambda p: shade(BLUE, lerp(.74, 1.0, ease(.9, 1.45, p.z))), lambda p: .016 + .012 * ease(1.50, 1.56, p.z), keep=.02)
    quilt(c, "torso", evenly(.868, 1.135, 5, lambda q: .010 + .014 * q), 20, stitch); quilt(c, "torso", evenly(1.12, 1.43, 5, .024), 8, stitch, a=122, b=238)
    with c.use(both=True): quilt(c, "arm", evenly(.30, .640, 6, .018), 8, stitch, .012, -90, 270)
    tube(c, "arm", [(.60, .010, NAVY), (.74, .004, NAVY), (.765, .008, LINEN), (.80, .017, LINEN), (.822, .020, LINEN), (.826, .010, shade(LINEN, .7))], 8)
    c.trim("torso", [(1.528 - .012 * math.cos(math.radians(a)), a, .034 + .006 * (a % 80 > 0)) for a in range(0, 360, 40)], .027, [LINEN, shade(LINEN, .84), LINEN, shade(LINEN, .84), LINEN], 5, 1, True)
    with c.use(bone="chest"):
        with c.use(at=move(0, -.135, 1.500)): c.ball((.030, .024, .026), LINEN, 7, 3)
        for x, q in ((.050, 1.385), (-.030, 1.405)): c.sweep([(0, -.140, 1.495), (x * .7, -.176, 1.455), (x, -.200, q)], [.014, .026, .022], [shade(LINEN, .8), LINEN, shade(LINEN, .9)], 5, 2, flat=.4, up=(0, 1, 0))
    with c.use(both=True):
        strap(c, [(.115, -.16, 1.40), (.115, -.12, 1.47), (.118, 0, 1.56), (.10, .12, 1.48), (.04, .2, 1.30), (-.10, .2, 1.02)], .040, .021, LEATHER)
        with c.use(mat="leather"):
            shaped(c, "arm", [(.625, .030, -180, 180), (.69, .026, -180, 180), (.755, .024, -180, 180)], 12, lambda u, v: shade(LEATHER, 1 - .15 * v), None, .014, TAN, "az", .006)
            for t in (.655, .72): c.trim("arm", [(t, a, .040) for a in range(0, 360, 36)], .008, DARK, 3, 1, True)
            shaped(c, "arm", [(.475, .042, 130, 230), (.52, .046, 120, 240), (.565, .042, 130, 230)], 5, TAN, None, .012, DARK, "o", .004)
    with c.use(mat="metal"):
        with c.use(bone="chest"):
            dent = lambda t, a: breast(t, a) - .016 * math.exp(-((a + 38) / 12) ** 2 - ((t - 1.17) / .035) ** 2)
            shaped(c, "torso", [(1.055, .046, -74, 74), (1.11, .049, -80, 80), (1.17, .051, -84, 84), (1.24, .053, -78, 78), (1.31, .054, -64, 64), (1.37, .052, -50, 50), (1.42, .048, -38, 38)], 14, lambda u, v: shade(IRON, .92 + .12 * v), dent, .018, shade(IRON, .72), "o", .011)
            shaped(c, "torso", [(1.255, .066, 24, 50), (1.32, .067, 24, 50)], 3, shade(IRON, .78), breast, .010); studs(c, "torso", [(t, a, .084 if t > 1.29 else .076) for t in (1.268, 1.307) for a in (28, 46)], .009, IRON)
            studs(c, "torso", [(1.085, a, .060) for a in (-60, -24, 24, 60)], .010, STEEL)
            badge(c, rays([.090, .076, .088, .060, .084, .074, .086], .046), 1.205, .072, PALE, .006); badge(c, [(math.sin(math.radians(a)) * .032, math.cos(math.radians(a)) * .032) for a in range(0, 360, 36)], 1.205, .080, BLUE, .005)
            with c.use(both=True): buckle(c, move(.112, -.172, 1.425) @ turn(x=-28), .024, .018, STEEL, .006)
        with c.use(at=HIP @ move(.035, 0, .005), bone="upperarm"):       # the good shoulder: the left one, which goes first
            for r, lo, hi in ((.140, -46, -14), (.149, -26, 6)): cap(c, (r, r * .97, r * .93), lo, hi, shade(IRON, .84), -115, 115, 8, 1, shade(IRON, .66), rr=.008)
            f = cap(c, (.160, .154, .128), -6, 88, IRON, n=14, m=3, trim=shade(IRON, .70), rr=.011); c.sweep([V(f(.5, v)) * 1.03 for v in (0, .2, .4, .6, .8)], [.006, .012, .013, .012, .006], shade(IRON, .9), 5, 1)
            for a in (-70, -35, 35, 70): q = math.radians(a); stud(c, move(math.cos(q) * .160, math.sin(q) * .155, .022) @ turn(z=a + 90), .011, STEEL)
        buckle(c, move(0, -.192, .945), .030, .028, IRON)
    with c.use(mat="leather"):
        with c.use(at=Matrix.Scale(-1, 4, (1, 0, 0)) @ HIP @ move(.030, 0, -.004), bone="upperarm"): cap(c, (.138, .134, .116), -20, 88, lambda u, v: shade(LEATHER, .85 + .25 * v), n=10, m=3, trim=TAN, rr=.008)
        c.trim("arm", [(.375, a, .034) for a in range(0, 360, 36)], .010, DARK, 3, 1, True); belt(c, .945, .038, .024, LEATHER, DARK)
        c.sweep([(.034, -.190, .945), (.062, -.206, .915), (.074, -.232, .82), (.078, -.242, .765)], [.020, .020, .020, .012], LEATHER, 4, 2, flat=.35, up=(0, 1, 0))
        with c.use(at=move(-.165, -.205, .862) @ turn(z=-40)):          # pouch
            c.slab([(-.050, -.052), (.050, -.052), (.058, -.010), (.046, .046), (-.046, .046), (-.058, -.010)], .058, LEATHER, .016, 40); c.slab([(-.056, .054), (.056, .054), (.056, .004), (0, -.020), (-.056, .004)], .072, TAN, .010, 40)
            with c.use(mat="metal"): stud(c, move(0, -.036, .0), .011, IRON)
    # quilted skirt, trousers with patches
    l = Suit("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    trousers(l, BROWN, True)
    skirt = [(z, w, d, y, q, 360 - q) for z, w, d, y, q in curve([(.925, .206, .160, .020, 7), (.84, .246, .196, .020, 7), (.76, .262, .208, .018, 9), (.685, .274, .218, .015, 12)], 2)]
    odd = lambda u, v: (round(u * 18) + round(v * 6)) % 2; shell(l, skirt, 18, lambda u, v: shade(stitch[odd(u, v)], 1.05 - .22 * v), .014, 70, .012)
    rim(l, [(.683, .278, .222, .015, lerp(12, 348, i / 16)) for i in range(17)], .014, NAVY)
    for i in (0, 5): rim(l, [(z, w + .006, d + .006, y, q[i > 0]) for z, w, d, y, *q in skirt], .010, NAVY)
    with l.use(mat="leather"):
        with l.use(both=True):
            shaped(l, "leg", [(.415, .026, -46, 46), (.45, .034, -60, 60), (.485, .037, -64, 64), (.52, .034, -60, 60), (.555, .024, -46, 46)], 6, lambda u, v: shade(LEATHER, 1.12 - .2 * abs(v - .5)), None, .014, TAN, "o", .005)
            l.trim("leg", [(.535, a, .026) for a in range(0, 360, 36)], .008, DARK, 3, 1, True)
    # boots with a turned-down top, a strap over the instep and one round the ankle
    f = Suit("feet", b, ("skin_feet",)); f.mat = "leather"; shoe(f, LEATHER, .082); shaft(f, [(.065, .088), (.10, .080), (.16, .084), (.24, .100), (.33, .108)], LEATHER, TAN)
    over(f, -.205, -.140, .006, shade(LEATHER, .74)); over(f, -.075, -.035, .009, DARK)
    with f.use(both=True):
        with f.use(bone="lowerleg", at=move(.121, .010, 0)): f.lathe([(.104, .345, TAN), (.112, .340, TAN), (.120, .300, TAN), (.119, .268, shade(TAN, .8)), (.106, .268, DARK), (.104, .345, TAN)], TAN, 9); f.lathe([(.086, .112), (.097, .116), (.097, .140), (.086, .144), (.086, .112)], DARK, 9)
        with f.use(bone="lowerleg"): buckle(f, move(.121, -.092, .128), .018, .017, IRON, .005)
    # an iron longsword that has seen three masters
    m = Suit("main", b)
    with m.use(at=m.hand(), bone="hand"):
        grip(m, -.17, .085, .0185, DARK, LEATHER, 6)
        with m.use(mat="metal"):
            forged(m, [(.09, .043, .030), (.22, .042, .029), (.300, .042, .028), (.312, .042, .028, .011), (.330, .042, .028), (.52, .040, .026), (.532, .040, .026, .008), (.548, .040, .026), (.68, .039, .025)], IRON, STEEL, shade(IRON, .62)); forged(m, [(.68, .039, .025), (.82, .036, .023), (.90, .024, .017), (.95, .001, .004)], IRON, STEEL, shade(IRON, .80), .9)
            m.sweep([(-.150, 0, .098), (-.120, 0, .094), (0, 0, .090), (.120, 0, .094), (.150, 0, .098)], [.019, .013, .018, .013, .019], shade(IRON, .72), 6, 2)
            with m.use(at=move(0, 0, -.200) @ turn(x=90)): m.lathe([(.001, -.020), (.022, -.020), (.037, -.010), (.037, .010), (.022, .020), (.001, .020)], shade(IRON, .78), 12)
        with m.use(mat="cloth"):          # a red rag round the root of the blade, as on its icon
            for i in range(3): m.sweep([(math.cos(math.tau * j / 8) * .046, math.sin(math.tau * j / 8) * .021, .122 + .020 * i + .006 * math.cos(math.tau * j / 8)) for j in range(8)], .011, shade(RAG, (1, .8, .95)[i]), 3, 1, True)
            for x, z in ((.022, .27), (-.004, .25)): m.sweep([(.030, -.020, .145), (.024 + x, -.036, .19), (.018 + x, -.030, z)], [.008, .016, .013], [shade(RAG, .7), RAG, RAG], 4, 2, flat=.35, up=(0, 1, 0))
    return [c, l, f, m]

# ---------- class 2: the knight ----------
def two(b):
    # open helm with its visor up and a panache
    h = Suit("head", b, CLOSED); wall = [(1.655, .262, .262, .02, 62, 298), (1.72, .285, .292, .01, 50, 310), (1.82, .296, .306, .010, 48, 312), (1.950, .292, .302, .010, 48, 312)]
    with h.use(mat="metal", bone="head"):
        shell(h, wall, 14, STEEL); helm(h, .298, .308, .275, STEEL, GOLD, .024, BLUE)
        with h.use(mat="cloth"): shell(h, [(z, w - .013, d - .013, y, p - 3, q + 3) for z, w, d, y, p, q in wall], 8, NAVY, .010)
        for i in (4, 5): rim(h, [(r[0], r[1] + .006, r[2] + .006, r[3], r[i]) for r in wall], .013, GOLD)
        rim(h, [(1.655, .268, .268, .02, lerp(62, 112, i / 4)) for i in range(5)], .012, GOLD); rim(h, [(1.655, .268, .268, .02, lerp(248, 298, i / 4)) for i in range(5)], .012, GOLD)
        def visor(u, v, out=0.0): q = math.radians(lerp(-80, 80, u)); e = math.radians(lerp(20, 50, v) - 6 * abs(2 * u - 1)); k = 1 + .10 * math.exp(-(q / .28) ** 2); return (math.sin(q) * math.cos(e) * (.336 + out), .010 - math.cos(q) * math.cos(e) * (.348 + out) * k, 1.940 + math.sin(e) * (.350 + out))
        plate(h, visor, 16, 2, lambda u, v: shade(STEEL, 1.0 - .14 * v), .016, 45, False); h.sweep([visor(i / 16, 0) for i in range(17)] + [visor(1, .5)] + [visor(1 - i / 16, 1) for i in range(17)] + [visor(0, .5)], .011, GOLD, 3, 1, True)
        with h.use(mat="matte"):
            for s in (1, -1): h.sweep([visor(.5 + s * q, .60, .006) for q in (.07, .14, .21, .28)], .011, DARK, 4, 1, flat=.8); [stud(h, Matrix.Translation(visor(.5 + s * q, .27, .010)) @ turn(z=160 * s * q), .008, DARK) for q in (.08, .13, .18, .23)]
        with h.use(at=move(0, -.345, 1.975) @ turn(x=-4)): h.slab(star(7, .072, .040, -90, 90), .018, GOLD, 0)
        with h.use(both=True, at=move(.318, .02, 1.865) @ turn(z=90)): h.slab(star(8, .066, .050), .030, GOLD, 0); stud(h, move(0, -.014, 0), .030, STEEL)
        with h.use(both=True): [stud(h, move(math.sin(math.radians(a)) * .292, .012 - math.cos(math.radians(a)) * .300, 1.700) @ turn(z=a), .011, GOLD) for a in (66, 92)]
        with h.use(at=move(0, .135, 2.195) @ turn(x=-24)): h.lathe([(.042, -.03), (.046, .02), (.034, .055), (.040, .075), (.001, .075)], GOLD, 10)
    with h.use(bone="plume", mat="matte"):
        for x, z, L, c in ((-.15, -.10, .92, (NAVY, BLUE)), (.15, -.10, .92, (NAVY, BLUE)), (-.09, -.03, 1.0, (BLUE, SKY)), (.09, -.03, 1.0, (BLUE, SKY)), (0, .03, 1.06, (SKY, SNOW))):
            h.sweep([(x * .10, .11, 2.25), (x * .45, .10, 2.37 + z), (x * .9, .22 * L, 2.47 + z), (x * 1.25, .40 * L, 2.38 + z), (x * 1.4, .52 * L, 2.19 + z), (x * 1.3, .55 * L, 2.02 + z)], [.018, .046, .072, .074, .055, .004], [c[0], c[0], c[1], c[1]], 5, 2, flat=.42)
    # mail; a fluted breastplate with a blue plackart over which the sun rises; three-plated shoulders, the left one stronger
    c = Suit("chest", b, ("under_chest", "skin_torso", "skin_arms")); c.mat = "cloth"
    tube(c, "arm", [(t, .012, NAVY) for t in (.13, .20, .27, .50, .82)], 8); shaped(c, "torso", [(.862, .033, -180, 180), (.905, .027, -180, 180), (.955, .017, -180, 180), (1.12, .009, -180, 180)], 14, NAVY, None, .010)
    with c.use(mat="metal"):
        with c.use(both=True): quilt(c, "arm", evenly(.36, .50, 5, .020), 10, MAIL, .006, -90, 270)
        for t, q in ((.965, .032), (1.005, .035), (1.045, .038)): shaped(c, "torso", [(t, q + .006, -180, 180), (t + .055, q - .006, -180, 180)], 14, shade(STEEL, .88), None, .012, GOLD, "a", .007)
        with c.use(bone="chest"):
            shaped(c, "torso", [(1.075, .050, -180, 180), (1.12, .048, -180, 180), (1.19, .050, -180, 180), (1.26, .052, -180, 180), (1.33, .054, -180, 180), (1.39, .048, -180, 180), (1.46, .028, -180, 180)], 20, lambda u, v: shade(STEEL, .86 + .18 * v), breast, .018, GOLD, "a", .013)
            shaped(c, "torso", [(1.080, .066, -76, 76), (1.13, .066, -64, 64), (1.18, .068, -42, 42), (1.215, .070, -22, 22), (1.245, .071, -4, 4)], 16, lambda u, v: blend(BLUE, SKY, v * .6), breast, .012, GOLD, "o", .009)
            shaped(c, "torso", [(1.425, .046, -180, 180), (1.47, .044, -180, 180), (1.51, .036, -180, 180), (1.56, .048, -180, 180)], 14, STEEL, None, .014, GOLD, "az", .010); studs(c, "torso", [(1.455, a, .056) for a in (-60, -30, 30, 60)], .010, GOLD)
            badge(c, star(9, .125, .070, -100, 100, .8), 1.250, .080); badge(c, star(8, .078, .052, -100, 100), 1.250, .094, PALE, .008)
        for s, k in ((1, 1.12), (-1, 1.0)):
            with c.use(at=Matrix.Scale(s, 4, (1, 0, 0)) @ HIP @ move(.035 + .01 * (s > 0), 0, .012), bone="upperarm"):
                cap(c, (.145 * k, .144 * k, .145 * k), -54, -22, STEEL, -118, 118, 9, 1, GOLD, rr=.008, wave=8); cap(c, (.158 * k, .156 * k, .146 * k), -30, 10, BLUE, -118, 118, 9, 1, GOLD, rr=.009, wave=8)
                f = cap(c, (.166 * k, .162 * k, .138 * k), 4, 88, lambda u, v: shade(STEEL, .88 + .16 * v), n=16, m=3, trim=GOLD, rr=.012)
                q = V(f(.5, .40)); w = q.normalized()
                if s > 0:      # the shoulder that goes first bears the sun
                    with c.use(at=Matrix.Translation(q * 1.02) @ turn(z=90) @ turn(x=-math.degrees(math.asin(w.z)))): c.slab(star(10, .076, .052), .018, GOLD, .003); stud(c, move(0, -.008, 0), .036, BLUE)
        with c.use(both=True):
            shaped(c, "arm", [(.455, .036, 20, 250), (.52, .058, 20, 250), (.585, .036, 20, 250)], 7, STEEL, None, .014, GOLD, "az", .008)
            with c.use(at=spot(c, "arm", .52, 90, .062)): c.slab(star(8, .054, .042), .014, GOLD, 0); stud(c, move(0, -.006, 0), .022, BLUE)
        for a in range(40, 330, 40):
            with c.use(at=spot(c, "torso", .945, a, .056)): c.slab([(-.022, -.026), (.022, -.026), (.022, .026), (-.022, .026)], .012, GOLD, 0)
        with c.use(at=spot(c, "torso", .945, 0, .062)): c.slab(star(10, .056, .046), .018, GOLD, .004); stud(c, move(0, -.008, 0), .026, PALE)
    belt(c, .945, .036, .026, LEATHER, DARK)
    # gauntlets
    a = Suit("hands", b, ("skin_hands",)); mitten(a, shade(STEEL, .84), STEEL, GOLD, BLUE)
    # trousers, mail skirt, thigh and knee plates, tassets, a blue panel in front
    l = Suit("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    trousers(l, NAVY)
    with l.use(mat="metal"):
        odd = lambda u, v: MAIL[(round(u * 22) + round(v * 4)) % 2]; shell(l, [(lerp(.915, .665, i / 6), lerp(.206, .250, i / 6), lerp(.160, .200, i / 4), .016, 18, 342) for i in range(5)], 22, odd, .008, 70, .006)
        with l.use(both=True, bone="upperleg"):
            shaped(l, "leg", [(.545, .024, -75, 135), (.60, .024, -75, 135), (.68, .030, -60, 135)], 7, STEEL, lambda t, a: .010 * math.exp(-((a - 20) / 14) ** 2), .014, GOLD, "a", .008)
            for t, q in ((.665, .088), (.735, .074), (.805, .060)): shaped(l, "torso", [(t, q, 32, 114), (t + .085, q - .022, 34, 112)], 5, STEEL if t != .735 else BLUE, lambda t, a: .010 * math.exp(-((a - 72) / 14) ** 2), .014, GOLD, "a", .008)
    poleyn(l, STEEL, GOLD); tabard(l, .115, .47, BLUE, GOLD); sunrise(l, .064, -.206, .615, 0, "apron", False)
    # greaves
    f = Suit("feet", b, ("skin_feet",))
    with f.use(mat="metal"): greaves(f, STEEL, shade(STEEL, .8), GOLD, .02)
    # cape with the rising sun
    k = Suit("back", b); cloak(k, [(1.485, .175, .150, .10), (1.36, .235, .205, .06), (1.00, .275, .250, .03), (.62, .325, .285, .02), (.30, .360, .335, .02)], (BLUE, NAVY), SKY, .024); clasp(k, GOLD, BLUE); sunrise(k, .19, .292, 1.00, 180, "cape")
    # a bastard sword: blued root, golden sun, arms that end in leaves
    m = Suit("main", b)
    with m.use(at=m.hand(), bone="hand"):
        grip(m, -.225, .085, .0195, NAVY, GOLD, 7)
        with m.use(mat="metal"):
            forged(m, [(.09, .050, .036), (.20, .050, .035), (.24, .056, .034), (.30, .051, .033), (.62, .047, .030)], STEEL, WHITE, BLUE); forged(m, [(.62, .047, .030), (.92, .043, .026), (1.03, .030, .020), (1.10, .001, .004)], STEEL, WHITE, shade(STEEL, .82), .85)
            m.sweep([(-.195, 0, .150), (-.165, 0, .118), (-.10, 0, .098), (0, 0, .092), (.10, 0, .098), (.165, 0, .118), (.195, 0, .150)], [.007, .017, .015, .022, .015, .017, .007], GOLD, 6, 2)
            for s in (1, -1):
                with m.use(at=move(.150 * s, 0, .108) @ turn(y=20 * s)): m.ball((.020, .020, .020), GOLD, 8, 3)
                with m.use(at=move(0, 0, .098) @ turn(z=0 if s > 0 else 180)): m.slab(star(9, .070, .044, -90, 90), .050, GOLD, 0); stud(m, move(0, -.024, .010), .020, BLUE)
            m.lathe([(.024, -.232), (.030, -.226), (.030, -.214), (.024, -.208), (.024, -.232)], GOLD, 10)
            with m.use(at=move(0, 0, -.268) @ turn(x=90)): m.lathe([(.001, -.024), (.024, -.024), (.044, -.012), (.044, .012), (.024, .024), (.001, .024)], GOLD, 14)
            for s in (1, -1): stud(m, move(0, -.022 * s, -.268) @ turn(z=0 if s > 0 else 180), .020, BLUE)
    return [h, c, a, l, f, k, m]

# ---------- class 3: the paladin-king ----------
def wing(g, first, second, w, a0, a1, colors, gilt, bend=.06):
    """Two layers of plumes fanned from the origin, from angle a0 (0 is up) towards +X; a golden root holds them. second: the short ones lying in front."""
    for lengths, y, k, c in ((first, 0, 1.0, colors), (second, -.026, .92, colors[1:] + colors[-1:])):
        for i, L in enumerate(lengths):
            q = i / (len(lengths) - 1)
            with g.use(at=move(.014 * i, y - .006 * i, -.030 * i) @ turn(y=lerp(a0, a1, q))): feather(g, L, w * k, c, bend)
    if gilt:
        for i in range(3):
            with g.use(at=move(.012 * i, -.046, -.020 * i) @ turn(y=lerp(a0 + 6, a1 - 4, i / 2))): spike(g, first[0] * .30, w * .55, .030, gilt)
PLUMES = [rgb("a9b9d8"), rgb("dfe6f5"), SNOW, SNOW]
def three(b):
    # winged crown helm
    h = Suit("head", b, CLOSED); wall = [(1.640, .272, .268, .02, 58, 302), (1.72, .290, .297, .01, 46, 314), (1.82, .299, .308, .010, 48, 312), (1.950, .294, .304, .010, 48, 312)]
    with h.use(mat="metal", bone="head"):
        with h.use(mat="matte"): shell(h, wall, 14, lambda u, v: shade(WHITE, .90 + .10 * v)); helm(h, .300, .310, .290, WHITE, GOLD, .030)
        with h.use(mat="cloth"): shell(h, [(z, w - .013, d - .013, y, p - 3, q + 3) for z, w, d, y, p, q in wall], 8, NAVY, .010)
        with h.use(mat="matte"):
            for i in (4, 5): rim(h, [(r[0], r[1] + .006, r[2] + .006, r[3], r[i]) for r in wall], .015, GOLD)
            for s in (1, -1): rim(h, [(1.640, .279, .275, .02, s * a) for a in (58, 72, 86, 100, 114)], .013, GOLD)
            for a, L in ((-78, .12), (-52, .16), (-26, .20), (0, .31), (26, .20), (52, .16), (78, .12)):
                q = math.radians(a)
                with h.use(at=move(math.sin(q) * .322, .010 - math.cos(q) * .334, 1.975 + .03 * (a == 0)) @ turn(z=a) @ turn(x=4)):
                    spike(h, L, .050 if a == 0 else .036, .030, GOLD, PALE)
                    if a:
                        with h.use(mat="metal"): stud(h, move(0, -.018, .010), .015, BLUE)
            for s in (1, -1):      # three blue panels' edges over the skull
                h.sweep([(math.sin(math.radians(s * 42)) * r * .306, .010 - math.cos(math.radians(s * 42)) * r * .316, 1.940 + z * .292) for r, z in DOME[1:6]], .009, GOLD, 3, 1); h.sweep([(math.sin(math.radians(s * 138)) * r * .306, .010 - math.cos(math.radians(s * 138)) * r * .316, 1.940 + z * .292) for r, z in DOME[0:6]], .009, GOLD, 3, 1)
            with h.use(both=True, at=move(.318, .030, 1.895) @ turn(z=48)): wing(h, (.60, .53, .45, .36, .27), (.36, .31, .25, .19), .056, 8, 78, PLUMES, GOLD)
        with h.use(both=True, at=move(.322, .012, 1.870) @ turn(z=90)): h.slab(star(10, .074, .056), .034, GOLD, 0); stud(h, move(0, -.016, 0), .034, BLUE)
    with h.use(bone="head", mat="glow", at=move(0, -.362, 2.012) @ turn(x=4)): h.gem(.030, .062, LIGHT, 6, .8)
    # white breastplate with the winged sun over blue, shoulders on which the sun comes up
    c = Suit("chest", b, ("under_chest", "skin_torso", "skin_arms")); c.mat = "cloth"
    tube(c, "arm", [(t, .012, NAVY) for t in (.13, .20, .27, .50, .82)], 8); shaped(c, "torso", [(.862, .033, -180, 180), (.905, .027, -180, 180), (.955, .017, -180, 180), (1.12, .009, -180, 180)], 14, NAVY, None, .010)
    with c.use(mat="metal"):
        with c.use(both=True): quilt(c, "arm", evenly(.36, .50, 5, .020), 12, (rgb("9a7430"), GOLD), .006, -90, 270)
        with c.use(mat="matte"):
            for i, (t, q) in enumerate(((.965, .034), (1.005, .037), (1.045, .040))): shaped(c, "torso", [(t, q + .006, -180, 180), (t + .055, q - .006, -180, 180)], 14, (WHITE, BLUE, WHITE)[i], None, .012, GOLD, "a", .008)
            with c.use(bone="chest"):
                shaped(c, "torso", [(1.075, .052, -180, 180), (1.12, .050, -180, 180), (1.19, .053, -180, 180), (1.26, .056, -180, 180), (1.33, .058, -180, 180), (1.39, .050, -180, 180), (1.46, .030, -180, 180)], 20, lambda u, v: shade(WHITE, .86 + .16 * v), breast, .018, GOLD, "a", .015)
                shaped(c, "torso", [(1.080, .068, -72, 72), (1.13, .068, -58, 58), (1.17, .070, -36, 36), (1.20, .072, -16, 16), (1.215, .073, -4, 4)], 16, lambda u, v: blend(BLUE, SKY, v * .6), breast, .012, GOLD, "o", .010)
                for s in (1, -1): c.trim("torso", [(t, s * a, .072 + breast(t, a)) for t, a in ((1.20, 66), (1.27, 64), (1.34, 54), (1.395, 38), (1.415, 20))], .008, GOLD, 4, 2)
                shaped(c, "torso", [(1.425, .050, -180, 180), (1.47, .048, -180, 180), (1.52, .042, -180, 180), (1.575, .060, -180, 180)], 16, lambda u, v: (WHITE, BLUE, BLUE, WHITE)[round(v * 3)], None, .014, GOLD, "az", .013)
                badge(c, rays([.140, .085, .215, .200, .165, .080, .115], .058), 1.275, .082); badge(c, rays([.098, .062, .150, .138, .110, .058, .080], .052), 1.275, .098, PALE, .008)
        with c.use(both=True):
            with c.use(at=HIP @ move(.045, 0, .0), bone="upperarm", mat="matte"): cap(c, (.150, .150, .160), -62, -32, WHITE, -118, 118, 9, 1, GOLD, rr=.009, wave=8); cap(c, (.164, .162, .160), -42, -8, BLUE, -118, 118, 9, 1, GOLD, rr=.010, wave=8)
            with c.use(at=move(.318, 0, 1.452) @ turn(y=8), bone="chest", mat="matte"):     # these stay on the breastplate: the arm moves under them and leaves the head free
                cap(c, (.240, .212, .150), -8, 88, lambda u, v: shade(WHITE, .88 + .14 * v), n=16, m=3, trim=GOLD, rr=.017); cap(c, (.246, .218, .160), 30, 87, lambda u, v: blend(BLUE, NAVY, v), n=16, m=2, trim=GOLD, rr=.012)
                for a, L in ((-72, .17), (-36, .22), (0, .29), (36, .22), (72, .17)):
                    q = math.radians(a)
                    with c.use(at=move(.030 + math.cos(q) * .085, math.sin(q) * .085, .150) @ turn(z=a) @ turn(y=38)): spike(c, L, .046, .034, GOLD, PALE)
                with c.use(at=move(.040, 0, .150)): c.ball((.092, .092, .052), GOLD, 12, 2, 0)
                with c.use(mat="glow", at=move(.040, 0, .188)): c.ball((.050, .050, .030), LIGHT, 10, 2, 0)
            with c.use(mat="matte"): shaped(c, "arm", [(.455, .038, 20, 250), (.52, .060, 20, 250), (.585, .038, 20, 250)], 7, WHITE, None, .014, GOLD, "az", .010)
        for a in range(36, 330, 36):
            with c.use(at=spot(c, "torso", .945, a, .058)): c.slab([(-.024, -.028), (.024, -.028), (.024, .028), (-.024, .028)], .014, GOLD, 0); stud(c, move(0, -.005, 0), .013, BLUE)
        with c.use(at=spot(c, "torso", .945, 0, .064), mat="matte"): c.slab(star(12, .078, .060), .020, GOLD, 0)
    belt(c, .945, .036, .028, WHITE, GOLD)
    with c.use(mat="glow"):
        with c.use(bone="chest", at=move(0, -b.radius("torso", 1.275, 0) - .106, 1.275) @ turn(x=90)): c.ball((.040, .040, .024), LIGHT, 12, 3, 0)
        with c.use(at=spot(c, "torso", .945, 0, .074) @ turn(x=90)): c.ball((.030, .030, .018), LIGHT, 10, 2, 0)
    # gauntlets, a golden plume on each cuff
    a = Suit("hands", b, ("skin_hands",)); mitten(a, STEEL, WHITE, GOLD, BLUE, "matte")
    with a.use(both=True, mat="matte", bone="lowerarm"):
        with a.use(at=move(.672, 0, 1.512) @ turn(y=-60)): spike(a, .17, .032, .022, GOLD, PALE)
    # royal cloth in front and behind, three rows of tassets, thigh and knee plates
    l = Suit("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    trousers(l, NAVY)
    with l.use(mat="matte"):
        with l.use(both=True, bone="upperleg"):
            shaped(l, "leg", [(.545, .026, -75, 135), (.60, .026, -75, 135), (.68, .032, -60, 135)], 7, WHITE, lambda t, a: .010 * math.exp(-((a - 20) / 14) ** 2), .014, GOLD, "a", .009)
            for t, q, col in ((.655, .100, WHITE), (.725, .084, BLUE), (.795, .067, WHITE)):
                shaped(l, "torso", [(t, q, 34, 126), (t + .055, q - .010, 34, 124), (t + .105, q - .026, 36, 120)], 6, lambda u, v: shade(col, .88 + .14 * v), lambda t, a: .014 * math.exp(-((a - 76) / 14) ** 2), .015, GOLD, "a", .011)
                with l.use(at=spot(l, "torso", t + .040, 76, q + .010)): l.slab(star(8, .034, .024), .012, GOLD, 0) if col == BLUE else stud(l, Matrix.Identity(4), .015, BLUE)
    poleyn(l, GOLD, PALE); tabard(l, .130, .34, BLUE, GOLD); sunrise(l, .076, -.208, .575, 0, "apron", False)
    # winged greaves
    f = Suit("feet", b, ("skin_feet",))
    with f.use(mat="matte"): greaves(f, WHITE, STEEL, GOLD, .045, True)
    with f.use(both=True, mat="matte", bone="lowerleg", at=move(.205, .030, .275) @ turn(z=66)): wing(f, (.21, .18, .13), (.12, .09), .030, 12, 78, PLUMES, None, .02)
    # great cape under a collar of ermine, and the sun that stands behind the king
    k = Suit("back", b); cloak(k, [(1.485, .185, .155, .10), (1.36, .260, .215, .06), (1.00, .390, .275, .03), (.58, .510, .330, .02), (.13, .620, .430, .03)], (BLUE, NAVY), rgb("e8dcc0"), .034, 16, .17, waves=4); clasp(k, GOLD, LIGHT, "glow"); sunrise(k, .25, .332, .93, 180, "cape")
    with k.use(bone="chest", mat="fur"):
        ruff = [(-.178, -.050, 1.470), (-.196, .040, 1.492), (-.165, .130, 1.500), (-.090, .185, 1.500), (0, .202, 1.498), (.090, .185, 1.500), (.165, .130, 1.500), (.196, .040, 1.492), (.178, -.050, 1.470)]
        k.sweep(ruff, [.026, .046, .054, .056, .058, .056, .054, .046, .026], [WHITE, SNOW, WHITE, SNOW, WHITE], 7, 1)
        for i, (x, y, z) in enumerate(ruff[1:-1]):
            o = V((x, y - .02, 0)).normalized()
            with k.use(at=Matrix.Translation(V((x, y, z + .018 * (-1) ** i)) + o * .050) @ turn(x=180)): k.blade([(-.010, .007, .010), (.012, .009, .012), (.034, .001, .002)], DARK, DARK)
    with k.use(bone="halo", at=move(0, .43, 1.86)):
        ring = lambda r: [(math.sin(math.tau * i / 30) * r, 0, math.cos(math.tau * i / 30) * r) for i in range(30)]
        with k.use(mat="glow"): k.sweep(ring(.450), .026, LIGHT, 4, 1, True)
        with k.use(mat="matte"): k.sweep(ring(.385), .012, GOLD, 3, 1, True); k.sweep(ring(.495), .011, GOLD, 3, 1, True)
        for i in range(15):
            q = -154 + 22 * i; top = abs(q) < 95; L = (.34 if i % 2 else .20) if top else .08
            with k.use(at=turn(y=q) @ move(0, 0, .505)):
                with k.use(mat="glow"): k.blade([(0, .046 if top else .032, .030), (L * .22, .058 if top else .036, .034), (L, .001, .001)], shade(LIGHT, .82), LIGHT)
    # the sun blade: a greatsword with daylight in it
    m = Suit("main", b)
    with m.use(at=m.hand(), bone="hand"):
        grip(m, -.235, .075, .0205, BLUE, GOLD, 8)
        with m.use(mat="matte"):
            forged(m, [(.09, .054, .044), (.225, .054, .042), (.262, .104, .040), (.330, .076, .038), (.60, .074, .035), (.92, .084, .032), (1.02, .092, .030)], WHITE, SNOW, NAVY, .30, .30); forged(m, [(1.02, .092, .030), (1.10, .064, .026), (1.25, .001, .004)], WHITE, SNOW, shade(WHITE, .9), .95, .30)
            for x in (1, -1): m.sweep([(x * .056, 0, .10), (x * .056, 0, .222), (x * .106, 0, .262), (x * .080, 0, .330), (x * .077, 0, .44), (x * .060, 0, .52)], [.010, .010, .012, .011, .009, .002], GOLD, 4, 1)      # gilded shoulders
        with m.use(mat="glow"):
            m.blade([(.13, .001, .034), (.17, .015, .036), (.34, .015, .034), (.38, .002, .032)], LIGHT, LIGHT)
            for i in range(5): z = .455 + .110 * i; m.blade([(z - .046, .002, .026), (z, .019, .032), (z + .046, .002, .026)], LIGHT, LIGHT)
            m.blade([(.99, .002, .024), (1.04, .017, .034), (1.15, .001, .020)], LIGHT, LIGHT)
        with m.use(mat="matte", at=move(0, 0, .098)):
            m.slab(star(14, .098, .070), .058, GOLD, .006); m.slab(star(14, .072, .054), .072, PALE, 0)
            for s in (1, -1):
                for L, q in ((.25, 66), (.21, 84), (.16, 103)):
                    with m.use(at=turn(y=q * s) @ move(0, 0, .03)): feather(m, L, .030, [GOLD, GOLD, PALE], -.05 * s, .55)
        with m.use(mat="glow", at=move(0, 0, .098)):
            for s in (90, -90):
                with m.use(at=turn(x=s) @ move(0, 0, .034)): m.ball((.036, .036, .020), LIGHT, 12, 2, 0)
        with m.use(mat="matte", at=move(0, 0, -.280)): m.lathe([(.022, .055), (.032, .048), (.026, .036), (.046, .012), (.046, -.012), (.026, -.034), (.012, -.048), (.001, -.066)], GOLD, 12)
        with m.use(mat="glow", at=move(0, 0, -.280)):
            for i in range(4):
                with m.use(at=turn(z=90 * i) @ move(0, -.040, 0) @ turn(x=90)): m.ball((.018, .018, .012), LIGHT, 6, 1, 0)
    return [h, c, a, l, f, k, m]

run("knight", {1: one, 2: two, 3: three}, {1: ("rusty_sword", "main"), 2: ("reinforced_sword", "main")})
