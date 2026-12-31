"""The Adventurers' Guild of Ravenfall -> assets/buildings/guild_hall.glb, on an 18 x 13 m plinth.
  Blender --background --factory-startup --python assets/source/make_guild_hall.py

The game colours it (scripts/world/guild_hall.gd). Pieces: town_kit.py, and the lighter ones below: a
building this big repeats its windows and stones so often that they have to be cheap.
Seen in the game are the front (-Y) and the left side (-X).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *

BASE = 0.6      # top of the plinth
MARBLE, MARBLE_DARK, STEEL = (0.96, 0.95, 0.91), (0.84, 0.81, 0.74), (0.74, 0.78, 0.84)
NAVY, RED, PAPER = (0.20, 0.30, 0.52), (0.66, 0.17, 0.18), [(0.97, 0.94, 0.83), (0.98, 0.88, 0.62), (0.90, 0.94, 0.86)]
ICE, SKY, SUN = (0.80, 0.92, 1.0), (0.36, 0.60, 0.92), (1.0, 0.80, 0.34)
CREST = [(-1, 1), (0, 1.12), (1, 1), (0.96, 0.1), (0.62, -0.66), (0, -1.15), (-0.62, -0.66), (-0.96, 0.1)]


def plate(b, part, pts, y0, y1, vol="", color=WHITE, shade=1.0):
    """A flat convex shape, (x, z) points, standing from y0 out to y1 (the front, smaller)."""
    g = b.g(part, vol)
    g.paint = color
    mx, mz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        g.tri([V((mx, y1, mz)), V((x0, y1, z0)), V((x1, y1, z1))], [V((0, -1, 0))] * 3, [shade] * 3, 0, V((0, -1, 0)))
        out = V(((x0 + x1) / 2 - mx, 0, (z0 + z1) / 2 - mz))
        quad(g, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], out, [shade * (0.9 if out.z > 0 else 0.7)] * 4)


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def block(b, part, at, size, turn=0.0, vol="", color=WHITE, shade=1.0):
    """A plain block without cut edges."""
    with b.at(at, turn):
        g = b.g(part, vol)
        g.paint = color
        x, y, z = (s / 2 for s in size)
        lo, hi = shade * 0.82, shade
        for sx, sy, w in ((0, -1, x), (0, 1, x), (-1, 0, y), (1, 0, y)):
            side = V((-sy, sx, 0)) * w
            face = V((sx * x, sy * y, 0))
            quad(g, [face - side - UP * z, face + side - UP * z, face + side + UP * z, face - side + UP * z], (sx, sy, 0), (lo, lo, hi, hi))
        for s, light in ((-1, 0.6), (1, 1.0)):
            quad(g, [(-x, -y, s * z), (x, -y, s * z), (x, y, s * z), (-x, y, s * z)], (0, 0, s), [shade * light] * 4)


def arch_line(w, h, grow=0.0, n=8):
    """Down the left side, round the top, down the right: (x, z) with z = 0 in the middle of the straight part."""
    r = w / 2 + grow
    return [(-r, -h / 2 - grow * 0.4)] + [(-math.cos(math.pi * i / n) * r, h / 2 + math.sin(math.pi * i / n) * r) for i in range(n + 1)] + [(r, -h / 2 - grow * 0.4)]


def arch_frame(b, w, h, t, depth, part, vol, n=8):
    inner, outer = arch_line(w, h, 0, n), arch_line(w, h, t, n)
    g = b.g(part, vol)
    g.paint = WHITE
    for i in range(len(inner) - 1):
        a, c, d, e = inner[i], inner[i + 1], outer[i + 1], outer[i]
        mid = V(((a[0] + c[0]) / 2, 0, max(0, (a[1] + c[1]) / 2 - h / 2)))
        light = (1.0, 0.93)[i % 2]
        quad(g, [(p[0], -depth, p[1]) for p in (a, c, d, e)], (0, -1, 0), [light] * 4)
        quad(g, [(e[0], 0, e[1]), (d[0], 0, d[1]), (d[0], -depth, d[1]), (e[0], -depth, e[1])], mid, [0.95] * 4)
        quad(g, [(a[0], 0, a[1]), (c[0], 0, c[1]), (c[0], -depth, c[1]), (a[0], -depth, a[1])], -mid, [0.6] * 4)


def arched(b, at, facing=FRONT, w=0.7, h=0.95, frame="stone2", vol="", bars=1, sill=True, key=True, t=0.13):
    """A lit window with a round top in a stone frame."""
    with b.at(at, facing):
        plate(b, "glow", arch_line(w, h), -0.01, -0.03, vol)
        arch_frame(b, w, h, t, 0.14, frame, vol)
        for i in range(bars):
            x = -w / 2 + w * (i + 1) / (bars + 1)
            plate(b, "timber", rect(x - 0.025, -h / 2, x + 0.025, h / 2 + w * 0.46), -0.03, -0.08, vol)
        for z in (-h * 0.12, h * 0.5):
            plate(b, "timber", rect(-w / 2, z - 0.025, w / 2, z + 0.025), -0.03, -0.075, vol)
        if sill:
            b.box(frame, (0, -0.13, -h / 2 - 0.1), (w + 0.42, 0.28, 0.13), 0.03, vol=vol)
        else:
            block(b, frame, (0, -0.08, -h / 2 - t / 2), (w + t * 2 + 0.06, 0.18, t), vol=vol)
        if key:
            top = h / 2 + w / 2
            plate(b, "gold", [(-0.07, top - 0.02), (0.07, top - 0.02), (0.11, top + 0.22), (-0.11, top + 0.22)], -0.1, -0.2, vol)


def crest(b, at, facing, size, color, vol="", swords=True):
    """The guild's arms: a gold-rimmed shield, a star on it, and crossed swords behind."""
    k = min(1, size * 2.4)     # a small one is thin
    with b.at(at, facing):
        if swords:
            for s in (-1, 1):
                a, c = V((s * 1.45, 0, 1.5)) * size, V((-s * 1.25, 0, -1.3)) * size
                d = (c - a).normalized()
                n = V((-d.z, 0, d.x))
                def strip(p, q, w, y0, y1, part, col):
                    plate(b, part, [((p + n * w).x, (p + n * w).z), ((q + n * w).x, (q + n * w).z), ((q - n * w).x, (q - n * w).z), ((p - n * w).x, (p - n * w).z)], y0, y1, vol, col)
                y = (-0.05 - 0.04 * (s > 0)) * k
                strip(c, a, 0.13 * size, 0, y, "paint", STEEL)
                strip(c - d * 0.5 * size - n * 0.42 * size, c - d * 0.5 * size + n * 0.42 * size, 0.1 * size, 0, y - 0.03 * k, "gold", WHITE)
                strip(c - d * 0.5 * size, c + d * 0.05 * size, 0.09 * size, 0, y - 0.02 * k, "paint", WOOD_DARK)
        plate(b, "gold", [(x * size, z * size) for x, z in CREST], 0, -0.15 * k, vol)
        plate(b, "paint", [(x * size * 0.82, z * size * 0.82) for x, z in CREST], -0.15 * k, -0.19 * k, vol, color)
        for i in range(4):      # a star of four long points
            a = i * math.pi / 2
            tip, l, r = [(math.sin(x) * size * q, math.cos(x) * size * q + size * 0.08) for x, q in ((a, 0.62), (a - 0.79, 0.17), (a + 0.79, 0.17))]
            plate(b, "gold", [tip, r, (0, size * 0.08), l], -0.19 * k, -0.23 * k, vol)


