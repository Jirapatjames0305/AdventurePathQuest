"""The magic shop of Ravenfall -> assets/buildings/magic_shop.glb
  Blender --background --factory-startup --python assets/source/make_magic_shop.py

A crooked purple-roofed house whose corner turret wears a witch's hat, with a glass plant room under a
copper dome, a bay window of potions, a chimney twisted like a rope and a garden of odd plants.
Colours: scripts/world/magic_shop.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *

DOOR = (0.42, 0.30, 0.56)
NIGHT = (0.21, 0.15, 0.34)      # behind the potions, so that they glow
POTIONS = [(0.16, 0.80, 0.38), (0.95, 0.22, 0.30), (0.20, 0.48, 0.95), (0.98, 0.68, 0.14), (0.62, 0.24, 0.92)]
VIOLET, TEAL = (0.56, 0.28, 0.92), (0.14, 0.70, 0.68)
TURRET, SIDES = (3.9, -1.95), 16


def blend(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


class tipped:
    """with tipped(b, step): like b.at, but any turn."""
    def __init__(self, b, step):
        self.b, self.step = b, step

    def __enter__(self):
        self.before = self.b.place
        self.b.place = self.before @ self.step

    def __exit__(self, *_):
        self.b.place = self.before


def plate(g, middle, rim, thick):
    """A flat shape standing in XZ, both faces and the edge; `middle` holds one inner point per rim point."""
    n = len(rim)
    for i in range(n):
        j = (i + 1) % n
        a, c, d, e = rim[i], rim[j], middle[j], middle[i]
        for s in (-1, 1):
            y = s * thick / 2
            quad(g, [(a[0], y, a[1]), (c[0], y, c[1]), (d[0], y, d[1]), (e[0], y, e[1])], (0, s, 0))
        out = V((c[1] - a[1], 0, a[0] - c[0]))
        if out.length > 1e-6:
            side = V((a[0] + c[0] - d[0] - e[0], 0, a[1] + c[1] - d[1] - e[1]))
            quad(g, [(a[0], -thick / 2, a[1]), (c[0], -thick / 2, c[1]), (c[0], thick / 2, c[1]), (a[0], thick / 2, a[1])], out if out.dot(side) >= 0 else -out, (0.8,) * 4)


def star(g, r, thick, points=5):
    rim = [(math.sin(i * math.pi / points) * r * (0.48 if i % 2 else 1), math.cos(i * math.pi / points) * r * (0.48 if i % 2 else 1)) for i in range(points * 2)]
    plate(g, [(0, 0)] * len(rim), rim, thick)


def moon(g, r, thick):
    """A crescent open to +X."""
    a0, n = 0.75, 16
    outer = [(math.cos(a) * r, math.sin(a) * r) for a in (a0 + (math.tau - 2 * a0) * i / n for i in range(n + 1))]
    tip = outer[0]
    c = 0.42 * r
    q = math.hypot(tip[0] - c, tip[1])
    b0 = math.atan2(tip[1], tip[0] - c)
    inner = [(c + math.cos(a) * q, math.sin(a) * q) for a in (b0 + (math.tau - 2 * b0) * i / n for i in range(n + 1))]
    for i in range(n):
        plate(g, [((outer[i][0] + inner[i][0]) / 2, (outer[i][1] + inner[i][1]) / 2)] * 4, [outer[i], outer[i + 1], inner[i + 1], inner[i]], thick)


def potion(b, at, s, color, kind, vol):
    g = b.g("glass", vol)
    shape = ([(0.10, 0), (0.17, 0.08), (0.17, 0.18), (0.06, 0.28), (0.05, 0.36)], [(0.10, 0), (0.12, 0.05), (0.12, 0.26), (0.05, 0.32), (0.05, 0.38)], [(0.17, 0), (0.16, 0.04), (0.05, 0.26), (0.05, 0.36)])[kind % 3]
    lathe(g, at, [(r * s, z * s, blend(color, (1, 1, 1), 0.25 * (i == 1))) for i, (r, z) in enumerate(shape)], color, 8, 0.8)
    top = shape[-1][1] * s
    lathe(b.g("paint", vol), V(at) + UP * top, [(0.062 * s, 0), (0.07 * s, 0.09 * s), (0, 0.09 * s)], WOOD_PALE, 6, 0.3)


def showcase(b, at, facing, w, h, seed, vol="", shelves=2, arch=True, size=1.0):
    """A window onto shelves of glowing potions; `at` is its middle on the wall's face."""
    rng = random.Random(seed)
    with b.at(at, facing):
        r, top = w / 2, h / 2
        g = b.g("paint", vol)
        g.paint = NIGHT
        quad(g, [(-r, -0.04, -top), (r, -0.04, -top), (r, -0.04, top), (-r, -0.04, top)], (0, -1, 0), (1.1, 1.1, 0.8, 0.8))
        if arch:
            pts = [(math.cos(a) * r, top + math.sin(a) * r * 0.9) for a in (math.pi * i / 8 for i in range(9))]
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                g.tri([V((0, -0.04, top)), V((x0, -0.04, z0)), V((x1, -0.04, z1))], [V((0, -1, 0))] * 3, [0.8] * 3, 0, V((0, -1, 0)))
                b.beam((x0 * 1.1, -0.08, z0 + 0.05), (x1 * 1.1, -0.08, z1 + 0.05), 0.14, vol=vol)
            with tipped(b, Matrix.Translation((0, -0.08, top + r * 0.36))):
                star(b.g("glass", vol), r * 0.34, 0.05)
                b.parts[("glass", vol)].paint = WHITE
        else:
            b.box("timber", (0, -0.09, top + 0.08), (w + 0.34, 0.24, 0.17), 0.03, vol=vol)
        for s in (-1, 1):
            b.box("timber", (s * (r + 0.07), -0.08, 0), (0.15, 0.2, h + 0.1), 0.03, vol=vol)
        b.box("timber", (0, -0.17, -top - 0.07), (w + 0.36, 0.4, 0.14), 0.03, vol=vol)
        n = max(2, round(w / (0.38 * size)))
        for k in range(shelves):
            z = -top + k * h / shelves
            if k:
                b.box("timber", (0, -0.13, z - 0.03), (w, 0.2, 0.05), 0.01, vol=vol)
            for i in range(n):
                potion(b, ((i + 0.5) / n * w - r, -0.17, z), size * rng.uniform(0.92, 1.12), POTIONS[(seed + i + k * 2) % 5], i + k + seed, vol)


