"""Icons of the Barbarian's axes and the Archer's bows, four rarities each.

  Blender -b --factory-startup --python assets/source/items/axes_bows.py -- [names] [--out folder]
All models stand upright in the XZ plane; shoot() leans them. After the lean
-X looks to the upper left, where the key light comes from.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
import bmesh
from mathutils import Matrix

ROUND = [(math.cos(a * math.tau / 20), math.sin(a * math.tau / 20)) for a in range(20)]
DIAMOND = [(1, 0), (0, 1), (-1, 0), (0, -1)]
# A flat ridge with a bevel to both sides: limbs, feathers with a spine.
BEVEL = [(1, 0), (.62, .8), (0, 1), (-.62, .8), (-1, 0), (-.62, -.8), (0, -1), (.62, -.8)]


def ink(code):
    """'#rrggbb' as linear colour."""
    c = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def paint(code, rough=.45, metal=0.0, glow=0.0, coat=0.0):
    return mat("%s %s %s %s %s" % (code, rough, metal, glow, coat), ink(code), rough, metal, glow, coat)


def steel(code): return paint(code, .3, .35)
def gold(code="#ffc23a"): return paint(code, .28, .3, .1)
def wood(code): return paint(code, .6, 0, 0, .15)
def light(code, glow=.7): return paint(code, .15, 0, glow, .6)


def tint(code, f):
    """Lighter (f>0, towards white) or darker (f<0) shade of a colour."""
    c = [int(code[i:i + 2], 16) for i in (1, 3, 5)]
    c = [x + (255 - x) * f if f > 0 else x * (1 + f) for x in c]
    return "#%02x%02x%02x" % tuple(int(x) for x in c)


def build(bm, mats, smooth=False, bevel=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("part")
    for f in bm.faces:
        f.smooth = smooth
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 2, "ANGLE", .5
    return o


def curve(points, steps=8):
    """Catmull-Rom through the points."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for s in range(steps):
            t = s / steps
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def spread(values, n):
    """The given values, evenly laid over n places."""
    return [float(np.interp(i / (n - 1), np.linspace(0, 1, len(values)), values)) for i in range(n)]


