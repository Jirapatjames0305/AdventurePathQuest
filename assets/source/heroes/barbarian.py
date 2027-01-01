"""The Barbarian: young hunter of the clan, clan warrior, beast king of volcano and storm -> assets/characters/hero/barbarian_<n>.glb
Bear and mountain. Nothing of his was made by a smith of the town: hides, bone, rope, planks and hacked iron; then dark blue steel, horn and a
whole bearskin; then basalt with fire in its cracks and the skull of the beast. His slim build gets its mass from fur."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *
import random
FUR, FUR2, FUR3 = [[rgb(h) for h in q.split()] for q in ("5e3c26 8f6038 c49760", "3a2a26 5f4334 97714e", "3a1016 7e1f1c c2461c")]      # what lies under the locks, dark locks, light locks
GILT = rgb("e0a83c")
LEATHER, DARK, HIDE, RED, CORD, WOOD, BONE = rgb("8f4e2c"), rgb("4a2d1f"), rgb("b98a58"), rgb("b02c26"), rgb("d9b070"), rgb("a8703c"), rgb("efe0bd")
STEEL, IRON, EDGE, BRONZE, ROCK, LAVA, CHALK = rgb("7f8896"), rgb("4a5672"), rgb("cfd8e4"), rgb("b87c38"), rgb("263a50"), rgb("e04a00"), rgb("f3ead6")

# ---------- fur ----------
def cling(g, p, gap): q = g.body.tree.find_nearest(V(p)); return q[0] + q[1] * gap, q[1]
def round_(g, limb, t, n, gap, a=0, b=360):
    """n places round a limb, as (point, outward). Between the legs the fur has to lie flat."""
    W = [(lerp(a, b, i / (n if b - a == 360 else n - 1))) for i in range(n)]; out = [(g.body.on(limb, t, q, gap), g.body.way(limb, q)) for q in W]
    return [(p, V((o.x * .15, o.y, o.z)) if limb == "leg" and o.x < 0 else o) for p, o in out]
def tuft(g, p, d, up, l, w, c, curl=.12, tip=1.28):
    """One lock of fur from p towards d: dark at the root, a round ridge towards up, a light point that curls away. Open below: the game draws both faces."""
    d = d.normalized(); up = (up - d * up.dot(d)).normalized(); s = d.cross(up) * w; m = p + d * l * .42 + up * l * .05; P = [p - s * .7, p + s * .7, p + up * w * .55, m - s, m + s, m + up * w * .75, p + d * l + up * l * curl]
    if g.slot == "feet": P = [V((max(q.x, .006), q.y, q.z)) for q in P]      # each foot keeps to its own side
    with g.use(mat="fur"): g.solid(P, [[0, 2, 5, 3], [1, 4, 5, 2], [3, 5, 6], [4, 6, 5]], [shade(c, .62)] * 3 + [shade(c, .92)] * 2 + [shade(c, 1.04), shade(c, tip)], 75)
def fur(g, places, d, l, w, c, lift=.25, seed=1, curl=.12, tip=1.28):
    """A lock at each (point, outward), all combed towards d, no two quite the same."""
    r = random.Random(seed)
    for q, n in places:
        e = V(d) - n * n.dot(V(d)); side = e.cross(n).normalized(); tuft(g, q, e.normalized() + n * lift + side * r.uniform(-.16, .16), n, l * r.uniform(.82, 1.18), w * r.uniform(.9, 1.12), shade(c, r.uniform(.88, 1.12)), curl, tip)
def coat(g, limb, rows, d, cs, lift=.2, tip=1.28):
    """Rows of locks, one over the other, each set between those of the row below. rows: (t, how many, gap, length, width, which colour[, from, to])."""
    for i, (t, n, gap, l, w, c, *ab) in enumerate(rows): a, b = ab or (180 / n * (i % 2), 360 + 180 / n * (i % 2)); fur(g, round_(g, limb, t, n, gap, a, b), d, l, w, cs[c], lift, i * 7 + n, tip=tip)

# ---------- straps, ropes, seams, horn ----------
def strap(g, points, w, color, gap=.008, thick=.012, k=4, seam=None):
    """A flat band laid over the skin along rough points; seam: colour of the stitches along both its edges."""
    path = [V(q) for q in curve(points, k)]; n = len(path) - 1
    def f(u, v): i = round(u * n); d = path[min(i + 1, n)] - path[max(i - 1, 0)]; q, m = cling(g, path[i], 0); return cling(g, q + d.cross(m).normalized() * w * (v - .5), gap)[0]
    with g.use(mat="leather"): g.sheet(f, n, 2, lambda u, v: shade(color, 1.1 if v == .5 else .82), thick)
    if seam:
        for i in range(1, n, 2):
            for v in (.14, .86): a = f(i / n, v); d = (f((i + 1) / n, v) - a) * .42; m = cling(g, a, 0)[1] * (thick * .5 + .001); g.sweep([a + m - d, a + m + d], .005, seam, 3, 1)
def rope(g, points, r, color, k=3, closed=False, sides=4):
    """Twisted cord: every other ring thinner and darker."""
    rows = curve(points, k) if k > 1 else points; n = len(rows)
    with g.use(mat="cloth"): g.sweep(rows, [r * (1 if i % 2 else .82) for i in range(n)], [shade(color, 1.08 if i % 2 else .66) for i in range(n)], sides, 1, closed)
def lash(g, z, w, r, color, turns=3, cross=True):
    """Cord wound round a haft at height z of `at`, with a cross on top."""
    for i in range(turns): h = z + (i - (turns - 1) / 2) * r * 1.9; g.lathe([(w, h - r), (w + r, h - r * .5), (w + r, h + r * .5), (w, h + r)], shade(color, 1.05 if i % 2 else .85), 6)
    if cross:
        for s in (1, -1):
            for y in (1, -1): g.sweep([(-w * s, y * w, z - turns * r * 1.5), (0, y * (w + r * 1.4), z), (w * s, y * w, z + turns * r * 1.5)], r * .8, color, 4, 1)
def horn(g, path, r, cs, k=4, ridge=0.0, sides=7, up=(0, 1, 0)):
    """Horn, tusk, claw; ridge: rings that fade towards the point."""
    rows = curve([(*p, q) for p, q in zip(path, r)], k); n = len(rows); g.sweep([q[:3] for q in rows], [q[3] * (1 + ridge * (1 if i % 2 else -1) * (1 - i / n)) for i, q in enumerate(rows)], cs, sides, 1, up=up)
def fang(g, l, r, color=BONE): horn(g, [(0, 0, .01), (0, -l * .16, -l * .45), (0, .02 * l, -l)], [r, r * .85, .001], [shade(color, .7), color, shade(color, 1.05)], 1, sides=4)      # hangs from the origin, bent to the front
def stud(g, p, d, r, color, h=.6):
    with g.use(at=Matrix.Translation(p) @ V(d).to_track_quat("Z", "Y").to_matrix().to_4x4()): g.solid([(math.cos(a) * q, math.sin(a) * q, z) for q, z in ((r, -r * .3), (r * .62, r * h)) for a in (math.tau * i / 5 for i in range(5))], [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i] for i in range(5)] + [list(range(5, 10))], [shade(color, .8)] * 5 + [shade(color, 1.1)] * 5, 60)
def feather(g, l, w, color, tip):
    """Stands on the origin of `at`, bent back."""
    def f(u, v): q = math.sin(math.pi * min(1, .12 + v * .88)) ** .7 * (1 - .25 * v); return ((u - .5) * 2 * w * q, .16 * l * v * v + abs(u - .5) * w * .5, l * (v + .06 * abs(u - .5) * -2))
    g.sheet(f, 2, 6, lambda u, v: tip if v > .66 else color if u != .5 else shade(color, .8), .008)
def paw(g, k, color, thick=.012, toes=True):
    """The bear's print, his emblem: flat in x-z, facing -y. The claws are long and sharp."""
    e = .003 if k > .15 else 0
    if toes != "only": g.slab([(x * k, z * k) for x, z in ((-.42, -.32), (-.16, -.46), (.16, -.46), (.42, -.32), (.36, .0), (.0, .14), (-.36, .0))], thick, color, e)
    for x, z, a in ((-.52, .16, 24), (-.19, .38, 8), (.19, .38, -8), (.52, .16, -24)):
        with g.use(at=move(x * k, 0, z * k) @ turn(y=-a)): g.slab([(-.13 * k, -.1 * k), (0, -.16 * k), (.13 * k, -.1 * k), (.11 * k, .10 * k), (0, .50 * k), (-.11 * k, .10 * k)], thick, color, e)
