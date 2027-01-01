"""Six more kinds of arms, two rarities each: greatswords, tide staves, storm staves, katars, war hammers and hand crossbows, with their icons.
  Blender -b --factory-startup --python assets/source/heroes/arms.py                                    all models and icons
  Blender -b --factory-startup --python assets/source/heroes/arms.py -- katar_rare [picture.png]        one model, with a picture of the bare hero holding it
  Blender -b --factory-startup --python assets/source/heroes/arms.py -- icons [names] [--out folder]    icons only
Every weapon is drawn upright round the fist at the origin: Z to its point, X across, seen from -Y, as the studio of ../items wants it. Its icon is that
same model, only shorter and stouter (STOUT), so that it fills its square."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "items")]
import tailor, studio
from tailor import *

IRON, STEEL, WHITE, DARK = rgb("8f99a8"), rgb("c3cede"), rgb("f2f7fd"), rgb("4a4f5e")
GOLD, AMBER, BLUE, NAVY = rgb("eca032"), rgb("f26a10"), rgb("2f62d0"), rgb("26387c")
WOOD, BARK, LEATHER, CORD = rgb("a8703f"), rgb("6b442c"), rgb("8a5433"), rgb("d8c090")
DRIFT, PALE, SEA, AQUA, FOAM = rgb("c9b596"), rgb("eadfc8"), rgb("2f7fc4"), rgb("2cc4dc"), rgb("eafaff")
COPPER, BOLT, VIOLET, STORM = rgb("d97f48"), rgb("ffd02e"), rgb("7c48dc"), rgb("37345a")
GREEN, LEAF, STONE = rgb("1f9c72"), rgb("3cd08a"), rgb("a39c94")
FOOT = -.908             # the lower end of a staff

# ---------- pieces ----------
def ring(g, z, r, h, color, sides=8, mat="metal"):
    with g.use(mat=mat): g.lathe([(r * .7, z - h), (r, z - h * .55), (r, z + h * .55), (r * .7, z + h)], color, sides)
def winding(g, z0, z1, r, color, dark, n, sides=7):
    """A grip wound with a thick cord."""
    pr = [(.001, z0)]
    for i in range(n): h = lambda q: lerp(z0, z1, (i + q) / n); pr += [(r * .84, h(.03), dark), (r * 1.1, h(.32), color), (r * 1.1, h(.72), color)]
    with g.use(mat="leather"): g.lathe(pr + [(r * .84, z1, dark), (.001, z1)], color, sides, 50)
def helix(g, z0, z1, r, turns, thick, color, per=7, sides=4, r1=None):
    n = round(turns * per); g.sweep([(math.cos(math.tau * i / per) * q, math.sin(math.tau * i / per) * q, lerp(z0, z1, i / n)) for i in range(n + 1) for q in [lerp(r, r if r1 is None else r1, i / n)]], thick, color, sides, 1)
def stud(g, x, z, y, r, color, mat="metal", both=True):
    """A round head on the front, and on the back."""
    for s in (1, -1) if both else (1,):
        with g.use(at=move(x, -y * s, z) @ turn(x=90 * s), mat=mat): g.ball((r, r, r * .7), color, 8, 3, 0)
def jewel(g, x, z, y, r, color, tall=1.3):
    """A cut stone that looks out at the front and at the back."""
    for s in (1, -1):
        with g.use(at=move(x, -y * s, z) @ Matrix.Diagonal((1, s, tall, 1)) @ turn(x=90), mat="glow"): g.lathe([(r, -.004, shade(color, .75)), (r * .92, r * .35, color), (r * .5, r * .62, shade(color, 1.35))], color, 6, 0)
def forged(g, rows, steel, edge, groove, wide=.24, deep=.45):
    """A blade with ground edges and a hollow down its middle. rows: (height, half width, thickness[, how much is broken out of one edge])."""
    P, F, C = [], [], []; n = 14
    for z, w, t, *nick in rows:
        half = [(w - (nick[0] if nick else 0), 0, edge), (w * .66, .5, steel), (w * wide, .5, steel), (w * wide * .8, .5 * deep, groove), (-w * wide * .8, .5 * deep, groove), (-w * wide, .5, steel), (-w * .66, .5, steel), (-w, 0, edge)]
        for x, y, c in half + [(x, -y, c) for x, y, c in half[-2:0:-1]]: P.append((x, y * t, z)); C.append(c)
    for i in range(len(rows) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    with g.use(mat="metal"): g.solid(P, F + [list(range(n))[::-1], [(len(rows) - 1) * n + j for j in range(n)]], C, 18)
def rays(n, long, short, a0=0.0, a1=360.0):
    """A star's outline."""
    k = n * 2 if a1 - a0 == 360 else n * 2 + 1
    return [(math.sin(a) * r, math.cos(a) * r) for i in range(k) for a in [math.radians(a0 + (a1 - a0) * i / (n * 2))] for r in [long if i % 2 == 0 else short]]
