"""The church of Ravenfall -> assets/buildings/church.glb
  Blender --background --factory-startup --python assets/source/make_church.py

A nave with buttresses and a transept, an apse behind, a stair turret at each front corner, and before it
the bell tower: portal, rose window, open belfry, spire. Pale blocks (stone) with smooth dressed trim (wall).
The windows are leaded: every pane is cut out of the opening with a gap round it, over a dark ground.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *

# Glass: deep, as the game lights it from inside.
BLUE, RED, AMBER = (0.16, 0.32, 0.72), (0.70, 0.17, 0.17), (0.88, 0.62, 0.20)
GREEN, PALE, VIOLET = (0.20, 0.50, 0.32), (0.62, 0.74, 0.80), (0.40, 0.25, 0.62)
LEAD, DOOR = (0.16, 0.14, 0.16), (0.50, 0.32, 0.19)
BANNER, GOLD, DOVE = (0.27, 0.41, 0.70), (1.0, 0.80, 0.36), (0.97, 0.96, 0.93)
FLOOR = 0.5
EAVES = 7.0
NAVE_X, NAVE_FRONT, NAVE_BACK = 3.5, -7.3, 8.0
TOWER_Y, TOWER = -9.7, 4.5
OCTO = math.pi / 8      # turns an eight-sided lathe so that a flat side faces front


# --- pointed shapes: lists of (x, z), z from the foot of the opening ---

def pointed(w, spring, rise, n=6):
    """The outline of a pointed opening: up the left side, over the point, down the right."""
    off = (rise * rise - w * w / 4) / w
    r = w / 2 + off
    arc = [(math.sqrt(max(0, r * r - (rise * i / n) ** 2)) - off, spring + rise * i / n) for i in range(n + 1)]
    arc[-1] = (0, spring + rise)
    return [(-w / 2, 0)] + [(-x, z) for x, z in arc] + [(x, z) for x, z in arc[-2::-1]] + [(w / 2, 0)]


def circle(r, n=24, z=0.0):
    return [(math.sin(i * math.tau / n) * r, z - math.cos(i * math.tau / n) * r) for i in range(n)]


def grown(path, d, closed=False):
    """The path pushed out by d (an open path keeps its feet level)."""
    out = []
    n = len(path)
    for i, (x, z) in enumerate(path):
        a = path[(i - 1) % n] if closed or i else None
        c = path[(i + 1) % n] if closed or i < n - 1 else None
        normals = []
        for p, q in ((a, (x, z)), ((x, z), c)):
            if p and q:
                dx, dz = q[0] - p[0], q[1] - p[1]
                l = math.hypot(dx, dz)
                normals.append((-dz / l, dx / l) if not closed else (dz / l, -dx / l))
        nx, nz = sum(k[0] for k in normals) / len(normals), sum(k[1] for k in normals) / len(normals)
        s = d / max(0.35, nx * nx + nz * nz)
        out.append((x + nx * s, z + nz * s))
    return out


def ring(b, part, path, width, front, back=0.0, closed=False, vol="", shade=1.0):
    """A moulding round an opening: face at y = -front, reaching back to y = -back."""
    g = b.g(part, vol)
    outer = grown(path, width, closed)
    n = len(path)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        a, c, d, e = path[i], path[j], outer[j], outer[i]
        mid = V((d[0] + e[0] - a[0] - c[0], 0, d[1] + e[1] - a[1] - c[1]))
        quad(g, [(a[0], -front, a[1]), (c[0], -front, c[1]), (d[0], -front, d[1]), (e[0], -front, e[1])], (0, -1, 0), (shade,) * 4)
        quad(g, [(e[0], -front, e[1]), (d[0], -front, d[1]), (d[0], -back, d[1]), (e[0], -back, e[1])], mid, (0.92 * shade,) * 4)
        quad(g, [(a[0], -front, a[1]), (c[0], -front, c[1]), (c[0], -back, c[1]), (a[0], -back, a[1])], -mid, (0.72 * shade,) * 4)


def fill(b, part, path, y, color=WHITE, vol="", shade=1.0):
    """A flat convex sheet at depth y."""
    g = b.g(part, vol)
    g.paint = color
    mx, mz = sum(p[0] for p in path) / len(path), sum(p[1] for p in path) / len(path)
    for i, p in enumerate(path):
        q = path[(i + 1) % len(path)]
        g.tri((V((mx, -y, mz)), V((p[0], -y, p[1])), V((q[0], -y, q[1]))), [V((0, -1, 0))] * 3, [shade] * 3, 0, V((0, -1, 0)))


def cut(shape, cell, gap):
    """The part of the convex outline `shape` inside the convex `cell`, drawn in by `gap`."""
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(cell, cell[1:] + cell[:1]))
    if area < 0:
        cell = cell[::-1]
    for p, q in zip(cell, cell[1:] + cell[:1]):
        dx, dz = q[0] - p[0], q[1] - p[1]
        l = math.hypot(dx, dz)
        if l < 1e-6:
            continue
        side = [((dx * (z - p[1]) - dz * (x - p[0])) / l - gap, (x, z)) for x, z in shape]
        shape = []
        for (s0, u), (s1, v) in zip(side, side[1:] + side[:1]):
            if s0 >= 0:
                shape.append(u)
            if (s0 >= 0) != (s1 >= 0):
                t = s0 / (s0 - s1)
                shape.append((mix(u[0], v[0], t), mix(u[1], v[1], t)))
        if len(shape) < 3:
            return None
    return shape


def panes(b, path, cells, vol="", gap=0.022, y=0.05):
    """Leaded glass: `cells` are (colour, polygon)."""
    fill(b, "paint", path, y - 0.02, LEAD, vol)
    inside = grown(path, -0.02, True) if path[0][0] == 0 else path
    for i, (color, cell) in enumerate(cells):
        shape = cut(inside, cell, gap)
        if shape:
            fill(b, "glass", shape, y, color, vol, (1.0, 0.92, 0.97)[i % 3])


def lancet_cells(w, top, scheme):
    """A border of small panes, and up the middle diamonds in square fields."""
    field, border, gem, corner = scheme
    e = w * 0.17
    m = w / 2 - e
    cells = []
    step = m * 2.5
    n = max(2, round(top / step))
    step = top / n
    for i in range(n * 2):
        for s in (-1, 1):
            z = i * step / 2
            x0, x1 = sorted((s * w * 0.6, s * m))
            cells.append(((border, field)[(i + (s > 0)) % 2], [(x0, z), (x1, z), (x1, z + step / 2), (x0, z + step / 2)]))
    for i in range(n):
        z, c = i * step, (i + 0.5) * step
        cells.append((gem if i % 2 else corner, [(0, z), (m, c), (0, z + step), (-m, c)]))
        for sx in (-1, 1):
            for zz in (z, z + step):
                cells.append((field, [(0, zz), (sx * m, zz), (sx * m, c)]))
    return cells


SCHEMES = [(BLUE, RED, AMBER, PALE), (GREEN, AMBER, PALE, RED), (RED, BLUE, AMBER, PALE), (VIOLET, AMBER, PALE, BLUE)]


def lancet(b, at, facing, w, spring, rise, scheme, vol="", trim=0.17, sill=True, deep=0.16):
    """A tall pointed window; `at` is the middle of its foot on the wall's face."""
    with b.at(at, facing):
        path = pointed(w, spring, rise)
        panes(b, path, lancet_cells(w, spring + rise, SCHEMES[scheme % 4]), vol)
        ring(b, "wall", path, trim, deep, vol=vol)
        if sill:
            b.box("wall", (0, -0.13, -0.07), (w + trim * 2 + 0.16, 0.34, 0.16), 0.04, vol=vol)


