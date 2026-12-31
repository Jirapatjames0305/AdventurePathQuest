"""Lighthouse, fisher's hut, jetty, water plants and sea arch of Greenwater Coast -> assets/environments/coast/*.glb
  Blender --background --factory-startup --python assets/source/make_green_coast.py [-- name ...]

Built with the tools of make_coast.py and by its rules: "tint" is greyscale and takes the colour of its instance
(flower heads, the rock of the arch), "paint" carries the real sRGB colours. Metres, Z up, the front is -Y
(Godot's +Z), the ground is z = 0; leaves are laid double.
The boardwalk is 4 m along Y and its rope ends in the middle of a sag, so lengths run on into each other;
jetty_end takes one at its +Y side.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector as V, noise
import make_coast as coast
from make_coast import Skin, bar, box, coil, lathe, leaf, line, loft, mix, put, ramp, spot, stone, tube, tuft, UP

WHITE, RED, GOLD = (0.98, 0.97, 0.94), (0.94, 0.42, 0.36), (0.99, 0.80, 0.34)
WOOD, WOOD_DARK, WOOD_PALE, ROPE = (0.70, 0.49, 0.32), (0.50, 0.34, 0.23), (0.85, 0.67, 0.46), (0.95, 0.85, 0.63)
BLUE, BLUE_DEEP, TEAL = (0.36, 0.62, 0.84), (0.27, 0.50, 0.74), (0.25, 0.66, 0.68)
STONE, STONE_WARM = (0.78, 0.79, 0.80), (0.86, 0.84, 0.79)
GRASS, GRASS_LIGHT, LEAF = (0.38, 0.68, 0.28), (0.58, 0.82, 0.35), (0.27, 0.56, 0.28)
PINK, SKY, LEMON = (0.99, 0.58, 0.72), (0.50, 0.66, 0.97), (1.0, 0.86, 0.38)
LAMP, LAMP_DEEP, GLASS, DARK = (1.0, 0.93, 0.60), (1.0, 0.80, 0.38), (0.62, 0.86, 0.93), (0.22, 0.19, 0.22)
FRONT = V((0, -1, 0))
WALK, RAIL_X = 0.06, 1.24       # height of the planks; where the ropes of a boardwalk run


# --- tools ---

def flower(g, color, r, petals=5):
    """An open blossom that looks along +Z."""
    mid = V((0, 0, 0.0))
    g.paint = color
    for i in range(petals):
        a = i * math.tau / petals
        l, tip, m = [spot(a + d, r * k, r * 0.25) for d, k in ((-0.52, 0.85), (0, 1.12), (0.52, 0.85))]
        for t, c in (((mid, l, tip), (0.80, 0.95, 1)), ((mid, tip, m), (0.80, 1, 0.95))):
            g.tri(t, [UP] * 3, c, 0.7, UP)
    g.paint = GOLD if color != LEMON else WHITE
    ring = [spot(i * math.tau / 4, r * 0.32, r * 0.14) for i in range(4)]
    for i in range(4):
        g.tri((ring[i], ring[(i + 1) % 4], V((0, 0, r * 0.38))), [UP] * 3, (0.88, 0.88, 1), 0.6, UP)


def blossoms(g, at, size, rng, colors, n=3):
    """A few stalks with flowers that look at the sky."""
    for i in range(n):
        o = spot(i * 2.4 + at[0] * 5, size * 0.42 * (i > 0))
        top = V(at) + o * 1.3 + UP * size * rng.uniform(0.75, 1.1)
        g.paint = LEAF
        tube(g, [V(at) + o * 0.5 - UP * 0.05, top], [size * 0.035] * 2, 3, (0.8, 1))
        put(g, top, (UP * 1.2 + o + FRONT * 0.4).normalized(), i, size * 0.30, flower, colors[i % len(colors)], 1.0)


def net(g, at, nu, nv, color, w=0.018, soft=UP):
    """Cords crossing slantwise over the sheet at(u, v) -> point."""
    g.paint = color
    p = {(i, j): at(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)}
    cords = [((i, j), (i + 1, j + 1)) if (i + j) % 2 else ((i + 1, j), (i, j + 1)) for i in range(nu) for j in range(nv)]
    cords += [((i, j), (i + 1, j)) for i in range(nu) for j in (0, nv)] + [((i, j), (i, j + 1)) for i in (0, nu) for j in range(nv)]
    for a, b in cords:
        a, b = p[a], p[b]
        side = (b - a).cross(soft).normalized() * w
        leaf(g, (a - side, a + side, b + side), (1, 0.94, 0.94), soft, 0.7, 0.88)
        leaf(g, (a - side, b + side, b - side), (1, 0.94, 1), soft, 0.7, 0.88)


def ball(g, at, r, color, seg=8, band=None):
    """A float: a round one, with a band round it if given."""
    b = band or color
    lathe(g, V(at) - UP * r, [(0, 0), (r * 0.72, r * 0.30), (r * 0.98, r * 0.78, b), (r * 0.98, r * 1.22), (r * 0.72, r * 1.70), (0, r * 2)], color, seg, 0.9)


def fish(g, back, belly):
    """1 unit from nose (+Z) to tail, swimming along Z with its back to +X."""
    rows = [(0.50, 0.035), (0.40, 0.13), (0.22, 0.20), (0.0, 0.20), (-0.20, 0.12), (-0.32, 0.055)]
    seg = 8
    at = lambda i, a: V((math.cos(a) * rows[i][1], math.sin(a) * rows[i][1] * 0.58, rows[i][0]))
    for i in range(len(rows) - 1):
        for s in range(seg):
            a, b = s * math.tau / seg, (s + 1) * math.tau / seg
            m = (a + b) / 2
            g.paint = back if math.cos(m) > -0.6 else belly
            q = (at(i, a), at(i, b), at(i + 1, b), at(i + 1, a))
            for t in ((0, 1, 2), (0, 2, 3)):
                g.tri([q[e] for e in t], [V((q[e].x, q[e].y * 2, 0)).normalized() for e in t], (1, 1, 1), 0.7, spot(m))
    g.paint = back
    side = V((0, 1, 0))
    leaf(g, ((0, 0, -0.27), (0.21, 0, -0.52), (0.02, 0, -0.43)), (0.8, 1, 0.9), side)
    leaf(g, ((0, 0, -0.27), (0.02, 0, -0.43), (-0.19, 0, -0.52)), (0.8, 0.9, 1), side)
    leaf(g, ((0.17, 0, 0.20), (0.31, 0, -0.02), (0.16, 0, -0.08)), (0.8, 1, 0.9), side)
    for s in (-1, 1):
        for r, y, c in ((0.052, 0.088, WHITE), (0.032, 0.100, DARK)):
            g.paint = c
            eye = V((0.035, s * y, 0.345))
            pts = [eye + V((math.cos(a) * r, 0, math.sin(a) * r)) for a in (k * math.tau / 6 for k in range(6))]
            for k in range(1, 5):
                g.tri((pts[0], pts[k], pts[k + 1]), [V((0, s, 0))] * 3, (1, 1, 1), 0, V((0, s, 0)))


def porthole(g, r, frame=WHITE):
    """A round window that looks along +Z, with +Y up."""
    lathe(g, (0, 0, -0.03), [(r * 1.28, 0), (r * 1.28, 0.09), (r * 1.16, 0.13), (r, 0.13), (r * 0.94, 0.07, GLASS), (0, 0.075, GLASS)], frame, 14, 0.2)
    g.paint = WHITE         # a glint, then the cross
    for x0, x1 in ((-0.52, -0.30), (-0.16, -0.06)):
        q = [V((x0 * r, -0.30 * r, 0.052)), V((x1 * r, -0.30 * r, 0.052)), V(((x1 + 0.5) * r, 0.52 * r, 0.052)), V(((x0 + 0.5) * r, 0.52 * r, 0.052))]
        g.tri(q[:3], [UP] * 3, (1, 1, 1), 0, UP)
        g.tri((q[0], q[2], q[3]), [UP] * 3, (1, 1, 1), 0, UP)
    box(g, (0, 0, 0.055), (r * 0.12, r * 1.9, 0.05), frame, 0.008)
    box(g, (0, 0, 0.055), (r * 1.9, r * 0.12, 0.05), frame, 0.008)


def arched(g, w, h, y0, y1, color, tone=1.0):
    """A slab with a round top, w wide and h high, standing in the wall from y0 (back) to y1 (front)."""
    r = w / 2
    out = [(r, 0), *((math.cos(a) * r, h - r + math.sin(a) * r) for a in (i * math.pi / 8 for i in range(9))), (-r, 0)]
    g.paint = color
    loft(g, [[V((x, y, z)) for x, z in out] for y in (y0, y1)], (tone * 0.85, tone))


def lifebuoy(g, r):
    """Red and white, facing +Z."""
    seg, k = 16, 6
    at = lambda i, s: spot(i * math.tau / seg, r + math.cos(s * math.tau / k) * r * 0.27, math.sin(s * math.tau / k) * r * 0.22 + r * 0.2)
    for i in range(seg):
        g.paint = RED if i % 4 < 2 else WHITE
        for s in range(k):
            q = (at(i, s), at(i + 1, s), at(i + 1, s + 1), at(i, s + 1))
            out = sum(q, V()) / 4 - spot((i + 0.5) * math.tau / seg, r, r * 0.2)
            for t in ((0, 1, 2), (0, 2, 3)):
                g.tri([q[e] for e in t], [out.normalized()] * 3, (1, 1, 1), 0.5, out)


def lamp(g, at, size=1.0):
    """A chubby lantern; `at` is the top of its ring."""
    at = V(at)
    q = lambda *rows: [(r * size, z * size, *c) for r, z, *c in rows]
    lathe(g, at - UP * 0.42 * size, q((0.05, 0.0), (0.12, 0.02), (0.12, 0.07), (0.10, 0.07, LAMP_DEEP), (0.155, 0.16, LAMP), (0.125, 0.28, TEAL), (0.145, 0.28, TEAL), (0.08, 0.35, TEAL), (0.03, 0.38, TEAL), (0.02, 0.42)), TEAL, 8, 0.4)


def timber(rng):
    """A board's own shade of wood."""
    t = rng.random()
    return [mix(a, b, t) for a, b in zip(WOOD, WOOD_PALE)]