def sides(f): f(1); f(-1)

# ---------- greatswords ----------
def greatsword(g):
    """Iron, as broad as a hand is long, with a leather cuff where the second hand may take it."""
    winding(g, -.30, .075, .026, LEATHER, BARK, 7)
    forged(g, [(.09, .066, .046), (.285, .070, .046), (.30, .100, .046), (.50, .100, .044), (.515, .100, .044, .022), (.545, .100, .044), (.86, .102, .040), (.875, .102, .040, .017), (.90, .102, .040), (1.12, .100, .034), (1.30, .004, .006)], IRON, STEEL, shade(IRON, .66))
    with g.use(mat="metal"):
        g.slab([(-.215, .055), (-.215, .125), (-.17, .115), (.17, .115), (.215, .125), (.215, .055), (.17, .065), (-.17, .065)], .072, shade(IRON, .72), .012)
        with g.use(at=move(0, 0, -.335) @ turn(x=90)): g.lathe([(.001, -.030), (.034, -.030), (.052, -.014), (.052, .014), (.034, .030), (.001, .030)], shade(IRON, .78), 10)
    with g.use(mat="leather"):
        for i in range(4): z = .150 + .034 * i; g.sweep([(x, y, z + (.008 if y < 0 else -.008)) for x, y in ((.070, 0), (.050, .032), (-.050, .032), (-.070, 0), (-.050, -.032), (.050, -.032))], .017, shade(LEATHER, (1, .84)[i % 2]), 5, 1, True)
    for x in (-.15, .15): stud(g, x, .090, .034, .016, STEEL)

def cleaver(g):
    """Dawn Cleaver: the sun comes up over its guard, and the sky is still blue at the root of the blade."""
    winding(g, -.30, .055, .026, NAVY, shade(NAVY, .6), 6); helix(g, -.29, .05, .031, 4, .006, GOLD)
    rows = [(.10, .088, .052), (.32, .096, .050), (.70, .112, .046), (1.00, .132, .040), (1.14, .122, .034), (1.40, .004, .006)]
    forged(g, rows, STEEL, WHITE, shade(STEEL, .84), .20, .6)
    with g.use(mat="metal"):
        # blue enamel between golden lines, ending in flames
        g.slab([(-.062, .10), (.062, .10), (.070, .44), (.046, .55), (.030, .47), (0, .68), (-.030, .47), (-.046, .55), (-.070, .44)], .058, GOLD, .004)
        g.slab([(-.050, .10), (.050, .10), (.057, .43), (.045, .49), (.030, .42), (0, .60), (-.030, .42), (-.045, .49), (-.057, .43)], .068, BLUE, .004)
        # the sun and its rays; the longest are the guard
        g.slab(rays(9, .185, .105, -108, 108) + [(.05, -.05), (-.05, -.05)], .060, GOLD, .008)
        sides(lambda s: g.sweep([(s * .06, 0, .0), (s * .17, 0, -.005), (s * .255, 0, .045), (s * .290, 0, .135)], [.030, .032, .024, .002], [shade(GOLD, .9), GOLD, shade(GOLD, 1.15)], 6, 3))
        with g.use(at=turn(x=90)): g.lathe([(.001, -.050), (.085, -.050), (.100, -.036), (.100, .036), (.085, .050), (.001, .050)], shade(GOLD, .92), 14)
        ring(g, -.305, .036, .016, GOLD)
        with g.use(at=move(0, 0, -.36)): g.slab(rays(8, .066, .042), .046, GOLD, .006)
    jewel(g, 0, 0, .048, .064, AMBER, 1.0); jewel(g, 0, -.36, .020, .028, AMBER, 1.0)

# ---------- tide staves ----------
def drop(g, r, color):
    with g.use(mat="glow"): g.lathe([(.001, -r, shade(color, .7)), (r * .62, -r * .80, shade(color, .8)), (r * .97, -r * .28, color), (r * .95, r * .22, color), (r * .62, r * .88, shade(color, 1.15)), (r * .26, r * 1.55, shade(color, 1.35)), (.001, r * 2.15, WHITE)], color, 10, 60)
