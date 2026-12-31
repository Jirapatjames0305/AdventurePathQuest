"""Icons of the swords and the daggers, four rarities each.

  Blender -b --factory-startup --python assets/source/items/swords.py -- [names] [--out folder]

Everything is drawn in the XZ plane (Z up, seen from -Y); `y` is how far a
piece lies towards the viewer, so a bigger `y` covers a smaller one.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math
from mathutils import Vector
from studio import *


# ---------------------------------------------------------------- colours

def rgb(code):
    """'#rrggbb' as Blender wants it."""
    parts = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts)


def paint(low, high=None, z=(0, 1.8), rough=.35, metal=.25, glow=0.0, coat=0.0):
    """A colour, or one running from low to high over the heights z."""
    name = "|".join(map(str, (low, high, z, rough, metal, glow, coat)))
    m = mat(name, rgb(low), rough, metal, glow, coat)
    if high is None or "done" in m:
        return m
    m["done"] = 1
    tree = m.node_tree
    body = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    coord, split = tree.nodes.new("ShaderNodeTexCoord"), tree.nodes.new("ShaderNodeSeparateXYZ")
    span, ramp = tree.nodes.new("ShaderNodeMapRange"), tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(coord.outputs["Object"], split.inputs[0])
    tree.links.new(split.outputs[2], span.inputs[0])
    span.inputs[1].default_value, span.inputs[2].default_value = z
    tree.links.new(span.outputs[0], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (*rgb(low), 1)
    ramp.color_ramp.elements[1].color = (*rgb(high), 1)
    color = ramp.outputs[0]
    tree.links.new(color, body.inputs["Base Color"])
    if glow:
        tree.links.new(color, body.inputs["Emission Color"])
    return m


# ---------------------------------------------------------------- shapes

def _object(bm, mats, smooth=None):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("part")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def bend(marks, n=8):
    """A soft curve through the marks (tuples of any length)."""
    out = []
    for i in range(len(marks) - 1):
        a, b, c, d = (marks[min(max(k, 0), len(marks) - 1)] for k in (i - 1, i, i + 1, i + 2))
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - w) * t * t
                + (3 * q - p - 3 * r + w) * t ** 3) for p, q, r, w in zip(a, b, c, d)))
    return out + [tuple(marks[-1])]


# Cross-sections: (place across -1..1, height 0..1), and the colour of each strip.
RIDGE = ((-1, 0), (-.7, .55), (0, 1), (.7, .55), (1, 0))
FULLER = ((-1, 0), (-.72, .7), (-.3, 1), (-.2, .55), (.2, .55), (.3, 1), (.72, .7), (1, 0))
ROOF = ((-1, 0), (0, 1), (1, 0))
ROUND = tuple((-math.cos(math.pi * i / 10), math.sin(math.pi * i / 10)) for i in range(11))


def sweep(marks, mats, section=RIDGE, y=0.0):
    """A body along marks (x, z, width left, width right, thickness):
    blades, feathers, horns, ribbons. One material per strip, or one for all."""
    bm = bmesh.new()
    rows = []
    for i, (x, z, left, right, thick) in enumerate(marks):
        a, b = marks[max(i - 1, 0)], marks[min(i + 1, len(marks) - 1)]
        along = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        side = Vector((along.y, -along.x))
        ring = []
        for sign in (-1, 1):
            line = []
            for u, h in section:
                w = max(right if u > 0 else left, 0) * u
                line.append(bm.verts.new((x + side.x * w, sign * h * max(thick, 0) - y, z + side.y * w)))
            ring.append(line)
        rows.append(ring)
    strips = len(section) - 1
    mats = list(mats) if isinstance(mats, (list, tuple)) else [mats]
    for one, two in zip(rows, rows[1:]):
        for front in (0, 1):
            for k in range(strips):
                f = bm.faces.new((one[front][k], one[front][k + 1], two[front][k + 1], two[front][k]))
                f.material_index = k if len(mats) > 1 else 0
    for ring in (rows[0], rows[-1]):
        for k in range(strips):
            bm.faces.new((ring[0][k], ring[0][k + 1], ring[1][k + 1], ring[1][k]))
    # Soft along the length, sharp where two strips meet.
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(30)
    if section is not ROUND:
        for one, two in zip(rows, rows[1:]):
            for front in (0, 1):
                for a, b in zip(one[front], two[front]):
                    bm.edges.get((a, b)).smooth = False
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    return _object(bm, mats)


def lathe(profile, m, at=(0, 0), y=0.0, face=False, n=40, flat=1.0, smooth=35):
    """A turned body from (radius, height). face: its axis points at the viewer."""
    bm = bmesh.new()
    rows = []
    for r, h in profile:
        row = []
        for i in range(n):
            a = math.tau * (i + .5) / n
            c, s = r * math.cos(a), r * math.sin(a)
            row.append(bm.verts.new((at[0] + c, -y - h, at[1] + s) if face else (at[0] + c, s * flat - y, at[1] + h)))
        rows.append(row)
    for one, two in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((one[i], one[(i + 1) % n], two[(i + 1) % n], two[i]))
    for row in (rows[0], rows[-1]):
        bm.faces.new(row)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    return _object(bm, [m], smooth)


def ball(x, z, r, m, y=0.0, tall=1.0):
    return lathe([(r * math.sin(math.pi * i / 14), -r * tall * math.cos(math.pi * i / 14)) for i in range(15)], m, (x, z), y)


def rivet(x, z, r, m, y):
    return lathe([(r, -r), (r, 0), (r * .8, r * .4), (r * .4, r * .65), (0, r * .7)], m, (x, z), y, True, 20)


def wire(points, r, m, closed=False, y=0.0):
    """A round wire through (x, z) or (x, y towards the viewer, z), or with its own radius as 4th."""
    c = bpy.data.curves.new("wire", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 4, True
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        x, f, z = (q[0], 0, q[1]) if len(q) == 2 else q[:3]
        p.co = (x, -f - y, z, 1)
        p.radius = q[3] if len(q) > 3 else 1
    s.use_cyclic_u = closed
    s.use_smooth = True
    c.materials.append(m)
    o = bpy.data.objects.new("wire", c)
    bpy.context.scene.collection.objects.link(o)
    return o


def ring(x, z, r, thick, m, y=0.0, squash=1.0, lean=0.0):
    """A ring; squash < 1 lays it down like a halo round the thing."""
    pts = []
    for i in range(64):
        a = math.tau * i / 64
        px, pz = r * math.cos(a), r * math.sin(a) * squash
        pts.append((x + px * math.cos(lean) - pz * math.sin(lean), -r * math.sin(a) * math.sqrt(1 - squash ** 2),
            z + px * math.sin(lean) + pz * math.cos(lean)))
    return wire(pts, thick, m, True, y)


def wrap(z0, z1, r, thick, turns, m, way=1, start=0.0):
    """A band wound round the grip; r may be a function of the height."""
    r = r if callable(r) else (lambda z, k=r: k)
    n = int(abs(turns) * 28)
    pts = []
    for i in range(n + 1):
        z, a = z0 + (z1 - z0) * i / n, way * math.tau * turns * i / n + start
        pts.append((r(z) * math.cos(a), r(z) * math.sin(a), z))
    return wire(pts, thick, m)


def shades(code, n=5, dark=.35, light=.55):
    """The code's colour in n steps from dark to light, for the facets of a gem."""
    c = [int(code[i:i + 2], 16) for i in (1, 3, 5)]
    out = []
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        out.append("#%02x%02x%02x" % tuple(int(v * (1 + t * (1 - dark)) if t < 0 else v + (255 - v) * t * light) for v in c))
    return out