def stained(b, at, facing, w, h, vol=""):
    """An arched window of violet and teal glass."""
    with b.at(at, facing):
        r, top = w / 2, h / 2
        g = b.g("glass", vol)
        warm, cool = (0.98, 0.72, 0.36), (0.56, 0.34, 0.86)
        for i in range(2):
            for j in range(3):
                g.paint = (warm, cool)[(i + j) % 2]
                x0, z0 = -r + i * r, -top + j * h / 3
                quad(g, [(x0, -0.05, z0), (x0 + r, -0.05, z0), (x0 + r, -0.05, z0 + h / 3), (x0, -0.05, z0 + h / 3)], (0, -1, 0))
        pts = [(math.cos(a) * r, top + math.sin(a) * r * 1.15) for a in (math.pi * i / 8 for i in range(9))]
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
            g.paint = TEAL if i // 2 % 2 else warm
            g.tri([V((0, -0.05, top)), V((x0, -0.05, z0)), V((x1, -0.05, z1))], [V((0, -1, 0))] * 3, [1] * 3, 0, V((0, -1, 0)))
            b.beam((x0 * 1.1, -0.08, z0 + 0.05), (x1 * 1.1, -0.08, z1 + 0.05), 0.14, vol=vol)
        for s in (-1, 1):
            b.box("timber", (s * (r + 0.06), -0.08, 0), (0.13, 0.2, h + 0.08), 0.03, vol=vol)
        b.box("timber", (0, -0.13, -top - 0.06), (w + 0.36, 0.32, 0.13), 0.03, vol=vol)
        b.box("timber", (0, -0.08, 0), (0.05, 0.06, h), 0.01, vol=vol)
        for z in (-h / 6, h / 6, top):
            b.box("timber", (0, -0.08, z), (w, 0.06, 0.05), 0.01, vol=vol)


