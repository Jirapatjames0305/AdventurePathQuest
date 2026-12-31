"""Palms, rocks, cliffs, coral, wrecks and finds of Saltmere Coast -> assets/environments/coast/*.glb
  Blender --background --factory-startup --python assets/source/make_coast.py [-- name ...]

Uses the tools of make_forest.py and make_town.py. A model has one or both of two parts, and the game gives
each its own material: "tint" is greyscale and takes the colour of its instance (rock, palm crowns, coral,
dune grass); "paint" carries the real sRGB colours (wood, cloth, shells, flowers).
Metres, Z up; the front is -Y (Godot's +Z): bow, stern windows, cliff faces and the tent's opening look that
way, and the rib leans that way. The game culls back faces, so leaves and cloth are laid double.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix, Vector as V, noise
from mathutils.bvhtree import BVHTree
from make_forest import UP, mix, ramp, tube
from make_town import Paint, box, lathe

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "environments", "coast")
BURIED = -0.3       # what lies deeper than this is left out
WHITE = (1.0, 1.0, 1.0)
WOOD, WOOD_DARK, WOOD_PALE = (0.62, 0.43, 0.28), (0.42, 0.28, 0.19), (0.80, 0.63, 0.43)
DRIFT, DRIFT_DARK = (0.79, 0.71, 0.60), (0.60, 0.51, 0.42)      # bleached by the sun
SAIL, SAIL_BLUE, ROPE = (0.97, 0.92, 0.80), (0.38, 0.66, 0.78), (0.87, 0.74, 0.50)
RED, GOLD, IRON, RUST = (0.80, 0.34, 0.28), (0.98, 0.77, 0.30), (0.36, 0.36, 0.41), (0.66, 0.36, 0.24)
WEED, WEED_LIGHT, GRASS, GRASS_LIGHT = (0.24, 0.47, 0.30), (0.42, 0.62, 0.30), (0.42, 0.66, 0.30), (0.62, 0.80, 0.38)
CORAL, PINK, SHELL, BARNACLE = (0.98, 0.52, 0.36), (0.98, 0.68, 0.68), (0.99, 0.91, 0.80), (0.90, 0.87, 0.80)
GLASS, HOLLOW, PEBBLE = (0.55, 0.82, 0.86), (0.20, 0.14, 0.12), (0.70, 0.65, 0.59)


# --- tools ---

def spot(a, r=1.0, z=0.0):
    return V((math.cos(a) * r, math.sin(a) * r, z))


def leaf(g, pts, cols, soft=None, k=0.7, under=0.72, thin=False):
    """A triangle seen from both sides; the side that looks up (or along `soft`) is the lighter one. thin: light falls through."""
    pts = [V(p) for p in pts]
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    if n.length < 1e-6:
        return
    n.normalize()
    soft = soft or UP
    if n.dot(soft) < 0:
        n = -n
    g.tri(pts, [soft] * 3, cols, k, n)
    g.tri([p - soft * 0.006 for p in pts], [soft if thin else -soft] * 3, [c * under for c in cols], k, -n)


def cloth(g, at, nu, nv, tone, color, holes=(), soft=None, under=0.8):
    """Sheet at(u, v) -> point, with tone(u, v) and color(u), and cells left out."""
    for i in range(nu):
        g.paint = color((i + 0.5) / nu)
        for j in range(nv):
            if (i, j) in holes:
                continue
            uv = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
            p, c = [at(*q) for q in uv], [tone(*q) for q in uv]
            for t in ((0, 1, 2), (0, 2, 3)):
                leaf(g, [p[q] for q in t], [c[q] for q in t], soft, 0.35, under)


def loft(g, rings, tones, corner=None):
    """Flat-sided skin over a row of closed outlines, both ends capped. tones: one for each outline; corner: one for each corner."""
    m = len(rings[0])
    corner = corner or [1.0] * m
    mid = [sum(r, V()) / m for r in rings]
    for i in range(len(rings) - 1):
        c = (mid[i] + mid[i + 1]) / 2
        for a in range(m):
            b = (a + 1) % m
            p = (rings[i][a], rings[i][b], rings[i + 1][b], rings[i + 1][a])
            s = (tones[i] * corner[a], tones[i] * corner[b], tones[i + 1] * corner[b], tones[i + 1] * corner[a])
            out = sum(p, V()) / 4 - c
            for t in ((0, 1, 2), (0, 2, 3)):
                g.tri([p[q] for q in t], [out] * 3, [s[q] for q in t], 0, out)
    for ring, tone, out in ((rings[0], tones[0], mid[0] - mid[1]), (rings[-1], tones[-1], mid[-1] - mid[-2])):
        for a in range(1, m - 1):
            g.tri((ring[0], ring[a], ring[a + 1]), [out] * 3, [tone * 1.05] * 3, 0, out)


def bar(g, path, wide, deep, color, across=V((1, 0, 0)), tones=None, rough=None):
    """A squared timber along `path`; `wide` is measured along `across`. Sizes: numbers, or one for each point. rough: rng for hewn edges."""
    path = [V(p) for p in path]
    n = len(path)
    wide, deep = [x if hasattr(x, "__len__") else [x] * n for x in (wide, deep)]
    g.paint, rings = color, []
    for i, p in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        u = (across - d * across.dot(d)).normalized()
        w = d.cross(u)
        ring = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            j = rough.uniform(0.86, 1.12) if rough else 1
            ring.append(p + u * a * wide[i] / 2 * j + w * b * deep[i] / 2 * j)
        rings.append(ring)
    loft(g, rings, tones or [mix(0.82, 1.0, i / (n - 1)) for i in range(n)], (0.86, 1.0, 1.0, 0.86))


def line(g, a, b, r, color, sag=0.0, n=4, seg=4):
    """A rope from a to b."""
    a, b = V(a), V(b)
    g.paint = color
    tube(g, [a.lerp(b, i / n) - UP * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)], [r] * (n + 1), seg, [1.0 if i % 2 else 0.86 for i in range(n + 1)])


def coil(g, at, r, thick, color, turns=1, axis=UP, seg=9, sides=4):
    """Rings of rope or iron round `at`, stacked along `axis`."""
    q = axis.to_track_quat("Z", "Y").to_matrix()
    g.paint = color
    for t in range(turns):
        c = V(at) + axis * thick * 1.7 * t
        for i in range(seg):
            rings = []
            for a in (i * math.tau / seg, (i + 1) * math.tau / seg):
                rings.append([c + (q @ spot(a)) * (r + math.cos(b) * thick) + axis * math.sin(b) * thick for b in (s * math.tau / sides for s in range(sides))])
            core = c + q @ spot((i + 0.5) * math.tau / seg, r)
            for s in range(sides):
                e = (s + 1) % sides
                p = (rings[0][s], rings[1][s], rings[1][e], rings[0][e])
                out = sum(p, V()) / 4 - core
                for tri in ((0, 1, 2), (0, 2, 3)):
                    g.tri([p[x] for x in tri], [out.normalized()] * 3, [0.94 if t % 2 else 1.0] * 3, 0.4, out)


def chain(g, a, b, size, color, sag=0.0):
    """Eight-sided links, every other one turned."""
    a, b = V(a), V(b)
    count = max(2, int((b - a).length / (size * 1.5)))
    at = lambda t: a.lerp(b, t) - UP * sag * 4 * t * (1 - t)
    g.paint = color
    for i in range(count):
        p, q = at(i / count), at((i + 1) / count)
        d = (q - p).normalized()
        side = d.cross(V((0.2, 1, 0.1))).normalized()
        if i % 2:
            side = d.cross(side)
        c, up = (p + q) / 2, d * size
        loop = [c + up + side * size * 0.3, c + up * 0.4 + side * size * 0.62, c - up * 0.4 + side * size * 0.62, c - up + side * size * 0.3]
        loop += [2 * c - x for x in loop]
        for j in range(8):
            tube(g, [loop[j], loop[(j + 1) % 8]], [size * 0.21] * 2, 3, (0.9, 1.0))


def stone(g, at, size, rng, cuts=9, sub=2, wet=0.0, tones=(0.72, 1.0), base=True):
    """A sea-worn boulder: a ball pressed flat in places, with soft edges. `size` is its half width, half depth and
    height (without `base`: half height, and `at` is the middle); wet: how high the dark foot reaches."""
    at, off = V(at), V([rng.uniform(-50, 50) for _ in range(3)])
    planes = []
    for i in range(cuts):
        z = rng.uniform(-0.1, 0.95)
        planes.append((spot(i * 2.4 + rng.uniform(-0.3, 0.3), math.sqrt(1 - z * z), z), rng.uniform(0.66, 0.88)))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        p = v.co.copy()
        for n, d in planes:
            over = p.dot(n) - d
            if over > 0:
                p -= n * over * 0.94
        p *= 1 + 0.07 * noise.noise(p * 1.4 + off)
        v.co = at + V((p.x * size[0], p.y * size[1], (p.z * 0.74 + 0.26) * size[2] if base else p.z * size[2]))
    bm.normal_update()
    for f in bm.faces:
        cols = []
        for v in f.verts:
            t = mix(*tones, ramp(v.normal.z, -0.3, 0.85)) * mix(0.86, 1.0, ramp(v.co.z, at.z, at.z + size[2]))
            if wet:
                t *= mix(0.52, 1.0, ramp(v.co.z + 0.12 * noise.noise(v.co * 2.2 + off), wet - 0.03, wet + 0.06))
            cols.append(t)
        g.tri([v.co.copy() for v in f.verts], [v.normal.copy() for v in f.verts], cols, 0.42, f.normal)
    bm.free()


class Skin:
    """Finds the surface of what has been built so far, to put things on it."""
    def __init__(self, *geos):
        pts = [p for g in geos for t in g.tris for p in t[0]]
        self.tree = BVHTree.FromPolygons(pts, [(i, i + 1, i + 2) for i in range(0, len(pts), 3)])

    def hit(self, a, z, middle=(0, 0)):
        """The point and normal at height z, seen from direction a."""
        return self.tree.ray_cast(V((middle[0], middle[1], z)) + spot(a, 9), -spot(a))[:2]

    def drop(self, x, y):
        """The point and normal seen from above, or the ground."""
        p, n = self.tree.ray_cast(V((x, y, 20)), -UP)[:2]
        return (p, n) if p and p.z > 0 else (V((x, y, 0)), UP)


def frame(at, n, turn=0.0, size=1.0):
    return Matrix.Translation(V(at)) @ V(n).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4)


def put(g, at, n, turn, size, make, *args):
    """make(g, *args), standing at `at` with n as its up."""
    keep = g.place
    g.place = keep @ frame(at, n, turn, size)
    make(g, *args)
    g.place = keep


def starfish(g, color=CORAL):
    """Five plump arms, 1 unit from middle to tip."""
    g.paint = color
    rim = [spot(i * math.pi / 5, 1.0 if i % 2 == 0 else 0.46, -0.03) for i in range(10)]
    ridge = [spot(i * math.pi / 5, 0.62 if i % 2 == 0 else 0.26, 0.20 if i % 2 == 0 else 0.22) for i in range(10)]
    c = V((0, 0, 0.32))
    for i in range(10):
        j = (i + 1) % 10
        for t, col in (((c, ridge[i], ridge[j]), (1.0, 1.0, 0.95)), ((ridge[i], rim[i], rim[j]), (1.0, 0.82, 0.74)), ((ridge[i], rim[j], ridge[j]), (1.0, 0.74, 0.95))):
            g.tri(t, [(p + UP * 0.25).normalized() for p in t], col, 0.6, UP + (t[1] + t[2]) * 0.3)


def scallop(g, color=PINK):
    """A ribbed shell lying on its open side, 1 unit long."""
    n, root = 8, V((0, 0.40, 0.06))
    for i in range(n):
        a, b = [(-0.95 + 1.9 * q / n) for q in (i, i + 1)]
        ra, rb = [0.92 + 0.10 * (q % 2) for q in (i, i + 1)]
        g.paint = color if i % 2 else SHELL
        m = [root + V((math.sin(q) * 0.60, -math.cos(q) * 0.60, 0.32)) for q in (a, b)]
        r = [root + V((math.sin(q) * w, -math.cos(q) * w, -0.08)) for q, w in ((a, ra), (b, rb))]
        for t, col in (((root, m[0], m[1]), (0.80, 1, 1)), ((m[0], r[0], r[1]), (1, 0.88, 0.88)), ((m[0], r[1], m[1]), (1, 0.88, 1))):
            g.tri(t, [(p + UP * 0.5).normalized() for p in t], col, 0.5, UP + (t[1] + t[2]) * 0.4)


def barnacle(g):
    lathe(g, (0, 0, -0.1), [(1.0, 0.0), (0.52, 0.85), (0.30, 0.55, HOLLOW), (0.0, 0.5)], BARNACLE, 6, 0.3, 0.10)


def barnacles(g, skin, spots, size, rng, middle=(0, 0)):
    """Little clusters: spots of (direction, height)."""
    for a, z in spots:
        for i in range(3):
            p, n = skin.hit(a + (i - 1) * 2.3 * size, z + 1.4 * size * (i == 1), middle)
            if p:
                put(g, p, n, i, size * rng.uniform(0.7, 1.15), barnacle)


def tuft(g, at, size, blades, rng, colors=(GRASS, GRASS_LIGHT), spread=0.12):
    """Broad blades that lean apart."""
    at = V(at)
    for i in range(blades):
        a = i * 2.4 + rng.uniform(-0.3, 0.3)
        lean = 0.25 + 0.75 * (i + 0.5) / blades
        h = size * rng.uniform(0.75, 1.1) * (1.15 - 0.45 * lean)
        o, side = spot(a), spot(a + math.pi / 2)
        root, w = at + o * spread * lean, side * size * 0.10
        mid, tip = root + o * h * 0.32 * lean + UP * h * 0.62, root + o * h * 0.95 * lean + UP * h * (1.0 - 0.35 * lean)
        soft = (UP + o * 0.4).normalized()
        g.paint = colors[i % len(colors)]
        leaf(g, (root - w, root + w, mid + w * 0.8), (0.62, 0.62, 0.88), soft, 0.85, 1, True)
        leaf(g, (root - w, mid + w * 0.8, mid - w * 0.8), (0.62, 0.88, 0.88), soft, 0.85, 1, True)
        leaf(g, (mid - w * 0.8, mid + w * 0.8, tip), (0.88, 0.88, 1.0), soft, 0.85, 1, True)


def weed(g, at, way, length, width, rng, color=WEED, n=4, soft=UP):
    """A strap of seaweed that runs along `way` and waves; `soft` is where its face looks."""
    at, way = V(at), V(way).normalized()
    side = way.cross(soft).normalized()
    phase = rng.uniform(0, 6)
    pts = [at + way * length * i / n + side * math.sin(phase + i * 1.7) * width * 0.32 for i in range(n + 1)]
    g.paint = color
    for i in range(n):
        w0, w1 = [side * width * (0.5 if q % 2 else 0.36) * (1 if q < n else 0.1) for q in (i, i + 1)]
        c0, c1 = mix(0.75, 1.0, i / n), mix(0.75, 1.0, (i + 1) / n)
        a, b, c, d = pts[i] - w0, pts[i] + w0, pts[i + 1] + w1, pts[i + 1] - w1
        leaf(g, (a, b, c), (c0, c0, c1), soft)
        if i < n - 1:
            leaf(g, (a, c, d), (c0, c1, c1), soft)


# --- palms ---

def palm(tint, paint, rng, lean, height, fronds, length, nuts):
    """A trunk of stacked cups that swings out and up, and two storeys of cut fronds."""
    def at(t):
        return V((lean[0] * t ** 1.7, lean[1] * math.sin(t * 2.2) * 0.8, height * t - 0.08))
    n, pts, radii, shade = 9, [], [], []
    for i in range(n):
        for q, r, s in ((0.0, 0.88, 0.66), (0.90, 1.13, 1.0)):
            t = (i + q) / n
            pts.append(at(t)); radii.append(r * (0.155 + 0.17 * (1 - t) ** 3.5)); shade.append(s * mix(0.84, 1.0, t))
    paint.paint = (0.76, 0.59, 0.42)
    tube(paint, pts, radii, 7, shade)
    top = at(1.0)
    paint.paint = (0.60, 0.37, 0.21)
    for i in range(nuts):       # every other one sits in the heart of the crown, where the camera sees it
        stone(paint, top + spot(i * math.tau / nuts + 0.5, 0.34, -0.34 if i % 2 else 0.36), (0.21, 0.21, 0.23), rng, 0, 1, 0, (0.75, 1.0), False)
    for i in range(fronds):
        high = i % 5 in (1, 3)      # the upper storey: shorter and steeper
        a = i * math.tau / fronds + rng.uniform(-0.12, 0.12)
        size = length * rng.uniform(0.92, 1.08) * (0.80 if high else 1.0)
        frond(tint, top + UP * (0.10 if high else 0.0), a, size, 0.95 if high else 0.50, rng.uniform(1.50, 1.80), 0.94 if high else 0.82, rng)


def frond(g, root, a, length, rise, fall, tone, rng, n=7):
    """The rib arches over; on each side hang `n` broad leaflets, each with its own tip."""
    o, side = spot(a), spot(a + math.pi / 2)
    rib, dirs, p = [V(root)], [], V(root)
    for i in range(n + 1):
        pitch = rise - fall * (i / n) ** 1.15
        dirs.append(o * math.cos(pitch) + UP * math.sin(pitch))
        p = p + dirs[-1] * length / (n + 1)
        rib.append(p)
    for i in range(n):
        t = (i + 0.5) / n
        d, a0, a1 = dirs[i], rib[i], rib[i + 1]
        up = d.cross(side)
        w = length * 0.33 * math.sin(math.pi * mix(0.20, 0.84, t)) ** 0.75
        light = tone * mix(0.80, 1.06, t)
        for out in (-side, side):
            tip = a1 + d * w * 0.62 + out * w * rng.uniform(0.94, 1.08) - up * w * 0.42
            back = a0 + d * w * 0.16 + out * w * 0.52 - up * w * 0.06
            soft = (up + out * 0.35 + UP * 0.3).normalized()
            leaf(g, (a0, back, a1), (light * 0.70, light * 0.92, light * 0.76), soft, 0.6, 0.66)
            leaf(g, (back, tip, a1), (light * 0.92, light * 1.10, light * 0.76), soft, 0.6, 0.66)
    a0, end, w = rib[n - 1], rib[n + 1] + dirs[n] * length * 0.06, side * length * 0.085
    for out in (-w, w):
        leaf(g, (a0, rib[n] + out, end), (tone * 0.80, tone, tone * 1.1), (UP + o).normalized(), 0.6, 0.66)


def palm_a(tint, paint, rng):
    palm(tint, paint, rng, (0.95, 0.25), 4.9, 9, 2.45, 5)


def palm_b(tint, paint, rng):
    palm(tint, paint, rng, (-0.45, -0.35), 5.6, 10, 2.35, 5)


def palm_c(tint, paint, rng):
    palm(tint, paint, rng, (1.75, -0.30), 4.3, 9, 2.55, 5)


# --- rock and coral ---

def sea_rock_a(tint, paint, rng):
    stone(tint, (0, 0, -0.12), (0.69, 0.64, 1.16), rng, 13, 3, 0.30)
    skin = Skin(tint)
    put(paint, *skin.hit(-1.15, 0.62), 0.3, 0.20, starfish)
    barnacles(paint, skin, [(-0.2, 0.30), (-2.3, 0.28), (2.0, 0.34)], 0.075, rng)


def sea_rock_b(tint, paint, rng):
    """A tall one with a smaller one at its side."""
    stone(tint, (-0.10, 0.10, -0.12), (0.54, 0.52, 1.98), rng, 14, 3, 0.36)
    stone(tint, (0.30, -0.28, -0.10), (0.33, 0.32, 0.86), rng, 9, 2, 0.32)
    skin = Skin(tint)
    barnacles(paint, skin, [(-2.0, 0.36), (0.9, 0.42), (-0.5, 0.30)], 0.075, rng)
    put(paint, *skin.hit(-1.9, 0.86, (-0.10, 0.10)), 0.8, 0.17, starfish, (0.96, 0.44, 0.48))


def sea_rock_c(tint, paint, rng):
    """Three low ones."""
    stone(tint, (-0.17, 0.12, -0.10), (0.52, 0.48, 1.08), rng, 11, 3, 0.28)
    stone(tint, (0.38, 0.05, -0.10), (0.40, 0.42, 0.70), rng, 9, 2, 0.26)
    stone(tint, (0.06, -0.44, -0.08), (0.34, 0.28, 0.42), rng, 8, 2, 0.20)
    skin = Skin(tint)
    put(paint, *skin.drop(0.36, 0.0), 0.4, 0.20, starfish, GOLD)
    barnacles(paint, skin, [(-2.6, 0.30), (0.4, 0.26)], 0.07, rng)


def mesa(tint, paint, rng, at, wide, deep, height, layers, seg=16):
    """A block of layered sandstone with a cleft or two, and a turf cushion hanging over its top edge.
    layers: (top, tone, reach) from the ground up, the same for all the blocks of a cliff."""
    at, bumps = V(at), [rng.uniform(0.92, 1.07) for _ in range(seg)]
    first = rng.randrange(seg)
    for i in (first, first + 5, first + 11):
        bumps[i % seg] = rng.uniform(0.76, 0.84)
    spin = rng.uniform(0, 0.4)

    def ring(reach, z):
        pts = []
        for i in range(seg):
            a = spin + i * math.tau / seg
            r = reach * bumps[i] * rng.uniform(0.98, 1.02) / (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** 0.25
            pts.append(at + V((math.cos(a) * r * wide, math.sin(a) * r * deep, z + rng.uniform(-0.04, 0.04))))
        return pts
    rows, z0 = [], -0.15
    for z1, tone, reach in layers:
        if height - z1 < 0.25:
            z1 = height
        reach *= mix(1.05, 0.90, z0 / height)
        rows += [(ring(reach * 0.955, z0), tone * 0.66), (ring(reach, z0 + min(0.16, (z1 - z0) * 0.3)), tone * 0.92), (ring(reach * 0.985, z1), tone * 1.03)]
        z0 = z1
        if z1 == height:
            break
    for (low, s0), (high, s1) in zip(rows, rows[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            quad = (low[i], low[j], high[j], high[i])
            for t in ((0, 1, 2), (0, 2, 3)):    # anticlockwise from outside, so the winding already looks out
                p = [quad[q] for q in t]
                tint.tri(p, [V((q.x - at.x, (q.y - at.y) * wide / deep, 0)).normalized() for q in p], [(s0, s0, s1, s1)[q] for q in t], 0.35)
    rim, mid = rows[-1][0], at + UP * (height + 0.05)
    lip = [p + V((p.x - at.x, p.y - at.y, 0)).normalized() * 0.07 - UP * (0.10 if i % 2 else 0.34) for i, p in enumerate(rim)]
    edge = [mid.lerp(p, 1.05) + UP * 0.07 for p in rim]
    hill = [mid.lerp(p, 0.62) + UP * 0.20 for p in rim]
    crest = mid + UP * 0.20
    paint.paint = GRASS
    for i in range(seg):
        j = (i + 1) % seg
        for t, col in (((crest, hill[i], hill[j]), (1.25, 1.2, 1.2)), ((hill[i], edge[i], edge[j]), (1.2, 1.05, 1.05)), ((hill[i], edge[j], hill[j]), (1.2, 1.05, 1.2)),
                       ((edge[i], lip[i], lip[j]), (1.05, 0.72, 0.72)), ((edge[i], lip[j], edge[j]), (1.05, 0.72, 1.05))):
            paint.tri(t, [(p - mid + UP * 0.8).normalized() for p in t], col, 0.6, sum(t, V()) / 3 - mid + UP * 0.5)


def cliff(tint, paint, rng, stacks, tufts, stones):
    """stacks: (x, y, half width, half depth, height)"""
    layers, z = [], 0.0
    while z < 7:        # thick pale beds, and thin dark ones that the weather has eaten back
        for thick, tone, reach in ((rng.uniform(0.75, 1.15), rng.uniform(0.92, 0.97), 1.0), (rng.uniform(0.26, 0.42), rng.uniform(0.66, 0.74), 0.91), (rng.uniform(0.40, 0.65), rng.uniform(0.80, 0.88), 0.98)):
            z += thick
            layers.append((z, tone * mix(0.84, 1.0, ramp(z, 0, 2.5)), reach * rng.uniform(0.98, 1.02)))
    for x, y, w, d, h in stacks:
        mesa(tint, paint, rng, (x, y, 0), w, d, h, layers)
    skin = Skin(tint, paint)
    for x, y, s in tufts:
        tuft(paint, skin.drop(x, y)[0] - UP * 0.05, s, 7, rng)
    for x, y, w, h in stones:
        stone(tint, (x, y, -0.12), (w, w * 0.85, h), rng, 8, 2, 0, (0.70, 1.0))


def cliff_a(tint, paint, rng):
    cliff(tint, paint, rng, [(-1.25, 0.55, 1.40, 1.35, 5.4), (1.25, 0.70, 1.35, 1.25, 4.3), (0.35, -0.55, 0.95, 0.75, 2.4)],
          [(-1.6, 0.0, 0.62), (-0.7, 0.8, 0.5), (1.5, 0.2, 0.6), (0.3, -0.7, 0.55)], [(-1.7, -1.05, 0.46, 0.62), (1.75, -0.85, 0.36, 0.45)])


def cliff_b(tint, paint, rng):
    cliff(tint, paint, rng, [(0.15, 0.60, 1.50, 1.30, 6.0), (-1.65, 0.35, 1.00, 1.10, 3.7), (1.75, 0.25, 0.85, 1.05, 3.0)],
          [(0.5, 0.1, 0.62), (-0.5, 0.7, 0.5), (-1.7, -0.1, 0.55), (1.8, -0.2, 0.55)], [(0.55, -1.10, 0.50, 0.75), (-0.75, -1.15, 0.32, 0.40)])


def cliff_c(tint, paint, rng):
    cliff(tint, paint, rng, [(-1.35, 0.60, 1.25, 1.25, 4.5), (0.95, 0.65, 1.50, 1.25, 5.1), (-0.55, -0.55, 1.05, 0.72, 1.7), (1.85, -0.45, 0.65, 0.65, 2.9)],
          [(-1.5, 0.3, 0.6), (0.6, 0.3, 0.62), (1.4, 0.8, 0.5), (-0.8, -0.7, 0.5)], [(-2.05, -0.85, 0.34, 0.42)])


def branch(g, at, way, length, radius, depth, rng):
    """A stubby coral arm that forks twice; pale at its round tips."""
    way = way.normalized()
    side = way.cross(V((0.3, 1, 0.2))).normalized()
    bend = (side * rng.uniform(-1, 1) + way.cross(side) * rng.uniform(-1, 1)) * 0.16 * length
    end = at + way * length
    low = 0.62 + 0.13 * depth
    pts, radii, tones = [at - way * radius * 0.5, at + way * length * 0.5 + bend, end], [radius, radius * 0.88, radius * 0.92], [low, low + 0.08, low + 0.14]
    if depth == 2:
        pts.append(end + way * radius * 0.75); radii.append(radius * 0.50); tones.append(1.0)
    tube(g, pts, radii, 6, tones)
    if depth < 2:
        forks, twist = 3 - depth, rng.uniform(0, 6)
        for i in range(forks):
            a = twist + i * math.tau / forks
            o = side * math.cos(a) + way.cross(side) * math.sin(a)
            branch(g, end - way * radius * 0.4, way + o * 0.62 + UP * 0.25, length * rng.uniform(0.66, 0.86), radius * 0.76, depth + 1, rng)


def coral_a(tint, paint, rng):
    """Antlers."""
    tint.place = Matrix.Diagonal((0.80, 0.80, 1, 1))
    stone(tint, (0, 0, -0.12), (0.36, 0.33, 0.34), rng, 4, 2, 0, (0.52, 0.72))
    for a, lean, size in ((0.3, 0.12, 0.50), (2.3, 0.75, 0.40), (4.3, 0.70, 0.42)):
        branch(tint, spot(a, 0.10, 0.08), UP + spot(a, lean), size, 0.115, 0, rng)


def coral_b(tint, paint, rng):
    """Three ribbed fans, one behind the other."""
    tint.place = Matrix.Diagonal((0.82, 0.82, 1, 1))
    stone(tint, (0, 0, -0.12), (0.38, 0.30, 0.32), rng, 4, 2, 0, (0.52, 0.72))
    n = 16
    for x, y, turn, r, lean in ((-0.02, 0.10, 0.15, 1.05, 0.10), (0.30, -0.10, -0.40, 0.70, -0.10), (-0.32, -0.14, 0.50, 0.56, -0.14)):
        base, u, w = V((x, y, 0.10)), spot(turn), spot(turn + math.pi / 2)

        def at(i, t):
            a = math.radians(mix(2, 178, i / n))
            reach = r * (1 - 0.07 * (i % 4 == 0) * t) * (0.86 + 0.14 * math.sin(a))
            return base + UP * r * 0.32 + (u * math.cos(a) * 0.86 + UP * math.sin(a) * 1.05) * reach * t + w * r * t * ((0.035 if i % 2 else -0.035) + lean * t)
        for i in range(n):
            for t0, t1 in ((0.10, 0.52), (0.52, 0.80), (0.80, 1.0)):
                if t0 > 0.6 and i in (4, 11):       # notches in the rim
                    continue
                cells = ((i, t0), (i + 1, t0), (i + 1, t1), (i, t1))
                q, c = [at(*e) for e in cells], [mix(0.52, 0.96, t) * (1.05 if k % 2 else 0.70) for k, t in cells]
                for f in ((0, 1, 2), (0, 2, 3)):
                    leaf(tint, [q[e] for e in f], [c[e] for e in f], -w, 0.35, 0.92)
        tube(tint, [base - UP * 0.2, base + UP * r * 0.34, base + UP * r * 0.66 + w * lean * 0.3 * r], [0.10 * r + 0.03, 0.075 * r + 0.02, 0.02], 6, (0.55, 0.72, 0.9))


def coral_c(tint, paint, rng):
    """A bundle of organ pipes with open mouths."""
    stone(tint, (0, 0, -0.12), (0.44, 0.40, 0.32), rng, 4, 2, 0, (0.52, 0.72))
    for a, r, h, w in ((0.0, 0.03, 1.12, 0.155), (0.4, 0.24, 0.86, 0.14), (1.6, 0.24, 0.98, 0.135), (2.8, 0.26, 0.70, 0.145), (4.0, 0.25, 0.56, 0.14), (5.2, 0.27, 0.72, 0.135), (4.6, 0.44, 0.34, 0.11), (1.0, 0.45, 0.46, 0.105)):
        tint.place = Matrix.Translation(spot(a, r * 0.8)) @ Matrix.Rotation(r * 0.95, 4, spot(a + math.pi / 2))
        profile = [(w * 0.70, 0.0, 0.72), (w * 0.86, h * 0.5, 0.86), (w * 0.92, h * 0.86, 1.0), (w * 1.16, h * 0.97, 1.0), (w * 1.02, h, 0.62), (w * 0.66, h * 0.94, 0.36), (w * 0.40, h * 0.72, 0.36), (0, h * 0.72, 0.36)]
        lathe(tint, (0, 0, 0), [(q, z, (s,) * 3) for q, z, s in profile], WHITE, 8, 0.75)
    tint.place = Matrix.Identity(4)


# --- wrecks ---
# hull(s, t, side) is a point of the ship's skin: s runs along the ship, t from the keel (0) to the rail (1), side is -1 or 1.

def outward(hull, s, t, side):
    e = 0.02
    a = hull(min(1, s + e), t, side) - hull(max(0, s - e), t, side)
    b = hull(s, min(1, t + e), side) - hull(s, max(0, t - e), side)
    n = a.cross(b)
    n = n.normalized() if n.length > 1e-7 else V((side, 0, 0))
    return n if n.x * side > 0 else -n


def strakes(g, hull, rows, spans, color, rng, thick=0.10, step=0.11):
    """Planking, the lower edge of each plank proud of the one below. spans(row, side) -> the parts (from s, to s)
    that are still there."""
    for side in (-1, 1):
        for r in range(rows):
            for a, b in spans(r, side):
                n = max(1, round((b - a) / step))
                rings, tone = [], rng.uniform(0.88, 1.06)
                g.paint = color(r, side)
                for i in range(n + 1):
                    s = mix(a, b, i / n)
                    low, high = [hull(s, t, side) for t in ((r + 0.02) / rows, (r + 0.98) / rows)]
                    o = outward(hull, s, (r + 0.5) / rows, side)
                    if i in (0, n) and 0.02 < s < 0.96:      # splintered ends
                        low, high = low.lerp(high, rng.uniform(0, 0.35)), high.lerp(low, rng.uniform(0, 0.35))
                    rings.append([low + o * thick * 0.75, high + o * thick * 0.35, high - o * thick * 0.35, low - o * thick * 0.25])
                loft(g, rings, [tone] * (n + 1), (0.78, 1.0, 0.62, 0.52))


def frames(g, hull, places, tops):
    """The ship's own ribs, inside the planking; near the break they stand clear of it. tops: for each side."""
    for side, heights in zip((-1, 1), tops):
        for s, top in zip(places, heights):
            pts = []
            for k in range(7):
                t = top * k / 6
                pts.append(hull(s, min(t, 1), side) + UP * max(0, t - 1) * 2.6 - outward(hull, s, min(t, 1), side) * 0.15)
            bar(g, pts, 0.24, [0.24] * 6 + [0.15], WOOD_DARK, V((0, 1, 0)), [mix(0.78, 1.15, k / 6) for k in range(7)])


