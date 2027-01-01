"""The inn of Ravenfall -> assets/buildings/tavern.glb
  Blender --background --factory-startup --python assets/source/make_tavern.py

Three storeys that step in, each under a skirt of dark red tiles; a gabled taproom wing, two balconies, a porch
with lanterns, a mug as a sign and a beer garden. Colours, lights, smoke: scripts/world/tavern.gd.
In the town the camera sees the front and the left side. Pieces: town_kit.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *
from make_town import barrel

GREEN, GOLD, FOAM = (0.30, 0.50, 0.36), (0.95, 0.70, 0.22), (0.99, 0.97, 0.91)
LAMP = 1.15


def skirt(b, inner, outer, top, low, cuts, vol=""):
    """Tiles round a storey. inner, outer: (x0, y0, x1, y1) of the upper and lower edge. cuts: side -> (from, to),
    the part of a side that is there (None = up to the corner's mitre); a side left out has no tiles."""
    ix0, iy0, ix1, iy1 = inner
    ox0, oy0, ox1, oy1 = outer
    corners = {"front": ((ix0, iy0), (ix1, iy0), (ox0, oy0), (ox1, oy0), (0, -1)), "right": ((ix1, iy0), (ix1, iy1), (ox1, oy0), (ox1, oy1), (1, 0)),
               "back": ((ix1, iy1), (ix0, iy1), (ox1, oy1), (ox0, oy1), (0, 1)), "left": ((ix0, iy1), (ix0, iy0), (ox0, oy1), (ox0, oy0), (-1, 0))}
    rows, thick = 5, 0.16
    def height(t):
        return top + (low - top) * t + 0.16 * t ** 3 - 0.06 * math.sin(math.pi * t)
    for side, (start, stop) in cuts.items():
        a, c, oa, oc, n = corners[side]
        axis = 0 if n[0] == 0 else 1
        def line(u0, u1, given):
            """Points down one end of the side: along the mitre, or straight at a cut."""
            pts = []
            for j in range(rows + 1):
                t = j / rows
                p = [u0[k] + (u1[k] - u0[k]) * t for k in (0, 1)]
                if given is not None:
                    p[axis] = given
                pts.append(V((p[0], p[1], height(t))))
            return pts
        left, right = line(a, oa, start), line(c, oc, stop)
        out = V((n[0] * abs(low - top), n[1] * abs(low - top), 1.4))
        g = b.g("roof", vol)
        for j in range(rows):
            for q, o, s in (([left[j], right[j], right[j + 1], left[j + 1]], out, 1), ([p - UP * thick for p in (left[j], right[j], right[j + 1], left[j + 1])], -out, 0.5)):
                quad(g, q, o, (s,) * 4)
        quad(g, [left[-1], right[-1], right[-1] - UP * thick, left[-1] - UP * thick], (n[0], n[1], 0), (0.85, 0.85, 0.65, 0.65))
        for pts, given, away in ((left, start, -1), (right, stop, 1)):
            d = V((a[0] - c[0], a[1] - c[1], 0)).normalized() * -away
            if given is not None:       # a board closes the cut end
                for p, q in zip(pts, pts[1:]):
                    b.beam(p - UP * 0.07, q - UP * 0.07, 0.2, vol=vol)
            else:                       # tiles over the mitre (once for the two sides that meet)
                if away == 1:
                    g.paint = WHITE
                    tube(g, [p - UP * 0.02 for p in pts[:-1]] + [pts[-1] + (pts[-1] - pts[-2]) * 0.1], [0.13] * (rows + 1), 6, (1, 0.93, 1, 0.93, 1, 0.95))


def flowers(b, at, w, seed, vol=""):
    """A box of flowers against a wall that faces -Y; `at` is the middle of its back."""
    rng = random.Random(seed)
    x, y, z = at
    b.box("planks", (x, y - 0.15, z), (w, 0.3, 0.26), 0.03, vol=vol)
    n = max(2, round(w / 0.33))
    for i in range(n):
        plants(b.g("paint", vol), (x + (i + 0.5 - n / 2) * w / n, y - 0.17, z + 0.1), 0.25, rng, 4, None, (0.15, 0.09))
    n = round(w / 0.17)
    for i in range(n):
        q = rng.uniform(0.08, 0.105)
        lathe(b.g("paint", vol), (x + (i + 0.5 - n / 2) * w / n, y - 0.17 + rng.uniform(-0.12, 0.08), z + rng.uniform(0.22, 0.33)), [(q * 0.6, 0), (q, q * 0.7), (0, q * 1.5)], PETALS[(seed + i % 2 * 2) % len(PETALS)], 5, 0.7)


def inn_window(b, at, facing=FRONT, w=0.9, h=1.0, box_of=None, panes=(2, 2), vol=""):
    """A window with green shutters, and flowers if `box_of` gives a seed."""
    window(b, at, facing, w, h, panes=panes, vol=vol)
    with b.at(at, facing):
        sw = w * 0.44
        for s in (-1, 1):
            x = s * (w / 2 + 0.14 + sw / 2)
            b.box("paint", (x, -0.08, 0), (sw, 0.07, h + 0.06), 0.02, vol=vol, color=GREEN)
            for z in (-0.32, 0.32):
                b.box("paint", (x, -0.12, z * h), (sw - 0.04, 0.06, 0.1), 0.015, vol=vol, color=GREEN, shade=0.78)
        if box_of is not None:
            flowers(b, (0, -0.13, -h / 2 - 0.25), w + 0.25, box_of, vol)


def mug(b, at, s, vol="sign", facing=FRONT, small=False):
    """A foaming tankard; `at` is its foot, the handle to the right."""
    with b.at(at, facing):
        lathe(b.g("paint", vol), (0, 0, 0), [(0.33 * s, 0), (0.33 * s, 0.8 * s)] if small else [(0.33 * s, 0), (0.36 * s, 0.05 * s), (0.34 * s, 0.12 * s, IRON), (0.35 * s, 0.2 * s, IRON), (0.33 * s, 0.2 * s), (0.31 * s, 0.68 * s), (0.33 * s, 0.68 * s, IRON), (0.33 * s, 0.77 * s, IRON), (0.31 * s, 0.77 * s), (0.32 * s, 0.86 * s)], GOLD, 12, 0.4, 0.1)
        rng = random.Random(3)
        g = b.g("paint", vol)
        if small:
            lathe(g, (0, 0, 0.8 * s), [(0.33 * s, 0), (0.38 * s, 0.14 * s), (0.2 * s, 0.34 * s), (0, 0.36 * s)], FOAM, 7, 0.9)
            b.box("paint", (0.42 * s, 0, 0.45 * s), (0.22 * s, 0.1 * s, 0.5 * s), 0.01, vol=vol, color=GOLD)
            return
        for i in range(8):
            a, r = i * math.tau / 7, (0.22 if i < 7 else 0) * s
            q = rng.uniform(0.15, 0.19) * s
            lathe(g, (math.cos(a) * r, math.sin(a) * r, 0.80 * s + (0.08 * s if i == 7 else 0)), [(q * 0.8, 0), (q, q * 0.5), (q * 0.75, q * 1.1), (0, q * 1.4)], FOAM, 7, 0.9)
        lathe(g, (-0.27 * s, -0.12 * s, 0.56 * s), [(0.0, 0), (0.075 * s, 0.06 * s), (0.07 * s, 0.3 * s)], FOAM, 7, 0.9)
        g.paint = GOLD
        tube(g, [V((0.28, 0, 0.68)) * s, V((0.54, 0, 0.66)) * s, V((0.60, 0, 0.42)) * s, V((0.50, 0, 0.18)) * s, V((0.30, 0, 0.18)) * s], [0.055 * s] * 5, 6, (0.9, 1, 0.95, 0.85, 0.8))


def hanging_lamp(b, at, size=0.8, vol="porch"):
    """`at`: where its ring hangs."""
    x, y, z = at
    lantern(b.g("paint", vol), b.g("glow", vol), (x, y, z - 0.74 * size), size)


def string_of_lights(b, a, c, sag, n, vol):
    """Little lamps on a cord."""
    a, c = V(a), V(c)
    pts = [a.lerp(c, i / n) - UP * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]
    g = b.g("paint", vol)
    g.paint = (0.3, 0.22, 0.17)
    tube(g, pts, [0.018] * (n + 1), 3, [0.9] * (n + 1))
    for i, p in enumerate(pts[1:-1]):
        lathe(b.g("glass", vol), p - UP * 0.19, [(0.0, 0), (0.07, 0.05), (0.075, 0.1), (0.03, 0.17)], ((1.0, 0.80, 0.42), (1.0, 0.62, 0.36))[i % 2], 6, 0.8)


def lying_barrel(b, at, s, vol):
    """Head to the left, where the street sees it."""
    g = b.g("paint", vol)
    g.place = b.place @ Matrix.Translation(V(at)) @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.45 * s)) @ Matrix.Diagonal((s, s, s, 1))
    barrel(g, None, None)


