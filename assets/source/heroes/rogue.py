"""The Rogue: cutpurse -> assassin -> ninja lord. Sea green turning into the blue of night, one crimson accent, and the raven of Ravenfall as a small sign.
  Blender -b --factory-startup --python assets/source/heroes/rogue.py [-- 2 picture.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

# The game's light is warm and turns dark cool colours brown: these are bluer and lighter than they shall look.
SEA, DEEP, TEAL, RAVEN = rgb("2b8785"), rgb("10707a"), rgb("158c98"), rgb("114e60")       # cloth of class 1 and 2, and the one feather
TAN, BARK, COAL = rgb("96704c"), rgb("6b4c38"), rgb("4a5f82")       # leather of class 1 and 2
NIGHT, MIDNIGHT, SLATE = rgb("2b3a5c"), rgb("1e2a47"), rgb("485a80")       # cloth, deepest folds and lacquered plates of class 3
RED, WINE, EMBER = rgb("d6262c"), rgb("a01c2c"), rgb("ff2a24")
RAG = rgb("5f9a58")
LINEN, IRON, STEEL, GOLD = rgb("d8c9a4"), rgb("a9b0b8"), rgb("cdd6e0"), rgb("cfa253")
SKULL, ROUND = V((0, .010, 1.883)), V((.249, .252, .261))
RAVEN_SIGN = [(0, -.50), (.13, -.26), (.10, -.08), (.42, -.30), (.38, -.06), (.70, -.02), (.60, .16), (1.0, .46), (.52, .36), (.20, .20), (.15, .36), (.0, .56)]
RAVEN_SIGN += [(-x, z) for x, z in RAVEN_SIGN[-2:0:-1]]

# ---------- small tools ----------
class Legwear(Part):
    """What is worn on one leg stays on its own side of the middle, or it would be torn when running."""
    def solid(s, P, F, C, smooth=40, keep=False):
        P = [s.at @ V(p) for p in P]; at, s.at = s.at, Matrix.Identity(4); super().solid([V((.004 if p.x < 0 else p.x, p.y, p.z)) for p in P] if s._twin else P, F, C, smooth, keep); s.at = at
def under(p):
    """Gap of a shirt that is worn under leather: none at the ribs, where it would come through."""
    return lerp(.014 + .012 * ease(.20, .30, p.x) - .018 * ease(.62, .76, p.x), -.008, ease(.02, .08, 1.36 - p.z)  * (1 - ease(.19, .23, p.x)))
def aim(p, way, face=(0, 1, 0)):
    """A matrix at p whose +Z points along `way` and whose flat side (Y) looks to `face`."""
    z = V(way).normalized(); x = V(face).cross(z).normalized(); y = z.cross(x); return Matrix.Translation(V(p)) @ Matrix((x, y, z)).transposed().to_4x4()
def lying(g, limb, t, a, gap, way=(0, 0, 1)): return aim(g.body.on(limb, t, a, gap), way, -g.body.way(limb, a))      # -Y points away from the body
def strap(g, P, N, w, h, color, edge=None, closed=False):
    """A flat band w wide and h thick along points P with outward directions N; edge: another colour along both sides, like a hem. It has no face on its inside."""
    n = len(P); Q, F, C = [], [], []; low = shade(color, .70); profile = ((-1, -.6, edge), (-1, .5, edge), (-.70, 1, color), (.70, 1, color), (1, .5, edge), (1, -.6, edge)) if edge else ((-1, -.6, low), (-.86, 1, color), (.86, 1, color), (1, -.6, low)); m = len(profile)
    for i in range(n):
        p = V(P[i]); d = (V(P[(i + 1) % n if closed else min(i + 1, n - 1)]) - V(P[i - 1 if closed else max(i - 1, 0)])).normalized(); s = d.cross(V(N[i])).normalized(); u = s.cross(d)
        for a, k, c in profile: Q.append(p + s * (a * w / 2) + u * (k * h)); C.append(c)
    F = [[i * m + a, i * m + a + 1, (i + 1) % n * m + a + 1, (i + 1) % n * m + a] for i in range(n if closed else n - 1) for a in range(m - 1)]
    g.solid(Q, F if closed else F + [list(range(m)), [n * m - m + a for a in range(m)]], C, 40)
def tube(g, limb, rows, color, thick=.012, n=12, edge=None, smooth=60):
    """Like Part.wrap all the way round, without the inside that nobody sees. rows: (t, gap)."""
    P, C = [], []; m = len(rows); rows = [(*rows[0], 0)] + [(*q, thick) for q in rows] + [(*rows[-1], 0)]
    for i, (t, gap, k) in enumerate(rows):
        for j in range(n): a = 360 * j / n; P.append(g.body.on(limb, t, a, gap + k)); c = color(min(max(i - 1, 0), m - 1) / max(m - 1, 1), j / n) if callable(color) else color; C.append((edge or shade(c, .7)) if not k else c)
    g.solid(P, [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m + 1) for j in range(n)], C, smooth)
def laid(g, limb, pts, k): rows = curve(pts, k) if k > 1 else pts; return [g.body.on(limb, t, a, q) for t, a, q in rows], [g.body.way(limb, a) for _, a, _ in rows]
def band(g, limb, pts, w, h, color, edge=None, k=3): strap(g, *laid(g, limb, pts, k), w, h, color, edge)
def round_(g, f, n, rows, smooth=60):
    """A closed ring of cloth from rows (v, how far outwards, colour(u)); f(u, v, outwards) -> point. Turned in at its hem, so that it has a thickness but no hidden inside."""
    g.solid([f(j / n, v, q) for v, q, _ in rows for j in range(n)], [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(len(rows) - 1) for j in range(n)], [c(j / n) for *_, c in rows for j in range(n)], smooth)
def belt(g, limb, t, gap, w, h, color, edge=None, n=16): strap(g, *laid(g, limb, [(t, 360 * i / n, gap(360 * i / n) if callable(gap) else gap) for i in range(n)], 1), w, h, color, edge, True)
def stitches(g, P, N, color, step=.034, r=.0048):
    """Short threads along a path."""
    P = [V(p) for p in P]; rest_ = step / 2
    with g.use(mat="cloth"):
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; L = d.length
            while rest_ < L: m = P[i].lerp(P[i + 1], rest_ / L) + V(N[i]) * .003; e = d.normalized() * step * .30; g.sweep([m - e, m + e], r, color, 3, 1, up=N[i], ends=False); rest_ += step
            rest_ -= L
def seam(g, limb, pts, color, k=3, **more): stitches(g, *laid(g, limb, pts, k), color, **more)
def wind(g, limb, t0, t1, turns, gap, color, slant=.012, n=10, thick=.012):
    """Bandage: each turn lies over the one before it, a little askew."""
    rows = [(0, -.5, .7)] + [q for i in range(turns) for q in ((i + .02, 0, .70), (i + .97, 1, 1.06))] + [(turns, -.5, .7)]; P, C = [], []
    for s, h, c in rows:
        for j in range(n): a = 360 * j / n; P.append(g.body.on(limb, lerp(t0, t1, s / turns) + slant * math.cos(math.radians(a)), a, gap + thick * h)); C.append(shade(color, c * (1 + .05 * math.sin(s * 5))))
    g.solid(P, [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(len(rows) - 1) for j in range(n)] , C, 35)
def cloth(g, f, nu, V_, color, inner, thick=.014, twin=False):
    """A sheet with its rows at the heights V_ (close ones give a sharp border), and another colour inside. f: u goes to the hero's left and v down when it hangs behind him."""
    start = len(g.C); nv = len(V_) - 1; g.sheet(lambda u, v: f(u, V_[round(v * nv)]), nu, nv, lambda u, v: color(u, V_[round(v * nv)]), thick, 60); k = 2 if twin else 1; n = (len(g.C) - start) // (2 * k)
    for j in range(k):
        for i in range(n): g.C[start + (2 * j + 1) * n + i] = shade(inner, 1.08 - .30 * V_[i % (nv + 1)])
def buckle(g, limb, t, a, gap, size, color, wide=1.0):
    """A square buckle with its tongue, lying on a limb."""
    with g.use(at=lying(g, limb, t, a, gap), mat="metal"): g.sweep([(-size * wide, 0, -size), (size * wide, 0, -size), (size * wide, 0, size), (-size * wide, 0, size)], size * .27, color, 4, 1, True); g.sweep([(-size * wide, -.004, 0), (size * wide, -.008, 0)], size * .16, shade(color, 1.15), 3, 1, ends=False)