def rose(b, at, facing, r, vol=""):
    with b.at(at, facing):
        rim = circle(r)
        cells = [(AMBER, circle(r * 0.24, 8))]
        n = 8
        def petal(r0, r1, a, half, bulge=0.0):
            pts = [(r0, -half), (r1, -half), (r1 * (1 + bulge), 0), (r1, half), (r0, half)]
            return [(math.sin(a + t) * q, math.cos(a + t) * q) for q, t in pts]
        for i in range(n):
            a = i * math.tau / n
            cells.append(((BLUE, RED)[i % 2], petal(r * 0.29, r * 0.64, a, math.pi / n * 0.93, 0.08)))
            for s in (-1, 1):
                cells.append(((AMBER, GREEN)[i % 2] if s < 0 else (VIOLET, PALE)[i % 2], petal(r * 0.73, r * 1.02, a + s * math.pi / n / 2, math.pi / n / 2 * 0.95)))
        panes(b, rim, cells, vol, 0.02)
        ring(b, "wall", rim, 0.24, 0.24, closed=True, vol=vol)
        ring(b, "wall", grown(rim, 0.24, True), 0.12, 0.12, closed=True, vol=vol, shade=0.9)
        ring(b, "wall", circle(r * 0.245, 8), 0.05, 0.10, 0.03, True, vol)
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            d = V((math.sin(a), 0, math.cos(a)))
            b.beam(d * r * 0.27 - V((0, 0.07, 0)), d * r * 1.0 - V((0, 0.07, 0)), 0.065, "wall", vol)