def gem(x, z, rx, rz, code, y=0.0, n=8, high=.5, glow=.35, turn=0.0, outline=None):
    """A cut stone facing the viewer: every facet has its own shade."""
    if outline is None:
        outline = [(rx * math.sin(math.tau * (i + turn) / n), rz * math.cos(math.tau * (i + turn) / n)) for i in range(n)]
    n = len(outline)
    lift = high * min(rx, rz)
    bm = bmesh.new()
    out = [bm.verts.new((x + a, -y, z + b)) for a, b in outline]
    mid = []
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        mid.append(bm.verts.new((x + (a[0] + b[0]) * .39, -y - lift * .65, z + (a[1] + b[1]) * .39)))
    top = [bm.verts.new((x + a * .5, -y - lift, z + b * .5)) for a, b in outline]
    for i in range(n):
        j = (i + 1) % n
        for f in ((out[i], out[j], mid[i]), (mid[i], out[j], mid[j]), (mid[i], mid[j], top[j]), (top[i], mid[i], top[j])):
            bm.faces.new(f)
    bm.faces.new(top)
    bm.faces.new([bm.verts.new((v.co.x, -y + .02, v.co.z)) for v in out])
    bm.faces.ensure_lookup_table()
    light = Vector((-.75, -.35, .55)).normalized()
    for i, f in enumerate(bm.faces):
        f.normal_update()
        nor = f.normal if f.normal.y < 0 else -f.normal
        lit = nor.dot(light) * 2.6 + .7 + (.9 if i % 3 == 0 else 0)
        f.material_index = 2 if len(f.verts) == n and n > 3 else int(min(max(lit, 0), 4))
    return _object(bm, [paint(c, rough=.12, metal=0, glow=glow, coat=1) for c in shades(code)])


def star(x, z, big, small, n, high, light, dark, y=0.0, turn=0.0, tall=1.0):
    """A folded star: suns, sparkles, throwing stars."""
    bm = bmesh.new()
    mid = bm.verts.new((x, -y - high, z))
    back = bm.verts.new((x, -y + high * .4, z))
    rim = []
    for i in range(2 * n):
        a, r = math.pi * i / n + turn, small if i % 2 else big
        rim.append(bm.verts.new((x + r * math.sin(a), -y, z + r * math.cos(a) * tall)))
    for i in range(2 * n):
        f = bm.faces.new((mid, rim[i], rim[(i + 1) % (2 * n)]))
        f.material_index = i % 2
        bm.faces.new((back, rim[i], rim[(i + 1) % (2 * n)])).material_index = i % 2
    return _object(bm, [light, dark])


def both(draw):
    """Draws a thing left (-1) and right (1)."""
    for s in (-1, 1):
        draw(s)


def feather(x, z, angle, length, width, mats, y=0.0, curl=.25, thick=.05):
    """A feather or leaf; angle from straight up, clockwise; curl bends the tip."""
    marks = []
    for t, w in ((0, .35), (.2, .75), (.5, 1), (.78, .82), (1, 0)):
        a = angle + curl * t
        marks.append((x + math.sin(a) * length * t, z + math.cos(a) * length * t, width * w, width * w, thick * (1 - .5 * t)))
    return sweep(bend(marks, 6), mats, ROOF, y)