def deck(g, hull, t, start, end, rng, holes=(), width=0.34):
    """Planks fore and aft at height t, from s = start to end; those in `holes` have lost their middle."""
    for c in range(-5, 6):
        a, b, x = start + rng.uniform(0, 0.10), end, c * width
        while b > a and abs(hull(b, t, 1).x) < abs(x) + width * 0.4:
            b -= 0.02
        for lo, hi in ([(a, mix(a, b, 0.25)), (mix(a, b, 0.62), b)] if c in holes else [(a, b)]):
            if hi - lo > 0.08:
                pts = [V((x, hull(s, t, 1).y, hull(s, t, 1).z)) for s in (lo, (lo + hi) / 2, hi)]
                bar(g, pts, width * 0.94, 0.09, WOOD_PALE, tones=[rng.uniform(0.86, 1.05)] * 3)


def sail(g, a, b, drop, rng, stripes=5, holes=((2, 3), (6, 2))):
    """What is left of a sail between a and b on its yard: striped, holed, ragged at the bottom."""
    nu, way = stripes * 2, V((0, -1, 0.4)).normalized()
    ragged = [rng.uniform(0.55, 1.0) * (1.0 if i % 2 else 0.72) for i in range(nu + 1)]

    def at(u, v):
        return a.lerp(b, u) - UP * drop * v * ragged[round(u * nu)] + way * 0.40 * math.sin(v * 2.4) * (0.35 + 0.65 * math.sin(math.pi * u))
    cloth(g, at, nu, 4, lambda u, v: mix(1.0, 0.86, v) * (0.95 if round(u * nu) % 2 else 1.0), lambda u: RED if int(u * stripes) % 2 else SAIL, holes, way, 0.86)