def planks(g, wide, long, rng, z=WALK, pitch=0.4):
    """Boards across X, from y = -long/2 to long/2, their tops at z."""
    n = round(long / pitch)
    for i in range(n):
        y, w = (i + 0.5) * pitch - long / 2, wide - rng.uniform(0, 0.07)
        box(g, (rng.uniform(-0.012, 0.012), y, z - 0.055), (w, pitch - 0.035, 0.11), timber(rng), 0.022)
        g.paint = WOOD_DARK
        for s in (-1, 1):       # nail heads
            for e in (-0.08, 0.08):
                c = V((s * (wide / 2 - 0.24), y + e, z + 0.003))
                q = [c + spot(k * math.tau / 4, 0.022) for k in range(4)]
                g.tri(q[:3], [UP] * 3, (1, 1, 1), 0, UP)
                g.tri((q[0], q[2], q[3]), [UP] * 3, (1, 1, 1), 0, UP)


def pile(g, x, y, top, r=0.085, wrap=0.58):
    """A round post from under the water, a turn of rope below its head."""
    lathe(g, (x, y, -0.5), [(r * 1.1, 0), (r, 0.5), (r, top + 0.40), (r * 1.14, top + 0.42, WOOD_PALE), (r * 1.14, top + 0.47, WOOD_PALE), (r * 0.70, top + 0.5, WOOD_PALE), (0, top + 0.5, WOOD_PALE)], WOOD, 9, 0.7)
    coil(g, (x, y, wrap - 0.03), r * 1.08, 0.026, ROPE, 2, UP, 8)


def rope(g, a, b, sag=0.14, r=0.030, n=8):
    line(g, a, b, r, ROPE, sag, n, 5)


# --- buildings ---