def banner(b, at, facing, w, l, vol="", emblem=True, out=0.14):
    """Red cloth with a swallow tail on a gilded rod; `at` is the middle of its top, on the wall."""
    with b.at(at, facing):
        def row(t):
            return -out - 0.05 * math.sin(t * 7.0) - 0.05 * t
        n = 7
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            y0, y1, z0, z1 = row(t0), row(t1), -t0 * l, -t1 * l
            light = [0.88 + 0.12 * math.cos(t * 7.0) for t in (t0, t0, t1, t1)]
            quad(b.g("cloth", vol), [(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1)], (0, -1, 0), light)
            quad(b.g("cloth", vol), [(-w / 2, y0 + 0.03, z0), (w / 2, y0 + 0.03, z0), (w / 2, y1 + 0.03, z1), (-w / 2, y1 + 0.03, z1)], (0, 1, 0), [0.6] * 4)
            for s in (-1, 1):
                x0, x1 = s * w / 2, s * (w / 2 - 0.07)
                quad(b.g("gold", vol), [(x0, y0 - 0.015, z0), (x1, y0 - 0.015, z0), (x1, y1 - 0.015, z1), (x0, y1 - 0.015, z1)], (0, -1, 0))
        y = row(1)
        for s in (-1, 1):       # the two points of the tail
            tail = [V((s * w / 2, y, -l)), V((0, y, -l)), V((s * w / 2, y, -l - w * 0.45))]
            b.g("cloth", vol).tri(tail, [V((0, -1, 0))] * 3, [0.95] * 3, 0, V((0, -1, 0)))
            b.g("cloth", vol).tri([p + V((0, 0.03, 0)) for p in tail], [V((0, 1, 0))] * 3, [0.6] * 3, 0, V((0, 1, 0)))
            edge = [(0, y - 0.015, -l + 0.07), (0, y - 0.015, -l - 0.01), (s * w / 2, y - 0.015, -l - w * 0.45), (s * w / 2, y - 0.015, -l - w * 0.45 + 0.1)]
            quad(b.g("gold", vol), edge, (0, -1, 0))
        b.box("gold", (0, -out, 0.02), (w + 0.22, 0.1, 0.1), 0.03, vol=vol)
        for s in (-1, 1):
            lathe(b.g("gold", vol), (s * (w / 2 + 0.15), -out, 0.02), [(0, -0.1), (0.1, 0), (0, 0.1)], WHITE, 6, 1)
        if emblem:
            crest(b, (0, row(0.3) + 0.03, -l * 0.36), FRONT, w * 0.27, NAVY, vol, False)


def flag(b, at, vol, long=1.3, high=0.62, pole=2.0):
    """A pole with a pennant that waves towards +X; `at` is the foot of the pole."""
    x, y, z = at
    g = b.g("paint", vol)
    lathe(g, at, [(0.045, 0), (0.035, pole)], WOOD_DARK, 5, 1)
    lathe(b.g("gold", vol), (x, y, z + pole), [(0, -0.09), (0.09, 0), (0, 0.13)], WHITE, 6, 1)
    n = 6
    def p(i, s):
        t = i / n
        return V((x + 0.04 + t * long, y + 0.13 * math.sin(t * 7) * t ** 0.5, z + pole - 0.16 - high / 2 - 0.12 * t + s * high / 2 * (1 - 0.75 * t)))
    for i in range(n):
        q = [p(i, 1), p(i + 1, 1), p(i + 1, -1), p(i, -1)]
        light = 0.92 + 0.08 * math.cos(i * 7 / n)
        for side in (-1, 1):
            quad(b.g("cloth", vol), [c + V((0, side * 0.008, 0)) for c in q], (0, side, 0), [light] * 4)


def finial(b, at, size, vol):
    lathe(b.g("gold", vol), at, [(0.9 * size, -0.35 * size), (0.45 * size, 0.1 * size), (0.4 * size, 0.35 * size), (0.95 * size, 0.9 * size), (0.95 * size, 1.2 * size), (0.4 * size, 1.75 * size), (0, 2.1 * size)], WHITE, 10, 1)


