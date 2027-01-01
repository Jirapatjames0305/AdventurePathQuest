"""Builds what the monsters of Saltmere Coast drop, with the tools of make_models.py.

Run from the project folder:
  Blender --background --factory-startup --python assets/source/make_coast_drops.py -- [names] [--out folder]

-> assets/props/drops/*.glb, about 0.5 m, standing on the ground, front toward -Y
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[:1] + ["--"]   # make_models.py builds nothing of its own
from make_models import ROOT, Vector, ball, bmesh, export, join, mat, obj, outline, reset, rock, tube
OUT = ROOT + "/assets/props/drops"
if "--out" in ARGS:
    at = ARGS.index("--out")
    OUT = ARGS[at + 1]
    del ARGS[at:at + 2]
PI, TAU = math.pi, math.tau


def bent(points, radii, material, seg=8, smooth=False, fine=1):
    """A tube along `points` like the one in make_models.py, but it never twists.
    fine: rounds the path off with this many steps from point to point."""
    pts, rad = [Vector(p) for p in points], list(radii)
    if fine > 1:
        spots = [(i, k / fine) for i in range(len(pts) - 1) for k in range(fine)] + [(len(pts) - 2, 1)]
        def curve(row, i, f):
            a, b, c, d = (row[min(max(k, 0), len(row) - 1)] for k in (i - 1, i, i + 1, i + 2))
            return (b * 2 + (c - a) * f + (a * 2 - b * 5 + c * 4 - d) * f * f + (b * 3 - a - c * 3 + d) * f ** 3) * .5
        pts, rad = [curve(pts, i, f) for i, f in spots], [max(curve(rad, i, f), .001) for i, f in spots]
    bm = bmesh.new()
    rows, side = [], Vector((.31, -.9, .3))
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = (side - d * side.dot(d)).normalized()
        up = d.cross(side)
        rows.append([bm.verts.new(p + (side * math.cos(a * TAU / seg) + up * math.sin(a * TAU / seg)) * rad[i]) for a in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    return obj("bent", bm, material, smooth)


def ring(at, r, thick, material, n=18, seg=6, up=(0, 0, 1)):
    """A closed ring; up: the axis it lies round (Z or Y)."""
    flat = [(math.cos(a * TAU / n) * r, math.sin(a * TAU / n) * r) for a in range(n + 1)]
    return bent([(at[0] + x, at[1] + (y if up[2] else 0), at[2] + (0 if up[2] else y)) for x, y in flat], [thick] * (n + 1), material, seg, True)


def lathe(profile, material, seg=20, lean=0.0):
    """Turned round Z: [(radius, height)]; lean: how far the top hangs over to the side."""
    bm = bmesh.new()
    high = profile[-1][1]
    rows = [[bm.verts.new((math.cos(i * TAU / seg) * r + lean * (z / high) ** 3, math.sin(i * TAU / seg) * r, z)) for i in range(seg)] for r, z in profile]
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    return obj("lathe", bm, material, True)


def fan(r, material, tilt, at, thick=.03, ribs=7, bulge=.28):
    """A scallop shell, hinge at `at`, hollow side up/front; tilt: leaning back, radians."""
    bm = bmesh.new()
    n, m = ribs * 4, 6
    def place(i, j, off):
        a = (i / n - .5) * PI * 1.25
        k = .5 + .5 * math.cos((i / n - .5) * TAU * ribs)
        q = j / m
        l = r * (.12 + .88 * q) * (.94 + .06 * k)
        y = bulge * r * math.sin(PI * min(q * .8 + .1, 1)) + .05 * r * k * q + off
        x, z = math.sin(a) * l, math.cos(a) * l + .1 * r
        return (at[0] + x, at[1] + y * math.cos(tilt) + z * math.sin(tilt), at[2] + z * math.cos(tilt) - y * math.sin(tilt))
    sides = [[[bm.verts.new(place(i, j, off)) for i in range(n + 1)] for j in range(m + 1)] for off in (0, thick)]
    for s in sides:
        for j in range(m):
            for i in range(n):
                bm.faces.new((s[j][i], s[j][i + 1], s[j + 1][i + 1], s[j + 1][i]))
    edge = [(0, i) for i in range(n + 1)] + [(j, n) for j in range(1, m + 1)] + [(m, i) for i in range(n - 1, -1, -1)] + [(j, 0) for j in range(m - 1, 0, -1)]
    for (a, b), (c, d) in zip(edge, edge[1:] + edge[:1]):
        bm.faces.new((sides[0][a][b], sides[0][c][d], sides[1][c][d], sides[1][a][b]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("fan", bm, material, True)


def crab_claw():
    s, d, c = mat("Shell", (.85, .1, .03), .35), mat("ShellLight", (1, .36, .12), .4), mat("Cream", (.95, .8, .58), .6)
    out = [ball((-.03, 0, .21), (.16, .11, .15), s), ball((-.12, 0, .11), (.09, .08, .08), s), tube((-.18, 0, .06), .07, .09, .1, c, (0, .9, 0), 12, True),
           bent([(-.06, 0, .26), (-.04, 0, .39), (.05, 0, .49), (.17, 0, .5)], [.1, .095, .065, .02], s, 12, True, 3), bent([(.02, 0, .16), (.14, 0, .18), (.21, 0, .27), (.2, 0, .39)], [.08, .075, .055, .015], s, 12, True, 3),
           bent([(.15, 0, .502), (.24, 0, .485)], [.03, .002], c, 8, True), bent([(.204, 0, .37), (.185, 0, .46)], [.026, .002], c, 8, True)]
    for x, z, t in ((.06, .4, 2.5), (.11, .43, 2.7), (.09, .27, -.6), (.13, .32, -.9)):
        out.append(tube((x, 0, z), .026, .002, .06, c, (0, t, 0), 6))
    for x, z, r in ((-.09, .27, .026), (-.02, .2, .03), (-.1, .17, .022), (-.05, .37, .026), (.02, .44, .02)):
        out.append(ball((x, -.1 if z < .3 else -.085, z), (r, r * .7, r), d, seg=8))
    return out


def jelly_drop():
    j, w = mat("Jelly", (1, .16, .5), .1, .16), mat("Shine", (1, .86, .95), .2, .6)
    out = [lathe([(.14, 0), (.2, .045), (.22, .12), (.21, .21), (.17, .3), (.115, .38), (.065, .445), (.03, .49), (.006, .52)], j, 20, .07),
           lathe([(.27, 0), (.28, .012), (.25, .03), (.17, .045)], j, 20)]
    for i in range(4):   # the four rings of a moon jelly
        a = PI / 4 + i * PI / 2
        x, z = math.cos(a) * .068, .15 + math.sin(a) * .068
        out.append(ring((x, -.21 + .1 * abs(z - .13), z), .036, .0075, w, 12, 5, (0, 1, 0)))
    return out + [ball((-.12, -.135, .28), (.02, .014, .04), w, (0, .35, 0), 8), ball((.27, -.06, .27), .038, j, seg=10), ball((-.27, -.03, .34), .028, j, seg=10)]


def sea_feather():
    """Stuck in the ground, leaning over."""
    w, b, d, q = mat("White", (.85, .93, 1), .7), mat("Blue", (.12, .45, .95), .6), mat("Deep", (.04, .16, .6), .6), mat("Quill", (.98, .86, .62), .5)
    spine = lambda t: (-.16 + .3 * t ** 1.4, .53 * t)
    def side(t):
        x, z = spine(t)
        u, v = spine(t + .01)
        l = math.hypot(u - x, v - z)
        return (v - z) / l, -(u - x) / l
    def vane(t0, t1, m, notch):
        n = 8
        wide = lambda t: .135 * math.sin(PI * min(max((t - .13) / .92, 0), 1) ** .7) ** .8 + .002
        pts = []
        for s in (1, -1):
            row = []
            for i in range(n + 1):
                t = t0 + (t1 - t0) * i / n
                k = wide(t) * (.45 if s * notch == i else 1)
                x, z = spine(min(t + (.05 if t1 < 1 or i < n else 0), 1.0))
                a, c = side(min(t, .98))
                row.append((x + a * k * s, z + c * k * s))
            pts += row if s > 0 else row[::-1]
        return outline(pts, .022, m, 0)
    out = [vane(.17, .5, w, 5), vane(.5, .8, b, -4), vane(.8, 1.0, d, 99)]
    out.append(bent([(spine(t / 8)[0], 0, spine(t / 8)[1]) for t in range(9)], [.02, .019, .018, .017, .016, .014, .012, .009, .002], q, 8, True))
    for s, z, l in ((1, .1, .1), (-1, .1, .1), (1, .07, .07), (-1, .07, .075)):   # down
        x = spine(z / .53)[0]
        out.append(bent([(x, 0, z), (x + s * l * .7, -.02, z + .02), (x + s * l, -.02, z + .07)], [.018, .016, .002], w, 6, True))
    return out


def coral_branch():
    c, l, t = mat("Coral", (.95, .16, .28), .6), mat("CoralLight", (1, .5, .5), .6), mat("Tips", (1, .87, .8), .6)
    s = mat("Stone", (.2, .25, .4), .9)
    out = [rock((0, 0, .04), (.15, .13, .06), s, seed=2, detail=1), rock((.13, -.05, .03), (.08, .07, .045), s, seed=4, detail=1)]
    for pts, r0, r1, m in (([(0, 0, .02), (0, -.01, .16), (.03, -.01, .3), (.01, -.01, .48)], .07, .032, c), ([(0, 0, .13), (-.12, -.02, .21), (-.16, -.01, .38)], .052, .03, c),
                           ([(.01, 0, .17), (.14, 0, .23), (.19, .01, .37)], .05, .03, c), ([(-.12, -.02, .22), (-.23, -.03, .26), (-.26, -.03, .34)], .034, .024, l),
                           ([(.15, 0, .25), (.25, -.02, .27), (.28, -.02, .34)], .034, .024, l), ([(.03, -.01, .28), (.09, -.06, .34), (.1, -.06, .42)], .032, .023, l), ([(0, 0, .1), (.07, -.1, .14), (.1, -.12, .21)], .036, .025, l)):
        n = len(pts) - 1
        out += [bent(pts, [r0 + (r1 - r0) * i / n for i in range(n + 1)], m, 9, True, 3), ball(pts[-1], r1 * 1.25, t, seg=10)]
    for x, y, z in ((.02, -.066, .14), (-.03, -.055, .24), (.05, -.045, .36), (-.15, -.045, .3), (.17, -.035, .3)):
        out.append(ball((x, y, z), .014, t, seg=6))
    return out


def glow_lure():
    h, g, w, s = mat("Hide", (.05, .22, .36), .5), mat("Bulb", (1, .72, .1), .2, .8), mat("Heart", (1, .95, .65), .3, 1.6), mat("Spots", (.15, .95, .85), .4, .7)
    stalk = [(-.2, 0, 0), (-.19, 0, .14), (-.15, 0, .32), (-.05, 0, .46), (.06, 0, .47), (.12, 0, .39)]
    out = [bent(stalk, [.07, .045, .036, .032, .03, .036], h, 9, True, 2), ball((.12, 0, .235), (.13, .13, .14), g), ball((.09, -.095, .275), (.04, .025, .045), w, seg=10), ball((.12, 0, .36), (.055, .055, .03), h, seg=12)]
    for i in range(6):
        a = i * TAU / 6 + .5
        x, y = math.cos(a), math.sin(a)
        out.append(bent([(.12 + x * .02, y * .02, .378), (.12 + x * .1, y * .1, .335), (.12 + x * .145, y * .145, .265)], [.03, .03, .002], h, 6, True))
    for x, y, z in ((-.19, -.045, .14), (-.17, -.038, .235), (-.135, -.034, .34), (-.05, -.033, .455)):
        out.append(ball((x, y, z), (.018, .01, .018), s, seg=8))
    for q in (-1, 0, 1):
        end = (.12 + q * .09, -.01, .035 + abs(q) * .02)
        out += [bent([(.12 + q * .04, 0, .12), (.12 + q * .07, 0, .08), end], [.014, .011, .009], h, 6, True), ball(end, .022, s, seg=8)]
    return out


def walrus_tusk():
    i, d, r = mat("Ivory", (.92, .84, .66), .4), mat("Root", (.45, .26, .12), .8), mat("Rope", (.66, .42, .17), .9)
    p = [(-.26, 0, .1), (-.14, 0, .1), (0, 0, .14), (.12, 0, .25), (.17, 0, .4)]
    out = [bent(p, [.1, .1, .085, .062, .036], i, 12, True, 3), ball((-.262, 0, .1), (.012, .088, .088), d, seg=12),
           rock((.178, 0, .415), (.035, .034, .04), i, seed=5, detail=1, rough=.5), rock((.26, -.08, .02), .022, i, seed=1, detail=1), rock((.21, -.13, .015), .016, i, seed=3, detail=1)]
    for x in (-.17, -.135, -.1):
        out.append(bent([(x, math.cos(a * TAU / 14) * .106, .1 + math.sin(a * TAU / 14) * .106) for a in range(15)], [.02] * 15, r, 6, True))
    k = (-.135, -.11, .15)
    out.append(ball(k, (.036, .03, .032), r, seg=8))
    for q in (-1, 1):
        end = (k[0] + q * .085, -.17, .03)
        out += [bent([k, (k[0] + q * .05, -.155, .125), end], [.015, .016, .015], r, 6, True), tube((end[0], end[1], .018), .028, .012, .036, r, seg=6)]
    return out


def pearl():
    o, n, p, b = mat("ShellOut", (.42, .14, .62), .4), mat("Nacre", (.98, .68, .82), .25), mat("Pearl", (.96, .92, .97), .08, .12), mat("Bed", (.95, .3, .5), .5)
    out = [fan(.33, n, .3, (0, .1, .085)), fan(.345, o, .3, (0, .118, .08))]
    for m, k, z in ((n, 1, .012), (o, 1.05, 0)):
        bm = bmesh.new()
        rows = []
        for r, h in ((.12, .0), (.2, .02), (.27, .07), (.3, .13), (.28, .13), (.24, .085), (.1, .05)):
            rows.append([bm.verts.new((math.cos(a * TAU / 30) * r * k * (1 + .05 * math.cos(a * TAU / 5) * (r > .15)), -.05 + math.sin(a * TAU / 30) * r * k * .8 * (1 + .05 * math.cos(a * TAU / 5) * (r > .15)), h * (1 if m is n else .92) + z)) for a in range(30)])
        for u, v in zip(rows, rows[1:]):
            for i in range(30):
                bm.faces.new((u[i], u[(i + 1) % 30], v[(i + 1) % 30], v[i]))
        bm.faces.new(list(reversed(rows[0])))
        bm.faces.new(rows[-1])
        out.append(obj("dish", bm, m, True))
    return out + [ball((0, -.06, .09), (.21, .165, .05), b), ball((0, -.07, .22), .125, p, seg=20), ball((-.045, -.175, .27), (.025, .015, .02), mat("Shine", (1, 1, 1), .1, .9), seg=8),
                  ball((-.16, -.12, .145), .032, p, seg=10), ball((.155, -.13, .14), .027, p, seg=10)]


def tide_heart():
    c, w, f = mat("Tide", (.03, .72, .75), .1, .4), mat("Water", (.02, .3, .8), .2, .7), mat("Foam", (.85, 1, 1), .3, .9)
    g, h = mat("Gold", (.95, .6, .13), .3, 0, .8), mat("Hollow", (.12, .05, .02), .8)
    mid = .3
    def heart(k, m=28):
        return [(k * .2 * math.sin(a) ** 3, mid + k * .2 * ((13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16 + .12)) for a in ((i + .5) * TAU / m for i in range(m))]
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for x, z in heart(k)] for k, y in ((.55, .075), (.97, .03), (1.0, -.02), (.76, -.075), (.48, -.095))]
    for u, v in zip(rows, rows[1:]):
        for i in range(28):
            j = (i + 1) % 28
            for t in ((u[i], u[j], v[j]), (u[i], v[j], v[i])) if i % 2 else ((u[i], u[j], v[i]), (u[j], v[j], v[i])):
                bm.faces.new(t)
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    out = [obj("gem", bm, c)]
    for r, m, thick, y in ((.108, w, .024, -.088), (.082, f, .016, -.1)):   # the curling wave
        pts = []
        for i in range(17):
            t = i / 16
            a = -2.75 + t * 6.2
            pts.append((.005 + math.cos(a) * (r * (1 - t) ** .7 + .008), y, mid + .012 + math.sin(a) * (r * (1 - t) ** .7 + .008) * .85))
        out.append(bent(pts, [.002 + thick * math.sin(PI * min(i / 16 + .03, 1) ** .6) ** .6 for i in range(17)], m, 6, True))
    line = heart(1.1)
    out.append(bent([(x, 0, z) for x, z in line + line[:1]], [.03] * 29, g, 8, True))
    for i, r in ((2, .032), (4, .042), (6, .028), (10, .032), (16, .03), (19, .036), (22, .03), (24, .042), (26, .028)):   # barnacles
        x, z = heart(1.17)[i]
        l = math.hypot(x, z - mid)
        way = (.6, math.atan2(x / l, (z - mid) / l), 0)
        out += [tube((x, -.02, z), r, r * .55, r * 1.4, g, way, 8), ball((x + x / l * r * .62 * .82, -.02 - r * .4, z + (z - mid) / l * r * .62 * .82), r * .36, h, seg=6)]
    out += [ball((0, -.02, mid + .13), .034, mat("Pearl", (.95, .95, 1), .1, .2), seg=12), tube((0, 0, .055), .028, .05, .09, g, seg=10, smooth=True), tube((0, 0, .015), .12, .085, .03, g, seg=16)]
    return out


for make in (crab_claw, jelly_drop, sea_feather, coral_branch, glow_lure, walrus_tusk, pearl, tide_heart):
    if ARGS and make.__name__ not in ARGS:
        continue
    reset()
    thing = join(make(), make.__name__)
    thing.select_set(True)
    export("%s/%s.glb" % (OUT, make.__name__), export_animations=False)
