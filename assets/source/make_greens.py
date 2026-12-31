"""The greens of Ravenfall: fences, vegetable beds, the well, washing, a statue … -> assets/buildings/greens_*.glb
  Blender --background --factory-startup --python assets/source/make_greens.py

scripts/world/town_greens.gd says where they stand. Painted in their own colours (part `paint`), so that
everything on a green is drawn in one go; only the two roofs are tiles that the game colours.
Beds lie along Y (Godot's Z), fences and hedges along X; the front is -Y.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from make_town import HAY, SACK, wheel

ROPE, WATER, MOSS = (0.78, 0.66, 0.46), (0.28, 0.50, 0.66), (0.50, 0.58, 0.40)
CARVED, CREAM = (0.78, 0.78, 0.76), (0.95, 0.91, 0.82)
BED = (1.4, 3.0)


def leaf(g, at, way, length, width, droop=0.3, color=LEAF, both=True):
    """A pointed leaf from `at`, bending down towards its tip."""
    at, way = V(at), V(way).normalized()
    side = way.cross(UP)
    side = (side if side.length > 0.05 else V((1, 0, 0))).normalized() * width / 2
    m, tip = at + way * length * 0.5, at + way * length - UP * droop * length * 0.4
    up = side.cross(way).normalized()
    g.paint = color
    for out in (up, -up) if both else (up if up.z > 0 else -up,):
        s = 1.0 if out.z >= 0 else 0.72
        g.tri((at, m - side, m + side), [out] * 3, (0.62 * s, 0.9 * s, 0.9 * s), 0.5, out)
        g.tri((m - side, tip, m + side), [out] * 3, (0.9 * s, s, 0.9 * s), 0.5, out)


def pole(b, a, c, thick, color=WOOD_DARK):
    """A square beam from a to c (the kit's own takes no colour)."""
    a, c = V(a), V(c)
    d = c - a
    b.box("paint", (a + c) / 2, (d.length, thick, thick), 0.025, math.atan2(d.y, d.x), (0, -math.atan2(d.z, math.hypot(d.x, d.y))), color=color)


def bed(b, rng):
    """A frame of boards with soil in it, combed into rows. Gives the height of the soil."""
    w, d = BED
    for s in (-1, 1):
        b.box("paint", (s * (w / 2 - 0.04), 0, 0.15), (0.09, d, 0.3), 0.02, color=WOOD, shade=rng.uniform(0.9, 1.05))
        b.box("paint", (0, s * (d / 2 - 0.04), 0.14), (w - 0.1, 0.09, 0.28), 0.02, color=WOOD, shade=rng.uniform(0.85, 1.0))
        for e in (-1, 1):
            b.box("paint", (s * (w / 2 - 0.06), e * (d / 2 - 0.06), 0.19), (0.14, 0.14, 0.4), 0.03, color=WOOD_DARK)
    b.box("paint", (0, 0, 0.1), (w - 0.14, d - 0.14, 0.2), 0.02, color=SOIL)
    g = b.g("paint")
    g.paint = SOIL
    for i in range(3):
        x, r = (i - 1) * 0.42, 0.19
        for s in (-1, 1):
            quad(g, [(x + s * r, -d / 2 + 0.1, 0.2), (x + s * r, d / 2 - 0.1, 0.2), (x, d / 2 - 0.1, 0.29), (x, -d / 2 + 0.1, 0.29)], (s * 0.1, 0, 0.2), (0.8, 0.8, 1.15, 1.15))
    return 0.27


def cabbages():
    b, rng = Building(), random.Random(3)
    z = bed(b, rng)
    for i in range(3):
        for k in range(5):
            x, y, s = (i - 1) * 0.42, (k - 2) * 0.54 + (i % 2) * 0.1 - 0.05, rng.uniform(0.85, 1.12)
            red = k == 3
            pale, dark = ((0.66, 0.42, 0.66), (0.45, 0.32, 0.52)) if red else ((0.72, 0.86, 0.48), (0.42, 0.64, 0.36))
            g = b.g("paint")
            for ring, (n, l, lift) in enumerate(((6, 0.30, 0.35), (4, 0.24, 0.95))):
                for q in range(n):
                    a = q * math.tau / n + ring * 0.5 + k
                    leaf(g, (x + math.cos(a) * 0.04, y + math.sin(a) * 0.04, z), (math.cos(a), math.sin(a), lift), l * s, 0.25 * s, 0.1, dark if ring == 0 else tuple(mix(p, q2, 0.5) for p, q2 in zip(pale, dark)))
            lathe(g, (x, y, z), [(0.06 * s, 0), (0.14 * s, 0.08 * s), (0.13 * s, 0.18 * s), (0.06 * s, 0.25 * s), (0, 0.26 * s)], pale, 6, 0.7)
    b.export("greens_cabbages")


def carrots():
    b, rng = Building(), random.Random(5)
    z = bed(b, rng)
    for i in range(3):
        for k in range(8):
            x, y = (i - 1) * 0.42 + rng.uniform(-0.03, 0.03), (k - 3.5) * 0.35
            g = b.g("paint")
            lathe(g, (x, y, z - 0.03), [(0.055, 0), (0.06, 0.05), (0.03, 0.09), (0, 0.09)], (0.95, 0.52, 0.2), 6, 0.6)
            for q in range(6):
                a = q * 2.4 + k
                leaf(g, (x, y, z + 0.04), (math.cos(a) * 0.6, math.sin(a) * 0.6, 1), rng.uniform(0.32, 0.46), 0.17, 0.8, (LEAF_LIGHT, LEAF)[q % 2])
    b.export("greens_carrots")


def pumpkin(g, at, s, turn=0.0, color=(0.93, 0.53, 0.18)):
    lathe(g, at, [(0.12 * s, 0), (0.26 * s, 0.07 * s), (0.31 * s, 0.19 * s), (0.24 * s, 0.32 * s), (0.10 * s, 0.37 * s), (0.0, 0.34 * s)], color, 14, 0.55, 0.13, 0.05, turn)
    x, y, z = at
    g.paint = (0.45, 0.50, 0.26)
    tube(g, [(x, y, z + 0.33 * s), (x + 0.01, y, z + 0.42 * s), (x + 0.06 * s, y + 0.02, z + 0.47 * s)], [0.045 * s, 0.03 * s, 0.03 * s], 5, (0.8, 1, 1))


def pumpkins():
    b, rng = Building(), random.Random(8)
    z = bed(b, rng)
    g = b.g("paint")
    spots = [(-0.3, -1.1, 1.0), (0.32, -0.62, 1.25), (-0.28, -0.05, 1.15), (0.3, 0.45, 0.85), (-0.2, 0.95, 1.3)]
    for i, (x, y, s) in enumerate(spots):
        pumpkin(g, (x, y, z - 0.03), s, i, ((0.93, 0.53, 0.18), (0.96, 0.62, 0.22), (0.86, 0.45, 0.16))[i % 3])
    for i in range(26):     # broad leaves lying between them
        x, y = rng.uniform(-0.55, 0.55), rng.uniform(-1.32, 1.32)
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (0.3 * q[2]) ** 2 for q in spots):
            continue
        a = rng.uniform(0, math.tau)
        for t in (-0.55, 0, 0.55):
            leaf(g, (x, y, z + 0.08), (math.cos(a + t), math.sin(a + t), 0.35), 0.26, 0.2, 0.5, (LEAF, LEAF_LIGHT)[i % 2])
    b.export("greens_pumpkins")


