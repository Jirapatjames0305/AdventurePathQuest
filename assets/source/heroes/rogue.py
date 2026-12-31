"""The Rogue: cutpurse -> assassin -> raven lord of shadows. Green and charcoal, one crimson accent, and the raven of Ravenfall.
  Blender -b --factory-startup --python assets/source/heroes/rogue.py [-- 2 picture.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

# The game's light is warm and turns dark cool colours brown: these are bluer and lighter than they shall look.
SEA, DEEP, RAVEN, TEAL = rgb("2b9190"), rgb("10787f"), rgb("114e60"), rgb("158c98")       # cloth and feathers, class 1 to 3
TAN, BARK, COAL, NIGHT = rgb("96704c"), rgb("6b4c38"), rgb("4a5f82"), rgb("2f4570")       # leather, class 1 to 3
RED, WINE, EMBER = rgb("d6262c"), rgb("a01c2c"), rgb("c00818")
LINEN, IRON, STEEL, GOLD, HAIR = rgb("d8c9a4"), rgb("a9b0b8"), rgb("cdd6e0"), rgb("e2b45c"), rgb("6b4128")
SKULL, ROUND = V((0, .010, 1.883)), V((.249, .252, .261))
RAVEN_SIGN = [(0, -.50), (.13, -.26), (.10, -.08), (.42, -.30), (.38, -.06), (.70, -.02), (.60, .16), (1.0, .46), (.52, .36), (.20, .20), (.15, .36), (.0, .56)]
RAVEN_SIGN += [(-x, z) for x, z in RAVEN_SIGN[-2:0:-1]]

# ---------- shapes only the Rogue needs ----------
class Legwear(Part):
    """What is worn on one leg stays on its own side of the middle, or it would be torn when running."""
    def solid(s, P, F, C, smooth=40, keep=False):
        P = [s.at @ V(p) for p in P]; at, s.at = s.at, Matrix.Identity(4); super().solid([V((.004 if p.x < 0 else p.x, p.y, p.z)) for p in P] if s._twin else P, F, C, smooth, keep); s.at = at
def under(p):
    """Gap of a shirt that is worn under leather: none at the ribs, where it would come through."""
    return lerp(.014 + .012 * ease(.20, .30, p.x) - .018 * ease(.62, .76, p.x), -.008, ease(.02, .08, 1.36 - p.z)  * (1 - ease(.19, .23, p.x)))
def mantle(g, color, side=.30, low=1.29, gap=.056):
    """The cloth of a hood lying on the shoulders: a cone, pushed outwards wherever the body is in its way."""
    def at(u, v):
        a = math.tau * u + .36 * math.sin(4 * math.pi * u); c, q = math.cos(a), math.sin(a); p = V((q * lerp(.10, side, v), -c * lerp(.10, .185, v), lerp(1.535, lerp(1.455, low, abs(c) ** 1.5), v)))
        for _ in range(3):
            o, n, _, _ = g.body.tree.find_nearest(p); d = (p - o).dot(n)
            if d < gap: p = p + n * (gap - d)
        return p + V((0, 0, .02 * v * math.cos(6 * a)))
    g.sheet(at, 16, 3, lambda u, v: shade(color, 1.04 - .16 * v), .014)
def aim(p, way, face=(0, 1, 0)):
    """A matrix at p whose +Z points along `way` and whose flat side (Y) looks to `face`."""
    z = V(way).normalized(); x = V(face).cross(z).normalized(); y = z.cross(x); return Matrix.Translation(V(p)) @ Matrix((x, y, z)).transposed().to_4x4()
def feather(g, at, length, width, color, tip=None, bend=0.0, curl=0.0):
    """One feather along +Z of `at`: flat across Y, bending back (bend, to +Y) and sideways (curl), a light quill, teal in the middle."""
    P, C, F = [], [], []; tip = tip or TEAL
    for t, w, c in ((0, .34, color), (.30, .80, blend(color, TEAL, .45)), (.62, 1, TEAL), (.82, .74, tip), (1, .02, tip)):
        y, x, h = bend * t * t * length, curl * t * t * length, .16 * width * (1 - t * .8)
        P += [(x - w * width / 2, y, t * length), (x, y - h, t * length), (x + w * width / 2, y, t * length), (x, y + h, t * length)]; C += [shade(c, .88), shade(c, 1.12)] * 2
    for i in range(4): F += [[i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a] for a in range(4)]
    with g.use(at=at): g.solid(P, F + [[3, 2, 1, 0], [16, 17, 18, 19]], C, 20)
def on_skull(az, el, gap=0.0):
    a, e = math.radians(az), math.radians(el); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    return SKULL + d * (1 / math.sqrt(sum((q / r) ** 2 for q, r in zip(d, ROUND))) + gap)
def hood(g, color, rim, gap=.045, tip=.10, droop=.5, peak=.03, ridge=.035, brow=122):
    """A hood round the head, open at the face. tip: how far its end stands out at the back, droop: how much that hangs; peak: the rim's point above the brow."""
    e = math.radians(24); pole, up = V((0, math.cos(e), math.sin(e))), V((0, -math.sin(e), math.cos(e)))
    def at(u, v):
        f = math.tau * u + math.pi; top = math.cos(f); edge = brow + 6 * (1 - abs(top)) + 12 * max(0, -top) + peak * 180 * max(0, top) ** 6; q = math.radians(lerp(.6, edge, v)); d = pole * math.cos(q) + (up * top + V((1, 0, 0)) * math.sin(f)) * math.sin(q)
        r = 1 / math.sqrt(sum((a / b) ** 2 for a, b in zip(d, ROUND))) + gap + .012 * ease(.8, 1, v) + peak * ease(.7, 1, v) * max(0, top) ** 3; t = math.exp(-math.degrees(q) / 27); side = abs(math.sin(f)); r += ridge * max(0, top) ** 10 + .008 * side ** 4 + .007 * math.sin(f * 9) * math.sin(q) ** 2 * (1 - max(0, top))
        p = SKULL + d * r + V((0, .6, -droop)) * tip * t; return p - V((0, 0, .085 * ease(0, .24, SKULL.z - p.z)))
    g.sheet(at, 16, 5, lambda u, v: shade(color, .90 + .14 * v), .016, 60)
    g.sweep([at(i / 16, 1.0) for i in range(16)], .017, rim, 4, 1, True); return at
