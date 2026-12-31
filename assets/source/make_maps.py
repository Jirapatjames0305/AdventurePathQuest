"""The two pictures of the big map: the continent and the world -> assets/ui/maps/{continent,world}.jpg
  Blender --background --factory-startup --python assets/source/make_maps.py [-- name ... --small --out DIR]

--small renders a quick 1280x720 preview. Prints the pixel (in 2560x1440) of every place the game puts a name on.
The continent is laid out in picture units: u to the right -16..16, v up -9..9, 80 px each, (0, 0) in the middle.
The camera looks down at PITCH, so the ground's y is v / SIN. The planet wears the same land: a point (u, v)
of the picture lies u / GLOBE radians right and v / GLOBE radians up from the middle of its visible side.
Colours are sRGB; everything is made here, nothing is loaded.
"""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ui", "maps")
WIDE, HIGH = 32.0, 18.0
PITCH = math.radians(50)
SIN, COS = math.sin(PITCH), math.cos(PITCH)
GLOBE = 21.5                    # radius of the planet
UP = V((0, 0, 1))

GRASS, GRASS_PALE, MOSS, SAND = (0.50, 0.78, 0.29), (0.66, 0.87, 0.38), (0.22, 0.52, 0.27), (0.97, 0.87, 0.64)
STONE, STONE_DARK, ROAD = (0.77, 0.75, 0.72), (0.55, 0.54, 0.57), (0.93, 0.79, 0.55)
WHITE, CREAM, SNOW = (0.98, 0.97, 0.94), (0.99, 0.93, 0.81), (0.96, 0.98, 1.0)
ROOF_BLUE, ROOF_RED, ROOF_SLATE, GOLD = (0.20, 0.38, 0.80), (0.90, 0.36, 0.25), (0.33, 0.37, 0.52), (1.0, 0.80, 0.30)
WOOD, WOOD_PALE, DARK = (0.50, 0.33, 0.21), (0.87, 0.67, 0.42), (0.13, 0.10, 0.16)
PINE, LEAF, PINK = (0.15, 0.49, 0.32), (0.27, 0.62, 0.25), (1.0, 0.66, 0.78)
RED, PURPLE, CRYSTAL = (0.93, 0.25, 0.27), (0.62, 0.30, 0.68), (0.25, 0.80, 1.0)

TOWN = (-7.7, 1.75)
TOWN_HALF = 2.75                # half a side of the wall; the square stands on its corner, the gate looks to the lower right
CAVES = (5.9, -0.7)
KRAKEN = (-5.6, -6.55)
ISLES = [(-2.9, -6.55, 1.15), (0.0, -7.35, 1.0), (2.9, -6.95, 1.1), (5.6, -6.0, 1.05)]
LAND = [(-8.2, 1.7, 5.3), (-2.0, -0.6, 4.7), (4.0, -0.9, 4.1), (0.6, -3.3, 2.4), (-4.2, 5.0, 3.1), (1.8, 4.9, 3.7),
        (8.6, 4.5, 4.0), (11.0, 0.4, 3.3), (10.6, -3.2, 2.5), (13.2, -4.0, 1.0), (-12.6, -0.4, 1.3), (-3.6, -4.0, 1.3)]
BAYS = [(-8.0, -5.3, 2.4), (-13.4, 5.6, 1.6), (-13.9, -4.8, 1.8), (8.0, -5.3, 1.6), (-8.6, 7.2, 2.1), (14.0, 1.7, 1.2), (5.6, 8.4, 1.5), (3.6, -5.6, 0.8)]
WOODS = [(-2.0, -0.2, 2.9), (0.8, -0.9, 3.0), (3.2, -0.7, 2.4)]
# u, v, radius, height, kind
PEAKS = [(-3.7, 4.9, 1.9, 2.5, "snow"), (-1.0, 5.4, 2.3, 3.9, "snow"), (1.9, 4.8, 2.0, 3.1, "snow"), (0.4, 3.6, 1.2, 1.3, "snow"),
         (4.1, 5.5, 1.7, 2.3, "snow"), (-2.4, 3.8, 1.1, 1.2, "snow"), (8.8, 3.7, 3.3, 3.5, "fire")]
# the other lands of the world: middle and radius of their blobs, colours of ground and hills
LANDS = {
    "north": ([(-3, 17.3, 4.4), (3.5, 18.8, 4.9), (8.5, 17, 3.2)], (0.90, 0.95, 0.99), (0.75, 0.87, 0.97)),
    "west": ([(-21.5, 4, 3.9), (-22.5, -2, 4.2), (-18.8, -5.0, 2.7)], (0.97, 0.76, 0.46), (0.91, 0.56, 0.36)),
    "south": ([(-7.5, -15.6, 3.9), (-1.8, -17.6, 4.2), (-11, -18, 3.6)], (0.38, 0.72, 0.36), (0.18, 0.54, 0.33)),
    "east": ([(17.5, -9.5, 3.7), (21, -5.0, 4.0), (13.8, -13.2, 2.8)], (0.90, 0.70, 0.86), (0.72, 0.50, 0.80)),
}


# --- numbers ---

def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


TABLE = np.random.default_rng(7).uniform(-1, 1, (256, 256))


def noise(x, y, octaves=3):
    """Soft value noise, about -1..1."""
    total, size = 0.0, 1.0
    x, y = x * 0.83 + y * 0.56, y * 0.83 - x * 0.56       # the lattice must not show in the shores
    for o in range(octaves):
        a, b = x * 2 ** o + 31.7 * o + 100, y * 2 ** o + 17.3 * o + 100
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        s, t = a - i, b - j
        s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
        at = lambda p, q: TABLE[p % 256, q % 256]
        total = total + size * ((at(i, j) * (1 - s) + at(i + 1, j) * s) * (1 - t) + (at(i, j + 1) * (1 - s) + at(i + 1, j + 1) * s) * t)
        size *= 0.5
    return total


def blobs(x, y, circles, soft=0.9):
    """How far inside the melted-together circles (u, v, r) a ground point lies; negative outside."""
    total = 0.0
    for u, v, r in circles:
        total = total + np.exp((r - np.hypot(x - u, y - v / SIN)) / soft)
    return soft * np.log(total + 1e-30)


def blend(a, b, t):
    return a + (np.asarray(b, float) - a) * t[..., None]


def curve(points, n=14):
    """Catmull-Rom through (u, v) points -> ground points."""
    p = [np.array((u, v / SIN)) for u, v in points]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                              + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def off(x, y, line):
    """Distance to a line of ground points."""
    best = np.full(np.shape(x), 1e9)
    for a, b in zip(line, line[1:]):
        e = b - a
        t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - e[0] * t, y - a[1] - e[1] * t))
    return best


def town_xy(x, y):
    """Ground -> the town's own axes: +a runs to the gate, +b to the upper right."""
    dx, dy = x - TOWN[0], y - TOWN[1] / SIN
    return (dx - dy) * math.sqrt(0.5), (dx + dy) * math.sqrt(0.5)


def town_at(a, b):
    return TOWN[0] + (a + b) * math.sqrt(0.5), TOWN[1] / SIN + (b - a) * math.sqrt(0.5)


GATE = town_at(TOWN_HALF, 0)
ROADS = [curve([(GATE[0], GATE[1] * SIN), (-4.6, -0.75), (-2.6, -1.25), (-0.6, -2.0), (0.4, -3.2), (0.3, -4.6)]),
         curve([(-0.6, -2.0), (1.6, -1.95), (3.6, -2.35), (5.3, -2.15), (5.9, -1.35)])]


# --- the land ---

