"""Inside the Adventurers' Guild of Ravenfall -> assets/buildings/inside_guild.glb, a hall of 22 x 16 m.
  Blender --background --factory-startup --python assets/source/make_inside_guild.py

The game colours it (scripts/world/inside_guild.gd). A dollhouse: only the back wall (+Y) and the left
one (-X) stand; the front (-Y) and the right side are open to the camera. The middle of the floor is
the origin. Pieces: town_kit.py, and the crest, windows and flat shapes of make_guild_hall.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from make_town import barrel
from make_guild_hall import NAVY, SUN, arch_frame, arch_line, block, crest, plate, rect

W, D, H = 11.0, 8.0, 4.5       # half the floor, and the height of the walls
CUT = (0.30, 0.22, 0.19)       # where the walls are cut
MARBLE, MARBLE_DARK, STEEL, RED = (0.82, 0.79, 0.73), (0.66, 0.62, 0.56), (0.62, 0.67, 0.75), (0.54, 0.15, 0.17)     # calmer than outside: lamps shine on them
WOOD, WOOD_PALE = (0.50, 0.35, 0.23), (0.66, 0.49, 0.33)
PAPER = [(0.86, 0.80, 0.66), (0.88, 0.74, 0.50), (0.78, 0.79, 0.68)]
GOLD, CREAM, WAX = (0.86, 0.64, 0.26), (0.86, 0.80, 0.68), (0.90, 0.84, 0.70)
FOREST, OCHRE, LEATHER = (0.24, 0.42, 0.28), (0.80, 0.56, 0.24), (0.50, 0.31, 0.19)
BOOKS = [NAVY, RED, FOREST, OCHRE, LEATHER, (0.36, 0.44, 0.60), (0.50, 0.24, 0.34)]
SLIME = (0.45, 0.80, 0.42)


def ball(g, at, size, color, seg=10, rings=6, low=-1.0):
    """An egg; `size` its three radii. low: where it is cut off underneath (-1 = whole)."""
    at = V(at)
    def p(i, j):
        t = math.asin(low) + (math.pi / 2 - math.asin(low)) * j / rings
        a = i * math.tau / seg
        n = V((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)))
        return at + V([n[k] * size[k] for k in range(3)]), V([n[k] / size[k] for k in range(3)]).normalized(), 0.88 + 0.12 * n.z
    g.paint = color
    for i in range(seg):
        for j in range(rings):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]
            out = q[0][1] + q[2][1]
            for t in ((0, 1, 2), (0, 2, 3)):
                g.tri([q[k][0] for k in t], [q[k][1] for k in t], [q[k][2] for k in t], 0.95, out)


def flat(b, pts, z, color=WHITE, part="paint", shade=1.0):
    """A flat shape lying at height z; pts (x, y) round its middle."""
    g = b.g(part)
    g.paint = color
    mid = V((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), z))
    for a, c in zip(pts, pts[1:] + pts[:1]):
        g.tri([mid, V((*a, z)), V((*c, z))], [UP] * 3, [shade] * 3, 0, UP)


def blob(x, y, rx, ry, n=12, wild=0.0, seed=1):
    rng = random.Random(seed)
    return [(x + math.cos(i * math.tau / n) * rx * (1 + rng.uniform(-wild, wild)), y + math.sin(i * math.tau / n) * ry * (1 + rng.uniform(-wild, wild))) for i in range(n)]


def candle(b, at, h=0.18, r=0.035, dish=True):
    x, y, z = at
    if dish:
        lathe(b.g("gold"), at, [(0.0, 0.0), (r * 2.2, 0.005), (r * 2.4, 0.035), (0.0, 0.03)], WHITE, 8)
    lathe(b.g("paint"), at, [(r, 0.02), (r, h), (0, h + 0.005)], WAX, 7)
    lathe(b.g("glow"), (x, y, z + h), [(0.0, 0.0), (r * 0.62, 0.035), (r * 0.4, 0.07), (0.0, 0.125)], WHITE, 6)


def scroll(b, at, long, turn, r=0.045, ribbon=RED):
    with b.at(at, turn):
        g = b.g("paint")
        keep = g.place
        g.place = keep @ Matrix.Translation((-long / 2, 0, r)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        lathe(g, (0, 0, 0), [(0, 0), (r, 0), (r, long), (0, long)], PAPER[0], 7)
        lathe(g, (0, 0, long * 0.42), [(r * 1.12, 0), (r * 1.12, long * 0.14)], ribbon, 7)
        g.place = keep


def book(b, at, size, turn, color):
    """Lying on its side: covers and the pages between."""
    w, d, h = size
    with b.at(at, turn):
        for z in (0.012, h - 0.012):
            block(b, "paint", (0, 0, z), (w, d, 0.024), color=color)
        block(b, "paint", (0.012, 0, h / 2), (w - 0.03, d - 0.03, h - 0.04), color=CREAM, shade=0.95)
        block(b, "paint", (-w / 2 + 0.01, 0, h / 2), (0.026, d, h), color=color, shade=0.9)


def rug(b, x0, y0, x1, y1, z=0.012, ground="cloth", fringe=True):
    """A carpet with a gold band inside its edge."""
    def ring(inset, part, height):
        flat(b, [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)], height, WHITE, part)
    b.box(ground, ((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, 0.024), 0.008)
    ring(0.14, "timber2", z + 0.018)
    ring(0.22, ground, z + 0.023)
    if fringe:
        for y, s in ((y0, -1), (y1, 1)):
            n = round((x1 - x0) / 0.12)
            for i in range(n):
                x = x0 + (i + 0.5) * (x1 - x0) / n
                flat(b, [(x - 0.035, y), (x + 0.035, y), (x + 0.03, y + s * 0.13), (x - 0.03, y + s * 0.13)], 0.014, OCHRE)


def star(b, x, y, r, z, part="timber2", points=4):
    pts = []
    for i in range(points):
        for a, q in ((i, 1.0), (i + 0.5, 0.3)):
            t = a * math.tau / points
            pts.append((x + math.sin(t) * r * q, y + math.cos(t) * r * q))
    flat(b, pts, z, WHITE, part)


# --- the shell ---------------------------------------------------------------

def shell(b):
    # Boards inside a frame of pale flags; under them a stone skirt.
    flat(b, rect(-W, -D, W, D), 0.0, WHITE, "planks")
    rng = random.Random(4)
    edge = 0.62
    for long, half, side in ((2 * W, D, 0), (2 * W, D, 2), (2 * D, W, 1), (2 * D, W, 3)):
        with b.at((0, 0, 0), side * math.pi / 2):
            if side % 2:
                long -= edge * 2        # the corners belong to the long sides
            n = round(long / 1.1)
            for i in range(n):
                x = -long / 2 + (i + 0.5) * long / n
                block(b, "paint", (x, -half + edge / 2, 0.0), (long / n - 0.025, edge - 0.02, 0.02), color=MARBLE_DARK, shade=rng.uniform(0.80, 0.9))
            block(b, "paint", (0, -half + edge / 2, -0.03), (long, edge, 0.064), color=(0.42, 0.37, 0.33))
    for a, size in (((-0.08, -D - 0.17, -0.3), (2 * W + 0.84, 0.34, 0.6)), ((W + 0.17, 0.25, -0.3), (0.34, 2 * D + 0.5, 0.6))):
        b.box("paint", a, size, 0.03, color=(0.40, 0.35, 0.33))
    # A low sill along the open sides, with a gap for the door.
    for x0, x1 in ((-W - 0.5, -1.75), (1.75, W + 0.34)):
        b.box("paint", ((x0 + x1) / 2, -D - 0.17, 0.05), (x1 - x0, 0.34, 0.16), 0.03, color=MARBLE)
    b.box("paint", (W + 0.17, 0.25, 0.05), (0.34, 2 * D + 0.5, 0.16), 0.03, color=MARBLE)
    # The two walls, cut off clean.
    t = 0.5
    b.box("wall", (t / -2, D + t / 2, H / 2 - 0.3), (2 * W + t, t, H + 0.6), 0.01)
    b.box("wall", (-W - t / 2, 0, H / 2 - 0.3), (t, 2 * D, H + 0.6), 0.01)
    b.box("paint", (-t / 2, D + t / 2, H + 0.05), (2 * W + t + 0.06, t + 0.06, 0.1), 0.02, color=CUT)
    b.box("paint", (-W - t / 2, 0, H + 0.05), (t + 0.06, 2 * D + 0.06, 0.1), 0.02, color=CUT)
    # Blue panels below, a rail, white pillars between the bays and a beam on top.
    for at, turn, long, bays in (((0, D, 0), FRONT, 2 * W, 5), ((-W, 0, 0), RIGHT, 2 * D, 4)):
        with b.at(at, turn):
            b.box("timber", (0, -0.05, 0.13), (long, 0.12, 0.26), 0.03)
            block(b, "planks2", (0, -0.03, 0.66), (long, 0.06, 0.82))
            b.box("timber", (0, -0.07, 1.10), (long, 0.17, 0.12), 0.03)
            b.box("timber", (0, -0.12, H - 0.17), (long, 0.26, 0.32), 0.04)
            block(b, "gold", (0, -0.06, H - 0.40), (long, 0.10, 0.06))
            step = long / bays
            for i in range(bays):
                for k in (-0.25, 0.25):     # raised panels
                    x = -long / 2 + (i + 0.5 + k * 0.9) * step
                    plate(b, "paint", rect(x - step * 0.2, 0.36, x + step * 0.2, 0.96), -0.06, -0.085, color=(0.34, 0.44, 0.64))
            for i in range(bays + 1):
                x = -long / 2 + i * step
                if i in (0, bays):
                    x += 0.14 if i == 0 else -0.14
                b.box("paint", (x, -0.14, 0.16), (0.52, 0.34, 0.32), 0.04, color=MARBLE)
                b.box("paint", (x, -0.11, 2.1), (0.38, 0.24, 3.7), 0.05, color=MARBLE)
                b.box("gold", (x, -0.13, 3.56), (0.44, 0.30, 0.09), 0.02)
                b.box("paint", (x, -0.16, 3.82), (0.50, 0.38, 0.36), 0.07, color=MARBLE)


def tall_window(b, at, facing):
    """Two arched lights full of day, with coloured panes, curtains and a sill."""
    with b.at(at, facing):
        for s in (-1, 1):
            with b.at((s * 0.56, -0.02, 0)):
                w, h = 0.86, 1.25
                # rows of panes: warm below, the sky above
                g = b.g("glass")
                z = -h / 2
                for i in range(4):
                    for k in range(2):
                        x = -w / 2 + k * w / 2
                        g.paint = [(0.66, 0.62, 0.42), (0.56, 0.62, 0.50)][(i + k) % 2] if i < 2 else [(0.40, 0.58, 0.68), (0.48, 0.64, 0.70)][(i + k) % 2]
                        quad(g, [(x, -0.02, z), (x + w / 2, -0.02, z), (x + w / 2, -0.02, z + h / 4), (x, -0.02, z + h / 4)], (0, -1, 0))
                    z += h / 4
                arc = [(-math.cos(math.pi * i / 8) * w / 2, h / 2 + math.sin(math.pi * i / 8) * w / 2) for i in range(9)]
                for i, (a, c) in enumerate(zip(arc, arc[1:])):
                    g.paint = ((0.20, 0.34, 0.64), (0.74, 0.54, 0.22))[i % 2]
                    g.tri([V((0, -0.02, h / 2)), V((a[0], -0.02, a[1])), V((c[0], -0.02, c[1]))], [V((0, -1, 0))] * 3, [1] * 3, 0, V((0, -1, 0)))
                arch_frame(b, w, h, 0.13, 0.16, "timber", "")
                plate(b, "timber", rect(-0.02, -h / 2, 0.02, h / 2), -0.02, -0.06)
                for i in range(1, 5):
                    plate(b, "timber", rect(-w / 2, -h / 2 + i * h / 4 - 0.02, w / 2, -h / 2 + i * h / 4 + 0.02), -0.02, -0.055)
        b.box("paint", (0, -0.17, -0.74), (2.5, 0.36, 0.12), 0.03, color=MARBLE)
        for s in (-1, 1):       # curtains, tied back
            for i in range(4):
                x = s * (1.04 + i * 0.105)
                for (z0, x0), (z1, x1) in (((1.42, x), (0.1, x + s * 0.06 * (3 - i) * 0.6)), ((0.1, x + s * 0.06 * (3 - i) * 0.6), (-0.95, x))):
                    b.beam((x0, -0.17 - 0.03 * (i % 2), z0), (x1, -0.17 - 0.03 * (i % 2), z1), 0.125, "cloth", shade=(1, 0.86)[i % 2])
            b.box("gold", (s * 1.22, -0.18, 0.1), (0.42, 0.2, 0.07), 0.02)
        b.beam((-1.6, -0.2, 1.46), (1.6, -0.2, 1.46), 0.07, "gold")


def hanging(b, at, facing, w, l):
    """A long blue banner with gold edges and a star; `at` is the middle of its rod, on the wall."""
    with b.at(at, facing):
        def row(t):
            return -0.18 - 0.035 * math.sin(t * 8.0)
        n = 8
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            light = [0.86 + 0.14 * math.cos(t * 8.0) for t in (t0, t0, t1, t1)]
            quad(b.g("cloth"), [(-w / 2, row(t0), -t0 * l), (w / 2, row(t0), -t0 * l), (w / 2, row(t1), -t1 * l), (-w / 2, row(t1), -t1 * l)], (0, -1, 0), light)
            for s in (-1, 1):
                a, c = s * w / 2, s * (w / 2 - 0.08)
                quad(b.g("timber2"), [(a, row(t0) - 0.012, -t0 * l), (c, row(t0) - 0.012, -t0 * l), (c, row(t1) - 0.012, -t1 * l), (a, row(t1) - 0.012, -t1 * l)], (0, -1, 0))
        y = row(1)
        b.g("cloth").tri([V((-w / 2, y, -l)), V((w / 2, y, -l)), V((0, y, -l - w * 0.5))], [V((0, -1, 0))] * 3, [0.95] * 3, 0, V((0, -1, 0)))
        for s in (-1, 1):
            quad(b.g("timber2"), [(s * w / 2, y - 0.012, -l + 0.03), (s * w / 2, y - 0.012, -l - 0.06), (0, y - 0.012, -l - w * 0.5 - 0.06), (0, y - 0.012, -l - w * 0.5 + 0.05)], (0, -1, 0))
        lathe(b.g("gold"), (0, y, -l - w * 0.5 - 0.2), [(0, 0), (0.05, 0.02), (0.03, 0.12), (0.045, 0.16), (0, 0.2)], WHITE, 6)
        b.beam((-w / 2 - 0.12, -0.18, 0.02), (w / 2 + 0.12, -0.18, 0.02), 0.08, "gold")
        z = -l * 0.42
        k = row(0.42) - 0.03
        for i in range(4):
            a = i * math.pi / 2
            tip, l1, r1 = [(math.sin(x) * w * q, z + math.cos(x) * w * q) for x, q in ((a, 0.36), (a - 0.79, 0.10), (a + 0.79, 0.10))]
            plate(b, "timber2", [tip, r1, (0, z), l1], k, k - 0.03)


# --- the captain's desk --------------------------------------------------------

def desk(b):
    """A long counter with a wing at either end; the captain stands behind it at y = 5."""
    with b.at((0, 4.0, 0)):
        def cupboard(at, size, facing_panels):
            x, y = at
            w, d = size
            b.box("timber", (x, y, 0.07), (w, d, 0.14), 0.02)
            b.box("planks", (x, y, 0.52), (w - 0.1, d - 0.1, 0.80), 0.02)
            b.box("timber", (x, y, 0.955), (w + 0.14, d + 0.14, 0.09), 0.035)
        cupboard((0, 0), (4.8, 0.72), 5)
        for s in (-1, 1):
            cupboard((s * 2.09, 0.98), (0.62, 1.24), 0)
        # The front: blue panels in gold, a shield in the middle.
        for i in range(5):
            x = (i - 2) * 0.94
            plate(b, "timber2", rect(x - 0.41, 0.18, x + 0.41, 0.86), -0.30, -0.335)
            plate(b, "paint", rect(x - 0.36, 0.23, x + 0.36, 0.81), -0.335, -0.35, color=(0.24, 0.35, 0.58))
            if i != 2:
                plate(b, "timber2", [(x, 0.66), (x + 0.10, 0.52), (x, 0.38), (x - 0.10, 0.52)], -0.35, -0.365)
        for i in range(6):
            b.box("timber", ((i - 2.5) * 0.94, -0.33, 0.52), (0.10, 0.12, 0.8), 0.02)
        crest(b, (0, -0.35, 0.53), FRONT, 0.26, RED, swords=False)
        with b.at((2.40, 0.98, 0), RIGHT):      # the outer end, seen from the hall
            plate(b, "timber2", rect(-0.46, 0.18, 0.46, 0.86), 0.05, 0.015)
            plate(b, "paint", rect(-0.41, 0.23, 0.41, 0.81), 0.015, 0.0, color=(0.24, 0.35, 0.58))
        top = 1.0
        # The open ledger, quill and ink
        with b.at((-0.42, -0.02, top), 0.08):
            block(b, "paint", (0, 0, 0.012), (0.66, 0.46, 0.024), color=RED)
            for s in (-1, 1):
                b.box("paint", (s * 0.155, 0, 0.045), (0.30, 0.41, 0.05), 0.015, tilt=(0, s * 0.08), color=CREAM)
            block(b, "paint", (0.02, -0.16, 0.078), (0.025, 0.26, 0.006), color=RED)
        lathe(b.g("paint"), (0.12, 0.10, top), [(0.06, 0), (0.065, 0.05), (0.03, 0.08), (0.035, 0.1), (0, 0.09)], (0.16, 0.18, 0.30), 8)
        g = b.g("paint")
        g.paint = WHITE
        quad(g, [(0.12, 0.10, top + 0.08), (0.17, 0.12, top + 0.16), (0.30, 0.18, top + 0.40), (0.17, 0.14, top + 0.24)], (0.3, -1, 0.3), (0.9, 1, 1, 0.95))
        candle(b, (0.62, 0.12, top), 0.24, 0.045)
        candle(b, (0.78, 0.18, top), 0.15, 0.04)
        # A little bell
        lathe(b.g("gold"), (1.05, -0.12, top), [(0.11, 0), (0.11, 0.02), (0.09, 0.03), (0.08, 0.08), (0.04, 0.11), (0.015, 0.12), (0.025, 0.15), (0, 0.165)], WHITE, 10)
        # Sheets waiting for the stamp
        for i, turn in enumerate((0.1, -0.12, 0.3)):
            block(b, "paint", (-1.22, 0.02, top + 0.008 + i * 0.012), (0.32, 0.42, 0.01), turn, color=PAPER[i])
        lathe(b.g("paint"), (-1.16, 0.0, top + 0.036), [(0.05, 0), (0.05, 0.03), (0.02, 0.05), (0.035, 0.13), (0, 0.15)], RED, 8)
        for i, (w, c) in enumerate(((0.34, NAVY), (0.30, OCHRE), (0.32, FOREST))):
            book(b, (-1.98, 0.05, top + i * 0.085), (w, 0.42, 0.085), (0.1, -0.2, 0.25)[i], c)
        # The purse for those who came back
        lathe(b.g("paint"), (1.62, 0.06, top), [(0.10, 0), (0.15, 0.06), (0.13, 0.16), (0.05, 0.22), (0.055, 0.235, RED), (0.09, 0.29), (0, 0.26)], LEATHER, 9)
        rng = random.Random(7)
        for i in range(9):
            lathe(b.g("gold"), (1.62 + rng.uniform(-0.22, 0.22), -0.17 + rng.uniform(-0.09, 0.05), top + 0.012 * (i % 3)), [(0.04, 0), (0.04, 0.014), (0, 0.014)], WHITE, 7)
        # On the wings: scrolls in a box, a lamp
        with b.at((-2.09, 1.05, top)):
            b.box("paint", (0, 0, 0.10), (0.42, 0.52, 0.2), 0.02, color=WOOD_DARK)
            for i in range(5):
                scroll(b, (-0.12 + 0.12 * (i % 3), 0, 0.16 + 0.07 * (i // 3)), 0.62, math.pi / 2 + (i % 2) * 0.1, 0.05, (RED, NAVY, FOREST)[i % 3])
        lathe(b.g("gold"), (2.09, 1.1, top), [(0.13, 0), (0.12, 0.03), (0.04, 0.06), (0.03, 0.2), (0.07, 0.24), (0, 0.24)], WHITE, 10)
        lantern(b.g("paint"), b.g("glow"), (2.09, 1.1, top + 0.24), 0.62)


# --- the quest board -------------------------------------------------------------

def picture(b, kind, k):
    """What is wanted: a simple figure of size k in the middle of a sheet, standing out to -Y."""
    def shape(pts, color, y):
        plate(b, "paint", [(x * k, z * k) for x, z in pts], y, y - 0.004, color=color)
    eyes = (0.12, 0.12, 0.16)
    if kind == "slime":
        shape([(-1, -0.6), (1, -0.6), (0.95, 0), (0.6, 0.55), (0, 0.8), (-0.6, 0.55), (-0.95, 0)], SLIME, -0.014)
        shape(blob(-0.35, 0.1, 0.13, 0.2, 6), eyes, -0.018); shape(blob(0.35, 0.1, 0.13, 0.2, 6), eyes, -0.018)
    elif kind == "wolf":
        for s in (-1, 1):
            shape([(s * 0.2, 0.4), (s * 0.85, 0.3), (s * 0.75, 1.1)], (0.36, 0.40, 0.50), -0.014)
        shape([(-0.9, 0.3), (-0.4, 0.6), (0.4, 0.6), (0.9, 0.3), (0.5, -0.5), (0, -0.95), (-0.5, -0.5)], (0.50, 0.54, 0.63), -0.016)
        shape([(-0.35, -0.1), (0.35, -0.1), (0.2, -0.75), (0, -0.9), (-0.2, -0.75)], CREAM, -0.021)
        shape(blob(0, -0.62, 0.16, 0.12, 6), eyes, -0.026)
        for s in (-1, 1):
            shape([(s * 0.2, 0.05), (s * 0.55, 0.28), (s * 0.5, 0.05)], SUN, -0.021)
    elif kind == "boar":
        for s in (-1, 1):
            shape([(s * 0.35, 0.5), (s * 0.95, 0.35), (s * 0.8, 0.95)], (0.40, 0.26, 0.20), -0.014)
        shape(blob(0, 0, 0.85, 0.8, 10), (0.55, 0.37, 0.27), -0.016)
        shape(blob(0, -0.3, 0.42, 0.3, 8), (0.86, 0.60, 0.54), -0.021)
        for s in (-1, 1):
            shape([(s * 0.4, -0.5), (s * 0.7, -0.45), (s * 0.68, 0.0)], WHITE, -0.025)
            shape(blob(s * 0.15, -0.3, 0.07, 0.1, 5), eyes, -0.025); shape(blob(s * 0.36, 0.22, 0.1, 0.13, 6), eyes, -0.021)
    elif kind == "herb":
        for a in (-0.7, 0, 0.7):
            c, s = math.cos(a), math.sin(a)
            shape([(s * t + c * w, c * t - s * w - 0.8) for t, w in ((0, 0), (0.7, 0.24), (1.5, 0), (0.7, -0.24))], LEAF if a else LEAF_LIGHT, -0.014 - 0.004 * (a == 0))
        shape(blob(0, 0.6, 0.3, 0.3, 6), PETALS[3], -0.022)
    elif kind == "chest":
        shape(rect(-0.8, -0.6, 0.8, 0.15), WOOD, -0.014); shape([(-0.8, 0.2), (0.8, 0.2), (0.6, 0.65), (-0.6, 0.65)], WOOD_DARK, -0.014)
        shape(rect(-0.15, -0.1, 0.15, 0.3), GOLD, -0.02)
    elif kind == "sword":
        with b.at((0, 0, 0)):
            shape([(-0.1, -0.35), (0.1, -0.35), (0.1, 0.75), (0, 1.0), (-0.1, 0.75)], STEEL, -0.014)
            shape(rect(-0.4, -0.45, 0.4, -0.3), GOLD, -0.018); shape(rect(-0.08, -0.85, 0.08, -0.45), WOOD_DARK, -0.014)


def note(b, x, z, w, h, turn, paper=0, kind=None, pin=RED, seal=False):
    keep = b.place
    b.place = keep @ Matrix.Translation((x, 0, z)) @ Matrix.Rotation(turn, 4, "Y")
    plate(b, "paint", [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2 + 0.07), (w / 2 - 0.07, -h / 2), (-w / 2, -h / 2)], 0, -0.012, color=PAPER[paper % 3])
    g = b.g("paint")
    g.paint = tuple(c * 0.82 for c in PAPER[paper % 3])      # a corner that curls up
    g.tri([V((w / 2, -0.014, -h / 2 + 0.08)), V((w / 2 - 0.08, -0.014, -h / 2)), V((w / 2 - 0.085, -0.045, -h / 2 + 0.085))], [V((0, -1, 0))] * 3, [1] * 3, 0, V((0, -1, 0)))
    if kind:
        picture(b, kind, min(w, h) * 0.33)
    if seal:
        plate(b, "paint", blob(-w * 0.25, -h * 0.34, 0.04, 0.04, 7), -0.012, -0.026, color=RED)
    plate(b, "paint", blob(0, h / 2 - 0.04, 0.026, 0.026, 6), -0.012, -0.05, color=pin)
    b.place = keep


def quest_board(b, at, facing):
    """`at` is on the wall, at the floor."""
    with b.at(at, facing):
        w, z0, z1 = 3.3, 1.02, 3.02
        for s in (-1, 1):
            b.box("timber", (s * (w / 2 + 0.06), -0.30, 1.6), (0.2, 0.22, 3.2), 0.04)
            b.box("timber", (s * (w / 2 + 0.06), -0.36, 0.08), (0.36, 0.60, 0.16), 0.04)
        b.box("planks", (0, -0.27, (z0 + z1) / 2), (w, 0.10, z1 - z0), 0.02)
        for z in (z0, z1):
            b.box("timber", (0, -0.31, z), (w + 0.2, 0.2, 0.15), 0.03)
        # A small blue roof with gold ends
        for i in range(9):
            x = (i - 4) * 0.44
            b.box("paint", (x, -0.40, 3.27), (0.43, 0.62, 0.10), 0.035, tilt=(0.42, 0), color=(0.26, 0.38, 0.62), shade=(1, 0.9)[i % 2])
        b.box("paint", (0, -0.16, 3.42), (4.0, 0.16, 0.12), 0.04, color=(0.24, 0.35, 0.58))
        crest(b, (0, -0.60, 3.44), FRONT, 0.22, RED, swords=False)
        with b.at((0, -0.325, 0)):
            note(b, -1.20, 2.36, 0.62, 0.82, 0.03, 1, "wolf", seal=True)
            note(b, -0.42, 2.44, 0.58, 0.70, -0.05, 0, "slime", NAVY)
            note(b, 0.38, 2.33, 0.68, 0.88, 0.02, 1, "boar", seal=True)
            note(b, 1.16, 2.50, 0.46, 0.52, 0.08, 2, "herb", FOREST)
            note(b, -1.28, 1.52, 0.44, 0.50, -0.07, 2, "chest", NAVY)
            note(b, -0.72, 1.50, 0.40, 0.54, 0.06, 0, "herb")
            note(b, -0.10, 1.49, 0.50, 0.50, -0.03, 0, "sword", NAVY)
            note(b, 0.52, 1.42, 0.34, 0.40, 0.10, 2, "slime")
            note(b, 1.30, 1.88, 0.34, 0.42, -0.10, 0, "sword")
            # one has just been taken: only its corner is left under the pin
            plate(b, "paint", [(0.86, 1.72), (1.04, 1.74), (0.98, 1.62), (0.90, 1.64)], 0, -0.012, color=PAPER[0])
            plate(b, "paint", blob(0.95, 1.70, 0.026, 0.026, 6), -0.012, -0.05, color=RED)
        # Below it a shelf of fresh sheets, and a stool for the short ones
        b.box("timber", (0, -0.42, 0.82), (2.2, 0.36, 0.07), 0.02)
        for s in (-1, 1):
            b.beam((s * 0.9, -0.12, 0.5), (s * 0.9, -0.54, 0.79), 0.08)
        for i in range(3):
            block(b, "paint", (-0.6 + i * 0.03, -0.42, 0.862 + i * 0.012), (0.3, 0.26, 0.012), 0.1 * i, color=PAPER[i])
        scroll(b, (0.15, -0.44, 0.855), 0.34, 0.15); scroll(b, (0.25, -0.34, 0.855), 0.30, -0.1, ribbon=NAVY)
        lathe(b.g("paint"), (0.75, -0.42, 0.855), [(0.07, 0), (0.09, 0.14), (0.075, 0.14), (0.06, 0.04), (0, 0.04)], CLAY, 9)


def stool(b, at, turn=0.0, seat=RED, h=0.46):
    x, y, z = at
    with b.at(at, turn):
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            b.beam((math.cos(a) * 0.22, math.sin(a) * 0.22, 0), (math.cos(a) * 0.15, math.sin(a) * 0.15, h - 0.04), 0.075, "timber")
        lathe(b.g("paint"), (0, 0, h - 0.08), [(0.25, 0), (0.27, 0.03), (0.26, 0.07)], WOOD, 12)
        lathe(b.g("paint"), (0, 0, h - 0.01), [(0.25, 0), (0.26, 0.04), (0.20, 0.085), (0, 0.095)], seat, 12, 0.8)


# --- the table with the map ----------------------------------------------------------

def figure(b, x, y, z, color, foe=False):
    lathe(b.g("paint"), (x, y, z), [(0.055, 0), (0.055, 0.02), (0.03, 0.04), (0.022, 0.12), (0.035, 0.13), (0, 0.13)], color, 7)
    if foe:
        lathe(b.g("paint"), (x, y, z + 0.12), [(0.045, 0), (0.05, 0.03), (0, 0.10)], color, 5)
    else:
        ball(b.g("paint"), (x, y, z + 0.165), (0.042, 0.042, 0.042), color, 7, 4)


def map_table(b, at):
    """The land round Ravenfall, with wooden figures for those who are out there."""
    with b.at(at):
        lathe(b.g("paint"), (0, 0, 0), [(0.62, 0), (0.62, 0.08), (0.34, 0.16), (0.24, 0.30), (0.24, 0.52), (0.42, 0.70)], WOOD_DARK, 14)
        lathe(b.g("paint"), (0, 0, 0.70), [(1.42, 0), (1.50, 0.03), (1.50, 0.10), (1.46, 0.13), (0, 0.13)], WOOD, 24, 0.3)
        lathe(b.g("timber2"), (0, 0, 0.74), [(1.51, 0), (1.51, 0.035)], WHITE, 24, 1)
        z = 0.838
        with b.at((0, 0, 0), 0.62):       # turned to the camera
            sheet = [(-1.18, -0.76), (-0.4, -0.80), (0.5, -0.77), (1.17, -0.80), (1.20, 0.05), (1.16, 0.77), (0.3, 0.80), (-0.6, 0.76), (-1.20, 0.79), (-1.15, 0.0)]
            flat(b, sheet, z, PAPER[1], shade=0.95)
            flat(b, [(x * 0.93, y * 0.90) for x, y in sheet], z + 0.004, (0.36, 0.55, 0.66))
            flat(b, blob(-0.12, 0.02, 0.92, 0.60, 18, 0.09, 5), z + 0.008, (0.78, 0.68, 0.44))
            flat(b, blob(-0.12, 0.02, 0.86, 0.55, 18, 0.09, 5), z + 0.012, (0.48, 0.60, 0.30))
            flat(b, blob(-0.58, -0.14, 0.30, 0.27, 10, 0.12, 2), z + 0.016, (0.32, 0.47, 0.25))
            river = [(-0.02, 0.44), (0.06, 0.25), (0.0, 0.05), (0.16, -0.12), (0.22, -0.32), (0.36, -0.54)]
            for (x0, y0), (x1, y1) in zip(river, river[1:]):
                flat(b, [(x0 - 0.03, y0), (x0 + 0.03, y0), (x1 + 0.035, y1), (x1 - 0.035, y1)], z + 0.017, (0.34, 0.54, 0.68))
            rng = random.Random(3)
            for i in range(12):     # the forest
                a, r = i * 2.4, math.sqrt((i + 0.5) / 12) * 0.25
                lathe(b.g("paint"), (-0.58 + math.cos(a) * r, -0.14 + math.sin(a) * r, z + 0.012), [(0.055, 0), (0.0, rng.uniform(0.12, 0.17))], LEAF, 6)
            for x, y, r, h in ((-0.42, 0.34, 0.12, 0.22), (-0.24, 0.40, 0.10, 0.17), (-0.60, 0.30, 0.09, 0.15)):
                lathe(b.g("paint"), (x, y, z + 0.01), [(r, 0), (r * 0.42, h * 0.62), (r * 0.42, h * 0.62, WHITE), (0, h, WHITE)], (0.60, 0.60, 0.64), 6, 0.1)
            with b.at((0.42, 0.10, z + 0.012)):     # Ravenfall itself
                block(b, "paint", (0, 0, 0.05), (0.15, 0.12, 0.10), color=MARBLE)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        lathe(b.g("paint"), (sx * 0.09, sy * 0.075, 0), [(0.032, 0), (0.032, 0.13), (0.045, 0.13, (0.26, 0.38, 0.62)), (0, 0.22)], MARBLE, 6, 0.3)
                lathe(b.g("paint"), (0, 0, 0.09), [(0.04, 0), (0.04, 0.12), (0.055, 0.12, (0.26, 0.38, 0.62)), (0, 0.24)], MARBLE, 6, 0.3)
            for i in range(8):      # the way that was marked out
                t = i / 7
                flat(b, blob(mix(0.26, -0.34, t), 0.06 - 0.22 * math.sin(t * 2.6) , 0.018, 0.018, 6), z + 0.022, RED)
            figure(b, 0.20, -0.02, z + 0.012, NAVY); figure(b, 0.12, -0.24, z + 0.012, GOLD); figure(b, 0.30, -0.20, z + 0.012, NAVY)
            figure(b, -0.40, -0.02, z + 0.012, RED, True); figure(b, -0.33, 0.12, z + 0.012, RED, True); figure(b, 0.52, -0.26, z + 0.012, RED, True)
            candle(b, (1.02, 0.86, z), 0.20, 0.045)
            lathe(b.g("paint"), (-1.0, 0.88, z), [(0.07, 0), (0.085, 0.14), (0.07, 0.14), (0.065, 0.10, (0.5, 0.3, 0.16)), (0, 0.10)], CLAY, 9)
            scroll(b, (0.2, 1.05, z), 0.5, 0.1, 0.05, NAVY); scroll(b, (0.05, 0.95, z), 0.44, -0.12, 0.045)
            block(b, "paint", (0.0, -1.05, z + 0.012), (0.5, 0.07, 0.02), 0.2, color=WOOD_PALE)        # a rule
        for a, seat in ((0.5, NAVY), (1.9, RED), (3.0, NAVY), (4.3, RED)):
            stool(b, (math.cos(a) * 1.95, math.sin(a) * 1.95, 0), a, seat)


# --- the hearth --------------------------------------------------------------------

def hearth(b, at, facing):
    with b.at(at, facing):
        rng = random.Random(12)
        def stones(x0, x1, y0, y1, z0, z1, high=0.32):
            """A mass of laid stones, front at y0."""
            rows = max(1, round((z1 - z0) / high))
            hh = (z1 - z0) / rows
            block(b, "paint", ((x0 + x1) / 2, (y0 + y1) / 2 + 0.02, (z0 + z1) / 2), (x1 - x0 - 0.06, y1 - y0 - 0.02, z1 - z0), color=(0.50, 0.46, 0.43))
            for r in range(rows):
                n = max(1, round((x1 - x0) / 0.52))
                cuts = [x0] + [x0 + (x1 - x0) * (i + (0.22 if r % 2 else -0.12)) / n for i in range(1, n)] + [x1]
                for a, c in zip(cuts, cuts[1:]):
                    tone = rng.uniform(0.80, 1.0)
                    b.box("paint", ((a + c) / 2, (y0 + y1) / 2, z0 + (r + 0.5) * hh), (c - a - 0.025, y1 - y0, hh - 0.025), 0.045, color=(0.78, 0.74, 0.68), shade=tone)
        b.box("paint", (0, -0.95, 0.06), (3.2, 1.9, 0.12), 0.04, color=MARBLE_DARK, shade=0.85)
        for s in (-1, 1):
            stones(*sorted((s * 0.86, s * 1.42)), -0.95, 0, 0.12, 1.42)
        for i in range(7):      # the arch over the fire
            x = (i - 3) * 0.255
            b.box("paint", (x, -0.52, 1.24 + 0.07 * (1 - (x / 0.8) ** 2)), (0.25, 0.80, 0.34), 0.04, 0, (0, -x * 0.35), color=(0.78, 0.74, 0.68), shade=(0.98, 0.88)[i % 2])
        block(b, "paint", (0, -0.03, 0.75), (1.75, 0.04, 1.3), color=(0.17, 0.12, 0.11))
        block(b, "paint", (0, -0.5, 0.13), (1.7, 0.8, 0.02), color=(0.20, 0.15, 0.14))
        b.box("timber", (0, -0.55, 1.56), (3.3, 1.2, 0.17), 0.05)
        for s in (-1, 1):
            b.box("timber", (s * 1.15, -1.0, 1.40), (0.2, 0.22, 0.2), 0.05)
        stones(-1.15, 1.15, -0.62, 0, 1.65, H, 0.36)
        # The fire
        for x, y, turn, lift in ((-0.12, -0.42, 0.15, 0.20), (0.12, -0.60, -0.12, 0.20), (0.0, -0.50, 0.75, 0.34)):
            with b.at((x, y, lift), turn):
                b.box("paint", (0, 0, 0), (0.95, 0.17, 0.17), 0.05, color=(0.36, 0.23, 0.15))
        g = b.g("glass")
        for i in range(9):
            ball(g, (rng.uniform(-0.5, 0.5), -0.5 + rng.uniform(-0.2, 0.2), 0.15), (0.08, 0.07, 0.06), (0.95, 0.30 + 0.2 * (i % 2), 0.10), 5, 3, 0)
        # On the shelf: candles, a cup won long ago, a slime that was kept
        for x, h in ((-1.45, 0.26), (-1.27, 0.17), (1.45, 0.22)):
            candle(b, (x, -0.85, 1.645), h, 0.05)
        lathe(b.g("gold"), (-0.82, -0.88, 1.645), [(0.12, 0), (0.11, 0.03), (0.03, 0.08), (0.03, 0.14), (0.12, 0.22), (0.14, 0.36), (0.12, 0.36), (0, 0.24)], WHITE, 10)
        for s in (-1, 1):
            tube(b.g("gold"), [(-0.82 + s * 0.12, -0.88, 1.96), (-0.82 + s * 0.21, -0.88, 1.94), (-0.82 + s * 0.18, -0.88, 1.85), (-0.82 + s * 0.09, -0.88, 1.84)], [0.016] * 4, 5, (1, 1, 1, 1))
        with b.at((1.02, -0.86, 1.645)):
            lathe(b.g("paint"), (0, 0, 0), [(0.15, 0), (0.17, 0.03), (0.17, 0.06), (0, 0.06)], WOOD_DARK, 12)
            ball(b.g("paint"), (0, 0, 0.06), (0.15, 0.15, 0.24), SLIME, 12, 6, 0)
            for s in (-1, 1):
                ball(b.g("paint"), (s * 0.05 + 0.0, -0.135, 0.15), (0.018, 0.02, 0.03), (0.1, 0.12, 0.12), 6, 4)
            lathe(b.g("paint"), (0, 0, 0.29), [(0.07, 0), (0.08, 0.02), (0.05, 0.05), (0, 0.05)], GOLD, 8)
        # Wood basket and irons
        for i, (x, z) in enumerate(((-0.2, 0.12), (0, 0.12), (0.2, 0.12), (-0.1, 0.29), (0.1, 0.29), (0, 0.46))):
            with b.at((2.0 + x, -0.45, z), math.pi / 2):
                g = b.g("paint")
                keep = g.place
                g.place = keep @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.35))
                lathe(g, (0, 0, 0), [(0, 0, WOOD_PALE), (0.098, 0, LEATHER), (0.098, 0.7, WOOD_PALE), (0, 0.7)], WOOD, 8, 0.4)
                g.place = keep


def plaque(b, z, k):
    plate(b, "timber", [(x * 0.52 * k, z + q * 0.60 * k) for x, q in CREST_SOFT], 0, -0.07)
    plate(b, "timber2", [(x * 0.44 * k, z + q * 0.51 * k) for x, q in CREST_SOFT], -0.07, -0.085)
    plate(b, "paint", [(x * 0.40 * k, z + q * 0.47 * k) for x, q in CREST_SOFT], -0.085, -0.10, color=(0.42, 0.27, 0.18))


CREST_SOFT = [(-0.95, 0.9), (0, 1.1), (0.95, 0.9), (1.0, 0.1), (0.68, -0.62), (0, -1.12), (-0.68, -0.62), (-1.0, 0.1)]


def eyes(g, x, y, z, r):
    for s in (-1, 1):
        ball(g, (s * x, y, z), (r * 0.8, r * 0.7, r), (0.12, 0.10, 0.12), 8, 5)
        ball(g, (s * x - r * 0.15, y - r * 0.55, z + r * 0.4), (r * 0.27, r * 0.27, r * 0.3), WHITE, 5, 3)


def boar_head(b, at, facing, k=1.0):
    """More offended than fierce."""
    fur, dark, nose = (0.48, 0.33, 0.25), (0.36, 0.23, 0.18), (0.88, 0.60, 0.55)
    with b.at(at, facing):
        plaque(b, 0, k)
        g = b.g("paint")
        ball(g, (0, -0.22 * k, 0.02 * k), (0.33 * k, 0.26 * k, 0.36 * k), dark, 12, 7)
        ball(g, (0, -0.42 * k, 0.03 * k), (0.31 * k, 0.32 * k, 0.30 * k), fur, 14, 8)
        ball(g, (0, -0.68 * k, -0.07 * k), (0.18 * k, 0.20 * k, 0.15 * k), fur, 12, 6)
        ball(g, (0, -0.85 * k, -0.07 * k), (0.155 * k, 0.05 * k, 0.12 * k), nose, 12, 5)
        for s in (-1, 1):
            ball(g, (s * 0.055 * k, -0.895 * k, -0.06 * k), (0.022 * k, 0.012 * k, 0.034 * k), dark, 6, 4)
            g.paint = CREAM
            tube(g, [(s * 0.14 * k, -0.70 * k, -0.15 * k), (s * 0.23 * k, -0.78 * k, -0.12 * k), (s * 0.25 * k, -0.80 * k, 0.05 * k)], [0.042 * k, 0.034 * k, 0.006 * k], 6, (0.9, 1, 1))
            ear = [V((s * 0.17 * k, -0.34 * k, 0.24 * k)), V((s * 0.33 * k, -0.30 * k, 0.16 * k)), V((s * 0.42 * k, -0.40 * k, 0.42 * k))]
            for i, (c, out) in enumerate((((*fur,), V((0, -1, 0.2))), ((*dark,), V((0, 1, 0))))):
                g.paint = c
                g.tri([p + V((0, i * 0.04, 0)) for p in ear], [out] * 3, [1] * 3, 0, out)
        eyes(g, 0.15 * k, -0.66 * k, 0.10 * k, 0.05 * k)
        for i in range(5):      # bristles
            lathe(g, (0, (-0.62 + i * 0.11) * k, (0.22 + 0.10 * math.sin(i * 0.8)) * k), [(0.07 * k, 0), (0, 0.17 * k)], dark, 5, 0.2)


def wolf_head(b, at, facing, k=1.0):
    fur, dark, pale = (0.56, 0.60, 0.68), (0.36, 0.39, 0.48), (0.93, 0.92, 0.88)
    with b.at(at, facing):
        plaque(b, 0, k)
        g = b.g("paint")
        for i in range(9):      # a ruff
            a = i * math.tau / 9 + 0.35
            d = V((math.cos(a), 0, math.sin(a)))
            g.paint = (pale, dark)[d.z > -0.2]
            tube(g, [d * 0.16 * k + V((0, -0.16 * k, 0)), d * 0.44 * k + V((0, -0.20 * k, 0))], [0.15 * k, 0.01], 5, (0.85, 1))
        ball(g, (0, -0.34 * k, 0.03 * k), (0.28 * k, 0.27 * k, 0.26 * k), fur, 14, 8)
        for s in (-1, 1):
            ball(g, (s * 0.15 * k, -0.45 * k, -0.07 * k), (0.12 * k, 0.13 * k, 0.12 * k), pale, 9, 5)
            tri = [V((s * 0.06 * k, -0.32 * k, 0.24 * k)), V((s * 0.26 * k, -0.28 * k, 0.17 * k)), V((s * 0.24 * k, -0.30 * k, 0.52 * k))]
            for c, dy, out, shrink in ((dark, 0.05, V((0, 1, 0)), 1), (fur, 0, V((0, -1, 0)), 1), ((0.86, 0.66, 0.66), -0.012, V((0, -1, 0)), 0.6)):
                m = (tri[0] + tri[1] + tri[2]) / 3
                g.paint = c
                g.tri([m + (p - m) * shrink + V((0, dy, 0)) for p in tri], [out] * 3, [1] * 3, 0, out)
        ball(g, (0, -0.62 * k, -0.06 * k), (0.115 * k, 0.21 * k, 0.095 * k), pale, 11, 6)
        ball(g, (0, -0.60 * k, 0.0), (0.085 * k, 0.21 * k, 0.07 * k), fur, 10, 5)
        ball(g, (0, -0.82 * k, 0.0), (0.05 * k, 0.04 * k, 0.04 * k), (0.14, 0.13, 0.17), 8, 5)
        eyes(g, 0.125 * k, -0.565 * k, 0.09 * k, 0.042 * k)


# --- weapons, books and the rest -----------------------------------------------------

def sword(b, at, long, tilt=0.0, grip=LEATHER, blade=STEEL):
    """Standing on its point, leaning by `tilt` in the plane of the wall."""
    keep = b.place
    b.place = keep @ Matrix.Translation(V(at)) @ Matrix.Rotation(tilt, 4, "Y")
    w = 0.055
    for s, light in ((-1, 0.86), (1, 1.0)):       # two sides of a ridge
        g = b.g("paint")
        g.paint = blade
        quad(g, [(s * w, 0, 0.15), (0, -0.025, 0.12), (0, -0.025, long * 0.76), (s * w, 0, long * 0.76)], (s * 0.4, -1, 0), [light] * 4)
        g.tri([V((s * w, 0, 0.15)), V((0, -0.025, 0.12)), V((0, 0, 0))], [V((s * 0.4, -1, 0))] * 3, [light] * 3, 0, V((s * 0.4, -1, 0)))
    b.box("gold", (0, 0, long * 0.77), (0.30, 0.06, 0.05), 0.015)
    block(b, "paint", (0, 0, long * 0.86), (0.05, 0.05, long * 0.15), color=grip)
    ball(b.g("gold"), (0, 0, long * 0.955), (0.045, 0.045, 0.045), WHITE, 7, 4)
    b.place = keep


def round_shield(b, at, r, colors, rim="timber2"):
    """On the wall at `at`: quarters in two colours round a boss."""
    with b.at(at):
        g = b.g("paint")
        n = 16
        for i in range(n):
            a, c = i * math.tau / n, (i + 1) * math.tau / n
            def p(t, q, y):
                return V((math.cos(t) * r * q, y, math.sin(t) * r * q))
            g.paint = colors[i * 4 // n % 2]
            g.tri([V((0, -0.15, 0)), p(a, 0.88, -0.09), p(c, 0.88, -0.09)], [V((0, -1, 0))] * 3, [1, 0.92, 0.92], 0.5, V((0, -1, 0)))
            quad(b.g(rim), [p(a, 0.86, -0.12), p(c, 0.86, -0.12), p(c, 1, -0.10), p(a, 1, -0.10)], (0, -1, 0))
            quad(b.g(rim), [p(a, 1, -0.10), p(c, 1, -0.10), p(c, 1, 0), p(a, 1, 0)], p(a, 1, 0), [0.7] * 4)
        ball(b.g("gold"), (0, -0.13, 0), (r * 0.22, 0.09, r * 0.22), WHITE, 9, 6)


def weapon_rack(b, at, facing):
    with b.at(at, facing):
        for s in (-1, 1):
            b.box("timber", (s * 1.35, -0.32, 0.72), (0.14, 0.18, 1.44), 0.03)
            b.box("timber", (s * 1.35, -0.38, 0.07), (0.20, 0.72, 0.14), 0.03)
        b.box("timber", (0, -0.40, 0.17), (2.8, 0.44, 0.12), 0.03)
        for z in (0.80, 1.34):
            b.box("timber", (0, -0.30, z), (2.8, 0.11, 0.12), 0.03)
        for i, (long, grip) in enumerate(((1.45, LEATHER), (1.62, NAVY), (1.40, RED))):
            sword(b, (-1.08 + i * 0.36, -0.42, 0.23), long, (0.02, -0.02, 0.03)[i], grip)
        g = b.g("paint")        # an axe, a hammer and two spears
        def shaft(x, top, tint=WOOD):
            lathe(g, (x, -0.42, 0.23), [(0.028, 0), (0.028, top - 0.23), (0, top - 0.23)], tint, 6)
        shaft(0.02, 1.80, WOOD_DARK)
        plate(b, "paint", [(0.0, 1.70), (0.0, 1.44), (0.20, 1.34), (0.29, 1.57), (0.20, 1.80)], -0.40, -0.45, color=STEEL)
        shaft(0.46, 1.62, WOOD_DARK)
        b.box("paint", (0.46, -0.42, 1.62), (0.36, 0.18, 0.20), 0.04, color=(0.52, 0.55, 0.62))
        for x, top, ribbon in ((0.86, 2.15, RED), (1.12, 2.08, NAVY)):
            shaft(x, top)
            lathe(g, (x, -0.42, top - 0.02), [(0.02, 0), (0.065, 0.09), (0, 0.32)], STEEL, 4, 0.1)
            lathe(g, (x, -0.42, top - 0.14), [(0.055, 0), (0.035, 0.12)], ribbon, 6)


def bookcase(b, at, facing, w, h, seed):
    rng = random.Random(seed)
    with b.at(at, facing):
        d = 0.52
        for s in (-1, 1):
            b.box("timber", (s * (w / 2 - 0.05), -d / 2, h / 2), (0.10, d, h), 0.02)
        block(b, "planks", (0, -0.04, h / 2), (w - 0.1, 0.05, h), shade=0.6)
        b.box("timber", (0, -d / 2 - 0.02, h + 0.04), (w + 0.12, d + 0.12, 0.12), 0.04)
        b.box("timber", (0, -d / 2, 0.08), (w, d, 0.16), 0.02)
        rows = 5
        step = (h - 0.16) / rows
        for r in range(rows):
            z = 0.16 + r * step
            if r:
                b.box("timber", (0, -d / 2 + 0.01, z - 0.02), (w - 0.16, d - 0.03, 0.05), 0.012)
            x, end = -w / 2 + 0.13, w / 2 - 0.13
            while x < end - 0.08:
                kind = rng.random()
                if kind < 0.10 and end - x > 0.45:      # some lie in a pile
                    for i in range(rng.choice((2, 3))):
                        book(b, (x + 0.2, -d / 2, z + 0.005 + i * 0.075), (0.28, 0.34, 0.072), math.pi / 2 + rng.uniform(-0.1, 0.1), rng.choice(BOOKS))
                    x += 0.44
                    continue
                if kind < 0.17:
                    x += rng.uniform(0.10, 0.2)
                    continue
                t, tall = rng.uniform(0.06, 0.115), step * rng.uniform(0.62, 0.84)
                color = rng.choice(BOOKS)
                block(b, "paint", (x + t / 2, -d / 2 - 0.04 + rng.uniform(-0.02, 0.02), z + tall / 2), (t - 0.008, 0.32, tall), color=color, shade=rng.uniform(0.9, 1.1))
                if rng.random() < 0.5:
                    block(b, "paint", (x + t / 2, -d / 2 - 0.06, z + tall * 0.78), (t - 0.006, 0.325, 0.03), color=GOLD)
                x += t


def armour(b, at, turn):
    """A suit on a stand, polished for a feast."""
    with b.at(at, turn):
        g = b.g("paint")
        steel, dark = (0.58, 0.63, 0.72), (0.34, 0.38, 0.47)
        lathe(b.g("paint"), (0, 0, 0), [(0.36, 0), (0.36, 0.08), (0.30, 0.12), (0, 0.12)], WOOD_DARK, 12)
        for s in (-1, 1):
            lathe(g, (s * 0.12, 0, 0.12), [(0.09, 0), (0.075, 0.12), (0.10, 0.36), (0.09, 0.40), (0.115, 0.62)], steel, 9)
            ball(g, (s * 0.12, -0.06, 0.13), (0.09, 0.15, 0.09), dark, 8, 5, 0)
            ball(g, (s * 0.31, 0, 1.20), (0.15, 0.15, 0.13), steel, 10, 6)
            lathe(g, (s * 0.36, -0.02, 0.76), [(0.07, 0), (0.055, 0.06), (0.075, 0.24), (0.065, 0.40)], steel, 8)
            ball(g, (s * 0.36, -0.04, 0.73), (0.075, 0.08, 0.08), dark, 8, 5)
        lathe(g, (0, 0, 0.62), [(0.27, 0), (0.22, 0.14), (0.20, 0.18, (0.24, 0.35, 0.58)), (0.21, 0.24), (0.27, 0.46), (0.25, 0.62), (0.10, 0.70)], (0.24, 0.35, 0.58), 12)
        lathe(b.g("gold"), (0, 0, 0.79), [(0.225, 0), (0.235, 0.03), (0.225, 0.07)], WHITE, 12)
        with b.at((0, -0.24, 1.08)):
            plate(b, "gold", [(x * 0.1, z * 0.1) for x, z in ((0, 1.4), (0.3, 0.3), (1.2, 0), (0.3, -0.3), (0, -1.4), (-0.3, -0.3), (-1.2, 0), (-0.3, 0.3))], 0.04, -0.035)
        lathe(g, (0, 0, 1.34), [(0.14, 0), (0.17, 0.06), (0.175, 0.20), (0.13, 0.33), (0, 0.38)], steel, 12)
        for i in range(-2, 3):      # the slit to look through
            a = i * 0.36
            block(b, "paint", (math.sin(a) * 0.17, -math.cos(a) * 0.17, 1.52), (0.066, 0.02, 0.04), a, color=(0.10, 0.10, 0.14))
        for y, z, r in ((0.0, 1.76, 0.07), (0.07, 1.84, 0.10), (0.18, 1.82, 0.10), (0.27, 1.74, 0.07)):
            ball(b.g("paint"), (0, y, z), (0.055, r, r), RED, 8, 5)


def armchair(b, at, turn, cloth=RED):
    with b.at(at, turn):
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box("timber", (sx * 0.34, sy * 0.30, 0.09), (0.10, 0.10, 0.18), 0.02)
            b.box("paint", (sx * 0.38, -0.02, 0.42), (0.17, 0.74, 0.50), 0.06, color=cloth, shade=0.92)
        b.box("paint", (0, 0, 0.29), (0.72, 0.74, 0.24), 0.05, color=cloth, shade=0.85)
        b.box("paint", (0, -0.05, 0.45), (0.60, 0.64, 0.14), 0.06, color=cloth, shade=1.1)
        b.box("paint", (0, 0.33, 0.66), (0.80, 0.18, 0.88), 0.08, tilt=(-0.10, 0), color=cloth)
        b.box("timber", (0, 0.39, 1.12), (0.94, 0.16, 0.12), 0.04, tilt=(-0.10, 0))
        for s in (-1, 1):
            b.box("timber", (s * 0.42, 0.34, 0.60), (0.10, 0.16, 1.0), 0.03, tilt=(-0.10, 0))
        for s in (-1, 1):
            lathe(b.g("gold"), (s * 0.38, -0.39, 0.56), [(0, 0), (0.035, 0.03), (0, 0.06)], WHITE, 6)


def cat(b, at, turn):
    """Asleep, as ever."""
    fur, dark, pale = (0.92, 0.62, 0.32), (0.76, 0.44, 0.22), (0.98, 0.90, 0.78)
    with b.at(at, turn):
        g = b.g("paint")
        lathe(g, (0, 0, 0), [(0.36, 0), (0.42, 0.04), (0.40, 0.09), (0.30, 0.10), (0, 0.07)], NAVY, 14, 0.8)
        ball(g, (0.02, 0.03, 0.16), (0.25, 0.20, 0.13), fur, 12, 7)
        for i in (-1, 0, 1):
            ball(g, (0.06 + i * 0.09, 0.05, 0.225 - abs(i) * 0.014), (0.022, 0.14, 0.07), dark, 6, 4)
        ball(g, (-0.20, -0.07, 0.18), (0.115, 0.105, 0.095), fur, 11, 6)
        ball(g, (-0.24, -0.14, 0.155), (0.055, 0.045, 0.04), pale, 7, 4)
        for s in (-1, 1):
            lathe(g, (-0.20 + s * 0.06, -0.05, 0.25), [(0.04, 0), (0, 0.075)], dark, 4, 0.2)
        g.paint = fur
        tube(g, [(0.24, 0.0, 0.13), (0.24, -0.16, 0.12), (0.08, -0.23, 0.12), (-0.08, -0.21, 0.12)], [0.045, 0.05, 0.045, 0.03], 7, (0.9, 1, 1, 1))


def bench(b, at, turn, long):
    with b.at(at, turn):
        b.box("timber", (0, 0, 0.44), (long, 0.40, 0.09), 0.03)
        for s in (-1, 1):
            b.box("timber", (s * (long / 2 - 0.25), 0, 0.2), (0.10, 0.34, 0.40), 0.02)
        b.beam((-long / 2 + 0.25, 0, 0.18), (long / 2 - 0.25, 0, 0.18), 0.07)


def mug(b, x, y, z, tint=WOOD):
    lathe(b.g("paint"), (x, y, z), [(0.075, 0), (0.07, 0.17), (0.055, 0.17), (0.055, 0.14, WHITE), (0.0, 0.17)], tint, 9)
    b.box("paint", (x + 0.095, y, z + 0.085), (0.04, 0.03, 0.10), 0.01, color=tint, shade=0.8)


def long_table(b, at, turn):
    """Where parties are made up: mugs, bread, dice and a helmet that is in the way."""
    with b.at(at, turn):
        b.box("timber", (0, 0, 0.78), (3.4, 1.05, 0.11), 0.04)
        for s in (-1, 1):
            b.box("timber", (s * 1.3, 0, 0.06), (0.16, 0.9, 0.12), 0.03)
            b.box("timber", (s * 1.3, 0, 0.42), (0.14, 0.5, 0.66), 0.03)
        b.beam((-1.3, 0, 0.32), (1.3, 0, 0.32), 0.10)
        z = 0.835
        flat(b, rect(-1.72, -0.2, 1.72, 0.2), z + 0.004, WHITE, "cloth")
        for s in (-1, 1):
            flat(b, rect(-1.72, s * 0.2 - 0.02, 1.72, s * 0.2 + 0.02), z + 0.007, WHITE, "timber2")
            quad(b.g("cloth"), [(s * 1.715, -0.2, z), (s * 1.715, 0.2, z), (s * 1.715, 0.2, z - 0.3), (s * 1.715, -0.2, z - 0.3)], (s, 0, 0), (1, 1, 0.9, 0.9))
            quad(b.g("timber2"), [(s * 1.72, -0.2, z - 0.25), (s * 1.72, 0.2, z - 0.25), (s * 1.72, 0.2, z - 0.3), (s * 1.72, -0.2, z - 0.3)], (s, 0, 0))
        mug(b, -1.25, -0.33, z); mug(b, -0.65, 0.36, z, CLAY); mug(b, 0.85, -0.36, z); mug(b, 1.30, 0.34, z)
        lathe(b.g("paint"), (-0.15, -0.02, z), [(0.12, 0), (0.24, 0.03), (0.22, 0.03), (0, 0.02)], (0.52, 0.55, 0.60), 14)
        for i in range(3):
            ball(b.g("paint"), (-0.24 + i * 0.09, -0.02 + 0.03 * (i % 2), z + 0.07), (0.07, 0.11, 0.06), (0.86, 0.60, 0.32), 9, 5)
        lathe(b.g("paint"), (0.38, 0.05, z), [(0.09, 0), (0.12, 0.12), (0.07, 0.26), (0.085, 0.32), (0.06, 0.32), (0, 0.2)], CLAY, 10)
        candle(b, (0.70, 0.02, z), 0.2, 0.045)
        lathe(b.g("paint"), (-1.0, 0.12, z), [(0.17, 0), (0.18, 0.03), (0.16, 0.04), (0.16, 0.12), (0.11, 0.21), (0, 0.24)], (0.48, 0.53, 0.61), 12)       # the helmet
        block(b, "paint", (-1.0, 0.12, z + 0.17), (0.03, 0.34, 0.14), color=GOLD)
        for x, y, a in ((0.10, -0.35, 0.3), (0.20, -0.40, 0.9)):
            b.box("paint", (x, y, z + 0.03), (0.06, 0.06, 0.06), 0.012, a, color=CREAM)
        for i in range(3):
            block(b, "paint", (0.05 + i * 0.07, 0.38, z + 0.004 + i * 0.004), (0.10, 0.15, 0.004), -0.3 + i * 0.3, color=(RED, CREAM, NAVY)[i])
        bench(b, (0, -0.95, 0), 0.0, 3.0)
        bench(b, (0, 0.95, 0), 0.03, 3.0)


def travel_corner(b, at, facing):
    """A window seat, and the things of somebody who leaves at dawn."""
    with b.at(at, facing):
        b.box("planks", (0, -0.36, 0.22), (2.7, 0.60, 0.40), 0.02)
        b.box("timber", (0, -0.37, 0.44), (2.8, 0.68, 0.07), 0.03)
        for i in range(3):
            b.box("paint", ((i - 1) * 0.88, -0.37, 0.53), (0.86, 0.60, 0.13), 0.05, color=(NAVY, RED, NAVY)[i], shade=1.12)
        # pack with a rolled blanket
        with b.at((0.72, -0.40, 0.59), 0.25):
            b.box("paint", (0, 0, 0.24), (0.46, 0.30, 0.48), 0.08, color=LEATHER, shade=1.15)
            b.box("paint", (0, -0.17, 0.34), (0.48, 0.07, 0.24), 0.03, color=LEATHER, shade=0.92)
            b.box("paint", (0, -0.17, 0.12), (0.30, 0.08, 0.16), 0.03, color=LEATHER)
            b.box("gold", (0, -0.215, 0.25), (0.07, 0.03, 0.06), 0.01)
            b.box("paint", (0, 0, 0.55), (0.60, 0.19, 0.18), 0.07, color=FOREST, shade=1.2)
            for s in (-1, 1):
                b.box("paint", (s * 0.17, 0, 0.55), (0.05, 0.205, 0.195), 0.06, color=WOOD_DARK)
        for x, turn in ((-0.55, 0.15), (-0.30, -0.1)):      # boots under it
            with b.at((x, -0.88, 0), turn):
                b.box("paint", (0, 0.05, 0.17), (0.16, 0.17, 0.32), 0.04, color=LEATHER)
                b.box("paint", (0, -0.04, 0.06), (0.16, 0.32, 0.11), 0.04, color=LEATHER, shade=0.85)
                b.box("paint", (0, 0.05, 0.32), (0.18, 0.19, 0.06), 0.02, color=WOOD_PALE)
        scroll(b, (-0.62, -0.38, 0.59), 0.4, 0.3)


def sconce(b, at, facing):
    with b.at(at, facing):
        g, glow = b.g("paint"), b.g("glow")
        b.box("gold", (0, -0.02, 0), (0.12, 0.05, 0.34), 0.012)
        g.paint = IRON
        tube(g, [(0, -0.02, -0.02), (0, -0.18, -0.06), (0, -0.28, 0.04)], [0.025, 0.022, 0.02], 5, (0.9, 1, 1))
        lantern(g, glow, (0, -0.28, 0.06), 0.72)


def chest(b, at, turn):
    with b.at(at, turn):
        b.box("planks", (0, 0, 0.24), (0.95, 0.60, 0.44), 0.03)
        for i in range(4):
            a0, a1 = math.pi * i / 4, math.pi * (i + 1) / 4
            quad(b.g("planks"), [(-0.475, -math.cos(a0) * 0.30, 0.46 + math.sin(a0) * 0.2), (0.475, -math.cos(a0) * 0.30, 0.46 + math.sin(a0) * 0.2), (0.475, -math.cos(a1) * 0.30, 0.46 + math.sin(a1) * 0.2), (-0.475, -math.cos(a1) * 0.30, 0.46 + math.sin(a1) * 0.2)], (0, -math.cos((a0 + a1) / 2), 1), (0.9, 0.9, 1, 1) if i < 2 else (1, 1, 0.9, 0.9))
        for s in (-1, 1):
            plate_pts = [(0.30, 0.46)] + [(math.cos(math.pi * i / 6) * 0.30, 0.46 + math.sin(math.pi * i / 6) * 0.2) for i in range(1, 7)]
            with b.at((s * 0.475, 0, 0), RIGHT if s > 0 else LEFT):
                plate(b, "paint", plate_pts, 0.01, 0, color=WOOD)
        for x in (-0.36, 0, 0.36):
            b.box("paint", (x, 0, 0.27), (0.09, 0.64, 0.50), 0.02, color=IRON, shade=1.4)
            for i in range(4):
                a0, a1 = math.pi * i / 4, math.pi * (i + 1) / 4
                b.beam((x, -math.cos(a0) * 0.31, 0.46 + math.sin(a0) * 0.21), (x, -math.cos(a1) * 0.31, 0.46 + math.sin(a1) * 0.21), 0.05, "gold")
        b.box("gold", (0, -0.33, 0.42), (0.16, 0.05, 0.18), 0.02)


def potted(b, at, seed, size=1.0):
    """A round bush in a clay pot."""
    rng = random.Random(seed)
    with b.at(at):
        g = b.g("paint")
        lathe(g, (0, 0, 0), [(0.21 * size, 0), (0.31 * size, 0.38 * size), (0.36 * size, 0.38 * size), (0.37 * size, 0.50 * size), (0.31 * size, 0.50 * size), (0.30 * size, 0.44 * size, SOIL), (0, 0.44 * size)], CLAY, 12)
        for z, r, n in ((0.50, 0.30, 12), (0.74, 0.27, 11), (0.98, 0.16, 7)):
            plants(g, (0, 0, z * size), 0.30 * size, rng, n, [PETALS[seed % 5]] if z > 0.6 else None, (r * size, r * size))


def inside_guild():
    b = Building()
    shell(b)
    # The way in: a mat, a step out into the light, a lantern on either side
    b.box("paint", (0, -D - 0.56, -0.105), (3.5, 1.15, 0.24), 0.04, color=MARBLE_DARK, shade=0.92)
    b.box("paint", (0, -7.36, 0.014), (2.9, 1.75, 0.028), 0.01, color=(0.60, 0.42, 0.26))
    b.box("paint", (0, -7.36, 0.018), (2.6, 1.45, 0.028), 0.01, color=(0.72, 0.53, 0.33))
    for s in (-1, 1):
        x = s * 2.0
        b.box("paint", (x, -D - 0.05, 0.38), (0.44, 0.44, 0.76), 0.05, color=MARBLE)
        b.box("paint", (x, -D - 0.05, 0.80), (0.56, 0.56, 0.10), 0.03, color=MARBLE)
        lantern(b.g("paint"), b.g("glow"), (x, -D - 0.05, 0.87), 0.62)
    rug(b, -1.45, -6.2, 1.45, 3.05)
    for y in (-4.6, -1.6, 1.4):
        star(b, 0, y, 0.62, 0.040)
        star(b, 0, y, 0.26, 0.043, "cloth", 4)

    desk(b)
    with b.at((0, D, 0)):
        for s in (-1, 1):       # two old swords, points down, and the arms over them
            keep = b.place
            b.place = keep @ Matrix.Translation((-s * 0.66, -0.07 - 0.03 * s, 1.72)) @ Matrix.Rotation(s * 0.60, 4, "Y") @ Matrix.Scale(1.5, 4)
            sword(b, (0, 0, 0), 1.52, 0, RED, (0.50, 0.55, 0.64))
            b.place = keep
        crest(b, (0, -0.16, 2.72), FRONT, 0.66, NAVY, swords=False)
        for s in (-1, 1):
            hanging(b, (s * 1.45, -0.02, 3.72), FRONT, 0.74, 1.75)
    quest_board(b, (4.42, D, 0), FRONT)
    tall_window(b, (-4.4, D, 2.45), FRONT)
    tall_window(b, (8.7, D, 2.45), FRONT)
    for x, seed in ((-9.65, 5), (-7.85, 9)):
        bookcase(b, (x, D - 0.02, 0), FRONT, 1.72, 2.75, seed)
    with b.at((-9.0, D - 0.28, 2.87)):       # on top of the books
        scroll(b, (-0.9, 0, 0), 0.6, 0.2, 0.06); scroll(b, (-0.8, 0.02, 0.1), 0.5, -0.1, 0.05, NAVY)
        lathe(b.g("paint"), (0.9, 0, 0), [(0.13, 0), (0.12, 0.04), (0.03, 0.07), (0.03, 0.16)], WOOD_DARK, 10)       # a globe
        ball(b.g("paint"), (0.9, 0, 0.36), (0.22, 0.22, 0.22), (0.46, 0.66, 0.78), 12, 8)
        for a, z, r in ((-1.9, 0.42, 0.10), (-0.9, 0.32, 0.12), (-1.4, 0.26, 0.07)):
            ball(b.g("paint"), (0.9 + math.cos(a) * 0.145, math.sin(a) * 0.145, z), (r, r, r), (0.60, 0.72, 0.40), 8, 5)
        book(b, (0.25, 0, 0), (0.4, 0.3, 0.09), 0.2, RED); book(b, (0.27, 0, 0.09), (0.36, 0.28, 0.08), -0.1, NAVY)

    with b.at((-W, 2.0, 0), RIGHT):
        hearth(b, (0, 0, 0), FRONT)
        boar_head(b, (0, -0.63, 3.02), FRONT, 1.05)
    rug(b, -8.95, 0.55, -6.6, 3.45, ground="cloth2")
    armchair(b, (-7.25, 3.35, 0), -0.75)
    armchair(b, (-7.25, 0.75, 0), -2.35)
    cat(b, (-8.35, 2.45, 0.03), 0.9)

    tall_window(b, (-W, 6.0, 2.45), RIGHT)
    with b.at((-9.7, 5.5, 0), 0.1):         # a small table for reading
        lathe(b.g("paint"), (0, 0, 0), [(0.28, 0), (0.26, 0.05), (0.07, 0.10), (0.06, 0.58), (0.20, 0.64), (0.50, 0.66), (0.50, 0.72), (0, 0.72)], WOOD, 14)
        candle(b, (0.24, 0.2, 0.72), 0.22, 0.045)
        book(b, (-0.12, -0.08, 0.72), (0.36, 0.46, 0.09), 0.5, FOREST); book(b, (-0.10, -0.06, 0.81), (0.30, 0.40, 0.07), 0.2, OCHRE)
    stool(b, (-8.75, 5.35, 0), 0, NAVY)

    weapon_rack(b, (-W, -2.0, 0), RIGHT)
    with b.at((-W, -2.0, 0), RIGHT):
        wolf_head(b, (0, -0.02, 3.05), FRONT, 1.0)
        round_shield(b, (-1.15, -0.02, 2.85), 0.42, (NAVY, CREAM))
        round_shield(b, (1.15, -0.02, 2.95), 0.42, (RED, OCHRE))
    tall_window(b, (-W, -6.0, 2.45), RIGHT)
    travel_corner(b, (-W, -6.0, 0), RIGHT)

    rug(b, -7.8, -5.2, -3.2, -1.2, ground="cloth2")
    map_table(b, (-5.5, -3.2, 0.02))
    long_table(b, (7.0, -1.6, 0), math.pi / 2)

    armour(b, (7.35, 7.2, 0), 0.45)
    chest(b, (8.75, 7.35, 0), 0.0)
    with b.at((10.05, 7.15, 0)):
        barrel(b.g("paint"), None, None)
        for i, (dx, dy) in enumerate(((-0.12, 0.05), (0.08, 0.12), (0.12, -0.10), (-0.05, -0.12))):     # practice swords
            b.beam((dx * 0.6, dy * 0.6, 0.6), (dx * 1.6, dy * 1.4, 1.42), 0.055, "timber")
            b.box("timber", (dx * 1.45, dy * 1.28, 1.24), (0.24, 0.06, 0.05), 0.015, i * 0.7)
    potted(b, (2.75, 7.3, 0), 4, 0.95)
    potted(b, (-5.75, 7.35, 0), 8, 0.85)
    potted(b, (10.25, -7.2, 0), 6, 0.9)

    # Lanterns on the pillars
    sconce(b, (-6.6, D - 0.23, 2.35), FRONT)
    for y in (4.0, 0.0, -4.0):
        sconce(b, (-W + 0.23, y, 2.35), RIGHT)
    b.export("inside_guild")


if __name__ == "__main__":
    inside_guild()