def standing_barrel(b, at, s, vol, turn=0.0):
    g = b.g("paint", vol)
    g.place = b.place @ Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((s, s, s, 1))
    barrel(g, None, None)


def ground_floor(b):
    b.box("stone2", (0, 0, 0.17), (13.4, 9.9, 0.34), 0.06)
    b.box("stone", (0, 0, 1.85), (13.0, 9.5, 3.1), 0.03)
    rng = random.Random(8)
    for sx, sy in ((-1, -1), (-1, 1), (1, 1)):
        for i in range(7):
            b.box("stone2", (sx * 6.5, sy * 4.75, 0.52 + i * 0.41), ((0.78, 0.5)[i % 2] + rng.uniform(0, 0.08), (0.5, 0.78)[i % 2], 0.37), 0.05)
    b.box("timber", (0, 0, 3.32), (13.1, 9.6, 0.2), 0.04)
    # The street side on the left: two arched windows, a cellar hatch, the barrels between.
    for y in (-3.0, 2.35):
        window(b, (-6.5, y, 1.75), LEFT, 1.35, 1.1, arch=True, frame="stone2", panes=(1, 1))
        with b.at((-6.5, y, 1.75), LEFT):
            for x, top in ((-0.225, 1.16), (0.225, 1.16)):
                b.box("timber", (x, -0.08, (top - 0.55) / 2), (0.07, 0.08, top + 0.55), 0.01)
            for z in (0.0, 0.55):
                b.box("timber", (0, -0.08, z), (1.35, 0.08, 0.07), 0.01)
    for i, (y, z) in enumerate(((-1.25, 0), (-0.42, 0), (0.41, 0), (-0.83, 0.71), (0.0, 0.71), (-0.42, 1.42))):
        lying_barrel(b, (-7.0, y - 0.1, 0.52 + z), 1.0, "barrels")
    for y in (-1.3, 0.3):
        b.beam((-7.3, y - 0.45, 0.08), (-7.3, y + 0.55, 0.08), 0.16, vol="barrels")
        b.beam((-6.75, y - 0.45, 0.08), (-6.75, y + 0.55, 0.08), 0.16, vol="barrels")
    # Front: the door in a stone arch and a wide window beside it.
    b.box("stone2", (-0.35, -5.45, 0.13), (3.4, 1.5, 0.26), 0.05)
    with b.at((-0.35, -4.75, 0.26)):
        for s in (-1, 1):
            for i in range(5):
                b.box("stone2", (s * 1.2, -0.08, 0.22 + i * 0.42), ((0.44, 0.34)[i % 2], 0.36, 0.4), 0.05)
        for i in range(9):
            a = math.pi * i / 8
            b.box("stone2", (math.cos(a) * 1.22, -0.08, 2.05 + math.sin(a) * 0.72), (0.42, 0.36, 0.36), 0.05, tilt=(0, -(a - math.pi / 2) * 0.8))
        for s in (-1, 1):
            for i in range(4):
                x = s * (0.13 + i * 0.245)
                h = 2.05 + 0.56 * math.sqrt(1 - (x / 1.1) ** 2)
                b.box("planks", (x, -0.08, h / 2), (0.235, 0.12, h), 0.015, shade=(1, 0.9, 0.97, 0.88)[i])
            for z in (0.45, 1.75):
                b.box("paint", (s * 0.5, -0.16, z), (0.9, 0.04, 0.09), 0.015, color=IRON)
            quad(b.g("glow"), [(s * 0.5 - 0.22, -0.155, 1.0), (s * 0.5 + 0.22, -0.155, 1.0), (s * 0.5 + 0.22, -0.155, 1.5), (s * 0.5 - 0.22, -0.155, 1.5)], (0, -1, 0))
            b.box("timber", (s * 0.5, -0.17, 1.25), (0.05, 0.05, 0.5), 0.01)
            b.box("timber", (s * 0.5, -0.17, 1.25), (0.44, 0.05, 0.05), 0.01)
            b.box("gold", (s * 0.12, -0.2, 0.95), (0.06, 0.08, 0.36), 0.02)
    window(b, (-4.1, -4.75, 1.65), FRONT, 2.2, 1.25, panes=(4, 2))