def fringe(g):
    """The hair that shows below a hood: two broad locks swept aside, above the brows."""
    for path, w in ((((14, 56), (-14, 32), (-44, 9)), .066), (((14, 56), (32, 32), (48, 11)), .052)):
        g.sweep([on_skull(a, e, h) for (a, e), h in zip(path, (.012, .026, .012))], [w * .8, w, .0015], [HAIR, shade(HAIR, 1.3)], 4, 3, flat=.35, up=on_skull(path[1][0], 42) - SKULL)
def mask(g, color, rim, bridge=.024):
    """Cloth or plate over nose and mouth, up to the eyes."""
    def top(a): return 1.752 + bridge * math.exp(-(a / 13) ** 2) + .035 * ease(45, 85, abs(a))
    def at(u, v, more=0.0): a = lerp(-80, 80, u); return g.body.on("head", lerp(top(a), 1.618, v), a, .012 + more + .010 * math.sin(v * 3.1))
    g.sheet(at, 12, 3, color, .010, 60); g.sweep([at(i / 12, 0, .006) for i in range(13)], .006, rim, 4, 1)
def scarf(g, color, dark, r=.064):
    """Two thick turns of cloth round the neck."""
    for z, w, q, tilt in ((1.500, .168, r, -.030), (1.555, .150, r * .72, -.014)): g.sweep([(math.sin(t) * w, -math.cos(t) * w + .008, z + tilt * math.cos(t) + .008 * math.sin(t * 3)) for t in (math.tau * i / 10 for i in range(10))], q, color if z < 1.52 else dark, 5, 1, True, flat=.72)