def wheat():
    b, rng = Building(), random.Random(9)
    z = bed(b, rng)
    for i in range(6):
        for k in range(12):
            x, y = (i - 2.5) * 0.21 + rng.uniform(-0.05, 0.05), (k - 5.5) * 0.24 + rng.uniform(-0.05, 0.05)
            h, lx, ly = rng.uniform(0.62, 0.82), rng.uniform(-0.12, 0.02), rng.uniform(-0.02, 0.1)
            g = b.g("paint")
            foot, top = V((x, y, z - 0.03)), V((x + lx, y + ly, z + h))
            g.paint = (0.80, 0.70, 0.34)
            tube(g, [foot, top], [0.016, 0.012], 3, (0.6, 0.95))
            d = (top - foot).normalized()
            g.paint = (0.95, 0.78, 0.36) if (i + k) % 3 else (0.88, 0.68, 0.30)
            tube(g, [top - d * 0.02, top + d * 0.09, top + d * 0.25], [0.026, 0.052, 0.006], 3, (0.82, 0.95, 1))
            if k % 2:
                a = rng.uniform(0, math.tau)
                leaf(g, foot + (top - foot) * 0.4, (math.cos(a), math.sin(a), 1.1), 0.28, 0.05, 1.2, (0.72, 0.72, 0.36))
    b.export("greens_wheat")


def beans():
    """Runner beans on two wigwams of poles."""
    b, rng = Building(), random.Random(12)
    z = bed(b, rng)
    for y in (-0.72, 0.72):
        g = b.g("paint")
        apex = V((0, y, 1.75))
        for q in range(6):
            a = q * math.tau / 6 + 0.3
            foot = V((math.cos(a) * 0.45, y + math.sin(a) * 0.5, z - 0.03))
            g.paint = WOOD_PALE
            tube(g, [foot, foot.lerp(apex, 1.12)], [0.022, 0.018], 4, (0.8, 1))
            for i in range(13):
                t = (i + 0.5) / 14
                p, c = foot.lerp(apex, t), a + i * 2.1
                leaf(g, p, (math.cos(c), math.sin(c), 0.15), 0.31 * (1.15 - 0.5 * t), 0.27, 0.7, (LEAF, LEAF_LIGHT)[i % 2])
                if i % 4 == 2:
                    lathe(g, p + V((math.cos(a), math.sin(a), 0)) * 0.08, [(0, 0), (0.045, 0.03), (0, 0.08)], PETALS[0], 5, 0.5)
        lathe(g, apex - UP * 0.03, [(0.05, 0), (0.06, 0.04), (0.05, 0.08)], ROPE, 6, 0.5)
    b.export("greens_beans")


def fence():
    """2 m of rails, with the post at its start; `post` closes a run."""
    b = Building()
    b.box("paint", (-1, 0, 0.42), (0.15, 0.15, 0.84), 0.03, color=WOOD_DARK)
    lathe(b.g("paint"), (-1, 0, 0.83), [(0.12, 0), (0.12, 0.04), (0, 0.13)], WOOD, 4, 0, spin=math.pi / 4)
    for z, tilt, shade in ((0.36, 0.012, 0.92), (0.66, -0.015, 1.04)):
        b.box("paint", (0, -0.09, z), (2.1, 0.06, 0.13), 0.02, tilt=(0, tilt), color=WOOD, shade=shade)
    b.export("greens_fence")
    b = Building()
    b.box("paint", (0, 0, 0.42), (0.15, 0.15, 0.84), 0.03, color=WOOD_DARK)
    lathe(b.g("paint"), (0, 0, 0.83), [(0.12, 0), (0.12, 0.04), (0, 0.13)], WOOD, 4, 0, spin=math.pi / 4)
    b.export("greens_post")


def pickets():
    """2 m of low pale pickets for the churchyard."""
    b = Building()
    b.box("paint", (-1, 0, 0.37), (0.13, 0.13, 0.74), 0.03, color=CREAM, shade=0.93)
    lathe(b.g("paint"), (-1, 0, 0.73), [(0.10, 0), (0.10, 0.03), (0, 0.11)], CREAM, 4, 0, spin=math.pi / 4)
    for z in (0.2, 0.48):
        b.box("paint", (0, 0.02, z), (2.0, 0.05, 0.08), 0.015, color=CREAM, shade=0.88)
    for i in range(7):
        x, h = -0.75 + i * 0.25, 0.58 + (0.05, 0.02)[i % 2]
        g = b.g("paint")
        g.paint = CREAM
        z = h + 0.03
        for y, s in ((-0.052, -1), (-0.008, 1)):
            quad(g, [(x - 0.055, y, 0.03), (x + 0.055, y, 0.03), (x + 0.055, y, z), (x - 0.055, y, z)], (0, s, 0), (0.8, 0.8, 1, 1))
        for s in (-1, 1):
            quad(g, [(x + s * 0.055, -0.052, 0.03), (x + s * 0.055, -0.008, 0.03), (x + s * 0.055, -0.008, z), (x + s * 0.055, -0.052, z)], (s, 0, 0), (0.75, 0.75, 0.92, 0.92))
        for y, s in ((-0.052, -1), (-0.008, 1)):
            g.tri((V((x - 0.055, y, z)), V((x + 0.055, y, z)), V((x, y, z + 0.08))), [V((0, s, 0))] * 3, (1, 1, 1), 0, V((0, s, 0)))
        for s in (-1, 1):
            quad(g, [(x + s * 0.055, -0.052, z), (x + s * 0.055, -0.008, z), (x, -0.008, z + 0.08), (x, -0.052, z + 0.08)], (s, 0, 0.6))
    b.export("greens_pickets")
    b = Building()
    b.box("paint", (0, 0, 0.37), (0.13, 0.13, 0.74), 0.03, color=CREAM, shade=0.93)
    lathe(b.g("paint"), (0, 0, 0.73), [(0.10, 0), (0.10, 0.03), (0, 0.11)], CREAM, 4, 0, spin=math.pi / 4)
    b.export("greens_picket_post")


