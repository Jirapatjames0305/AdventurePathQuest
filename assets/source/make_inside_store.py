"""The inside of the general store -> assets/buildings/inside_store.glb
  Blender --background --factory-startup --python assets/source/make_inside_store.py

A room of 16 x 12 m seen into from +X and -Y (Godot's +Z, where the door is): only the walls at the back
and on the left stand. Potions on the left, bargains on the right, and a table of what Mira buys from
adventurers. Origin: middle of the floor. Colours and lamps: scripts/world/inside_store.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from town_kit import _Placed
from make_town import barrel, crate, sack, SACK
from make_store import ball, bin_of, blend, bolt, open_sack, pot, COPPER, CREAM, GREEN, ORANGE, PLUM, RED, SHUTTER, YELLOW

W, D, H = 8.0, 6.0, 4.5       # half width, half depth, height of the walls
MOSS, MOSS_DARK, ROSE, BLUE = (0.42, 0.60, 0.42), (0.25, 0.36, 0.28), (0.80, 0.34, 0.36), (0.36, 0.50, 0.70)
FERN, RUST = (0.30, 0.45, 0.32), (0.58, 0.24, 0.23)
IVORY, GREY, ROPE, CAT = (0.95, 0.90, 0.78), (0.55, 0.56, 0.60), (0.80, 0.66, 0.42), (0.50, 0.51, 0.58)
COIN, BRASS = (0.97, 0.76, 0.28), (0.86, 0.64, 0.28)
CLOTHS = [ROSE, BLUE, (0.94, 0.80, 0.48), MOSS, (0.62, 0.42, 0.66), CREAM]
TO_FRONT = Matrix.Rotation(math.pi / 2, 4, "X")     # what was up looks to -Y


def turned(b, at, turn):
    """Like b.at, with any rotation or scale."""
    return _Placed(b, Matrix.Translation(V(at)) @ turn)


def shell(b):
    g = b.g("planks")
    n, m = 32, 24
    def shade(x, y):        # darker towards the two walls
        return 1 - 0.30 * math.exp(-(x + W) * 1.6) - 0.30 * math.exp(-(D - y) * 1.6)
    for i in range(n):
        for j in range(m):
            q = [(-W + 2 * W * (i + a) / n, -D + 2 * D * (j + c) / m) for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))]
            quad(g, [(x, y, 0) for x, y in q], (0, 0, 1), [shade(x, y) for x, y in q])
    # The edge: a sill on the open sides, and a stone foot all round.
    t = 0.35
    b.box("timber", (W + t / 2, 0, -0.02), (t, 2 * D + 2 * t, 0.24), 0.04)
    for s in (-1, 1):
        b.box("timber", (s * (W + 1.5 + t) / 2, -D - t / 2, -0.02), (W - 1.5 + t, t, 0.24), 0.04)
    b.box("stone2", (0, -D - t / 2, -0.06), (3.0, t + 0.1, 0.18), 0.04)     # the doorstep
    b.box("stone2", (0, -D - t / 2 + 0.02, -0.40), (2 * W + 2 * t - 0.06, t, 0.56), 0.05)
    b.box("stone2", (W + t / 2 - 0.02, 0, -0.40), (t, 2 * D + 2 * t - 0.06, 0.56), 0.05)
    b.box("wall", (-t / 2, D + t / 2, H / 2 - 0.3), (2 * W + t, t, H + 0.6), 0.02)
    b.box("wall", (-W - t / 2, 0, H / 2 - 0.3), (t, 2 * D, H + 0.6), 0.02)
    b.box("timber", (0, D + t / 2, H + 0.05), (2 * W + 2 * t + 0.1, t + 0.12, 0.2), 0.04)
    b.box("timber", (-W - t / 2, -0.12, H + 0.05), (t + 0.12, 2 * D + 0.4, 0.2), 0.04)
    b.box("timber", (W + t / 2, D + t / 2, H / 2 - 0.2), (t, t + 0.06, H + 0.5), 0.04)
    b.box("timber", (-W - t / 2, -D - t / 2, H / 2 - 0.2), (t + 0.06, t, H + 0.5), 0.04)
    for length, at, turn, posts in ((2 * W, (0, D, 0), FRONT, (-7.85, -1.75, 1.75, 7.9)), (2 * D, (-W, 0, 0), RIGHT, (-5.9, -2.75, 2.45))):
        with b.at(at, turn):
            b.box("planks2", (0, -0.03, 0.58), (length, 0.06, 1.0), 0.01)
            b.box("timber", (0, -0.06, 0.09), (length, 0.12, 0.18), 0.025)
            b.box("timber", (0, -0.07, 1.10), (length, 0.14, 0.12), 0.025)
            b.box("timber", (0, -0.07, H - 0.17), (length, 0.16, 0.24), 0.03)
            for x in posts:
                b.box("timber", (x, -0.08, H / 2), (0.26, 0.20, H - 0.1), 0.035)
                for s in (-1, 1):
                    if abs(x + s * 0.6) < length / 2:
                        b.beam((x, -0.09, H - 0.95), (x + s * 0.62, -0.09, H - 0.28), 0.15)


def rug(b, at, w, d, bands, fringe=True):
    """Woven in bands across, with fringes at both ends."""
    with b.at(at):
        g = b.g("paint")
        y = -d / 2
        whole = sum(k for k, _ in bands)
        for k, color in bands:
            step = d * k / whole
            box(g, (0, y + step / 2, 0.015), (w, step, 0.03), color, 0.004)
            y += step
        for s in (-1, 1) if fringe else ():
            for i in range(int(w / 0.14)):
                box(g, (-w / 2 + 0.07 + i * 0.14, s * (d / 2 + 0.06), 0.01), (0.05, 0.14, 0.02), CREAM, 0.004)


def diamonds(b, at, n, gap, r, color):
    """Squares: seen from the corner they stand on their tips."""
    g = b.g("paint")
    g.paint = color
    for i in range(n):
        x, y, z = at[0] + (i - (n - 1) / 2) * gap, at[1], at[2]
        quad(g, [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)], (0, 0, 1))


# --- goods -----------------------------------------------------------------

def potion(b, at, s, color, shape=0):
    glass, g = b.g("glass"), b.g("paint")
    body = ([(0.07, 0), (0.12, 0.05), (0.12, 0.13), (0.045, 0.21), (0.045, 0.27)],
            [(0.10, 0), (0.10, 0.20), (0.045, 0.25), (0.045, 0.31)],
            [(0.13, 0), (0.13, 0.03), (0.045, 0.20), (0.045, 0.28)])[shape]
    lathe(glass, at, [(r * s, z * s) for r, z in body], blend(color, SOIL, 0.18), 8, 0.9)
    top = body[-1][1]
    lathe(g, at, [(0.06 * s, top * s), (0.06 * s, (top + 0.03) * s, WOOD_PALE), (0.045 * s, (top + 0.03) * s, WOOD_PALE), (0.045 * s, (top + 0.09) * s, WOOD_PALE), (0, (top + 0.09) * s)], CREAM, 7, 0.5)


def jar(b, at, s, color, lid=WOOD_PALE):
    """A glass jar full of something, with a lid of wood or cloth."""
    lathe(b.g("glass"), at, [(0.12 * s, 0), (0.14 * s, 0.04 * s), (0.14 * s, 0.24 * s), (0.11 * s, 0.29 * s)], blend(color, SOIL, 0.22), 10, 0.8)
    lathe(b.g("paint"), at, [(0.13 * s, 0.28 * s), (0.14 * s, 0.35 * s), (0.04 * s, 0.37 * s), (0.04 * s, 0.41 * s), (0, 0.42 * s)], lid, 10, 0.5)


def parcel(b, at, size, color, turn=0.0, band=CREAM):
    with b.at(at, turn):
        g = b.g("paint")
        x, y, z = size
        box(g, (0, 0, z / 2), size, color, 0.012)
        box(g, (0, 0, z * 0.86), (x + 0.03, y + 0.03, z * 0.28), blend(color, (0, 0, 0), 0.12), 0.012)
        box(g, (0, 0, z / 2 + 0.006), (0.05, y + 0.045, z + 0.012), band, 0.004)


def basket(b, at, r, h, color=WOOD_PALE):
    lathe(b.g("paint"), at, [(r * 0.75, 0), (r, h * 0.85), (r * 1.08, h * 0.86), (r * 1.08, h), (r * 0.9, h), (r * 0.8, h * 0.7), (0, h * 0.7)], color, 12, 0.4, 0.15)


def coil(b, at, r, rings=3):
    """Rope lying in rings."""
    g = b.g("paint")
    for k in range(rings):
        g.paint = blend(ROPE, (0, 0, 0), 0.10 * (k % 2))
        z = at[2] + 0.045 + k * 0.075
        tube(g, [(at[0] + math.cos(a) * r, at[1] + math.sin(a) * r, z) for a in (i * math.tau / 12 for i in range(13))], [0.045] * 13, 5, [1, 0.88] * 6 + [1])


def hat(b, at, s, color, band):
    lathe(b.g("paint"), at, [(0.0, 0.0), (0.27 * s, 0.02 * s), (0.28 * s, 0.04 * s), (0.15 * s, 0.05 * s, band), (0.145 * s, 0.11 * s, color), (0.12 * s, 0.20 * s, color), (0, 0.22 * s)], color, 14, 0.7)


def pan(b, at, s, color=COPPER):
    """Hangs by its handle against a wall; `at` is the hook."""
    with turned(b, at, TO_FRONT):
        g = b.g("paint")
        box(g, (0, -0.16 * s, 0.03), (0.05, 0.34 * s, 0.03), IRON, 0.008)
        lathe(g, (0, -0.50 * s, 0), [(0, 0.0), (0.18 * s, 0.0), (0.23 * s, 0.11), (0.20 * s, 0.11), (0.16 * s, 0.03, blend(color, (0, 0, 0), 0.25)), (0, 0.03)], color, 14, 0.3)


# --- the back wall ---------------------------------------------------------

def shelves(b, x, w, levels, top):
    """A case against the back wall; the goods stand at y = 0 of its place."""
    y, d = D - 0.36, 0.56
    b.box("paint", (x, D - 0.10, top / 2 + 0.05), (w - 0.1, 0.06, top - 0.1), 0.01, color=MOSS_DARK)
    for s in (-1, 1):
        b.box("timber", (x + s * w / 2, y, top / 2), (0.12, d, top), 0.025)
    for z in levels:
        b.box("timber", (x, y - 0.01, z - 0.035), (w - 0.1, d, 0.07), 0.015)
    b.box("timber", (x, y - 0.03, top + 0.04), (w + 0.26, d + 0.12, 0.12), 0.03)
    b.box("planks2", (x, y - d / 2 + 0.03, 0.13), (w - 0.1, 0.05, 0.24), 0.01)


def row(x, w, n):
    return [x - w / 2 + w * (i + 0.5) / n for i in range(n)]


def potions(b, rng):
    x, w, y = -6.05, 3.1, D - 0.40
    shelves(b, x, w, (0.28, 0.92, 1.50, 2.08), 2.68)
    colors = [(0.88, 0.16, 0.18), (0.20, 0.42, 0.90), (0.28, 0.70, 0.30)]
    for k, (z, n) in enumerate(((2.08, 8), (1.50, 8), (0.92, 7))):
        for i, px in enumerate(row(x, w - 0.3, n)):
            color = colors[k] if i % 4 != 3 else ((0.95, 0.70, 0.18), (0.62, 0.30, 0.80), (0.95, 0.45, 0.60))[k]
            potion(b, (px, y - 0.10 + rng.uniform(-0.03, 0.03), z), (1.15, 1.15, 1.3)[k] + rng.uniform(-0.06, 0.06), color, (0, 1, 2)[k])
    for i, px in enumerate(row(x, w - 0.25, 4)):        # the big ones below
        jar(b, (px, y - 0.05, 0.28), 1.35, ((0.90, 0.55, 0.20), (0.55, 0.75, 0.40), (0.85, 0.35, 0.40), (0.85, 0.78, 0.55))[i])
    g = b.g("paint")
    for px, s, color in ((-7.1, 1.35, (0.42, 0.62, 0.66)), (-6.45, 1.1, CLAY), (-5.1, 1.3, CREAM)):
        pot(g, (px, y, 2.78), s, color)
    basket(b, (-5.78, y, 2.78), 0.25, 0.30)


def crockery(b, rng):
    x, w, y = -3.15, 2.2, D - 0.40
    shelves(b, x, w, (0.28, 0.92, 1.50, 2.08), 2.68)
    g = b.g("paint")
    for i, px in enumerate(row(x, w - 0.25, 4)):
        pot(g, (px, y - 0.05, 2.08), 1.0, (CLAY, CREAM, (0.42, 0.62, 0.66), CLAY)[i])
    for i, px in enumerate(row(x, w - 0.2, 4)):
        jar(b, (px, y - 0.08, 1.50), 1.1, ((0.90, 0.75, 0.40), (0.70, 0.35, 0.25), (0.80, 0.80, 0.65), (0.55, 0.65, 0.35))[i], ROSE if i % 2 else MOSS)
    for i, px in enumerate((-3.85, -3.3)):               # plates in piles, mugs
        for k in range(4):
            lathe(g, (px, y - 0.05, 0.92 + k * 0.05), [(0.12, 0), (0.22, 0.05), (0.19, 0.05), (0, 0.03)], (CREAM, (0.42, 0.62, 0.66))[(i + k) % 2], 12, 0.4)
    for px in (-2.85, -2.62, -2.38):
        lathe(g, (px, y - 0.1, 0.92), [(0.09, 0), (0.10, 0.2), (0.08, 0.2), (0.07, 0.05, SOIL), (0, 0.05)], CLAY, 9, 0.5)
    parcel(b, (-3.78, y - 0.02, 0.28), (0.62, 0.42, 0.34), (0.70, 0.56, 0.38))
    basket(b, (-3.05, y - 0.02, 0.28), 0.25, 0.32)
    parcel(b, (-2.45, y - 0.02, 0.28), (0.42, 0.40, 0.42), SHUTTER)
    parcel(b, (-3.75, y, 2.78), (0.62, 0.42, 0.30), SHUTTER)
    parcel(b, (-3.68, y, 3.08), (0.44, 0.36, 0.24), ROSE, 0.15)
    lathe(b.g("paint"), (-2.6, y, 2.78), [(0.26, 0), (0.26, 0.24), (0.28, 0.24), (0.28, 0.32), (0, 0.33)], MOSS, 16, 0.4)     # a hat box
    # A ladder leans on it.
    for s in (-0.21, 0.21):
        b.box("paint", (-3.1 + s, 5.055, 1.50), (0.075, 0.075, 3.01), 0.015, tilt=(-0.184, 0), color=WOOD_PALE)
    for i in range(8):
        t = (i + 0.7) / 8.6
        b.box("paint", (-3.1, 4.78 + 0.55 * t, 2.96 * t), (0.42, 0.075, 0.05), 0.01, color=WOOD_PALE)


def drapery(b, rng):
    """Cloth on rolls and folded, on the right."""
    x, w, y = 3.55, 2.9, D - 0.40
    shelves(b, x, w, (0.28, 0.98, 1.72), 2.45)
    g = b.g("paint")
    k = 0
    for z, n, r in ((0.98, 8, 0.145), (1.72, 8, 0.145)):
        for line in range(2):
            for i in range(n - line):
                px = x + (i - (n - 1 - line) / 2) * r * 2.12
                bolt(g, (px, D - 0.16, z + r + line * r * 1.76), (px, D - 0.68 - rng.uniform(0, 0.04), z + r + line * r * 1.76), r, blend(CLOTHS[(k * 5 + k // 6) % 6], (1, 1, 1), rng.uniform(0, 0.12)))
                k += 1
    for i, px in enumerate(row(x, w - 0.2, 4)):          # folded
        for j in range(4 - i % 2):
            box(g, (px, y - 0.03, 0.34 + j * 0.115), (0.56, 0.44, 0.11), CLOTHS[(i + j * 2) % 6], 0.035, rng.uniform(-0.03, 0.03))
    crate(g, (2.65, y, 2.55), 0.46, 0.1, rng)
    basket(b, (3.35, y, 2.55), 0.27, 0.34)
    for i in range(4):          # balls of wool
        ball(g, (3.35 + math.cos(i * 1.6) * 0.12, y + math.sin(i * 1.6) * 0.12, 2.88), 0.12, CLOTHS[i])
    for i in range(3):
        hat(b, (4.35, y, 2.55 + i * 0.085), 1.05 - i * 0.04, ((0.90, 0.76, 0.46), WOOD, MOSS)[i], (ROSE, CREAM, YELLOW)[i])


def behind(b):
    """Behind Mira: a chest of little drawers under the shop's sign, a sack with a coin."""
    y = D - 0.32
    b.box("timber", (0, y, 0.60), (2.7, 0.52, 1.08), 0.03)
    b.box("timber", (0, y - 0.02, 1.18), (2.9, 0.62, 0.1), 0.03)
    for i in range(6):
        for j in range(3):
            px, z = -1.05 + i * 0.42, 0.29 + j * 0.31
            b.box("paint", (px, y - 0.265, z), (0.38, 0.05, 0.27), 0.012, color=WOOD_PALE, shade=(1, 0.93, 0.97)[(i + j) % 3])
            b.box("gold", (px, y - 0.305, z), (0.07, 0.04, 0.05), 0.012)
    with turned(b, (0, D - 0.02, 2.75), TO_FRONT):
        g = b.g("paint")
        lathe(g, (0, 0, 0), [(0.90, 0), (0.90, 0.10), (0.84, 0.13), (0.78, 0.09)], WOOD_DARK, 28, 0.2)
        lathe(g, (0, 0, 0), [(0.80, 0.05), (0.78, 0.09), (0, 0.09)], MOSS, 28, 0.1)
    with turned(b, (0, D - 0.13, 2.18), Matrix.Diagonal((1, 0.42, 1, 1))):
        lathe(b.g("paint"), (0, 0, 0), [(0, 0), (0.30, 0), (0.46, 0.13), (0.48, 0.38), (0.35, 0.65), (0.16, 0.77), (0.15, 0.83, RED), (0.16, 0.88), (0.28, 1.04), (0, 0.98)], (0.88, 0.75, 0.50), 18, 0.95)
    with turned(b, (0, D - 0.31, 2.54), TO_FRONT):
        lathe(b.g("paint"), (0, 0, 0), [(0.21, 0), (0.21, 0.06), (0.16, 0.08), (0.15, 0.05, YELLOW), (0, 0.05)], COIN, 18, 0.2)
    # A plant, books of accounts.
    g = b.g("paint")
    lathe(g, (-1.12, y, 1.23), [(0.11, 0), (0.16, 0.22), (0.18, 0.22), (0.18, 0.28), (0, 0.26)], CLAY, 10, 0.5)
    plants(g, (-1.12, y, 1.48), 0.24, random.Random(3), 9, [PETALS[2], PETALS[0]], (0.14, 0.14))
    for i, (color, h) in enumerate(((ROSE, 0.34), (BLUE, 0.38), (MOSS_DARK, 0.32), (CREAM, 0.36), (WOOD, 0.33))):
        box(g, (0.72 + i * 0.095, y, 1.23 + h / 2), (0.085, 0.27, h), color, 0.012)