def splinters(g, at, r, height, color, rng, n=5):
    """The torn end of a mast."""
    g.paint = color
    for i in range(n):
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        o = spot((a + b) / 2)
        leaf(g, (at + spot(a, r), at + spot(b, r), at + o * r * 0.8 + UP * height * rng.uniform(0.35, 1.0)), (0.9, 0.9, 1.15), o, 0.2, 0.9)


def growth(g, hull, weeds, shells, rng):
    """weeds: (s, t, side, length) hanging straps; shells: (s, t, side) barnacles"""
    for s, t, side, length in weeds:
        o = outward(hull, s, t, side)
        for i in range(3):
            weed(g, hull(s + (i - 1) * 0.022, t, side) + o * 0.14, -UP + o * 0.05, length * rng.uniform(0.6, 1.1), 0.17, rng, (WEED, WEED_LIGHT)[i % 2], 4, o)
    for s, t, side in shells:
        o = outward(hull, s, t, side)
        put(g, hull(s, t, side) + o * 0.06, o, s * 9, rng.uniform(0.08, 0.13), barnacle)


def loose_planks(g, spots, rng):
    """Boards half sunk in the sand: (x, y, turn, length)"""
    for x, y, turn, length in spots:
        d = spot(turn, length / 2)
        bar(g, [V((x, y, 0.05)) - d, V((x, y, 0.12)), V((x, y, 0.22)) + d], 0.26, 0.08, WOOD, spot(turn + math.pi / 2), rough=rng)