def barb(x, z, k, mats):
    """A thorn on the back of a curved blade, pointing up and outward."""
    return sweep(bend([(x + .06, z - .06, .13 * k, .13 * k, .09), (x - .12 * k, z + .04 * k, .09 * k, .09 * k, .07), (x - .24 * k, z + .27 * k, 0, 0, .02)]), mats, ROOF, .02)


def runes(marks, size, m, y):
    """Glowing signs, one at each (x, z, kind)."""
    signs = (((-.5, -1), (-.5, 1), (.6, .35), (-.5, -.1)), ((0, -1), (0, 1)), ((-.6, .2), (0, 1), (.6, .2), (0, -.4), (0, -1)),
        ((.5, 1), (-.5, .3), (.5, -.3), (-.5, -1)))
    for x, z, kind in marks:
        wire([(x + a * size, z + b * size) for a, b in signs[kind % 4]], size * .17, m, y=y)


def sparkle(x, z, r, code, y=.3):
    star(x, z, r, r * .2, 4, r * .15, paint("#ffffff", glow=.9, metal=0), paint(code, glow=.9, metal=0), y, tall=1.25)


# ---------------------------------------------------------------- swords

STEEL = ("#f4f8ff", "#b9c8de", "#7d90b0", "#d5e2f3")          # edge, lit face, shaded face, lower edge
GOLD = ("#ffe9a0", "#f7b733", "#b86a14")


def gold(k):
    return paint(GOLD[k], rough=.25, metal=.45)


def rusty_sword():
    # Plain clean iron: a fuller, a bright edge, nothing else.
    e, a, b, c = paint("#dfe5ec", "#f6f8fb", rough=.35), paint("#aab3bf", "#c6ced8", rough=.4), paint("#7e8896", "#98a3b1", rough=.45), paint("#c3cbd5", rough=.4)
    deep, deep2 = paint("#5f6976", rough=.5), paint("#747f8d", rough=.5)
    sweep([(0, .0, .30, .30, .11), (0, .5, .285, .285, .11), (0, 1.1, .28, .28, .10), (0, 1.50, .27, .27, .10), (0, 1.74, .16, .16, .07), (0, 1.93, 0, 0, .02)],
        [e, a, a, deep2, deep, b, c], ((-1, 0), (-.7, .7), (-.26, 1), (-.16, .7), (.16, .7), (.26, 1), (.7, .7), (1, 0)))
    iron = [paint("#a7afb9", rough=.45), paint("#868f9b", rough=.45), paint("#59616d", rough=.5), paint("#6d7682", rough=.5)]
    sweep(bend([(-.60, .03, .15, .15, .14), (-.44, .0, .10, .10, .15), (0, -.02, .12, .12, .18), (.44, -.0, .10, .10, .15), (.60, .03, .15, .15, .14)]), iron)
    rivet(0, -.02, .075, paint("#d9a066", rough=.5), .16)
    lathe([(.10, -.95), (.12, -.7), (.125, -.4), (.11, -.1)], paint("#5a3220", rough=.8, metal=0))
    for i in range(6):
        z = -.18 - i * .125
        wire([(-.135, .02, z + .035), (-.09, .10, z + .02), (0, .135, z), (.09, .10, z - .02), (.135, .02, z - .035)], .062,
            paint("#b5713d" if i % 2 else "#9a5a30", rough=.8, metal=0))
    lathe([(.0, -1.17), (.12, -1.16), (.18, -1.08), (.19, -1.0), (.15, -.92), (.09, -.90)], iron[1])
    # A rag of cloth, tied under the guard.
    red, shade = paint("#d8543f", rough=.85, metal=0), paint("#9e3030", rough=.85, metal=0)
    sweep(bend([(.10, -.17, .06, .06, .03), (.32, -.30, .10, .10, .03), (.48, -.52, .11, .11, .03), (.70, -.62, .13, .10, .02)]), [red, shade], ROOF, .10)
    sweep(bend([(.10, -.17, .05, .05, .03), (.24, -.42, .09, .09, .03), (.30, -.66, .11, .09, .02)]), [shade, red], ROOF, .06)
    ball(.09, -.17, .10, red, .12)
    shoot("rusty_sword", 42)