def lighthouse(tint, g, rng):
    """10 m tall. The lamp's middle is at z = 8.0."""
    lathe(g, (0, 0, -0.4), [(1.90, 0), (1.92, 0.75), (1.80, 1.00, GRASS), (1.40, 1.14, GRASS)], STONE, 20, 0.6)
    for i in range(10):         # the foot: boulders, and a gap for the steps
        a = -math.pi / 2 + mix(0.44, math.tau - 0.44, i / 9)
        g.paint = (STONE, STONE_WARM)[i % 2]
        w = rng.uniform(0.46, 0.56)
        stone(g, spot(a, 1.72, -0.15), (w, w, rng.uniform(0.78, 1.10)), rng, 9, 2, 0, (0.74, 1.04))
    z0, z1, rows = 0.6, 6.75, []
    width = lambda z: mix(1.50, 0.98, ((z - z0) / (z1 - z0)) ** 0.85)
    for i in range(5):
        lo, hi, proud = mix(z0, z1, i / 5), mix(z0, z1, (i + 1) / 5), 0.045 * (i % 2)
        for z in (lo, (lo + hi) / 2, hi):
            rows.append((width(z) + proud, z, RED if i % 2 else WHITE))
    lathe(g, (0, 0, 0), rows, WHITE, 24, 0.95)
    lathe(g, (0, 0, 0), [(1.62, 0.70), (1.62, 0.86), (1.50, 0.94)], STONE_WARM, 24, 0.4)
    # The gallery with its railing.
    lathe(g, (0, 0, 0), [(0.98, 6.55), (1.10, 6.72), (1.44, 6.92), (1.56, 6.95, RED), (1.56, 7.10, WHITE), (0.7, 7.12)], WHITE, 24, 0.5)
    for i in range(12):
        p = spot(i * math.tau / 12, 1.44)
        g.paint = WHITE
        tube(g, [p + UP * 7.08, p + UP * 7.72], [0.042] * 2, 5, (0.86, 1))
    coil(g, (0, 0, 7.42), 1.44, 0.028, WHITE, 1, UP, 24, 4)
    coil(g, (0, 0, 7.76), 1.44, 0.055, RED, 1, UP, 24, 5)
    # The lamp behind its panes, and a cap over it.
    lathe(g, (0, 0, 0), [(0.86, 7.10), (0.86, 7.36), (0.78, 7.40, LAMP_DEEP), (0.80, 7.66, LAMP), (0.80, 8.30, LAMP), (0.78, 8.66, LAMP)], WHITE, 16, 0.8)
    for i in range(8):
        p = spot((i + 0.5) * math.tau / 8, 0.80)
        g.paint = WHITE
        tube(g, [p + UP * 7.36, p + UP * 8.68], [0.045] * 2, 4, (0.95, 1))
    coil(g, (0, 0, 8.0), 0.80, 0.030, WHITE, 1, UP, 16, 4)
    lathe(g, (0, 0, 0), [(0.76, 8.64), (0.94, 8.60), (1.00, 8.67), (0.95, 8.76), (0.80, 9.00), (0.54, 9.24), (0.24, 9.38), (0.15, 9.41, GOLD), (0.09, 9.48, GOLD), (0.17, 9.60, GOLD), (0.09, 9.72, GOLD), (0.03, 9.75, GOLD), (0.02, 10.10)], RED, 16, 0.85)
    put(g, (0, 0, 9.98), V((0.75, 0.66, 0)), math.pi / 2, 0.62, fish, GOLD, GOLD)
    # Door, steps, windows.
    keep = g.place
    g.place = keep @ Matrix.Translation((0, 0, 0.72))
    arched(g, 1.16, 1.72, -1.1, -1.56, STONE_WARM)
    arched(g, 0.88, 1.54, -1.2, -1.61, TEAL)
    for x in (-0.15, 0.15):
        box(g, (x, -1.612, 0.62), (0.025, 0.012, 1.16), (0.17, 0.48, 0.52), 0.003)
    ball(g, (0.28, -1.65, 0.66), 0.055, GOLD, 6)
    put(g, (0, -1.60, 1.16), FRONT, 0, 1, porthole, 0.13, GOLD)
    g.place = keep
    for i, z in enumerate((0.72, 0.48, 0.24)):
        box(g, (0, -1.68 - i * 0.25, z / 2 - 0.05), (1.10 + i * 0.12, 0.52, z + 0.1), STONE_WARM, 0.05, 0, (0, 0), 1.04 - i * 0.03)
    for a, z in ((-0.75, 2.55), (-1.57, 3.70), (-0.75, 4.95), (0.45, 3.70), (2.2, 3.0), (3.5, 4.8)):
        put(g, spot(a, width(z) + (0.04 if 1.83 < z < 3.06 or 4.29 < z < 5.52 else 0), z), (spot(a) + UP * 0.08).normalized(), 0, 1, porthole, 0.25)
    skin = Skin(g)
    for a, r, s in ((-0.85, 1.78, 0.50), (0.1, 1.72, 0.42), (0.95, 1.78, 0.50), (2.3, 1.75, 0.5), (3.6, 1.75, 0.46), (-2.2, 1.80, 0.46)):
        tuft(g, skin.drop(*spot(a, r).xy)[0] - UP * 0.06, s, 7, rng, (GRASS, GRASS_LIGHT), 0.14)
    for a, r, c in ((-0.45, 1.74, (PINK, WHITE)), (-2.55, 1.74, (LEMON, WHITE)), (1.5, 1.74, (SKY, PINK)), (0.45, 1.80, (LEMON, PINK)), (-1.15, 1.86, (WHITE, SKY))):
        blossoms(g, skin.drop(*spot(a, r).xy)[0], 0.42, rng, c)
    for a, s in ((-0.62, 0.46), (0.6, 0.42), (-2.2, 0.46), (2.9, 0.44)):
        tuft(g, spot(a, 2.12), s, 6, rng, (GRASS_LIGHT, GRASS), 0.12)


ROOF_Y, ROOF_D, ROOF_X, ROOF_TOP, ROOF_H = 0.36, 1.86, 1.95, 4.30, 1.62      # middle, half depth, half length, ridge, rise


def roof(x, d, side, lift=0.0):
    """A point of the hut's roof: d from the ridge (0) to the eave (1)."""
    def at(d):
        z = ROOF_TOP - ROOF_H * (0.42 * d + 0.58 * (1 - math.cos(d * 1.15)) / (1 - math.cos(1.15)))
        return V((x, ROOF_Y + side * d * ROOF_D, z + 0.16 * (x / ROOF_X) ** 2))
    way = at(d + 0.02) - at(d - 0.02)
    return at(d) + V((0, -way.z * side, way.y * side)).normalized() * lift


def shingles(g, rng, rows=7, across=10):
    for side in (-1, 1):
        for r in range(rows):
            d0, d1 = [(q / rows) ** 0.92 for q in (r, r + 1)]
            shift = 0.5 * (r % 2)
            for i in range(across + r % 2):
                a, b = [max(0, min(1, (i + e - shift) / across)) * 2 * ROOF_X - ROOF_X for e in (0.02, 0.98)]
                tone = rng.uniform(0.90, 1.06)
                g.paint = BLUE_DEEP if rng.random() < 0.22 else BLUE
                rim = [roof(mix(a, b, u), mix(d0, d1, v), side, 0.085) for u, v in ((0, 0.62), (0.14, 0.94), (0.5, 1.12), (0.86, 0.94), (1, 0.62))]
                top = [roof(x, d0, side, 0.015) for x in (a, b)]
                soft = (roof(0, (d0 + d1) / 2, side, 1) - roof(0, (d0 + d1) / 2, side)).normalized()
                poly, c = [top[0], *rim, top[1]], [0.74, 0.95, 1.05, 1.08, 1.05, 0.95, 0.74]
                for k in range(1, 6):
                    g.tri((poly[0], poly[k], poly[k + 1]), [soft] * 3, [q * tone for q in (c[0], c[k], c[k + 1])], 0.5, soft)
                for p, q in zip(rim, rim[1:]):      # its thickness
                    e, f = p - soft * 0.09, q - soft * 0.09
                    out = V((0, side, -0.4))
                    g.tri((p, q, f), [out] * 3, [0.66 * tone] * 3, 0, out)
                    g.tri((p, f, e), [out] * 3, [0.66 * tone] * 3, 0, out)