def wreck_bow(tint, g, rng):
    """Run aground with its nose up, rolled on its side; the break is at the back."""
    def hull(s, t, side):
        w = 1.72 * max(0, 1 - s ** 2.5) ** 0.72
        return V((side * (0.10 + w * t ** mix(0.42, 0.95, s)), 3.4 - (6.0 * s + 0.95 * t * s ** 3), t * mix(3.05, 4.55, s ** 2) + 0.4 * s ** 5 * (1 - t)))
    g.place = Matrix.Translation((0.0, 0.75, -0.80)) @ Matrix.Rotation(-0.10, 4, "X") @ Matrix.Rotation(0.26, 4, "Y")
    torn = {-1: (0.0, 0.03, 0.08, 0.17, 0.11, 0.22, 0.13, 0.27, 0.22, 0.30), 1: (0.0, 0.05, 0.12, 0.06, 0.20, 0.14, 0.24, 0.17, 0.28, 0.33)}
    gaps = {(1, 4): (0.48, 0.66), (1, 5): (0.42, 0.70), (1, 6): (0.50, 0.62), (-1, 3): (0.44, 0.60), (-1, 4): (0.38, 0.64), (-1, 7): (0.55, 0.72), (1, 9): (0.62, 0.74)}

    def spans(r, side):
        lo, hi = gaps.get((side, r), (0.5, 0.5))
        return [(torn[side][r], 1.0)] if lo == hi else [(torn[side][r], lo), (hi, 1.0)]
    strakes(g, hull, 10, spans, lambda r, side: RED if r in (7, 8) else WOOD_DARK if r < 2 else WOOD, rng)
    frames(g, hull, (0.03, 0.15, 0.27, 0.40, 0.53, 0.66, 0.79), ((0.85, 1.20, 0.80, 1.0, 0.98, 0.98, 0.98), (0.62, 0.95, 1.22, 1.0, 0.98, 0.98, 0.98)))
    deck(g, hull, 0.74, 0.20, 0.96, rng, (-1, 0, 3))
    bar(g, [hull(s, 0, 1) - V((0.10, 0, 0.05)) for s in (0, 0.3, 0.6, 0.85, 1)], 0.30, 0.30, WOOD_DARK)
    for side in (-1, 1):        # gold moulding, and the rail
        for t, a, wide, deep, color in ((0.695, 0.17, 0.12, 0.13, GOLD), (0.905, 0.30, 0.10, 0.12, GOLD), (1.0, 0.36, 0.13, 0.34, WOOD_PALE)):
            for lo, hi in ([(a, 0.58), (0.76, 1.0)] if side > 0 and t == 1 else [(a, 1.0)]):
                bar(g, [hull(s, t, side) + outward(hull, s, min(t, 0.95), side) * (0.09 if t < 1 else 0.0) for s in (mix(lo, hi, i / 7) for i in range(8))], wide, deep, color, UP)
    nose = hull(1, 1, 1) - V((0.10, 0, 0))
    bar(g, [hull(1, t, 1) - V((0.10, 0.02 + 0.10 * (t > 0.9), 0)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)] + [nose + V((0, -0.12, 0.42))], [0.30] * 6 + [0.26], [0.40] * 6 + [0.30], WOOD_DARK)
    g.paint = GOLD      # a gilded curl under the bowsprit
    curl = [nose + V((0, -0.10 - 0.62 * math.sin(a) * k, -0.55 + (1 - math.cos(a)) * 0.42 * k)) for a, k in ((0.1, 1), (0.8, 1), (1.6, 1), (2.4, 0.95), (3.2, 0.85), (4.0, 0.62), (4.9, 0.42))]
    tube(g, curl, [0.17, 0.18, 0.17, 0.15, 0.13, 0.11, 0.08], 7, (0.82, 0.9, 0.95, 1, 1, 1, 0.9))
    root, tip = nose + V((0, 1.5, -0.20)), nose + V((0, -2.05, 1.05))
    way = (tip - root).normalized()
    g.paint = WOOD
    tube(g, [root, root.lerp(tip, 0.4), root.lerp(tip, 0.75), tip], [0.20, 0.18, 0.14, 0.11], 8, (0.8, 0.95, 1, 1))
    put(g, root.lerp(tip, 0.985), way, 0, 1, lambda g: lathe(g, (0, 0, 0), [(0.13, 0), (0.17, 0.05), (0.17, 0.15), (0.0, 0.30)], GOLD, 8, 0.4))
    for q, r in ((0.42, 0.17), (0.50, 0.17), (0.80, 0.14)):
        coil(g, root.lerp(tip, q), r, 0.035, ROPE, 2, way, 8)
    # The foremast is broken off; its yard hangs askew with a rag of sail.
    y = hull(0.42, 0.5, 1).y
    foot, top = V((0, y, 1.8)), V((-0.30, y + 0.25, 6.55))
    g.paint = WOOD
    tube(g, [foot, foot.lerp(top, 0.5), top], [0.23, 0.21, 0.18], 9, (0.7, 0.95, 1.0))
    splinters(g, top, 0.18, 0.55, WOOD_PALE, rng)
    coil(g, foot.lerp(top, 0.80), 0.20, 0.045, ROPE, 3, UP, 9)
    left, right = V((-1.95, top.y - 0.28, 4.75)), V((1.60, top.y - 0.32, 6.05))
    g.paint = WOOD_DARK
    tube(g, [left, left.lerp(right, 0.5), right], [0.08, 0.12, 0.08], 6, (0.95, 1.1, 1.1))
    sail(g, left.lerp(right, 0.06) - UP * 0.08, left.lerp(right, 0.86) - UP * 0.08, 2.05, rng)
    line(g, top - UP * 0.35, tip + V((0, 0.35, 0.05)), 0.028, ROPE, 0.25, 6)
    line(g, left, hull(0.66, 1, -1), 0.025, ROPE, 0.10)
    line(g, right, hull(0.36, 1, 1), 0.025, ROPE, 0.15)
    growth(g, hull, ((0.30, 0.45, 1, 0.9), (0.72, 0.52, 1, 1.0), (0.60, 0.42, -1, 0.8), (0.20, 0.40, -1, 0.8), (0.88, 0.45, -1, 0.9)),
           ((0.36, 0.33, 1), (0.40, 0.36, 1), (0.38, 0.40, 1), (0.80, 0.34, 1), (0.83, 0.38, 1), (0.52, 0.30, -1), (0.55, 0.34, -1), (0.78, 0.36, -1), (0.75, 0.40, -1)), rng)
    o = outward(hull, 0.87, 0.62, 1)
    put(g, hull(0.87, 0.62, 1) + o * 0.06, o, 0.5, 0.24, starfish)
    g.place = Matrix.Identity(4)
    loose_planks(g, ((1.9, 3.3, 0.5, 1.7), (-1.7, 3.6, -0.7, 1.4), (2.5, 1.7, 1.2, 1.2)), rng)


