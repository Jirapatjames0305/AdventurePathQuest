"""Wolf, step 2: locks of fur and colour over the accepted body (body.py).
blender -b --factory-startup --python fur.py -- [alpha]     writes fur_wolf.blend or alpha_wolf.blend to the temporary folder"""
import bpy, sys, os, math, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body as B
from body import K, SOLE, MID
from mathutils import Vector
rng = np.random.default_rng(4); WORK = tempfile.gettempdir()
def unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def ease(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def px(p): p = np.asarray(p); return -p[..., 1] / K + MID, SOLE - p[..., 2] / K, np.abs(p[..., 0]) / K
def headuv(x, y):
    a, b = x - B.HEAD_O[0], y - B.HEAD_O[1]; return a * B.HEAD_A[0] + b * B.HEAD_A[1], a * B.HEAD_A[1] - b * B.HEAD_A[0]

def boxed(d, a, b, make, k, then=None):
    """Melt a part into d, worked out only inside the box a..b (metres)."""
    keep = [getattr(B, g) for g in ("X", "Y", "Z", "AX", "U", "W")]; i = np.maximum(np.floor((np.array(a) - B.lo) / B.H).astype(int), 0); j = np.maximum(np.ceil((np.array(b) - B.lo) / B.H).astype(int), i)
    s = tuple(slice(p, q) for p, q in zip(i, j))
    for g, v in zip(("X", "Y", "Z", "AX", "U", "W"), keep): setattr(B, g, v[s])
    d[s] = B.melt(d[s], make(), k)
    if then: d[s] = then(d[s])
    for g, v in zip(("X", "Y", "Z", "AX", "U", "W"), keep): setattr(B, g, v)
def around(rows, side=0):
    r = np.array([(q[0] - q[2], q[1] - q[2], q[0] + q[2], q[1] + q[2]) for q in rows]); m = .07
    return (0, -(r[:, 2].max() - MID) * K - m, (SOLE - r[:, 3].max()) * K - m), (.4, -(r[:, 0].min() - MID) * K + m, (SOLE - r[:, 1].min()) * K + m)
def claws():
    d = None
    for x, s in B.PAWS:
        for f, o in ((40, -14), (40, 14), (20, -36), (20, 36)): e = B.egg(x + f + 30, 1259, s + o, 15, 9, 8, -25); d = e if d is None else np.minimum(d, e)
    return d
def solid(small=True):
    d = B.trunk(); d = B.melt(d, B.chain(B.NECK, False), .08); B.LIPCUT = False
    boxed(d, (0, -.95, .75), (.4, -.28, 1.5), B.head, .085, B.face); boxed(d, *around(B.FORE), lambda: B.chain(B.FORE, True), .03); boxed(d, *around(B.HIND), lambda: B.chain(B.HIND, True), .035); boxed(d, *around(B.TAIL), lambda: B.chain(B.TAIL, False), .012)
    if small: boxed(d, (0, -.5, -.1), (.4, .8, .2), lambda: np.minimum(B.paw(*B.PAWS[0]), B.paw(*B.PAWS[1])), .02); boxed(d, (0, -.5, -.1), (.4, .8, .2), claws, .001)
    return d

LIP = np.array(B.LIPS, float); CHIN = 185; CUT_U = 188                                      # the jaw starts here
def lipv(u): return np.interp(u, np.r_[100, LIP[:, 0]], np.r_[-150, LIP[:, 1]])
def jaws(d):
    """Splits the head at the lips: d keeps the skull, the lower jaw is returned. Teeth and tongue lie inside while the mouth is shut."""
    u, w, s = B.U, B.W, B.AX / K; gap = w - lipv(u); low = np.maximum(d, (gap + 1.2) * K); low = np.maximum(low, (CUT_U - 26 - u) * K); low = np.maximum(low, d + 9 * K * (1 - ease(CUT_U - 14, CUT_U + 1, u)))
    low = np.maximum(low, (-CHIN - w) * K)
    top = np.maximum(d, np.minimum(np.minimum(-gap + 1.2, u - CUT_U), w + CHIN) * K)
    roof = np.sqrt(np.maximum(0, (u - 272) / 62) ** 2 * (u > 272) + np.maximum(0, (232 - u) / 40) ** 2 + (s / 30) ** 2 + (gap / 15) ** 2)
    top = B.carve(top, (roof - 1) * 15 * K, .003)
    def fang(u0, s0, size, way):
        t = np.clip(way * gap / size, -.3, 1); return np.maximum((np.hypot(u - u0 + 5 * t, s - s0) - 7.5 * (1 - t) - .3) * K * .8, (way * gap - size) * K)
    for u0, s0, z in ((308, 27, 27), (276, 34, 14), (252, 37, 13)): top = np.minimum(top, np.maximum(fang(u0, s0, z, -1), (gap - 12) * K))
    for u0, s0, z in ((298, 25, 22), (264, 32, 11)): low = np.minimum(low, np.maximum(fang(u0, s0, z, 1), (-gap - 12) * K))
    tongue = (np.sqrt(((u - 250) / 58) ** 2 + (s / 21) ** 2 + ((gap + 2) / 9) ** 2) - 1) * 9 * K
    return top, np.minimum(low, tongue)

# ---------- where fur grows: length, half width, lift of the tip, flow, spacing (metres) ----------
def region(p, n):
    x, y, s = px(p); u, v = headuv(x, y)
    a, b = np.array(B.EAR["base"][:2], float), np.array(B.EAR["tip"][:2], float); t = np.clip(np.dot((x, y) - a, b - a) / np.dot(b - a, b - a), 0, 1)
    if np.hypot(x - a[0] - (b - a)[0] * t, y - a[1] - (b - a)[1] * t) < (62 if v < 14 else 84) and s > 30: return None
    if u > -62 and v > -225 and x > 1130:
        out = np.sign(p[0])
        if u < 118 and -225 < v < 14 and s > 60 and v < 60 - u * .85:                                          # cheek ruff, rows getting shorter to the face
            z = 1 - .45 * ease(30, 118, u); return .165 * z, .033 * z, .056 * z, (.62 * out, .80, -.60), .050 * z
        if u < 66 and v > 14: z = 1 - .5 * ease(-20, 66, u); return .105 * z, .027 * z, .014 * z, (.10 * out, 1, -.30), .045 * z   # crown
        if u > 0: return None
        return .12, .030, .020, (.12 * out, 1, -.45), .05                                       # nape
    if x < 250 and y > 560 and tail_near(p) < .012:
        if n[1] < -.15 and y > 620: return None                                              # the side against the thighs stays smooth, so that nothing grows together
        L = min(.165, (1112 - y) * K); return None if L < .06 else (L, .030 * min(1, L / .12), .026 * min(1, L / .16), (0, tail_way(y), -1), .056)
    if y > 960 and x < 320 and y < 1050 and n[1] > .45 and s > 90: return .075, .017, .016, (0, .35, -1), .036     # hock
    if y > 800 and not (x < 470 and y < 850): return (.085, .020, .022, (0, .55, -1), .045) if 800 < y < 870 and x > 700 and n[1] > .35 else None     # elbow
    if x > 1000 and n[1] < -.25 and s < 105: return .185, .036, .036, (0, .22, -1), .068        # chest bib
    if x > 930 and y < 640:
        crest = s < 60 and n[2] > .5
        z = 1 - .3 * ease(1080, 1180, x); return .200 * z, .038 * z, .042 if crest else .026, (0, .95, -.25) if crest else (0, .62, -.78), .066
    if x < 470 and y > 470:
        if tail_near(p) < .035 or (s < 45 and x < 300): return None
        back = n[1] > .3
        z = 1 - .35 * ease(720, 850, y); return .150 * z, .032 * z, .034 if back else .014, (0, .45, -1), .064 * z
    if n[2] < -.35 and 440 < x < 860: return .100, .028, .026, (0, .75, -.66), .055                # belly
    if math.sin(x / 41 + y / 57 + 1) + math.sin(x / 73 - y / 33) < -.15: return None        # calm coat between the clumps
    return .185, .040, .006, (0, 1, -.42), .080

TAILS = np.array([r[:3] for r in B.TAIL], float)
def tail_near(p):
    x, y, s = px(p); r = B.dense(B.TAIL); q = np.sqrt((r[:, 0] - x) ** 2 + (r[:, 1] - y) ** 2 + s ** 2) - r[:, 2]; return q.min() * K
def tail_way(y):
    cx = lambda q: np.interp(q, TAILS[:, 1], TAILS[:, 0]); return (cx(y - 20) - cx(y + 60)) / 80

# ---------- locks: curved leaves that hug the skin and lift at the tip ----------
def grow():
    B.grid((0, -.86, -.02), (.36, .92, 1.42), .008); d = solid(False)
    g = np.stack(np.gradient(d, B.H), -1); lo = B.lo.copy(); h = B.H
    def look(p):
        q = np.array([abs(p[0]), p[1], p[2]]); i = tuple(np.clip(np.round((q - lo) / h).astype(int), 0, np.array(d.shape) - 1)); m = g[i].copy()
        if i[0] == 0: m[0] = 0
        m = unit(m); val = d[i] + m.dot(q - lo - np.array(i) * h)
        if p[0] < 0: m[0] = -m[0]
        return val, m
    cells = np.argwhere(np.abs(d) < h * .6); rng.shuffle(cells); locks = []; roots = np.zeros((0, 3)); gaps = np.zeros(0)
    for c in cells:
        p = lo + c * h; val, n = look(p); p = p - n * val
        if p[0] < .018: p[0] = 0; n[0] = 0
        r = region(p, unit(n))
        if r is None: continue
        L, w, lift, flow, gap = r
        if ALPHA and p[1] < -.10 and lift > .015: L, w, lift = L * 1.22, w * 1.12, lift * 1.5                  # heavier mane
        if len(roots) and (np.linalg.norm(roots - p, axis=1) < gap).any(): continue
        roots = np.vstack([roots, p]); j = rng.uniform(.85, 1.2); L *= j if lift > .01 else rng.uniform(.7, 1.3); w *= rng.uniform(.9, 1.12); f = np.array(flow, float); f[0] += rng.uniform(-.13, .13) * (p[0] > 0); f[1] += rng.uniform(-.1, .1)
        pts, q = [], p.copy(); N = 9
        for k in range(N):
            t = k / (N - 1); val, n = look(q); q = q - n * val; pts.append((q + n * (lift * t ** 1.7 + w * (-.55 + (.95 if lift > .01 else .74) * t)), n)); f2 = f - n * f.dot(n); q = q + unit(f2) * L / (N - 1)
        u = np.linspace(0, 1, N); line = np.stack([np.polyval(np.polyfit(u, np.array([a[k] for a, _ in pts]), 3), np.linspace(0, 1, 19)) for k in range(3)], 1)
        if p[0] == 0 and abs(line[:, 0]).max() < .03: line[:, 0] = 0
        locks.append((line, unit(np.mean([b for _, b in pts], 0)), w, p, L))
    print("locks", len(locks)); return locks

PROFILE = np.interp(np.linspace(0, 1, 19), [0, .15, .32, .5, .68, .85, 1], [.55, .88, 1, .93, .68, .34, .03])
def stamp(d, locks):
    """Union of the locks into the half grid; who[] keeps the lock number, along[] how far to its tip."""
    who = np.full(d.shape, -1, np.int16); along = np.zeros(d.shape, np.float32); h, lo = B.H, B.lo
    both = [(i, l) for i, l in enumerate(locks)] + [(i, (l[0] * [-1, 1, 1], l[1] * [-1, 1, 1], *l[2:])) for i, l in enumerate(locks) if 0 < l[0][:, 0].min() < l[2] or l[0][:, 0].min() < 0]
    for i, (pts, n, w, _, _) in both:
        a = np.maximum(np.floor((pts.min(0) - w * 1.3 - lo) / h).astype(int), 0); b = np.minimum(np.ceil((pts.max(0) + w * 1.3 - lo) / h).astype(int), d.shape)
        if (b <= a).any(): continue
        s = tuple(slice(p, q) for p, q in zip(a, b)); P = np.stack([B.X[s], B.Y[s], B.Z[s]], -1); best = np.full(P.shape[:3], 9., np.float32); at = np.zeros_like(best)
        for k in range(len(pts) - 1):
            ab = pts[k + 1] - pts[k]; v = P - pts[k]; t = np.clip((v @ ab) / ab.dot(ab), 0, 1); q = v - t[..., None] * ab
            r = (PROFILE[k] + (PROFILE[k + 1] - PROFILE[k]) * t) * w; o = q @ n; side = np.sqrt(np.maximum((q * q).sum(-1) - o * o, 0))
            e = (np.sqrt(side ** 2 + (o * 2.5) ** 2) - r) * .55; m = e < best; best = np.where(m, e, best); at = np.where(m, (k + t) / (len(pts) - 1), at)
        old = d[s]; win = best < old; who[s] = np.where(win, i, who[s]); along[s] = np.where(win, at, along[s]); d[s] = B.melt(old, best, .007)
    return who, along

# ---------- colour ----------
def rgb(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
SADDLE, GREY, FLANK, CREAM, RUST, BLACK, PINK = map(rgb, ("43444f", "74757f", "a5a3a6", "ece2d3", "a98a72", "25252b", "8f6d69"))
ALPHA = "alpha" in sys.argv
if ALPHA: SADDLE, GREY, FLANK, CREAM, RUST, BLACK, PINK = map(rgb, ("2a2930", "46434c", "666068", "a0948c", "6e4a3a", "151518", "5e4040"))
def mix(a, b, t): return a + (b - a) * np.asarray(t)[..., None]
def paint(P, N, who, along, locks, inside, tooth):
    seed = np.array([l[0][5] for l in locks]); has = who >= 0; Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); s0 = seed[np.maximum(who, 0)]; s0 = np.abs(s0) * [1, 0, 0] + s0 * [0, 1, 1]
    Q = np.where(has[:, None], Q * .3 + s0 * .7, Q); x, y, s = px(Q); u, v = headuv(x, y); X_, Y_, S_ = px(P); u1, v1 = headuv(X_, Y_)
    top = np.interp(x, [200, 400, 700, 900, 1050, 1200], [440, 318, 298, 288, 262, 170])           # line of the back
    t = (y - top) / 440 - .22 * np.exp(-((x - 350) / 120) ** 2) * ease(500, 640, y)              # the thigh stays grey further down
    c = mix(np.broadcast_to(SADDLE, P.shape), GREY, ease(.10, .30, t)); c = mix(c, FLANK, ease(.34, .62, t)); c = mix(c, CREAM, ease(.70, .95, t))
    c = mix(c, CREAM, ease(1010, 1130, x) * ease(430, 560, y))                                     # chest
    leg = ease(800, 1000, y); c = mix(c, CREAM, leg)
    c = mix(c, RUST, .35 * np.exp(-((y - 800) / 90) ** 2) * (np.asarray(s) > 70))                    # warm band on the elbow and thigh
    shin = ease(780, 900, Y_) * (1 - ease(1110, 1215, Y_)); c = mix(c, GREY, .62 * shin * ease(-.1, .8, -.75 * N[:, 1] + .6 * np.sign(P[:, 0]) * N[:, 0]))   # grey down the front of the legs
    tail = (x < 262) & (y > 520); k = np.flatnonzero(tail); R = B.dense(B.TAIL, 3); tail[k] = (np.sqrt((x[k, None] - R[:, 0]) ** 2 + (y[k, None] - R[:, 1]) ** 2 + s[k, None] ** 2) - R[:, 2]).min(1) * K < .03
    c = np.where(tail[:, None], mix(mix(np.broadcast_to(SADDLE, P.shape), GREY, ease(560, 700, y) * (1 - ease(820, 960, y))), BLACK, ease(900, 1010, y)), c)
    # head
    h = ease(-95, -20, u) * ease(-235, -190, v) * (x > 1100)
    f = mix(np.broadcast_to(GREY, P.shape), SADDLE, ease(30, 95, v) * (1 - ease(110, 160, u)))
    f = mix(f, SADDLE, .85 * (1 - ease(-40, 70, u)) * ease(-25, 30, v))
    f = mix(f, CREAM, ease(-5, -42, v) * ease(-60, 0, u)); f = mix(f, CREAM, ease(-150, -190, v))
    f = mix(f, GREY, .75 * (1 - ease(12, 34, s)) * ease(150, 190, u1) * ease(-30, 0, v1))            # bridge of the nose
    f = mix(f, CREAM, .38 * np.exp(-((u1 - 128) / 20) ** 2 - ((v1 - 70) / 12) ** 2 - ((S_ - 60) / 26) ** 2))        # brow spot
    c = mix(c, f, h)
    c = c * (np.where(has, .80 + .34 * ease(0, .95, along), .92))[:, None]                          # roots darker, tips lighter
    # small parts, by true position
    e = np.sqrt((u1 - B.EYE[0]) ** 2 + (v1 - B.EYE[1]) ** 2 + (S_ - B.EYE[2]) ** 2); c = mix(c, BLACK, 1 - ease(33.5, 38, e))
    tear = np.hypot(u1 - 186, (v1 - 8) * 1.8) ; c = mix(c, BLACK, .55 * (1 - ease(8, 26, tear)) * (S_ > 25))
    gap = v1 - lipv(u1); mouth = u1 > CUT_U - 28
    L = B.dense(B.LIPS, 8); lip = np.min(np.hypot(u1[:, None] - L[:, 0], v1[:, None] - L[:, 1]), 1); c = mix(c, BLACK, (1 - ease(4.5, 7.5, lip)) * (X_ > 1250))
    c = np.where((inside * mouth)[:, None] > 0, np.where((np.abs(gap) < 14)[:, None], rgb('8a3f45'), c), c); c = np.where((tooth & mouth)[:, None], rgb('f7f1e2'), c)
    o = B.NOSE; k = np.sqrt(((u1 - o[0] - 2) / (o[3] + 3)) ** 2 + ((v1 - o[1]) / (o[4] + 4)) ** 2 + (S_ / (o[5] + 3)) ** 2); c = mix(c, BLACK, (1 - ease(.98, 1.08, k)) * ease(302, 312, u1))
    a, b = B.P(*B.EAR["base"]), B.P(*B.EAR["tip"]); ax = b - a; q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - a; et = q @ ax / ax.dot(ax); off = np.linalg.norm(q - et[:, None] * ax, axis=1) / K
    m = np.stack([np.sign(P[:, 0]) * N[:, 0], N[:, 1]], 1) @ np.array([.72, -.69]); ear = ease(.22, .45, et) * (1 - ease(62, 88, off)) * ease(50, 80, v1)
    inner = ease(.1, .5, m) * (off < 95) * ease(.18, .3, et)
    c = mix(c, mix(np.broadcast_to(mix(GREY, SADDLE, .6), P.shape), SADDLE, ease(.5, .95, et)), ear); c = mix(c, PINK, inner * (1 - ease(26, 48, off))); c = mix(c, CREAM, .7 * inner * (1 - ease(.2, .55, et)) * (1 - ease(30, 55, off))); c = mix(c, BLACK, .8 * ease(.86, 1.0, et) * (off < 60) * (v1 > 60))
    for x0, s0 in B.PAWS:
        for f0, o0 in ((40, -14), (40, 14), (20, -36), (20, 36)):
            k = np.sqrt(((X_ - x0 - f0 - 38) / 13) ** 2 + ((Y_ - 1262) / 13) ** 2 + ((S_ - s0 - o0) / 11) ** 2); c = mix(c, BLACK, 1 - ease(.9, 1.15, k))
    c = c * (1 - .16 * ease(.2, .95, -N[:, 2]))[:, None]
    return np.clip(c, 0, 1)

def skin(name, d, who, along, locks, bare, outer):
    """outer: the head before the mouth was cut, to know what lies inside it."""
    h, lo = B.H, B.lo.copy(); full = np.concatenate([d[:0:-1], d]); B.lo = np.array([-(d.shape[0] - 1) * h, lo[1], lo[2]]); o = B.mesh(name, full); B.lo = lo
    n = len(o.data.vertices); P = np.empty(n * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
    E = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); lab = np.arange(n)
    while True:                                                                      # loose specks: keep the largest piece
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); new = lab.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); new = new[new]
        if (new == lab).all(): break
        lab = new
    main = lab == np.bincount(lab).argmax()
    if not main.all():
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[k] for k in np.flatnonzero(~main)], context="VERTS"); bm.to_mesh(o.data); bm.free()
        n = len(o.data.vertices); P = np.empty(n * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); E = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    cnt = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]
    def even(v): return np.stack([np.bincount(E[:, 0], v[E[:, 1], k], n) + np.bincount(E[:, 1], v[E[:, 0], k], n) for k in range(3)], 1) / cnt
    for step in (.5, -.52) * 8: P = P + (even(P) - P) * step                          # takes out the steps of the grid, keeps the volume
    o.data.vertices.foreach_set("co", P.ravel()); o.data.update()
    N = np.empty(n * 3); o.data.vertices.foreach_get("normal", N); N = N.reshape(-1, 3)
    i = np.clip(np.round((np.abs(P) * [1, 0, 0] + P * [0, 1, 1] - lo) / h).astype(int), 0, np.array(d.shape) - 1); w, a, deep = who[tuple(i.T)], along[tuple(i.T)], outer[tuple(i.T)]
    X_, Y_, S_ = px(P); u, v = headuv(X_, Y_); gap = v - lipv(u); tooth = np.zeros(n, bool)
    for u0, s0, z, way in ((308, 27, 27, -1), (276, 34, 14, -1), (252, 37, 13, -1), (298, 25, 22, 1), (264, 32, 11, 1)): tooth |= (np.hypot(u - u0, S_ - s0) < 11) & (way * gap > 2.5) & (deep < -4 * K) & ((way < 0) == (name == "body"))
    c = np.broadcast_to(np.array([.15, .15, .16]), P.shape) if bare else paint(P, N, w, a, locks, deep < -6 * K, tooth)
    seed = np.array([l[0][5] for l in locks]); s0 = seed[np.maximum(w, 0)]; s0 = np.c_[np.where(P[:, 0] < 0, -1, 1) * np.abs(s0[:, 0]), s0[:, 1:]]       # each lock follows the bones at its root
    o.data.attributes.new("Root", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.where((w >= 0)[:, None], s0, P).astype(np.float32).ravel())
    for _ in range(2): c = c * .4 + even(c) * .6
    o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c, np.ones(n)].astype(np.float32).ravel())
    return o