def bent(b, rings, part, vol, seg=24):
    """A cone that leans: rings of (radius, x, y, z). The origin sits in the middle of them."""
    ox = sum(q[1] for q in rings) / len(rings)
    oy = sum(q[2] for q in rings) / len(rings)
    b.origins[(part, vol)] = b.place @ V((ox, oy, rings[0][3]))
    g = b.g(part, vol)
    for (r0, x0, y0, z0), (r1, x1, y1, z1) in zip(rings, rings[1:]):
        for i in range(seg):
            a, c = i * math.tau / seg, (i + 1) * math.tau / seg
            da, dc = V((math.cos(a), math.sin(a), 0)), V((math.cos(c), math.sin(c), 0))
            pts = [V((x0, y0, z0)) + da * r0, V((x0, y0, z0)) + dc * r0, V((x1, y1, z1)) + dc * r1, V((x1, y1, z1)) + da * r1]
            up = UP * (r0 - r1) / max(0.1, abs(z1 - z0))
            na, nc = (da + up).normalized(), (dc + up).normalized()
            quad(g, pts, na + nc, (0.94, 0.94, 1, 1), [na, nc, nc, na])


def on_facet(angle, r):
    """The middle of the turret's facet that looks that way."""
    r *= math.cos(math.pi / SIDES)
    return TURRET[0] + math.sin(angle) * r, TURRET[1] - math.cos(angle) * r