def reinforced_sword():
    e, a, b, c = (paint(k, rough=.25, metal=.3) for k in STEEL)
    deep, deep2 = paint("#33508a", "#4f7dbd", rough=.3), paint("#22355f", "#3a5f9c", rough=.3)
    sweep(bend([(0, .0, .31, .31, .12), (0, .5, .27, .27, .12), (0, 1.0, .27, .27, .11), (0, 1.38, .31, .31, .10)], 4)[:-1]
        + [(0, 1.38, .31, .31, .10), (0, 1.62, .19, .19, .07), (0, 1.88, 0, 0, .02)],
        [e, a, a, deep2, deep, b, c], ((-1, 0), (-.7, .7), (-.3, 1), (-.2, .6), (.2, .6), (.3, 1), (.7, .7), (1, 0)))
    # The smith's strengthening: a brass plate riveted along the blade.
    sweep([(0, .0, .25, .25, .05), (0, .38, .22, .22, .05), (0, .52, .10, .10, .05), (0, .92, .085, .085, .05), (0, 1.12, 0, 0, .03)],
        [gold(0), gold(1), gold(2), gold(1)], RIDGE, .10)
    for z in (.58, .84):
        rivet(0, z, .045, paint("#fff6da", rough=.2), .15)
    for s in (-1, 1):
        rivet(s * .15, .30, .05, paint("#fff6da", rough=.2), .12)
        sweep(bend([(0, .0, .15, .15, .17), (s * .28, -.02, .11, .11, .16), (s * .52, .08, .10, .10, .15), (s * .66, .27, .13, .13, .12), (s * .66, .42, 0, 0, .03)]),
            [gold(0), gold(1), gold(2), gold(1)] if s > 0 else [gold(1), gold(1), gold(1), gold(0)], RIDGE)
        ball(s * .60, .03, .095, gold(1), .04)
    lathe([(.24, -.05), (.24, .04), (.19, .09), (0, .09)], gold(1), (0, .0), .14, True)
    gem(0, 0, .18, .18, "#f0304a", .22, 8, .6)
    lathe([(.11, -.92), (.135, -.55), (.115, -.12)], paint("#8c1f35", rough=.55, metal=0))
    wrap(-.88, -.20, .125, .03, 4.5, paint("#d8485a", rough=.5, metal=0))
    for z in (-.18, -.90):
        lathe([(.10, -.05), (.165, -.04), (.18, 0), (.165, .04), (.10, .05)], gold(1), (0, z))
    lathe([(0, -1.28), (.08, -1.27), (.13, -1.22), (.20, -1.10), (.13, -.96), (.09, -.94)], gold(1), n=8, smooth=1)
    gem(0, -1.10, .09, .09, "#f0304a", .19, 6)
    shoot("reinforced_sword", 42)


def sword_epic():
    teal = ["#d8fff6", "#5df0dc", "#17a9b8", "#8ffbe9"]
    core = [paint(k, "#eafffb", (0.6, 2.3), .12, 0, .55, 1) for k in teal]
    sweep([(0, .05, .13, .13, .10), (0, .7, .15, .15, .14), (0, 1.45, .20, .20, .14), (0, 2.10, 0, 0, .02)], core, y=.0)
    silver = [paint("#ffffff", rough=.2), paint("#cfd3f2", rough=.25), paint("#8b8cc4", rough=.3)]
    dark = [paint("#4a3f8f", "#6d5cc4", rough=.3), paint("#2b2461", "#43378c", rough=.3)]
    glow = paint("#7dfff0", glow=1.0, metal=0)

    def wing(s):
        # The outer blades: silver edge outside, dark inside, with a barb.
        marks = [(s * .22, .02, .13, .13, .10), (s * .27, .40, .15, .17, .11), (s * .30, .78, .13, .19, .10), (s * .34, .80, .13, .08, .10),
            (s * .31, 1.15, .11, .13, .09), (s * .25, 1.45, .06, .15, .07), (s * .27, 1.80, 0, 0, .02)]
        if s < 0:
            marks = [(x, z, r, l, t) for x, z, l, r, t in marks]
        strips = [dark[1], dark[1], dark[0], silver[1], silver[0]] if s > 0 else [silver[0], silver[0], dark[0], dark[0], dark[1]]
        sec = ((-1, 0), (-.6, .7), (0, 1), (.35, .8), (.4, .75), (1, 0)) if s > 0 else ((-1, 0), (-.4, .75), (-.35, .8), (0, 1), (.6, .7), (1, 0))
        sweep(marks, strips, sec, .02)
        # Horns of the guard, two on each side.
        up = [silver[0], silver[1], silver[2], silver[2]] if s > 0 else [silver[2], silver[2], silver[1], silver[0]]
        sweep(bend([(0, -.05, .13, .13, .16), (s * .34, -.10, .13, .13, .16), (s * .66, .08, .10, .10, .12), (s * .80, .46, 0, 0, .02)]), up, RIDGE, .05)
        sweep(bend([(s * .2, -.14, .08, .08, .10), (s * .42, -.30, .08, .08, .10), (s * .50, -.56, 0, 0, .02)]), [dark[0], dark[1]], ROOF, .03)
        gem(s * .46, -.06, .07, .07, "#ff5fd0", .19, 6)
    both(wing)
    runes([(-.27, .35, 0), (.27, .35, 3), (-.29, .66, 2), (.29, .66, 0), (-.29, 1.02, 3), (.30, 1.02, 2)], .062, glow, .135)
    star(0, .0, .36, .19, 4, .16, silver[0], silver[2], .14)
    gem(0, 0, .17, .21, "#ff4fc8", .26, 8, .6, .5)
    lathe([(.10, -.95), (.13, -.6), (.10, -.15)], paint("#2b2461", rough=.4))
    wrap(-.92, -.24, .118, .028, 3, silver[1])
    wrap(-.92, -.24, .118, .028, 3, silver[1], -1)
    lathe([(.09, -1.06), (.19, -1.0), (.17, -.93), (.10, -.90)], silver[1])
    sweep([(0, -.98, .10, .10, .1), (0, -1.12, .15, .15, .14), (0, -1.42, 0, 0, .02)], core)
    for s in (-1, 1):
        sweep(bend([(s * .10, -.96, .05, .05, .06), (s * .22, -1.10, .05, .05, .06), (s * .14, -1.28, 0, 0, .02)]), silver[1], ROOF, .08)
    shoot("sword_epic", 42, halo=(.35, .95, 1), halo_strength=.45)