def rivet(g, p, r, color):
    with g.use(at=Matrix.Translation(V(p)), mat="metal"): g.ball(r, color, 4, 2)
def pouch(g, at, w, h, d, color, metal):
    """A small bag on a belt: soft body, flap with a hem, strap and button. Its front looks to -Y."""
    with g.use(at=at, mat="leather"):
        with g.use(at=move(0, 0, -h * .06)): g.lathe([(.001, -h * .50, shade(color, .72)), (w * .46, -h * .44, shade(color, .82)), (w * .60, -h * .10), (w * .52, h * .42)], color, 8, 60, d / w * 1.02)
        g.slab([(-w * .52, h * .46), (-w * .58, .16 * h), (-w * .30, -h * .08), (w * .30, -h * .08), (w * .58, .16 * h), (w * .52, h * .46)], d * 1.24, shade(color, 1.16), 0)
        with g.use(at=move(0, -d * .64, h * .04)): g.box((w * .24, .012, h * .34), shade(color, .66), 0); rivet(g, (0, -.008, -h * .06), w * .085, metal)
def sign(g, at, size, color, thick=.012, mat="metal"):
    """The raven, wings spread."""
    with g.use(at=at, mat=mat): g.slab([(x * size, z * size) for x, z in RAVEN_SIGN], thick, color, 0)

# ---------- clothes ----------
def feather(g, at, length, width, color, tip):
    """One feather along +Z of `at`: flat across Y, with a light quill."""
    P, C, F = [], [], []
    for t, w, c in ((0, .34, color), (.30, .80, blend(color, tip, .45)), (.62, 1, tip), (.82, .74, tip), (1, .02, tip)):
        x, h = -.1 * t * t * length, .16 * width * (1 - t * .8); P += [(x - w * width / 2, 0, t * length), (x, -h, t * length), (x + w * width / 2, 0, t * length), (x, h, t * length)]; C += [shade(c, .88), shade(c, 1.2)] * 2
    for i in range(4): F += [[i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a] for a in range(4)]
    with g.use(at=at, mat="matte"): g.solid(P, F + [[3, 2, 1, 0], [16, 17, 18, 19]], C, 20)
def mantle(g, color, hem, side=.25, low=1.29, gap=.060, points=0.0):
    """The cloth of a hood lying on the shoulders: a cone, pushed outwards wherever the body is in its way. points: how ragged its hem is."""
    def at(u, v, more=0.0):
        a = math.tau * u + .36 * math.sin(4 * math.pi * u); c, q = math.cos(a), math.sin(a); p = V((q * lerp(.10, side, v), -c * lerp(.10, .185, v), lerp(1.535, lerp(1.455, low, abs(c) ** 1.5), v)))
        for _ in range(3):
            o, n, _, _ = g.body.tree.find_nearest(p); d = (p - o).dot(n)
            if d < gap + more: p = p + n * (gap + more - d)
        return p + V((0, 0, .02 * v * math.cos(6 * a) - points * ease(.6, 1, v) * (round(u * 24) % 2)))
    fold = lambda k: lambda u: shade(color, k - .08 * (round(u * 24) % 2)); edge = lambda u: hem; round_(g, at, 24, [(0, .007, fold(1.06)), (.45, .007, fold(1.0)), (.86, .007, fold(.90)), (.87, .007, edge), (1, .007, edge), (1, -.006, edge), (.6, -.012, edge)])
def on_skull(az, el, gap=0.0):
    a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    return SKULL + d * (1 / math.sqrt(sum((q / r) ** 2 for q, r in zip(d, ROUND))) + gap)
def hood(g, color, rim, inner, gap=.045, tip=.10, droop=.5, peak=.03, ridge=.035, brow=122, thread=None, crown=None):
    """A hood round the head, open at the face. tip: how far its end stands out at the back, droop: how much that hangs; peak: the rim's point above the brow."""
    e = math.radians(24); pole, up = V((0, math.cos(e), math.sin(e))), V((0, -math.sin(e), math.cos(e)))
    def at(u, v, more=0.0):
        f = math.tau * u + math.pi; top = math.cos(f); edge = brow + 6 * (1 - abs(top)) + 12 * max(0, -top) + peak * 180 * max(0, top) ** 6; q = math.radians(lerp(.6, edge, v)); d = pole * math.cos(q) + (up * top + V((1, 0, 0)) * math.sin(f)) * math.sin(q)
        r = 1 / math.sqrt(sum((a / b) ** 2 for a, b in zip(d, ROUND))) + gap + more + .012 * ease(.8, 1, v) + peak * ease(.7, 1, v) * max(0, top) ** 3; t = math.exp(-math.degrees(q) / 27); side = abs(math.sin(f)); r += ridge * max(0, top) ** 10 + .008 * side ** 4 + .009 * math.sin(f * 9) * math.sin(q) ** 2 * (1 - max(0, top))
        p = SKULL + d * r + V((0, .6, -droop)) * tip * t; return p - V((0, 0, .085 * ease(0, .24, SKULL.z - p.z)))
    round_(g, at, 24, [(i / 6, .008, lambda u, i=i: shade(color, (.84 + .22 * i / 6) * (1 - .06 * (round(u * 24) % 2)))) for i in range(7)] + [(q, -.008, lambda u: inner) for q in (1, .8, .55)])
    ring_ = [at(i / 24, 1.0) for i in range(24)]; strap(g, ring_, [(p - SKULL).normalized() for p in ring_], .034, .014, rim, None, True)
    if crown: P = [at(.5, v / 10, .008) for v in range(0, 10)]; strap(g, P, [(p - SKULL).normalized() for p in P], .062, .008, crown)      # a strip over the crown
    if thread:       # the seam over the crown, and the hem behind the rim
        if not crown: P = [at(.5, v / 14, .008) for v in range(1, 13)]; stitches(g, P, [(p - SKULL).normalized() for p in P], thread, .046, .0055)
        P = [at(i / 40, .90, .009) for i in range(4, 37)]; stitches(g, P, [(p - SKULL).normalized() for p in P], thread, .046, .005)
    return at
def scarf(g, color, dark, r=.064):
    """Thick turns of cloth round the neck, with a fold in each."""
    for z, w, q, tilt, c in ((1.500, .168, r, -.030, color), (1.536, .166, r * .55, .012, shade(dark, 1.1)), (1.575, .146, r * .72, -.014, color)): g.sweep([(math.sin(t) * w, -math.cos(t) * w + .008, z + tilt * math.cos(t) + .010 * math.sin(t * 3 + z * 40)) for t in (math.tau * i / 12 for i in range(12))], [q * (1 + .10 * math.sin(i * 2.6)) for i in range(12)], [shade(c, .92), c, shade(c, 1.08), shade(c, .92)], 5, 1, True, flat=.72)
def tail(g, path, width, color, dark, wide=(1, 0, 0), notch=.07, wave=.0, band_=None):
    """A loose end of cloth along a path, notched at the end, with a hem. wide: the direction of its width."""
    rows = [V(p) for p in curve(path, 3)]; n = len(rows) - 1; end = (rows[-1] - rows[-2]).normalized(); out = V(wide).cross(end).normalized()
    def at(u, v): return rows[round(v * n)] + V(wide) * (u - .5) * width * (.70 + .5 * v) - end * (notch * ease(.8, 1, v) * (1 - abs(2 * u - 1))) + out * wave * math.sin(v * 9 + u * 3) * v
    g.sheet(at, 2, n, lambda u, v: band_ if band_ and .80 < v < .93 else shade(blend(color, dark, v), 1.08 if .1 < u < .9 else .90), .012)