def hedge():
    """2 m of clipped box hedge."""
    b, rng = Building(), random.Random(21)
    b.box("paint", (0, 0, 0.3), (2.02, 0.46, 0.6), 0.09, color=(0.30, 0.50, 0.24))
    g = b.g("paint")
    for i in range(150):
        x, top = rng.uniform(-1, 1), i % 5 < 3
        if top:
            p, way = V((x, rng.uniform(-0.2, 0.2), 0.58)), V((rng.uniform(-1, 1), rng.uniform(-1, 1), 0.6))
        else:
            s = -1 if i % 5 == 3 else 1
            p, way = V((x, s * 0.215, rng.uniform(0.08, 0.55))), V((rng.uniform(-0.8, 0.8), s * 0.5, 0.8))
        leaf(g, p, way, 0.15, 0.1, 0.3, (LEAF, LEAF_LIGHT, (0.36, 0.60, 0.28))[i % 3], both=False)
    b.export("greens_hedge")


def flowers(name, petals, seed):
    """A bed of flowers, 2.4 x 1 m, edged with stones."""
    b, rng = Building(), random.Random(seed)
    b.box("paint", (0, 0, 0.09), (2.3, 0.9, 0.18), 0.05, color=SOIL)
    for i in range(5):
        for s in (-1, 1):
            b.box("paint", (-0.96 + i * 0.48, s * 0.47, 0.1), (0.46, 0.17, 0.2 + rng.uniform(-0.02, 0.04)), 0.045, rng.uniform(-0.08, 0.08), color=(STONE, STONE_DARK)[(i + (s > 0)) % 3 == 0])
    for i in (-1, 1):
        for s in (-1, 1):
            b.box("paint", (s * 1.18, i * 0.22, 0.1), (0.17, 0.42, 0.21), 0.045, rng.uniform(-0.08, 0.08), color=STONE)
    g = b.g("paint")
    for i, color in enumerate(petals):
        x = (i - (len(petals) - 1) / 2) * 2.1 / len(petals)
        plants(g, (x, 0, 0.17), 0.32, rng, 6, [color, tuple(mix(c, 1, 0.35) for c in color)], (1.0 / len(petals), 0.33))
    b.export("greens_" + name)


def scarecrow():
    b, rng = Building(), random.Random(31)
    pole(b, (0, 0.03, 0), (0, 0.03, 1.7), 0.09)
    g = b.g("paint")
    g.paint = WOOD_DARK
    tube(g, [(-0.72, 0.03, 1.30), (0, 0.03, 1.34), (0.72, 0.03, 1.28)], [0.035] * 3, 5, (0.9, 1, 0.9))
    shirt, patch, trousers = (0.74, 0.32, 0.28), (0.92, 0.76, 0.42), (0.36, 0.45, 0.62)
    lathe(g, (0, 0, 0.72), [(0.16, 0), (0.21, 0.06), (0.21, 0.42), (0.17, 0.62), (0.07, 0.70)], shirt, 9, 0.6)
    lathe(g, (0, 0, 0.74), [(0.215, 0), (0.225, 0.03), (0.215, 0.07)], ROPE, 9, 0.5)
    for s in (-1, 1):
        g.paint = shirt
        tube(g, [(s * 0.12, 0, 1.34), (s * 0.34, 0.02, 1.33), (s * 0.58, 0.03, 1.29)], [0.10, 0.10, 0.12], 7, (0.85, 0.95, 1))
        g.paint = trousers
        tube(g, [(s * 0.09, 0, 0.76), (s * 0.12, 0, 0.5), (s * 0.13, 0, 0.28)], [0.11, 0.10, 0.12], 7, (1, 0.9, 0.85))
        for i in range(9):      # straw at the cuffs
            a = i * math.tau / 9
            leaf(g, (s * 0.56, 0.03 + math.cos(a) * 0.05, 1.29 + math.sin(a) * 0.05), (s, math.cos(a) * 0.5, math.sin(a) * 0.5), 0.24, 0.05, 0.3, HAY)
            leaf(g, (s * 0.13 + math.cos(a) * 0.05, math.sin(a) * 0.05, 0.3), (math.cos(a) * 0.5, math.sin(a) * 0.5, -1), 0.17, 0.05, 0, HAY)
    b.box("paint", (0.08, -0.205, 1.02), (0.13, 0.02, 0.13), 0.005, tilt=(0.02, 0.2), color=patch)
    b.box("paint", (-0.1, -0.21, 0.87), (0.1, 0.02, 0.1), 0.005, tilt=(0, -0.15), color=trousers)
    g = b.g("paint")
    lathe(g, (0, -0.01, 1.42), [(0.07, 0), (0.17, 0.05), (0.21, 0.16), (0.19, 0.28), (0.10, 0.36), (0, 0.37)], SACK, 11, 0.8)
    lathe(g, (0, -0.01, 1.40), [(0.09, 0), (0.12, 0.02), (0.08, 0.05)], (0.42, 0.56, 0.38), 9, 0.4)
    for s in (-1, 1):
        lathe(g, (s * 0.075, -0.205, 1.585), [(0, -0.026), (0.026, 0), (0, 0.026)], IRON, 6, 0.4)
        pole(b, (s * 0.02, -0.215, 1.505), (s * 0.085, -0.195, 1.53), 0.018, WOOD_DARK)
    lathe(b.g("paint"), (0, -0.23, 1.545), [(0, -0.03), (0.03, 0), (0, 0.03)], (0.93, 0.52, 0.2), 5, 0)
    with b.at((0, 0, 1.68)):
        g = b.g("paint")
        g.place = g.place @ Matrix.Rotation(0.13, 4, "Y") @ Matrix.Rotation(-0.08, 4, "X")
        lathe(g, (0, 0, 0), [(0.0, -0.02), (0.38, -0.03), (0.39, 0.0), (0.20, 0.05)], HAY, 14, 0.4, 0.08, 0.02)
        lathe(g, (0, 0, 0), [(0.205, 0.04), (0.20, 0.11)], (0.70, 0.30, 0.26), 12, 0.6)
        lathe(g, (0, 0, 0), [(0.20, 0.11), (0.15, 0.27), (0.05, 0.34), (0, 0.34)], HAY, 12, 0.5, 0.08)
    # a crow that is not scared
    g = b.g("paint")
    g.place = g.place @ Matrix.Translation((0.44, 0.02, 1.42)) @ Matrix.Rotation(0.5, 4, "Z")
    crow = (0.22, 0.22, 0.30)
    keep = g.place
    g.place = keep @ Matrix.Rotation(-math.pi / 2 + 0.35, 4, "X")
    lathe(g, (0, -0.05, 0), [(0, -0.12), (0.07, -0.07), (0.085, 0.0), (0.05, 0.12), (0.045, 0.24), (0, 0.25)], crow, 7, 0.7)
    g.place = keep
    lathe(g, (0, -0.1, 0.09), [(0, 0), (0.06, 0.03), (0.055, 0.09), (0, 0.12)], crow, 7, 0.8)
    box(g, (0, -0.19, 0.14), (0.03, 0.09, 0.03), (0.95, 0.70, 0.25), 0.008)
    b.export("greens_scarecrow")