def lucarne(b, at, facing, w, h, depth, vol):
    """A small roof window; `at` is the foot of its face."""
    with b.at(at, facing):
        block(b, "wall", (0, depth / 2, h / 2), (w, depth, h), vol=vol)
        rise = w * 0.75
        plate(b, "wall", [(-w / 2, h), (w / 2, h), (0, h + rise)], 0.3, 0, vol)
        for s in (-1, 1):
            foot, top = V((s * (w / 2 + 0.16), 0, h - 0.16 * 1.5)), V((0, 0, h + rise + 0.1))
            out = V((s * rise, 0, w / 2))
            for lift, light in ((0.0, 0.5), (0.1, 1.0)):
                q = [p + V((0, y, lift)) for p, y in ((foot, -0.16), (top, -0.16), (top, depth), (foot, depth))]
                quad(b.g("roof", vol), q, out if lift else -out, [light] * 4)
            quad(b.g("timber", vol), [foot + V((0, -0.17, -0.02)), top + V((0, -0.17, -0.04)), top + V((0, -0.17, 0.12)), foot + V((0, -0.17, 0.12))], (0, -1, 0))
        arched(b, (0, 0, h * 0.56), FRONT, w * 0.42, h * 0.5, "timber", vol, 1, False, False, 0.08)


def tower(b, x, y, high, vol, side):
    """A round tower with a wider room under its roof; `side`: which way (-1, 1) is outside."""
    r = 1.24
    rng = random.Random(vol)
    out = LEFT if side < 0 else RIGHT
    front = y < 0
    room = "top" + vol      # wider than the shaft, so a mass of its own
    with b.at((x, y, BASE)):
        w = b.g("paint", vol)
        lathe(w, (0, 0, 0), [(r + 0.02, 0), (r, high - 1.9)], MARBLE, 20, 1)
        # A foot of rough stone, a girdle, and stones showing through the plaster.
        for i in range(2):
            for k in range(10):
                a = (k + i * 0.5) * math.tau / 10
                at, size, light = (math.cos(a) * (r + 0.02), math.sin(a) * (r + 0.02), 0.24 + i * 0.46), (0.46, 0.86 - i * 0.05, 0.47), rng.uniform(0.86, 1)
                if front:
                    b.box("stone2", at, size, 0.07, a, vol="court", shade=light)
                else:
                    block(b, "stone2", at, size, a, "court", shade=light)
        for k in range(13):
            z = rng.uniform(1.4, high - 3.0)
            if abs(z + 0.15 - high * 0.5) < 0.6:
                continue        # the girdle runs there, and further down a banner hangs
            a = rng.uniform(-1.0, 0.0) if front and z < high * 0.5 else rng.uniform(-2.7, -0.9)
            for i in range(rng.choice((1, 2, 2))):
                block(b, "paint", (math.cos(a + i * 0.16) * r, math.sin(a + i * 0.16) * r, z + i * 0.27), (0.1, rng.uniform(0.36, 0.56), 0.25), a + i * 0.16, vol, MARBLE_DARK, rng.uniform(0.95, 1))
        z = high * 0.5
        lathe(b.g("timber", vol), (0, 0, z), [(r, -0.14), (r + 0.13, -0.11), (r + 0.13, 0.11), (r, 0.14)], WHITE, 20, 0.3)
        lathe(b.g("gold", vol), (0, 0, z + 0.14), [(r + 0.09, 0), (r + 0.09, 0.07), (r, 0.08)], WHITE, 20, 0.3)
        # The room at the top, on brackets.
        z, big = high - 1.9, r + 0.34
        for k in range(12):
            a = k * math.tau / 12
            block(b, "stone2", (math.cos(a) * (r + 0.13), math.sin(a) * (r + 0.13), z - 0.2), (0.34, 0.24, 0.42), a, room)
        lathe(b.g("timber", room), (0, 0, z), [(r, 0), (big + 0.09, 0.01), (big + 0.09, 0.22), (big, 0.24)], WHITE, 20, 0.2)
        lathe(b.g("paint", room), (0, 0, z + 0.2), [(big, 0), (big, 1.75)], MARBLE, 20, 1)
        for k in range(8):
            a = (k + 0.5) * math.tau / 8
            block(b, "timber", (math.cos(a) * big, math.sin(a) * big, z + 1.05), (0.16, 0.18, 1.7), a, room)
        for facing in (FRONT, out, (out - math.pi / 4 if side > 0 else out + math.pi / 4), BACK if side < 0 else LEFT):
            d = V((math.sin(facing), -math.cos(facing), 0)) * (big - 0.03)
            arched(b, d + UP * (z + 1.0), facing, 0.48, 0.62, "timber", room, 1, False, False, 0.09)
        lathe(b.g("gold", room), (0, 0, high), [(big, -0.12), (big + 0.12, -0.1), (big + 0.12, 0.02), (big, 0.04)], WHITE, 20, 0.3)
        # The roof, its eaves flaring.
        lathe(b.g("timber", room), (0, 0, high), [(big, 0.1), (2.08, -0.06), (2.12, 0.02)], WHITE, 20, 0.2)
        b.cone((0, 0, high), [(2.12, 0.0), (1.72, 0.42), (1.32, 1.2), (0.9, 2.3), (0.46, 3.7), (0.1, 5.0)], 24, "round", room)
        finial(b, (0, 0, high + 4.95), 0.2, room)
        flag(b, (0, 0, high + 5.2), vol, 1.1, 0.52, 1.5)
        # Windows up the stair, and a banner on the towers of the front.
        if front:
            def on(facing, d, z):
                return (math.sin(facing) * d, -math.cos(facing) * d, z)
            arched(b, on(0.3, r - 0.02, 1.95), 0.3, 0.42, 0.7, vol=vol)
            banner(b, on(-0.6, r + 0.1, high * 0.5 - 0.25), -0.6, 1.1, 2.5, vol)
        d = V((math.sin(out), 0, 0)) * (r - 0.02)
        for h in (3.3, high * 0.5 + 1.6):
            arched(b, d + UP * h, out, 0.4, 0.7, vol=vol)


