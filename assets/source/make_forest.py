"""Pines and rocks of the forest -> assets/environments/forest/*.glb
  Blender --background --factory-startup --python assets/source/make_forest.py

Design notes
- Pine: stacked skirts. Each skirt is a star of ridged branches: tips droop, notches sit high.
- Trunk: bent tube, 4 root lobes at the ground, side branches running into the crown.
- Rock: a block cut by random planes, every edge chamfered.
- Colour: greyscale vertex colour in sRGB, 1.0 = lightest. Godot keeps vertex colours in 8 bits and
  clips above 1.0, so the shading only goes down from 1 (crown average is about 0.8).
- Blender is Z up; the glTF export turns that into Godot's Y up.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector as V

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "environments", "forest")
UP = V((0, 0, 1))


def mix(a, b, t):
    return a + (b - a) * t


def ramp(x, a, b):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Geo:
    """Triangles with a normal and a colour at each corner."""
    def __init__(self):
        self.tris = []

    def tri(self, pts, soft, cols, k, out=None):
        """soft: smooth normals per corner; k: how much of them against the face normal; out: which way is outside."""
        pts, soft, cols = list(pts), list(soft), list(cols)
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.length < 1e-7:
            return
        n.normalize()
        if out is not None and n.dot(out) < 0:
            pts.reverse(); soft.reverse(); cols.reverse(); n = -n
        ns = []
        for s in soft:
            m = n * (1 - k) + s * k
            ns.append((m if m.dot(n) > 0.05 else n).normalized())
        self.tris.append((pts, ns, cols))

    def build(self, name, color):
        verts, index, faces = [], {}, []
        for pts, _, _ in self.tris:
            f = []
            for p in pts:
                key = tuple(round(c, 5) for c in p)
                if key not in index:
                    index[key] = len(verts); verts.append(key)
                f.append(index[key])
            faces.append(f)
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        assert len(me.polygons) == len(self.tris)
        me.shade_smooth()
        me.normals_split_custom_set([tuple(n) for _, ns, _ in self.tris for n in ns])
        layer = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        i = 0
        for _, _, cols in self.tris:
            for c in cols:
                c = c if hasattr(c, "__len__") else (c, c, c)
                layer.data[i].color = (*[min(1, max(0, x)) for x in c], 1); i += 1
        me.color_attributes.active_color = layer
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in color], 1)
        b.inputs["Roughness"].default_value = 0.9
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        return o


# --- parts ---

def tube(g, pts, radii, seg, shade, lobes=0.0, spin=0.0):
    """Bent tube. `lobes` pushes 4 root ridges out of the first ring."""
    pts = [V(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if i == 0 and lobes:
            d = UP
        side = d.cross(V((0, 1, 0.01))).normalized()
        fwd = d.cross(side)
        ring = []
        for a in range(seg):
            t = spin + a * math.tau / seg
            r = radii[i]
            if lobes and i == 0:
                r *= 1 + lobes if a % 2 == 0 else 1 - lobes * 0.55
            elif lobes and i == 1:
                r *= 1 + lobes * 0.3 if a % 2 == 0 else 1 - lobes * 0.15
            o = side * math.cos(t) + fwd * math.sin(t)
            ring.append((p + o * r, o))
        rings.append(ring)
    for i in range(len(pts) - 1):
        for a in range(seg):
            b = (a + 1) % seg
            q = [(rings[i][a], shade[i]), (rings[i][b], shade[i]), (rings[i + 1][b], shade[i + 1]), (rings[i + 1][a], shade[i + 1])]
            out = q[0][0][1] + q[1][0][1]
            for tri in ((0, 1, 2), (0, 2, 3)):
                g.tri([q[j][0][0] for j in tri], [q[j][0][1] for j in tri], [q[j][1] for j in tri], 0.7, out)
    top = rings[-1]
    for a in range(1, seg - 1):
        g.tri([top[0][0], top[a][0], top[a + 1][0]], [d] * 3, [shade[-1]] * 3, 0, d)


def pine_crown(tiers, rng, lean=0.0):
    """tiers: (z of the branch tips, height, radius, branches), bottom first."""
    g = Geo()
    top = tiers[-1][0] + tiers[-1][1]
    for t, (z0, h, radius, n) in enumerate(tiers):
        def at(r, a, z):
            return V((math.cos(a) * r + lean * (z / top) ** 2, math.sin(a) * r, z))
        spin = t * 0.7 + rng.uniform(-0.2, 0.2)
        apex = at(0, 0, z0 + h)
        core = at(0, 0, z0 + h * 0.30)
        base = mix(0.80, 0.93, t / (len(tiers) - 1))
        ring_mid, ring_out = [], []
        for i in range(2 * n):
            a = spin + i * math.pi / n
            if i % 2 == 0:
                a += rng.uniform(-0.09, 0.09)
                r = radius * rng.uniform(0.88, 1.08)
                ring_mid.append(at(r * 0.60, a, z0 + h * 0.46))
                ring_out.append(at(r, a, z0 + rng.uniform(-0.09, 0.05)))
            else:
                ring_mid.append(at(radius * 0.44, a, z0 + h * 0.42))
                ring_out.append(at(radius * 0.66, a, z0 + h * 0.17))

        def soft(p):
            return V((p.x - lean * (p.z / top) ** 2, p.y, radius * 0.55)).normalized()
        for i in range(2 * n):
            j = (i + 1) % (2 * n)
            ridge = [1.0 if q % 2 == 0 else 0.80 for q in (i, j)]
            a, b, c, d = ring_mid[i], ring_mid[j], ring_out[j], ring_out[i]
            out = soft((a + b) / 2)
            ca, cb = base * ridge[0] * 0.92, base * ridge[1] * 0.92
            cd, cc = [base * (1.10 if q == 1.0 else 0.80) for q in ridge]
            dark = base * 0.58
            g.tri([apex, a, b], [soft(p) for p in (apex, a, b)], [dark, ca, cb], 0.45, out)
            if i % 2 == 0:  # the diagonal starts at the ridge
                g.tri([a, b, c], [soft(p) for p in (a, b, c)], [ca, cb, cc], 0.45, out)
                g.tri([a, c, d], [soft(p) for p in (a, c, d)], [ca, cc, cd], 0.45, out)
            else:
                g.tri([a, b, d], [soft(p) for p in (a, b, d)], [ca, cb, cd], 0.45, out)
                g.tri([b, c, d], [soft(p) for p in (b, c, d)], [cb, cc, cd], 0.45, out)
            g.tri([core, c, d], [-UP] * 3, [0.5, 0.58, 0.58], 0.3, -UP)
    return g


def boulder(g, at, size, cuts, rng, chamfer=0.07, spin=0.0):
    """Block cut by planes, chamfered, flat facets. `size` is the half extent; the hidden underside is left open."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    for i in range(cuts):
        a = spin + i * 2.39996 + rng.uniform(-0.3, 0.3)
        z = rng.uniform(0.0, 0.55) if i % 3 else rng.uniform(0.6, 0.95)
        n = V((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=n * rng.uniform(0.80, 0.95), plane_no=n, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.dissolve_limit(bm, angle_limit=0.05, verts=bm.verts, edges=bm.edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.10)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=chamfer, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    sx, sy, sz = size
    for f in bm.faces:
        if f.normal.z < -0.6:
            continue
        pts = []
        for v in f.verts:
            x, y = v.co.x * sx, v.co.y * sy
            c, s = math.cos(spin), math.sin(spin)
            pts.append(V((x * c - y * s, x * s + y * c, (v.co.z * 0.5 + 0.5) * sz)) + V(at))
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.length < 1e-7:
            continue
        shade = mix(0.72, 1.0, ramp(n.normalized().z, -0.2, 0.9))
        g.tri(pts, [n.normalized()] * 3, [shade * mix(0.80, 1.0, ramp(p.z, 0, sz * 0.5)) for p in pts], 0)
    bm.free()


def moss(g, stone, center, radius, seg, rng):
    """Soft green pad laid over `stone` from above; its rim sinks into the rock."""
    from mathutils.bvhtree import BVHTree
    pts = [p for t in stone.tris for p in t[0]]
    tree = BVHTree.FromPolygons(pts, [(i, i + 1, i + 2) for i in range(0, len(pts), 3)])

    def drop(r, a, lift):
        x, y = center[0] + math.cos(a) * r, center[1] + math.sin(a) * r
        hit = tree.ray_cast(V((x, y, 5)), -UP)[0]
        return V((x, y, (hit.z if hit else 0.1) + lift))
    mid = drop(0, 0, 0.08)
    rings = [[], [], []]
    for i in range(seg):
        a = i * math.tau / seg
        r = radius * rng.uniform(0.92, 1.08) / math.hypot(math.cos(a), math.sin(a) / 0.85)
        for ring, f, lift in zip(rings, (0.5, 0.86, 1.0), (0.07, 0.065, -0.04)):
            ring.append(drop(r * f, a, lift))
    lite, dark = (0.60, 0.88, 0.40), (0.40, 0.62, 0.28)
    cols = (lite, lite, dark)
    axis = V((center[0], center[1], -0.3))
    for i in range(seg):
        j = (i + 1) % seg
        todo = [((mid, rings[0][i], rings[0][j]), (lite,) * 3)]
        for k in (0, 1):
            a, b, c, d = rings[k][i], rings[k + 1][i], rings[k + 1][j], rings[k][j]
            todo += [((a, b, c), (cols[k], cols[k + 1], cols[k + 1])), ((a, c, d), (cols[k], cols[k + 1], cols[k]))]
        for tri, col in todo:
            g.tri(tri, [(p - axis).normalized() for p in tri], col, 0.6, sum(tri, V()) / 3 - axis)


# --- models ---

BARK = (0.4, 0.27, 0.16)
PINE = (0.2, 0.4, 0.24)
STONE = (0.5, 0.5, 0.52)


def pine(tiers, lean, seed):
    rng = random.Random(seed)
    t = Geo()
    tube(t, [(0, 0, 0), (0.02, 0, 0.25), (0.05, 0, 0.8), (0.0, 0, 1.7)], [0.34, 0.24, 0.19, 0.14], 8, [0.75, 0.95, 0.9, 0.5], lobes=0.34, spin=seed)
    return [("trunk", t, BARK), ("crown", pine_crown(tiers, rng, lean), PINE)]


def rock(parts, seed, mossy=None):
    rng = random.Random(seed)
    g = Geo()
    for p in parts:
        boulder(g, *p[:3], rng, p[3], p[4])
    stone = Geo()
    stone.tris = list(g.tris)
    for pad in mossy or []:
        moss(g, stone, *pad, rng)
    return [("rock", g, STONE)]


MODELS = {
    "pine_a": lambda: pine([(0.85, 1.45, 1.62, 10), (1.62, 1.35, 1.36, 9), (2.36, 1.25, 1.10, 8), (3.04, 1.05, 0.82, 7), (3.62, 0.98, 0.52, 6)], 0.10, 5),
    "pine_b": lambda: pine([(0.70, 1.25, 1.42, 9), (1.32, 1.20, 1.26, 9), (1.94, 1.15, 1.08, 8), (2.54, 1.08, 0.90, 7), (3.12, 1.0, 0.70, 6), (3.66, 1.05, 0.46, 5)], -0.16, 9),
    "rock_a": lambda: rock([((0, 0, 0), (0.98, 0.84, 0.85), 8, 0.07, 0.3)], 4),
    "rock_mossy": lambda: rock([((0, 0, 0), (1.0, 0.85, 0.74), 7, 0.07, 1.1)], 8, [((-0.18, 0.12), 0.46, 9), ((0.3, -0.02), 0.32, 7), ((-0.36, -0.3), 0.24, 6)]),
    "rock_group": lambda: rock([((-0.22, 0.12, 0), (0.70, 0.62, 0.95), 5, 0.07, 0.5), ((0.55, -0.22, 0), (0.46, 0.42, 0.52), 2, 0.09, 1.4), ((-0.28, -0.66, 0), (0.32, 0.28, 0.32), 2, 0.12, 0.2)], 6),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, make in MODELS.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for part, geo, color in make():
            geo.build(part, color).select_set(True)
        bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (OUT, name), export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
    print("CHECK model  triangles  size(x,y,height)  base  surfaces  colour min/avg/max  glTF vertices")
    for name in MODELS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath="%s/%s.glb" % (OUT, name))
        obs = [o for o in bpy.data.objects if o.type == "MESH"]
        co = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        lo, hi = [[f(p[i] for p in co) for i in range(3)] for f in (min, max)]
        tris = {o.name: len(o.data.polygons) for o in obs}
        info = []
        for o in obs:
            vals = [max(d.color[:3]) for d in o.data.color_attributes[0].data] if o.data.color_attributes else [-1]
            info.append("%.2f/%.2f/%.2f" % (min(vals), sum(vals) / len(vals), max(vals)))
        print("CHECK", name, sum(tris.values()), tris, "%.2f %.2f %.2f" % tuple(h - l for h, l in zip(hi, lo)), "base %.3f" % lo[2], "surfaces", sum(len(o.data.materials) for o in obs), info, sum(len(o.data.vertices) for o in obs))


if __name__ == "__main__":
    main()