def driftwood(g):
    """Two pale roots the sea has twisted together; between their ends hangs a drop that never falls."""
    with g.use(mat="wood"):
        for s, c, r in ((1, DRIFT, .030), (-1, PALE, .024)):
            n = 15; path = [(s * math.cos(i * .95) * .020, s * math.sin(i * .95) * .020, lerp(FOOT if s > 0 else FOOT + .10, .84, i / (n - 1))) for i in range(n)]
            path += [(s * .085, 0, .95), (s * .165, 0, 1.06), (s * .175, 0, 1.19), (s * .115, s * .02, 1.32), (s * .03 + .02, s * .03, 1.40 if s > 0 else 1.34)]
            g.sweep(path, [r * lerp(.8, 1.15, i / (n - 1)) for i in range(n)] + [r * 1.25, r * 1.25, r * 1.05, r * .75, .004], [shade(c, .62), shade(c, .85), c, c, shade(c, 1.06)], 6, 2)
        for x, z, y in ((-.215, 1.235, -.02), (.235, 1.17, .02)): g.sweep([(x * .78, 0, z - .11), (x * .95, y, z - .03), (x * 1.1, y * 2, z + .03)], [.020, .014, .003], DRIFT, 5, 1)
    with g.use(at=move(0, 0, 1.085)): drop(g, .088, AQUA)
    winding(g, -.10, .10, .046, CORD, shade(CORD, .62), 4, 8)
    with g.use(mat="cloth"):
        for i in range(3): ring(g, .80 + .034 * i, .062, .021, shade(CORD, (1, .84, .95)[i]), 8, "cloth")
    # a scallop tied on
    with g.use(at=move(.012, -.066, .845) @ turn(x=-8, y=-10)):
        F = [(math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r) for a, r in zip(range(-75, 76, 15), (.066, .080, .076, .090, .084, .096, .084, .090, .076, .080, .066))]
        g.slab([(-.020, -.030), *F, (.020, -.030)], .026, rgb("f59a86"), .006)
        for a in (-44, -15, 15, 44): q = math.radians(a); g.sweep([(math.sin(q) * .015, -.014, math.cos(q) * .015), (math.sin(q) * .078, -.014, math.cos(q) * .078)], [.004, .009], FOAM, 4, 1)

def tidecaller(g):
    """A wave of silver and blue that breaks over a glowing orb."""
    with g.use(mat="metal"):
        g.sweep([(0, 0, FOOT + .08), (0, 0, -.3), (0, 0, .3), (0, 0, .92)], [.022, .026, .026, .024], [NAVY, SEA, SEA, rgb("6fb4e8")], 8, 1)
        g.lathe([(.004, FOOT), (.030, FOOT + .05), (.038, FOOT + .11), (.024, FOOT + .15)], STEEL, 8)
        helix(g, .22, .80, .030, 3, .010, STEEL, 7, 4)
        for z in (-.13, .13, .84): ring(g, z, .042, .022, STEEL)
    winding(g, -.11, .11, .031, NAVY, shade(NAVY, .6), 4, 8)
    O = V((.035, 0, 1.150))
    with g.use(mat="metal"):
        def spiral(a, r): q = math.radians(a); return (O.x - math.sin(q) * r, 0, O.z - math.cos(q) * r)
        big = [(0, 0, .84), (-.03, 0, .93), spiral(48, .225), spiral(84, .255), spiral(122, .270), spiral(158, .270), spiral(194, .255), spiral(226, .235), spiral(250, .190), spiral(262, .135)]
        g.sweep(big, [.030, .066, .100, .104, .094, .080, .066, .048, .026, .002], [NAVY, SEA, SEA, SEA, rgb("4fa8e6"), rgb("a8e0fa"), WHITE], 8, 2, flat=.62, up=(0, 1, 0))
        # silver runs along its back, lighter water up its side, and its crest breaks into foam
        g.sweep([spiral(a, r) for a, r in ((20, .250), (48, .325), (84, .360), (122, .362), (158, .346), (180, .325))], [.006, .020, .024, .024, .020, .003], STEEL, 5, 2)
        for y in (-1, 1): g.sweep([V(spiral(a, r)) + V((0, y * d, 0)) for a, r, d in ((38, .215, .050), (70, .250, .064), (108, .275, .062), (146, .280, .052), (184, .262, .042))], [.003, .012, .015, .013, .003], rgb("a8e0fa"), 5, 2)
        for a, r, l, w in ((160, .320, .100, .034), (188, .305, .120, .036), (214, .280, .125, .034), (238, .240, .110, .028)):
            p, q = V(spiral(a, r - .03)), V(spiral(a + 26, r + l * .62)); g.sweep([p, (p + q) / 2 + (p - O).normalized() * .020, q], [w, w * .72, .002], [rgb("a8e0fa"), FOAM, WHITE], 6, 2)
        g.sweep([(.0, 0, .87), (.080, 0, .915), (.160, 0, .950), (.245, 0, .960), (.300, 0, 1.030)], [.030, .050, .044, .028, .002], [SEA, rgb("4fa8e6"), WHITE], 7, 2, flat=.7, up=(0, 1, 0))
    with g.use(at=move(*O), mat="glow"): g.ball(.112, lambda h: blend(rgb("1496c8"), rgb("7ff4f4"), h * .5 + .5), 14, 8)
    with g.use(at=move(O.x, 0, O.z) @ turn(x=12, y=24), mat="metal"): g.lathe([(.122, -.008), (.136, 0), (.122, .008), (.122, -.008)], WHITE, 18)