def shoe(g, color, sole, toe=0.0, grow=.010, split=False):
    """A closed shoe over the left foot with a welted sole, for both=True. toe: how much longer and more pointed; split: the big toe stands apart, as in a tabi."""
    P, F, C = [], [], []; rows = ((.098, .118, .018, .050), (.045, .121, .064, .135), (-.005, .122, .066, .140), (-.055, .125, .071, .112), (-.110, .126, .074, .088), (-.150, .127, .073, .070), (-.185 - toe * .5, .124, .050, .055), (-.205 - toe, .122, .012, .034 + toe * .2))
    if split: rows = rows[:5] + ((-.135, .126, .066, .070),)
    for y, x, w, h in rows:
        for i in range(10): t = math.tau * i / 10; c, q = math.cos(t), math.sin(t); P.append((x + math.copysign(abs(c) ** .7, c) * (w + grow), y, .016 + max(0, .5 + .5 * math.copysign(abs(q) ** .7, q)) * (h + grow - .010))); C.append(shade(color, .80 + .25 * max(0, q)))
    n = len(rows)
    for i in range(n - 1): F += [[i * 10 + a, i * 10 + (a + 1) % 10, i * 10 + 10 + (a + 1) % 10, i * 10 + 10 + a] for a in range(10)]
    with g.use(bone="foot"):
        g.solid(P, F + [list(range(10)), [n * 10 - 10 + a for a in range(10)]], C, 55)
        if split:
            for x, y, r in ((.088, -.150, (.034, .072, .046)), (.158, -.138, (.046, .066, .044))):
                with g.use(at=move(x, y, .048)): g.ball(r, lambda s: shade(color, .85 + .2 * s), 8, 5)
        out = [(.118, .118 + grow), (.050, .102), (.045, 0), (.040, -.10), (.055, -.19 - toe), (.092, -.232 - toe), (.110, -.206 if split else -.236 - toe), (.150, -.214 - toe * .7), (.196, -.17), (.206, -.10), (.196, 0), (.186, .102)]
        with g.use(at=Matrix.Translation((0, 0, .010)) @ turn(x=90), mat="leather"): g.slab([(x, -y) for x, y in out], .020, sole, 0)