def upper_floors(b):
    skirt(b, (-5.0, -5.55, 5.0, 3.75), (-6.95, -7.55, 6.95, 5.2), 4.35, 3.3, {"left": (None, None), "back": (None, None), "front": (None, 2.35), "right": (-2.0, None)}, "porch")
    b.box("wall", (0, 0, 3.8), (10.0, 7.5, 1.2), 0.02, vol="mid")
    storey(b, 10.0, 7.5, 4.2, 2.75, (5, 3), vol="mid")
    skirt(b, (-3.5, -2.75, 3.5, 2.75), (-5.45, -4.3, 5.45, 4.3), 7.75, 6.85, {"left": (None, None), "back": (None, None), "front": (None, None), "right": (None, None)}, "mid")
    storey(b, 7.0, 5.5, 7.6, 2.45, (3, 3), vol="top")
    gable_roof(b, (0, 0, 10.05), 7.0, 5.5, 3.0, over=0.6, sag=0.16, kick=0.26, thick=0.24, vol="top", hip=0.7)
    # Windows with green shutters on the sides the town sees.
    for y in (-1.95, 1.95):
        inn_window(b, (-5.0, y, 5.65), LEFT, 0.95, 1.1, 3 + int(y), vol="mid")
    inn_window(b, (-3.5, 0, 8.95), LEFT, 1.0, 1.1, 6, vol="top")
    window(b, (-3.5, 0, 11.0), LEFT, 0.6, 0.6, vol="top")
    window(b, (5.0, 1.2, 5.65), RIGHT, 0.95, 1.1, vol="mid")
    window(b, (3.5, 0, 8.95), RIGHT, 1.0, 1.1, vol="top")
    inn_window(b, (-3.95, -3.75, 5.7), FRONT, 0.9, 1.0, vol="mid")
    door(b, (-1.95, -3.75, 4.45), color=GREEN, w=1.15, h=1.95, steps=0, vol="mid")
    inn_window(b, (0.35, -3.75, 5.7), FRONT, 0.9, 1.0, vol="mid")
    for x in (-2.3, 2.3):
        inn_window(b, (x, -2.75, 8.95), FRONT, 0.85, 1.0, int(x) + 7, vol="top")
    door(b, (0, -2.75, 7.9), color=GREEN, w=1.05, h=1.8, steps=0, vol="top")
    dormer(b, (0, -2.0, 10.75), w=1.5, h=1.15, vol="top")
    flowers(b, (0, -2.1, 10.98), 0.95, 4, "top")
    chimney(b, (2.3, 0.6, 11.2), 3.0, 1.15, vol="chimney", pots=2, seed=4)