# ---------- storm staves ----------
def copper(g):
    """An ash rod with a coil of copper and a fork that catches sparks."""
    with g.use(mat="wood"): g.sweep([(0, 0, FOOT + .04), (.004, 0, -.45), (0, 0, 0), (0, .003, .45), (0, 0, .98)], [.026, .029, .026, .030, .030], [shade(WOOD, .65), shade(WOOD, .9), WOOD, WOOD, shade(WOOD, 1.1)], 8, 2)
    with g.use(mat="metal"):
        g.lathe([(.018, FOOT), (.034, FOOT + .02), (.036, FOOT + .10), (.027, FOOT + .11)], shade(COPPER, .8), 8)
        helix(g, .52, .88, .043, 6, .0165, [shade(COPPER, .85), COPPER, shade(COPPER, 1.15)], 8, 5)
        for z in (.49, .92): ring(g, z, .052, .024, shade(COPPER, .85))
        sides(lambda s: g.sweep([(0, 0, .97), (s * .070, 0, .985), (s * .118, 0, 1.06), (s * .118, 0, 1.17), (s * .100, 0, 1.28)], [.026, .026, .023, .020, .017], [COPPER, COPPER, shade(COPPER, 1.15)], 7, 2))
        for s in (1, -1):
            with g.use(at=move(s * .098, 0, 1.305)): g.ball(.036, shade(COPPER, 1.1), 9, 5)
        g.lathe([(.030, .955), (.046, .975), (.030, 1.03), (.014, 1.035)], COPPER, 8)
    with g.use(at=move(0, 0, 1.115), mat="glow"): g.gem(.062, .145, BOLT, 6, .60)
    winding(g, -.11, .11, .032, LEATHER, BARK, 5, 8)
    with g.use(mat="metal"): g.sweep([(.040, 0, .50), (.075, -.02, .43), (.055, -.03, .35), (.080, -.02, .28)], [.010, .009, .009, .006], COPPER, 4, 2)      # the wire's loose end

def zigzag(points, w0, w1):
    """The outline of a flash of lightning: wide at its root, a point at the end."""
    L, R = [], []; n = len(points)
    for i, (x, z) in enumerate(points[:-1]):
        a, b = points[max(i - 1, 0)], points[i + 1]; d = V((b[0] - a[0], b[1] - a[1])).normalized(); w = lerp(w0, w1, i / (n - 1)); L.append((x - d.y * w, z + d.x * w)); R.append((x + d.y * w, z - d.x * w))
    return L + [points[-1]] + R[::-1]
def thunderhead(g):
    """Two flashes leap from a black rod, with the heart of the storm between them."""
    with g.use(mat="metal"):
        g.sweep([(0, 0, FOOT + .10), (0, 0, -.3), (0, 0, .4), (0, 0, .90)], [.022, .026, .026, .030], [shade(STORM, .8), STORM, STORM, shade(STORM, 1.25)], 6, 1, smooth=20)
        g.lathe([(.002, FOOT), (.030, FOOT + .07), (.036, FOOT + .12), (.024, FOOT + .15)], GOLD, 6, 20)
        for z in (-.13, .13, .42, .66): ring(g, z, .042, .020, GOLD, 6)
        g.lathe([(.028, .84), (.058, .88), (.044, .92), (.088, .985), (.066, 1.02), (.020, 1.03)], STORM, 8, 20); ring(g, .895, .060, .014, GOLD)
        for s in (1, -1):
            pts = [(s * .020, .950), (s * .185, 1.050), (s * .125, 1.160), (s * .265, 1.240), (s * .205, 1.350), (s * .300, 1.530)]
            g.slab(zigzag(pts, .078, .056), .056, VIOLET, .010)
            g.slab(zigzag([(x, z) for x, z in pts[:-1]] + [(pts[-1][0] * .97, pts[-1][1] - .075)], .042, .028), .078, BOLT, .006)
            g.slab(zigzag([(s * .170, 1.030), (s * .262, 1.050), (s * .250, 1.110), (s * .365, 1.150)], .042, .026), .044, VIOLET, .008)
    with g.use(at=move(0, 0, 1.165), mat="glow"): g.gem(.088, .270, rgb("ffe45a"), 6, .58)
    with g.use(mat="glow"): helix(g, .18, .64, .030, 2.5, .009, VIOLET, 6, 4)
    winding(g, -.11, .11, .031, VIOLET, shade(VIOLET, .55), 4, 8)