def bodice(g, rows, color, edge=None, n=16): tube(g, "torso", rows, color, .016, n, edge)      # leather or plate round the ribs
def trousers(b, color, puff=0.0):
    """puff: how far they stand out above the knee, tied below it."""
    def gap(p): q = math.atan2(p.x - .118, -p.y); return .007 + .007 * ease(.20, .30, p.z) + .014 * ease(.86, .92, p.z) + puff * ease(.36, .47, p.z) * (1 - ease(.60, .88, p.z)) * ease(.02, .10, p.x) * (1 + .22 * math.sin(q * 7))
    l = Legwear("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    l.fit([((0, 0, .93), (0, 0, 1)), ((0, 0, .09), (0, 0, -1))], lambda p: shade(color, .80 + .26 * ease(.15, .85, p.z) + (.08 * math.sin(math.atan2(p.x - .118, -p.y) * 7) if puff else 0)), gap, keep=.18 if puff > .03 else .08); return l
def sleeves(c, color, end, low=1.10): c.fit([((0, 0, low), (0, 0, -1)), ((end, 0, 1.42), (1, 0, 0)), ((0, 0, 1.48), (-.25, 0, 1))], lambda p: shade(color, 1.04 - .22 * ease(.28, end, p.x)), under, keep=.06)

# ---------- weapons ----------
def grip(g, a, z, r, color, cord):
    """A handle from a to z, wound with cord."""
    n = 4; pr = [(.001, a)]
    for i in range(n): h = lambda q: lerp(a, z, (i + q) / n); pr += [(r * .86, h(.02), shade(color, .75)), (r * 1.06, h(.3), cord), (r * 1.06, h(.75), cord), (r * .86, h(.98), shade(color, .75))]
    with g.use(mat="leather"): g.lathe(pr + [(.001, z)], color, 6, 40, 1.15)
def knife(g, rows, steel, edge, handle, cord, metal, guard, long=.085, fuller=None):
    """A knife in the fist. rows: as for blade; guard: sweep points across the hilt (x is down, z forward)."""
    grip(g, -long, long * .75, .019, handle, cord)
    with g.use(mat="metal"):
        g.blade(rows, steel, edge); g.sweep(guard, [.007] + [.015] * (len(guard) - 2) + [.007], metal, 6, 2)
        with g.use(at=move(0, 0, -long - .008)): g.lathe([(.001, -.022), (.018, -.016), (.027, 0), (.018, .014), (.001, .016)], metal, 8)
        if fuller: g.blade([(z, w * .20, t * 1.18, *x) for z, w, t, *x in rows[:-1]], fuller, fuller)
def sabre(g, length, width, bend, steel, edge, ember):
    """A one-edged ninja blade, curving up (to -X); its edge is a line of light."""
    n = 7; P, F, C, E = [], [], [], []
    for i in range(n + 1):
        s = i / n; w = width * (1 + .30 * math.sin(s * math.pi * .9)) * (1 - ease(.80, 1.0, s) * .97); x = -bend * s ** 1.8 - width * .9 * ease(.80, 1.0, s); z = .085 + s * length; t = .024 * (1 - .55 * s)
        P += [(x + w, 0, z), (x + w * .30, t / 2, z), (x - w * .8, t * .42, z), (x - w, 0, z), (x - w * .8, -t * .42, z), (x + w * .30, -t / 2, z)]; C += [edge, steel, shade(steel, .72), shade(steel, .60), shade(steel, .72), steel]; E.append((x + w - .002, z, .0115 * (1 - .4 * s)))
    F = [[i * 6 + a, i * 6 + (a + 1) % 6, i * 6 + 6 + (a + 1) % 6, i * 6 + 6 + a] for i in range(n) for a in range(6)] + [list(range(6)), [n * 6 + a for a in range(6)]]
    with g.use(mat="metal"): g.solid(P, F, C, 14)
    with g.use(mat="glow"): g.blade([(z, r, r * 1.3, x) for x, z, r in E], ember, shade(ember, 1.3))
def kunai(g, at, size, steel, cord):
    """A throwing knife, point down, as it hangs in its loop."""
    with g.use(at=at, mat="metal"):
        g.blade([(-.62 * size, .002, .003), (-.20 * size, .13 * size, .05), (0, .045 * size, .03), (.06 * size, .04 * size, .02)], steel); g.sweep([(math.cos(t) * .07 * size, 0, .46 * size + math.sin(t) * .07 * size) for t in (math.tau * i / 6 for i in range(6))], .022 * size, steel, 4, 1, True)
        with g.use(mat="cloth"): g.sweep([(0, 0, .02 * size), (0, 0, .40 * size)], .045 * size, cord, 5, 1)
def star(g, at, r, color, ring):
    """A shuriken with four hooked points."""
    with g.use(at=at, mat="metal"):
        g.slab([(math.sin(a + .15 * (i % 2 == 0)) * r * q, math.cos(a + .15 * (i % 2 == 0)) * r * q) for i in range(8) for a, q in ((math.tau * i / 8, 1 if i % 2 == 0 else .34),)], .014, color, .005); g.sweep([(math.cos(t) * r * .2, -.008, math.sin(t) * r * .2) for t in (math.tau * i / 6 for i in range(6))], .007, ring, 4, 1, True)

# ---------- class 1: cutpurse ----------
def one(b):
    # a mended hood, a red neckerchief knotted in front, and a first raven feather
    h = Part("head", b, ("hair_top", "hair_low")); h.mat = "cloth"; THREAD = rgb("e6d9b4")
    with h.use(bone="head"):
        top = hood(h, SEA, shade(SEA, .72), shade(SEA, .55), tip=.22, droop=.75, peak=.025, thread=THREAD)
        def patch(u, v): return top(lerp(.63, .72, u) + .012 * v, lerp(.52, .74, v), .013)
        h.sheet(patch, 2, 2, lambda u, v: shade(TAN, 1.0 + .1 * u), .010); P = [patch(*q) for q in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0))]; stitches(h, P, [(p - SKULL).normalized() for p in P], THREAD, .036, .006)
        feather(h, aim(on_skull(78, 12, .060), (.18, .80, .85), (.9, -.45, 0)), .25, .070, RAVEN, TEAL)
    mantle(h, SEA, shade(SEA, .72)); scarf(h, RED, WINE)
    with h.use(at=move(.045, -.222, 1.500)): h.ball((.044, .036, .040), lambda s: shade(RED, .95 + .15 * s), 8, 5)
    tail(h, [(.055, -.225, 1.49), (.085, -.262, 1.42), (.100, -.262, 1.29)], .105, RED, WINE, band_=LINEN); tail(h, [(.035, -.225, 1.49), (.005, -.268, 1.43), (-.005, -.262, 1.34)], .090, RED, WINE, band_=LINEN)
    # linen shirt, laced leather jerkin with a mended side, belt with all he needs
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"; sleeves(c, LINEN, .45)
    with c.use(both=True):
        wind(c, "arm", .425, .470, 1, .016, shade(LINEN, .92), 0, 10, .016)      # rolled up sleeves
        c.sheet(lambda u, v: b.on("torso", .84 - .055 * v, lerp(0, 180, u), .030 + .022 * v + .008 * math.sin(u * 22)), 10, 1, lambda u, v: shade(LINEN, .92 - .12 * v - .06 * (round(u * 10) % 2)), .010)      # its tail below the jerkin
    with c.use(mat="leather"):
        bodice(c, [(.815, .066), (.88, .046), (.96, .032), (1.08, .030), (1.20, .030), (1.35, .032)], lambda i, j: shade(TAN, .78 + .26 * i), shade(BARK, .9), 20)
        with c.use(both=True):
            band(c, "torso", [(1.335, 36, .034), (1.44, 46, .020), (1.445, 130, .020), (1.335, 146, .034)], .082, .012, BARK)
            band(c, "torso", [(1.335, 7, .050), (1.20, 7, .048), (.98, 7, .050)], .042, .010, BARK, k=1)       # the laced opening
            seam(c, "torso", [(1.28, 62, .049), (1.04, 58, .049)], shade(LINEN, .85), step=.042)
        for i, t in enumerate((1.02, 1.10, 1.18)):
            for s in (1, -1): c.trim("torso", [(t, -7 * s, .062), (t + .04, 0, .068), (t + .08, 7 * s, .062)], .0065, THREAD, 4, 1)
        c.sweep([b.on("torso", 1.26, 5, .066), b.on("torso", 1.24, 9, .078), b.on("torso", 1.19, 12, .066)], .0065, THREAD, 4, 2)
        side = [(1.20, -34), (1.20, -58), (1.08, -60), (1.07, -36)]
        c.sheet(lambda u, v: b.on("torso", lerp(1.205, 1.075, v) + .008 * u, lerp(-34, -60, u), .049), 3, 2, shade(BARK, 1.25), .010); seam(c, "torso", [(t, a, .055) for t, a in side + side[:1]], LINEN, 1, step=.034)
        belt(c, "torso", .945, .052, .060, .014, BARK, n=20); buckle(c, "torso", .945, 0, .070, .036, IRON); band(c, "torso", [(.945, 12, .068), (.940, 24, .076), (.885, 28, .080), (.835, 28, .084)], .040, .008, shade(BARK, 1.15), k=2)
        for a in (12, -14, -100, 100, 178): rivet(c, b.on("torso", .945, a, .066), .009, IRON)
        with c.use(bone="hips"):
            pouch(c, lying(c, "torso", .885, -40, .085), .095, .105, .060, BARK, IRON); pouch(c, lying(c, "torso", .890, 142, .085), .100, .100, .060, shade(TAN, .85), IRON); pouch(c, lying(c, "torso", .895, -146, .085), .085, .085, .055, BARK, IRON)
            with c.use(at=lying(c, "torso", .870, 48, .088)):      # somebody else's purse, its strings cut
                with c.use(mat="cloth"): c.lathe([(.001, -.062, shade(WINE, .7)), (.036, -.052, shade(WINE, .8)), (.050, -.018, WINE), (.040, .018, RED), (.017, .034, WINE), (.030, .056, RED), (.001, .046, WINE)], RED, 9)
                with c.use(at=move(0, 0, .034)): c.sweep([(math.cos(t) * .021, math.sin(t) * .021, 0) for t in (math.tau * i / 6 for i in range(6))], .006, GOLD, 4, 1, True); c.sweep([(.01, -.02, 0), (.028, -.040, -.02), (.026, -.046, -.055)], .005, GOLD, 4, 2)
            with c.use(at=lying(c, "torso", .880, -70, .072), mat="metal"):       # a ring of picklocks
                c.sweep([(math.cos(t) * .026, 0, math.sin(t) * .026) for t in (math.tau * i / 8 for i in range(8))], .005, IRON, 4, 1, True)
                for x, L in ((-.016, .08), (0, .10), (.016, .07)): c.sweep([(x * .8, -.004, -.024), (x * 1.6, -.006, -.024 - L), (x * 1.6 + .014, -.006, -.026 - L)], .0055, IRON, 4, 1)
    # bandaged forearms
    n = Part("hands", b); n.mat = "cloth"
    with n.use(both=True):
        wind(n, "arm", .575, .790, 4, .008, shade(LINEN, .95)); belt(n, "arm", .600, .024, .030, .008, RED, n=10)
        for q in ((-.03, .055), (.015, .075)): n.sweep([b.on("arm", .600, 100, .034), b.on("arm", .600 + q[0], 104, .050), b.on("arm", .600 + q[0] * 1.8 + q[1] * .5, 108, .040)], [.008, .013, .010], [RED, WINE], 4, 2, flat=.4)
        wind(n, "arm", .835, .880, 1, .006, shade(LINEN, .88), 0, 10, .008)
        band(n, "arm", [(.78, 60, .020), (.82, 80, .018), (.85, 95, .016)], .034, .006, shade(LINEN, .92), k=2)
    # patched trousers
    l = trousers(b, rgb("5d6478"), .016); K = rgb("7c6a5c")
    with l.use(both=True): seam(l, "leg", [(.76, 84, .022), (.60, 84, .030), (.44, 84, .024)], rgb("8d95ab"), step=.045)
    l.sheet(lambda u, v: b.on("leg", lerp(.62, .47, v), lerp(-34, 36, u), .040), 3, 2, lambda u, v: shade(K, 1.08 - .16 * v), .008); seam(l, "leg", [(t, a, .046) for t, a in ((.615, -32), (.615, 34), (.475, 34), (.475, -32), (.615, -32))], LINEN, 1, step=.040, r=.0055)
    # soft boots: turned-down cuffs, a strap, a lace up the front
    f = Legwear("feet", b, ("skin_feet",)); f.mat = "leather"
    with f.use(both=True):
        shoe(f, BARK, shade(BARK, .5)); tube(f, "leg", [(.09, .016), (.14, .026), (.17, .020), (.24, .026), (.32, .030)], lambda i, j: shade(BARK, .86 + .22 * i))
        tube(f, "leg", [(.265, .050), (.355, .046)], lambda i, j: shade(TAN, .84 + .24 * i)); seam(f, "leg", [(.285, a, .061) for a in range(0, 361, 30)], LINEN, 1, step=.052)
        belt(f, "leg", .150, .036, .030, .008, TAN, n=12); buckle(f, "leg", .150, 50, .048, .020, IRON)
        for t in (.185, .215): f.trim("leg", [(t, -16, .040), (t + .022, 0, .046), (t + .04, 16, .040)], .006, LINEN, 4, 1); f.trim("leg", [(t, 16, .040), (t + .022, 0, .046), (t + .04, -16, .040)], .006, LINEN, 4, 1)
    # two plain knives, one with a nick
    out = [h, c, n, l, f]
    for slot, side in (("main", "right"), ("off", "left")):
        k = Part(slot, b); long = slot == "main"
        with k.use(at=k.hand(side), bone="hand"):
            knife(k, [(.06, .026, .016), (.10, .036, .018), (.24, .038, .016), (.25, .031, .013, -.004), (.27, .038, .015), (.38, .030, .012, -.006), (.47, .002, .003, -.024)] if long else [(.06, .026, .016), (.09, .032, .017), (.27, .034, .015), (.35, .024, .012, -.004), (.42, .002, .003, -.016)], IRON, STEEL, BARK, LINEN if long else TAN, shade(IRON, .72), [(-.055, 0, .062), (0, 0, .066), (.055, 0, .062)])
            if long:      # a green rag, as on its icon
                with k.use(mat="cloth"): k.sweep([(math.cos(math.tau * i / 8) * .026, math.sin(math.tau * i / 8) * .026, .040) for i in range(8)], .010, RAG, 4, 1, True); k.sweep([(.024, -.016, .040), (.055, -.030, .020), (.085, -.026, -.030)], [.008, .016, .012], [RAG, shade(RAG, .75)], 4, 2, flat=.35, up=(0, 1, 0))
        out.append(k)
    return out