def plinth(b):
    """The terrace the hall stands on, its stairs, balustrades and carpet."""
    v = "court"
    b.box("stone2", (0, 0, 0.24), (18.0, 13.0, 0.48), 0.05, vol=v)
    b.box("stone", (0, 0, 0.53), (18.14, 13.14, 0.14), 0.04, vol=v)
    stairs(b, (0, -6.5, BASE), 6.6, 3, 0.2, 0.7, part="stone", vol=v)
    g = b.g("cloth2", v)
    line = [(-4.3, 0.87), (-6.36, 0.87)]
    for k in range(3):      # over the porch's floor and down each step
        line += [(-6.36 - 0.0 if k == 0 else -6.52 - 0.7 * k, BASE - 0.2 * k + 0.02), (-6.52 - 0.7 * (k + 1), BASE - 0.2 * k + 0.02)]
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        out = (0, z0 - z1, y0 - y1)
        for x0, x1, part in ((-0.7, 0.7, "cloth2"), (-0.82, -0.7, "gold"), (0.7, 0.82, "gold")):
            quad(b.g(part, v), [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], out, [0.96] * 4)
    for s in (-1, 1):
        # Newels with gilded urns at the head of the stairs, and a balustrade on to the tower.
        for x, h in ((s * 3.55, 1.05), (s * 6.0, 0.8)):
            b.box("stone", (x, -6.2, BASE + h / 2), (0.5, 0.5, h), 0.05, vol=v)
            b.box("stone2", (x, -6.2, BASE + h + 0.05), (0.62, 0.62, 0.13), 0.04, vol=v)
        lathe(b.g("gold", v), (s * 3.55, -6.2, BASE + 1.11), [(0.2, 0), (0.17, 0.06), (0.08, 0.13), (0.2, 0.24), (0.28, 0.4), (0.27, 0.5), (0.18, 0.56), (0.24, 0.6), (0.2, 0.68), (0.06, 0.76), (0.08, 0.83), (0.0, 0.9)], WHITE, 14, 1)
        b.box("stone", (s * 4.78, -6.2, BASE + 0.72), (2.0, 0.26, 0.14), 0.04, vol=v)
        for k in range(6):
            lathe(b.g("paint", v), (s * (3.98 + k * 0.32), -6.2, BASE), [(0.09, 0), (0.06, 0.1), (0.11, 0.26), (0.05, 0.52), (0.09, 0.66)], MARBLE, 6, 0.8)


def porch(b):
    """Columns, a beam with the arms of the callings, a gable with the guild's arms."""
    v = "porch"
    b.box("stone2", (0, -5.3, 0.72), (5.7, 2.1, 0.26), 0.04, vol=v)
    for x in (-2.35, -1.05, 1.05, 2.35):
        for y in ((-5.95,) if abs(x) < 2 else (-5.95, -4.55)):
            b.box("stone2", (x, y, 0.98), (0.78, 0.78, 0.28), 0.05, vol=v)
            lathe(b.g("paint", v), (x, y, 1.1), [(0.33, 0), (0.33, 0.1), (0.27, 0.2), (0.28, 1.4), (0.22, 3.4)], MARBLE, 12, 1)
            lathe(b.g("gold", v), (x, y, 1.12), [(0.36, 0), (0.38, 0.06), (0.36, 0.12), (0.28, 0.15)], WHITE, 12, 0.8)
            lathe(b.g("gold", v), (x, y, 4.42), [(0.22, 0), (0.25, 0.05), (0.24, 0.1), (0.4, 0.34)], WHITE, 12, 0.8)
            b.box("stone2", (x, y, 4.83), (0.84, 0.84, 0.16), 0.04, vol=v)
    b.box("stone", (0, -5.3, 5.12), (5.7, 2.1, 0.46), 0.04, vol=v)
    b.box("gold", (0, -5.3, 5.39), (5.82, 2.22, 0.1), 0.03, vol=v)
    gable_roof(b, (0, -5.0, 5.44), 2.6, 5.7, 1.9, RIGHT, 0.42, 0.05, 0.16, gables=(True, False), frame=False, vol=v)
    plate(b, "wall", [(-2.6, 5.5), (2.6, 5.5), (0, 7.2)], -6.3, -6.34, v)
    crest(b, (0, -6.36, 6.13), FRONT, 0.42, NAVY, v)
    for x, colour in ((-2.35, (0.72, 0.26, 0.22)), (-1.05, (0.30, 0.52, 0.32)), (1.05, (0.46, 0.34, 0.62)), (2.35, (0.80, 0.55, 0.22))):
        crest(b, (x, -6.35, 5.13), FRONT, 0.2, colour, v, False)
    for s in (-1, 1):       # lamps between the columns
        x = s * 1.7
        lathe(b.g("paint", v), (x, -5.95, 4.1), [(0.02, 0), (0.02, 0.8)], IRON, 4)
        lantern(b.g("paint", v), b.g("glow", v), (x, -5.95, 3.55), 0.85)