def well():
    b, rng = Building(), random.Random(41)
    g = b.g("paint")
    r = 0.86
    for row in range(2):
        n = 10
        for i in range(n):
            a = (i + row * 0.5) * math.tau / n
            box(g, (math.cos(a) * r, math.sin(a) * r, 0.19 + row * 0.37), (0.26 + rng.uniform(0, 0.05), 0.54, 0.37), (STONE_DARK, STONE)[rng.random() < 0.6], 0.05, a, (0, 0), rng.uniform(0.86, 1))
    for i in range(9):
        a = (i + 0.25) * math.tau / 9
        box(g, (math.cos(a) * r, math.sin(a) * r, 0.81), (0.42, 0.63, 0.13), STONE, 0.045, a, (0, 0), rng.uniform(0.93, 1))
    lathe(g, (0, 0, 0), [(0.76, 0.86), (0.74, 0.35)], STONE_DARK, 14, 0.5)
    g.paint = STONE_DARK
    ringpts = [(math.cos(i * math.tau / 14) * 0.76, math.sin(i * math.tau / 14) * 0.76) for i in range(14)]
    for (x0, y0), (x1, y1) in zip(ringpts, ringpts[1:] + ringpts[:1]):       # its inside, and the water
        quad(g, [(x0, y0, 0.8), (x1, y1, 0.8), (x1, y1, 0.4), (x0, y0, 0.4)], (-x0, -y0, 0), (0.8, 0.8, 0.45, 0.45))
        g.paint = WATER
        g.tri((V((0, 0, 0.52)), V((x0, y0, 0.52)), V((x1, y1, 0.52))), [UP] * 3, (1, 0.72, 0.72), 0, UP)
        g.paint = STONE_DARK
    for s in (-1, 1):
        b.box("paint", (s * 0.92, 0, 1.2), (0.17, 0.2, 2.0), 0.035, color=WOOD_DARK)
        pole(b, (s * 0.92, -0.5, 2.08), (s * 0.92, 0.5, 2.08), 0.14, WOOD)
        for e in (-1, 1):
            b.box("paint", (s * 0.92, e * 0.24, 1.86), (0.1, 0.09, 0.62), 0.02, tilt=(-e * 0.75, 0), color=WOOD)
    long, half, eave, peak = 1.3, 0.86, 1.98, 2.86
    for s in (-1, 1):       # the roof: two slopes with a kick at the eaves
        slope = [(half, eave), (half * 0.62, eave + 0.26), (0, peak)]
        for (y0, z0), (y1, z1) in zip(slope, slope[1:]):
            out = V((0, s * (z1 - z0), y0 - y1))
            top = [(-long, s * y0, z0), (long, s * y0, z0), (long, s * y1, z1), (-long, s * y1, z1)]
            quad(b.g("roof"), top, out, (0.92, 0.92, 1, 1))
            g = b.g("paint")
            g.paint = WOOD_DARK
            quad(g, [(x, y, z - 0.1) for x, y, z in top], -out, (0.8,) * 4)
            for e in (-1, 1):
                pole(b, (e * long, s * y0, z0 - 0.04), (e * long, s * y1, z1 - 0.04), 0.13)
        pole(b, (-long, s * half, eave - 0.05), (long, s * half, eave - 0.05), 0.1)
    for i in range(7):
        b.box("roof", (-long + 0.17 + i * 0.378, 0, peak + 0.02), (0.39, 0.26, 0.15), 0.05, shade=(1, 0.88)[i % 2])
    g = b.g("paint")
    keep = g.place      # the roller, with its crank
    g.place = keep @ Matrix.Translation((0, 0, 1.55)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    lathe(g, (0, 0, 0), [(0.05, -1.05), (0.05, -0.6), (0.11, -0.6), (0.11, 0.6), (0.05, 0.6), (0.05, 1.12)], WOOD, 8, 0.6)
    lathe(g, (0, 0, 0), [(0.13, -0.18), (0.14, -0.1), (0.14, 0.1), (0.13, 0.18)], ROPE, 8, 0.4)
    g.place = keep
    b.box("paint", (1.12, 0, 1.43), (0.05, 0.07, 0.32), 0.015, color=IRON)
    b.box("paint", (1.21, 0, 1.29), (0.22, 0.06, 0.06), 0.02, color=WOOD_PALE)
    g = b.g("paint")
    g.paint = ROPE
    tube(g, [(0, -0.13, 1.55), (0, -0.13, 1.28)], [0.02, 0.02], 5, (1, 1))
    bucket(b, (0, -0.13, 0.95), 0.95)
    bucket(b, (0.75, -1.18, 0), 1.1, water=True)
    for x, y, s in ((-0.98, -0.62, 0.16), (-1.16, -0.3, 0.11), (0.7, 0.95, 0.15)):
        g = b.g("paint")
        g.paint = MOSS
        boulder(g, (x, y, -0.03), (s, s * 0.9, s * 1.1), 4, rng, 0.1, x)
    b.export("greens_well")


def bucket(b, at, s, water=False):
    g = b.g("paint")
    x, y, z = at
    lathe(g, at, [(0.12 * s, 0), (0.135 * s, 0.05 * s), (0.142 * s, 0.05 * s, IRON), (0.148 * s, 0.09 * s, IRON), (0.142 * s, 0.09 * s), (0.17 * s, 0.24 * s), (0.178 * s, 0.24 * s, IRON), (0.18 * s, 0.28 * s, IRON), (0.15 * s, 0.28 * s, WOOD_DARK), (0.14 * s, 0.22 * s, WATER if water else WOOD_DARK), (0, 0.22 * s)], WOOD, 10, 0.4, 0.1)
    g.paint = IRON
    tube(g, [(x - 0.17 * s, y, z + 0.27 * s), (x - 0.1 * s, y, z + 0.41 * s), (x + 0.1 * s, y, z + 0.41 * s), (x + 0.17 * s, y, z + 0.27 * s)], [0.013 * s] * 4, 4, (1,) * 4)


def cloth(g, x, w, h, z, color, sway, foot=None):
    """A piece of washing on the line: w wide at the top, `foot` at the bottom."""
    foot = foot or w
    g.paint = color
    cols, rows = 4, 3
    def p(i, j):
        u, t = i / cols - 0.5, j / rows
        return V((x + u * mix(w, foot, t), math.sin(u * 7 + x * 3) * 0.05 * t - sway * t * t, z - h * t))
    for i in range(cols):
        for j in range(rows):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]
            n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
            for out, s in ((n, 1), (-n, 0.94)):
                quad(g, [a + out * 0.006 for a in q], out, [s * (0.94 if i % 2 else 1)] * 4)


