"""The archer: young hunter -> ranger -> lord or lady of the wind. Fresh leaf green, tan leather and cream; the falcon grows from one feather in a hat to a helm of gold.
The bow is held in the left hand (slot "main"), the quiver with the one arrow that the clips take out of it is slot "off".
  Blender -b --factory-startup --python assets/source/heroes/archer.py [-- 2 picture.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

LEAF, MOSS, SPRING, PINE = rgb("58aa35"), rgb("3a8234"), rgb("93cf4c"), rgb("24633a")      # cloth
TAN, SADDLE, BARK, SOOT = rgb("c48f55"), rgb("9a6538"), rgb("6b442b"), rgb("4a3226")      # leather
CREAM, FLAX, KHAKI, AMBER = rgb("f3e6c4"), rgb("d3bd8c"), rgb("8d7850"), rgb("f0a22e")
BRONZE, IRON, GOLD = rgb("d59a4a"), rgb("a9b0b8"), rgb("f6c44c")
YEW, HEART = rgb("b97a3f"), rgb("7c4726")      # wood
WHITE, PEARL, EMERALD, JADE, MINT, WIND = rgb("fbfaf2"), rgb("d9e6dc"), rgb("16b56c"), rgb("0c8a5a"), rgb("7fe0b0"), rgb("22c79a")      # class 3; WIND glows
SKULL, ROUND = V((0, .010, 1.883)), V((.249, .252, .261))
_half = [(0, .62), (.12, .46), (.15, .24), (.44, .52), (1.0, 1.0), (.88, .52), (.64, .12), (.38, -.12), (.16, -.24), (.10, -.48), (.24, -.95), (0, -.74)]
FALCON = _half[::-1] + [(-x, z) for x, z in _half[1:-1]]

# ---------- shapes the archer needs ----------
def tone(c, a=1.08, b=.80): return lambda u, v: shade(c, lerp(a, b, v))
def aim(p, way, face=(0, 1, 0)):
    """A matrix at p whose +Z points along `way` and whose +Y looks to `face`."""
    z = V(way).normalized(); x = V(face).cross(z).normalized(); y = z.cross(x); return Matrix.Translation(V(p)) @ Matrix((x, y, z)).transposed().to_4x4()
def on_skull(az, el, gap=0.0):
    a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); return SKULL + d * (1 / math.sqrt(sum((q / r) ** 2 for q, r in zip(d, ROUND))) + gap)
def lined(g, f, nu, nv, color, inside, thick=.012, smooth=55):
    """A sheet whose other face has another colour."""
    n = len(g.C); g.sheet(f, nu, nv, color, thick, smooth); half = (nu + 1) * (nv + 1)
    for s in range(n, len(g.C), 2 * half): g.C[s + half:s + 2 * half] = [inside(i / nu, j / nv) if callable(inside) else inside for i in range(nu + 1) for j in range(nv + 1)]
def leaf(g, at, L, w, color, edge=None, bend=0.0, rows=((0, .30), (.18, .82), (.42, 1), (.72, .66), (1, .03)), thick=.22):
    """A leaf along +Z of `at` with a raised rib on its outside (+Y), bending outwards."""
    P, C, F = [], [], []; edge = edge or shade(color, 1.22)
    for t, q in rows: y = bend * t * t * L; h = thick * w * (1 - .75 * t); P += [(-q * w / 2, y, t * L), (0, y + h, t * L), (q * w / 2, y, t * L), (0, y - .006, t * L)]; C += [edge, shade(color, lerp(.82, 1.05, t)), edge, shade(color, .7)]
    n = len(rows) - 1
    for i in range(n): F += [[i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a] for a in range(4)]
    with g.use(at=at): g.solid(P, F + [[3, 2, 1, 0], [n * 4 + a for a in range(4)]], C, 18)
def feather(g, at, L, w, color, tip, bars=None, bend=0.0, curl=0.0, quill=CREAM):
    """A flight feather along +Z of `at`: narrow foot, broad vane, a pale quill; bars: the colour of a falcon's stripes."""
    P, C, F = [], [], []; rows = ((0, .10), (.10, .50), (.24, .82), (.38, .94), (.52, 1), (.66, .98), (.80, .84), (.92, .52), (1, .04))
    for i, (t, q) in enumerate(rows):
        y, x = bend * t * t * L, curl * t * t * L; h = .10 * w * (1 - .7 * t) + .002; c = tip if t > .85 else bars if bars and i % 2 == 0 and i else color
        P += [(x - q * w * .42, y, t * L - .10 * w), (x, y + h, t * L), (x + q * w * .58, y, t * L - .16 * w), (x, y - h, t * L)]; C += [shade(c, .92), blend(c, quill, .6 if t < .9 else 0), shade(c, 1.05), blend(c, quill, .5)]
    n = len(rows) - 1
    for i in range(n): F += [[i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a] for a in range(4)]
    with g.use(at=at, mat="matte"): g.solid(P, F + [[3, 2, 1, 0], [n * 4 + a for a in range(4)]], C, 25)
def lay(b, points, gap, k=3):
    """Points near the body -> (place, way out) on it, for `band`."""
    out = []
    for p in curve(points, k) if k > 1 else points: q, n, *_ = b.tree.find_nearest(V(p[:3])); out.append([q, n, p[3] if len(p) > 3 else gap])
    N = [sum((out[min(max(i + j, 0), len(out) - 1)][1] for j in (-1, 0, 1)), V()).normalized() for i in range(len(out))]; return [(q + n * h, n) for (q, _, h), n in zip(out, N)]
def round_(b, limb, t, gap, n=20, a0=0, a1=360, wave=0.0): return [(b.on(limb, t + wave * math.cos(math.radians(a)), a, gap), b.way(limb, a)) for a in (a0 + (a1 - a0) * i / n for i in range(n + (a1 - a0 < 360)))]
def band(g, path, w, thick, color, edge=None, closed=False, stitch=None):
    """A strap: flat, `w` broad, lying on the way `path` [(place, way out)]; stitch: colour of a seam along both edges."""
    P, C, F, n = [], [], [], len(path); edge = edge or shade(color, .78); rows = []
    for i, (p, o) in enumerate(path):
        a, b = path[(i - 1) % n if closed else max(i - 1, 0)][0], path[(i + 1) % n if closed else min(i + 1, n - 1)][0]; s = (b - a).normalized().cross(o).normalized(); rows.append((p, o, s))
        P += [p - s * w / 2, p - s * w / 2 + o * thick * .7, p - s * w * .30 + o * thick, p + s * w * .30 + o * thick, p + s * w / 2 + o * thick * .7, p + s * w / 2]; C += [edge, edge, color, color, edge, edge]
    for i in range(n if closed else n - 1): j = (i + 1) % n; F += [[i * 6 + a, i * 6 + a + 1, j * 6 + a + 1, j * 6 + a] for a in (2, 0, 1, 3, 4)]
    open_(g, P, F, C, path[0][1], 35)
    if stitch:
        for i in range(0, n if closed else n - 1):
            (p, o, s), (q, u, r) = rows[i], rows[(i + 1) % n]
            for k in (-.33, .33): x, y = p + s * w * k + o * (thick + .001), q + r * w * k + u * (thick + .001); dash(g, x.lerp(y, .2), x.lerp(y, .75), stitch)
def open_(g, P, F, C, out, smooth=50):
    """A surface whose inside nobody sees, so it has none: half the triangles. out: the outside of the first face, which decides for all."""
    a, b, c = (V(P[i]) for i in F[0][:3]); turned = (b - a).cross(c - b).dot(out) < 0
    if g.at.to_3x3().determinant() < 0: turned = not turned
    g.solid(P, [f[::-1] for f in F] if turned else F, C, smooth, keep=True)