def sword_legendary():
    white = [paint("#ffffff", rough=.2, metal=.1), paint("#fdf6e6", "#ffffff", rough=.2, metal=.1), paint("#c3cbe6", "#dfe6f8", rough=.25, metal=.1), paint("#f2f5ff", rough=.2, metal=.1)]
    blue = [paint(k, "#7fe0ff", (.3, 2.2), .12, 0, .6, 1) for k in ("#38b6ff", "#0f6fe0")]
    g = [gold(k) for k in (0, 1, 2)]
    sweep(bend([(0, .10, .22, .22, .13), (0, .40, .25, .25, .13), (0, .85, .27, .27, .12), (0, 1.30, .34, .34, .11)], 5) +
        [(0, 1.32, .34, .34, .11), (0, 1.62, .22, .22, .08), (0, 2.05, 0, 0, .02)], [white[0], white[1], white[2], white[3]])
    # Gold setting with a vein of light in it.
    sweep([(0, .1, .16, .16, .05), (0, .62, .13, .13, .05), (0, .74, .19, .19, .05), (0, .86, .12, .12, .05), (0, 1.30, .11, .11, .05), (0, 1.42, .17, .17, .05), (0, 1.74, 0, 0, .02)],
        [g[0], g[1], g[2], g[1]], RIDGE, .10)
    sweep([(0, .2, .085, .085, .05), (0, 1.25, .075, .075, .05), (0, 1.40, .11, .11, .05), (0, 1.60, 0, 0, .02)], blue, ROOF, .13)
    # The sun behind the guard and its wings.
    star(0, .02, .52, .33, 12, .10, g[0], g[1], -.02, math.pi / 12)

    def wing(s):
        for i, (ang, length, w) in enumerate(((.72, 1.12, .125), (1.06, 1.06, .13), (1.40, .92, .125), (1.74, .74, .115), (2.10, .54, .10))):
            pair = [white[0], paint("#9db4e6", rough=.3, metal=.1)]
            feather(s * .14, .0, s * ang, length, w, pair, .06 + i * .035, -s * .42)
        for i, (ang, length) in enumerate(((.9, .56), (1.3, .52), (1.7, .44), (2.1, .34))):
            feather(s * .12, .0, s * ang, length, .085, [g[0], g[1]] if s > 0 else [g[0], g[2]], .20 + i * .02, -s * .5)
    both(wing)
    lathe([(.27, -.1), (.27, .04), (.22, .10), (0, .10)], g[1], (0, 0), .24, True)
    gem(0, 0, .205, .205, "#22a8ff", .33, 8, .6, .6)
    lathe([(.09, -1.0), (.125, -.62), (.10, -.2)], paint("#2a4fb0", rough=.4, metal=.1))
    wrap(-.95, -.28, .118, .03, 3.5, g[1])
    for z, r in ((-.27, .17), (-.98, .17)):
        lathe([(.09, -.05), (r, -.04), (r + .02, 0), (r, .04), (.09, .05)], g[1], (0, z))
    for s in (-1, 1):
        feather(0, -1.02, s * 2.0, .36, .075, [g[0], g[1]], .02, s * .9)
    gem(0, -1.22, .13, .18, "#22a8ff", .06, 6, .6, .6)
    # Pieces floating free.
    for x, z, k in ((-.52, 1.26, 1.15), (.52, 1.26, 1.15), (-.42, 1.70, .8), (.42, 1.70, .8)):
        gem(x, z, .065 * k, .15 * k, "#39b8ff", .1, 4, .6, .7)
    sparkle(-.72, 1.12, .11, "#fff0a8")
    sparkle(.30, 1.92, .13, "#fff0a8")
    shoot("sword_legendary", 42, halo=(1, .86, .42), halo_strength=.7)


# ---------------------------------------------------------------- daggers

def dagger_common():
    skin = [paint("#6f7783", rough=.5), paint("#98a1ad", "#b4bdc8", rough=.5), paint("#a9b2bd", "#c3ccd6", rough=.5), paint("#ffffff", rough=.35, metal=0, glow=.25)]
    sweep(bend([(0, .02, .20, .20, .10), (.0, .3, .20, .27, .10), (.02, .65, .20, .33, .10), (.0, .95, .18, .30, .08)], 5) +
        [(-.04, 1.12, .13, .22, .07), (-.13, 1.32, .06, .10, .04), (-.24, 1.48, 0, 0, .02)], skin, ((-1, .35), (-.72, .9), (0, 1), (.62, .85), (1, 0)))
    wire(bend([(-.07, .10, .26), (-.05, .10, .62), (-.08, .085, .98)]), .022, paint("#5d6571", rough=.6))
    wood, wood2 = paint("#b8763e", rough=.7, metal=0), paint("#8a4f28", rough=.7, metal=0)
    sweep(bend([(0, -.08, .15, .15, .13), (0, -.3, .13, .16, .14), (.02, -.6, .15, .13, .14), (.0, -.86, .19, .17, .14), (-.03, -.98, .13, .13, .10)]),
        [wood, wood, wood2, wood2], ((-1, 0), (-.75, .75), (0, 1), (.75, .75), (1, 0)))
    for z in (-.38, -.70):
        rivet(.01, z, .055, paint("#e6d3a8", rough=.4), .135)
    lathe([(.17, -.10), (.23, -.07), (.24, .0), (.23, .07), (.17, .10)], paint("#6d7480", rough=.5), (0, -.0), flat=.8)
    cloth, fold = paint("#5f9a58", rough=.9, metal=0), paint("#3f7044", rough=.9, metal=0)
    for i in range(2):
        wire([(-.17, .0, -.13 - i * .1), (-.1, .12, -.15 - i * .1), (0, .16, -.17 - i * .1), (.1, .12, -.18 - i * .1), (.17, .0, -.2 - i * .1)], .062, cloth if i else fold)
    sweep(bend([(.12, -.2, .05, .05, .03), (.34, -.27, .09, .09, .03), (.48, -.45, .10, .10, .03), (.66, -.5, .11, .08, .02)]), [cloth, fold], ROOF, .1)
    shoot("dagger_common", 42)