def stilt_hut(tint, g, rng):
    floor, x1, y0, y1 = 0.72, 1.52, -0.72, 1.62     # the walls; the porch is in front of them
    for x in (-1.85, 0.0, 1.85):
        for y in (-1.50, 0.15, 1.70):
            lathe(g, (x, y, -0.5), [(0.155, 0), (0.14, 0.5), (0.13, 1.16)], WOOD_DARK, 8, 0.7)
    for y in (-1.50, 1.70):
        for s in (-1, 1):
            bar(g, [(s * 1.80, y - 0.13, 0.08), (s * 0.95, y - 0.13, 0.58)], 0.09, 0.07, WOOD, V((0, 0, 1)))
    for x in (-1.85, 1.85):
        box(g, (x, 0.1, floor - 0.16), (0.16, 3.62, 0.16), WOOD_DARK, 0.03)
    for y in (-1.62, 1.80):
        box(g, (0, y, floor - 0.16), (4.0, 0.14, 0.16), WOOD_DARK, 0.03)
    for i in range(12):         # floor boards run from front to back
        x = -2.05 + (i + 0.5) * 4.1 / 12
        box(g, (x, 0.1 + rng.uniform(-0.03, 0.03), floor - 0.045), (0.325, 3.75, 0.09), timber(rng), 0.02)
    for i in range(3):
        z = floor * (0.78 - i * 0.26)
        box(g, (-0.78, -1.90 - i * 0.22, z - 0.04), (1.05, 0.29, 0.09), WOOD_PALE, 0.02, 0, (0, 0), 0.95)
    for x in (-1.24, -0.32):
        bar(g, [(x, -1.72, floor - 0.12), (x, -2.44, 0.02)], 0.07, 0.17, WOOD_DARK)
    # Walls of upright boards; those of the gables reach up into the roof.
    under = lambda y: roof(0, min(1, abs(y - ROOF_Y) / ROOF_D), 1 if y > ROOF_Y else -1).z - 0.03
    for i in range(8):
        w = 2 * x1 / 8
        for y in (y0, y1):
            top = under(y)
            box(g, (-x1 + (i + 0.5) * w, y, (floor + top) / 2), (w - 0.012, 0.12, top - floor), WHITE, 0.02, 0, (0, 0), rng.uniform(0.91, 1.0))
    for i in range(7):
        w = (y1 - y0) / 7
        a, b = y0 + i * w, y0 + (i + 1) * w
        top = min(under(a), under(b)) + 0.05
        for x in (-x1, x1):
            box(g, (x, (a + b) / 2, (floor + top) / 2), (0.12, w - 0.012, top - floor), WHITE, 0.02, 0, (0, 0), rng.uniform(0.91, 1.0))
    for x in (-x1, x1):
        for y in (y0, y1):
            box(g, (x, y, (floor + under(y)) / 2), (0.19, 0.19, under(y) - floor), WOOD, 0.03)
    for x in (-x1, x1):
        box(g, (x, (y0 + y1) / 2, floor + 0.09), (0.17, y1 - y0, 0.18), WOOD, 0.03)
    box(g, (0, y0, floor + 0.09), (2 * x1, 0.17, 0.18), WOOD, 0.03)
    # Roof.
    shingles(g, rng)
    for side in (-1, 1):
        for i in range(5):      # the boards under the shingles, dark where they show in a gap
            for j in range(4):
                g.paint = WOOD
                q = [roof(mix(-1, 1, u / 4) * ROOF_X, v / 5, side, -0.03) for u, v in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))]
                for t in ((0, 1, 2), (0, 2, 3)):
                    g.tri([q[e] for e in t], [-UP] * 3, (0.62,) * 3, 0.3, V((0, -side * 0.5, -1)))
                g.paint = BLUE_DEEP
                for t in ((0, 1, 2), (0, 2, 3)):
                    g.tri([q[e] + UP * 0.02 for e in t], [UP] * 3, (0.72,) * 3, 0.3, V((0, side * 0.5, 1)))
        for x in (-ROOF_X, ROOF_X):
            bar(g, [roof(x, d, side, 0.02) for d in (0, 0.2, 0.4, 0.6, 0.8, 1.04)], 0.15, 0.24, WHITE, tones=[1.0] * 6)
        bar(g, [roof(x, 1.0, side, -0.05) for x in (-ROOF_X, 0, ROOF_X)], 0.10, 0.12, WOOD, V((0, 0, 1)))
    g.paint = BLUE_DEEP
    ridge = [mix(-1.04, 1.04, i / 8) * ROOF_X for i in range(9)]
    tube(g, [roof(x, 0, 1, 0.07) for x in ridge], [0.13] * 9, 8, [1.1 if i % 2 else 1.0 for i in range(9)])
    for x in (-ROOF_X * 1.05, ROOF_X * 1.05):
        ball(g, roof(x, 0, 1, 0.09), 0.17, WHITE, 8)
    # Door, windows, lantern.
    keep = g.place
    g.place = keep @ Matrix.Translation((-0.78, y0, floor))
    arched(g, 1.04, 1.66, 0.0, -0.11, WOOD)
    arched(g, 0.80, 1.50, 0.0, -0.15, RED)
    for x in (-0.14, 0.14):
        box(g, (x, -0.152, 0.60), (0.022, 0.012, 1.1), (0.74, 0.29, 0.26), 0.003)
    ball(g, (0.26, -0.19, 0.68), 0.045, GOLD, 6)
    g.place = keep
    put(g, (0.62, y0 - 0.07, 1.62), FRONT, 0, 1, porthole, 0.33, WOOD_PALE)
    put(g, (x1 + 0.07, 0.95, 1.72), V((1, 0, 0)), 0, 1, porthole, 0.33, WOOD_PALE)
    put(g, (-x1 - 0.07, 0.45, 1.80), V((-1, 0, 0)), 0, 1, porthole, 0.36, WOOD_PALE)
    put(g, (x1 + 0.06, 0.02, 1.62), V((1, 0, 0)), 0, 1, lifebuoy, 0.30)
    lamp(g, (-1.62, -1.25, 2.36), 1.0)
    line(g, (-1.62, -1.25, 2.36), (-1.62, -1.25, 2.66), 0.014, ROPE, 0, 1)
    # Porch rail with a net over it, floats on strings, a pot of flowers.
    for x, y in ((-1.95, -1.66), (-0.12, -1.66), (0.95, -1.66), (1.95, -1.66), (1.95, -0.66), (-1.95, -0.66)):
        lathe(g, (x, y, floor), [(0.075, 0), (0.07, 0.74), (0.09, 0.76, WOOD_PALE), (0.09, 0.80, WOOD_PALE), (0.0, 0.85)], WOOD, 8, 0.6)
    g.paint = WOOD_PALE
    for a, b in (((-0.12, -1.66), (1.95, -1.66)), ((1.95, -1.66), (1.95, -0.66)), ((-1.95, -1.66), (-1.95, -0.66))):
        tube(g, [(*a, floor + 0.66), (*b, floor + 0.66)], [0.05] * 2, 6, (0.95, 1))
    wave = lambda u, v: V((mix(0.05, 1.80, u), -1.72 - 0.16 * math.sin(v * 1.6) - 0.05 * math.sin(u * 11), floor + 0.72 - v * (0.80 + 0.12 * math.sin(u * 9))))
    net(g, wave, 9, 5, TEAL, 0.017, V((0, -1, 0.3)).normalized())
    for u, c in ((0.0, RED), (0.27, LEMON), (0.52, RED), (0.78, LEMON), (1.0, RED)):
        ball(g, wave(u, 1), 0.085, c, 7)
    for i, (x, drop, c) in enumerate(((0.05, 0.42, RED), (0.32, 0.66, LEMON), (1.40, 0.62, TEAL), (1.68, 0.38, RED))):
        a = roof(x, 0.99, -1, -0.05)
        line(g, a, a - UP * drop, 0.013, ROPE, 0, 1)
        ball(g, a - UP * (drop + 0.10), 0.12, c, 8, WHITE)
    lathe(g, (-1.62, -1.32, floor), [(0.13, 0), (0.20, 0.24), (0.22, 0.24), (0.22, 0.30), (0.17, 0.28, WOOD_DARK), (0, 0.28)], RED, 9, 0.5)
    tuft(g, (-1.62, -1.32, floor + 0.26), 0.30, 6, rng, (GRASS, GRASS_LIGHT), 0.10)
    blossoms(g, (-1.62, -1.32, floor + 0.28), 0.32, rng, (PINK, WHITE, LEMON), 4)
    for x, y, s in ((2.02, -1.72, 0.44), (-2.0, 1.9, 0.5), (2.02, 1.86, 0.46), (-2.05, -1.40, 0.40)):
        tuft(g, (x, y, 0), s, 6, rng, (GRASS, GRASS_LIGHT))