def hug(g, limb, rows, color, thick=.012, n=14, smooth=45, edge=None):
    """Like Part.wrap, without the inside: an outer face whose rims turn in to the body."""
    rows = [tuple(r) if len(r) > 2 else (*r, 0, 360) for r in rows]; full = abs(rows[0][3] - rows[0][2] - 360) < .01; m = n if full else n + 3; P, C = [], []; w = len(rows)
    for r, i in enumerate([0, *range(w), w - 1]):
        t, gap, a, b = rows[i]
        for j in range(m): k = j if full else min(max(j - 1, 0), n); turned = r in (0, w + 1) or not full and j in (0, m - 1); q = a + (b - a) * k / n; c = color(i / max(w - 1, 1), k / n) if callable(color) else color; P.append(g.body.on(limb, t, q, gap + (0 if turned else thick))); C.append(edge or shade(c, .72) if turned else c)
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(w + 1) for j in range(m if full else m - 1)]; k = (m if full else m - 1) + (1 if full else m // 2); F = F[k:] + F[:k]; q = rows[0]
    open_(g, P, F, C, g.body.way(limb, 180 / n * 3 if full else q[2] + (q[3] - q[2]) * (m // 2 - .5) / n), smooth)
def shell(g, f, nu, nv, color, out, smooth=60):
    """One face of a sheet closed in u; `out` is its outside at u = 0."""
    P = [f(i / nu, j / nv) for i in range(nu) for j in range(nv + 1)]; m = nv + 1
    open_(g, P, [[i * m + j, i * m + j + 1, (i + 1) % nu * m + j + 1, (i + 1) % nu * m + j] for i in range(nu) for j in range(nv)], [color(i / nu, j / nv) for i in range(nu) for j in range(m)], V(out), smooth)
def dash(g, a, b, color, r=.0045):
    with g.use(mat="cloth"): g.sweep([a, b], r, color, 3, 1, ends=False)
def seam(g, points, color=CREAM, r=.0045, on=.55):
    """Stitches along a row of points."""
    for a, b in zip(points, points[1:]): a, b = V(a), V(b); dash(g, a, a.lerp(b, on), color, r)
def buckle(g, p, o, along, w, h, color):
    """A buckle with its tongue on a strap at p; o: way out, along: the way the strap runs."""
    with g.use(at=aim(p, V(o).cross(V(along)), o), mat="metal"): g.sweep([(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], .0085, color, 5, 1, True); g.sweep([(-w * .9, .006, 0), (w * 1.1, .010, 0)], .006, shade(color, 1.15), 4, 1)
def stud(g, p, o, r, color, mat="metal"):
    with g.use(at=aim(p, o, (.1, .2, 1)), mat=mat): g.ball((r, r, r * .7), color, 6, 2, 0)
def falcon(g, at, size, color, thick=.012, mat="metal"):
    with g.use(at=at, mat=mat): g.slab([(x * size, z * size) for x, z in FALCON], thick, color, .003, dome=thick * .5)
def real(p):
    """Where to draw a point that must end up at p, though `make` enlarges all that is near the head."""
    z, k = p[2], 1.0
    for _ in range(8): k = lerp(1, 1.16, ease(1.50, 1.62, z)); z = 1.60 + (p[2] - 1.60) / k if p[2] > 1.60 else p[2]
    return V((p[0] / k, p[1] / k, z))
def right(): return Matrix.Scale(-1, 4, (1, 0, 0))
def tube(g, limb, rows, color, n=14, both=True):
    """Cloth on a limb, an outer face turned in at its ends; rows (t, gap), color as in wrap."""
    rows = [(rows[0][0], .001), *rows, (rows[-1][0], .001)]; m = len(rows); P = [g.body.on(limb, t, 360 * j / n, gap) for t, gap in rows for j in range(n)]
    with g.use(both=both): g.solid(P, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)] + [list(range(n)), [(m - 1) * n + j for j in range(n)]], [color(i / (m - 1), j / n) if callable(color) else color for i in range(m) for j in range(n)], 60)

def cut(g, cuts, color, gap, share=.45):
    """Part.fit with only this share of its triangles, the joints too: other clothes lie on it and hide its rims."""
    t = Part("chest", g.body); t.fit(cuts, (0, 0, 0), gap, keep=.05); n, k = len(t.P) // 2, len(t.F) // 2; F = t.F[:k]; me = bpy.data.meshes.new("cut"); me.from_pydata(t.P[:n], [], F); o = bpy.data.objects.new("cut", me); bpy.context.collection.objects.link(o); w = o.vertex_groups.new(name="free")
    [w.add([i], 0.0 if p.x < .002 else 1.0, "REPLACE") for i, p in enumerate(t.P[:n])]; d = o.modifiers.new("d", "DECIMATE"); d.vertex_group = "free"; d.ratio = share
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = [V((0 if v.co.x < .002 else v.co.x, v.co.y, v.co.z)) for v in e.vertices]; F = [list(f.vertices) for f in e.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    with g.use(both=True): g.solid(P, F, [color(p) for p in P], 60, keep=True)

# ---------- clothes ----------
class Legwear(Part):
    """What is worn on one leg stays on its own side of the middle, or it would be torn when running."""
    def solid(s, P, F, C, smooth=40, keep=False):
        P = [s.at @ V(p) for p in P]; at, s.at = s.at, Matrix.Identity(4); super().solid([V((.004 if p.x < 0 else p.x, p.y, p.z)) for p in P] if s._twin else P, F, C, smooth, keep); s.at = at
def trousers(b, color):
    l = Legwear("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    def dye(p): return shade(color, (.96 + .07 * math.cos(math.atan2(p.x - .12, -p.y) * 5)) * lerp(.84, 1.06, ease(.1, .9, p.z)))
    cut(l, [((0, 0, .925), (0, 0, 1)), ((0, 0, .67), (0, 0, -1))], dye, lambda p: .012 + .010 * ease(.86, .92, p.z), .36)
    tube(l, "leg", [(.70, .010), (.60, .015), (.53, .022), (.47, .016), (.42, .026), (.10, .012)], lambda i, j: shade(color, (1.0 - .16 * i) * (.96 + .06 * math.cos(j * math.tau * 5 + i * 9))), 9); return l
def bell(b, top, hem, wide, gap=.034, deep=.014, k=9, power=.6):
    """A skirt round the hips: (angle, height, how far outside) -> point. wide: half width and half depth at the hem."""
    def f(q, z, out=0.0):
        a = math.radians(q); t = min(1, max(0.0, (top - z) / (top - hem))); s, c = math.sin(a), math.cos(a); end = 1 / math.sqrt((s / wide[0]) ** 2 + (c / wide[1]) ** 2)
        r = lerp(b.radius("torso", top, q) + gap, end, t ** power); r = max(r, b.radius("torso", max(z, .78), q) + gap * .9) + deep * t * math.cos(a * k) + out; return V((s * r, -c * r + .012 * t, z))
    return f
def shoe(g, color, sole, cap=None, toe=0.0, grow=.0):
    """A boot's foot with a welt round its sole and a cap on the toe, both sides."""
    rows = [(.112, .30, .050), (.096, .74, .100), (.045, .95, .128), (-.01, 1.0, .128), (-.06, 1.04, .108), (-.115, 1.08, .088), (-.118, 1.08, .092 if cap else .087), (-.165, .96, .076), (-.200 - toe * .5, .66, .058 + toe * .2), (-.222 - toe, .10, .034 + toe * .5)]; N = 8; P, F, C = [], [], []; w = .076 + grow
    for n, (y, k, h) in enumerate(rows):
        for i in range(N + 1): t = math.pi * i / N; P.append((.123 + math.cos(t) * w * k, y, .016 + (h + grow - .010) * math.sin(t) ** .72)); C.append(cap if cap and n > 5 else shade(color, .86 + .2 * math.sin(t)))
    m = N + 1
    for i in range(len(rows) - 1): F += [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for j in range(m)]
    with g.use(both=True, bone="foot"):
        g.solid(P, F + [list(range(m)), [(len(rows) - 1) * m + j for j in range(m)]], C, 50); edge = [(.123 + x * (w * k + .010), y) for x, side in ((1, rows), (-1, rows[::-1])) for y, k, _ in side if y != -.118]
        n = len(edge); g.solid([(x, y, z) for z in (.002, .024) for x, y in edge], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n)), [n + i for i in range(n)]], sole, 35)
def capelet(g, color, inside, side=.27, low=1.30, gap=.050, points=0, deep=.05, top=1.525, front=0.0, thick=.014, n=24, single=False):
    """A short cape round the shoulders: a cone, pushed out wherever the body is in its way. points: the leaf tips along its hem; front: how much deeper it hangs before the breast."""
    def at(u, v):
        a = math.tau * u + .30 * math.sin(4 * math.pi * u); c, q = math.cos(a), math.sin(a); tri = 1 - abs(2 * ((u * points + .5) % 1) - 1) if points else 0
        p = V((q * lerp(.100, side, v), -c * lerp(.105, .178, v), lerp(top, lerp(1.45, low - front * max(0, c) ** 3, abs(c) ** 1.4), v)))
        for _ in range(3):
            o, m, *_ = g.body.tree.find_nearest(p); d = (p - o).dot(m)
            if d < gap: p = p + m * (gap - d)
        way = V((q * .75 * abs(q), -c * .1, -1)).normalized(); return p + way * deep * tri * ease(.55, 1, v) + V((q, -c, 0)) * .010 * v * math.cos(a * 8)
    dye = lambda u, v: shade(color, lerp(1.10, .84, v) * (.97 + .05 * math.cos(math.tau * u * 8)))
    if single: shell(g, at, n, 4, dye, (0, -1, .3))
    else: lined(g, at, n, 4, inside, dye, thick, 60)
    return at
def cowl(g, color, dark, z=1.512, r=.040, w=.142):
    """The folds of a hood that lies round the neck."""
    for i, (dz, ww, q, tilt) in enumerate(((0, w, r, -.030), (.052, w - .018, r * .85, -.018))): g.sweep([(math.sin(t) * ww * (1 + .04 * math.cos(3 * t + i)), -math.cos(t) * ww + .010, z + dz + tilt * math.cos(t) + .007 * math.sin(t * 4 + i * 2)) for t in (math.tau * k / 14 for k in range(14))], q, shade(color, 1.02) if i else dark, 5, 1, True, flat=.85)
def hat(g, color, inside, beak=.15, tall=.27, up=.105, gap=.052, wing=0.0, band_=BARK, edge=None, point=.08, rake=.07):
    """A hunter's hat: a creased crown leaning back, the brim a beak in front and turned up at the sides and behind. Returns the points of its base and brim."""
    lean = lambda c: 1.965 + .048 * c      # the base is higher over the brow
    def base(a, more=0.0): s, c = math.sin(a), math.cos(a); return V((s * (.236 + gap + more), .012 - c * (.240 + gap + more), lean(c)))
    rows = ((1, 0), (1.045, .22), (1.0, .50), (.83, .76), (.52, .94), (.20, 1.0), (.01, 1.005))
    def crown(u, v):
        a = math.tau * u; k, h = rows[round(v * 6)]; k *= 1 - point * h; p = base(a); s = abs(math.sin(a)); return V((p.x * k * (1 - .20 * h * h), .012 + (p.y - .012) * (k ** .8 if v < 1 else k) + rake * h * h, p.z * (1 - h) + (1.985 + tall) * h + (.030 * (1 - s) ** 2 * h * k)))
    shell(g, crown, 20, 6, lambda u, v: shade(color, lerp(.86, 1.12, v) * (.98 + .04 * math.cos(math.tau * u * 5))), (0, -1, 0))
    def brim(u, v):
        a = math.tau * u; c = math.cos(a); f = max(0, c) ** 5; side = 1 - ease(.55, .95, c); w = .040 + beak * f + .02 * (1 - f); p = base(a, -.006); o = V((math.sin(a), -c, 0)); rise = (up + wing * max(0, -c * .3 + abs(math.sin(a)) * .7) ** 3) * side
        return p + o * w * math.sin(v * 1.57) * (1 + .3 * f) + V((0, 0, rise * v ** 1.5 - .030 * f * v))
    lined(g, brim, 28, 2, lambda u, v: shade(color, lerp(.80, 1.04, v)), inside, .014, 60)
    g.sweep([brim(i / 28, 1) for i in range(28)], .012, edge or shade(color, .72), 3, 1, True)
    band(g, [(base(math.tau * i / 18, .005) + V((0, 0, .030)), V((math.sin(math.tau * i / 18), -math.cos(math.tau * i / 18), .1)).normalized()) for i in range(18)], .044, .010, band_, closed=True); return base, brim, crown

def spaulder(g, x, L, R, spread, color, rim, lift=.03, ridge=.016):
    """A leaf-shaped plate bent round the shoulder, its point towards the elbow. R: how far it stands from the bone; lift: how much its point sticks out."""
    W = ((0, .62), (.22, .95), (.48, 1), (.76, .66), (1, .06))
    def f(u, v): t, w = W[round(v * 4)]; s = 2 * u - 1; a = math.radians(90 + s * spread * w); r = R * (.70 + .30 * math.sin(min(1, t * 2.4) * 1.57)) + lift * t * t + ridge * (1 - min(1, abs(s) * 2)); return V((x + L * t, -math.cos(a) * r, 1.42 + math.sin(a) * r))
    with g.use(mat="matte" if color[2] > .5 else None): lined(g, f, 6, 4, shade(color, .6), lambda u, v: shade(color, lerp(.80, 1.12, v) * (1.10 if abs(u - .5) < .02 else .96)), .010, 28)
    g.sweep([f(0, v / 4) for v in range(5)] + [f(1, v / 4) for v in range(4, -1, -1)], .010, rim, 3, 1); g.sweep([f(.5, v / 4) + V((0, 0, .004)) for v in range(5)], .007, rim, 3, 1)

# ---------- bow and quiver ----------
def bow(b, rows, wood, back, sides=6):
    """rows: from the grip outwards (y, x behind the grip, width along Z, thickness along X), the same for both limbs. Returns the part; the arrow passes at y -.075, where the stave is cut away."""
    m = Part("main", b); m.mat = "wood"; pts = curve(rows, 3)
    for s in (-1, 1):
        path = [GRIP + V((-x, s * y, .020 * math.exp(-((s * y + .085) / .035) ** 2))) for y, x, *_ in pts]; P, C, F = [], [], []
        for p, (y, x, w, t) in zip(path, pts):
            for k in range(sides): a = math.tau * (k + .5) / sides; P.append(p + V((math.cos(a) * t, 0, math.sin(a) * w))); C.append(back if math.cos(a) > .3 else wood if math.cos(a) > -.5 else shade(wood, .8))
        n = len(path)
        for i in range(n - 1): F += [[i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k] for k in range(sides)]
        m.solid(P, F + [list(range(sides)), [(n - 1) * sides + k for k in range(sides)]], C, 45)
    return m, lambda y: GRIP + V((-np.interp(abs(y), [q[0] for q in pts], [q[1] for q in pts]), y, 0))
def string(m, tip, color, mat="cloth", r=.0045):
    """From tip to tip; its middle is on the bone that the clips draw."""
    for s in (-1, 1):
        n = len(m.P); a = GRIP + V((-tip[1], s * tip[0], 0)); z = GRIP + V((-STRING, 0, 0))
        with m.use(mat=mat): m.sweep([a, z.lerp(a, .06), z], [r, r, r * 1.5], color, 5, 1); m.sweep([a + V((0, -s * .015, 0)), a + V((0, s * .010, 0))], r * 2.2, color, 5, 1)
        for i in range(n, len(m.P)): m.B[i] = "string" if abs(m.P[i].y) < .008 else "handslot"
def winding(m, at, y0, y1, r, color, turns, mat="leather"):
    """Cord wound round the stave between y0 and y1: r at its ridges."""
    P, C, F, n = [], [], [], 2 * turns + 1
    for i in range(n):
        y = lerp(y0, y1, i / (n - 1)); p = at(y); k = 1 if i % 2 else .84
        for a in range(8): t = math.tau * (a + .5) / 8; P.append(p + V((math.cos(t) * r[0] * k, 0, math.sin(t) * r[1] * k + .020 * math.exp(-((y + .085) / .035) ** 2)))); C.append(shade(color, 1.1 if i % 2 else .72))
    with m.use(mat=mat): m.solid(P, [[i * 8 + a, i * 8 + (a + 1) % 8, i * 8 + 8 + (a + 1) % 8, i * 8 + 8 + a] for i in range(n - 1) for a in range(8)] + [list(range(8)), [(n - 1) * 8 + a for a in range(8)]], C, 60)
def arrow(g, L, wood, vane, head, tip="metal", glow=None, big=1.0):
    """Along +Z of `at`, the nock at its origin."""
    with g.use(mat=glow or "wood"): g.sweep([(0, 0, 0), (0, 0, L - .06)], .0075, wood, 5, 1)
    with g.use(mat="matte"): g.sweep([(0, 0, -.006), (0, 0, .018)], .011, vane[1], 5, 1)
    for k in range(3):
        with g.use(at=turn(z=120 * k + 30), mat=glow or "matte"): g.slab([(.004, .150 * big), (.004, .030), (.036 * big, .018), (.038 * big, .070 * big)], .006, vane[0] if k else vane[1], 0)
    if not head: return      # it stays in the quiver, where nobody sees the point
    with g.use(mat=tip, at=move(0, 0, L - .09)): g.blade([(0, .008, .012), (.018, .026, .014), (.045, .020, .012), (.09, .001, .002)], head)
def quiver(b, spots, dress):
    """At the place where the clips look for the arrow. spots: (x, y, turn, how deep) of the others; dress(o) builds the case, +Z down, +Y away from the back."""
    o = Part("off", b); at = aim(ARROW, ARROW_WAY, (0, 1, 0)); o.bone = "chest"
    with o.use(at=at): dress(o)
    return o, [at @ move(x, y, d) @ turn(z=q, x=lean) for x, y, q, d, lean in spots]
def sling(o, b, w, color, stitch, gap=.066):
    """The strap over the right shoulder and across the breast."""
    path = lay(b, k=2, gap=gap, points=[(-.115, .16, 1.44, gap + .03), (-.140, .07, 1.52, gap + .014), (-.140, -.03, 1.53, gap + .016), (-.110, -.14, 1.45, gap + .010), (-.03, -.2, 1.33, gap + .002), (.06, -.2, 1.23, gap), (.145, -.12, 1.15, gap - .004), (.18, 0, 1.11, gap - .004), (.13, .12, 1.09, gap), (.05, .18, 1.09, gap + .045)])
    for _ in range(2): path = [path[0]] + [((p + q * 2 + r) / 4, (m + n * 2 + o_).normalized()) for (p, m), (q, n), (r, o_) in zip(path, path[1:], path[2:])] + [path[-1]]
    with o.use(mat="leather"): band(o, path, w, .012, color, stitch=stitch)
    return path

# ---------- class 1: young hunter ----------
def one(b):
    h = Part("head", b, ("hair_top",)); h.mat = "cloth"
    with h.use(bone="head"):
        base, brim, crown = hat(h, LEAF, FLAX, .110, .235, .085, band_=SADDLE); p = base(math.radians(62), .020) + V((0, 0, .022))
        feather(h, aim(p, (.24, .62, .75), (1, -.3, 0)), .36, .095, CREAM, rgb("8a5a34"), rgb("b98a58"), .10, .10); feather(h, aim(p + V((.004, .02, -.01)), (.30, .85, .40), (1, -.3, 0)), .22, .07, LEAF, MOSS, None, .10, .05); stud(h, p, (1, -.4, .1), .020, AMBER, "matte")
        seam(h, [crown(.60 + .012 * i, .5) + V((-.008, .004, .004)) for i in range(7)], FLAX)      # a mended tear
    # hood and capelet
    k = Part("back", b); k.mat = "cloth"; cape = capelet(k, LEAF, KHAKI, low=1.315, points=0, front=.02); k.sweep([cape(i / 24, 1) for i in range(24)], .012, MOSS, 3, 1, True); cowl(k, LEAF, MOSS)
    seam(k, [cape(i / 24, .84) + V((math.sin(math.tau * i / 24), -math.cos(math.tau * i / 24), .3)) * .012 for i in range(25)], SPRING, .005)
    with k.use(mat="wood", at=aim((0, -.190, 1.455), (0, -.25, 1), (0, -1, 0))): k.sweep([(-.042, 0, .012), (0, .004, 0), (.042, 0, -.012)], [.010, .014, .010], HEART, 6, 2)
    # linen shirt, green tunic, laced vest
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    cut(c, [((.165, 0, 1.42), (-1, 0, 0)), ((0, 0, 1.25), (0, 0, -1)), ((0, 0, 1.55), (0, 0, 1)), ((.36, 0, 1.42), (1, 0, .10))], lambda p: shade(LEAF, lerp(.84, 1.06, ease(1.3, 1.45, p.z))), lambda p: .024, .45); tube(c, "torso", [(1.33, .012), (1.44, .016), (1.53, .016)], LEAF, 14, False)
    with c.use(both=True): c.trim("arm", [(.356, a, .024) for a in range(0, 360, 36)], .010, MOSS, 4, 1, True)
    tube(c, "arm", [(.33, .012), (.40, .024), (.45, .018), (.51, .030), (.56, .026), (.585, .030)], lambda i, j: shade(CREAM, .90 + .10 * math.cos(j * math.tau * 4 + i * 5)), 12)
    with c.use(both=True):
        for t, q, r in ((.590, .030, .015), (.612, .026, .013)): c.trim("arm", [(t, a, q) for a in range(0, 360, 45)], r, shade(CREAM, .93), 4, 1, True)
    with c.use(mat="leather"):
        hug(c, "torso", [(.945, .024), (1.03, .022), (1.12, .022), (1.21, .022), (1.30, .024), (1.375, .026)], lambda i, j: shade(TAN, lerp(.84, 1.08, i)), .012, 20, 60)
        for s in (-1, 1): band(c, [(b.on("torso", t, s * a, g), b.way("torso", s * a)) for t, a, g in ((1.35, 34, .030), (1.44, 48, .030), (1.45, 90, .034), (1.44, 130, .030), (1.35, 148, .030))], .070, .010, TAN)
    hug(c, "torso", [(.950, .040, -13, 13), (1.10, .040, -11, 11), (1.24, .040, -13, 13), (1.345, .040, -17, 17)], lambda i, j: shade(MOSS, .9 + .2 * i), .006, 4)
    with c.use(mat="leather"):
        for s in (-1, 1): band(c, [(b.on("torso", t, s * a, .042), b.way("torso", s * a)) for t, a in ((.950, 14), (1.03, 13), (1.10, 12), (1.17, 13), (1.24, 14), (1.345, 18))], .026, .010, SADDLE)
    for i, z in enumerate((.985, 1.045, 1.105, 1.165, 1.225, 1.285)):
        for s in (-1, 1): c.trim("torso", [(z, -11 * s, .058), (z + .018, 0, .056), (z + .036, 11 * s, .058)], .0055, CREAM, 4, 1)
        for s in (-1, 1): seam(c, [b.on("torso", z - .006, 13 * s, .054), b.on("torso", z + .006, 13 * s, .054)], SOOT, .009, 1)
    for s in (-1, 1): c.trim("torso", [(1.325, 4 * s, .058), (1.29, 9 * s, .066), (1.245, 7 * s, .064)], .0055, CREAM, 4, 2)
    for s in (-1, 1): seam(c, [b.on("torso", z, s * 62, .036) for z in np.linspace(.97, 1.27, 11)], FLAX)
    # skirt of the tunic
    f = bell(b, .945, .70, (.268, .222), .036, .012, 10)
    with c.use(bone="robe"):
        hem = lambda u: .70 + .012 * math.sin(u * 40); g = lambda u, v: f(360 * u, lerp(.950, hem(u), v ** 1.7)); c.sheet(g, 30, 2, lambda u, v: shade(LEAF, lerp(.98, .80, v) * (.96 + .06 * math.cos(math.tau * 10 * u))), .012, 60)
        c.sweep([g(i / 30, 1) for i in range(30)], .012, MOSS, 3, 1, True); seam(c, [f(360 * i / 24, .735, .010) for i in range(25)], SPRING, .005)
        c.sheet(lambda u, v: f(lerp(33, 58, u), lerp(.850, .765, v), .010), 3, 2, FLAX, .006); q = [f(a, z, .017) for a, z in ((33, .85), (41, .852), (50, .85), (58, .848), (58, .806), (58, .765), (50, .763), (41, .765), (33, .767), (33, .808), (33, .85))]; seam(c, q, SADDLE)
    with c.use(mat="leather", bone="hips"):
        band(c, round_(b, "torso", .950, .044, 18), .046, .012, BARK, closed=True); buckle(c, b.on("torso", .950, 0, .062), (0, -1, 0), (1, 0, 0), .030, .028, BRONZE); band(c, [(b.on("torso", .950 - .012 * i * i, 14 + 6 * i, .060), b.way("torso", 14 + 6 * i)) for i in range(4)], .032, .008, SADDLE)
        for a, s in ((-52, 1), (128, .8)):      # pouches
            with c.use(at=aim(b.on("torso", .905, a, .086), (0, 0, 1), b.way("torso", a))): c.box((.095 * s, .055, .100 * s), SADDLE, .012); c.slab([(-.052 * s, .056 * s), (.052 * s, .056 * s), (.050 * s, .005), (0, -.022 * s), (-.050 * s, .005)], .068, TAN, .006); stud(c, (0, .034, -.002), (0, 1, 0), .010, BRONZE)
    # one bracer on the bow arm, wound linen on the other
    n = Part("hands", b); n.mat = "leather"
    hug(n, "arm", [(.625, .024), (.70, .018), (.785, .016), (.80, .018)], lambda i, j: shade(TAN, .86 + .2 * i), .013, 14)
    hug(n, "arm", [(.650, .034, 20, 160), (.715, .031, 10, 170), (.775, .030, 25, 155)], SADDLE, .009, 8); seam(n, [b.on("arm", t, a, .045) for t, a in ((.655, 30), (.655, 60), (.655, 90), (.655, 120), (.655, 150), (.71, 160), (.768, 145), (.768, 118), (.768, 90), (.768, 62), (.768, 35), (.71, 20), (.655, 30))])
    for t in (.655, .755): band(n, round_(b, "arm", t, .040, 7, 172, 368), .018, .008, BARK)
    with n.use(at=right()):
        with n.use(mat="cloth"): tube(n, "arm", [(.66 + .03 * i, .006 + .010 * (i % 2)) for i in range(6)], lambda i, j: shade(FLAX, .92 + .12 * (round(i * 7) % 2)), 12, False)
        hug(n, "arm", [(.765, .014), (.795, .016)], SADDLE, .010, 12)
        n.sweep([(.80, 0, 1.480), (.86, 0, 1.480), (.92, 0, 1.468), (.965, 0, 1.455)], [.012, .034, .040, .034], SADDLE, 6, 2, flat=.30)      # tab that saves the fingers from the string
    l = trousers(b, KHAKI)
    with l.use(mat="leather", bone="knee"): hug(l, "leg", [(.44, .022, -34, 34), (.49, .024, -40, 40), (.545, .022, -34, 34)], SADDLE, .008, 6); seam(l, [b.on("leg", t, a, .033) for t, a in ((.448, -28), (.448, -10), (.448, 10), (.448, 28), (.49, 34), (.537, 28), (.537, 10), (.537, -10), (.537, -28), (.49, -34), (.448, -28))])
    # soft boots, laced
    f = Legwear("feet", b, ("skin_feet",)); f.mat = "leather"; shoe(f, SADDLE, SOOT, BARK)
    with f.use(both=True):
        hug(f, "leg", [(.085, .020), (.13, .020), (.17, .024), (.24, .024), (.31, .028)], lambda i, j: shade(SADDLE, .84 + .22 * i), .012, 11, 60)
        hug(f, "leg", [(.270, .044), (.342, .050)], lambda i, j: shade(TAN, 1.05 - .12 * i), .014, 11, 50); band(f, round_(b, "leg", .125, .036, 11), .022, .008, BARK, closed=True)
        for z in (.165, .22):
            for s in (-1, 1): f.trim("leg", [(z, -26 * s, .040), (z + .016, 0, .042), (z + .032, 26 * s, .040)], .0055, CREAM, 4, 1)
    # plain bow and quiver
    T = (.62, .200); m, at = bow(b, [(0, 0, .021, .017), (.10, .002, .021, .017), (.25, .020, .021, .014), (.43, .085, .016, .011), (.58, .172, .011, .009), (.645, .215, .007, .007)], YEW, shade(YEW, 1.18))
    winding(m, at, -.055, .055, (.024, .027), SADDLE, 6); [winding(m, at, s * .16, s * .20, (.018, .025), CREAM, 2, "cloth") for s in (-1, 1)]; [winding(m, at, s * .59, s * .605, (.013, .015), CREAM, 1, "cloth") for s in (-1, 1)]; string(m, T, CREAM)
    def dress(o):
        with o.use(mat="leather"):
            o.lathe([(.001, .775, BARK), (.040, .770, BARK), (.047, .60, SADDLE), (.053, .36, SADDLE), (.058, .175, TAN), (.050, .175, SOOT), (.001, .26, SOOT)], SADDLE, 11, 45)
            for z, r in ((.200, .060), (.52, .053), (.735, .045)): o.lathe([(r - .006, z - .018), (r + .008, z - .012), (r + .008, z + .012), (r - .006, z + .018)], BARK, 11)
        seam(o, [(0, .058 - (z - .24) * .025, z) for z in np.linspace(.24, .50, 9)]); seam(o, [(.012 * (-1) ** i, .056 - (z - .24) * .025, z) for i, z in enumerate(np.linspace(.56, .70, 6))])
    o, spots = quiver(b, ((.026, .010, 40, .02, 2), (-.022, .022, 80, .035, -2), (-.010, -.026, 10, .015, 0)), dress)
    with o.use(at=aim(ARROW, ARROW_WAY, (0, 1, 0)), bone="arrow"): arrow(o, .70, YEW, (CREAM, LEAF), IRON)
    for i, s in enumerate(spots):
        with o.use(at=s): arrow(o, .30, YEW, ((LEAF, CREAM), (CREAM, SADDLE))[i % 2], None)
    p = sling(o, b, .040, SADDLE, FLAX); buckle(o, p[8][0] + p[8][1] * .012, p[8][1], p[9][0] - p[7][0], .026, .025, BRONZE)
    return [h, k, c, n, l, f, m, o]

# ---------- class 2: ranger ----------
def two(b):
    # beaked hat with a band of bronze leaves and three falcon feathers
    h = Part("head", b, ("hair_top",)); h.mat = "cloth"
    with h.use(bone="head"):
        base, brim, crown = hat(h, MOSS, FLAX, .160, .37, .125, wing=.05, band_=BARK, edge=BRONZE, point=.36, rake=.17)
        for i in range(9): a = math.radians(-100 + 25 * i); h.mat = "metal"; o = V((math.sin(a), -math.cos(a), .35)); leaf(h, aim(base(a, .012) + V((0, 0, .004)), V((.55 * math.cos(a), .55 * math.sin(a), .8)), o), .095, .050, BRONZE, bend=.05); h.mat = "cloth"
        p = base(math.radians(68), .024) + V((0, 0, .020))
        for i, (way, L, w, c, t, bars) in enumerate((((.16, .62, .85), .50, .115, CREAM, rgb("7a4a2c"), rgb("b98a58")), ((.26, .80, .60), .42, .105, CREAM, rgb("7a4a2c"), rgb("b98a58")), ((.34, .95, .34), .32, .09, SPRING, MOSS, None))): feather(h, aim(p + V((.004 * i, .012 * i, -.006 * i)), way, (1, -.3, 0)), L, w, c, t, bars, .12, .08)
        falcon(h, aim(p + V((.012, -.006, .012)), (0, .35, 1), (1, -.35, 0)), .055, GOLD)
    # leaf mantle in two layers, clasped by a falcon
    k = Part("back", b); k.mat = "cloth"; low = capelet(k, PINE, FLAX, .285, 1.275, .052, points=10, deep=.055, n=30); top = capelet(k, LEAF, MOSS, .240, 1.365, .094, points=10, deep=.050, top=1.54, n=30, single=True)
    for f_, c in ((low, SPRING), (top, CREAM)): k.sweep([f_(i / 30, 1) for i in range(30)], .009, c, 3, 1, True)
    cowl(k, MOSS, PINE, 1.515, .042, .146)
    falcon(k, aim((0, -.222, 1.435), (0, .25, 1), (0, -1, .2)), .066, BRONZE, .018)
    for s in (-1, 1): stud(k, (s * .088, -.205, 1.462), (s * .3, -1, .2), .017, GOLD)
    # split coat under a cuirass of leather leaves
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    cut(c, [((.165, 0, 1.42), (-1, 0, 0)), ((0, 0, 1.25), (0, 0, -1)), ((0, 0, 1.55), (0, 0, 1)), ((.36, 0, 1.42), (1, 0, .10))], lambda p: MOSS, lambda p: .024, .45); tube(c, "torso", [(1.30, .012), (1.44, .018), (1.545, .020)], MOSS, 14, False)
    tube(c, "arm", [(.33, .020), (.40, .024), (.45, .018), (.51, .028), (.57, .022), (.64, .028)], lambda i, j: shade(MOSS, .90 + .12 * math.cos(j * math.tau * 4 + i * 5)), 12)
    with c.use(both=True): c.trim("arm", [(.640, a, .030) for a in range(0, 360, 36)], .011, CREAM, 4, 1, True)
    with c.use(mat="leather"):
        hug(c, "torso", [(.945, .026), (1.03, .022), (1.12, .022), (1.21, .022), (1.30, .024), (1.39, .026)], lambda i, j: shade(SADDLE, lerp(.80, 1.02, i)), .012, 20, 60)
        for row, (z, L, w, col) in enumerate(((1.125, .165, .098, SADDLE), (1.240, .170, .104, TAN))):
            for i in range(9):
                a = -96 + 24 * i + 12 * (row % 2); a = a if a < 100 else None
                if a is not None: leaf(c, aim(b.on("torso", z, a, .040 + .003 * row), (0, 0, -1), b.way("torso", a)), L, w, shade(col, .95 + .08 * (i % 2)), shade(col, 1.25), .06)
        for s in (-1, 1): c.trim("torso", [(1.385, s * a, .048) for a in (0, 25, 50, 75, 100)], .012, BARK, 4, 1)
        band(c, round_(b, "torso", .955, .050, 18), .066, .014, BARK, closed=True, stitch=FLAX); band(c, round_(b, "torso", .905, .066, 16, wave=-.022), .030, .012, SADDLE, closed=True)
        for a in (-62, 122):
            with c.use(bone="hips", at=aim(b.on("torso", .885, a, .096), (0, 0, 1), b.way("torso", a))): c.box((.070, .050, .105), TAN, .010); c.slab([(-.038, .058), (.038, .058), (.036, .012), (0, -.012), (-.036, .012)], .062, SADDLE, .005); stud(c, (0, .031, .006), (0, 1, 0), .009, GOLD)
    falcon(c, aim(b.on("torso", .955, 0, .076), (0, 0, 1), (0, -1, 0)), .062, GOLD, .016)
    # shoulder of three leaves on the bow arm, one small plate on the other
    with c.use(bone="upperarm", mat="metal"):
        for x, L, R, q, col in ((.345, .150, .135, 62, BRONZE), (.270, .160, .160, 66, LEAF), (.190, .170, .185, 70, BRONZE)): spaulder(c, x, L, R, q, col, GOLD)
    # coat tails, lined with cream
    f = bell(b, .950, .36, (.335, .295), .036, .016, 8, .55); a0, a1 = 26, 172
    def tail(u, v): q = lerp(a0, a1, u); return f(q, lerp(.945, .36 + .10 * (1 - ease(0, .22, u)) + .05 * ease(.8, 1, u), v))
    with c.use(bone="robe", both=True):
        lined(c, tail, 12, 5, lambda u, v: shade(CREAM, .95 - .1 * v), lambda u, v: shade(MOSS, lerp(1.04, .74, v) * (.96 + .06 * math.cos(math.tau * 4 * u))), .014, 60)
        c.sweep([tail(0, v) for v in (0, .2, .4, .6, .8, 1)] + [tail(i / 12, 1) for i in range(1, 13)] + [tail(1, v) for v in (.8, .6, .4, .2, 0)], .010, BRONZE, 3, 1)
        p = tail(.12, .86); o = V((math.sin(math.radians(44)), -math.cos(math.radians(44)), .15)); [leaf(c, aim(p + o * .010, way, o), L, .040, SPRING, CREAM) for way, L in (((.1, 0, 1), .11), ((.75, .6, .55), .085), ((-.5, -.5, .6), .070))]
    with c.use(mat="leather", bone="robe", both=True):      # leather leaves over the hips
        for a, L, w, col in ((52, .19, .120, SADDLE), (118, .19, .120, SADDLE), (85, .23, .135, TAN)): leaf(c, aim(f(a, .925, .022), f(a, .74, .03) - f(a, .925, .022), b.way("torso", a)), L, w, col, shade(col, 1.25), .03)
    # half gloves, bracers with a leaf plate
    n = Part("hands", b); n.mat = "leather"
    n.fit([((.770, 0, 1.42), (-1, 0, 0)), ((.925, 0, 1.42), (1, 0, 0))], SADDLE, .010, keep=.05)
    with n.use(both=True):
        hug(n, "arm", [(.655, .030), (.72, .022), (.795, .020), (.812, .024)], lambda i, j: shade(BARK, .95 + .2 * i), .013, 12)
        for t, q in ((.665, .040), (.795, .034)): n.trim("arm", [(t, a, q) for a in range(0, 360, 40)], .009, FLAX, 4, 1, True)
        band(n, round_(b, "arm", .735, .038, 9, 150, 390), .020, .008, SADDLE)
        with n.use(mat="metal", bone="lowerarm"): leaf(n, aim((.815, 0, 1.500), (-1, 0, .10), (.1, 0, 1)), .215, .110, BRONZE, GOLD, .05); leaf(n, aim((.800, 0, 1.518), (-1, 0, .10), (.1, 0, 1)), .125, .055, LEAF, SPRING, .03)
        for y in (-.030, .012): stud(n, (.868, y, 1.474), (0, 0, 1), .009, BRONZE)
    l = trousers(b, rgb("a08a5e"))
    # tall boots with a leaf over the knee
    f = Legwear("feet", b, ("skin_feet",)); f.mat = "leather"; shoe(f, BARK, SOOT, SADDLE, .012)
    with f.use(both=True):
        hug(f, "leg", [(.085, .020), (.15, .022), (.24, .024), (.33, .030), (.405, .036)], lambda i, j: shade(BARK, .85 + .28 * i), .012, 14, 60)
        hug(f, "leg", [(.335, .046), (.415, .058)], lambda i, j: shade(TAN, 1.08 - .16 * i), .014, 14, 50); f.trim("leg", [(.338, a, .058) for a in range(0, 360, 30)], .009, BRONZE, 4, 1, True)
        for z in (.14, .26): band(f, round_(b, "leg", z, .038, 10), .024, .008, SOOT, closed=True); buckle(f, b.on("leg", z, 38, .048), b.way("leg", 38), (1, 1, 0), .016, .015, BRONZE)
        with f.use(bone="lowerleg", mat="metal"): leaf(f, aim(b.on("leg", .150, 0, .046), (0, -.14, 1), (0, -1, 0)), .175, .088, LEAF, BRONZE, 0)
        with f.use(bone="knee", mat="metal"): leaf(f, aim(b.on("leg", .400, 0, .060), (0, -.10, 1), (0, -1, 0)), .175, .125, BRONZE, GOLD, .02); leaf(f, aim(b.on("leg", .405, 0, .080), (0, -.10, 1), (0, -1, 0)), .105, .065, LEAF, SPRING, .02)
    # recurve bow, bronze at its tips
    T = (.625, .200); m, at = bow(b, [(0, 0, .025, .021), (.08, -.004, .025, .021), (.17, -.012, .021, .015), (.32, .030, .025, .012), (.46, .120, .022, .011), (.57, .195, .017, .010), (.635, .205, .012, .010), (.672, .165, .008, .009)], HEART, shade(YEW, 1.15))
    winding(m, at, -.052, .052, (.028, .030), SADDLE, 6); [winding(m, at, s * .205, s * .245, (.020, .027), LEAF, 3, "cloth") for s in (-1, 1)]; string(m, T, CREAM)
    for z in (-1, 1):      # a green stone on each side of the grip, as on its icon
        with m.use(at=move(*at(.095 * z)), mat="glow"): m.ball((.030, .022, .036), LEAF, 7, 4)
    with m.use(mat="metal"):
        for s in (-1, 1):
            m.sweep([at(s * .625) + V((-.004, 0, 0)), at(s * .655), at(s * .680) + V((.022, 0, 0)), at(s * .672) + V((.062, -s * .006, 0))], [.017, .016, .013, .002], [BRONZE, GOLD], 6, 2)
            for y in (.195, .255): p = at(s * y); q = V((0, 0, .020 * math.exp(-((s * y + .085) / .035) ** 2))); m.sweep([p + q + V((math.cos(t) * .024, 0, math.sin(t) * .029)) for t in (math.tau * i / 8 for i in range(8))], .009, BRONZE, 3, 1, True)
            for z in (-1, 1): leaf(m, aim(at(s * .265) + V((.006, 0, z * .020)), V((-.22, s, 0)), (.3, 0, z)), .13, .036, LEAF, SPRING, 0)
    # quiver with a cream cuff and a plate of leaves
    def dress(o):
        with o.use(mat="leather"):
            o.lathe([(.001, .800, SOOT), (.040, .790, BARK), (.050, .60, BARK), (.057, .36, SADDLE), (.064, .170, SADDLE), (.055, .170, SOOT), (.001, .27, SOOT)], SADDLE, 14, 40)
        with o.use(mat="fur"): o.lathe([(.058, .150), (.076, .160), (.080, .185), (.074, .215), (.060, .222)], CREAM, 14, 60, lobes=.03)
        with o.use(mat="metal"):
            for z, r in ((.50, .056), (.74, .046)): o.lathe([(r - .008, z - .016), (r + .008, z - .010), (r + .008, z + .010), (r - .008, z + .016)], BRONZE, 14)
            o.sweep([(0, 0, .78), (0, 0, .81), (0, 0, .85)], [.034, .024, .002], [BRONZE, GOLD], 8, 1)
            for x, z, L, col in ((-.024, .34, .15, LEAF), (.024, .34, .15, LEAF), (0, .29, .20, BRONZE)): leaf(o, aim((x, .058 - .3 * abs(x), z), (x * 5, -.02, 1), (x * 12, 1, 0)), L, .052, col, GOLD, 0)
    o, spots = quiver(b, ((.030, .008, 40, .02, 2), (-.024, .026, 80, .035, -2), (.004, -.032, 10, .015, 0), (-.032, -.016, 60, .05, 1)), dress)
    with o.use(at=aim(ARROW, ARROW_WAY, (0, 1, 0)), bone="arrow"): arrow(o, .70, YEW, (CREAM, SPRING), BRONZE)
    for i, s in enumerate(spots):
        with o.use(at=s): arrow(o, .30, HEART, ((SPRING, CREAM), (CREAM, MOSS))[i % 2], None)
    p = sling(o, b, .046, BARK, FLAX, .078); buckle(o, p[8][0] + p[8][1] * .012, p[8][1], p[9][0] - p[7][0], .030, .028, GOLD)
    return [h, k, c, n, l, f, m, o]

# ---------- class 3: lord or lady of the wind ----------
class Enamel(Part):
    """White plates are lacquered: as metal they would look like steel."""
    def solid(s, P, F, C, smooth=40, keep=False):
        mat = s.mat; blue = C[2] if not isinstance(C[0], (tuple, list, V)) else sum(c[2] for c in C) / len(C)
        if mat == "metal" and blue > .5: s.mat = "matte"
        super().solid(P, F, C, smooth, keep); s.mat = mat
class EnamelLegs(Enamel, Legwear): pass
def three(b):
    # falcon helm: a beak over the brow, plumage of white, emerald and gold, wings swept back
    h = Enamel("head", b, ("hair_top",)); h.mat = "metal"
    with h.use(bone="head"):
        lean = lambda c: 1.970 + .045 * c; rows = ((1, 0), (1.03, .22), (.98, .48), (.82, .74), (.52, .93), (.20, 1.0), (.01, 1.005)); G = .056
        def crown(u, v):
            a = math.tau * u; s, c = math.sin(a), math.cos(a); k, z = rows[round(v * 6)]; return V((s * (.236 + G) * k, .012 - c * (.240 + G) * k + .035 * z * z, lean(c) * (1 - z) + 2.225 * z))
        shell(h, crown, 20, 6, lambda u, v: blend(WHITE, PEARL, v), (0, -1, 0)); base = lambda a, more=0.0: crown((a / math.tau) % 1, 0) + V((math.sin(a), -math.cos(a), 0)) * more
        band(h, [(base(math.tau * i / 24, .004) + V((0, 0, .018)), V((math.sin(math.tau * i / 24), -math.cos(math.tau * i / 24), .1)).normalized()) for i in range(24)], .050, .014, GOLD, shade(GOLD, .8), True)
        for lay_, (el, L, w, n, col, tip) in enumerate(((24, .17, .130, 11, EMERALD, GOLD), (42, .17, .125, 9, MINT, WHITE), (59, .17, .115, 6, EMERALD, GOLD))):      # plumage, combed back
            for i in range(n):
                az = 180 + (i - (n - 1) / 2) * 264 / n; p = on_skull(az, el, G + .022 + .008 * lay_); q = on_skull(lerp(az, 180, .10), el - 13, G + .046 + .008 * lay_); leaf(h, aim(p, q - p, p - SKULL), L, w, col, tip, .06)
        h.sweep([(0, .10, 2.235), (0, -.10, 2.225), (0, -.255, 2.165), (0, -.345, 2.075), (0, -.352, 1.985)], [.012, .046, .056, .038, .002], [GOLD, GOLD, shade(GOLD, 1.12), shade(GOLD, .9)], 8, 3, flat=.8)      # the beak
        with h.use(both=True):
            h.sweep([base(math.radians(4), .020) + V((0, 0, .020)), base(math.radians(28), .026) + V((0, 0, .062)), base(math.radians(58), .024) + V((0, 0, .090)), base(math.radians(82), .030) + V((0, 0, .150))], [.020, .024, .018, .002], GOLD, 5, 2, flat=.7)      # stern brows
            with h.use(mat="glow", at=aim(on_skull(21, 40, G + .018), (.9, .35, .30), on_skull(21, 40) - SKULL)): h.slab([(-.012, -.034), (.016, -.006), (.010, .040), (-.012, .018)], .016, WIND, .003)
            h.sweep([on_skull(a, e, G + q) for a, e, q in ((30, 38, .004), (38, 52, .018), (58, 66, .024), (100, 74, .020))], [.003, .013, .012, .002], GOLD, 4, 2, flat=.8)
            root = base(math.radians(80), .016) + V((0, 0, .030)); stud(h, root + V((.012, -.012, 0)), (1, -.2, 0), .040, GOLD)
            with h.use(mat="glow"): stud(h, root + V((.036, -.018, 0)), (1, -.2, 0), .020, WIND, "glow")
            for i, (el, L, w, col, tip) in enumerate(((62, .40, .100, WHITE, EMERALD), (44, .47, .105, WHITE, EMERALD), (27, .43, .100, WHITE, EMERALD), (10, .34, .090, MINT, JADE), (-8, .24, .080, MINT, JADE))):
                e = math.radians(el); feather(h, aim(root + V((.012 - .003 * i, .010 * i, -.004 * i)), (.30, .95 * math.cos(e), math.sin(e)), (1, -.32, 0)), L, w, col, tip, None, .10, 0, GOLD)
    # white coat: collar, folded sleeves; an emerald breastplate with the golden falcon
    c = Enamel("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    cut(c, [((.185, 0, 1.36), (-1, 0, -.8)), ((0, 0, 1.55), (0, 0, 1)), ((.36, 0, 1.42), (1, 0, .10)), ((0, 0, 1.25), (0, 0, -1))], lambda p: WHITE, lambda p: .026, .55); tube(c, "torso", [(1.30, .012), (1.44, .018), (1.54, .018)], WHITE, 14, False)
    tube(c, "arm", [(.33, .020), (.40, .026), (.45, .020), (.51, .030), (.57, .024), (.64, .036)], lambda i, j: blend(PEARL, WHITE, .5 + .5 * math.cos(j * math.tau * 4 + i * 5)), 12)
    with c.use(both=True): band(c, round_(b, "arm", .625, .036, 12), .040, .010, EMERALD, GOLD, True)
    def collar(u, v): a = math.radians(lerp(34, 326, u)); w = math.sin(math.radians(180 * u)); r = lerp(.118, .150 + .030 * w, v); return V((math.sin(a) * r, .014 - math.cos(a) * r * 1.05, lerp(1.475, 1.535 + .040 * w, v)))
    lined(c, collar, 16, 2, EMERALD, lambda u, v: WHITE, .012); c.sweep([collar(i / 16, 1) for i in range(17)], .010, GOLD, 4, 1)
    with c.use(mat="metal"):
        hug(c, "torso", [(.955, .028), (1.03, .024), (1.12, .024), (1.21, .026), (1.30, .030), (1.385, .032)], lambda i, j: blend(JADE, EMERALD, i), .014, 22, 60)
        for s in (-1, 1): band(c, [(b.on("torso", t, s * a, g), b.way("torso", s * a)) for t, a, g in ((1.36, 36, .036), (1.44, 48, .034), (1.45, 90, .036), (1.44, 130, .034), (1.36, 146, .036))], .060, .012, EMERALD, GOLD)
        c.trim("torso", [(1.385, a, .046) for a in range(48, 313, 24)], .012, GOLD, 4, 1)
    with c.use(mat="metal", both=True):
        for z, a in ((1.125, 66), (1.055, 58)): c.trim("torso", [(z - .045, 3, .042), (z, a * .5, .041), (z + .055, a, .041), (z + .070, a + 34, .041)], .010, GOLD, 4, 2)
    falcon(c, aim(b.on("torso", 1.295, 0, .064), (0, .06, 1), (0, -1, 0)), .180, GOLD, .022)
    stud(c, b.on("torso", 1.285, 0, .076), (0, -1, 0), .030, WIND, "glow")
    with c.use(mat="glow", both=True): c.trim("torso", [(1.105, 5, .040), (1.135, 28, .040), (1.175, 56, .040)], .007, WIND, 4, 2)
    band(c, round_(b, "torso", .955, .052, 18), .070, .014, WHITE, GOLD, True)
    falcon(c, aim(b.on("torso", .960, 0, .078), (0, 0, 1), (0, -1, 0)), .080, GOLD, .018); stud(c, b.on("torso", .955, 0, .092), (0, -1, 0), .015, WIND, "glow")
    # plumage of plates on the bow arm, a slender cap on the other
    with c.use(mat="metal", bone="upperarm"):
        for x, L, R, q, col in ((.355, .180, .130, 60, EMERALD), (.265, .185, .160, 66, WHITE), (.165, .200, .192, 72, EMERALD)): spaulder(c, x, L, R, q, col, GOLD, .045)
        with c.use(at=right()): spaulder(c, .250, .150, .118, 52, WHITE, GOLD, .015)
    with c.use(bone="upperarm"):
        for y, L, w in ((-.075, .26, .115), (.075, .26, .115), (0, .34, .125)): feather(c, aim((.185, y * .8, 1.640 - 2.5 * y * y), (1, y * 2.6, .10), (0, y * 4, 1)), L, w, WHITE, EMERALD, None, .10, 0, GOLD)
    # long coat tails, white outside and emerald within, and a tabard between them
    f = bell(b, .955, .20, (.370, .330), .036, .020, 8, .55); a0, a1 = 30, 173
    def tail(u, v): return f(lerp(a0, a1, u), lerp(.950, .21 + .16 * (1 - ease(0, .30, u)) + .06 * ease(.75, 1, u) - .02 * math.cos(u * 25), v))
    with c.use(bone="robe", both=True):
        lined(c, tail, 13, 6, lambda u, v: shade(EMERALD, 1.05 - .3 * v), lambda u, v: EMERALD if v > .9 else blend(shade(WHITE, .97 + .04 * math.cos(u * 25)), MINT, ease(.45, .84, v) * .55), .014, 60)
        with c.use(mat="metal"):
            c.sweep([tail(0, v) for v in (0, .17, .33, .5, .67, .83, 1)] + [tail(i / 13, 1) for i in range(1, 14)] + [tail(1, v) for v in (.83, .67, .5, .33, .17, 0)], .012, GOLD, 4, 1)
            c.sweep([tail(i / 13, .835) + b.way("torso", lerp(a0, a1, i / 13)) * .007 for i in range(14)], .008, GOLD, 3, 1)
        for u, L in ((.14, .15), (.36, .12), (.58, .10)):      # embroidered plumes
            for d in (0, -1, 1) if u < .2 else (0,): p, q = tail(u + .035 * d, .80), tail(u + .10 * d, .64); o = b.way("torso", lerp(a0, a1, u)); leaf(c, aim(p + o * .012, q - p, o), L * (1 - .3 * abs(d)), .050, EMERALD, GOLD, 0, thick=.10)
    with c.use(bone="apron"):
        def tab(u, v): w = .062 * (1 + .25 * v) * (1 if v < .85 else 1 - (v - .85) * 5.5); return V(((2 * u - 1) * w, f(0, max(.955 - .47 * v, .5)).y - .006 - .010 * math.cos((2 * u - 1) * 2), .950 - .47 * v))
        lined(c, tab, 2, 7, lambda u, v: JADE, lambda u, v: shade(EMERALD, 1.1 - .25 * v), .012); c.sweep([tab(0, v / 7) for v in range(8)] + [tab(1, v / 7) for v in range(7, -1, -1)], .009, GOLD, 4, 1); falcon(c, aim(tab(.5, .60) + V((0, -.014, 0)), (0, 0, 1), (0, -1, 0)), .055, GOLD, .010)
    with c.use(mat="metal", bone="robe", both=True):
        for a, L, w, col in ((48, .20, .115, EMERALD), (120, .20, .115, EMERALD), (84, .25, .135, WHITE)): leaf(c, aim(f(a, .925, .024), f(a, .74, .036) - f(a, .925, .024), b.way("torso", a)), L, w, col, GOLD, .03)
    # gauntlets
    n = Enamel("hands", b, ("skin_hands",)); n.mat = "leather"
    n.fit([((.770, 0, 1.42), (-1, 0, 0))], EMERALD, .011, keep=.05)
    with n.use(both=True, mat="metal"):
        hug(n, "arm", [(.655, .042), (.72, .026), (.795, .020), (.815, .026)], lambda i, j: shade(WHITE, 1 - .1 * i), .013, 12)
        for t, q in ((.660, .054), (.808, .038)): n.trim("arm", [(t, a, q) for a in range(0, 360, 40)], .010, GOLD, 4, 1, True)
        with n.use(bone="lowerarm"):
            for L, w, col, z in ((.235, .105, EMERALD, 1.500), (.135, .055, WHITE, 1.520)): leaf(n, aim((.815, 0, z), (-1, 0, .14), (.14, 0, 1)), L, w, col, GOLD, .08)
        with n.use(bone="hand"): leaf(n, aim((.835, -.005, 1.478), (1, 0, -.14), (.14, 0, 1)), .105, .085, WHITE, GOLD, -.03)
    with n.use(both=True, bone="lowerarm"): stud(n, (.780, 0, 1.522), (0, 0, 1), .014, WIND, "glow")
    l = trousers(b, rgb("4d8f74"))
    # winged boots
    f_ = EnamelLegs("feet", b, ("skin_feet",)); f_.mat = "metal"; shoe(f_, WHITE, JADE, GOLD, .022, .004)
    with f_.use(both=True):
        hug(f_, "leg", [(.085, .022), (.15, .024), (.24, .026), (.33, .032), (.40, .040)], lambda i, j: shade(WHITE, .90 + .10 * i), .013, 13, 60)
        for z, q, wave in ((.400, .054, .035), (.130, .040, 0)): f_.trim("leg", [(z + wave * math.cos(math.radians(a)), a, q) for a in range(0, 360, 30)], .012, GOLD, 4, 1, True)
        with f_.use(bone="lowerleg"):
            leaf(f_, aim(b.on("leg", .150, 0, .048), (0, -.12, 1), (0, -1, 0)), .215, .100, EMERALD, GOLD, 0); stud(f_, b.on("leg", .335, 0, .082), (0, -1, .1), .013, WIND, "glow")
            for i, (el, L) in enumerate(((68, .23), (42, .20), (16, .15))): e = math.radians(el); feather(f_, aim(b.on("leg", .175 - .012 * i, 112, .040), (.35, .9 * math.cos(e), math.sin(e)), (1, -.3, 0)), L, .070, WHITE, EMERALD, None, .10, 0, GOLD)
        with f_.use(bone="knee"): leaf(f_, aim(b.on("leg", .415, 0, .062), (0, -.10, 1), (0, -1, 0)), .175, .125, GOLD, WHITE, .02)
    # half a cape from the bow shoulder, clear of the quiver, its hem of feathers; the wind itself
    k = Enamel("back", b); k.mat = "cloth"
    def cape(u, v):
        z = lerp(1.455, .42, v); inner = np.interp(z, (.42, .70, .95, 1.10, 1.46), (-.20, .02, .150, .115, .010)); outer = lerp(.250, .44, v ** .7)
        x = lerp(inner, outer, u); return V((x, .165 + .20 * v ** 1.1 - .06 * u ** 3 * (1 - v) + .022 * math.cos(u * 14) * (.25 + v), z + .035 * math.sin(u * 3.1) * (1 - v)))
    with k.use(bone="cape"):
        lined(k, cape, 9, 8, lambda u, v: blend(shade(EMERALD, 1.08), MINT, ease(.55, 1.0, v) * .55), lambda u, v: MINT, .012, 60)
        with k.use(mat="metal"): k.sweep([cape(0, v / 8) for v in range(9)], .010, GOLD, 4, 1); k.sweep([cape(1, v / 8) for v in range(9)], .010, GOLD, 4, 1); k.sweep([cape(i / 6, 0) + V((0, 0, .004)) for i in range(7)], .015, GOLD, 5, 1)
        for lay_, (v, L, w, m_, col, tip) in enumerate(((.93, .27, .115, 7, WHITE, EMERALD), (.78, .23, .110, 6, MINT, GOLD), (.64, .19, .100, 5, EMERALD, WHITE))):
            for i in range(m_): u = (i + .5 * (lay_ % 2) + .25) / (m_ - .25 if lay_ % 2 == 0 else m_ + .25); p = cape(min(u, .97), v); feather(k, aim(p + V((0, .012 + .006 * lay_, 0)), (.16 * (u - .5) + .06, .17, -1), (0, 1, .17)), L * (1 + .10 * (i % 2)), w, col, tip, None, .06, 0, GOLD)
    y = max(cape(u / 20, v / 40).y for u in range(4, 18) for v in range(9, 16))
    with k.use(bone="cape"): falcon(k, aim(V((cape(.5, .30).x, y + .012, cape(.5, .30).z)), (0, -.10, 1), (0, 1, .10)), .080, GOLD, .014)
    falcon(k, aim((.105, .205, 1.445), (.1, -.1, 1), (0, 1, .1)), .060, GOLD, .014)
    with k.use(bone="float", mat="glow"):
        for turn_, big in ((0, 1), (180, .96)):      # two streaks chasing each other round the hero
            for R, r, lo, hi in ((.86, .020, -62, 52), (.76, .010, -40, 30)): k.sweep([real((math.cos(math.radians(a + turn_)) * R * big * (1 + .14 * q), .50, 1.52 + math.sin(math.radians(a + turn_)) * R * big * (1 + .14 * q))) for q in (i / 12 for i in range(13)) for a in (lerp(lo, hi, q),)], [.001] + [r * math.sin(math.pi * (i / 12) ** .7) for i in range(1, 12)] + [.001], [MINT, WIND, WIND], 3, 1, flat=.6, up=(0, 1, 0))
        for x, z, L, q in ((-1.0, 1.66, .10, 8), (-.80, 1.02, .07, -10), (1.02, 1.44, .10, -8), (.78, 2.16, .08, 14)):
            with k.use(at=Matrix.Translation(real((x, .50, z))) @ turn(y=q)): k.gem(.030 * L / .10, L, WIND, 5, .8)
    # great bow: two wings of white and gold, the wind in its veins
    T = (.665, .200); m, at = bow(b, [(0, 0, .027, .023), (.08, -.006, .027, .023), (.18, -.020, .024, .018), (.33, .026, .029, .015), (.48, .120, .026, .014), (.60, .196, .020, .012), (.675, .200, .014, .012), (.722, .150, .008, .010)], WHITE, GOLD, 8); m.M = ["matte"] * len(m.M)
    winding(m, at, -.052, .052, (.030, .032), EMERALD, 6); string(m, T, WIND, "glow", .006)
    side = lambda y: V((0, 0, .020 * math.exp(-((y + .085) / .035) ** 2)))
    with m.use(mat="metal"):
        for s in (-1, 1):
            m.sweep([at(s * .665), at(s * .700), at(s * .722) + V((.030, 0, 0)), at(s * .715) + V((.085, -s * .012, 0))], [.019, .018, .014, .002], GOLD, 6, 2)
            for y, r in ((.070, .031), (.200, .029), (.262, .031)): p = at(s * y) + side(s * y); m.sweep([p + V((math.cos(t) * r * .85, 0, math.sin(t) * r)) for t in (math.tau * i / 8 for i in range(8))], .008, GOLD, 3, 1, True)
            for z in (-1, 1): leaf(m, aim(at(s * .275) + V((.004, 0, z * .024)), V((-.24, s, 0)), (.2, 0, z)), .20, .050, EMERALD, GOLD, 0)
    for s in (-1, 1):
        with m.use(mat="glow"): m.sweep([at(s * y) + V((d, 0, 0)) for y, d in ((.28, .016), (.36, .017), (.44, .017), (.52, .016), (.60, .014))], [.002, .009, .010, .008, .002], WIND, 4, 1); stud(m, at(s * .231) + V((.018, 0, 0)), (1, 0, 0), .017, WIND, "glow")
        for y, L, q in ((.30, .20, .95), (.40, .18, 1.25), (.50, .15, 1.7)): feather(m, aim(at(s * y) + V((.010, 0, 0)), (.62, s * q, 0), (0, 0, 1)), L, .062, WHITE, EMERALD, None, 0, -.10 * s, GOLD)
    # quiver
    def dress(o):
        with o.use(mat="matte"):
            o.lathe([(.001, .820, GOLD), (.038, .800, WHITE), (.050, .60, WHITE), (.058, .36, WHITE), (.066, .165, WHITE), (.056, .165, JADE), (.001, .27, JADE)], WHITE, 14, 40)
        with o.use(mat="metal"):
            for z, r in ((.175, .066), (.52, .055), (.745, .044)): o.lathe([(r - .008, z - .020), (r + .010, z - .013), (r + .010, z + .013), (r - .008, z + .020)], GOLD, 14)
            o.sweep([(0, 0, .80), (0, 0, .84), (0, 0, .90)], [.034, .024, .002], GOLD, 8, 1)
            for x, z, L, col in ((-.028, .22, .20, EMERALD), (.028, .22, .20, EMERALD), (0, .24, .25, GOLD)): leaf(o, aim((x, .066 - .3 * abs(x), z), (x * 3, -.04, 1), (x * 12, 1, 0)), L, .056, col, GOLD if x else WHITE, 0)
        with o.use(mat="glow"):
            for a in (0, 40, -40): q = math.radians(a); o.sweep([(math.sin(q) * r, math.cos(q) * r, z) for z, r in ((.555, .056), (.64, .052), (.72, .049))], [.002, .008, .002], WIND, 4, 1)
    o, spots = quiver(b, ((.030, .008, 40, .02, 2), (-.024, .026, 80, .035, -2), (.004, -.032, 10, .015, 0), (-.032, -.016, 60, .05, 1)), dress)
    with o.use(at=aim(ARROW, ARROW_WAY, (0, 1, 0)), bone="arrow"): arrow(o, .72, WIND, (MINT, WIND), MINT, "glow", "glow", 1.1)
    for i, s in enumerate(spots):
        with o.use(at=s): arrow(o, .30, GOLD, ((WIND, MINT), (WHITE, EMERALD))[i % 2], None, glow=None if i % 2 else "glow")
    p = sling(o, b, .040, EMERALD, None, .086); stud(o, p[8][0] + p[8][1] * .012, p[8][1], .024, GOLD)
    return [h, c, n, l, f_, k, m, o]

run("archer", {1: one, 2: two, 3: three}, {1: ("bow_common", "main"), 2: ("bow_rare", "main")})