def sweep(path, wide, deep, m, section=ROUND, y=0.0, smooth=None):
    """A section drawn along a path of (x, z); wide in the plane, deep along Y."""
    path = [Vector(p) for p in path]
    n = len(path)
    wide, deep = spread(wide, n), spread(deep, n)
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        side = Vector((-t.y, t.x))
        rows.append([bm.verts.new((p.x + side.x * a * wide[i], y + b * deep[i], p.y + side.y * a * wide[i])) for a, b in section])
    k = len(section)
    for r, s in zip(rows, rows[1:]):
        for j in range(k):
            bm.faces.new((r[j], r[(j + 1) % k], s[(j + 1) % k], s[j]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    o = build(bm, [m], section is ROUND if smooth is None else smooth)
    if section is ROUND:
        e = o.modifiers.new("e", "EDGE_SPLIT")
        e.split_angle = .9
    return o


def arc(top, belly, low, n=14):
    """A line from top to low, pulled through belly."""
    a, b, c = Vector(top), Vector(belly), Vector(low)
    ctrl = b * 2 - (a + c) / 2
    return [(1 - t) ** 2 * a + 2 * t * (1 - t) * ctrl + t * t * c for t in (i / (n - 1) for i in range(n))]


def loft(lines, ys, mats, side=1, y=0.0, soft=.6):
    """A blade: contour lines from the eye to the edge, ys their half thickness,
    mats one for each strip."""
    bm = bmesh.new()
    front, back = [], []
    for i, (line, h) in enumerate(zip(lines, ys)):
        k = len(line)
        hs = [h * (soft if j in (0, k - 1) else 1) for j in range(k)]
        for row, s in ((front, -1), (back, 1)):
            row.append([bm.verts.new((side * p.x, y + s * q, p.y)) for p, q in zip(line, hs)])
    strips = []
    for i in range(len(lines) - 1):
        for row in (front, back):
            for j in range(len(lines[0]) - 1):
                f = bm.faces.new((row[i][j], row[i][j + 1], row[i + 1][j + 1], row[i + 1][j]))
                strips.append((f, i))
        for j in (0, -1):
            strips.append((bm.faces.new((front[i][j], front[i + 1][j], back[i + 1][j], back[i][j])), i))
    for f, i in strips:
        f.material_index = i
    for end in (0, -1):
        for j in range(len(lines[0]) - 1):
            bm.faces.new((front[end][j], front[end][j + 1], back[end][j + 1], back[end][j])).material_index = 0 if end == 0 else len(mats) - 1
    return build(bm, mats)


def gem(x, z, rx, rz, code, n=8, y=-.2, glow=.22, turn=0.0, table=.5, deep=.6):
    """A cut stone whose facets have their own shade, bright to the upper left."""
    bm = bmesh.new()
    shades = [light(tint(code, f), glow) for f in (-.5, -.25, 0, .25, .62)]
    rim = lambda s, h, o=0: [bm.verts.new((x + rx * s * math.sin(turn + (i + o) * math.tau / n), h, z + rz * s * math.cos(turn + (i + o) * math.tau / n))) for i in range(n)]
    r = min(rx, rz) * deep
    a, b, c = rim(1, y), rim(.82, y - r * .55, .5), rim(table, y - r)
    def face(vs, i=None):
        f = bm.faces.new(vs)
        if i is None:
            v = f.calc_center_median() - Vector((x, 0, z))
            q = Vector((v.x / rx, v.z / rz)).normalized()
            i = int(round(1.5 + 1.6 * q.dot(Vector((-.97, .25)))))
        f.material_index = max(0, min(4, i))
    for i in range(n):
        j = (i + 1) % n
        face((a[i], a[j], b[i]))
        face((a[j], b[j], b[i]))
        face((b[i], b[j], c[j]))
        face((b[i], c[j], c[i]))
    face(c, 3)
    bm.faces.new(a)
    return build(bm, shades)


def crystal(x, z, long, wide, angle, code, glow=.25, y=0.0, base=.25, deep=.7):
    """A six-sided shard; angle 0 points up, positive to +X."""
    a = math.radians(angle)
    d = Vector((math.sin(a), math.cos(a)))
    o = Vector((x, z))
    bm = bmesh.new()
    side = Vector((-d.y, d.x))
    six = [(1, 0), (.45, 1), (-.45, 1), (-1, 0), (-.45, -1), (.45, -1)]
    shades = [light(tint(code, f), glow) for f in (-.45, -.18, .1, .55)]
    def ring(t, w):
        p = o + d * long * t
        return [bm.verts.new((p.x + side.x * u * w, y + v * w * deep, p.y + side.y * u * w)) for u, v in six]
    r1, r2 = ring(base, wide), ring(.62, wide * .86)
    tail, tip = (bm.verts.new((*(o + d * long * t).to_3d().xz, 0)) for t in (0, 1))
    for v, t in ((tail, 0), (tip, 1)):
        p = o + d * long * t
        v.co = (p.x, y, p.y)
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((tail, r1[i], r1[j]))
        bm.faces.new((r1[i], r1[j], r2[j], r2[i]))
        bm.faces.new((r2[i], r2[j], tip))
    for f in bm.faces:
        v = f.calc_center_median()
        c = o + d * long * .5
        q = Vector((v.x - c.x, v.z - c.y)).dot(Vector((-.97, .25))) / wide
        f.material_index = max(0, min(3, int(round(1.6 + 2.2 * q))))
    return build(bm, shades)


def ball(x, z, r, m, y=0.0, flat=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, flat, 1, 1)), verts=bm.verts)
    return build(bm, [m], True)


def band(x, z, r, high, m, lean=0.0, deep=None, edge=.35):
    """A bulged ring round a haft; lean in degrees."""
    a = math.radians(lean)
    d = Vector((math.sin(a), math.cos(a)))
    c = Vector((x, z))
    ts = [-1, -.8, -.3, .3, .8, 1]
    path = [c + d * high * .5 * t for t in ts]
    w = [r * (1 - edge * f) for f in (.55, .15, 0, 0, .15, .55)]
    return sweep(path, w, [q * (deep or 1) for q in w], m)