def slope(b, part, at, w, d, h, facing=FRONT, vol=""):
    """A sloped cap: h high against the wall, nothing at d in front of it."""
    with b.at(at, facing):
        g = b.g(part, vol)
        x = w / 2
        quad(g, [(-x, -d, 0.07), (x, -d, 0.07), (x, 0, h), (-x, 0, h)], (0, -h, d), (0.92, 0.92, 1, 1))
        quad(g, [(-x, -d, 0), (x, -d, 0), (x, -d, 0.07), (-x, -d, 0.07)], (0, -1, 0), (0.8,) * 4)
        quad(g, [(-x, -d, 0), (x, -d, 0), (x, 0, 0), (-x, 0, 0)], (0, 0, -1), (0.5,) * 4)
        for s in (-1, 1):
            quad(g, [(s * x, 0, 0), (s * x, -d, 0), (s * x, -d, 0.07), (s * x, 0, h)], (s, 0, 0), (0.85,) * 4)


def buttress(b, at, facing, h, vol="nave", w=0.72, d=1.02):
    """Two steps, each with a sloped slate cap."""
    with b.at(at, facing):
        b.box("wall", (0, -d / 2, 0.45), (w + 0.16, d + 0.12, 0.9), 0.06, vol=vol)
        low = h * 0.56
        b.box("stone", (0, -d / 2, low / 2), (w, d, low), 0.05, vol=vol)
        slope(b, "roof", (0, 0, low), w + 0.14, d + 0.1, 0.62, vol=vol)
        b.box("stone", (0, -d * 0.29, (low + h) / 2), (w * 0.84, d * 0.58, h - low), 0.05, vol=vol)
        slope(b, "roof", (0, 0, h), w * 0.84 + 0.14, d * 0.58 + 0.1, 0.55, vol=vol)


def octagon(b, part, at, profile, vol):
    lathe(b.g(part, vol), at, profile, WHITE, 8, 0, spin=OCTO)


def finial(b, at, s, vol, cross=False):
    x, y, z = at
    lathe(b.g("gold", vol), at, [(0.05 * s, 0), (0.05 * s, 0.18 * s), (0.17 * s, 0.30 * s), (0.17 * s, 0.40 * s), (0.05 * s, 0.54 * s), (0.03 * s, 0.62 * s)], WHITE, 8, 0.8)
    if cross:
        b.box("gold", (x, y, z + 1.12 * s), (0.13 * s, 0.13 * s, 1.24 * s), 0.02, vol=vol)
        b.box("gold", (x, y, z + 1.32 * s), (0.72 * s, 0.13 * s, 0.13 * s), 0.02, vol=vol)
        for q in ((0.38, 1.32), (-0.38, 1.32), (0, 1.76)):
            b.box("gold", (x + q[0] * s, y, z + q[1] * s), (0.2 * s, 0.17 * s, 0.2 * s), 0.05, vol=vol)


def dove(b, at, turn, vol):
    with b.at(at, turn):
        def egg(at, r, l, tip=0.0):
            """A round body lying along Y, drawn out to a point behind."""
            with b.at(at):
                g = b.g("paint", vol)
                g.place = g.place @ Matrix.Rotation(-math.pi / 2 - tip, 4, "X")
                lathe(g, (0, 0, 0), [(0, -l), (r * 0.75, -l * 0.7), (r, -l * 0.1), (r * 0.72, l * 0.6), (r * 0.25, l * 1.3), (0, l * 1.5)], DOVE, 8, 0.9)
        egg((0, 0, 0.15), 0.13, 0.2, -0.15)
        egg((0, -0.17, 0.33), 0.085, 0.09)
        b.box("paint", (0, 0.33, 0.15), (0.13, 0.2, 0.03), 0.01, vol=vol, color=DOVE, shade=0.85)
        b.box("paint", (0, -0.28, 0.32), (0.035, 0.08, 0.035), 0.008, vol=vol, color=GOLD)


def nave(b):
    vol = "nave"
    length, mid = NAVE_BACK - NAVE_FRONT, (NAVE_BACK + NAVE_FRONT) / 2
    b.box("wall", (0, mid, FLOOR / 2 + 0.05), (NAVE_X * 2 + 0.7, length + 0.4, FLOOR + 0.1), 0.08, vol=vol)
    b.box("stone", (0, mid, (FLOOR + EAVES) / 2), (NAVE_X * 2, length, EAVES - FLOOR), 0.03, vol=vol)
    for s in (-1, 1):       # a sill course under the windows, and the eaves course
        b.box("wall", (s * NAVE_X, mid, 2.15), (0.22, length, 0.2), 0.05, vol=vol)
        b.box("wall", (s * (NAVE_X + 0.08), mid, EAVES - 0.32), (0.34, length, 0.3), 0.06, vol=vol)
    with b.at((0, mid, 0)):
        gable_roof(b, (0, 0, EAVES), length, NAVE_X * 2, 4.7, RIGHT, 0.42, 0.14, 0.24, 0.24, wall="stone", trim="wall", frame=False, vol=vol)
    for side, face in ((1, RIGHT), (-1, LEFT)):
        for i, y in enumerate((-4.85, -2.3, 0.25)):
            lancet(b, (side * NAVE_X, y, 2.35), face, 1.12, 2.35, 1.15, i, vol)
        for y in (-3.58, -1.03, 7.6):
            buttress(b, (side * NAVE_X, y, 0), face, 5.7)
        lancet(b, (side * NAVE_X, 6.75, 2.35), face, 0.7, 2.2, 0.8, 3, vol, sill=False)
    # Small dormers that let light on the ridge.
    for y in (-4.6, -1.9):
        for side, face in ((1, RIGHT), (-1, LEFT)):
            lucarne(b, (side * 2.25, y, 8.55), face, 0.85, 0.62, 1.3, vol)
    # A bench between two buttresses, flowers under a window, and ivy.
    b.box("wall", (NAVE_X + 0.45, -2.3, 0.62), (0.5, 1.5, 0.14), 0.04, vol=vol)
    for y in (-2.8, -1.8):
        b.box("wall", (NAVE_X + 0.42, y, 0.28), (0.36, 0.24, 0.56), 0.04, vol=vol)
    for x, z, h, seed in ((0.37, 0.0, 0.8, 5), (0.02, 0.5, 1.6, 6), (0.02, 0.5, 3.0, 7), (0.02, 0.5, 2.2, 8)):
        ivy(b, (NAVE_X + x, 1.15, z), RIGHT, 1.0, h, seed, True, vol)