def wreck_stern(tint, g, rng):
    """The captain's end: windows and gilding at -Y, a stepped deck, the break at the back."""
    def hull(s, t, side):
        w = 1.72 * mix(1.0, 0.86, s ** 2)
        z = t * mix(3.05, 4.85, s ** 1.5) + 0.4 * s ** 3 * (1 - t)
        return V((side * (0.10 + w * t ** mix(0.42, 0.50, s) * (1 - 0.10 * t ** 4)), 2.7 - (5.0 * s + 0.75 * t * s), z))
    ship = g.place = Matrix.Translation((0.1, 0.35, -0.95)) @ Matrix.Rotation(0.05, 4, "X") @ Matrix.Rotation(-0.17, 4, "Y")
    rows, step = 10, 0.44       # step: where the cabin begins
    torn = {-1: (0.0, 0.06, 0.15, 0.08, 0.22, 0.12, 0.30, 0.42, 0.50, 0.44), 1: (0.0, 0.10, 0.04, 0.18, 0.10, 0.24, 0.16, 0.47, 0.42, 0.45)}
    gaps = {(1, 3): (0.52, 0.76), (1, 4): (0.46, 0.70), (-1, 5): (0.40, 0.62), (-1, 4): (0.50, 0.70), (-1, 2): (0.70, 0.84)}

    def spans(r, side):
        lo, hi = gaps.get((side, r), (0.5, 0.5))
        return [(torn[side][r], 1.0)] if lo == hi else [(torn[side][r], lo), (hi, 1.0)]
    strakes(g, hull, rows, spans, lambda r, side: RED if r in (6, 7) else WOOD_DARK if r < 2 else WOOD, rng, step=0.17)
    frames(g, hull, (0.03, 0.17, 0.31, 0.46, 0.62, 0.78), ((1.05, 0.72, 1.16, 0.98, 0.98, 0.98), (0.70, 1.12, 0.86, 0.98, 0.98, 0.98)))
    deck(g, hull, 0.56, 0.10, step + 0.04, rng, (1, -3))
    deck(g, hull, 0.86, step - 0.02, 0.99, rng, (-2,))
    y, lo, hi = hull(step, 0.7, 1).y, hull(step, 0.56, 1).z, hull(step, 0.86, 1).z
    for i in range(-4, 5):      # the wall of the cabin, with its door
        box(g, (i * 0.36, y, (lo + hi) / 2), (0.34, 0.08, hi - lo), WOOD if i else HOLLOW, 0.02, 0, (0, 0), rng.uniform(0.85, 1.0))
    box(g, (0, y + 0.06, hi - 0.03), (3.0, 0.16, 0.14), GOLD, 0.03)
    # The flat stern: planks from side to side, windows, a gilded crest.
    for r in range(1, rows):
        rings = []
        for side in (-1, 1):
            a, b = [hull(1, (r + q) / rows, side) for q in (0.02, 0.98)]
            rings.append([a - V((0, 0.10, 0)), b - V((0, 0.05, 0)), b + V((0, 0.05, 0)), a + V((0, 0.05, 0))])
        g.paint = RED if r in (6, 7, 8) else WOOD_DARK if r < 3 else WOOD
        loft(g, rings, [rng.uniform(0.9, 1.04)] * 2, (0.80, 1.0, 0.6, 0.6))
    low, high = hull(1, 0.6, 1), hull(1, 0.9, 1)
    lean = math.atan2(low.y - high.y, high.z - low.z)

    def on_stern(t, x=0.0):
        p = hull(1, t, 1)
        g.place = ship @ Matrix.Translation((x, p.y - 0.10, p.z)) @ Matrix.Rotation(lean, 4, "X")
    for x in (-0.86, 0.0, 0.86):
        on_stern(0.745, x)
        window(g, x > 0.5)
    on_stern(0.60)
    box(g, (0, -0.02, 0), (3.02, 0.20, 0.15), GOLD, 0.04)
    for x in (-1.29, -0.43, 0.43, 1.29):
        box(g, (x, 0.0, 0.62), (0.13, 0.14, 1.12), GOLD, 0.03)
    on_stern(0.90)
    box(g, (0, -0.02, 0), (3.10, 0.22, 0.15), GOLD, 0.04)
    g.place = ship
    for side in (-1, 1):        # mouldings along the sides, and what is left of the railing
        for t, a in ((0.60, 0.20), (0.80, 0.50)):
            bar(g, [hull(s, t, side) + outward(hull, s, t, side) * 0.09 for s in (mix(a, 1.0, i / 5) for i in range(6))], 0.12, 0.13, GOLD, UP)
        for i, s in enumerate((0.50, 0.58, 0.66, 0.74, 0.82, 0.90, 0.985)):
            if (side, i) not in ((1, 2), (1, 3), (-1, 1), (-1, 4)):
                tall = 0.36 if (side, i) == (1, 1) else 0.62
                lathe(g, hull(s, 1, side), [(0.05, 0), (0.095, tall * 0.35), (0.045, tall * 0.65), (0.07, tall)], WOOD_PALE, 6, 0.5)
        for a, b in (((0.48, 0.60), (0.80, 1.0)) if side > 0 else ((0.64, 1.0),)):
            bar(g, [hull(s, 1, side) + UP * (0.42 if s < 0.5 else 0.64) for s in (a, (a + b) / 2, b)], 0.17, 0.10, WOOD_DARK, tones=[1.1] * 3)
    corner = hull(1, 1, 1)
    arch = [V((mix(-1, 1, i / 8) * corner.x * 1.03, corner.y - 0.03, corner.z + 0.05 + 0.52 * math.sin(math.pi * i / 8) ** 0.8)) for i in range(9)]
    g.paint = RED
    for a, b in zip(arch, arch[1:]):          # the board under the crest
        c, d = [V((p.x, p.y, corner.z - 0.1)) for p in (a, b)]
        leaf(g, (c, d, b), (0.8, 0.8, 1), V((0, -1, 0)), 0.2)
        leaf(g, (c, b, a), (0.8, 1, 1), V((0, -1, 0)), 0.2)
    bar(g, arch, 0.20, 0.15, GOLD, V((0, 1, 0)), [0.95] * 9)
    put(g, V((0, corner.y - 0.12, corner.z + 0.18)), V((0, -1, 0.15)), math.pi / 2, 0.30, starfish, GOLD)
    for side in (-1, 1):        # stern lanterns
        lathe(g, hull(1, 1, side), [(0.10, 0), (0.05, 0.12), (0.05, 0.60), (0.14, 0.66), (0.12, 0.70, (1.0, 0.86, 0.50)), (0.16, 1.0), (0.21, 1.02, GOLD), (0.10, 1.16), (0.0, 1.30)], GOLD, 7, 0.3)
    bar(g, [V((0, hull(1, t, 1).y - 0.22, hull(1, t, 1).z)) for t in (0.05, 0.25, 0.50)], 0.16, [0.75, 0.60, 0.30], WOOD_DARK)     # rudder
    growth(g, hull, ((0.70, 0.42, 1, 0.8), (0.30, 0.40, 1, 0.8), (0.88, 0.48, -1, 1.0), (0.45, 0.42, -1, 0.8)),
           ((0.86, 0.36, 1), (0.89, 0.40, 1), (0.90, 0.35, 1), (0.24, 0.32, 1), (0.60, 0.33, -1), (0.63, 0.37, -1), (0.35, 0.34, -1)), rng)
    line(g, hull(0.66, 1, -1) + UP * 0.6, hull(0.40, 0.66, -1) + V((-0.25, 0, 0)), 0.028, ROPE, 0.25)
    g.place = Matrix.Identity(4)
    loose_planks(g, ((-1.8, 3.0, 0.9, 1.5), (1.6, 3.2, -0.5, 1.7), (2.3, -0.6, 1.4, 1.1)), rng)