# ---------- class 2: assassin ----------
def two(b):
    # pointed hood with a steel badge, half mask, scarf with flying ends
    h = Part("head", b, ("hair_top", "hair_low")); h.mat = "cloth"; THREAD = rgb("7fc4c4")
    with h.use(bone="head"):
        top = hood(h, DEEP, COAL, shade(WINE, .8), tip=.30, droop=.35, peak=.06, ridge=.05, thread=THREAD, crown=COAL)
        def face(u, v, more=0.0): a = lerp(-80, 80, u); t = 1.752 + .024 * math.exp(-(a / 13) ** 2) + .035 * ease(45, 85, abs(a)); return b.on("head", lerp(t, 1.618, v), a, .012 + more + .010 * math.sin(v * 3.1) + .008 * math.exp(-(a / 9) ** 2) * (1 - v))
        h.sheet(face, 14, 3, lambda u, v: shade(COAL, 1.10 - .30 * v), .010, 60); P = [face(i / 16, 0, .006) for i in range(17)]; h.sweep(P, .008, shade(COAL, .65), 4, 1)
        P = [face(i / 20, .20, .006) for i in range(21)]; stitches(h, P, [b.way("head", lerp(-80, 80, i / 20)) for i in range(21)], STEEL, .034, .0045); P = [face(.5, v / 5, .008) for v in range(1, 6)]; stitches(h, P, [(0, -1, 0)] * 5, STEEL, .030, .0045)
        p, q = top(.5, .97, .012), top(.5, .84, .012); M = aim((p + q) / 2 + V((0, -.008, .010)), q - p, (0, .5, -.8)); sign(h, M, .090, STEEL, .016)
        with h.use(both=True, mat="metal"):       # a steel brow, riveted to the hood
            h.sheet(lambda u, v: top(.5 + lerp(.055, .155, u), lerp(.905, .975, v) - .02 * u, .020), 4, 1, lambda u, v: shade(STEEL, .78 + .2 * v), .010); rivet(h, top(.5 + .140, .925, .030), .010, GOLD)
    mantle(h, DEEP, shade(DEEP, .70), points=.030); scarf(h, RED, WINE)
    with h.use(bone="scarf"):      # both ends fly to the right, away from the shoulder plates
        for path, w in (([(-.08, .19, 1.50), (-.26, .30, 1.47), (-.48, .36, 1.40), (-.76, .42, 1.44)], .15), ([(-.06, .20, 1.46), (-.22, .33, 1.36), (-.42, .40, 1.24), (-.64, .47, 1.22)], .13)): tail(h, path, w, RED, WINE, (.25, 0, 1), wave=.02, band_=shade(WINE, .72))
    # layered leather, bandolier with throwing knives, one shoulder of laced plates
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "leather"
    with c.use(mat="cloth"): sleeves(c, DEEP, .62)
    bodice(c, [(1.10, .030), (1.20, .032), (1.36, .036)], lambda i, j: shade(COAL, .96 + .20 * i), shade(COAL, .6), 16)
    for i in range(4): t = .835 + .072 * i; bodice(c, [(t, .054 - .004 * i), (t + .092, .034)], lambda q, j, i=i: shade(COAL, (.74 + .06 * i) * (1.12 - .2 * q)), shade(COAL, .55), 16)
    with c.use(both=True):
        band(c, "torso", [(1.345, 36, .036), (1.44, 46, .020), (1.445, 130, .020), (1.345, 146, .036)], .082, .012, shade(COAL, .8))
        for i in range(2):
            for a in (24, 62): rivet(c, b.on("torso", .858 + .072 * i, a, .070 - .004 * i), .010, STEEL)
        band(c, "torso", [(1.34, 9, .054), (1.22, 6, .052), (1.12, 5, .054)], .030, .008, WINE, k=2)
    band(c, "torso", [(1.44, -34, .050), (1.33, -18, .058), (1.21, 12, .062), (1.08, 48, .068), (1.02, 80, .070)], .070, .012, BARK); band(c, "torso", [(1.44, 214, .050), (1.30, 180, .055), (1.12, 130, .066), (1.02, 80, .070)], .070, .012, BARK); buckle(c, "torso", 1.40, -28, .068, .030, STEEL)
    for t, a in ((1.315, -15), (1.225, 7), (1.145, 29)):
        with c.use(at=aim(b.on("torso", t, a, .084), (.45, 0, -1), -b.way("torso", a))):
            with c.use(mat="metal"): c.blade([(-.075, .013, .014), (0, .013, .014), (.008, .028, .018), (.06, .024, .014), (.12, .001, .003)], STEEL)
            c.box((.062, .026, .034), shade(BARK, .75), .006); c.sweep([(0, 0, -.075), (0, 0, -.012)], .012, WINE, 5, 1)
    belt(c, "torso", 1.09, .062, .040, .010, shade(BARK, .9), n=16); buckle(c, "torso", 1.09, 0, .076, .026, STEEL)
    belt(c, "torso", .925, .062, .062, .014, BARK, shade(BARK, .65), n=16); sign(c, lying(c, "torso", .925, 0, .088), .070, STEEL, .016)
    with c.use(bone="hips"):
        pouch(c, lying(c, "torso", .870, -42, .092), .090, .095, .055, BARK, STEEL); pouch(c, lying(c, "torso", .870, 138, .092), .100, .100, .060, BARK, STEEL); pouch(c, lying(c, "torso", .870, -140, .092), .100, .100, .060, BARK, STEEL)
        for a, col in ((34, rgb("7bd65a")), (47, rgb("c98cf0"))):       # two phials of poison in loops
            with c.use(at=lying(c, "torso", .895, a, .092)): c.lathe([(.001, -.060), (.020, -.050), (.022, .010), (.012, .024), (.012, .036)], col, 7); c.box((.056, .054, .020), shade(BARK, .7), .004); c.lathe([(.015, .034), (.015, .050), (.001, .052)], TAN, 6)
    with c.use(bone="upperarm"):
        for i, (x, q) in enumerate(((.415, .122), (.345, .146), (.275, .170))):
            with c.use(at=move(x, 0, 1.425) @ turn(y=-74)):
                with c.use(mat="metal"): c.lathe([(q, 0), (q * .94, .060), (q * .50, .115), (q * .45, .10), (q * .88, 0), (q, 0)], shade(COAL, .95 + .16 * i), 10); c.sweep([(math.cos(t) * q, math.sin(t) * q, 0) for t in (math.tau * (k + .5) / 10 for k in range(10))], .009, STEEL, 4, 1, True)
                for k in range(-2, 3): t = math.radians(180 + k * 26); c.sweep([(math.cos(t) * q * w, math.sin(t) * q * w, z) for w, z in ((1.04, .012), (1.0, .062))], .008, RED, 3, 1, ends=False)
        with c.use(at=move(.275, 0, 1.425) @ turn(y=-74)): sign(c, aim((-.150, 0, .085), (.35, 0, 1), (1, 0, -.3)), .055, STEEL, .012)
        for i, (lift, L) in enumerate(((112, .24), (92, .20))): e = math.radians(lift); feather(c, aim((.25 + .02 * i, .05 + .02 * i, 1.55), (math.cos(e), .45, math.sin(e)), (-.4 * math.sin(e), -1, .3)), L, .075, RAVEN, TEAL)
    # gloves without fingertips, bracers of steel strips, a hidden blade
    n = Part("hands", b); n.mat = "leather"
    n.fit([((.76, 0, 1.42), (-1, 0, 0)), ((.938, 0, 1.42), (1, 0, 0))], COAL, .015, keep=.05)
    with n.use(both=True):
        tube(n, "arm", [(.575, .026), (.60, .018), (.81, .018)], lambda i, j: shade(BARK, .85 + .2 * i), .014); belt(n, "arm", .595, .038, .030, .008, RED, n=12)
        for x in (.655, .775): belt(n, "arm", x, .032, .026, .008, shade(BARK, .7), n=12); buckle(n, "arm", x, -18, .044, .018, STEEL)
        with n.use(bone="lowerarm", mat="metal"):
            for a in (52, 90, 128): n.wrap("arm", [(.615, .036, a - 13, a + 13), (.70, .038, a - 15, a + 15), (.80, .034, a - 9, a + 9)], lambda i, j: shade(STEEL, .62 + .14 * i), .010, 2)
        with n.use(bone="hand", mat="metal"):
            for y in (-.040, 0, .040): n.sweep([(.905, y, 1.474), (.930, y, 1.466)], [.017, .013], STEEL, 6, 1)
    # trousers with a thigh strap and a knife in it, leather leaves at the hips, knee pads
    l = trousers(b, rgb("46587a"), .010)
    with l.use(both=True, mat="leather"):
        for a0, a1, low, g in ((26, 62, .66, .046), (54, 100, .60, .040), (96, 150, .60, .046)):
            def leaf(u, v): return b.on("torso", .93, lerp(a0, a1, u), g) + b.way("torso", (a0 + a1) / 2) * .035 * v + V((0, 0, -v * (.93 - low) * (1 - .30 * abs(2 * u - 1))))
            l.sheet(leaf, 2, 3, lambda u, v: shade(DEEP, 1.08 - .26 * v), .012); P = [leaf(u, .93) for u in (0, .5, 1)]; strap(l, [p + b.way("torso", (a0 + a1) / 2) * .008 for p in P], [b.way("torso", (a0 + a1) / 2)] * 3, .020, .005, COAL)
        with l.use(bone="knee"): l.wrap("leg", [(.42, .034, -40, 40), (.45, .042, -58, 58), (.50, .050, -62, 62), (.55, .036, -44, 44)], lambda i, j: shade(COAL, .9 + .2 * i), .014, 6, 60); l.trim("leg", [(.485, -60, .066), (.485, 0, .070), (.485, 60, .066)], .008, STEEL, 4, 2)
    for t in (.64, .70): belt(l, "leg", t, .034, .030, .010, BARK, n=10)
    with l.use(at=lying(l, "leg", .665, 28, .060), mat="leather", bone="upperleg"): l.slab([(-.026, .06), (.026, .06), (.022, -.05), (0, -.10), (-.022, -.05)], .026, shade(BARK, .8), .006); l.sweep([(0, -.002, .06), (0, -.002, .13)], .013, WINE, 5, 1); rivet(l, (0, -.002, .138), .017, STEEL)
    # tall boots with straps and steel toes
    f = Legwear("feet", b, ("skin_feet",)); f.mat = "leather"
    with f.use(both=True):
        shoe(f, BARK, shade(BARK, .45), .02); tube(f, "leg", [(.09, .016), (.14, .026), (.17, .020), (.25, .024), (.36, .030)], lambda i, j: shade(BARK, .84 + .22 * i))
        f.wrap("leg", [(.315, .044), (.385, .052)], lambda i, j: shade(COAL, .85 + .3 * i), .012, 12)
        for t in (.160, .260): belt(f, "leg", t, .036, .028, .008, shade(BARK, .68), n=12); buckle(f, "leg", t, 62, .048, .018, STEEL)
        with f.use(bone="lowerleg", mat="metal"): f.wrap("leg", [(.17, .038, -20, 20), (.24, .044, -30, 30), (.33, .046, -20, 20), (.375, .056, -6, 6)], lambda i, j: shade(STEEL, .76 + .2 * i), .010, 4)
        with f.use(bone="foot", mat="metal"): f.sheet(lambda u, v: (.124 + .074 * math.cos(math.pi * u) * (1 - .62 * v ** 2), -.135 - .110 * v, .022 + (.082 - .066 * v ** 2) * max(0, math.sin(math.pi * u)) ** .8), 6, 3, lambda u, v: shade(STEEL, .74 - .15 * v), .010)
    # long cape, split into two ragged points, wide enough for its red lining to show from the front
    k = Part("back", b); k.mat = "cloth"; V_ = (0, .25, .5, .72, .90, .905, 1)
    def half(u, v): return (.20 * u + v * (.03 + .27 * u), .150 + .30 * v ** .9 - .05 * u * u + .018 * math.sin(u * 14) * (.3 + v), 1.475 - .03 * u - v * (lerp(.62, 1.04, math.sin(u * 2.4) ** 2) - .07 * (round(u * 8) % 2) * ease(.5, 1, v)))
    with k.use(bone="cape", both=True):
        cloth(k, half, 8, V_, lambda u, v: shade(COAL, .8) if v > .903 else shade(DEEP, 1.10 - .34 * v - .08 * (round(u * 8) % 2)), RED, twin=True)
        def over(u, v): x, y, z = half(u, v * .34); return (x * 1.04, y + .022, 1.482 - (1.475 - z) * 1.0 - .05 * v * (round(u * 8) % 2))
        cloth(k, over, 8, (0, .5, .85, .86, 1), lambda u, v: shade(COAL, .85) if v > .855 else shade(DEEP, 1.22 - .2 * v), WINE, twin=True)
    with k.use(bone="cape"): sign(k, move(0, .305, 1.20) @ turn(x=20), .13, STEEL)
    # leaf-shaped daggers, green and gold as on their icon
    GREEN = rgb("1f9c72")
    out = [h, c, n, l, f, k]
    for slot, side in (("main", "right"), ("off", "left")):
        k = Part(slot, b)
        with k.use(at=k.hand(side), bone="hand"):
            knife(k, [(.07, .026, .022), (.14, .034, .024), (.32, .066, .026), (.40, .064, .024), (.66, .002, .003)], shade(STEEL, .86), rgb("f2f7fb"), GREEN, shade(GREEN, .7), GOLD, [(-.100, 0, .135), (-.070, 0, .085), (0, 0, .07), (.070, 0, .085), (.100, 0, .135)], fuller=GREEN)
            with k.use(at=move(0, -.002, .075), mat="metal"): k.gem(.016, .02, RED, 6)
            for y in (-1, 1):
                with k.use(at=move(0, y * .014, .30), mat="glow"): k.ball((.017, .010, .030), GREEN, 6, 3)
        out.append(k)
    return out