def lucarne(b, at, facing, w, h, depth, vol):
    """A small gabled light in a slope."""
    with b.at(at, facing):
        b.box("wall", (0, depth / 2, h / 2), (w, depth, h), 0.03, vol=vol)
        x, top, foot = w / 2 + 0.14, h + w * 0.85, h - 0.2
        quad(b.g("wall", vol), [(-w / 2, 0, h - 0.03), (w / 2, 0, h - 0.03), (0, 0, top - 0.05), (0, 0, top - 0.05)], (0, -1, 0))
        for s in (-1, 1):
            out = V((s * (top - foot), 0, x))
            quad(b.g("roof", vol), [(s * x, -0.1, foot), (0, -0.1, top), (0, depth, top), (s * x, depth, foot)], out)
            quad(b.g("roof", vol), [(s * x, -0.1, foot - 0.1), (0, -0.1, top - 0.1), (0, depth, top - 0.1), (s * x, depth, foot - 0.1)], -out, (0.5,) * 4)
            b.beam((s * x, -0.12, foot - 0.02), (0, -0.12, top - 0.02), 0.13, "wall", vol)
        path = pointed(w * 0.42, h * 0.5, w * 0.42)
        with b.at((0, 0, h * 0.25)):
            fill(b, "glow", path, 0.03, vol=vol)
            ring(b, "wall", path, 0.07, 0.09, vol=vol, shade=0.85)


def transept(b):
    """The cross arms, each with a great window in its gable."""
    vol = "arms"
    y, half, wide = 3.75, 4.25, 4.3
    top = 6.7
    b.box("wall", (0, y, FLOOR / 2 + 0.05), (half * 2 + 0.3, wide + 0.4, FLOOR + 0.1), 0.08, vol=vol)
    b.box("stone", (0, y, (FLOOR + top) / 2), (half * 2, wide, top - FLOOR), 0.03, vol=vol)
    gable_roof(b, (0, y, top), half * 2, wide, 4.1, 0, 0.3, 0.05, 0.16, 0.22, wall="stone", trim="wall", frame=False, vol=vol)
    for side, face in ((1, RIGHT), (-1, LEFT)):
        x = side * half
        with b.at((x, y, 0), face):
            b.box("wall", (0, 0, 1.75), (wide, 0.2, 0.2), 0.05, vol=vol)
            # Three lights under one arch.
            path = pointed(2.5, 2.9, 2.35, 9)
            with b.at((0, 0, 2.05)):
                panes(b, path, great_cells(), vol)
                ring(b, "wall", path, 0.24, 0.24, vol=vol)
                ring(b, "wall", grown(path, 0.24), 0.12, 0.12, vol=vol, shade=0.9)
                b.box("wall", (0, -0.15, -0.08), (3.3, 0.42, 0.18), 0.05, vol=vol)
                for s in (-1, 1):
                    b.box("wall", (s * 0.42, -0.08, 1.45), (0.1, 0.12, 2.9), 0.02, vol=vol)
                    ring(b, "wall", [(px + s * 0.835, pz) for px, pz in pointed(0.72, 2.3, 0.62, 4)][1:-1], 0.08, 0.12, 0.03, vol=vol)
                ring(b, "wall", pointed(0.72, 2.6, 0.62, 4)[1:-1], 0.08, 0.12, 0.03, vol=vol)
                ring(b, "wall", circle(0.46, 16, 3.95), 0.08, 0.14, 0.03, True, vol)
            fill(b, "glow", circle(0.2, 10, 8.65), 0.03, vol=vol)
            ring(b, "wall", circle(0.2, 10, 8.65), 0.11, 0.12, closed=True, vol=vol)
            for s in (-1, 1):
                b.box("stone", (s * (wide / 2 - 0.1), -0.02, 2.9), (0.62, 0.62, 5.8), 0.05, vol=vol)
                b.box("wall", (s * (wide / 2 - 0.1), -0.02, 0.45), (0.76, 0.76, 0.9), 0.06, vol=vol)
                slope(b, "roof", (s * (wide / 2 - 0.1), 0, 5.8), 0.74, 0.42, 0.6, vol=vol)
            finial(b, (0, 0.0, top + 4.15), 0.62, vol, True)