def balconies(b):
    # Over the porch: a deck the width of the front, up to the wing.
    b.box("planks", (-1.35, -4.65, 4.36), (7.2, 1.8, 0.14), 0.02, vol="porch")
    z = 4.42
    railing(b, (-4.9, -5.5, z), (2.2, -5.5, z), 0.8, 0.3, "porch")
    railing(b, (-4.9, -5.5, z), (-4.9, -3.85, z), 0.8, 0.3, "porch")
    for x in (-4.9, -2.55, -0.15, 2.2):
        b.box("timber", (x, -5.5, z + 0.48), (0.2, 0.2, 1.0), 0.04, vol="porch")
        b.box("timber", (x, -5.5, z + 1.0), (0.28, 0.28, 0.08), 0.03, vol="porch")
    for i, x in enumerate((-3.72, -1.35, 1.0)):       # flower boxes on the rail
        flowers(b, (x, -5.55, z + 0.62), 1.5, i, "porch")
    # The small one before the attic door, on brackets.
    b.box("planks", (0, -3.65, 7.84), (3.0, 1.9, 0.14), 0.02, vol="top")
    b.box("timber", (0, -4.58, 7.80), (3.1, 0.16, 0.24), 0.03, vol="top")
    for s in (-1, 1):
        b.beam((s * 1.3, -3.75, 6.75), (s * 1.3, -4.5, 7.72), 0.18, vol="top")
        railing(b, (s * 1.45, -4.52, 7.9), (s * 1.45, -2.9, 7.9), 0.8, 0.3, "top")
        b.box("timber", (s * 1.45, -4.52, 8.4), (0.18, 0.18, 1.0), 0.04, vol="top")
        hanging_lamp(b, (s * 1.45, -4.52, 9.52), 0.75, "top")
    railing(b, (-1.45, -4.52, 7.9), (1.45, -4.52, 7.9), 0.8, 0.3, "top")
    # A quilt airing over the rail.
    g = b.g("paint", "top")
    for i in range(4):
        for j in range(4):
            g.paint = ((0.86, 0.40, 0.36), (0.97, 0.92, 0.80), (0.42, 0.58, 0.72))[(i + j) % 3]
            x0, z0 = -1.05 + i * 0.24, 8.16 + j * 0.15
            quad(g, [(x0, -4.63, z0), (x0 + 0.24, -4.63, z0), (x0 + 0.24, -4.63, z0 + 0.15), (x0, -4.63, z0 + 0.15)], (0, -1, 0), (0.9, 0.9, 1, 1))
    b.box("paint", (-0.57, -4.54, 8.76), (0.96, 0.22, 0.04), 0.01, vol="top", color=(0.97, 0.92, 0.80))