# ---------- katars: the fist is round the bar, the blade goes on where the arm ends ----------
def katar(g):
    with g.use(at=turn(y=90)): winding(g, -.072, .072, .022, LEATHER, BARK, 4, 6)
    with g.use(mat="metal"):
        sides(lambda s: g.sweep([(s * .076, 0, -.185), (s * .080, 0, -.06), (s * .080, 0, .06), (s * .066, 0, .135)], [.016, .019, .020, .022], shade(IRON, .74), 5, 1))
        g.slab([(-.098, .100), (.098, .100), (.086, .165), (-.086, .165)], .058, shade(IRON, .74), .010)
    forged(g, [(.15, .084, .038), (.26, .074, .036), (.275, .072, .036, .016), (.30, .070, .036), (.42, .054, .030), (.56, .002, .004)], IRON, STEEL, shade(IRON, .64), .26)
    for x in (-.055, .055): stud(g, x, .132, .027, .014, STEEL)
def viper(g):
    """Viper Claws: a fang between two fangs."""
    with g.use(at=turn(y=90)): winding(g, -.078, .078, .022, GREEN, shade(GREEN, .5), 4, 6)
    with g.use(mat="metal"):
        sides(lambda s: g.sweep([(s * .096, 0, -.215), (s * .078, 0, -.13), (s * .084, 0, 0), (s * .078, 0, .12)], [.003, .020, .021, .026], [GOLD, STEEL, STEEL], 6, 2))
        g.slab([(-.105, .090), (-.060, .070), (.060, .070), (.105, .090), (.098, .165), (.040, .205), (-.040, .205), (-.098, .165)], .066, GREEN, .012)
        g.slab([(-.112, .096), (.112, .096), (.108, .120), (-.108, .120)], .074, GOLD, .006)
        sides(lambda s: g.sweep([(s * .085, 0, .125), (s * .165, 0, .165), (s * .205, 0, .265), (s * .180, 0, .400)], [.032, .030, .022, .001], [GREEN, STEEL, WHITE], 6, 3, flat=.62, up=(0, 1, 0)))
    forged(g, [(.17, .060, .040), (.25, .062, .040), (.36, .080, .040), (.44, .074, .036), (.68, .002, .004)], STEEL, WHITE, GREEN, .30)
    jewel(g, 0, .150, .034, .030, LEAF, 1.25)