def tail(g, path, width, color, dark, wide=(1, 0, 0)):
    """A loose end of cloth along a path, notched at the end. wide: the direction of its width."""
    rows = [V(p) for p in curve(path, 3)]; n = len(rows) - 1; end = (rows[-1] - rows[-2]).normalized()
    def at(u, v): return rows[round(v * n)] + V(wide) * (u - .5) * width * (.75 + .5 * v) - end * (.06 * v ** 8 * (1 - abs(2 * u - 1)))
    g.sheet(at, 2, n, lambda u, v: blend(color, dark, v), .012)
def lining(g, start, color):
    """Another colour for the inner face of the sheets made since point `start`; for both=True."""
    n = (len(g.C) - start) // 4
    for i in (start + n, start + 3 * n): g.C[i:i + n] = [color] * n
def shoe(g, color, sole, toe=0.0, grow=.010):
    """A closed shoe over the left foot, for both=True. toe: how much longer and more pointed."""
    P, F, C = [], [], []; rows = ((.098, .118, .018, .050), (.045, .121, .064, .135), (-.005, .122, .066, .140), (-.055, .125, .071, .112), (-.150, .127, .073, .070), (-.185 - toe * .5, .124, .050, .055), (-.205 - toe, .122, .012, .034 + toe * .2))
    for y, x, w, h in rows:
        for i in range(8): t = math.tau * i / 8; c, q = math.cos(t), math.sin(t); P.append((x + math.copysign(abs(c) ** .7, c) * (w + grow), y, max(0, .5 + .5 * math.copysign(abs(q) ** .7, q)) * (h + grow))); C.append(sole if q < -.4 else color)
    for i in range(len(rows) - 1): F += [[i * 8 + a, i * 8 + (a + 1) % 8, i * 8 + 8 + (a + 1) % 8, i * 8 + 8 + a] for a in range(8)]
    with g.use(bone="foot"): g.solid(P, F + [list(range(8)), [48 + a for a in range(8)]], C, 55)
def ring(g, limb, t, gap, r, color, sides=4, n=10, flat=1.0, wave=0.0): g.trim(limb, [(t + wave * math.cos(math.radians(a)), a, gap) for a in (360 * i / n for i in range(n))], r, color, sides, 1, True, flat)
def bodice(g, rows, color, straps):
    """Leather or plate round the ribs, open above, held by two shoulder straps."""
    g.wrap("torso", rows, color, .016, 12, 60)
    with g.use(both=True): g.trim("torso", [(rows[-1][0] - .02, 36, .030), (1.44, 48, .030), (1.44, 130, .030), (rows[-1][0] - .02, 146, .030)], .034, straps, 4, 1, flat=.35)
def trousers(b, color):
    l = Legwear("legs", b, ("under_legs", "skin_legs")); l.fit([((0, 0, .93), (0, 0, 1)), ((0, 0, .09), (0, 0, -1))], color, lambda p: .007 + .007 * ease(.20, .30, p.z) + .014 * ease(.86, .92, p.z), keep=.05); return l
def buckle(g, limb, t, a, gap, size, color):
    """A square buckle lying on a limb."""
    p = g.body.on(limb, t, a, gap); w = g.body.way(limb, a)
    with g.use(at=aim(p, (0, 0, 1), -w), mat="metal"): g.sweep([(-size, 0, -size), (size, 0, -size), (size, 0, size), (-size, 0, size)], size * .28, color, 4, 1, True)
def sign(g, at, size, color, thick=.012):
    """The raven, wings spread."""
    with g.use(at=at, mat="metal"): g.slab([(x * size, z * size) for x, z in RAVEN_SIGN], thick, color, 0)
def dagger(g, side, rows, steel, edge, grip, metal, guard, ember=None, long=.085):
    """A knife in the fist. rows: as for blade; guard: sweep points across the hilt (x is down, z forward)."""
    with g.use(at=g.hand(side), bone="hand"):
        g.sweep([(0, 0, -long), (0, 0, 0), (0, 0, long * .8)], [.017, .021, .018], grip, 6, 1)
        with g.use(mat="metal"):
            g.blade(rows, steel, edge); g.sweep(guard, [.006] + [.015] * (len(guard) - 2) + [.006], metal, 4, 2)
            with g.use(at=move(0, 0, -long - .008)): g.ball(.026, metal, 6, 3)
        if ember:
            with g.use(mat="glow"): g.blade([(z, w * .16, t * 1.35, *x) for z, w, t, *x in rows[1:-1]], ember, ember)