def ground(x, y, world=False):
    """Distance to the shore (inside > 0), height and sRGB colour of the ground."""
    d = blobs(x, y, LAND)
    d = np.minimum(d, -blobs(x, y, BAYS, 0.5) + 0.2)
    isles = blobs(x, y, ISLES, 0.12)
    wobble = 0.50 * noise(x * 0.62, y * 0.62) + 0.05 * noise(x * 2.6, y * 2.6, 2)
    d = np.maximum(d, isles - 0.75 * wobble)            # the isles keep their size
    known = d
    lands = {}
    if world:
        for name, (circles, *_) in LANDS.items():
            lands[name] = blobs(x, y, circles, 1.2)
            d = np.maximum(d, lands[name])
    d = d + wobble
    a, b = town_xy(x, y)
    square = np.maximum(abs(a), abs(b))
    in_town = 1 - step(TOWN_HALF, TOWN_HALF + 0.9, square)
    beach = 0.42 + 0.16 * noise(x * 0.8 + 9, y * 0.8)
    t = np.clip((d - beach) / 0.34, 0, 1)
    h = np.interp(d, (-1.2, 0, 0.6), (-0.7, 0, 0.10)) + 0.26 * np.sqrt(1 - (1 - t) ** 2)
    h = h + 0.36 * (noise(x * 0.42, y * 0.42, 2) + 0.7) * step(0.8, 2.6, d) * (1 - in_town)

    patches = step(-0.25, 0.55, noise(x * 0.75 + 50, y * 0.75))
    c = blend(np.broadcast_to(np.array(GRASS), (*np.shape(x), 3)), GRASS_PALE, patches)
    c = c * (1 + 0.045 * noise(x * 5, y * 5, 2))[..., None]
    c = blend(c, MOSS, step(0.0, 0.7, blobs(x, y, WOODS, 0.5) + 0.3 * noise(x, y)) * 0.85)
    edge = 0.5 * noise(x * 0.6 + 5, y * 0.6 + 80)
    v = y * SIN
    c = blend(c, (0.91, 0.96, 0.99), step(2.7, 3.5, v + edge) * (1 - step(5.0, 6.4, x + edge)) * step(-6.6, -5.6, x + edge))
    c = blend(c, (0.60, 0.42, 0.40), 1 - step(3.0, 4.1, np.hypot(x - 8.8, y - 3.7 / SIN) + edge))
    dunes = step(7.6, 8.8, x + edge) * (1 - step(-0.1, 0.9, v + edge))
    c = blend(c, (0.98, 0.79, 0.45), dunes)
    waves = np.abs(np.sin(x * 1.5 + y * 0.9 + 1.2 * noise(x * 0.5, y * 0.5, 2)))
    h = h + dunes * step(0.7, 1.6, d) * (0.75 * (1 - waves) ** 1.2 + 0.15)
    for u, pv, r, high, kind in PEAKS:
        q = np.hypot(x - u, y - pv / SIN) / r
        ang = np.arctan2(y - pv / SIN, x - u)
        rib = 0.13 * np.sin(ang * 6 + u * 3 + 1.5 * noise(x, y, 2)) + 0.10 * noise(x * 1.7, y * 1.7, 2)
        s = np.clip(1 - q * (1 + rib * np.clip(q * 2, 0, 1)), 0, 1)
        up = high * s ** 1.15
        if kind == "snow":
            rock = blend(np.broadcast_to(np.array((0.47, 0.54, 0.74)), c.shape), (0.66, 0.72, 0.87), step(-0.3, 0.5, rib * 5))
            rock = blend(rock, SNOW, step(0.42, 0.45, s + rib * 1.3))
        else:
            up = np.where(up > high * 0.70, high * 0.70 - (up - high * 0.70) * 1.6, up)
            rock = blend(np.broadcast_to(np.array((0.50, 0.32, 0.34)), c.shape), (0.70, 0.45, 0.40), step(-0.3, 0.5, rib * 5))
            rock = blend(rock, (1.0, 0.42, 0.14), step(0.735, 0.76, s))
            flow = np.abs(np.sin(ang * 1.5 + 0.9 + 0.8 * noise(x * 1.2, y * 1.2, 2)))
            rock = blend(rock, (1.0, 0.50, 0.16), (1 - step(0.05, 0.11, flow)) * step(0.25, 0.4, s))
        c = blend(c, rock, step(0.02, 0.05, s))
        h = h + up
    # the town's floor: lawn, plaza and streets; then the roads outside
    street = np.minimum(np.minimum(np.where(a > 0, abs(b), 9), np.where(abs(b) < 1.9, abs(a + 0.1), 9)), np.where(a < 0, abs(b), 9))
    cobble = 1 + 0.10 * noise(x * 9, y * 9, 1)
    paved = (1 - step(0.20, 0.25, street)) * (square < TOWN_HALF)
    c = blend(c, GRASS_PALE, in_town)
    c = blend(c, np.array((0.88, 0.80, 0.68)) * cobble[..., None], paved)
    ring = np.hypot(a, b)
    c = blend(c, np.array((0.90, 0.82, 0.70)) * cobble[..., None], 1 - step(1.02, 1.06, np.maximum(abs(a), abs(b))))
    c = blend(c, np.array((0.88, 0.55, 0.42)) * cobble[..., None], 1 - step(0.80, 0.84, ring))
    way = np.minimum(off(x, y, ROADS[0]), off(x, y, ROADS[1])) + 0.05 * noise(x * 2, y * 2, 2)
    wide = 1.5 if world else 1.0
    c = blend(c, ROAD, (1 - step(0.23 * wide, 0.29 * wide, way)) * (square > TOWN_HALF - 0.1))
    for name, inside in lands.items():
        _, low, hill = LANDS[name]
        far = inside > known
        bumps = np.clip(noise(x * 0.38 + 3, y * 0.38, 3) - 0.05, 0, 9) * step(0.8, 2.4, d)
        own = blend(np.broadcast_to(np.array(low), c.shape), hill, step(0.08, 0.30, bumps))
        own = blend(own, SNOW, step(0.75, 0.85, bumps) * (name == "north"))
        c = np.where(far[..., None], own, c)
        h = np.where(far, h + bumps * (1.9 if name == "north" else 1.5), h)
    grassy = step(-0.02, 0.05, d - beach)
    shore = blend(np.broadcast_to(np.array(SAND), c.shape), (0.88, 0.74, 0.52), 1 - step(0.02, 0.16, d))
    return d, h, blend(shore, c, grassy)


def sea(x, y, d):
    """Colour of the water by the distance to the shore."""
    n = noise(x * 0.5 + 20, y * 0.5)
    c = np.stack([np.interp(-d + 0.25 * n, (0.0, 0.5, 1.5, 3.6, 7.0), k) for k in ((0.66, 0.40, 0.20, 0.13, 0.10), (0.95, 0.88, 0.76, 0.62, 0.52), (0.90, 0.86, 0.84, 0.82, 0.78))], -1)
    c = blend(c, (1, 1, 1), 1 - step(0.10, 0.17, -d + 0.05 * noise(x * 3, y * 3, 2)))
    line = 1 - step(0.02, 0.07, np.abs(-d - 0.62 - 0.12 * noise(x * 1.2, y * 1.2, 2)))
    c = blend(c, (0.95, 1, 1), line * step(-0.25, 0.15, noise(x * 0.9 + 4, y * 0.9, 2)) * 0.75)
    net = np.abs(noise(x * 0.9 + 0.3 * noise(x * 2, y * 2, 1), y * 1.5, 2))        # light playing on the water
    return blend(c, (0.75, 0.97, 0.98), (1 - step(0.0, 0.07, net)) * step(-0.1, 0.6, n) * 0.35)


# --- toys ---