def entrance(b):
    """The tall gable behind the porch: the double door and the great window."""
    v = "bay"
    b.box("wall", (0, -3.7, 4.5), (4.6, 1.3, 7.8), 0.02, vol=v)
    for s in (-1, 1):
        for i in range(18):
            z = BASE + 0.21 + i * 0.43
            b.box("stone2", (s * (2.32 - (0, 0.08)[i % 2]), -4.34, z), ((0.44, 0.62)[i % 2], (0.36, 0.26)[i % 2], 0.41), 0.05, vol=v, shade=(1, 0.93, 0.97)[i % 3])
    gable_roof(b, (0, -2.6, 8.4), 3.5, 4.6, 3.3, RIGHT, 0.42, 0.06, 0.2, gables=(True, False), frame=False, vol=v)
    # The great window: a rising sun over panes of blue.
    with b.at((0, -4.36, 7.75)):
        w, h, g = 2.0, 1.3, b.g("glass", v)
        for i in range(4):
            for k in range(3):
                g.paint = SUN if (i + k) % 4 == 3 else (SKY if (i + k) % 2 else ICE)
                x0, z0 = -w / 2 + i * w / 4, -h / 2 + k * h / 3
                quad(g, [(x0, -0.03, z0), (x0 + w / 4, -0.03, z0), (x0 + w / 4, -0.03, z0 + h / 3), (x0, -0.03, z0 + h / 3)], (0, -1, 0))
        ring = lambda r, a: V((-math.cos(a) * r, -0.03, h / 2 + math.sin(a) * r))
        for i in range(8):
            a, c = math.pi * i / 8, math.pi * (i + 1) / 8
            g.paint = SUN
            g.tri([ring(0, 0), ring(0.42, a), ring(0.42, c)], [V((0, -1, 0))] * 3, [1] * 3, 0, V((0, -1, 0)))
            g.paint = (SKY, ICE)[i % 2]
            quad(g, [ring(0.42, a), ring(1, a), ring(1, c), ring(0.42, c)], (0, -1, 0))
        arch_frame(b, w, h, 0.22, 0.22, "stone2", v, 12)
        for i in range(1, 4):
            plate(b, "timber", rect(-w / 2 + i * w / 4 - 0.035, -h / 2, -w / 2 + i * w / 4 + 0.035, h / 2), -0.03, -0.1, v)
        for z in (-h / 6, h / 6, h / 2):
            plate(b, "timber", rect(-w / 2, z - 0.035, w / 2, z + 0.035), -0.03, -0.1, v)
        b.box("stone2", (0, -0.18, -h / 2 - 0.12), (w + 0.8, 0.4, 0.18), 0.04, vol=v)
        plate(b, "gold", [(-0.12, 1.62), (0.12, 1.62), (0.18, 1.98), (-0.18, 1.98)], -0.1, -0.3, v)
    # Two leaves of oak, iron-bound, under a lit fan.
    with b.at((0, -4.36, 0.85)):
        w, h = 2.0, 2.35
        for i in range(8):
            x = -w / 2 + (i + 0.5) * w / 8
            block(b, "paint", (x, -0.03, h / 2), (w / 8 - 0.015, 0.1, h), vol=v, color=WOOD, shade=(1, 0.88, 0.95, 0.84)[i % 4])
        block(b, "paint", (0, -0.09, h / 2), (0.1, 0.08, h), vol=v, color=WOOD_DARK)
        for s in (-1, 1):
            for z in (0.4, 1.9):
                block(b, "paint", (s * 0.55, -0.1, z), (0.8, 0.05, 0.12), vol=v, color=IRON)
            lathe(b.g("gold", v), (s * 0.2, -0.16, 1.15), [(0, -0.1), (0.09, 0), (0, 0.1)], WHITE, 8, 1)
        plate(b, "glow", [(-w / 2, h)] + [(-math.cos(math.pi * i / 8) * w / 2, h + math.sin(math.pi * i / 8) * w / 2) for i in range(9)], -0.01, -0.03, v)
        for i in range(1, 6):
            a = math.pi * i / 6
            c, s = math.cos(a), math.sin(a)
            plate(b, "timber", [(s * 0.025, h - c * 0.025), (-s * 0.025, h + c * 0.025), (c * 0.98 - s * 0.025, h + s * 0.98 + c * 0.025), (c * 0.98 + s * 0.025, h + s * 0.98 - c * 0.025)], -0.03, -0.08, v)
        b.box("timber", (0, -0.08, h), (w, 0.16, 0.14), 0.03, vol=v)
        with b.at((0, 0, h / 2)):
            arch_frame(b, w, h, 0.26, 0.24, "stone2", v, 10)


def hall(b):
    v = "hall"
    b.box("stone", (0, 0, 2.1), (10.0, 7.0, 3.1), 0.03, vol=v)
    b.box("stone2", (0, 0, 3.62), (10.3, 7.3, 0.2), 0.04, vol=v)
    storey(b, 10.2, 7.2, 3.7, 3.4, (8, 3), braces=False, vol=v)
    b.box("gold", (0, 0, 6.86), (10.46, 7.46, 0.09), 0.03, vol=v)
    gable_roof(b, (0, 0, 7.1), 10.2, 7.2, 3.6, over=0.5, sag=0.2, vol=v)
    for s in (-1, 1):
        for x in (3.19, 4.46):
            arched(b, (s * x, -3.6, 5.45), FRONT, 0.62, 0.9, vol=v)
        arched(b, (s * 3.75, -3.5, 2.35), FRONT, 1.1, 0.9, vol=v, bars=2)
        dormer(b, (s * 3.75, -3.0, 7.75), w=1.25, h=1.0, depth=2.0, flowers=4 + s, vol=v)
        chimney(b, (s * 4.0, 1.6, 8.6), 2.6, 0.85, vol="stack%d" % (s + 1), seed=5 + s)
    arched(b, (-5.1, 0, 8.1), LEFT, 0.7, 0.8, vol=v)


