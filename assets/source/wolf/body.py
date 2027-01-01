"""Wolf, step 1: the bare body as one solid, measured on a public-domain photo of a grey wolf standing side on
(Wikimedia Commons, Yellowstone National Park, file 16239820971). All tables are pixels of that picture: x forward, y down, soles at 1275.
1 px = 1.15 mm. Used by fur.py and rig.py."""
import bpy, sys, math, os
import numpy as np
try: import openvdb as vdb
except ImportError: import pyopenvdb as vdb
HERE = os.path.dirname(os.path.abspath(__file__)); K = 0.00115; SOLE = 1275; MID = 800
H = 0.007
# --- tables ---
#        x    top  bottom halfwidth
TRUNK = [(165, 500, 620, 45), (210, 418, 670, 85), (300, 345, 705, 120), (400, 316, 715, 132), (500, 300, 725, 138), (600, 297, 748, 148),
         (700, 298, 775, 160), (800, 286, 793, 168), (900, 283, 795, 170), (1000, 285, 778, 155), (1060, 330, 740, 125)]
BREAST = (1018, 580, 0, 150, 172, 138)
#        x    y   r(in side view) r(across)
NECK = [(950, 522, 205, 152), (1060, 466, 200, 146), (1160, 390, 183, 136), (1240, 318, 152, 122)]
TAIL = [(222, 470, 34, 38), (170, 565, 48, 42), (165, 700, 58, 50), (185, 840, 62, 54), (202, 960, 48, 42), (214, 1050, 26, 24), (222, 1106, 15, 15)]
#        x    y   r   r across, sideways offset
FORE = [(955, 430, 80, 40, 118), (1005, 560, 100, 58, 112), (935, 675, 92, 60, 104), (892, 780, 62, 48, 92), (886, 900, 46, 38, 88), (886, 1010, 40, 35, 85), (884, 1060, 40, 36, 84), (880, 1130, 31, 30, 84), (882, 1205, 34, 34, 86)]
HIND = [(305, 520, 108, 62, 84), (330, 630, 128, 76, 96), (372, 740, 105, 66, 96), (345, 840, 78, 50, 98), (304, 940, 52, 38, 96), (272, 1030, 42, 32, 94), (284, 1100, 33, 28, 94), (322, 1200, 32, 30, 95)]
PAWS = [(905, 86), (365, 95)]
# The head has its own axis, from between the ears to the nose tip: u forward, v up, in the same pixels.
HEAD_O, HEAD_A = (1260, 200), (0.810, 0.586)
#        u   top  bottom halfwidth  (cuts across the axis)
HEAD = [(-60, 40, -170, 95), (-20, 84, -190, 120), (30, 102, -190, 134), (80, 101, -182, 136), (120, 86, -165, 124), (155, 58, -148, 98), (190, 40, -138, 76),
        (235, 27, -130, 62), (285, 16, -122, 55), (340, 6, -112, 52)]
RUFF = [(5, -80, 100, 85, 120, 82), (72, -100, 78, 72, 78, 60)]      # cheek fur: u, v, sideways, radii along, up, across
LIPS = [(198, -112), (214, -104), (235, -96), (265, -84), (300, -76), (345, -68)]
EYE = (156, 22, 68, 27); LOOK = 42      # u, v, sideways, radius; degrees the eye turns outward
BROW = (148, 58, 62, 52, 13, 20)       # u, v, sideways, radii along the slit, up, out
NOSE = (318, -6, 0, 23, 21, 31)
EAR = dict(base=(1262, 200, 98), tip=(1298, 40, 134), width=74, thick=30)

def P(px, py, side=0.0): return np.array([side * K, -(px - MID) * K, (SOLE - py) * K])
lo = np.array([-0.36, -0.92, -0.03]); hi = np.array([0.36, 0.92, 1.5])
def grid(a, b, h):
    global X, Y, Z, AX, U, W, lo, H
    lo, H = np.array(a, float), h; n = np.ceil((np.array(b) - lo) / h).astype(int)
    X, Y, Z = [g.astype(np.float32) for g in np.meshgrid(*[lo[i] + np.arange(n[i]) * h for i in range(3)], indexing="ij")]
    AX = np.abs(X)  # both sides at once
    px, py = -Y / K + MID - HEAD_O[0], SOLE - Z / K - HEAD_O[1]
    U, W = px * HEAD_A[0] + py * HEAD_A[1], px * HEAD_A[1] - py * HEAD_A[0]  # head axes, pixels

def melt(a, b, k):
    h = np.maximum(0, k - np.abs(a - b)) / k
    return np.minimum(a, b) - h * h * k * 0.25