def window(g, broken):
    """Gilded, two panes wide and three high, facing -Y."""
    w, h, out = 0.60, 0.84, V((0, -1, 0))
    box(g, (0, 0.02, 0), (w, 0.06, h), HOLLOW if broken else GLASS, 0.01)
    if broken:          # a shard is left in the corner
        g.paint = GLASS
        g.tri(((-w / 2, -0.02, -h / 2), (0.02, -0.02, -h / 2), (-w / 2, -0.02, 0.08)), [out] * 3, (0.9, 0.9, 1), 0, out)
    else:
        g.paint = (0.86, 0.97, 0.97)       # a glint
        for a, b in ((-0.26, -0.20), (-0.04, 0.06)):
            q = [(a, -0.02, -0.26), (b + 0.02, -0.02, -0.26), (b + 0.18, -0.02, 0.26), (a + 0.16, -0.02, 0.26)]
            for t in ((0, 1, 2), (0, 2, 3)):
                g.tri([q[i] for i in t], [out] * 3, (1, 1, 1), 0, out)
        box(g, (0, -0.02, 0), (0.045, 0.05, h), WOOD_PALE, 0.01)
    for x in (-w / 2, w / 2):
        box(g, (x, -0.02, 0), (0.09, 0.14, h + 0.09), GOLD, 0.02)
    for z in (-h / 2, h / 2):
        box(g, (0, -0.03, z), (w + 0.16, 0.17, 0.10), GOLD, 0.02)
    for z in (-h / 6, h / 6):
        box(g, (0, -0.02, z), (w, 0.05, 0.04), WOOD_PALE, 0.01)


def rib(tint, g, rng):
    """One of the twelve round the lair; the origin is at its foot."""
    at = lambda t: V((0.05 * math.sin(t * 5), 0.55 * math.sin(math.pi * min(1, t * 1.05)) - 1.55 * t ** 3, -0.25 + 4.75 * t - 0.12 * t ** 6))
    ts = [i / 10 for i in range(11)]
    bar(g, [at(t) for t in ts], [0.50 - 0.22 * t for t in ts], [0.56 - 0.28 * t for t in ts], WOOD, tones=[mix(0.62, 1.12, ramp(t, 0, 0.7)) for t in ts], rough=rng)
    end = at(1.0)
    for x, y, h in ((-0.08, 0.02, 0.42), (0.06, -0.03, 0.27), (0.02, 0.06, 0.20)):        # torn tip
        bar(g, [end + V((x, y, -0.15)), end + V((x * 1.1, y - h * 0.62, h))], [0.13, 0.03], [0.14, 0.03], WOOD_PALE)
    for t, s in ((0.30, 0.60), (0.66, 0.46)):       # iron bands with their bolts
        d = (at(t + 0.03) - at(t - 0.03)).normalized()
        front = V((-1, 0, 0)).cross(d)
        front = front if front.y < 0 else -front
        bar(g, [at(t) - d * 0.09, at(t) + d * 0.09], s - 0.04, s, IRON, tones=[0.95, 1.05])
        for x in (-0.13, 0.13):
            put(g, at(t) + V((x, 0, 0)) + front * s / 2, front, 0, 0.05, barnacle)
    for t, x0, x1 in ((0.47, -0.62, 0.46), (0.547, -0.40, 0.70)):       # stumps of the planks it once carried
        c = at(t) + V((0, 0.27, 0))
        bar(g, [c + V((x0, 0, 0.02)), c, c + V((x1, 0, -0.05))], [0.24, 0.31, 0.22], 0.09, WOOD_DARK, UP, [1.15, 1.0, 1.15], rng)
    coil(g, at(0.87), 0.235, 0.05, ROPE, 3, (at(0.9) - at(0.84)).normalized(), 9)
    chain(g, at(0.90) + V((0.05, -0.12, -0.12)), at(0.90) + V((0.10, -0.24, -1.62)), 0.105, IRON)
    line(g, at(0.86) + V((-0.2, 0, 0)), at(0.55) + V((-0.24, -0.05, 0)), 0.035, ROPE, 0.28, 6)
    for t, x, l, c in ((0.64, -0.16, 0.95, WEED), (0.64, 0.05, 1.25, WEED_LIGHT), (0.62, 0.20, 0.8, WEED), (0.82, 0.16, 0.8, WEED), (0.83, -0.10, 0.6, WEED_LIGHT)):
        weed(g, at(t) + V((x, -0.26, 0.05)), (0, 0.10, -1), l, 0.19, rng, c, 4, V((0, -1, 0.2)))
    for x, y, w, h in ((0.36, 0.20, 0.30, 0.36), (-0.36, 0.05, 0.26, 0.28), (0.10, -0.36, 0.22, 0.22)):
        g.paint = PEBBLE
        stone(g, (x, y, -0.10), (w, w * 0.9, h), rng, 7, 2)
    skin = Skin(g)
    barnacles(g, skin, [(-1.5, 0.62), (0.1, 0.80), (3.0, 0.70)], 0.075, rng, (0, 0.2))
    put(g, *skin.hit(-1.57, 1.05, (0, 0.3)), 0.4, 0.17, starfish)


# --- the camp ---

def cask(g):
    """A lighter model than the town's barrel; 0.9 m high."""
    lathe(g, (0, 0, 0), [(0.29, 0.0), (0.345, 0.17), (0.375, 0.17, IRON), (0.395, 0.27, IRON), (0.375, 0.27), (0.395, 0.45), (0.375, 0.63), (0.395, 0.63, IRON), (0.375, 0.73, IRON), (0.345, 0.73), (0.30, 0.90), (0.25, 0.90), (0.25, 0.84, WOOD_PALE), (0.0, 0.84)], (0.70, 0.49, 0.32), 11, 0.35, 0.14)


def chest(g, s, rng):
    """A crate of boards in a frame, s wide."""
    h = s * 0.92
    for i in range(3):
        box(g, (0, 0, h * (0.17 + i * 0.33)), (s * 0.90, s * 0.90, h * 0.32), WOOD, 0.015, 0, (0, 0), rng.uniform(0.86, 1.02))
    for x in (-1, 1):
        for y in (-1, 1):
            box(g, (x * s * 0.43, y * s * 0.43, h * 0.5), (s * 0.15, s * 0.15, h), WOOD_PALE, 0.02)
        for z in (0.07, 0.93):
            box(g, (0, x * s * 0.44, h * z), (s * 0.80, s * 0.12, h * 0.14), WOOD_PALE, 0.015)
            box(g, (x * s * 0.44, 0, h * z), (s * 0.12, s * 0.80, h * 0.14), WOOD_PALE, 0.015)
    for i in range(4):
        box(g, (0, s * (-0.27 + i * 0.18), h * 0.97), (s * 0.80, s * 0.165, h * 0.07), WOOD, 0.01, 0, (0, 0), rng.uniform(0.92, 1.08))


def crates(tint, g, rng):
    """Salvage under a net, about 2.2 m across."""
    for at, turn, s in (((-0.42, 0.22, 0), 0.15, 0.84), ((0.52, 0.34, 0), -0.22, 0.70), ((-0.34, 0.22, 0.77), 0.55, 0.56)):
        put(g, at, UP, turn, 1.0, chest, s, rng)
    put(g, (0.16, -0.52, 0), UP, 0.4, 0.92, cask)
    put(g, (-0.50, -0.78, 0.33), V((1, 0.35, 0)), 0.2, 0.84, cask)
    skin, n, u, w = Skin(g), 9, spot(0.35), spot(0.35 + math.pi / 2)
    pts = {}
    for i in range(n + 1):      # the net falls over the right-hand crate
        for j in range(n + 1):
            p = V((0.30, 0.22, 0)) + u * (i / n - 0.5) * 1.75 + w * (j / n - 0.5) * 1.45
            pts[i, j] = skin.drop(p.x, p.y)[0] + UP * 0.035
    for _ in range(2):          # and hangs in slopes, not in steps
        near = {k: [pts[q] for q in ((k[0] + 1, k[1]), (k[0] - 1, k[1]), (k[0], k[1] + 1), (k[0], k[1] - 1)) if q in pts] for k in pts}
        pts = {k: V((p.x, p.y, max(p.z, sum(q.z for q in near[k]) / len(near[k])))) for k, p in pts.items()}
    g.paint = (0.30, 0.62, 0.60)
    for (i, j), p in pts.items():
        for q in ((i + 1, j), (i, j + 1)):
            if q in pts:
                side = (pts[q] - p).cross(UP).normalized() * 0.022
                leaf(g, (p - side, p + side, pts[q] + side), (1, 0.9, 0.9), None, 0.7, 0.9)
                leaf(g, (p - side, pts[q] + side, pts[q] - side), (1, 0.9, 1), None, 0.7, 0.9)
    g.paint = CORAL
    for k in ((9, 1), (9, 4), (9, 7), (6, 0), (3, 0)):      # floats along its hem
        stone(g, pts[k], (0.10, 0.10, 0.09), rng, 0, 1, 0, (0.75, 1.0), False)
    put(g, (0.78, -0.72, 0), UP, 0.4, 0.20, scallop)