# --- jetty ---

def boardwalk(tint, g, rng):
    """4 m along Y, from edge to edge."""
    planks(g, 2.6, 4.0, rng)
    for s in (-1, 1):
        x = s * RAIL_X
        box(g, (s * 0.95, 0, WALK - 0.17), (0.16, 4.0, 0.13), WOOD_DARK, 0.02)
        for y in (-1, 1):
            pile(g, x, y, 0.70)
        g.paint, n = ROPE, 16
        hang = lambda y: 0.58 - 0.13 * (1 - ((y + 1) % 2 - 1) ** 2)       # tied at y = -1 and 1, lowest at -2, 0 and 2
        tube(g, [(x, y, hang(y)) for y in (i / 4 - 2 for i in range(n + 1))], [0.030] * (n + 1), 5, [1.0 if i % 2 else 0.88 for i in range(n + 1)])


def jetty_end(tint, g, rng):
    """4 x 4 m, open at +Y, where a boardwalk joins."""
    planks(g, 4.0, 4.0, rng)
    e = 1.90
    for x in (-1.5, 0, 1.5):
        box(g, (x, 0, WALK - 0.17), (0.16, 3.96, 0.13), WOOD_DARK, 0.02)
    ring = [(RAIL_X, 1.92), (e, 1.92), (e, 0), (e, -e), (0.62, -e), (-0.62, -e), (-e, -e), (-e, 0), (-e, 1.92), (-RAIL_X, 1.92)]
    for i, (x, y) in enumerate(ring):
        if (x, y) != (e, -e):
            pile(g, x, y, 0.70)
        if i and i != 5:        # between the two in the middle one steps into a boat
            a, b = V((*ring[i - 1], 0.58)), V((x, y, 0.58))
            rope(g, a, b, 0.13 if (b - a).length > 1 else 0.05)
    # The lantern stands on the corner that the camera sees first.
    lathe(g, (e, -e, -0.5), [(0.11, 0), (0.10, 0.6), (0.075, 2.55), (0.10, 2.58, WOOD_PALE), (0.10, 2.66, WOOD_PALE), (0, 2.72)], WOOD, 9, 0.7)
    coil(g, (e, -e, 0.55), 0.105, 0.026, ROPE, 2, UP, 8)
    bar(g, [(e + 0.10, -e, 1.98), (e - 0.68, -e, 2.06)], 0.07, 0.07, WOOD_DARK, UP)
    bar(g, [(e, -e, 1.66), (e - 0.36, -e, 2.00)], 0.05, 0.05, WOOD_DARK, UP)
    lamp(g, (e - 0.56, -e, 2.02), 1.45)
    # Mooring post.
    m = V((-1.28, -1.30, 0))
    lathe(g, m, [(0.21, 0.0), (0.20, 0.62), (0.25, 0.66, WOOD_PALE), (0.25, 0.76, WOOD_PALE), (0.17, 0.84, WOOD_PALE), (0, 0.86)], WOOD_DARK, 11, 0.6)
    coil(g, m + UP * 0.26, 0.235, 0.045, ROPE, 4, UP, 11, 5)
    for k in range(3):
        coil(g, m + V((0.62, 0.18, WALK + 0.045 + k * 0.010)), 0.30 - k * 0.095, 0.048, ROPE, 1, UP, 12, 5)
    line(g, m + V((0.22, 0.02, 0.30)), m + V((0.45, 0.02, WALK + 0.04)), 0.042, ROPE, 0.03, 4, 5)
    # Crate of fish.
    g.place = Matrix.Translation((1.24, 0.42, WALK)) @ Matrix.Rotation(0.25, 4, "Z")
    w, d, h = 0.92, 0.66, 0.42
    box(g, (0, 0, 0.04), (w, d, 0.08), WOOD, 0.01)
    for z in (0.12, 0.31):
        for s in (-1, 1):
            box(g, (0, s * d / 2, z), (w, 0.05, 0.16), WOOD_PALE, 0.012, 0, (0, 0), rng.uniform(0.92, 1))
            box(g, (s * w / 2, 0, z), (0.05, d, 0.16), WOOD_PALE, 0.012, 0, (0, 0), rng.uniform(0.92, 1))
    for x in (-1, 1):
        for y in (-1, 1):
            box(g, (x * w / 2, y * d / 2, h / 2), (0.09, 0.09, h + 0.02), WOOD, 0.015)
    g.paint = (0.90, 0.97, 1.0)     # ice
    stone(g, (0, 0, 0.12), (0.44, 0.31, 0.22), rng, 5, 1, 0, (0.86, 1.0))
    for x, y, z, turn, tip, c in ((-0.22, 0.02, 0.38, 0.2, 0.25, BLUE), (0.02, -0.04, 0.42, -0.25, 0.30, (0.98, 0.60, 0.42)), (0.25, 0.03, 0.39, 0.30, 0.22, (0.40, 0.72, 0.76))):
        way = (spot(math.pi / 2 + turn) * -1 + UP * tip).normalized()
        put(g, (x, y, z), way, 1.2, 0.66, fish, c, WHITE)
    g.place = Matrix.Identity(4)


