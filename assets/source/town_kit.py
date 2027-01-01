"""Shared pieces for the buildings of Ravenfall (make_homes.py and the scripts of the big buildings).

A Building is a set of parts; the game gives each part its surface (scripts/world/building_model.gd):
  wall, wall2 plaster | stone, stone2 blocks | roof, roof2 tiles | round, round2 tiles of a cone (one per `vol`)
  timber beams | planks boards | cloth | gold metal | glow lit window | paint its own colours | glass its own colours, lit
Shades (vertex colours) darken all of them, so pieces carry soft shadow.
`vol` names a separate mass (tower, wing): the game fades a building when one of them hides the hero, so
keep a tower and a hall apart. Metres, Z up; the front is -Y (Godot's +Z). Style: cute storybook,
chunky beams, thick roofs whose eaves kick up and whose ridge sags a little. Nothing perfectly straight.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector as V
from make_forest import UP, boulder, mix, tube
from make_town import Paint, box, lantern, lathe, plants, CLAY, IRON, LEAF, LEAF_LIGHT, PETALS, SOIL, STONE, STONE_DARK, WOOD, WOOD_DARK, WOOD_PALE

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "buildings")
WHITE = (1, 1, 1)
FRONT, RIGHT, BACK, LEFT = 0.0, math.pi / 2, math.pi, -math.pi / 2     # which way a window or door looks


class Building:
    def __init__(self):
        self.parts, self.origins, self.place = {}, {}, Matrix.Identity(4)

    def g(self, part, vol=""):
        """The geometry of one part, with the current place."""
        geo = self.parts.setdefault((part, vol), Paint())
        geo.place, geo.paint = self.place, WHITE
        return geo

    def at(self, at, turn=0.0):
        """with b.at((x, y, z), turn): everything inside is built there."""
        return _Placed(self, Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z"))

    def box(self, part, at, size, chamfer=0.03, turn=0.0, tilt=(0, 0), vol="", shade=1.0, color=WHITE):
        box(self.g(part, vol), at, size, color, chamfer, turn, tilt, shade)

    def beam(self, a, b, thick=0.16, part="timber", vol="", shade=1.0):
        """A square beam from a to b."""
        a, b = V(a), V(b)
        d = b - a
        turn = math.atan2(d.y, d.x)
        rise = math.atan2(d.z, math.hypot(d.x, d.y))
        self.box(part, (a + b) / 2, (d.length, thick, thick), 0.025, turn, (0, -rise), vol, shade)

    def cone(self, at, profile, seg=16, part="round", vol="cone"):
        """A round roof: profile (radius, height) from the eaves up. Give each cone a `vol` of its own."""
        self.origins[(part, vol)] = self.place @ V(at)
        lathe(self.g(part, vol), at, profile, WHITE, seg, 0.5)

    def export(self, name):
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        total = 0
        for (part, vol), geo in self.parts.items():
            if not geo.tris:
                continue
            origin = self.origins.get((part, vol))
            if origin:
                geo.tris = [([p - origin for p in pts], ns, cols) for pts, ns, cols in geo.tris]
            piece = geo.build(part + ("-" + vol if vol else ""), WHITE)
            if origin:
                piece.location = origin
            piece.select_set(True)
            total += len(geo.tris)
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (OUT, name), export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
        print("CHECK", name, total, "triangles")


class _Placed:
    def __init__(self, building, step):
        self.b, self.step = building, step

    def __enter__(self):
        self.before = self.b.place
        self.b.place = self.before @ self.step

    def __exit__(self, *_):
        self.b.place = self.before


def quad(g, pts, out, shades=(1, 1, 1, 1), soft=None):
    n = V(out).normalized()
    s = [V(x) for x in (soft or [n] * 4)]
    p = [V(x) for x in pts]
    k = 0.8 if soft else 0
    g.tri((p[0], p[1], p[2]), s[:3], shades[:3], k, n)
    g.tri((p[0], p[2], p[3]), (s[0], s[2], s[3]), (shades[0], shades[2], shades[3]), k, n)


def footing(b, w, d, h=0.4, part="stone2", vol="", seed=1):
    """A plinth with odd stones standing proud of it."""
    b.box(part, (0, 0, h / 2), (w + 0.3, d + 0.3, h), 0.06, vol=vol)
    rng = random.Random(seed)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for i in range(3):
            b.box(part, (sx * (w / 2 + 0.02), sy * (d / 2 + 0.02), h + 0.16 + i * 0.32), ((0.52, 0.36)[i % 2] + rng.uniform(0, 0.08), (0.36, 0.52)[i % 2], 0.30), 0.05, vol=vol)


def storey(b, w, d, z, h, posts=(3, 3), braces=True, wall="wall", vol="", rail=True):
    """A timber-framed storey w x d from height z: plaster, corner posts, posts between, rails, curved braces."""
    b.box(wall, (0, 0, z + h / 2), (w, d, h), 0.02, vol=vol)
    t = 0.24
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box("timber", (sx * w / 2, sy * d / 2, z + h / 2), (t, t, h), 0.04, vol=vol)
    for side, (length, depth, count) in enumerate(((w, d, posts[0]), (d, w, posts[1]))):
        for s in (-1, 1):
            with b.at((0, 0, 0), side * math.pi / 2 + (0 if s < 0 else math.pi)):
                y = -depth / 2
                b.box("timber", (0, y, z + 0.09), (length + 0.12, 0.22, 0.2), 0.04, vol=vol)
                b.box("timber", (0, y, z + h - 0.1), (length + 0.12, 0.24, 0.2), 0.04, vol=vol)
                if rail:
                    b.box("timber", (0, y, z + h * 0.32), (length, 0.17, 0.13), 0.03, vol=vol)
                step = length / count
                for i in range(1, count):
                    b.box("timber", (-length / 2 + i * step, y, z + h / 2), (0.17, 0.18, h), 0.03, vol=vol)
                if braces:
                    for e in (-1, 1):
                        b.beam((e * (length / 2 - 0.1), y + 0.01, z + h * 0.42), (e * (length / 2 - min(step, 1.0) * 0.85), y + 0.01, z + h - 0.16), 0.14, vol=vol)


def window(b, at, facing=FRONT, w=0.9, h=1.0, shutters=None, flowers=None, arch=False, frame="timber", hood=False, vol="", panes=(2, 2)):
    """`at` is the middle of the window on the wall's face. shutters: a colour. flowers: a seed."""
    with b.at(at, facing):
        t = 0.12
        top = h / 2
        if arch:
            pts = [(math.cos(a) * w / 2, top + math.sin(a) * w / 2) for a in (math.pi * i / 8 for i in range(9))]
            glow = b.g("glow", vol)
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                glow.tri([V((0, -0.05, top)), V((x0, -0.05, z0)), V((x1, -0.05, z1))], [V((0, -1, 0))] * 3, [0.9] * 3, 0, V((0, -1, 0)))
                b.beam((x0 * 1.1, -0.07, z0 + (z0 - top) * 0.1), (x1 * 1.1, -0.07, z1 + (z1 - top) * 0.1), t + 0.02, frame, vol)
        else:
            b.box(frame, (0, -0.08, top + t / 2), (w + t * 2.6, 0.2, t * 1.3), 0.03, vol=vol)
        quad(b.g("glow", vol), [(-w / 2, -0.05, -top), (w / 2, -0.05, -top), (w / 2, -0.05, top), (-w / 2, -0.05, top)], (0, -1, 0), (0.8, 0.8, 1, 1))
        for s in (-1, 1):
            b.box(frame, (s * (w + t) / 2, -0.07, 0), (t, 0.17, h + t), 0.025, vol=vol)
        b.box(frame, (0, -0.13, -top - t / 2), (w + t * 3, 0.3, t), 0.03, vol=vol)
        for i in range(1, panes[0]):
            b.box(frame, (-w / 2 + w * i / panes[0], -0.07, 0.0), (0.05, 0.07, h), 0.01, vol=vol)
        for i in range(1, panes[1]):
            b.box(frame, (0, -0.07, -top + h * i / panes[1]), (w, 0.07, 0.05), 0.01, vol=vol)
        if shutters:
            sw = w * 0.46
            for s in (-1, 1):
                for i in range(3):
                    b.box("paint", (s * (w / 2 + t + sw / 2 + 0.02) + (i - 1) * sw / 3, -0.09, 0), (sw / 3 - 0.012, 0.07, h + 0.05), 0.015, vol=vol, color=shutters, shade=(0.94, 1, 0.9)[i])
                for z in (-0.3, 0.3):
                    b.box("paint", (s * (w / 2 + t + sw / 2 + 0.02), -0.14, z * h), (sw, 0.05, 0.08), 0.015, vol=vol, color=shutters, shade=0.8)
        if flowers is not None:
            box(b.g("planks", vol), (0, -0.30, -top - 0.24), (w + 0.2, 0.3, 0.24), WHITE, 0.03)
            rng = random.Random(flowers)
            petals = [PETALS[(flowers + i) % len(PETALS)] for i in (0, 2)]
            for i in range(3):
                plants(b.g("paint", vol), ((i - 1) * w * 0.33, -0.32, -top - 0.14), 0.24, rng, 5, petals, (0.17, 0.11))
        if hood:
            for i, tilt in ((0, 0),):
                b.box("roof", (0, -0.28, top + 0.32), (w + 0.6, 0.62, 0.1), 0.03, tilt=(0.5, 0), vol=vol)