def wing(b, s):
    """A lower house at each side, its gable to the front; `s`: which side."""
    v = "wingl" if s < 0 else "wingr"
    out = LEFT if s < 0 else RIGHT
    with b.at((s * 7.0, 0.3, 0)):
        b.box("stone", (0, 0, 1.75), (4.0, 6.0, 2.3), 0.03, vol=v)
        storey(b, 4.2, 6.2, 2.9, 2.5, (2, 5), braces=False, vol=v)
        gable_roof(b, (0, 0, 5.4), 6.2, 4.2, 2.7, RIGHT, 0.42, 0.12, vol=v)
        arched(b, (-s * 1.2, -3.0, 1.9), FRONT, 0.6, 0.8, vol=v)
        window(b, (1.05 if s < 0 else -0.5, -3.1, 4.25), w=0.8, h=0.95, flowers=5, vol=v)
        if s > 0:
            return      # the far side is never seen
        for y in (-2.0, 0.0, 2.0):      # brackets under the jutting storey
            b.beam((-2.0, y, 2.35), (-2.3, y, 2.9), 0.17, vol=v)
        for y in (-1.0, 1.0):
            arched(b, (-2.0, y, 1.85), out, 0.7, 0.75, vol=v)
        for y in (-1.86, 1.86):
            window(b, (-2.1, y, 4.3), out, 0.72, 0.95, NAVY, 7 + int(y), vol=v)
        # An oriel in the middle, under a roof of its own.
        with b.at((-2.1, 0, 0), out):
            b.box("wall", (0, -0.25, 3.35), (1.6, 0.6, 0.7), 0.03, vol=v)
            b.box("timber", (0, -0.27, 3.02), (1.75, 0.72, 0.16), 0.04, vol=v)
            for x in (-0.55, 0.55):
                b.beam((x, 0, 2.5), (x, -0.5, 2.95), 0.15, vol=v)
            quad(b.g("glow", v), [(-0.75, -0.52, 3.7), (0.75, -0.52, 3.7), (0.75, -0.52, 4.75), (-0.75, -0.52, 4.75)], (0, -1, 0), (0.85, 0.85, 1, 1))
            for e in (-1, 1):
                quad(b.g("glow", v), [(e * 0.75, -0.52, 3.7), (e * 0.75, 0, 3.7), (e * 0.75, 0, 4.75), (e * 0.75, -0.52, 4.75)], (e, 0, 0), (0.85, 0.85, 1, 1))
            for x in (-0.76, -0.26, 0.26, 0.76):
                b.box("timber", (x, -0.53, 4.2), (0.11, 0.12, 1.1), 0.02, vol=v)
            for z in (3.7, 4.3, 4.76):
                b.box("timber", (0, -0.53, z), (1.66, 0.14, 0.1), 0.02, vol=v)
            b.box("roof", (0, -0.36, 5.0), (2.0, 1.0, 0.13), 0.03, tilt=(0.5, 0), vol=v)
        lucarne(b, (-1.5, -1.3, 6.2), out, 1.05, 0.85, 1.4, v)
        lucarne(b, (-1.5, 1.3, 6.2), out, 1.05, 0.85, 1.4, v)


def keep(b):
    """The square tower over it all, with a gallery, four turrets and a beacon on its spire."""
    v, y, half, top = "keep", 1.2, 2.1, 13.5
    with b.at((0, y, 0)):
        b.box("wall", (0, 0, (top + BASE) / 2), (half * 2, half * 2, top - BASE), 0.03, vol=v)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1)):
            for i in range(12):
                b.box("stone2", (sx * (half - 0.06 * (i % 2 == 0)), sy * (half - 0.06 * (i % 2)), top - 0.25 - i * 0.43), ((0.4, 0.62)[i % 2], (0.62, 0.4)[i % 2], 0.41), 0.05, vol=v, shade=(1, 0.93, 0.97)[i % 3])
        b.box("timber", (0, 0, 10.75), (half * 2 + 0.2, half * 2 + 0.2, 0.2), 0.04, vol=v)
        for facing in (FRONT, LEFT):
            d = V((math.sin(facing), -math.cos(facing), 0))
            # The guild's clock.
            with b.at(d * (half + 0.0) + UP * 12.15, facing):
                circle = lambda r, n=20: [(math.cos(i * math.tau / n) * r, math.sin(i * math.tau / n) * r) for i in range(n)]
                plate(b, "gold", circle(0.98), 0, -0.14, v)
                plate(b, "glow", circle(0.82), -0.14, -0.16, v)
                for i in range(12):
                    a = i * math.tau / 12
                    c, s, l, t = math.cos(a), math.sin(a), (0.1, 0.18)[i % 3 == 0], 0.03
                    plate(b, "paint", [((0.76 - l) * c + s * t, (0.76 - l) * s - c * t), (0.76 * c + s * t, 0.76 * s - c * t), (0.76 * c - s * t, 0.76 * s + c * t), ((0.76 - l) * c - s * t, (0.76 - l) * s + c * t)], -0.16, -0.18, v, NAVY)
                for a, l in ((2.3, 0.4), (1.0, 0.6)):
                    c, s = math.cos(a), math.sin(a)
                    plate(b, "paint", [(-0.05 * s, 0.05 * c), (0.05 * s, -0.05 * c), (l * c, l * s)], -0.18, -0.21, v, NAVY)
            for k in (-1.2, 0, 1.2):
                with b.at(d * (half + 0.12) + UP * (top - 0.18), facing):
                    block(b, "stone2", (k, 0, 0), (0.3, 0.42, 0.4), vol=v)
        banner(b, (-half, 0, 10.7), LEFT, 1.1, 1.7, v)
        # The gallery.
        b.box("stone", (0, 0, top + 0.15), (5.0, 5.0, 0.32), 0.05, vol=v)
        b.box("gold", (0, 0, top + 0.0), (5.08, 5.08, 0.1), 0.03, vol=v)
        for sx, sy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            for k in (-1.05, -0.35, 0.35, 1.05):
                b.box("stone", (sx * 2.34 + sy * k, sy * 2.34 + sx * k, top + 0.62), (0.42 if sy else 0.3, 0.3 if sy else 0.42, 0.64), 0.05, vol=v)
            b.box("stone2", (sx * 2.34, sy * 2.34, top + 0.42), (4.2 if sy else 0.22, 0.22 if sy else 4.2, 0.3), 0.03, vol=v)
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            at = (sx * 2.3, sy * 2.3, top)
            lathe(b.g("paint", v), at, [(0.08, -1.3), (0.35, -0.75), (0.6, -0.3), (0.6, 1.5)], MARBLE, 12, 1)
            lathe(b.g("gold", v), at, [(0.6, -0.36), (0.68, -0.33), (0.68, -0.22), (0.6, -0.2)], WHITE, 12, 0.3)
            for facing in (FRONT, LEFT):
                d = V((math.sin(facing), -math.cos(facing), 0)) * 0.57
                arched(b, V(at) + d + UP * 0.72, facing, 0.24, 0.42, "timber", v, 0, False, False, 0.07)
            lathe(b.g("timber", v), at, [(0.6, 1.42), (0.86, 1.4), (0.88, 1.5)], WHITE, 12, 0.2)
            b.cone(V(at) + UP * 1.48, [(0.88, 0), (0.66, 0.26), (0.42, 0.85), (0.2, 1.6), (0.05, 2.2)], 14, "round", "keep%d" % i)
            finial(b, V(at) + UP * 3.66, 0.12, v)
        # The spire: four flared sides, then the beacon under a cap of its own.
        turn, side = math.pi / 4, math.sqrt(2)
        foot = top + 0.3
        lathe(b.g("roof", v), (0, 0, foot), [(r * side, z) for r, z in ((1.98, 0), (1.98, 0.25), (1.62, 0.7), (1.24, 1.7), (0.86, 3.1), (0.56, 4.5))], WHITE, 4, 0, spin=turn)
        for facing in (FRONT, LEFT):
            d = V((math.sin(facing), -math.cos(facing), 0))
            lucarne(b, d * 1.66 + UP * (foot + 0.66), facing, 0.95, 0.7, 1.0, v)
        z = foot + 4.5
        b.box("timber", (0, 0, z), (1.36, 1.36, 0.16), 0.04, vol=v)
        b.box("gold", (0, 0, z + 0.11), (1.24, 1.24, 0.08), 0.02, vol=v)
        block(b, "glow", (0, 0, z + 0.55), (0.72, 0.72, 0.85), vol=v)
        for sx in (-1, 1):
            for sy in (-1, 1):
                b.box("timber", (sx * 0.42, sy * 0.42, z + 0.56), (0.15, 0.15, 0.9), 0.03, vol=v)
        lathe(b.g("roof", v), (0, 0, z + 0.98), [(r * side, h) for r, h in ((0.78, -0.06), (0.78, 0.04), (0.5, 0.35), (0.26, 0.95), (0.06, 1.7))], WHITE, 4, 0, spin=turn)
        finial(b, (0, 0, z + 2.66), 0.24, v)
        flag(b, (0, 0, z + 2.95), v, 1.7, 0.8, 2.0)


