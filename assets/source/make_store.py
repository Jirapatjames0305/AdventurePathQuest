"""The general store of Ravenfall -> assets/buildings/general_store.glb
  Blender --background --factory-startup --python assets/source/make_store.py

A long two-storey hall with a loft gable (hoist and sack), a low warehouse beside it, and a street
stall under a striped awning that runs along the whole front. Colours: scripts/world/general_store.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from make_town import barrel, crate, sack, wheel, SACK

SHUTTER = (0.30, 0.45, 0.58)
RED, YELLOW, GREEN, ORANGE, PLUM = (0.86, 0.26, 0.22), (0.96, 0.78, 0.28), (0.50, 0.70, 0.32), (0.95, 0.56, 0.22), (0.52, 0.32, 0.58)
COPPER, CREAM = (0.80, 0.48, 0.30), (0.96, 0.90, 0.78)
FRONT_Y = -3.6


def blend(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def ball(g, at, r, color, tall=1.0, hanging=False):
    lathe(g, at, [(r * 0.8, -r * 0.4 * tall), (r, 0.1 * r), (r * 0.65, r * 0.75 * tall), (0, r * 0.95 * tall)][not hanging:], color, 8, 0.95)


def bin_of(b, at, colors, rng, r=0.10, tall=1.0, w=0.92):
    """An open tray of fruit, tipped towards the street."""
    with b.at(at):
        g = b.g("paint", "stall")
        keep = g.place
        g.place = keep @ Matrix.Rotation(0.42, 4, "X")
        box(g, (0, 0, 0.05), (w, 0.66, 0.08), WOOD_DARK, 0.01)
        for y in (-0.33, 0.33):
            box(g, (0, y, 0.12), (w, 0.05, 0.22), WOOD_PALE, 0.012)
        for x in (-w / 2, w / 2):
            box(g, (x, 0, 0.12), (0.05, 0.70, 0.22), WOOD_PALE, 0.012)
        nx, ny = int(w / (r * 2)), int(0.6 / (r * 2))
        for i in range(nx):
            for j in range(ny):
                x = (i - (nx - 1) / 2) * w * 0.92 / nx
                y = (j - (ny - 1) / 2) * 0.58 / ny
                ball(g, (x + rng.uniform(-0.01, 0.01), y, 0.17 + rng.uniform(0, 0.05)), r, blend(rng.choice(colors), (1, 1, 1), rng.uniform(0, 0.1)), tall)
        g.place = keep


def open_sack(g, at, s, fill):
    """A sack with its rim rolled down, full of grain."""
    lathe(g, at, [(0.24 * s, 0), (0.34 * s, 0.10 * s), (0.36 * s, 0.34 * s), (0.31 * s, 0.56 * s), (0.36 * s, 0.60 * s), (0.36 * s, 0.68 * s), (0.29 * s, 0.70 * s), (0.27 * s, 0.64 * s, fill), (0.16 * s, 0.74 * s, fill), (0, 0.78 * s)], SACK, 11, 0.7, 0.05, 0.02)


def pot(g, at, s, color):
    lathe(g, at, [(0.10 * s, 0), (0.20 * s, 0.12 * s), (0.22 * s, 0.24 * s), (0.13 * s, 0.38 * s), (0.17 * s, 0.44 * s), (0.11 * s, 0.44 * s), (0.10 * s, 0.36 * s, SOIL), (0, 0.36 * s)], color, 10, 0.7)


def bolt(g, a, c, r, color):
    """A roll of cloth from a to c."""
    g.paint = color
    tube(g, [a, c], [r, r], 9, (0.9, 1))
    d = (V(c) - V(a)).normalized()
    g.paint = WOOD_PALE
    tube(g, [V(c) - d * 0.02, V(c) + d * 0.07], [r * 0.35] * 2, 6, (0.8, 1))


def hall(b):
    with b.at((-1.5, 0.3, 0)):
        footing(b, 9.6, 7.8, 0.35, seed=3)
        storey(b, 9.6, 7.8, 0.35, 3.2, (4, 3))
        storey(b, 9.7, 7.9, 3.55, 2.7, (6, 3))
        gable_roof(b, (0, 0, 6.25), 9.7, 7.9, 3.4, over=0.55, sag=0.22, kick=0.26)
    for x in (-0.45, 1.55):
        window(b, (x, -3.65, 5.0), w=0.95, h=1.15, shutters=SHUTTER, flowers=int(x) + 5)
    for y in (-1.6, 2.0):
        window(b, (3.35, y, 5.05), RIGHT, 0.95, 1.1, shutters=SHUTTER, flowers=8 + int(y))
    window(b, (3.35, 0.3, 7.35), RIGHT, 0.8, 0.8, arch=True)
    with b.at((0.9, -2.75, 6.95)):      # like the kit's dormer, its posts kept under the roof
        b.box("wall", (0, 1.1, 0.57), (1.35, 2.2, 1.14), 0.02)
        for s in (-1, 1):
            b.box("timber", (s * 0.66, 0.02, 0.5), (0.15, 0.17, 1.0), 0.03)
        b.box("timber", (0, 0, 0.05), (1.55, 0.22, 0.14), 0.03)
        gable_roof(b, (0, 1.1, 1.12), 2.2, 1.35, 0.9, RIGHT, 0.24, 0.03, 0.08, 0.13, gables=(True, False), frame=False)
        window(b, (0, 0, 0.6), w=0.68, h=0.63, flowers=6)
    chimney(b, (-6.0 + 0.6, 1.7, 7.4), 2.9, 0.9)
    chimney(b, (2.2, 1.5, 7.4), 2.6, 0.75, pots=1, seed=7)
    # Shop windows behind the stall, and the door.
    for x in (-4.9, -2.7, -0.5):
        window(b, (x, FRONT_Y, 1.95), w=1.75, h=1.5, panes=(3, 2))
    door(b, (1.95, FRONT_Y, 0.35), w=1.45, h=2.45, color=SHUTTER, steps=2)


def loft(b):
    """The jettied gable over the stall: loft doors, a hoist and a sack on its way up."""
    x, y = -3.6, -4.35
    with b.at((x, 0, 0)):
        for s in (-1.75, -0.6, 0.6, 1.75):
            b.beam((s, FRONT_Y, 3.0), (s, y + 0.05, 3.6), 0.18, vol="loft")
        with b.at((0, y + 1.0, 0)):
            storey(b, 4.0, 2.0, 3.62, 2.75, (3, 1), vol="loft", rail=False)
        gable_roof(b, (0, y + 2.1, 6.37), 4.2, 4.0, 2.75, RIGHT, 0.5, 0.08, gables=(True, False), vol="loft")
        for s in (-1, 1):       # loft doors, one ajar
            for i in range(3):
                b.box("paint", (s * (0.13 + i * 0.21), y - 0.08, 4.85), (0.2, 0.1, 1.75), 0.02, vol="loft", color=SHUTTER, shade=(0.95, 1, 0.88)[i])
            for z in (4.35, 5.35):
                b.box("paint", (s * 0.34, y - 0.15, z), (0.6, 0.05, 0.1), 0.015, vol="loft", color=IRON)
            window(b, (s * 1.33, y, 4.95), w=0.62, h=0.95, vol="loft", flowers=3 + s)
        b.box("timber", (0, y - 0.09, 5.80), (1.6, 0.24, 0.18), 0.03, vol="loft")
        # the hoist
        b.beam((0, y + 0.3, 7.75), (0, y - 1.25, 7.75), 0.2, vol="hoist")
        b.beam((0, y, 7.2), (0, y - 0.7, 7.68), 0.13, vol="hoist")
        g = b.g("paint", "hoist")
        with b.at((0, y - 1.05, 7.5), 0):
            g = b.g("paint", "hoist")
            keep = g.place
            g.place = keep @ Matrix.Rotation(math.pi / 2, 4, "Y")
            lathe(g, (0, 0, -0.07), [(0, 0), (0.2, 0), (0.15, 0.07), (0.2, 0.14), (0, 0.14)], IRON, 12, 0.2)
            g.place = keep
        g.paint = (0.80, 0.68, 0.46)
        tube(g, [(0, -0.2, 0), (0, -0.2, -1.55)], [0.028, 0.028], 5, (1, 1))
        rng = random.Random(5)
        sack(g, (0, -0.2, -2.3), 1.15, rng)


def warehouse(b):
    with b.at((4.75, 0.6, 0)):
        footing(b, 3.0, 6.2, 0.35, seed=9, vol="barn")
        b.box("stone", (0, 0, 1.15), (3.0, 6.2, 1.6), 0.04, vol="barn")
        storey(b, 2.95, 6.15, 1.9, 1.3, (2, 4), vol="barn", rail=False, braces=False)
        gable_roof(b, (0, 0, 3.2), 3.0, 6.2, 2.0, over=0.42, sag=0.06, kick=0.2, gables=(False, True), vol="barn")
        with b.at((-0.05, -3.1, 0.05)):     # wide doors
            for s in (-1, 1):
                for i in range(4):
                    b.box("paint", (s * (0.13 + i * 0.25), -0.06, 1.2), (0.24, 0.1, 2.3), 0.02, vol="barn", color=WOOD, shade=(0.9, 1, 0.94, 1.04)[i])
                b.beam((s * 0.1, -0.14, 0.4), (s * 0.95, -0.14, 2.0), 0.12, vol="barn")
                for z in (0.35, 2.05):
                    b.box("timber", (s * 0.51, -0.13, z), (0.98, 0.07, 0.14), 0.02, vol="barn")
                b.box("timber", (s * 1.13, -0.08, 1.2), (0.2, 0.24, 2.4), 0.03, vol="barn")
            b.box("timber", (0, -0.08, 2.46), (2.6, 0.28, 0.24), 0.04, vol="barn")
        for y in (-1.5, 1.5):
            window(b, (1.5, y, 2.4), RIGHT, 0.85, 0.65, vol="barn")
    rng = random.Random(4)      # stock along the side wall
    g = b.g("paint", "barn")
    barrel(g, None, rng, (6.42, 0.1, 0))
    barrel(g, None, rng, (6.42, 0.95, 0))


def stall(b):
    """Awning on posts, counters with trays of fruit, pots, cloth."""
    rng = random.Random(12)
    awning(b, (-1.5, FRONT_Y - 0.1, 3.42), 9.9, 1.75, 0.6, vol="awning")
    for x in (-6.2, -3.2, 0.55, 3.2):
        b.box("timber", (x, -5.22, 1.4), (0.17, 0.17, 2.8), 0.03, vol="stall")
    b.box("timber", (-1.5, -5.22, 2.72), (9.6, 0.15, 0.15), 0.03, vol="stall")
    # The counter: a boarded front and a top, two trays deep.
    b.box("planks", (-2.85, -5.0, 0.42), (6.3, 1.0, 0.84), 0.04, vol="stall")
    b.box("timber", (-2.85, -5.05, 0.88), (6.6, 1.3, 0.1), 0.03, vol="stall")
    b.box("timber", (-2.85, -4.35, 1.05), (6.5, 0.6, 0.42), 0.03, vol="stall")
    stock = [([RED, (0.92, 0.40, 0.26)], 0.105, 1), ([YELLOW], 0.10, 1.25), ([GREEN], 0.12, 1), ([ORANGE], 0.105, 1), ([PLUM], 0.085, 1.1), ([RED, GREEN], 0.105, 1)]
    for i, (colors, r, tall) in enumerate(stock):
        bin_of(b, (-5.55 + i * 1.02, -5.25, 1.06), colors, rng, r, tall)
    g = b.g("paint", "stall")
    for i, color in enumerate((CLAY, (0.42, 0.62, 0.66), CREAM, CLAY, (0.42, 0.62, 0.66))):
        pot(g, (-5.75 + i * 0.52, -4.4, 1.26), 1.0 + 0.15 * (i % 2), color)
    for i, color in enumerate(((0.80, 0.34, 0.36), (0.36, 0.50, 0.70), (0.94, 0.80, 0.48), (0.50, 0.66, 0.46))):
        bolt(g, (-2.75 + i * 0.27, -4.05, 1.38), (-2.75 + i * 0.27, -4.72, 1.38), 0.125, color)
    for i, color in enumerate(((0.62, 0.42, 0.66), (0.90, 0.88, 0.80), (0.80, 0.34, 0.36))):
        bolt(g, (-2.62 + i * 0.27, -4.05, 1.60), (-2.62 + i * 0.27, -4.72, 1.60), 0.125, color)
    for i in range(3):          # cheeses
        lathe(g, (-1.2 + i * 0.52, -4.42, 1.26), [(0.21, 0), (0.23, 0.07), (0.21, 0.15), (0, 0.15)], (YELLOW, (0.88, 0.44, 0.30), YELLOW)[i], 12, 0.5)
    # Hung from the bar: copper pans, onions, a ham.
    for i, x in enumerate((-5.6, -5.15, -4.7)):
        g.paint = IRON
        tube(g, [(x, -5.3, 2.66), (x, -5.3, 2.34)], [0.015] * 2, 4, (1, 1))
        s = (1.0, 0.85, 0.7)[i]
        with b.at((x, -5.3, 2.34 - 0.17 * s), 0.7):
            g = b.g("paint", "stall")
            keep = g.place
            g.place = keep @ Matrix.Rotation(math.pi / 2, 4, "X")
            lathe(g, (0, 0, -0.05), [(0, 0), (0.17 * s, 0), (0.20 * s, 0.10), (0.17 * s, 0.10), (0.15 * s, 0.03), (0, 0.03)], COPPER, 12, 0.3)
            g.place = keep
        g = b.g("paint", "stall")
    for x in (-2.35, -2.05):
        for i in range(5):
            ball(g, (x + (0.06 if i % 2 else -0.06), -5.3, 2.52 - i * 0.12), 0.085, ((0.90, 0.66, 0.40), (0.96, 0.92, 0.84))[x > -2.2], 1.1, True)
    # At the door and before the warehouse.
    for x, y, s, fill in ((0.72, -5.75, 1.05, (0.93, 0.82, 0.52)), (0.05, -6.02, 0.9, (0.70, 0.40, 0.28)), (-0.62, -6.05, 0.95, (0.95, 0.92, 0.84))):
        open_sack(g, (x, y, 0), s, fill)
    barrel(g, None, rng, (-5.80, -6.05, 0))
    crate(g, (-4.95, -6.10, 0), 0.56, -0.2, rng)
    lathe(g, (-4.95, -6.10, 0.56), [(0.16, 0), (0.24, 0.24), (0.25, 0.24), (0.25, 0.28), (0, 0.24)], WOOD_PALE, 10, 0.3, 0.15)
    for i in range(5):
        ball(g, (-4.95 + math.cos(i * 1.26) * 0.12, -6.10 + math.sin(i * 1.26) * 0.12, 0.85 + (i % 2) * 0.04), 0.095, GREEN if i % 2 else RED)


def yard(b):
    """The delivery: a cart of melons and pumpkins, barrels, crates, rolled rugs."""
    rng = random.Random(21)
    with b.at((4.9, -4.85, 0), -0.55):
        g = b.g("paint", "yard")
        for x in (-0.62, 0.62):
            wheel(g, (x, 0.05, 0.45), 0.45)
        box(g, (0, 0.05, 0.45), (1.2, 0.09, 0.09), IRON, 0.02)
        for i in range(5):
            box(g, (-0.42 + i * 0.21, 0, 0.62), (0.2, 1.7, 0.07), WOOD, 0.015, shade=(0.94, 1.05, 0.98, 1.06, 0.92)[i])
        for x in (-0.52, 0.52):
            for z in (0.76, 0.95):
                box(g, (x, 0, z), (0.06, 1.7, 0.17), WOOD_PALE, 0.015)
            box(g, (x * 0.8, -1.25, 0.52), (0.08, 1.0, 0.08), WOOD_DARK, 0.02, 0, (0.28, 0))
        for y in (-0.83, 0.83):
            for z in (0.76, 0.95):
                box(g, (0, y, z), (1.08, 0.06, 0.17), WOOD_PALE, 0.015)
        for i in range(12):
            x, y = (i % 3 - 1) * 0.31, (i // 3 - 1.5) * 0.38
            color = ((0.93, 0.52, 0.20), (0.42, 0.62, 0.30), (0.93, 0.52, 0.20), (0.90, 0.72, 0.30))[(i * 3 + i // 3) % 4]
            lathe(g, (x, y, 0.80 + rng.uniform(0, 0.08)), [(0.12, 0), (0.19, 0.10), (0.19, 0.20), (0.12, 0.29), (0.02, 0.27), (0.02, 0.36, LEAF), (0, 0.36)], color, 10, 0.7, 0.12, 0.05, i)
    g = b.g("paint", "yard")
    crate(g, (3.75, -3.35, 0), 0.8, 0.1, rng)
    open_sack(g, (3.72, -3.32, 0.8), 0.85, (0.70, 0.40, 0.28))
    barrel(g, None, rng, (6.15, -3.15, 0))
    lathe(g, (3.72, -4.5, 0), [(0.26, 0), (0.34, 0.52), (0.36, 0.52), (0.36, 0.58), (0.30, 0.58), (0.30, 0.45), (0, 0.45)], WOOD, 12, 0.4, 0.14)
    for i, color in enumerate(((0.80, 0.34, 0.36), (0.36, 0.50, 0.70), (0.94, 0.80, 0.48), (0.50, 0.66, 0.46))):    # cloth in a tub
        a = i * math.tau / 4 + 0.4
        bolt(g, (3.72 + math.cos(a) * 0.12, -4.5 + math.sin(a) * 0.12, 0.40), (3.72 + math.cos(a) * 0.27, -4.5 + math.sin(a) * 0.27, 1.25 + 0.12 * (i % 2)), 0.11, color)


def sign(b):
    """A great flour sack with a gold coin, on an iron arm over the door."""
    x, y, z = 2.95, -3.7, 5.95
    b.beam((x, y, z), (x, y - 1.75, z), 0.15, vol="sign")
    b.beam((x, y, z - 0.75), (x, y - 0.8, z - 0.05), 0.11, vol="sign")
    y -= 1.0
    g = b.g("paint", "sign")
    g.paint = IRON
    for s in (-0.42, 0.42):
        tube(g, [(x, y + s, z), (x, y + s, z - 0.35)], [0.025] * 2, 5, (1, 1))
    keep = g.place
    g.place = keep @ Matrix.Translation((x, y, z - 1.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    lathe(g, (0, 0, -0.07), [(0, 0), (0.74, 0), (0.78, 0.02), (0.78, 0.12), (0.74, 0.14), (0, 0.14)], WOOD_DARK, 20, 0.1)
    lathe(g, (0, 0, -0.09), [(0, 0), (0.64, 0), (0.64, 0.18), (0, 0.18)], (0.32, 0.50, 0.66), 20, 0.1)
    for s in (-1, 1):
        g.place = keep @ Matrix.Translation((x + s * 0.12, y, z - 1.56)) @ Matrix.Diagonal((0.62, 1, 1, 1))
        lathe(g, (0, 0, 0), [(0.28, 0), (0.43, 0.12), (0.45, 0.36), (0.33, 0.62), (0.15, 0.74), (0.14, 0.80, RED), (0.15, 0.85), (0.27, 1.02), (0, 0.94)], (0.86, 0.72, 0.48), 16, 0.95)
    g.place = keep
    g = b.g("gold", "sign")
    for s in (-1, 1):
        g.place = keep @ Matrix.Translation((x + s * 0.37, y, z - 1.22)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y")
        lathe(g, (0, 0, 0), [(0.20, 0), (0.20, 0.07), (0.15, 0.09), (0.14, 0.06), (0, 0.06)], WHITE, 14, 0.2)
    g.place = keep


if __name__ == "__main__":
    b = Building()
    hall(b); loft(b); warehouse(b); stall(b); yard(b); sign(b)
    ivy(b, (-6.0, -3.7, 3.5), FRONT, 0.8, 2.4, 4)
    ivy(b, (3.42, 3.3, 3.2), RIGHT, 1.0, 3.0, 9, True)
    b.export("general_store")