def door(b, at, facing=FRONT, w=1.1, h=2.0, color=WOOD, arch=True, frame="timber", steps=1, vol=""):
    """`at` is the middle of the threshold on the wall's face."""
    with b.at(at, facing):
        r = w / 2
        straight = h - r * 0.55 if arch else h
        n = 5
        for i in range(n):
            x = -r + (i + 0.5) * w / n
            top = straight + (math.sqrt(max(0, 1 - (x / r) ** 2)) * r * 0.55 if arch else 0)
            b.box("paint", (x, -0.05, top / 2), (w / n - 0.01, 0.1, top), 0.015, vol=vol, color=color, shade=(1, 0.9, 0.97, 0.88, 1)[i])
        for z in (0.2, 0.72):
            b.box("paint", (0.02, -0.11, h * z), (w * 0.9, 0.03, 0.07), 0.01, vol=vol, color=IRON)
        lathe(b.g("gold", vol), (r * 0.62, -0.16, h * 0.46), [(0, -0.05), (0.05, 0), (0, 0.05)], WHITE, 6)
        for s in (-1, 1):
            b.box(frame, (s * (r + 0.09), -0.07, straight / 2), (0.18, 0.22, straight), 0.03, vol=vol)
        if arch:
            pts = [(math.cos(a) * (r + 0.09), straight + math.sin(a) * (r * 0.55 + 0.09)) for a in (math.pi * i / 6 for i in range(7))]
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                b.beam((x0, -0.07, z0), (x1, -0.07, z1), 0.2, frame, vol)
        else:
            b.box(frame, (0, -0.07, h + 0.09), (w + 0.5, 0.26, 0.2), 0.03, vol=vol)
        for i in range(steps):
            b.box("stone2", (0, -0.25 - i * 0.32, -at[2] * (i + 0.5) / steps - at[2] / steps * 0.5 + (at[2] / steps) * 0.5), (w + 0.5 + i * 0.3, 0.5, at[2] / steps * 1.0 + 0.02), 0.05, vol=vol)


