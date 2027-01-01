"""Rocks and crystals of the Crystal Caves -> assets/environments/caves/*.glb
  Blender --background --factory-startup --python assets/source/make_caves.py

Same look and the same greyscale vertex colours as make_forest.py, whose tools it uses. Parts are called
"rock" and "crystal", so that the game can give each its own material. Metres, Z up; a pillar of size 1
stands inside a circle of 0.7 m, its collider.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
from make_forest import Geo, STONE, UP, boulder, mix, ramp

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "environments", "caves")
CRYSTAL = (0.7, 0.85, 1.0)


def spire(g, at, height, radius, rng, seg=9, lean=(0.0, 0.0), cut=1.0):
    """Dripstone: ledges that swell and pinch towards a blunt tip. cut < 1 breaks it off at that part of its height."""
    at, rings, z, i = V(at), [], 0.0, 0
    while z < height * cut:
        t = z / height
        r = radius * (1.18 * (1 - t) ** 0.8 + 0.09) * (1.0 if i % 2 == 0 else rng.uniform(0.82, 0.96))
        rings.append((z, r, 1.0 if i % 2 == 0 else 0.74))
        z += height * (0.13 if i % 2 == 0 else 0.055) * rng.uniform(0.55, 1.7); i += 1
    rings.append((height * cut, radius * ((1.18 * (1 - cut) ** 0.8 + 0.09) if cut < 1 else 0.05), 0.95))
    spin, bumps, pts = rng.uniform(0, 6), [rng.uniform(0.78, 1.22) for _ in range(seg)], []
    for n, (z, r, _) in enumerate(rings):
        t, last = z / height, n == len(rings) - 1
        c = at + V((lean[0] * t * t, lean[1] * t * t, 0))
        ring = []
        for a in range(seg):
            q = spin + a * math.tau / seg + t * 0.5
            w = r * bumps[a] * rng.uniform(0.94, 1.06)
            ring.append(c + V((math.cos(q) * w, math.sin(q) * w, z + (rng.uniform(-0.09, 0.09) * radius if last and cut < 1 else rng.uniform(-0.03, 0.03) if n else 0))))
        pts.append((ring, c + V((0, 0, z))))
    for n in range(len(rings) - 1):
        (low, cl), (high, ch) = pts[n], pts[n + 1]
        foot = [mix(0.62, 1.0, ramp(rings[k][0], 0, height * 0.35)) * mix(0.9, 1.06, rings[k][0] / height) * rings[k][2] for k in (n, n + 1)]
        for a in range(seg):
            b = (a + 1) % seg
            out = (low[a] + low[b] + high[a] + high[b]) / 4 - (cl + ch) / 2
            for tri, col in (((low[a], low[b], high[b]), (foot[0], foot[0], foot[1])), ((low[a], high[b], high[a]), (foot[0], foot[1], foot[1]))):
                g.tri(tri, [(p - (cl + ch) / 2).normalized() for p in tri], col, 0.35, out)
    ring, c = pts[-1]
    c = c + V((0, 0, 0.05 * radius))
    for a in range(seg):
        g.tri((ring[a], ring[(a + 1) % seg], c), [UP] * 3, (0.95, 0.95, 1.0), 0.2, UP)


def shard(g, at, way, length, radius, rng, sides=6):
    """Six-sided crystal with a slanted point: dark at the root, bright at the tip, every face its own shade."""
    at, d = V(at), V(way).normalized()
    u = d.cross(V((0.3, 1, 0.1))).normalized(); w = d.cross(u)
    spin, slant = rng.uniform(0, 6), rng.uniform(0, 6)
    low, high = [], []
    for i in range(sides):
        q = spin + i * math.tau / sides
        o = u * math.cos(q) + w * math.sin(q)
        low.append(at + o * radius * 0.82)
        high.append(at + o * radius + d * length * (0.74 + 0.07 * math.cos(q - slant)))
    tip = at + d * length + (u * math.cos(slant) + w * math.sin(slant)) * radius * 0.25
    for i in range(sides):
        j = (i + 1) % sides
        out = (low[i] + low[j]) / 2 - at
        face = rng.uniform(0.80, 1.0)
        a, b = 0.42 * face, 0.82 * face
        g.tri((low[i], low[j], high[j]), [out] * 3, (a, a, b), 0, out)
        g.tri((low[i], high[j], high[i]), [out] * 3, (a, b, b), 0, out)
        g.tri((high[i], high[j], tip), [out + d] * 3, (b * 1.05, b * 1.05, 1.0), 0, out + d * radius)


def stones(g, spots, rng):
    """spots: (x, y, half width, height)"""
    for x, y, w, h in spots:
        boulder(g, (x, y, -0.03), (w, w * rng.uniform(0.7, 0.95), h), 3, rng, 0.10, rng.uniform(0, 6))


def pillar_a(g, _, rng):
    spire(g, (0.05, 0, 0), 3.3, 0.56, rng, 10, (0.12, 0.05))
    spire(g, (-0.42, 0.34, 0), 1.35, 0.27, rng, 7, (-0.10, 0.05))
    stones(g, [(0.52, -0.42, 0.20, 0.24), (0.2, 0.62, 0.14, 0.15)], rng)


def pillar_b(g, _, rng):
    spire(g, (-0.22, 0.10, 0), 2.5, 0.42, rng, 9, (-0.15, 0))
    spire(g, (0.36, 0.22, 0), 1.75, 0.34, rng, 8, (0.12, 0.1))
    spire(g, (0.12, -0.42, 0), 1.1, 0.30, rng, 8, (0.05, -0.1))


def pillar_c(g, _, rng):
    """A thick column, broken off; the top lies beside it."""
    spire(g, (0, 0, 0), 4.2, 0.72, rng, 11, (0, 0), 0.42)
    stones(g, [(0.72, 0.42, 0.34, 0.42), (0.50, -0.62, 0.22, 0.26), (-0.70, 0.40, 0.17, 0.2)], rng)


def pillar_d(g, _, rng):
    """Stones that settled on each other."""
    boulder(g, (0, 0, 0), (0.68, 0.60, 0.72), 6, rng, 0.07, 0.4)
    boulder(g, (0.06, 0.02, 0.62), (0.52, 0.50, 0.56), 5, rng, 0.08, 1.7)
    boulder(g, (-0.05, 0.05, 1.10), (0.42, 0.34, 0.62), 5, rng, 0.09, 2.6)


def rubble_a(g, _, rng):
    stones(g, [(0, 0, 0.26, 0.30), (0.42, 0.16, 0.17, 0.18), (-0.30, 0.30, 0.14, 0.14), (0.14, -0.40, 0.12, 0.11), (-0.42, -0.16, 0.09, 0.09), (0.55, -0.22, 0.08, 0.07)], rng)


def rubble_b(g, _, rng):
    stones(g, [(-0.12, 0.05, 0.20, 0.17), (0.26, -0.10, 0.14, 0.15), (0.10, 0.36, 0.10, 0.10), (-0.42, -0.26, 0.08, 0.08), (0.48, 0.28, 0.07, 0.06)], rng)


def wall(g, rng, blocks, spires):
    for x, y, w, d, h in blocks:
        boulder(g, (x, y, -0.1), (w, d, h), 6, rng, 0.05, rng.uniform(-0.35, 0.35))
    for x, y, h, r in spires:
        spire(g, (x, y, 0), h, r, rng, 9)


def wall_a(g, _, rng):
    wall(g, rng, [(-1.2, 0.5, 1.5, 1.4, 5.6), (1.2, 0.7, 1.4, 1.3, 4.6), (0.1, -0.5, 1.2, 0.9, 3.2), (-2.0, -0.6, 0.7, 0.6, 1.7), (1.9, -0.6, 0.8, 0.6, 2.1)], [(0.9, -1.2, 1.3, 0.34)])


def wall_b(g, _, rng):
    wall(g, rng, [(0.2, 0.6, 1.7, 1.3, 6.2), (-1.7, 0.4, 1.1, 1.1, 4.2), (1.8, 0.1, 0.9, 1.0, 3.6), (-0.6, -0.8, 0.9, 0.6, 1.9)], [(0.6, -0.9, 2.2, 0.42), (1.2, -1.2, 1.1, 0.27)])


def wall_c(g, _, rng):
    wall(g, rng, [(-0.9, 0.5, 1.3, 1.4, 4.8), (1.1, 0.6, 1.5, 1.2, 5.4), (-2.0, -0.2, 0.7, 0.8, 2.6), (0.3, -0.7, 0.8, 0.7, 2.4), (1.9, -0.8, 0.5, 0.5, 1.0)], [(-1.0, -1.1, 1.7, 0.36)])


def crystals(g, c, rng, spikes):
    """spikes: (direction, lean, length, radius)"""
    for a, lean, length, radius in spikes:
        o = V((math.cos(a), math.sin(a), 0))
        shard(c, o * (0.10 + 0.42 * lean) - UP * 0.08, UP + o * lean, length, radius, rng)
    stones(g, [(0.50 * math.cos(a), 0.50 * math.sin(a), rng.uniform(0.16, 0.27), rng.uniform(0.16, 0.30)) for a in (0.4, 1.7, 2.9, 4.1, 5.3)], rng)


def crystals_a(g, c, rng):
    crystals(g, c, rng, [(0.3, 0.05, 2.7, 0.30), (1.4, 0.32, 1.9, 0.22), (2.8, 0.40, 2.1, 0.23), (4.2, 0.45, 1.5, 0.19), (5.3, 0.36, 1.8, 0.21), (0.6, 0.80, 0.9, 0.13), (3.5, 0.95, 0.8, 0.12)])


def crystals_b(g, c, rng):
    crystals(g, c, rng, [(2.0, 0.12, 2.0, 0.34), (3.6, 0.30, 2.3, 0.25), (0.2, 0.42, 1.4, 0.24), (5.0, 0.55, 1.1, 0.18), (1.3, 0.75, 1.0, 0.15), (2.8, 0.90, 0.8, 0.12)])


def sprout(g, c, rng):
    for a, lean, length, radius in ((0.2, 0.10, 1.0, 0.14), (2.0, 0.55, 0.7, 0.11), (3.9, 0.50, 0.8, 0.10), (5.3, 0.85, 0.45, 0.08)):
        o = V((math.cos(a), math.sin(a), 0))
        shard(c, o * 0.12 * lean - UP * 0.04, UP + o * lean, length, radius, rng, 5)
    stones(g, [(0.26, 0.12, 0.13, 0.12), (-0.22, 0.16, 0.10, 0.09)], rng)


def monolith(g, c, rng):
    """A standing stone of the golem's ring, with crystal growing out of its cracks."""
    boulder(g, (0, 0, -0.1), (0.72, 0.46, 3.1), 6, rng, 0.05, 0.1)
    stones(g, [(0.62, 0.34, 0.24, 0.3), (-0.60, -0.36, 0.2, 0.22), (-0.5, 0.42, 0.15, 0.16)], rng)
    for at, way, length, radius in (((0.42, -0.26, 1.7), (0.7, -0.6, 0.9), 0.95, 0.17), ((0.50, -0.22, 1.35), (1, -0.5, 0.3), 0.70, 0.13), ((0.36, -0.32, 2.05), (0.3, -0.8, 1.2), 0.65, 0.12),
                                    ((-0.40, 0.26, 0.9), (-0.8, 0.6, 0.7), 0.90, 0.16), ((-0.46, 0.20, 1.25), (-1, 0.2, 0.9), 0.65, 0.12)):
        shard(c, at, way, length, radius, rng)


MODELS = [pillar_a, pillar_b, pillar_c, pillar_d, rubble_a, rubble_b, wall_a, wall_b, wall_c, crystals_a, crystals_b, sprout, monolith]


def main():
    os.makedirs(OUT, exist_ok=True)
    for seed, make in enumerate(MODELS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rock, crystal = Geo(), Geo()
        make(rock, crystal, random.Random(seed + 11))
        top = max(p.z for g in (rock, crystal) for t in g.tris for p in t[0])
        for part, geo, color in (("rock", rock, STONE), ("crystal", crystal, CRYSTAL)):
            if geo.tris:
                geo.build(part, color).select_set(True)
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (OUT, make.__name__), export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
        print("CHECK", make.__name__, len(rock.tris), "+", len(crystal.tris), "triangles, height %.2f" % top)


if __name__ == "__main__":
    main()