# ---------- hammers: the head strikes along X ----------
def maul(g):
    """A boulder from the quarry, held by iron that was meant for barrels."""
    with g.use(mat="wood"): g.sweep([(0, 0, -.46), (.006, 0, -.1), (0, 0, .30), (0, 0, .95)], [.032, .028, .030, .034], [shade(WOOD, .75), WOOD, WOOD], 8, 1)
    winding(g, -.36, .10, .034, LEATHER, BARK, 7); ring(g, -.45, .042, .028, shade(IRON, .8))
    H = .76
    with g.use(at=move(0, 0, H) @ turn(y=90) @ turn(z=22.5), mat="matte"):
        k = math.cos; P, F, C = [], [], []; rows = ((-.262, .118), (-.235, .150), (-.09, .160), (.09, .160), (.235, .150), (.262, .118)); n = 8
        for i, (z, r) in enumerate(rows):
            for j in range(n): q = math.tau * (j + .5) / n; w = r * (1 + .05 * math.sin(i * 2.7 + j * 4.1)); P.append((math.cos(q) * w, math.sin(q) * w, z + .010 * math.sin(i * 5 + j * 2.3))); C.append(shade(STONE, 1 + .10 * math.sin(i * 3.1 + j * 1.9)))
        for i in range(len(rows) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
        g.solid(P, F + [list(range(n))[::-1], [(len(rows) - 1) * n + j for j in range(n)]], C, 0)
    with g.use(mat="metal"):
        for x in (-.135, .135):
            with g.use(at=move(x, 0, H) @ turn(y=90) @ turn(z=22.5)): g.lathe([(.145, -.030), (.178, -.030), (.178, .030), (.145, .030), (.145, -.030)], shade(IRON, .78), 8, 20)
            for z in (-.09, .09): stud(g, x, H + z * .55, .164, .017, STEEL)
        with g.use(at=move(0, 0, H + .158)): g.box((.30, .085, .024), shade(IRON, .70), .006)
        ring(g, H - .175, .058, .036, shade(IRON, .78)); ring(g, H + .185, .044, .020, shade(IRON, .78))
def breaker(g):
    """Mountain Breaker: two steel peaks set in gold, and the fire of the mountain in the rune between them."""
    with g.use(mat="metal"):
        g.sweep([(0, 0, -.46), (0, 0, 0), (0, 0, .62)], [.028, .029, .034], [shade(STORM, .7), STORM, STORM], 8, 1, smooth=20)
        g.lathe([(.002, -.56), (.046, -.505), (.046, -.475), (.026, -.445)], GOLD, 6, 10)
        for z in (.125, .36): ring(g, z, .046, .022, GOLD)
    winding(g, -.40, .10, .034, rgb("a03a2a"), rgb("5c2018"), 7)
    H = .80
    with g.use(at=move(0, 0, H), mat="metal"):
        with g.use(at=turn(y=90) @ turn(z=22.5)):
            g.lathe([(.120, -.150), (.158, -.110), (.158, .110), (.120, .150)], shade(STORM, 1.1), 8, 0)
            for s in (1, -1): g.lathe([(r, z * s, c) for r, z, c in ((.110, .110, STEEL), (.150, .150, STEEL), (.208, .285, STEEL), (.208, .318, WHITE), (.150, .352, WHITE))], STEEL, 8, 0); g.lathe([(r, z * s) for r, z in ((.150, .118), (.184, .125), (.190, .158), (.160, .168), (.150, .118))], GOLD, 8, 10); g.lathe([(r, z * s) for r, z in ((.190, .272), (.222, .276), (.222, .302), (.190, .306), (.190, .272))], GOLD, 8, 10)
        g.slab([(-.085, .10), (.085, .10), (.058, .185), (.0, .275), (-.058, .185)], .110, GOLD, .012); ring(g, -.185, .070, .040, GOLD)
        # the rune lies on a dark plate in a golden frame
        g.slab([(-.098, 0), (-.060, -.125), (.060, -.125), (.098, 0), (.060, .125), (-.060, .125)], .325, GOLD, .008); g.slab([(-.080, 0), (-.050, -.105), (.050, -.105), (.080, 0), (.050, .105), (-.050, .105)], .340, rgb("33304a"), .004)
        with g.use(mat="glow"):
            g.slab([(-.058, -.030), (0, .078), (.058, -.030), (.034, -.030), (0, .034), (-.034, -.030)], .358, AMBER, 0)      # a peak, and the root under it
            g.slab([(-.010, -.085), (.010, -.085), (.010, .004), (0, .020), (-.010, .004)], .358, AMBER, 0); g.slab([(-.046, -.072), (.046, -.072), (.034, -.050), (-.034, -.050)], .356, AMBER, 0)

# ---------- hand crossbows: seen from above; +Y is down, the fist is round the stock at z = -.03 ----------
def bolt(g, y, z0, z1, wood, vane, tip, glow=False):
    with g.use(mat="wood"): g.sweep([(0, y, z0), (0, y, z1)], .009, wood, 5, 1)
    with g.use(at=move(0, y, z1 - .01), mat="glow" if glow else "metal"): g.lathe([(.008, 0), (.024, .010), (.001, .078)], tip, 4, 0)
    for s in (1, -1):
        with g.use(at=move(0, y - .004, 0), mat="cloth"): g.slab([(s * .006, z0 + .006), (s * .034, z0 - .014), (s * .034, z0 + .042), (s * .006, z0 + .075)], .006, vane, 0)
def crossbow(g):
    with g.use(mat="wood"):
        g.sweep([(0, -.085, -.100), (0, -.03, -.115), (0, .030, -.140), (0, .062, -.155)], [.024, .024, .026, .031], [WOOD, BARK, BARK], 7, 1)
        with g.use(at=move(0, -.090, 0)): g.slab([(-.034, -.155), (.034, -.155), (.027, -.06), (.036, .06), (.036, .285), (.020, .315), (-.020, .315), (-.036, .285), (-.036, .06), (-.027, -.06)], .054, WOOD, .010)
        sides(lambda s: g.sweep([(s * .02, -.092, .262), (s * .11, -.092, .255), (s * .195, -.092, .205), (s * .245, -.092, .130)], [.027, .025, .020, .014], [shade(BARK, 1.15), BARK, shade(BARK, 1.2)], 6, 2))
    with g.use(mat="metal"):
        with g.use(at=move(0, -.092, .258)): g.box((.100, .078, .044), shade(IRON, .78), .008)
        for s in (1, -1):
            with g.use(at=move(s * .243, -.092, .135) @ turn(y=s * 32)): ring(g, 0, .024, .016, IRON, 6)
        with g.use(at=move(0, -.122, .040)): g.box((.040, .022, .040), IRON, .006)
        g.sweep([(0, -.065, .070), (0, -.030, .078), (0, .002, .052)], [.009, .008, .006], IRON, 4, 2)      # the trigger
    with g.use(mat="cloth"): sides(lambda s: g.sweep([(s * .243, -.092, .130), (0, -.118, .052)], .0055, PALE, 4, 1))
    with g.use(mat="leather"):
        for i in range(2):
            with g.use(at=move(0, -.090, -.055 + .030 * i)): g.box((.066, .066, .024), shade(LEATHER, (1, .82)[i]), .008)
    bolt(g, -.128, .065, .345, CORD, rgb("c8483c"), STEEL)
def talons(g):
    """Hawk's Talons: a golden hawk that stoops with its wings half shut."""
    with g.use(mat="leather"): g.sweep([(0, -.085, -.100), (0, -.03, -.115), (0, .030, -.140), (0, .055, -.152)], [.024, .024, .026, .028], shade(GREEN, .55), 7, 1)
    with g.use(mat="metal"):
        with g.use(at=move(0, .064, -.156) @ turn(x=-70)): g.lathe([(.022, -.014), (.034, -.006), (.030, .010), (.001, .020)], GOLD, 7)
        with g.use(at=move(0, -.090, 0)):
            g.slab([(-.016, -.215), (.016, -.215), (.042, -.140), (.026, -.06), (.036, .06), (.040, .25), (-.040, .25), (-.036, .06), (-.026, -.06), (-.042, -.140)], .050, GREEN, .010)
            g.slab([(-.014, -.16), (.014, -.16), (.016, .24), (-.016, .24)], .062, GOLD, .004)
    for s in (1, -1):
        # the arm of the bow, and three layers of feathers behind it
        with g.use(mat="metal"):
            g.sweep([(s * .02, -.092, .245), (s * .10, -.092, .290), (s * .205, -.092, .275), (s * .285, -.092, .185), (s * .310, -.092, .070)], [.030, .032, .027, .019, .002], [GOLD, GOLD, shade(GOLD, 1.15)], 6, 2)
            for i, (x, z, l, a, w) in enumerate(((.245, .215, .235, 168, .030), (.190, .255, .225, 176, .032), (.135, .270, .190, 184, .032), (.085, .265, .140, 192, .030))):
                with g.use(at=move(s * x, -.088 + .006 * i, z) @ turn(y=s * a)): g.slab([(-w * .7, 0), (w * .7, 0), (w, l * .55), (w * .55, l * .86), (0, l), (-w * .8, l * .60)], .018, (GREEN, LEAF, GREEN, LEAF)[i], .004, dome=.003)
    with g.use(at=move(0, -.095, .285), mat="metal"):      # the hawk's head
        g.ball((.046, .040, .056), GOLD, 9, 5); g.sweep([(0, -.006, .030), (0, -.008, .074), (0, .014, .108)], [.030, .022, .002], [shade(GOLD, .85), shade(GOLD, .7)], 6, 2)
    for s in (1, -1):
        with g.use(at=move(s * .027, -.122, .305), mat="glow"): g.ball(.012, LEAF, 6, 3)
    with g.use(mat="metal"):
        with g.use(at=move(0, -.124, .010)): g.box((.040, .022, .036), GOLD, .006)
        g.sweep([(0, -.065, .070), (0, -.030, .078), (0, .002, .052)], [.009, .008, .006], GOLD, 4, 2)
    with g.use(mat="cloth"): sides(lambda s: g.sweep([(s * .300, -.092, .105), (0, -.120, .020)], .0055, FOAM, 4, 1))
    bolt(g, -.145, .030, .360, PALE, LEAF, LEAF, True)

# ---------- how each is held ----------
def sword(g, side): return g.hand(side) @ turn(y=-23) @ turn(z=-50)      # raised a little, or its point would be in the ground; so broad a blade has to show its flat to who looks from above
def staff(g, side): return g.hand(side) @ turn(x=4.0, y=-4.4)                 # as the mage's: its foot stays away from the boot
def hammer(g, side): return g.hand(side) @ turn(y=-26) @ turn(x=20) @ turn(z=-45) @ move(0, 0, -.14)      # as the barbarian's axes, but raised a little and taken nearer to the head
BIG = {"greatsword": 1.28, "katar": 1.25, "hammer": 1.10, "crossbow": 1.25}      # larger than drawn: they have to be told apart from far above
def ahead(x, y, z): return Matrix((x, y, z)).transposed().to_4x4()
def fist(g, side): out = V((0, -1 if side == "right" else 1, 0)); up = V((0, 0, 1)); return g.hand(side) @ ahead(up, out.cross(up), out)
def pistol(g, side):
    """The fist is round the stock. In the clip of the shot its front points ahead, not the arm."""
    top = V((0, 1 if side == "right" else -1, 0)); way = V((0, 0, 1)); return g.hand(side) @ turn(x=10 if side == "right" else -10) @ ahead(way.cross(top), -top, way) @ move(0, .090, .030)
# id -> (drawing, how it is held, one in each fist)
ARMS = {"greatsword_common": (greatsword, sword, False), "greatsword_rare": (cleaver, sword, False),
        "tidestaff_common": (driftwood, staff, False), "tidestaff_rare": (tidecaller, staff, False),
        "stormstaff_common": (copper, staff, False), "stormstaff_rare": (thunderhead, staff, False),
        "katar_common": (katar, fist, True), "katar_rare": (viper, fist, True),
        "hammer_common": (maul, hammer, False), "hammer_rare": (breaker, hammer, False),
        "crossbow_common": (crossbow, pistol, True), "crossbow_rare": (talons, pistol, True)}
def held(name):
    draw, way, pair = ARMS[name]
    def parts(b):
        out = []
        for slot, side in (("main", "right"), ("off", "left"))[:1 + pair]:
            g = Part(slot, b)
            with g.use(at=way(g, side) @ Matrix.Scale(BIG.get(name.split("_")[0], 1), 4)): draw(g)
            out.append(g)
        return out
    return parts

# ---------- icons ----------
# kind -> rows of (height on the model, height on the icon, how much wider there)
STOUT = {"greatsword": ((-.41, -.40, 1.9), (.0, 0, 1.9), (.10, .10, 1.45), (.60, .42, 1.45), (1.40, .95, 1.45)),
         "tidestaff": ((-.95, -.30, 1.7), (-.10, -.13, 1.7), (.10, .07, 1.7), (.78, .30, 1.7), (.95, .46, 1.1), (1.6, 1.11, 1.0)),
         "stormstaff": ((-.95, -.30, 1.7), (-.10, -.13, 1.7), (.10, .07, 1.7), (.50, .17, 1.6), (.90, .42, 1.3), (1.0, .50, 1.05), (1.6, 1.10, 1.0)),
         "katar": ((-1, -1, 1.1), (1, 1, 1.1)), "crossbow": ((-1, -1, 1), (1, 1, 1)),
         "hammer": ((-.56, -.26, 1.6), (.10, .17, 1.6), (.50, .44, 1.5), (.60, .52, 1.0), (1.2, 1.12, 1.0))}
class Fine(Part):
    """For the icons: whatever is round gets twice as many sides."""
    def sweep(s, path, r, color, sides=8, k=4, closed=False, flat=1.0, up=(0, 0, 1), smooth=50, ends=True): Part.sweep(s, path, r, color, sides * 2 if smooth > 30 else sides, max(k, 3) if len(path) < 20 and k > 1 else k, closed, flat, up, smooth, ends)
    def lathe(s, profile, color, sides=16, smooth=35, squash=1.0, lobes=0.0): Part.lathe(s, profile, color, sides * 2 if smooth > 30 else sides, smooth, squash, lobes)
    def ball(s, r, color, sides=14, rings=9, cut=-1.0, smooth=60): Part.ball(s, r, color, sides * 2, rings * 2, cut, smooth)
def lacquer(name):
    """A surface of tailor.py as the studio paints it."""
    rough, metal, coat, light = {"metal": (.34, .30, .2, 0), "glow": (.15, 0, .6, .30), "wood": (.50, 0, .1, 0), "leather": (.45, 0, .2, 0), "cloth": (.7, 0, 0, 0), "matte": (.75, 0, 0, 0)}[name]
    m = studio.mat("icon_" + name, (1, 1, 1), rough, metal, light, coat); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    a, g = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeGamma"); a.layer_name = "Col"; g.inputs[1].default_value = 2.2; t.links.new(a.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], b.inputs["Base Color"])
    if light: t.links.new(g.outputs[0], b.inputs["Emission Color"])
    return m
def icon(name):
    studio.reset(); draw, _, pair = ARMS[name]; rows = np.array(STOUT[name.split("_")[0]]); big, tailor.HEAD = tailor.HEAD, 1      # as drawn, not as worn
    g = Fine("main"); draw(g); o = make(g, None, .78); tailor.HEAD = big
    for v in o.data.vertices: k = np.interp(v.co.z, rows[:, 0], rows[:, 2]); v.co = (v.co.x * k, v.co.y * k, np.interp(v.co.z, rows[:, 0], rows[:, 1]))
    for i, m in enumerate(o.data.materials): o.data.materials[i] = lacquer(m.name)
    m = o.modifiers.new("b", "BEVEL"); m.width = .004; m.segments = 2; m.limit_method = "ANGLE"; m.angle_limit = math.radians(30)
    if pair:       # the other one lies behind, turned away
        q = o.copy(); bpy.context.collection.objects.link(q); q.matrix_world = PAIR[name.split("_")[0]]
    studio.shoot(name, 42)
PAIR = {"katar": move(-.20, .20, .16) @ turn(y=-84), "crossbow": move(-.20, .24, .12) @ turn(y=-84)}

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "icons" not in args: run("arms", {n: held(n) for n in ARMS}, {n: (n, "main", "off") for n in ARMS})
if not args or "icons" in args:
    for n in [n for n in studio.ARGS if n in ARMS] or ARMS: icon(n)