def wrap(path, r, n, m, lean=18, high=None, deep=1.0):
    """Leather wound round the path."""
    path = [Vector(p) for p in path]
    for i in range(n):
        t = (i + .5) / n * (len(path) - 1)
        k = min(int(t), len(path) - 2)
        p = path[k].lerp(path[k + 1], t - k)
        d = path[k + 1] - path[k]
        size = high or sum((b - a).length for a, b in zip(path, path[1:])) / n * 1.35
        band(p.x, p.y, r, size, m[i % len(m)] if isinstance(m, list) else m, math.degrees(math.atan2(d.x, d.y)) + lean, deep)


def feather(x, z, long, wide, angle, bend, m, y=0.0, deep=.045):
    """A pointed, bent plume with a ridge."""
    a = math.radians(angle)
    pts = [Vector((x, z))]
    for i in range(10):
        b = a + math.radians(bend) * i / 9
        pts.append(pts[-1] + Vector((math.sin(b), math.cos(b))) * long / 10)
    return sweep(pts, [wide * f for f in (.55, .85, 1, .98, .8, .5, 0.02)], [deep, deep, deep * .6, .01], m, DIAMOND, y)


def sign(x, z, s, m, y, kind=0, angle=0.0):
    """A small rune of straight strokes."""
    strokes = [[((0, -1), (0, 1)), ((0, 1), (.6, .45)), ((0, .25), (.6, -.3))],
               [((-.5, -1), (0, 1)), ((0, 1), (.5, -1)), ((-.3, -.1), (.3, -.1))],
               [((-.4, 1), (.4, .3)), ((.4, .3), (-.4, -.3)), ((-.4, -.3), (.4, -1))]][kind % 3]
    a = math.radians(angle)
    for p, q in strokes:
        pq = [Vector((x + s * (u * math.cos(a) + v * math.sin(a)), z + s * (-u * math.sin(a) + v * math.cos(a)))) for u, v in (p, q)]
        sweep(pq, [s * .17], [.012], m, DIAMOND, y)


def glint(x, z, r, y=-.5):
    """A four-pointed spark, upright after the lean."""
    bm = bmesh.new()
    c = bm.verts.new((x, y, z))
    rim = []
    for i in range(8):
        a, q = math.radians(i * 45 - 42), r * (.16 if i % 2 else (1 if i % 4 else 1.35))
        rim.append(bm.verts.new((x + q * math.sin(a), y, z + q * math.cos(a))))
    for i in range(8):
        bm.faces.new((c, rim[i], rim[(i + 1) % 8]))
    build(bm, [paint("#ffffff", .5, 0, 1.0)])


# ---------------------------------------------------------------- axes

def axe_common():
    w, dark = wood("#b9743a"), wood("#6d3f20")
    path = curve([(.05, -1.0), (.0, -.6), (-.03, -.1), (0, .4), (0, 1.0)])
    sweep(path, [.125, .1, .092, .095, .105, .1], [.1], w)
    for dx, z0, z1 in ((.03, -.15, .28), (-.045, -.05, .2)):
        sweep([(dx - .02, z0), (dx - .01, (z0 + z1) / 2), (dx, z1)], [.0, .009, .0], [.01], dark, DIAMOND, -.1)
    ball(.055, -1.0, .15, dark, flat=.85)
    leather = [wood("#7a4a2c"), wood("#8d5835")]
    wrap(path[4:15], .125, 6, leather, 16)
    iron, worn, edge = steel("#77818d"), steel("#8d98a4"), steel("#dfe6ee")
    # One plain bearded head, its edge nicked by use.
    e = arc((-.72, 1.08), (-.93, .58), (-.76, .0), 29)
    for i, d in ((9, .035), (20, .05)):
        e[i] = e[i] + Vector((d, 0))
    loft([arc((.17, .84), (.17, .6), (.17, .36), 29), arc((-.13, .84), (-.13, .6), (-.13, .36), 29),
          arc((-.38, .89), (-.42, .58), (-.38, .25), 29), arc((-.6, 1.0), (-.76, .58), (-.63, .1), 29), e],
         [.17, .18, .12, .075, .006], [iron, worn, iron, edge])
    loft([arc((.15, .8), (.15, .6), (.15, .4), 5), arc((.34, .77), (.34, .6), (.34, .43), 5), arc((.4, .81), (.4, .6), (.4, .39), 5)],
         [.16, .13, .12], [iron, worn])
    sweep([(-.13, .84), (-.13, .36)], [.022], [.03], steel("#59626e"), BEVEL, -.17)
    for z in (.72, .48):
        ball(.02, z, .042, steel("#c3ccd6"), -.17, .6)
    # Straps that hold the head.
    strap = wood("#a8632f")
    band(0, .28, .14, .1, strap, 14)
    band(0, .92, .135, .1, strap, -14)
    shoot("axe_common", 42)