def eyes():
    out = []; e = B.EYE; look = math.radians(B.LOOK)
    for s in (-1, 1):
        at = B.P(B.HEAD_O[0] + e[0] * B.HEAD_A[0] + e[1] * B.HEAD_A[1], B.HEAD_O[1] + e[0] * B.HEAD_A[1] - e[1] * B.HEAD_A[0], e[2] * s)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=e[3] * K, location=at); o = bpy.context.object; bpy.ops.object.shade_smooth()
        P = np.array([v.co for v in o.data.vertices]) / (e[3] * K); f = unit((s * math.sin(look) * .9, -math.cos(look), -.10)); r = np.degrees(np.arccos(np.clip(P @ f, -1, 1)))
        c = mix(np.broadcast_to(rgb("ff4a24" if ALPHA else "f2b632"), P.shape), rgb("9c1208" if ALPHA else "b96a14"), ease(26, 46, r)); c = mix(c, BLACK * .3, 1 - ease(17, 20, r)); c = mix(c, BLACK * .4, ease(48, 53, r))
        g = np.degrees(np.arccos(np.clip(P @ unit(f + np.array([.26, 0, .12])), -1, 1))); c = mix(c, np.ones(3), 1 - ease(7, 10, g))
        o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c, np.ones(len(P))].astype(np.float32).ravel()); out.append(o)
    return out

def material(name, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = rough
    a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Col"; t.links.new(a.outputs["Color"], b.inputs["Base Color"]); return m

if __name__ == "__main__":
    bare = "clay" in sys.argv; tag = "clay_" if bare else "alpha_" if ALPHA else "fur_"
    bpy.ops.wm.read_factory_settings(use_empty=True); locks = grow(); parts = []
    B.grid((0, -.88, -.03), (.36, .92, 1.44), .0044); d = solid(); outer = d.copy(); who, along = stamp(d, locks); top, low = jaws(d); outer = np.minimum(outer, d)
    parts = [skin("body", top, who, along, locks, bare, outer), skin("jaw", low, who, along, locks, bare, outer), skin("uncut", outer, who, along, locks, True, outer)]; parts.pop().hide_render = True      # "uncut": the skin before the mouth was split, for smooth shading over the cut
    m = material("fur", .85)
    for o in parts: o.data.materials.append(m)
    m = material("eye", .2)
    for o in eyes(): o.data.materials.append(m)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + "/%swolf.blend" % tag)
    print("OK", sum(len(o.data.vertices) for o in parts))