def net_rack(tint, g, rng):
    """2.6 m along X."""
    top = 1.55
    for x in (-1.12, 1.12):
        for s in (-1, 1):
            g.paint = WOOD if s > 0 else WOOD_DARK
            foot, head = V((x + 0.04 * s, s * 0.52, -0.2)), V((x + 0.04 * s, -s * 0.13, 1.80))
            tube(g, [foot, foot.lerp(head, 0.5), head], [0.075, 0.065, 0.055], 7, (0.78, 1, 1.08))
        coil(g, (x - 0.06, 0, top - 0.10), 0.115, 0.03, ROPE, 3, V((1, 0, 0)), 8)
    g.paint = WOOD_PALE
    tube(g, [(-1.32, 0, top + 0.02), (0, 0, top - 0.02), (1.32, 0, top + 0.03)], [0.055, 0.062, 0.052], 7, (1, 0.95, 1))
    # The net is thrown over the pole and hangs lower in front.
    def sheet(u, v):
        x, over = mix(-0.34, 0.92, u), v * 1.75 - 0.52       # length of cord from the pole, negative behind it
        y = -math.copysign(min(abs(over) * 1.2, 0.09) + 0.20 * max(0, abs(over) - 0.05), over)
        return V((x * (1 + 0.10 * abs(over)), y - 0.045 * math.sin(u * 14) * min(1, abs(over) * 2), top + 0.06 - abs(over) * (1 - 0.09 * math.sin(u * 7 + 1))))
    net(g, sheet, 10, 12, TEAL, 0.017, V((0, -1, 0.5)).normalized())
    for u, c in ((0.0, RED), (0.2, LEMON), (0.4, GLASS), (0.6, RED), (0.8, LEMON), (1.0, GLASS)):
        ball(g, sheet(u, 1) - UP * 0.03, 0.095, c, 8)
    for x, l, c in ((-0.62, 0.52, BLUE), (-0.90, 0.46, (0.98, 0.60, 0.42))):      # by the tail
        a = V((x, -0.02, top - 0.04))
        line(g, a, a - UP * 0.20, 0.014, ROPE, 0, 1)
        put(g, a - UP * (0.12 + l * 0.5), V((0, 0, -1)), 2.2 if x > -0.8 else 2.6, l, fish, c, WHITE)
        coil(g, (x - 0.02, 0, top), 0.07, 0.018, ROPE, 2, V((1, 0, 0)), 7)
    for i, (x, c) in enumerate(((-1.22, GLASS), (-1.27, RED))):         # glass floats in slings at the end of the pole
        a = V((x, -0.02, top))
        line(g, a, a - UP * (0.22 + i * 0.30), 0.013, ROPE, 0, 1)
        ball(g, a - UP * (0.33 + i * 0.30), 0.12, c, 9, WHITE if i else (0.45, 0.76, 0.86))
    for x, y, s in ((-1.12, -0.56, 0.36), (1.18, -0.52, 0.40), (1.10, 0.56, 0.36)):
        tuft(g, (x, y, 0), s, 5, rng, (GRASS, GRASS_LIGHT))


# --- plants ---

def reeds(tint, g, rng):
    for i in range(24):
        a, k = i * 2.4 + rng.uniform(-0.3, 0.3), math.sqrt((i + 0.5) / 24)
        o, side = spot(a), spot(a + math.pi / 2 + rng.uniform(-0.5, 0.5))
        h, w = rng.uniform(0.80, 1.15) * (1.08 - 0.42 * k), side * 0.040
        root = spot(a, 0.30 * k, -0.15)
        mid, tip = root + o * 0.05 + UP * (0.15 + h * 0.58), root + o * (0.10 + 0.20 * k) + UP * (0.15 + h)
        soft = (UP + o * 0.4).normalized()
        g.paint = (GRASS, GRASS_LIGHT, (0.46, 0.75, 0.36))[i % 3]
        for t, c in (((root - w, root + w, mid + w), (0.58, 0.58, 0.9)), ((root - w, mid + w, mid - w), (0.58, 0.9, 0.9)), ((mid - w, mid + w, tip), (0.9, 0.9, 1.05))):
            leaf(g, t, c, soft, 0.85, 1, True)
    for i in range(6):
        p = spot(i * 2.4 + 0.5, 0.06 + 0.036 * i, -0.15)
        way = (UP + spot(i * 2.4 + 0.5, 0.03 + 0.022 * i)).normalized()
        h = rng.uniform(0.98, 1.18) - 0.035 * i
        g.paint = (0.48, 0.70, 0.32)
        tube(g, [p, p + way * (h + 0.10)], [0.014, 0.012], 3, (0.6, 1))
        put(g, p + way * h, way, i, 1, lambda g: lathe(g, (0, 0, 0), [(0, 0), (0.048, 0.03), (0.050, 0.24), (0, 0.28)], (0.62, 0.38, 0.22), 5, 0.8))
        g.paint = LEMON
        tube(g, [p + way * (h + 0.26), p + way * (h + 0.36)], [0.012, 0.004], 3, (0.9, 1))


def lotus(g, size):
    """Three storeys of petals, 1 unit to the outer tips."""
    for n, r, tilt, c, shift in ((8, 1.0, 0.30, PINK, 0), (7, 0.80, 0.85, (1.0, 0.76, 0.84), 0.4), (5, 0.52, 1.25, WHITE, 0.1)):
        for i in range(n):
            a = shift + i * math.tau / n
            o, side = spot(a), spot(a + math.pi / 2)
            way = o * math.cos(tilt) + UP * math.sin(tilt)
            root, up = o * 0.08 + UP * 0.04, (UP - o * 0.3).normalized()
            mid, tip = root + way * r * 0.58 - up * 0.03, root + way * r + up * 0.10
            w = side * r * 0.27
            g.paint = c
            leaf(g, (root, mid - w, tip), (1.12, 1.05, 0.88), up, 0.7, 0.86)
            leaf(g, (root, tip, mid + w), (1.12, 0.88, 1.05), up, 0.7, 0.86)
    lathe(g, (0, 0, 0.05), [(0.10, 0), (0.17, 0.26), (0, 0.30)], LEMON, 6, 0.4)