def gable_roof(b, at, length, width, height, turn=0.0, over=0.45, sag=0.12, kick=0.22, thick=0.2, part="roof", wall="wall", trim="timber", gables=(True, True), frame=True, vol="", hip=0.0):
    """A pitched roof. `at`: middle of the roof's foot (top of the walls); ridge along local X, over walls
    length x width; `over` sticks out all round. sag: the ridge dips this much; kick: the eaves flare out.
    hip: how far the ends of the ridge draw in (0 = plain gable), for a clipped look."""
    with b.at(at, turn):
        half, rows, cols = width / 2, 6, 8
        reach = half + over
        long = length / 2 + over
        def point(i, j, side, lift=0.0):
            """i along the ridge (0..cols), j down the slope (0..rows)."""
            u, t = i / cols * 2 - 1, j / rows
            drop = height * t * (reach / half)
            z = height - drop + kick * t ** 3 * 1.6 - sag * (1 - u * u) * (1 - 0.5 * t)
            x = u * (long - hip * max(0, 1 - t * 2.2))
            return V((x, side * reach * t, z + lift))
        g = b.g(part, vol)
        for side in (-1, 1):
            for i in range(cols):
                for j in range(rows):
                    q = [point(i, j, side), point(i + 1, j, side), point(i + 1, j + 1, side), point(i, j + 1, side)]
                    out = V((0, side * height, half)).normalized()
                    quad(g, q, out, (1, 1, 0.97, 0.97))
                    quad(g, [p - UP * thick for p in q], -out, (0.5,) * 4)
                a, c = point(i, rows, side), point(i + 1, rows, side)
                quad(g, [a, c, c - UP * thick, a - UP * thick], (0, side, 0), (0.85, 0.85, 0.65, 0.65))
            for end, i in ((-1, 0), (1, cols)):
                for j in range(rows):
                    a, c = point(i, j, side), point(i, j + 1, side)
                    quad(b.g(trim, vol), [a + V((end * 0.05, 0, 0.05)), c + V((end * 0.05, 0, 0.05)), c + V((end * 0.05, 0, -thick - 0.08)), a + V((end * 0.05, 0, -thick - 0.08))], (end, 0, 0), (1, 1, 0.8, 0.8))
                    quad(b.g(trim, vol), [a + V((end * 0.05, 0, 0.05)), c + V((end * 0.05, 0, 0.05)), c + V((-end * 0.1, 0, 0.05)), a + V((-end * 0.1, 0, 0.05))], (0, side * 0.5, 1))
                    quad(b.g(trim, vol), [a + V((end * 0.05, 0, -thick - 0.08)), c + V((end * 0.05, 0, -thick - 0.08)), c + V((-end * 0.1, 0, -thick - 0.08)), a + V((-end * 0.1, 0, -thick - 0.08))], (0, 0, -1), (0.5,) * 4)
        for i in range(cols * 2):       # ridge tiles
            a, c = point(i / 2, 0, 1), point((i + 1) / 2, 0, 1)
            m = (a + c) / 2
            b.box(part, m + UP * 0.05, ((c - a).length * 1.04, 0.36, 0.17), 0.06, vol=vol, shade=(1.0, 0.9)[i % 2])
        for end, yes in zip((-1, 1), gables):
            if not yes:
                continue
            x = end * length / 2
            base = 0.0
            # the wall follows the slope from inside
            levels = 5
            for k in range(levels):
                z0, z1 = height * k / levels, height * (k + 1) / levels
                w0, w1 = half * (1 - z0 / height), half * (1 - z1 / height)
                quad(b.g(wall, vol), [(x, -w0, z0 - 0.05), (x, w0, z0 - 0.05), (x, w1, z1 - 0.05), (x, -w1, z1 - 0.05)], (end, 0, 0), (0.95, 0.95, 0.75, 0.75) if k == levels - 1 else (1, 1, 0.95, 0.95))
            if frame:
                b.beam((x + end * 0.02, 0, 0), (x + end * 0.02, 0, height - 0.25), 0.18, trim, vol)
                b.beam((x + end * 0.02, -half * 0.52, height * 0.46), (x + end * 0.02, half * 0.52, height * 0.46), 0.16, trim, vol)
                for s in (-1, 1):
                    b.beam((x + end * 0.02, s * half * 0.62, 0.05), (x + end * 0.02, s * 0.1, height * 0.45), 0.13, trim, vol)
                b.beam((x + end * 0.02, -half, 0.02), (x + end * 0.02, half, 0.02), 0.2, trim, vol)