def sword(b, at, vol, turn=0.0, tilt=0.0, long=1.1, grip=WOOD_DARK):
    """Standing on its point at `at`, leaning back by `tilt`."""
    with b.at(at, turn):
        b.box("paint", (0, tilt * long * 0.4, long * 0.4), (0.09, 0.03, long * 0.8), 0.012, tilt=(-tilt, 0), vol=vol, color=STEEL)
        b.box("gold", (0, tilt * long * 0.8, long * 0.8), (0.32, 0.07, 0.06), 0.015, tilt=(-tilt, 0), vol=vol)
        b.box("paint", (0, tilt * long * 0.92, long * 0.92), (0.06, 0.06, long * 0.2), 0.015, tilt=(-tilt, 0), vol=vol, color=grip)


def barrel(b, at, vol, size=1.0):
    lathe(b.g("paint", vol), at, [(0.26 * size, 0), (0.34 * size, 0.4 * size), (0.27 * size, 0.8 * size), (0.23 * size, 0.8 * size), (0.0, 0.7 * size)], WOOD, 10, 0.4, 0.12)
    for z in (0.16, 0.6):
        lathe(b.g("paint", vol), (at[0], at[1], at[2] + z * size), [(0.31 * size, 0), (0.33 * size, 0.0), (0.33 * size, 0.07 * size), (0.30 * size, 0.08 * size)], IRON, 10, 0.3)


def terrace(b):
    """What adventurers leave at the door."""
    v = "gear"
    # Left: a rack of weapons under the window, spears in a barrel, a shield against the wall.
    x, y, z = -4.1, -4.15, BASE
    for s in (-1, 1):
        b.box("paint", (x + s * 0.95, y, z + 0.5), (0.13, 0.42, 1.0), 0.03, vol=v, color=WOOD_DARK)
    for h, d in ((0.18, -0.1), (0.86, 0.06)):
        b.box("paint", (x, y + d, z + h), (2.0, 0.14, 0.1), 0.03, vol=v, color=WOOD)
    for i, grip in enumerate((NAVY, RED, WOOD_DARK, NAVY)):
        sword(b, (x - 0.66 + i * 0.42, y - 0.24, z + 0.02), v, 0, 0.16, (1.25, 1.1, 1.35, 1.15)[i], grip)
    barrel(b, (-5.55, -4.5, z), v)
    for i, (dx, dy, l) in enumerate(((-0.1, 0.05, 2.1), (0.12, 0.08, 1.9), (0.02, -0.1, 2.25))):
        foot, tip = V((-5.55 + dx * 0.5, -4.5 + dy * 0.5, z + 0.3)), V((-5.55 + dx * 2.6, -4.5 + dy * 2.6, z + l))
        g = b.g("paint", v)
        g.paint = WOOD_PALE
        tube(g, [foot, tip], [0.03, 0.03], 5, (0.85, 1))
        lathe(g, tip, [(0.03, 0), (0.08, 0.1), (0, 0.38)], STEEL, 4, 0)
    # Right: a bench, a chest that did not fit inside, a barrel.
    b.box("paint", (4.3, -4.2, z + 0.46), (1.7, 0.46, 0.09), 0.03, vol=v, color=WOOD_PALE)
    for s in (-1, 1):
        b.box("paint", (4.3 + s * 0.65, -4.2, z + 0.22), (0.12, 0.4, 0.42), 0.03, vol=v, color=WOOD)
    with b.at((3.6, -5.15, z), 0.35):
        b.box("paint", (0, 0, 0.24), (0.86, 0.56, 0.46), 0.03, vol=v, color=WOOD)
        for i in range(5):
            a = math.pi * (i + 0.5) / 5
            b.box("paint", (0, -math.cos(a) * 0.24, 0.47 + math.sin(a) * 0.15), (0.88, 0.19, 0.07), 0.02, tilt=(math.pi / 2 - a, 0), vol=v, color=WOOD, shade=(0.9, 1)[i % 2])
        for sx in (-0.32, 0.32):
            block(b, "gold", (sx, 0, 0.3), (0.09, 0.6, 0.56), vol=v)
        block(b, "gold", (0, -0.29, 0.44), (0.16, 0.05, 0.2), vol=v)
    barrel(b, (5.5, -4.4, z), v)