def great_cells():
    """The great window: saints' colours in three lights, a sun above."""
    cells = []
    for light, (field, gem) in ((-1, (BLUE, AMBER)), (0, (RED, PALE)), (1, (BLUE, AMBER))):
        x0, x1 = (-1.3, -0.42) if light < 0 else ((-0.42, 0.42) if light == 0 else (0.42, 1.3))
        m, h = (x0 + x1) / 2, 0.97
        for i in range(3):
            z = i * h
            cells.append(((gem, GREEN, gem)[i], [(m, z), (x1, z + h / 2), (m, z + h), (x0, z + h / 2)]))
            for sx in (x0, x1):
                for zz in (z, z + h):
                    cells.append(((field, VIOLET)[(i + (zz > z)) % 2] if light else field, [(m, zz), (sx, zz), (sx, z + h / 2)]))
    sun = (0, 3.95)
    cells.append((AMBER, circle(0.27, 10, sun[1])))
    for i in range(12):
        a, a1 = i * math.tau / 12, (i + 1) * math.tau / 12
        def p(r, t):
            return (math.sin(t) * r, sun[1] + math.cos(t) * r)
        cells.append(((RED, AMBER)[i % 2], [p(0.29, a), p(0.5, a), p(0.5, a1), p(0.29, a1)]))
        low = [p(0.52, a), p(2.2, a), p(2.2, a1), p(0.52, a1)]
        above = cut(low, [(-3, 2.91), (3, 2.91), (3, 9), (-3, 9)], 0)
        if above:
            cells.append(((BLUE, VIOLET)[i % 2], above))
    return cells


def apse(b):
    vol = "apse"
    at = (0, NAVE_BACK - 0.5, 0)
    octagon(b, "wall", at, [(3.35, 0), (3.35, FLOOR + 0.1), (3.2, FLOOR + 0.12)], vol)
    octagon(b, "stone", at, [(3.1, FLOOR), (3.1, 6.0)], vol)
    octagon(b, "wall", at, [(3.1, 5.7), (3.28, 5.78), (3.28, 6.0)], vol)
    octagon(b, "roof", at, [(3.1, 5.86), (3.55, 5.9), (3.55, 6.05), (2.6, 7.2), (0.0, 9.8)], vol)
    for face in (math.pi * 0.75, BACK, -math.pi * 0.75):
        d = V((math.sin(face), -math.cos(face), 0)) * 3.1 * math.cos(OCTO)
        lancet(b, (d.x, d.y + at[1], 2.3), face, 0.9, 1.9, 0.9, 1, vol)


def turret(b, side, h, vol):
    """A stair turret on a front corner of the nave."""
    at = (side * 3.5, NAVE_FRONT + 0.4, 0)
    r = 0.98
    octagon(b, "wall", at, [(r + 0.2, 0), (r + 0.2, 0.8), (r, 0.95)], vol)
    octagon(b, "stone", at, [(r, 0.5), (r, h)], vol)
    for z in (4.3, h - 0.35):
        octagon(b, "wall", at, [(r - 0.02, z), (r + 0.13, z + 0.07), (r + 0.13, z + 0.23), (r - 0.02, z + 0.32)], vol)
    octagon(b, "roof", at, [(r - 0.1, h - 0.08), (r + 0.34, h - 0.05), (r + 0.34, h + 0.06), (r - 0.05, h + 0.75), (0.42, h + 2.0), (0.0, h + 3.1)], vol)
    finial(b, (at[0], at[1], h + 2.95), 0.8, vol)
    for i, (face, z) in enumerate(((FRONT, 2.0), (RIGHT * side, 3.0), (FRONT, 5.4), (RIGHT * side, 6.4))):
        d = V((math.sin(face), -math.cos(face), 0)) * r * math.cos(OCTO)
        with b.at((at[0] + d.x, at[1] + d.y, z), face):
            path = pointed(0.26, 0.62, 0.24, 3)
            fill(b, "glow", path, 0.02, vol=vol)
            ring(b, "wall", path, 0.09, 0.08, vol=vol)