def rowboat(tint, g, rng):
    """Pulled up on the sand, leaning on its side; its bow looks at -Y. 3.6 m long."""
    def hull(s, t, side):
        w = 0.72 * max(0, 1 - max(0, (s - 0.25) / 0.75) ** 2.4) ** 0.75 * mix(0.82, 1.0, ramp(s, 0, 0.3))
        return V((side * (0.05 + w * t ** mix(0.45, 0.8, s)), 1.65 - (3.1 * s + 0.30 * t * s ** 3), t * mix(0.62, 0.92, s ** 2.2) + 0.12 * s ** 4 * (1 - t)))
    g.place = Matrix.Translation((0, 0, 0.02)) @ Matrix.Rotation(-0.04, 4, "X") @ Matrix.Rotation(0.24, 4, "Y")
    coat = (WOOD, WOOD, SAIL, SAIL, SAIL_BLUE)
    strakes(g, hull, 5, lambda r, side: [(0.0, 1.0)], lambda r, side: coat[r], rng, 0.05, 0.125)
    for r in range(5):       # the flat stern
        g.paint = coat[r]
        loft(g, [[hull(0, t / 5, side) + V((0, y, 0)) for t, y in ((r, 0.04), (r + 1, 0.04), (r + 1, -0.04), (r, -0.04))] for side in (-1, 1)], [0.95, 0.95], (0.85, 1, 0.8, 0.7))
    for side in (-1, 1):
        bar(g, [hull(s, 1, side) + UP * 0.02 for s in (0, 0.2, 0.4, 0.6, 0.75, 0.88, 0.96, 1)], 0.11, 0.07, WOOD_PALE)
        for s in (0.18, 0.40, 0.62):
            bar(g, [hull(s, t, side) - V((side * 0.05, 0, 0)) for t in (0.05, 0.3, 0.6, 0.95)], 0.08, 0.05, WOOD_DARK, V((0, 1, 0)))
    nose = hull(1, 1, 1)
    bar(g, [hull(1, t, 1) - V((0.05, 0.03, 0)) for t in (0, 0.33, 0.66, 1.0)] + [nose + V((-0.05, -0.04, 0.16))], 0.10, 0.14, WOOD_DARK)
    bar(g, [hull(s, 0, 1) - V((0.05, 0, 0.03)) for s in (0, 0.5, 0.8, 1)], 0.10, 0.10, WOOD_DARK)
    bar(g, [V((0, hull(s, 0.18, 1).y, hull(s, 0.18, 1).z)) for s in (0.02, 0.45, 0.85)], [0.62, 0.72, 0.20], 0.03, WOOD_PALE, tones=[0.75] * 3)
    for s in (0.18, 0.48, 0.74):
        p = hull(s, 0.72, 1)
        box(g, (0, p.y, p.z), (p.x * 2 + 0.02, 0.24, 0.06), WOOD_PALE, 0.015)
    for x, turn in ((-0.16, 0.05), (0.20, -0.10)):      # oars across the thwarts
        a, b = V((x, 1.95, 0.68)), V((x + turn * 5, -0.75, 0.72))
        line(g, a, b, 0.032, WOOD, 0, 2, 5)
        bar(g, [b + V((0, 0.05, 0)), b + V((turn * 0.6, -0.30, 0)), b + V((turn, -0.62, 0))], [0.06, 0.19, 0.16], [0.05, 0.035, 0.025], RED)
    ring = g.place @ nose
    g.place = Matrix.Identity(4)
    line(g, ring, (0.75, -2.10, 0.03), 0.028, ROPE, 0.12)
    coil(g, (0.80, -2.15, 0.04), 0.17, 0.035, ROPE, 2)
    put(g, (-0.95, -0.55, 0), UP, 0.8, 0.18, starfish)


def anchor_big(tint, g, rng):
    """Cast up long ago: one arm in the sand, its stock askew."""
    g.place = Matrix.Translation((-0.15, 0.05, -0.08)) @ Matrix.Rotation(0.50, 4, "Y") @ Matrix.Rotation(-0.16, 4, "X")
    bar(g, [(0, 0, 0.0), (0, 0, 0.9), (0, 0, 1.95)], [0.25, 0.20, 0.16], [0.23, 0.18, 0.15], RUST, tones=[0.80, 0.95, 1.08])
    turns = [abs(i) / 6 for i in range(-6, 7)]
    bar(g, [(math.sin(i * 0.21) * 0.98, 0, 0.86 - math.cos(i * 0.21) * 0.92) for i in range(-6, 7)], [mix(0.29, 0.11, t) for t in turns], 0.20, RUST, V((0, 0.001, 1)), [mix(0.84, 1.05, t) for t in turns])
    for s in (-1, 1):       # flukes
        a, d, inward = V((s * 0.915, 0, 0.60)), V((s * 0.28, 0, 0.96)), V((-s * 0.96, 0, 0.28))
        rim = [a - d * 0.22, a + V((0, -0.30, 0)), a + d * 0.50, a + V((0, 0.30, 0))]
        g.paint = RUST
        for k, way, c in ((0.12, inward, 1.0), (-0.03, -inward, 0.8)):
            for i in range(4):
                g.tri((a + inward * k, rim[i], rim[(i + 1) % 4]), [way] * 3, (c, c * 1.08, c * 1.08), 0.2, way)
    bar(g, [(0, -0.78, 1.60), (0, 0, 1.64), (0, 0.78, 1.60)], [0.13, 0.23, 0.13], [0.13, 0.23, 0.13], WOOD, tones=[1.0, 0.92, 1.0])
    for y in (-0.42, 0.42):
        bar(g, [(0, y - 0.05, 1.62), (0, y + 0.05, 1.62)], 0.21, 0.21, IRON, tones=[1, 1])
    coil(g, (0, 0, 2.14), 0.19, 0.045, RUST, 1, V((0.35, 1, 0)).normalized(), 10, 5)
    weed(g, (0.02, -0.13, 1.45), (0.1, -0.05, -1), 0.95, 0.17, rng, WEED, 4, V((0, -1, 0)))
    weed(g, (-0.60, -0.14, 0.36), (0, 0, -1), 0.4, 0.15, rng, WEED_LIGHT, 3, V((0, -1, 0)))
    ring = g.place @ V((0, 0, 2.30))
    g.place = Matrix.Identity(4)
    chain(g, ring, (1.42, -0.42, 0.06), 0.11, RUST, 0.10)
    chain(g, (1.42, -0.42, 0.06), (0.62, -0.92, 0.05), 0.11, RUST)
    for x, y, w, h in ((-0.62, 0.30, 0.27, 0.34), (0.30, -0.34, 0.22, 0.24)):
        g.paint = PEBBLE
        stone(g, (x, y, -0.10), (w, w * 0.9, h), rng, 7, 2)
    barnacles(g, Skin(g), [(-1.6, 0.62), (-1.5, 0.95)], 0.055, rng, (0.25, 0))


def post(g, x, y, height, r, rng, lean=(0.0, 0.0)):
    """A crooked, bleached pole; gives back the points of its middle."""
    g.paint, n = DRIFT, 4
    pts = [V((x + lean[0] * i / n + rng.uniform(-0.035, 0.035) * (0 < i < n), y + lean[1] * i / n + rng.uniform(-0.035, 0.035) * (0 < i < n), -0.15 + (height + 0.15) * i / n)) for i in range(n + 1)]
    tube(g, pts, [r * q for q in (1.18, 1.0, 1.04, 0.90, 0.82)], 7, (0.72, 0.90, 0.96, 1.0, 1.04))
    return pts