def lilies(tint, g, rng):
    pads = ((-0.30, -0.22, 0.34), (0.32, -0.36, 0.30), (0.10, 0.26, 0.36), (-0.52, 0.30, 0.25), (0.62, 0.12, 0.23), (-0.08, -0.62, 0.20), (-0.18, 0.66, 0.17), (0.50, 0.55, 0.20), (-0.68, -0.08, 0.15))
    for i, (x, y, r) in enumerate(pads):
        z, turn, n = 0.052 + 0.009 * (i % 3), i * 2.1 + 0.4, 9
        c = V((x, y, z - 0.002))
        g.paint = (GRASS, (0.34, 0.70, 0.42), GRASS_LIGHT)[i % 3]
        inner, outer = [[V((x, y, z + h)) + spot(turn + mix(0.24, math.tau - 0.24, k / n), r * q) for k in range(n + 1)] for q, h in ((0.80, 0.0), (1.0, 0.007))]
        for k in range(n):
            s = [1.0 if e % 2 else 0.90 for e in (k, k + 1)]
            g.tri((c, inner[k], inner[k + 1]), [UP] * 3, (0.74, *s), 0, UP)
            g.tri((inner[k], outer[k], outer[k + 1]), [UP] * 3, (1.16, 1.22, 1.22), 0, UP)
            g.tri((inner[k], outer[k + 1], inner[k + 1]), [UP] * 3, (1.16, 1.22, 1.16), 0, UP)
    put(g, (-0.02, -0.12, 0.05), UP, 0.3, 0.27, lotus, 1)
    put(g, (0.42, 0.34, 0.05), UP, 1.0, 0.19, lotus, 1)


def hydrangea(tint, g, rng):
    lathe(g, (0, 0, -0.05), [(0.30, 0), (0.46, 0.34), (0.36, 0.74), (0, 0.90)], [c * 0.72 for c in LEAF], 7, 0.9)
    heads = [(0.0, 0.0, 0.86, 0.21)] + [(a, 0.36, 0.68 + 0.06 * (i % 2), 0.185) for i, a in enumerate(k * math.tau / 5 - 0.5 for k in range(5))] + [(a, 0.50, 0.36 + 0.07 * (i % 2), 0.165) for i, a in enumerate(k * math.tau / 6 for k in range(6))]
    for a, r, z, size in heads:
        at = spot(a, r, z)
        out = (spot(a, r * 1.2) + UP * 0.55).normalized()
        turn = out.to_track_quat("Z", "Y").to_matrix()
        lathe(tint, at - UP * size * 0.8, [(size * 0.55, 0), (size * 0.86, size * 0.8), (0, size * 1.66)], (0.62,) * 3, 7, 0.9)
        tint.paint = coast.WHITE
        for i in range(18):     # florets: square blossoms, each tilted its own way, on the darker ball
            z = 1 - 1.25 * (i + 0.5) / 18
            n = turn @ spot(i * 2.4, math.sqrt(1 - z * z), z)
            face = (n + V([rng.uniform(-0.22, 0.22) for _ in range(3)])).normalized()
            u = face.orthogonal().normalized()
            w, q = face.cross(u), rng.uniform(0, 1.5)
            pts = [at + n * size * 0.94 + (u * math.cos(q + k * math.pi / 2) + w * math.sin(q + k * math.pi / 2)) * size * 0.47 for k in range(4)]
            tone = rng.uniform(0.86, 1.0) * mix(0.80, 1.0, ramp(n.z, -0.6, 0.5))
            for t in ((0, 1, 2), (0, 2, 3)):
                tint.tri([pts[e] for e in t], [n] * 3, [(tone, tone * 0.90, tone, tone * 0.90)[e] for e in t], 0.6, n)
    for i in range(42):         # leaves look out between the heads
        z = mix(-0.02, 0.92, (i + 0.5) / 42)
        a = i * 2.4
        o = (spot(a, math.sqrt(1 - (z * 0.95) ** 2)) + UP * z * 0.9).normalized()
        p, side = V((o.x * 0.42, o.y * 0.42, 0.06 + z * 0.76)), spot(a + math.pi / 2)
        way = (spot(a) + UP * mix(-0.12, 0.3, z)).normalized()
        g.paint = (LEAF, GRASS, (0.36, 0.64, 0.30))[i % 3]
        l, up = rng.uniform(0.26, 0.33), (UP + spot(a) * 0.6).normalized()
        mid, tip = p + way * l * 0.52 + UP * 0.02, p + way * l - UP * 0.07
        w = side * l * 0.34
        leaf(g, (p, mid - w, tip), (0.66, 0.96, 1.08), up, 0.7, 0.75)
        leaf(g, (p, tip, mid + w), (0.66, 1.08, 0.96), up, 0.7, 0.75)


# --- the arch ---

def melt(blocks, rng, voxel, count, smooth):
    """Boulders melted into one skin of about `count` triangles. blocks: (middle, half sizes, flat places)"""
    bm = bmesh.new()
    for at, size, cuts in blocks:
        planes = [(spot(i * 2.4 + rng.uniform(-0.4, 0.4), math.sqrt(1 - z * z), z), rng.uniform(0.62, 0.84)) for i, z in ((i, rng.uniform(-0.7, 0.8)) for i in range(cuts))]
        new = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)["verts"]
        for v in new:
            p = v.co.copy()
            for n, d in planes:
                p -= n * max(0, p.dot(n) - d)
            v.co = V(at) + V([a * b for a, b in zip(p, size)])
    me = bpy.data.meshes.new("melt")
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("melt", me)
    bpy.context.collection.objects.link(o)
    m = o.modifiers.new("a", "REMESH"); m.mode, m.voxel_size = "VOXEL", voxel
    m = o.modifiers.new("b", "SMOOTH"); m.factor, m.iterations = 0.5, smooth
    bpy.context.view_layer.update()
    full = len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) * 2
    m = o.modifiers.new("c", "DECIMATE"); m.ratio = min(1, count / full)
    bpy.context.view_layer.update()
    done = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    done.calc_loop_triangles()
    tris = [[(done.vertices[i].co.copy(), done.vertices[i].normal.copy()) for i in t.vertices] for t in done.loop_triangles]
    bpy.data.objects.remove(o)
    return tris