def porch(b):
    b.box("planks", (-2.25, -6.05, 0.07), (8.7, 2.5, 0.14), 0.03)
    for x in (-6.35, -3.95, -1.9, 1.2):
        b.box("stone2", (x, -7.15, 0.16), (0.46, 0.46, 0.34), 0.05, vol="porch")
        b.box("timber", (x, -7.15, 1.7), (0.26, 0.26, 2.9), 0.05, vol="porch")
        for s in (-1, 1):
            if x + s * 0.6 > -6.5:
                b.beam((x + s * 0.06, -7.15, 2.35), (x + s * 0.65, -7.15, 3.0), 0.14, vol="porch")
    b.beam((-6.6, -7.15, 3.1), (2.3, -7.15, 3.1), 0.24, vol="porch")
    b.beam((-6.35, -7.15, 3.1), (-6.35, -4.8, 3.1), 0.2, vol="porch")
    for x in (-1.9, 1.2):       # these two give the light (tavern.gd)
        b.beam((x, -7.15, 2.85), (x, -7.62, 2.85), 0.1, vol="porch")
        hanging_lamp(b, (x, -7.55, 2.80), LAMP)
    string_of_lights(b, (-6.35, -7.35, 2.95), (-3.95, -7.35, 2.95), 0.25, 7, "porch")
    string_of_lights(b, (-3.95, -7.35, 2.95), (-1.9, -7.35, 2.95), 0.22, 6, "porch")
    string_of_lights(b, (-1.9, -7.35, 2.95), (1.2, -7.35, 2.95), 0.28, 9, "porch")
    # A bench and two barrels to stand at.
    b.box("planks", (-4.1, -5.45, 0.5), (2.2, 0.45, 0.09), 0.02)
    for s in (-1, 1):
        b.box("timber", (-4.1 + s * 0.85, -5.45, 0.24), (0.12, 0.4, 0.46), 0.03)
    standing_barrel(b, (-5.2, -6.45, 0.12), 1.0, "porch")
    mug(b, (-5.2, -6.45, 0.97), 0.34, "porch", LEFT, small=True)


def wing(b):
    """The taproom, a gable to the street."""
    cx, w = 4.4, 4.1
    b.box("stone2", (cx, -5.6, 0.17), (w + 0.35, 3.2, 0.34), 0.06, vol="wing")
    b.box("stone", (cx, -5.4, 1.8), (w, 3.3, 3.2), 0.03, vol="wing")
    rng = random.Random(5)
    for s in (-1, 1):
        for i in range(7):
            b.box("stone2", (cx + s * w / 2, -7.05, 0.52 + i * 0.41), ((0.66, 0.44)[i % 2] + rng.uniform(0, 0.08), (0.44, 0.66)[i % 2], 0.37), 0.05, vol="wing")
        b.beam((cx + s * 1.5, -7.0, 2.8), (cx + s * 1.5, -7.32, 3.4), 0.18, vol="wing")
    window(b, (cx, -7.05, 1.6), FRONT, 2.0, 1.3, panes=(4, 3), vol="wing")
    flowers(b, (cx, -7.18, 0.72), 2.2, 1, "wing")
    awning(b, (cx, -7.05, 2.95), 2.7, 0.8, 0.42, ((0.70, 0.24, 0.20), (0.97, 0.94, 0.86)), vol="wing")
    with b.at((cx, -5.05, 0)):
        storey(b, w + 0.1, 4.6, 3.4, 2.7, (3, 3), vol="wing")
        gable_roof(b, (0, 0, 6.1), 4.6, w + 0.1, 2.7, RIGHT, 0.5, 0.1, 0.24, 0.2, vol="wing")
        inn_window(b, (0, -2.3, 4.85), FRONT, 1.3, 1.15, 5, panes=(3, 2), vol="wing")
        window(b, (0, -2.32, 7.0), FRONT, 0.55, 0.55, arch=True, vol="wing")
        window(b, (-w / 2 - 0.05, -1.35, 4.9), LEFT, 0.7, 0.95, vol="wing")
    ivy(b, (cx + 1.55, -7.08, 0.2), FRONT, 0.9, 3.2, 6, vol="wing")
    ivy(b, (cx + 1.6, -7.35, 3.3), FRONT, 0.7, 2.2, 7, vol="wing")