def dagger_rare():
    e, a, b, c = (paint(k, rough=.25, metal=.3) for k in STEEL)
    sweep(bend([(0, .02, .12, .12, .10), (0, .25, .20, .20, .12), (0, .55, .40, .40, .13)], 5) + [(0, .62, .41, .41, .13), (0, 1.0, .25, .25, .10), (0, 1.55, 0, 0, .02)], [e, a, b, c],
        ((-1, 0), (-.78, .4), (0, 1), (.78, .4), (1, 0)))
    dark = paint("#2f7d6a", rough=.4)
    sweep([(0, .1, .05, .05, .04), (0, .55, .15, .15, .04), (0, 1.12, 0, 0, .02)], [gold(1), gold(0), dark, dark, gold(1), gold(2)],
        ((-1, 0), (-.8, 1), (-.62, .9), (0, .7), (.62, .9), (.8, 1), (1, 0)), .10)
    gem(0, .52, .085, .13, "#1fd67a", .14, 6, .6, .4)
    for s in (-1, 1):
        sweep(bend([(0, -.02, .12, .12, .15), (s * .24, .02, .10, .10, .14), (s * .44, -.10, .08, .08, .11), (s * .50, -.32, 0, 0, .02)]),
            [gold(0), gold(1), gold(2), gold(2)] if s > 0 else [gold(2), gold(1), gold(1), gold(0)])
    rivet(0, -.0, .11, gold(0), .15)
    lathe([(.10, -.85), (.13, -.5), (.11, -.1)], paint("#14463f", rough=.6, metal=0))
    wrap(-.80, -.16, .118, .036, 3, paint("#2fa083", rough=.6, metal=0))
    wrap(-.80, -.16, .118, .036, 3, paint("#2fa083", rough=.6, metal=0), -1)
    lathe([(.10, -.05), (.16, -.04), (.17, 0), (.16, .04), (.10, .05)], gold(1), (0, -.84))
    ring(0, -1.06, .17, .058, gold(1))
    cl, fo = paint("#35c08f", rough=.8, metal=0), paint("#1d8468", rough=.8, metal=0)
    sweep(bend([(.10, -1.14, .05, .05, .03), (.34, -1.10, .09, .09, .03), (.52, -.88, .09, .09, .03), (.74, -.84, .10, .07, .02)]), [cl, fo], ROOF, .02)
    sweep(bend([(.10, -1.14, .04, .04, .03), (.32, -1.24, .07, .07, .03), (.52, -1.14, .08, .06, .02)]), [fo, cl], ROOF, -.02)
    shoot("dagger_rare", 42)


def dagger_epic():
    dark = [paint("#6a5ad0", rough=.3), paint("#4b3da0", "#5f4fc0", rough=.3), paint("#2f2670", "#43378c", rough=.3)]
    edge = [paint("#4fe6d8", "#aafff2", (0, 1.4), .15, 0, .5, 1), paint("#e9fffb", rough=.15, metal=0, glow=.6)]
    silver = [paint("#ffffff", rough=.2), paint("#cfd3f2", rough=.25), paint("#8b8cc4", rough=.3)]
    spine = bend([(0, .0, .16, .18, .12), (.12, .35, .22, .30, .13), (.20, .75, .25, .38, .12), (.10, 1.15, .21, .35, .10), (-.18, 1.48, .10, .20, .06), (-.52, 1.62, 0, 0, .02)], 7)
    sweep(spine, [dark[0], dark[1], dark[2], edge[0], edge[1]], ((-1, .2), (-.75, .8), (0, 1), (.42, .8), (.72, .45), (1, 0)))
    # Barbs along the back.
    for x, z, k in ((-.02, .30, .9), (.05, .66, 1), (.0, 1.0, .8)):
        barb(x, z, k, [silver[0], silver[2]])
    glow = paint("#8dfff2", glow=1.0, metal=0)
    runes([(.06, .36, 0), (.13, .64, 2), (.11, .92, 3)], .07, glow, .13)
    sweep(bend([(0, -.02, .13, .13, .15), (.26, -.06, .12, .12, .15), (.50, .08, .09, .09, .11), (.60, .38, 0, 0, .02)]), [silver[0], silver[1], silver[2], silver[2]], y=.04)
    sweep(bend([(0, -.02, .13, .13, .15), (-.24, .0, .11, .11, .14), (-.42, -.14, .08, .08, .10), (-.46, -.40, 0, 0, .02)]), [silver[2], silver[2], silver[1], silver[0]], y=.04)
    gem(0, -.01, .16, .19, "#ff4fc8", .19, 8, .6, .5)
    grip = bend([(0, -.12, .12, .12, .12), (.04, -.45, .14, .14, .14), (.0, -.82, .12, .12, .12)])
    sweep(grip, paint("#2b2461", rough=.4), ROUND)
    for i in range(4):
        z = -.24 - i * .16
        wire([(-.12, .02, z + .05), (-.05, .12, z + .025), (.03, .15, z), (.11, .12, z - .025), (.17, .02, z - .05)], .034, silver[1])
    ring(-.03, -1.04, .20, .062, silver[1])
    sweep(bend([(-.16, -1.18, .07, .07, .07), (-.28, -1.30, .05, .05, .05), (-.44, -1.32, 0, 0, .02)]), edge[0], ROOF)
    sweep(bend([(.08, -1.21, .07, .07, .07), (.14, -1.36, .05, .05, .05), (.12, -1.52, 0, 0, .02)]), edge[0], ROOF)
    shoot("dagger_epic", 42, halo=(.75, .5, 1), halo_strength=.45)