def turret(b):
    x, y = TURRET
    v = "turret"
    lathe(b.g("stone2", v), (x, y, 0), [(2.52, 0), (2.52, 0.42), (2.36, 0.5)], WHITE, SIDES, 0, spin=math.pi / SIDES)
    lathe(b.g("stone", v), (x, y, 0), [(2.32, 0.4), (2.32, 1.12), (2.2, 1.18)], WHITE, SIDES, 0, spin=math.pi / SIDES)
    lathe(b.g("wall", v), (x, y, 0), [(2.25, 1.1), (2.25, 3.55), (2.5, 3.75), (2.5, 7.1)], WHITE, SIDES, 0, spin=math.pi / SIDES)
    for r, z, h in ((2.33, 1.12, 0.18), (2.60, 3.62, 0.24), (2.58, 6.6, 0.2)):
        lathe(b.g("timber", v), (x, y, z), [(r - 0.15, 0), (r, 0.02), (r, h - 0.02), (r - 0.15, h)], WHITE, SIDES, 0, spin=math.pi / SIDES)
    for i in range(SIDES):      # posts on the edges, windows between them
        a = (i + 0.5) * math.tau / SIDES
        dx, dy = math.sin(a), -math.cos(a)
        b.box("timber", (x + dx * 2.49, y + dy * 2.49, 5.2), (0.14, 0.15, 2.95), 0.03, a, vol=v)
        if i % 4 in (0, 3):
            b.box("timber", (x + dx * 2.25, y + dy * 2.25, 2.4), (0.15, 0.17, 2.4), 0.03, a, vol=v)
        b.beam((x + dx * 2.25, y + dy * 2.25, 3.2), (x + dx * 2.52, y + dy * 2.52, 3.66), 0.13, vol=v)
    for k, a in enumerate((0.0, math.pi / 4, math.pi / 2)):
        showcase(b, (*on_facet(a, 2.25), 2.15), a, 0.86, 1.25, k * 2 + 1, v, size=0.95)
        stained(b, (*on_facet(a, 2.5), 4.88), a, 0.68, 1.25, v)
    stained(b, (*on_facet(math.pi * 0.75, 2.5), 4.88), math.pi * 0.75, 0.68, 1.25, v)
    # The hat.
    lean = V((-0.74, -0.67, 0))
    def ring(r, z, off):
        return (r, x + lean.x * off, y + lean.y * off, z)
    brim = [ring(3.55, 6.62, 0), ring(3.2, 6.78, 0), ring(2.65, 7.22, 0), ring(2.28, 7.9, 0.0), ring(1.95, 8.7, -0.06), ring(1.62, 9.6, -0.12), ring(1.32, 10.4, -0.12)]
    tip = [brim[-1], ring(1.02, 11.15, 0.0), ring(0.78, 11.8, 0.26), ring(0.56, 12.3, 0.66), ring(0.38, 12.55, 1.12), ring(0.2, 12.5, 1.55), ring(0.0, 12.3, 1.85)]
    bent(b, brim, "round", "hat")
    bent(b, tip, "round", "tip")
    lathe(b.g("timber", v), (x, y, 0), [(3.5, 6.52), (2.4, 6.85)], WHITE, 24, 0, 0)
    lathe(b.g("timber", v), (x, y, 0), [(3.5, 6.5), (3.6, 6.52), (3.6, 6.64), (3.5, 6.66)], WHITE, 24, 0.4)
    g = b.g("paint", v)
    for r0, r1, z0, z1, color in ((2.50, 2.24, 7.55, 8.15, (0.55, 0.80, 0.74)),):
        lathe(g, (x, y, 0), [(r0 - 0.1, z0), (r0 + 0.02, z0), (r1 + 0.05, z1), (r1 - 0.1, z1)], color, 24, 0.6)
    def on_hat(a, z, grow=0.0):
        rows = brim + tip[1:]
        for p, q in zip(rows, rows[1:]):
            if p[3] <= z <= q[3]:
                t = (z - p[3]) / (q[3] - p[3])
                r, cx, cy = (p[i] + (q[i] - p[i]) * t for i in range(3))
                return Matrix.Translation((cx + math.sin(a) * (r + grow), cy - math.cos(a) * (r + grow), z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(-math.atan2(p[0] - q[0], q[3] - p[3]), 4, "X")
    with tipped(b, on_hat(math.pi / 4, 7.85, 0.08)):    # buckle
        for sx, sz, w, h in ((-0.36, 0, 0.14, 0.86), (0.36, 0, 0.14, 0.86), (0, 0.36, 0.86, 0.14), (0, -0.36, 0.86, 0.14)):
            b.box("gold", (sx, 0, sz), (w, 0.12, h), 0.03, vol=v)
    for a, z, r in ((0.15, 8.75, 0.26), (1.15, 9.1, 0.22), (0.72, 9.75, 0.28), (1.75, 8.6, 0.24), (-0.4, 9.6, 0.2), (0.25, 10.7, 0.18), (1.35, 10.5, 0.2)):
        with tipped(b, on_hat(a, z, 0.05)):
            star(b.g("gold", v), r, 0.08)
    end = tip[-1]       # a star hangs from the tip
    g = b.g("gold", v)
    tube(g, [(end[1], end[2], end[3] + 0.05), (end[1], end[2], end[3] - 0.45)], [0.022] * 2, 5, (1, 1))
    with tipped(b, Matrix.Translation((end[1], end[2], end[3] - 0.78)) @ Matrix.Rotation(math.pi / 4, 4, "Z")):
        g = b.g("glass", v)
        g.paint = (1.0, 0.72, 0.20)
        star(g, 0.40, 0.16)


def hall(b):
    with b.at((-1.7, 0.3, 0)):
        footing(b, 9.2, 7.4, 0.4, seed=5)
        storey(b, 9.2, 7.4, 0.4, 3.0, (4, 3))
        storey(b, 9.3, 8.0, 3.4, 2.3, (5, 3))
        gable_roof(b, (0, 0, 5.7), 9.3, 8.0, 4.7, over=0.55, sag=0.5, kick=0.42)
    for x in (-5.4, -3.55, -1.7, 0.3):       # brackets under the jetty
        b.beam((x, -3.4, 2.9), (x, -3.72, 3.42), 0.17)
    stained(b, (-4.45, -3.7, 4.55), FRONT, 0.8, 1.0)
    stained(b, (-2.6, -3.7, 4.55), FRONT, 0.8, 1.0)
    stained(b, (2.95, 2.2, 7.0), RIGHT, 0.75, 1.0)
    # A tall crooked dormer.
    with tipped(b, Matrix.Translation((-2.7, -2.55, 6.7)) @ Matrix.Rotation(0.05, 4, "Y")):
        b.box("wall", (0, 1.3, 0.75), (1.6, 2.6, 1.5), 0.02, vol="dormer")
        for s in (-1, 1):
            b.box("timber", (s * 0.78, 0.02, 0.65), (0.17, 0.2, 1.3), 0.03, vol="dormer")
        b.box("timber", (0, 0, 0.03), (1.85, 0.26, 0.17), 0.03, vol="dormer")
        gable_roof(b, (0, 1.3, 1.47), 2.6, 1.6, 1.35, math.pi / 2, 0.32, 0.02, 0.14, 0.14, gables=(True, False), frame=False, vol="dormer")
        stained(b, (0, 0, 0.75), FRONT, 0.72, 0.85, "dormer")
    door(b, (-0.45, -3.4, 0.4), w=1.35, h=2.3, color=DOOR, steps=2)
    with tipped(b, Matrix.Translation((-0.45, -3.53, 2.15))):
        star(b.g("gold"), 0.2, 0.05)


def bay(b):
    """The potion window: half an octagon under a copper roof."""
    x, y, v = -3.9, -3.35, "bay"
    r = 1.55
    spin = math.pi / 8
    lathe(b.g("stone2", v), (x, y, 0), [(r + 0.1, 0), (r + 0.1, 0.75), (r - 0.05, 0.82)], WHITE, 8, 0, spin=spin)
    lathe(b.g("wall", v), (x, y, 0), [(r - 0.04, 0.7), (r - 0.04, 2.75)], WHITE, 8, 0, spin=spin)
    lathe(b.g("timber", v), (x, y, 2.55), [(r, 0), (r + 0.1, 0.02), (r + 0.1, 0.22), (r, 0.24)], WHITE, 8, 0, spin=spin)
    flat = (r - 0.04) * math.cos(math.pi / 8)
    for k, a in enumerate((-math.pi / 4, 0, math.pi / 4)):
        showcase(b, (x + math.sin(a) * flat, y - math.cos(a) * flat, 1.68), a, 0.84, 1.45, 2 + k, v, arch=False, size=1.0)
    b.cone((x, y, 2.7), [(r + 0.42, 0), (r + 0.18, 0.16), (r * 0.72, 0.52), (r * 0.36, 0.72), (0.0, 0.8)], 16, "round2", "bayroof")
    lathe(b.g("timber", v), (x, y, 2.62), [(r + 0.38, 0.06), (r - 0.1, 0.02)], WHITE, 16, 0)


def plant_room(b):
    """An eight-sided glass house under a copper dome, a crystal on top."""
    x, y, r, v = 4.6, 2.55, 1.72, "glasshouse"
    spin = math.pi / 8
    lathe(b.g("stone2", v), (x, y, 0), [(r + 0.12, 0), (r + 0.12, 0.7), (r - 0.05, 0.78)], WHITE, 8, 0, spin=spin)
    glass = b.g("glass", v)
    lathe(glass, (x, y, 0), [(r - 0.08, 0.7), (r - 0.08, 1.6, (0.20, 0.50, 0.40)), (r - 0.08, 3.0)], (0.10, 0.32, 0.24), 8, 0, spin=spin)
    for i in range(8):
        a = spin + i * math.tau / 8
        d = V((math.cos(a), math.sin(a), 0))
        b.box("timber", V((x, y, 1.9)) + d * (r - 0.03), (0.17, 0.17, 2.4), 0.03, a, vol=v)
    for z in (0.82, 1.95, 2.98):
        lathe(b.g("timber", v), (x, y, z), [(r - 0.08, -0.07), (r + 0.02, -0.06), (r + 0.02, 0.06), (r - 0.08, 0.07)], WHITE, 8, 0, spin=spin)
    rng = random.Random(8)      # leaves pressed against the panes
    flat = r * math.cos(math.pi / 8)
    g = b.g("paint", v)
    for k, a in enumerate((math.pi / 4, math.pi / 2, math.pi * 0.75)):
        with b.at((x + math.sin(a) * flat, y - math.cos(a) * flat, 0.9), a):
            plants(b.g("paint", v), (0, 0, 0), 0.45, rng, 7, [VIOLET, PETALS[1]], (0.42, 0.05))
            plants(b.g("paint", v), ((k - 1) * 0.25, 0, 0.62), 0.42, rng, 5, [PETALS[4]], (0.28, 0.04))
    b.cone((x, y, 3.0), [(r + 0.38, 0), (r + 0.16, 0.12), (r + 0.02, 0.5), (r * 0.86, 1.0), (r * 0.6, 1.42), (r * 0.28, 1.68), (0.22, 1.8)], 24, "round2", "dome")
    lathe(b.g("timber", v), (x, y, 3.0), [(r + 0.34, 0.0), (r - 0.1, -0.02)], WHITE, 24, 0)
    lathe(b.g("gold", v), (x, y, 4.72), [(0.34, 0), (0.36, 0.1), (0.22, 0.2), (0.26, 0.34), (0, 0.34)], WHITE, 12, 0.4)
    crystal(b, (x, y, 5.0), 0.30, 1.15, VIOLET, v)


def crystal(b, at, r, h, color, vol, lean=(0, 0), spin=0.3):
    with tipped(b, Matrix.Translation(V(at)) @ Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y")):
        lathe(b.g("glass", vol), (0, 0, 0), [(r * 0.6, 0, blend(color, NIGHT, 0.25)), (r, h * 0.3, color), (r * 0.82, h * 0.68, blend(color, (1, 1, 1), 0.35)), (0, h)], color, 6, 0, 0.12, 0, spin)


def chimney_twist(b):
    """Square stones, each turned a little further than the one below."""
    x, y, z = -5.0, -0.9, 8.0
    n = 11
    for i in range(n):
        t = i / (n - 1)
        off = math.sin(t * 5.0) * 0.16 + t * 0.12
        w = 0.92 - 0.30 * t
        b.box("stone2", (x + off, y, z + i * 0.31), (w, w, 0.33), 0.05, i * 0.24, vol="chimney", shade=0.9 + 0.1 * (i % 2))
    b.box("stone2", (x + 0.0, y, z + n * 0.31), (0.86, 0.86, 0.16), 0.05, 0.5, vol="chimney")
    lathe(b.g("paint", "chimney"), (x, y, z + n * 0.31 + 0.06), [(0.24, 0), (0.19, 0.26), (0.24, 0.32), (0.24, 0.38), (0.15, 0.38), (0.14, 0.2), (0, 0.2)], CLAY, 10, 0.6)


def sign(b):
    """A golden crescent with a glowing star in its arms."""
    x, y, z = 0.75, -3.7, 5.35
    b.beam((x, y, z), (x, y - 1.75, z), 0.15, vol="sign")
    b.beam((x, y, z - 0.75), (x, y - 0.75, z - 0.05), 0.11, vol="sign")
    y -= 0.98
    g = b.g("paint", "sign")
    g.paint = IRON
    tube(g, [(x, y - 0.1, z), (x, y - 0.1, z - 0.32)], [0.026] * 2, 5, (1, 1))
    # turned so that street and gate both see its face
    with tipped(b, Matrix.Translation((x, y, z - 1.02)) @ Matrix.Rotation(math.pi / 3.2, 4, "Z") @ Matrix.Rotation(-0.35, 4, "Y")):
        moon(b.g("gold", "sign"), 0.76, 0.2)
        with tipped(b, Matrix.Translation((0.30, 0, 0))):
            g = b.g("glass", "sign")
            g.paint = (1.0, 0.72, 0.20)
            star(g, 0.36, 0.16)


def mushroom(b, at, s, color, vol="garden"):
    lathe(b.g("paint", vol), at, [(0.10 * s, 0), (0.07 * s, 0.3 * s), (0.08 * s, 0.5 * s)], (0.93, 0.88, 0.80), 7, 0.7)
    lathe(b.g("glass", vol), V(at) + UP * 0.44 * s, [(0.10 * s, 0.04 * s, blend(color, NIGHT, 0.4)), (0.36 * s, 0, color), (0.34 * s, 0.13 * s, blend(color, (1, 1, 1), 0.2)), (0.18 * s, 0.30 * s, blend(color, (1, 1, 1), 0.35)), (0, 0.35 * s)], color, 10, 0.8)


def curl(b, at, s, turn, color, vol="garden"):
    """A stalk that ends in a spiral with a glowing bud."""
    pts = [V((0, 0, 0)), V((0.05, 0, 0.45)), V((0.0, 0, 0.9))]
    for i in range(9):
        a = math.pi - i * 0.62
        q = 0.30 * (1 - i / 11)
        pts.append(V((0.30 + math.cos(a) * q, 0, 1.0 + math.sin(a) * q)))
    with b.at(at, turn):
        g = b.g("paint", vol)
        g.paint = (0.36, 0.56, 0.44)
        tube(g, [p * s for p in pts], [0.075 * s * (1 - 0.055 * i) for i in range(len(pts))], 6, [0.75 + 0.25 * i / 11 for i in range(len(pts))])
        end = pts[-1] * s
        lathe(b.g("glass", vol), end, [(0, -0.09 * s), (0.09 * s, 0), (0, 0.09 * s)], color, 7, 0.8)
        for z in (0.3, 0.6):
            g = b.g("paint", vol)
            for q in (-1, 1):
                g.paint = LEAF
                p = V((0.04, 0, z)) * s
                g.tri((p, p + V((q * 0.20, -0.10, 0.10)) * s, p + V((q * 0.34, 0, 0.22)) * s), [UP] * 3, (0.8, 1, 1), 0.6, UP)
                g.tri((p, p + V((q * 0.20, 0.10, 0.10)) * s, p + V((q * 0.34, 0, 0.22)) * s), [UP] * 3, (0.8, 1, 1), 0.6, UP)


def bed(b, at, w, d, seed):
    """A bed of soil behind a stone edge."""
    x, y = at
    rng = random.Random(seed)
    b.box("paint", (x, y, 0.1), (w, d, 0.24), 0.04, vol="garden", color=SOIL)
    n = round(w / 0.42)
    for i in range(n):
        b.box("stone2", (x - w / 2 + (i + 0.5) * w / n, y - d / 2, 0.13), (w / n * 0.94, 0.2, 0.3 + rng.uniform(0, 0.08)), 0.06, rng.uniform(-0.08, 0.08), vol="garden")
    for s in (-1, 1):
        for k in range(max(1, round(d / 0.45))):
            b.box("stone2", (x + s * w / 2, y - d / 2 + (k + 0.6) * 0.42, 0.13), (0.2, 0.4, 0.3), 0.06, vol="garden")


def garden(b):
    rng = random.Random(3)
    bed(b, (-5.75, -4.45), 1.1, 1.0, 1)
    curl(b, (-6.0, -4.3, 0.2), 1.5, 0.2, VIOLET)
    mushroom(b, (-5.55, -4.6, 0.2), 1.1, TEAL)
    mushroom(b, (-5.95, -4.75, 0.2), 0.7, VIOLET)
    bed(b, (-1.75, -4.55), 0.9, 0.85, 2)
    mushroom(b, (-1.9, -4.45, 0.2), 1.35, VIOLET)
    mushroom(b, (-1.5, -4.7, 0.2), 0.8, TEAL)
    # Crystals grow at the foot of the turret.
    for x, y, r, h, lean, color in ((0.95, -4.35, 0.24, 1.25, (0.12, -0.12), VIOLET), (1.3, -4.6, 0.18, 0.85, (0.3, 0.25), TEAL), (0.68, -4.65, 0.16, 0.7, (0.3, -0.4), TEAL), (1.12, -4.8, 0.12, 0.45, (0.5, 0.0), VIOLET)):
        crystal(b, (x, y, 0.0), r, h, color, "garden", lean)
    g = b.g("paint", "garden")
    g.paint = (0.62, 0.60, 0.60)
    for i in range(5):
        a = i * 1.26
        boulder(g, (1.0 + math.cos(a) * 0.45, -4.55 + math.sin(a) * 0.32, 0.05), (0.18, 0.16, 0.16), 5, rng, 0.05, i)
    curl(b, (6.35, -4.3, 0.0), 1.55, -0.5, TEAL)
    mushroom(b, (5.95, -4.55, 0.0), 1.0, POTIONS[1])
    mushroom(b, (6.3, -3.9, 0.0), 0.75, VIOLET)
    mushroom(b, (6.45, 0.55, 0.0), 1.2, VIOLET)
    mushroom(b, (6.25, 0.1, 0.0), 0.8, TEAL)


if __name__ == "__main__":
    b = Building()
    hall(b); turret(b); bay(b); plant_room(b); chimney_twist(b); sign(b); garden(b)
    ivy(b, (-6.1, -3.75, 3.3), FRONT, 0.7, 2.3, 4, True)
    ivy(b, (3.02, 0.9, 3.0), RIGHT, 0.7, 3.0, 9, True)
    b.export("magic_shop")
