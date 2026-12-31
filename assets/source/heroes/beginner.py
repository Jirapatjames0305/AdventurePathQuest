"""The Beginner: the bare hero's linen, a pair of plain shoes and one of three humble weapons.
  Blender -b --factory-startup --python assets/source/heroes/beginner.py [-- club picture.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tailor import *

HIDE, SOLE, CORD, WOOD, PALE = rgb("9a7350"), rgb("5a4030"), rgb("c9b48a"), rgb("a8794c"), rgb("d9b27c")
RUST, IRON, DARK = rgb("b0683c"), rgb("a39a94"), rgb("6f625c")

def shoes(b):
    g = Part("feet", b, ("skin_feet",)); g.mat = "leather"
    rows = ((.098, .118, .018, .050), (.045, .121, .064, .135), (-.005, .122, .066, .140), (-.055, .125, .071, .112), (-.110, .126, .074, .088), (-.150, .127, .073, .070), (-.185, .124, .050, .055), (-.205, .122, .012, .034)); P, C = [], []
    for y, x, w, h in rows:
        for i in range(10): c, q = math.cos(math.tau * i / 10), math.sin(math.tau * i / 10); P.append((x + math.copysign(abs(c) ** .7, c) * (w + .010), y, .016 + max(0, .5 + .5 * math.copysign(abs(q) ** .7, q)) * h)); C.append(shade(HIDE, .80 + .25 * max(0, q)))
    n = len(rows)
    with g.use(both=True):
        with g.use(bone="foot"):
            g.solid(P, [[i * 10 + a, i * 10 + (a + 1) % 10, i * 10 + 10 + (a + 1) % 10, i * 10 + 10 + a] for i in range(n - 1) for a in range(10)] + [list(range(10)), [n * 10 - 10 + a for a in range(10)]], C, 55)
            g.sweep([(.050, -.050, .030), (.090, -.075, .108), (.126, -.085, .122), (.162, -.075, .108), (.200, -.050, .030)], .010, SOLE, 4, 2)
        g.wrap("leg", [(.085, .018), (.13, .020), (.175, .026)], lambda i, j: shade(HIDE, .85 + .2 * i), .014, 11, 60)
        g.trim("leg", [(.150, a, .030) for a in range(0, 360, 36)], .009, CORD, 4, 1, True)
    return g

def grip(g, a, z, r, color, cord):
    n = 4; pr = [(.001, a)]
    for i in range(n): h = lambda q: lerp(a, z, (i + q) / n); pr += [(r * .86, h(.02), shade(color, .75)), (r * 1.06, h(.3), cord), (r * 1.06, h(.75), cord), (r * .86, h(.98), shade(color, .75))]
    with g.use(mat="leather"): g.lathe(pr + [(.001, z)], color, 6, 40)

def club(b):
    """A branch that gets thicker, with cut-off twigs and a cord round its end."""
    g = Part("main", b)
    with g.use(at=g.hand(), bone="hand"):
        grip(g, -.14, .08, .024, SOLE, CORD)
        with g.use(mat="wood"):
            g.sweep([(0, 0, -.16), (0, 0, .08), (-.008, .004, .25), (.010, -.004, .44), (.004, .004, .60), (0, 0, .68)], [.022, .024, .036, .054, .068, .046], [shade(WOOD, .75), WOOD, WOOD, shade(WOOD, 1.15)], 9, 3)
            with g.use(at=move(0, 0, .690)): g.lathe([(.001, -.02), (.046, -.012), (.036, .004), (.001, .006)], PALE, 9)      # where it was sawn off
            for x, y, z, r in ((.052, .012, .42, .020), (-.050, -.026, .54, .024), (.020, .058, .60, .018)): d = V((x, y, 0)).normalized(); g.sweep([V((x, y, z)) - d * .02, V((x, y, z)) + d * .026 + V((0, 0, .012))], [r, r * .7], [WOOD, PALE], 6, 1)
        with g.use(mat="cloth"):
            for i in range(3): g.sweep([(math.cos(math.tau * j / 8) * (.036 + .004 * i), math.sin(math.tau * j / 8) * (.036 + .004 * i), .235 + .020 * i) for j in range(8)], .011, shade(CORD, (1, .82, .95)[i]), 4, 1, True)
    return [g]

def rusty(g, rows, chips):
    """A dull blade with spots of rust and a bite out of its edge."""
    g.blade(rows, DARK, IRON, 14)
    for x, z, r in chips:
        for y in (-1, 1): g.sweep([(x, y * .0085, z - r), (x * .6, y * .0105, z), (x, y * .0085, z + r)], [r * .35, r * .75, r * .30], RUST, 6, 2, flat=.25, up=(0, 1, 0))

def sword(b):
    g = Part("main", b)
    with g.use(at=g.hand(), bone="hand"):
        grip(g, -.15, .085, .0185, SOLE, HIDE)
        with g.use(mat="metal"):
            rusty(g, [(.09, .040, .026), (.30, .039, .025), (.33, .031, .024, -.007), (.36, .038, .024), (.52, .037, .023), (.545, .030, .022, .007), (.57, .036, .022), (.70, .033, .020), (.80, .001, .004, -.012)], ((.012, .20, .040), (-.012, .43, .034), (.008, .63, .040)))
            g.sweep([(-.105, 0, .100), (0, 0, .090), (.105, 0, .094)], [.015, .018, .015], shade(RUST, .85), 6, 2)
            with g.use(at=move(0, 0, -.165)): g.lathe([(.001, -.022), (.022, -.014), (.027, 0), (.018, .014), (.001, .016)], shade(RUST, .85), 8)
    return [g]

def knife(b):
    g = Part("main", b)
    with g.use(at=g.hand(), bone="hand"):
        with g.use(mat="wood"): g.lathe([(.001, -.100), (.022, -.096), (.026, -.070), (.020, -.020), (.022, .040), (.018, .070), (.001, .072)], WOOD, 8, 50, .8)
        with g.use(mat="metal"):
            rusty(g, [(.070, .028, .020), (.20, .034, .019), (.225, .027, .018, -.006), (.25, .033, .018), (.34, .026, .015, -.006), (.41, .001, .004, -.024)], ((.008, .145, .034), (-.008, .29, .030)))
            g.sweep([(-.036, 0, .074), (0, 0, .070), (.036, 0, .074)], [.010, .013, .010], shade(RUST, .85), 6, 2)
    return [g]

run("beginner", {1: lambda b: [shoes(b)], "club": club, "sword": sword, "knife": knife}, {n: ("beginner_" + n, "main") for n in ("club", "sword", "knife")})