def tower(b):
    vol = "tower"
    t = TOWER
    top = 14.7
    with b.at((0, TOWER_Y, 0)):
        b.box("wall", (0, 0, 0.55), (t + 0.34, t + 0.34, 1.1), 0.1, vol=vol)
        b.box("stone", (0, 0, 5.5), (t, t, 10.0), 0.04, vol=vol)
        for z, w in ((5.95, t + 0.26), (10.35, t + 0.3)):
            b.box("wall", (0, 0, z), (w, w, 0.32), 0.1, vol=vol)
        # Corner piers in steps.
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (t / 2 - 0.3), sy * (t / 2 - 0.3)
                b.box("stone", (x, y, 2.9), (0.94, 0.94, 5.8), 0.06, vol=vol)
                b.box("wall", (x, y, 0.62), (1.1, 1.1, 1.24), 0.08, vol=vol)
                b.box("stone", (x, y, 8.0), (0.8, 0.8, 4.6), 0.06, vol=vol)
                b.box("stone", (x * 0.985, y * 0.985, 12.6), (0.92, 0.92, 4.3), 0.05, vol=vol)
        # The rose over the portal, twin lights on the other sides.
        rose(b, (0, -t / 2, 8.15), FRONT, 1.12, vol)
        for face in (RIGHT, LEFT):
            d = V((math.sin(face), -math.cos(face), 0)) * t / 2
            for s in (-1, 1):
                lancet(b, (d.x, d.y + s * 0.62, 6.75), face, 0.62, 1.7, 0.72, 0 if s < 0 else 2, vol, 0.14)
            lancet(b, (d.x, d.y, 2.3), face, 0.8, 1.6, 0.8, 3, vol)
        # The belfry: pierced walls between the piers, a boarded floor and the bell.
        for face in (FRONT, RIGHT, BACK, LEFT):
            with b.at((0, 0, 0), face):
                y = t / 2 - 0.16
                path = [(px, pz + 11.35) for px, pz in pointed(2.0, 1.35, 1.45, 7)]
                g = b.g("stone", vol)
                for (x0, z0), (x1, z1) in zip(path[1:-1], path[2:-1]):
                    for yy, out in ((-y, -1), (-y + 0.42, 1)):
                        quad(g, [(x0, yy, z0), (x1, yy, z1), (x1, yy, top), (x0, yy, top)], (0, out, 0), (0.9, 0.9, 0.95, 0.95) if out < 0 else (0.6,) * 4)
                for s in (-1, 1):
                    b.box("stone", (s * 1.28, -y + 0.21, 12.6), (0.6, 0.42, 4.3), 0.02, vol=vol)
                with b.at((0, -y, 0)):
                    ring(b, "wall", path, 0.2, 0.16, -0.42, vol=vol)
                b.box("wall", (0, -y + 0.14, 11.25), (2.5, 0.72, 0.22), 0.05, vol=vol)
                b.box("stone", (0, -y + 0.21, 10.9), (2.4, 0.4, 0.8), 0.02, vol=vol)
        b.box("planks", (0, 0, 10.62), (t - 0.5, t - 0.5, 0.16), 0.02, vol=vol, shade=0.7)
        b.box("planks", (0, 0, top + 0.1), (t - 0.5, t - 0.5, 0.14), 0.02, vol=vol, shade=0.5)
        # Two bells, set where the camera looks in through the front and the right opening.
        for x, y, k in ((-1.05, -1.1, 1.0), (1.1, 1.05, 0.86)):
            z = 12.75
            b.beam((x, -2.0, z + 0.1), (x, 2.0, z + 0.1), 0.22, vol=vol)
            b.beam((x - 0.55 * k, y, z), (x + 0.55 * k, y, z), 0.24, vol=vol)
            z -= 1.42 * k
            bell = [(0.78, 0), (0.72, 0.09), (0.58, 0.28), (0.49, 0.62), (0.44, 0.92), (0.33, 1.13), (0.12, 1.22), (0.10, 1.42)]
            lathe(b.g("gold", vol), (x, y, z), [(q * k, h * k) for q, h in bell], WHITE, 14, 0.8)
            lathe(b.g("gold", vol), (x, y, z + 0.16 * k), [(0.68 * k, 0), (0.70 * k, 0.03), (0.66 * k, 0.07)], WHITE, 14, 0.3)
            lathe(b.g("gold", vol), (x, y, z - 0.2), [(0.0, 0), (0.12, 0.07), (0.12, 0.17), (0.04, 0.26), (0.04, 0.8)], WHITE, 8)
        # Cornice, parapet, pinnacles.
        b.box("wall", (0, 0, top + 0.12), (t + 0.5, t + 0.5, 0.34), 0.12, vol=vol)
        for face in (FRONT, RIGHT, BACK, LEFT):
            with b.at((0, 0, 0), face):
                b.box("stone", (0, -t / 2 - 0.04, top + 0.55), (t - 0.3, 0.26, 0.56), 0.03, vol=vol)
                b.box("wall", (0, -t / 2 - 0.04, top + 0.88), (t - 0.3, 0.36, 0.14), 0.04, vol=vol)
                for i in range(5):
                    b.box("wall", ((i - 2) * 0.74, -t / 2 - 0.08, top - 0.12), (0.22, 0.36, 0.46), 0.05, vol=vol)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (t / 2 - 0.12), sy * (t / 2 - 0.12)
                b.box("stone", (x, y, top + 0.8), (0.66, 0.66, 1.1), 0.05, vol=vol)
                b.box("wall", (x, y, top + 1.38), (0.8, 0.8, 0.16), 0.05, vol=vol)
                lathe(b.g("roof", vol), (x, y, top + 1.45), [(0.5, 0), (0.2, 0.75), (0.0, 1.45)], WHITE, 4, 0, spin=math.pi / 4)
                finial(b, (x, y, top + 2.75), 0.5, vol)
        # The spire, with a small light on each side.
        foot = top + 0.3
        octagon(b, "roof", (0, 0, foot), [(2.2, 0), (2.12, 0.35), (1.72, 1.2), (1.18, 3.3), (0.62, 5.8), (0.10, 8.0)], vol)
        for z, r in ((3.25, 1.2), (5.75, 0.64)):
            octagon(b, "wall", (0, 0, foot + z), [(r - 0.03, 0), (r + 0.07, 0.05), (r + 0.05, 0.2), (r - 0.06, 0.24)], vol)
        for face in (FRONT, RIGHT, BACK, LEFT):
            d = V((math.sin(face), -math.cos(face), 0)) * 1.72
            lucarne(b, (d.x, d.y, foot + 0.95), face, 0.72, 0.85, 1.0, vol)
        finial(b, (0, 0, foot + 7.85), 1.15, vol, True)
        dove(b, (-0.9, -t / 2 + 0.2, 11.36), 0.5, vol)
        dove(b, (0.75, -t / 2 - 0.06, top + 0.95), -0.7, vol)
        dove(b, (t / 2 + 0.06, 0.9, top + 0.95), 1.2, vol)
        # Long banners beside the rose.
        for s in (-1, 1):
            banner(b, (s * 1.9, -t / 2 - 0.02, 9.85), vol)
        for x, z, w, h, seed in ((0.19, 0.0, 1.5, 1.2, 3), (0.02, 1.0, 1.3, 1.5, 4), (0.02, 1.0, 1.2, 3.4, 9), (0.02, 1.2, 0.9, 1.6, 6), (0.02, 1.0, 1.0, 2.6, 12), (0.19, 0.0, 1.3, 1.2, 13)):
            ivy(b, (t / 2 + x, 1.35, z), RIGHT, w, h, seed, False, vol)