# ---------- class 1: cutpurse ----------
def one(b):
    # hood and red neckerchief
    h = Part("head", b, ("hair",))
    with h.use(bone="head"): hood(h, SEA, LINEN, tip=.20, droop=.75, peak=.025); fringe(h); feather(h, aim(on_skull(78, 12, .055), (.18, .80, .85), (.9, -.45, 0)), .32, .085, RAVEN, TEAL, 0, -.12)      # and a first raven feather
    mantle(h, SEA, .25)
    scarf(h, RED, WINE); tail(h, [(.05, -.19, 1.50), (.07, -.270, 1.42), (.075, -.275, 1.25)], .135, RED, WINE)
    # linen shirt, leather jerkin, belt with pouches
    c = Part("chest", b, ("under_chest", "skin_torso"))
    c.fit([((0, 0, .90), (0, 0, -1)), ((.45, 0, 1.42), (1, 0, 0)), ((0, 0, 1.48), (-.25, 0, 1))], LINEN, under, keep=.05)
    bodice(c, [(.80, .070), (.93, .032), (1.06, .030), (1.20, .030), (1.35, .032)], lambda i, j: shade(TAN, .84 + .18 * i), BARK)
    for z in (1.10, 1.20): c.trim("torso", [(z, -14, .048), (z + .035, 14, .048)], .008, LINEN, 4, 1); c.trim("torso", [(z, 14, .048), (z + .035, -14, .048)], .008, LINEN, 4, 1)
    ring(c, "torso", .955, .050, .026, BARK, 4, 10, .55); buckle(c, "torso", .955, 0, .072, .032, IRON)
    for a in (58, -62):
        with c.use(at=aim(b.on("torso", .90, a, .085), (0, 0, 1), -b.way("torso", a)), bone="hips"): c.box((.09, .07, .10), BARK, .012)
    # wrapped forearms
    n = Part("hands", b)
    with n.use(both=True):
        n.wrap("arm", [(.575 + .055 * i, .022 if i % 2 else .008) for i in range(5)], lambda i, j: shade(LINEN, .74 + .24 * (round(i * 4) % 2)), .012, 8, 60)
        ring(n, "arm", .585, .028, .014, RED, 4, 6)
    # trousers
    l = trousers(b, rgb("5d6478"))
    # soft boots
    f = Legwear("feet", b, ("skin_feet",))
    with f.use(both=True):
        shoe(f, BARK, shade(BARK, .6)); f.wrap("leg", [(.09, .016), (.20, .026), (.32, .030)], BARK, .012, 8, 60); f.wrap("leg", [(.29, .040), (.35, .046)], TAN, .012, 8)
    # two plain knives
    out = [h, c, n, l, f]
    for slot, side in (("main", "right"), ("off", "left")):
        k = Part(slot, b); dagger(k, side, [(.06, .030, .018), (.26, .034, .016), (.36, .024, .012, .006), (.43, .002, .003, .016)], IRON, STEEL, BARK, shade(IRON, .75), [(-.055, 0, .07), (0, 0, .07), (.055, 0, .07)]); out.append(k)
    return out