def signpost_beach(tint, g, rng):
    pts = post(g, 0, 0, 2.35, 0.115, rng, (0.10, 0.0))
    tube(g, [(0.05, 0.02, 1.75), (-0.28, 0.12, 2.10), (-0.34, 0.12, 2.42)], [0.065, 0.055, 0.035], 6, (0.85, 1, 1.05))
    w, front = 0.17, V((0, -1, 0))
    for z, turn, side, color in ((1.88, 0.12, 1, SAIL_BLUE), (1.45, -0.30, -1, CORAL)):
        g.place = Matrix.Translation((0.07, 0, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-0.05 * side, 4, "Y")
        outline = [V((-side * 0.32, 0, -w)), V((side * 0.72, 0, -w * 0.92)), V((side * 1.0, 0, 0.02)), V((side * 0.70, 0, w)), V((-side * 0.36, 0, w * 0.92))]
        g.paint = WOOD_PALE
        loft(g, [[p + front * y for p in outline] for y in (0.12, 0.19)], [0.80, 1.0])
        g.paint = color
        inner = [p * 0.80 + V((side * 0.05, -0.196, 0)) for p in outline]
        for i in range(1, 4):
            g.tri((inner[0], inner[i], inner[i + 1]), [front] * 3, (1, 1, 1), 0, front)
        for i in range(3):      # strokes that pass for writing
            box(g, (side * (-0.08 + i * 0.25), -0.205, 0.0), (0.16, 0.014, 0.045), SAIL, 0.004)
    g.place = Matrix.Identity(4)
    coil(g, pts[3] - UP * 0.10, 0.12, 0.030, ROPE, 3, UP, 8)
    put(g, pts[4] + V((0, -0.06, -0.12)), V((0, -1, 0.1)), 0.3, 0.17, starfish)
    for x, y, r, h in ((0.24, 0.10, 0.20, 0.24), (-0.20, 0.10, 0.22, 0.20), (0.0, -0.25, 0.18, 0.18)):
        g.paint = PEBBLE
        stone(g, (x, y, -0.08), (r, r * 0.9, h), rng, 7, 2)
    tuft(g, (-0.32, -0.14, 0), 0.42, 6, rng)


def tent(tint, g, rng):
    """Striped sailcloth over a ridge pole, open at the front; 3 m wide, 2.2 m high."""
    ridge = [V((0.02, -1.45, 2.12)), V((0, 1.25, 1.92))]
    for y, z in ((-1.32, 2.12), (1.15, 1.93)):
        g.paint = DRIFT
        for s in (-1, 1):
            tube(g, [(s * 1.12, y + 0.02 * s, -0.1), (s * 0.50, y + 0.03, z * 0.56), (-s * 0.16, y, z + 0.24)], [0.07, 0.06, 0.045], 6, (0.76, 0.95, 1.05))
        coil(g, (0, y - 0.05, z), 0.11, 0.035, ROPE, 2, V((0, 1, 0)), 7)
    g.paint = DRIFT_DARK
    tube(g, [ridge[0] - V((0, 0.25, -0.02)), (0, 0, 1.98), ridge[1] + V((0, 0.25, 0))], [0.05, 0.06, 0.05], 6, (1.05, 0.95, 1.05))
    n = 10
    for s in (-1, 1):
        def at(u, v):       # u from front to back, v from the ridge to the hem
            top = ridge[0].lerp(ridge[1], u) + UP * (0.09 - 0.06 * math.sin(math.pi * u))
            hem = V((s * 1.52, mix(-1.30, 1.25, u), 0.34 + 0.07 * math.cos(u * math.tau * 2)))
            return top.lerp(hem, v) + V((-s * 0.55, 0, -0.85)) * 0.20 * math.sin(math.pi * v)
        stripe = lambda u: SAIL_BLUE if int(u * n / 2) % 2 else SAIL
        cloth(g, at, n, 4, lambda u, v: mix(1.0, 0.88, v), stripe, (), V((s, 0, 0.8)).normalized(), 0.80)
        for i in range(n):      # points along the hem
            p, q = at(i / n, 1), at((i + 1) / n, 1)
            g.paint = stripe((i + 0.5) / n)
            leaf(g, (p, q, (p + q) / 2 + V((s * 0.05, 0, -0.17))), (0.95, 0.95, 0.8), V((s, 0, 0.3)).normalized(), 0.5)
        for u, y in ((0.0, -1.62), (1.0, 1.55)):
            line(g, at(u, 1), (s * 1.92, y, 0.05), 0.022, ROPE, 0, 2)
            box(g, (s * 1.94, y, 0.08), (0.09, 0.09, 0.32), WOOD_DARK, 0.02, 0, (0, s * 0.4))
    g.paint = SAIL
    leaf(g, ((-1.35, 1.18, 0.30), (1.35, 1.18, 0.30), (0, 1.18, 1.95)), (0.82, 0.82, 0.95), V((0, 1, 0.2)), 0.2, 0.85)
    for i in range(6):      # a mat, cushions and a crate: somebody lives here
        box(g, (0, -1.05 + i * 0.36, 0.03), (1.75, 0.35, 0.06), RED if i % 2 else (0.96, 0.82, 0.56), 0.012)
    for x, y, c in ((-0.45, 0.62, SAIL_BLUE), (0.12, 0.74, CORAL)):
        g.paint = c
        stone(g, (x, y, 0.05), (0.30, 0.22, 0.24), rng, 0, 2, 0, (0.75, 1.0))
    put(g, (0.70, 0.40, 0), UP, 0.3, 1.0, chest, 0.46, rng)


def fence(tint, g, rng):
    """3 m along X, from post to post, so that lengths can be set end to end."""
    tops = []
    for x, h, r in ((-1.5, 0.98, 0.10), (0.02, 1.08, 0.09), (1.5, 0.94, 0.10)):
        pts = post(g, x, 0, h, r, rng, (rng.uniform(-0.07, 0.07), rng.uniform(-0.05, 0.05)))
        tops.append(pts)
        for i in (2, 3):
            coil(g, pts[i] + UP * 0.03, r * 1.02, 0.032, ROPE, 2, UP, 8)
    for a, b in zip(tops, tops[1:]):
        for i, sag in ((2, 0.13), (3, 0.17)):
            line(g, a[i] + UP * 0.05, b[i] + UP * 0.05, 0.036, ROPE, sag, 8, 5)
    mid = (tops[0][3] + tops[1][3]) / 2 - UP * 0.23
    for x, c in ((0.0, CORAL), (0.20, SAIL_BLUE), (1.45, GOLD)):       # floats
        g.paint = c
        stone(g, mid + V((x, 0, 0)), (0.085, 0.085, 0.10), rng, 0, 1, 0, (0.75, 1.0), False)
    tuft(g, (-1.36, -0.12, 0), 0.40, 5, rng)
    tuft(g, (0.18, 0.10, 0), 0.34, 5, rng)


# --- small finds ---

def dune_grass(tint, paint, rng):
    tuft(tint, (0, 0, -0.03), 0.78, 13, rng, (WHITE, (0.84,) * 3), 0.20)
    tuft(tint, (0.30, 0.12, -0.03), 0.45, 5, rng, (WHITE, (0.88,) * 3), 0.10)


def beach_flowers(tint, g, rng):
    """Beach morning glory: round leaves on the sand and wide open flowers."""
    for i in range(9):
        a = i * 2.4
        p, o, side = spot(a, 0.10 + 0.36 * math.sqrt((i + 0.5) / 9), 0.05), spot(a, 0.15), spot(a + math.pi / 2, 0.15)
        g.paint = (GRASS, GRASS_LIGHT, WEED_LIGHT)[i % 3]
        q = (p - o * 0.6, p + side + UP * 0.06, p + o * 1.1 + UP * 0.01, p - side + UP * 0.06)
        g.tri((q[0], q[1], q[2]), [UP] * 3, (0.72, 1, 0.95), 0.6, UP)
        g.tri((q[0], q[2], q[3]), [UP] * 3, (0.72, 0.95, 1), 0.6, UP)
    deep, pale = (0.96, 0.46, 0.66), (0.99, 0.72, 0.80)
    for x, y, z, s, c in ((0.02, -0.04, 0.27, 0.165, deep), (0.30, 0.12, 0.20, 0.14, pale), (-0.28, 0.12, 0.22, 0.15, pale), (-0.14, -0.33, 0.17, 0.135, deep), (0.27, -0.27, 0.15, 0.125, (0.99, 0.86, 0.52))):
        mid, up = V((x, y, z)), (UP + V((x, y - 0.3, 0)) * 0.9).normalized()
        turn = frame(mid, up, x * 9)
        for i in range(5):
            a = i * math.tau / 5
            l, tip, r = [turn @ spot(a + d, s * k, 0.04) for d, k in ((-0.56, 1), (0, 1.22), (0.56, 1))]
            g.paint = c
            g.tri((mid, l, tip), [up] * 3, (0.80, 0.95, 1), 0.7, up)
            g.tri((mid, tip, r), [up] * 3, (0.80, 1, 0.95), 0.7, up)
        g.paint = GOLD
        ring = [turn @ spot(i * math.tau / 3, s * 0.26, 0.03) for i in range(3)]
        for i in range(3):
            a, b = ring[i], ring[(i + 1) % 3]
            g.tri((a, b, mid + up * 0.09), [up] * 3, (0.9, 0.9, 1), 0.6, a + b - 2 * mid + up * 0.1)


def shells(tint, g, rng):
    put(g, (-0.20, 0.06, 0.01), UP, 0.4, 0.24, starfish)
    put(g, (0.20, 0.14, 0), UP, 0.5, 0.21, scallop)
    put(g, (0.12, -0.23, 0), UP, -1.0, 0.17, scallop, (0.75, 0.66, 0.90))


def driftwood(tint, g, rng):
    g.paint = DRIFT
    tube(g, [(-0.85, 0.05, 0.05), (-0.40, -0.05, 0.12), (0.10, 0.04, 0.13), (0.62, -0.02, 0.10), (0.92, 0.10, 0.20)], [0.08, 0.125, 0.115, 0.09, 0.045], 6, (0.86, 0.95, 0.92, 1.0, 1.08))
    tube(g, [(-0.10, 0.02, 0.16), (0.08, 0.26, 0.34), (0.05, 0.36, 0.56)], [0.065, 0.05, 0.028], 5, (0.85, 1.0, 1.08))
    tube(g, [(0.42, 0.0, 0.10), (0.60, -0.28, 0.16)], [0.055, 0.025], 5, (0.88, 1.05))


def seaweed_pile(tint, g, rng):
    """Straps washed up across each other."""
    g.paint = WEED
    stone(g, (0, 0, -0.10), (0.34, 0.26, 0.22), rng, 0, 1, 0, (0.70, 0.95))
    for i in range(11):
        a, w = i * 2.4 + rng.uniform(-0.4, 0.4), 0.10
        o, side, l = spot(a), spot(a + math.pi / 2), rng.uniform(0.40, 0.66)
        bend = rng.choice((-1, 1)) * 0.10
        pts = [o * l * q + side * bend * k + UP * z for q, k, z in ((-0.15, 0, 0.15 + 0.012 * (i % 4)), (0.42, 1, 0.13 + 0.012 * (i % 4)), (0.75, -0.6, 0.035), (1.0, 0.6, 0.02))]
        g.paint = (WEED, WEED_LIGHT, (0.62, 0.44, 0.26))[i % 3]
        q = [pts[0] - side * w * 0.6, pts[0] + side * w * 0.6, pts[1] + side * w, pts[1] - side * w, pts[2] + side * w * 0.6, pts[2] - side * w * 0.6, pts[3]]
        for t, col in (((0, 1, 2), (0.8, 0.8, 1.1)), ((0, 2, 3), (0.8, 1.1, 0.95)), ((3, 2, 4), (0.95, 1.1, 0.8)), ((3, 4, 5), (0.95, 0.8, 0.8)), ((5, 4, 6), (0.8, 0.8, 1.05))):
            g.tri([q[e] for e in t], [(UP + o * 0.5).normalized()] * 3, col, 0.6, UP)


MODELS = [palm_a, palm_b, palm_c, sea_rock_a, sea_rock_b, sea_rock_c, cliff_a, cliff_b, cliff_c, coral_a, coral_b, coral_c, wreck_bow, wreck_stern, rib,
          crates, rowboat, anchor_big, signpost_beach, tent, fence, dune_grass, beach_flowers, shells, driftwood, seaweed_pile]


def main():
    os.makedirs(OUT, exist_ok=True)
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for seed, make in enumerate(MODELS):
        name = make.__name__
        if wanted and name not in wanted:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        tint, paint = Paint(), Paint()
        make(tint, paint, random.Random(seed + 21))
        for part, geo in (("tint", tint), ("paint", paint)):
            geo.tris = [t for t in geo.tris if max(p.z for p in t[0]) > BURIED]
            if geo.tris:
                geo.build(part, WHITE).select_set(True)
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (OUT, name), export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
        pts = [p for g in (tint, paint) for t in g.tris for p in t[0]]
        wide, deep = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in (0, 1)]
        print("CHECK %-14s tint %4d + paint %4d triangles, height %.2f, radius %.2f (%.2f below 1 m), %.1f x %.1f m" % (
            name, len(tint.tris), len(paint.tris), max(p.z for p in pts), max(p.xy.length for p in pts), max(p.xy.length for p in pts if p.z < 1), wide, deep))


if __name__ == "__main__":
    main()