class Toy:
    """Coloured parts in one mesh; material 0 is painted, 1 glows."""
    def __init__(self):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("Col")
        self.at = Matrix()

    def _done(self, geom, m, color, glow, low=1.0):
        verts = list({v for f in geom for v in f.verts})
        z0, z1 = min(v.co.z for v in verts), max(v.co.z for v in verts)
        c = lin(color)
        for f in geom:
            f.smooth, f.material_index = True, int(glow)
            for l in f.loops:
                k = low + (1 - low) * (l.vert.co.z - z0) / max(z1 - z0, 1e-6)
                l[self.col] = (*(c * k), 1)
        bmesh.ops.transform(self.bm, matrix=self.at @ m, verts=verts)

    def box(self, at, size, color, turn=0.0, round=0.03, glow=False):
        """`at` is the middle of its foot."""
        r = bmesh.ops.create_cube(self.bm, size=1)
        for v in r["verts"]:
            v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        faces = {f for v in r["verts"] for f in v.link_faces}
        if round:
            edges = list({e for f in faces for e in f.edges})
            mark = set(self.bm.faces) - faces
            bmesh.ops.bevel(self.bm, geom=edges, offset=min(round, min(size) * 0.45), segments=2, profile=0.5, affect="EDGES")
            faces = set(self.bm.faces) - mark
        self._done(faces, Matrix.Translation(V(at) + UP * size[2] / 2) @ Matrix.Rotation(turn, 4, "Z"), color, glow, 0.9)

    def roof(self, at, w, l, h, color, turn=0.0, thick=0.07):
        """Two slabs over a gable: ridge along Y, w across."""
        for s in (-1, 1):
            slope = math.hypot(w / 2, h)
            m = Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation(V((s * w / 4, 0, h / 2))) @ Matrix.Rotation(s * math.atan2(h, w / 2), 4, "Y")
            keep, self.at = self.at, self.at @ m
            self.box((0, 0, 0), (slope + thick, l, thick), color)
            self.at = keep

    def gable(self, at, w, l, h, color, turn=0.0):
        vs = [self.bm.verts.new((x, y, z)) for y in (-l / 2, l / 2) for x, z in ((-w / 2, 0), (w / 2, 0), (0, h))]
        faces = [self.bm.faces.new([vs[i] for i in f]) for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0))]
        self._done(faces, Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z"), color, False)

    def lathe(self, at, rows, color, seg=16, glow=False, m=Matrix()):
        """Rows are (radius, height[, colour])."""
        rings = [[self.bm.verts.new((r * math.cos(i * math.tau / seg), r * math.sin(i * math.tau / seg), z)) for i in range(seg)] if r > 0
                 else [self.bm.verts.new((0, 0, z))] * seg for r, z, *_ in rows]
        parts = {}
        for k in range(len(rows) - 1):
            color = rows[k + 1][2] if len(rows[k + 1]) > 2 else color
            for i in range(seg):
                q = [rings[k][i], rings[k][(i + 1) % seg], rings[k + 1][(i + 1) % seg], rings[k + 1][i]]
                q = list(dict.fromkeys(q))
                if len(q) > 2:
                    parts.setdefault(tuple(color), []).append(self.bm.faces.new(q))
        for c, faces in parts.items():          # colours first, then move all at once
            self._paint(faces, c, glow)
        verts = list({v for ring in rings for v in ring})
        bmesh.ops.transform(self.bm, matrix=self.at @ Matrix.Translation(V(at)) @ m, verts=verts)

    def _paint(self, faces, color, glow):
        c = (*lin(color), 1)
        for f in faces:
            f.smooth, f.material_index = True, int(glow)
            for l in f.loops:
                l[self.col] = c

    def ball(self, at, r, color, detail=2, rough=0.0, low=0.75, glow=False):
        """`r` is a number or three; `rough` dents it."""
        r = V((r, r, r)) if isinstance(r, (int, float)) else V(r)
        s = bmesh.ops.create_icosphere(self.bm, subdivisions=detail, radius=1)
        for v in s["verts"]:
            k = 1 + rough * float(noise(np.array(v.co.x * 1.6 + at[0] * 7), np.array(v.co.y * 1.6 + v.co.z * 2.1 + at[1] * 5), 2))
            v.co = V((v.co.x * r.x, v.co.y * r.y, v.co.z * r.z)) * k
        self._done({f for v in s["verts"] for f in v.link_faces}, Matrix.Translation(V(at)), color, glow, low)

    def tube(self, points, radii, color, seg=8):
        points = [V(p) for p in points]
        rings, side = [], None
        for i, p in enumerate(points):
            t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else t.orthogonal().normalized()
            up = t.cross(side)
            rings.append([self.bm.verts.new(p + (side * math.cos(a) + up * math.sin(a)) * radii[i]) for a in (k * math.tau / seg for k in range(seg))])
        faces = [self.bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])) for a, b in zip(rings, rings[1:]) for i in range(seg)]
        faces += [self.bm.faces.new(rings[0][::-1]), self.bm.faces.new(rings[-1])]
        self._done(faces, Matrix(), color, False)

    def mesh(self, name, sharp=40):
        me = bpy.data.meshes.new(name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        me.set_sharp_from_angle(angle=math.radians(sharp))
        for m in ("paint", "glow"):
            me.materials.append(bpy.data.materials[m])
        return me


def pine(color=PINE):
    t = Toy()
    t.lathe((0, 0, 0), [(0.10, -0.1), (0.075, 0.3), (0, 0.32)], WOOD, 8)
    top = np.array(color)
    for i, (r, z, h) in enumerate(((0.40, 0.20, 0.50), (0.32, 0.47, 0.46), (0.23, 0.74, 0.46))):
        c, dim = tuple(np.clip(top * (1 + 0.22 * i) + 0.03 * i, 0, 1)), tuple(top * (0.58 + 0.10 * i))
        t.lathe((0, 0, z), [(0, 0.03), (r * 0.7, 0, dim), (r, 0.03, dim), (r * 0.96, 0.09, c), (r * 0.5, h * 0.55, c), (r * 0.12, h * 0.97, c), (0, h, c)], c, 12)
    return t.mesh("pine", 70)


def tree(color=LEAF, name="tree"):
    t = Toy()
    t.lathe((0, 0, 0), [(0.11, -0.1), (0.075, 0.25), (0.09, 0.42), (0, 0.45)], WOOD, 8)
    top = np.array(color)
    for x, y, z, r, k in ((0, 0, 0.66, 0.36, 1.0), (0.22, -0.08, 0.55, 0.24, 0.92), (-0.22, -0.05, 0.57, 0.25, 0.96), (0.03, -0.18, 0.52, 0.23, 0.95),
                          (-0.02, 0.2, 0.56, 0.24, 0.9), (0.05, -0.03, 0.90, 0.24, 1.14)):
        t.ball((x, y, z), r, tuple(np.clip(top * k, 0, 1)), 3, 0.10, 0.60)
    return t.mesh(name, 180)


def palm():
    t = Toy()
    stem = [V((0.16 * k * k, 0, 0.9 * k - 0.05)) for k in (i / 5 for i in range(6))]
    t.tube(stem, [0.075, 0.065, 0.058, 0.052, 0.05, 0.05], (0.68, 0.47, 0.30))
    for i in range(7):
        a = i * math.tau / 7
        o = V((math.cos(a), math.sin(a), 0))
        side = V((-o.y, o.x, 0))
        rows = [(0, 0.03, 0.02), (0.18, 0.10, 0.11), (0.36, 0.10, 0.09), (0.50, 0.05, -0.05), (0.60, 0.004, -0.20)]
        vs = [[t.bm.verts.new(stem[-1] + o * r + side * w * s + UP * (z - 0.05 * abs(s))) for s in (-1, 0, 1)] for r, w, z in rows]
        t._paint([t.bm.faces.new((p[j], p[j + 1], q[j + 1], q[j])) for p, q in zip(vs, vs[1:]) for j in (0, 1)], (0.42, 0.76, 0.28) if i % 2 else (0.32, 0.68, 0.27), False)
    for a in (4.2, 5.3):
        t.ball(stem[-1] + V((math.cos(a) * 0.09, math.sin(a) * 0.09, -0.05)), 0.06, WOOD, 2)
    return t.mesh("palm", 60)


def house(wall, roof, w=0.62, l=0.80, h=0.42, name="house"):
    """Its gable looks to -Y."""
    t = Toy()
    t.box((0, 0, -0.05), (w + 0.05, l + 0.05, 0.10), STONE, round=0.02)
    t.box((0, 0, 0), (w, l, h), wall)
    rise = w * 0.62
    t.gable((0, 0, h - 0.01), w, l, rise, wall)
    t.roof((0, 0, h - 0.03), w + 0.20, l + 0.20, rise + 0.10, roof)
    t.box((0, -l / 2, 0), (0.15, 0.04, 0.26), WOOD, round=0.02)
    for x in (-0.20, 0.20):
        t.box((x, -l / 2, 0.16), (0.11, 0.03, 0.13), (1.0, 0.85, 0.45), round=0.01, glow=True)
    t.box((0, -l / 2, h + 0.06), (0.12, 0.03, 0.13), (1.0, 0.85, 0.45), round=0.01, glow=True)
    for x in (-w / 2, w / 2):
        for y in (-0.18, 0.18):
            t.box((x, y, 0.16), (0.03, 0.13, 0.14), (1.0, 0.85, 0.45), round=0.01, glow=True)
        for y in (-l / 2, l / 2):
            t.box((x, y, 0), (0.05, 0.05, h), WOOD, round=0.01)
    t.box((0, -l / 2, h - 0.03), (w, 0.05, 0.05), WOOD, round=0.01)
    t.box((w * 0.27, l * 0.22, h), (0.11, 0.11, rise + 0.12), STONE, round=0.02)
    return t.mesh(name)


def spire(t, at, r, h, wall, roof, cone=1.9, flag=None):
    """A round tower with a cone roof."""
    x, y, z = at
    t.lathe(at, [(r * 1.12, -0.1), (r * 1.08, 0.06), (r, 0.10), (r * 0.96, h * 0.80), (r * 1.18, h * 0.88), (r * 1.18, h), (0, h)], wall, 18)
    t.lathe((x, y, z + h - 0.02), [(0, 0), (r * 1.42, 0), (r * 1.40, 0.04), (r * 0.72, r * cone * 0.50), (r * 0.22, r * cone * 0.93), (0, r * cone * 1.08)], roof, 18)
    top = z + h + r * cone * 1.05
    t.ball((x, y, top), r * 0.16, GOLD, 2, low=1)
    if flag:
        t.box((x, y, top), (0.02, 0.02, 0.24), GOLD, round=0)
        t.box((x + 0.10, y, top + 0.12), (0.19, 0.015, 0.11), flag, round=0)


def wall():
    """The town's wall, its towers and its gate, in the town's axes."""
    t, s, rng = Toy(), TOWN_HALF, random.Random(2)
    high, gap = 0.50, 0.42
    for side in range(4):
        t.at = Matrix.Rotation(side * math.pi / 2, 4, "Z")
        for y0, y1 in (((-s, -gap), (gap, s)) if side == 0 else ((-s, s),)):
            t.box((s, (y0 + y1) / 2, -0.1), (0.22, y1 - y0, high + 0.1), STONE, round=0.02)
            t.box((s, (y0 + y1) / 2, 0.10), (0.26, y1 - y0, 0.05), STONE_DARK, round=0.01)
            for i in range(int((y1 - y0) * 9)):
                k = rng.uniform(0.84, 1.10)
                t.box((s, rng.uniform(y0 + 0.1, y1 - 0.1), rng.choice((0.17, 0.26, 0.35))), (0.235, rng.uniform(0.10, 0.18), 0.075), tuple(min(1, q * k) for q in STONE), round=0.012)
            n = int((y1 - y0) / 0.21)
            for i in range(n):
                t.box((s + 0.05, y0 + (i + 0.5) * (y1 - y0) / n, high - 0.02), (0.11, 0.12, 0.13), (0.84, 0.82, 0.78), round=0.02)
        spire(t, (s, s, 0), 0.31, 0.92, STONE, ROOF_BLUE)
        for y in ((-1.5, 1.5) if side == 0 else (0,)):
            spire(t, (s, y, 0), 0.23, 0.76, STONE, ROOF_BLUE)
    t.at = Matrix()
    for y in (-gap, gap):
        spire(t, (s, y, 0), 0.27, 1.02, (0.84, 0.82, 0.78), ROOF_BLUE, 2.0, RED)
        t.box((s + 0.27, y, 0.42), (0.03, 0.17, 0.38), RED, round=0.01)
    t.box((s, 0, 0.50), (0.30, gap * 2, 0.26), (0.84, 0.82, 0.78), round=0.02)
    for y in (-0.2, 0, 0.2):
        t.box((s, y, 0.74), (0.30, 0.11, 0.10), (0.84, 0.82, 0.78), round=0.02)
    return t.mesh("wall")


def palace():
    """White with blue roofs; it looks to -Y."""
    t = Toy()
    t.box((0, 0, -0.05), (1.75, 1.25, 0.14), STONE)
    t.box((0, 0, 0), (1.5, 0.95, 0.62), WHITE)
    t.gable((0, 0, 0.61), 0.95, 1.5, 0.5, WHITE, math.pi / 2)
    t.roof((0, 0, 0.58), 1.10, 1.56, 0.60, ROOF_BLUE, math.pi / 2)
    t.box((0, -0.45, 0), (0.62, 0.45, 0.66), WHITE)
    t.gable((0, -0.45, 0.65), 0.62, 0.45, 0.34, WHITE)
    t.roof((0, -0.44, 0.62), 0.80, 0.56, 0.44, ROOF_BLUE)
    t.box((0, -0.80, -0.03), (0.44, 0.34, 0.10), RED)
    t.box((0, -0.68, 0), (0.24, 0.04, 0.38), WOOD)
    t.ball((0, -0.68, 0.72), (0.09, 0.03, 0.09), GOLD, 2, low=1)
    t.box((0, 0.05, 0.6), (0.52, 0.52, 0.92), WHITE)
    t.box((0, 0.05, 1.46), (0.60, 0.60, 0.07), GOLD, round=0.02)
    t.lathe((0, 0.05, 1.50), [(0, 0), (0.46, 0), (0.44, 0.04), (0.20, 0.42), (0.05, 0.80), (0, 0.84)], ROOF_BLUE, 4, m=Matrix.Rotation(math.pi / 4, 4, "Z"))
    t.box((0, 0.05, 2.3), (0.025, 0.025, 0.30), GOLD, round=0)
    t.box((0.13, 0.05, 2.45), (0.24, 0.02, 0.14), RED, round=0)
    t.ball((0, -0.22, 1.18), (0.12, 0.03, 0.12), (1.0, 0.88, 0.5), 2, low=1, glow=True)
    for x in (-0.80, 0.80):
        for y in (-0.52, 0.52):
            spire(t, (x, y, 0), 0.21, 1.10, WHITE, ROOF_BLUE, 2.5, RED if y > 0 else None)
    for x in (-0.55, 0.55):
        t.box((x, -0.48, 0.18), (0.13, 0.03, 0.26), (1.0, 0.85, 0.45), round=0.01, glow=True)
    return t.mesh("palace")


def church():
    """The tower with its door looks to -Y."""
    t = Toy()
    pale = (0.88, 0.86, 0.83)
    t.box((0, 0.35, 0), (0.70, 1.20, 0.62), pale)
    t.gable((0, 0.35, 0.61), 0.70, 1.20, 0.48, pale)
    t.roof((0, 0.35, 0.58), 0.88, 1.28, 0.60, ROOF_SLATE)
    t.box((0, -0.38, 0), (0.44, 0.44, 1.25), pale)
    t.box((0, -0.38, 1.20), (0.52, 0.52, 0.07), STONE)
    t.lathe((0, -0.38, 1.25), [(0, 0), (0.38, 0), (0.36, 0.04), (0.16, 0.45), (0.04, 0.90), (0, 0.95)], ROOF_SLATE, 4, m=Matrix.Rotation(math.pi / 4, 4, "Z"))
    t.box((0, -0.38, 2.16), (0.03, 0.03, 0.26), GOLD, round=0)
    t.box((0, -0.38, 2.29), (0.14, 0.03, 0.03), GOLD, round=0)
    t.box((0, -0.60, 0), (0.18, 0.04, 0.32), WOOD)
    t.ball((0, -0.60, 0.56), (0.10, 0.03, 0.10), (0.55, 0.85, 1.0), 2, low=1, glow=True)
    t.box((0, -0.60, 0.88), (0.13, 0.03, 0.22), DARK)
    for x in (-0.35, 0.35):
        t.box((x * 0.63, -0.38, 0.88), (0.03, 0.13, 0.22), DARK)
        for i, c in enumerate(((0.60, 0.95, 0.80), (1.0, 0.86, 0.45), (1.0, 0.60, 0.62))):
            t.box((x, 0.05 + i * 0.32, 0.18), (0.04, 0.13, 0.32), c, round=0.02, glow=True)
    return t.mesh("church")


def fountain():
    t = Toy()
    water = (0.35, 0.80, 0.95)
    t.lathe((0, 0, 0), [(0.44, -0.05), (0.44, 0.16), (0.36, 0.17), (0.35, 0.11), (0, 0.12, water)], WHITE, 20)
    t.lathe((0, 0, 0.1), [(0.07, 0), (0.06, 0.2), (0.22, 0.27), (0.21, 0.31), (0, 0.32, water)], WHITE, 16)
    t.lathe((0, 0, 0.4), [(0.05, 0), (0.04, 0.12), (0.12, 0.17), (0, 0.24, water)], WHITE, 12)
    return t.mesh("fountain")


def stall(color):
    t = Toy()
    for i in range(4):
        t.box((-0.12 + i * 0.08, 0, 0.24), (0.08, 0.26, 0.05), color if i % 2 else WHITE, round=0.01)
    t.box((0, 0, 0), (0.28, 0.16, 0.12), WOOD_PALE, round=0.02)
    for x in (-0.13, 0.13):
        t.box((x, -0.1, 0), (0.02, 0.02, 0.26), WOOD, round=0)
    return t.mesh("stall")


def lighthouse():
    t = Toy()
    t.lathe((0, 0, 0), [(0.46, -0.15), (0.44, 0.10), (0.34, 0.16), (0, 0.16)], STONE, 18)
    r = lambda z: 0.29 - 0.10 * z / 1.35
    rows = [(r(0), 0)]
    for i in range(5):
        a, b, c = i * 0.27, (i + 1) * 0.27, RED if i % 2 == 0 else WHITE
        rows += [(r(a), a, c), (r(b), b, c)]
    t.lathe((0, 0, 0.14), rows, RED, 20)
    t.lathe((0, 0, 1.48), [(0.19, 0), (0.29, 0.03), (0.29, 0.09), (0.15, 0.09)], WHITE, 20)
    t.lathe((0, 0, 1.56), [(0.14, 0), (0.15, 0.24), (0, 0.24)], (1.0, 0.90, 0.50), 14, True)
    t.lathe((0, 0, 1.79), [(0, 0), (0.22, 0), (0.17, 0.12), (0.05, 0.22), (0.03, 0.30), (0, 0.32)], RED, 18)
    t.box((0, -0.29, 0.14), (0.15, 0.08, 0.27), (0.25, 0.60, 0.66), round=0.03)
    return t.mesh("lighthouse", 50)


def kraken():
    """Head and arms of the red kraken out of the water."""
    t = Toy()
    t.ball((0, 0.05, 0.52), (0.46, 0.42, 0.62), RED, 4, 0.05, 0.75)
    t.ball((0, -0.02, 0.10), (0.56, 0.52, 0.34), (0.80, 0.20, 0.32), 3)
    for s in (-1, 1):
        t.ball((s * 0.20, -0.32, 0.50), 0.135, (1.0, 0.90, 0.45), 3, low=1)
        t.ball((s * 0.18, -0.43, 0.48), 0.065, DARK, 2)
        t.tube([(s * 0.07, -0.44, 0.57), (s * 0.20, -0.42, 0.65), (s * 0.34, -0.32, 0.74)], [0.035, 0.05, 0.03], (0.70, 0.12, 0.20))
    for i in range(7):
        a = -math.pi / 2 + (i + 0.5) * math.tau / 7
        o, side = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        turn = 1 if o.x > 0 else -1
        pts, rad = [], []
        for k in range(20):
            f = k / 19
            if f < 0.62:            # out over the water, then up
                g = f / 0.62
                p = o * (0.35 + 0.75 * math.sin(g * 1.5)) + UP * (0.10 - 0.55 * math.sin(g * math.pi * 0.75) + 1.35 * g ** 2.2)
                last = p
            else:                   # the tip curls
                g = (f - 0.62) / 0.38 * 4.6
                rr = 0.20 * (1 - 0.10 * g)
                p = last + o * (rr * (1 - math.cos(g))) + UP * rr * math.sin(g)
            pts.append(p); rad.append(0.155 * (1 - f) ** 0.75 + 0.025)
        t.tube(pts, rad, RED if i % 2 else (0.85, 0.22, 0.36), 10)
        for k in range(6, 18, 2):
            back = (o * -1 if k < 12 else o * 1)
            t.ball(pts[k] + (o * -0.8 + UP * 0.2).normalized() * rad[k] * 0.8, rad[k] * 0.48, (1.0, 0.78, 0.76), 2, low=1)
    return t.mesh("kraken", 60)


def cave():
    """A hill of boulders, its mouth to -Y, and crystals."""
    t, rng = Toy(), random.Random(4)
    cold, warm = np.array((0.60, 0.58, 0.66)), np.array((0.80, 0.74, 0.72))
    for x, y, z, rx, rz, k in ((0, 0.55, 0.5, 1.25, 1.35, 0.5), (-1.05, 0.45, 0.25, 0.80, 0.85, 0.2), (1.10, 0.50, 0.3, 0.85, 1.0, 0.8), (0.45, 1.0, 1.0, 0.8, 1.05, 0.9),
                               (-0.55, 0.9, 0.8, 0.75, 0.9, 0.6), (-1.55, 0.15, 0.05, 0.45, 0.45, 0.7), (1.70, 0.15, 0.05, 0.5, 0.55, 0.3), (0.05, 0.25, 1.2, 0.62, 0.42, 1.0)):
        t.ball((x, y, z), (rx, rx * 0.85, rz), tuple(cold + (warm - cold) * k), 4, 0.22, 0.70)
    for x, y, z, r in ((0.45, 0.85, 2.02, 0.42), (-0.60, 0.75, 1.62, 0.36), (1.15, 0.45, 1.24, 0.38), (-1.1, 0.35, 1.04, 0.32)):       # moss on the tops
        t.ball((x, y, z), (r, r * 0.85, r * 0.30), GRASS, 3, 0.2, 0.8)
    t.ball((0, -0.50, 0.36), (0.60, 0.30, 0.74), (0.05, 0.08, 0.20), 3, low=1)
    for i in range(9):          # the arch
        a = math.pi * i / 8
        t.ball((math.cos(a) * 0.74, -0.62, 0.12 + math.sin(a) * 0.98), rng.uniform(0.19, 0.25), tuple(cold + (warm - cold) * rng.random()), 3, 0.2)
    for x, y, z, h, r, lean in ((-0.30, -0.66, 0.0, 0.50, 0.085, -0.25), (0.05, -0.70, 0.0, 0.34, 0.07, 0.1), (0.24, -0.64, 0.0, 0.56, 0.09, 0.3),
                                (-1.10, -0.50, 0.0, 0.85, 0.15, -0.35), (-0.88, -0.62, 0.0, 0.50, 0.11, 0.15), (1.12, -0.50, 0.0, 1.0, 0.17, 0.30), (0.88, -0.66, 0.0, 0.55, 0.11, -0.2), (1.42, -0.52, 0.0, 0.55, 0.11, 0.7),
                                (-0.2, 0.35, 1.5, 0.80, 0.14, -0.3), (0.02, 0.22, 1.5, 0.58, 0.11, 0.25), (1.35, 0.3, 1.0, 0.70, 0.13, 0.5), (-1.45, 0.2, 0.4, 0.65, 0.12, -0.5)):
        h, r = h * 1.3, r * 1.3
        t.lathe((x, y, z), [(r * 0.7, -0.05), (r, h * 0.25), (r * 0.95, h * 0.75, (0.35, 0.86, 1.0)), (0, h, (0.75, 0.97, 1.0))], (0.16, 0.58, 0.98), 6, True, Matrix.Rotation(lean, 4, "Y"))
    return t.mesh("cave", 32)


def flowers(color):
    t = Toy()
    for i in range(7):
        a, q = i * 2.4, 0.09 * math.sqrt(i)
        t.ball((math.cos(a) * q, math.sin(a) * q, 0.05), 0.05, color, 1, low=0.9)
    return t.mesh("flowers")


def stones():
    t = Toy()
    for x, y, q in ((0, 0, 0.17), (0.20, -0.06, 0.11), (-0.16, -0.10, 0.09)):
        t.ball((x, y, q * 0.4), (q, q * 0.9, q * 0.8), (0.80, 0.79, 0.80), 3, 0.25, 0.65)
    return t.mesh("stones")


def boardwalk(a, b):
    """Planks and posts between two ground points, a little arched."""
    t = Toy()
    a, b = V((*a, 0)), V((*b, 0))
    n = max(4, int((b - a).length / 0.13))
    turn = math.atan2(b.y - a.y, b.x - a.x)
    side = V((-math.sin(turn), math.cos(turn), 0))
    for i in range(n):
        f = (i + 0.5) / n
        p = a.lerp(b, f) + UP * (0.16 + 0.14 * math.sin(f * math.pi))
        t.box(p, (0.105, 0.40, 0.05), WOOD_PALE if i % 2 else (0.80, 0.58, 0.35), turn, 0.012)
        if i % 3 == 1:
            for s in (-1, 1):
                t.box(p + side * s * 0.20 - UP * 0.35, (0.06, 0.06, 0.58), WOOD, turn, 0.015)
    return t.mesh("boardwalk")


def boat():
    t = Toy()
    t.ball((0, 0, 0.06), (0.42, 0.17, 0.17), (0.78, 0.50, 0.30), 3)
    t.box((0, 0, 0.1), (0.035, 0.035, 0.85), WOOD, round=0)
    for tip, foot, low, high, c in ((0.03, 0.46, 0.24, 0.98, WHITE), (-0.03, -0.34, 0.26, 0.80, RED)):
        vs = [t.bm.verts.new((x, y, z)) for x, y, z in ((tip, 0, low), (foot, -0.10, low), (tip, 0, high))]
        t._paint([t.bm.faces.new(vs)], c, False)
    return t.mesh("boat", 60)


def cloud(seed):
    """Puffs melted into one, flat below; about 3 wide."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for i in range(46):         # a few big puffs, many small ones on them
        big = i < 16
        x = (-1.35 + 2.7 * (i % 16) / 15) * (1 if big else 0.82)
        r = (0.56 - 0.22 * abs(x)) * (rng.uniform(0.8, 1.1) if big else rng.uniform(0.38, 0.62))
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=Matrix.Translation(V((x, rng.uniform(-0.32, 0.32) * (1 if big else 1.4), r * rng.uniform(0.35, 0.75) + (0 if big else (0.50 - 0.34 * abs(x)) * rng.random())))))
    for v in bm.verts:
        v.co.z = max(v.co.z, -0.05 + v.co.z * 0.25)
    me = bpy.data.meshes.new("cloud")
    bm.to_mesh(me)
    o = bpy.data.objects.new("cloud", me)
    bpy.context.collection.objects.link(o)
    m = o.modifiers.new("melt", "REMESH"); m.mode, m.voxel_size = "VOXEL", 0.045
    m = o.modifiers.new("soft", "SMOOTH"); m.factor, m.iterations = 0.6, 16
    done = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    done.shade_smooth()
    done.materials.clear()
    done.materials.append(bpy.data.materials["cloud"])
    return done


# --- scene ---

def material(name, glow=0.0, vary=0.0, rough=0.6, spec=0.25, bump=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links.new
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rough, spec
    c = n.new("ShaderNodeAttribute"); c.attribute_name = "Col"
    out = c.outputs["Color"]
    if vary:
        info, hsv, a, b = n.new("ShaderNodeObjectInfo"), n.new("ShaderNodeHueSaturation"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMapRange")
        for q, lo, hi, to in ((a, 0.5 - vary * 0.10, 0.5 + vary * 0.10, "Hue"), (b, 1 - vary, 1 + vary, "Value")):
            q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = lo, hi
            link(info.outputs["Random"], q.inputs["Value"]); link(q.outputs["Result"], hsv.inputs[to])
        link(out, hsv.inputs["Color"]); out = hsv.outputs["Color"]
    link(out, p.inputs["Base Color"])
    if glow:
        link(out, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    if bump:
        t, b = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
        t.inputs["Scale"].default_value, b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 7.0, bump, 0.05
        g = n.new("ShaderNodeNewGeometry"); link(g.outputs["Position"], t.inputs["Vector"])
        link(t.outputs["Fac"], b.inputs["Height"]); link(b.outputs["Normal"], p.inputs["Normal"])
    return m


def cloud_material():
    """White, and melting away at its rim."""
    m = bpy.data.materials.new("cloud")
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links.new
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.80, 0.85, 0.93, 1)
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 1, 0
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.70, 0.84, 1, 1), 0.12
    w, r = n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMapRange")
    w.inputs["Blend"].default_value = 0.5
    r.interpolation_type = "SMOOTHSTEP"
    for k, v in (("From Min", 0.40), ("From Max", 0.95), ("To Min", 1.0), ("To Max", 0.0)):
        r.inputs[k].default_value = v
    link(w.outputs["Facing"], r.inputs["Value"]); link(r.outputs["Result"], p.inputs["Alpha"])
    return m


def mist(name, points, alpha):
    """A soft white veil: a sheet with its own transparency, without a shadow."""
    sheet(name, points, np.repeat(alpha[..., None], 3, -1), alpha > 0.004, "land")
    o = bpy.data.objects[name]
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    if "mist" not in bpy.data.materials:
        m = bpy.data.materials.new("mist")
        m.use_nodes = True
        n, link = m.node_tree.nodes, m.node_tree.links.new
        a, e, t, x = n.new("ShaderNodeAttribute"), n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
        a.attribute_name, e.inputs["Color"].default_value = "Col", (0.92, 0.96, 1, 1)
        link(a.outputs["Fac"], x.inputs[0]); link(t.outputs[0], x.inputs[1]); link(e.outputs[0], x.inputs[2])
        link(x.outputs[0], n["Material Output"].inputs["Surface"])
    o.data.materials[0] = bpy.data.materials["mist"]


def wisps(u, v):
    """0..1, streaky like high cloud."""
    return step(-0.45, 0.75, noise(u * 0.32 + 0.5 * noise(u * 0.5, v * 0.5, 2), v * 0.55, 4))


def start(small):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        s.cycles.device = "GPU"
    except (KeyError, TypeError):
        pass                    # no Metal here: the processor does it
    s.cycles.samples = 24 if small else 48
    s.cycles.use_denoising, s.cycles.max_bounces, s.cycles.transparent_max_bounces = True, 4, 12
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 2560, 1440, 50 if small else 100
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 90
    s.world = bpy.data.worlds.new("sky")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.75, 1.0, 1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.62
    material("paint", vary=0.0), material("glow", glow=0.9, rough=0.25), material("leaves", vary=0.13, rough=0.7)
    material("land", rough=0.9, spec=0.1, bump=0.25), material("water", rough=0.22, spec=0.35, bump=0.12)
    cloud_material()
    return s


def sun(direction, strength, angle=6):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.angle, l.color = strength, math.radians(angle), (1.0, 0.93, 0.80)
    o = bpy.data.objects.new("sun", l)
    o.rotation_euler = V(direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


def camera(at, look, scale):
    c = bpy.data.cameras.new("camera")
    c.type, c.ortho_scale, c.clip_end = "ORTHO", scale, 500
    o = bpy.data.objects.new("camera", c)
    o.location = at
    o.rotation_euler = (V(look) - V(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o


def sheet(name, points, colors, keep, mat):
    """A grid (rows, columns, 3) as one smooth mesh; faces with no corner in `keep` are left out."""
    rows, cols = keep.shape
    i = np.arange(rows * cols).reshape(rows, cols)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    q = q[keep.reshape(-1)[q].any(1)]
    used, q = np.unique(q, return_inverse=True)
    q = q.reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(used)); me.vertices.foreach_set("co", points.reshape(-1, 3)[used].astype(np.float32).ravel())
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    c = np.ones((len(used), 4), np.float32)
    c[:, :3] = lin(np.clip(colors.reshape(-1, 3)[used], 0, 1))
    me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
    me.shade_smooth()
    me.materials.append(bpy.data.materials[mat])
    bpy.context.collection.objects.link(bpy.data.objects.new(name, me))


def put(me, matrix):
    o = bpy.data.objects.new(me.name, me)
    o.matrix_world = matrix
    bpy.context.collection.objects.link(o)


def stand(x, y, z=0.0, size=1.0, turn=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4)


def leafy(me):
    me.materials[0] = bpy.data.materials["leaves"]
    return me


def scatter(rng, box, gap, ok, tries):
    """Points at least `gap` apart in the box where ok(x, y) allows them."""
    p = np.array([(rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3])) for _ in range(tries)])
    out = []
    for x, y in p[ok(p[:, 0], p[:, 1])]:
        if all((x - a) ** 2 + (y - b) ** 2 > gap * gap for a, b in out):
            out.append((x, y))
    return out


def plant(place, far=1.0):
    """Everything that stands on the known land; place(mesh, x, y, size, turn) sets it down. `far` makes it bigger and rarer."""
    rng = random.Random(11)
    pines = [leafy(pine()), leafy(pine((0.16, 0.50, 0.30))), leafy(pine((0.11, 0.41, 0.34)))]
    dark = [leafy(tree((0.18, 0.50, 0.24), "dark")), leafy(tree((0.23, 0.57, 0.25), "dark2"))]
    light = [leafy(tree((0.38, 0.72, 0.26), "light")), leafy(tree((0.50, 0.79, 0.30), "light2"))]
    pink, palms = leafy(tree(PINK, "pink")), leafy(palm())
    clear = lambda x, y, r: np.minimum(off(x, y, ROADS[0]), off(x, y, ROADS[1])) > r

    def behind(x, y, r):        # trees in front of a road would hide it
        return clear(x, y, r) & clear(x, y + 0.30 * far, r) & clear(x, y + 0.60 * far, r) & clear(x, y + 0.95 * far, r * 0.7)

    def away(x, y, half):
        a, b = town_xy(x, y)
        return np.maximum(abs(a), abs(b)) > half
    cave_free = lambda x, y: (np.hypot(x - CAVES[0], (y - CAVES[1] / SIN) * 0.8) > 2.35)
    woods = lambda x, y: (blobs(x, y, WOODS, 0.5) + 0.25 * noise(x, y) > 0.25) & behind(x, y, 0.36) & away(x, y, TOWN_HALF + 0.75) & cave_free(x, y) & (ground(x, y)[0] > 0.9)
    for x, y in scatter(rng, (-6, 7, -6, 5), 0.52 * far, woods, 5000):
        place(rng.choice(pines if rng.random() < 0.62 else dark), x, y, rng.uniform(0.95, 1.35) * far, rng.uniform(0, 6))
    seen = lambda x, y: (blobs(x, y, WOODS, 0.5) < -0.2) & behind(x, y, 0.4) & away(x, y, TOWN_HALF + 0.55) & cave_free(x, y) & (ground(x, y)[0] > 1.0) & (y * SIN < 3.2) & (y * SIN > -4.9) & (x < 7.5) & (np.hypot(x - 8.8, y - 3.7 / SIN) > 4.4)
    for x, y in scatter(rng, (-13, 8, -7, 4.5), 0.95 * far, seen, 1400):
        south = y * SIN < -3.4
        place(palms if south and rng.random() < 0.6 else rng.choice(light + [pink] if rng.random() < 0.8 else pines), x, y, rng.uniform(0.75, 1.05) * far, rng.uniform(0, 6))
    small = [flowers(WHITE), flowers((1.0, 0.55, 0.70)), flowers((1.0, 0.86, 0.35)), flowers((0.62, 0.60, 1.0)), stones()]
    for x, y in scatter(rng, (-13, 8, -7, 4.5), 0.6 * far, seen, 500):
        place(rng.choice(small), x, y, rng.uniform(0.8, 1.2) * far, rng.uniform(0, 6))
    for (u, v, r), spots in zip(ISLES, (((-0.40, 0.25), (0.35, 0.30), (0.05, 0.5)), ((-0.35, 0.15), (0.30, 0.32)), ((0.42, 0.15), (-0.30, 0.38)), ((-0.42, 0.05),))):
        for i, (a, b) in enumerate(spots):
            place(palms if i != 1 else light[0], u + a, v / SIN + b, 0.85, a * 9)
    place(lighthouse(), ISLES[3][0] + 0.22, ISLES[3][1] / SIN + 0.12, 1.15 * far ** 0.5, 0)
    place(house(CREAM, (0.30, 0.62, 0.86), name="hut"), 1.7, -4.35 / SIN, 0.85 * far ** 0.5, 0.5)
    place(cave(), CAVES[0], CAVES[1] / SIN, 1.0, 0)
    # the town
    q = -math.pi / 4
    place(wall(), *town_at(0, 0), 1.0, q)
    place(palace(), *town_at(-1.55, 1.05), 1.0, q + math.pi / 2)
    place(church(), *town_at(0.72, 1.68), 0.80, q)
    place(fountain(), *town_at(0, 0), 1.0, 0)
    roofs = [ROOF_RED, (0.96, 0.52, 0.27), (0.80, 0.27, 0.27)]
    homes = [house(w, r, w=0.62 + 0.05 * i, name=f"house{i}") for i, (w, r) in enumerate(zip((CREAM, WHITE, (1.0, 0.86, 0.72)), roofs))]
    for i, (a, b, turn) in enumerate(((-1.95, -0.75, 1), (-1.90, -1.90, 1), (-0.75, -1.45, 1), (0.62, -2.05, 1), (0.62, -1.10, 1), (1.75, -1.95, 1), (1.75, -0.95, 1), (1.95, 1.05, 0), (1.95, 2.05, 0))):
        place(homes[i % 3], *town_at(a, b), 0.86, q + turn * math.pi / 2)
    for i, c in enumerate((RED, (0.30, 0.60, 0.92), (0.99, 0.76, 0.30), (0.45, 0.76, 0.42))):
        a = math.pi / 4 + i * math.pi / 2
        place(stall(c), *town_at(math.cos(a) * 1.02, math.sin(a) * 1.02), 1.0, q)
    for i, (a, b) in enumerate(((-0.45, 2.3), (-2.3, 2.3), (-2.35, -0.15), (-1.3, -2.35), (-0.15, -2.3), (1.2, -2.4), (2.35, -0.55), (2.3, -2.4), (1.35, 0.55), (2.35, 0.55), (1.3, 2.35), (-0.5, 1.2), (-1.3, -0.6), (1.2, -0.5))):
        place([light[0], pink, pines[1]][i % 3], *town_at(a, b), 0.52, i)


def continent(small, out):
    s = start(small)
    fine = 0.055 if small else 0.028
    x, y = np.meshgrid(np.arange(-17.5, 17.5, fine), np.arange(-15, 15, fine))
    d, h, c = ground(x, y)
    sheet("land", np.stack([x, y, h], -1), c, d > -0.4, "land")
    k = np.hypot(x - KRAKEN[0], y - KRAKEN[1] / SIN)
    w = blend(sea(x, y, d), (0.93, 1, 1), (1 - step(0.05, 0.12, abs(k - 1.35 + 0.1 * noise(x * 2, y * 2, 2)))) * 0.7)
    sheet("sea", np.stack([x, y, np.zeros_like(x)], -1), w, d < 0.4, "water")

    def place(me, px, py, size, turn):
        put(me, stand(px, py, float(ground(np.array([px]), np.array([py]))[1][0]) - 0.02, size, turn))
    plant(place)
    walks(lambda me: put(me, Matrix()))
    put(kraken(), stand(KRAKEN[0], KRAKEN[1] / SIN, -0.05, 1.05))
    for u, v, turn in ((-13.6, -5.4, 0.3), (9.6, -7.4, -0.4)):
        put(boat(), stand(u, v / SIN, 0, 1.25, turn))
    rng = random.Random(3)
    clouds = [cloud(i) for i in range(5)]
    a, b = np.meshgrid(np.arange(-16, 16, 0.08), np.arange(-9, 9, 0.08))
    veil = blobs(a, b / SIN, UNKNOWN, 0.8)
    for i, z in enumerate((5.5, 7.5)):          # laid square to the look of the camera
        mist(f"mist{i}", np.stack([a, b * SIN - z * COS, b * COS + z * SIN], -1), step(-1.2, 1.4, veil) * wisps(a + 9 * i, b) * 0.70)
    # u, v in the picture, size, height
    for i, (u, v, size, z) in enumerate(CLOUDS):
        put(clouds[i % 5], stand(u, (v - z * COS) / SIN, z, size, rng.uniform(-0.25, 0.25)))
    sun((0.62, 0.40, -0.72), 2.75)
    camera((0, -60 * COS, 60 * SIN), (0, 0, 0), WIDE)
    pixel = lambda u, v: (round((u / WIDE + 0.5) * 2560), round((0.5 - v / HIGH) * 1440))
    for name, (u, v) in (("Ravenfall", TOWN), ("Blackwood", (0.4, -0.3)), ("Crystal Caves", (CAVES[0], CAVES[1] - 0.25)), ("Greenwater Coast", (0.8, -4.9))):
        print("PLACE continent", name, pixel(u, v + COS * float(ground(np.array([u]), np.array([v / SIN]))[1][0])))
    render(s, out, "continent")


UNKNOWN = [(-3.6, 6.2, 1.6), (-0.6, 6.0, 2.4), (3.0, 5.4, 2.4), (7.4, 5.4, 2.2), (11.2, 4.4, 2.2), (10.8, 1.2, 2.3), (11.0, -2.8, 1.9)]
CLOUDS = [(-5.6, 5.9, 1.15, 2.6), (8.6, 4.6, 1.05, 3.4), (-0.9, 5.4, 0.9, 3.4), (11.3, -1.2, 1.0, 2.0), (13.0, 5.3, 1.0, 2.6), (3.2, 6.2, 1.0, 3.2), (-2.6, 4.1, 1.1, 2.6), (0.6, 6.9, 1.3, 3.4), (2.0, 3.7, 1.25, 2.6), (4.6, 5.0, 1.3, 2.8), (6.4, 7.0, 1.25, 3.0),
          (7.1, 2.5, 1.25, 2.4), (10.4, 6.4, 1.2, 3.0), (11.8, 3.3, 1.5, 2.6), (9.4, 0.7, 1.35, 2.2), (12.6, 0.2, 1.3, 2.2), (9.9, -2.4, 1.0, 1.8), (12.5, -3.2, 1.1, 1.8),
          (-13.9, 6.9, 0.9, 2.0), (14.3, -6.9, 0.9, 2.0)]


def walks(place):
    ends = [((-1.25, -4.55), 0)] + [(i, i + 1) for i in range(3)]
    for a, b in ends:
        p = [np.array((ISLES[q][0], ISLES[q][1] / SIN)) if isinstance(q, int) else np.array((q[0], q[1] / SIN)) for q in (a, b)]
        e = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
        place(boardwalk(p[0] + e * (0.62 if isinstance(a, int) else 0), p[1] - e * 0.62))


# --- the planet ---

def globe(u, v, h=0.0):
    """A point of the picture on the planet; heights lean to the top of the picture as on the continent's own map."""
    a = np.hypot(u, v) / GLOBE
    k = np.where(a > 1e-6, np.sin(a) / np.maximum(a, 1e-6), 1.0) / GLOBE
    n = np.stack([u * k, v * k, np.cos(a)], -1)
    return n * GLOBE + np.asarray(h)[..., None] * (n * SIN + np.array((0, COS, 0)))


def bent(me, m):
    """A copy of a mesh that stands on the continent's flat ground by `m`, laid on the planet."""
    me = me.copy()
    me.transform(m)
    p = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", p)
    x, y, z = p.reshape(-1, 3).T
    me.vertices.foreach_set("co", globe(x, y * SIN, z).astype(np.float32).ravel())
    me.update()
    return me


def world(small, out):
    s = start(small)
    rim = 1.85 * GLOBE
    fine = 0.16 if small else 0.08
    u, v = np.meshgrid(np.arange(-rim, rim, fine), np.arange(-rim, rim, fine))
    inside = np.hypot(u, v) < rim
    y = v / SIN
    d, h, c = ground(u, y, True)
    sheet("land", globe(u, v, h * 1.15), c, (d > -0.4) & inside, "land")
    sheet("sea", globe(u, v), sea(u, y, d), (d < 0.4) & inside, "water")

    def frame(pu, pv, ph):
        at = V(globe(np.array(pu), np.array(pv), np.array(ph)))
        n = V(globe(np.array(pu), np.array(pv))).normalized()
        up = (n * SIN + V((0, COS, 0))).normalized()
        right = (V((1, 0, 0)) - up * up.x).normalized()
        return Matrix.Translation(at) @ Matrix((right, up.cross(right), up)).transposed().to_4x4()

    def place(me, px, py, size, turn):
        z = float(ground(np.array([px]), np.array([py]), True)[1][0]) * 1.15 - 0.02
        if me.name.startswith(("wall", "cave", "palace", "church", "house")):       # wide things follow the bend of the ground
            put(bent(me, stand(px, py, z, size, turn) @ Matrix.Diagonal((1, 1, 1.3, 1))), Matrix())
        else:
            put(me, frame(px, py * SIN, z) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4))
    plant(place, 1.45)
    for i, j in zip(ISLES, ISLES[1:]):          # the walks, bent along with the sea
        put(bent(boardwalk((i[0], i[1] / SIN), (j[0], j[1] / SIN)), Matrix()), Matrix())
    put(kraken(), frame(KRAKEN[0] - 0.4, KRAKEN[1], 0.25) @ Matrix.Rotation(0.5, 4, "X") @ Matrix.Scale(1.35, 4))
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.50
    w = bpy.data.materials["water"].node_tree.nodes["Principled BSDF"]
    w.inputs["Specular IOR Level"].default_value, w.inputs["Roughness"].default_value = 0.12, 0.45
    rng = random.Random(9)
    kinds = {"north": [leafy(pine((0.62, 0.82, 0.86)))], "west": [leafy(palm())], "south": [leafy(tree((0.16, 0.52, 0.27))), leafy(palm())], "east": [leafy(tree(PINK)), leafy(tree((0.80, 0.56, 0.95)))]}
    for name, (circles, *_) in LANDS.items():
        box = [f(q) for q in ([c[0] for c in circles], [c[1] / SIN for c in circles]) for f in (lambda q: min(q) - 5, lambda q: max(q) + 5)]
        for px, py in scatter(rng, box, 1.5 if name != "west" else 2.6, lambda x, y: ground(x, y, True)[0] > 1.0, 500):
            if math.hypot(px, py * SIN) < GLOBE * 1.45 and blobs(px, py, circles) > 0:
                place(rng.choice(kinds[name]), px, py, rng.uniform(1.4, 2.0), rng.uniform(0, 6))
    a, b = np.meshgrid(np.arange(-GLOBE, GLOBE, 0.12), np.arange(-GLOBE, GLOBE, 0.12))
    q = np.hypot(a, b)
    t = np.arcsin(np.clip(q / GLOBE, 0, 1)) * GLOBE / np.maximum(q, 1e-6)          # picture on the disc -> u, v
    lands = np.maximum(blobs(a * t, b * t / SIN, UNKNOWN, 0.8), np.maximum.reduce([blobs(a * t, b * t / SIN, l[0], 1.2) - 0.8 for l in LANDS.values()]))
    mist("mist", np.stack([a, b, np.full_like(a, GLOBE * 1.5)], -1), step(-1.0, 1.5, lands) * wisps(a * t, b * t) * 0.6 * (1 - step(0.93, 0.99, q / GLOBE)))
    clouds = [cloud(i) for i in range(5)]
    rng = random.Random(5)
    for i, (cu, cv, size, z) in enumerate([(a, b - z * COS, q * 1.05, z) for a, b, q, z in CLOUDS[:-2]] + FAR_CLOUDS):
        put(clouds[i % 5], frame(cu, cv, z) @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, "Z") @ Matrix.Scale(size, 4))
    sky_card()
    sun((0.55, -0.62, -0.70), 3.4)
    high = 2 * GLOBE * 1.14
    camera((0, 0, 200), (0, 0, 0), high * 16 / 9)
    for name, (pu, pv) in {"continent": (0.2, 1.6), **{k: (sum(b[0] for b in q[0]) / len(q[0]), sum(b[1] for b in q[0]) / len(q[0])) for k, q in LANDS.items()}}.items():
        p = globe(np.array(float(pu)), np.array(float(pv)))
        print("PLACE world", name, (round(1280 + p[0] / high * 1440), round(720 - p[1] / high * 1440)))
    render(s, out, "world")