def dormer(b, at, facing=FRONT, w=1.3, h=1.1, depth=1.8, shutters=None, flowers=None, part="roof", wall="wall", vol=""):
    """A small gabled window house that sits in a slope; `at` is the foot of its face."""
    with b.at(at, facing):
        b.box(wall, (0, depth / 2, h / 2), (w, depth, h), 0.02, vol=vol)
        for s in (-1, 1):
            b.box("timber", (s * w / 2, 0.02, h / 2 - 0.09), (0.15, 0.17, h - 0.18), 0.03, vol=vol)
        b.box("timber", (0, 0, 0.05), (w + 0.2, 0.22, 0.14), 0.03, vol=vol)
        gable_roof(b, (0, depth / 2, h - 0.03), depth, w, w * 0.62, math.pi / 2, 0.22, 0.03, 0.08, 0.13, part, wall, gables=(True, False), frame=False, vol=vol)
        window(b, (0, 0, h * 0.52), FRONT, w * 0.5, h * 0.55, shutters, flowers, vol=vol)


def chimney(b, at, h, w=0.8, vol="", part="stone2", pots=2, seed=3):
    """Leans a little, wider at the top; `at` is the middle of its foot."""
    x, y, z = at
    rng = random.Random(seed)
    n = max(2, round(h / 0.45))
    for i in range(n):
        k = 1 - 0.18 * i / n
        b.box(part, (x + rng.uniform(-0.015, 0.015), y, z + (i + 0.5) * h / n), (w * k + rng.uniform(0, 0.05), w * k + rng.uniform(0, 0.05), h / n + 0.01), 0.05, vol=vol, shade=0.92 + 0.08 * (i % 2))
    b.box(part, (x, y, z + h + 0.08), (w * 1.12, w * 1.12, 0.2), 0.05, vol=vol)
    for i in range(pots):
        lathe(b.g("paint", vol), (x + (i - (pots - 1) / 2) * w * 0.42, y, z + h + 0.18), [(0.15, 0), (0.12, 0.2), (0.12, 0.34), (0.16, 0.36), (0.16, 0.42), (0.1, 0.42), (0.09, 0.3)], CLAY, 8, 0.6)