def braziers(b):
    for s in (-1, 1):
        v, at = "fire%d" % (s + 1), (s * 3.9, -8.5, 0)
        b.box("stone2", (at[0], at[1], 0.12), (0.8, 0.8, 0.24), 0.05, vol=v)
        lathe(b.g("paint", v), at, [(0.32, 0.24), (0.24, 0.36), (0.2, 0.85), (0.3, 1.02)], MARBLE, 8, 0.2)
        lathe(b.g("gold", v), at, [(0.24, 0.56), (0.28, 0.6), (0.28, 0.66), (0.22, 0.7)], WHITE, 8, 0.4)
        lathe(b.g("paint", v), at, [(0.14, 1.0), (0.34, 1.1), (0.52, 1.42), (0.44, 1.42), (0.3, 1.3)], IRON, 12, 0.6)
        lathe(b.g("gold", v), at, [(0.5, 1.36), (0.57, 1.38), (0.57, 1.46), (0.46, 1.46)], WHITE, 12, 0.4)
        lathe(b.g("glow", v), at, [(0.46, 1.36), (0.2, 1.46), (0, 1.5)], WHITE, 8, 0)


def quest_board(b):
    """On the ground beside the stairs, where the captain waits."""
    v = "board"
    with b.at((7.4, -7.5, 0)):
        for s in (-1, 1):
            b.box("stone2", (s * 1.05, 0, 0.12), (0.4, 0.44, 0.26), 0.05, vol=v)
            b.box("timber", (s * 1.05, 0, 1.35), (0.2, 0.2, 2.5), 0.04, vol=v)
            b.beam((s * 1.05, -0.02, 2.05), (s * 0.55, -0.02, 2.58), 0.12, vol=v)
        b.box("planks", (0, 0, 1.6), (1.95, 0.1, 1.5), 0.02, vol=v)
        for z in (0.84, 2.36):
            b.box("timber", (0, -0.02, z), (2.2, 0.18, 0.14), 0.03, vol=v)
        rng = random.Random(7)
        for n in range(10):
            col, row = n % 5, n // 5
            w, h = rng.uniform(0.28, 0.34), rng.uniform(0.38, 0.47)
            x, z, a = -0.76 + col * 0.38 + rng.uniform(-0.02, 0.02), 1.76 - row * 0.55 + rng.uniform(-0.03, 0.03), rng.uniform(-0.13, 0.13)
            with b.at((x, -0.07 - 0.012 * (n % 2), z)):
                turn = lambda px, pz: (px * math.cos(a) - pz * math.sin(a), px * math.sin(a) + pz * math.cos(a))
                plate(b, "paint", [turn(*p) for p in rect(-w / 2, -h / 2, w / 2, h / 2)], 0, -0.01, v, PAPER[n % 3])
                for i in range(3):
                    plate(b, "paint", [turn(*p) for p in rect(-w * 0.34, h * (0.2 - i * 0.16), w * (0.34 - 0.2 * (i == 2)), h * (0.2 - i * 0.16) + 0.025)], -0.01, -0.014, v, (0.55, 0.46, 0.38))
                plate(b, "paint", [turn(math.cos(t) * 0.045, h * 0.4 + math.sin(t) * 0.045) for t in (k * math.tau / 6 for k in range(6))], -0.01, -0.04, v, RED)
        gable_roof(b, (0, 0, 2.6), 2.2, 0.5, 0.36, over=0.24, sag=0.03, kick=0.03, thick=0.08, frame=False, vol=v)
        crest(b, (0, -0.42, 2.92), FRONT, 0.24, NAVY, v)


def guild_hall():
    b = Building()
    plinth(b)
    hall(b)
    entrance(b)
    porch(b)
    for s in (-1, 1):
        wing(b, s)
        tower(b, s * 7.6, -5.1, 10.0, "tower%d" % (s + 1), s)
        tower(b, s * 7.6, 5.1, 11.8, "back%d" % (s + 1), s)
    keep(b)
    terrace(b)
    braziers(b)
    quest_board(b)
    for x, y, facing, w, h, seed in ((4.85, -3.5, FRONT, 0.6, 2.7, 3), (-9.0, 2.6, LEFT, 0.8, 2.2, 4)):
        ivy(b, (x, y, BASE), facing, w, h, seed, True, "gear")
    count = {}
    for (part, vol), geo in b.parts.items():
        count[vol] = count.get(vol, 0) + len(geo.tris)
    print("CHECK", count)
    b.export("guild_hall")


if __name__ == "__main__":
    guild_hall()