def axe_rare():
    w, brass = wood("#5a3222"), gold("#f2b544")
    path = curve([(.04, -1.0), (0, -.6), (0, -.1), (0, 1.0)])
    sweep(path, [.1], [.1], w)
    wrap(path[3:15], .125, 8, [paint("#c22a32", .5), paint("#a31f2b", .5)], 18)
    band(.03, -.95, .15, .16, brass)
    gem(.045, -1.1, .1, .12, "#d81430", 6, -.03, deep=1)
    ball(.045, -1.09, .12, brass, .05)
    band(0, -.03, .145, .1, brass)
    band(0, .2, .15, .13, brass)
    s1, s2, edge = steel("#8fa3bb"), steel("#c4d2e2"), steel("#f4f9ff")
    eye = arc((.12, .92), (.12, .62), (.12, .32), 15)
    L = [eye, arc((-.17, .88), (-.17, .62), (-.17, .36), 15), arc((-.42, .98), (-.42, .58), (-.42, .16), 15),
         arc((-.68, 1.16), (-.80, .54), (-.62, -.12), 15), arc((-.78, 1.3), (-1.0, .52), (-.7, -.3), 15)]
    loft(L, [.17, .17, .12, .08, .005], [s1, s1, s2, edge])
    # Brass inlay along the bevel and a scroll towards the eye.
    sweep(arc((-.625, 1.075), (-.72, .55), (-.575, -.02), 20), [.028], [.03], brass, BEVEL, -.09)
    for q in arc((-.5, .92), (-.55, .57), (-.47, .16), 5):
        ball(q.x, q.y, .036, brass, -.115, .6)
    sweep(curve([(-.2, .84), (-.32, .72), (-.36, .59), (-.32, .47), (-.2, .38)]), [.004, .03, .036, .03, .004], [.025], brass, BEVEL, -.14)
    # The beak at the back.
    sweep(curve([(.1, .66), (.36, .7), (.58, .6), (.72, .38)]), [.2, .15, .1, .004], [.15, .11, .06, .005], s2, DIAMOND)
    band(.2, .67, .19, .09, brass, 90, .85)
    # Eye plate with the stone, a point on top.
    band(0, .33, .17, .11, brass)
    band(0, .92, .17, .11, brass)
    sweep([(0, .95), (0, 1.06), (0, 1.32)], [.1, .11, .003], [.09, .09, .003], s2, DIAMOND)
    ball(0, .62, .2, brass, -.1, .6)
    gem(0, .62, .15, .15, "#dc1230", 8, -.2)
    shoot("axe_rare", 42)


