"""Shared tools for the modelled monsters: sculpt with solids that melt together, grow fur locks, paint, reduce,
bake into small textures, add bones, animate and export. One file per monster holds its numbers and clips.
Metres; the monster faces -Y in Blender, which is +Z in Godot. Its left is +X."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
try: import openvdb as vdb
except ImportError: import pyopenvdb as vdb
V = Vector; FPS = 30

def unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def ease(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rgb(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mix(a, b, t): return a + (b - a) * np.asarray(t, float)[..., None]
def flat(color, n): return np.broadcast_to(np.asarray(color, float), (n, 3))
def melt(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(0, k - np.abs(a - b)) / k; return np.minimum(a, b) - h * h * k * .25
def spline(rows, k=6):
    """Smooth curve through table rows."""
    r = np.array(rows, float); n = len(r); m = np.gradient(r, axis=0) if n > 2 else np.repeat(r[1:] - r[:1], 2, 0); out = []
    for i in range(n - 1):
        for t in np.arange(k) / k: out.append((2*t**3-3*t**2+1)*r[i] + (t**3-2*t**2+t)*m[i] + (-2*t**3+3*t**2)*r[i+1] + (t**3-t**2)*m[i+1])
    return np.array(out + [r[-1]])
def table(xs, vs, x):
    xs, vs = np.array(xs, float), np.array(vs, float); m = np.gradient(vs, xs); i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); d = xs[i + 1] - xs[i]; t = np.clip((x - xs[i]) / d, 0, 1)
    return (2*t**3-3*t**2+1)*vs[i] + (t**3-2*t**2+t)*d*m[i] + (-2*t**3+3*t**2)*vs[i+1] + (t**3-t**2)*d*m[i+1]
def turn(e): x, y, z = (math.radians(a) for a in e); return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")

# ---------- solids: (distance function, box low, box high) ----------
def ball(c, r, rot=(0, 0, 0), p=2):
    c = np.array(c, float); r = np.array([r] * 3 if np.isscalar(r) else r, float); R = np.array(turn(rot).to_3x3())
    def f(X, Y, Z):
        d = [X - c[0], Y - c[1], Z - c[2]]; q = sum(np.abs((d[0] * R[0, i] + d[1] * R[1, i] + d[2] * R[2, i]) / r[i]) ** p for i in range(3)) ** (1 / p); return (q - 1) * r.min()
    m = r.max() * (1 if p <= 2 else 1.5); return f, c - m, c + m
def tube(rows, k=8):
    """Limb through rows of (x, y, z, radius[, radius across X])."""
    r = spline([(*q, q[3])[:5] for q in rows], k)
    r[:, 3:] = np.maximum(r[:, 3:], .002)
    def f(X, Y, Z):
        d = np.full(X.shape, 9., np.float32)
        for a, b in zip(r[:-1], r[1:]):
            ab = b[:3] - a[:3]; L = max(ab @ ab, 1e-9); t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / L, 0, 1); u = a[3] + (b[3] - a[3]) * t; s = a[4] + (b[4] - a[4]) * t
            q = np.sqrt(((X - a[0] - ab[0] * t) * u / s) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2); d = np.minimum(d, (q - u) * np.minimum(1, s / u))
        return d
    m = r[:, 3:].max(1)[:, None]; return f, (r[:, :3] - m).min(0), (r[:, :3] + m).max(0)
def loft(rows, caps=(.1, .1), p=2.2, x=0):
    """Body along the forward axis: rows of (forward, top, bottom, half width); round ends of the given lengths."""
    t = [r[0] for r in rows]
    def f(X, Y, Z):
        u = -Y; top, bot, w = [table(t, [r[i] for r in rows], np.clip(u, t[0], t[-1])) for i in (1, 2, 3)]
        cap = np.sqrt(np.maximum(1 - (np.maximum(t[0] + caps[0] - u, 0) / caps[0]) ** 2 - (np.maximum(u - t[-1] + caps[1], 0) / caps[1]) ** 2, .01))
        h, m = (top - bot) / 2 * cap, (top + bot) / 2; w = w * cap; q = (np.abs((X - x) / w) ** p + np.abs((Z - m) / h) ** p) ** (1 / p); d = (q - 1) * np.minimum(w, h) * .85
        o = np.maximum(np.maximum(t[0] - u, u - t[-1]), 0); return np.where(o > 0, np.sqrt(np.maximum(d, 0) ** 2 + o ** 2), d)
    w = max(r[3] for r in rows); return f, np.array([x - w, -t[-1], min(r[2] for r in rows)]), np.array([x + w, -t[0], max(r[1] for r in rows)])
def shape(f, lo, hi): return f, np.array(lo, float), np.array(hi, float)

PROFILE = np.interp(np.linspace(0, 1, 19), [0, .15, .32, .5, .68, .85, 1], [.55, .88, 1, .93, .68, .34, .03])
class Sculpt:
    """A solid on a grid. sym: only the half x >= 0 is worked out and then mirrored."""
    def __init__(s, lo, hi, h=.006, sym=True):
        s.h, s.sym = h, sym; s.lo = np.array([0 if sym else lo[0], lo[1], lo[2]], float); n = np.ceil((np.array(hi) - s.lo) / h).astype(int) + 1
        s.D = np.full(n, 9., np.float32); s.T = np.zeros(n, np.int8); s.who = np.full(n, -1, np.int16); s.along = np.zeros(n, np.float32); s.tags, s.locks = [], []
    def _win(s, lo, hi, m):
        a = np.maximum(np.floor((lo - m - s.lo) / s.h).astype(int), 0); b = np.minimum(np.ceil((hi + m - s.lo) / s.h).astype(int) + 1, s.D.shape); w = tuple(slice(p, max(q, p)) for p, q in zip(a, b))
        return w, np.meshgrid(*[(np.arange(q.start, q.stop) * s.h + s.lo[i]).astype(np.float32) for i, q in enumerate(w)], indexing="ij")
    def _tag(s, t):
        if t not in s.tags: s.tags.append(t)
        return s.tags.index(t)
    def add(s, prim, tag, k=.04):
        for f, lo, hi in (prim if isinstance(prim, list) else [prim]):
            w, g = s._win(lo, hi, k + .02)
            if g[0].size: d = f(*g); old = s.D[w]; s.T[w] = np.where(d < old, s._tag(tag), s.T[w]); s.D[w] = melt(old, d, k)
        return s
    def cut(s, prim, k=.01, tag=None):
        for f, lo, hi in (prim if isinstance(prim, list) else [prim]):
            w, g = s._win(lo, hi, k + .02)
            if g[0].size:
                d = f(*g); old = s.D[w]
                if tag: s.T[w] = np.where(-d > old, s._tag(tag), s.T[w])
                s.D[w] = -melt(-old, d, k)
        return s
    def copy(s): c = object.__new__(Sculpt); c.__dict__ = {k: (v.copy() if hasattr(v, "copy") else v) for k, v in s.__dict__.items()}; return c
    def look(s, p):
        q = np.array([abs(p[0]) if s.sym else p[0], p[1], p[2]]); i = np.clip(np.round((q - s.lo) / s.h).astype(int), 1 if not s.sym else 0, np.array(s.D.shape) - 2); i[1:] = np.maximum(i[1:], 1); g = np.zeros(3)
        for a in range(3):
            u, v = i.copy(), i.copy(); u[a] += 1; v[a] -= 1
            g[a] = 0 if a == 0 and s.sym and i[0] == 0 else s.D[tuple(u)] - s.D[tuple(v)]
        g = unit(g); val = s.D[tuple(i)] + g @ (q - s.lo - i * s.h)
        if s.sym and p[0] < 0: g[0] = -g[0]
        return val, g, s.tags[s.T[tuple(i)]]
    def fur(s, region, seed=4, soft=.007):
        """region(point, normal, tag) -> None or (length, half width, lift of the tip, flow, spacing). Locks hug the skin and lift at the tip."""
        rng = np.random.default_rng(seed); cells = np.argwhere(np.abs(s.D) < s.h * .6); rng.shuffle(cells); cells = cells[:60000]; roots = np.zeros((0, 3)); first = len(s.locks); grown = []
        for c in cells:
            p = s.lo + c * s.h; val, n, tag = s.look(p); p = p - n * val
            if s.sym and p[0] < .016: p[0] = 0; n[0] = 0
            r = region(p, unit(n), tag)
            if r is None: continue
            L, w, lift, flow, gap = r
            if len(roots) and (np.linalg.norm(roots - p, axis=1) < gap).any(): continue
            roots = np.vstack([roots, p]); L *= rng.uniform(.82, 1.22); w *= rng.uniform(.9, 1.12); f = np.array(flow, float); f[0] += rng.uniform(-.13, .13) * (p[0] != 0); f[1] += rng.uniform(-.1, .1); pts, q = [], p.copy()
            for t in np.linspace(0, 1, 9):
                val, n, _ = s.look(q); q = q - n * val; pts.append((q + n * (lift * t ** 1.7 + w * (-.55 + .95 * t)), n)); q = q + unit(f - n * f.dot(n)) * L / 8
            u = np.linspace(0, 1, 9); line = np.stack([np.polyval(np.polyfit(u, np.array([a[k] for a, _ in pts]), 3), np.linspace(0, 1, 19)) for k in range(3)], 1)
            if s.sym and p[0] == 0 and abs(line[:, 0]).max() < .03: line[:, 0] = 0
            grown.append((line, unit(np.mean([b for _, b in pts], 0)), w, p))
        s.locks += grown; todo = [(first + i, *l) for i, l in enumerate(grown)]
        if s.sym: todo += [(i, l * [-1, 1, 1], n * [-1, 1, 1], w, p) for i, l, n, w, p in todo if l[:, 0].min() < w]
        for i, pts, n, w, _ in todo:
            win, g = s._win(pts.min(0), pts.max(0), w * 1.3)
            if not g[0].size: continue
            P = np.stack(g, -1); best = np.full(P.shape[:3], 9., np.float32); at = np.zeros_like(best)
            for k in range(18):
                ab = pts[k + 1] - pts[k]; v = P - pts[k]; t = np.clip((v @ ab) / max(ab @ ab, 1e-9), 0, 1); q = v - t[..., None] * ab; r = (PROFILE[k] + (PROFILE[k + 1] - PROFILE[k]) * t) * w; o = q @ n; side2 = np.maximum((q * q).sum(-1) - o * o, 0)
                e = (np.sqrt(side2 + (o * 2.5) ** 2) - r) * .55; m = e < best; best = np.where(m, e, best); at = np.where(m, (k + t) / 18, at)
            old = s.D[win]; m = best < old; s.who[win] = np.where(m, i, s.who[win]); s.along[win] = np.where(m, at, s.along[win]); s.D[win] = melt(old, best, soft)
        print("locks", len(grown)); return s

class Skin:
    """What a sculpt becomes: a fine mesh with, for every vertex, its part, its lock and where that lock grows."""
    def __init__(k, name, s, paint, weights, tris=9000, mat="Skin", focus=None, even=8, pieces=1, ease_w=6, shell=None):
        k.name, k.weights, k.tris, k.mat, k.focus, k.ease_w, k.hard, k.shell = name, weights, tris, mat, focus, ease_w, False, shell
        D, lo = s.D, s.lo.copy()
        if s.sym: D = np.concatenate([D[:0:-1], D]); lo = np.array([-(s.D.shape[0] - 1) * s.h, lo[1], lo[2]])
        g = vdb.FloatGrid(1.); g.copyFromArray(D); pts, tr, qu = g.convertToPolygons(isovalue=0., adaptivity=0.); P = pts * s.h + lo; qu = np.asarray(qu)[:, ::-1]; n = len(P)
        F = np.vstack([qu[:, [0, 1, 2]], qu[:, [0, 2, 3]]] + ([np.asarray(tr)[:, ::-1]] if len(tr) else [])).astype(int); E = np.vstack([qu[:, [i, (i + 1) % 4]] for i in range(4)] + ([np.asarray(tr)[:, [i, (i + 1) % 3]] for i in range(3)] if len(tr) else [])).astype(int); E = np.unique(np.sort(E, 1), axis=0)
        lab = np.arange(n)
        while True:
            m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); new = lab.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); new = new[new]
            if (new == lab).all(): break
            lab = new
        size = np.bincount(lab); keep = np.isin(lab, np.argsort(size)[::-1][:pieces]) & (size[lab] > 60); num = np.cumsum(keep) - 1; P = P[keep]; F = num[F[keep[F].all(1)]]; E = num[E[keep[E].all(1)]]; n = len(P)
        vol = np.einsum("ij,ij->i", P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]])).sum(); F = F if vol > 0 else F[:, ::-1]
        cnt = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]; k.near = lambda v: np.stack([np.bincount(E[:, 0], v[E[:, 1], j], n) + np.bincount(E[:, 1], v[E[:, 0], j], n) for j in range(v.shape[1])], 1) / cnt
        for step in (.5, -.52) * even: P = P + (k.near(P) - P) * step
        i = tuple(np.clip(np.round(((np.abs(P) * [1, 0, 0] + P * [0, 1, 1] if s.sym else P) - s.lo) / s.h).astype(int), 0, np.array(s.D.shape) - 1).T); k.P, k.F = P, F; k.tag = np.array(s.tags)[s.T[i]]; k.lock = s.who[i]; k.along = s.along[i]
        root = np.array([l[3] for l in s.locks]) if s.locks else np.zeros((1, 3)); r = root[np.maximum(k.lock, 0)]
        if s.sym: r = np.c_[np.where(P[:, 0] < 0, -1, 1) * np.abs(r[:, 0]), r[:, 1:]]
        k.root = np.where((k.lock >= 0)[:, None], r, P); k.high = k._object("high_" + name, P, F); N = np.empty(n * 3); k.high.data.vertices.foreach_get("normal", N); k.N = N.reshape(-1, 3)
        c = paint(k); c = np.clip(c * (.4) + k.near(c) * .6, 0, 1); k.color(k.high, c); print("SKIN", name, n)
    @staticmethod
    def _object(name, P, F, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(P).tolist(), [], [tuple(int(i) for i in f) for f in F]); me.update(); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
    @staticmethod
    def color(o, c): o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c, np.ones(len(c))].astype(np.float32).ravel())
    def lockshade(k, lo=.80, hi=1.14, bare=.93): return np.where(k.lock >= 0, lo + (hi - lo) * ease(0, .95, k.along), bare)[:, None]
    def at(k, a=.3): return k.P * a + k.root * (1 - a)      # colour a whole lock like the skin it grows from

class Hard:
    """A part that is low-poly from the start: eyes, claws, tusks, crystals. Colours by vertex."""
    def __init__(k, name, P, F, color, weights, mat="Skin", smooth=True, high=None, uv=1.):
        k.name, k.weights, k.mat, k.hard, k.P, k.ease_w, k.uv, k.focus = name, weights, mat, True, np.asarray(P, float), 0, uv, None
        k.low = Skin._object("low_" + name, k.P, F, smooth); k.root = k.P; k.tag = np.full(len(k.P), "all")
        hp, hf, hc = high or (k.P, F, color); k.high = Skin._object("high_" + name, hp, hf, smooth); Skin.color(k.high, np.asarray(hc, float))
def globe(c, r, a=14, b=9):
    P = [(0, 0, 1)] + [(math.sin(math.pi * i / b) * math.cos(math.tau * j / a), math.sin(math.pi * i / b) * math.sin(math.tau * j / a), math.cos(math.pi * i / b)) for i in range(1, b) for j in range(a)] + [(0, 0, -1)]; F = [(0, 1 + j, 1 + (j + 1) % a) for j in range(a)]
    for i in range(b - 2):
        for j in range(a): q = 1 + i * a; F.append((q + j, q + a + j, q + a + (j + 1) % a, q + (j + 1) % a))
    q = 1 + (b - 2) * a; F += [(q + j, len(P) - 1, q + (j + 1) % a) for j in range(a)]; return np.array(P) * r + np.asarray(c, float), F
def eye(name, c, r, look, weights, iris=("f2b632", "b96a14"), pupil=(17, 46), white=None, glint=(.26, .30), mat="Eye", slit=1.):
    """Eyeball: pupil and iris sizes in degrees. white: colour outside the iris. slit < 1 makes a narrow upright pupil."""
    c = np.array(c, float); f = unit(look); side = unit(np.cross((0, 0, 1), f)); up = np.cross(f, side); p, g = globe((0, 0, 0), 1, 64, 40); a = np.degrees(np.arccos(np.clip(p @ f, -1, 1))); black = rgb("0c0a10")
    ps = np.degrees(np.hypot(np.arcsin(np.clip(p @ side, -1, 1)) / slit, np.arcsin(np.clip(p @ up, -1, 1)))); ps = np.where(p @ f > 0, ps, 180)
    q = mix(flat(rgb(iris[0]), len(p)), rgb(iris[1]), ease(pupil[1] * .55, pupil[1], a)); q = mix(q, black, 1 - ease(pupil[0] - 2, pupil[0] + 1, ps)); q = mix(q, black if white is None else rgb(white), ease(pupil[1], pupil[1] + 4, a))
    d = np.degrees(np.arccos(np.clip(p @ unit(f + side * abs(glint[0]) + up * glint[1]), -1, 1))); q = mix(q, np.ones(3), 1 - ease(8, 11, d)); d2 = np.degrees(np.arccos(np.clip(p @ unit(f - side * .3 - up * .25), -1, 1))); q = mix(q, np.ones(3), .55 * (1 - ease(4, 7, d2)))
    P, F = globe(c, r); return Hard(name, P, F, None, weights, mat, high=(p * r + c, g, q), uv=1.6)
def lid(name, c, r, look, color, bone, open_at=47, back=152, tilt=0):
    """Eyelid that rolls down over the eye; returns the part and its axis. back: how far it reaches over the top. tilt lowers the inner corner."""
    c = np.array(c, float); f = unit((look[0], look[1], 0)); ax = np.array([-f[1], f[0], 0]); up = np.array([0, 0, 1.]); q = math.radians(tilt) * (1 if c[0] > 0 else -1); ax, up = ax * math.cos(q) + up * math.sin(q), up * math.cos(q) - ax * math.sin(q); P, F = [], []
    for j in range(7):
        a = math.radians(open_at + (back - open_at) * j / 6)
        for i in range(9): b = math.radians(-80 + 20 * i); P.append(c + r * 1.055 * (math.sin(b) * ax + math.cos(b) * (math.cos(a) * f + math.sin(a) * up)))
    for j in range(6):
        for i in range(8): q = j * 9 + i; F.append((q, q + 1, q + 10, q + 9))
    P = np.array(P); a, b, d = P[F[20][0]], P[F[20][1]], P[F[20][2]]
    if np.cross(b - a, d - a) @ (a - c) < 0: F = [t[::-1] for t in F]
    return Hard(name, P, F, flat(color, len(P)), bone), V(ax)
def horn(name, rows, colors, weights, sides=7, mat="Skin", smooth=True, uv=1., k=3, squash=1.):
    """Tapering tube through (x, y, z, radius): tusks, claws, teeth, horns, feelers. colors: from root to tip."""
    r = spline(rows, k); P, F, C = [], [], []; n = len(r); u = None; cs = np.array(colors, float)
    for i in range(n):
        d = unit(r[min(i + 1, n - 1), :3] - r[max(i - 1, 0), :3]); u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))) if u is None else unit(u - d * (u @ d)); w = np.cross(d, u); t = i / (n - 1) * (len(cs) - 1); j = min(int(t), len(cs) - 2) if len(cs) > 1 else 0
        for a in range(sides): q = math.tau * a / sides; P.append(r[i, :3] + r[i, 3] * (math.cos(q) * u + squash * math.sin(q) * w)); C.append(cs[j] + (cs[j + 1] - cs[j]) * (t - j) if len(cs) > 1 else cs[0])
        if i:
            for a in range(sides): b = (a + 1) % sides; m = (i - 1) * sides; F.append((m + a, m + b, m + sides + b, m + sides + a))
    P += [r[0, :3], r[-1, :3]]; C += [cs[0], cs[-1]]; F += [(len(P) - 2, (a + 1) % sides, a) for a in range(sides)] + [(len(P) - 1, (n - 1) * sides + a, (n - 1) * sides + (a + 1) % sides) for a in range(sides)]; return Hard(name, P, F, C, weights, mat, smooth, uv=uv)
def gem(name, base, way, length, r, colors, weights, mat="Glow", sides=6, spin=0):
    """Pointed crystal, flat faces."""
    d = unit(way); u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))); w = np.cross(d, u); base = np.array(base, float); P, C = [], []; a, b = np.array(colors[0], float), np.array(colors[-1], float)
    for t, s in ((0, .72), (.66, 1.)):
        for i in range(sides): q = math.tau * i / sides + spin; P.append(base + d * length * t + r * s * (math.cos(q) * u + math.sin(q) * w)); C.append(a + (b - a) * (t * .8 + .12 * (i % 2)))
    P += [base + d * length, base]; C += [b, a]; F = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)] + [(sides + i, sides + (i + 1) % sides, 2 * sides) for i in range(sides)] + [((i + 1) % sides, i, 2 * sides + 1) for i in range(sides)]
    Q, G, D = [], [], []                                   # own corners for every face, so that the edges stay sharp
    for f in F: G.append(tuple(range(len(Q), len(Q) + len(f)))); Q += [P[i] for i in f]; D += [C[i] for i in f]
    return Hard(name, Q, G, D, weights, mat, False)
def both(make, *a, **k):
    """A part on the left and its mirror on the right: make(side, 'L' or 'R')."""
    return [make(1, "L", *a, **k), make(-1, "R", *a, **k)]

# ---------- the game model ----------
class Rig:
    def __init__(g, bones, legs=None, springs=(), axes=None, tips=(.04, .11), bend=None, ground=True):
        """bones: name -> (head, tail, parent), parents first. legs: name -> (parent bone, hip, knee, ankle, ground) or, for insects, (parent, hip, knee, tip).
        springs: (bone, {bone: share}, speed, damping, gain, most). axes: eyelid bone -> axis."""
        g.B = {n: (V(h), V(t), p) for n, (h, t, p) in bones.items()}; g.legs = {}; g.springs, g.axes, g.heel, g.tip, g.bend, g.ground = springs, axes or {}, tips[0], tips[1], bend or {}, ground
        for n, (up, *j) in (legs or {}).items():
            j = [V(q) for q in j]; g.legs[n] = j; g.B["upper" + n] = (j[0], j[1], up); g.B["lower" + n] = (j[1], j[2], "upper" + n)
            if len(j) == 4: g.B["paw" + n] = (j[2], j[3], "lower" + n); g.B["toe" + n] = (j[3] - V((0, .035, 0)), j[3] - V((0, g.tip, 0)), "paw" + n)
        g.names = list(g.B)
    def weigh(g, spec, P):
        n = len(P); W = np.zeros((n, len(g.names)))
        if callable(spec):
            for b, w in spec(P).items():
                if b.endswith("*"):
                    for s, m in (("L", P[:, 0] >= 0), ("R", P[:, 0] < 0)): W[:, g.names.index(b[:-1] + s)] += w * m
                else: W[:, g.names.index(b)] += w
            return W / np.maximum(W.sum(1, keepdims=True), 1e-6)
        chain, blend = (spec[0], spec[1]) if isinstance(spec, tuple) else ([spec], .05); sides = (("L", P[:, 0] >= 0), ("R", P[:, 0] < 0)) if chain[0].endswith("*") else (("", np.ones(n, bool)),)
        for s, m in sides:
            names = [c.rstrip("*") + s if c.endswith("*") else c for c in chain]
            if len(names) == 1: W[m, g.names.index(names[0])] = 1; continue
            J = np.array([list(g.B[c][0]) for c in names] + [list(g.B[names[-1]][1])]); best = np.full(n, 9.); at = np.zeros(n); acc = 0; cuts = []
            for a, b in zip(J[:-1], J[1:]):
                ab = b - a; L = np.linalg.norm(ab); t = np.clip((P - a) @ ab / (L * L), 0, 1); d = np.linalg.norm(P - a - t[:, None] * ab, axis=1); k = d < best - 1e-6; best = np.where(k, d, best); at = np.where(k, acc + t * L, at); cuts.append(acc); acc += L
            left = np.ones(n)
            for i in range(len(names)): nxt = ease(cuts[i + 1] - blend, cuts[i + 1] + blend, at) if i + 1 < len(names) else np.zeros(n); W[m, g.names.index(names[i])] += (left * (1 - nxt))[m]; left = left * nxt
        return W

def only(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.hide_render = False; o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[-1]
def coords(o): P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", P); return P.reshape(-1, 3)
def place(o, P): o.data.vertices.foreach_set("co", np.asarray(P, float).ravel()); o.data.update()

def finish(name, parts, rig, clips, out, mats, size=512):
    """mats: name -> dict(rough, metal, glow=(colour, strength), alpha)."""
    low = []
    for k in parts:
        if k.hard: c = k.low; W = rig.weigh(k.weights, k.P); low.append((k, c, W, k.P)); continue
        c = k.high.copy(); c.data = k.high.data.copy(); c.name = "low_" + k.name; bpy.context.collection.objects.link(c); G = np.zeros(len(k.P)); f = np.zeros(3)
        if k.focus: f, R, gain = np.array(k.focus[0], float), k.focus[1], k.focus[2]; G = gain * (1 - ease(R * .2, R, np.linalg.norm(k.P - f, axis=1)))
        L = k.P + (k.P - f) * G[:, None]; place(c, L); m = c.modifiers.new("d", "DECIMATE"); m.ratio = min(1, k.tris / len(k.F)); only(c); bpy.ops.object.modifier_apply(modifier="d"); q = coords(c)
        tree = KDTree(len(L)); [tree.insert(p, i) for i, p in enumerate(L)]; tree.balance(); near = np.array([tree.find(p)[1] for p in q]); q = k.P[near] + (q - L[near]) / (1 + G[near])[:, None]; tag, root = k.tag[near], k.root[near]; W = np.zeros((len(q), len(rig.names))); Q = q * .35 + root * .65
        specs = k.weights if isinstance(k.weights, dict) else {t: k.weights for t in set(tag)}
        for t in set(tag): i = tag == t; W[i] = rig.weigh(specs[t] if t in specs else specs["*"], Q[i])
        E = np.array([e.vertices[:] for e in c.data.edges]); cnt = np.maximum(np.bincount(E.ravel(), minlength=len(q)), 1)[:, None]
        for _ in range(k.ease_w): S = np.zeros_like(W); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); W = .5 * W + .5 * S / cnt
        place(c, q); low.append((k, c, W, q))
    low = low[:1] + [l for l in low[1:] if l[0].hard] + [l for l in low[1:] if not l[0].hard]      # the order in which Blender joins them
    for k, c, W, P in low:
        if k.hard: place(c, P * k.uv)
        elif k.focus: f = np.array(k.focus[0], float); place(c, P + (P - f) * (k.focus[2] * (1 - ease(k.focus[1] * .2, k.focus[1], np.linalg.norm(P - f, axis=1))))[:, None])
    only(*[c for _, c, _, _ in low]); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=.008, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    for _, c, _, P in low: place(c, P)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.device = "CPU"
    raw = bpy.data.materials.new("raw"); raw.use_nodes = True; t = raw.node_tree; t.nodes.clear(); a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Col"; e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(a.outputs["Color"], e.inputs["Color"]); t.links.new(e.outputs[0], o.inputs[0])
    highs = [k.high for k in parts] + [k.shell for k in parts if not k.hard and k.shell]
    for h in highs: h.data.materials.clear(); h.data.materials.append(raw)
    color, relief = bpy.data.images.new("Color", size, size), bpy.data.images.new("Relief", size, size); relief.colorspace_settings.name = "Non-Color"; relief.generated_color = (.5, .5, 1, 1); made = {}
    for n, s in mats.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = s.get("rough", .9); b.inputs["Metallic"].default_value = s.get("metal", 0); i = t.nodes.new("ShaderNodeTexImage"); i.image = color; t.links.new(i.outputs[0], b.inputs["Base Color"])
        j = t.nodes.new("ShaderNodeTexImage"); j.image = relief; q = t.nodes.new("ShaderNodeNormalMap"); m.use_backface_culling = True; made[n] = (m, i, j)
        if s.get("relief", True): t.links.new(j.outputs[0], q.inputs["Color"]); t.links.new(q.outputs[0], b.inputs["Normal"])
        if "glow" in s: b.inputs["Emission Color"].default_value = (*s["glow"][0], 1); b.inputs["Emission Strength"].default_value = s["glow"][1]
        if "alpha" in s: b.inputs["Alpha"].default_value = s["alpha"]; m.surface_render_method = "BLENDED"
    first = True
    for k, c, _, _ in low:
        c.data.materials.clear(); c.data.materials.append(made[k.mat][0])
        for kind, node in (("EMIT", 1), ("NORMAL", 2)):
            if k.hard and kind == "NORMAL": continue
            for x in made.values(): x[0].node_tree.nodes.active = x[node]
            passes = [(k.high, .004, 0)] if k.hard else [(k.high, .04, 0), (k.high, .015, .03)] + ([(k.shell, .004, .007)] if kind == "NORMAL" and k.shell else [])
            for n, (h, cage, ray) in enumerate(passes):
                for x in highs: x.hide_render = x is not h
                only(h, c); bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=ray, margin=2, use_clear=False)
    P = np.vstack([p for *_, p in low]); W = np.vstack([w for _, _, w, _ in low]); only(*[c for _, c, _, _ in low][::-1]); bpy.ops.object.join(); body = bpy.context.object; assert np.abs(coords(body) - P).max() < 1e-4
    for h in highs: bpy.data.objects.remove(h)
    body.name = body.data.name = name
    for n in rig.names: body.vertex_groups.new(name=n)
    for i, w in enumerate(W):
        top = np.argsort(w)[::-1][:4]; top = top[w[top] > .01]; s = w[top].sum()
        for b in top: body.vertex_groups[int(b)].add([i], float(w[b] / s), "REPLACE")
    arm = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature")); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
    for n, (h, t, p) in rig.B.items():
        b = arm.data.edit_bones.new(n); b.head, b.tail = h, t
        if p: b.parent = arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT"); body.parent = arm; body.modifiers.new("Armature", "ARMATURE").object = arm; animate(arm, body, rig, clips); only(body, arm)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=False, export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True)
    print("WROTE", os.path.basename(out), os.path.getsize(out) // 1024, "KB", sum(len(p.vertices) - 2 for p in body.data.polygons), "triangles, height %.2f" % P[:, 2].max())

# ---------- animation: every frame is computed, feet are placed by IK so that they stay planted ----------
# A pose is {bone: (x, y, z) degrees, "move bone": metres, "size bone": (x, y, z), leg: (x, y, z, toe-down degrees), "lid.L": (0..1,)}. +X turns the nose down.
def about(p, r): return Matrix.Translation(p) @ r @ Matrix.Translation(-V(p))
def swing(a, b): return a.rotation_difference(b).to_matrix().to_4x4()
def apply(arm, rest, rig, pose, frame):
    world = {}
    for n, (head, _, parent) in rig.B.items():
        if n[:5] in ("upper", "lower") and n[5:] in rig.legs or n[:3] in ("paw", "toe") and n[3:] in rig.legs: continue
        m = Matrix.Rotation(math.radians(100) * min(1, max(0, pose.get(n, (0,))[0])), 4, rig.axes[n]) if n in rig.axes else turn(pose.get(n, (0, 0, 0)))
        if "size " + n in pose: m = m @ Matrix.Diagonal((*pose["size " + n], 1))
        m = Matrix.Translation(pose.get("move " + n, (0, 0, 0))) @ about(head, m); world[n] = world[parent] @ m if parent else m
    for n, j in rig.legs.items():
        x, y, z, pitch = (*pose.get(n, (0, 0, 0, 0)), 0)[:4]; up = rig.B["upper" + n][2]; base = world[up]; root = world[rig.names[0]]; a, k, f = j[:3]
        if len(j) == 4:
            g = j[3]; kn = V(rig.B["toe" + n][0]); planted = 1 - min(1, max(0, z / .05)); toes = about(kn, turn((-max(pitch, 0) * planted + 16 * (1 - planted), 0, 0))); roll = about(kn, turn((pitch, 0, 0)))
            if rig.names[0] not in pose: z -= min(0, z + (roll @ (g + V((0, rig.heel, 0)))).z, z + (roll @ toes @ (g - V((0, rig.tip, 0)))).z)
            paw = root @ Matrix.Translation((x, y, z)) @ roll; t = base.inverted() @ (paw @ f)
        else: t = base.inverted() @ (root @ (f + V((x, y, z))))
        l1, l2 = (k - a).length, (f - k).length; d = t - a; r = min(max(d.length, abs(l1 - l2) + .01), l1 + l2 - .002)
        if d.length > l1 + l2 + .06: print("  leg", n, "short by %.3f" % (d.length - l1 - l2), "frame", frame)
        d.normalize(); t = a + d * r; along = (l1 * l1 - l2 * l2 + r * r) / (2 * r); bend = V(rig.bend.get(n, (0, 1 if n[0] == "F" else -1, 0))); bend = (bend - d * bend.dot(d)).normalized(); k2 = a + d * along + bend * math.sqrt(max(l1 * l1 - along * along, 0))
        world["upper" + n] = base @ Matrix.Translation(k2 - k) @ about(k, swing(k - a, k2 - a)); world["lower" + n] = base @ Matrix.Translation(k2 - k) @ about(k, swing(f - k, t - k2))
        if len(j) == 4: world["paw" + n] = Matrix.Translation(base @ t - paw @ f) @ paw; world["toe" + n] = world["paw" + n] @ toes
    for n, (_, _, parent) in rig.B.items():
        local = world[parent].inverted() @ world[n] if parent else world[n]; pb = arm.pose.bones[n]; pb.rotation_mode = "QUATERNION"; pb.matrix_basis = rest[n].inverted() @ local @ rest[n]
        for c in ("rotation_quaternion", "location", "scale"): pb.keyframe_insert(c, frame=frame)
def between(keys, t):
    """Smooth curve through key poses that never overshoots them."""
    size = {n: len(v) for _, p in keys for n, v in p.items()}; T = [k[0] for k in keys]; i = max(j for j in range(len(T) - 1) if T[j] <= t or j == 0); out = {}
    for n, s in size.items():
        zero = (1,) * s if n[:5] == "size " else (0,) * s; val = [k[1].get(n, zero) for k in keys]
        def slope(j, c):
            if j in (0, len(keys) - 1): return 0
            a = (val[j][c] - val[j-1][c]) / (T[j] - T[j-1]); b = (val[j+1][c] - val[j][c]) / (T[j+1] - T[j]); return 0 if a * b <= 0 else 2 * a * b / (a + b)
        h = T[i + 1] - T[i]; u = (t - T[i]) / h; out[n] = tuple((2*u**3-3*u**2+1)*val[i][c] + (u**3-2*u**2+u)*h*slope(i, c) + (3*u**2-2*u**3)*val[i+1][c] + (u**3-u**2)*h*slope(i+1, c) for c in range(s))
    return out
def follow(poses, rig, settle):
    """Loose parts lag behind on springs. With `settle` they are back at rest on the last frame."""
    for bone, share, omega, damp, gain, most in rig.springs:
        drive = lambda p: sum(w * (p.get(b, (0, 0, 0))[0] if b[:5] != "move " else 150 * p.get(b, (0, 0, 0))[2]) for b, w in share.items()); y, v = drive(poses[0]), 0
        for i, p in enumerate(poses):
            goal = drive(p)
            for _ in range(8): dt = 1 / FPS / 8; v += (omega * omega * (goal - y) - 2 * damp * omega * v) * dt; y += v * dt
            old = p.get(bone, (0, 0, 0)); p[bone] = (old[0] + most * math.tanh((y - goal) * gain / most) * (min(1, (len(poses) - 1 - i) / 5) if settle else 1), old[1], old[2])
def animate(arm, body, rig, clips):
    rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}; bpy.context.scene.render.fps = FPS; anim = arm.animation_data_create(); root = rig.names[0]
    def lowest(): bpy.context.view_layer.update(); o = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", P); return P[2::3].min()
    for name, clip in clips.items():
        anim.action = bpy.data.actions.new(name); loop = isinstance(clip, tuple); last = clip[0] if loop else clip[-1][0]; poses = [clip[1](i / last) if loop else between(clip, i) for i in range(last + 1)]; up = []
        if not loop: follow(poses, rig, name != "Death")
        for i, p in enumerate(poses):
            apply(arm, rest, rig, p, i); low = lowest(); up.append(low)
            if low < -.0005: x, y, z = p.get("move " + root, (0, 0, 0)); p["move " + root] = (x, y, z - low); apply(arm, rest, rig, p, i)
        print("CLIP %s %.2f s, lowest %.3f to %.3f, end %.3f" % (name, last / FPS, min(up), max(up), up[-1])); track = anim.nla_tracks.new(); track.name = name; strip = track.strips.new(name, 0, anim.action); strip.action_slot = anim.action_slot; track.mute = True; anim.action = None
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()

def start(): bpy.ops.wm.read_factory_settings(use_empty=True); return sys.argv[sys.argv.index("--") + 1:]

def socket(s, c, r, look, tag="lid", wide=1.02, high=.68, tilt=0, thick=1.2, k=.012):
    """Lids around an eye: a shell with an almond opening. tilt > 0 lowers the inner corner (stern)."""
    c = np.array(c, float); f = unit(look); side = unit(np.cross((0, 0, 1), f)); up = np.cross(f, side); a = math.radians(tilt); side, up = side * math.cos(a) + up * math.sin(a), up * math.cos(a) - side * math.sin(a)
    def slit(X, Y, Z):
        d = [X - c[0], Y - c[1], Z - c[2]]; u, v, o = [sum(d[i] * e[i] for i in range(3)) for e in (side, up, f)]; return np.maximum((np.sqrt((u / wide) ** 2 + (v / high) ** 2) - r) * high, -o)
    m = r * 1.5; s.add(ball(c, r * thick), tag, k); s.cut(shape(slit, c - m, c + m), .004); return s

# ---------- clips shared by the four-legged ones ----------
def quad(stride=.34, frames=14, lift=.10, low=.02, bob=.022, tail=(0, 0), nod=4, planted=.5, head=0):
    """Idle and Walk. At speed 1 Walk covers stride / (planted * frames / 30) metres a second."""
    print("STRIDE %.2f m/s" % (stride / (planted * frames / FPS)))
    def idle(t):
        a = t * math.tau; s, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .3) / .045); flick = max(0, math.sin((t - .55) * math.tau * 3)) if .55 < t < .72 else 0
        return {"move hips": (0, 0, -.008 - .008 * s), "chest": (1.2 * s, 0, 0), "size chest": (1 + .012 * s, 1, 1 + .012 * s), "neck": (-1.6 * s, 0, 0), "head": (head + 2.4 * late, 0, 5 * math.sin(a + .6)), "ear.L": (-20 * flick, 0, 12 * flick), "ear.R": (4 * late, 0, 0),
                "tail1": (tail[0] + 3 * s, 14 * math.sin(2 * a), 0), "tail2": (tail[1] + 4 * late, 16 * math.sin(2 * a - 1), 0), "lid.L": (blink,), "lid.R": (blink,)}
    def walk(t):
        a = t * math.tau; b = math.cos(2 * a - 1.3)
        p = {"move hips": (.012 * math.sin(a), 0, -low - bob * b), "hips": (1.5 * math.sin(2 * a), 3 * math.sin(a), 4 * math.cos(a)), "chest": (-2 * math.sin(2 * a), -4 * math.sin(a), -6 * math.cos(a)), "neck": (nod * .5 + nod * .5 * math.sin(2 * a - .6), 0, 3 * math.cos(a)),
             "head": (head - nod * .3 - nod * .6 * math.sin(2 * a - 1), 2 * math.sin(a), 0), "ear.L": (-8 + 8 * math.sin(2 * a - 1.5), 0, 0), "ear.R": (-8 + 8 * math.sin(2 * a - 1.5), 0, 0), "tail1": (tail[0] + 8 + 5 * math.sin(2 * a - .8), 10 * math.sin(a), 0), "tail2": (tail[1] + 6 * math.sin(2 * a - 1.6), 12 * math.sin(a - .8), 0)}
        for n, ph in (("FL", 0), ("HR", .04), ("FR", .5), ("HL", .54)):
            u = (t + ph) % 1
            if u < planted: w = u / planted; p[n] = (0, stride * (w - .5), 0, 26 * max(0, w - .65) / .35)
            else: w = (u - planted) / (1 - planted); p[n] = (0, stride * (.5 - w * w * (3 - 2 * w)), lift * (1 if n[0] == "F" else .75) * math.sin(math.pi * w), 26 + 70 * w * (1 - w) - 26 * w)
        return p
    return {"Idle": (60, idle), "Walk": (frames, walk)}
SHUT = {"lid.L": (1,), "lid.R": (1,)}; BACK = {"ear.L": (-24, 0, 0), "ear.R": (-24, 0, 0)}
def fall(side, height, legs=.12):
    """Hit by the last blow, sinks at the knees and rolls onto its left side."""
    down = {"move root": (-side, 0, height), "root": (0, 86, 0), "chest": (3, 0, 0), "neck": (6, 0, -10), "head": (6, -6, -6), "tail1": (-6, 0, 0), **SHUT, "FL": (0, -legs, .04, 20), "FR": (.08, .02, .06, 26), "HL": (0, legs * .7, .03, 20), "HR": (.08, -.02, .06, 26)}
    return [(0, {}), (4, {"move hips": (0, .07, -.02), "chest": (-6, 0, 0), "neck": (-16, 0, 0), "head": (-10, 8, 0), "jaw": (24, 0, 0), **BACK, "lid.L": (.3,), "lid.R": (.3,)}),
            (11, {"move root": (.02, 0, .01), "root": (0, 5, 0), "move hips": (0, -.03, -.13), "chest": (8, 0, 0), "neck": (12, 0, 0), "head": (4, 6, 0), "jaw": (10, 0, 0), **BACK, "lid.L": (.6,), "lid.R": (.6,)}),
            (19, {**down, "root": (0, 90, 0), "neck": (4, 0, -20)}), (22, {**down, "root": (0, 82, 0)}), (26, down), (36, down)]
def flinch(k=1.): return [(0, {}), (3, {"move hips": (0, .09 * k, -.04 * k), "hips": (-3, 0, 4), "chest": (-6 * k, 0, 7), "neck": (-13 * k, 0, 8), "head": (12 * k, 12, 9), "jaw": (20, 0, 0), **BACK, "tail1": (-14, 0, 0), "lid.L": (.95,), "lid.R": (.95,)}),
                          (7, {"move hips": (0, .04 * k, -.04 * k), "chest": (3, 0, 2), "neck": (5, 0, 0), "head": (3, 0, 0), "ear.L": (-16, 0, 0), "ear.R": (-16, 0, 0), "lid.L": (.3,), "lid.R": (.3,)}), (13, {})]