def vine(g, skin, x, y0, side, length, rng):
    """Leaves on a string that hangs down the face of the arch."""
    face = V((0, side, 0))
    n = max(3, int(length / 0.24))
    top = skin.drop(x, y0)[0]
    for i in range(n):
        t = (i + 0.5) / n
        p = V((x + 0.10 * math.sin(i * 1.3 + x), y0, top.z - 0.1 - length * t))
        hit, normal = skin.tree.ray_cast(V((p.x, side * 9, p.z)), -face)[:2]
        p = hit + face * 0.07 if hit and hit.y * side > 0 else V((p.x, y0 + side * 0.05, p.z))
        for s in (-1, 1):
            g.paint = (GRASS, LEAF, GRASS_LIGHT)[(i + (s > 0)) % 3]
            size = mix(0.34, 0.18, t)
            o = V((s * 0.75, side * 0.25, -0.65)).normalized() * size
            w = V((s * 0.5, 0, 0.6)) * size * 0.5
            soft = (face + UP * 0.6).normalized()
            leaf(g, (p, p + o * 0.5 + w, p + o), (0.75, 1, 1), soft, 0.7, 0.8)
            leaf(g, (p, p + o, p + o * 0.5 - w), (0.75, 1, 0.9), soft, 0.7, 0.8)


def sea_arch(tint, g, rng):
    """9 m along X; one looks through it along Y."""
    rock = [((-3.75, -0.70, 0.0), (0.85, 0.80, 1.05), 7), ((3.80, 0.45, 0.0), (0.75, 0.80, 1.30), 7), ((2.35, -0.95, -0.1), (0.65, 0.55, 0.75), 7)]
    for x, z, w, d, h in ((-2.85, 0.1, 1.55, 1.40, 1.0), (-2.95, 1.35, 1.25, 1.20, 0.75), (-2.70, 2.45, 1.40, 1.30, 0.80), (-2.45, 3.55, 1.35, 1.20, 0.75), (-1.95, 4.55, 1.85, 1.30, 0.85), (0.0, 5.0, 2.2, 1.12, 0.80), (1.75, 4.55, 1.75, 1.25, 0.90),
                          (2.60, 3.45, 1.10, 1.10, 0.75), (2.85, 2.35, 1.25, 1.20, 0.75), (2.90, 1.25, 1.00, 1.02, 0.75), (3.00, 0.1, 1.25, 1.25, 0.95)):
        rock.append(((x, rng.uniform(-0.08, 0.08), z), (w * 1.10, d * 1.10, h * 1.16), 10))       # bed upon bed
    off = V((3.1, 7.7, 1.9))
    for t in melt(rock, rng, 0.12, 3800, 3):
        if max(p.z for p, _ in t) < -0.45:
            continue
        cols = []
        for p, n in t:
            bed = math.sin(p.z * 3.1 + 0.8 * noise.noise(p * 0.5 + off))        # beds in the stone
            c = mix(0.66, 1.0, ramp(n.z, -0.7, 0.6)) * (0.92 + 0.08 * bed) * mix(0.90, 1.0, ramp(p.z, 0.3, 3))
            cols.append(c * mix(0.56, 1.0, ramp(p.z + 0.15 * noise.noise(p * 1.6 + off), 0.28, 0.50)))
        tint.tri([p for p, _ in t], [n for _, n in t], cols, 0.55)
    skin = Skin(tint)
    turf = []
    for i in range(15):         # a thick cushion on the crown, with lobes that hang over
        x = mix(-3.35, 3.15, i / 14)
        z = skin.drop(x, 0)[0].z
        turf.append(((x, 0, z - 0.02), (0.62, 1.02 if 1 < i < 13 else 0.75, 0.42), 0))
        for s in (-1, 1):
            y = s * rng.uniform(0.86, 1.02) * (1 if 1 < i < 13 else 0.7)
            low = skin.drop(x, y)[0].z
            turf.append(((x + rng.uniform(-0.1, 0.1), y, max(low, z - 0.7) - 0.05), (0.34, 0.26, rng.uniform(0.34, 0.66)), 0))
    for x, y, z in ((-4.05, -0.75, 0.0), (3.95, 0.45, 0.0)):       # and a tuft of it on the low shoulders
        p = skin.drop(x * 0.96, y)[0]
        turf.append((p - UP * 0.05, (0.52, 0.50, 0.24), 0))
    for t in melt(turf, rng, 0.10, 2400, 4):
        mid = sum((p for p, _ in t), V()) / 3
        hit, normal, _, far = skin.tree.find_nearest(mid)
        if (mid - hit).dot(normal) < -0.06:         # inside the rock
            continue
        cols = [mix(0.62, 1.0, ramp(n.z, -0.5, 0.6)) for _, n in t]
        g.paint = [mix(a, b, 0.5 + 0.5 * noise.noise(mid * 0.9 + off)) for a, b in zip(GRASS, GRASS_LIGHT)]
        g.tri([p for p, _ in t], [n for _, n in t], cols, 0.75)
    both = Skin(tint, g)
    for x, y, side, l in ((-3.1, -0.95, -1, 1.7), (-2.0, -1.05, -1, 1.1), (-0.7, -1.02, -1, 1.3), (0.1, -1.0, -1, 0.9), (1.2, -1.02, -1, 1.6), (2.7, -0.95, -1, 1.9), (-1.4, 1.0, 1, 1.2), (0.8, 1.0, 1, 1.4), (2.4, 0.95, 1, 1.7), (-2.9, 0.95, 1, 1.6)):
        vine(g, both, x, y, side, l, rng)
    for x, y, s in ((-2.7, 0.2, 0.75), (-1.5, -0.4, 0.6), (-0.4, 0.35, 0.65), (0.9, -0.3, 0.7), (2.0, 0.3, 0.65), (2.9, -0.2, 0.55), (-4.0, -0.7, 0.5)):
        tuft(g, both.drop(x, y)[0] - UP * 0.05, s, 8, rng, (GRASS, GRASS_LIGHT), 0.16)
    for x, y, c in ((-2.2, -0.45, (PINK, WHITE)), (0.2, -0.5, (LEMON, WHITE)), (1.5, -0.45, (PINK, LEMON)), (-0.9, 0.1, (SKY, WHITE)), (2.5, 0.2, (WHITE, SKY))):
        blossoms(g, both.drop(x, y)[0], 0.55, rng, c, 4)


if __name__ == "__main__":
    coast.MODELS = [lighthouse, stilt_hut, boardwalk, jetty_end, reeds, lilies, hydrangea, sea_arch, net_rack]
    coast.BURIED = -0.5
    coast.main()