def hardware(b, rng):
    """The corner on the right: lanterns, pans and ropes on a rail over crates."""
    y = D - 0.02
    b.box("timber", (6.45, D - 0.06, 3.35), (2.5, 0.12, 0.16), 0.03)
    b.box("timber", (6.45, D - 0.06, 2.10), (2.5, 0.12, 0.14), 0.03)
    g = b.g("paint")
    for i, (px, s) in enumerate(((5.45, 1.15), (5.95, 1.0), (6.38, 0.8))):
        box(g, (px, D - 0.15, 3.35), (0.04, 0.10, 0.04), IRON, 0.008)
        pan(b, (px, D - 0.14, 3.35), s, COPPER if i != 1 else IRON)
    g = b.g("paint")
    for px in (6.95, 7.42):         # ropes over pegs
        box(g, (px, D - 0.17, 3.36), (0.06, 0.22, 0.06), WOOD_PALE, 0.01)
        for k in range(3):
            g.paint = blend(ROPE, (0, 0, 0), 0.10 * (k % 2))
            r = 0.17 + 0.02 * k
            tube(g, [(px + math.sin(a) * r, D - 0.14 - k * 0.035, 3.02 + math.cos(a) * r * 2.0) for a in (i * math.tau / 14 for i in range(15))], [0.03] * 15, 5, [1] * 15)
    for px in (5.5, 6.15, 6.8, 7.4):        # lanterns for sale
        box(g, (px, D - 0.20, 2.10), (0.04, 0.24, 0.04), IRON, 0.008)
        lantern(b.g("paint"), b.g("glow") if px in (5.5, 6.8) else b.g("paint"), (px, D - 0.29, 1.62), 0.62)
    g = b.g("paint")
    crate(g, (5.6, 5.35, 0), 0.82, 0.05, rng)
    crate(g, (6.55, 5.30, 0), 0.74, -0.12, rng)
    crate(g, (5.72, 5.35, 0.83), 0.50, 0.3, rng)
    coil(b, (6.55, 5.30, 0.75), 0.23, 4)
    barrel(g, None, rng, (7.40, 5.25, 0))
    # Brooms and spades in a tub.
    lathe(g, (7.35, 4.25, 0), [(0.26, 0), (0.34, 0.52), (0.36, 0.52), (0.36, 0.58), (0.30, 0.58), (0.30, 0.45, SOIL), (0, 0.45)], WOOD, 12, 0.4, 0.14)
    for i in range(3):
        a = i * 2.1 + 0.6
        foot, end = V((7.35, 4.25, 0.44)), V((7.35 + math.cos(a) * 0.28, 4.25 + math.sin(a) * 0.28, 1.45 + 0.1 * i))
        g.paint = WOOD_PALE
        tube(g, [foot, end], [0.028] * 2, 6, (0.9, 1))
        lean = (end - foot).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        with turned(b, end, lean):
            g = b.g("paint")
            if i < 2:
                lathe(g, (0, 0, 0), [(0.05, -0.02), (0.06, 0.06, ROSE), (0.07, 0.09), (0.16, 0.36), (0, 0.34)], (0.88, 0.72, 0.36), 9, 0.3, 0.18)
            else:
                box(g, (0, 0, 0.16), (0.22, 0.03, 0.32), GREY, 0.012)
        g = b.g("paint")