def banner(b, at, vol):
    with b.at(at):
        w, h = 0.46, 2.7
        b.beam((-w / 2 - 0.1, -0.27, 0), (w / 2 + 0.1, -0.27, 0), 0.08, vol=vol)
        g = b.g("paint", vol)
        y = -0.27
        for color, m, dy in ((GOLD, 0.0, 0.0), (BANNER, 0.055, 0.012)):
            g.paint = color
            x = w / 2 - m
            for sign, back in ((-1, 0), (1, 0.03)):
                if back and m:
                    continue
                quad(g, [(-x, y - dy + back, -m), (x, y - dy + back, -m), (x, y - dy + back, -h), (-x, y - dy + back, -h)], (0, sign, 0), (1, 1, 0.9, 0.9))
                g.tri([V((-x, y - dy + back, -h)), V((x, y - dy + back, -h)), V((0, y - dy + back, -h - 0.34 + m * 1.6))], [V((0, sign, 0))] * 3, [0.9] * 3, 0, V((0, sign, 0)))
        for z in (-0.75, -1.9):
            fill_star(b, (0, y - 0.03, z), 0.15, vol)


def fill_star(b, at, r, vol):
    g = b.g("paint", vol)
    g.paint = GOLD
    c = V(at)
    for i in range(8):
        a, k = i * math.tau / 8, math.tau / 16
        p = [c + V((math.sin(t) * q, 0, math.cos(t) * q)) for t, q in ((a - k, r * 0.5), (a, r), (a + k, r * 0.5))]
        g.tri([c, p[0], p[1]], [V((0, -1, 0))] * 3, [1] * 3, 0, V((0, -1, 0)))
        g.tri([c, p[1], p[2]], [V((0, -1, 0))] * 3, [1] * 3, 0, V((0, -1, 0)))