def dagger_legendary():
    g = [gold(k) for k in (0, 1, 2)]
    white = [paint("#ffffff", rough=.2, metal=.1), paint("#f1f0f8", rough=.2, metal=.1), paint("#dcdcee", rough=.25, metal=.1)]
    red = [paint("#f0123a", "#ff3a3a", (0, 1.6), .2, 0, .3, .5), paint("#a80428", "#dc1430", (0, 1.6), .2, 0, .3, .5)]
    ink = [paint("#3a2f4d", rough=.25), paint("#1c1628", rough=.25)]
    edge = paint("#ffffff", rough=.2, metal=0, glow=.3)
    # Crescent moon hanging behind the blade.
    moon = []
    for i in range(33):
        t = i / 32
        a = math.radians(-190 + 158 * t)
        moon.append((.06 + .80 * math.sin(a), .72 + .80 * math.cos(a), .05 * math.sin(math.pi * t), .30 * math.sin(math.pi * t), .06))
    sweep(moon, [g[0], ink[0], ink[1], g[1]], ((-1, 0), (-.72, .8), (-.1, 1), (.72, .8), (1, 0)), -.18)
    blade = bend([(0, .0, .15, .17, .12), (.12, .35, .23, .33, .13), (.20, .75, .27, .42, .12), (.12, 1.18, .24, .38, .10), (-.12, 1.56, .13, .21, .06), (-.44, 1.86, 0, 0, .02)], 7)
    sweep(blade, [g[2], g[1], red[1], red[0], white[0], white[0], edge],
        ((-1, .3), (-.75, .85), (-.35, 1), (-.08, .8), (.17, .95), (.45, .8), (.76, .5), (1, 0)))
    for x, z, k in ((-.02, .34, .9), (.03, .70, 1), (-.02, 1.06, .85)):
        barb(x - .02, z, k * 1.15, [g[0], g[1]])
    # The guard is a throwing star.
    star(0, -.02, .58, .19, 4, .16, g[0], g[2], .06, math.pi / 4)
    star(0, -.02, .50, .21, 4, .12, ink[0], ink[1], .14)
    lathe([(.20, -.1), (.20, .03), (.17, .07), (0, .07)], g[1], (0, -.02), .22, True)
    gem(0, -.02, .155, .155, "#ff2448", .28, 8, .6, .6)
    lathe([(.10, -.95), (.13, -.6), (.11, -.15)], ink[1])
    wrap(-.92, -.22, .12, .036, 3, g[1])
    wrap(-.92, -.22, .12, .036, 3, paint("#e0143c", rough=.5, metal=0), -1)
    lathe([(.10, -.05), (.17, -.04), (.18, 0), (.17, .04), (.10, .05)], g[1], (0, -.95))
    ring(0, -1.18, .18, .06, g[1])
    silk, fold = paint("#ff3b52", rough=.6, metal=0, glow=.1), paint("#b0102f", rough=.6, metal=0)
    sweep(bend([(.10, -1.24, .05, .05, .03), (.34, -1.10, .11, .11, .03), (.46, -.82, .11, .11, .03), (.70, -.66, .11, .11, .03), (.80, -.36, 0, 0, .02)]), [silk, fold], ROOF, .02)
    sweep(bend([(-.08, -1.28, .05, .05, .03), (-.28, -1.08, .10, .10, .03), (-.34, -.80, .10, .10, .03), (-.54, -.62, .10, .10, .03), (-.60, -.34, 0, 0, .02)]), [fold, silk], ROOF, .02)
    star(-.62, 1.66, .17, .06, 4, .05, edge, ink[0], .1, .3)
    star(.70, 1.36, .13, .045, 4, .05, edge, ink[0], .1, .5)
    sparkle(.36, 1.72, .12, "#ffd0a0")
    shoot("dagger_legendary", 42, halo=(1, .72, .35), halo_strength=.7)


