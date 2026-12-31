"""The inside of the magic shop of Ravenfall -> assets/buildings/inside_magic.glb
  Blender --background --factory-startup --python assets/source/make_inside_magic.py

A room of 14 x 12 m whose near sides are open. Along the far walls: crooked bookcases, a telescope, a map
of the stars and tall shelves of glowing potions; Elowen's counter before them; an alchemist's table and a
cauldron on the right, a corner for telling fortunes on the left. Books and candles that float are parts
with an origin of their own: the game lets them bob. Colours: scripts/world/inside_magic.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from make_town import SACK, crate, sack
from make_magic_shop import NIGHT, POTIONS, TEAL, VIOLET, blend, crystal, moon, mushroom, potion, stained, star, tipped

W, D, H = 7.0, 6.0, 4.3
BACKS = [(0.50, 0.26, 0.62), (0.16, 0.50, 0.50), (0.72, 0.27, 0.30), (0.27, 0.33, 0.62), (0.83, 0.62, 0.26), (0.34, 0.48, 0.30), (0.62, 0.42, 0.30)]
PAPER, WAX, BRASS = (0.95, 0.89, 0.74), (0.97, 0.92, 0.80), (0.86, 0.64, 0.26)
PLUM, PLUM_DARK, SEA = (0.44, 0.26, 0.58), (0.27, 0.17, 0.42), (0.13, 0.42, 0.45)
AMBER = (1.0, 0.72, 0.24)


def flat(at, turn=0.0):
    """What stands in XZ lies on the floor instead."""
    return Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-math.pi / 2, 4, "X")


def shape(b, part, draw, color, step, vol=""):
    """A star or moon in one colour, placed by the matrix `step`."""
    with tipped(b, step):
        g = b.g(part, vol)
        g.paint = color
        draw(g)


def turned(b, at, profile, color=WHITE, seg=10, part="paint", vol="", soft=0.7):
    lathe(b.g(part, vol), at, profile, color, seg, soft)


def ball(b, at, r, color, part="glass", vol="", seg=14, rows=8):
    pts = [(math.sin(math.pi * i / rows) * r, r - math.cos(math.pi * i / rows) * r, blend(color, (1, 1, 1), 0.3 * (i / rows) ** 2)) for i in range(rows + 1)]
    turned(b, at, pts, color, seg, part, vol, 1.0)


def pipe(b, pts, r, color, part="paint", vol="", seg=6):
    g = b.g(part, vol)
    g.paint = color
    tube(g, pts, [r] * len(pts), seg, [1] * len(pts))


def candle(b, at, h=0.22, vol="", dish=True):
    x, y, z = at
    if dish:
        turned(b, at, [(0.05, 0), (0.11, 0.015), (0.12, 0.04), (0, 0.03)], BRASS, 9, vol=vol)
    turned(b, at, [(0.05, 0.02), (0.052, h * 0.8), (0.046, h), (0.0, h - 0.01)], WAX, 8, vol=vol)
    turned(b, (x, y, z + h), [(0.012, 0.0), (0.034, 0.045), (0.022, 0.09), (0, 0.15)], WHITE, 6, "glow", vol)


def book(b, at, size, color, turn=0.0, vol=""):
    """Lies flat; size = width, depth, thickness."""
    w, d, h = size
    with b.at(at, turn):
        b.box("paint", (0.012, 0, h / 2), (w - 0.03, d - 0.03, h * 0.7), 0, vol=vol, color=PAPER)
        for z in (h * 0.08, h * 0.92):
            b.box("paint", (0, 0, z), (w, d, h * 0.16), 0, vol=vol, color=color)
        b.box("paint", (-w / 2, 0, h / 2), (0.03, d, h), 0.008, vol=vol, color=color, shade=0.9)


def open_book(b, at, turn=0.0, s=1.0, color=PLUM, vol="", tilt=0.0):
    """Two arched pages over a cover."""
    with tipped(b, Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Scale(s, 4)):
        g = b.g("paint", vol)
        for side in (-1, 1):
            rows = [(0.0, 0.05), (0.07, 0.10), (0.17, 0.10), (0.30, 0.06)]
            g = b.g("paint", vol)
            g.paint = PAPER
            for (x0, z0), (x1, z1) in zip(rows, rows[1:]):
                quad(g, [(side * x0, -0.2, z0), (side * x1, -0.2, z1), (side * x1, 0.2, z1), (side * x0, 0.2, z0)], (0, 0, 1), (0.82 + x0, 0.82 + x1, 0.82 + x1, 0.82 + x0))
                for y in (-0.2, 0.2):
                    quad(g, [(side * x0, y, 0.02), (side * x1, y, 0.02), (side * x1, y, z1), (side * x0, y, z0)], (0, y, 0), (0.75,) * 4)
            quad(g, [(side * 0.3, -0.2, 0.02), (side * 0.3, 0.2, 0.02), (side * 0.3, 0.2, 0.06), (side * 0.3, -0.2, 0.06)], (side, 0, 0), (0.8,) * 4)
            b.box("paint", (side * 0.165, 0, 0.01), (0.33, 0.45, 0.025), 0, vol=vol, color=color)
            b.box("paint", (side * 0.17, 0.03, 0.098), (0.11, 0.13, 0.008), 0, vol=vol, color=(SEA, VIOLET)[side > 0])
        b.box("paint", (0.02, -0.12, 0.07), (0.035, 0.32, 0.012), 0, vol=vol, color=(0.85, 0.27, 0.32))


def row_of_books(b, x0, x1, z, room, rng, depth=0.27, y=0.0):
    """Spines standing side by side from x0 to x1 on a shelf at z, `room` high; some lean, some lie."""
    x = x0
    while x < x1 - 0.07:
        if rng.random() < 0.13 and x1 - x > 0.42:       # a pile with a trinket on it
            top = z
            for k in range(rng.randint(2, 3)):
                h = rng.uniform(0.06, 0.085)
                book(b, (x + 0.19, y, top), (0.34, depth, h), rng.choice(BACKS), rng.uniform(-0.1, 0.1))
                top += h
            if rng.random() < 0.6:
                ball(b, (x + 0.19, y, top - 0.005), 0.075, rng.choice([TEAL, VIOLET, AMBER]), seg=8, rows=5)
            x += 0.42
            continue
        w, h = rng.uniform(0.07, 0.125), room * rng.uniform(0.66, 0.9)
        color = rng.choice(BACKS)
        lean = 0.16 if rng.random() < 0.10 and x + 0.22 < x1 else 0.0
        with tipped(b, Matrix.Translation((x + w / 2 + lean * h * 0.5, y + rng.uniform(-0.02, 0.02), z + h / 2)) @ Matrix.Rotation(lean, 4, "Y")):
            b.box("paint", (0, 0, 0), (w - 0.008, depth, h), 0.012, color=color, shade=rng.uniform(0.9, 1.08))
            if w > 0.085:
                b.box("paint", (0, -depth / 2, h * 0.28), (w - 0.02, 0.012, 0.035), 0, color=BRASS)
                b.box("paint", (0, -depth / 2, -h * 0.3), (w - 0.02, 0.012, 0.025), 0, color=BRASS)
        x += w + lean * h


# --- the room itself ---

def shell(b):
    b.box("planks", (0, 0, -0.06), (2 * W, 2 * D, 0.12), 0)
    # Its edge: a stone footing all round, a low sill on the open sides.
    b.box("stone2", (0, 0, -0.36), (2 * W + 0.66, 2 * D + 0.66, 0.5), 0.06)
    for side, (at, size) in enumerate((((W + 0.13, 0, 0.0), (0.26, 2 * D + 0.52, 0.24)), ((-4.32, -D - 0.13, 0.0), (5.36, 0.26, 0.24)), ((4.32, -D - 0.13, 0.0), (5.36, 0.26, 0.24)))):
        b.box("timber", at, size, 0.04)
    b.box("stone2", (0, -D - 0.36, -0.12), (3.3, 0.8, 0.22), 0.05)       # the threshold
    b.box("stone2", (0, -D - 0.72, -0.34), (3.7, 0.7, 0.3), 0.05)
    t = 0.3
    b.box("wall", (-t / 2, D + t / 2, H / 2), (2 * W + t, t, H), 0)
    b.box("wall", (-W - t / 2, 0, H / 2), (t, 2 * D, H), 0)
    b.box("timber", (-t / 2, D + t / 2, H + 0.09), (2 * W + t + 0.16, t + 0.2, 0.2), 0.04)
    b.box("timber", (-W - t / 2, -0.05, H + 0.09), (t + 0.2, 2 * D + 0.16, 0.2), 0.04)
    for facing, long, away in ((FRONT, W, D), (RIGHT, D, W)):
        with b.at((0, away, 0) if facing == FRONT else (-away, 0, 0), facing):
            b.box("planks2", (0, -0.03, 0.55), (2 * long, 0.06, 1.1), 0)
            b.box("timber", (0, -0.06, 1.12), (2 * long, 0.12, 0.1), 0.025)
            b.box("timber", (0, -0.06, 0.09), (2 * long, 0.12, 0.18), 0.025)
            b.box("timber", (0, -0.07, H - 0.1), (2 * long, 0.14, 0.2), 0.03)
            for i in range(5):
                x = -long + 0.11 + i * (2 * long - 0.22) / 4
                b.box("timber", (x, -0.06, H / 2), (0.24, 0.14, H), 0.03)
                if 0 < i < 4:       # stubs of the beams that carried the ceiling
                    b.box("timber", (x, -0.38, H - 0.12), (0.22, 0.76, 0.24), 0.04)
                    b.beam((x, -0.1, H - 0.85), (x, -0.55, H - 0.22), 0.13)


def rugs(b):
    x, y = 0.0, -0.95
    turned(b, (x, y, 0), [(2.15, 0, BRASS), (2.15, 0.016, BRASS), (2.05, 0.02, PLUM), (1.62, 0.02, BRASS), (1.55, 0.02, PLUM_DARK), (0, 0.02)], BRASS, 40, soft=0)
    gold = (0.95, 0.76, 0.34)
    shape(b, "paint", lambda g: moon(g, 0.82, 0.02), gold, flat((x - 0.1, y, 0.024), 0.5))
    shape(b, "paint", lambda g: star(g, 0.36, 0.02), gold, flat((x + 0.42, y + 0.2, 0.024), 0.2))
    for i in range(6):
        a = i * math.tau / 6 + 0.25
        shape(b, "paint", lambda g: star(g, 0.13, 0.02, 4), (0.55, 0.84, 0.80), flat((x + math.cos(a) * 1.25, y + math.sin(a) * 1.25, 0.024), a))
    for i in range(16):
        a = i * math.tau / 16
        shape(b, "paint", lambda g: star(g, 0.12 if i % 2 else 0.08, 0.02, 4), gold if i % 2 else (0.72, 0.52, 0.85), flat((x + math.cos(a) * 1.84, y + math.sin(a) * 1.84, 0.024), a - math.pi / 2))
    b.box("paint", (0, -5.1, 0.01), (3.0, 2.7, 0.022), 0, color=BRASS)       # doormat, round the light of the door
    b.box("paint", (0, -5.1, 0.014), (2.8, 2.5, 0.022), 0, color=SEA)
    for sx in (-1, 1):
        for sy in (-1, 1):
            shape(b, "paint", lambda g: star(g, 0.15, 0.02), gold, flat((sx * 1.17, -5.15 + sy * 1.0, 0.028)))


# --- the counter ---

def counter(b):
    with b.at((0, 2.6, 0)):
        b.box("planks2", (0, 0, 0.46), (4.3, 0.66, 0.92), 0.02)
        b.box("timber", (0, 0, 0.07), (4.42, 0.78, 0.14), 0.03)
        b.box("timber", (0, 0, 0.94), (4.6, 0.86, 0.12), 0.04)
        for x in (-2.12, -1.0, 1.0, 2.12):
            b.box("timber", (x, -0.33, 0.48), (0.16, 0.1, 0.84), 0.025)
        b.box("timber", (2.16, 0, 0.48), (0.1, 0.16, 0.84), 0.025)
        b.box("paint", (0, -0.34, 0.5), (1.8, 0.03, 0.68), 0.01, color=PLUM_DARK)
        shape(b, "gold", lambda g: moon(g, 0.25, 0.05), WHITE, Matrix.Translation((-0.06, -0.37, 0.5)))
        shape(b, "gold", lambda g: star(g, 0.12, 0.05), WHITE, Matrix.Translation((0.09, -0.37, 0.5)))
        for s in (-1, 1):
            shape(b, "gold", lambda g: star(g, 0.09, 0.04, 4), WHITE, Matrix.Translation((s * 0.62, -0.365, 0.5)))
            shape(b, "gold", lambda g: star(g, 0.14, 0.04, 4), WHITE, Matrix.Translation((s * 1.56, -0.345, 0.5)))
        z = 1.0
        # A crystal ball on its cloth.
        b.box("paint", (-1.45, 0, z + 0.008), (0.78, 0.7, 0.016), 0, 0.0, color=SEA)
        turned(b, (-1.45, 0, z + 0.016), [(0.2, 0), (0.21, 0.04), (0.12, 0.08), (0.16, 0.14), (0.1, 0.14)], WHITE, 12, "gold")
        ball(b, (-1.45, 0, z + 0.11), 0.23, (0.42, 0.24, 0.90), seg=18, rows=10)
        # Scales: feathers against a crystal.
        turned(b, (1.7, 0, z), [(0.17, 0), (0.17, 0.03), (0.04, 0.07), (0.028, 0.3), (0.028, 0.6), (0.05, 0.63), (0, 0.69)], WHITE, 10, "gold")
        with tipped(b, Matrix.Translation((1.7, 0, z + 0.58)) @ Matrix.Rotation(0.14, 4, "Y")):
            b.box("gold", (0, 0, 0), (0.78, 0.035, 0.04), 0.01)
        for s in (-1, 1):
            px, pz = 1.7 + s * 0.37, z + 0.58 - s * 0.052
            for k in range(3):
                a = k * math.tau / 3 + 0.4
                pipe(b, [(px, 0, pz), (px + math.cos(a) * 0.14, math.sin(a) * 0.14, pz - 0.3)], 0.007, BRASS, seg=3)
            turned(b, (px, 0, pz - 0.36), [(0.05, 0), (0.13, 0.025), (0.16, 0.065), (0.0, 0.04)], WHITE, 12, "gold")
        crystal(b, (2.07, 0, z + 0.21), 0.06, 0.2, TEAL, "")
        for k in range(3):
            turned(b, (1.33 + (k - 1) * 0.05, 0.03 * (k % 2), z + 0.31), [(0.04, 0), (0.045, 0.03), (0, 0.045)], (0.8, 0.35, 0.4), 6)
        open_book(b, (0.75, -0.05, z), 0.12, 0.95, PLUM)
        turned(b, (0.28, 0.2, z), [(0.06, 0), (0.07, 0.05), (0.03, 0.09), (0.03, 0.1)], IRON, 8)
        with tipped(b, Matrix.Translation((0.28, 0.2, z + 0.08)) @ Matrix.Rotation(0.45, 4, "Y")):
            b.box("paint", (0, 0, 0.17), (0.02, 0.07, 0.28), 0.005, color=(0.75, 0.9, 0.88))
        candle(b, (-0.85, 0.2, z), 0.2)
        candle(b, (-2.05, 0.18, z), 0.28)
        for k, (x, y) in enumerate(((-0.45, -0.15), (-0.34, -0.2), (-0.4, -0.08), (-0.41, -0.15))):       # coins
            turned(b, (x, y, z + 0.022 * (k == 3)), [(0.045, 0), (0.045, 0.02), (0, 0.02)], WHITE, 8, "gold")


# --- along the back wall ---

def apothecary(b, at, w, seed, lean=0.0):
    """Drawers below, shelves of glowing potions above, a moon on the crown."""
    rng = random.Random(seed)
    with tipped(b, Matrix.Translation(V(at)) @ Matrix.Rotation(lean, 4, "Y")):
        d, low, high = 0.52, 1.05, 3.45
        b.box("timber", (0, -d / 2, low / 2), (w, d, low), 0.03)
        cols = 4
        for i in range(cols):
            for j in range(3):
                x, z = -w / 2 + 0.08 + (i + 0.5) * (w - 0.16) / cols, 0.24 + j * 0.29
                b.box("paint", (x, -d - 0.01, z), ((w - 0.16) / cols - 0.05, 0.05, 0.24), 0.015, color=blend(PLUM, PLUM_DARK, 0.15 + 0.35 * rng.random()))
                turned(b, (x, -d - 0.055, z - 0.03), [(0, 0), (0.032, 0.03), (0, 0.06)], WHITE, 6, "gold")
        b.box("timber", (0, -d / 2 - 0.02, low + 0.03), (w + 0.14, d + 0.12, 0.1), 0.03)
        b.box("paint", (0, -0.03, (low + high) / 2), (w - 0.1, 0.05, high - low), 0, color=NIGHT)
        for s in (-1, 1):
            b.box("timber", (s * (w / 2 - 0.05), -0.2, (low + high) / 2), (0.12, 0.4, high - low), 0.025)
        rows, step = 4, (high - low - 0.06) / 4
        for j in range(rows):
            z = low + 0.08 + j * step
            if j:
                b.box("timber", (0, -0.2, z - 0.03), (w - 0.12, 0.36, 0.06), 0.012)
            n = round((w - 0.3) / 0.31)
            for i in range(n):
                x = -w / 2 + 0.17 + (i + 0.5) * (w - 0.34) / n + rng.uniform(-0.015, 0.015)
                if rng.random() < 0.06:
                    continue
                # each shelf keeps to a few colours, so that the wall reads as rows and not as confetti
                potion(b, (x, -0.24, z), rng.uniform(0.88, 1.12) * (1.0 if step > 0.5 else 0.9), POTIONS[(seed + j * 2 + (i * 2 // n)) % 5], i + j + seed, "")
        b.box("timber", (0, -0.22, high + 0.02), (w + 0.16, 0.5, 0.13), 0.04)
        shape(b, "gold", lambda g: moon(g, 0.24, 0.07), WHITE, Matrix.Translation((0, -0.3, high + 0.3)) @ Matrix.Rotation(-0.5, 4, "Y"))
        for s in (-1, 1):
            turned(b, (s * (w / 2 - 0.08), -0.3, high + 0.08), [(0.06, 0), (0.03, 0.05), (0.08, 0.13), (0, 0.22)], WHITE, 8, "gold")


def star_map(b, at, w=2.5, h=1.7):
    """The night sky on dark blue cloth, hung from a gilded rod."""
    with b.at(at):
        b.box("paint", (0, -0.05, 0), (w, 0.04, h), 0.01, color=(0.15, 0.19, 0.40))
        for z in (-h / 2, h / 2):
            pipe(b, [(-w / 2 - 0.12, -0.08, z), (w / 2 + 0.12, -0.08, z)], 0.045, WHITE, "gold")
            for s in (-1, 1):
                turned(b, (s * (w / 2 + 0.14), -0.08, z - 0.07), [(0, 0), (0.07, 0.07), (0, 0.14)], WHITE, 8, "gold")
        gold = (0.96, 0.82, 0.46)
        rings = b.g("paint")
        for r in (0.36, 0.7):       # paths of the planets
            rings.paint = (0.42, 0.50, 0.74)
            for i in range(36):
                a, c = i * math.tau / 36, (i + 0.72) * math.tau / 36
                quad(rings, [(math.cos(a) * r, -0.076, math.sin(a) * r), (math.cos(c) * r, -0.076, math.sin(c) * r), (math.cos(c) * (r + 0.022), -0.076, math.sin(c) * (r + 0.022)), (math.cos(a) * (r + 0.022), -0.076, math.sin(a) * (r + 0.022))], (0, -1, 0))
        shape(b, "paint", lambda g: star(g, 0.23, 0.03, 8), gold, Matrix.Translation((0, -0.085, 0)))
        for a, r, s, color in ((0.6, 0.37, 0.055, TEAL), (2.7, 0.71, 0.08, (0.90, 0.52, 0.42)), (5.2, 0.71, 0.06, (0.75, 0.6, 0.95))):
            with tipped(b, Matrix.Translation((math.cos(a) * r, -0.08, math.sin(a) * r)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                turned(b, (0, 0, 0), [(s, 0), (s, 0.02), (0, 0.02)], color, 10)
        for side, line in ((-1, [(-0.45, 0.62), (-0.2, 0.45), (0.0, 0.52), (0.16, 0.3), (0.05, 0.02), (-0.25, -0.1)]), (1, [(-0.1, 0.6), (0.1, 0.35), (-0.08, 0.05), (0.14, -0.25), (0.05, -0.6)])):
            pts = [(side * 0.96 + x * 0.55, -0.076, z) for x, z in line]
            for p, q in zip(pts, pts[1:]):
                pipe(b, [p, q], 0.008, (0.62, 0.68, 0.88), seg=3)
            for k, p in enumerate(pts):
                shape(b, "paint", lambda g: star(g, 0.075 if k % 2 else 0.055, 0.02, 4), gold, Matrix.Translation((p[0], -0.085, p[2])))


def moon_phases(b, at):
    """Five moons on a board, from new to new."""
    with b.at(at):
        b.box("timber", (0, -0.04, 0), (2.3, 0.07, 0.56), 0.02)
        b.box("paint", (0, -0.07, 0), (2.16, 0.04, 0.43), 0, color=(0.15, 0.19, 0.40))
        gold = (0.96, 0.82, 0.46)
        for i in range(5):
            step = Matrix.Translation(((i - 2) * 0.42, -0.1, 0))
            if i == 2:
                with tipped(b, step @ Matrix.Rotation(math.pi / 2, 4, "X")):
                    turned(b, (0, 0, -0.015), [(0.17, 0), (0.17, 0.03), (0, 0.03)], gold, 18, soft=0)
            else:
                shape(b, "paint", lambda g: moon(g, (0.12, 0.15)[i % 2], 0.03), gold, step @ Matrix.Rotation(math.pi if i < 2 else 0, 4, "Y"))


def cabinet(b, at, w=2.6):
    """Low, below the map: crystals growing in pots, and books."""
    with b.at(at):
        b.box("timber", (0, -0.28, 0.42), (w, 0.52, 0.84), 0.03)
        for i in range(3):
            x = (i - 1) * w / 3.05
            b.box("planks2", (x, -0.55, 0.44), (w / 3.3, 0.04, 0.64), 0.01)
            turned(b, (x + w * 0.1, -0.585, 0.44), [(0, 0), (0.035, 0.035), (0, 0.07)], WHITE, 6, "gold")
        b.box("timber", (0, -0.29, 0.88), (w + 0.12, 0.62, 0.08), 0.025)
        for x, color, s in ((-1.0, VIOLET, 1.0), (1.0, TEAL, 0.9)):
            crystal_pot(b, (x, -0.3, 0.92), s, color)
        book(b, (-0.35, -0.3, 0.92), (0.42, 0.3, 0.09), BACKS[1], 0.1)
        book(b, (-0.35, -0.3, 1.01), (0.36, 0.27, 0.08), BACKS[2], -0.15)
        candle(b, (-0.35, -0.3, 1.09), 0.18)


def crystal_pot(b, at, s, color, vol=""):
    x, y, z = at
    turned(b, at, [(0.13 * s, 0), (0.19 * s, 0.2 * s), (0.22 * s, 0.2 * s), (0.22 * s, 0.27 * s), (0.18 * s, 0.27 * s), (0.17 * s, 0.24 * s, SOIL), (0, 0.24 * s)], PLUM if color != VIOLET else SEA, 10, soft=0.6)
    for dx, dy, r, h, lean in ((0, 0.02, 0.08, 0.5, (0.05, 0.05)), (0.09, -0.03, 0.055, 0.32, (0.2, 0.4)), (-0.09, -0.02, 0.06, 0.36, (0.15, -0.35)), (0.0, -0.1, 0.045, 0.22, (0.5, 0.0))):
        crystal(b, (x + dx * s, y + dy * s, z + 0.22 * s), r * s, h * s, color, vol, lean)


# --- along the left wall ---

def bookcase(b, at, w, h, lean, seed):
    """Crooked, crammed, with odd things on top; `at` is the middle of its foot on the wall."""
    rng = random.Random(seed)
    d = 0.42
    with b.at(at, RIGHT), tipped(b, Matrix.Rotation(lean, 4, "Y")):
        b.box("planks2", (0, -0.03, h / 2), (w - 0.08, 0.05, h), 0)
        for s in (-1, 1):
            b.box("timber", (s * w / 2, -d / 2, h / 2), (0.11, d, h), 0.03)
        rows = 5
        step = (h - 0.16) / rows
        for j in range(rows + 1):
            b.box("timber", (0, -d / 2, 0.12 + j * step - 0.03), (w - 0.02 if j < rows else w + 0.2, d - 0.03 if j < rows else d + 0.08, 0.07), 0.015)
        for j in range(rows):
            row_of_books(b, -w / 2 + 0.08, w / 2 - 0.08, 0.125 + j * step, step - 0.08, rng, y=-0.24)
        b.box("timber", (0, -d + 0.0, 0.06), (w, 0.06, 0.13), 0.02)


def ladder(b, foot, head):
    side = V((0, 0.24, 0))
    foot, head = V(foot), V(head)
    for s in (-1, 1):
        b.beam(foot + side * s, head + side * s, 0.07)
    for i in range(1, 9):
        p = foot.lerp(head, i / 9)
        b.beam(p - side, p + side, 0.05)


def telescope(b, at):
    x, y = at
    turned(b, (x, y, 0), [(1.22, 0), (1.22, 0.12), (1.16, 0.16), (0, 0.16)], WHITE, 24, "planks2", soft=0)
    turned(b, (x, y, 0), [(1.16, 0.1), (1.27, 0.1), (1.27, 0.17), (1.1, 0.172)], WHITE, 24, "timber", soft=0)
    foot = V((x, y, 1.35))
    for i in range(3):
        a = i * math.tau / 3 + 0.5
        b.beam(foot, (x + math.cos(a) * 0.55, y + math.sin(a) * 0.55, 0.16), 0.08)
    turned(b, (x, y, 0.62), [(0.17, 0), (0.17, 0.04), (0, 0.04)], WHITE, 10, "gold")
    turned(b, (x, y, 1.28), [(0.1, 0), (0.12, 0.05), (0.09, 0.2), (0, 0.24)], WHITE, 10, "gold")
    # looks out over the wall, up and to the left
    aim = Matrix.Translation((x, y, 1.62)) @ Matrix.Rotation(0.25, 4, "Z") @ Matrix.Rotation(-0.95, 4, "Y")
    with tipped(b, aim):
        turned(b, (0, 0, -0.95), [(0.05, 0), (0.09, 0.02), (0.09, 0.1), (0.07, 0.12), (0.07, 0.4)], WHITE, 12, "gold")
        turned(b, (0, 0, -0.6), [(0.11, 0), (0.11, 0.62)], PLUM, 14)
        turned(b, (0, 0, -0.02), [(0.11, 0), (0.16, 0.02), (0.16, 0.86), (0.13, 0.86)], PLUM, 14)
        for z, r in ((-0.6, 0.125), (-0.02, 0.18), (0.78, 0.185)):
            turned(b, (0, 0, z), [(r - 0.05, 0), (r, 0.01), (r, 0.09), (r - 0.05, 0.1)], WHITE, 14, "gold")
        turned(b, (0, 0, 0.85), [(0.13, 0), (0, 0.02)], (0.45, 0.75, 0.95), 14, "glass")


def window_seat(b, y):
    """Below a coloured window: a chest with cushions, and a black cat asleep in the best place."""
    stained(b, (-W, y, 2.35), RIGHT, 1.1, 1.35)
    with b.at((-W, y, 0), RIGHT):
        b.box("timber", (0, -0.36, 0.22), (2.0, 0.6, 0.44), 0.03)
        for x in (-0.5, 0.5):
            b.box("planks2", (x, -0.67, 0.23), (0.86, 0.04, 0.3), 0.01)
        b.box("cloth", (0, -0.36, 0.5), (1.94, 0.58, 0.14), 0.06)
        for x, color, a in ((-0.72, SEA, 0.35), (0.74, BRASS, -0.3)):
            with tipped(b, Matrix.Translation((x, -0.2, 0.74)) @ Matrix.Rotation(-0.35, 4, "X") @ Matrix.Rotation(a, 4, "Y")):
                b.box("paint", (0, 0, 0), (0.4, 0.15, 0.36), 0.07, color=color)
        cat(b, (0.02, -0.4, 0.57))


def cat(b, at):
    black, pale = (0.20, 0.17, 0.25), (0.92, 0.66, 0.68)
    x, y, z = at
    with tipped(b, Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1.3, 1.0, 1.0, 1))):
        turned(b, (0, 0, 0), [(0.16, 0), (0.215, 0.07), (0.2, 0.16), (0.11, 0.23), (0, 0.245)], black, 14, soft=1)
    hx, hy = x + 0.2, y - 0.1
    turned(b, (hx, hy, z), [(0.06, 0), (0.115, 0.06), (0.11, 0.14), (0.06, 0.19), (0, 0.2)], blend(black, (1, 1, 1), 0.07), 12, soft=1)
    for s in (-1, 1):
        with tipped(b, Matrix.Translation((hx + s * 0.06, hy, z + 0.15)) @ Matrix.Rotation(s * 0.25, 4, "Y")):
            turned(b, (0, 0, 0), [(0.045, 0), (0, 0.1)], black, 4, soft=0)
    b.box("paint", (hx, hy - 0.112, z + 0.085), (0.03, 0.02, 0.02), 0.005, color=pale)
    pts = [(x - 0.22 + 0.0, y - 0.05, z + 0.05), (x - 0.24, y - 0.18, z + 0.05), (x - 0.1, y - 0.25, z + 0.05), (x + 0.05, y - 0.25, z + 0.045)]
    pipe(b, pts, 0.042, black)


def herbs(b, y):
    """A pole of drying herbs over a shelf of plants that glow."""
    rng = random.Random(4)
    with b.at((-W, y, 0), RIGHT):
        for s in (-1, 1):
            b.beam((s * 1.1, -0.05, 3.1), (s * 1.1, -0.5, 3.1), 0.09)
        pipe(b, [(-1.25, -0.42, 3.16), (1.25, -0.42, 3.16)], 0.035, WOOD_PALE)
        colors = [LEAF, (0.62, 0.45, 0.72), (0.80, 0.66, 0.34), LEAF_LIGHT, (0.75, 0.42, 0.42)]
        for i in range(5):
            x, long = -0.88 + i * 0.44, rng.uniform(0.6, 0.8)
            pipe(b, [(x, -0.42, 3.16), (x, -0.42, 2.98)], 0.03, SACK, seg=5)
            turned(b, (x, -0.42, 2.93), [(0.05, 0), (0.06, 0.04), (0.05, 0.08)], (0.75, 0.3, 0.35), 6)
            g = b.g("paint")
            for k in range(16):
                a = k * 2.4
                r = 0.05 + 0.13 * math.sqrt((k + 0.5) / 16)
                g.paint = blend(colors[i], WHITE, 0.12 * (k % 3))
                top, low = V((x, -0.42, 2.96)), V((x + math.cos(a) * r, -0.42 + math.sin(a) * r, 2.96 - long * rng.uniform(0.75, 1.0)))
                wide = V((-math.sin(a), math.cos(a), 0)) * 0.05
                mid = top.lerp(low, 0.72)
                out = V((math.cos(a), math.sin(a), 0.2)).normalized()
                for face in (out, -out):
                    g.tri((top, mid - wide, mid + wide), [face] * 3, (0.6, 0.9, 0.9), 0.5, face)
                    g.tri((mid - wide, low, mid + wide), [face] * 3, (0.9, 1, 0.9), 0.5, face)
        b.box("timber", (0, -0.24, 1.42), (2.5, 0.44, 0.08), 0.02)
        for s in (-1, 1):
            b.beam((s * 0.95, -0.06, 1.12), (s * 0.95, -0.36, 1.38), 0.08)
        for x, color, s in ((-0.95, TEAL, 0.62), (0.05, VIOLET, 0.7), (0.98, POTIONS[1], 0.6)):
            turned(b, (x, -0.25, 1.46), [(0.13, 0), (0.17, 0.17), (0.2, 0.17), (0.2, 0.22), (0.16, 0.22), (0.15, 0.2, SOIL), (0, 0.2)], CLAY, 10)
            mushroom(b, (x - 0.03, -0.27, 1.64), s, color, "")
            mushroom(b, (x + 0.1, -0.2, 1.64), s * 0.55, color, "")
        for x in (-0.45, 0.52):
            turned(b, (x, -0.25, 1.46), [(0.09, 0), (0.11, 0.04), (0.11, 0.2), (0.07, 0.24), (0.08, 0.25, WOOD_PALE), (0.08, 0.3, WOOD_PALE), (0, 0.3)], (0.78, 0.72, 0.62) if x < 0 else (0.50, 0.66, 0.62), 10)


def fortunes(b, at):
    """A low round table with cards, and cushions about it."""
    x, y = at
    with b.at((x, y, 0)):
        turned(b, (0, 0, 0), [(1.5, 0), (1.5, 0.014, BRASS), (1.42, 0.018, SEA), (0.0, 0.018)], BRASS, 32, soft=0)
        turned(b, (0, 0, 0), [(0.66, 0.02), (0.60, 0.25), (0.62, 0.46), (0.66, 0.5), (0.0, 0.5)], PLUM, 20, soft=0.5)
        turned(b, (0, 0, 0), [(0.672, 0.02), (0.655, 0.09)], BRASS, 20)
        turned(b, (0, 0, 0.5), [(0.50, 0), (0.50, 0.006), (0.47, 0.007, PLUM), (0, 0.007)], BRASS, 20, soft=0)
        back = PLUM_DARK
        for k, (cx, cy, a) in enumerate(((-0.24, -0.1, 0.25), (0.0, -0.18, 0.0), (0.24, -0.1, -0.25), (0.02, 0.16, 0.1))):
            with b.at((cx, cy, 0.507), a):
                b.box("paint", (0, 0, 0.006), (0.17, 0.26, 0.012), 0, color=PAPER if k % 3 else back)
                shape(b, "paint", (lambda g: star(g, 0.055, 0.01)) if k != 1 else (lambda g: moon(g, 0.055, 0.01)), BRASS if k % 3 == 0 else (VIOLET, SEA)[k % 2], flat((0, 0, 0.014)))
        candle(b, (-0.4, 0.28, 0.5), 0.2)
        candle(b, (0.42, 0.26, 0.5), 0.13)
        for a, color in ((0.35, BRASS), (3.3, (0.76, 0.34, 0.42)), (4.75, PLUM)):
            with b.at((math.cos(a) * 1.08, math.sin(a) * 1.08, 0.018), a):
                turned(b, (0, 0, 0), [(0.26, 0), (0.36, 0.1), (0.35, 0.18), (0.2, 0.27), (0, 0.23)], color, 14, soft=0.9)
                turned(b, (0, 0, 0.22), [(0.035, 0), (0.03, 0.03), (0, 0.035)], PAPER, 6)


# --- on the right ---

def flask(b, at, r, color, neck=0.2):
    """A round bottle, half full."""
    x, y, z = at
    ball(b, (x, y, z), r, color, seg=12, rows=6)
    turned(b, (x, y, z + r * 1.85), [(r * 0.36, 0), (r * 0.3, neck * 0.9), (r * 0.42, neck), (r * 0.24, neck)], (0.62, 0.80, 0.84), 9)


def alchemy(b, at):
    """The long table, seen from the room (its front looks to -X)."""
    with b.at(at, LEFT):
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box("timber", (sx * 1.3, sy * 0.36, 0.42), (0.16, 0.16, 0.84), 0.03)
        b.box("timber", (0, 0, 0.22), (2.6, 0.7, 0.07), 0.02)
        b.box("timber", (0, 0, 0.88), (3.0, 0.98, 0.12), 0.04)
        b.box("timber", (0, 0, 0.74), (2.7, 0.76, 0.14), 0.02)
        z = 0.94
        # over the flame: a round flask on a tripod, whose vapour runs through a coil into a second one
        for i in range(3):
            a = i * math.tau / 3 + 0.5
            pipe(b, [(-0.75 + math.cos(a) * 0.22, 0.05 + math.sin(a) * 0.22, z), (-0.75 + math.cos(a) * 0.15, 0.05 + math.sin(a) * 0.15, z + 0.32)], 0.018, IRON, seg=4)
        turned(b, (-0.75, 0.05, z + 0.3), [(0.15, 0), (0.18, 0.015), (0.15, 0.03)], IRON, 12)
        turned(b, (-0.75, 0.05, z), [(0.09, 0), (0.09, 0.07), (0.03, 0.1), (0.03, 0.12)], BRASS, 9)
        turned(b, (-0.75, 0.05, z + 0.11), [(0.02, 0), (0.05, 0.05), (0.03, 0.12), (0, 0.18)], WHITE, 7, "glow")
        flask(b, (-0.75, 0.05, z + 0.31), 0.21, POTIONS[0], 0.16)
        copper = (0.84, 0.50, 0.32)
        pts = [(-0.75, 0.05, z + 0.84), (-0.7, 0.05, z + 0.96), (-0.5, 0.05, z + 0.98), (-0.3, 0.05, z + 0.86)]
        for i in range(19):
            a = i * math.tau / 6
            pts.append((-0.12 + math.cos(a + math.pi) * 0.12, 0.05 + math.sin(a + math.pi) * 0.12, z + 0.82 - i * 0.022))
        pts += [(0.05, 0.05, z + 0.38), (0.15, 0.05, z + 0.42), (0.22, 0.05, z + 0.40)]
        pipe(b, pts, 0.022, copper)
        b.box("timber", (-0.12, 0.32, z + 0.45), (0.06, 0.06, 0.9), 0.01)        # the stand that holds it
        b.box("timber", (-0.12, 0.3, z + 0.02), (0.3, 0.24, 0.04), 0.01)
        b.box("paint", (-0.12, 0.23, z + 0.66), (0.05, 0.16, 0.04), 0.01, color=IRON)
        flask(b, (0.22, 0.05, z), 0.16, VIOLET, 0.1)
        b.box("timber", (0.95, 0.24, z + 0.17), (0.72, 0.14, 0.04), 0.01)        # a rack of small tubes
        for s in (-1, 1):
            b.box("timber", (0.95 + s * 0.34, 0.24, z + 0.12), (0.05, 0.16, 0.24), 0.01)
        for i in range(5):
            turned(b, (0.70 + i * 0.125, 0.24, z + 0.03), [(0.02, 0), (0.036, 0.03), (0.036, 0.2)], POTIONS[i], 7, "glass")
            turned(b, (0.70 + i * 0.125, 0.24, z + 0.23), [(0.036, 0), (0.036, 0.08), (0.02, 0.08)], (0.68, 0.84, 0.86), 7)
        open_book(b, (0.72, -0.2, z), 0.1, 0.85, BACKS[2])
        turned(b, (1.22, -0.18, z), [(0.09, 0), (0.07, 0.03), (0.14, 0.14), (0.15, 0.17), (0.12, 0.17), (0.08, 0.09)], STONE, 10)        # mortar
        with tipped(b, Matrix.Translation((1.22, -0.18, z + 0.1)) @ Matrix.Rotation(0.5, 4, "Y")):
            turned(b, (0, 0, 0), [(0.035, 0), (0.022, 0.05), (0.03, 0.24), (0, 0.26)], STONE_DARK, 7)
        potion(b, (-1.2, -0.2, z), 0.9, POTIONS[1], 0, "")
        potion(b, (-1.3, 0.16, z), 1.1, POTIONS[3], 1, "")
        for x, s in ((-0.8, 0.85), (0.72, 0.75)):
            turned(b, (x, 0, 0.255), [(0.16 * s, 0), (0.26 * s, 0.12 * s), (0.26 * s, 0.36 * s), (0.16 * s, 0.46 * s), (0.18 * s, 0.5 * s), (0.14 * s, 0.5 * s)], CLAY if x < 0 else SEA, 11)


def cauldron(b, at):
    x, y = at
    rng = random.Random(6)
    for i in range(9):      # a ring of stones, logs and embers
        a = i * math.tau / 9
        b.box("stone2", (x + math.cos(a) * 0.78, y + math.sin(a) * 0.78, 0.09), (0.3, 0.46, 0.2 + rng.uniform(0, 0.05)), 0.05, a)
    turned(b, (x, y, 0), [(0.7, 0.03), (0, 0.05)], (0.25, 0.18, 0.2), 14)
    for i in range(5):
        a = i * math.tau / 5 + 0.2
        pipe(b, [(x + math.cos(a) * 0.6, y + math.sin(a) * 0.6, 0.1), (x + math.cos(a) * 0.1, y + math.sin(a) * 0.1, 0.15)], 0.065, WOOD_DARK)
        a += 0.62
        turned(b, (x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, 0.04), [(0.1, 0, (1.0, 0.42, 0.10)), (0.07, 0.12, (1.0, 0.70, 0.20)), (0, 0.24)], AMBER, 6, "glass")
    iron = (0.27, 0.26, 0.33)
    turned(b, (x, y, 0.2), [(0.2, 0), (0.44, 0.08), (0.58, 0.28), (0.57, 0.5), (0.47, 0.64), (0.48, 0.68), (0.57, 0.70), (0.57, 0.77), (0.47, 0.77), (0.45, 0.66)], iron, 20, soft=0.9)
    brew = (0.06, 0.66, 0.42)
    turned(b, (x, y, 0.2), [(0.47, 0.70), (0, 0.71)], brew, 20, "glass")
    for dx, dy, r in ((0.2, 0.1, 0.09), (-0.16, -0.18, 0.11), (-0.2, 0.16, 0.06), (0.1, -0.26, 0.055), (0.02, 0.28, 0.07)):
        turned(b, (x + dx, y + dy, 0.9), [(r, 0), (r * 0.8, r * 0.55), (0, r * 0.85)], blend(brew, WHITE, 0.25), 9, "glass", soft=1)
    for s in (-1, 1):
        a = 0.75 + (s < 0) * math.pi
        m = V((x + math.cos(a) * 0.6, y + math.sin(a) * 0.6, 0.66))
        t = V((-math.sin(a), math.cos(a), 0)) * 0.12
        pipe(b, [m - t + UP * 0.08, m - t - UP * 0.04, m - UP * 0.1, m + t - UP * 0.04, m + t + UP * 0.08], 0.03, IRON)
    for i in range(3):
        a = i * math.tau / 3 + 0.9
        pipe(b, [(x + math.cos(a) * 0.42, y + math.sin(a) * 0.42, 0.34), (x + math.cos(a) * 0.56, y + math.sin(a) * 0.56, 0.0)], 0.055, IRON)
    pipe(b, [(x - 0.1, y + 0.05, 0.75), (x - 0.62, y + 0.25, 1.28)], 0.032, WOOD_PALE)


def plenty(b):
    """Ingredients by the cauldron, and odd plants in the near corner."""
    rng = random.Random(9)
    crate_at = (6.35, -1.05, 0)
    crate(b.g("paint"), crate_at, 0.62, 0.12, rng)
    for k in range(3):
        mushroom(b, (6.2 + 0.17 * k, -1.12 + 0.12 * (k % 2), 0.6), 0.5 + 0.12 * (k % 2), (POTIONS[1], TEAL, POTIONS[1])[k], "")
    sack(b.g("paint"), (6.42, -1.82, 0), 0.75, rng)
    turned(b, (6.4, -3.45, 0), [(0.2, 0), (0.28, 0.24), (0.3, 0.3), (0.26, 0.3), (0.24, 0.24, HERB), (0, 0.27, HERB)], (0.74, 0.56, 0.34), 12, soft=0.5)
    plants(b.g("paint"), (6.4, -3.45, 0.2), 0.26, rng, 7, [VIOLET], (0.16, 0.16))
    crystal_pot(b, (6.2, -5.15, 0), 1.65, VIOLET)
    crystal_pot(b, (5.45, -5.45, 0), 1.1, TEAL)
    crystal_pot(b, (6.5, -4.35, 0), 0.95, (0.95, 0.45, 0.62))
    crystal_pot(b, (-6.45, -5.5, 0), 1.2, TEAL)
    pile = [((0.5, 0.36, 0.1), BACKS[3]), ((0.44, 0.34, 0.09), BACKS[2]), ((0.46, 0.32, 0.1), BACKS[4]), ((0.36, 0.28, 0.07), BACKS[1])]
    for at, count in (((-3.15, -4.95), 3), ((-2.75, 2.75), 4)):
        z = 0
        for k in range(count):
            size, color = pile[(k + count) % 4]
            book(b, (*at, z), size, color, 0.5 + k * 0.35)
            z += size[2]


HERB = (0.40, 0.56, 0.36)


def owl(b, at):
    """Wide awake on its perch behind the counter."""
    x, y = at
    turned(b, (x, y, 0), [(0.26, 0), (0.26, 0.04), (0.06, 0.1), (0.04, 0.2), (0.04, 1.22)], WHITE, 10, "timber")
    turned(b, (x, y, 1.02), [(0.05, 0), (0.24, 0.03), (0.25, 0.07), (0, 0.05)], WHITE, 12, "gold")
    with b.at((x, y, 1.22), 0.55):
        pipe(b, [(-0.3, 0, 0), (0.3, 0, 0)], 0.045, WOOD)
        brown, cream = (0.50, 0.35, 0.40), (0.78, 0.66, 0.56)
        turned(b, (0, 0.02, 0.03), [(0.08, 0), (0.17, 0.09), (0.185, 0.24), (0.15, 0.36), (0.17, 0.42), (0.175, 0.52), (0.12, 0.62), (0, 0.66)], brown, 14, soft=1)
        with tipped(b, Matrix.Translation((0, -0.055, 0.05)) @ Matrix.Diagonal((1, 1, 1, 1))):
            turned(b, (0, 0, 0), [(0.06, 0.02), (0.135, 0.09), (0.142, 0.2), (0.11, 0.31), (0, 0.37)], cream, 12, soft=1)
        for s in (-1, 1):
            with tipped(b, Matrix.Translation((s * 0.175, 0.03, 0.07)) @ Matrix.Rotation(s * -0.08, 4, "Y") @ Matrix.Diagonal((0.35, 1, 1, 1))):
                turned(b, (0, 0, 0), [(0.0, -0.06), (0.09, 0.08), (0.13, 0.2), (0.08, 0.32), (0, 0.35)], (0.42, 0.30, 0.38), 10, soft=1)
            with tipped(b, Matrix.Translation((s * 0.075, -0.13, 0.5)) @ Matrix.Rotation(s * 0.28, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")):
                turned(b, (0, 0, 0), [(0.09, 0), (0.085, 0.03), (0, 0.04)], cream, 12, soft=0.5)
                turned(b, (0, 0, 0.033), [(0.056, 0), (0.05, 0.015), (0, 0.02)], AMBER, 10, "glass", soft=0.5)
                turned(b, (0, 0, 0.05), [(0.028, 0), (0.024, 0.01), (0, 0.012)], (0.08, 0.06, 0.1), 8, soft=0.5)
            with tipped(b, Matrix.Translation((s * 0.11, 0, 0.6)) @ Matrix.Rotation(s * 0.45, 4, "Y")):
                turned(b, (0, 0, 0), [(0.05, 0), (0, 0.14)], brown, 5, soft=0.3)
        with tipped(b, Matrix.Translation((0, -0.17, 0.46)) @ Matrix.Rotation(math.pi * 0.85, 4, "X")):
            turned(b, (0, 0, 0), [(0.03, 0), (0, 0.08)], BRASS, 5, soft=0.3)


def star_lamp(b, at, facing):
    """Hangs from the stub of a beam."""
    with b.at(at, facing):
        pipe(b, [(0, 0, 0.62), (0, 0, 0.27)], 0.014, IRON, seg=4)
        with tipped(b, Matrix.Rotation(math.pi / 4 if facing == FRONT else -math.pi / 4, 4, "Z")):
            shape(b, "glass", lambda g: star(g, 0.29, 0.16), AMBER, Matrix.Identity(4))


def floating(b):
    """The books and candles that hang in the air on purpose; each has an origin of its own."""
    for i, (x, y, z, turn, tilt, color) in enumerate(((-3.9, 0.3, 2.05, 0.7, -0.35, PLUM), (-4.2, -1.5, 2.0, 1.1, -0.2, SEA), (-2.7, 0.1, 1.9, 0.3, -0.45, (0.72, 0.27, 0.30)))):
        vol = "book%d" % i
        b.origins[("paint", vol)] = V((x, y, z))
        open_book(b, (x, y, z), turn, 1.15, color, vol, tilt)
    for i, (x, y, z) in enumerate(((-5.9, -3.3, 1.95), (-4.7, -4.7, 1.7), (5.0, 2.6, 1.7), (5.6, 3.3, 1.9))):
        vol = "candle%d" % i
        for part in ("paint", "glow"):
            b.origins[(part, vol)] = V((x, y, z))
        candle(b, (x, y, z), 0.27, vol)


if __name__ == "__main__":
    b = Building()
    shell(b); rugs(b); counter(b)
    apothecary(b, (3.15, D - 0.07, 0), 2.1, 1, 0.012)
    apothecary(b, (5.5, D - 0.07, 0), 2.1, 3, -0.014)
    stained(b, (0.55, D, 2.45), FRONT, 1.05, 1.35)
    star_map(b, (-2.1, D, 2.75))
    moon_phases(b, (-5.6, D, 2.75))
    cabinet(b, (-2.1, D - 0.07, 0))
    telescope(b, (-5.35, 4.35))
    stained(b, (-W, 4.55, 2.6), RIGHT, 1.0, 1.35)
    bookcase(b, (-W + 0.07, 2.2, 0), 1.75, 3.3, 0.03, 2)
    bookcase(b, (-W + 0.07, 0.2, 0), 1.7, 2.9, -0.035, 5)
    ladder(b, (-5.75, 0.25, 0), (-6.5, 0.25, 2.95))
    window_seat(b, -2.0)
    herbs(b, -4.4)
    fortunes(b, (-4.75, -3.75))
    alchemy(b, (6.3, 1.7, 0))
    cauldron(b, (5.35, -2.55))
    plenty(b)
    owl(b, (2.95, 3.55))
    for x in (-3.445, 0.0):
        star_lamp(b, (x, D - 0.62, H - 0.85), FRONT)
    star_lamp(b, (-W + 0.62, -2.945, H - 0.85), RIGHT)
    floating(b)
    for (part, vol), geo in b.parts.items():
        if part == "glass":     # indoors the lamps shine on it too: deeper colours, or it burns out
            geo.tris = [(pts, ns, [tuple(x * 0.74 for x in c) for c in cols]) for pts, ns, cols in geo.tris]
    b.export("inside_magic")