def portal(b):
    """A gabled stone porch round double doors with coloured glass above them."""
    vol = "porch"
    face = TOWER_Y - TOWER / 2
    with b.at((0, face, 0)):
        for i in range(3):      # steps
            h = (0.5, 0.34, 0.18)[i]
            b.box("wall", (0, -0.45 - i * 0.42, h / 2), (3.3 + i * 0.4, 1.4, h), 0.06, vol=vol)
        w, spring, rise, z = 1.9, 2.15, 1.55, 0.5
        deep = 0.85
        with b.at((0, 0, z)):
            path = pointed(w, spring, rise, 8)
            # The two leaves, boarded, with long hinges.
            n = 8
            for i in range(n):
                x = -w / 2 + (i + 0.5) * w / n
                b.box("paint", (x, -0.21, spring / 2), (w / n - 0.012, 0.12, spring), 0.015, vol=vol, color=DOOR, shade=(1, 0.88, 0.96, 0.9)[i % 4])
            for s in (-1, 1):
                for hz in (0.45, 1.6):
                    b.box("paint", (s * 0.52, -0.28, hz), (0.72, 0.04, 0.09), 0.012, vol=vol, color=IRON)
                    b.box("paint", (s * 0.2, -0.28, hz), (0.13, 0.045, 0.13), 0.02, vol=vol, color=IRON)
                lathe(b.g("gold", vol), (s * 0.13, -0.33, 1.02), [(0, -0.06), (0.06, 0), (0, 0.06)], WHITE, 6)
            b.box("paint", (0, -0.29, spring / 2), (0.07, 0.07, spring), 0.015, vol=vol, color=DOOR, shade=0.75)
            b.box("wall", (0, -0.22, spring + 0.04), (w, 0.24, 0.16), 0.03, vol=vol)
            top = [p for p in path if p[1] >= spring - 0.01]
            fan = [(AMBER, [(math.sin(a) * 0.34, spring + 0.12 + math.cos(a) * 0.34) for a in (-math.pi / 2 + i * math.pi / 6 for i in range(7))])]
            for i in range(5):
                a0, a1 = (-math.pi / 2 + (i + k) * math.pi / 5 for k in (0, 1))
                fan.append(((BLUE, RED, GREEN, RED, BLUE)[i], [(math.sin(a) * r, spring + 0.12 + math.cos(a) * r) for a, r in ((a0, 0.36), (a0, 3), (a1, 3), (a1, 0.36))]))
            panes(b, top, fan, vol, y=0.2)
            # Nested arches stepping out to the porch front.
            ring(b, "wall", path, 0.17, 0.4, vol=vol, shade=0.86)
            ring(b, "wall", grown(path, 0.17), 0.17, 0.62, vol=vol, shade=0.93)
            ring(b, "wall", grown(path, 0.34), 0.2, deep, vol=vol)
            # Its gable: stone from the outer arch to the slopes.
            outer = grown(path, 0.54)
            hw, eave, peak = 1.72, 2.55, 5.35
            def line(x):
                return mix(peak, eave, min(1, abs(x) / hw))
            g = b.g("stone", vol)
            arc = [p for p in outer if p[1] > 0.01]
            for (x0, z0), (x1, z1) in zip(arc, arc[1:]):
                if abs(x1 - x0) > 1e-4:
                    quad(g, [(x0, -deep + 0.06, z0), (x1, -deep + 0.06, z1), (x1, -deep + 0.06, line(x1)), (x0, -deep + 0.06, line(x0))], (0, -1, 0), (0.92, 0.92, 1, 1))
            for s in (-1, 1):
                b.box("stone", (s * 1.6, -deep / 2 + 0.05, 1.2), (0.42, deep - 0.02, 2.75), 0.04, vol=vol)
                b.box("wall", (s * 1.6, -deep / 2, -0.02), (0.58, deep + 0.1, 0.5), 0.06, vol=vol)
                # Slopes of slate behind a stone coping.
                a, c = V((s * (hw + 0.24), 0, eave - 0.38)), V((0, 0, peak + 0.02))
                g2 = b.g("roof", vol)
                out = V((s * (peak - eave), 0, hw))
                quad(g2, [a, a + V((0, -deep, 0)), c + V((0, -deep, 0)), c], out, (0.9, 0.9, 1, 1))
                b.beam(a + V((0, -deep, 0.03)), c + V((0, -deep, 0.05)), 0.24, "wall", vol)
                # Slim pinnacles on the shoulders.
                b.box("wall", (s * 1.66, -deep + 0.16, 3.05), (0.36, 0.36, 1.0), 0.05, vol=vol)
                lathe(b.g("roof", vol), (s * 1.66, -deep + 0.16, 3.55), [(0.33, 0), (0.0, 0.95)], WHITE, 4, 0, spin=math.pi / 4)
            finial(b, (0, -deep, peak + 0.08), 0.5, vol, True)
            fill(b, "paint", circle(0.21, 12, 4.55), deep, GOLD, vol)
            ring(b, "wall", circle(0.21, 12, 4.55), 0.09, deep + 0.1, deep - 0.06, True, vol)


if __name__ == "__main__":
    b = Building()
    nave(b); transept(b); apse(b)
    turret(b, 1, 9.6, "stairs"); turret(b, -1, 8.4, "turret")
    tower(b); portal(b)
    b.export("church")