def sign(b):
    """A board with a tankard as big as a child, out from the corner of the wing over the garden."""
    x = 2.36
    b.beam((x, -7.3, 6.15), (x, -9.35, 6.15), 0.14, vol="sign")
    b.beam((x, -7.35, 5.35), (x, -8.25, 6.08), 0.12, vol="sign")
    b.box("gold", (x, -9.42, 6.15), (0.2, 0.14, 0.2), 0.05, vol="sign")
    for y in (-7.85, -9.0):
        b.box("paint", (x, y, 5.95), (0.05, 0.05, 0.34), 0.01, vol="sign", color=IRON)
    b.box("timber", (x, -8.42, 4.95), (0.13, 1.72, 1.72), 0.05, vol="sign")
    for s in (-1, 1):
        b.box("planks", (x + s * 0.06, -8.42, 4.95), (0.08, 1.46, 1.46), 0.02, vol="sign", shade=0.8)
        with b.at((x + s * 0.14, -8.42, 0), LEFT * -s):
            for z in (4.95 - 0.8, 4.95 + 0.8):
                b.box("gold", (0, 0.03, z), (1.7, 0.06, 0.07), 0.015, vol="sign")
            for q in (-1, 1):
                b.box("gold", (q * 0.8, 0.03, 4.95), (0.07, 0.06, 1.55), 0.015, vol="sign")
    mug(b, (x - 0.3, -8.46, 4.36), 1.15, "sign", LEFT)


def garden(b, at, seed, vol):
    """A round table with stools and mugs. All painted, so that the fader has one piece to look at."""
    rng = random.Random(seed)
    x, y = at
    lathe(b.g("paint", vol), (x, y, 0), [(0.36, 0), (0.34, 0.08), (0.13, 0.16), (0.10, 0.5), (0.16, 0.78), (0.3, 0.84)], WOOD_DARK, 10, 0.5)
    lathe(b.g("paint", vol), (x, y, 0.82), [(0.78, 0), (0.80, 0.04), (0.78, 0.10), (0.70, 0.10, WOOD_PALE), (0, 0.10, WOOD_PALE)], WOOD, 18, 0.3)
    for i in range(4):
        a = i * math.pi / 2 + 0.35 + rng.uniform(-0.15, 0.15)
        sx, sy = x + math.cos(a) * 1.18, y + math.sin(a) * 1.18
        for k in range(3):
            q = a + k * math.tau / 3
            b.beam((sx + math.cos(q) * 0.2, sy + math.sin(q) * 0.2, 0), (sx + math.cos(q) * 0.12, sy + math.sin(q) * 0.12, 0.5), 0.07, "paint", vol, 0.45)
        lathe(b.g("paint", vol), (sx, sy, 0.48), [(0.24, 0), (0.26, 0.05), (0.24, 0.09), (0, 0.09)], WOOD, 10, 0.3)
    mug(b, (x + 0.32, y - 0.25, 0.92), 0.30, vol, rng.uniform(-1, 1), small=True)
    mug(b, (x - 0.35, y - 0.12, 0.92), 0.30, vol, rng.uniform(1, 3), small=True)
    lathe(b.g("paint", vol), (x + 0.05, y + 0.32, 0.92), [(0.17, 0), (0.24, 0.035), (0.22, 0.035), (0, 0.02)], (0.93, 0.88, 0.78), 10, 0.3)
    for i in range(3):      # bread
        b.box("paint", (x + (i - 1) * 0.1, y + 0.32, 0.99), (0.085, 0.2, 0.11), 0.035, 0.3, vol=vol, color=(0.84, 0.58, 0.30), shade=(1, 0.93, 1)[i])


b = Building()
ground_floor(b)
upper_floors(b)
balconies(b)
porch(b)
wing(b)
sign(b)
garden(b, (-4.6, -8.95), 1, "table1")
garden(b, (4.6, -8.95), 2, "table2")
b.export("tavern")
