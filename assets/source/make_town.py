"""Things that stand about in Ravenfall -> assets/environments/town/*.glb
  Blender --background --factory-startup --python assets/source/make_town.py

Uses the tools of make_forest.py, but painted: vertex colours carry the real (sRGB) colours, so one
material does for wood, iron and flowers alike. Parts: "body"; "glow" (lamp glass); and on the market
stall and the booth "cloth", the stripes that the game colours. Metres, Z up; the front is -Y (Godot's +Z).
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector as V
from make_forest import Geo, UP, boulder, mix, tube

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "environments", "town")
WOOD, WOOD_DARK, WOOD_PALE = (0.60, 0.41, 0.25), (0.43, 0.28, 0.17), (0.76, 0.57, 0.37)
IRON, STONE, STONE_DARK = (0.24, 0.25, 0.29), (0.80, 0.77, 0.71), (0.63, 0.61, 0.57)
CLAY, SOIL, HAY, SACK = (0.72, 0.42, 0.29), (0.33, 0.23, 0.16), (0.88, 0.72, 0.36), (0.80, 0.70, 0.52)
LEAF, LEAF_LIGHT = (0.32, 0.54, 0.24), (0.45, 0.66, 0.30)
PETALS = [(0.95, 0.36, 0.40), (0.98, 0.80, 0.34), (0.97, 0.93, 0.86), (0.75, 0.50, 0.92), (1.0, 0.62, 0.74)]


class Paint(Geo):
    """Geo whose shades are multiplied by the colour in `paint`, and whose points go through `place`."""
    def __init__(self):
        super().__init__()
        self.paint, self.place = (1, 1, 1), Matrix.Identity(4)

    def tri(self, pts, soft, cols, k, out=None):
        turn = self.place.to_3x3()
        super().tri([self.place @ V(p) for p in pts], [(turn @ V(s)).normalized() for s in soft],
                    [tuple(c * p for p in self.paint) for c in cols], k, turn @ V(out) if out is not None else None)


def box(g, at, size, color, chamfer=0.02, turn=0.0, tilt=(0, 0), shade=1.0):
    """A block with cut edges: `at` is its middle; darker underneath, a touch lighter on top."""
    keep = g.place
    g.paint = tuple(c * shade for c in color)
    g.place = keep @ Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y")
    h = [s / 2 for s in size]
    c = min(chamfer, min(h) * 0.6)
    def light(z):
        return 0.80 + 0.2 * (z / h[2] * 0.5 + 0.5)
    def quad(a, b, d, e, out, lift=0.0):
        s = [min(1, light(p[2]) + lift) for p in (a, b, d, e)]
        g.tri((a, b, d), [out] * 3, (s[0], s[1], s[2]), 0, out)
        g.tri((a, d, e), [out] * 3, (s[0], s[2], s[3]), 0, out)
    def corner(axis, sx, sy, sz):
        """The corner point that lies in the face across `axis`."""
        return tuple(s * (h[i] if i == axis else h[i] - c) for i, s in enumerate((sx, sy, sz)))
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        for s in (-1, 1):
            ps = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [0, 0, 0]; k[axis], k[u], k[v] = s, su, sv
                ps.append(corner(axis, *k))
            out = V((0, 0, 0)); out[axis] = s
            quad(*ps, out)
        for su in (-1, 1):      # the cut edges running along `axis`
            for sv in (-1, 1):
                ps = []
                for end, face in ((-1, u), (1, u), (1, v), (-1, v)):
                    k = [0, 0, 0]; k[axis], k[u], k[v] = end, su, sv
                    ps.append(corner(face, *k))
                out = V((0, 0, 0)); out[u], out[v] = su, sv
                quad(*ps, out, 0.08)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                ps = [corner(a, sx, sy, sz) for a in range(3)]
                g.tri(ps, [V((sx, sy, sz))] * 3, [light(ps[2][2])] * 3, 0, V((sx, sy, sz)))
    g.place = keep


def lathe(g, at, profile, color, seg=12, soft=0.6, staves=0.0, lobes=0.0, spin=0.0):
    """Turned shape. profile: (radius, height[, colour]) from the bottom up. staves: how much every other
    strip is darker. lobes: how much the rim waves in and out."""
    at = V(at)
    def ring(r, z):
        return [at + V((math.cos(a) * r * w, math.sin(a) * r * w, z)) for a, w in
                ((spin + i * math.tau / seg, 1 + lobes * (1 if i % 2 else -1)) for i in range(seg))]
    top = profile[-1][1] or 1
    for (r0, z0, *c0), (r1, z1, *_) in zip(profile, profile[1:]):
        g.paint = c0[0] if c0 else color
        low, high = ring(r0, z0), ring(r1, z1)
        slope = V((z1 - z0, r0 - r1))       # outwards, up
        if slope.length < 1e-6:
            continue
        slope.normalize()
        for i in range(seg):
            j = (i + 1) % seg
            a = spin + (i + 0.5) * math.tau / seg
            out = V((math.cos(a) * slope.x, math.sin(a) * slope.x, slope.y))
            ns = [V((math.cos(b) * slope.x, math.sin(b) * slope.x, slope.y)) for b in (spin + i * math.tau / seg, spin + (i + 1) * math.tau / seg)]
            s = 1 - staves * (i % 2)
            s0, s1 = s * mix(0.80, 1.0, z0 / top), s * mix(0.80, 1.0, z1 / top)
            g.tri((low[i], low[j], high[j]), (ns[0], ns[1], ns[1]), (s0, s0, s1), soft, out)
            g.tri((low[i], high[j], high[i]), (ns[0], ns[1], ns[0]), (s0, s1, s1), soft, out)


def plants(g, at, size, rng, count, petals, spread=(1.0, 1.0)):
    """Leaves in a low heap with flowers on top."""
    at = V(at)
    for i in range(count):
        a, r = i * 2.4, math.sqrt((i + 0.5) / count)
        p = at + V((math.cos(a) * r * spread[0], math.sin(a) * r * spread[1], (1 - r * r) * size * 0.8))
        g.paint = LEAF if i % 2 else LEAF_LIGHT
        for n in range(5):
            b = a + n * math.tau / 5
            out = V((math.cos(b), math.sin(b), 0.75 + 0.5 * (n % 2))).normalized()
            side = out.cross(UP).normalized() * size * 0.24
            m, tip = p + out * size * 0.5, p + out * size - UP * size * 0.12
            up = (out + UP).normalized()
            for one, other in ((m - side, m + side),):
                g.tri((p, one, other), [up] * 3, (0.62, 0.85, 0.85), 0.8, up)
                g.tri((one, tip, other), [up] * 3, (0.85, 1.0, 0.85), 0.8, up)
        if petals and i % 2 == 0:
            g.paint = petals[(i // 2) % len(petals)]
            boulder(g, p + UP * size * rng.uniform(0.55, 0.85), (size * 0.29, size * 0.29, size * 0.36), 5, rng, 0.05, a)


def lantern(g, glow, at, size):
    """Six-sided lamp; `at` is the middle of its underside."""
    at = V(at)
    lathe(g, at, [(0.02 * size, -0.08 * size), (0.13 * size, 0.0), (0.17 * size, 0.03 * size), (0.17 * size, 0.07 * size), (0.0, 0.07 * size)], IRON, 6, 0)
    lathe(glow, at, [(0.125 * size, 0.07 * size), (0.19 * size, 0.42 * size)], (1, 1, 1), 6, 0.3)
    for i in range(6):
        a = i * math.tau / 6
        d = V((math.cos(a), math.sin(a), 0))
        g.paint = IRON
        tube(g, [at + d * 0.135 * size + UP * 0.06 * size, at + d * 0.2 * size + UP * 0.43 * size], [0.016 * size] * 2, 4, (0.9, 1))
    lathe(g, at, [(0.0, 0.42 * size), (0.27 * size, 0.42 * size), (0.26 * size, 0.47 * size), (0.12 * size, 0.60 * size), (0.07 * size, 0.62 * size), (0.05 * size, 0.68 * size), (0.0, 0.76 * size)], IRON, 6, 0)


def lamp_post(g, glow, rng):
    box(g, (0, 0, 0.09), (0.52, 0.52, 0.18), STONE_DARK, 0.05)
    lathe(g, (0, 0, 0), [(0.20, 0.18), (0.20, 0.28), (0.13, 0.34), (0.10, 0.55), (0.13, 0.59), (0.13, 0.64), (0.065, 0.70), (0.05, 2.35), (0.09, 2.40), (0.09, 2.46), (0.05, 2.50), (0.05, 2.62)], IRON, 8)
    lantern(g, glow, (0, 0, 2.66), 1.25)
    g.paint = IRON      # an arm with a basket of flowers
    tube(g, [(0, 0, 2.05), (0.22, 0, 2.28), (0.46, 0, 2.30), (0.52, 0, 2.18)], [0.026, 0.026, 0.024, 0.02], 5, (0.9, 1, 1, 0.9))
    for a in range(3):
        q = a * math.tau / 3
        tube(g, [(0.52, 0, 2.18), (0.52 + 0.17 * math.cos(q), 0.17 * math.sin(q), 1.90)], [0.009, 0.009], 3, (0.9, 0.9))
    lathe(g, (0.52, 0, 1.72), [(0.03, 0.0), (0.13, 0.04), (0.19, 0.18), (0.0, 0.18)], WOOD_DARK, 9)
    plants(g, (0.52, 0, 1.88), 0.17, rng, 9, PETALS[:3], (0.17, 0.17))


def wall_lantern(g, glow, rng):
    """Hangs from a wall at y = 0; the bracket is at the origin."""
    box(g, (0, -0.02, -0.06), (0.12, 0.05, 0.36), IRON, 0.012)
    g.paint = IRON
    tube(g, [(0, -0.02, 0.0), (0, -0.24, 0.10), (0, -0.44, 0.06)], [0.024, 0.022, 0.018], 5, (0.9, 1, 1))
    tube(g, [(0, -0.02, -0.18), (0, -0.16, -0.10), (0, -0.24, 0.08)], [0.016, 0.014, 0.012], 4, (0.8, 0.9, 1))
    lantern(g, glow, (0, -0.44, -0.56), 0.82)


def bench(g, glow, rng):
    for x in (-0.80, 0.80):
        box(g, (x, 0.0, 0.22), (0.09, 0.50, 0.08), IRON, 0.02)
        box(g, (x, -0.21, 0.23), (0.09, 0.08, 0.46), IRON, 0.02)
        box(g, (x, 0.24, 0.47), (0.09, 0.08, 0.96), IRON, 0.02, 0, (-0.14, 0))
    for i in range(4):
        box(g, (0, -0.24 + i * 0.145, 0.48), (2.0, 0.125, 0.06), WOOD, 0.018, 0, (0, 0), (0.95, 1.05, 0.9, 1.0)[i])
    for i in range(3):
        box(g, (0, 0.215 + i * 0.022, 0.64 + i * 0.14), (2.0, 0.05, 0.12), WOOD, 0.018, 0, (-0.14, 0), (1.0, 0.92, 1.05)[i])


def barrel(g, glow, rng, at=(0, 0, 0)):
    lathe(g, at, [(0.30, 0.0), (0.345, 0.14), (0.355, 0.14, IRON), (0.375, 0.24, IRON), (0.365, 0.24), (0.395, 0.45), (0.365, 0.66), (0.375, 0.66, IRON), (0.355, 0.76, IRON), (0.345, 0.76), (0.31, 0.90), (0.27, 0.90), (0.27, 0.85, WOOD_PALE), (0.0, 0.85)], WOOD, 14, 0.35, 0.13)


def barrels(g, glow, rng):
    barrel(g, glow, rng, (-0.40, 0.06, 0))
    barrel(g, glow, rng, (0.40, 0.14, 0))
    keep = g.place      # a third one lying in front
    g.place = keep @ Matrix.Translation((0.40, -0.60, 0.33)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(0.3, 4, "X") @ Matrix.Diagonal((0.84, 0.84, 0.84, 1))
    barrel(g, glow, rng, (0, 0, -0.45))
    g.place = keep


def crate(g, at, s, turn, rng):
    keep = g.place
    g.place = keep @ Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z")
    box(g, (0, 0, s * 0.5), (s * 0.90, s * 0.90, s * 0.90), WOOD_DARK, 0.01, 0, (0, 0), 0.8)
    for side in range(4):
        q = g.place
        g.place = q @ Matrix.Rotation(side * math.pi / 2, 4, "Z")
        for i in range(4):
            box(g, (0, -s * 0.46, s * (0.17 + i * 0.22)), (s * 0.96, s * 0.05, s * 0.20), WOOD, 0.012, 0, (0, 0), rng.uniform(0.88, 1.08))
        for x in (-1, 1):
            box(g, (x * s * 0.42, -s * 0.50, s * 0.5), (s * 0.14, s * 0.05, s), WOOD_PALE, 0.012)
        box(g, (0, -s * 0.50, s * 0.5), (s * 0.95, s * 0.04, s * 0.12), WOOD_PALE, 0.012, 0, (0, 0.75))
        g.place = q
    for i in range(4):
        box(g, (0, s * (-0.36 + i * 0.24), s * 0.97), (s * 1.02, s * 0.22, s * 0.06), WOOD, 0.012, 0, (0, 0), rng.uniform(0.92, 1.1))
    g.place = keep


def sack(g, at, s, rng):
    lathe(g, at, [(0.24 * s, 0), (0.33 * s, 0.10 * s), (0.34 * s, 0.30 * s), (0.25 * s, 0.50 * s), (0.10 * s, 0.60 * s), (0.08 * s, 0.63 * s, WOOD_DARK), (0.09 * s, 0.66 * s), (0.17 * s, 0.76 * s), (0.0, 0.70 * s)], SACK, 11, 0.7, 0.05, 0.03, rng.uniform(0, 1))


def crates(g, glow, rng):
    crate(g, (-0.38, 0.12, 0), 0.78, 0.12, rng)
    crate(g, (0.48, 0.20, 0), 0.62, -0.25, rng)
    crate(g, (-0.32, 0.10, 0.80), 0.50, 0.5, rng)
    sack(g, (0.32, -0.42, 0), 0.95, rng)
    sack(g, (-0.32, -0.60, 0), 0.75, rng)


def planter(g, glow, rng):
    """A stone trough of flowers, 1.8 m long."""
    box(g, (0, 0, 0.06), (1.86, 0.76, 0.12), STONE_DARK, 0.03)
    for y in (-0.29, 0.29):
        box(g, (0, y, 0.30), (1.74, 0.12, 0.42), STONE, 0.03)
    for x in (-0.82, 0.82):
        box(g, (x, 0, 0.30), (0.12, 0.62, 0.42), STONE, 0.03)
        box(g, (x, 0, 0.52), (0.20, 0.74, 0.09), STONE, 0.025)
    for y in (-0.30, 0.30):
        box(g, (0, y, 0.52), (1.52, 0.16, 0.08), STONE, 0.025)
    box(g, (0, 0, 0.42), (1.56, 0.50, 0.10), SOIL, 0.01)
    plants(g, (0, 0, 0.46), 0.25, rng, 26, PETALS, (0.74, 0.22))


def pot(g, glow, rng, petals):
    lathe(g, (0, 0, 0), [(0.21, 0), (0.31, 0.38), (0.36, 0.38), (0.37, 0.50), (0.31, 0.50), (0.30, 0.44, SOIL), (0.0, 0.44)], CLAY, 12, 0.6)
    g.paint = LEAF
    for i, (x, y, z, r) in enumerate(((0, 0, 0.45, 0.34), (0.12, -0.10, 0.72, 0.25), (-0.12, 0.10, 0.66, 0.24))):
        boulder(g, (x, y, z), (r, r, r * 1.5), 0, rng, 0.12, i)
    plants(g, (0, 0, 0.72), 0.25, rng, 15, petals, (0.33, 0.33))


def pot_a(g, glow, rng):
    pot(g, glow, rng, PETALS[:2])


def pot_b(g, glow, rng):
    pot(g, glow, rng, [PETALS[3], PETALS[4]])


def pot_c(g, glow, rng):
    pot(g, glow, rng, None)


def wheel(g, at, r):
    at = V(at)
    for i in range(10):     # rim, spokes, hub; its axle runs along X
        a = i * math.tau / 10
        box(g, at + V((0, math.cos(a) * r * 0.90, math.sin(a) * r * 0.90)), (0.09, r * 0.60, 0.10), WOOD_DARK, 0.02, 0, (a + math.pi / 2, 0))
        if i % 2 == 0:
            box(g, at + V((0, math.cos(a) * r * 0.45, math.sin(a) * r * 0.45)), (0.05, r * 0.85, 0.06), WOOD, 0.01, 0, (a, 0))
    box(g, at, (0.17, 0.17, 0.17), IRON, 0.04)


def cart(g, glow, rng):
    """A hand cart loaded with hay; the shafts rest on the ground in front."""
    for x in (-0.68, 0.68):
        wheel(g, (x, 0.12, 0.48), 0.48)
    box(g, (0, 0.12, 0.48), (1.3, 0.08, 0.08), IRON, 0.02)
    keep = g.place
    g.place = keep @ Matrix.Translation((0, 0.12, 0.60)) @ Matrix.Rotation(0.16, 4, "X")
    for i in range(5):
        box(g, (-0.42 + i * 0.21, 0, 0), (0.20, 1.7, 0.06), WOOD, 0.015, 0, (0, 0), rng.uniform(0.9, 1.08))
    for x in (-0.54, 0.54):
        for i in range(2):
            box(g, (x, 0, 0.16 + i * 0.20), (0.05, 1.7, 0.17), WOOD, 0.015, 0, (0, 0), rng.uniform(0.9, 1.08))
        for y in (-0.7, 0, 0.7):
            box(g, (x * 1.06, y, 0.18), (0.05, 0.09, 0.50), WOOD_DARK, 0.015)
        box(g, (x * 0.8, -1.35, -0.02), (0.07, 1.5, 0.08), WOOD_DARK, 0.02)
    box(g, (0, 0.84, 0.24), (1.08, 0.05, 0.42), WOOD, 0.015)
    g.paint = HAY
    for x, y, z, r in ((0, 0.35, 0.05, 0.50), (-0.12, -0.30, 0.05, 0.46), (0.18, 0.02, 0.18, 0.44)):
        boulder(g, (x, y, z), (r, r * 1.1, 0.55), 7, rng, 0.10, x * 5)
    for i in range(46):     # loose straw
        a, r = i * 2.4, math.sqrt(i / 46)
        p = V((math.cos(a) * r * 0.45, math.sin(a) * r * 0.75, 0.62 - 0.32 * r * r))
        d = V((math.cos(a * 1.7), math.sin(a * 1.7), rng.uniform(-0.1, 0.7))).normalized()
        w = d.cross(UP).normalized() * 0.018
        g.tri((p - w, p + w, p + d * 0.30), [UP] * 3, (0.8, 0.8, 1.0), 0.8, UP)
    g.place = keep


def signpost(g, glow, rng):
    stones = [(0.24, 0.10, 0.16, 0.18), (-0.20, 0.14, 0.18, 0.16), (0.02, -0.24, 0.17, 0.15)]
    g.paint = STONE_DARK
    for x, y, w, h in stones:
        boulder(g, (x, y, -0.03), (w, w * 0.85, h), 3, rng, 0.1, x * 9)
    box(g, (0, 0, 1.25), (0.15, 0.15, 2.5), WOOD_DARK, 0.03)
    lathe(g, (0, 0, 2.5), [(0.12, 0.0), (0.12, 0.05), (0.0, 0.20)], WOOD, 4, 0, 0, 0, math.pi / 4)
    for z, turn, side, shade in ((2.12, 0.15, 1, 1.05), (1.78, -0.35, -1, 0.95), (1.44, 0.75, 1, 1.0)):
        keep = g.place
        g.place = keep @ Matrix.Translation((0, 0, z)) @ Matrix.Rotation(turn, 4, "Z")
        box(g, (side * 0.32, -0.10, 0), (0.95, 0.05, 0.25), WOOD_PALE, 0.02, 0, (0, 0), shade)
        box(g, (side * 0.80, -0.10, 0), (0.178, 0.049, 0.178), WOOD_PALE, 0.02, 0, (0, math.pi / 4), shade)
        for i in range(3):      # strokes that pass for writing
            box(g, (side * (0.08 + i * 0.24), -0.13, 0.0), (0.16, 0.012, 0.035), WOOD_DARK, 0.004)
        g.place = keep


def stall(g, cloth, rng):
    """Counter top at 1.0 m, 2.7 m wide; the customer stands at -Y."""
    for x in (-1.24, 1.24):
        box(g, (x, 0.70, 1.21), (0.11, 0.11, 2.42), WOOD_DARK, 0.025)
        box(g, (x, -0.70, 1.01), (0.11, 0.11, 2.02), WOOD_DARK, 0.025)
        box(g, (x, 0.0, 2.11), (0.08, 1.50, 0.08), WOOD_DARK, 0.02, 0, (0.24, 0))
        box(g, (x, -0.52, 1.80), (0.06, 0.40, 0.06), WOOD, 0.015, 0, (-0.85, 0))
    for y, z in ((0.70, 2.32), (-0.70, 1.92)):
        box(g, (0, y, z), (2.6, 0.08, 0.09), WOOD_DARK, 0.02)
    for i in range(12):     # boarded front and ends
        box(g, (-1.17 + i * 0.213, -0.60, 0.50), (0.20, 0.05, 0.86), WOOD, 0.015, 0, (0, 0), rng.uniform(0.86, 1.08))
    for x in (-1.27, 1.27):
        for i in range(4):
            box(g, (x, -0.50 + i * 0.213, 0.50), (0.05, 0.20, 0.86), WOOD, 0.015, 0, (0, 0), rng.uniform(0.86, 1.08))
    box(g, (0, -0.64, 0.82), (2.62, 0.05, 0.10), WOOD_DARK, 0.015)
    for i in range(4):
        box(g, (0, -0.56 + i * 0.25, 0.96), (2.76, 0.24, 0.07), WOOD_PALE, 0.018, 0, (0, 0), rng.uniform(0.94, 1.05))
    # The awning sags between its poles and ends in a scalloped edge.
    stripes, sub = 9, 4
    def at(u, v):   # u across, v from the back (0) to the front (1)
        x = -1.52 + 3.04 * u
        sag = -0.09 * math.sin(math.pi * v) * (0.6 + 0.4 * math.sin(math.pi * u)) - 0.05 * math.sin(math.pi * u) * v
        return V((x, 0.98 - 1.96 * v, 2.62 - 0.50 * v + sag))
    n = stripes * sub
    for i in range(n):
        odd = (i // sub) % 2
        geo = g if odd else cloth
        geo.paint = (0.97, 0.94, 0.86) if odd else (1, 1, 1)
        lift = 1.0 - 0.10 * math.cos((i % sub + 0.5) / sub * math.tau)
        for j in range(5):
            a, b, c, d = at(i / n, j / 5), at((i + 1) / n, j / 5), at((i + 1) / n, (j + 1) / 5), at(i / n, (j + 1) / 5)
            for tri in ((a, b, c), (a, c, d)):
                geo.tri(tri, [UP] * 3, [min(1, lift)] * 3, 0.3, UP)
        for v, out in ((1.0, V((0, -1, 0.2))), (0.0, V((0, 1, 0.2)))):   # hanging edge, front and back
            p, q = at(i / n, v), at((i + 1) / n, v)
            def drop(k):
                return UP * (0.17 + 0.13 * math.sin(math.pi * k / sub))
            r, s = p - drop(i % sub), q - drop(i % sub + 1)
            for tri, col in (((p, q, s), (0.95, 0.95, 0.8)), ((p, s, r), (0.95, 0.8, 0.8))):
                geo.tri(tri, [out] * 3, col, 0.5, out)


def booth(g, cloth, rng):
    """A player's stall: a low table under a striped cloth (top at 0.55 m, 1.8 m wide), a cushion to sit on behind it, and wares about it."""
    for x in (-0.78, 0.78):
        for y in (-0.28, 0.28):
            box(g, (x, y, 0.25), (0.09, 0.09, 0.50), WOOD_DARK, 0.02)
    box(g, (0, 0, 0.49), (1.76, 0.74, 0.06), WOOD, 0.015)
    for i in range(9):      # the cloth: stripes over the top, hanging down in scallops
        geo = cloth if i % 2 == 0 else g
        color = (1, 1, 1) if i % 2 == 0 else (0.97, 0.94, 0.86)
        x = -0.80 + i * 0.20
        box(geo, (x, 0, 0.535), (0.201, 0.80, 0.03), color, 0.008)
        for k, drop in ((-0.066, 0.24), (0.0, 0.29), (0.066, 0.24)):
            box(geo, (x + k, -0.405, 0.545 - drop / 2), (0.068, 0.025, drop), color, 0.008)
    for s in (-1, 1):
        box(cloth, (s * 0.905, 0, 0.44), (0.025, 0.80, 0.21), (1, 1, 1), 0.008)
    lathe(cloth, (0, 0.85, 0.0), [(0.0, 0.0), (0.30, 0.0), (0.37, 0.05), (0.36, 0.10), (0.28, 0.14), (0.0, 0.15)], (1, 1, 1), 16)
    sack(g, (-0.98, 0.72, 0), 0.8, rng)
    crate(g, (1.02, 0.66, 0), 0.42, 0.35, rng)


