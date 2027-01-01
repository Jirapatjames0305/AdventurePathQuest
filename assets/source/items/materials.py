"""The icons of what monsters leave behind: gel, wings, fur, claws, crystals.

  Blender -b --factory-startup --python assets/source/items/materials.py -- [names] [--out folder]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
from mathutils import Euler, Matrix, Vector, noise
from studio import ARGS, mat, reset, shoot

V = Vector
PI = math.pi


# --- colours and paint ------------------------------------------------------
def hx(code):
    """'ff8800' as linear colour."""
    c = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def mix(a, b, t):
    t = min(max(t, 0), 1)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def grad(stops, t):
    """stops: [(at, colour), ...]"""
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            return mix(ca, cb, (t - a) / (b - a))
    return stops[-1][1]


def step(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def paint(name, rough=.5, metal=0, glow=0, coat=0, ramp=None, rim=None, clear=0, sheen=0):
    """Takes its colour from the attribute "Col" of the mesh, or from a ramp
    over the angle to the viewer (0 = facing). rim: (colour, amount) at the
    edges. clear: how much one sees through it where it faces the viewer."""
    m = mat(name, (1, 1, 1), rough, metal, 0, coat)
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    face = t.nodes.new("ShaderNodeLayerWeight")
    face.inputs[0].default_value = .5
    if ramp:
        r = t.nodes.new("ShaderNodeValToRGB")
        el = r.color_ramp.elements
        el[0].position, el[0].color = ramp[0][0], (*ramp[0][1], 1)
        el[1].position, el[1].color = ramp[-1][0], (*ramp[-1][1], 1)
        for at, c in ramp[1:-1]:
            el.new(at).color = (*c, 1)
        t.links.new(face.outputs["Facing"], r.inputs[0])
        out = r.outputs[0]
    else:
        a = t.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "Col"
        out = a.outputs["Color"]
    if rim:
        x = t.nodes.new("ShaderNodeMix")
        x.data_type = "RGBA"
        k = t.nodes.new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        k.inputs[1].default_value = rim[1]
        t.links.new(face.outputs["Facing"], k.inputs[0])
        t.links.new(k.outputs[0], x.inputs["Factor"])
        t.links.new(out, x.inputs[6])
        x.inputs[7].default_value = (*rim[0], 1)
        out = x.outputs[2]
    t.links.new(out, b.inputs["Base Color"])
    if glow:
        t.links.new(out, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if clear:
        k = t.nodes.new("ShaderNodeMapRange")
        k.inputs["From Min"].default_value, k.inputs["From Max"].default_value = .1, .75
        k.inputs["To Min"].default_value, k.inputs["To Max"].default_value = 1 - clear, 1
        t.links.new(face.outputs["Facing"], k.inputs["Value"])
        t.links.new(k.outputs[0], b.inputs["Alpha"])
    return m


# --- shapes -----------------------------------------------------------------
def mesh(verts, faces, m, col=None, fcol=None, smooth=True, bevel=0, edge=None, solid=0, sub=0):
    """col: colour of a vertex, list or function(place); fcol: list by face.
    edge: material of the bevels."""
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(m)
    if callable(col):
        col = [col(V(v)) for v in verts]
    if col:
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", [x for c in col for x in (*c, 1)])
    if fcol:
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for p in me.polygons:
            for i in p.loop_indices:
                a.data[i].color = (*fcol[p.index], 1)
    me.polygons.foreach_set("use_smooth", [smooth] * len(faces))
    me.update()
    o = bpy.data.objects.new("o", me)
    bpy.context.scene.collection.objects.link(o)
    if solid:
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset = solid, 0
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 2, "ANGLE", math.radians(25)
        if edge:
            me.materials.append(edge)
            b.material = 1
    if sub:
        o.modifiers.new("u", "SUBSURF").render_levels = sub
        o.modifiers["u"].levels = sub
    return o


def grid(fn, nu, nv, m, col=None, close=False, **more):
    """A surface fn(u, v), both 0..1; close: u goes round."""
    vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + (not close))]
    cs = [col(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + (not close))] if col else None
    w = nu + (not close)
    fs = [(j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    return mesh(vs, fs, m, cs, **more)


def smoothly(points, t):
    """Catmull-Rom through points (numbers or vectors), t 0..1."""
    n = len(points) - 1
    i = min(int(t * n), n - 1)
    f = t * n - i
    p = [points[min(max(k, 0), n)] for k in (i - 1, i, i + 1, i + 2)]
    return (p[1] * 2 + (p[2] - p[0]) * f + (p[0] * 2 - p[1] * 5 + p[2] * 4 - p[3]) * f * f
            + (p[1] * 3 - p[0] - p[2] * 3 + p[3]) * f ** 3) * .5


def frames(points, n, up=V((0, -1, 0))):
    """(place, direction, side, up) at n+1 spots along a smooth path."""
    at = [smoothly(points, i / n) for i in range(n + 1)]
    out = []
    for i, p in enumerate(at):
        d = (at[min(i + 1, n)] - at[max(i - 1, 0)]).normalized()
        up = (up - d * up.dot(d)).normalized()
        out.append((p, d, d.cross(up), up))
    return out


def tube(points, radii, m, col=None, n=48, seg=16, cross=None, up=V((0, -1, 0)), **more):
    """A limb along a smooth path. cross(angle, t): factor of the radius.
    col: a colour attribute function (t, angle)."""
    points = [V(p) for p in points]
    vs, cs, fs = [], [], []
    fr = frames(points, n, up)
    for i, (p, d, s, u) in enumerate(fr):
        t = i / n
        r = max(smoothly(radii, t), .0005)
        for k in range(seg):
            a = 2 * PI * k / seg
            vs.append(p + (s * math.cos(a) + u * math.sin(a)) * r * (cross(a, t) if cross else 1))
            if col:
                cs.append(col(t, a))
    for i in range(n):
        for k in range(seg):
            fs.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    fs += [tuple(reversed(range(seg))), tuple(range(n * seg, n * seg + seg))]
    return mesh(vs, fs, m, cs or None, **more)


def ball(at, r, m, col=None, axis=None, seg=32, **more):
    """An ellipsoid; axis: where its Z looks."""
    r = V(r) if hasattr(r, "__len__") else V((r, r, r))
    q = V(axis).to_track_quat("Z", "Y") if axis is not None else None
    def f(u, v):
        a, b = u * 2 * PI, (v - .5) * PI
        p = V((r.x * math.cos(a) * math.cos(b), r.y * math.sin(a) * math.cos(b), r.z * math.sin(b)))
        return V(at) + (q @ p if q else p)
    return grid(f, seg, seg // 2, m, (lambda u, v: col(f(u, v))) if col else None, close=True, **more)


def blend(balls, m, col=None, voxel=.03, rounds=14):
    """Balls (place, radii) melted together to one soft body."""
    parts = [ball(p, r, m, seg=32) for p, r in balls]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = o = parts[0]
    bpy.ops.object.join()
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = .5, rounds
    whole = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    vs, fs = [v.co.copy() for v in whole.vertices], [tuple(p.vertices) for p in whole.polygons]
    bpy.data.objects.remove(o)
    return mesh(vs, fs, m, col)


def slab(outline, y0, y1, m, edge=None, bevel=.03, wobble=0, seed=0, **more):
    """A block with the given outline in XZ, from y0 (front) to y1."""
    rnd = random.Random(seed)
    n = len(outline)
    w = lambda: rnd.uniform(-wobble, wobble)
    vs = [V((x + w(), y + w(), z + w())) for y in (y0, y1) for x, z in outline]
    fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    fs += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return mesh(vs, fs, m, smooth=False, bevel=bevel, edge=edge, **more)


def fur(tufts, m):
    """tufts: (root, normal, flow, length, width, root colour, tip colour)."""
    vs, fs, cs = [], [], []
    for p, n, f, l, w, c0, c1 in tufts:
        f = (f - n * f.dot(n)).normalized()
        s = f.cross(n) * w
        b = len(vs)
        for go, lift, wide, t in ((-.1, -.02, .8, 0), (.35, .16, 1, .3), (.72, .2, .62, .7)):
            q = p + f * l * go + n * l * lift
            vs += [q - s * wide, q + n * w * .75 * wide, q + s * wide]
            cs += [mix(c0, c1, t - .2), mix(c0, c1, t + .15), mix(c0, c1, t - .2)]
        vs.append(p + f * l + n * l * .16)
        cs.append(c1)
        for k in (0, 3):
            fs += [(b + k, b + k + 1, b + k + 4, b + k + 3), (b + k + 1, b + k + 2, b + k + 5, b + k + 4)]
        fs += [(b + 6, b + 7, b + 9), (b + 7, b + 8, b + 9)]
    return mesh(vs, fs, m, cs)


def star(at, r, m, face=V((0, -1, .1))):
    """A four-pointed twinkle."""
    q = face.to_track_quat("Z", "Y")
    vs = [V(at) + q @ V((math.cos(a) * k, math.sin(a) * k, 0)) for a, k in
          ((i * PI / 4 + PI / 2, r if i % 4 == 0 else r * .72 if i % 2 == 0 else r * .17) for i in range(8))]
    return mesh(vs, [tuple(range(8))], m)


def turn(x=0, y=0, z=0):
    """Turns all that has been built so far."""
    top = bpy.data.objects.new("Turn", None)
    things = [o for o in bpy.context.scene.objects if o.parent is None]
    bpy.context.scene.collection.objects.link(top)
    for o in things:
        o.parent = top
    top.rotation_euler = Euler([math.radians(a) for a in (x, y, z)])
    return top


# --- common -----------------------------------------------------------------
def slime_gel():
    top, low = hx("a8ff5e"), hx("12a04a")
    body = [((0, 0, .1), (.78, .7, .52)), ((-.05, 0, .52), (.52, .48, .4)), ((.05, 0, .86), (.26, .25, .28)), ((.16, 0, 1.1), (.13, .13, .15)),
            ((-.72, -.2, -.2), (.36, .32, .2)), ((.75, -.15, -.2), (.38, .32, .2)), ((.2, -.6, -.22), (.42, .3, .18)), ((-.35, -.5, -.22), (.34, .3, .18)),
            ((0, 0, -.2), (.9, .7, .2))]
    blend(body, paint("jelly", .06, coat=1, clear=.62, glow=.12), lambda p: mix(low, top, (p.z + .3) / 1.3))
    core = [((x * .78, y * .78, (z - .1) * .78 + .06), tuple(k * .74 for k in r)) for (x, y, z), r in body]
    blend(core, paint("core", .5, glow=.35), lambda p: grad([(0, hx("0c8a48")), (.45, hx("2fcf4e")), (1, hx("d4ff6a"))], (p.z + .3) / 1.1 - p.x * .15))
    bubble = paint("bubble", .1, coat=1, glow=.5, ramp=[(0, hx("8dff7a")), (.45, hx("c8ff9c")), (.8, hx("ffffff"))])
    for x, y, z, r in ((-.32, -.55, .3, .12), (.3, -.62, .12, .15), (.02, -.5, .6, .085), (.42, -.42, .47, .07), (-.12, -.7, .02, .07), (-.5, -.45, .05, .065), (.12, -.4, .85, .05)):
        ball((x, y, z), r, bubble)
    drop = paint("drop", .06, coat=1, glow=.25)
    ball((.86, -.1, .72), (.15, .15, .16), drop, lambda p: mix(low, top, (p.z - .5) / .35))
    ball((-.82, -.1, .5), (.1, .1, .11), drop, lambda p: mix(low, top, (p.z - .35) / .3))
    shoot("slime_gel", view=(.1, -1, .28))


def bat_wing():
    skin = paint("skin", .42, coat=.25, sheen=.3, glow=.1)
    bone = paint("bone", .35, coat=.5)
    deep, mid, warm = hx("3a1466"), hx("8a35c4"), hx("f07ac0")
    wrist = V((-.42, 0, .92))
    fingers = [[wrist, V((.25, -.1, 1.12)), V((.85, -.05, .82)), V((1.22, 0, .12))],
               [wrist, V((.12, -.13, .72)), V((.5, -.1, .2)), V((.68, 0, -.55))],
               [wrist, V((-.2, -.13, .5)), V((-.05, -.1, -.1)), V((-.02, 0, -.88))],
               [wrist, V((-.5, -.1, .4)), V((-.6, -.06, -.1)), V((-.66, 0, -.66))],
               [wrist, V((-.75, 0, .55)), V((-1.0, 0, .2)), V((-1.12, 0, -.2))]]
    for k, (a, b) in enumerate(zip(fingers, fingers[1:])):
        def f(u, v, a=a, b=b):
            t = v * (1 - .3 * math.sin(PI * u) ** .8)
            p = smoothly(a, t).lerp(smoothly(b, t), u)
            fold = math.sin(PI * u) * .2 + .022 * math.sin(u * PI * 6) * v
            return p + V((0, fold * min(v * 2, 1), 0))
        def c(u, v):
            e = math.sin(PI * u)
            vein = abs(math.sin(v * 13 + 3 * abs(u - .5) + noise.noise((u * 3, v * 4, k)) * 2))
            base = mix(deep, mix(mid, warm, v ** 1.6 * .95), .25 + .75 * e ** .7)
            return mix(base, deep, .45 * (1 - step(0, .16, vein)) + .5 * step(.96, 1, v))
        grid(f, 28, 48, skin, c, solid=.025)
    pale, dark = hx("d9b8f0"), hx("5a2a8c")
    for k, f in enumerate(fingers[:4]):
        knots = lambda a, t: 1 + .4 * math.exp(-((t - .36) / .035) ** 2) + .35 * math.exp(-((t - .7) / .03) ** 2)
        tube(f, [.07, .055, .042, .012], bone, lambda t, a: mix(pale, dark, t * .9), n=80, cross=knots)
    # The arm, thick and strong, with a thumb claw at the wrist.
    tube([wrist, V((-.8, -.04, .6)), V((-1.08, -.04, .22)), V((-1.2, -.02, -.26))], [.1, .1, .12, .15], bone,
         lambda t, a: mix(pale, hx("8a55c0"), t), n=50, seg=24, cross=lambda a, t: 1 + .25 * math.exp(-((t - 1) / .1) ** 2))
    ball(wrist, .135, bone, lambda p: pale)
    tube([wrist + V((0, -.03, .05)), wrist + V((-.1, -.06, .25)), wrist + V((-.02, -.1, .42)), wrist + V((.16, -.12, .5))], [.1, .085, .05, .003], paint("claw", .2, coat=1),
         lambda t, a: grad([(0, hx("6b4a3a")), (.4, hx("f0dcb0")), (1, hx("fffbe8"))], t))
    shoot("bat_wing", view=(.18, -1, .1))


def mushroom_cap():
    red = paint("red", .22, coat=.7, rim=(hx("ff6a3a"), .35))
    cream = paint("cream", .6, sheen=.3)
    def dome(a, k):
        """k 0 (top) .. 1 (rim)"""
        r, z = math.sin(k * PI / 2) ** .92, .74 * math.cos(k * PI / 2) ** .8
        w = 1 + .035 * math.sin(a * 3 + 1) * k
        return V((r * w * math.cos(a), r * w * math.sin(a), z + .03 * math.sin(a * 2) * k))
    under = [(1, 0), (1.02, -.06), (.97, -.1), (.9, -.06), (.55, .05), (.2, .08)]
    def cap(u, v):
        a = u * 2 * PI
        if v < .7:
            return dome(a, v / .7)
        r, z = smoothly([V(p) for p in under], (v - .7) / .3)
        q = dome(a, 1)
        return V((q.x * r, q.y * r, q.z + z))
    grid(cap, 96, 60, red, lambda u, v: grad([(0, hx("ff3a2e")), (.45, hx("e01b26")), (.7, hx("a80c22")), (.76, hx("f2d3b0")), (1, hx("c98f70"))], v), close=True)
    vs, fs, cs = [], [], []
    for i in range(44):
        a, b = 2 * PI * i / 44, len(vs)
        d, s = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)) * .017
        for k in range(9):
            r = .2 + .76 * k / 8
            z = -.03 - .12 * math.sin(PI * (k / 8) ** .8)
            for side, h in ((-1, .16), (-.7, 0), (.7, 0), (1, .16)):
                vs.append(d * r + s * side * (.5 + k / 8) + V((0, 0, z + h + .02)))
                cs.append(mix(hx("fff0d2"), hx("b5785e"), h * 6))
        fs += [(b + k * 4 + j, b + k * 4 + j + 1, b + k * 4 + j + 5, b + k * 4 + j + 4) for k in range(8) for j in range(3)]
    mesh(vs, fs, cream, cs)
    # The stem, torn off below, with its ragged skirt.
    tube([V((0, 0, .1)), V((.01, 0, -.25)), V((.05, 0, -.55)), V((.1, 0, -.82))], [.2, .19, .23, .3], cream,
         lambda t, a: mix(hx("fff3da"), hx("d9b48c"), t * .8 + .15 * math.sin(a * 9)), seg=48, cross=lambda a, t: 1 + .035 * math.sin(a * 9 + t * 3) + (.1 * math.sin(a * 5) * step(.85, 1, t)))
    grid(lambda u, v: V((math.cos(u * 2 * PI) * (.19 + .2 * v ** .7), math.sin(u * 2 * PI) * (.19 + .2 * v ** .7), -.18 - .2 * v * v + .03 * v * math.sin(u * 2 * PI * 8))),
         96, 10, cream, lambda u, v: mix(hx("fff6e2"), hx("f0cfa6"), v), close=True, solid=.03)
    dot = paint("dot", .5, sheen=.2)
    for a, k, r in ((-95, .42, .17), (-50, .66, .13), (-140, .7, .15), (-20, .36, .11), (-88, .84, .10), (-170, .42, .12), (20, .72, .1), (90, .15, .13), (-118, .12, .08), (-68, .1, .0),
                    (-28, .92, .085), (-168, .93, .08), (-60, .93, .06), (160, .7, .1), (-118, .95, .06)):
        if r:
            p = dome(math.radians(a), k)
            e = .01
            n = (dome(math.radians(a) + e, k) - p).cross(dome(math.radians(a), k + e) - p).normalized()
            n = -n if n.dot(p) < 0 else n
            ball(p, (r, r * .9, r * .42), dot, lambda q: mix(hx("e8d2c0"), hx("fffdf4"), (q - p).dot(n) / r * 2.5), axis=n)
    turn(-27, 14, 0)
    shoot("mushroom_cap", view=(0, -1, .02))


def wolf_pelt():
    rnd = random.Random(4)
    hair = paint("hair", .75, sheen=.5)
    hide = paint("hide", .7)
    dark, grey, pale = hx("3f4656"), hx("8b94a6"), hx("e9edf2")
    R, L = .5, .92
    cords = (-.42, .42)
    def body(x):
        return R * (1 - .24 * sum(math.exp(-((x - c) / .09) ** 2) for c in cords)) * (1 - .12 * step(.75, 1.0, abs(x) / L))
    grid(lambda u, v: V(((v * 2 - 1) * L, math.cos(u * 2 * PI) * body((v * 2 - 1) * L), math.sin(u * 2 * PI) * body((v * 2 - 1) * L))), 48, 60, hair, lambda u, v: dark, close=True)
    tufts = []
    for i in range(3400):
        x, a = rnd.uniform(-L, L), rnd.uniform(0, 2 * PI)
        if min(abs(x - c) for c in cords) < .06:
            continue
        n = V((0, math.cos(a), math.sin(a)))
        back = step(.1, .9, n.z + noise.noise((x * 2, a, 0)) * .5)   # dark along the back
        tone = mix(pale, grey, back + rnd.uniform(-.15, .15))
        away = sum((x - c) * math.exp(-((x - c) / .2) ** 2) for c in cords)
        flow = V((away * 2.5 + rnd.uniform(-.35, .35) + .25 * x, math.sin(a), -math.cos(a)))
        tufts.append((V((x, 0, 0)) + n * body(x), n, flow, rnd.uniform(.17, .3), rnd.uniform(.022, .04), mix(tone, dark, .55), mix(tone, pale, rnd.uniform(.1, .5))))
    # The end: a spiral of soft leather, edged with fur.
    for s in (1, -1):
        turns = 2.6
        def coil(t):
            a = -t * turns * 2 * PI + 1.2
            return a, .05 + (R * .86 - .05) * t
        def end(u, v):
            a, r = coil(u)
            return V((s * (L + .02 + .05 * (1 - u) - v * .3), math.cos(a) * r, math.sin(a) * r))
        grid(end, 220, 4, hide, lambda u, v: mix(hx("e8b98a"), hx("a8683f"), v * 1.5), solid=.055)
        grid(lambda u, v: V((s * (L - .1), math.cos(u * 2 * PI) * R * .85 * v, math.sin(u * 2 * PI) * R * .85 * v)), 32, 4, hide, lambda u, v: hx("4a2c22"), close=True)
        for i in range(260):
            a = rnd.uniform(0, 2 * PI)
            n = V((0, math.cos(a), math.sin(a)))
            tufts.append((V((s * (L - .06), 0, 0)) + n * R * .87, n, V((s, 0, 0)) + n * .2 + V((0, rnd.uniform(-.4, .4), rnd.uniform(-.4, .4))), rnd.uniform(.14, .26), rnd.uniform(.025, .04), grey, pale))
    # The tail hangs down over the front.
    tail = [V((.02, -.4, .3)), V((.0, -.66, -.1)), V((.1, -.74, -.5)), V((.38, -.74, -.82)), V((.72, -.7, -.86))]
    fat = [.12, .17, .23, .2, .05]
    tube(tail, fat, hair, lambda t, a: dark)
    for p, d, s, u in frames(tail, 90):
        t = len([0 for q in tufts if len(q) == 8]) / 90
    fr = frames(tail, 60)
    for i in range(1000):
        k = rnd.randrange(0, 59)
        p, d, s, u = fr[k]
        a, t = rnd.uniform(0, 2 * PI), k / 60
        n = s * math.cos(a) + u * math.sin(a)
        tone = grad([(0, grey), (.55, mix(grey, dark, .35)), (.72, mix(grey, pale, .6)), (1, hx("ffffff"))], t + rnd.uniform(-.06, .06))
        tufts.append((p + n * smoothly(fat, t), n, d + n * .25, rnd.uniform(.2, .32), rnd.uniform(.025, .042), mix(tone, dark, .4), mix(tone, pale, .35)))
    fur(tufts, hair)
    strap = paint("strap", .45, coat=.3)
    for c in cords:
        for off in (-.035, .035):
            ring = [V((c + off, math.cos(a) * (body(c) + .03), math.sin(a) * (body(c) + .03))) for a in (i * PI / 12 for i in range(25))]
            tube(ring, [.034] * 25, strap, lambda t, a: mix(hx("a8551f"), hx("5e2a10"), .5 + .5 * math.sin(t * 150 + a)), n=96, seg=10, up=V((1, 0, 0)))
        k = V((c, -body(c) * .82 - .06, body(c) * .62))
        ball(k, (.085, .06, .075), strap, lambda p: hx("a8551f"))
        for s in (-1, 1):
            tube([k, k + V((s * .12, -.1, .06)), k + V((s * .22, -.11, -.06)), k + V((s * .2, -.12, -.24))], [.03, .032, .03, .02], strap, lambda t, a: mix(hx("a8551f"), hx("d8843a"), t), seg=8)
    turn(0, 0, -34)
    shoot("wolf_pelt", view=(0, -1, .42))


def beetle_shell():
    green = paint("wing", .16, metal=.55, coat=1, glow=.06, ramp=[(0, hx("2fe08a")), (.3, hx("12b86a")), (.52, hx("0a9a9a")), (.72, hx("4a50d8")), (.9, hx("e05ac8"))])
    gold = mat("rim", hx("ffc65a"), .25, 1)
    dark = mat("dark", hx("123a3c"), .3, .4, coat=1)
    ends = lambda u: max(math.sin(PI * min(u, 1) ** .72), 0) ** .55
    for s in (-1, 1):
        def shell(u, v, s=s, lift=0):
            """u over the back from the seam outwards, v from shoulder to tip"""
            a = u * PI
            w, d = .74 * ends(v), .52 * ends(v)
            groove = .035 * abs(math.sin(a * 3.5)) ** .6 * ends(v)
            x = w * (1 - math.cos(a)) / 2
            y = -(d + groove + lift) * math.sin(a) ** .8 if 0 < u < 1 else 0
            z = .85 - 1.75 * v - .1 * math.cos(a) * (1 - v)
            q = Matrix.Rotation(s * math.radians(-13), 3, "Y") @ V((s * (x + .01), y, z - .85))
            return q + V((s * .05, 0, .72))
        grid(shell, 80, 60, green, solid=.035)
        edge = [shell(1, i / 24) for i in range(25)]
        tube(edge, [.036] * 25, gold, n=96, seg=10)
        edge = [shell(0, i / 24) for i in range(25)]
        tube(edge, [.03] * 25, gold, n=96, seg=10)
        # Thorns at the shoulder.
        for u, v, l in ((.62, .13, .42), (.8, .3, .26)):
            p = shell(u, v)
            o = V((s * .75, -.35, .75 if v < .2 else .3)).normalized()
            tube([p - o * .06, p + o * l * .5, p + o * l + V((0, 0, l * .35))], [.1 * l / .4 + .02, .06, .002], gold)
    # The shield of the neck, and the dark body between the wing cases.
    def neck(u, v):
        a, b = (u - .5) * PI, v
        w = .6 * (1 - .35 * b * b)
        return V((math.sin(a) * w, -.42 * math.cos(a) * math.sin(PI * (.12 + .8 * b)) ** .6, .72 + .4 * b - .12 * math.sin(a) ** 2))
    grid(neck, 48, 24, green, solid=.05)
    for v in (0, 1):
        tube([neck(i / 24, v) for i in range(25)], [.036] * 25, gold, n=72, seg=10)
    ball((0, .05, 0), (.42, .16, .75), dark)
    ball((0, -.1, 1.12), (.27, .22, .16), dark)
    for s in (-1, 1):
        tube([V((s * .1, -.15, 1.18)), V((s * .28, -.2, 1.36)), V((s * .22, -.24, 1.58))], [.065, .05, .004], gold)
    turn(0, 0, -16)
    shoot("beetle_shell", view=(0, -1, .22))


def boar_tusk():
    ivory = paint("ivory", .28, coat=.6)
    def one(path, radii, seed):
        def cross(a, t):
            # Long grooves, growth rings at the root, chips on the outer edge.
            g = -.05 * (1 - t) * max(math.sin(a * 7 + math.sin(t * 5) * .6), 0) ** 2
            ring = -.035 * (1 - step(.3, .42, t)) * max(math.sin(t * 95 + math.sin(a * 2 + seed)), 0) ** 3
            chip = -.16 * sum(math.exp(-((t - c) / .018) ** 2 - ((a - b) / .55) ** 2) for c, b in ((.52, 5.6), (.66, 5.9), (.8, 5.5)))
            return 1 + g + ring + chip + .1 * math.cos(a * 2)
        def col(t, a):
            c = grad([(0, hx("8a5a34")), (.12, hx("c99a60")), (.38, hx("f3dfb2")), (.75, hx("fff6dc")), (1, hx("ffffff"))], t + .05 * math.sin(a * 3 + seed))
            f = max(math.sin(a * 7 + math.sin(t * 5) * .6), 0) ** 2 * (1 - t) * .55
            ring = .4 * (1 - step(.3, .42, t)) * max(math.sin(t * 95 + math.sin(a * 2 + seed)), 0) ** 3
            chip = .55 * sum(math.exp(-((t - c) / .018) ** 2 - ((a - b) / .55) ** 2) for c, b in ((.52, 5.6), (.66, 5.9), (.8, 5.5)))
            return mix(c, hx("9a6236"), f + ring + chip)
        tube(path, radii, ivory, col, n=220, seg=96, cross=cross)
    one([V((-.95, -.1, -.42)), V((-.45, -.14, -.72)), V((.15, -.14, -.68)), V((.66, -.1, -.28)), V((.86, 0, .35)), V((.66, .1, 1.0))], [.36, .35, .31, .24, .15, .004], 0)
    one([V((-.72, .35, .05)), V((-.45, .35, -.1)), V((-.1, .35, -.02)), V((.16, .35, .26)), V((.2, .35, .62)), V((.05, .35, .95))], [.2, .2, .18, .14, .09, .003], 2)
    # Leather round the root, tied with a cord.
    strap = paint("strap", .5, coat=.2)
    path = [V((-1.0, -.1, -.38)), V((-.88, -.1, -.47)), V((-.74, -.115, -.57))]
    tube(path, [.4, .415, .39], strap, lambda t, a: mix(hx("8a3f22"), hx("5a2415"), .5 + .5 * math.sin(a * 6 + t * 4)), seg=48, cross=lambda a, t: 1 + .02 * math.sin(a * 6 + t * 4))
    cord = paint("cord", .5)
    for t in (.3, .5, .7):
        p, d, s, u = frames(path, 20)[int(t * 20)]
        tube([p + (s * math.cos(a) + u * math.sin(a)) * .425 for a in (i * PI / 12 for i in range(25))], [.032] * 25, cord, lambda t, a: mix(hx("ffd98a"), hx("b8803a"), .5 + .5 * math.sin(t * 170 + a)), n=120, seg=10, up=V((1, 0, 0)))
    shoot("boar_tusk", view=(-.3, -1, .16))


# --- rare -------------------------------------------------------------------
def spider_silk():
    wood = mat("wood", hx("5a2d6e"), .35, coat=.8)
    gold = mat("gold", hx("ffcf6a"), .25, 1)
    silk = paint("silk", .22, coat=.6, sheen=.6, glow=.12, rim=(hx("9fb6ff"), .55))
    H = .52
    # The reel: two turned discs, gold rims.
    def disc(z, s):
        prof = [(0, .0), (.62, .0), (.7, .03), (.72, .09), (.7, .15), (.6, .18), (.5, .19), (.45, .24), (.0, .24)]
        grid(lambda u, v: V((math.cos(u * 2 * PI) * prof[round(v * 8)][0], math.sin(u * 2 * PI) * prof[round(v * 8)][0], z + s * prof[round(v * 8)][1])), 64, 8, wood, close=True, bevel=.015)
        tube([V((math.cos(a) * .72, math.sin(a) * .72, z + s * .09)) for a in (i * PI / 16 for i in range(33))], [.05] * 33, gold, n=128, seg=12, up=V((0, 0, 1)))
    disc(H, 1)
    disc(-H, -1)
    # A web inlaid in the lid.
    line = mat("web", hx("dff2ff"), .3, glow=.9)
    z = H + .25
    for i in range(8):
        a = i * PI / 4 + .2
        tube([V((0, 0, z)), V((math.cos(a) * .3, math.sin(a) * .3, z)), V((math.cos(a) * .43, math.sin(a) * .43, z))], [.016] * 3, line, seg=6, n=4)
        for r in (.17, .29, .41):
            b = a + PI / 4
            p, q = V((math.cos(a) * r, math.sin(a) * r, z)), V((math.cos(b) * r, math.sin(b) * r, z))
            tube([p, (p + q) * .5 * .9 + V((0, 0, z * .1)), q], [.014] * 3, line, seg=6, n=6)
    ball((0, 0, z), (.06, .06, .04), gold)
    # Thread: a fat core and crossing layers over it.
    belly = lambda k: .5 + .15 * math.cos(k * PI / 2) ** .7
    white, blue, lilac = hx("ffffff"), hx("b4ccff"), hx("cdb0ff")
    grid(lambda u, v: V((math.cos(u * 2 * PI) * belly(v * 2 - 1) * .97, math.sin(u * 2 * PI) * belly(v * 2 - 1) * .97, (v * 2 - 1) * H)), 64, 24, silk, lambda u, v: hx("8f9fe0"), close=True)
    for layer in range(12):
        s, off = (1 if layer % 2 else -1), layer * PI / 6
        pts = []
        for i in range(121):
            t = i / 120
            k = math.sin(t * 2 * PI * 1.5 + off)
            a = s * t * 2 * PI * 9 + off * 2.3
            r = belly(k) + .008 * (layer % 3)
            pts.append(V((math.cos(a) * r, math.sin(a) * r, k * H * .95)))
        tube(pts, [.021] * 121, silk, lambda t, a, c=mix(white, (blue, lilac)[layer % 2], (layer % 4) * .22): c, n=700, seg=6)
    # The loose end, with dew on it.
    end = [V((.35, -.52, -.1)), V((.7, -.6, -.35)), V((1.05, -.5, -.2)), V((1.12, -.4, .15)), V((.92, -.4, .3)), V((.82, -.4, .08)), V((1.02, -.4, -.2)), V((1.18, -.4, -.62))]
    tube(end, [.032] * 7 + [.012], silk, lambda t, a: white, n=120, seg=10)
    dew = paint("dew", .05, coat=1, glow=.5, ramp=[(0, hx("7fd4ff")), (.5, hx("c4ecff")), (.9, hx("ffffff"))])
    for t, r in ((.3, .06), (.5, .05), (.8, .06), (1, .085)):
        ball(smoothly(end, t), r, dew)
    top = turn(0, 16, 0)
    twinkle = mat("twinkle", (1, 1, 1), .5, glow=2)
    star((-.42, -1.0, .33), .2, twinkle)
    star((.2, -1.0, -.36), .12, twinkle)
    star((.98, -1.0, .78), .13, twinkle)
    shoot("spider_silk", view=(0, -1, .5))


def treant_bark():
    bark = paint("bark", .8)
    wood = paint("wood", .6)
    moss = paint("moss", .8, sheen=.8)
    sap = paint("sap", .1, coat=1, glow=.9)
    def piece(at, w, h, R, lean, seed, crack=None):
        """A thick curved plate of bark: rough outside, pale inside."""
        rnd = random.Random(seed)
        seeds = [(rnd.uniform(-1.2, 1.2), rnd.uniform(-.1, 1.1)) for _ in range(20)]
        top = lambda u: h * (.93 + .07 * math.sin(u * 7 + seed) + .1 * noise.noise((u * 4, seed, 0)))
        low = lambda u: h * (.05 * math.sin(u * 9 + seed * 2) + .1 * noise.noise((u * 4, seed, 5)))
        def rough(u, v):
            d = sorted(math.hypot((u + .1 * noise.noise((u * 3, v * 6, seed)) - a) * 2.1, (v - b) * 2.0 * h) for a, b in seeds)
            return step(.02, .24, d[1] - d[0])
        turned = Euler([math.radians(a) for a in lean]).to_matrix()
        def place(u, v, deep):
            u, a = u * 2 - 1, (u * 2 - 1) * w / R
            r = R - deep
            z = low(u) + (top(u) - low(u)) * v
            return V(at) + turned @ V((math.sin(a) * r, R - math.cos(a) * r, z))
        th = .2
        tone = [hx("2a1410"), hx("7a4426"), hx("c07f4a")]
        out = lambda u, v: place(u, v, .12 * (1 - rough(u * 2 - 1, v)) + .02 * noise.noise((u * 14, v * 5, seed)))
        grid(out, 90, 110, bark, lambda u, v: grad([(0, tone[0]), (.55, tone[1]), (1, tone[2])], rough(u * 2 - 1, v) * (.82 + .3 * noise.noise((u * 16, v * 3, seed + 3)))))
        rings = lambda u, k: mix(hx("f7d69a"), hx("c88a4c"), .5 + .5 * math.sin(k * 22 + noise.noise((u * 5, k * 2, 1)) * 2))
        for v in (0, 1):
            grid(lambda u, k: out(u, v).lerp(place(u, v, th + .1), k), 90, 6, wood, rings)
        for u in (0, 1):
            grid(lambda v, k: out(u, v).lerp(place(u, v, th + .1), k), 110, 6, wood, rings)
        grid(lambda u, v: place(u, v, th + .1), 40, 20, wood, lambda u, v: hx("d89f5c"))
        return out
    a = piece((.12, 0, -1), .62, 2.0, .75, (0, 9, 8), 3)
    b = piece((-.62, -.42, -1), .42, 1.35, .55, (0, -13, -14), 8)
    c = piece((.75, -.5, -1), .36, .95, .5, (0, 20, 20), 5)
    amber = lambda t, k: grad([(0, hx("ffe27a")), (.5, hx("ffb020")), (1, hx("ff7a10"))], t)
    def seep(f, line, radii):
        pts = [f(u, v) + V((0, -.03, 0)) for u, v in line]
        tube(pts, radii, sap, amber, n=60, seg=16)
        ball(pts[-1] + V((0, -.03, -.02)), (.085, .07, .11), sap, lambda p: hx("ffa818"))
    seep(a, [(.62, .86), (.55, .74), (.6, .64), (.5, .54), (.53, .44)], [.012, .055, .045, .065, .05])
    seep(b, [(.45, .7), (.52, .58), (.42, .46), (.46, .36)], [.01, .045, .05, .04])
    # Moss in thick cushions on the upper edges.
    rnd = random.Random(2)
    def cushion(f, us, v, r, n):
        for i in range(n):
            u = rnd.uniform(*us)
            p = f(u, v - abs(rnd.gauss(0, .035))) + V((rnd.uniform(-.03, .03), rnd.uniform(-.02, .1), .02))
            k = r * rnd.uniform(.6, 1.2)
            t = rnd.random()
            ball(p, (k, k, k * .75), moss, lambda q: mix(mix(hx("2c6a1c"), hx("4a9a22"), t), hx("b6e84a"), (q.z - p.z) / k * .6 + .4), seg=12)
    cushion(a, (.02, .45), 1, .085, 55)
    cushion(b, (.0, .6), 1, .08, 45)
    cushion(c, (.35, 1), 1, .07, 35)
    # A young shoot.
    stem = paint("stem", .5)
    leaf = paint("leaf", .35, coat=.4, glow=.12)
    root = a(.7, .97) + V((0, .05, 0))
    shoot_ = [root, root + V((.03, -.05, .18)), root + V((.1, -.08, .34)), root + V((.12, -.1, .46))]
    tube(shoot_, [.045, .035, .03, .02], stem, lambda t, k: mix(hx("5a7a22"), hx("9fd83a"), t))
    def blade(base, way, size):
        way = V(way).normalized()
        side = way.cross(V((0, -1, .25))).normalized()
        up = side.cross(way)
        def f(u, v):
            x = u * 2 - 1
            w = size * .42 * math.sin(PI * v ** .75) ** .8 * x
            return base + way * size * v + side * w - up * (.18 * size * math.sin(PI * v) - abs(w) * .45 + .02 * math.sin(v * 24) * abs(x)) * -1
        grid(f, 16, 24, leaf, lambda u, v: mix(mix(hx("35a82c"), hx("a6ee4a"), v * .5 + .35 * abs(u * 2 - 1)), hx("e4ffa0"), 1 - step(0, .14, abs(u * 2 - 1))), solid=.02)
    blade(shoot_[-1], (.9, -.2, .5), .52)
    blade(shoot_[-1], (-.75, -.25, .75), .46)
    blade(shoot_[1], (.9, -.4, .0), .28)
    shoot("treant_bark", view=(.1, -1, .22))


def bear_claw():
    rnd = random.Random(9)
    hair = paint("hair", .75, sheen=.35)
    pad = paint("pad", .38, coat=.35, sheen=.3)
    horn = paint("horn", .16, coat=1)
    dark, brown, gold = hx("4a1f0e"), hx("a3541f"), hx("eea04a")
    toes = [(-.66, .34, -12), (-.25, .62, -4), (.25, .62, 4), (.66, .34, 12)]
    body = [((0, .08, -.2), (.68, .32, .55)), ((0, .1, -.72), (.42, .3, .4))] + [((x, 0, z), (.25, .27, .3)) for x, z, _ in toes]
    paw = blend(body, hair, lambda p: dark, voxel=.035, rounds=8)
    # Fur on everything but the sole.
    tufts = []
    faces = [(p.center.copy(), p.normal.copy(), p.area) for p in paw.data.polygons]
    for p, n, area in rnd.choices(faces, [f[2] for f in faces], k=3600):
        if p.z < -.82:
            continue
        flow = V((p.x * .9, .1, .55 + p.z * .5)) + V((rnd.uniform(-.3, .3), 0, rnd.uniform(-.3, .3)))
        if p.z < -.45:
            flow = V((p.x * .6, 0, -.2 - rnd.random()))
        t = rnd.uniform(-.12, .12) + .45 + .35 * p.z + .2 * n.z
        tone = grad([(0, dark), (.45, brown), (1, gold)], t)
        front = step(.2, .8, -n.y)
        tufts.append((p, n, flow, rnd.uniform(.17, .27) * (1 - .45 * front), rnd.uniform(.026, .042), mix(tone, dark, .5), mix(tone, gold, .35)))
    fur(tufts, hair)
    flesh = lambda p: mix(hx("3a1c2a"), hx("a8586a"), (p.z + .9) * .35 + .28 - p.y * .5)
    blend([((0, -.3, -.12), (.32, .16, .2)), ((-.26, -.28, -.32), (.2, .14, .17)), ((.26, -.28, -.32), (.2, .14, .17)), ((0, -.27, -.32), (.25, .14, .14))], pad, flesh, voxel=.022, rounds=6)
    for x, z, a in toes:
        ball((x * .98, -.27, z - .02), (.145, .1, .18), pad, flesh)
        # The claw: thick at the root, hooked towards us.
        d = V((math.sin(math.radians(a * 1.6)), 0, math.cos(math.radians(a * 1.6))))
        r = V((x, -.1, z + .2))
        tube([r - d * .06, r + d * .2 + V((0, -.12, 0)), r + d * .46 + V((0, -.2, 0)), r + d * .68 + V((-x * .1, -.3, 0)), r + d * .84 + V((-x * .26, -.46, 0))], [.13, .15, .125, .075, .003], horn,
             lambda t, k: grad([(0, hx("4a3428")), (.22, hx("c9a26a")), (.45, hx("fbeac0")), (1, hx("ffffff"))], t + .04 * math.sin(k * 5)), n=60, seg=28, cross=lambda k, t: 1 + .16 * max(math.sin(k), 0) - .03 * max(math.sin(k * 6), 0))
    # A leather band with a blue stone.
    strap = paint("strap", .45, coat=.3)
    ring = lambda r, z: [V((math.cos(a) * r * 1.0, .1 + math.sin(a) * r * .74, z + .04 * math.cos(a * 2))) for a in (i * PI / 16 for i in range(33))]
    grid(lambda u, v: V((math.cos(u * 2 * PI) * (.47 + .03 * math.sin(PI * v)), .1 + math.sin(u * 2 * PI) * (.36 + .03 * math.sin(PI * v)), -.98 + .22 * v)), 64, 8, strap, lambda u, v: mix(hx("7a2f1c"), hx("4a1a12"), abs(v - .5) * 1.6), close=True, solid=.04)
    brass = mat("brass", hx("ffc65a"), .25, 1)
    for z in (-.98, -.76):
        tube([V((math.cos(a) * .48, .1 + math.sin(a) * .37, z)) for a in (i * PI / 16 for i in range(33))], [.034] * 33, brass, n=128, seg=10, up=V((0, 0, 1)))
    ball((0, -.3, -.87), (.13, .06, .13), brass)
    ball((0, -.34, -.87), (.085, .06, .085), mat("stone", hx("28c8f0"), .08, glow=.35, coat=1))
    for i in range(8):
        a = -PI / 2 + (i - 3.5) * .36
        if abs(i - 3.5) > 1:
            ball((math.cos(a) * .5, .1 + math.sin(a) * .39, -.87), .035, brass)
    turn(0, 7, 0)
    shoot("bear_claw", view=(.12, -1, .1))


def crystal(at, way, r, l, m, low, high, seed, lines=None):
    """A six-sided cut crystal with an uneven point and a bright ridge."""
    rnd = random.Random(seed)
    q = V(way).to_track_quat("Z", "Y") @ Euler((0, 0, rnd.uniform(.25, .6))).to_quaternion()
    size = [r * rnd.uniform(.85, 1.12) for _ in range(6)]
    tip = V((rnd.uniform(-.2, .2) * r, rnd.uniform(-.2, .2) * r, l))
    vs, cs = [], []
    levels = [(0, .72), (.3, .93), (.68, 1)]
    for h, w in levels:
        for i in range(6):
            a = i * PI / 3
            up = l * (h + (rnd.uniform(-.05, .05) if h > .5 else 0))
            vs.append(V((math.cos(a) * size[i] * w, math.sin(a) * size[i] * w, up)))
    vs.append(tip)
    fs = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(2) for i in range(6)]
    fs += [(12 + i, 12 + (i + 1) % 6, 18) for i in range(6)] + [(5, 4, 3, 2, 1, 0)]
    shade = [rnd.uniform(-.22, .22) + (.16 if i % 2 else -.1) for i in range(6)]
    # Colours by corner: dark at the root, light at the top, each cut its own.
    me = mesh([V(at) + q @ v for v in vs], fs, m, smooth=False, bevel=r * .07, edge=lines)
    a = me.data.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for p in me.data.polygons:
        k = p.index % 6
        for i in p.loop_indices:
            h = vs[me.data.loops[i].vertex_index].z / l
            a.data[i].color = (*mix(low, high, h * .85 + shade[k] + (.18 if 12 <= p.index < 18 else 0)), 1)
    return me


def crystal_shard():
    glass = paint("glass", .08, coat=1, glow=.45)
    shine = mat("shine", hx("d8f4ff"), .15, glow=.8)
    pink = mat("pink", hx("f2d4ff"), .15, glow=.8)
    b0, b1, v0, v1 = hx("0a3fd0"), hx("7af0ff"), hx("5a12c8"), hx("ff9cff")
    for at, way, r, l, kind in (((0, 0, -.6), (.04, -.05, 1), .3, 1.95, 0), ((-.22, -.1, -.6), (-.42, -.1, 1), .22, 1.35, 1), ((.24, -.08, -.6), (.46, -.12, 1), .24, 1.45, 0),
                                ((-.32, -.05, -.65), (-1.05, -.15, .8), .17, 1.0, 0), ((.36, -.12, -.65), (1.15, -.2, .75), .17, .98, 1), ((.1, -.3, -.62), (.16, -.4, 1), .19, .95, 1),
                                ((-.12, -.34, -.62), (-.3, -.55, 1), .14, .66, 0), ((.34, -.34, -.65), (.6, -.6, .8), .11, .52, 0), ((-.38, -.3, -.65), (-.85, -.6, .6), .1, .46, 1),
                                ((-.1, .25, -.6), (-.25, .3, 1), .22, 1.5, 1), ((.2, .25, -.6), (.3, .3, 1), .18, 1.35, 0)):
        crystal(at, way, r, l, glass, *((b0, b1), (v0, v1))[kind], int(l * 100), (shine, pink)[kind])
    # Rock they have grown from.
    stone, edge = mat("rock", hx("3a4468"), .7), mat("rockedge", hx("8a9ad0"), .5)
    rnd = random.Random(3)
    for x, y, z, r in ((0, -.1, -.72, .42), (-.42, -.18, -.76, .27), (.44, -.2, -.76, .28), (.12, -.48, -.8, .24), (-.24, -.46, -.8, .22), (.68, -.1, -.82, .16), (-.68, -.12, -.82, .17)):
        chunk((x, y, z), (r, r, r * .62), stone, edge, rnd)
    twinkle = mat("twinkle", (1, 1, 1), .5, glow=2)
    star((-.5, -1.4, .95), .15, twinkle)
    star((.17, -1.4, .74), .2, twinkle)
    star((.86, -1.4, .55), .11, twinkle)
    shoot("crystal_shard", view=(0, -1, .2), halo=hx("7ad8ff"), halo_strength=.4)


def chunk(at, r, m, edge, rnd, bevel=.025):
    """A rough stone."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    o = bpy.context.object
    vs = [V(at) + V([c * s for c, s in zip(v.co * rnd.uniform(.82, 1.15), r)]) for v in o.data.vertices]
    fs = [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return mesh(vs, fs, m, smooth=False, bevel=bevel, edge=edge)


# --- epic -------------------------------------------------------------------
def golem_core():
    stone, edge = mat("stone", hx("39406a"), .65), mat("edge", hx("a4b4ea"), .45)
    deep = mat("deep", hx("1c1f3e"), .8)
    rune = mat("rune", hx("5af0ff"), .3, glow=2.2)
    rnd = random.Random(6)
    # The core: a cut ball of light, white in the middle.
    heart = paint("heart", .05, coat=1, glow=1.0, ramp=[(0, hx("f4ffff")), (.16, hx("a4f8ff")), (.4, hx("2cbcff")), (.68, hx("1a5cf0")), (.95, hx("3a1cc0"))])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.66)
    o = bpy.context.object
    vs, fs = [v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    mesh(vs, fs, heart, smooth=False, bevel=.014, edge=mat("cut", hx("d8fbff"), .1, glow=1.2))
    # The broken ring of stone that holds it, thick blocks with teeth.
    glyphs = [[[(-.5, -.8), (-.5, .8), (.5, .2), (-.5, -.1)]], [[(0, -.9), (0, .9)], [(-.6, .3), (0, .9), (.6, .3)]], [[(-.5, -.8), (.5, 0), (-.5, .8)]],
              [[(-.5, -.8), (-.5, .8)], [(.5, -.8), (.5, .8)], [(-.5, .3), (.5, -.3)]], [[(0, -.9), (.6, 0), (0, .9), (-.6, 0), (0, -.9)]], [[(-.4, .9), (.4, .3), (-.4, -.3), (.4, -.9)]]]
    n = 6
    for i in range(n):
        mid = i * 2 * PI / n + PI / 2
        big = i % 2 == 0
        half = PI / n - .075
        r0, r1 = .6, (1.2 if big else 1.04)
        pt = lambda r, a: (math.cos(mid + a) * r, math.sin(mid + a) * r)
        out = [pt(r0 + .1, -half), pt(r1 * .9, -half), pt(r1, -half * .55)]
        out += [pt(r1 * 1.17, 0)] if big else [pt(r1 * .97, 0)]
        out += [pt(r1, half * .55), pt(r1 * .9, half), pt(r0 + .1, half), pt(r0 - (.12 if big else .04), 0)]
        slab(out, -.36 if big else -.28, .3, stone, edge, .035, wobble=.022, seed=i)
        # Its rune, cut in a sunken plate of light.
        c, size = .9 if big else .85, .15 if big else .115
        rad, tan = V((math.cos(mid), 0, math.sin(mid))), V((math.sin(mid), 0, -math.cos(mid)))
        for line in glyphs[i]:
            pts = [rad * (c + y * size) + tan * x * size + V((0, -.375 if big else -.295, 0)) for x, y in line]
            for p, q in zip(pts, pts[1:]):
                tube([p, p.lerp(q, .5), q], [.024] * 3, rune, n=4, seg=8)
        # Splinters of blue crystal in the gaps.
        g = mid + PI / n
        way = V((math.cos(g), -.15, math.sin(g)))
        crystal(way * .62, way, .085, .55 if i % 2 else .68, paint("glass", .08, coat=1, glow=.7), hx("1a4cf0"), hx("8af4ff"), i + 20, rune)
    # A bowl behind, and stones that float free.
    ball((0, .3, 0), (.95, .25, .95), deep)
    for a, r, s in ((60, 1.42, .1), (118, 1.45, .075), (182, 1.36, .1), (0, 1.38, .08), (238, 1.42, .085), (300, 1.44, .11)):
        a = math.radians(a + 3)
        chunk((math.cos(a) * r, -.1, math.sin(a) * r), (s, s, s * 1.2), stone, edge, rnd, .015)
    turn(0, 0, 0)
    twinkle = mat("twinkle", (1, 1, 1), .5, glow=2)
    star((-.24, -1.2, .52), .2, twinkle)
    shoot("golem_core", view=(.22, -1, .2), halo=hx("4ac8ff"), halo_strength=.75)


ALL = [slime_gel, bat_wing, mushroom_cap, wolf_pelt, beetle_shell, boar_tusk, spider_silk, treant_bark, bear_claw, crystal_shard, golem_core]
for draw in ALL:
    if not ARGS or draw.__name__ in ARGS:
        reset()
        draw()