def axe_epic():
    teal, silver = "#0fbdbb", steel("#dfe2f5")
    dark, mid = steel("#3c3470"), steel("#5a4fa0")
    path = [(0, -1.02), (0, -.5), (0, 0), (0, .95)]
    sweep(curve(path), [.1], [.1], steel("#2f2958"))
    wrap([(0, -.8), (0, -.2)], .125, 7, [paint("#6a45b8", .45), paint("#54339c", .45)], 20)
    for z in (-.84, -.14):
        band(0, z, .155, .1, silver)
    sweep(curve([(-.2, -1.0), (-.14, -.86), (0, -.82), (.14, -.86), (.2, -1.0)]), [.004, .05, .06, .05, .004], [.05], silver, BEVEL)
    crystal(0, -.86, .42, .11, 180, teal, .4)
    for side, k in ((1, 1.0), (-1, .84)):
        # The main blade looks to -X.
        s = -side
        p = lambda x, z: (x * k, .58 + (z - .58) * k)
        n = 11
        L = [arc(p(.0, .84), p(.0, .58), p(.0, .32), n), arc(p(.2, .8), p(.2, .58), p(.2, .36), n), arc(p(.42, .98), p(.34, .58), p(.4, .2), n),
             arc(p(.7, 1.22), p(.62, .56), p(.62, -.06), n)]
        loft(L, [.15, .15, .1, .085], [dark, dark, mid], s)
        # The cutting edge is grown crystal, with horns that sweep far out.
        n = 9
        E = [arc(p(.66, 1.2), p(.6, .56), p(.6, -.04), n), arc(p(.74, 1.36), p(.78, .56), p(.66, -.2), n), arc(p(.7, 1.68), p(1.14, .5), p(.6, -.6), n)]
        for j, d in ((2, .13), (6, .13)):
            E[2][j] = E[2][j] - Vector((d * k, 0))
        ice = [light(tint(teal, f), .22) for f in (-.42, -.2, .05, .4, .75)]
        o = loft(E, [.08, .13, .004], ice[:2], s, soft=.3)
        for m in ice[2:]:
            o.data.materials.append(m)
        for f in o.data.polygons:
            f.material_index = (f.index * 7 // 3) % 3 + (2 if f.index >= 18 else 0)
        sweep([Vector((q.x * s, q.y)) for q in curve([p(.68, 1.26), p(.65, .9), p(.61, .56), p(.6, .2), p(.6, -.1)])], [.004, .04, .045, .04, .004], [.03], silver, BEVEL, -.09)
        # Silver claws from the middle.
        for z0, z1, z2 in ((.76, .94, 1.12), (.4, .24, .04)):
            sweep([Vector((q.x * s, q.y)) for q in curve([p(.08, z0), p(.3, z1 - .03), p(.46, z2)])], [.06, .045, .003], [.05, .04, .005], silver, DIAMOND, -.13)
        for z, kind in ((.76, 0), (.57, 1), (.38, 2)):
            sign(*[(p(.44, z)[0]) * s, p(.44, z)[1]], .085 * k, light("#8ffff2", 1.0), -.13, kind)
    band(0, .24, .16, .1, silver)
    crystal(0, .82, .62, .13, 0, teal, .4, base=.35)
    for a in (-1, 1):
        sweep(curve([(a * .06, .86), (a * .2, 1.0), (a * .16, 1.2)]), [.06, .05, .003], [.05, .04, .004], silver, DIAMOND, -.04)
    ball(0, .58, .24, silver, -.08, .6)
    ball(0, .58, .2, dark, -.14, .6)
    gem(0, .58, .13, .2, teal, 6, -.22, .5)
    shoot("axe_epic", 42, halo=ink("#38f0e6"), halo_strength=.45)


def axe_legendary():
    ruby = "#e30b2c"
    g, g2, white, pearl = gold("#ffc02e"), gold("#e08a1c"), paint("#fffaf0", .3, 0, .1, .5), paint("#c9cdee", .3, 0, .05, .5)
    sweep([(0, -1.12), (0, .95)], [.1], [.1], white)
    wrap([(0, -.9), (0, -.26)], .125, 6, [paint("#c21f3c", .4), paint("#9c1534", .4)], 20)
    for z in (-.94, -.2, .1):
        band(0, z, .165, .11, g)
    # Pommel: a stone in golden claws.
    for a in (-1, 1):
        feather(a * .07, -.98, .36, .065, a * 125, a * 60, g, -.03)
    gem(0, -1.18, .13, .17, ruby, 6, -.05, .4)
    ball(0, -1.1, .13, g2, .05)
    for s in (-1, 1):
        n = 17
        L = [arc((0, .86), (0, .6), (0, .34), n), arc((.22, .82), (.22, .6), (.22, .38), n), arc((.4, .98), (.38, .6), (.4, .2), n),
             arc((.66, 1.12), (.74, .56), (.6, -.06), n)]
        loft(L, [.15, .15, .1, .085], [g2, paint("#a81236", .3, .1, .05, .6), paint("#e8203f", .3, .1, .1, .6)], s)
        E = [arc((.62, 1.1), (.69, .56), (.56, -.04), n), arc((.70, 1.2), (.88, .55), (.62, -.18), n), arc((.66, 1.5), (1.14, .52), (.5, -.52), n)]
        loft(E, [.09, .07, .004], [pearl, white], s)
        m = lambda pts: [Vector((q.x * s, q.y)) for q in curve(pts)]
        sweep(m([(.65, 1.46), (.68, 1.06), (.70, .56), (.62, .1), (.5, -.48)]), [.004, .05, .055, .05, .004], [.04], g, BEVEL, -.09)
        sweep(m([(.78, 1.22), (.87, .9), (.885, .54), (.82, .18), (.70, -.2)]), [.002, .016, .022, .016, .002], [.012], g, BEVEL, -.1)
        # Rays of the sun across the red field.
        for a, l in ((62, .5), (90, .5), (118, .5)):
            r = math.radians(a)
            feather(s * .12 * math.sin(r), .6 + .12 * math.cos(r), l, .06, s * a, 0, g, -.13, .03)
        # Wings on top.
        for i, (l, a, b) in enumerate(((.98, 10, 26), (.84, 21, 32), (.66, 34, 36))):
            feather(s * (.07 + .05 * i), .92 - .03 * i, l, .115, s * a, s * b, [white, white, g][i], .04 - .05 * i, .05)
        # Splinters that float before the edge.
        for x, z, l, a in ((1.12, 1.02, .24, 55), (1.14, .06, .24, 125)):
            r = math.radians(a)
            crystal(s * x, z, l, .075, s * a, ruby)
    band(0, .27, .17, .1, g)
    crystal(0, .84, .74, .13, 0, ruby, y=-.12, base=.35)
    band(0, .93, .17, .1, g)
    for i in range(10):
        a = i * 36
        r = math.radians(a)
        feather(.2 * math.sin(r), .6 + .2 * math.cos(r), .2 if i % 2 else .13, .065, a, 0, g, -.2, .03)
    ball(0, .6, .25, g, -.1, .7)
    gem(0, .6, .19, .19, ruby, 10, -.26, .55)
    glint(-.05, .69, .1)
    glint(-.64, 1.4, .17)
    shoot("axe_legendary", 42, halo=ink("#ffd76a"), halo_strength=.7)


# ---------------------------------------------------------------- bows

def both(pts, fn):
    """fn for the upper half and, mirrored, for the lower one."""
    for s in (1, -1):
        fn([(x, z * s) for x, z in pts], s)


def string(tip, nock, m, r=.022):
    x, z = tip
    for s in (1, -1):
        sweep([(x, z * s), (nock, 0)], [r], [r], m)


def arrow(x0, x1, shaft, head, plume, hx=.24, hw=.135, r=.034):
    """Lies across the bow, its point at x0 (to -X)."""
    sweep([(x1, 0), (x0 + hx * .7, 0)], [r], [r], shaft, y=-.17)
    sweep([(x0 + hx, 0), (x0 + hx * .8, 0), (x0, 0)], [.03, hw, .002], [.03, .05, .002], head, DIAMOND, -.17)
    for s in (1, -1):
        bm = bmesh.new()
        pts = [(x1 - .30, .02), (x1 - .20, .115), (x1 + .04, .125), (x1 - .02, .02)]
        a = [bm.verts.new((x, -.19, z * s)) for x, z in pts]
        b = [bm.verts.new((x, -.165, z * s)) for x, z in pts]
        bm.faces.new(a), bm.faces.new(b)
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        build(bm, [plume], bevel=.008)


def bow_common():
    w, dark = wood("#b9743a"), wood("#6d3f20")
    half = [(-.36, 0), (-.34, .22), (-.2, .58), (.04, .88), (.2, 1.06)]
    both(half, lambda p, s: sweep(curve(p), [.115, .125, .12, .1, .07], [.09, .085, .07, .06], w))
    for s in (1, -1):
        ball(.2, 1.06 * s, .078, dark)
        sweep([(-.31, .36 * s), (-.2, .6 * s), (-.06, .78 * s)], [0, .012, 0], [.012], dark, DIAMOND, -.078)
        band(-.02, .82 * s, .128, .1, wood("#d9c49a"), 38 * s, .9)
        band(.13, .985 * s, .1, .06, wood("#d9c49a"), 40 * s, .9)
    wrap(curve([(-.33, -.25), (-.36, 0), (-.33, .25)]), .145, 7, [wood("#7a4a2c"), wood("#8d5835")], 14)
    string((.19, 1.04), .3, paint("#fff6df", .6, 0, .25))
    arrow(-.95, .3, wood("#d9a662"), steel("#aab4c0"), paint("#e9e2d0", .7))
    shoot("bow_common", 42)


def bow_rare():
    w, brass = wood("#8a3b22"), gold("#f2b544")
    half = [(-.32, .0), (-.36, .2), (-.26, .52), (.02, .8), (.17, 1.0), (.08, 1.2), (-.08, 1.24)]
    def limb(p, s):
        c = curve(p)
        sweep(c, [.1, .13, .13, .11, .085, .06, .03], [.1, .09, .07, .05], w, BEVEL)
        sweep(c[6:36], [.004, .03, .035, .03, .004], [.03], brass, BEVEL, -.075)
        sweep(c[37:], [.09, .085, .06, .004], [.075, .06, .05, .004], brass, BEVEL)
        ball(-.09, 1.235 * s, .065, brass)
    both(half, limb)
    for s in (1, -1):
        band(-.355, .27 * s, .165, .1, brass, -2 * s, .8)
        band(.055, .845 * s, .14, .09, brass, 40 * s, .7)
        sweep(curve([(-.42, .3 * s), (-.56, .4 * s), (-.54, .58 * s)]), [.05, .05, .003], [.05, .04, .004], brass, DIAMOND)
    wrap(curve([(-.345, -.2), (-.325, 0), (-.345, .2)]), .13, 6, [paint("#1f8f6a", .5), paint("#177457", .5)], 14)
    string((.14, 1.06), .3, paint("#ffffff", .5, 0, .5))
    arrow(-1.02, .3, wood("#e2b777"), steel("#dfe9f5"), paint("#2fbf8c", .6))
    ball(-.33, 0, .15, brass, -.17, .5)
    gem(-.33, 0, .11, .11, "#0fb873", 8, -.24)
    shoot("bow_rare", 42)


def bow_epic():
    teal, silver = "#0fbdbb", steel("#dfe2f5")
    dark, mid = steel("#463a86"), steel("#6b5cc0")
    half = [(-.3, .0), (-.38, .2), (-.3, .5), (-.02, .78), (.2, .98), (.17, 1.22), (-.06, 1.36)]
    def limb(p, s):
        c = curve(p)
        sweep(c, [.1, .14, .16, .14, .1, .07, .004], [.1, .09, .08, .06, .005], dark, BEVEL)
        sweep(c[8:42], [.004, .045, .05, .04, .004], [.03], light("#6ffcf0", .7), DIAMOND, -.075)
        # Silver blades along the back of the limb.
        for x, z, l, a, b in ((-.44, .26, .62, -52, 40), (-.32, .5, .66, -36, 40), (-.1, .72, .6, -20, 34)):
            pts = [Vector((x, z))]
            for i in range(8):
                r = math.radians(a + b * i / 7)
                pts.append(pts[-1] + Vector((math.sin(r), math.cos(r))) * l / 8)
            sweep([(q.x, q.y * s) for q in pts], [.09, .1, .07, .003], [.05, .05, .03, .004], silver, DIAMOND, .1)
        band(-.385, .24 * s, .18, .1, silver, -8 * s, .85)
        band(.11, .89 * s, .15, .09, silver, 42 * s, .95)
        crystal(.05, 1.1 * s, .34, .075, 90 - s * 112, teal, .4, y=-.03)
    both(half, limb)
    wrap(curve([(-.36, -.17), (-.31, 0), (-.36, .17)]), .125, 5, [paint("#8a5fe0", .45), paint("#7048c4", .45)], 14)
    string((.2, 1.0), .32, light("#9dfff5", 1.0), .026)
    arrow(-1.02, .32, light("#8ffff2", .8), light("#48eee2", .5), light("#5ff5ea", .5), .3, .15, .038)
    ball(-.34, 0, .17, silver, -.17, .5)
    gem(-.34, 0, .1, .15, "#8a35f5", 6, -.25, .5)
    shoot("bow_epic", 42, halo=ink("#38f0e6"), halo_strength=.45)


def bow_legendary():
    sky = "#0c8df2"
    g, white, pearl = gold("#ffc02e"), paint("#fffaf0", .3, 0, .1, .5), paint("#c3d3f5", .3, 0, .05, .5)
    half = [(-.28, .0), (-.36, .2), (-.28, .5), (.0, .78), (.2, .98), (.2, 1.2), (.04, 1.34), (-.1, 1.26)]
    def limb(p, s):
        c = curve(p)
        sweep(c, [.1, .14, .15, .13, .1, .08, .06, .02], [.1, .09, .08, .06], white, BEVEL)
        sweep(c[6:46], [.01, .085, .092, .075, .01], [.03], g, BEVEL, -.068)
        sweep(c[8:44], [.004, .045, .05, .036, .004], [.03], light("#36c4ff", .6), DIAMOND, -.09)
        # A wing grows out of each limb.
        for i, (x, z, l, a, b) in enumerate(((-.36, .22, .56, -68, 36), (-.36, .34, .68, -50, 38), (-.3, .48, .72, -34, 38), (-.2, .62, .68, -22, 36), (-.06, .76, .58, -12, 32))):
            for scale, m, y in ((1, white if i % 2 else pearl, .16 - .012 * i), (.56, g, .07 - .012 * i)):
                pts = [Vector((x, z))]
                for k in range(10):
                    r = math.radians(a + b * k / 9)
                    pts.append(pts[-1] + Vector((math.sin(r), math.cos(r))) * l * scale / 10)
                sweep([(q.x, q.y * s) for q in pts], [f * (.1 if scale == 1 else .075) for f in (.7, .95, 1, .8, .03)], [.05, .05, .03, .004], m, DIAMOND, y)
        band(-.375, .24 * s, .18, .1, g, -8 * s, .85)
        band(.12, .89 * s, .155, .1, g, 42 * s, 1.0)
        ball(-.1, 1.25 * s, .07, g)
        gem(.02, 1.18 * s, .075, .075, sky, 8, -.02, .5)
    both(half, limb)
    wrap(curve([(-.34, -.17), (-.29, 0), (-.34, .17)]), .125, 5, [paint("#2a6fd6", .4), paint("#1f58b4", .4)], 14)
    string((.2, 1.02), .34, light("#a8ecff", 1.2), .028)
    arrow(-1.16, .34, light("#c8f4ff", 1.0), light("#4fd0ff", .6), light("#6fdcff", .6), .34, .17, .042)
    for i in range(10):
        r = math.radians(i * 36)
        feather(-.32 + .13 * math.sin(r), .13 * math.cos(r), .2 if i % 2 else .15, .055, i * 36, 0, g, -.2, .03)
    ball(-.32, 0, .19, g, -.18, .5)
    gem(-.32, 0, .145, .145, sky, 10, -.27, .55)
    for x, z, l, a in ((.5, .5, .2, 40), (.5, -.5, .2, 140), (.42, .8, .13, 30), (.42, -.8, .13, 150)):
        crystal(x, z, l, .05, a, sky, .5)
    glint(-.37, .06, .09)
    glint(-1.0, .06, .15)
    shoot("bow_legendary", 42, halo=ink("#ffe08a"), halo_strength=.7)


ALL = {f.__name__: f for f in (axe_common, axe_rare, axe_epic, axe_legendary, bow_common, bow_rare, bow_epic, bow_legendary)}
for name in ARGS or ALL:
    reset()
    ALL[name]()