def rust(spots, y=.105):
    """Flat brown stains on a blade: (x, z, r, how long)."""
    old, new = paint("#a4562c", rough=.95, metal=0), paint("#cf7c42", rough=.95, metal=0)
    for x, z, r, k in spots:
        for size, m, up in ((1, old, 0), (.55, new, .006)):
            edge = [(size * r * (1 + .09 * math.sin(3 * a + 9 * z) + .09 * math.sin(5 * a + 4 * z)) * math.cos(a), size * r * k * (1 + .09 * math.sin(3 * a + 9 * z) + .09 * math.sin(5 * a + 4 * z)) * math.sin(a)) for a in (math.tau * i / 14 for i in range(14))]
            bm = bmesh.new()
            bm.faces.new([bm.verts.new((x + p, -y - up, z + q)) for p, q in edge])
            _object(bm, [m])


def beginner_sword():
    # A short blade that nobody has cared for: bitten edges, stains, a grip of rag.
    skin = [paint("#b9b2ac", rough=.7), paint("#8d847e", rough=.75), paint("#75695f", rough=.8), paint("#a79d95", rough=.7)]
    sweep([(0, .0, .27, .27, .10), (0, .42, .26, .26, .10), (0, .50, .17, .26, .10), (0, .60, .26, .26, .10), (0, .98, .25, .25, .09), (0, 1.06, .25, .15, .09),
        (0, 1.16, .24, .24, .09), (0, 1.38, .22, .22, .08), (-.05, 1.60, .10, .10, .04), (-.09, 1.68, 0, 0, .02)], skin)
    rust(((-.08, .24, .10, 1.5), (.10, .78, .09, 1.6), (-.09, 1.24, .10, 1.4), (.08, 1.42, .06, 1.2)))
    iron = [paint("#a0633d", rough=.9, metal=0), paint("#84502f", rough=.9, metal=0), paint("#6a4029", rough=.9, metal=0), paint("#84502f", rough=.9, metal=0)]
    sweep(bend([(-.46, .06, .11, .11, .13), (0, -.02, .11, .11, .16), (.46, -.02, .11, .11, .13)]), iron)
    lathe([(.10, -.86), (.12, -.6), (.11, -.1)], paint("#6b4a34", rough=.9, metal=0))
    wrap(-.82, -.16, .13, .045, 5, paint("#c4ad84", rough=.95, metal=0))
    lathe([(0, -1.05), (.12, -1.03), (.17, -.95), (.14, -.86), (.08, -.84)], iron[1])
    shoot("beginner_sword", 42)


def beginner_knife():
    skin = [paint("#75695f", rough=.8), paint("#958c86", rough=.75), paint("#c2bbb5", rough=.65)]
    sweep([(0, .02, .20, .24, .10), (0, .42, .20, .27, .10), (0, .50, .20, .17, .10), (0, .60, .20, .27, .10), (0, .92, .19, .23, .09), (-.03, 1.16, .14, .13, .06), (-.12, 1.36, 0, 0, .02)],
        skin, ((-1, .4), (-.7, .9), (.25, .9), (1, 0)))
    rust(((-.04, .28, .10, 1.4), (.06, .74, .09, 1.5), (-.06, 1.02, .07, 1.2)))
    wood, dark = paint("#b98550", rough=.85, metal=0), paint("#8d5f37", rough=.85, metal=0)
    sweep(bend([(0, -.06, .15, .15, .13), (0, -.40, .13, .13, .14), (0, -.74, .18, .18, .14), (0, -.90, .11, .11, .10)]), [wood, wood, dark, dark], ((-1, 0), (-.75, .75), (0, 1), (.75, .75), (1, 0)))
    lathe([(.17, -.09), (.22, -.05), (.22, .04), (.17, .08)], paint("#84502f", rough=.9, metal=0), flat=.8)
    wrap(-.40, -.14, .14, .045, 2, paint("#c4ad84", rough=.95, metal=0))
    shoot("beginner_knife", 42)


def beginner_club():
    # A sawn-off branch: thin at the hand, thick at the end.
    bark, light, dark, cut = [paint(c, rough=.9, metal=0) for c in ("#a87446", "#c08c58", "#7f5330", "#e6c48e")]
    sweep(bend([(0, -1.0, .11, .11, .12), (.0, -.4, .13, .13, .14), (-.03, .3, .20, .20, .20), (.04, .95, .30, .30, .28), (.02, 1.40, .35, .35, .32), (0, 1.62, .24, .24, .22)]),
        [light, bark, bark, dark], ((-1, 0), (-.7, .75), (0, 1), (.7, .75), (1, 0)))
    ball(0, 1.62, .21, cut, .04, .35)
    for x, z, r in ((-.30, .92, .11), (.36, 1.22, .13), (.20, .42, .09)):
        ball(x, z, r, bark, .06)
        ball(x * 1.12, z + r * .35, r * .62, cut, .10)
    for a, b in (((-.12, .55), (-.10, .90)), ((.06, .75), (.10, 1.10)), ((-.14, 1.12), (-.12, 1.42))):
        wire([(*a, .22), (*b, .32)], .018, dark)
    cord = paint("#d6c19a", rough=.95, metal=0)
    wrap(-.92, -.30, .14, .045, 6, cord)
    lathe([(0, -1.10), (.12, -1.08), (.16, -1.0), (.12, -.92)], dark)
    shoot("beginner_club", 42)


ALL = (beginner_club, beginner_sword, beginner_knife, rusty_sword, reinforced_sword, sword_epic, sword_legendary, dagger_common, dagger_rare, dagger_epic, dagger_legendary)
for draw in ALL:
    if not ARGS or draw.__name__ in ARGS:
        reset()
        draw()
