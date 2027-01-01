"""The blacksmith's of Ravenfall -> assets/buildings/smithy.glb
  Blender --background --factory-startup --python assets/source/make_smithy.py

A broad, low workshop under one great slate roof. The forge stands in an open yard hall in front of it, its
hood running up into a chimney as stout as a tower. Colours and fire: scripts/world/blacksmith.gd.
In the town the camera sees the front and the left side. Pieces: town_kit.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from make_town import barrel

STEEL, STEEL_DARK, BRASS = (0.66, 0.70, 0.76), (0.42, 0.45, 0.52), (0.86, 0.66, 0.30)
LEATHER, COAL, RED, BLUE = (0.56, 0.32, 0.20), (0.17, 0.17, 0.20), (0.70, 0.24, 0.20), (0.27, 0.42, 0.60)
EMBER, FIRE, FLAME = (0.95, 0.30, 0.06), (1.0, 0.55, 0.10), (1.0, 0.82, 0.32)
FLOOR = 0.12
FORGE = (-3.4, -4.75)


def turned(b, at, axis, profile, color=WHITE, part="paint", seg=14, vol="", soft=0.5, turn=0.0):
    """A turned shape that lies along local X or Y."""
    g = b.g(part, vol)
    lay = Matrix.Rotation(math.pi / 2, 4, "Y") if axis == "X" else Matrix.Rotation(math.pi / 2, 4, "X")
    g.place = b.place @ Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ lay
    lathe(g, (0, 0, 0), profile, color, seg, soft)


def frustum(b, part, at, low, high, h, shift=(0, 0), vol="", color=WHITE, shades=(0.8, 1.0)):
    """A tapering block standing on `at`: low and high are its (width, depth) below and above."""
    g = b.g(part, vol)
    g.paint = color
    c = V(at)
    def ring(size, z, off):
        return [c + V((sx * size[0] / 2 + off[0], sy * size[1] / 2 + off[1], z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a, d = ring(low, 0, (0, 0)), ring(high, h, shift)
    for i, out in enumerate(((0, -1, 0.3), (1, 0, 0.3), (0, 1, 0.3), (-1, 0, 0.3))):
        j = (i + 1) % 4
        n = (a[j] - a[i]).cross(d[i] - a[i])
        n = n if n.dot(V(out)) > 0 else -n
        quad(g, [a[i], a[j], d[j], d[i]], n, (shades[0], shades[0], shades[1], shades[1]))
    quad(g, d, (0, 0, 1))
    quad(g, a, (0, 0, -1), (0.5,) * 4)


def anvil(b, at, s, turn=0.0, vol="", colors=(STEEL_DARK, STEEL)):
    """`at` is the middle of its foot; the horn points to local -X."""
    x, y, z = at
    with b.at(at, turn):
        for size, h, color in (((0.62, 0.40, 0.12), 0.06, colors[0]), ((0.40, 0.26, 0.20), 0.20, colors[0]), ((0.62, 0.34, 0.12), 0.34, colors[0]), ((0.78, 0.36, 0.13), 0.46, colors[1])):
            b.box("paint", (0.06, 0, h * s), [c * s for c in size], 0.025 * s, vol=vol, color=color)
        turned(b, (-0.30 * s, 0, 0.44 * s), "X", [(0.15 * s, 0), (0.12 * s, -0.16 * s), (0.02 * s, -0.42 * s)], colors[1], seg=8, vol=vol)


def hammer(b, at, s, turn=0.0, tilt=0.0, vol=""):
    """Lies flat, its handle along local Y."""
    b.box("paint", at, (0.30 * s, 0.14 * s, 0.14 * s), 0.025 * s, turn, (tilt, 0), vol, color=STEEL_DARK)
    with b.at(at, turn):
        b.box("paint", (0, -0.30 * s, 0), (0.055 * s, 0.56 * s, 0.055 * s), 0.015 * s, vol=vol, color=WOOD_PALE)


def heap(b, at, size, n, seed, vol=""):
    """Coal: black lumps in a pile."""
    rng = random.Random(seed)
    g = b.g("paint", vol)
    for i in range(n):
        a, r = i * 2.4, math.sqrt((i + 0.3) / n)
        g.paint = mix(COAL[0], 0.30, rng.random() ** 3), mix(COAL[1], 0.30, 0.2 * rng.random()), 0.22
        s = rng.uniform(0.13, 0.21)
        boulder(g, (at[0] + math.cos(a) * r * size[0], at[1] + math.sin(a) * r * size[1], at[2] + (1 - r * r) * size[2] - 0.05), (s, s, s * 1.5), 3, rng, 0.12, a)


def workshop(b):
    """Stone below, a low timbered floor above that juts out, one steep roof."""
    b.box("stone2", (0, -2.25, FLOOR / 2), (10.3, 11.8, FLOOR), 0.04)
    with b.at((0.2, 0.3, 0)):
        b.box("stone", (0, 0, 1.7), (9.6, 6.4, 3.3), 0.03)
        b.box("stone2", (0, 0, 0.3), (9.8, 6.6, 0.6), 0.06)
        rng = random.Random(4)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1)):     # corner stones
            for i in range(6):
                b.box("stone2", (sx * 4.8, sy * 3.2, 0.78 + i * 0.42), ((0.72, 0.46)[i % 2] + rng.uniform(0, 0.08), (0.46, 0.72)[i % 2], 0.38), 0.05)
    for x in (-4.8, 1.05, 3.05, 4.8):     # brackets under the jetty
        b.beam((x, -2.9, 2.55), (x, -3.45, 3.25), 0.2)
    for y in (-2.0, 0.0, 2.0, 3.3):
        b.beam((-4.6, y, 2.7), (-4.98, y, 3.25), 0.2)
    storey(b, 10.0, 7.0, 3.3, 1.75, (6, 4), rail=False)
    gable_roof(b, (0, 0, 5.05), 10.0, 7.0, 3.5, over=0.5, sag=0.24, kick=0.3, thick=0.26, vol="roof")
    for x in (2.35, 4.05):
        window(b, (x, -3.5, 4.15), w=0.85, h=0.75)
    dormer(b, (3.2, -2.75, 5.75), w=1.4, h=1.0, vol="roof")
    # The gable that the street sees: a loft door with a hoist, and a window over the wood pile.
    with b.at((-5.0, 0, 0), LEFT):
        door(b, (0, 0.0, 5.15), w=1.25, h=1.55, color=RED, steps=0)
        b.box("timber", (0, -0.5, 7.35), (0.2, 1.3, 0.2), 0.04)
        turned(b, (-0.06, -0.95, 7.12), "X", [(0.13, 0), (0.13, 0.03), (0.09, 0.06), (0.13, 0.09), (0.13, 0.12)], IRON, seg=10)
        b.box("paint", (0, -0.95, 6.55), (0.04, 0.04, 1.1), 0.01, color=(0.80, 0.70, 0.52))
        for i in range(3):
            b.box("paint", (0, -0.95, 5.82 + i * 0.09), (0.55 - i * 0.1, 0.34 - i * 0.05, 0.08), 0.02, color=STEEL_DARK, shade=(0.9, 1, 1)[i])
    window(b, (-4.6, 1.0, 1.9), LEFT, 1.2, 1.0, panes=(3, 2))
    window(b, (-5.0, -2.45, 4.15), LEFT, 0.7, 0.75)
    window(b, (-5.0, 2.45, 4.15), LEFT, 0.7, 0.75)
    rng = random.Random(9)      # logs for charcoal, stacked against the wall
    for row in range(4):
        for i in range(6 - row % 2):
            y = -2.5 + (i + 0.5 * (row % 2)) * 0.36
            r = rng.uniform(0.155, 0.18)
            turned(b, (-4.98, y, FLOOR + 0.17 + row * 0.30), "X", [(0, 0, WOOD_PALE), (r * 0.8, 0, WOOD_PALE), (r, 0.02, WOOD_DARK), (r, 0.42, WOOD_DARK)], WOOD, seg=8, soft=0.4)
    for y in (-2.78, -0.42):
        b.box("timber", (-4.8, y, 0.72), (0.14, 0.12, 1.3), 0.03)
    # The vent on the ridge, where the glow of the fires gets out.
    with b.at((2.2, 0, 8.05)):
        b.box("timber", (0, 0, 0.25), (1.5, 1.2, 0.9), 0.04, vol="vent")
        for s in (-1, 1):
            for k in range(3):
                b.box("timber", (0, s * 0.66, 0.82 + k * 0.19), (1.4, 0.14, 0.05), 0.01, tilt=(s * -0.6, 0), vol="vent")
                b.box("timber", (s * 0.75, 0, 0.82 + k * 0.19), (0.05, 1.1, 0.05), 0.01, vol="vent")
            for t in (-1, 1):
                b.box("timber", (s * 0.7, t * 0.55, 0.98), (0.14, 0.14, 0.7), 0.03, vol="vent")
        b.box("glow", (0, 0, 0.98), (1.3, 1.0, 0.56), 0.02, vol="vent", shade=0.85)
        gable_roof(b, (0, 0, 1.3), 1.5, 1.25, 0.8, over=0.26, sag=0.03, kick=0.08, thick=0.13, wall="timber", frame=False, vol="vent")


def double_door(b):
    """Under a stone arch, one wing standing open on the glow inside."""
    with b.at((2.05, -2.9, FLOOR), FRONT):
        b.box("glow", (0, 0.02, 1.25), (2.1, 0.1, 2.5), 0.02, shade=0.7)
        for s in (-1, 1):
            hinge = (s * 1.02, -0.09, 0)
            with b.at(hinge, 0.0 if s < 0 else 0.75):
                for i in range(4):
                    b.box("planks", (-s * (0.13 + i * 0.255), 0, 1.22), (0.25, 0.09, 2.4), 0.015, shade=(1, 0.92, 0.98, 0.9)[i])
                for z in (0.4, 2.0):
                    b.box("paint", (-s * 0.47, -0.06, z), (0.9, 0.04, 0.1), 0.015, color=IRON)
                    b.box("paint", (-s * 0.9, -0.07, z), (0.16, 0.04, 0.16), 0.02, 0, (0, math.pi / 4), color=IRON)
                b.beam((-s * 0.1, -0.06, 0.5), (-s * 0.92, -0.06, 1.9), 0.1)
        for s in (-1, 1):
            for i in range(5):
                b.box("stone2", (s * 1.23, -0.06, 0.25 + i * 0.5), ((0.42, 0.34)[i % 2], 0.34, 0.47), 0.05)
        for i in range(7):      # a flat arch
            x = (i - 3) * 0.38
            b.box("stone2", (x, -0.08, 2.72 + 0.03 * (3 - abs(i - 3))), (0.36, 0.38, 0.52 + (0.1 if i == 3 else 0)), 0.05, tilt=(0, x * 0.16))


def yard(b):
    """The open hall: a cross roof on posts with its truss to the street."""
    cx, w, front, back = -2.0, 6.0, -7.85, -3.6
    gable_roof(b, (cx, (front - 2.2) / 2, 3.75), -2.2 - front, w, 2.45, RIGHT, 0.5, 0.12, 0.26, 0.22, gables=(False, False), vol="yard")
    for s in (-1, 1):
        x = cx + s * w / 2
        b.box("stone2", (x, front, FLOOR + 0.2), (0.56, 0.56, 0.44), 0.06, vol="yard")
        b.box("timber", (x, front, 1.78), (0.32, 0.32, 3.2), 0.06, vol="yard")
        b.beam((x - s * 0.04, front - 0.35, 3.36), (x - s * 0.04, back + 0.2, 3.36), 0.24, vol="yard")
        b.beam((x, front + 0.1, 2.45), (x, front + 1.0, 3.3), 0.18, vol="yard")
        b.beam((x - s * 0.1, front, 2.35), (x - s * 1.05, front, 3.3), 0.18, vol="yard")
        b.box("timber", (x, back + 0.12, 1.75), (0.26, 0.26, 3.2), 0.05, vol="yard")
    for y in (front, -5.6):
        b.beam((cx - w / 2 - 0.1, y, 3.38), (cx + w / 2 + 0.1, y, 3.38), 0.28, vol="yard")
        b.beam((cx, y, 3.4), (cx, y, 5.6), 0.22, vol="yard")
        for s in (-1, 1):
            b.beam((cx + s * w * 0.47, y, 3.38), (cx, y, 5.62), 0.2, vol="yard")
            b.beam((cx + s * 0.05, y, 3.9), (cx + s * 1.2, y, 4.62), 0.15, vol="yard")
    b.beam((cx, front, 5.6), (cx, back, 5.6), 0.2, vol="yard")


def forge(b):
    x, y = FORGE
    v = "stack"
    b.box("stone", (x, y + 0.1, FLOOR + 0.42), (2.55, 2.0, 0.84), 0.05, vol=v)     # hearth
    b.box("stone2", (x, y + 0.1, FLOOR + 0.12), (2.7, 2.14, 0.26), 0.06, vol=v)
    b.box("stone", (x, y + 1.35, 1.9), (2.55, 0.9, 3.6), 0.04, vol=v)       # the breast behind it
    for i in range(6):       # a kerb of stones round the fire
        b.box("stone2", (x - 1.05 + i * 0.42, y - 0.8, FLOOR + 0.92), (0.40, 0.24, 0.24), 0.05, vol=v, shade=(1, 0.93)[i % 2])
    for s in (-1, 1):
        for i in range(3):
            b.box("stone2", (x + s * 1.13, y - 0.48 + i * 0.42, FLOOR + 0.92), (0.26, 0.40, 0.24), 0.05, vol=v, shade=(1, 0.93)[i % 2])
        for i in range(4):   # pillars under the hood
            b.box("stone2", (x + s * 1.07, y - 0.72, 1.26 + i * 0.29), ((0.36, 0.30)[i % 2],) * 2 + (0.28,), 0.05, vol=v)
    b.box("stone2", (x, y + 0.1, 2.48), (2.75, 2.2, 0.26), 0.06, vol=v)
    frustum(b, "stone", (x, y + 0.1, 2.6), (2.6, 2.05), (2.15, 1.9), 1.5, (0, 0.15), v, shades=(0.9, 1))
    # The stack: courses that draw in, two bands, a corbelled crown.
    rng = random.Random(2)
    top, n = 10.0, 13
    for i in range(n):
        z0, z1 = 4.0 + (top - 4.0) * i / n, 4.0 + (top - 4.0) * (i + 1) / n
        k = 1 - 0.26 * i / n
        b.box("stone", (x, y + 0.25, (z0 + z1) / 2), (2.2 * k + rng.uniform(0, 0.06), 1.95 * k + rng.uniform(0, 0.06), z1 - z0 + 0.01), 0.06, vol=v, shade=(1, 0.93)[i % 2])
    b.box("stone2", (x, y + 0.25, 7.3), (2.1, 1.9, 0.26), 0.06, vol=v)
    for z, s in ((top + 0.02, 1.8), (top + 0.24, 2.04)):
        b.box("stone2", (x, y + 0.25, z), (s, s * 0.93, 0.24), 0.05, vol=v)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box("stone2", (x + sx * 0.74, y + 0.25 + sy * 0.66, top + 0.58), (0.36, 0.36, 0.5), 0.05, vol=v)
    b.box("paint", (x, y + 0.25, top + 0.4), (1.4, 1.25, 0.06), 0.01, vol=v, color=COAL)
    b.box("stone2", (x, y + 0.25, top + 0.92), (2.0, 1.86, 0.22), 0.06, vol=v)
    # Fire: coals and tongues of flame.
    g = b.g("glass", "fire")
    rng = random.Random(6)
    b.box("glass", (x, y, FLOOR + 0.86), (2.0, 1.4, 0.14), 0.02, vol="fire", color=EMBER)
    for i in range(20):
        a, r = i * 2.4, math.sqrt((i + 0.3) / 20)
        g.paint = (EMBER, FIRE, COAL, FIRE)[i % 4]
        s = rng.uniform(0.13, 0.2)
        boulder(g, (x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.5, 1.02 + (1 - r * r) * 0.16), (s, s, s * 1.2), 2, rng, 0.12, a)
    for dx, dy, h, r in ((0, 0.05, 0.85, 0.24), (-0.36, -0.05, 0.6, 0.19), (0.38, 0.0, 0.66, 0.2), (0.12, -0.26, 0.45, 0.16), (-0.7, 0.1, 0.36, 0.14), (0.72, 0.12, 0.38, 0.14)):
        lathe(b.g("glass", "fire"), (x + dx, y + dy, 1.12), [(r * 0.7, 0, FIRE), (r, h * 0.22, FIRE), (r * 0.62, h * 0.55, FLAME), (0.0, h, FLAME)], FIRE, 7, 0.7, 0, 0.1, dx * 9)
    b.beam((x + 0.45, y - 1.55, 1.24), (x + 0.2, y - 0.3, 1.16), 0.07, "paint", "tools")     # a bar left in the coals
    b.box("glass", (x + 0.235, y - 0.48, 1.18), (0.09, 0.5, 0.09), 0.01, 0.2, vol="fire", color=FIRE)


def bellows(b, at, turn):
    """Great leather lungs on a frame, the nozzle to local -X."""
    with b.at(at, turn):
        for s in (-1, 1):
            b.box("timber", (0.55, s * 0.42, 0.42), (0.12, 0.12, 0.84), 0.03, vol="tools")
            b.box("timber", (-0.35, s * 0.24, 0.42), (0.1, 0.1, 0.84), 0.03, vol="tools")
        def outline(z, k):
            pts = [(-0.75, 0.09), (-0.35, 0.30), (0.1, 0.50), (0.5, 0.52), (0.78, 0.34)]
            ring = [V((x, -w * k, z)) for x, w in pts] + [V((x, w * k, z)) for x, w in reversed(pts)]
            return ring
        layers = [(0.80, 1.0, WOOD), (0.88, 1.0, WOOD), (0.88, 0.86, LEATHER), (0.98, 0.98, LEATHER), (1.05, 0.84, LEATHER), (1.14, 0.98, LEATHER), (1.21, 0.84, LEATHER), (1.30, 0.96, LEATHER), (1.36, 0.86, LEATHER), (1.36, 1.0, WOOD), (1.44, 1.0, WOOD)]
        g = b.g("paint", "tools")
        rise = lambda p, z: V((p.x, p.y, z + (z - 0.8) * 0.35 * (p.x + 0.75) - (z - 0.8) * 0.25))
        rings = [([rise(p, z) for p in outline(z, k)], c) for z, k, c in layers]
        for (low, c0), (high, c1) in zip(rings, rings[1:]):
            g.paint = c1 if c0 == c1 else c0
            for i in range(10):
                j = (i + 1) % 10
                mid = (low[i] + low[j]) / 2 - V((0.1, 0, 0))
                shade = 1.0 if sum(p.z for p in high) > sum(p.z for p in low) else 0.8
                quad(g, [low[i], low[j], high[j], high[i]], V((mid.x, mid.y, 0.05)), (0.78, 0.78, shade, shade))
        g.paint = WOOD
        lid = rings[-1][0]
        for i in range(1, 9):
            g.tri([lid[0], lid[i], lid[i + 1]], [UP] * 3, [1, 0.95, 0.95], 0, UP)
        turned(b, (-0.70, 0, 0.96), "X", [(0.10, 0), (0.06, -0.55), (0.0, -0.55)], IRON, seg=8, vol="tools")
        b.beam((0.7, 0, 1.62), (1.15, 0, 1.75), 0.08, vol="tools")


def goods(b):
    """What the smith works with and sells."""
    lathe(b.g("paint", "tools"), (-1.5, -6.6, FLOOR), [(0.48, 0), (0.42, 0.12), (0.40, 0.52), (0.42, 0.52, IRON), (0.42, 0.60, IRON), (0.40, 0.60), (0.40, 0.66, WOOD_PALE), (0, 0.66, WOOD_PALE)], WOOD, 12, 0.4, 0.1)
    anvil(b, (-1.5, -6.6, FLOOR + 0.66), 1.45, 0.35, vol="tools")
    b.box("glass", (-1.62, -6.67, FLOOR + 1.44), (0.72, 0.09, 0.04), 0.01, 0.6, vol="tools", color=FIRE)      # a blade in the making
    b.box("paint", (-1.18, -6.37, FLOOR + 1.44), (0.36, 0.07, 0.05), 0.01, 0.6, vol="tools", color=STEEL_DARK)
    hammer(b, (-1.2, -6.77, FLOOR + 1.49), 1.1, 0.9, vol="tools")
    bellows(b, (-0.85, -4.55, FLOOR), 0.0)
    # Quench barrel with the tongs over its rim.
    keep = b.g("paint", "tools")
    keep.place = b.place @ Matrix.Translation((-4.4, -7.1, FLOOR)) @ Matrix.Diagonal((1.25, 1.25, 1.1, 1))
    barrel(keep, None, None)
    lathe(b.g("paint", "tools"), (-4.4, -7.1, FLOOR + 0.90), [(0.335, 0), (0.335, 0.06), (0, 0.065)], (0.36, 0.62, 0.74), 12, 0)
    b.beam((-4.65, -7.2, 0.75), (-4.15, -6.75, 1.65), 0.05, "paint", "tools", 0.35)
    b.beam((-4.55, -7.25, 0.75), (-4.25, -6.7, 1.65), 0.05, "paint", "tools", 0.35)
    # Coal bin between the yard and the door.
    with b.at((0.15, -3.35, FLOOR)):
        for s in (-1, 1):
            b.box("planks", (s * 0.62, 0, 0.3), (0.09, 0.85, 0.6), 0.02)
        for i in range(2):
            b.box("planks", (0, -0.42, 0.14 + i * 0.27), (1.34, 0.09, 0.25), 0.02)
        b.box("paint", (0, 0, 0.3), (1.2, 0.8, 0.5), 0.02, color=COAL, shade=0.7)
    heap(b, (0.15, -3.35, FLOOR + 0.5), (0.48, 0.3, 0.32), 15, 3)
    b.beam((0.75, -3.95, 0.7), (0.35, -3.3, 1.75), 0.06, "paint", shade=0.6)       # a shovel leaning on it
    b.box("paint", (0.80, -4.02, 0.45), (0.30, 0.06, 0.46), 0.03, 0.55, (-0.5, 0), color=STEEL_DARK)
    # Grindstone.
    with b.at((2.15, -7.15, FLOOR), 0.5):
        for s in (-1, 1):
            b.beam((s * 0.24, -0.55, 0), (s * 0.24, 0, 0.92), 0.12, vol="grind")
            b.beam((s * 0.24, 0.55, 0), (s * 0.24, 0, 0.92), 0.12, vol="grind")
            b.beam((s * 0.24, -0.42, 0.24), (s * 0.24, 0.42, 0.24), 0.1, vol="grind")
        turned(b, (-0.12, 0, 0.92), "X", [(0.0, 0), (0.50, 0), (0.55, 0.05), (0.55, 0.19), (0.50, 0.24), (0, 0.24)], (0.66, 0.63, 0.59), seg=18, vol="grind")
        turned(b, (-0.42, 0, 0.92), "X", [(0.05, 0), (0.05, 0.84), (0, 0.84)], IRON, seg=6, vol="grind")
        b.box("paint", (0.42, 0, 0.78), (0.05, 0.06, 0.34), 0.01, vol="grind", color=IRON)
        b.box("paint", (0.52, 0, 0.63), (0.22, 0.07, 0.07), 0.02, vol="grind", color=WOOD_PALE)
        b.box("planks", (0, 0, 0.30), (0.40, 0.80, 0.16), 0.03, vol="grind")
    with b.at((-0.15, -3.8, FLOOR - 0.12)):
        weapon_rack(b)
    shield(b, (4.25, -2.92, 2.45), 0.42, RED)


def shield(b, at, r, color, facing=FRONT, vol=""):
    with b.at(at, facing):
        turned(b, (0, 0, 0), "Y", [(r, 0, STEEL_DARK), (r, 0.05, STEEL), (r * 0.84, 0.09, STEEL), (r * 0.84, 0.08, color), (r * 0.28, 0.14, color), (r * 0.28, 0.17, BRASS), (0, 0.24, BRASS)], color, seg=16, vol=vol, soft=0.4)
        for a in (0, math.pi / 2):
            b.box("paint", (0, -0.12, 0), (r * 1.6, 0.03, r * 0.17), 0.01, 0, (0, a + 0.78), vol, color=STEEL)


def weapon_rack(b):
    x0, x1, y = 3.55, 4.95, -3.22
    for x in (x0, x1):
        b.box("timber", (x, y, 0.75), (0.13, 0.16, 1.3), 0.03, vol="grind")
        b.box("timber", (x, y, 0.18), (0.16, 0.55, 0.14), 0.03, vol="grind")
    for z in (0.5, 1.28):
        b.box("timber", ((x0 + x1) / 2, y, z), (x1 - x0 + 0.2, 0.14, 0.12), 0.03, vol="grind")
    for i in range(3):       # swords
        x = x0 + 0.24 + i * 0.27
        b.box("paint", (x, y - 0.13, 0.86), (0.13, 0.04, 1.06), 0.018, vol="grind", color=STEEL, shade=(1, 0.93, 1)[i])
        b.box("paint", (x, y - 0.13, 1.42), (0.30, 0.07, 0.07), 0.02, vol="grind", color=BRASS)
        b.box("paint", (x, y - 0.13, 1.57), (0.07, 0.06, 0.26), 0.02, vol="grind", color=(RED, LEATHER, BLUE)[i])
        b.box("paint", (x, y - 0.13, 1.73), (0.10, 0.09, 0.09), 0.02, vol="grind", color=BRASS)
    x = x0 + 1.1             # an axe
    b.box("paint", (x, y - 0.13, 1.05), (0.07, 0.07, 1.75), 0.02, vol="grind", color=WOOD_PALE)
    for s in (-1, 1):
        g = b.g("paint", "grind")
        g.paint = STEEL
        for side in (-1, 1):
            quad(g, [(x, y - 0.13 + side * 0.05, 1.66), (x + s * 0.32, y - 0.13, 1.50), (x + s * 0.32, y - 0.13, 1.98), (x, y - 0.13 + side * 0.05, 1.80)], (0, side, 0), (0.85, 1, 1, 0.85))
    shield(b, (x0 + 0.5, y - 0.3, 0.42), 0.36, BLUE, vol="grind")


def sign(b):
    """An anvil and hammer on a shield as large as a man, hung in the truss."""
    with b.at((-2.0, -8.16, 4.45)):
        turned(b, (0, 0, 0), "Y", [(0.0, -0.06), (0.86, -0.06), (0.92, 0, WOOD_DARK), (0.92, 0.1, WOOD_DARK), (0.80, 0.13, WOOD_DARK), (0.80, 0.08, (0.93, 0.86, 0.70)), (0, 0.08, (0.93, 0.86, 0.70))], WOOD_DARK, seg=22, vol="sign", soft=0.2)
        turned(b, (0, -0.10, 0), "Y", [(0.80, 0), (0.80, 0.05), (0.74, 0.05), (0.74, 0)], WHITE, "gold", 22, "sign", 0.2)
        with b.at((0.02, -0.17, -0.48)):
            anvil(b, (0, 0, 0), 1.35, vol="sign", colors=(IRON, STEEL_DARK))
        with b.at((0.05, -0.22, 0.42)):
            b.box("paint", (0, 0, 0), (0.46, 0.2, 0.24), 0.04, 0, (0, 0.5), "sign", color=STEEL_DARK)
            b.beam((-0.02, 0, -0.03), (0.30, 0, -0.42), 0.09, "gold", "sign")
    for s in (-1, 1):
        b.beam((-2 + s * 0.5, -8.05, 5.0), (-2 + s * 0.3, -8.0, 5.45), 0.05, "paint", "sign", 0.3)


b = Building()
workshop(b)
double_door(b)
yard(b)
forge(b)
goods(b)
sign(b)
b.export("smithy")