# ---------- class 3: ninja lord ----------
LAMES = lambda i, q: shade(SLATE, (.80 + .07 * i) * (1.10 - .18 * q))
def three(b):
    # deep hood under a crested brow plate, war mask, long twin scarf
    h = Part("head", b, ("hair_top", "hair_low")); h.mat = "cloth"
    with h.use(bone="head"):
        top = hood(h, NIGHT, WINE, shade(WINE, .55), tip=.26, droop=.10, peak=.05, ridge=.04, thread=shade(SLATE, .95), crown=MIDNIGHT); out_ = lambda p: (p - SKULL).normalized()
        P = [top(u / 26, lerp(.86, .52, abs(u / 26 - .5) * 2), .012) for u in range(27)]; strap(h, P, [out_(p) for p in P], .058, .008, RED)      # the band that holds the plate, tied behind
        def plate(u, v, more=0.0): s = lerp(-1, 1, u); return top(.5 + .170 * s, lerp(.775, .960, v) - .030 * abs(s) + .05 * (1 - v) * abs(s) ** 2, .024 + more)
        with h.use(mat="metal"):
            h.sheet(plate, 8, 2, lambda u, v: shade(SLATE, .80 + .30 * v), .014); rim = [plate(i / 8, 1) for i in range(9)] + [plate(1, .5)] + [plate(i / 8, 0) for i in range(8, -1, -1)] + [plate(0, .5)]; h.sweep(rim, .0095, GOLD, 4, 1, True)
            for u in (.07, .93, .24, .76): rivet(h, plate(u, .5, .012), .012, GOLD)
            p, q = plate(.5, 1), plate(.5, 0); m = (p + q) / 2; sign(h, aim(m + out_(m) * .016, q - p, -out_(m)), .080, GOLD, .018)
            with h.use(both=True):      # the crest: a crescent of two blades
                with h.use(at=aim(plate(.5, .30, .016) + V((.010, -.010, 0)), (.93, -.05, .36), (0, 1, .1))): h.blade([(-.02, .016, .022), (.05, .030, .028), (.12, .038, .026, -.018), (.19, .034, .020, -.062), (.24, .022, .014, -.120), (.262, .002, .003, -.205)], shade(GOLD, .9), shade(GOLD, 1.25))
        # the mask: lacquered steel with a ridge for the nose, cheek plates, fangs, and light under the eyes
        def face(u, v, more=0.0):
            a = lerp(-84, 84, u); s = abs(a); t = 1.756 + .034 * math.exp(-(a / 12) ** 2) + .040 * ease(38, 80, s) - .008 * math.exp(-((s - 26) / 10) ** 2); return b.on("head", lerp(t, 1.596, v), a, .015 + more + .016 * math.sin(v * 3.0) + .020 * math.exp(-(a / 9) ** 2) * (1 - v) + .010 * math.exp(-((s - 40) / 12) ** 2) * math.sin(v * 3.1))
        with h.use(mat="metal"):
            h.sheet(face, 14, 5, lambda u, v: shade(SLATE, 1.45 - .55 * v), .012, 45); h.sweep([face(i / 16, 0, .007) for i in range(17)], .0085, GOLD, 4, 1)
            for s in (1, -1):
                p = face(.5 + s * .070, .66, .006); h.sweep([p, p + V((s * .004, -.012, .036)), p + V((s * .002, -.008, .070))], [.016, .012, .001], LINEN, 5, 1)      # fangs
            h.sweep([face(u, .66 - .10 * abs(u - .5) * 8 * .5, .006) for u in (.38, .43, .5, .57, .62)], .007, GOLD, 4, 1)
        with h.use(mat="glow"):
            for s in (1, -1): h.sweep([face(.5 + s * .085, .20, .008), face(.5 + s * .16, .17, .009), face(.5 + s * .26, .05, .008)], [.003, .0095, .002], EMBER, 4, 3)
        knot = (P[0] + P[-1]) / 2
        with h.use(at=Matrix.Translation(knot + V((0, .010, 0)))): h.ball((.034, .026, .028), RED, 8, 5)
    mantle(h, NIGHT, MIDNIGHT, points=.035); scarf(h, RED, WINE, .062)
    with h.use(bone="scarf"):
        for path, w in (([(-.06, .20, 1.52), (-.24, .33, 1.54), (-.50, .40, 1.44), (-.78, .45, 1.52), (-1.02, .50, 1.46)], .18), ([(-.05, .21, 1.47), (-.20, .36, 1.40), (-.42, .45, 1.24), (-.66, .52, 1.26), (-.86, .58, 1.14)], .15)): tail(h, path, w, RED, WINE, (.22, 0, 1), .10, .025, shade(WINE, .62))
    # crossed jacket, laced cuirass, rope belt; plates on the left shoulder, a torn drape on the right
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"; sleeves(c, NIGHT, .62)
    bodice(c, [(1.18, .028), (1.27, .030), (1.36, .036)], lambda i, j: shade(NIGHT, .92 + .1 * i), MIDNIGHT, 16)
    for s, q in ((-1, 0), (1, .012)):      # the left side lies over the right
        band(c, "torso", [(1.455, s * 62, .046 + q), (1.40, s * 38, .050 + q), (1.30, s * 14, .054 + q), (1.19, s * -14, .056 + q)], .090, .012, shade(NIGHT, 1.12), RED); band(c, "torso", [(1.455, s * 62, .046 + q), (1.455, s * 110, .046 + q), (1.44, s * 150, .046 + q)], .090, .012, shade(NIGHT, 1.05), RED)
    with c.use(mat="metal"):
        for i in range(5):
            t = .835 + .076 * i; g0 = .056 - .004 * i; bodice(c, [(t, g0), (t + .094, g0 - .020)], lambda q, j, i=i: LAMES(i, q), GOLD if i == 0 else shade(MIDNIGHT, .9), 18)
        c.trim("torso", [(1.232, a, .046) for a in range(0, 360, 20)], .012, GOLD, 4, 1, True)
    for i in range(4):
        for j in range(15): a = 24 * j; t = .835 + .076 * i; g0 = .056 - .004 * i; [c.sweep([b.on("torso", t + .034, a + d, g0 + .011), b.on("torso", t + .088, a + d, g0 + .014)], .0072, WINE, 3, 1, ends=False) for d in ((-3.5, 3.5) if abs((a + 180) % 360 - 180) < 80 else (0,))]
    for k_ in (0, 1): c.sweep([b.on("torso", .925, 360 * i / 24, .074 + .011 * math.cos(i * .785 + math.pi * k_)) + V((0, 0, .016 * math.sin(i * .785 + math.pi * k_))) for i in range(24)], .021, (GOLD, shade(LINEN, .82))[k_], 4, 1, True)       # a sacred rope
    with c.use(at=lying(c, "torso", .925, 0, .100)): c.ball((.046, .034, .040), GOLD, 8, 5)
    sign(c, lying(c, "torso", .925, 0, .140), .060, RED, .014)
    with c.use(bone="apron", both=True):
        c.sweep([(.020, -.262, .910), (.060, -.285, .85), (.056, -.290, .74)], .013, [GOLD, shade(LINEN, .82)], 5, 3); c.sweep([(.056, -.290, .745), (.056, -.292, .72), (.060, -.292, .62)], [.012, .024, .030], [GOLD, RED, WINE], 7, 1)
    with c.use(bone="hips"):
        for a in (36, 46, 56): kunai(c, lying(c, "torso", .872, a, .100, (0, 0, 1)), .21, STEEL, WINE)
        with c.use(mat="leather"): band(c, "torso", [(.885, 30, .088), (.885, 46, .088), (.885, 62, .088)], .040, .026, MIDNIGHT, SLATE, 2)
        star(c, lying(c, "torso", .878, -38, .104), .070, STEEL, GOLD); star(c, lying(c, "torso", .862, -54, .094), .060, shade(STEEL, .8), GOLD)
        for a in (138, -138): pouch(c, lying(c, "torso", .865, a, .096), .100, .100, .060, SLATE, GOLD)
        for a in (112, 122): 
            with c.use(at=lying(c, "torso", .862, a, .088)): c.ball(.030, shade(MIDNIGHT, .9), 7, 5); c.sweep([(0, 0, .028), (.006, -.006, .052)], .006, EMBER, 4, 1)       # smoke bombs
    with c.use(bone="upperarm"):
        for i in range(5):      # sode
            x0 = .232 + .053 * i
            def lame(u, v, more=0.0): y = lerp(-1, 1, u); return V((x0 + .074 * v, y * (.128 + .008 * i), 1.420 + .155 - .010 * i + .022 * v + more - .070 * y * y))
            with c.use(mat="metal"):
                c.sheet(lame, 3, 1, lambda u, v, i=i: LAMES(i, 1 - v), .014); P = [lame(q / 3, 1) for q in range(4)]; c.sweep(P, .010 if i == 4 else .0075, GOLD, 4, 1)
            for q in (.10, .26, .42, .58, .74, .90):
                if i < 4: c.sweep([lame(q, .55, .010), lame(q, 1.10, .004)], .009, RED, 3, 1, ends=False)
        with c.use(mat="metal"): sign(c, aim((.505, 0, 1.578), (-1, 0, .1), (0, 0, -1)), .055, GOLD, .014)
        R_ = (0, .45, .84, .85, 1)
        def drape_(u, v): a = math.radians(lerp(-22, 202, u)); r = lerp(.105, .175, v) + .010 * math.sin(u * 25) * v; return (-(lerp(.215, .500, v) - .095 * v * (round(u * 12) % 2) + .05 * v * math.sin(u * math.pi)), -math.cos(a) * r, 1.425 + math.sin(a) * r * .98)
        cloth(c, drape_, 12, R_, lambda u, v: WINE if v > .845 else shade(NIGHT, 1.18 - .22 * v - .10 * (round(u * 12) % 2)), WINE)
    # armoured sleeves, wrapped wrists, hand plates
    n = Part("hands", b, ("skin_hands",)); n.mat = "cloth"
    n.fit([((.74, 0, 1.42), (-1, 0, 0))], shade(MIDNIGHT, 1.1), .013, keep=.05)
    with n.use(both=True):
        tube(n, "arm", [(.555, .030), (.60, .020), (.70, .016)], lambda i, j: shade(NIGHT, 1.1 - .2 * i)); wind(n, "arm", .690, .800, 3, .016, WINE, .004, 11, .016)
        with n.use(bone="lowerarm", mat="metal"):
            for a in (18, 54, 90, 126, 162): n.wrap("arm", [(.575, .042, a - 14, a + 14), (.705, .032, a - 12, a + 12)], lambda i, j: shade(SLATE, 1.1 - .2 * i), .011, 2, edge=GOLD)
            n.trim("arm", [(.565, a, .046) for a in range(0, 360, 30)], .010, GOLD, 4, 1, True)
        belt(n, "arm", .640, lambda a: .056 if 0 < a < 180 else .036, .020, .007, RED, n=12)
        with n.use(bone="hand", mat="metal"):
            n.sheet(lambda u, v: (lerp(.815, .935, v), lerp(-.062, .062, u) * (1 - .15 * v), 1.480 - .030 * v - .022 * abs(2 * u - 1) ** 2), 4, 2, lambda u, v: shade(SLATE, 1.1 - .2 * v), .012); n.sweep([(.935, y, 1.452 - .022 * abs(y / .053) ** 2) for y in (-.053, -.026, 0, .026, .053)], .008, GOLD, 4, 1)
            for y in (-.036, 0, .036): n.sweep([(.925, y, 1.462), (.955, y, 1.470), (.990, y, 1.436)], [.010, .013, .001], GOLD, 5, 1)
    # wide trousers tied below the knee, laced hip plates, a long front cloth
    l = trousers(b, NIGHT, .046)
    with l.use(both=True):
        for a0, a1, g in ((24, 60, .052), (66, 108, .040), (114, 154, .052)):
            d = b.way("torso", (a0 + a1) / 2)
            for i in range(4):
                def lame(u, v, more=0.0): p = b.on("torso", .93, lerp(a0, a1, u), g); w = .068 * (i + v); return p + d * (.012 * v + more + .16 * w) + V((0, 0, -w - .004 - (.022 * (1 - abs(2 * u - 1)) * v if i == 3 else 0)))
                with l.use(mat="metal"):
                    l.sheet(lame, 2, 1, lambda u, v, i=i: LAMES(3 - i, v), .012)
                    if i == 3: l.sweep([lame(q / 2, 1) for q in range(3)], .010, GOLD, 4, 1)
                if i < 3:
                    for q in (.18, .5, .82): l.sweep([lame(q, .50, .010), lame(q, 1.12, .006)], .0085, WINE, 3, 1, ends=False)
        belt(l, "leg", .400, .024, .034, .012, RED, n=11)
        with l.use(bone="knee", mat="metal"): l.wrap("leg", [(.415, .052, -26, 26), (.45, .066, -44, 44), (.50, .074, -46, 46), (.55, .070, -30, 30), (.585, .066, -8, 8)], lambda i, j: shade(SLATE, 1.0 + .35 * i), .014, 6, 60, edge=GOLD); l.trim("leg", [(.445, -42, .082), (.415, -24, .068), (.410, 0, .068), (.415, 24, .068), (.445, 42, .082)], .009, GOLD, 4, 1)
    with l.use(bone="apron"):
        def front(u, v): s = 2 * u - 1; return (s * (.085 + .020 * v), -.205 - .045 * v + .012 * s * s, .915 - v * (.50 - .10 * abs(s) - .05 * (round(u * 6) % 2) * ease(.6, 1, v)))
        cloth(l, lambda u, v: front(1 - u, v), 6, (0, .3, .6, .86, .87, 1), lambda u, v: RED if v > .865 or u in (0, 1) else shade(NIGHT, 1.2 - .3 * v), WINE, .012)
        sign(l, aim((0, -.249, .665), (0, .05, 1), (0, 1, 0)), .060, GOLD, .010, "cloth")
    # split-toed boots, wound shins with cords, shin plates
    f = Legwear("feet", b, ("skin_feet",)); f.mat = "cloth"
    with f.use(both=True):
        shoe(f, shade(MIDNIGHT, 1.25), shade(BARK, .8), 0, .012, True); wind(f, "leg", .095, .365, 4, .016, shade(NIGHT, 1.15), .010, 9, .014); belt(f, "leg", .355, .032, .030, .010, RED, n=11)
        with f.use(bone="lowerleg", mat="metal"):
            for a, z in ((-30, .315), (0, .345), (30, .315)): f.wrap("leg", [(.150, .040, a - 9, a + 9), (.24, .046, a - 13, a + 13), (z, .048, a - 10, a + 10)], lambda i, j: shade(SLATE, .85 + .3 * i), .012, 2, edge=GOLD)
            [belt(f, "leg", t, lambda a: lerp(.026, .060, ease(-.1, .7, math.cos(math.radians(a)))), .020, .007, RED, n=11) for t in (.185, .285)]
        with f.use(bone="foot"):
            f.sweep([(.052, -.060, .030), (.085, -.085, .100), (.126, -.110, .108), (.166, -.085, .098), (.200, -.060, .030)], .011, RED, 4, 2); f.sweep([(.126, -.105, .108), (.122, -.150, .080), (.121, -.190, .030)], .010, RED, 4, 2)      # sandal cords
    # the cloak: long and torn, crimson inside, with a second layer that falls aslant from the right shoulder
    k = Part("back", b); k.mat = "cloth"; LONG = (1.16, 1.02, 1.30, 1.12, 1.26, .74, 1.08, .96, 1.18, 1.04, 1.24, 1.10, 1.20, 1.00, 1.12, .66, 1.06, .94, 1.14, .92, 1.02); SHORT = (.74, .60, .80, .56, .66, .42, .56, .44, .52, .30, .42, .32, .38, .24, .32)      # how far each point of the two hems hangs
    def fall(u, v, L, w0, w1, y0, y1): s = 2 * u - 1; i = u * (len(L) - 1); q = L[round(i)] if abs(i - round(i)) < 1e-6 else 0; return V((s * lerp(w0, w1, v ** .85), y0 + y1 * v ** .9 - (.030 + .135 * v ** .7) * abs(s) ** 2.2 + .022 * math.cos(i * math.pi / 2) * (.25 + .75 * v), 1.485 - .035 * s * s - v * q))
    with k.use(bone="cape"):
        cloth(k, lambda u, v: fall(u, v, LONG, .20, .56, .160, .36), 20, (0, .2, .45, .68, .86, .94, .945, 1), lambda u, v: WINE if v > .932 else blend(shade(NIGHT, 1.12 - .10 * (round(u * 20) % 2)), MIDNIGHT, ease(.1, .9, v)), RED, .016)
        cloth(k, lambda u, v: fall(u, v, SHORT, .215, .40, .195, .170), 14, (0, .35, .65, .88, .885, 1), lambda u, v: RED if v > .882 else shade(NIGHT, 1.30 - .25 * v - .10 * (round(u * 14) % 2)), WINE, .014)
        q = V((0, .292, 1.330)); k.sweep([q + V((math.cos(t) * .088, .018 * math.sin(t) * -1, math.sin(t) * .088)) for t in (math.tau * i / 18 for i in range(16))], .0095, GOLD, 4, 1, True); sign(k, aim(q + V((0, .004, 0)), (0, -.20, 1), (0, -1, 0)), .070, GOLD, .014, "cloth")
    with k.use(bone="chest"):       # its high collar
        def collar(u, v): a = math.radians(lerp(98, 262, u)); up = math.sin(math.radians(lerp(0, 180, u))) ** .6; return (math.sin(a) * lerp(.195, .265, v), -math.cos(a) * lerp(.165, .275, v) + .015, 1.470 + (.012 + .100 * up) * v)
        cloth(k, collar, 12, (0, .80, .81, 1), lambda u, v: RED if v > .805 else shade(NIGHT, 1.25), WINE, .016)
    # two ninja blades, a line of light along their edges
    out = [h, c, n, l, f, k]
    for slot, side in (("main", "right"), ("off", "left")):
        k = Part(slot, b)
        with k.use(at=k.hand(side), bone="hand"):
            grip(k, -.125, .055, .020, MIDNIGHT, RED); sabre(k, .80, .034, .150, rgb("56607c"), STEEL, EMBER)
            with k.use(mat="metal"):
                with k.use(at=move(0, 0, .066)): k.lathe([(.001, -.010), (.050, -.010), (.062, -.006), (.062, .006), (.050, .010), (.001, .010)], shade(SLATE, .9), 8, 30, .75); k.sweep([(math.cos(t) * .062, math.sin(t) * .047, 0) for t in (math.tau * (i + .5) / 8 for i in range(8))], .009, GOLD, 5, 1, True); k.lathe([(.030, .008), (.028, .040), (.001, .042)], GOLD, 8, 30, .6)
                with k.use(at=move(0, 0, -.130)): k.lathe([(.001, -.026), (.018, -.022), (.026, -.006), (.026, .012), (.001, .014)], GOLD, 8)
            for y in (-.014, .014): k.sweep([(.006, y, -.150), (.045, y * 1.6, -.185), (.120, y * 2.4, -.200)], [.008, .013, .015], [RED, WINE], 4, 3, flat=.5)
        out.append(k)
    return out

run("rogue", {1: one, 2: two, 3: three}, {1: ("dagger_common", "main", "off"), 2: ("dagger_rare", "main", "off")})