def carve(a, b, k): return -melt(-a, b, k)
def smooth(xs, vs, x):
    """Monotone-ish cubic through the table."""
    xs = np.array(xs, float); vs = np.array(vs, float); m = np.gradient(vs, xs)
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); d = xs[i + 1] - xs[i]; t = np.clip((x - xs[i]) / d, 0, 1)
    return (2*t**3-3*t**2+1)*vs[i] + (t**3-2*t**2+t)*d*m[i] + (-2*t**3+3*t**2)*vs[i+1] + (t**3-t**2)*d*m[i+1]
def dense(points, k=6):
    points = np.array(points, float); t = np.arange(len(points)); u = np.linspace(0, len(points) - 1, (len(points) - 1) * k + 1)
    return np.stack([smooth(t, points[:, c], u) for c in range(points.shape[1])], 1)

def trunk():
    x = -Y / K + MID; t = [r[0] for r in TRUNK]
    top, bot, w = [smooth(t, [r[c] for r in TRUNK], np.clip(x, t[0], t[-1])) for c in (1, 2, 3)]
    zt, zb = (SOLE - top) * K, (SOLE - bot) * K; mid, h, w = (zt + zb) / 2, (zt - zb) / 2, w * K
    # egg: the ribs are widest a little above the middle
    v = (Z - mid) / h; q = np.sqrt((AX / (w * (1 - 0.10 * v * v + 0.05 * v))) ** 2 + v ** 2)
    d = (q - 1) * np.minimum(w, h) * 0.9
    out = np.maximum(np.maximum(t[0] - x, x - t[-1]), 0) * K
    return melt(np.where(out > 0, np.sqrt(np.maximum(d, 0) ** 2 + out ** 2), d), egg(*BREAST), 0.09)

def chain(rows, mirrored):
    """Tube through rows of (x, y, r in side view, r across[, sideways])."""
    d = np.full(X.shape, 9.0, np.float32); rows = dense(rows, 14 if not mirrored else 10)
    sx = AX if mirrored else X
    for a, b in zip(rows[:-1], rows[1:]):
        pa, pb = P(a[0], a[1], a[4] if mirrored else 0), P(b[0], b[1], b[4] if mirrored else 0); ab = pb - pa
        t = np.clip(((Y - pa[1]) * ab[1] + (Z - pa[2]) * ab[2]) / (ab[1] ** 2 + ab[2] ** 2), 0, 1)
        r, s = (a[2] + (b[2] - a[2]) * t) * K, (a[3] + (b[3] - a[3]) * t) * K
        q = np.sqrt((Y - pa[1] - ab[1] * t) ** 2 + (Z - pa[2] - ab[2] * t) ** 2 + ((sx - pa[0] - ab[0] * t) * r / s) ** 2)
        d = np.minimum(d, (q - r) * np.minimum(1, s / r))
    return d

def hegg(u, v, side, along, up, across, turn=0):
    a = math.radians(turn); f, g = U - u, W - v; f, g = f * math.cos(a) - g * math.sin(a), f * math.sin(a) + g * math.cos(a)
    return (np.sqrt((f / along) ** 2 + (g / up) ** 2 + ((AX / K - side) / across) ** 2) - 1) * min(along, up, across) * K

def egg(px, py, side, along, up, across, pitch=0):
    c = P(px, py, side); a = math.radians(pitch); f = -(Y - c[1]); u = Z - c[2]
    f, u = f * math.cos(a) - u * math.sin(a), f * math.sin(a) + u * math.cos(a)
    return (np.sqrt((f / (along * K)) ** 2 + (u / (up * K)) ** 2 + ((AX - c[0]) / (across * K)) ** 2) - 1) * min(along, up, across) * K

def ear(e, inset=0):
    a, b = P(*e["base"]), P(*e["tip"]); ab = b - a; L = np.linalg.norm(ab); ax = ab / L
    v = [AX - a[0], Y - a[1], Z - a[2]]; t = sum(v[i] * ax[i] for i in range(3)) / L
    face = np.array([0.72, -0.69, 0.0]); face -= ax * face.dot(ax); face /= np.linalg.norm(face); wide = np.cross(ax, face)
    p = sum(v[i] * wide[i] for i in range(3)); q = sum(v[i] * face[i] for i in range(3))
    tc = np.clip(t, 0, 1); w = e["width"] * K * np.maximum(1 - tc ** 2, 0.004) ** 0.75; h = e["thick"] * K * (1.2 - 0.75 * tc) * np.sqrt(1.02 - tc ** 8)
    body = (np.sqrt((p / w) ** 2 + (q / h) ** 2) - 1) * np.minimum(w, h)
    body = np.maximum(body, (np.abs(t - 0.48) - 0.48) * L)
    hole = (np.sqrt((p / (w * 0.74)) ** 2 + ((q - h * 1.0) / (h * 1.15)) ** 2) - 1) * np.minimum(w, h) * 0.7
    hole = carve(hole, (t - 0.12) * L, 0.03); hole = np.maximum(hole, (t - 0.96) * L)
    return carve(body, hole, 0.012)