def fountain(g, glow, rng):
    """Water levels: 0.77 (radius 2.7), 2.37 (1.15) and 3.24 (0.42). Darker stone than the rest: it lies in full sun."""
    STONE, STONE_DARK = (0.64, 0.61, 0.56), (0.52, 0.50, 0.47)
    lathe(g, (0, 0, 0), [(3.32, 0.0), (3.32, 0.10), (3.24, 0.15)], STONE_DARK, 32, 0.2)
    lathe(g, (0, 0, 0), [(3.24, 0.15), (3.02, 0.17), (2.96, 0.24), (2.96, 0.58), (3.06, 0.66), (3.20, 0.70), (3.22, 0.80), (3.14, 0.86), (2.80, 0.86), (2.72, 0.80), (2.68, 0.30)], STONE, 32, 0.45)
    for i in range(16):
        a = i * math.tau / 16
        d = V((math.cos(a), math.sin(a), 0))
        box(g, d * 3.00 + UP * 0.41, (0.20, 0.34, 0.50), STONE, 0.05, a)
        if i % 2 == 0:      # a boss carved on every other post
            box(g, d * 3.10 + UP * 0.42, (0.07, 0.17, 0.17), STONE_DARK, 0.03, a, (math.pi / 4, 0))
    lathe(g, (0, 0, 0), [(0.92, 0.30), (0.92, 0.86), (0.80, 0.94), (0.62, 0.98), (0.50, 1.06), (0.40, 1.22), (0.34, 1.50), (0.36, 1.72), (0.46, 1.80), (0.46, 1.87), (0.38, 1.92)], STONE_DARK, 16, 0.6)
    lathe(g, (0, 0, 0), [(0.38, 1.92), (0.72, 2.00), (1.12, 2.16), (1.36, 2.34), (1.44, 2.38), (1.42, 2.45), (1.20, 2.45), (1.14, 2.38), (1.0, 2.25)], STONE, 24, 0.35, 0.10, 0.018)
    lathe(g, (0, 0, 0), [(0.34, 2.25), (0.34, 2.46), (0.24, 2.54), (0.16, 2.70), (0.15, 2.88), (0.22, 2.95), (0.16, 3.0)], STONE_DARK, 12, 0.6)
    lathe(g, (0, 0, 0), [(0.16, 3.0), (0.36, 3.08), (0.52, 3.20), (0.54, 3.28), (0.45, 3.28), (0.41, 3.20)], STONE, 16, 0.35, 0.10, 0.025)


def kerb(g, glow, rng):
    """One kerbstone; the game colours each its own grey."""
    box(g, (0, 0, 0.0), (0.42, 0.85, 0.18), (1, 1, 1), 0.045)


MODELS = [lamp_post, wall_lantern, bench, barrels, crates, planter, pot_a, pot_b, pot_c, cart, signpost, stall, fountain, kerb, booth]


def main():
    os.makedirs(OUT, exist_ok=True)
    for seed, make in enumerate(MODELS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        body, other = Paint(), Paint()
        make(body, other, random.Random(seed + 5))
        for part, geo in (("body", body), ("cloth" if make in (stall, booth) else "glow", other)):
            if geo.tris:
                geo.build(part, (1, 1, 1)).select_set(True)
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (OUT, make.__name__), export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
        print("CHECK", make.__name__, len(body.tris), "+", len(other.tris), "triangles")


if __name__ == "__main__":
    main()