# ---------- class 2: assassin ----------
def two(b):
    # pointed hood, half mask, scarf with flying ends
    h = Part("head", b, ("hair",))
    with h.use(bone="head"):
        top = hood(h, DEEP, STEEL, tip=.30, droop=.35, peak=.06, ridge=.05); fringe(h); mask(h, COAL, STEEL)
        p, q = top(.5, .97), top(.5, .84); sign(h, aim((p + q) / 2 + V((0, -.008, .010)), q - p, (0, .5, -.8)), .085, STEEL)
    mantle(h, DEEP, .25)
    scarf(h, RED, WINE)
    with h.use(bone="scarf"):      # both ends fly to the right, away from the shoulder plates
        for path, w in (([(-.08, .19, 1.50), (-.26, .30, 1.47), (-.48, .36, 1.40), (-.74, .42, 1.44)], .15), ([(-.06, .20, 1.46), (-.22, .33, 1.36), (-.42, .40, 1.24), (-.62, .47, 1.22)], .13)): tail(h, path, w, RED, WINE, (.25, 0, 1))
    # layered leather, bandolier with throwing knives, one shoulder of plates
    c = Part("chest", b, ("under_chest", "skin_torso"))
    c.fit([((0, 0, .90), (0, 0, -1)), ((.62, 0, 1.42), (1, 0, 0)), ((0, 0, 1.48), (-.25, 0, 1))], DEEP, under, keep=.05)
    bodice(c, [(.83, .050), (.93, .034), (1.02, .040), (1.16, .040), (1.165, .030), (1.36, .034)], lambda i, j: shade(COAL, .80 if i < .7 else 1.08), COAL)
    for z in (1.09,): ring(c, "torso", z, .056, .018, BARK, 4, 12, .6); buckle(c, "torso", z, 0, .070, .026, STEEL)
    strap = [(1.44, -34, .046), (1.33, -18, .052), (1.21, 12, .058), (1.08, 48, .062), (1.02, 80, .062)]
    c.trim("torso", strap, .030, BARK, 4, 2, flat=.4); c.trim("torso", [(1.44, 214, .046), (1.30, 180, .05), (1.12, 130, .06), (1.02, 80, .062)], .030, BARK, 4, 2, flat=.4)
    for t, a in ((1.315, -15), (1.225, 7), (1.145, 29)):
        with c.use(at=aim(b.on("torso", t, a, .080), (.45, 0, -1), -b.way("torso", a)), mat="metal"): c.blade([(-.055, .013, .014), (0, .013, .014), (.008, .028, .016), (.06, .022, .012), (.12, .001, .002)], STEEL)
    ring(c, "torso", .925, .054, .026, BARK, 4, 12, .6); sign(c, aim(b.on("torso", .925, 0, .078), (0, 0, 1)), .060, STEEL)
    with c.use(bone="upperarm", mat="metal"):
        for i, (x, q) in enumerate(((.385, .130), (.295, .164))):
            with c.use(at=move(x, 0, 1.425) @ turn(y=-74)): c.lathe([(q, 0), (q * .92, .065), (q * .45, .125), (q * .40, .11), (q * .88, 0), (q, 0)], shade(COAL, 1.1 + .14 * i), 9); c.sweep([(math.cos(t) * q, math.sin(t) * q, 0) for t in (math.tau * (k + .5) / 9 for k in range(9))], .009, STEEL, 4, 1, True)
    with c.use(bone="upperarm"):
        for i, (lift, L) in enumerate(((118, .34), (100, .31), (82, .25))): e = math.radians(lift); feather(c, aim((.26 + .02 * i, .02 + .02 * i, 1.56), (math.cos(e), .30, math.sin(e)), (-.4 * math.sin(e), -1, .3)), L, .095, RAVEN, TEAL, 0, -.05)
    # gloves without fingertips, bracers
    n = Part("hands", b)
    n.fit([((.76, 0, 1.42), (-1, 0, 0)), ((.938, 0, 1.42), (1, 0, 0))], COAL, .015, keep=.05)
    with n.use(both=True):
        n.wrap("arm", [(.59, .020), (.68, .018), (.81, .018)], BARK, .014, 8)
        ring(n, "arm", .61, .034, .014, RED, n=8)
        with n.use(bone="lowerarm", mat="metal"): n.wrap("arm", [(.585, .036, 45, 135), (.68, .034, 35, 145), (.80, .034, 62, 118)], STEEL, .010, 6)
    # trousers, hanging leather leaves at the sides
    l = trousers(b, rgb("46587a"))
    with l.use(both=True):
        for a0, a1, low, c0 in ((40, 92, .58, DEEP), (88, 142, .54, DEEP)):
            g = .042
            l.sheet(lambda u, v: b.on("torso", .93, lerp(a0, a1, u), g) + V((.05 * v, 0, -v * (.93 - low) * (1 - .35 * abs(2 * u - 1)))), 2, 3, c0, .012)
    # tall boots
    f = Legwear("feet", b, ("skin_feet",))
    with f.use(both=True):
        shoe(f, BARK, shade(BARK, .5), .02); f.wrap("leg", [(.09, .016), (.22, .024), (.34, .028)], BARK, .012, 8, 60); f.wrap("leg", [(.30, .038), (.37, .050)], COAL, .012, 8)
    # long cape, split into two points, wide enough for its red lining to show from the front
    k = Part("back", b)
    def half(u, v): return (.20 * u + v * (.03 + .27 * u), .150 + .30 * v ** .9 - .05 * u * u + .014 * math.sin(u * 9) * (.4 + v), 1.475 - .03 * u - v * lerp(.62, 1.02, math.sin(u * 2.4) ** 2))
    with k.use(bone="cape", both=True): begin = len(k.C); k.sheet(half, 5, 6, lambda u, v: shade(DEEP, 1.0 - .22 * v), .014); lining(k, begin, RED)
    with k.use(bone="cape"): sign(k, move(0, .345, 1.13) @ turn(x=20), .15, STEEL)
    # curved daggers
    out = [h, c, n, l, f, k]
    for slot, side in (("main", "right"), ("off", "left")):
        k = Part(slot, b); dagger(k, side, [(.07, .034, .022), (.23, .044, .022, -.005), (.42, .052, .020, -.029), (.59, .040, .016, -.081), (.74, .002, .003, -.169)], STEEL, rgb("eef3f8"), WINE, shade(STEEL, .8), [(-.085, 0, .13), (-.045, 0, .075), (0, 0, .07), (.045, 0, .075), (.075, 0, .02)]); out.append(k)
    return out