FAR_CLOUDS = [(-4, 15, 1.9, 1.5), (3.5, 16.5, 2.1, 1.5), (9, 14.5, 1.6, 1.5), (-20, 5.5, 1.7, 1.5), (-20, -1.0, 1.8, 1.5),
              (-9.5, -15.5, 1.9, 1.5), (-2, -17.0, 1.9, 1.5), (18, -7.5, 1.8, 1.5), (14.5, -12.8, 1.6, 1.5),
              (-13, 11, 1.2, 2.0), (15.5, 10, 1.5, 2.0), (5, -11.5, 1.1, 2.0), (-14, -10.5, 1.2, 2.0)]


def sky_card():
    """Deep blue behind the planet, light round its rim, and a few stars."""
    high = 2 * GLOBE * 1.14
    x, y = np.meshgrid(np.linspace(-high, high, 700), np.linspace(-high / 1.7, high / 1.7, 400))
    r = np.hypot(x, y) / GLOBE
    c = blend(np.broadcast_to(np.array((0.10, 0.17, 0.42)), (*x.shape, 3)), (0.18, 0.33, 0.66), np.exp(-np.maximum(r - 1, 0) * 2.2))
    c = c * (1 + 0.16 * noise(x * 0.07, y * 0.07, 3))[..., None]
    c = blend(c, (0.62, 0.88, 1.0), np.exp(-np.maximum(r - 1, 0) * 16) * 0.85)
    sheet("sky", np.stack([x, y, np.full_like(x, -60)], -1), c, np.ones_like(x, bool), "land")
    m = bpy.data.materials.new("sky")
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links.new
    a, e = n.new("ShaderNodeAttribute"), n.new("ShaderNodeEmission")
    a.attribute_name = "Col"
    link(a.outputs["Color"], e.inputs["Color"]); link(e.outputs["Emission"], n["Material Output"].inputs["Surface"])
    bpy.data.objects["sky"].data.materials[0] = m
    star, rng = Toy(), random.Random(8)
    for i in range(70):
        px, py = rng.uniform(-high * 0.88, high * 0.88), rng.uniform(-high / 2, high / 2)
        if math.hypot(px, py) > GLOBE * 1.12:
            q = rng.choice((0.10, 0.10, 0.14, 0.14, 0.24))
            star.ball((px, py, -40), q, WHITE if i % 3 else (1.0, 0.92, 0.70), 2, low=1, glow=True)
    put(star.mesh("stars"), Matrix())


def render(s, out, name):
    s.render.filepath = os.path.abspath(os.path.join(out, name + ".jpg"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    small = "--small" in args
    where = args[args.index("--out") + 1] if "--out" in args else OUT
    names = [a for a in args if a in ("continent", "world")] or ["continent", "world"]
    os.makedirs(where, exist_ok=True)
    for name in names:
        globals()[name](small, where)