def gash(g, l, w, color, thick): g.slab([(0, -l / 2), (w * .5, -l * .1), (w * .35, l * .25), (0, l / 2), (-w * .5, l * .12), (-w * .3, -l * .25)], thick, color, 0)
def slashes(g, places, l, w):
    """War paint: finger-wide strokes, red with chalk beside it, so that it shows on any skin. places: (x, z, lean)."""
    for x, z, a in places:
        t = math.radians(a); d, n = V((math.sin(t), math.cos(t))) * l / 2, V((math.cos(t), -math.sin(t))) * w
        for o, c, k in ((0, RED, 1), (1.05, CHALK, .55)): m = V((x, z)) + n * o; g.patch([tuple(m - d * k), tuple(m - d * k * .4 + n * .5 * k), tuple(m + d * k * .5 + n * .45 * k), tuple(m + d * k), tuple(m + d * k * .4 - n * .5 * k), tuple(m - d * k * .5 - n * .45 * k)], c, .002, .004)

# ---------- stone ----------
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
        big = rnd.uniform(.97, 1.10); k = len(poly); mid = (sum(p[0] for p in poly) / k, sum(p[1] for p in poly) / k); inner = [(lerp(mid[0], a, .72), lerp(mid[1], b, .72)) for a, b in poly]
        at = lambda a, b, h: V([q * z for q, z in zip((s + u * a + w * b).normalized() * h, r)])
        P = [at(*p, .72) for p in poly] + [at(*p, big * .95) for p in poly] + [at(*p, big * 1.03) for p in inner] * (max(r) > .15) + [at(*mid, big * 1.07)]; tone = shade(color, rnd.uniform(.85, 1.2)); m = len(P) - 1 - k      # small ones have no bevel
        F = [list(range(k))] + [[h + i, h + (i + 1) % k, h + k + (i + 1) % k, h + k + i] for h in range(0, m, k) for i in range(k)] + [[m + i, m + (i + 1) % k, m + k] for i in range(k)]
        g.solid(P, F, [blend(shade(tone, .5), LAVA, .35)] * k + [shade(tone, .9)] * k + [shade(tone, 1.12)] * (m - k) + [shade(tone, 1.25)], 0)
    with g.use(mat="glow"): g.ball([q * .82 for q in r], LAVA, 8, 2, cut)
    with g.use(at=Matrix.Diagonal((*r, 1))): g.lathe([(.88, cut - .06), (.88, cut + .03)], shade(color, .6), 8)
def vein(g, pts, w, back=False):
    """Fire under the skin: a crack that narrows to its ends. pts: (x, z)."""
    n = len(pts); L, R = [], []
    for i, (x, z) in enumerate(pts): a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]; d = V((b[0] - a[0], b[1] - a[1])).normalized(); q = w * math.sin(math.pi * (i + .15) / (n - .7)) * .5 + .0015; L.append((x - d.y * q, z + d.x * q)); R.append((x + d.y * q, z - d.x * q))
    with g.use(mat="glow"): g.patch(L + R[::-1], LAVA, .002, .004, back=back)

# ---------- hacked iron ----------
def loft(g, rows, smooth=22):
    """A plate that changes its thickness. rows: (points (x, z), half its thickness (or one for each point), colour), all with as many points."""
    n = len(rows[0][0]); P, C, F = [], [], []; at = lambda i, j, s: (i * n + j) * 2 + s
    for q, t, c in rows:
        for j, (x, z) in enumerate(q): h = t[j] if isinstance(t, tuple) else t; P += [(x, -h, z), (x, h, z)]; C += [c, c]
    for i in range(len(rows) - 1):
        for j in range(n - 1): F += [[at(i, j, s), at(i + 1, j, s), at(i + 1, j + 1, s), at(i, j + 1, s)] for s in (0, 1)]
        F += [[at(i, j, 0), at(i + 1, j, 0), at(i + 1, j, 1), at(i, j, 1)] for j in (0, n - 1)]
    for i in (0, len(rows) - 1): F += [[at(i, j, 0), at(i, j + 1, 0), at(i, j + 1, 1), at(i, j, 1)] for j in range(n - 1)]
    g.solid(P, F, C, smooth)
