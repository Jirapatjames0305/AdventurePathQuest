"""Icons of the staves of the Mage, the potions and the gold."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import random
from math import cos, sin, pi, radians, hypot
import studio
from studio import bpy, Vector, reset, shoot, ARGS

Y = Vector((0, 1, 0))


def hexa(code):
    """sRGB hex to the linear colour that Blender wants."""
    c = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


# --- Materials ---------------------------------------------------------------

def paint(name, *stops, rough=.45, metal=0.0, glow=0.0, coat=0.0, z=None, bump=None, lit=.6):
    """A painted material: the colours run from the side in the shade to the side
    in the light, or from z[0] up to z[1]. A face attribute "shade" shifts it.
    lit: how much of the colour the lamps get, so that they do not bleach it."""
    if name in studio._mats:
        return studio._mats[name]
    m = studio.mat(name, (1, 1, 1), rough, metal, coat=coat)
    t = m.node_tree
    new, link = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    if z:
        coord, split, fac = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeMapRange")
        link(coord.outputs["Object"], split.inputs[0])
        link(split.outputs[2], fac.inputs[0])
        fac.inputs[1].default_value, fac.inputs[2].default_value = z
    else:
        geo, dot, fac = new("ShaderNodeNewGeometry"), new("ShaderNodeVectorMath"), new("ShaderNodeMapRange")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = Vector((-.5, -.42, .75)).normalized()
        link(geo.outputs["Normal"], dot.inputs[0])
        link(dot.outputs["Value"], fac.inputs[0])
        fac.inputs[1].default_value, fac.inputs[2].default_value = -.7, 1
    shade, add = new("ShaderNodeAttribute"), new("ShaderNodeMath")
    shade.attribute_name = "shade"
    link(fac.outputs[0], add.inputs[0])
    link(shade.outputs["Fac"], add.inputs[1])
    ramp = new("ShaderNodeValToRGB")
    link(add.outputs[0], ramp.inputs[0])
    marks = ramp.color_ramp.elements
    tone = lambda code: (*(v * lit for v in hexa(code)), 1)
    marks[0].color, marks[1].color = tone(stops[0]), tone(stops[-1])
    for i, c in enumerate(stops[1:-1], 1):
        marks.new(i / (len(stops) - 1)).color = tone(c)
    link(ramp.outputs[0], b.inputs["Base Color"])
    if glow:
        link(ramp.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow / lit
    if bump:
        coord, noise, node = new("ShaderNodeTexCoord"), new("ShaderNodeTexNoise"), new("ShaderNodeBump")
        size = new("ShaderNodeMapping")
        size.inputs["Scale"].default_value = bump
        link(coord.outputs["Object"], size.inputs[0])
        link(size.outputs[0], noise.inputs["Vector"])
        link(noise.outputs[0], node.inputs["Height"])
        node.inputs["Strength"].default_value = .55
        node.inputs["Distance"].default_value = .05
        link(node.outputs[0], b.inputs["Normal"])
    return m


def light(name, code, power=1.0):
    return studio.mat(name, hexa(code), .5, glow=power)


def glass(name="glass", tint="dff2ff"):
    """Clear in the middle, white at the rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    new, link = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*hexa(tint), 1)
    b.inputs["Emission Strength"].default_value = .35
    b.inputs["Roughness"].default_value = .06
    face, power, mix, clear = (new("ShaderNode" + n) for n in ("LayerWeight", "ValToRGB", "MixShader", "BsdfTransparent"))
    face.inputs[0].default_value = .5
    marks = power.color_ramp.elements
    marks[0].position, marks[0].color = .45, (.02, .02, .02, 1)
    marks[1].position, marks[1].color = .97, (.95, .95, .95, 1)
    marks.new(.78).color = (.16, .16, .16, 1)
    link(face.outputs["Facing"], power.inputs[0])
    link(power.outputs[0], mix.inputs[0])
    link(clear.outputs[0], mix.inputs[1])
    link(b.outputs[0], mix.inputs[2])
    link(mix.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    return m


def gold():
    return paint("gold", "5e2404", "b8650c", "f5a81c", "ffd45e", "fff3b8", rough=.26, metal=.5, glow=.2)


def steel():
    return paint("steel", "2a3552", "61759a", "b4c6dc", "f4faff", rough=.28, metal=.45, glow=.18, lit=.75)


# --- Forms -------------------------------------------------------------------

def mesh(verts, faces, *mats, smooth=False, index=None, shade=None, bevel=0.0, angle=40):
    me = bpy.data.meshes.new("part")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in mats:
        me.materials.append(m)
    if index:
        me.polygons.foreach_set("material_index", index)
    if shade:
        me.attributes.new("shade", "FLOAT", "FACE").data.foreach_set("value", shade)
    ob = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if smooth:
        bpy.ops.object.shade_smooth_by_angle(angle=radians(angle))
    ob.select_set(False)
    if bevel:
        mod = ob.modifiers.new("b", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
    return ob


def loft(rings, *mats, closed=True, **kw):
    """Skin over rings of the same number of points; the ends are closed."""
    n = len(rings[0])
    verts = [v for r in rings for v in r]
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
             for i in range(len(rings) - 1) for j in range(n)]
    if closed:
        faces += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return mesh(verts, faces, *mats, **kw)


def lathe(profile, m, at=(0, 0, 0), n=56, smooth=True, turn=0.0, **kw):
    """profile: (radius, z) from the bottom up, round the Z axis."""
    at = Vector(at)
    return loft([[at + Vector((max(r, .001) * cos(a), max(r, .001) * sin(a), z))
                  for a in (turn + 2 * pi * j / n for j in range(n))] for r, z in profile], m, smooth=smooth, **kw)


def bead(z, r, h, m, bulge=.05, **kw):
    """A turned ring round the shaft."""
    return lathe([(r, z - h / 2), (r + bulge * .7, z - h * .36), (r + bulge, z), (r + bulge * .7, z + h * .36), (r, z + h / 2)], m, angle=70, **kw)


def ball(at, r, m, n=20, squash=(1, 1, 1)):
    ob = lathe([(r * sin(pi * i / 12), -r * cos(pi * i / 12)) for i in range(13)], m, n=n, angle=80)
    ob.scale, ob.location = squash, at
    return ob


def curve(points, n=24):
    """A smooth line through the points (Catmull-Rom)."""
    p = [Vector(q) if len(q) == 3 else Vector((q[0], 0, q[1])) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(n + 1):
        t = i / n * (len(p) - 3)
        k = min(int(t), len(p) - 4)
        t -= k
        a, b, c, d = p[k:k + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def frames(path):
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = t.cross(Y).normalized()
        yield i / (len(path) - 1), p, side, side.cross(t).normalized()


def tube(path, radius, m, n=14, **kw):
    """radius: a number or a function of the way (0..1) and the angle."""
    r = radius if callable(radius) else lambda t, a: radius
    kw.setdefault("smooth", True)
    return loft([[p + (s * cos(a) + d * sin(a)) * r(t, a) for a in (2 * pi * j / n for j in range(n))]
                 for t, p, s, d in frames(path)], m, angle=70, **kw)


def blade(path, width, depth, m, edge=None, cut=.68, y=0.0):
    """A flat curved leaf with a ridge and a lighter edge: feather, horn, ray.
    width: function of the way (0..1)."""
    rings = []
    for t, p, s, d in frames(path):
        w, h = max(width(t), .002), depth * min(1, max(width(t), .002) / max(width(.4), .01) + .15)
        rings.append([p + Y * y + s * (w * a) + Y * (h * b) for a, b in
                      ((-1, 0), (-cut, -.62), (0, -1), (cut, -.62), (1, 0), (cut, .62), (0, 1), (-cut, .62))])
    strips = [1, 0, 0, 1, 1, 0, 0, 1] * (len(rings) - 1) + [0, 0]
    return loft(rings, m, edge or m, index=strips if edge else None)


def leafy(w, peak=.4, tail=0.0):
    """Width of a leaf: from tail*w to w at the peak, then to a point."""
    return lambda t: w * (tail + (1 - tail) * sin(pi / 2 * t / peak)) if t < peak else w * cos(pi / 2 * (t - peak) / (1 - peak)) ** .8


def crystal(a, b, r, m, n=6, waist=.62, foot=.45, seed=0):
    """A long crystal from a to b with a cut point."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    s = t.cross(Y).normalized()
    d = s.cross(t)
    rnd = random.Random(seed)
    ring = lambda k, q: [a + (b - a) * k + (s * cos(v) + d * sin(v)) * r * q for v in (2 * pi * (j + .25) / n for j in range(n))]
    return loft([ring(0, foot * .4), ring(.16, .85), ring(waist, 1), ring(1, .02)], m,
                shade=[rnd.uniform(-.24, .24) for _ in range(3 * n + 2)])


def gem(at, rx, rz, m, n=8, depth=.5, seed=3, turn=0.0, spread=.22):
    """A cut stone that looks at the viewer; drops and diamonds by rx, rz, n."""
    at, rnd = Vector(at), random.Random(seed)
    ring = lambda q, y, half: [at + Vector((sin(a) * rx * q, y * rx * depth, cos(a) * rz * q))
                               for a in (turn + 2 * pi * (j + half) / n for j in range(n))]
    verts = ring(.52, -1, 0) + ring(.8, -.72, .5) + ring(1, -.05, 0) + ring(.55, .7, .5)
    faces = [tuple(range(n))]
    for k in range(3):
        for j in range(n):
            a, b, i = k * n, (k + 1) * n, (j + 1) % n
            if k == 1:
                faces += [(a + j, a + i, b + i), (a + j, b + i, b + j)]
            else:
                faces += [(a + j, a + i, b + j), (a + i, b + i, b + j)]
    return mesh(verts, faces, m, shade=[.02] + [rnd.uniform(-spread, spread) for _ in faces[1:]])


def plate(outline, y, thick, m, bevel=.02):
    """An outline of (x, z) as a plate that looks at the viewer."""
    n = len(outline)
    verts = [(x, y - thick / 2, z) for x, z in outline] + [(x, y + thick / 2, z) for x, z in outline]
    return mesh(verts, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, bevel=bevel)


def star(at, big, small, m, points=4, y=0.0, depth=.3, turn=0.0):
    """A star with raised ridges."""
    x, z = at
    n = points * 2
    ring = [(x + sin(turn + pi * j / points) * (small if j % 2 else big), y, z + cos(turn + pi * j / points) * (small if j % 2 else big)) for j in range(n)]
    h = small * depth * 2
    return mesh(ring + [(x, y - h, z), (x, y + h, z)], [(j, (j + 1) % n, n) for j in range(n)] + [(j, (j + 1) % n, n + 1) for j in range(n)], m)


def helix(r, low, high, turns, start=0.0, n=60):
    return [Vector((r * cos(start + 2 * pi * turns * i / n), r * sin(start + 2 * pi * turns * i / n), low + (high - low) * i / n)) for i in range(n + 1)]


def torus(at, big, small, m, stretch=1.0, lean=0.0):
    """A ring that looks at the viewer, leaning back by `lean` degrees."""
    n, k = 64, 12
    rings = []
    for i in range(n + 1):
        a = 2 * pi * i / n
        rings.append([((big + small * cos(b)) * sin(a), small * stretch * sin(b), (big + small * cos(b)) * cos(a)) for b in (2 * pi * j / k for j in range(k))])
    ob = loft(rings, m, closed=False, smooth=True, angle=70)
    ob.location, ob.rotation_euler.x = at, radians(lean)
    return ob


def mirror(points):
    return [(-p[0], *p[1:]) for p in points]


# --- Staves: foot at z=-1.75, the head round z=.9 ---------------------------

def staff_common():
    wood = paint("wood", "3a1f12", "7a4a28", "a86f3e", "d9a566", rough=.75, bump=(14, 14, 2.2))
    leather = paint("leather", "3c1a12", "74352a", "a4553c", rough=.65)
    cord = paint("cord", "7d6844", "cdb584", "f3e4b8", rough=.8)
    stone = paint("stone", "1f4456", "43809a", "86c2cc", "dcf5ef", rough=.35, glow=.15)
    grain = lambda r: lambda t, a: r(t) * (1 + .09 * sin(3 * a + 7 * t) + .05 * sin(5 * a - 11 * t))
    tube(curve([(.03, -1.75), (-.05, -1.2), (.05, -.6), (-.03, -.1), (0, .22)], 40), grain(lambda t: .17 + .05 * t ** 3), wood, n=24)
    # Three roots that hold a plain stone.
    for path, r, y in (([(-.03, .05), (-.36, .3), (-.66, .75), (-.55, 1.28), (-.16, 1.5), (.1, 1.36)], .15, 0),
            ([(.03, .05), (.38, .28), (.62, .65), (.6, 1.08), (.38, 1.27)], .135, 0),
            ([(0, .1), (.05, .3), (-.05, .5), (-.12, .66)], .11, -.3)):
        tube([p + Y * y * min(1, i / 9) for i, p in enumerate(curve(path, 26))], grain(lambda t, r=r: r * (1 - .72 * t ** 1.6)), wood, n=18)
    tube(curve([(-.62, .95), (-.84, 1.1), (-.9, 1.32)], 8), lambda t, a: .07 * (1 - .7 * t), wood)
    gem((.0, 0, .82), .47, .51, stone, n=7, depth=.75, seed=5)
    tube(helix(.185, -.12, .16, 4), .042, cord)
    # The grip of leather and a strip of cloth.
    lathe([(.17, -1.0), (.2, -.97), (.2, -.48), (.17, -.45)], leather)
    tube(helix(.2, -.95, -.5, 4), .022, cord)
    cloth = paint("cloth", "5b1a1e", "a63a34", "dc6a4e", rough=.85)
    blade(curve([(.12, .02), (.4, -.1), (.5, -.36), (.72, -.52)], 14), lambda t: .1 + .05 * t, .03, cloth, y=-.12)
    blade(curve([(.12, .0), (.27, -.2), (.3, -.5), (.44, -.72)], 14), lambda t: .09 + .04 * t, .03, cloth, y=-.16)
    shoot("staff_common", 42)


def staff_rare():
    brass, metal = gold(), steel()
    wood = paint("dark wood", "1d1430", "3a2a5c", "6450a0", "a596e0", rough=.35, coat=.6)
    ruby = paint("ruby", "4a0018", "a00428", "f01c34", "ff5a3c", "ffc89a", rough=.08, glow=.4, coat=1)
    lathe([(.13, -1.5), (.145, -.6), (.16, .1)], wood)
    lathe([(.02, -1.86), (.1, -1.72), (.17, -1.55), (.17, -1.46), (.13, -1.42)], brass, n=8, smooth=False)
    for z, r, h in ((-1.05, .13, .12), (-.42, .14, .12), (.06, .15, .1)):
        bead(z, r, h, brass, .07)
    tube(helix(.145, -.98, -.48, 3), .02, brass)
    # A cup, and a crescent of steel edged with brass round the ruby.
    lathe([(.14, .06), (.2, .12), (.3, .26), (.33, .3), (.26, .32)], brass, n=8, smooth=False)
    for s in (1, -1):
        way = [(s * x, z) for x, z in ((.02, .2), (.42, .26), (.72, .58), (.76, 1.0), (.58, 1.38), (.4, 1.6))]
        blade(curve(way, 26), lambda t: .2 * (1 - t) ** .55 * (.75 + .5 * sin(pi * t)), .12, metal, brass, .62)
        blade(curve([(s * .68, .62), (s * .92, .6), (s * 1.08, .78)], 10), lambda t: .1 * (1 - t) ** .7, .06, brass, y=-.02)
        ball((s * .73, -.12, .86), .06, ruby)
        blade(curve([(s * .1, .2), (s * .3, .42), (s * .34, .64)], 10), lambda t: .075 * (1 - t * .7), .07, brass, y=-.26)
    gem((0, 0, .92), .47, .56, ruby, n=8, depth=.62, seed=4)
    torus((0, .04, .92), .5, .045, brass)
    plate([(0, .5), (.11, .3), (0, .08), (-.11, .3)], -.33, .08, brass, .03)
    gem((0, -.37, .3), .06, .11, ruby, n=4)
    shoot("staff_rare", 42)


def staff_epic():
    dark = paint("night", "0a0726", "1a1250", "3a2a9c", "7d6cf0", rough=.3, coat=.7, glow=.1)
    silver = paint("silver", "7a68b8", "c4b8f0", "efe8ff", "ffffff", rough=.25, metal=.2, glow=.4, lit=.7)
    teal = paint("teal", "02306a", "0478a8", "06d6d0", "6cffe4", "ffffff", rough=.08, glow=.75, coat=1)
    rune = light("rune", "4dffe4", 1.6)
    lathe([(.11, -1.45), (.14, -.6), (.15, .1)], dark, n=8, smooth=False)
    crystal((0, 0, -1.35), (0, 0, -1.98), .17, teal, waist=.35, seed=2)
    for s in (1, -1):
        blade(curve([(s * .05, -1.3), (s * .2, -1.45), (s * .16, -1.72)], 10), lambda t: .09 * (1 - t) ** .7, .07, silver)
    for z in (-1.28, -.86, -.3, .08):
        bead(z, .14, .11, silver, .06, n=8)
    for i, z in enumerate((-.72, -.58, -.44)):
        plate([(0, z + .055), (.05, z), (0, z - .055), (-.05, z)], -.145, .03, rune, .004)
    # Two horns of unequal height, with thorns, hold the crystals.
    for way, w in ((((.02, .05), (-.5, .12), (-.88, .55), (-.86, 1.15), (-.42, 1.72), (-.02, 1.95)), .24),
            (((.02, .05), (.46, .1), (.78, .42), (.82, .86), (.62, 1.22), (.42, 1.36)), .21)):
        blade(curve(way, 30), lambda t, w=w: w * (1 - t) ** .6 * (.7 + .6 * sin(pi * min(1, t * 1.1))), .15, dark, silver, .66)
    for way, w in ((((-.8, .5), (-1.1, .5), (-1.32, .75)), .13), (((-.9, .95), (-1.16, 1.05), (-1.24, 1.36)), .12),
            (((-.7, 1.38), (-.86, 1.6), (-.8, 1.86)), .1), (((.7, .4), (.98, .34), (1.2, .54)), .13), (((.8, .84), (1.02, .92), (1.1, 1.18)), .1)):
        blade(curve(way, 10), lambda t, w=w: w * (1 - t) ** .7, .08, dark, silver, .5, y=.03)
    crystal((0, 0, .28), (.02, 0, 1.62), .29, teal, seed=11)
    crystal((-.12, .06, .34), (-.44, .06, 1.16), .17, teal, seed=7)
    crystal((.14, .06, .34), (.46, .06, 1.02), .16, teal, seed=8)
    blade(curve([(-.36, .24), (0, .16), (.36, .24)], 12), lambda t: .13 * sin(pi * (t * .8 + .1)), .12, silver, y=-.24)
    gem((0, -.36, .2), .12, .16, teal, n=6)
    for a, b, r in (((.5, 0, 1.52), (.62, 0, 1.86), .08), ((.22, 0, 1.82), (.27, 0, 2.1), .06), ((.86, 0, 1.36), (.94, 0, 1.58), .055)):
        crystal(a, b, r, teal, waist=.5, foot=.5, seed=4)
    shoot("staff_epic", 42, halo=hexa("9dfff0"), halo_strength=.45)


def staff_legendary():
    au = gold()
    white = paint("ivory", "8078b4", "cfc8ea", "fbf5f4", "ffffff", rough=.3, coat=.5, glow=.25, lit=.72)
    sky = paint("sky", "04188c", "0a52e0", "1ea4ff", "7fe4ff", "ffffff", rough=.06, glow=.5, coat=1)
    lathe([(.15, -1.45), (.17, -.6), (.18, .1)], white)
    for k in (0, pi):
        tube(helix(.17, -1.3, -.1, 2, k), .035, au)
    lathe([(.15, -1.5), (.24, -1.44), (.24, -1.34), (.15, -1.28)], au, n=8, smooth=False)
    crystal((0, 0, -1.45), (0, 0, -2.02), .18, sky, waist=.35, seed=2)
    for s in (1, -1):
        blade(curve([(s * .1, -1.38), (s * .34, -1.5), (s * .32, -1.8)], 10), lambda t: .12 * (1 - t) ** .7, .08, au)
    bead(-.1, .18, .15, au, .09)
    bead(.1, .19, .11, au, .06)
    # The sun: rays above a ring with the great stone.
    c = .84
    for deg, far in ((-54, .9), (-36, 1.02), (-18, 1.0), (0, 1.08), (18, 1.0), (36, 1.02), (54, .9)):
        a = radians(deg)
        blade([Vector((sin(a) * r, .1, c + cos(a) * r)) for r in (.45, .6, .8, far)], lambda t: .15 * (1 - t) + .004, .08, au)
    torus((0, 0, c), .58, .09, au, 1.3)
    torus((0, -.07, c), .58, .032, white, 2.6)
    gem((0, -.02, c), .51, .51, sky, n=10, depth=.62, seed=6)
    # Wings of white feathers that rise beside the sun, gold at the edge.
    for s in (1, -1):
        for i, (deg, length) in enumerate(((86, 1.62), (69, 1.46), (52, 1.26), (34, 1.04), (14, .8))):
            a = radians(deg)
            x, z = .5 + .05 * i, c - .06 - .12 * i
            tip = (x + cos(a) * length * .9, z + sin(a) * length)
            mid = (x + cos(a - .6) * length * .55, z + sin(a - .6) * length * .5)
            blade(curve([(s * x, z), (s * mid[0], mid[1]), (s * tip[0], tip[1])], 16), leafy(.17, .6, .5), .08, white, au, .72, y=.2 - .08 * i)
        for i, (deg, length) in enumerate(((66, .62), (40, .52))):
            a = radians(deg)
            x, z = .56 + .03 * i, c - .16 - .16 * i
            blade(curve([(s * x, z), (s * (x + cos(a - .4) * length * .55), z + sin(a - .4) * length * .5), (s * (x + cos(a) * length), z + sin(a) * length)], 12),
                  leafy(.12, .5, .5), .07, au, y=-.26 - .03 * i)
        blade(curve([(s * .05, .1), (s * .34, .1), (s * .56, .3)], 12), lambda t: .15 * (1 - t) ** .6, .12, au, y=-.14)
    gem((0, -.24, .2), .14, .2, sky, n=6)
    # Free in the air: a star over the sun and sparks.
    star((0, 2.36), .3, .1, au, y=0)
    gem((0, -.1, 2.36), .09, .09, sky, n=6)
    for s in (1, -1):
        gem((s * .3, 0, 2.02), .08, .15, sky, n=4)
    shoot("staff_legendary", 42, halo=hexa("fff6cc"), halo_strength=.7)


# --- Potions ----------------------------------------------------------------

def petal(way, a, width, m):
    """A pointed leaf that lies on a round body, seen from the angle a."""
    side, out = Vector((-sin(a), cos(a), 0)), Vector((cos(a), sin(a), 0))
    way = curve(way, 12)
    rows = []
    for i, q in enumerate(way):
        w = max(width(i / (len(way) - 1)), .003)
        rows.append([q - side * w - out * w * .35, q + out * .035, q + side * w - out * w * .35, q - out * .05])
    return loft(rows, m)


def smooth_profile(points, n=40):
    return [(p.x, p.z) for p in curve(points, n)]


def radius_at(profile, z):
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return profile[-1][0]


def shine(profile, a0, a1, z0, z1, m, out=1.012):
    """A bright reflection with round corners, lying on the glass."""
    n, k = 14, 14
    rings = []
    for i in range(n + 1):
        v = i / n * 2 - 1
        half = (1 - abs(v) ** 3.2) ** (1 / 3.2)
        z = (z0 + z1) / 2 + v * (z1 - z0) / 2
        r = radius_at(profile, z) * out
        angles = [radians((a0 + a1) / 2 + half * (a1 - a0) / 2 * (j / k * 2 - 1) - 90) for j in range(k + 1)]
        rings.append([(r * cos(a), r * sin(a), z) for a in angles])
    w = k + 1
    ob = mesh([p for r in rings for p in r], [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n) for j in range(k)], m)
    ob.visible_shadow = False


def bottle(profile, level, colors, top, bubbles, seed=1):
    """Glass, the empty part behind it, the drink with its level, bubbles."""
    clear = glass()
    lathe(profile, clear, n=72, angle=80).visible_shadow = False
    back = paint("empty", "7f9fc4", "b9d4ec", "e2f1ff", rough=.4, glow=.3)
    n = 40
    rings = [[(r * .96 * cos(pi * j / n), r * .96 * sin(pi * j / n), z) for j in range(n + 1)] for r, z in profile]
    w = n + 1
    mesh([p for r in rings for p in r], [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(len(rings) - 1) for j in range(n)], back, smooth=True)
    low = profile[0][1]
    drink = paint("drink", *colors, rough=.5, glow=.75, lit=.4, z=(low, level))
    inside = [(r * .93, low + .03 + (z - low) * .985) for r, z in profile if z < level - .02] + [(radius_at(profile, level) * .93, level)]
    lathe(inside, drink, n=72, angle=60)
    r = inside[-1][0]
    lathe([(r * .001, level + .004), (r * .97, level + .006), (r * .99, level + .002)], light("top", top, .5), n=56)
    rnd = random.Random(seed)
    foam = light("bubble", top, .9)
    for _ in range(bubbles):
        a, z = radians(rnd.uniform(-62, 62) - 90), rnd.uniform(low + (level - low) * .12, level - .06)
        q = radius_at(inside, z) * .985
        ball((q * cos(a), q * sin(a), z), rnd.choice((.025, .035, .05)), foam, 12)
    for _ in range(4):
        a, q = rnd.uniform(0, 6.3), r * rnd.uniform(.3, .85)
        ball((q * cos(a), q * sin(a), level), rnd.choice((.035, .05, .06)), foam, 12)


def cork(z, r, h):
    m = paint("cork", "6b3f20", "b57f48", "e2b77c", "f6dcaa", rough=.85, bump=(9, 9, 9))
    lathe([(r * .9, z), (r * .95, z + h * .4), (r * 1.12, z + h * .5), (r * 1.14, z + h * .9), (r * 1.04, z + h), (0, z + h)], m, n=28)


def heart(size, at):
    x, z = at
    pts = [(16 * sin(a) ** 3, 13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)) for a in (2 * pi * i / 36 for i in range(36))]
    return [(x + p * size / 16, z + q * size / 16) for p, q in pts]


VIEW = (0, -1, .3)


def small_potion():
    p = smooth_profile([(.5, -.86), (.78, -.68), (.93, -.22), (.8, .26), (.44, .54), (.27, .7), (.26, .98)])
    p = [(.01, -.88)] + p
    bottle(p, .16, ("5a0014", "b00018", "f0101c", "ff3a24"), "ff8a72", 9)
    lip = paint("lip", "8fb0d0", "cfe5f7", "ffffff", rough=.1, glow=.3, coat=1)
    bead(.98, .25, .16, lip, .1)
    cork(.92, .24, .42)
    cord = paint("cord", "7d5a34", "d0a468", "f8dfa8", rough=.8)
    tube(helix(.315, .62, .76, 2), .045, cord)
    # A bow, and a paper tag with the heart of healing.
    ball((.1, -.36, .68), .075, cord)
    for s in (1, -1):
        tube(curve([(.1, -.38, .68), (.1 + s * .16, -.44, .78), (.1 + s * .3, -.44, .7), (.1 + s * .2, -.44, .6), (.1, -.4, .67)], 20), .032, cord, n=8)
    tube(curve([(.1, -.4, .66), (.15, -.64, .54), (.19, -.86, .36)], 10), .022, cord, n=8)
    paper = paint("paper", "a8814a", "e6c98c", "fff0c8", rough=.8, glow=.2)
    red = paint("heart", "6c0010", "d8101c", "ff4a3c", rough=.2, glow=.3, coat=1)
    tag = [plate([(-.12, .1), (.12, .1), (.21, 0), (.21, -.42), (-.21, -.42), (-.21, 0)], 0, .05, paper, .015),
           plate(heart(.13, (0, -.2)), -.03, .05, red, .015)]
    for o in tag:
        o.location, o.rotation_euler = (.2, -.93, .32), (radians(-4), radians(-12), radians(10))
    shoot_flask("small_potion", p, (-52, -26, -.25, .22))


def shoot_flask(name, p, big, halo=None):
    white = light("shine", "ffffff", 1.3)
    a0, a1, z0, z1 = big
    shine(p, a0, a1, z0, z1, white)
    shine(p, a0 + 4, a0 + 16, z0 - .26, z0 - .1, white)
    shine(p, 42, 52, z0 - .3, z0 + .12, white)
    shoot(name, 0, VIEW, halo, .55)


def greater_potion():
    au = gold()
    p = smooth_profile([(.42, -.8), (.62, -.7), (.95, -.2), (.86, .2), (.46, .5), (.28, .68), (.27, 1.04)])
    p = [(.01, -.82)] + p
    bottle(p, .2, ("4a0068", "a00088", "ee0498", "ff3cac"), "ff9ad6", 12, 5)
    lathe([(.3, -1.02), (.62, -1.02), (.64, -.94), (.5, -.86), (.52, -.76), (.62, -.68), (.6, -.64)], au, n=64)
    lathe([(.5, .47), (.51, .52), (.37, .62), (.33, .74), (.4, .8), (.4, .88), (.32, .92), (.3, 1.0)], au, n=64)
    bead(1.05, .27, .16, au, .11)
    # Straps down from the collar and a plate with a heart.
    for deg in (-62, 62, 180):
        a = radians(deg - 90)
        way = [Vector((cos(a) * radius_at(p, z) * 1.02, sin(a) * radius_at(p, z) * 1.02, z)) for z in (.5 - i * .075 for i in range(17))]
        tube(way, .042, au, n=8)
    red = paint("heart", "6c0044", "e8106c", "ff5a9c", "ffd0e0", rough=.1, glow=.4, coat=1)
    lathe([(0, 0), (.3, 0), (.33, .03), (.33, .07), (.29, .09), (.27, .06), (0, .06)], au).matrix_world = \
        studio.Vector.to_track_quat(Vector((0, -1, .12)), "Z", "Y").to_matrix().to_4x4()
    bpy.context.object.location = (0, -.93, -.2)
    ob = plate(heart(.19, (0, -.19)), -1.03, .08, red, .03)
    cork(1.1, .24, .1)
    gem((0, 0, 1.4), .3, .3, red, n=8, depth=.8)
    lathe([(.2, 1.1), (.3, 1.14), (.26, 1.2), (.2, 1.24)], au, n=32)
    shoot_flask("greater_potion", p, (-50, -28, -.1, .26))


def elixir():
    au = gold()
    p = smooth_profile([(.2, -.72), (.46, -.6), (.76, -.05), (.8, .3), (.6, .62), (.27, .82), (.22, 1.08)])
    p = [(.01, -.74)] + p
    bottle(p, .42, ("b83000", "f06c00", "ffa600", "ffd21a"), "fff08a", 12, 8)
    sky = paint("sky", "04188c", "0a52e0", "1ea4ff", "7fe4ff", "ffffff", rough=.06, glow=.5, coat=1)
    lathe([(.3, -1.16), (.52, -1.16), (.54, -1.08), (.4, -1.0), (.18, -.9), (.17, -.82), (.3, -.72), (.42, -.58), (.4, -.56)], au, n=64)
    lathe([(.33, .78), (.34, .83), (.27, .9), (.26, .98), (.33, 1.04), (.36, 1.12), (.3, 1.18), (.2, 1.18)], au, n=64)
    # A calyx of gold petals holds the glass.
    leaf = paint("petal", "a85a06", "f2a81c", "ffd868", "fff6c8", rough=.28, metal=.3, glow=.4, z=(-.66, 0))
    for i in range(10):
        a = radians(i * 36 - 90)
        way = [Vector((cos(a) * radius_at(p, z) * k, sin(a) * radius_at(p, z) * k, z)) for z, k in ((-.62, 1.03), (-.5, 1.03), (-.36, 1.03), (-.2, 1.04), (-.08, 1.1))]
        petal(way, a, leafy(.17, .4, .6), leaf)
    white = paint("ivory", "8078b4", "cfc8ea", "fbf5f4", "ffffff", rough=.3, coat=.5, glow=.25, lit=.72)
    for s in (1, -1):
        for i, (deg, length) in enumerate(((68, 1.0), (48, .95), (28, .8), (8, .6))):
            a = radians(deg)
            x, z = .68 + .02 * i, .3 - .11 * i
            blade(curve([(s * x, z), (s * (x + cos(a - .5) * length * .5), z + sin(a - .5) * length * .5), (s * (x + cos(a) * length * .8), z + sin(a) * length)], 14),
                  leafy(.135, .55, .5), .05, white, au, .72, y=.08 - .04 * i)
        blade(curve([(s * .28, .92), (s * .56, .84), (s * .8, .5), (s * .74, .08), (s * .5, -.42)], 20), lambda t: .1 * (1 - .6 * t), .08, au, y=-.12)
    # The stopper: a crown and a stone.
    for i in range(8):
        a = 2 * pi * (i + .5) / 8
        q = Vector((cos(a), sin(a), 0))
        tube([q * .24 + Vector((0, 0, 1.16)), q * .33 + Vector((0, 0, 1.28)), q * .3 + Vector((0, 0, 1.44))], lambda t, _: .06 * (1 - .8 * t), au, n=8)
    gem((0, 0, 1.44), .22, .3, sky, n=8, depth=.8)
    gem((0, -.86, .12), .15, .2, sky, n=6)
    torus((0, -.84, .12), .2, .04, au)
    shoot_flask("elixir", p, (-50, -28, .12, .48), hexa("ffeb9a"))


# --- Gold -------------------------------------------------------------------

def coin(at, face=(0, 0, 1), spin=0.0, r=.62, h=.2):
    au = paint("coin", "7a3204", "d8820c", "ffb91e", "ffdc5c", "fff8c8", rough=.2, metal=.35, glow=.32)
    deep = paint("deep", "7a3000", "c86a06", "f29c12", "ffc234", rough=.35, metal=.3, glow=.18)
    parts = []
    n = 72
    rim = lambda q, z, cog=0: [(cos(a) * r * (q - (cog if j % 4 < 2 else 0)), sin(a) * r * (q - (cog if j % 4 < 2 else 0)), z) for j, a in ((j, 2 * pi * j / n) for j in range(n))]
    H = h / 2
    parts.append(loft([rim(.74, -H * .6), rim(.8, -H), rim(.93, -H), rim(1, -H * .7, .0), rim(1, -H * .55, .035), rim(1, H * .55, .035), rim(1, H * .7, 0), rim(.93, H), rim(.8, H), rim(.75, H * .55)],
                      au, smooth=True, angle=35, closed=False))
    parts.append(lathe([(0, -H * .55), (r * .78, -H * .55), (r * .78, H * .55), (0, H * .55)], deep, n=48))
    five = [(sin(pi * j / 5) * r * (.66 if j % 2 == 0 else .33), cos(pi * j / 5) * r * (.66 if j % 2 == 0 else .33), H * .5) for j in range(10)]
    parts.append(mesh(five + [(0, 0, H * 1.35)], [(j, (j + 1) % 10, 10) for j in range(10)], au))
    q = Vector(face).to_track_quat("Z", "Y").to_matrix().to_4x4()
    turn = studio.bpy.data.objects.new("turn", None)
    bpy.context.scene.collection.objects.link(turn)
    turn.matrix_world = q
    turn.location = at
    for o in parts:
        o.parent = turn
        o.rotation_euler.z = spin


def gold_heap():
    rnd = random.Random(2)
    lean = lambda k=.1: (rnd.uniform(-k, k), rnd.uniform(-k, k), 1)
    # Few and thick, so that it still reads in the line of the purse.
    for (x, y, count) in ((-.5, .5, 5), (.62, .4, 3)):
        for i in range(count):
            coin((x + rnd.uniform(-.06, .06), y + rnd.uniform(-.05, .05), .14 + .285 * i), lean(.04), rnd.uniform(0, 1), .68, .28)
    coin((.42, .3, 1.16), (.45, -.35, .8), .3, .66, .26)
    coin((-.82, -.55, .14), lean(.03), .9, .62, .28)
    coin((.92, -.5, .14), lean(.03), .5, .62, .28)
    coin((.05, -.75, .72), (.1, -1, .3), pi, .84, .28)
    shoot("gold", 0, (0, -1, .55))


ITEMS = {"staff_common": staff_common, "staff_rare": staff_rare, "staff_epic": staff_epic, "staff_legendary": staff_legendary,
         "small_potion": small_potion, "greater_potion": greater_potion, "elixir": elixir, "gold": gold_heap}

for item in ARGS or ITEMS:
    reset()
    ITEMS[item]()