# ---------- class 3: raven lord of shadows ----------
def three(b):
    # raven hood: beak over the brow, crest of feathers, mask
    h = Part("head", b, ("hair",))
    with h.use(bone="head"):
        top = hood(h, blend(RAVEN, TEAL, .35), GOLD, tip=.24, droop=.2, peak=.06); fringe(h); mask(h, NIGHT, GOLD)
        with h.use(mat="metal"): h.sweep([(0, -.10, 2.235), (0, -.24, 2.20), (0, -.36, 2.115), (0, -.42, 2.0)], [.05, .070, .046, .002], [NIGHT, NIGHT, GOLD], 8, 4, flat=.75)
        with h.use(both=True):
            with h.use(mat="glow", at=aim((.066, -.235, 2.20), (.25, -1, -.45), (1, 0, .3))): h.gem(.018, .05, EMBER, 5, .6)
            root = V((.262, .02, 1.985)); h.sweep([root + V((.015, -.05, -.06)), root + V((.035, 0, 0)), root + V((.02, .05, .03))], [.012, .036, .012], GOLD, 5, 2, flat=.6)
            for i, (el, L, col) in enumerate(((66, .52, RED), (46, .46, RED), (26, .38, TEAL), (6, .30, TEAL))):
                e = math.radians(el); feather(h, aim(root + V((.02 - .006 * i, .012 * i, 0)), (.42 * math.cos(e) + .12, .85 * math.cos(e), math.sin(e)), (.85, -.5, 0)), L, .10, RAVEN, col, -.06)
        for v, L, w, us, way in ((.50, .32, .17, (.36, .5, .64), -.12), (.18, .32, .15, (.12, 0, .88), .12)):
            for u in us: p = top(u, v); d = (top(u, v + way) - p).normalized(); out = (p - SKULL).normalized(); feather(h, aim(p + out * .014, d + out * .10, out), L, w, RAVEN, TEAL, -.08)
    scarf(h, RED, WINE, .056)
    # fitted armour, glowing seams, feathered shoulders
    c = Part("chest", b, ("under_chest", "skin_torso"))
    c.fit([((0, 0, .90), (0, 0, -1)), ((.62, 0, 1.42), (1, 0, 0)), ((0, 0, 1.48), (-.25, 0, 1))], shade(NIGHT, 1.2), under, keep=.05)
    bodice(c, [(.85, .040), (.95, .028), (1.08, .028), (1.22, .030), (1.36, .034)], lambda i, j: shade(NIGHT, .9 + .25 * i), GOLD)
    with c.use(both=True):
        for t, a in ((1.32, 30), (1.19, 22)):
            c.trim("torso", [(t + .03, a * 2.1, .048), (t, a, .050), (t - .07, 2, .052)], .009, GOLD, 4, 2)
            with c.use(mat="glow"): c.trim("torso", [(t + .008, a * 1.8, .048), (t - .026, a, .050), (t - .092, 4, .050)], .008, EMBER, 4, 2)
    sign(c, aim(b.on("torso", 1.32, 0, .066), (0, 0, 1)), .115, GOLD, .02)
    with c.use(mat="glow", at=Matrix.Translation(b.on("torso", 1.32, 0, .078)) @ turn(x=90)): c.gem(.028, .02, EMBER, 6)
    ring(c, "torso", .935, .046, .028, RED, 4, 14, .6); sign(c, aim(b.on("torso", .93, 0, .080), (0, 0, 1)), .075, GOLD, .016)
    with c.use(both=True, bone="upperarm"):
        with c.use(mat="metal"):       # solid plates, so that the wings stand clear
            for x, q, tall in ((.375, .128, .06), (.290, .160, .13)):
                with c.use(at=move(x, 0, 1.425) @ turn(y=-72)): c.lathe([(q, 0), (q * .92, tall * .5), (q * .50, tall), (q * .44, tall - .015), (q * .88, 0), (q, 0)], shade(NIGHT, 1.25), 10); c.sweep([(math.cos(t) * q, math.sin(t) * q, 0) for t in (math.tau * (k + .5) / 10 for k in range(10))], .013, GOLD, 4, 1, True)
            for y, L in ((-.075, .17), (0, .24), (.075, .17)): c.sweep([(.285, y, 1.53), (.285, y * 1.3, 1.55 + L * .6), (.235, y * 1.6, 1.55 + L)], [.050, .032, .001], [shade(NIGHT, 1.25), GOLD], 5, 1)
    # gauntlets with talons
    n = Part("hands", b, ("skin_hands",))
    n.fit([((.74, 0, 1.42), (-1, 0, 0))], NIGHT, .015, keep=.05)
    with n.use(both=True):
        with n.use(bone="lowerarm", mat="metal"): n.wrap("arm", [(.56, .040), (.64, .026), (.79, .020)], shade(NIGHT, 1.15), .012, 12); ring(n, "arm", .565, .050, .009, GOLD, n=12); ring(n, "arm", .785, .032, .008, GOLD, n=12)
        with n.use(bone="lowerarm"): [feather(n, aim((x, 0, 1.49), (-.8, 0, .55), (.5, 0, .8)), L, .10, RAVEN, TEAL, .1) for x, L in ((.72, .22), (.61, .28))]
        with n.use(bone="hand", mat="metal"):
            for y in (-.045, 0, .045): n.sweep([(.950, y * 1.1, 1.450), (1.005, y * 1.1, 1.420), (1.010, y * 1.05, 1.340)], [.022, .019, .001], GOLD, 5, 1)
    # leg armour under hanging feathers
    l = trousers(b, shade(NIGHT, 1.15))
    with l.use(both=True):
        for lay, (L, g, w) in enumerate(((.42, .040, .135), (.26, .062, .13))):
            for a in (38 + 17 * lay, 72 + 17 * lay, 106 + 17 * lay, 140): d = b.way("torso", a); feather(l, aim(b.on("torso", .925, a, g), d * (.16 + .16 * lay) + V((0, 0, -1)), d), L * (1 - .15 * (a < 50)), w, blend(RAVEN, TEAL, .2 * lay), TEAL, .05)
        with l.use(bone="knee", mat="metal"): l.wrap("leg", [(.43, .034, -45, 45), (.49, .050, -70, 70), (.55, .034, -40, 40)], GOLD, .014, 6)
    # taloned boots
    f = Legwear("feet", b, ("skin_feet",))
    with f.use(both=True):
        with f.use(mat="metal"): shoe(f, shade(NIGHT, 1.35), shade(NIGHT, .7), .02, .016)
        with f.use(bone="lowerleg", mat="metal"): f.wrap("leg", [(.13, .022), (.24, .024), (.28, .028), (.35, .038)], shade(NIGHT, 1.25), .012, 10); ring(f, "leg", .35, .048, .012, GOLD, wave=.02); ring(f, "leg", .14, .040, .020, GOLD)
        with f.use(bone="lowerleg", mat="glow"): f.trim("leg", [(.33, 0, .044), (.26, 0, .036), (.18, 0, .034)], .008, EMBER, 4, 2)
        with f.use(bone="foot", mat="metal"):
            for x in (-.048, 0, .048): f.sweep([(.124 + x, -.130 + abs(x) * .6, .078), (.124 + x * 1.3, -.225 + abs(x) * .6, .072), (.124 + x * 1.5, -.320 + abs(x) * .6, .004)], [.026, .036, .001], [GOLD, shade(GOLD, 1.15)], 5, 2)
        with f.use(bone="lowerleg"): [feather(f, aim(b.on("leg", .31, a, .035), b.way("leg", a) * .6 + V((0, .25, .8)), b.way("leg", a)), .20, .065, RAVEN, TEAL, .1) for a in (100,)]
    # wings of shadow over a tattered cape of feathers
    k = Part("back", b)
    with k.use(bone="chest"):
        with k.use(both=True, bone="wing"):
            arm = [(.05, .17, 1.36), (.22, .27, 1.62), (.46, .33, 1.80), (.72, .36, 1.74)]; k.sweep(arm, [.03, .036, .032, .004], [NIGHT, RAVEN], 5, 3); at = curve(arm, 10)
            for lay, (count, w) in enumerate(((9, .13), (7, .12))):
                for i in range(count):
                    s = i / (count - 1); p = V(at[round(lerp(3, 29, s))]) + V((0, .045 - .035 * lay, 0)); a = math.radians(lerp(-84, 8, s ** 1.3)); L = lerp(.62, .52, s) * (1 + .35 * math.sin(s * 3)) * (.52 if lay else 1); feather(k, aim(p, (math.cos(a), .10, math.sin(a)), (0, 1, 0)), L, w, blend(RAVEN, TEAL, .2 * lay), TEAL if lay else RED, .05, .06)
                    if not lay and i % 2 == 0:
                        with k.use(at=aim(p, (math.cos(a), .10, math.sin(a)), (0, 1, 0)), mat="glow"): k.blade([(L * t, w * q, .16 * w * 1.5, .06 * t * t * L) for t, q in ((.38, .01), (.62, .07), (.86, .01))], EMBER, EMBER)
        for lay, (z, L, count) in enumerate(((1.05, .62, 5), (1.25, .50, 5), (1.42, .40, 4))):
            for i in range(count):
                s = 2 * i / (count - 1) - 1
                with k.use(bone="cape"): feather(k, aim((s * .16, .205 + .022 * lay - .02 * abs(s), z), (s * .18, .16, -1), (0, 1, 0)), L * (1 - .16 * abs(s) + .06 * (i % 2)), .13, RAVEN, TEAL if lay else RED, .10)
        sign(k, move(0, .285, 1.36), .12, GOLD, .02)
    # legendary blades
    out = [h, c, n, l, f, k]
    for slot, side in (("main", "right"), ("off", "left")):
        k = Part(slot, b); dagger(k, side, [(.09, .040, .028), (.20, .060, .028, -.002), (.38, .072, .026, -.022), (.56, .058, .022, -.075), (.72, .032, .014, -.155), (.84, .002, .003, -.255)], rgb("c01828"), rgb("ff4a3c"), WINE, GOLD, [(-.15, 0, .20), (-.09, 0, .10), (0, 0, .075), (.07, 0, .09), (.12, 0, .02)], EMBER); out.append(k)
    return out

run("rogue", {1: one, 2: two, 3: three})