def bit(g, E, neck, thick, color, edge, hot=False, grind=.80, bow=1.8):
    """An axe blade towards +x of `at`, hollow above and below, ground to an edge. E: the cutting edge from top to bottom, with its notches."""
    n = len(E); soft = [V(q) for q in E]
    for _ in range(3): soft = [soft[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(soft, soft[1:], soft[2:])] + [soft[-1]]      # inside, the blade does not know of its notches
    at = lambda s: [(lerp(.015, x, s), lerp(lerp(neck, -neck, j / (n - 1)), z, s ** bow)) for j, (x, z) in enumerate(E if s == 1 else soft)]
    with g.use(mat="metal"):
        loft(g, [(at(0), thick * .5, shade(color, .7)), (at(.38), thick * .44, shade(color, .92)), (at(grind), thick * .34, shade(color, 1.12)), (at(grind + .03), thick * .20, shade(color, .8))])
        with g.use(mat="glow" if hot else None): loft(g, [(at(grind), thick * .24, shade(edge, .82)), (at(1), .0015, shade(edge, 1.08))])
def haft(g, side="right"): k = 1 if side == "right" else -1; return g.hand(side) @ turn(x=20 * k) @ turn(z=-45 * k)      # an axe lies aslant in the fist, its flat turned half upwards; its blade is +x
ON_ARM = move(.86, 0, GRIP.z) @ turn(x=45) @ move(0, 0, .135) @ turn(x=-90) @ turn(y=-90)      # a shield lies in x-z here, facing half outwards, half forwards

# ---------- round the hips, on the feet ----------
def hip(a, z, out=0.0): q = math.radians(a); t = (.95 - z) / .35; return V((math.sin(q) * (lerp(.190, .262, t) + out), -math.cos(q) * (lerp(.158, .205, t) + out) + .012, z))
JAG = (0, .8, .15, 1, .3, .7, -.1, .9, .2)
def hide(g, a, b, z0, z1, color, out=0.0, jag=.03, n=6, rows=3, mat="leather", thick=.012, seed=0, dark=.35):
    """A hanging panel between two angles, following the hips, with a torn hem, darker towards it."""
    def f(u, v): return hip(lerp(a, b, u), lerp(z0, z1 + jag * JAG[(round(u * n) + seed) % 9], v), out + .006 * math.sin(u * 9 + seed) * v)
    with g.use(mat=mat): g.sheet(f, n, rows, (lambda u, v: color(u, v)) if callable(color) else lambda u, v: shade(color, 1.12 - dark * v), thick)
    return f
def tasset(g, a, b, z0, z1, out, point, color, rim):
    """An iron plate over the thigh, hammered to a point, with a raised rim and three studs."""
    f = lambda u, v: hip(lerp(a, b, u), lerp(z0, z1, v) - point * v * (1 - abs(2 * u - 1)), out + .008 * (1 - abs(2 * u - 1)))
    with g.use(mat="metal"):
        g.sheet(f, 2, 2, lambda u, v: shade(color, 1.15 - .3 * v), .014, 20); g.sweep([f(u, v) for u, v in ((0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5))], .010, rim, 4, 1, True)
        for u, v in ((.22, .2), (.78, .2), (.5, .82)): p = f(u, v); d = V((p.x, p.y, 0)).normalized(); stud(g, p + d * .006, d, .012, rim)
def shorts(g, color):
    with g.use(mat="leather"):
        g.wrap("torso", [(.945, .031), (.80, .022)], color, .010, 10)
        with g.use(both=True): g.wrap("leg", [(.83, .004), (.70, .012)], color, .010, 8)
def boots(g, color, sole, top, cs):
    """Hide shoes with a seam round the toes, bound legs, and fur turned down at the top."""
    with g.use(both=True):
        with g.use(bone="foot", mat="leather"):
            with g.use(at=move(.126, -.058, .052)): g.ball((.084, .144, .080), lambda h: shade(color, 1.05 + .15 * h), 11, 4, -.55)
            with g.use(at=move(.126, -.052, 0) @ Matrix.Scale(1.75, 4, (0, 1, 0))): g.lathe([(.078, .001), (.088, .007), (.088, .020), (.081, .030)], sole, 12, 30)
            for a in range(-70, 71, 35): t = math.radians(a); p = V((.126 + math.sin(t) * .071, -.075 - math.cos(t) * .100, .082)); d = V((math.sin(t) * .5, -math.cos(t) * .8, -.35)).normalized(); g.sweep([p - d * .014 + V((0, 0, .008)), p + d * .012], .006, CORD, 3, 1)
        with g.use(mat="leather"): g.wrap("leg", [(.05, .016), (.14, .020), (top, .022)], lambda t, u: shade(color, .8 + .2 * t), .010, 9)
        coat(g, "leg", [(top - .02, 8, .024, .10, .032, 1), (top + .015, 8, .026, .10, .032, 2), (top + .045, 7, .022, .085, .032, 1)], (0, 0, -1), cs, .16)
def binding(g, limb, t0, t1, gap, r, color, turns=3, n=9):
    """Cord going up a limb and back down, so that it crosses itself."""
    for s in (1, -1): rope(g, [g.body.on(limb, lerp(t0, t1, i / (turns * n)), s * 360 * i / n, gap) for i in range(turns * n + 1)], r, color, 1, sides=3)

# ---------- class 1: young hunter ----------
def one(b):
    h = Part("head", b); h.bone = "head"      # headband outside the hair, with a fang and two eagle feathers; paint on the cheeks
    def at(a, t, more=0.0): return b.on("head", t, a, .068 + .022 * (1 - math.cos(math.radians(a))) / 2 + more)
    with h.use(mat="cloth"):
        h.sheet(lambda u, v: at(197 + 360 * u, 1.945 + .052 * v), 18, 2, lambda u, v: shade(RED, 1.1 if v == .5 else .8), .016)
        for x, l in ((-.05, .24), (.02, .31)):
            with h.use(at=move(-.10, .335, 1.968)): h.sweep([(0, 0, 0), (x, .05, -l * .5), (x * 1.6, .035, -l)], [.02, .034, .022], [RED, shade(RED, .7)], 4, 2, flat=.3, up=(0, 1, 0))
        with h.use(at=move(-.10, .335, 1.968)): h.ball((.036, .03, .034), shade(RED, .85), 7, 4)
    for i in range(20): a = 206 + 18 * i; h.sweep([at(a - 4, 1.955, .012), at(a + 4, 1.986, .012)], .006, CORD, 3, 1)      # woven pattern
    with h.use(at=Matrix.Translation(at(0, 1.971, .016))): h.ball((.030, .014, .030), WOOD, 8, 3); h.sweep([(-.016, -.014, .012), (.016, -.014, .012)], .007, CORD, 4, 1)
    with h.use(at=Matrix.Translation(at(0, 1.955, .020))): fang(h, .078, .016)
    for a, l, t in ((104, .30, 14), (114, .24, 34)):
        with h.use(at=Matrix.Translation(at(a, 1.965, .020)) @ turn(y=t) @ turn(z=70)): feather(h, l, .050, BONE, DARK)
    with h.use(at=Matrix.Translation(at(109, 1.968, .026))): h.ball(.024, CORD, 6, 3)
    with h.use(both=True): slashes(h, ((.150, 1.733, 80), (.150, 1.700, 80)), .075, .013)

    c = Part("chest", b, ("under_chest",))      # a pelt on one shoulder, its strap, bear claws, a belt with a pouch
    strap(c, [(-.17, -.03, 1.00), (-.10, -.16, 1.10), (.02, -.18, 1.24), (.12, -.13, 1.38), (.155, -.02, 1.50), (.12, .12, 1.38), (.0, .16, 1.22), (-.10, .13, 1.08), (-.17, -.01, 1.00)], .060, LEATHER, k=3, seam=CORD)
    p, d = cling(c, (.03, -.18, 1.25), .024)
    with c.use(at=Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ turn(z=-35), mat="metal"): c.lathe([(.036, -.006), (.036, .008), (.050, .008), (.050, -.006), (.036, -.006)], STEEL, 10); c.sweep([(-.044, 0, .010), (.044, 0, .010)], .007, STEEL, 4, 1)
    with c.use(mat="leather"): c.wrap("arm", [(.21, .008, -25, 205), (.36, .010, -40, 220)], FUR[0], .012, 8)
    with c.use(bone="upperarm"): coat(c, "arm", [(.350, 9, .020, .16, .036, 1, -40, 220), (.295, 9, .024, .16, .038, 2, -32, 212), (.245, 7, .026, .15, .038, 1, -10, 190), (.20, 6, .024, .13, .036, 2, 10, 170)], (1, 0, 0), FUR, .20)
    fur(c, [cling(c, q, .02) for q in ((.14, -.12, 1.42), (.19, -.10, 1.42), (.21, -.08, 1.37), (.12, -.10, 1.47), (.17, -.07, 1.48), (.14, .11, 1.42), (.19, .10, 1.42), (.21, .08, 1.37), (.12, .10, 1.47), (.17, .07, 1.48), (.17, .0, 1.50), (.205, -.04, 1.50), (.205, .04, 1.50), (.19, -.07, 1.47))], (.8, 0, -1), .15, .044, FUR[2], .2, 4)
    rope(c, [cling(c, q, .026)[0] for q in ((.20, -.09, 1.33), (.17, -.13, 1.37), (.14, -.13, 1.42))], .009, CORD)      # sewn to its strap
    with c.use(mat="leather"):
        c.wrap("torso", [(.905, .044), (.965, .042), (.990, .010)], lambda t, u: shade(DARK, .85 + .4 * t), .016, 15)
        with c.use(bone="hips", at=Matrix.Translation(b.on("torso", .905, -62, .085)) @ turn(z=-62)):      # pouch
            c.slab([(-.050, -.060), (.050, -.060), (.058, .035), (-.058, .035)], .050, LEATHER, .014); c.slab([(-.060, .045), (.060, .045), (.052, -.010), (0, -.030), (-.052, -.010)], .062, HIDE, .010)
        with c.use(bone="hips", at=Matrix.Translation(b.on("torso", .905, -62, .118)) @ turn(z=-62)): fang(c, .040, .012)
    rope(c, [b.on("torso", .945 + .008 * math.sin(a * .1), a, .066) for a in range(0, 360, 15)], .013, CORD, 1, True)
    for x, l in ((-.012, .13), (.016, .17)): rope(c, [(x, -.196, .945), (x * 1.6, -.212, .945 - l * .5), (x * 2.2, -.205, .945 - l)], .009, CORD)
    with c.use(at=move(0, -.200, .945)): c.ball((.026, .018, .022), CORD, 7, 3)
    rope(c, [b.on("torso", z, a, g) for z, a, g in ((1.50, -180, .012), (1.50, -100, .012), (1.47, -58, .014), (1.42, -32, .014), (1.375, 0, .016), (1.42, 32, .014), (1.47, 58, .014), (1.50, 100, .012), (1.50, 180, .012))], .008, DARK, 2)
    for a, z, l in ((-34, 1.408, .062), (-17, 1.385, .078), (0, 1.375, .092), (17, 1.385, .078)):
        with c.use(at=Matrix.Translation(b.on("torso", z, a, .020))): fang(c, l, .015)
    for a, z in ((-25, 1.396), (-8, 1.378), (9, 1.378)): stud(c, b.on("torso", z, a, .012), (0, -1, 0), .013, RED, .9)
    slashes(c, ((.052, 1.140, 24), (.090, 1.150, 24), (.128, 1.160, 24)), .105, .015); slashes(c, ((-.115, 1.300, 62), (-.120, 1.262, 62)), .09, .014)
    with c.use(at=Matrix.Scale(-1, 4, (1, 0, 0))):      # his bare arm: painted rings, a thong with a tooth
        for x, w, q in ((.375, .020, RED), (.400, .012, CHALK)): c.wrap("arm", [(x, .002), (x + w, .002)], q, .004, 10)

    w = Part("hands", b)      # hide wrapped round forearm and palm
    with w.use(both=True):
        with w.use(mat="leather"):
            w.wrap("arm", [(.620, .010), (.668, .016), (.670, .009), (.728, .015), (.730, .008), (.800, .013)], lambda t, u: shade(LEATHER, .8 if int(t * 5 + .5) in (0, 2, 4) else 1.15), .010, 8)
            with w.use(bone="hand"): w.wrap("arm", [(.835, .004), (.868, .004)], shade(LEATHER, .8), .008, 10)
        binding(w, "arm", .650, .795, .030, .007, CORD, 2, 7)
        coat(w, "arm", [(.655, 10, .012, .080, .028, 1), (.640, 9, .020, .070, .026, 2)], (-1, 0, 0), FUR, .22)

    k = Part("legs", b, ("under_legs",)); shorts(k, DARK)      # torn hides sewn together, over short trousers
    for i, q in enumerate(range(0, 360, 45)): hide(k, q - 26, q + 26, .95, .60 + .03 * (i % 3), shade(LEATHER, (.88, 1.12, .98)[i % 3]), .012 * (i % 2), .045, 4, 2, seed=i * 2)
    for q in (-46, 22, 202): f = lambda u, v: hip(q + 22 * (u - .5) + 6, lerp(.80, .72, v), .022); k.sheet(f, 2, 1, HIDE, .008); [k.sweep([f(u, v) + V((0, 0, .012)), f(u, v) - V((0, 0, .012))], .006, CORD, 3, 1) for u in (.1, .5, .9) for v in (0, 1)]      # patches
    coat(k, "torso", [(.865, 17, .046, .125, .034, 1), (.888, 16, .046, .115, .034, 2), (.912, 15, .042, .100, .034, 1)], (0, 0, -1), FUR, .14)

    f = Part("feet", b, ("skin_feet",)); boots(f, LEATHER, DARK, .27, FUR)
    with f.use(both=True): binding(f, "leg", .115, .235, .040, .008, CORD, 1, 8); f.bone = "foot"; rope(f, [(.052, -.055, .062), (.085, -.082, .118), (.126, -.095, .130), (.168, -.082, .118), (.200, -.055, .062)], .008, CORD); f.bone = None

    m = Part("main", b)      # bearded hatchet: hacked iron lashed into a split branch
    with m.use(at=haft(m), bone="hand"):
        with m.use(mat="wood"):
            m.sweep([(-.012, 0, -.22), (.008, .004, -.05), (.012, 0, .14), (-.004, -.004, .30), (.004, 0, .50)], [.029, .021, .020, .023, .030], [shade(WOOD, .75), WOOD, shade(WOOD, 1.1), shade(WOOD, .9)], 6, 2); m.sweep([(-.004, 0, .24), (-.040, .008, .268)], [.016, .010], shade(WOOD, .85), 5, 1)
        with m.use(mat="leather"):
            for z in (-.06, 0, .06): m.lathe([(.020, z - .031), (.029, z - .018), (.030, z + .018), (.020, z + .031)], shade(DARK, 1.0 + 5 * abs(z)), 7)
        with m.use(at=move(0, 0, .40)):
            bit(m, [(.215, .175), (.268, .140), (.292, .096), (.268, .074), (.306, .040), (.314, -.020), (.300, -.078), (.270, -.092), (.284, -.140), (.248, -.198), (.196, -.232)], .046, .052, STEEL, EDGE)
            with m.use(mat="metal"): m.slab([(-.075, -.030), (.02, -.046), (.02, .046), (-.075, .034)], .056, shade(STEEL, .75), .010)      # its poll, a hammer
        for z in (.345, .455): lash(m, z, .030, .013, CORD, 2, False)
        for s in (1, -1): m.sweep([(-.034, s * .030, .35), (.0, s * .042, .40), (.034, s * .030, .45)], .010, CORD, 5, 1); m.sweep([(.034, s * .030, .35), (.0, s * .040, .40), (-.034, s * .030, .45)], .010, CORD, 5, 1)
        for y, l in ((.03, .10), (-.022, .13)): m.sweep([(-.012, y * .5, -.20), (-.03, y, -.20 - l)], .006, DARK, 4, 1)
        with m.use(at=move(-.03, .03, -.30) @ turn(x=180)): feather(m, .13, .024, BONE, RED)

    o = Part("off", b)      # odd planks bound with hide; the iron boss is the ball of the painted paw
    with o.use(at=ON_ARM, bone="shield"):
        with o.use(mat="wood"):
            for i, (x, q, e) in enumerate(((-.205, .92, -.012), (-.103, 1.14, .010), (0, .98, -.004), (.103, 1.18, .014), (.205, .88, -.010))):
                X = [x - .0495, x, x + .0495]; z = [math.sqrt(max(.0645 - t * t, .002)) + e for t in X]; o.slab([(X[0], -z[0]), (X[1], -z[1]), (X[2], -z[2]), (X[2], z[2]), (X[1], z[1]), (X[0], z[0])], .024 + .004 * (i % 2), shade(WOOD, q), .005)
        with o.use(at=turn(x=90), mat="leather"): o.lathe([(.226, -.022), (.262, -.026), (.272, 0), (.262, .026), (.226, .022), (.226, -.022)], shade(LEATHER, .85), 16)
        for i in range(12):      # laces over the rim
            a = math.tau * i / 12; u = V((math.cos(a), 0, math.sin(a))); o.sweep([u * .216 + V((0, -.018, 0)), u * .250 + V((0, -.030, 0)), u * .274 + V((0, -.012, 0))], .008, CORD, 3, 1)
        with o.use(mat="wood"):
            for z in (-.10, .10): o.sweep([(-.21, .022, z), (.21, .022, z)], .018, shade(WOOD, .7), 4, 1)
        with o.use(at=move(0, -.017, 0)): paw(o, .20, RED, .012, "only"); o.slab([(math.cos(math.tau * i / 10) * .098, math.sin(math.tau * i / 10) * .086 - .02) for i in range(10)], .012, RED, .002)
        with o.use(at=move(0, -.018, -.02) @ turn(x=90), mat="metal"): o.lathe([(.082, -.004), (.082, .008), (.060, .014), (.050, .036), (.024, .056)], STEEL, 11, 30)
        for i in range(5): a = math.tau * i / 5; stud(o, (math.cos(a) * .070, -.028, math.sin(a) * .070 - .02), (0, -1, 0), .011, EDGE)
        for x in (.10, .135, .170):
            with o.use(at=move(x, -.014, -.085) @ turn(y=22)): gash(o, .15 - abs(x - .135) * 1.2, .016, shade(WOOD, .38), .008)      # something with claws was here
        with o.use(at=move(-.155, -.018, -.055) @ turn(y=12)): o.slab([(-.040, -.034), (.036, -.040), (.042, .034), (-.036, .038)], .008, HIDE, .002); [o.sweep([(x, -.006, z - .012), (x, -.006, z + .012)], .005, DARK, 4, 1) for x in (-.024, .024) for z in (-.036, .036)]
        with o.use(mat="leather"): o.sweep([(-.09, 0, -.055), (-.07, .133, -.055), (.07, .133, -.055), (.09, 0, -.055)], .014, DARK, 5, 1)      # the grip
    return [h, c, w, k, f, m, o]

# ---------- class 2: clan warrior ----------
def mantle(g, cs, big=1.0, paws=True):
    """The bearskin over both shoulders and round the neck; its forepaws hang down his chest."""
    def f(u, v): a = math.pi * u; k = lerp(.30, 1, v); return cling(g, (math.sin(a) * .31 * k, -math.cos(a) * .20 * k, 1.53 - .11 * v * v * abs(math.cos(a))), .026)[0] if 0 < u < 1 else cling(g, (0, -math.cos(a) * .2 * k, 1.53 - .11 * v * v), .026)[0]
    with g.use(both=True):
        with g.use(mat="fur"): g.sheet(f, 8, 2, cs[0], .022)
        with g.use(bone="upperarm"): coat(g, "arm", [(.375, 9, .030, .19 * big, .046, 1, -45, 225), (.315, 9, .034, .18 * big, .048, 2, -38, 218), (.250, 7, .034, .17 * big, .048, 1, -20, 200)], (1, 0, 0), cs, .22 if paws else .04)      # flat under stone
        g.bone = "chest"
        for z, y, n, q in ((1.425, .2, 4, 1), (1.465, .2, 4, 2), (1.505, .13, 3, 1), (1.53, .10, 3, 2)): fur(g, [cling(g, (lerp(.03, .19, (i + .3 * (q > 1)) / (n - 1)), s * y, z), .034 + (z - 1.42) * .16) for s in (-1, 1) for i in range(n)], (.25, 0, -1), .125 * big, .042, cs[q], .20, int(z * 99))
        fur(g, [cling(g, (x, s * .1, z), .030) for s in (-1, 1) for x, z in ((.20, 1.40), (.215, 1.35), (.22, 1.45))], (.1, 0, -1), .15 * big, .046, cs[1], .12, 5)      # where the arm begins
        fur(g, [cling(g, (0, -.15, 1.47), .046), cling(g, (0, -.09, 1.54), .040)], (0, 0, -1), .11, .040, cs[2], .16, 2)
        if paws:
            path = [cling(g, p, d)[0] for p, d in (((.15, -.10, 1.46), .050), ((.135, -.17, 1.38), .058), ((.115, -.18, 1.29), .054), ((.095, -.17, 1.215), .050))]
            with g.use(mat="fur"): g.sweep(path, [.040, .042, .046, .050], [cs[0], cs[1], cs[1], shade(cs[1], 1.1)], 7, 2, flat=.55, up=(0, 1, 0))
            fur(g, [(path[-1] + V((x, -.020, .045)), V((x, -1, 0)).normalized()) for x in (-.03, 0, .03)], (0, 0, -1), .075, .024, cs[2], .1, 3)
            for x in (-.032, -.011, .011, .032):
                with g.use(at=Matrix.Translation(path[-1] + V((x, -.014, -.030)))): fang(g, .066, .012, shade(BONE, .95))
    g.bone = None
def pelt(g, cs, width, low, rows=6, n=6, hot=None):
    """A bearskin down the back, lock over lock, a dark line along the spine; hot: what its lowest hairs burn with."""
    def f(u, v): x = (u - .5) * 2; return V((x * lerp(.20, width, v ** .7), .120 + .175 * v + .03 * (1 - x * x) * (1 - v) + .02 * math.cos(x * 7) * v, lerp(1.47, low, v) + .05 * x * x * v))
    with g.use(mat="fur"): g.sheet(f, 6, 5, cs[0], .02)
    r = random.Random(4); H = (1.47 - low) / rows
    with g.use(both=True, bone="chest"): strap(g, [(.15, .12, 1.45), (.145, 0, 1.52), (.12, -.13, 1.40)], .045, DARK, .034, .012, 2)
    for j in range(rows):
        for i in range(n + j % 2):
            v = (j + .45) / rows; m = n + j % 2; u = (i + .5) / m; p = f(u, v - .06); d = f(u, min(v + .1, 1.1)) - p; c = cs[1 + (i + j) % 2] if abs(u - .5) > .12 else blend(cs[0], cs[1], .6); c = blend(c, hot, max(0, v - .62) * 1.3) if hot else c
            tuft(g, p + V((0, .010, 0)), d.normalized() + V((r.uniform(-.14, .14) + (u - .5) * .25 * v, .10, 0)), V((0, 1, .1)), H * r.uniform(1.6, 2.2), width / n * r.uniform(1.0, 1.2), shade(c, r.uniform(.9, 1.1)), .10)
def two(b):
    h = Part("head", b, ("hair_top", "hair_low")); h.bone = "head"      # horned helm of hammered plates, lined with fur that falls into the neck
    with h.use(mat="leather"): h.wrap("head", [(1.70, .014, 84, 276), (1.82, .026, 72, 288), (1.98, .036, 58, 302)], DARK, .016, 10)
    coat(h, "head", [(1.725, 12, .024, .16, .044, 1, 100, 260), (1.785, 12, .034, .17, .044, 2, 100, 260), (1.85, 13, .040, .17, .046, 1, 100, 260), (1.915, 13, .046, .16, .046, 2, 98, 262), (1.965, 12, .050, .13, .046, 1, 98, 262)], (0, 0, -1), FUR2, .20)
    with h.use(both=True): slashes(h, ((.150, 1.733, 78), (.150, 1.700, 78)), .080, .014)
    R = (.312, .324, .312); on = lambda a, e, k=1.0: V([math.sin(math.radians(a)) * math.cos(math.radians(e)) * R[0] * k, .010 - math.cos(math.radians(a)) * math.cos(math.radians(e)) * R[1] * k, 1.880 + math.sin(math.radians(e)) * R[2] * k])
    with h.use(mat="metal"):
        with h.use(at=move(0, .010, 1.880)): h.ball(R, lambda q: shade(IRON, .75 + .5 * q), 16, 6, .27)
        h.sweep([on(a, 18, 1.02) for a in range(0, 360, 20)], .034, shade(IRON, .72), 6, 1, True, .5, up=(0, 0, 1))      # brow band
        for w, k, c in ((.034, 1.0, shade(IRON, .72)), (.014, 1.035, BRONZE)): h.sweep([on(0, e, k) for e in range(12, 166, 19)], w, c, 6, 1, flat=.5, up=(0, -1, .3)); h.sweep([on(90, e, k) for e in range(20, 162, 20)], w * .8, c, 6, 1, flat=.5, up=(1, 0, .3))      # ridges
        for a in range(15, 360, 30): stud(h, on(a, 18, 1.065), on(a, 0) - V((0, .01, 1.88)), .014, BRONZE)
        for a in (45, 135, 225, 315): stud(h, on(a, 38, 1.0), on(a, 38) - V((0, .01, 1.88)), .013, BRONZE)
        with h.use(at=Matrix.Translation(on(0, 14, 1.09)) @ turn(x=8)): h.slab([(-.050, .044), (0, .062), (.050, .044), (.030, .0), (.018, -.062), (0, -.084), (-.018, -.062), (-.030, .0)], .026, BRONZE, .007, 20, .008)
        with h.use(both=True):
            h.wrap("head", [(1.700, .034, 66, 88), (1.760, .040, 60, 96), (1.88, .046, 58, 98)], IRON, .016, 3); stud(h, b.on("head", 1.745, 76, .054), (1, -.3, 0), .014, BRONZE)      # cheek plates
            with h.use(at=Matrix.Translation(on(90, 24, .99)) @ turn(y=82)): h.lathe([(.066, -.01), (.090, .0), (.090, .024), (.070, .036), (.066, .060), (.050, .060)], BRONZE, 10, 30)
    with h.use(both=True): horn(h, [(.30, .008, 2.008), (.40, .0, 2.030), (.500, -.03, 2.13), (.520, -.08, 2.29), (.455, -.12, 2.43)], [.062, .060, .049, .030, .002], [shade(BONE, .42), shade(BONE, .72), BONE, BONE, shade(BONE, .55)], 3, .06, 7)
    with h.use(at=Matrix.Translation(on(-34, 42, 1.005)) @ turn(z=-34) @ turn(x=-46) @ turn(y=30)): gash(h, .15, .020, shade(IRON, .4), .010)

    c = Part("chest", b, ("under_chest",)); mantle(c, FUR2)      # bearskin on the shoulders, plates with horns, a girdle of iron
    with c.use(mat="leather"):
        c.wrap("torso", [(.950, .022), (1.085, .016)], lambda t, u: shade(LEATHER, .75 + .35 * t), .014, 14); c.wrap("torso", [(.895, .044), (.930, .048), (.972, .036)], DARK, .020, 15)
        for x in (-.05, .05): rope(c, [cling(c, (x * (1 if i % 2 else -1), -.2, 1.085 - i * .024), .042)[0] for i in range(5)], .0065, CORD, 1)      # laced in front
    with c.use(mat="metal"):
        for a in range(45, 316, 30): c.wrap("torso", [(.965, .040, a - 12, a + 12), (1.062, .036, a - 12, a + 12)], shade(IRON, .9 + .2 * (a % 60 > 20)), .012, 2); stud(c, b.on("torso", 1.018, a, .052), b.way("torso", a), .013, BRONZE)
        with c.use(bone="chest", at=move(0, -.172, 1.262) @ turn(x=84)): c.lathe([(.070, -.03), (.082, -.012), (.082, .008), (.066, .018), (.060, .010), (.001, .010)], BRONZE, 12)
        with c.use(bone="chest", at=move(0, -.188, 1.258) @ turn(x=-6)): paw(c, .070, EDGE, .016)
        with c.use(at=move(0, -.206, .935)): c.slab([(-.072, .034), (-.03, .054), (.03, .054), (.072, .034), (.052, -.034), (0, -.066), (-.052, -.034)], .026, BRONZE, .009); c.slab([(-.034, .016), (0, .028), (.034, .016), (0, -.040)], .040, shade(IRON, .7), .006)
        for a in range(30, 331, 30): stud(c, b.on("torso", .93, a, .066), b.way("torso", a), .016, BRONZE)
    with c.use(both=True, bone="upperarm", at=move(.262, 0, 1.480) @ turn(y=-18)):      # three plates of dark blue steel riding on the fur (the arm hangs: what leans in here stands up there)
        with c.use(mat="metal"):
            for x, z, k, t in ((.150, -.030, .86, 58), (.085, .000, .94, 34), (0, .022, 1.02, 0)):
                with c.use(at=move(x, 0, z) @ turn(y=t)): c.ball((.150 * k, .162 * k, .130 * k), lambda q: shade(IRON, .62 + .6 * q), 11, 2 + (x == 0), .22)
            with c.use(at=move(0, 0, .022)): c.lathe([(.149, .018), (.168, .022), (.161, .042), (.143, .040)], BRONZE, 11, squash=1.08)
            for a in (-60, 60): t = math.radians(a); stud(c, (.02 + math.cos(t) * .10, math.sin(t) * .115, .118 - .02 * abs(a) / 60), (math.cos(t), math.sin(t), 1), .013, BRONZE)
        for x, z, l, t in ((.0, .135, .22, 8), (.155, .055, .15, 58)):
            with c.use(at=move(x, 0, z) @ turn(y=t)): horn(c, [(0, 0, -.01), (.012, 0, l * .5), (-.035, 0, l)], [.044, .033, .001], [shade(BONE, .45), shade(BONE, .8), BONE, BONE], 2, .05, 6)

    w = Part("hands", b)      # iron splints on leather, a bear's claws over the knuckles
    with w.use(both=True):
        with w.use(mat="leather"): w.wrap("arm", [(.60, .014), (.80, .012)], DARK, .010, 10); w.bone = "hand"; w.wrap("arm", [(.835, .005, -60, 210), (.885, .005, -40, 200)], LEATHER, .010, 9); w.bone = None
        with w.use(mat="metal", bone="lowerarm"):
            for a in (-6, 44, 94, 144, 194): w.wrap("arm", [(.638, .032, a - 20, a + 20), (.795, .026, a - 20, a + 20)], shade(IRON, 1.12 if a == 94 else .95), .014, 2)
            for x, r in ((.665, .010), (.780, .010)): w.trim("arm", [(x, a, .047) for a in range(0, 360, 45)], r, BRONZE, 4, 1, True)
        for a in (45, 90, 135):
            with w.use(bone="lowerarm", at=Matrix.Translation(b.on("arm", .722, a, .040)) @ turn(x=a - 90) @ turn(y=-55)): horn(w, [(0, 0, -.01), (0, 0, .035), (-.012, 0, .075)], [.018, .014, .001], [shade(BONE, .6), BONE, BONE], 1, 0, 5)
        coat(w, "arm", [(.655, 11, .030, .105, .034, 1), (.640, 10, .040, .095, .032, 2)], (-1, 0, 0), FUR2, .26)

    k = Part("legs", b, ("under_legs",)); shorts(k, DARK)      # studded leather strips, iron plates, a red cloth with the paw
    for i, q in enumerate(range(45, 316, 27)):
        if abs(q - 180) > 20: hide(k, q - 15, q + 15, .95, .585, shade(LEATHER, (.8, 1.0)[i % 2]), .006 * (i % 2), .02, 2, 2, seed=i); stud(k, hip(q, .67, .012 + .006 * (i % 2)), hip(q, .67) - V((0, .012, .67)), .011, BRONZE)
    for bone, a, o in (("apron", 0, .012), ("train", 180, .012)):
        with k.use(bone=bone): hide(k, a - 25, a + 25, .95, .50, lambda u, v: shade(CORD if v > .85 else RED, 1.08 - .4 * v), o, .05, 6, 4, "cloth", seed=a // 60)
    with k.use(both=True):
        for q in (52, 98): tasset(k, q - 20, q + 20, .90, .73, .028, .045, IRON, shade(IRON, .62))
    coat(k, "torso", [(.862, 17, .056, .130, .036, 1), (.886, 16, .056, .115, .036, 2)], (0, 0, -1), FUR2, .14)
    with k.use(at=move(0, -.232, .665) @ turn(x=-9), bone="apron"): paw(k, .080, CHALK, .010)

    f = Part("feet", b, ("skin_feet",)); boots(f, DARK, shade(DARK, .7), .33, FUR2)      # iron on shins and toes, and claws
    with f.use(both=True, mat="metal"):
        with f.use(bone="foot"):
            with f.use(at=move(.126, -.078, .052)): f.ball((.090, .140, .086), lambda q: shade(IRON, .8 + .4 * q), 10, 3, .10); f.sweep([(-.086, -.02, .02), (-.05, -.05, .070), (0, -.055, .086), (.05, -.05, .070), (.086, -.02, .02)], .010, BRONZE, 5, 1)
            for x in (-.045, 0, .045):
                with f.use(at=move(.126 + x, -.190 + abs(x) * .55, .050), mat="matte"): horn(f, [(0, .02, .012), (0, -.040, .010), (0, -.072, -.034)], [.022, .018, .001], [shade(BONE, .6), BONE, BONE], 1, 0, 6)
        with f.use(bone="lowerleg"):
            for t, q in ((.13, 52), (.185, 58), (.24, 62)): f.wrap("leg", [(t, .036, -q, q), (t + .070, .046, -q * .9, q * .9)], shade(IRON, .85 + t), .013, 3); [stud(f, b.on("leg", t + .035, a, .056), b.way("leg", a), .011, BRONZE) for a in (-40, 40)]

    a = Part("back", b); a.bone = "cape"; pelt(a, FUR2, .32, .56)      # the rest of the bear, hind paws and all
    with a.use(both=True):
        with a.use(mat="fur"): a.sweep([(.25, .245, .80), (.325, .27, .68), (.355, .285, .53)], [.045, .050, .056], [FUR2[0], FUR2[1], shade(FUR2[1], 1.1)], 7, 2, flat=.55, up=(0, 1, 0))
        for x in (-.036, -.012, .012, .036):
            with a.use(at=move(.358 + x, .285, .492) @ turn(z=180)): fang(a, .072, .013, shade(BONE, .95))

    m = Part("main", b)      # great bearded axe, one side iron, the other horn
    with m.use(at=haft(m), bone="hand"):
        with m.use(mat="wood"): m.sweep([(0, 0, -.22), (.012, 0, -.05), (.004, 0, .30), (0, 0, .66)], [.026, .022, .022, .028], [shade(WOOD, .55), shade(WOOD, .7), shade(WOOD, .55)], 6, 2)
        with m.use(mat="leather"):
            for z in (-.08, 0, .08): m.lathe([(.020, z - .041), (.031, z - .024), (.032, z + .024), (.020, z + .041)], shade(RED, .7 + 2 * abs(z)), 7)
        with m.use(at=move(0, 0, .50)):
            bit(m, [(.215, .285), (.285, .250), (.335, .190), (.306, .165), (.360, .118), (.378, .040), (.374, -.030), (.338, -.050), (.362, -.095), (.338, -.165), (.308, -.182), (.306, -.225), (.250, -.290), (.180, -.325)], .070, .060, STEEL, rgb("eef3f8"), bow=2.1)
            with m.use(mat="metal"): m.slab([(-.060, -.075), (.050, -.082), (.050, .082), (-.060, .075)], .078, shade(IRON, .75), .014)
            horn(m, [(-.03, 0, .0), (-.13, 0, .018), (-.225, 0, -.025), (-.270, 0, -.110)], [.050, .046, .030, .001], [shade(STEEL, .8), STEEL, EDGE, rgb("eef3f8")], 3, .06, 7)
            with m.use(mat="metal"):
                for x, z in ((.020, .045), (.020, -.045)):
                    for s in (1, -1): stud(m, (x, s * .039, z), (0, s, 0), .014, BRONZE)
            for s in (1, -1):
                with m.use(at=move(.165, s * .024, .012) @ turn(y=90)): paw(m, .085, GILT, .010)
                with m.use(at=move(-.004, s * .040, 0), mat="glow"): m.ball((.030, .014, .030), rgb("c8242c"), 8, 4)
        lash(m, .400, .027, .013, CORD, 3, False); lash(m, .605, .028, .013, CORD, 2, False)
        fur(m, [(V((math.cos(t) * .026, math.sin(t) * .026, .375)), V((math.cos(t), math.sin(t), 0))) for t in (math.tau * i / 8 for i in range(8))], (0, 0, -1), .115, .026, FUR2[2], .32, 5)
        with m.use(at=move(0, 0, -.22) @ turn(x=180)): horn(m, [(0, 0, -.02), (0, 0, .03), (.02, 0, .08)], [.032, .028, .001], [shade(BONE, .5), BONE], 2, 0, 6)
        for y, l in ((.026, .09), (-.026, .06)): m.sweep([(-.01, y * .6, -.19), (-.035, y * 1.6, -.19 - l)], .006, DARK, 4, 1); stud(m, (-.035, y * 1.6, -.19 - l), (0, 0, -1), .017, RED, 1)

    o = Part("off", b)      # shaggy hide on a round frame, iron straps, two horns and a spike
    with o.use(at=ON_ARM, bone="shield"):
        r = random.Random(9)
        for q, n, l, y, j in ((.235, 24, .115, .0, 1), (.215, 22, .105, -.014, 2)):
            for i in range(n): t = math.tau * (i + .5 * (j > 1)) / n; u = V((math.cos(t), 0, math.sin(t))); tuft(o, u * q + V((0, y, 0)), u + V((-u.z, 0, u.x)) * r.uniform(-.25, .25) - V((0, .10, .12)), V((0, -1, 0)), l * r.uniform(.85, 1.2), .034, shade(FUR2[j], r.uniform(.9, 1.1)), -.10)
        with o.use(at=turn(x=90)):
            with o.use(mat="wood"): o.lathe([(.001, -.020), (.250, -.020), (.262, 0), (.225, .020), (.001, .044)], shade(WOOD, .6), 18)
            with o.use(mat="leather"): o.lathe([(.236, .012), (.226, .030, HIDE), (.120, .044, shade(HIDE, .92)), (.001, .050, HIDE)], shade(HIDE, .7), 18, 50)
        for i in range(12): t = math.tau * (i + .5) / 12; u = V((math.cos(t), 0, math.sin(t))); o.sweep([u * .206 + V((0, -.036, 0)), u * .236 + V((0, -.024, 0))], .008, DARK, 3, 1)
        with o.use(mat="metal"):
            for q in (0, 60, 120):      # three straps hammered over it
                with o.use(at=turn(y=q)):
                    [o.sweep([(s * .06, -.050, 0), (s * .14, -.046, 0), (s * .245, -.028, 0), (s * .262, .012, 0)], [.024, .020, .024, .020], shade(IRON, .95), 4, 1, flat=.35, up=(0, -1, 0)) for s in (1, -1)]
                    for s in (1, -1): stud(o, (s * .170, -.050, 0), (0, -1, 0), .014, BRONZE)
            with o.use(at=move(0, -.040, 0) @ turn(x=90)): o.lathe([(.098, -.004), (.098, .012), (.076, .020), (.064, .046), (.040, .066), (.034, .066)], IRON, 11, 30); o.lathe([(.040, .060), (.046, .066), (.040, .078), (.030, .078)], BRONZE, 10)
        with o.use(mat="wood"):
            for z in (-.12, .12): o.sweep([(-.20, .026, z), (.20, .026, z)], .020, shade(WOOD, .45), 4, 1)
        with o.use(at=move(0, -.108, 0) @ turn(x=90)): horn(o, [(0, 0, -.01), (0, .0, .06), (0, .018, .13)], [.036, .027, .001], [shade(BONE, .55), BONE, BONE], 2, .05, 7)
        for x in (-.105, -.075, -.045):
            with o.use(at=move(x - .03, -.047, .112) @ turn(y=-30)): gash(o, .115, .014, RED, .012)
        with o.use(mat="leather"): o.sweep([(-.09, 0, -.055), (-.07, .133, -.055), (.07, .133, -.055), (.09, 0, -.055)], .014, DARK, 5, 1)
    return [h, c, w, k, f, a, m, o]

# ---------- class 3: beast king of volcano and storm ----------
def shard(g, l, w):
    """A splinter of the mountain, split by fire, with smaller ones that broke off it."""
    loft(g, [([(w * a, l * z) for a, z in q], t, c) for q, t, c in (
        (((-.12, -.44), (-.95, .10), (-.55, .55), (.05, 1.0)), .004, shade(ROCK, 1.35)), (((-.08, -.42), (-.45, .06), (-.26, .50), (.06, 1.0)), (.006, w * .40, w * .34, .004), ROCK), (((-.03, -.38), (-.20, .08), (-.06, .44), (.07, .92)), (.004, w * .26, w * .24, .004), shade(ROCK, .7)))], 0)
    loft(g, [([(w * a, l * z) for a, z in q], t, c) for q, t, c in (
        (((.30, -.30), (1.0, .14), (.62, .48), (.16, .90)), .004, shade(ROCK, 1.3)), (((.20, -.32), (.46, .10), (.36, .44), (.14, .88)), (.006, w * .36, w * .30, .004), shade(ROCK, 1.1)), (((.08, -.34), (.04, .08), (.16, .40), (.11, .84)), (.004, w * .24, w * .22, .004), shade(ROCK, .7)))], 0)
    with g.use(mat="glow"): loft(g, [([(w * a, l * z) for a, z in q], (.003, w * .14, w * .14, .003), LAVA) for q in (((-.06, -.36), (-.26, .08), (-.12, .44), (.04, .88)), ((.12, -.32), (.12, .08), (.24, .40), (.13, .84)))], 0)
    for x, z, k in ((1.2, .66, .22),):
        with g.use(at=move(x * w, 0, z * l) @ turn(y=20 * x)): g.lathe([(.001, -k * l * .5, LAVA), (w * k * 1.6, 0, ROCK), (.001, k * l * .8, shade(ROCK, 1.3))], ROCK, 4, 0)
def skull(g, eye=LAVA):
    """A small beast's skull, facing -y."""
    g.ball((.062, .060, .056), BONE, 8, 3, -.7); g.sweep([(0, -.03, -.016), (0, -.075, -.030), (0, -.105, -.036)], [.044, .034, .024], [BONE, shade(BONE, .9)], 6, 1, flat=.75)
    for s in (1, -1):
        with g.use(at=move(s * .030, -.052, .004) @ turn(y=s * -20)): stud(g, (0, .004, 0), (0, -1, 0), .021, DARK, .5)
        with g.use(at=move(s * .030, -.061, .004) @ turn(y=s * -20), mat="glow"): stud(g, (0, .002, 0), (0, -1, 0), .012, eye, .5)
        with g.use(at=move(s * .018, -.096, -.040)): fang(g, .038, .008)
def great_axe(g, k, blade):
    """Basalt split into two blades with a molten edge, held in the jaws of a skull, on a shaft of black wood."""
    with g.use(mat="wood"): g.sweep([(0, 0, -.25 * k), (.010, 0, 0), (0, 0, .70 * k)], [.027, .024, .030], [shade(DARK, .7), DARK, shade(DARK, .7)], 6, 1)
    with g.use(mat="leather"):
        for z in (-.08, 0, .08): g.lathe([(.022, z - .041), (.033, z - .024), (.034, z + .024), (.022, z + .041)], shade(HIDE, .78 + 3 * abs(z)), 7)
    with g.use(at=move(0, 0, -.25 * k) @ turn(x=180)): horn(g, [(0, 0, -.03), (0, 0, .03), (.02, 0, .09 * k)], [.040, .036, .001], [shade(BONE, .5), BONE], 2, .05, 6)
    b = blade; E = [(.50, .80), (.70, .74), (.86, .56), (.76, .46), (1.0, .24), (.99, .02), (.86, -.06), (.97, -.20), (.86, -.52), (.72, -.54), (.62, -.82), (.36, -.94)]
    with g.use(at=move(0, 0, .60 * k)):
        for q, s in ((0, 1.0), (180, .74)):
            with g.use(at=turn(z=q)):
                bit(g, [(x * b * s, z * b * s) for x, z in E], .070, .075, ROCK, LAVA, True, .84, 2.0)
                with g.use(mat="glow"):
                    for p in (((.22, .02), (.36, .10), (.46, .06), (.60, .20), (.72, .24)), ((.36, .10), (.44, .22), (.54, .30), (.58, .42)), ((.24, -.04), (.38, -.14), (.46, -.12), (.62, -.32), (.64, -.42))):      # cracks right through
                        n = len(p); W = [.016, .034, .030, .026, .006]; g.slab([(x * b * s, (z + W[i]) * b * s) for i, (x, z) in enumerate(p)] + [(x * b * s, (z - W[i]) * b * s) for i, (x, z) in reversed(list(enumerate(p)))], .070, LAVA, 0)
        for s in (1, -1):
            with g.use(at=turn(z=0 if s > 0 else 180) @ move(0, -.030, .0) @ turn(y=180) @ Matrix.Scale(.9 + .5 * k, 4)): skull(g)      # upright while the axe hangs
        horn(g, [(0, 0, .04), (.01, 0, .13 * k), (-.02, 0, .36 * k)], [.044, .036, .001], [shade(BONE, .45), shade(BONE, .8), BONE, shade(BONE, 1.05)], 3, .06, 7)
    lash(g, .60 * k - .115, .029, .012, CORD, 4, False)
def three(b):
    h = Part("head", b, ("hair_top", "hair_low")); h.bone = "head"      # the beast's skull with burning eyes worn as a helm, its giant horns, and its hide falling into the neck
    with h.use(mat="fur"): h.wrap("head", [(1.68, .012, 84, 276), (1.80, .022, 74, 286), (1.90, .030, 66, 294), (2.02, .034, 55, 305)], FUR3[0], .02, 14); h.wrap("head", [(1.975, .034, 30, 330), (2.07, .034, 30, 330)], FUR3[1], .022, 14)
    coat(h, "head", [(1.70, 13, .022, .26, .044, 1, 94, 266), (1.775, 13, .034, .25, .046, 2, 84, 276), (1.85, 13, .040, .24, .046, 1, 78, 282), (1.925, 12, .044, .22, .046, 2, 72, 288), (1.99, 12, .046, .20, .046, 1, 66, 294)], (0, 0, -1), FUR3, .20, 1.4)
    with h.use(both=True): slashes(h, ((.150, 1.733, 78), (.150, 1.700, 78)), .080, .014)
    with h.use(at=move(0, .01, 2.050) @ turn(x=-12)):
        h.ball((.294, .304, .205), lambda q: shade(BONE, .86 + .18 * q), 16, 6, -.40)
        h.sweep([(0, -.16, .055), (0, -.28, .03), (0, -.37, .01), (0, -.415, .003)], [.165, .128, .106, .072], [BONE, BONE, shade(BONE, .93)], 12, 2, flat=.62)
        h.sweep([(0, -.40, .072), (0, -.30, .118), (0, -.17, .165), (0, .02, .212), (0, .16, .190)], [.012, .026, .030, .026, .010], shade(BONE, 1.06), 6, 2, flat=.6)      # ridge from nose to crown
        with h.use(at=move(0, -.432, .030)): h.slab([(-.046, .024), (0, .038), (.046, .024), (.024, -.022), (0, -.006), (-.024, -.022)], .034, DARK, .004)
        with h.use(both=True):
            h.sweep([(.040, -.335, .082), (.125, -.290, .118), (.235, -.19, .118), (.285, -.06, .085)], [.018, .038, .030, .012], shade(BONE, 1.05), 6, 2)      # brows
            h.sweep([(.115, -.330, -.010), (.215, -.235, .010), (.290, -.10, .015)], [.030, .032, .018], shade(BONE, .95), 6, 2)      # cheek bones
            with h.use(at=move(.140, -.268, .064) @ turn(z=28, y=-18)): h.ball((.074, .036, .044), rgb("2a1614"), 10, 4)
            with h.use(at=move(.140, -.292, .064) @ turn(z=28, y=-18), mat="glow"): h.ball((.050, .024, .024), LAVA, 8, 4)
            for x, y, l, r in ((.082, -.372, .100, .030), (.128, -.330, .050, .019), (.162, -.290, .056, .020), (.195, -.248, .062, .021), (.240, -.180, .125, .031)):
                with h.use(at=move(x, y, -.006)): horn(h, [(0, 0, 0), (x * .06, -.010, -l * .5), (-x * .03, -.004, -l)], [r, r * .78, .001], [shade(BONE, .72), shade(BONE, 1.05)], 1, 0, 5)
        for e, n, l in ((14, 9, .17), (34, 7, .18), (54, 5, .17)):      # hide still on the back of the skull
            q = [V((math.sin(a) * math.cos(math.radians(e)) * .296, -math.cos(a) * math.cos(math.radians(e)) * .306, math.sin(math.radians(e)) * .207)) for a in (math.radians(lerp(112, 248, i / (n - 1))) for i in range(n))]; fur(h, [(p, V((p.x, p.y, p.z * 2)).normalized()) for p in q], (0, .3, -1), l, .050, FUR3[1 + (e == 34)], .16, e, tip=1.4)
        for y, z, l in ((-.06, .190, .10), (.05, .195, .16), (.17, .155, .13)):
            with h.use(at=move(0, y, z)): h.sweep([(0, 0, -.03), (0, .02, l * .5), (0, .07, l)], [.044, .034, .001], [ROCK, ROCK, LAVA], 5, 1, up=(0, 1, 0))      # a stone crest
    with h.use(both=True):
        horn(h, [(.23, .03, 2.13), (.40, .04, 2.12), (.60, .0, 2.23), (.655, -.07, 2.45), (.54, -.12, 2.68)], [.094, .090, .070, .042, .002], [shade(ROCK, .6), ROCK, shade(ROCK, 1.1), rgb("6a2c30"), LAVA], 3, .06, 8)
        with h.use(mat="glow"):
            for p, d, r in (((.335, .040, 2.119), (1, 0, .0), .100), ((.445, .034, 2.135), (1, -.1, .35), .097), ((.545, .015, 2.185), (1, -.2, .8), .087)): h.sweep([p, V(p) + V(d).normalized() * .018], r, LAVA, 8, 1)

    c = Part("chest", b, ("under_chest",)); mantle(c, FUR3, .95, False)      # shoulders of burning rock with tusks; fire runs from the stone heart over his skin
    with c.use(both=True, bone="upperarm", at=move(.275, 0, 1.475) @ turn(y=-14)):
        with c.use(at=move(.115, 0, -.030) @ turn(y=62)): crust(c, (.190, .195, .150), 5, ROCK, .10, .22, 9)
        crust(c, (.225, .225, .200), 8, ROCK, .05, .18)
        for x, y, z, l, t in ((.0, 0, .16, .32, 6), (.10, -.10, .13, .20, 34), (.215, 0, .06, .20, 70)):
            with c.use(at=move(x, y, z) @ turn(x=-y * 260) @ turn(y=t)):
                horn(c, [(0, 0, -.03), (.012, 0, l * .5), (-.045, 0, l)], [.050, .038, .001], [shade(BONE, .4), shade(BONE, .75), BONE, shade(BONE, 1.05)], 2, .06, 6)
                with c.use(mat="glow"): c.lathe([(.040, .0), (.057, .010), (.040, .022)], LAVA, 6)
    for s in (1, -1): strap(c, [(.15 * s, -.10, 1.44), (.08 * s, -.17, 1.36), (.0, -.17, 1.27)], .046, DARK, .010, .012, 3, BRONZE)
    with c.use(mat="leather"): c.wrap("torso", [(.900, .040), (.94, .040), (1.00, .026), (1.065, .016)], lambda t, u: shade(DARK, .75 + .4 * t), .020, 14)
    with c.use(mat="metal"):
        for z, q in ((1.058, .046), (.912, .064)): c.trim("torso", [(z, a, q) for a in range(0, 360, 24)], .013, BRONZE, 4, 1, True)
        for a in range(48, 313, 24): c.wrap("torso", [(.940, .062, a - 10, a + 10), (1.038, .038, a - 4, a + 4)], shade(ROCK, .95 + .3 * (a % 48 == 0)), .014, 2)
    with c.use(bone="chest", at=move(0, -.166, 1.275) @ turn(x=90)): crust(c, (.092, .092, .062), 6, ROCK, 0, .30, 5)
    with c.use(bone="chest", at=move(0, -.166, 1.275)):
        for a in (-128, -90, -52, 52, 90, 128):
            with c.use(at=turn(y=a) @ move(0, 0, .070) @ turn(x=8)): horn(c, [(0, 0, 0), (0, -.012, .035), (0, .004, .075)], [.018, .015, .001], [shade(BONE, .6), BONE], 1, 0, 5)
    with c.use(bone="hips", at=move(0, -.196, .965) @ Matrix.Scale(1.15, 4)): skull(c)
    with c.use(bone="hips", both=True, at=move(.052, -.200, .985)): horn(c, [(0, 0, 0), (.055, -.01, .012), (.095, -.025, .065)], [.024, .020, .001], [shade(BONE, .5), BONE], 2, .05, 6)
    with c.use(both=True):
        for p, q in ((((.080, 1.315), (.112, 1.352), (.140, 1.345), (.172, 1.380)), .020), (((.112, 1.350), (.128, 1.372), (.126, 1.400)), .012), (((.078, 1.235), (.112, 1.215), (.105, 1.180), (.135, 1.140), (.128, 1.095)), .022), (((.104, 1.190), (.088, 1.165), (.090, 1.130)), .013), (((.026, 1.185), (.045, 1.150), (.034, 1.120), (.046, 1.085)), .018)): vein(c, p, q)

    w = Part("hands", b)      # stone gauntlets, claws of obsidian
    with w.use(both=True):
        coat(w, "arm", [(.655, 12, .034, .120, .036, 1), (.640, 10, .046, .105, .034, 2)], (-1, 0, 0), FUR3, .28, 1.4)
        with w.use(mat="leather"): w.wrap("arm", [(.62, .014), (.80, .014)], DARK, .012, 10)
        with w.use(bone="lowerarm", at=move(.715, 0, 1.435)): crust(w, (.118, .100, .088), 6, ROCK, 0, .22, 4)
        with w.use(mat="metal"): w.trim("arm", [(.802, a, .024) for a in range(0, 360, 36)], .013, BRONZE, 4, 1, True)
        for x, l in ((.655, .10), (.725, .085)):
            with w.use(bone="lowerarm", at=move(x, 0, 1.510) @ turn(y=-48)): horn(w, [(0, 0, -.02), (0, 0, .4 * l), (-.02, 0, l)], [.026, .020, .001], [shade(BONE, .5), BONE, BONE], 2, 0, 6)
        with w.use(bone="hand", at=move(.870, 0, 1.458)): crust(w, (.068, .078, .045), 5, ROCK, 0, .28, 4)

    k = Part("legs", b, ("under_legs",)); shorts(k, DARK)      # cloth burning at its hem, stone on the hips
    flame = lambda u, v: blend(shade(RED, .62), LAVA, max(0, v - .42) * 1.7)
    for i, q in enumerate(range(50, 311, 26)): hide(k, q - 15, q + 15, .95, .56, shade(DARK, (1.0, 1.35)[i % 2]), .006 * (i % 2), .035, 2, 2, seed=i)
    for bone, z0, z1 in ((None, .95, .80), ("upperleg", .84, .45)):      # split in the middle: each half swings with its own leg
        with k.use(both=True, bone=bone):
            for a, d, o in ((0, 25, .012), (180, -25, .014)): hide(k, a + .5 * d / 25, a + d, z0, z1, lambda u, v: flame(u, v if bone else 0), o, .085 if bone else 0, 3, 4 if bone else 1, "cloth", seed=3)
    with k.use(both=True): tasset(k, 26, 50, .895, .70, .026, .05, ROCK, BRONZE)
    coat(k, "torso", [(.862, 17, .056, .135, .037, 1), (.886, 16, .056, .120, .037, 2)], (0, 0, -1), FUR3, .14, 1.4)
    with k.use(both=True, bone="upperleg", at=move(.240, -.005, .74) @ turn(y=84)): crust(k, (.165, .125, .065), 5, ROCK, 0, .24, 6)

    f = Part("feet", b, ("skin_feet",)); boots(f, DARK, shade(DARK, .7), .34, FUR3)      # stone boots with the beast's claws
    with f.use(both=True):
        with f.use(bone="foot", at=move(.128, -.075, .045)): crust(f, (.100, .150, .098), 6, ROCK, .05, .20, 2)
        for x in (-.050, 0, .050):
            with f.use(bone="foot", at=move(.128 + x, -.195 + abs(x) * .6, .050)): horn(f, [(0, .03, .012), (0, -.045, .012), (0, -.090, -.040)], [.026, .021, .001], [shade(BONE, .5), BONE, BONE], 1, 0, 6)
        with f.use(bone="lowerleg", at=move(.12, -.050, .21) @ turn(x=84)): crust(f, (.088, .120, .078), 5, ROCK, 0, .22, 7)

    a = Part("back", b); a.bone = "cape"; pelt(a, FUR3, .42, .30, 7, 7, LAVA)      # great bearskin smouldering at its hem, and splinters of the mountain hovering like wings
    with a.use(both=True, bone="float"):
        for q, r, l, t in ((44, .68, .60, .150), (78, .62, .46, .125)):
            with a.use(at=move(0, .30, 1.36) @ turn(y=q) @ move(0, 0, r)): shard(a, l, t)
    with a.use(at=move(0, .312, 1.00) @ turn(z=180) @ turn(x=9)):
        with a.use(mat="glow"): paw(a, .22, LAVA, .03)

    m = Part("main", b)      # the colossal axe, its edge still molten
    with m.use(at=haft(m), bone="hand"): great_axe(m, .92, .35)
    o = Part("off", b)      # its smaller sister
    with o.use(at=haft(o, "left"), bone="hand"): great_axe(o, .76, .27)
    return [h, c, w, k, f, a, m, o]

run("barbarian", {1: one, 2: two, 3: three}, {1: ("axe_common", "main"), 2: ("axe_rare", "main")})