def stairs(b, at, w, steps, rise=0.18, run=0.34, facing=FRONT, part="stone2", vol=""):
    """Down from `at`, the middle of the top edge, to the ground."""
    with b.at(at, facing):
        for i in range(steps):
            top = -rise * i
            b.box(part, (0, -run * (i + 0.5), (top - at[2]) / 2), (w + i * 0.16, run + 0.02, top + at[2]), 0.04, vol=vol)


def railing(b, a, c, h=0.85, gap=0.32, vol="", part="timber"):
    """Balusters between two points."""
    a, c = V(a), V(c)
    n = max(1, round((c - a).length / gap))
    for i in range(n + 1):
        p = a.lerp(c, i / n)
        thick = 0.14 if i in (0, n) else 0.07
        b.box(part, p + UP * h / 2, (thick, thick, h), 0.02, vol=vol)
    b.beam(a + UP * h, c + UP * h, 0.12, part, vol)
    b.beam(a + UP * 0.12, c + UP * 0.12, 0.08, part, vol)


def ivy(b, at, facing, w, h, seed, blossom=False, vol=""):
    """Leaves climbing a wall; `at` is the middle of its foot on the wall's face."""
    rng = random.Random(seed)
    with b.at(at, facing):
        g = b.g("paint", vol)
        for i in range(int(w * h * 16)):
            t = rng.random() ** 1.4
            x = rng.gauss(0, 0.32) * w * (1 - 0.55 * t)
            p = V((x, -0.06 - rng.random() * 0.1, t * h))
            s = rng.uniform(0.13, 0.22)
            a = rng.uniform(-0.6, 0.6)
            down, side = V((math.sin(a), -0.35, -math.cos(a))) * s, V((math.cos(a), 0, math.sin(a))) * s * 0.6
            g.paint = PETALS[4] if blossom and rng.random() < 0.22 else (LEAF, LEAF_LIGHT)[i % 2]
            n = V((0, -1, 0.4)).normalized()
            g.tri((p, p + down * 0.5 + side, p + down), [n] * 3, (0.8, 0.9, 1), 0.6, n)
            g.tri((p, p + down, p + down * 0.5 - side), [n] * 3, (0.8, 1, 0.9), 0.6, n)


def awning(b, at, w, depth, drop=0.5, colors=((0.85, 0.3, 0.28), (0.97, 0.94, 0.86)), facing=FRONT, vol=""):
    """Striped cloth with a scalloped edge; `at` is the middle of its top edge on the wall."""
    with b.at(at, facing):
        g = b.g("paint", vol)
        n = max(4, round(w / 0.42))
        for i in range(n):
            g.paint = colors[i % 2]
            x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
            prev = None
            for k in range(5):
                t = k / 4
                y, z = -depth * t, -drop * t - 0.12 * math.sin(math.pi * t)
                if prev:
                    quad(g, [(x0, prev[0], prev[1]), (x1, prev[0], prev[1]), (x1, y, z), (x0, y, z)], (0, -drop, depth), (1, 1, 0.97, 0.97))
                    quad(g, [(x0, prev[0], prev[1] - 0.03), (x1, prev[0], prev[1] - 0.03), (x1, y, z - 0.03), (x0, y, z - 0.03)], (0, drop, -depth), (0.6,) * 4)
                prev = (y, z)
            m = (x0 + x1) / 2
            low = -drop
            for q in ([(x0, -depth, low), (x1, -depth, low), (x1, -depth, low - 0.16), (x0, -depth, low - 0.16)],):
                quad(g, q, (0, -1, 0), (0.95,) * 4)
            g.tri([V((x0, -depth, low - 0.16)), V((x1, -depth, low - 0.16)), V((m, -depth, low - 0.28))], [V((0, -1, 0))] * 3, [0.9] * 3, 0, V((0, -1, 0)))
        for s in (-1, 1):
            b.beam((s * (w / 2 - 0.1), 0, -drop - 0.35), (s * (w / 2 - 0.1), -depth + 0.05, -drop - 0.02), 0.07, vol=vol)