def paw(px, side):
    d = egg(px - 8, 1238, side, 48, 36, 40)
    for f, s, r in ((40, -14, 27), (40, 14, 27), (20, -36, 24), (20, 36, 24)):
        toe = melt(egg(px + f, 1250, side + s, 32, r, 17, 18), egg(px + f - 22, 1236, side + s * 0.9, 30, 22, 17, 25), 0.012)
        d = melt(d, toe, 0.008)
    return np.maximum(d, -Z)

def head():
    t = [r[0] for r in HEAD]; top, bot, w = [smooth(t, [r[c] for r in HEAD], np.clip(U, t[0], t[-1])) for c in (1, 2, 3)]
    cap = np.sqrt(np.maximum(1 - (np.maximum(U - 290, 0) / 53) ** 2 - (np.maximum(-10 - U, 0) / 52) ** 2, 0.02)); w = w * cap          # rounded end of the muzzle
    mid, h = (top + bot) / 2, (top - bot) / 2 * cap; v = (W - mid) / h; c = np.clip(v, -1, 1)
    snout = np.clip((U - 130) / 90, 0, 1)
    w = w * (1 - 0.05 * c - (snout * 0.2 + 0.22 * np.exp(-((U - 160) / 45) ** 2)) * c)          # the muzzle is narrow on top and full at the lips
    q = ((AX / K / np.maximum(w, 5)) ** 2.35 + np.abs(v) ** 2.35) ** (1 / 2.35)
    d = (q - 1) * np.minimum(w, h) * 0.85
    out = np.maximum(np.maximum(t[0] - U, U - t[-1]), 0)
    d = np.where(out > 0, np.sqrt(np.maximum(d, 0) ** 2 + out ** 2), d) * K
    for r in RUFF: d = melt(d, hegg(*r, 20), 0.05)
    # eye axes: out of the eye, along the slit (back and outward), up
    s, c = math.sin(math.radians(LOOK)), math.cos(math.radians(LOOK)); f, g, m = U - EYE[0], W - EYE[1], AX / K - EYE[2]
    out, along = f * c + m * s, m * c - f * s
    f, g2, m = U - BROW[0], W - BROW[1], AX / K - BROW[2]; o2, a2 = f * c + m * s, m * c - f * s
    d = melt(d, (np.sqrt((a2 / BROW[3]) ** 2 + (g2 / BROW[4]) ** 2 + (o2 / BROW[5]) ** 2) - 1) * BROW[4] * K, 0.045)
    d = carve(d, (np.sqrt(((out - 20) / 24) ** 2 + (along / 34) ** 2 + (g / 21) ** 2) - 1) * 21 * K, 0.02)      # socket
    d = melt(d, ear(EAR), 0.022)
    return melt(d, hegg(*NOSE), 0.012)

LIPCUT = True
def face(d):
    s, c = math.sin(math.radians(LOOK)), math.cos(math.radians(LOOK)); f, g, m = U - EYE[0], W - EYE[1], AX / K - EYE[2]
    out, along = f * c + m * s, m * c - f * s
    line = np.full(U.shape, 999.0, np.float32); L = dense(LIPS, 5)
    for a, b in zip(L[:-1], L[1:]):
        ab = b - a; s = np.clip(((U - a[0]) * ab[0] + (W - a[1]) * ab[1]) / ab.dot(ab), 0, 1)
        line = np.minimum(line, np.hypot(U - a[0] - ab[0] * s, W - a[1] - ab[1] * s))
    if LIPCUT: d = carve(d, np.maximum((line - 3.8) * K, -(d + 9 * K)), 0.008)                          # lips
    d = carve(d, hegg(339, -7, 15, 11, 7, 7, 0), 0.004)                                      # nostrils
    # eyelids: a rim round the eye, closed to an almond
    ball = (np.sqrt(out ** 2 + along ** 2 + g ** 2) - EYE[3] - 5) * K
    slit = (np.sqrt((along / 27) ** 2 + (g / 18) ** 2) - 1) * 18 * K
    return melt(d, carve(ball, np.maximum(slit, -out * K), 0.005), 0.01)

def mesh(name, d, x=0.0):
    g = vdb.FloatGrid(1.0); g.copyFromArray(d.astype(np.float32)); 
    pts, tris, quads = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata((pts * H + lo).tolist(), [], tris.tolist() + quads[:, ::-1].tolist()); me.update()
    me.flip_normals() if me.polygons and sum(p.normal.z * p.center.z for p in me.polygons) < 0 else None
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

PARTS = [("trunk", trunk, 0), ("neck", lambda: chain(NECK, False), 0.08), ("head", head, 0.085),
         ("fore", lambda: chain(FORE, True), 0.03), ("hind", lambda: chain(HIND, True), 0.035),
         ("paws", lambda: np.minimum(paw(*PAWS[0]), paw(*PAWS[1])), 0.02), ("tail", lambda: chain(TAIL, False), 0.03)]
