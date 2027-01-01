"""The clothes of the townspeople, after the user's pictures in assets/ui/portraits -> assets/characters/hero/npc_<name>.glb.
Face, hairstyle and colours are chosen in scripts/world/town_npcs.gd. See run() in tailor.py for the arguments:
  FACE=7 HAIR=4 Blender -b --factory-startup --python assets/source/heroes/townsfolk.py -- astrid picture.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

GOLD, PALE, STEEL, IRON = rgb("dba63c"), rgb("f6d47c"), rgb("c9d2de"), rgb("8b95a5")
HAIR = rgb("6b4128")        # the first colour of look.gd, which the game multiplies
SHOULDER = move(.225, 0, 1.42) @ turn(y=-62)      # stands upright at the left shoulder once the arm hangs down

class Cloth:
    """What a part already covers, to lay the next thing on."""
    def __init__(s, *parts):
        P, F = [], []
        for g in parts: n = len(P); P += g.P; F += [[n + i for i in f] for f in g.F]
        s.tree = BVHTree.FromPolygons(P, F)
    def front(s, x, z, gap=0.0, back=False):
        d = -1 if back else 1; hit = s.tree.ray_cast(V((x, -d, z)), V((0, d, 0)))[0]; return (hit or V((x, -.17 * d, z))) - V((0, d * gap, 0))
    def round(s, z, a, gap=0.0, most=.36):
        d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); hit = s.tree.ray_cast(d * most + V((0, 0, z)), -d)[0]; return (hit or V((0, 0, z)) + d * .15) + d * gap
def lay(g, on, outline, color, lift=.006, thick=.010):
    """A flat shape of (x, z) points laid on the front of `on`."""
    body, g.body = g.body, on; g.patch(outline, color, lift, thick); g.body = body
def seam(g, on, points, r, color, gap=.004, back=False, k=3, sides=5):
    g.sweep([on.front(x, z, gap, back) for x, z in curve(points, k)], r, color, sides, k=1)
def button(g, on, x, z, r=.016, color=GOLD):
    p, q = on.front(x, z, .004), on.front(x + .01, z, .004); a = math.degrees(math.atan2(q.y - p.y, .01))
    with g.use(at=Matrix.Translation(p) @ turn(z=a) @ turn(x=90), mat="matte"): g.lathe([(r * 1.1, 0), (r * 1.1, r * .35), (r * .7, r * .55), (r * .6, r * .4), (.001, r * .5)], color, 10, 40)
def around(g, on, a0, a1, low, high, gap, color, n=24, m=6, thick=.014):
    """Cloth round the trunk between two heights, which are functions of the angle (0 in front, 90 the hero's left)."""
    def f(u, v): a = lerp(a0, a1, u); return on.round(lerp(low(a), high(a), v), a, gap)
    g.sheet(f, n, m, color, thick, 60); return f
def belt(g, on, z, tilt, h, gap, color, buckle=0, n=28):
    """A flat leather belt. tilt: how much lower it hangs on the hero's right."""
    def f(u, v): a = 360 * u; return on.round(z + tilt * math.sin(math.radians(a)) + (v - .5) * h, a, gap)
    with g.use(mat="leather"): g.sheet(f, n, 2, lambda u, v: color if v == .5 else shade(color, .80), .016)
    if buckle:
        p = f(buckle / 360 % 1, .5); w = h * .72
        with g.use(at=Matrix.Translation(p + V((0, -.014, 0))) @ turn(z=buckle), mat="matte"): g.sweep([(-w, 0, -w * .85), (w, 0, -w * .85), (w, 0, w * .85), (-w, 0, w * .85)], .0095, GOLD, 5, 1, True); g.sweep([(-w, -.004, 0), (w * .9, -.008, 0)], .006, PALE, 4, 1)
def shoes(g, color, sole, w=.0):
    rows = ((.112, .118, .030, .085), (.085, .119, .056, .128), (.040, .121, .067, .150), (-.005, .122, .068, .148), (-.055, .125, .069, .112), (-.110, .126, .070, .088), (-.150, .127, .067, .070), (-.190, .125, .046, .055), (-.215, .123, .012, .034)); P, C = [], []; n = len(rows); k = 12
    for y, x, q, h in rows:
        for i in range(k): c, s = math.cos(math.tau * i / k), math.sin(math.tau * i / k); P.append((x + math.copysign(abs(c) ** .7, c) * (q + w + .008), y, .016 + max(0, .5 + .5 * math.copysign(abs(s) ** .7, s)) * h)); C.append(shade(color, .85 + .25 * max(0, s)))
    with g.use(both=True, bone="foot", mat="leather"):
        g.solid(P, [[i * k + a, i * k + (a + 1) % k, i * k + k + (a + 1) % k, i * k + k + a] for i in range(n - 1) for a in range(k)] + [list(range(k)), [n * k - k + a for a in range(k)]], C, 55)
        half = [(x + q + w + .014, y) for y, x, q, h in rows]; other = [(x - q - w - .014, y) for y, x, q, h in rows[::-1]]
        with g.use(at=move(0, 0, .012) @ turn(x=90)): g.slab([(x, -y) for x, y in half + other], .022, sole, 0)
def shaft(g, color):
    """The lower part of a boot leg, over the ankle."""
    with g.use(bone="lowerleg", at=move(.121, .010, 0)): g.lathe([(.060, .070), (.070, .072), (.074, .105), (.080, .16), (.094, .24), (.100, .33), (.100, .365), (.060, .365)], color, 16, 50)
    with g.use(bone="foot"): g.sweep([(.120 + math.sin(math.tau * i / 20) * .084, .012 - math.cos(math.tau * i / 20) * .088, .158) for i in range(20)], .014, shade(color, .78), 6, 1, True, .7)      # a strap where it meets the shoe
def lock(g, path, w, tone=1.0, flat=.45, up=(0, 1, 0), tones=(.80, 1.0, 1.10, .96, 1.06), color=HAIR, mat="hair", sides=8, k=6):
    with g.use(bone="hair", mat=mat): g.sweep(path, w, [shade(color, .96 * q * tone) for q in tones], sides, k, flat=flat, up=up, smooth=80)
def plait(g, path, r, turns, color=HAIR):
    """Three strands crossing over one another."""
    run = curve(path, 9); n = len(run)
    for h in range(3):
        out = []
        for i, p in enumerate(run): p = V(p); d = (V(run[min(i + 1, n - 1)]) - V(run[max(i - 1, 0)])).normalized(); u = V((-.45, -1, .1)); u = (u - d * u.dot(d)).normalized(); t = i / (n - 1) * math.tau * turns + h * math.tau / 3; a = lerp(1.1, .72, i / (n - 1)); out.append(p + d.cross(u) * math.sin(t) * r * a + u * math.sin(2 * t) * r * .5 * a)
        with g.use(bone="hair", mat="hair"): g.sweep(out[::2], [r * .86 * lerp(1.1, .7, i / (n // 2)) for i in range(len(out[::2]))], [shade(color, .90 * q) for q in (.84, 1.0, .92, 1.04, .96)], 6, 1, up=(-.45, -1, .1), flat=.85, smooth=80)

class Hairdo:
    """A hairstyle of body.py and the skull under it, to lay more hair on. Places: degrees round the head (0 in front, 90 the hero's left) and above its middle."""
    MID = V((0, .010, 1.925))
    def __init__(s, b, n):
        P, F = [], []
        for name in ["skin_head"] + ["hair_%d_%s" % (n, k) for k in ("top", "low", "fringe")]:
            if name in b.parts: o = b.parts[name].data; k = len(P); P += [v.co.copy() for v in o.vertices]; F += [[k + i for i in f.vertices] for f in o.polygons]
        s.tree = BVHTree.FromPolygons(P, F)
    def at(s, a, e, gap=.0):
        a, e = math.radians(a), math.radians(e); d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); return (s.tree.ray_cast(s.MID + d * .7, -d)[0] or s.MID + d * .28) + d * gap
def gauntlet(g, rows, color, r, rim):
    """A wide cuff on the forearm. rows: (place along the arm, radius)."""
    def f(u, v): x, q = curve(rows, 4)[round(v * 4 * (len(rows) - 1))]; a = math.tau * u; return (x, -math.cos(a) * q, 1.42 + math.sin(a) * q)
    with g.use(bone="lowerarm"): g.sheet(f, 20, 4 * (len(rows) - 1), color, .014, 60); g.sweep([f(i / 20, 1) for i in range(20)], r, rim, 6, 1, True)

# ---------- shape: a grown woman, the cloth stands a little off at the bust and the hips and close at the waist ----------
def figure(p, base=.012, bust=.034, hip=.018):
    x, y, z = abs(p.x), p.y, p.z
    return base + bust * math.exp(-((x - .082) / .062) ** 2 - ((z - 1.315) / .070) ** 2) * ease(0, .08, -y) + hip * math.exp(-((z - .86) / .07) ** 2) * (x < .24)

def astrid(b):
    """The guild's captain: a white coat with blue lapels, a half cape under a steel shoulder, gloves and high boots."""
    WHITE, BLUE, NAVY, DARK, BLACK, SILVER = rgb("f1f0f4"), rgb("2360d8"), rgb("1a419c"), rgb("4a3830"), rgb("3a3438"), rgb("eef1f6")
    h = Part("head", b)       # a silver streak, locks over the ears, and the long tail in the wind
    on_ = Hairdo(b, 4).at
    for d, w, t in ((0, .019, 1.0), (5, .012, .94)): lock(h, [on_(-9 - d, 46, .0), on_(-20 - d, 31, .010), on_(-30 - d, 17, .012), on_(-37 - d, 4, .018), on_(-40 - d, -8 - d, .014)], [w * .4, w, w, w * .7, .001], t, .35, (-.4, -1, .2), (.92, 1.0, .98, 1.0), SILVER, "matte")
    for m in (1, -1):           # the sides, loose over the ears
        for path, w, t in ((((62, 26), (76, 10), (86, -8), (92, -26), (92, -46)), .052, 1.0), (((78, 24), (96, 8), (108, -12), (116, -30), (118, -46)), .050, .92), (((50, 25), (62, 11), (71, -4), (75, -20), (73, -36)), .036, 1.08)):
            lock(h, [on_(a * m, e, g) for (a, e), g in zip(path, (-.014, -.006, .004, .004, .0))], [w * .5, w, w * 1.05, w * .7, .001], t, .38, (m, -.3, 0))
    for m in (1, -1): lock(h, [(.225 * m, -.150, 1.930), (.256 * m, -.135, 1.830), (.258 * m, -.120, 1.720), (.232 * m, -.130, 1.615), (.214 * m, -.150, 1.540)], [.016, .030, .026, .018, .001], 1.04, .5, (m, -.4, 0))
    knot = V((0, .262, 1.915))
    for x, y, z, w, t in ((.06, .40, 1.02, .062, .92), (.16, .37, 1.08, .055, 1.0), (.27, .34, 1.17, .046, 1.06), (-.03, .38, 1.10, .052, 1.0), (.36, .30, 1.30, .034, 1.08), (.10, .43, 1.20, .044, 1.1)):
        lock(h, [knot + V((x * .1, .01, 0)), knot + V((x * .3, .085, .0)), V((x * .55, .392, 1.72)), V((x * .75, y, 1.50)), V((x * .80 - .02, y + .02, lerp(1.50, z, .55))), V((x * 1.12, y, z))], [w * .5, w * .9, w, w * .95, w * .7, .001], t)
    with h.use(bone="head", mat="matte", at=Matrix.Translation(knot + V((0, .046, .0))) @ turn(x=84)): h.lathe([(.046, -.026), (.060, -.020), (.060, .020), (.046, .026)], GOLD, 12)

    c = Part("chest", b, ("under_chest", "skin_torso", "skin_arms")); c.mat = "cloth"
    def fold(p): x = abs(p.x); return shade(WHITE, .97 + .035 * math.cos(x * 90 + p.z * 20) * (x > .27) - .05 * math.exp(-((x - .235) / .02) ** 2) - .04 * math.exp(-((p.z - 1.24) / .03) ** 2) * (x < .2))
    c.fit([((0, 0, .84), (0, 0, -1)), ((.635, 0, 1.42), (1, 0, 0)), ((.100, 0, 1.500), (-.7, .25, 1))], fold, lambda p: figure(p) + .020 * ease(.30, .52, abs(p.x)) - .010 * ease(.56, .62, abs(p.x)), keep=.8)
    on = Cloth(c)
    # lapels: the hero's right one lies over the left, down to the belt
    lay(c, on, [(-.150, 1.440), (-.098, 1.462), (-.040, 1.330), (.030, 1.225), (.070, 1.150), (.062, 1.000), (.022, 1.000), (.022, 1.125), (-.060, 1.225), (-.118, 1.330)], BLUE); lay(c, on, [(.110, 1.462), (.172, 1.425), (.180, 1.365), (.105, 1.330), (.020, 1.262), (-.010, 1.300), (.055, 1.370)], BLUE, .003)
    lay(c, on, [(-.106, 1.160), (-.080, 1.160), (-.076, 1.000), (-.104, 1.000)], BLUE)
    for line in ([(-.150, 1.440), (-.118, 1.330), (-.060, 1.225), (.022, 1.125), (.022, 1.000)], [(-.098, 1.462), (-.040, 1.330), (.030, 1.225), (.070, 1.150), (.062, 1.000)], [(.180, 1.365), (.105, 1.330), (.020, 1.262)], [(-.106, 1.160), (-.104, 1.000)], [(-.080, 1.160), (-.076, 1.000)]): seam(c, on, line, .0055, GOLD, .018, k=1)
    for x, z in ((-.112, 1.285), (.118, 1.285), (-.092, 1.125), (.100, 1.125), (-.090, 1.045), (.096, 1.045)): button(c, on, x, z, .0165)
    with c.use(mat="cloth"):          # collars: white and tight, blue and standing open
        def neck(z, r, a): q = math.radians(a); return V((math.sin(q) * r, .014 - math.cos(q) * r, z))
        c.sheet(lambda u, v: neck(lerp(1.455, 1.560, v), lerp(.105, .088, v), 360 * u), 20, 2, shade(WHITE, .98), .012)
        def stand(u, v): a = lerp(28, 332, u); s = 1 - abs(2 * u - 1); return neck(lerp(1.435, 1.545 + .030 * (1 - s), v), lerp(.128, .150 + .030 * (1 - s), v), a) + V((0, .010 * s, 0))
        c.sheet(stand, 22, 3, lambda u, v: shade(BLUE, .86 + .14 * v), .014)
        c.sweep([stand(i / 22, 1) for i in range(23)], .0075, GOLD, 5, 1); [c.sweep([stand(u, v / 3) for v in range(4)], .0075, GOLD, 5, 1) for u in (0, 1)]
    with c.use(mat="matte"):          # a brooch, and gold cords from the shoulder to the breast
        with c.use(at=Matrix.Translation(on.front(0, 1.452, .030)) @ turn(x=90)): c.ball((.024, .018, .012), GOLD, 10, 3, 0)
        for m in (1, -1): seam(c, on, [(0, 1.450), (.030 * m, 1.440), (.052 * m, 1.455)], .006, GOLD, .026)
        for r, d in ((.0065, .0), (.0065, .030), (.005, .055)): c.sweep([on.front(.200, 1.440, .030), on.front(.196, 1.345 - d, .034), on.front(.160, 1.290 - d, .030), on.front(.122, 1.330 - d * .5, .026), on.front(.108, 1.392, .022)], r, shade(GOLD, 1 - d * 2), 5, 3)
        with c.use(bone="upperarm", at=Matrix.Scale(-1, 4, (1, 0, 0)) @ SHOULDER): c.slab([(-.02, .02), (.075, .02), (.075, .05), (-.02, .05)], .10, shade(GOLD, .9), .01)
    with c.use(bone="upperarm", at=SHOULDER, mat="metal"):       # three steel plates, each over the one below, and a raised rim
        for z, r, col in ((-.115, (.108, .118, .085), IRON), (-.055, (.124, .134, .100), shade(STEEL, .92)), (.0, (.140, .148, .118), STEEL)):
            with c.use(at=move(.022, 0, z) @ turn(y=14)):
                c.ball(r, col, 16, 5, 0); c.sweep([(math.cos(math.tau * i / 16) * r[0] * 1.01, math.sin(math.tau * i / 16) * r[1] * 1.01, .004) for i in range(16)], .0085, shade(STEEL, 1.08), 5, 1, True)
        with c.use(at=move(-.005, 0, .085) @ turn(y=-18)): c.blade([(0, .072, .030), (.050, .060, .024), (.085, .002, .006)], STEEL, shade(STEEL, 1.1))
        with c.use(mat="matte", at=move(.120, 0, .060) @ turn(z=90) @ turn(x=30)): c.slab([(math.sin(math.tau * i / 16) * (.046 if i % 2 == 0 else .022), math.cos(math.tau * i / 16) * (.046 if i % 2 == 0 else .022)) for i in range(16)], .016, GOLD, .003)

    l = Part("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    l.fit([((0, 0, .900), (0, 0, 1)), ((0, 0, .36), (0, 0, -1))], lambda p: shade(WHITE, .93 - .06 * math.exp(-(p.x / .02) ** 2) - .05 * math.exp(-((p.x - .118) / .006) ** 2) * (p.y < 0)), lambda p: .008 + .010 * ease(.6, .8, p.z))
    both = Cloth(c, l); belt(l, both, .965, 0, .058, .008, DARK, 0.001)
    def tail(o):         # the coat's long skirt, open in front; white outside, blue inside
        def f(u, v): a = math.radians(lerp(42, 318, u)); k = lerp(.0, 1, v); fl = 1 + .05 * math.cos(u * math.tau * 5) * v; z = lerp(.955, .30 + .07 * abs(2 * u - 1) ** 3, v); return (math.sin(a) * (lerp(.176, .305, k ** .8) + o) * fl, .010 - math.cos(a) * (lerp(.142, .300, k ** .8) + o) * fl, z)
        return f
    with l.use(bone="robe"):
        out, inn = tail(.0), tail(-.012); l.sheet(out, 30, 8, lambda u, v: shade(WHITE, .97 + .04 * math.cos(u * math.tau * 5) * v), .010); l.sheet(inn, 30, 8, lambda u, v: BLUE, .010)
        for u in (0, 1): l.sweep([V(out(u, v / 10)) for v in range(11)], .009, GOLD, 5, 1)
        l.sweep([V(out(i / 30, 1)) for i in range(31)], .008, GOLD, 5, 1)
    with l.use(bone="hips"):         # her sword, at the left hip
        with l.use(at=move(.205, -.055, .925) @ turn(x=-24, y=-9)):
            with l.use(mat="leather"): l.slab([(-.032, .02), (.032, .02), (.028, -.52), (0, -.60), (-.028, -.52)], .034, rgb("28345c"), .008); l.lathe([(.017, .055), (.021, .075), (.018, .115), (.021, .150), (.017, .185)], rgb("27418c"), 9)
            with l.use(mat="matte"):
                l.slab([(-.035, -.49), (.035, -.49), (.030, -.53), (0, -.625), (-.030, -.53)], .044, GOLD, .006); l.slab([(-.037, .022), (.037, .022), (.035, -.045), (0, -.080), (-.035, -.045)], .044, GOLD, .006)
                l.sweep([(-.115, 0, .012), (-.070, 0, .046), (0, 0, .038), (.070, 0, .046), (.115, 0, .012)], [.008, .016, .022, .016, .008], GOLD, 7, 3)
                with l.use(at=move(0, 0, .205)): l.ball((.028, .028, .026), GOLD, 10, 6)

    g = Part("hands", b, ("skin_hands",)); g.mat = "leather"
    g.fit([((.66, 0, 1.42), (-1, 0, 0))], BLACK, .010, keep=.8)
    with g.use(both=True): gauntlet(g, [(.745, .062), (.70, .070), (.645, .096), (.600, .114)], lambda u, v: shade(BLACK, 1.12 - .12 * v), .0085, GOLD); g.trim("arm", [(.735, a, .030) for a in range(0, 360, 30)], .008, shade(DARK, 1.2), 5, 1, True)
    f = Part("feet", b, ("skin_feet",)); shoes(f, BLACK, DARK)
    with f.use(both=True, mat="leather"):
        f.wrap("leg", [(.33, .016), (.40, .020), (.49, .024), (.545, .032)], lambda u, v: shade(BLACK, .95 + .1 * u), .014, 16, 60)
        with f.use(bone="knee"):
            def cuff(u, v): a = 360 * u; up = .055 * max(0, math.cos(math.radians(a))) ** 2; return b.on("leg", lerp(.500, .560 + up, v), a, lerp(.036, .038, v))
            f.sheet(cuff, 18, 2, shade(BLACK, 1.18), .014); f.sweep([cuff(i / 18, 1) for i in range(18)], .012, GOLD, 5, 1, True)
        shaft(f, BLACK)
    k = Part("back", b); k.mat = "cloth"        # half a cape, from under the steel shoulder
    def cape(u, v, o=0.0):
        a = lerp(-.02, 1, u); w = lerp(1, 1.9, v ** .8); wave = .022 * math.cos(u * math.tau * 2.5 + .6) * v; x = lerp(-.045 - .05 * v, .285 * w * .95 - .02, a); return (x, .135 + .02 * math.sin(math.pi * u) - .085 * u ** 3 + .235 * v - .06 * v * u + wave + o, lerp(1.455 - .035 * u ** 2, .26 + .05 * math.sin(u * 9), v))
    with k.use(bone="cape"):
        k.sheet(cape, 14, 14, lambda u, v: shade(BLUE, lerp(1.02, .86, v) + .10 * math.cos(u * math.tau * 2.5 + .6) * v), .014); k.sweep([V(cape(i / 14, 1)) for i in range(15)], .009, GOLD, 5, 1); [k.sweep([V(cape(u, i / 14)) for i in range(15)], .009, GOLD, 5, 1) for u in (0, 1)]
    return [h, c, l, g, f, k]

def mira(b):
    """The storekeeper: a cream blouse, a green waistcoat and wrap skirt, two belts, keys, a purse and the ledger; a braid over one shoulder."""
    CREAM, GREEN, DEEP, BROWN, DARK, PAPER = rgb("fbf1da"), rgb("2f8a4c"), rgb("1f6a3a"), rgb("8a5230"), rgb("5c3622"), rgb("f2e6c8")
    h = Part("head", b); on_ = Hairdo(b, 3).at
    for x, y, z, w, t, s in ((-.25, .17, 1.04, .080, .90, -1), (-.14, .255, .97, .090, .94, 1), (0, .275, .92, .095, .90, -1), (.14, .255, .97, .090, .96, -1), (.25, .17, 1.05, .080, .92, 1), (.285, .06, 1.17, .054, 1.04, 1), (-.285, .06, 1.16, .054, 1.04, -1), (.07, .290, 1.03, .080, 1.06, 1), (-.08, .290, 1.05, .080, 1.06, -1), (.19, .268, 1.10, .066, 1.10, -1), (-.19, .268, 1.09, .056, 1.10, 1)):      # long waves down the back
        lock(h, [on_(180 - math.degrees(math.atan2(x, y)), e, g) for e, g in ((66, -.030), (46, -.002), (24, .010), (4, .006))] + [V((x * 1.10 + .02 * s, y * 1.08 + .02, 1.66)), V((x * .98 - .03 * s, y * .95 + .02, 1.44)), V((x * 1.05 + .04 * s, y, lerp(1.44, z, .5))), V((x * 1.05 - .03 * s, y + .02, lerp(1.44, z, .85))), V((x * 1.12 + .04 * s, y - .02, z))], [w * .20, w * .60, w * .90, w, w * 1.05, w, w * .95, w * .6, .001], t, .42, (x, y, 0))
    plait(h, [on_(-74, 14, -.020), on_(-70, -6, .012), on_(-64, -26, .030), (-.236, -.175, 1.655), (-.200, -.235, 1.555), (-.165, -.262, 1.440), (-.150, -.262, 1.330), (-.146, -.245, 1.240)], .031, 3.4)
    end = V((-.146, -.245, 1.235))
    with h.use(bone="hair", mat="matte", at=Matrix.Translation(end)): h.lathe([(.016, -.015), (.026, -.012), (.026, .012), (.016, .015)], GOLD, 10)
    for x in (-.018, 0, .018): lock(h, [end, end + V((x, -.006, -.040)), end + V((x * 1.4, 0, -.085)), end + V((x * .4, .004, -.130))], [.014, .021, .016, .001], 1.04, .7)
    with h.use(both=True, bone="head", mat="matte"): h.sweep([(.262, -.010 + math.sin(math.tau * i / 14) * .034, 1.712 + math.cos(math.tau * i / 14) * .040) for i in range(14)], .0062, GOLD, 5, 1, True)

    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    def fold(p): x = abs(p.x); return shade(CREAM, .97 + .05 * math.cos(x * 75 + 2 * math.sin(3 * math.atan2(p.z - 1.42, -p.y))) * (x > .27) - .05 * math.exp(-((x - .235) / .02) ** 2))
    def puff(p): x = abs(p.x); return figure(p) + (.018 + .020 * math.sin(math.pi * ease(.26, .56, x)) + .006 * math.cos(x * 75)) * (x > .235) * ease(.235, .30, x)
    c.fit([((0, 0, .90), (0, 0, -1)), ((.545, 0, 1.42), (1, 0, 0)), ((.100, 0, 1.485), (-.55, .25, 1))], fold, puff, keep=.7); on = Cloth(c)
    with c.use(both=True):           # sleeves rolled up in two turns
        for t, gap, r in ((.520, .034, .021), (.548, .018, .026)): c.trim("arm", [(t, a, gap) for a in range(0, 360, 24)], r, shade(CREAM, .98 if t < .54 else .92), 8, 1, True)
    V_ = lambda a: lerp(1.135, 1.452, ease(0, 44, a)) if a < 44 else lerp(1.452, 1.265, ease(44, 72, a)) if a < 72 else 1.265 if a < 108 else lerp(1.265, 1.440, ease(108, 140, a))
    top = lambda a: V_(abs((a + 180) % 360 - 180)); hem = lambda a: .945 - .040 * max(0, math.cos(math.radians(a))) ** 6
    vest = around(c, on, -2, 362, hem, top, .012, lambda u, v: shade(GREEN, .92 + .10 * v - .10 * math.exp(-((min(u, 1 - u) - .13) / .010) ** 2)), 56, 9, .016)
    c.sweep([vest(i / 56, 1) for i in range(57)], .0065, DEEP, 5, 1); c.sweep([vest(i / 56, 0) for i in range(57)], .006, DEEP, 5, 1); all_ = Cloth(c)
    for z in (1.108, 1.050, .992): button(c, all_, 0, z, .0185)
    for z in (1.215, 1.285, 1.355): button(c, all_, 0, z, .0105, rgb("c98a3a"))
    seam(c, on, [(0, 1.42), (0, 1.15)], .003, shade(CREAM, .74), .002, k=1)
    for m in (1, -1):            # an open collar with points
        def wing(u, v): a = math.radians(m * lerp(24, 180, u)); r = lerp(.098, .150, v); return V((math.sin(a) * r, .016 - math.cos(a) * (r + .020 * (1 - u)), lerp(1.540, 1.468 - .062 * (1 - u) ** 5, v)))
        c.sheet(wing, 12, 2, shade(CREAM, 1.02), .012)

    l = Part("legs", b, ("under_legs",)); l.mat = "cloth"; WRAP = 24
    def skirt(u, v, o=0.0):        # wraps from the hero's right over the left; its upper edge ends in a slanting hem
        q = lerp(-WRAP, 360 + 6, u); a = math.radians(q); fl = 1 + .035 * math.cos(q / 360 * math.tau * 7) * v; k = v ** .75; lift = .012 * u + o; z = lerp(.965, .235 + .23 * math.exp(-((q - 366) / 42) ** 2) * 1.0, v); return (math.sin(a) * (lerp(.166, .315, k) + lift) * fl, .008 - math.cos(a) * (lerp(.136, .300, k) + lift) * fl, z)
    with l.use(bone="gown"):
        l.sheet(skirt, 48, 9, lambda u, v: shade(GREEN, .90 + .08 * math.cos(u * math.tau * 7) * v), .014)
        l.sweep([V(skirt(i / 48, 1)) for i in range(49)], .0085, GOLD, 5, 1); l.sweep([V(skirt(1, i / 12)) for i in range(13)], .008, DEEP, 5, 1)
        def under(u, v): a = math.tau * u; return (math.sin(a) * lerp(.15, .275, v), .008 - math.cos(a) * lerp(.125, .262, v), lerp(.90, .175, v))
        l.sheet(under, 28, 5, lambda u, v: shade(CREAM, .92 + .05 * math.cos(u * math.tau * 14)), .010)
    with l.use(bone="hips"):
        hold = Cloth(c, l); belt(l, hold, .975, -.012, .050, .010, BROWN, 0.001); belt(l, hold, .925, .030, .046, .020, shade(BROWN, .85), -28)
        p = hold.round(.90, -72, .055)          # a purse on the right hip
        with l.use(at=Matrix.Translation(p) @ turn(z=-72), mat="leather"): l.slab([(-.052, .045), (.052, .045), (.060, -.055), (.035, -.085), (-.035, -.085), (-.060, -.055)], .062, BROWN, .014); l.slab([(-.056, .052), (.056, .052), (.056, -.005), (0, -.040), (-.056, -.005)], .076, DARK, .010)
        with l.use(at=Matrix.Translation(p) @ turn(z=-72) @ move(0, -.042, -.020) @ turn(x=90), mat="matte"): l.ball((.012, .012, .010), GOLD, 8, 3, 0)
        with l.use(mat="matte"):
            for a, z, s in ((-40, .855, 1.0), (-31, .845, .85)):          # keys on a ring
                q = hold.round(z, a, .050)
                with l.use(at=Matrix.Translation(q) @ turn(z=a, y=8 * s)): l.sweep([(math.sin(math.tau * i / 10) * .018, 0, math.cos(math.tau * i / 10) * .018 + .012) for i in range(10)], .0052, GOLD, 5, 1, True); l.sweep([(0, 0, -.006), (0, 0, -.082 * s)], .0058, GOLD, 5, 1); l.slab([(0, -.052 * s), (.026, -.052 * s), (.026, -.076 * s), (0, -.076 * s)], .009, GOLD, .002)
            q = hold.round(.862, 34, .050)
            with l.use(at=Matrix.Translation(q) @ turn(z=34) @ turn(x=90)): l.lathe([(.001, -.006), (.036, -.006), (.036, .006), (.028, .008), (.026, .004), (.001, .005)], PALE, 14, 40)
        q = hold.round(.865, 84, .070)         # the ledger on the left hip
        with l.use(at=Matrix.Translation(q) @ turn(z=84, y=6), mat="leather"):
            l.box((.190, .070, .235), PAPER, .003)
            for y in (-.040, .040):
                with l.use(at=move(0, y, 0)): l.box((.208, .014, .252), BROWN, .005)
            with l.use(at=move(-.100, 0, 0)): l.box((.016, .086, .252), DARK, .005)
            with l.use(at=move(.045, 0, 0)): l.box((.026, .098, .258), DARK, .004)
            with l.use(mat="matte", at=move(.045, -.052, 0)): l.box((.036, .010, .036), GOLD, .003)
    f = Part("feet", b, ("skin_feet",)); shoes(f, BROWN, DARK)
    with f.use(both=True, mat="leather"): shaft(f, BROWN); f.trim("leg", [(.35, a, .026) for a in range(0, 360, 24)], .011, DARK, 5, 1, True)
    return [h, c, l, f]

def star(r, inner=.45, n=5): return [(math.sin(math.pi * i / n) * r * (1 if i % 2 == 0 else inner), math.cos(math.pi * i / n) * r * (1 if i % 2 == 0 else inner)) for i in range(2 * n)]
def stick(g, f, u, v, r, color=GOLD, flip=1):
    """A flat star on the cloth f(u, v)."""
    e = .01; p = V(f(u, v)); a, b = (V(f(u + e, v)) - p).normalized(), (V(f(u, v + e)) - p).normalized(); n = a.cross(b).normalized() * flip; x = (b.cross(n)).normalized(); y = n.cross(x)
    with g.use(at=Matrix.Translation(p + n * .012) @ Matrix(((x.x, -n.x, y.x, 0), (x.y, -n.y, y.y, 0), (x.z, -n.z, y.z, 0), (0, 0, 0, 1))), mat="matte"): n = len(g.F); g.slab(star(r), .010, color, .002); g.thin |= set(range(n, len(g.F)))
def mug(g, WOOD, IRON_):
    """A wooden mug full of foam, standing on the origin of `at`."""
    with g.use(mat="wood"):
        g.lathe([(.001, 0), (.066, 0), (.074, .012), (.066, .165), (.056, .165), (.056, .140), (.001, .140)], WOOD, 14, 40)
        g.sweep([(.066, 0, .135), (.118, 0, .130), (.122, 0, .050), (.070, 0, .038)], .013, shade(WOOD, .85), 6, 3)
    for z in (.030, .125): g.lathe([(.070, z - .011), (.077, z - .011), (.075, z + .011), (.066, z + .011), (.070, z - .011)], IRON_, 14, 40)
    for i in range(7):
        a = i * 2.4; r = .038 if i else 0
        with g.use(at=move(math.cos(a) * r, math.sin(a) * r, .160)): g.ball((.030, .030, .024), rgb("fff8ea"), 8, 4)

def elowen(b):
    """The witch of the magic shop: a wide hat with a gold moon, lavender hair to the knees, a dress of stars under a short cape, wide sleeves."""
    NIGHT, PLUM, VIOLET, LAV, AMETHYST = rgb("3a2f78"), rgb("55419c"), rgb("7a62c8"), rgb("b9aee6"), rgb("a24df0")
    h = Part("head", b, ("hair_top",)); L = move(0, .022, 2.0) @ turn(x=-9) @ move(0, 0, -2.0)
    with h.use(bone="head", mat="cloth", at=L):
        wave = lambda a: .050 * math.cos(2 * a + .5) - .045 + .014 * math.cos(3 * a + 1)
        def brim(u, v): a = math.tau * u; r = lerp(.285, .600 - .115 * max(0, math.cos(a)) ** 2, v); return (math.sin(a) * r, -math.cos(a) * r, 2.005 + wave(a) * v ** 1.6)
        h.sheet(brim, 36, 4, lambda u, v: shade(PLUM, .80 + .25 * v), .016); h.sheet(lambda u, v: V(brim(u, lerp(.12, .985, v))) - V((0, 0, .014)), 36, 2, NIGHT, .008)
        with h.use(mat="matte"): h.sweep([brim(i / 36, 1) for i in range(36)], .011, GOLD, 5, 1, True)
        tip = [(0, 0, 1.996, .322), (0, 0, 2.08, .318), (0, .010, 2.15, .275), (.005, .025, 2.22, .220), (.03, .05, 2.29, .168), (.07, .09, 2.35, .124), (.14, .13, 2.385, .088), (.22, .16, 2.365, .056), (.275, .17, 2.29, .012)]
        with h.use(bone="plume"): h.sweep([q[:3] for q in tip], [q[3] for q in tip], [shade(PLUM, .8), PLUM, PLUM, blend(PLUM, VIOLET, .4), PLUM, blend(PLUM, VIOLET, .5)], 16, 2, up=(0, 1, 0))
        def ring(z, r): return [(math.sin(math.tau * i / 28) * r, -math.cos(math.tau * i / 28) * r, z) for i in range(28)]
        h.sweep(ring(2.055, .328), .030, NIGHT, 6, 1, True, .45, (0, 0, 1))
        with h.use(mat="matte"):
            [h.sweep(ring(z, .332), .008, GOLD, 5, 1, True) for z in (2.026, 2.086)]
            moon = [(math.sin(t) * .105, math.cos(t) * .105) for t in (math.radians(30 + 300 * i / 16) for i in range(17))] + [(math.sin(t) * .0697, .045 + math.cos(t) * .0697) for t in (math.radians(304 - 248 * i / 12) for i in range(13))]
            with h.use(at=move(-.165, -.350, 2.110) @ turn(z=-26, y=-40)): h.slab(moon, .026, GOLD, .005)
            for u in (.07, .20, .31, .43, .57, .69, .80, .93): stick(h, lambda a, c: V(brim(a, c)) + V((0, 0, .004)), u, .62 + .12 * math.sin(u * 40), .034, GOLD, 1 if V((V(brim(u + .01, .6)) - V(brim(u, .6))).cross(V(brim(u, .7)) - V(brim(u, .6)))).z > 0 else -1)
        with h.use(at=move(0, -.340, 2.056) @ turn(x=90), mat="glow"): h.ball((.030, .036, .020), AMETHYST, 8, 4, 0)
    for x, y, z, w, t, s in ((-.27, .15, 0.98, .090, .92, -1), (-.15, .250, 0.88, .100, .96, 1), (0, .280, 0.82, .105, .92, -1), (.15, .250, 0.88, .100, .98, 1), (.27, .15, 0.98, .090, .94, -1), (.31, .03, 1.16, .066, 1.05, 1), (-.31, .03, 1.14, .066, 1.05, -1), (.08, .335, 0.96, .078, 1.08, 1), (-.08, .335, 0.94, .078, 1.08, -1), (.22, .275, 1.04, .066, 1.10, -1), (-.22, .275, 1.02, .062, 1.10, 1)):
        lock(h, [V((x * .72, y * .72 + .02, 1.99)), V((x * 1.12, y * 1.10 + .02, 1.86)), V((x * 1.12 + .02 * s, y * 1.08 + .02, 1.62)), V((x * 1.08 - .04 * s, y * .98 + .03, 1.34)), V((x * 1.24 + .04 * s, y + .03, lerp(1.34, z, .45))), V((x * 1.26 - .04 * s, y + .05, lerp(1.34, z, .80))), V((x * 1.16 + .05 * s, y + .03, z))], [w * .3, w * .95, w * 1.05, w, w, w * .65, .001], t, .42, (x, y, 0))
    for m in (1, -1): lock(h, [(.235 * m, -.120, 1.900), (.268 * m, -.140, 1.780), (.262 * m, -.165, 1.620), (.220 * m, -.215, 1.460), (.205 * m, -.225, 1.300), (.235 * m, -.205, 1.150)], [.020, .042, .044, .040, .028, .001], 1.06, .5, (m, -.5, 0))
    with h.use(both=True, bone="head", mat="matte"): h.sweep([(.262, -.010, 1.715), (.262, -.010, 1.690)], [.005, .016], GOLD, 6, 1)

    c = Part("chest", b, ("under_chest", "skin_torso", "skin_arms")); c.mat = "cloth"
    c.fit([((0, 0, .86), (0, 0, -1)), ((.62, 0, 1.42), (1, 0, 0)), ((.100, 0, 1.500), (-.7, .25, 1))], lambda p: shade(PLUM, .96 - .06 * math.exp(-((p.z - 1.23) / .03) ** 2)), lambda p: figure(p) - .008 * ease(.34, .44, abs(p.x)), keep=.75); on = Cloth(c)
    seam(c, on, [(0, 1.27), (0, .98)], .006, GOLD, .006)
    for m in (1, -1): seam(c, on, [(0, 1.265), (.070 * m, 1.275), (.150 * m, 1.250), (.185 * m, 1.215)], .006, GOLD, .006)
    for z in (1.20, 1.12, 1.04): 
        with c.use(at=Matrix.Translation(on.front(0, z, .010)), mat="matte"): c.slab(star(.022, .4, 4), .010, GOLD, .002)
    def cape(u, v): a = 360 * u; q = math.radians(a); low = 1.300 + .045 * math.cos(q) - .02 * math.cos(6 * q); r = lerp(.100, .285, v ** .75); return (math.sin(q) * r * (1 + .10 * abs(math.sin(q))), .014 - math.cos(q) * lerp(.100, .225, v ** .7), lerp(1.500, low, v ** 1.4))
    with c.use(bone="chest"):
        c.sheet(cape, 32, 5, lambda u, v: shade(NIGHT, 1.05 + .12 * math.cos(6 * math.tau * u) * v), .014)
        with c.use(mat="matte"): c.sweep([V(cape(i / 32, 1)) for i in range(32)], .009, GOLD, 5, 1, True)
        def neck(u, v): q = math.tau * u; r = lerp(.108, .094, v); return (math.sin(q) * r, .014 - math.cos(q) * r, lerp(1.470, 1.530, v))
        c.sheet(neck, 20, 2, NIGHT, .014)
        with c.use(mat="matte"): c.sweep([V(neck(i / 20, 1)) for i in range(20)], .008, GOLD, 5, 1, True)
        with c.use(at=move(0, -.222, 1.375)):
            with c.use(mat="matte", at=turn(x=90)): c.lathe([(.001, -.004), (.036, -.004), (.036, .010), (.001, .012)], GOLD, 10)
            with c.use(mat="glow", at=move(0, -.014, 0)): c.slab([(0, .030), (.024, .010), (0, -.044), (-.024, .010)], .020, AMETHYST, .004, dome=.006)
        for u in (.12, .24, .38, .62, .76, .88): stick(c, cape, u, .72, .024, GOLD, -1 if (V(cape(u + .01, .7)) - V(cape(u, .7))).cross(V(cape(u, .8)) - V(cape(u, .7))).dot(V((math.sin(math.tau * u), -math.cos(math.tau * u), 0))) < 0 else 1)
    def bell(u, v, o=0.0):          # sleeves: tight at the shoulder, wide and hanging at the wrist
        a = math.tau * u; t = v ** 1.8; r = lerp(.106, .108, v) + o; drop = .190 * t; q, k = math.sin(a), math.cos(a); return (lerp(.30, .755, v), k * (r + drop * .55) + drop * .50, 1.42 + q * (r + drop * .16) - drop * .10)
    with c.use(both=True):
        n = len(c.F); c.sheet(bell, 24, 18, lambda u, v: shade(PLUM, 1.0 - .14 * v + .05 * math.cos(4 * math.tau * u) * v), .012); c.thin |= set(range(n, len(c.F)))      # its inside shows where the elbow folds it
        with c.use(mat="matte"): c.sweep([V(bell(i / 24, 1)) for i in range(24)], .010, GOLD, 5, 1, True)

    l = Part("legs", b, ("under_legs",)); l.mat = "cloth"
    def dress(u, v, o=0.0): q = math.tau * u; k = v ** 1.3; fl = 1 + .05 * math.cos(q * 7) * v; return (math.sin(q) * (lerp(.182, .330, k) + o) * fl, .010 - math.cos(q) * (lerp(.158, .320, k) + o) * fl, lerp(.965, .070, v))
    def over_(u, v, o=0.0): q = math.radians(lerp(38, 322, u)); k = v ** .9; fl = 1 + .045 * math.cos(q * 6) * v; return (math.sin(q) * (lerp(.196, .385, k) + o) * fl, .012 - math.cos(q) * (lerp(.170, .375, k) + o) * fl, lerp(.975, .110 + .10 * abs(2 * u - 1) ** 3, v))
    with l.use(bone="gown"):
        l.sheet(dress, 36, 9, lambda u, v: shade(PLUM, 1.02 - .10 * v + .07 * math.cos(7 * math.tau * u) * v), .012); l.sheet(over_, 34, 8, lambda u, v: shade(NIGHT, 1.0 + .10 * math.cos(math.radians(lerp(38, 322, u)) * 6) * v), .014)
        with l.use(mat="matte"):
            l.sweep([V(dress(i / 36, 1)) for i in range(36)], .010, GOLD, 5, 1, True); l.sweep([V(over_(i / 34, 1)) for i in range(35)], .010, GOLD, 5, 1); [l.sweep([V(over_(u, i / 8)) for i in range(9)], .010, GOLD, 5, 1) for u in (0, 1)]
        for u, v, r in ((.07, .85, .042), (.13, .62, .028), (.18, .88, .034), (.24, .72, .040), (.31, .90, .030), (.36, .60, .026), (.42, .84, .042), (.50, .92, .032), (.55, .70, .036), (.62, .88, .040), (.68, .62, .026), (.75, .86, .038), (.81, .70, .030), (.87, .90, .042), (.93, .74, .030), (.10, .40, .022), (.90, .45, .022)): stick(l, over_, u, v, r, GOLD, 1 if (V(over_(u + .01, v)) - V(over_(u, v))).cross(V(over_(u, v + .01)) - V(over_(u, v))).dot(V(over_(u, v)) - V((0, 0, V(over_(u, v)).z))) > 0 else -1)
    with l.use(bone="hips"): belt(l, Cloth(c, l), .970, -.010, .040, .008, NIGHT, .001)
    f = Part("feet", b, ("skin_feet",)); shoes(f, NIGHT, rgb("241c44"))
    with f.use(both=True, mat="leather"): shaft(f, NIGHT)
    return [h, c, l, f]

def borin(b):
    """The smith: a dark shirt with its sleeves rolled up over big arms, a riveted leather apron, gloves, a full beard, and the hammer on his back."""
    SHIRT, LEATHER, DARK, BRASS, GLOVE = rgb("474c57"), rgb("7a5136"), rgb("4b3325"), rgb("d3a24a"), rgb("5a4030")
    h = Part("head", b); on_ = Hairdo(b, 1).at          # hair brushed up from the brow, a short full beard from ear to ear, and a moustache
    for a, e, lean, rise, w, t in ((-58, 27, -4, .030, .050, .96), (-42, 29, 2, .042, .056, 1.04), (-26, 31, 8, .054, .060, .98), (-9, 32, 14, .062, .062, 1.06), (9, 32, 20, .060, .062, 1.0), (26, 31, 24, .052, .060, 1.05), (42, 29, 26, .040, .056, .97), (57, 27, 22, .030, .050, 1.03), (-34, 50, 10, .070, .050, 1.08), (-4, 52, 24, .084, .054, 1.10), (28, 50, 34, .070, .050, 1.07)):
        lock(h, [on_(a, e - 7, -.010), on_(a + lean * .3, e + 9, rise * .55), on_(a + lean * .7, e + 24, rise), on_(a + lean * 1.3, min(86, e + 40), rise * .9), on_(a + lean * 2.2, min(89, e + 54), rise * .9 + .016)], [w * .55, w * .95, w, w * .7, .001], t, .42, (math.sin(math.radians(a)), -math.cos(math.radians(a)), 1.2), (.80, .88, .92, .88))
    def jaw(a, z, gap): return b.on("head", max(z, 1.622), a, gap) + V((0, 0, min(0, z - 1.622)))
    TOP = ((0, 1.682), (11, 1.684), (20, 1.712), (34, 1.716), (60, 1.742), (80, 1.825), (96, 1.870)); high = lambda a: next(lerp(p[1], q[1], ease(p[0], q[0], abs(a))) for p, q in zip(TOP, TOP[1:]) if abs(a) <= q[0]); low = lambda a: 1.622 + .135 * ease(20, 96, abs(a))
    with h.use(bone="head", mat="hair"): h.sheet(lambda u, v: jaw(lerp(-96, 96, u), lerp(high(lerp(-96, 96, u)), low(lerp(-96, 96, u)), v), .002 + .010 * math.sin(math.pi * min(1, .05 + v * .75))), 48, 6, shade(HAIR, .74), .010, 80)
    for j, (v, n, long) in enumerate(((.55, 17, .070), (.28, 18, .088), (.0, 19, .096))):        # the lower ones first, each row over the one below
        for i in range(n):
            a = lerp(-92, 92, (i + .5 * (j % 2)) / (n - .5)); k = abs(a) / 92; z = lerp(high(a), low(a), v); w = .027 * (1 - .25 * k); q = long * (1 - .25 * k) + .010 * math.sin(i * 2.3)
            lock(h, [jaw(a, z + .006, -.004), jaw(a * .985, z - q * .30, .008 + .002 * j), jaw(a * .965, z - q * .65, .011 + .002 * j), jaw(a * .94, z - q, .006)], [w * .7, w, w * .85, .001], .97 + .06 * ((i * 3 + j) % 4) / 3, .32, tuple(b.way("head", a)), (.98, 1.0, 1.0), sides=6, k=3)
    for m in (1, -1):
        for o, w in ((0, .014), (.008, .010)): lock(h, [jaw(1 * m, 1.737 + o * .5, .006), jaw(6 * m, 1.740 + o, .014), jaw(12 * m, 1.731 + o, .014), jaw(17 * m, 1.708 + o, .008)], [w * .7, w, w * .9, .001], .96 + o * 8, .7, (0, -1, 0), sides=6, k=3)
    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    def burly(p): x = abs(p.x); return .014 + .020 * math.exp(-((p.z - 1.36) / .09) ** 2) * (x < .24) + (.034 * math.exp(-((x - .34) / .10) ** 2)) * (x > .20) + .012 * ease(.44, .52, x)
    c.fit([((0, 0, .88), (0, 0, -1)), ((.545, 0, 1.42), (1, 0, 0)), ((.100, 0, 1.512), (-.6, .10, 1))], lambda p: shade(SHIRT, .98 + .05 * math.cos(abs(p.x) * 70) * (abs(p.x) > .27)), burly, keep=.7); on = Cloth(c)
    with c.use(both=True):
        for t, gap, r in ((.522, .036, .022), (.552, .020, .027)): c.trim("arm", [(t, a, gap) for a in range(0, 360, 24)], r, shade(SHIRT, 1.12 if t < .54 else .95), 8, 1, True)
    lay(c, on, [(-.072, 1.480), (.072, 1.480), (.005, 1.350), (-.005, 1.350)], rgb("e6ad7f"), .004, .008)          # the open neck
    for m in (1, -1):
        def wing(u, v): a = math.radians(m * lerp(26, 180, u)); r = lerp(.100, .158, v); return V((math.sin(a) * r, .016 - math.cos(a) * (r + .022 * (1 - u)), lerp(1.540, 1.470 - .070 * (1 - u) ** 4, v)))
        c.sheet(wing, 12, 2, shade(SHIRT, 1.10), .014)
    with c.use(mat="leather"):
        c.sheet(lambda u, v: on.front((2 * u - 1) * lerp(.118, .172, ease(0, .7, v)), lerp(1.345, .930, v), .014), 14, 14, LEATHER, .018)
        ap = Cloth(c); lay(c, ap, [(-.070, 1.270), (.070, 1.270), (.070, 1.185), (0, 1.160), (-.070, 1.185)], shade(LEATHER, .86), .003, .010); seam(c, ap, [(-.118, 1.345), (.118, 1.345)], .008, DARK, .004, k=2)
        for m in (1, -1):
            c.sweep([ap.front(.098 * m, 1.330, .010), on.front(.112 * m, 1.400, .016), on.front(.120 * m, 1.450, .018), V((.120 * m, .010, 1.512)), on.front(.105 * m, 1.440, .016, True), on.front(.060 * m, 1.330, .016, True), on.front(-.040 * m, 1.180, .014, True), on.front(-.130 * m, 1.000, .014, True)], .026, shade(LEATHER, .82), 6, 3, flat=.35, up=(0, 1, .4))
    for x, z in ((-.098, 1.318), (.098, 1.318), (-.056, 1.255), (.056, 1.255), (-.158, 1.100), (.158, 1.100)): button(c, Cloth(c), x, z, .0125, BRASS)
    for m in (1, -1):
        p = on.front(.112 * m, 1.395, .036)
        with c.use(at=Matrix.Translation(p), mat="matte"): c.sweep([(-.032, 0, -.020), (.032, 0, -.020), (.032, 0, .020), (-.032, 0, .020)], .0075, BRASS, 5, 1, True)
    l = Part("legs", b, ("under_legs", "skin_legs")); l.mat = "cloth"
    l.fit([((0, 0, .920), (0, 0, 1)), ((0, 0, .355), (0, 0, -1))], lambda p: shade(rgb("3b3a42"), .98 - .06 * math.exp(-(p.x / .02) ** 2)), lambda p: .016 + .012 * ease(.6, .8, p.z))
    def apron(u, v): a = math.radians(lerp(-66, 66, u)); k = v ** .8; fl = 1 + .025 * math.cos(u * math.tau * 3) * v; return (math.sin(a) * lerp(.196, .270, k) * fl, .010 - math.cos(a) * lerp(.170, .262, k) * fl, lerp(.960, .345 + .05 * abs(2 * u - 1) ** 3, v))
    with l.use(bone="gown", mat="leather"): l.sheet(apron, 18, 7, lambda u, v: shade(LEATHER, .98 - .22 * v ** 2 + .05 * math.cos(u * math.tau * 3) * v), .018); l.sweep([V(apron(i / 18, 1)) for i in range(19)], .010, DARK, 5, 1); [l.sweep([V(apron(u, i / 7)) for i in range(8)], .010, DARK, 5, 1) for u in (0, 1)]
    with l.use(bone="hips"):
        hold = Cloth(c, l); belt(l, hold, .955, 0, .062, .012, DARK, 0.001)
        for a in (-60, -40, 40, 60):
            q = hold.round(.955, a, .032)
            with l.use(at=Matrix.Translation(q) @ turn(z=a) @ turn(x=90), mat="matte"): l.ball((.011, .011, .008), BRASS, 8, 3, 0)
        q = hold.round(.90, -82, .050)          # tongs and a small hammer at the hip
        with l.use(at=Matrix.Translation(q) @ turn(z=-82)):
            with l.use(mat="leather"): l.slab([(-.050, .040), (.050, .040), (.040, -.090), (-.040, -.090)], .050, shade(LEATHER, .8), .010)
            with l.use(mat="metal"): [l.sweep([(x, 0, -.02), (x * 1.2, 0, .070), (x * .4, 0, .115)], .008, IRON, 5, 2) for x in (-.026, .010)]
    g = Part("hands", b, ("skin_hands",)); g.mat = "leather"
    g.fit([((.70, 0, 1.42), (-1, 0, 0))], GLOVE, .013, keep=.8)
    with g.use(both=True): gauntlet(g, [(.755, .062), (.715, .066), (.660, .084)], lambda u, v: shade(GLOVE, 1.07 - .12 * v), .010, shade(GLOVE, 1.25))
    f = Part("feet", b, ("skin_feet",)); shoes(f, DARK, rgb("2c2019"), .004)
    with f.use(both=True, mat="leather"): shaft(f, DARK); f.trim("leg", [(.35, a, .028) for a in range(0, 360, 24)], .012, LEATHER, 5, 1, True)
    k = Part("back", b)          # the great hammer, slung across the back
    with k.use(bone="chest", at=move(.02, .212, 1.22) @ turn(y=-24)):
        with k.use(mat="wood"): k.sweep([(0, 0, -.20), (0, 0, .30)], .024, rgb("8a5c38"), 9, 1); k.lathe([(.029, .16), (.029, .29)], DARK, 9)
        with k.use(mat="metal", at=move(0, .020, -.215)):
            k.box((.290, .130, .140), IRON, .018); k.box((.060, .146, .156), shade(IRON, .72), .010)
            for x in (-.150, .150):
                with k.use(at=move(x, 0, 0)): k.box((.036, .150, .162), shade(STEEL, .95), .014)
    return [h, c, l, g, f, k]

def tilda(b):
    """The innkeeper: a white blouse with a lace collar and a rose, a red laced bodice, dark skirt, clean apron, honey hair half pinned up; a mug at her belt."""
    LINEN, RED, WINE, SKIRT, GREEN, WOOD = rgb("fbf6ee"), rgb("93242f"), rgb("64161f"), rgb("453a40"), rgb("3f8a4a"), rgb("a8713f")
    h = Part("head", b)
    for x, y, z, w, t, s in ((-.24, .17, 1.14, .074, .92, -1), (-.13, .278, 1.06, .092, .96, 1), (0, .285, 1.02, .088, .92, -1), (.13, .278, 1.06, .092, .98, 1), (.24, .17, 1.14, .074, .94, -1), (.07, .330, 1.12, .066, 1.08, 1), (-.08, .330, 1.14, .066, 1.08, -1), (.19, .262, 1.17, .060, 1.10, -1), (-.19, .262, 1.18, .052, 1.10, 1)):
        lock(h, [V((x * .72, y * .72 + .02, 2.02)), V((x * 1.14, y * 1.10 + .02, 1.86)), V((x * 1.10 + .02 * s, y * 1.06 + .02, 1.66)), V((x * 1.0 - .035 * s, y * .96 + .02, 1.46)), V((x * 1.10 + .045 * s, y, lerp(1.46, z, .5))), V((x * 1.08 - .035 * s, y + .02, lerp(1.46, z, .85))), V((x * 1.20 + .05 * s, y - .02, z))], [w * .3, w * .95, w * 1.05, w, w * .95, w * .6, .001], t, .42, (x, y, 0))
    for m in (1, -1): lock(h, [(.225 * m, -.150, 1.935), (.262 * m, -.140, 1.830), (.268 * m, -.130, 1.710), (.235 * m, -.150, 1.610), (.262 * m, -.150, 1.520), (.240 * m, -.165, 1.460)], [.014, .030, .028, .022, .014, .001], 1.08, .5, (m, -.4, 0))
    hair = Hairdo(b, 3).tree
    def crown(a, z, gap=.018): d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); return (hair.ray_cast(d * .6 + V((0, 0, z)), -d)[0] or d * .28 + V((0, 0, z))) + d * gap
    for m in (1, -1): plait(h, [crown(a * m, z) for a, z in ((62, 1.985), (85, 1.975), (110, 1.960), (135, 1.945), (158, 1.930), (180, 1.920))], .027, 3.0)      # two plaits meeting in a knot behind
    knot = crown(180, 1.920, .035)
    with h.use(bone="hair", mat="hair"): h.sweep([knot + V((math.sin(t) * .050, .012 * math.sin(3 * t), math.cos(t) * .050)) for t in (math.tau * i / 14 for i in range(14))], .034, [shade(HAIR, q) for q in (.9, 1.1, .95, 1.08, .9)], 7, 1, True)
    def rose(g, s):
        """A rose looking along -Y."""
        with g.use(at=turn(x=90), mat="cloth"):
            for ring_, (n, r, z, t) in enumerate(((5, .60, 0, .80), (5, .38, .16, 1.0), (3, .18, .30, 1.2))):
                for i in range(n):
                    a = math.degrees(math.tau * (i + .5 * (ring_ % 2)) / n)
                    with g.use(at=turn(z=a) @ move(r * s, 0, z * s) @ turn(y=38 - 18 * ring_)): g.ball((.34 * s, .44 * s, .20 * s), shade(rgb("cf2434"), t), 8, 4)
            for a in (30, 150, 270):
                with g.use(at=turn(z=a) @ move(.95 * s, 0, -.12 * s)): g.ball((.46 * s, .26 * s, .10 * s), GREEN, 7, 4)
    with h.use(bone="head", at=Matrix.Translation(crown(-72, 1.955, .050)) @ turn(z=-72)): rose(h, .062)

    c = Part("chest", b, ("under_chest", "skin_torso")); c.mat = "cloth"
    def puff(p): x = abs(p.x); return figure(p) + (.018 + .026 * math.sin(math.pi * ease(.26, .56, x)) + .006 * math.cos(x * 75)) * (x > .235) * ease(.235, .30, x)
    c.fit([((0, 0, .90), (0, 0, -1)), ((.545, 0, 1.42), (1, 0, 0)), ((.100, 0, 1.485), (-.55, .25, 1))], lambda p: shade(LINEN, .97 + .04 * math.cos(abs(p.x) * 75) * (abs(p.x) > .27)), puff, keep=.7); on = Cloth(c)
    with c.use(both=True):
        for t, gap, r in ((.525, .036, .022), (.552, .020, .026)): c.trim("arm", [(t, a, gap) for a in range(0, 360, 24)], r, shade(LINEN, 1 if t < .54 else .93), 8, 1, True)
        c.trim("arm", [(.578 + .008 * (i % 2), i * 15, .020) for i in range(24)], .008, LINEN, 5, 1, True)
    side = lambda a: abs((a + 180) % 360 - 180)
    def top(a): a = side(a); return lerp(1.215, 1.245, ease(0, 30, a)) if a < 42 else lerp(1.245, 1.300, ease(42, 100, a)) if a < 100 else lerp(1.300, 1.400, ease(100, 150, a))
    hem = lambda a: .935 - .050 * max(0, math.cos(math.radians(a))) ** 6
    vest = around(c, on, -2, 362, hem, top, .012, lambda u, v: shade(RED, .90 + .12 * v - .12 * math.exp(-((min(u, 1 - u) - .11) / .010) ** 2) - .10 * math.exp(-((min(u, 1 - u) - .20) / .010) ** 2)), 56, 8, .016)
    c.sweep([vest(i / 56, 1) for i in range(57)], .0085, WINE, 5, 1); c.sweep([vest(i / 56, 0) for i in range(57)], .007, WINE, 5, 1)
    with c.use(both=True, mat="cloth"): c.sweep([on.front(.150, 1.225, .014), on.front(.168, 1.330, .014), on.front(.165, 1.420, .016), V((.160, .010, 1.502)), on.front(.150, 1.420, .014, True), on.front(.135, 1.350, .014, True)], .030, RED, 6, 3, flat=.35, up=(0, 1, .4))
    all_ = Cloth(c)
    for i, z in enumerate((1.180, 1.125, 1.070, 1.015)):      # lacing between two rows of studs
        for m in (1, -1): button(c, all_, .034 * m, z, .0105)
        if i < 3: [seam(c, all_, [(.034 * m, z), (-.034 * m, z - .055)], .0045, PALE, .010, k=2) for m in (1, -1)]
    for m in (1, -1): seam(c, on, [(.088 * m, 1.462), (.120 * m, 1.400), (.095 * m, 1.330), (.030 * m, 1.280)], .011, LINEN, .008, k=5); [button(c, on, x * m, z, .0075, rgb("c8404a")) for x, z in ((.112, 1.425), (.116, 1.385), (.100, 1.345), (.066, 1.308))]
    with c.use(mat="matte", at=Matrix.Translation(all_.front(0, 1.222, .012))):      # a gold lily at the top of the lacing
        for x, z, t, q in ((0, .020, 0, (.012, .008, .026)), (-.020, .012, -38, (.009, .007, .022)), (.020, .012, 38, (.009, .007, .022)), (0, -.016, 0, (.022, .008, .008)), (0, -.040, 0, (.007, .007, .014))):
            with c.use(at=move(x, 0, z) @ turn(y=t)): c.ball(q, GOLD, 8, 5)
    def neck(u, v): q = math.tau * u; r = lerp(.106, .094, v); return (math.sin(q) * r, .014 - math.cos(q) * r, lerp(1.460, 1.548, v))
    c.sheet(neck, 20, 2, LINEN, .012)
    for m in (1, -1):
        def wing(u, v): a = math.radians(m * lerp(10, 180, u)); r = lerp(.098, .140, v); return V((math.sin(a) * r, .016 - math.cos(a) * (r + .016 * (1 - u)), lerp(1.556, 1.490 - .040 * (1 - u) ** 5, v)))
        c.sheet(wing, 12, 2, shade(LINEN, 1.02), .012)
    with c.use(at=move(0, -.172, 1.452), bone="chest"): rose(c, .046)

    l = Part("legs", b, ("under_legs",)); l.mat = "cloth"
    def skirt(u, v): q = math.tau * u; k = v ** .7; fl = 1 + .045 * math.cos(q * 8) * v; return (math.sin(q) * lerp(.170, .335, k) * fl, .008 - math.cos(q) * lerp(.140, .322, k) * fl, lerp(.965, .190, v))
    def under(u, v): q = math.tau * u; fl = 1 + .05 * math.cos(q * 14) * v; return (math.sin(q) * lerp(.15, .305, v) * fl, .008 - math.cos(q) * lerp(.125, .292, v) * fl, lerp(.60, .135, v))
    def pinny(u, v): a = math.radians(lerp(-54, 54, u)); k = v ** .7; fl = 1 + .030 * math.cos(u * math.tau * 3) * v; return (math.sin(a) * lerp(.190, .345, k) * fl, .004 - math.cos(a) * lerp(.162, .345, k) * fl, lerp(.945, .330 + .11 * abs(2 * u - 1) ** 3, v))
    with l.use(bone="gown"):
        l.sheet(skirt, 48, 8, lambda u, v: shade(SKIRT, 1.0 + .14 * math.cos(u * math.tau * 8) * v), .014); l.sweep([V(skirt(i / 48, .875)) for i in range(48)], .013, RED, 5, 1, True); l.sheet(under, 42, 3, LINEN, .010)
        l.sheet(pinny, 18, 7, lambda u, v: shade(LINEN, .97 + .04 * math.cos(u * math.tau * 3) * v), .012); edge = [V(pinny(0, i / 7)) for i in range(7)] + [V(pinny(i / 18, 1)) for i in range(19)] + [V(pinny(1, 1 - i / 7)) for i in range(1, 8)]
        l.sweep(edge, [.010 + .005 * (i % 2) for i in range(len(edge))], shade(LINEN, 1.02), 5, 1)
    with l.use(bone="hips"):
        hold = Cloth(c, l); belt(l, hold, .950, 0, .036, .014, LINEN)
        for m in (1, -1):         # the bow of the apron behind
            p = hold.round(.950, 180, .030)
            l.sweep([p, p + V((.060 * m, .030, .040)), p + V((.115 * m, .025, .010)), p + V((.060 * m, .020, -.025)), p], [.010, .024, .026, .022, .010], LINEN, 6, 3, flat=.5, up=(0, 1, 0)); l.sweep([p, p + V((.035 * m, .035, -.100)), p + V((.060 * m, .060, -.230))], [.012, .024, .028], shade(LINEN, .97), 6, 3, flat=.3, up=(0, 1, 0))
        q = hold.round(.900, 42, .085)
        with l.use(at=Matrix.Translation(q + V((0, 0, -.095))) @ turn(z=-15) @ turn(y=6)): mug(l, WOOD, rgb("5b5f6a"))
    f = Part("feet", b, ("skin_feet",)); shoes(f, rgb("6a3e2a"), rgb("3a241a"))
    with f.use(both=True, mat="leather"): shaft(f, rgb("6a3e2a"))
    return [h, c, l, f]

run("npc", {"astrid": astrid, "mira": mira, "elowen": elowen, "borin": borin, "tilda": tilda})