# --- the counter -----------------------------------------------------------

def counter(b, rng):
    y, w = 2.5, 5.2
    b.box("planks2", (0, y, 0.48), (w, 0.70, 0.88), 0.03)
    b.box("timber", (0, y, 0.08), (w + 0.12, 0.82, 0.16), 0.03)
    b.box("timber", (0, y, 0.96), (w + 0.3, 0.90, 0.10), 0.035)
    for i in range(5):
        b.box("timber", (-w / 2 + 0.03 + i * (w - 0.06) / 4, y - 0.36, 0.52), (0.14, 0.08, 0.80), 0.02)
    for i in range(4):          # a painted coin on each panel
        with turned(b, (-w / 2 + (i + 0.5) * w / 4, y - 0.345, 0.54), TO_FRONT):
            lathe(b.g("paint"), (0, 0, 0), [(0.17, 0), (0.17, 0.03), (0.13, 0.04), (0.12, 0.025, (0.80, 0.62, 0.32)), (0, 0.025)], (0.66, 0.49, 0.24), 18, 0.2)
    top = 1.01
    scales(b, (-1.45, y - 0.05, top))
    for i, (px, color) in enumerate(((-2.45, (0.92, 0.35, 0.42)), (-2.12, (0.95, 0.80, 0.40)))):        # sweets
        jar(b, (px, y + 0.18, top), 1.15, color, (MOSS, ROSE)[i])
    parcel(b, (-2.3, y - 0.2, top), (0.34, 0.24, 0.16), (0.78, 0.62, 0.42), 0.2, ROSE)
    g = b.g("paint")
    # The book of accounts, open, with a feather in its inkwell.
    with b.at((0.95, y - 0.04, top), 0.12):
        g = b.g("paint")
        box(g, (0, 0, 0.015), (0.62, 0.42, 0.03), ROSE, 0.008)
        for s in (-1, 1):
            box(g, (s * 0.145, 0, 0.045), (0.28, 0.38, 0.045), IVORY, 0.012, 0, (0, s * 0.06))
            for i in range(4):
                box(g, (s * 0.145, 0.12 - i * 0.075, 0.069), (0.19, 0.014, 0.006), GREY, 0.002, 0, (0, s * 0.06))
    g = b.g("paint")
    lathe(g, (1.45, y + 0.15, top), [(0.06, 0), (0.07, 0.07), (0.04, 0.10), (0, 0.09)], BLUE, 8, 0.6)
    box(g, (1.49, y + 0.15, top + 0.22), (0.07, 0.015, 0.32), CREAM, 0.006, 0, (0, 0.25))
    # The coin box, open, and coins counted into piles.
    with b.at((-0.45, y + 0.02, top), -0.12):
        g = b.g("paint")
        box(g, (0, 0, 0.09), (0.50, 0.34, 0.18), WOOD_DARK, 0.015)
        box(g, (0, 0.21, 0.27), (0.50, 0.05, 0.32), WOOD_DARK, 0.015, 0, (-0.25, 0))
        for px in (-0.17, 0.17):
            box(g, (px, 0, 0.09), (0.05, 0.36, 0.185), IRON, 0.008)
        for i in range(9):
            lathe(g, ((i % 3 - 1) * 0.125, (i // 3 - 1) * 0.085, 0.17), [(0.055, 0), (0.055, 0.045 + 0.012 * (i * 7 % 4)), (0, 0.045 + 0.012 * (i * 7 % 4))], COIN, 8, 0.1)
        for i, n in enumerate((5, 3, 2)):
            lathe(g, (-0.18 + i * 0.16, -0.30, 0), [(0.06, 0), (0.06, 0.025 * n), (0, 0.025 * n)], COIN, 10, 0.1)
    cat(b, (2.12, y, top))


def scales(b, at):
    with b.at(at):
        gold = b.g("paint")
        lathe(gold, (0, 0, 0), [(0.20, 0), (0.20, 0.04), (0.06, 0.09), (0.035, 0.15), (0.03, 0.62), (0.05, 0.65), (0, 0.72)], BRASS, 12, 0.5)
        tip = 0.05
        gold.paint = BRASS
        tube(gold, [(-0.42, 0, 0.60 - tip), (0, 0, 0.61), (0.42, 0, 0.60 + tip)], [0.02, 0.028, 0.02], 6, (1, 1, 1))
        for s in (-1, 1):
            z = 0.60 + s * tip
            gold.paint = BRASS
            for i in range(3):
                a = i * math.tau / 3
                tube(gold, [(s * 0.42, 0, z), (s * 0.42 + math.cos(a) * 0.15, math.sin(a) * 0.15, z - 0.34)], [0.007] * 2, 3, (1, 1))
            lathe(b.g("paint"), (s * 0.42, 0, z - 0.40), [(0, 0), (0.10, 0.015), (0.18, 0.06), (0.17, 0.065), (0.09, 0.03), (0, 0.025)], BRASS, 12, 0.6)
        lathe(b.g("paint"), (0.42, 0, 0.27), [(0.05, 0), (0.10, 0.05), (0.03, 0.14), (0, 0.14)], SACK, 8, 0.8)
        lathe(b.g("paint"), (-0.42, 0, 0.17), [(0.06, 0), (0.06, 0.09), (0.025, 0.11), (0.035, 0.15), (0, 0.16)], IRON, 8, 0.4)


def cat(b, at):
    """Asleep on its cushion, curled up with the tail round its nose."""
    with b.at(at, 0.75):
        g = b.g("paint")
        lathe(g, (0, 0, 0), [(0.32, 0), (0.40, 0.05), (0.38, 0.10), (0, 0.12)], FERN, 16, 0.9)
        def curl(t):        # from the neck round the back to the tip of the tail
            a = math.radians(-150 - 330 * t)
            r = 0.17 + 0.09 * max(0, t - 0.6) / 0.4
            fat = 0.115 + 0.05 * math.sin(min(1, t / 0.62) * math.pi) if t < 0.62 else 0.115 - 0.07 * min(1, (t - 0.62) / 0.12)
            return V((math.cos(a) * r, math.sin(a) * r, 0.10 + fat * 0.85)), fat
        pts = [curl(i / 22) for i in range(23)]
        g.paint = CAT
        tube(g, [p for p, _ in pts], [f for _, f in pts], 10, [1] * 23)
        lathe(g, (0, 0, 0.1), [(0.12, 0), (0.12, 0.10), (0, 0.13)], CAT, 10, 0.9)
        for i in (4, 7, 10, 17, 19):      # stripes
            g.paint = (0.33, 0.33, 0.40)
            p, f = pts[i]
            d = (pts[i + 1][0] - p) * 0.22
            tube(g, [p - d, p, p + d], [f * 0.99, f * 1.05, f * 0.99], 10, (1, 1, 1))
        ball(g, pts[22][0], 0.05, IVORY)
        head = V((-0.10, -0.23, 0.21))
        lathe(g, head, [(0.09, -0.10), (0.155, -0.03), (0.16, 0.04), (0.10, 0.12), (0, 0.145)], CAT, 12, 1.0)
        for s in (-1, 1):
            lathe(g, head + V((s * 0.095, 0.0, 0.07)), [(0.072, 0), (0, 0.17)], CAT, 4, 0.2)
            box(g, head + V((s * 0.065, -0.148, 0.03)), (0.06, 0.02, 0.014), WOOD_DARK, 0.003, s * 0.35, (0, s * 0.25))
            ball(g, head + V((s * 0.03, -0.135, -0.03)), 0.042, IVORY)
        ball(g, head + V((0, -0.165, -0.005)), 0.018, ROSE)


# --- the left wall ---------------------------------------------------------

def greens(b, rng):
    """Fruit and vegetables on two steps under a striped awning."""
    with b.at((-W, -0.15, 0), RIGHT):
        awning(b, (0, -0.12, 3.55), 4.7, 0.95, 0.42, ((0.45, 0.66, 0.44), (0.97, 0.94, 0.86)))
        b.box("planks", (0, -0.42, 0.42), (4.5, 0.62, 0.84), 0.03)
        b.box("timber", (0, -0.42, 0.87), (4.62, 0.72, 0.08), 0.02)
        b.box("planks", (0, -1.08, 0.20), (4.5, 0.74, 0.40), 0.03)
        b.box("timber", (0, -1.08, 0.43), (4.62, 0.84, 0.08), 0.02)
        for i, (colors, r, tall) in enumerate((([RED, (0.92, 0.40, 0.26)], 0.105, 1), ([YELLOW], 0.10, 1.25), ([GREEN], 0.115, 1), ([PLUM], 0.095, 1.1))):
            bin_of(b, (-1.66 + i * 1.11, -0.42, 0.98), colors, rng, r, tall, 1.0)
        bin_of(b, (-1.66, -1.10, 0.54), [ORANGE], rng, 0.11, 1, 1.0)
        for i, fill in enumerate(("cabbage", "carrot", "potato")):
            with b.at((-0.55 + i * 1.11, -1.10, 0.47)):
                g = b.g("paint")
                for s in (-1, 1):
                    box(g, (0, s * 0.33, 0.13), (1.0, 0.05, 0.26), WOOD_PALE, 0.012)
                    box(g, (s * 0.5, 0, 0.13), (0.05, 0.70, 0.26), WOOD_PALE, 0.012)
                box(g, (0, 0, 0.04), (0.98, 0.64, 0.08), WOOD_DARK, 0.01)
                if fill == "cabbage":
                    for k in range(6):
                        lathe(g, ((k % 3 - 1) * 0.30, (k // 3 - 0.5) * 0.30, 0.10), [(0.08, 0), (0.17, 0.10), (0.15, 0.20), (0.07, 0.27), (0, 0.25)], (GREEN, (0.62, 0.78, 0.45), (0.58, 0.38, 0.58))[k % 3 if k != 4 else 0], 9, 0.6, 0.12, 0.07, k)
                elif fill == "carrot":
                    for k in range(9):
                        cx = (k - 4) * 0.105
                        g.paint = ORANGE
                        tube(g, [(cx, 0.12, 0.24 + 0.03 * (k % 2)), (cx, -0.05, 0.25), (cx + 0.01, -0.27, 0.20)], [0.055, 0.045, 0.012], 7, (1, 1, 0.95))
                        for s in (-1, 0, 1):
                            g.paint = LEAF if s else LEAF_LIGHT
                            tube(g, [(cx, 0.12, 0.25), (cx + s * 0.05, 0.30, 0.31 + 0.03 * (s == 0))], [0.012, 0.028], 4, (0.9, 1))
                else:
                    for k in range(12):
                        ball(g, ((k % 4 - 1.5) * 0.235, (k // 4 - 1) * 0.20, 0.17 + rng.uniform(0, 0.05)), 0.115, blend((0.76, 0.58, 0.36), WOOD, rng.uniform(0, 0.4)), 0.85)
        for i, x in enumerate((-1.7, -1.35, 0.6, 1.0, 1.4)):       # onions and garlic in strings
            for k in range(5):
                ball(b.g("paint"), (x + (0.05 if k % 2 else -0.05), -0.14, 2.42 - k * 0.12), 0.085, ((0.90, 0.66, 0.40), (0.96, 0.92, 0.84), RED, (0.90, 0.66, 0.40), (0.96, 0.92, 0.84))[i], 1.1, True)
            g = b.g("paint")
            g.paint = ROPE
            tube(g, [(x, -0.10, 2.66), (x, -0.14, 1.95)], [0.014] * 2, 4, (1, 1))
        b.box("timber", (0, -0.08, 2.64), (4.3, 0.12, 0.10), 0.02)


def curtains(b, at, w, h):
    """Beside a window in the left wall."""
    with b.at(at, RIGHT):
        b.beam((-w / 2 - 0.45, -0.24, h / 2 + 0.24), (w / 2 + 0.45, -0.24, h / 2 + 0.24), 0.06)
        for s in (-1, 1):
            for i in range(4):
                b.box("paint", (s * (w / 2 + 0.02 + i * 0.10), -0.22 - 0.03 * (i % 2), -0.02), (0.11, 0.07, h + 0.46), 0.025, color=MOSS, shade=(1.0, 0.88)[i % 2])
            b.box("paint", (s * (w / 2 + 0.17), -0.24, -h * 0.18), (0.46, 0.13, 0.08), 0.02, color=CREAM)


def flour(b, rng):
    """Under the window at the back: sacks, and a mouse that found the cheese."""
    g = b.g("paint")
    for x, y, z, s in ((-7.45, 4.55, 0, 1.25), (-7.40, 3.70, 0, 1.2), (-6.75, 4.20, 0, 1.15), (-7.25, 2.95, 0, 1.05)):
        sack(g, (x, y, z), s, rng)
    for x, y, s, fill in ((-6.55, 3.35, 1.0, (0.95, 0.92, 0.84)), (-5.95, 3.85, 0.9, (0.93, 0.82, 0.52))):
        open_sack(g, (x, y, 0), s, fill)
    g.paint = WOOD_PALE         # a scoop in the flour
    tube(g, [(-6.50, 3.30, 0.74), (-6.28, 3.12, 0.98)], [0.03, 0.022], 6, (1, 1))
    for i in range(9):
        ball(g, (-5.80 + i * 0.05, 3.42 - i * 0.025 + rng.uniform(-0.07, 0.07), 0.01), 0.024, (0.93, 0.82, 0.52))
    with b.at((-5.35, 3.15, 0), -0.6):
        g = b.g("paint")
        lathe(g, (0, 0, 0), [(0.05, 0), (0.095, 0.05), (0.08, 0.13), (0, 0.17)], GREY, 9, 1.0)
        ball(g, (0, -0.08, 0.15), 0.062, GREY)
        ball(g, (0, -0.145, 0.14), 0.016, ROSE)
        for s in (-1, 1):
            ball(g, (s * 0.055, -0.05, 0.215), 0.04, (0.88, 0.62, 0.62))
            ball(g, (s * 0.028, -0.13, 0.17), 0.011, IRON)
        g.paint = (0.88, 0.62, 0.62)
        tube(g, [(0, 0.08, 0.03), (0.08, 0.20, 0.02), (0.02, 0.32, 0.02)], [0.014, 0.012, 0.006], 5, (1, 1, 1))
        box(g, (0, -0.22, 0.05), (0.16, 0.12, 0.10), YELLOW, 0.015, 0.3)


def front_left(b, rng):
    """By the other window: a stand with a cloak and hats, barrels, cheeses."""
    g = b.g("paint")
    x, y = -7.1, -3.35
    g.paint = WOOD_DARK
    for i in range(4):
        a = i * math.pi / 2 + 0.6
        tube(g, [(x, y, 0.20), (x + math.cos(a) * 0.34, y + math.sin(a) * 0.34, 0.03)], [0.04, 0.035], 6, (1, 1))
    lathe(g, (x, y, 0.1), [(0.05, 0), (0.045, 1.85), (0.07, 1.88), (0, 1.98)], WOOD_DARK, 8, 0.5)
    lathe(g, (x, y, 0.42), [(0.31, 0), (0.33, 0.04), (0.24, 0.65), (0.17, 1.0), (0.10, 1.12), (0.12, 1.20), (0.07, 1.22)], MOSS, 14, 0.7, 0.10, 0.07)
    lathe(g, (x, y, 1.50), [(0.13, 0), (0.15, 0.06), (0.12, 0.10)], ROSE, 10, 0.8)
    b.box("gold", (x + 0.09, y - 0.09, 1.55), (0.07, 0.07, 0.07), 0.02, 0.78)
    hat(b, (x, y, 1.93), 1.25, (0.62, 0.42, 0.25), YELLOW)
    barrel(g, None, rng, (-7.35, -4.45, 0))
    barrel(g, None, rng, (-7.35, -5.35, 0))
    for i in range(3):          # cheeses on one, apples in a basket on the other
        lathe(g, (-7.35, -4.45, 0.86 + i * 0.15), [(0.25 - i * 0.04, 0), (0.27 - i * 0.04, 0.07), (0.25 - i * 0.04, 0.15), (0, 0.15)], (YELLOW, (0.88, 0.44, 0.30), (0.96, 0.88, 0.62))[i], 14, 0.5)
    basket(b, (-7.35, -5.35, 0.86), 0.27, 0.26)
    g = b.g("paint")
    for i in range(6):
        ball(g, (-7.35 + math.cos(i * 1.25) * 0.14 * (i > 0), -5.35 + math.sin(i * 1.25) * 0.14 * (i > 0), 1.11 + 0.05 * (i == 0)), 0.095, GREEN if i % 2 else RED)
    crate(g, (-6.45, -5.15, 0), 0.62, 0.25, rng)
    coil(b, (-6.45, -5.15, 0.64), 0.19, 3)


# --- on the open sides -----------------------------------------------------

def pelt(b, z):
    """A wolf's, spread over the table with the tail hanging down in front."""
    g = b.g("paint")
    # along the back: y, height, half width, height of the spine
    rows = [(0.44, 0, 0.09, 0.07), (0.36, 0, 0.17, 0.07), (0.33, 0, 0.42, 0.06), (0.22, 0, 0.46, 0.06), (0.17, 0, 0.32, 0.06), (0.02, 0, 0.29, 0.06), (-0.16, 0, 0.32, 0.06),
            (-0.23, 0, 0.44, 0.06), (-0.36, 0, 0.47, 0.06), (-0.40, 0, 0.18, 0.06), (-0.48, 0, 0.06, 0.06), (-0.60, 0, 0.09, 0.06), (-0.66, -0.10, 0.10, 0.03), (-0.67, -0.27, 0.08, 0.03), (-0.67, -0.40, 0.0, 0.0)]
    for i, ((y0, z0, w0, h0), (y1, z1, w1, h1)) in enumerate(zip(rows, rows[1:])):
        out = V((0, z1 - z0, y0 - y1)).normalized()
        for s in (-1, 1):
            for (a, c, color) in ((0, 0.4, (0.33, 0.33, 0.39)), (0.4, 1, (0.45, 0.45, 0.51))):
                g.paint = color if i < len(rows) - 2 else IVORY
                def at(y, zz, w, h, t):
                    return V((s * w * t, y, z + zz)) + out * h * (1 - t * t)
                quad(g, [at(y0, z0, w0, h0, a), at(y0, z0, w0, h0, c), at(y1, z1, w1, h1, c), at(y1, z1, w1, h1, a)], out + V((s * 0.2, 0, 0)))
    ball(g, (0, 0.49, z + 0.07), 0.12, (0.50, 0.50, 0.56), 0.8)
    for s in (-1, 1):
        lathe(g, (s * 0.07, 0.49, z + 0.12), [(0.05, 0), (0, 0.11)], (0.36, 0.36, 0.42), 4, 0.2)


def bought(b, rng):
    """What adventurers sell her: slime in jars, wolf pelts, tusks, claws, mushrooms."""
    with b.at((5.75, -0.55, 0), RIGHT):         # the front looks into the room's right side
        for x in (-1.25, 1.25):
            for y in (-0.42, 0.42):
                b.box("timber", (x, y, 0.40), (0.13, 0.13, 0.80), 0.025)
        b.box("timber", (0, 0, 0.24), (2.5, 0.10, 0.10), 0.02)
        b.box("timber", (0, 0, 0.84), (2.9, 1.15, 0.10), 0.03)
        g = b.g("paint")
        box(g, (0, 0, 0.895), (0.95, 1.19, 0.02), MOSS, 0.005)
        for s in (-1, 1):       # the runner hangs over both edges
            box(g, (0, s * 0.592, 0.76), (0.95, 0.02, 0.28), MOSS, 0.005)
            box(g, (0, s * 0.604, 0.65), (0.95, 0.012, 0.05), CREAM, 0.003)
        top = 0.89
        for x, y, s, color in ((-1.18, 0.30, 1.25, (0.30, 0.75, 0.30)), (-0.80, 0.34, 1.05, (0.25, 0.55, 0.88)), (-1.12, -0.12, 1.0, (0.85, 0.40, 0.62)), (-0.74, -0.06, 1.15, (0.30, 0.75, 0.30))):
            jar(b, (x, y, top), s, color, CREAM)
        g = b.g("paint")
        lathe(g, (-0.95, -0.40, top), [(0.17, 0), (0.18, 0.05), (0.12, 0.12), (0, 0.14)], (0.42, 0.80, 0.42), 12, 1.0)      # one got out
        for s in (-1, 1):
            ball(g, (-0.95 + s * 0.05, -0.53, top + 0.085), 0.018, IRON)
        pelt(b, top + 0.025)
        for x, turn in ((0.68, 0.3), (0.84, 0.0), (1.00, -0.25)):       # tusks
            with b.at((x, 0.02, top), turn - math.pi / 2):
                gg = b.g("paint")
                gg.paint = IVORY
                tube(gg, [(-0.34, 0, 0.06), (-0.12, 0, 0.05), (0.10, 0, 0.09), (0.24, 0, 0.20)], [0.06, 0.05, 0.036, 0.008], 8, (0.82, 1, 1, 1))
        g = b.g("paint")
        for i, (x, y) in enumerate(((0.55, -0.36), (0.80, -0.42), (1.22, 0.36))):      # shells and mushrooms
            if i < 2:
                lathe(g, (x, y, top), [(0.11, 0), (0.12, 0.03), (0.08, 0.09), (0, 0.11)], (ORANGE, ROSE)[i], 10, 0.6, 0.16)
            else:
                basket(b, (x, y, top), 0.17, 0.16)
                g = b.g("paint")
                for k in range(4):
                    mx, my = x + math.cos(k * 1.57) * 0.075, y + math.sin(k * 1.57) * 0.075
                    lathe(g, (mx, my, top + 0.10), [(0.025, 0), (0.025, 0.09), (0.08, 0.09, RED), (0.05, 0.15, RED), (0, 0.17)], IVORY, 8, 0.8)
        parcel(b, (0.55, 0.05, 0.0), (0.75, 0.55, 0.42), (0.62, 0.45, 0.30), 0.1, IRON)
        basket(b, (-0.55, 0.05, 0), 0.32, 0.42)
        for i in range(3):      # rolled pelts in the basket
            bolt(b.g("paint"), (-0.62 + i * 0.09, 0.12, 0.32), (-0.72 + i * 0.17, -0.12, 0.66), 0.085, (GREY, (0.46, 0.40, 0.36), (0.68, 0.66, 0.64))[i])


def front_right(b, rng):
    """Low things in the open corner: pumpkins, a chest of odds and ends."""
    g = b.g("paint")
    crate(g, (7.2, -5.15, 0), 0.72, 0.08, rng)
    sack(g, (6.40, -5.35, 0), 1.05, rng)
    for i, (x, y, z, s) in enumerate(((7.2, -5.15, 0.73, 1.0), (7.35, -4.15, 0, 1.25), (6.75, -4.45, 0, 0.95))):
        lathe(g, (x, y, z), [(0.14 * s, 0), (0.24 * s, 0.10 * s), (0.24 * s, 0.22 * s), (0.14 * s, 0.32 * s), (0.03 * s, 0.30 * s), (0.03 * s, 0.40 * s, LEAF), (0, 0.40 * s)], ((0.93, 0.52, 0.20), (0.93, 0.55, 0.20), (0.90, 0.72, 0.30))[i], 12, 0.7, 0.12, 0.05, i)


if __name__ == "__main__":
    b, rng = Building(), random.Random(8)
    shell(b)
    window(b, (-W, 4.35, 2.55), RIGHT, 1.7, 1.7, panes=(3, 3))
    curtains(b, (-W, 4.35, 2.55), 1.7, 1.7)
    window(b, (-W, -4.35, 2.55), RIGHT, 1.7, 1.7, panes=(3, 3))
    curtains(b, (-W, -4.35, 2.55), 1.7, 1.7)
    for y in (4.35, -4.35):         # evening sky in the panes
        with b.at((-W, y, 2.55), RIGHT):
            g = b.g("glass")
            for i in range(8):
                z0, z1 = -0.85 + i * 0.2125, -0.6375 + i * 0.2125
                g.paint = blend((0.84, 0.62, 0.36), (0.50, 0.62, 0.68), i / 7)
                quad(g, [(-0.85, -0.06, z0), (0.85, -0.06, z0), (0.85, -0.06, z1), (-0.85, -0.06, z1)], (0, -1, 0))
    potions(b, rng); crockery(b, rng); behind(b); drapery(b, rng); hardware(b, rng)
    counter(b, rng)
    greens(b, rng); flour(b, rng); front_left(b, rng)
    bought(b, rng); front_right(b, rng)
    rug(b, (0, -0.9, 0), 4.6, 3.4, ((3, FERN), (1, CREAM), (1, RUST), (1, CREAM), (9, FERN), (1, CREAM), (1, RUST), (1, CREAM), (3, FERN)))
    diamonds(b, (0, -0.9, 0.034), 6, 0.72, 0.19, CREAM)
    diamonds(b, (0, -0.9, 0.037), 6, 0.72, 0.10, RUST)
    rug(b, (0, -5.28, 0), 2.9, 1.3, ((1, WOOD), (6, SACK), (1, WOOD)), False)
    for x in (-1.75, 1.75):         # lanterns on the posts beside Mira
        with b.at((x, D - 0.18, 3.05)):
            box(b.g("paint"), (0, -0.16, 0.58), (0.05, 0.36, 0.05), IRON, 0.01)
            lantern(b.g("paint"), b.g("glow"), (0, -0.30, 0), 0.75)
    b.export("inside_store")