def washing():
    """A line of washing between two posts, 4 m long, with a basket under it."""
    b, rng = Building(), random.Random(51)
    for s in (-1, 1):
        b.box("paint", (s * 2, 0, 0.95), (0.12, 0.12, 1.9), 0.03, color=WOOD_DARK)
        b.box("paint", (s * 2, 0, 1.8), (0.1, 0.62, 0.1), 0.025, color=WOOD)
        g = b.g("paint")
        g.paint = STONE_DARK
        boulder(g, (s * 2 + 0.1, -0.12, -0.03), (0.15, 0.13, 0.17), 4, rng, 0.1, s)
    def line(x):
        return 1.86 - 0.14 * (1 - (x / 2) ** 2)
    for y in (-0.25, 0.25):
        g.paint = ROPE
        pts = [(-2 + i * 0.5, y, line(-2 + i * 0.5)) for i in range(9)]
        tube(g, pts, [0.012] * 9, 4, (1,) * 9)
    blue, red, sun = (0.42, 0.58, 0.82), (0.86, 0.42, 0.40), (0.96, 0.80, 0.46)
    white = (0.97, 0.95, 0.91)
    with b.at((0, -0.25, 0)):
        g = b.g("paint")
        cloth(g, -1.2, 1.15, 1.0, line(-1.2), white, 0.10)
        cloth(g, 1.35, 0.62, 0.72, line(1.35), sun, 0.09, 0.7)
        # a shirt
        z = line(0.25)
        cloth(g, 0.25, 0.5, 0.72, z, blue, 0.08, 0.56)
        for s in (-1, 1):
            cloth(g, 0.25 + s * 0.35, 0.22, 0.34, z - 0.02, blue, 0.03, 0.18)
    with b.at((0, 0.25, 0)):
        g = b.g("paint")
        cloth(g, 0.75, 1.0, 0.85, line(0.75), red, 0.10)
        cloth(g, -0.35, 0.42, 0.5, line(0.35), white, 0.05, 0.5)
        for i in range(4):      # stockings
            cloth(g, -1.55 + i * 0.22, 0.13, 0.4, line(-1.3), (red, white)[i // 2], 0.04, 0.10)
    for y, xs in ((-0.25, (-1.72, -0.68, 0.04, 0.46, 1.08, 1.6)), (0.25, (0.3, 1.2, -0.5, -0.2))):
        for x in xs:
            b.box("paint", (x, y, line(x) + 0.01), (0.03, 0.05, 0.1), 0.008, color=WOOD_PALE)
    g = b.g("paint")
    lathe(g, (-0.3, -0.62, 0), [(0.24, 0), (0.30, 0.12), (0.31, 0.24), (0.34, 0.27), (0.31, 0.30), (0.27, 0.26), (0, 0.24)], ROPE, 12, 0.4, 0.14)
    for x, y, c in ((-0.38, -0.62, white), (-0.2, -0.68, blue), (-0.27, -0.52, sun)):
        g.paint = c
        boulder(g, (x, y, 0.22), (0.13, 0.12, 0.14), 5, rng, 0.12, x * 9)
    b.export("greens_washing")


def statue():
    """A young hero in pale stone, both hands on the sword."""
    b, rng = Building(), random.Random(61)
    for w, h, z in ((1.7, 0.16, 0.08), (1.36, 0.14, 0.23), (1.12, 0.1, 0.35)):
        b.box("paint", (0, 0, z), (w, w, h), 0.045, color=STONE)
    b.box("paint", (0, 0, 0.64), (0.92, 0.92, 0.5), 0.03, color=STONE, shade=0.96)
    b.box("paint", (0, 0, 0.93), (1.1, 1.1, 0.12), 0.045, color=STONE)
    b.box("paint", (0, -0.47, 0.64), (0.6, 0.04, 0.26), 0.015, color=(0.86, 0.68, 0.32))
    for i in range(2):
        b.box("paint", (0, -0.495, 0.69 - i * 0.09), ((0.42, 0.3)[i], 0.012, 0.03), 0.004, color=WOOD_DARK)
    c = CARVED
    with b.at((0, 0.03, 0.99)):
        g = b.g("paint")
        for s in (-1, 1):
            lathe(g, (s * 0.1, 0, 0), [(0.095, 0), (0.10, 0.06), (0.075, 0.12), (0.085, 0.24), (0.075, 0.34)], c, 8, 0.7)
            box(g, (s * 0.1, -0.07, 0.04), (0.15, 0.2, 0.09), c, 0.035)
        lathe(g, (0, 0, 0.27), [(0.21, 0), (0.17, 0.12), (0.145, 0.15), (0.175, 0.28), (0.155, 0.37), (0.06, 0.41)], c, 11, 0.6, 0.06)
        lathe(g, (0, 0, 0.40), [(0.155, 0), (0.17, 0.02), (0.155, 0.045)], c, 11, 0.4)
        for s in (-1, 1):
            lathe(g, (s * 0.18, 0, 0.55), [(0.07, 0), (0.10, 0.04), (0.06, 0.12), (0, 0.13)], c, 8, 0.7)
            g.paint = c
            tube(g, [(s * 0.19, -0.01, 0.59), (s * 0.22, -0.09, 0.46), (s * 0.04, -0.23, 0.42)], [0.055, 0.052, 0.05], 7, (1, 0.92, 1))
        lathe(g, (0, -0.24, 0.39), [(0, 0), (0.06, 0.02), (0.06, 0.08), (0, 0.10)], c, 7, 0.7)
        box(g, (0, -0.25, 0.2), (0.085, 0.03, 0.4), c, 0.012, shade=1.05)      # the sword
        box(g, (0, -0.25, 0.385), (0.27, 0.05, 0.045), c, 0.015)
        lathe(g, (0, -0.25, 0.5), [(0, 0), (0.035, 0.025), (0, 0.06)], c, 6, 0.5)
        # head, and a cap of hair
        lathe(g, (0, 0, 0.66), [(0.07, 0), (0.17, 0.05), (0.205, 0.15), (0.18, 0.27), (0.09, 0.34), (0, 0.35)], c, 12, 0.9)
        for s in (-1, 1):
            box(g, (s * 0.075, -0.195, 0.80), (0.04, 0.02, 0.07), c, 0.008, shade=0.55)
        lathe(g, (0, 0.03, 0.72), [(0.17, 0), (0.225, 0.08), (0.215, 0.18), (0.13, 0.28), (0, 0.31)], c, 9, 0.35, 0.09)
        # the cloak
        cols, rows = 6, 4
        def fold(i, j):
            u, t = i / cols * 2 - 1, j / rows
            half = mix(0.17, 0.31, t)
            return V((u * half, 0.11 + 0.13 * t + (0.035 * t if i % 2 else 0) - 0.09 * u * u, 0.62 - 0.6 * t))
        g.paint = c
        for i in range(cols):
            for j in range(rows):
                q = [fold(i, j), fold(i + 1, j), fold(i + 1, j + 1), fold(i, j + 1)]
                for out in (V((0, 1, 0.1)), V((0, -1, 0))):
                    quad(g, [p + out * 0.008 for p in q], out, ((0.8, 1) if i % 2 else (1, 0.8)) + ((1, 0.8) if i % 2 else (0.8, 1)))
    for x, y in ((0.7, -0.72), (-0.74, -0.6), (-0.5, 0.75)):
        g = b.g("paint")
        plants(g, (x, y, 0.0), 0.2, rng, 6, [PETALS[2], PETALS[1]], (0.22, 0.12))
    b.export("greens_statue")


def hives():
    """Two straw hives on a stand, with bees."""
    b, rng = Building(), random.Random(71)
    b.box("paint", (0, 0, 0.42), (1.7, 0.62, 0.08), 0.02, color=WOOD)
    for x in (-0.7, 0.7):
        for y in (-0.22, 0.22):
            b.box("paint", (x, y, 0.2), (0.1, 0.1, 0.4), 0.02, color=WOOD_DARK)
        b.box("paint", (x, 0, 0.16), (0.07, 0.5, 0.07), 0.015, color=WOOD_DARK)
    g = b.g("paint")
    for x, s in ((-0.42, 1.0), (0.42, 0.88)):
        prof = []
        for i in range(6):
            z, r = i * 0.095, 0.31 * math.sqrt(max(0.05, 1 - (i / 6.2) ** 2.2))
            prof += [(r * 0.94 * s, z * s), (r * s, (z + 0.045) * s)]
        lathe(g, (x, 0, 0.46), prof + [(0.07 * s, 0.6 * s), (0.05 * s, 0.66 * s), (0, 0.67 * s)], HAY, 12, 0.5)
        lathe(g, (x, -0.27 * s, 0.50), [(0, 0), (0.07, 0.03), (0.07, 0.08), (0, 0.12)], WOOD_DARK, 8, 0.2)
    for i in range(4):
        a = i * 2.4
        p = V((math.cos(a) * 0.75, -0.3 + math.sin(a) * 0.35, 0.75 + (i % 4) * 0.17))
        box(g, p, (0.075, 0.05, 0.05), (0.98, 0.78, 0.24), 0.015, a)
        box(g, p, (0.025, 0.054, 0.054), IRON, 0.012, a)
        box(g, p + UP * 0.04, (0.03, 0.11, 0.01), (0.94, 0.97, 1.0), 0.003, a)
    b.export("greens_hives")


def haystack():
    b, rng = Building(), random.Random(81)
    g = b.g("paint")
    lathe(g, (0, 0, 0), [(1.0, 0), (1.12, 0.22), (1.08, 0.62), (0.86, 1.08), (0.50, 1.5), (0.16, 1.8), (0.0, 1.84)], HAY, 16, 0.55, 0.05, 0.02)
    for i in range(230):
        t, a = rng.random() ** 0.8, rng.uniform(0, math.tau)
        z = 0.08 + t * 1.68
        r = 1.13 * math.sqrt(max(0.02, 1 - (z / 1.95) ** 1.9))
        d = V((math.cos(a), math.sin(a), 0))
        leaf(g, d * (r - 0.06) + UP * z, d * 0.7 + V((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), -0.9)), rng.uniform(0.25, 0.42), 0.07, 0.2, (HAY, (0.94, 0.80, 0.44), (0.80, 0.63, 0.30))[i % 3], both=False)
    g.paint = WOOD_DARK
    tube(g, [(0, 0, 1.7), (0, 0, 2.08)], [0.04, 0.03], 5, (0.9, 1))
    # a fork leaning on it
    foot, top = V((0.72, -1.22, 0.02)), V((0.42, -0.62, 1.62))
    d = (foot - top).normalized()
    g.paint = WOOD_PALE
    tube(g, [top, foot - d * 0.42], [0.028, 0.028], 5, (1, 0.9))
    neck, side = foot - d * 0.42, V((1, 0.5, 0)).normalized()
    g.paint = IRON
    tube(g, [neck - side * 0.14, neck + side * 0.14], [0.02, 0.02], 4, (1, 1))
    for i in (-1, 0, 1):
        tube(g, [neck + side * 0.14 * i, foot + side * 0.12 * i], [0.016, 0.006], 4, (1, 1))
    b.export("greens_haystack")


def trough():
    """Water for the horses, and a rail to tie them to."""
    b = Building()
    for s in (-1, 1):
        b.box("paint", (0, s * 0.3, 0.36), (1.8, 0.1, 0.44), 0.025, color=WOOD)
        b.box("paint", (s * 0.86, 0, 0.35), (0.1, 0.6, 0.46), 0.025, color=WOOD, shade=0.92)
        b.box("paint", (s * 0.6, 0, 0.09), (0.16, 0.76, 0.18), 0.03, color=WOOD_DARK)
        b.box("paint", (s * 0.6, 0, 0.36), (0.07, 0.76, 0.47), 0.012, color=IRON)
        b.box("paint", (s * 0.85, 0.62, 0.55), (0.14, 0.14, 1.1), 0.03, color=WOOD_DARK)
    b.box("paint", (0, 0, 0.45), (1.64, 0.52, 0.08), 0.01, color=WATER)
    b.box("paint", (0, 0.62, 0.98), (2.2, 0.11, 0.11), 0.03, color=WOOD)
    g = b.g("paint")
    g.paint = ROPE
    tube(g, [(0.3, 0.55, 1.0), (0.32, 0.52, 0.75), (0.42, 0.52, 0.66), (0.5, 0.54, 0.78), (0.5, 0.55, 1.0)], [0.02] * 5, 5, (1,) * 5)
    lathe(g, (0.3, 0.62, 0.98), [(0.07, -0.06), (0.09, 0), (0.07, 0.06)], ROPE, 7, 0.4)
    bucket(b, (-1.2, -0.12, 0), 1.0)
    b.export("greens_trough")


def wheels():
    """Cart wheels waiting for the wheelwright, against a sawhorse."""
    b = Building()
    for s in (-1, 1):
        for e in (-1, 1):
            pole(b, (s * 0.5, e * 0.26, 0), (s * 0.5, e * 0.03, 0.72), 0.08)
    pole(b, (-0.75, 0, 0.74), (0.75, 0, 0.74), 0.13)
    for x, y, lean, turn in ((-0.2, -0.36, 0.28, math.pi / 2),):
        g = b.g("paint")
        g.place = g.place @ Matrix.Translation((x, y, 0.47)) @ Matrix.Rotation(-lean, 4, "X") @ Matrix.Rotation(turn, 4, "Z")
        wheel(g, (0, 0, 0), 0.48)
    b.export("greens_wheels")


def barrow():
    """A wheelbarrow with the day's harvest, and a watering can."""
    b, rng = Building(), random.Random(91)
    g = b.g("paint")
    wheel_at = (0, -0.72, 0.24)
    for i in range(8):
        a = i * math.tau / 8
        box(g, V(wheel_at) + V((0, math.cos(a) * 0.2, math.sin(a) * 0.2)), (0.07, 0.17, 0.06), WOOD_DARK, 0.015, 0, (a + math.pi / 2, 0))
    box(g, wheel_at, (0.36, 0.08, 0.08), IRON, 0.02)
    for s in (-1, 1):
        pole(b, (s * 0.17, -0.78, 0.26), (s * 0.34, 1.05, 0.52), 0.07)
        b.box("paint", (s * 0.3, 0.42, 0.2), (0.07, 0.07, 0.42), 0.015, color=WOOD_DARK)
        b.box("paint", (s * 0.34, -0.05, 0.56), (0.05, 0.98, 0.3), 0.015, tilt=(0.12, s * 0.25), color=WOOD)
    b.box("paint", (0, -0.05, 0.42), (0.6, 0.95, 0.06), 0.015, tilt=(0.12, 0), color=WOOD)
    for y in (-0.52, 0.42):
        b.box("paint", (0, y, 0.55 + y * 0.12), (0.68, 0.05, 0.3), 0.015, color=WOOD, shade=0.93)
    g = b.g("paint")
    pumpkin(g, (-0.1, -0.24, 0.47), 0.85, 1.0)
    pumpkin(g, (0.12, 0.16, 0.5), 0.68, 2.0, (0.96, 0.62, 0.22))
    for x, y in ((-0.17, 0.2), (0.17, -0.12), (0.0, -0.02)):
        lathe(g, (x, y, 0.55), [(0.05, 0), (0.13, 0.08), (0.12, 0.17), (0, 0.24)], (0.62, 0.80, 0.42), 7, 0.6)
    tin = (0.50, 0.62, 0.68)
    lathe(g, (0.85, -0.3, 0), [(0.15, 0), (0.15, 0.25), (0.11, 0.30), (0.09, 0.28), (0, 0.27)], tin, 10, 0.6)
    g.paint = tin
    tube(g, [(0.85, -0.43, 0.08), (0.85, -0.62, 0.24), (0.85, -0.72, 0.34)], [0.035, 0.025, 0.025], 5, (0.9, 1, 1))
    lathe(g, (0.85, -0.74, 0.32), [(0, 0), (0.06, 0.02), (0.05, 0.06), (0, 0.07)], tin, 7, 0.4)
    tube(g, [(0.85, -0.16, 0.08), (0.85, 0.02, 0.2), (0.85, -0.02, 0.38), (0.85, -0.2, 0.36)], [0.016] * 4, 4, (1,) * 4)
    b.export("greens_barrow")


def stones():
    """Stepping stones, 3 m of a path along X."""
    b, rng = Building(), random.Random(95)
    for i in range(6):
        x = -1.25 + i * 0.5
        lathe(b.g("paint"), (x, (0.12, -0.1)[i % 2] + rng.uniform(-0.04, 0.04), -0.03), [(0.26, 0), (0.25, 0.06), (0.21, 0.08), (0, 0.08)], (STONE, STONE_DARK)[i % 3 == 0], 7, 0.2, 0, 0.07, rng.uniform(0, 3))
    b.export("greens_stones")


def guard_post():
    """A sentry's shelter: boarded behind, open in front, under a steep slate cap."""
    b, rng = Building(), random.Random(101)
    b.box("paint", (0, 0, 0.09), (2.0, 2.0, 0.18), 0.05, color=STONE_DARK)
    b.box("paint", (0, 0, 0.21), (1.8, 1.8, 0.08), 0.03, color=WOOD, shade=0.9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box("paint", (sx * 0.8, sy * 0.8, 1.25), (0.17, 0.17, 2.1), 0.035, color=WOOD_DARK)
            pole(b, (sx * 0.8, sy * 0.8, 1.85), (sx * 0.42, sy * 0.8, 2.22), 0.1)
    for side, h in ((RIGHT, 0.85), (LEFT, 1.95), (BACK, 1.95)):
        with b.at((0, 0, 0), side):
            for i in range(6):
                b.box("paint", (-0.62 + i * 0.25, -0.78, 0.25 + h / 2), (0.235, 0.07, h), 0.015, color=WOOD, shade=rng.uniform(0.86, 1.04))
            b.box("paint", (0, -0.8, 0.25 + h), (1.5, 0.14, 0.09), 0.02, color=WOOD_DARK)
    for face in (FRONT, RIGHT, BACK, LEFT):
        with b.at((0, 0, 0), face):
            b.box("paint", (0, -0.8, 2.28), (1.85, 0.18, 0.18), 0.035, color=WOOD_DARK)
    lathe(b.g("roof"), (0, 0, 2.3), [(1.2, 0.0), (1.62, 0.02), (1.62, 0.12), (1.18, 0.45), (0.55, 1.15), (0.0, 1.75)], WHITE, 4, 0, spin=math.pi / 4)
    g = b.g("paint")
    lathe(g, (0, 0, 3.98), [(0.05, 0), (0.05, 0.1), (0.13, 0.18), (0.13, 0.26), (0, 0.36)], (0.92, 0.74, 0.32), 8, 0.7)
    # shield on the boards, a stool and a horn
    blue, gold = (0.27, 0.41, 0.70), (0.95, 0.78, 0.36)
    for r, color, y in ((0.30, gold, 0.69), (0.25, blue, 0.66)):
        g.paint = color
        pts = [(-r, r * 0.9), (0, r * 1.05), (r, r * 0.9), (r * 0.95, -r * 0.2), (0, -r * 1.25), (-r * 0.95, -r * 0.2)]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
            g.tri((V((0, y - 0.04, 1.62)), V((x0, y, 1.62 + z0)), V((x1, y, 1.62 + z1))), [V((0, -1, 0))] * 3, (1, 0.85, 0.85), 0, V((0, -1, 0)))
    for z, w, h in ((1.64, 0.07, 0.42), (1.68, 0.36, 0.07)):
        b.box("paint", (0, 0.605, z), (w, 0.03, h), 0.01, color=gold)
    lathe(b.g("paint"), (0.35, 0.2, 0.25), [(0.16, 0), (0.12, 0.3), (0.19, 0.3), (0.19, 0.36), (0, 0.36)], WOOD_PALE, 9, 0.4)
    # a pennant at the corner
    g = b.g("paint")
    g.paint = WOOD_DARK
    tube(g, [(0.8, -0.92, 1.6), (0.8, -1.2, 2.02)], [0.03, 0.025], 5, (1, 1))
    for s, out in ((0, V((1, 0, 0))), (1, V((-1, 0, 0)))):
        x = 0.81 - s * 0.02
        g.paint = blue
        quad(g, [(x, -0.94, 1.62), (x, -1.18, 1.98), (x, -1.18, 1.2), (x, -0.94, 1.2)], out, (0.9, 1, 1, 0.9))
        g.tri((V((x, -0.94, 1.2)), V((x, -1.18, 1.2)), V((x, -1.06, 1.04))), [out] * 3, (0.9, 1, 1), 0, out)
    b.export("greens_guard_post")


def spear_rack():
    b = Building()
    for s in (-1, 1):
        b.box("paint", (s * 0.62, 0.1, 0.5), (0.11, 0.11, 1.0), 0.025, color=WOOD_DARK)
        b.box("paint", (s * 0.62, 0, 0.05), (0.14, 0.72, 0.1), 0.025, color=WOOD_DARK)
    b.box("paint", (0, 0.1, 0.95), (1.45, 0.1, 0.1), 0.025, color=WOOD)
    b.box("paint", (0, -0.18, 0.13), (1.3, 0.1, 0.08), 0.02, color=WOOD)
    g = b.g("paint")
    for i in range(4):
        x = -0.45 + i * 0.3
        foot, top = V((x, -0.2, 0.15)), V((x + 0.02, 0.16, 1.68))
        d = (top - foot).normalized()
        g.paint = WOOD_PALE
        tube(g, [foot, top], [0.026, 0.026], 5, (0.85, 1))
        steel = (0.80, 0.84, 0.90)
        g.paint = steel
        tube(g, [top - d * 0.04, top + d * 0.1, top + d * 0.34], [0.03, 0.062, 0.004], 4, (0.8, 0.95, 1))
        if i % 2:
            g.paint = (0.27, 0.41, 0.70)
            for q in range(5):
                a = q * math.tau / 5
                leaf(g, top - d * 0.05, (math.cos(a) * 0.5, math.sin(a) * 0.5, -1), 0.17, 0.07, 0, (0.27, 0.41, 0.70))
    g = b.g("paint")        # a round shield leaning on its foot
    g.place = g.place @ Matrix.Translation((0.3, -0.36, 0.33)) @ Matrix.Rotation(math.pi / 2 - 0.3, 4, "X")
    lathe(g, (0, 0, 0), [(0.0, -0.03), (0.31, -0.03), (0.33, 0.0), (0.31, 0.05), (0.26, 0.05), (0.10, 0.08, IRON), (0.08, 0.14, IRON), (0.0, 0.16, IRON)], (0.66, 0.30, 0.26), 14, 0.3)
    b.export("greens_spear_rack")


if __name__ == "__main__":
    cabbages(); carrots(); pumpkins(); wheat(); beans()
    fence(); pickets(); hedge(); stones()
    flowers("flowers_warm", [PETALS[0], PETALS[1], PETALS[0]], 13)
    flowers("flowers_soft", [PETALS[3], PETALS[2], PETALS[4]], 14)
    scarecrow(); well(); washing(); statue(); hives(); haystack(); trough(); wheels(); barrow()
    guard_post(); spear_rack()
