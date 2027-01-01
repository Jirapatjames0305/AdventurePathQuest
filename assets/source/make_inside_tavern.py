"""The inside of the inn of Ravenfall -> assets/buildings/inside_tavern.glb
  Blender --background --factory-startup --python assets/source/make_inside_tavern.py

A taproom of 20 x 14 m, open to the front and the right. Along the back wall (+Y): stairs up to the bedrooms in the
corner, the bar, a window seat and a stage; along the left wall: the hearth and a second window seat. Origin: middle of
the floor, its top at z = 0. Colours, lights, fire, what stands in the way: scripts/world/inside_tavern.gd.
Pieces: town_kit.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from town_kit import _Placed
from make_town import barrel, crate, sack

WOOD, WOOD_PALE = (0.49, 0.35, 0.24), (0.63, 0.48, 0.33)       # deeper than outside: the lamps are near
GREEN, RED, CREAM = (0.27, 0.44, 0.35), (0.45, 0.16, 0.17), (0.80, 0.78, 0.65)
FOAM, WAX = (0.92, 0.89, 0.82), (0.90, 0.85, 0.72)
BREAD, CHEESE, HAM = (0.84, 0.58, 0.30), (0.90, 0.72, 0.32), (0.54, 0.27, 0.21)
WINE, BLUE, COPPER, PEWTER, SOOT = (0.33, 0.13, 0.16), (0.27, 0.38, 0.46), (0.72, 0.40, 0.24), (0.62, 0.64, 0.68), (0.20, 0.16, 0.15)
BOTTLES = [(0.28, 0.50, 0.32), (0.55, 0.24, 0.20), (0.32, 0.46, 0.62), (0.78, 0.52, 0.22), (0.46, 0.30, 0.52)]
W, D, H, T = 10.0, 7.0, 4.5, 0.35      # half the floor, the height and the thickness of the walls
TABLES = [(-4.4, -0.9, 0.3), (-5.2, -4.7, 0.75), (4.4, 0.2, 0.5)]      # x, y, turn; the game's script knows them too
STOOL = 1.18


def moved(b, at, turn=0.0, scale=(1, 1, 1), tilt=0.0, axis="X"):
    """Like b.at, with a tilt and a scale."""
    return _Placed(b, Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, axis) @ Matrix.Diagonal((*scale, 1)))


def turned(b, at, profile, color=WHITE, seg=10, soft=0.6, part="paint", **more):
    lathe(b.g(part), at, profile, color, seg, soft, **more)


def ball(b, at, size, color, seg=9, rows=5):
    with moved(b, at, scale=size):
        turned(b, (0, 0, 0), [(math.sin(math.pi * i / rows), -math.cos(math.pi * i / rows)) for i in range(rows + 1)], color, seg, 0.9)


def pipe(b, pts, radii, color, seg=6, part="paint"):
    g = b.g(part)
    g.paint = color
    tube(g, pts, radii if isinstance(radii, list) else [radii] * len(pts), seg, [1] * len(pts))


# ---- the room ----

def floor(b):
    """Boards that lie darker along the walls and under the furniture."""
    spots = [(x, y, 1.0, 0.30) for x, y, _ in TABLES] + [(-8.1, -2.7, 0.9, 0.25), (6.6, -3.6, 1.5, 0.25), (5.4, -3.6, 1.2, 0.2), (7.8, -3.6, 1.2, 0.2), (-7.3, 4.1, 0.8, 0.3)]
    spots += [(x * 0.8, 3.1, 0.7, 0.28) for x in range(-4, 5)] + [(x, 4.1, 0.6, 0.25) for x in (6.5, 7.5, 8.5, 9.5)] + [(x, 5.2, 0.6, 0.3) for x in (-9.5, -8.5, -7.5, -6.5, -5.5)]
    def shade(x, y):
        s = 1 - 0.32 * math.exp(-(x + W) / 0.5) - 0.32 * math.exp(-(D - y) / 0.5)
        for sx, sy, r, k in spots:
            s *= 1 - k * math.exp(-((x - sx) ** 2 + (y - sy) ** 2) / (r * r))
        return max(0.45, s)
    g, n = b.g("planks"), 0.5
    for i in range(40):
        for j in range(28):
            x, y = -W + i * n, -D + j * n
            q = [(x, y), (x + n, y), (x + n, y + n), (x, y + n)]
            quad(g, [(*p, 0) for p in q], UP, [shade(*p) for p in q])
    # What the floor rests on, and a low sill on the open sides with a gap for the door.
    b.box("planks2", (-T / 2 + 0.05, T / 2 - 0.05, -0.33), (2 * W + T + 0.3, 2 * D + T + 0.3, 0.6), 0.06)
    b.box("timber", (W + 0.12, 0, 0.0), (0.24, 2 * D + 0.48, 0.24), 0.04)
    for s in (-1, 1):
        b.box("timber", (s * (W + 1.3) / 2, -D - 0.12, 0.0), (W - 1.3, 0.24, 0.24), 0.04)
    b.box("paint", (0, -D - 0.13, -0.03), (2.6, 0.3, 0.12), 0.03, color=STONE_DARK, shade=0.7)
    # A carpet from the door to the bar.
    for i, (w, l, c) in enumerate(((1.8, 6.4, BLUE), (1.62, 6.22, CREAM), (1.52, 6.12, BLUE))):
        b.box("paint", (0, -1.75, 0.004 + i * 0.004), (w, l, 0.016), 0.003, color=c)
    for s in (-1, 1):
        for i in range(12):
            b.box("paint", (-0.82 + i * 1.64 / 11, -1.75 + s * 3.26, 0.006), (0.05, 0.13, 0.012), 0.002, color=CREAM)


def walls(b):
    for length, at, facing, posts in ((2 * W + T, (-T / 2, D, 0), FRONT, (-9.8, -4.55, -3.75, 3.75, 6.1, 9.9)), (2 * D, (-W, 0, 0), RIGHT, (-6.9, -4.75, -0.65, 0.45, 5.0))):
        with b.at(at, facing):
            shift = T / 2 if facing == FRONT else 0
            b.box("wall", (0, T / 2, H / 2), (length, T, H), 0.01)
            b.box("timber", (0, T / 2 - 0.03, H + 0.03), (length + 0.04, T + 0.12, 0.14), 0.03)
            b.box("timber", (0, -0.03, H - 0.32), (length, 0.16, 0.2), 0.03)
            b.box("planks2", (0, -0.03, 0.56), (length, 0.08, 1.12), 0.01)
            b.box("timber", (0, -0.06, 1.15), (length, 0.16, 0.12), 0.03)
            b.box("timber", (0, -0.06, 0.1), (length, 0.14, 0.2), 0.03)
            for x in posts:
                b.box("timber", (x + shift, -0.06, H / 2), (0.24, 0.2, H), 0.04)
                for s in (-1, 1):
                    if abs(x + s) < length / 2:
                        b.beam((x + shift + s * 0.08, -0.05, H - 1.05), (x + shift + s * 0.62, -0.05, H - 0.42), 0.13)


def curtain(b, x, z, h, w, side):
    """Folds drawn to one side and tied at the height of a hand."""
    for i in range(5):
        x0, x1 = x + (i - 2) * w / 5, x - side * -0.09 + (i - 2) * w / 12
        pipe(b, [(x0, -0.2, z), (x0 * 0.6 + x1 * 0.4, -0.22, z - h * 0.3), (x1, -0.21, z - h * 0.62), (x * 0.3 + x0 * 0.7, -0.21, z - h)], [w * 0.13, w * 0.12, w * 0.07, w * 0.13], tuple(c * (1, 0.88)[i % 2] for c in RED))
    b.box("gold", (x + side * 0.09, -0.24, z - h * 0.62), (w * 0.5, 0.16, 0.07), 0.02)


def lead_window(b, x, z, w, h, seed):
    """Small panes with the evening behind them, a deep sill and curtains."""
    rng = random.Random(seed)
    nx, nz = round(w / 0.34), round(h / 0.36)
    for i in range(nx):
        for j in range(nz):
            g = b.g("glass")
            g.paint = rng.choice([(0.40, 0.56, 0.72), (0.45, 0.62, 0.75), (0.36, 0.52, 0.70), (0.52, 0.66, 0.74)])
            x0, z0 = x - w / 2 + i * w / nx, z - h / 2 + j * h / nz
            quad(g, [(x0, -0.03, z0), (x0 + w / nx, -0.03, z0), (x0 + w / nx, -0.03, z0 + h / nz), (x0, -0.03, z0 + h / nz)], (0, -1, 0), [0.75 + 0.2 * j / nz] * 4)
    for i in range(1, nx):
        b.box("timber", (x - w / 2 + i * w / nx, -0.05, z), (0.045, 0.06, h), 0.01)
    for j in range(1, nz):
        b.box("timber", (x, -0.05, z - h / 2 + j * h / nz), (w, 0.06, 0.045), 0.01)
    for s in (-1, 1):
        b.box("timber", (x + s * (w / 2 + 0.07), -0.08, z), (0.15, 0.2, h + 0.2), 0.03)
    b.box("timber", (x, -0.09, z + h / 2 + 0.07), (w + 0.4, 0.22, 0.16), 0.03)
    b.box("timber", (x, -0.16, z - h / 2 - 0.06), (w + 0.4, 0.38, 0.12), 0.03)
    pipe(b, [(x - w / 2 - 0.45, -0.2, z + h / 2 + 0.2), (x + w / 2 + 0.45, -0.2, z + h / 2 + 0.2)], 0.03, IRON)
    for s in (-1, 1):
        curtain(b, x + s * (w / 2 + 0.13), z + h / 2 + 0.18, h + 0.32, 0.5, s)


def window_seat(b, x, w, seed):
    """A chest to sit on under a window, with cushions."""
    b.box("planks", (x, -0.36, 0.24), (w, 0.6, 0.48), 0.03)
    b.box("timber", (x, -0.38, 0.5), (w + 0.1, 0.7, 0.08), 0.03)
    b.box("paint", (x, -0.38, 0.58), (w - 0.1, 0.56, 0.1), 0.04, color=GREEN)
    rng = random.Random(seed)
    for s, color in ((-1, RED), (1, CHEESE)):
        b.box("paint", (x + s * (w / 2 - 0.32), -0.22, 0.82), (0.46, 0.16, 0.44), 0.07, rng.uniform(-0.2, 0.2), (0.25, 0), color=color)


# ---- small things ----

def tankard(b, at, turn=0.0, s=0.3, full=True):
    with b.at(at, turn):
        turned(b, (0, 0, 0), [(0.33 * s, 0), (0.36 * s, 0.05 * s), (0.31 * s, 0.7 * s), (0.34 * s, 0.7 * s, IRON), (0.34 * s, 0.86 * s, IRON)] + ([] if full else [(0.24 * s, 0.86 * s), (0.2 * s, 0.6 * s, SOOT)]), WOOD_PALE, 9, 0.4, staves=0.1)
        if full:
            turned(b, (0, 0, 0.84 * s), [(0.34 * s, 0), (0.38 * s, 0.12 * s), (0.2 * s, 0.3 * s), (0, 0.32 * s)], FOAM, 7, 0.9)
        pipe(b, [(0.3 * s, 0, 0.7 * s), (0.56 * s, 0, 0.62 * s), (0.54 * s, 0, 0.28 * s), (0.3 * s, 0, 0.18 * s)], 0.05 * s, IRON, 4)


def bottle(b, at, h, color):
    turned(b, at, [(0.2 * h, 0), (0.21 * h, 0.05 * h), (0.21 * h, 0.5 * h), (0.07 * h, 0.72 * h), (0.065 * h, 0.9 * h), (0.09 * h, 0.9 * h, WOOD_PALE), (0.07 * h, h, WOOD_PALE), (0, h, WOOD_PALE)], color, 7, 0.6)


def plate(b, at, r=0.2, color=(0.80, 0.77, 0.70)):
    turned(b, at, [(r * 0.65, 0), (r, 0.03), (r * 0.92, 0.04), (r * 0.6, 0.018), (0, 0.018)], color, 11, 0.3)


def candle(b, at, h=0.14):
    x, y, z = at
    turned(b, at, [(0.07, 0), (0.1, 0.025), (0.04, 0.025), (0.04, 0.04)], IRON, 8, 0.4)
    turned(b, (x, y, z + 0.03), [(0.042, 0), (0.038, h), (0, h - 0.01)], WAX, 7, 0.6)
    turned(b, (x, y, z + h + 0.03), [(0.0, 0), (0.036, 0.04), (0.0, 0.14)], (1.0, 0.72, 0.28), 6, 0.8, "glass")


def loaf(b, at, turn=0.0, s=1.0):
    with b.at(at, turn):
        ball(b, (0, 0, 0.055 * s), (0.17 * s, 0.09 * s, 0.075 * s), BREAD, 9, 5)
        for i in (-1, 0, 1):
            b.box("paint", (i * 0.075 * s, 0, 0.12 * s), (0.022 * s, 0.1 * s, 0.025 * s), 0.008, 0.4, color=CREAM)


def cheese(b, at, turn=0.0):
    with b.at(at, turn):
        g = b.g("paint")
        g.paint = CHEESE
        ring = [V((math.cos(a) * 0.2, math.sin(a) * 0.2, 0)) for a in (0.9 + i * (math.tau - 0.9) / 11 for i in range(12))]
        up = UP * 0.13
        for p, q in zip(ring, ring[1:]):
            quad(g, [p, q, q + up, p + up], p + q, (0.8, 0.8, 0.95, 0.95))
            g.tri((up, p + up, q + up), [UP] * 3, (1, 1, 1), 0, UP)
        for p in (ring[0], ring[-1]):
            quad(g, [(0, 0, 0), p, p + up, up], (1, 0.45, 0), (0.9, 0.9, 1, 1))


def ham(b, at, turn=0.0, s=1.0):
    """Hangs by its bone from `at`."""
    with moved(b, at, turn, (s, s * 0.8, s)):
        pipe(b, [(0, 0, 0), (0, 0, -0.16)], 0.012, SACK_ROPE, 4)
        turned(b, (0, 0, -0.72), [(0, 0), (0.13, 0.04), (0.185, 0.16), (0.16, 0.32), (0.07, 0.47), (0.04, 0.5, CREAM), (0.055, 0.58, CREAM), (0, 0.6, CREAM)], HAM, 9, 0.8)


SACK_ROPE = (0.74, 0.62, 0.42)


def braid(b, at, color, n=7, r=0.062):
    """Garlic or onions on a string."""
    x, y, z = at
    pipe(b, [(x, y, z), (x, y, z - 0.12 - n * 0.045)], 0.02, SACK_ROPE, 4)
    for i in range(n):
        a = i * 2.4
        ball(b, (x + math.cos(a) * 0.055, y + math.sin(a) * 0.05, z - 0.16 - i * 0.05), (r, r, r * 1.05), color, 6, 4)


def pan(b, at, r):
    """A copper pan flat against what is behind it."""
    x, y, z = at
    with moved(b, (x, y, z - 0.3 - r), 0, tilt=math.pi / 2):
        turned(b, (0, 0, 0), [(0, 0), (r * 0.85, 0), (r, 0.09), (r * 0.94, 0.09), (r * 0.8, 0.02), (0, 0.02)], COPPER, 11, 0.4)
    b.box("paint", (x, y - 0.03, z - 0.17), (0.045, 0.03, 0.34), 0.01, color=IRON)


def lamp(b, at, size=0.85):
    x, y, z = at
    lantern(b.g("paint"), b.g("glow"), (x, y, z - 0.74 * size), size)


def cask(b, at, s, tap=True):
    """A barrel on its side with its head to the front."""
    with moved(b, at, 0, (s, s, s), math.pi / 2):
        barrel(b.g("paint"), None, None, (0, 0, -0.45))
    if tap:
        x, y, z = at
        b.box("gold", (x, y - 0.5 * s, z - 0.12 * s), (0.055, 0.18, 0.055), 0.015)
        b.box("gold", (x, y - 0.52 * s, z - 0.05 * s), (0.13, 0.04, 0.045), 0.012)
        b.box("gold", (x, y - 0.55 * s, z - 0.17 * s), (0.045, 0.045, 0.08), 0.012)


def stool(b, x, y, h=0.5, turn=0.0):
    for k in range(3):
        q = turn + k * math.tau / 3
        b.beam((x + math.cos(q) * 0.21, y + math.sin(q) * 0.21, 0), (x + math.cos(q) * 0.11, y + math.sin(q) * 0.11, h), 0.07)
    if h > 0.6:
        turned(b, (x, y, h * 0.35), [(0.17, 0), (0.2, 0.02), (0.17, 0.05)], WOOD_DARK, 9, 0.3)
    turned(b, (x, y, h - 0.02), [(0.23, 0), (0.26, 0.04), (0.25, 0.09), (0.2, 0.1), (0, 0.085)], WOOD, 11, 0.3)


# ---- the furniture ----

def table(b, x, y, turn, what):
    turned(b, (x, y, 0), [(0.38, 0), (0.36, 0.08), (0.13, 0.17), (0.10, 0.45), (0.17, 0.7), (0.32, 0.76)], WOOD_DARK, 10, 0.5)
    turned(b, (x, y, 0.75), [(0.80, 0), (0.83, 0.04), (0.80, 0.10), (0.72, 0.10, WOOD_PALE), (0, 0.10, WOOD_PALE)], WOOD, 20, 0.3)
    for i in range(4):
        a = turn + i * math.pi / 2
        stool(b, x + math.cos(a) * STOOL, y + math.sin(a) * STOOL, 0.5, a)
    with b.at((x, y, 0.85), turn):
        candle(b, (0.02, 0.05, 0), 0.17)
        if what == "supper":        # two bowls of stew, bread between them
            for s in (-1, 1):
                turned(b, (s * 0.46, -0.06 * s, 0), [(0.08, 0), (0.17, 0.08), (0.145, 0.08), (0.12, 0.06, (0.72, 0.40, 0.20)), (0, 0.065, (0.80, 0.48, 0.24))], WOOD_DARK, 10, 0.4)
                tankard(b, (s * 0.36, 0.38 * s, 0), s * 0.8)
            plate(b, (0.1, -0.42, 0))
            loaf(b, (0.1, -0.42, 0.02), 0.5)
        elif what == "cards":       # a hand left face down, a heap of coins
            for k, (px, py) in enumerate(((0.5, 0), (0, -0.52), (-0.5, 0.05))):
                for c in range(3):
                    b.box("paint", (px + (c - 1) * 0.05, py + c * 0.02, 0.006 + c * 0.004), (0.1, 0.15, 0.008), 0.002, k * 1.4 + (c - 1) * 0.3, color=(CREAM, GREEN)[k % 2])
            for c in range(9):
                turned(b, (0.22 + (c * 7 % 5) * 0.035, -0.24 + (c * 3 % 4) * 0.035, 0.012 * (c % 3)), [(0.035, 0), (0.035, 0.012), (0, 0.012)], WHITE, 7, 0.2, "gold")
            tankard(b, (-0.35, -0.38, 0), 2.0)
            tankard(b, (0.4, 0.4, 0), 0.4)
            tankard(b, (-0.2, 0.55, 0), 1.2, full=False)
        else:                       # cheese, with a mouse at it
            plate(b, (-0.36, -0.2, 0), 0.26, WOOD_DARK)
            cheese(b, (-0.36, -0.2, 0.02), -1.2)
            ball(b, (-0.08, -0.42, 0.045), (0.07, 0.045, 0.045), (0.66, 0.62, 0.60), 8, 5)
            ball(b, (-0.145, -0.39, 0.06), (0.035, 0.03, 0.03), (0.66, 0.62, 0.60), 7, 4)
            for s in (-1, 1):
                ball(b, (-0.13, -0.39 + s * 0.028, 0.095), (0.012, 0.022, 0.022), PETALS[4], 6, 4)
            pipe(b, [(-0.02, -0.43, 0.02), (0.08, -0.48, 0.012), (0.14, -0.43, 0.012)], 0.008, PETALS[4], 4)
            bottle(b, (0.35, 0.3, 0), 0.38, BOTTLES[1])
            tankard(b, (0.42, -0.22, 0), 0.3)
            tankard(b, (-0.2, 0.45, 0), 2.3)


def long_table(b, x, y):
    with b.at((x, y, 0)):
        for i in range(4):
            b.box("paint", (0, -0.36 + i * 0.24, 0.8), (3.2, 0.232, 0.09), 0.02, color=WOOD_PALE, shade=(0.95, 1.03, 0.92, 1)[i])
        for s in (-1, 1):
            b.box("timber", (s * 1.15, 0, 0.71), (0.14, 0.86, 0.1), 0.03)
            for q in (-1, 1):
                b.beam((s * 1.15, q * 0.36, 0), (s * 1.15, -q * 0.2, 0.7), 0.11)
            b.box("paint", (0, s * 0.86, 0.47), (2.9, 0.34, 0.08), 0.025, color=WOOD)
            for q in (-1, 1):
                b.box("paint", (q * 1.1, s * 0.86, 0.22), (0.1, 0.28, 0.43), 0.025, color=WOOD_DARK)
        b.box("timber", (0, 0, 0.32), (2.3, 0.1, 0.12), 0.02)
        b.box("paint", (0, 0, 0.85), (1.9, 0.4, 0.014), 0.004, color=RED)      # a runner
        for s in (-1, 1):
            b.box("paint", (s * 0.86, 0, 0.855), (0.07, 0.4, 0.014), 0.003, color=CREAM)
        z = 0.86
        for x in (-0.62, 0.62):
            candle(b, (x, 0, z), 0.19)
        plate(b, (0, 0, z), 0.3, PEWTER)        # a roast
        ball(b, (0, 0, z + 0.11), (0.2, 0.15, 0.11), (0.76, 0.44, 0.20), 10, 6)
        for s in (-1, 1):
            ball(b, (0.15, s * 0.11, z + 0.09), (0.1, 0.05, 0.055), (0.70, 0.38, 0.17), 7, 5)
            ball(b, (0.26, s * 0.12, z + 0.1), (0.035, 0.02, 0.02), CREAM, 6, 4)
        for i in range(5):
            ball(b, (math.cos(i * 1.3 + 2) * 0.24, math.sin(i * 1.3 + 2) * 0.2, z + 0.05), (0.04, 0.04, 0.04), (LEAF_LIGHT, PETALS[0])[i % 2], 6, 4)
        for px, py in ((-1.1, -0.28), (-0.35, -0.32), (1.05, 0.28), (0.4, 0.33), (-0.9, 0.3)):
            plate(b, (px, py, 0.846), 0.15)
        loaf(b, (1.05, 0.28, 0.86), 0.3, 0.8)
        loaf(b, (-0.98, 0.02, 0.862), 1.2)
        for i, (px, py) in enumerate(((-0.7, -0.33), (0.05, -0.34), (1.35, 0.05), (0.75, 0.32), (-1.3, 0.22))):
            tankard(b, (px, py, 0.846), i * 1.3)


def bar(b):
    """Tilda stands at y = 4.4; the bar runs round her to the wall."""
    top, y = 0.92, 3.45
    b.box("planks2", (0, y, top / 2), (6.9, 0.56, top), 0.02)
    for x in (-3.38, -2.03, -0.68, 0.68, 2.03, 3.38):
        b.box("timber", (x, y - 0.29, top / 2), (0.17, 0.12, top), 0.03)
    for z in (0.1, 0.84):
        b.box("timber", (0, y - 0.29, z), (6.95, 0.1, 0.16), 0.03)
    for i in range(5):      # green panels
        b.box("paint", (-2.7 + i * 1.35, y - 0.285, 0.47), (0.94, 0.05, 0.42), 0.02, color=GREEN)
    b.box("paint", (0, y, 0.98), (7.2, 0.84, 0.12), 0.04, color=WOOD)
    b.box("paint", (0, y, 1.041), (7.0, 0.66, 0.012), 0.004, color=WOOD_PALE)
    for x in (-3.0, -1.0, 1.0, 3.0):        # a rail for the feet
        b.box("gold", (x, y - 0.42, 0.2), (0.06, 0.2, 0.06), 0.015)
    pipe(b, [(-3.4, y - 0.52, 0.2), (3.4, y - 0.52, 0.2)], 0.035, WHITE, 6, "gold")
    for s in (-1, 1):       # the ends, each with a half door behind it
        b.box("planks2", (s * 3.28, 4.45, top / 2), (0.44, 1.5, top), 0.02)
        b.box("paint", (s * 3.28, 4.5, 0.98), (0.64, 1.66, 0.12), 0.04, color=WOOD)
        b.box("planks2", (s * 3.3, 5.95, 0.55), (0.09, 1.1, 0.7), 0.02)
        b.box("timber", (s * 3.3, 5.95, 0.92), (0.14, 1.14, 0.09), 0.02)
        b.box("timber", (s * 3.3, 5.36, 0.5), (0.18, 0.12, 1.0), 0.03)
    z = 1.047
    for i, x in enumerate((-2.9, -2.62, -2.35)):
        tankard(b, (x, y + 0.02 + 0.1 * (i % 2), z), i * 0.9 + 0.4, 0.32)
    candle(b, (-1.75, y + 0.18, z), 0.2)
    plate(b, (-1.2, y - 0.08, z), 0.25, WOOD_DARK)
    loaf(b, (-1.27, y - 0.1, z + 0.02), 0.4)
    loaf(b, (-1.1, y - 0.02, z + 0.02), 1.3, 0.9)
    b.box("paint", (2.15, y + 0.08, z + 0.025), (0.44, 0.34, 0.05), 0.015, 0.15, color=WOOD_DARK)     # the guest book and a bell
    for s in (-1, 1):
        b.box("paint", (2.15 + s * 0.1, y + 0.08 + s * 0.015, z + 0.06), (0.195, 0.28, 0.03), 0.01, 0.15, color=CREAM)
    pipe(b, [(2.42, y + 0.16, z), (2.52, y + 0.22, z + 0.3)], [0.008, 0.035], FOAM, 4)
    turned(b, (1.72, y - 0.05, z), [(0.1, 0), (0.09, 0.03), (0.06, 0.09), (0.0, 0.11), (0.018, 0.115), (0.018, 0.14), (0, 0.15)], WHITE, 10, 0.7, "gold")
    turned(b, (3.0, y, z), [(0.12, 0), (0.17, 0.12), (0.15, 0.26), (0.1, 0.32), (0.13, 0.36), (0.1, 0.36), (0.08, 0.3, SOIL), (0, 0.3, SOIL)], (0.36, 0.52, 0.66), 11, 0.6)
    plants(b.g("paint"), (3.0, y, z + 0.32), 0.24, random.Random(4), 11, PETALS[:3], (0.13, 0.13))
    for x in (-2.85, -1.95, 1.95, 2.85):
        stool(b, x, 2.42, 0.72, x)


def bar_shelves(b):
    with b.at((0, D, 0)):
        b.box("planks", (0, -0.36, 0.46), (6.3, 0.6, 0.92), 0.02)
        for x in (-3.1, -1.55, 0, 1.55, 3.1):
            b.box("timber", (x, -0.67, 0.46), (0.13, 0.08, 0.92), 0.02)
        for x in (-2.35, -0.78, 0.78, 2.35):
            for s in (-1, 1):
                b.box("paint", (x + s * 0.33, -0.68, 0.46), (0.6, 0.05, 0.68), 0.02, color=GREEN, shade=(0.9, 1)[s > 0])
                turned(b, (x + s * 0.09, -0.73, 0.5), [(0, -0.03), (0.03, 0), (0, 0.03)], WHITE, 6, 0.6, "gold")
        b.box("timber", (0, -0.38, 0.96), (6.5, 0.74, 0.09), 0.03)
        for x in (-2.55, -1.75, -0.95):       # casks on a cradle
            cask(b, (x, -0.42, 1.38), 0.82)
        for y in (-0.2, -0.62):
            b.box("timber", (-1.75, y, 1.05), (2.5, 0.1, 0.12), 0.02)
        for i, x in enumerate((0.0, 0.36, 0.72)):    # plates on edge
            with moved(b, (x, -0.12, 1.24), 0, tilt=math.pi / 2 - 0.2):
                turned(b, (0, 0, 0), [(0.15, 0), (0.23, 0.02), (0.21, 0.03), (0.13, 0.015), (0, 0.015)], (CREAM, (0.55, 0.66, 0.78), CREAM)[i], 12, 0.3)
        for i in range(3):
            tankard(b, (1.35 + i * 0.32, -0.4, 1.0), 0.5, 0.3, False)
        turned(b, (2.65, -0.4, 1.0), [(0.16, 0), (0.24, 0.12), (0.22, 0.28), (0.12, 0.36), (0.15, 0.42), (0.11, 0.42), (0, 0.38, SOOT)], CLAY, 11, 0.6)
        z = 2.15
        b.box("timber", (0, -0.22, z), (6.6, 0.42, 0.08), 0.02)
        for x in (-3.0, -1.0, 1.0, 3.0):
            b.beam((x, -0.05, z - 0.3), (x, -0.36, z - 0.04), 0.07)
        rng, x = random.Random(2), -3.1
        while x < 3.1:      # bottles in families, mugs and jars between
            kind = rng.choice(("bottles", "bottles", "mugs", "jar"))
            if kind == "jar":
                color = rng.choice([CLAY, CREAM, (0.36, 0.52, 0.66)])
                turned(b, (x + 0.12, -0.24, z + 0.04), [(0.1, 0), (0.15, 0.1), (0.13, 0.24), (0.09, 0.27), (0.11, 0.28, WOOD_DARK), (0.1, 0.33, WOOD_DARK), (0, 0.33, WOOD_DARK)], color, 9, 0.6)
                x += 0.42
                continue
            color = rng.choice(BOTTLES)
            for i in range(rng.randint(2, 4)):
                if x > 3.1:
                    break
                if kind == "mugs":
                    tankard(b, (x + 0.06, -0.24, z + 0.04), 0.4, 0.26, False)
                    x += 0.27
                else:
                    bottle(b, (x, -0.24, z + 0.04), rng.uniform(0.34, 0.42), color)
                    x += 0.2
            x += 0.12
        # The beam above, with what the kitchen needs.
        b.beam((-3.75, -0.62, 4.06), (3.75, -0.62, 4.06), 0.17)
        for x in (-3.75, 3.75):
            b.box("timber", (x, -0.36, 4.06), (0.17, 0.7, 0.17), 0.03)
        z = 3.98
        for x, s in ((-3.1, 1), (-2.65, 0.85), (2.3, 1.0), (2.75, 0.85)):
            ham(b, (x, -0.62, z), x, s)
        braid(b, (-1.95, -0.62, z), FOAM)
        braid(b, (-1.65, -0.62, z), (0.80, 0.50, 0.28), 6, 0.07)
        braid(b, (1.75, -0.62, z), FOAM, 8)
        for x in (-0.9, 1.0):
            lamp(b, (x, -0.62, z), 0.8)
        for x, r in ((-0.35, 0.19), (0.05, 0.16), (0.42, 0.13)):
            pan(b, (x, -0.62, z), r)
        # Keys of the bedrooms, between the stairs and the bar.
        b.box("paint", (-4.15, -0.05, 2.0), (0.62, 0.08, 0.8), 0.02, color=GREEN)
        for z in (1.6, 2.4):
            b.box("timber", (-4.15, -0.08, z), (0.7, 0.1, 0.07), 0.02)
        for i in range(6):
            if i == 4:      # one room is taken
                continue
            x, z = -4.35 + (i % 3) * 0.2, 2.24 - (i // 3) * 0.36
            b.box("gold", (x, -0.13, z), (0.07, 0.03, 0.07), 0.015)
            b.box("gold", (x, -0.13, z - 0.1), (0.022, 0.025, 0.15), 0.005)
            b.box("gold", (x + 0.022, -0.13, z - 0.15), (0.045, 0.025, 0.03), 0.005)


def upstairs(b):
    """Ten steps up to a landing in the corner, a door to the bedrooms, casks below."""
    n, rise, run, x0, front = 10, 0.22, 0.34, -4.85, 5.4
    depth, y = D - front, (D + front) / 2
    high = n * rise
    for i in range(n):
        h, x = rise * (i + 1), x0 - run * (i + 0.5)
        if i < n - 1:
            b.box("planks2", (x, y, (h - 0.06) / 2), (run, depth - 0.08, h - 0.06), 0.005)
            b.box("paint", (x + 0.02, y, h - 0.03), (run + 0.06, depth + 0.04, 0.07), 0.02, color=WOOD, shade=(1, 0.94)[i % 2])
            b.box("paint", (x + 0.01, y, h + 0.012), (run + 0.02, 0.8, 0.025), 0.008, color=RED)       # a carpet
            b.box("paint", (x + run / 2 + 0.05, y, h - 0.1), (0.02, 0.8, 0.22), 0.004, color=RED, shade=0.8)
    left = x0 - run * (n - 1)
    b.box("planks", ((left - W) / 2, y, high - 0.07), (left + W, depth + 0.04, 0.14), 0.02)
    b.box("timber", ((left - W) / 2, front, high - 0.13), (left + W, 0.16, 0.24), 0.03)
    for x in (left - 0.08, -W + 0.12):
        b.box("timber", (x, front, high / 2 - 0.1), (0.18, 0.18, high - 0.2), 0.03)
    railing(b, (x0 - 0.1, front + 0.06, rise), (left, front + 0.06, high), 0.8, 0.34)
    railing(b, (left, front + 0.06, high), (-W + 0.15, front + 0.06, high), 0.8, 0.3)
    for x, z in ((x0 - 0.02, 0.0), (left, high)):
        b.box("timber", (x, front + 0.06, z + 0.55), (0.2, 0.2, 1.15), 0.04)
        turned(b, (x, front + 0.06, z + 1.12), [(0.05, 0), (0.11, 0.09), (0.0, 0.2)], WHITE, 9, 0.8, "gold")
    door(b, (-W, y, high), RIGHT, 0.92, 1.75, GREEN, steps=0)
    with b.at((0, D, 0)):       # pictures that climb with the steps
        picture(b, -5.55, 2.35, 0.55, 0.7, 1)
        picture(b, -6.75, 3.1, 0.7, 0.55, 2)
    # A cupboard under the steps.
    b.box("paint", (-7.3, front + 0.02, 0.62), (0.7, 0.06, 1.1), 0.02, color=GREEN)
    for s in (-1, 1):
        b.box("timber", (-7.3 + s * 0.4, front + 0.01, 0.62), (0.1, 0.1, 1.24), 0.02)
    b.box("timber", (-7.3, front + 0.01, 1.22), (0.94, 0.1, 0.1), 0.02)
    turned(b, (-7.06, front - 0.04, 0.62), [(0, -0.035), (0.035, 0), (0, 0.035)], WHITE, 6, 0.6, "gold")
    for x, z in ((-9.35, 0.46), (-8.6, 0.46), (-8.98, 1.1)):
        cask(b, (x, 6.0, z), 0.9, z < 1)
    for yy in (5.75, 6.25):
        b.box("timber", (-8.98, yy, 0.06), (1.6, 0.12, 0.12), 0.02)


def hearth(b):
    y0 = 2.2
    rng = random.Random(3)
    with b.at((-W, y0, 0), RIGHT):
        # Jambs of single stones, a sooty back, a heavy beam, and the breast that draws in to the cut.
        for s in (-1, 1):
            for i in range(4):
                b.box("paint", (s * 1.42, -0.55, 0.21 + i * 0.38), ((0.66, 0.56)[i % 2] + rng.uniform(0, 0.06), 1.1 + rng.uniform(0, 0.06), 0.375), 0.05, color=STONE_DARK, shade=rng.uniform(0.86, 1.05))
        b.box("paint", (0, -0.06, 0.8), (2.4, 0.12, 1.6), 0.01, color=SOOT)
        b.box("paint", (0, -0.55, 0.06), (2.3, 1.0, 0.1), 0.01, color=SOOT)
        b.box("timber", (0, -0.62, 1.72), (3.7, 1.34, 0.32), 0.06)
        g = b.g("stone")
        lo, hi = (1.55, 1.05, 1.88), (0.95, 0.7, H + 0.1)
        for s in (-1, 1):
            quad(g, [(s * lo[0], 0, lo[2]), (s * lo[0], -lo[1], lo[2]), (s * hi[0], -hi[1], hi[2]), (s * hi[0], 0, hi[2])], (s, 0, 0.2), (0.8, 0.85, 1, 1))
        quad(g, [(-lo[0], -lo[1], lo[2]), (lo[0], -lo[1], lo[2]), (hi[0], -hi[1], hi[2]), (-hi[0], -hi[1], hi[2])], (0, -1, 0.2), (0.85, 0.85, 1, 1))
        b.box("timber", (0, -0.3, H + 0.03), (2.0, 0.92, 0.14), 0.03)
        # The hearthstone.
        for i in range(4):
            b.box("paint", (-1.275 + i * 0.85, -1.5, 0.04), (0.83, 0.8, 0.1), 0.03, color=STONE_DARK, shade=(0.76, 0.84, 0.72, 0.8)[i])
        # Fire: logs, embers, tongues of flame.
        for x, y, turn in ((-0.05, -0.42, 0.12), (0.05, -0.72, -0.1), (0.0, -0.57, 0.5)):
            z = 0.2 if turn < 0.4 else 0.34
            d = V((math.cos(turn), math.sin(turn), 0)) * 0.55
            pipe(b, [V((x, y, z)) - d, V((x, y, z)) + d], 0.095, WOOD_DARK, 7)
        for i in range(12):
            a = i * 2.4
            r = 0.13 * math.sqrt(i)
            b.box("glass", (math.cos(a) * r * 1.3, -0.57 + math.sin(a) * r * 0.6, 0.13), (0.14, 0.12, 0.08), 0.03, a, color=((1.0, 0.42, 0.12), (0.85, 0.24, 0.08))[i % 2])
        for x, y, h, r in ((0, -0.55, 0.62, 0.2), (-0.3, -0.5, 0.45, 0.15), (0.3, -0.6, 0.48, 0.16), (0.14, -0.78, 0.32, 0.11), (-0.16, -0.76, 0.36, 0.12)):
            turned(b, (x, y, 0.2), [(r * 0.5, 0), (r, h * 0.25), (r * 0.6, h * 0.6), (0, h)], (1.0, 0.50, 0.14), 7, 0.9, "glass")
            turned(b, (x + 0.02, y - 0.08, 0.2), [(r * 0.4, 0), (r * 0.65, h * 0.2), (r * 0.3, h * 0.45), (0, h * 0.68)], (1.0, 0.84, 0.36), 6, 0.9, "glass")
        # The cauldron on its chain.
        pipe(b, [(0, -0.62, 1.58), (0, -0.62, 1.26)], 0.022, IRON, 4)
        pipe(b, [(-0.29, -0.62, 1.0), (-0.2, -0.62, 1.2), (0, -0.62, 1.27), (0.2, -0.62, 1.2), (0.29, -0.62, 1.0)], 0.018, IRON, 4)
        turned(b, (0, -0.62, 0.62), [(0.0, 0), (0.18, 0.03), (0.32, 0.17), (0.29, 0.34), (0.33, 0.4), (0.28, 0.4), (0.26, 0.35, (0.80, 0.50, 0.24)), (0, 0.36, (0.86, 0.58, 0.28))], (0.30, 0.31, 0.35), 13, 0.7)
        # On the beam: candles, a jug, plates; above it the fish that did not get away.
        z = 1.88
        candle(b, (-1.45, -1.1, z), 0.2)
        candle(b, (-1.25, -1.12, z), 0.13)
        candle(b, (1.5, -1.1, z), 0.17)
        turned(b, (1.15, -1.14, z), [(0.08, 0), (0.12, 0.1), (0.07, 0.22), (0.09, 0.28), (0, 0.25)], (0.36, 0.52, 0.66), 9, 0.6)
        tankard(b, (0.8, -1.14, z), 2.6, 0.28, False)
        with moved(b, (0, -0.93, 2.85), 0, tilt=-0.13):
            b.box("planks", (0, 0, 0), (1.5, 0.09, 0.72), 0.06)
            with b.at((0, -0.08, 0)):
                fish = (0.42, 0.60, 0.66)
                ball(b, (0.02, 0, 0), (0.46, 0.09, 0.19), fish, 12, 7)
                ball(b, (0.06, -0.02, -0.05), (0.4, 0.085, 0.13), (0.90, 0.88, 0.78), 10, 6)
                g = b.g("paint")
                for pts in ([(-0.36, 0, 0), (-0.66, 0, 0.22), (-0.56, 0, 0)], [(-0.36, 0, 0), (-0.66, 0, -0.22), (-0.56, 0, 0)], [(0.2, 0, 0.14), (-0.2, 0, 0.13), (-0.12, 0, 0.32)]):
                    g.paint = (0.86, 0.46, 0.34)
                    g.tri([V(p) + V((0, -0.03, 0)) for p in pts], [V((0, -1, 0))] * 3, (1, 0.8, 1), 0, V((0, -1, 0)))
                ball(b, (0.34, -0.075, 0.05), (0.04, 0.03, 0.04), FOAM, 7, 4)
                ball(b, (0.345, -0.1, 0.05), (0.02, 0.016, 0.02), SOOT, 6, 4)
        # Firewood and irons beside it.
        for i in range(9):
            row, k = (0, i) if i < 4 else (1, i - 4) if i < 7 else (2, i - 7)
            x, zz = -2.75 + k * 0.23 + row * 0.115, 0.11 + row * 0.2
            pipe(b, [(x, -0.1, zz), (x, -0.72, zz)], 0.108, (WOOD_DARK, WOOD)[i % 2], 7)
            with moved(b, (x, -0.725, zz), 0, tilt=math.pi / 2):
                turned(b, (0, 0, 0), [(0.09, 0), (0.08, 0.012), (0, 0.012)], WOOD_PALE, 7, 0)
        for x in (1.92, 2.04):
            pipe(b, [(x, -0.5, 0.0), (x + 0.02, -0.14, 1.1)], 0.018, IRON, 4)
        # Boots left to dry.
        for s in (-1, 1):
            b.box("paint", (1.25 + s * 0.12, -1.38, 0.3), (0.17, 0.18, 0.42), 0.05, s * 0.12, color=WOOD_DARK)
            b.box("paint", (1.25 + s * 0.14, -1.5, 0.15), (0.17, 0.4, 0.14), 0.05, s * 0.12, color=WOOD_DARK)
    # A round rug, the chair for whoever comes in cold, and the cat.
    for i, (r, c) in enumerate(((1.35, WINE), (1.2, CREAM), (1.14, WINE), (0.62, CREAM), (0.56, WINE))):
        turned(b, (-6.75, 1.95, 0), [(r + 0.02, 0), (r, 0.012 + i * 0.004), (0, 0.012 + i * 0.004)], c, 26, 0)
    armchair(b, (-7.35, 4.15, 0), 0.5)
    cat(b, (-7.25, 1.55, 0.03), 0.5)


def armchair(b, at, turn):
    with b.at(at, turn):
        b.box("paint", (0, 0, 0.3), (0.95, 0.85, 0.28), 0.06, color=GREEN, shade=0.85)
        b.box("paint", (0, -0.06, 0.5), (0.68, 0.74, 0.18), 0.07, color=GREEN)
        b.box("paint", (0, 0.36, 0.78), (0.95, 0.24, 0.95), 0.1, tilt=(-0.12, 0), color=GREEN)
        for s in (-1, 1):
            b.box("paint", (s * 0.43, -0.03, 0.55), (0.22, 0.82, 0.32), 0.09, color=GREEN, shade=0.95)
            for y in (-0.34, 0.34):
                b.box("timber", (s * 0.38, y, 0.09), (0.1, 0.1, 0.18), 0.02)
        b.box("paint", (0.06, 0.17, 0.78), (0.42, 0.16, 0.4), 0.07, 0.1, (-0.3, 0), color=CHEESE)
        b.box("paint", (-0.43, -0.03, 0.72), (0.3, 0.5, 0.03), 0.01, color=RED)       # a blanket over the arm
        b.box("paint", (-0.57, -0.03, 0.55), (0.03, 0.5, 0.34), 0.01, color=RED, shade=0.9)


def cat(b, at, turn):
    fur, pale = (0.93, 0.58, 0.26), (0.99, 0.90, 0.76)
    with b.at(at, turn):
        ball(b, (0, 0, 0.14), (0.34, 0.27, 0.16), fur, 14, 8)
        for i in (-1, 0, 1):        # stripes
            ball(b, (i * 0.11, 0, 0.14), (0.022, 0.265 - 0.02 * abs(i), 0.166 - 0.01 * abs(i)), (0.76, 0.40, 0.16), 8, 6)
        ball(b, (-0.2, -0.17, 0.15), (0.155, 0.14, 0.125), fur, 12, 7)
        ball(b, (-0.22, -0.27, 0.115), (0.07, 0.055, 0.05), pale, 8, 5)
        ball(b, (-0.225, -0.325, 0.13), (0.016, 0.012, 0.012), PETALS[4], 6, 4)
        for s in (-1, 1):
            turned(b, (-0.2 + s * 0.085, -0.14, 0.235), [(0.055, 0), (0, 0.1)], fur, 4, 0.2)
            pipe(b, [(-0.21 + s * 0.095, -0.285, 0.165), (-0.21 + s * 0.065, -0.3, 0.152), (-0.21 + s * 0.035, -0.305, 0.165)], 0.008, SOOT, 4)
        pipe(b, [(0.3, 0.02, 0.07), (0.32, -0.18, 0.06), (0.16, -0.31, 0.06), (-0.03, -0.32, 0.06)], [0.055, 0.06, 0.055, 0.04], fur, 7)
        ball(b, (-0.04, -0.32, 0.06), (0.055, 0.042, 0.042), pale, 7, 5)


def stage(b):
    x0, y0, h = 6.3, 4.25, 0.24
    cx, cy = (x0 + W) / 2, (y0 + D) / 2
    b.box("planks", (cx, cy, h / 2), (W - x0, D - y0, h), 0.02)
    b.box("timber", (cx, y0, h - 0.06), (W - x0 + 0.1, 0.14, 0.14), 0.03)
    b.box("timber", (x0, cy, h - 0.06), (0.14, D - y0, 0.14), 0.03)
    b.box("timber", (W - 0.03, cy, h - 0.06), (0.12, D - y0, 0.14), 0.03)
    b.box("timber", (cx - 0.9, y0 - 0.24, 0.06), (1.1, 0.4, 0.13), 0.03)
    for i, (r, c) in enumerate(((0.95, GREEN), (0.82, CREAM), (0.76, GREEN))):
        turned(b, (cx, cy - 0.15, h), [(r, 0), (r, 0.012 + i * 0.004), (0, 0.012 + i * 0.004)], c, 22, 0)
    stool(b, cx, cy + 0.1, 0.5 + h, 0.4)
    # The lute leans on the stool.
    with moved(b, (cx - 0.12, cy - 0.33, h + 0.02), 0.35, (1.15, 1.15, 1.15), -0.3):
        ball(b, (0, 0.03, 0.25), (0.2, 0.12, 0.25), (0.78, 0.46, 0.22), 12, 8)
        with moved(b, (0, -0.02, 0.25), 0, tilt=math.pi / 2):
            with moved(b, (0, 0, 0), scale=(0.19, 0.24, 1)):
                turned(b, (0, 0, 0), [(1, 0), (1, 0.05), (0, 0.055)], (0.95, 0.74, 0.44), 16, 0)
            turned(b, (0, 0.06, 0.056), [(0.055, 0), (0, 0.004)], SOOT, 10, 0)
        b.box("paint", (0, -0.075, 0.66), (0.055, 0.04, 0.62), 0.01, color=WOOD_DARK)
        b.box("paint", (0, -0.03, 1.0), (0.09, 0.17, 0.05), 0.01, 0, (-0.5, 0), color=WOOD_DARK)
        b.box("paint", (0, -0.085, 0.12), (0.13, 0.02, 0.025), 0.005, color=WOOD_DARK)
        for i in range(3):
            b.box("paint", ((i - 1) * 0.014, -0.1, 0.55), (0.005, 0.005, 0.85), 0.001, color=FOAM)
    # A drum, and a stand with a sheet.
    dx, dy = cx + 1.05, cy + 0.35
    turned(b, (dx, dy, h), [(0.3, 0), (0.31, 0.07), (0.3, 0.07, RED), (0.3, 0.36, RED), (0.32, 0.36), (0.32, 0.43), (0.29, 0.44, CREAM), (0, 0.44, CREAM)], WOOD_PALE, 14, 0.4)
    for i in range(14):
        a, c = i * math.tau / 14, (i + 1) * math.tau / 14
        up, dn = (0.07, 0.36) if i % 2 else (0.36, 0.07)
        pipe(b, [(dx + math.cos(a) * 0.31, dy + math.sin(a) * 0.31, h + up), (dx + math.cos(c) * 0.31, dy + math.sin(c) * 0.31, h + dn)], 0.01, CREAM, 3)
    for s in (-1, 1):
        pipe(b, [(dx - 0.12, dy + s * 0.08, h + 0.46), (dx + 0.22, dy + s * 0.02 - 0.05, h + 0.47)], [0.014, 0.022], WOOD_DARK, 5)
    sx, sy = cx - 1.1, cy + 0.25
    pipe(b, [(sx, sy, h), (sx, sy, h + 0.9)], 0.025, WOOD_DARK, 5)
    turned(b, (sx, sy, h), [(0.2, 0), (0.17, 0.05), (0.03, 0.08)], WOOD_DARK, 8, 0.4)
    b.box("paint", (sx, sy - 0.04, h + 0.98), (0.46, 0.04, 0.36), 0.012, 0.5, (-0.4, 0), color=WOOD)
    b.box("paint", (sx + 0.01, sy - 0.07, h + 0.99), (0.36, 0.02, 0.28), 0.004, 0.5, (-0.4, 0), color=CREAM)
    with b.at((0, D, 0)):
        lead_window(b, cx, 2.35, 1.5, 1.5, 5)
        # Bunting from post to post.
        a, c = V((x0 - 0.15, -0.18, 3.95)), V((W - 0.15, -0.18, 3.95))
        pts = [a.lerp(c, i / 14) - UP * 0.4 * 4 * (i / 14) * (1 - i / 14) for i in range(15)]
        pipe(b, pts, 0.012, SACK_ROPE, 3)
        g = b.g("paint")
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            g.paint = (RED, CREAM, GREEN, CHEESE)[i % 4]
            g.tri((p.lerp(q, 0.08), p.lerp(q, 0.92), (p + q) / 2 - UP * 0.27 - V((0, 0.03, 0))), [V((0, -1, 0))] * 3, (1, 1, 0.85), 0, V((0, -1, 0)))


def picture(b, x, z, w, h, seed):
    """Hills under an evening sky."""
    b.box("timber", (x, -0.06, z), (w + 0.18, 0.1, h + 0.18), 0.03)
    b.box("paint", (x, -0.1, z), (w, 0.04, h), 0.005, color=((0.98, 0.80, 0.56), (0.62, 0.78, 0.86))[seed % 2])
    g = b.g("paint")
    out = V((0, -1, 0))
    for k, color in enumerate(((0.50, 0.62, 0.58), (0.40, 0.56, 0.34), (0.30, 0.44, 0.26))):
        g.paint = color
        y, n = -0.125 - k * 0.004, 8
        def top(i):
            return z - h / 2 + h * (0.55 - k * 0.17 + 0.1 * math.sin(i * 0.9 + k * 2 + seed))
        for i in range(n):
            xa, xb = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n
            quad(g, [(xa, y, z - h / 2), (xb, y, z - h / 2), (xb, y, top(i + 1)), (xa, y, top(i))], out)
    with moved(b, (x + w * 0.2, -0.122, z + h * 0.26), 0, tilt=math.pi / 2):
        turned(b, (0, 0, 0), [(h * 0.1, 0), (0, 0.002)], CHEESE, 10, 0)


def left_wall(b):
    """In front of the hearth: a window seat with a small table, a picture and pegs."""
    with b.at((-W, 0, 0), RIGHT):
        lead_window(b, -2.7, 2.35, 2.0, 1.5, 9)
        window_seat(b, -2.7, 2.9, 2)
        # Pegs: a cloak, a hat, a bag.
        b.box("timber", (-5.85, -0.08, 1.95), (1.5, 0.1, 0.14), 0.03)
        for i in range(4):
            b.box("gold", (-6.4 + i * 0.37, -0.17, 1.95), (0.05, 0.14, 0.05), 0.015)
        for i in range(5):
            pipe(b, [(-6.4 + (i - 2) * 0.03, -0.2, 1.95), (-6.4 + (i - 2) * 0.085, -0.22, 1.5), (-6.4 + (i - 2) * 0.115, -0.22, 0.85)], [0.04, 0.08, 0.1], tuple(c * (1, 0.86)[i % 2] for c in (0.32, 0.44, 0.62)))
        with moved(b, (-5.66, -0.2, 1.86), 0, tilt=math.pi / 2 - 0.25):
            turned(b, (0, 0, 0), [(0.3, 0), (0.3, 0.02), (0.16, 0.04), (0.15, 0.08, RED), (0.15, 0.12, RED), (0.13, 0.22), (0, 0.24)], (0.62, 0.48, 0.30), 13, 0.5)
        pipe(b, [(-5.29, -0.2, 1.97), (-5.2, -0.2, 1.5)], 0.015, WOOD_DARK, 4)
        b.box("paint", (-5.22, -0.22, 1.36), (0.32, 0.18, 0.34), 0.06, color=(0.62, 0.42, 0.26))
        picture(b, -5.85, 3.0, 1.0, 0.7, 0)
        lamp(b, (0.0, -0.42, 3.05), 0.8)
        b.beam((0.0, -0.1, 3.07), (0.0, -0.5, 3.07), 0.09)
    # The table at the window seat.
    x, y = -8.1, -2.7
    b.box("paint", (x, y, 0.8), (0.95, 1.7, 0.1), 0.035, color=WOOD_PALE)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box("timber", (x + sx * 0.36, y + sy * 0.7, 0.38), (0.12, 0.12, 0.76), 0.02)
    b.box("paint", (x, y, 0.853), (0.5, 1.72, 0.014), 0.003, color=GREEN)
    turned(b, (x, y, 0.86), [(0.07, 0), (0.12, 0.09), (0.07, 0.2), (0.09, 0.23), (0, 0.2)], (0.36, 0.52, 0.66), 10, 0.6)
    plants(b.g("paint"), (x, y, 1.05), 0.2, random.Random(8), 9, PETALS[:3], (0.11, 0.11))
    plate(b, (x + 0.05, y + 0.5, 0.86))
    loaf(b, (x + 0.05, y + 0.5, 0.88), 1.0, 0.8)
    tankard(b, (x + 0.2, y - 0.45, 0.86), 1.0)
    # Provisions in the corner by the door side.
    keep = random.Random(6)
    crate(b.g("paint"), (-9.2, -6.35, 0), 0.7, 0.08, keep)
    sack(b.g("paint"), (-8.35, -6.45, 0), 0.85, keep)
    for i in range(6):      # apples in the crate's lid
        ball(b, (-9.36 + (i % 3) * 0.16, -6.43 + (i // 3) * 0.16, 0.77), (0.075, 0.075, 0.07), (PETALS[0], LEAF_LIGHT)[i % 3 == 1], 7, 4)


b = Building()
floor(b)
walls(b)
upstairs(b)
bar(b)
bar_shelves(b)
hearth(b)
left_wall(b)
with b.at((0, D, 0)):
    lead_window(b, 4.92, 2.35, 1.0, 1.5, 7)
    window_seat(b, 4.92, 1.9, 5)
stage(b)
for (x, y, turn), what in zip(TABLES, ("supper", "cards", "cheese")):
    table(b, x, y, turn, what)
long_table(b, 6.6, -3.6)
b.export("inside_tavern")
