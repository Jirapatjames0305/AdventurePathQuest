"""Kraken, the sea king: a giant octopus that wears the broken bow of a ship as its crown and carries the anchor.
The eight tentacles are not legs with a knee: a pose gives each one a curve and the bones are laid along it (see `apply`)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
OUT = start()[0]
RED, WINE, VIOLET, NIGHT, PINK, CUP, MOUTH, RUNE = map(rgb, ("c22c46", "861d45", "5b2c8c", "33195c", "f3b3ae", "ffd9c6", "4a0f24", "35ecd6"))
OAK, PALE, TAR, GOLD, GOLD2, IRON, RUST, ROPE, SAIL, STRIPE = map(rgb, ("9a6238", "c8925a", "4a2b1c", "ffc93c", "b9731a", "55687a", "9a5a3a", "d9b67c", "f4e8cd", "2f9fa8"))
S2 = ((1, "L"), (-1, "R"))

# ---------- the tentacles: number -> degrees from the front; rows of (outwards, sideways, up, radius) ----------
AZ = {1: 25, 2: 69, 3: 113, 4: 156}
ROWS = [(.28, 0, .68, .235), (.62, 0, .57, .205), (.94, .02, .32, .160), (1.24, .0, .150, .122), (1.48, -.04, .100, .090), (1.655, -.05, .125, .067), (1.745, -.02, .225, .050), (1.70, .02, .315, .038), (1.615, .035, .305, .029), (1.60, .03, .245, .018)]
JOINT = (0, .34, .67, .97, 1.23, 1.45)               # where the five bones begin along the curve, and where the last ends
def polar(k, i, q): a = math.radians(AZ[k]) * i; return np.array([q[0] * math.sin(a) + q[1] * math.cos(a) * i, -q[0] * math.cos(a) + q[1] * math.sin(a) * i, q[2]])
class Arm:
    """Centre line of a tentacle at rest: points, radius, length so far, and which way its back faces."""
    def __init__(t, k, i):
        r = spline(ROWS, 9); t.p = np.array([polar(k, i, q) for q in r]); t.r = r[:, 3]; t.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t.p, axis=0), axis=1))]; t.d = np.array([unit(q) for q in np.gradient(t.p, axis=0)]); u = np.array([0, 0, 1.]); t.u = []
        for d in t.d: u = unit(u - d * (u @ d)); t.u.append(u)
        t.u = np.array(t.u); t.w = np.cross(t.d, t.u)
    def on(t, s): return [np.array([np.interp(s, t.s, q[:, j]) for j in range(3)]) for q in (t.p, t.d, t.u, t.w)] + [np.interp(s, t.s, t.r)]
    def near(t, P):
        """For every point: distance to the line in radii, length along it, share of the back (1) or of the underside (-1)."""
        out = []
        for a in range(0, len(P), 20000):
            q = P[a:a + 20000]; j = np.argmin(((q[:, None] - t.p[None]) ** 2).sum(-1), 1); v = q - t.p[j]; al = np.einsum("ij,ij->i", v, t.d[j]); v = v - al[:, None] * t.d[j]; l = np.linalg.norm(v, axis=1); out.append(np.c_[l / t.r[j], t.s[j] + al, np.einsum("ij,ij->i", v, t.u[j]) / np.maximum(l, 1e-6), l - t.r[j]])
        return np.vstack(out).T
ARMS = {"%d%s" % (k, n): Arm(k, i) for k in AZ for i, n in S2}; LONG = ARMS["1L"].s[-1]

# ---------- body ----------
s = Sculpt((0, -1.8, -.02), (1.84, 1.76, 2.2), .0085)
s.add(ball((0, .13, 1.50), (.655, .70, .645), (14, 0, 0), 2.1), "head"); s.add(ball((0, -.08, 1.10), (.56, .555, .42)), "head", .22); s.add(ball((0, .0, .74), (.47, .47, .30)), "head", .22)
s.add(ball((.40, .30, 1.42), (.30, .34, .40)), "head", .12); s.add(ball((.36, -.44, .98), (.19, .16, .16)), "head", .10)      # back of the mantle, cheeks
for k in AZ:
    t = ARMS["%dL" % k]; s.add(tube([(*p, r) for p, r in zip(t.p, t.r)], 1), "arm", .13)
    for j in range(13):                                                                                                       # two rows of suckers
        at = .47 + (LONG - .56) * (j / 12) ** .92; p, d, u, w, r = t.on(at)
        for q in (-1, 1):
            a = math.radians(33) * q; o = -u * math.cos(a) + w * math.sin(a); c = p + o * r * .98; R = r * .36 + .004; n = [ball(c + o * R * h, R * v) for h, v in ((.05, 1), (.72, .62))]; s.add(n[0], "cup", .010); s.cut(n[1], .006, "well")
    for j in range(7):                                                                                                        # warts along the back
        p, d, u, w, r = t.on(.44 + .145 * j); a = math.radians((-1) ** j * (16 + 9 * (j % 3))); o = u * math.cos(a) + w * math.sin(a); s.add(ball(p + o * r * .96, r * (.20 + .06 * (j % 2))), "wart", .025)
for c, r in (((.50, -.10, 1.72), .06), ((.62, .16, 1.55), .075), ((.60, .02, 1.30), .05), ((.47, .52, 1.62), .07), ((.24, .74, 1.46), .08), ((.52, .50, 1.30), .055), ((.10, .77, 1.70), .055), ((.34, .66, 1.22), .05), ((.0, .75, 1.24), .06)):
    val, n, _ = s.look(np.array(c)); s.add(ball(np.array(c) - n * val, r), "wart", .035)
s.add(tube([(.035, -.700, 1.255, .060), (.16, -.700, 1.305, .092), (.33, -.625, 1.405, .098), (.49, -.475, 1.515, .070), (.57, -.36, 1.58, .03)]), "brow", .035)
s.add(tube([(.0, -.665, 1.20, .055), (0, -.655, 1.31, .06)]), "head", .05)
s.add(tube([(.10, -.62, 1.05, .035), (.26, -.62, .99, .045), (.40, -.55, 1.03, .025)]), "head", .05)                           # fold under the eye
EYE, LOOK, R = (.262, -.555, 1.205), (.26, -.96, .03), .142; socket(s, EYE, R, LOOK, "rim", 1.03, .86, 16, 1.17)
s.add(tube([(0, -.60, 1.01, .055), (.11, -.60, .985, .05), (.175, -.575, .90, .045), (.13, -.565, .80, .045), (0, -.575, .765, .05)]), "lip", .05)
s.cut(ball((0, -.62, .885), (.125, .22, .095)), .02, "mouth")
axis = [np.arange(q) * s.h + s.lo[j] for j, q in enumerate(s.D.shape)]; X, Y, Z = np.meshgrid(*[a.astype(np.float32) for a in axis], indexing="ij", sparse=True)
s.D += .0035 * (np.sin(X * 21 + 2 * np.sin(Z * 9)) * np.sin(Y * 19 + 1) * np.sin(Z * 23 + 2 * np.sin(Y * 7))) * np.clip((Z - .2) / .3, 0, 1)      # skin that is not quite even

def paint(k):
    P = np.abs(k.P) * [1, 0, 0] + k.P * [0, 1, 1]; x, y, z = P.T; T = k.tag; N = [ARMS["%dL" % q].near(P) for q in AZ]; best = np.argmin([q[3] for q in N], 0); far, along, back, _ = [np.choose(best, [q[i] for q in N]) for i in range(4)]
    is_arm = ease(.12, .42, along) * ease(1.5, 1.2, far); t = np.clip(along / LONG, 0, 1); n = len(z)
    c = mix(flat(WINE, n), RED, ease(.75, 1.25, z)); c = mix(c, VIOLET, .75 * ease(1.55, 2.0, z + .25 * y) + .35 * ease(.3, .8, y) * ease(1.0, 1.5, z)); c = mix(c, RED * 1.15, .5 * (T == "head") * ease(.52, .3, np.hypot(x - .2, z - 1.05)) * (y < -.2))
    a = mix(flat(WINE * 1.15, n), VIOLET, ease(.24, .56, t)); a = mix(a, NIGHT, .75 * ease(.62, .95, t)); c = mix(c, a, is_arm)
    m = np.sin(x * 11 + 2.2 * np.sin(z * 6 + y * 4)) * np.sin(y * 10 + 2 * np.sin(x * 7)) * np.sin(z * 9 + 1.7 * np.sin(y * 6)); c = mix(c, NIGHT * .6 + WINE * .5, .42 * ease(.22, .42, m) * (T != "rim")); c = mix(c, c * 1.45 + .02, .5 * ease(-.30, -.52, m))      # big soft blotches
    c = mix(c, RED * .7 + PINK * .25, (T == "wart") * (.75 - .35 * ease(.3, .9, t) * is_arm)); under = is_arm * ease(-.30, -.52, back) * ease(.16, .30, t); c = mix(c, mix(flat(PINK, n), PINK * .55 + VIOLET * .5, ease(.6, 1, t)), under)
    c = np.where((T == "cup")[:, None], mix(flat(CUP, n), CUP * .75 + VIOLET * .25, ease(.6, 1, t)), c); c = np.where((T == "well")[:, None], RED * .55 + PINK * .35, c)
    c = mix(c, NIGHT * .65 + WINE * .35, (T == "brow") * (.55 + .4 * ease(.2, .8, k.N[:, 2]))); c = np.where((T == "rim")[:, None], WINE * .45, c); c = np.where((T == "lip")[:, None], WINE * .8, c); c = np.where((T == "mouth")[:, None], mix(flat(MOUTH, n), MOUTH * .3, ease(-.62, -.45, y)), c)
    for _ in range(3): P2 = k.near(k.P)
    rise = np.einsum("ij,ij->i", k.P - P2, k.N); c = c * (1 + np.clip(rise * 900, -.25, .22))[:, None]
    return c * (1 - .25 * ease(.1, .95, -k.N[:, 2]) * (1 - under))[:, None]
BONES = lambda n: ["arm%s%d" % (n, j) for j in range(1, 6)]
def along_bones(s_, soft=.13):
    left = np.ones(len(s_)); out = []
    for j in range(5): nxt = ease(JOINT[j + 1] - soft, JOINT[j + 1] + soft, s_) if j < 4 else np.zeros(len(s_)); out.append(left * (1 - nxt)); left = left * nxt
    return out
def flesh(P):
    N = {n: a.near(P) for n, a in ARMS.items()}; D = np.array([v[3] for v in N.values()]); share = np.exp(-(D - D.min(0)) / .035); share /= share.sum(0); W = {}; rest = np.ones(len(P))
    for (n, v), q in zip(N.items(), share):
        on = q * ease(.02, .34, v[1]) * ease(.30, .12, v[3]); rest = rest - on
        for b, w in zip(BONES(n), along_bones(v[1])): W[b] = on * w
    up = ease(.72, 1.0, P[:, 2]); top = ease(1.36, 1.72, P[:, 2] + .35 * P[:, 1]); brow = .9 * ease(.17, .07, np.linalg.norm(np.abs(P) * [1, 0, 0] + P * [0, 1, 1] - [.26, -.68, 1.40], axis=1) - .06); jaw = ease(.86, .80, P[:, 2]) * ease(-.46, -.56, P[:, 1]) * ease(.24, .14, np.abs(P[:, 0])) * ease(.62, .70, P[:, 2])
    W["belly"] = rest * (1 - up) * (1 - jaw); W["jaw"] = rest * jaw; h = rest * up * (1 - jaw); W["mantle"] = h * top; W["head"] = h * (1 - top) * (1 - brow); W["brow.L"] = h * (1 - top) * brow * (P[:, 0] >= 0); W["brow.R"] = h * (1 - top) * brow * (P[:, 0] < 0); return W
parts = [Skin("body", s, paint, flesh, 21000, focus=((0, -.60, 1.12), .62, .9), ease_w=4, even=5)]; axes = {}

# ---------- face ----------
plain_globe = kit.globe; kit.globe = lambda c, r, a=14, b=9: plain_globe(c, r, a * 2, b * 2)                                 # he is big on the screen: finer eyes
for i, n in S2:
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "head", ("ffd21f", "ff8a00"), (18, 60), glint=(.40, .44), slit=1.35)); parts[-1].uv = 3.; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, WINE * 1.05, "lid." + n, 40, tilt=-14); parts.append(q)
HORN = [rgb("4a2430"), rgb("b06a35"), rgb("f0b24a"), rgb("ffe9a8")]
parts += [horn("beakUp", [(0, -.50, .955, .085), (0, -.66, .960, .098), (0, -.765, .925, .066), (0, -.800, .860, .030), (0, -.785, .805, .004)], HORN, "beak", 12, k=3, uv=2.), horn("beakLow", [(0, -.50, .83, .07), (0, -.63, .825, .075), (0, -.715, .848, .045), (0, -.735, .885, .006)], HORN, "jaw", 12, k=3, uv=2.)]
SKINNY = [WINE, WINE * 1.1, VIOLET, PINK * .8]
for i, n in S2:                                                                                                              # a moustache of feelers
    parts.append(horn("feelA" + n, [(i * .13, -.60, .985, .036), (i * .24, -.74, .93, .034), (i * .35, -.79, .80, .029), (i * .43, -.78, .68, .022), (i * .52, -.77, .665, .015), (i * .55, -.76, .735, .006)], SKINNY, (["feel*", "feelt*"], .06), 8, k=3))
    parts.append(horn("feelB" + n, [(i * .10, -.58, .80, .034), (i * .13, -.70, .72, .030), (i * .16, -.735, .60, .022), (i * .21, -.73, .52, .014), (i * .26, -.72, .54, .005)], SKINNY, (["chin*", "chint*"], .05), 7, k=3))
def rune(name, way, size, kind, weights=flesh, spin=0.):
    """A glowing mark that lies on the skin: a ring with a dot, a drop or a crescent. way: (point near the skin)."""
    p = np.array(way, float)
    for _ in range(4): val, n, _t = s.look(p); p = p - n * val
    u = unit(np.cross((0, 0, 1) if abs(n[2]) < .95 else (0, 1, 0), n)); v = np.cross(n, u); u, v = u * math.cos(spin) + v * math.sin(spin), v * math.cos(spin) - u * math.sin(spin); P, F, C = [], [], []
    def put(a, b, h, c):
        q = p + (u * a + v * b) * size
        for _ in range(2): val, m, _t = s.look(q); q = q - m * (val - h)
        P.append(q); C.append(RUNE * c + (1 - c) * .0)
    def band(line, width):                                                       # raised strip along a line of (a, b)
        line = np.array(line, float); d = np.gradient(line, axis=0); g = np.c_[-d[:, 1], d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; b = len(P); w = width * np.minimum(1, .25 + 2.2 * np.sin(np.linspace(0, math.pi, len(line)))) if np.linalg.norm(line[0] - line[-1]) > .01 else np.full(len(line), width)
        for q, e, ww in zip(line, g, w): put(*(q - e * ww), -.004, .75); put(*q, .010, 1.); put(*(q + e * ww), -.004, .75)
        for j in range(len(line) - 1):
            for o in (0, 1): a = b + j * 3 + o; F.append((a, a + 3, a + 4, a + 1))
    def dot(a, b, r):
        k = len(P); put(a, b, .011, 1.); [put(a + r * math.cos(q), b + r * math.sin(q), -.004, .75) for q in np.arange(9) * math.tau / 9]; F.extend((k, k + 1 + j, k + 1 + (j + 1) % 9) for j in range(9))
    if kind == "ring": band([(math.cos(q), math.sin(q)) for q in np.linspace(0, math.tau, 17)], .27); dot(0, 0, .38)
    if kind == "moon": band([(math.cos(q), math.sin(q)) for q in np.linspace(-2.2, 2.2, 13)], .34); dot(-.15, 0, .28)
    if kind == "wave": band([(q, .38 * math.sin(q * 3.3)) for q in np.linspace(-1.2, 1.2, 13)], .30); dot(0, 1.0, .27); dot(0, -1.0, .27)
    if kind == "dot": dot(0, 0, 1.)
    P_ = np.array(P); f = F[0]
    if np.cross(P_[f[1]] - P_[f[0]], P_[f[2]] - P_[f[0]]) @ n < 0: F = [f[::-1] for f in F]
    parts.append(Hard(name, P_, F, C, weights, "Glow"))
for i, n in S2:
    rune("runeA" + n, (i * .62, -.16, 1.48), .105, "ring"); rune("runeB" + n, (i * .57, .55, 1.50), .12, "moon", spin=.6 * i); rune("runeC" + n, (i * .64, -.02, 1.12), .042, "dot"); rune("runeD" + n, (i * .60, .28, 1.15), .046, "dot")
    for k, kind in ((1, "wave"), (2, "ring"), (3, "wave"), (4, "ring")): p, d, u, w, r = ARMS["%d%s" % (k, n)].on(.50); rune("rune%d%s" % (k, n), p + u * r, .075, kind, spin=k); p, d, u, w, r = ARMS["%d%s" % (k, n)].on(.80); rune("spot%d%s" % (k, n), p + u * r, .034, "dot")
rune("runeBack", (0, .8, 1.42), .12, "wave")

# ---------- the crown: the bow of a ship, in its own frame (x across, -y ahead, z up) ----------
SHIP = Matrix.Translation((-.02, .0, 1.865)) @ turn((-6, 7, -7)); BACK_ = np.array(SHIP.inverted()); FWD = np.array(SHIP)
def on(q): q = np.asarray(q, float); return (FWD[:3, :3] @ q[:3] + FWD[:3, 3]).tolist() + list(q[3:])
def aboard(prim):
    f, lo, hi = prim; c = np.array([on((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return (lambda X, Y, Z: f(*[BACK_[j, 0] * X + BACK_[j, 1] * Y + BACK_[j, 2] * Z + BACK_[j, 3] for j in range(3)])), c.min(0), c.max(0)
BEAM = ([-.70, -.35, 0, .28, .52, .72, .90], [.49, .555, .56, .475, .32, .15, .012]); KEEL = -.26; N_ = 5
rim = lambda u: .25 + .20 * ease(.05, .95, u); half = lambda u, v: table(*BEAM, np.clip(u + .34 * (1 - v), -.7, .9)) * (.30 + .70 * np.clip(v, 0, 1.1) ** .6)
ENDS = {1: (-.30, -.46, -.36, -.56, -.44), -1: (-.42, -.28, -.50, -.34, -.60)}                                               # where every broken plank ends
def hull(x, y, z):
    u = -y; top = rim(u); v = np.clip((z - KEEL) / (top - KEEL), 0, 1.02); q = v * N_; i = np.clip(np.floor(q), 0, N_ - 1); f = q - i; w = half(u, v) + .020 * (1 - f) - .010 * (f > .93); d = np.abs(np.abs(x) - w) * .85 - .021
    end = np.where(x > 0, np.array(ENDS[1])[i.astype(int)], np.array(ENDS[-1])[i.astype(int)]) + .05 * np.abs(((f * 2.5 + i * .37) % 1) * 2 - 1); return np.maximum(np.maximum(d, z - top), np.maximum((end - u) * .8, np.maximum(KEEL - z, (u + .34 * (1 - v) - .895) * .9))) * .85
FLOOR = lambda u: rim(u) - .085
def deck(x, y, z):
    u = -y; q = x / .105 + .5; i = np.floor(q); f = np.abs(q - i - .5) * 2; end = .02 + .13 * np.sin(i * 2.7 + .8) ** 2 + .03 * np.abs(((f * 2) % 1) - .5); return np.maximum(np.maximum(np.abs(z - FLOOR(u)) - .020 + .012 * ease(.80, 1, f), np.abs(x) - half(u, .85) + .0), end - u) * .85
box = ((-.62, -.95, -.30), (.62, .72, .56)); w = Sculpt((-.80, -1.25, 1.50), (.80, .75, 2.78), .0075, sym=False)
w.add(aboard(shape(hull, *box)), "hull", 0); w.add(aboard(shape(deck, *box)), "deck", .006)
w.add(aboard(tube([(0, -.50, -.29, .050), (0, -.575, -.24, .056), (0, -.665, -.08, .060), (0, -.765, .12, .062), (0, -.87, .34, .062), (0, -.92, .47, .055)])), "stem", .015)
MAST = [(0, -.20, .15, .062), (.0, -.17, .40, .056), (.012, -.135, .64, .050)]; w.add(aboard(tube(MAST)), "mast", .01); w.add([aboard(tube([(a, b, .60, .024), (a * 1.4, b * 1.05 + .01, .64 + h, .006)])) for a, b, h in ((.03, -.15, .09), (-.02, -.125, .13), (.0, -.10, .06), (.045, -.12, .05))], "mast", .012)
YARD = [(-.36, -.17, .505, .020), (-.12, -.185, .53, .030), (.15, -.185, .55, .030), (.30, -.18, .565, .024)]; w.add(aboard(tube(YARD)), "mast", .01)
for x, u, z, r in ((.475, .02, .02, .05), (-.49, -.12, .06, .045)): w.cut(aboard(ball((x, -u, z), (.06, r, r * .8))), .008)                  # shot holes
SPLIT = np.random.default_rng(4).uniform(-1, 1, 64)
def wood(k):
    L = k.P @ BACK_[:3, :3].T + BACK_[:3, 3]; x, u, z = L[:, 0], -L[:, 1], L[:, 2]; T = k.tag; n = len(x); v = (z - KEEL) / (rim(u) - KEEL); q = np.clip(v, 0, .999) * N_; i = np.floor(q); f = q - i; h = T == "hull"; dk = T == "deck"
    j = np.floor(x / .105 + .5); g = np.abs(x / .105 + .5 - j - .5) * 2; no = np.where(h, i + 7 * (x > 0) + 3 * np.floor(u / .47 + i * .37), j + 20).astype(int) % 64
    grain = np.sin((np.where(h, z, x) * 1.0) * 170 + 3 * np.sin(u * 7 + no)) * .5 + np.sin(np.where(h, z, x) * 90 + 5 * np.sin(u * 3 + no * 2)) * .5; c = mix(flat(OAK, n), PALE, np.clip(.32 + .30 * SPLIT[no] + .16 * grain, 0, 1)); c = mix(c, TAR, np.where(h, .85 * np.maximum(ease(.10, .0, f), ease(.93, 1, f)), np.where(dk, .85 * ease(.80, .97, g), 0)))
    seam = np.abs((u / .47 + i * .37) % 1 - .5) > .485; c = mix(c, TAR, .8 * h * seam); c = mix(c, STRIPE, .85 * h * (i == 3) * ease(.0, .1, f) * ease(1, .93, f)); c = mix(c, TAR, .45 * h * (i == 0)); c = np.where(((T == "mast") | (T == "stem"))[:, None], mix(flat(OAK * .75, n), PALE, .4 + .25 * np.sin(np.arctan2(x, u - .17) * 9 + 3 * np.sin(z * 9))), c)
    end = np.where(x > 0, np.array(ENDS[1])[np.clip(i, 0, 4).astype(int)], np.array(ENDS[-1])[np.clip(i, 0, 4).astype(int)]); c = mix(c, PALE * 1.25, .8 * h * ease(.09, .03, u - end)); c = mix(c, PALE * 1.2, .8 * (T == "mast") * ease(.60, .66, z)); return c * (1 - .3 * ease(.2, .95, -k.N[:, 2]))[:, None]
parts.append(Skin("wood", w, wood, "boat", 4600, mat="Wood", even=1, ease_w=0))

g = Sculpt((-.80, -1.42, 1.90), (.80, .75, 2.75), .0070, sym=False)
def rail(i, a, b, n=16): return [(i * (float(half(u, 1.)) + .012), -u, float(rim(u)) + .012, .033) for u in np.linspace(a, b, n)]
g.add([aboard(tube(rail(1, -.36, .90), 2)), aboard(tube(rail(-1, -.52, .90), 2))], "gold", .01)
for i, us in ((1, (-.26, .02, .30, .56)), (-1, (-.40, -.12, .16, .43))):                                                      # points of the crown
    for u in us: x = i * (float(half(u, 1.)) + .012); z = float(rim(u)); g.add(aboard(tube([(x, -u, z + .02, .042), (x * 1.02, -u, z + .085, .026), (x * 1.03, -u, z + .125, .020)])), "gold", .012); g.add(aboard(ball((x * 1.035, -u, z + .155), .040)), "gold", .006)
C0 = (1.115, .55); curl = [(0, -.92, .37, .070), (0, -.93, .46, .062)] + [(0, -(C0[0] + r * math.cos(a)), C0[1] + r * math.sin(a), .052 - .022 * t) for t in np.linspace(0, 1, 18) for a, r in ((math.radians(178 - 455 * t), .185 - .115 * t),)]
g.add(aboard(tube(curl, 2)), "gold", .008); g.add(aboard(ball((0, -C0[0], C0[1]), (.050, .046, .046))), "gold", .01)
for a in (150, 112, 74, 36): c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); g.add(aboard(tube([(0, -(C0[0] + .175 * c), C0[1] + .175 * d, .034), (0, -(C0[0] + .265 * c), C0[1] + .265 * d + .01, .007)])), "gold", .012)
g.add(aboard(tube([(0, -.70, -.01, .074), (0, -.745, .08, .080), (0, -.785, .16, .076)])), "gold", .01)
def gild(k): up = k.N[:, 2]; return mix(flat(GOLD2, len(up)), GOLD, ease(-.7, .35, up))
parts.append(Skin("gold", g, gild, "boat", 3600, mat="Metal", even=2, pieces=2, ease_w=0))
for i in (1, -1): p = on((i * .042, -C0[0], C0[1])); q = globe(p, .034, 10, 6); parts.append(Hard("jewel%d" % i, q[0], q[1], flat(RUNE, len(q[0])), "boat", "Glow"))
def cord(name, rows, weights, sides=6, k=3, twist=22, colors=(ROPE, ROPE * .45), mat="Wood"):
    """Rope: smooth, with the strands painted on."""
    low = horn("tmp" + name, rows, [ROPE], weights, sides, mat, k=k); r = spline(rows, k * 4); r[:, 3] *= 1.02; P, F, C = [], [], []; long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:, :3], axis=0), axis=1))]; u = None; a_ = 24
    for i in range(len(r)):
        d = unit(r[min(i + 1, len(r) - 1), :3] - r[max(i - 1, 0), :3]); u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))) if u is None else unit(u - d * (u @ d)); v = np.cross(d, u)
        for a in range(a_): q = math.tau * a / a_; P.append(r[i, :3] + r[i, 3] * (math.cos(q) * u + math.sin(q) * v)); C.append(mix(colors[1], colors[0], ease(-.75, .1, math.sin(1.5 * 2 * q - long[i] * twist * 2.2))))
        if i: F += [((i - 1) * a_ + a, (i - 1) * a_ + (a + 1) % a_, i * a_ + (a + 1) % a_, i * a_ + a) for a in range(a_)]
    bpy.data.objects.remove(low.high); F0 = [tuple(p.vertices) for p in low.low.data.polygons]; P0 = low.P; bpy.data.objects.remove(low.low); return Hard(name, P0, F0, None, weights, mat, high=(np.array(P), F, np.array(C)), uv=1.6)
parts.append(cord("ropeMast", [on((.068 * math.cos(a), -.19 + .068 * math.sin(a), .215 + a * .0072, .017)) for a in np.linspace(0, math.tau * 3, 25)], "boat", 5, 1))
parts.append(cord("ropeBow", [on((x * 1.06, -u, z, .020)) for x, u, z in [(q * (half(u, .30) + .03), u, KEEL + .32 * (rim(u) - KEEL)) for q, u in [(1, -.24), (1, 0), (1, .25), (1, .42), (.85, .555), (0, .625), (-.85, .555), (-1, .42), (-1, .25), (-1, 0), (-1, -.22)]]], "boat", 6, 2))
END = [on((.56, .10, .30))[:3], on((.62, .10, .27))[:3], (.70, .16, 1.98), (.735, .17, 1.72), (.755, .15, 1.46), (.77, .14, 1.27)]
parts.append(cord("ropeEnd", [(*q, .021) for q in END], (["boat", "rope1", "rope2"], .06), 6, 3)); q = globe((.773, .138, 1.255), (.042, .042, .046), 9, 6); parts.append(Hard("knot", q[0], q[1], flat(ROPE * .85, len(q[0])), "rope2", "Wood"))
parts.append(horn("tassel", [(.773, .138, 1.235, .026), (.775, .14, 1.18, .040), (.777, .142, 1.12, .046)], [ROPE * .6, ROPE, PALE], "rope2", 8, "Wood", k=2))

def cloth():
    """The scrap of sail: a bulging sheet with a torn edge, two-sided."""
    nx, nz = 13, 10; hem = [.62, .80, .66, .93, .78, 1.0, .74, .90, .58, .72, .50, .62, .40]; P, C, F = [], [], []; hi = lambda a, b: mix(SAIL * (.93 + .07 * math.sin(a * 40)), STRIPE, float(abs((a * 3.2) % 1 - .5) < .20) * .9)
    def at(a, b): x = -.34 + .62 * a; h = np.interp(a * 12, range(13), hem) * .40; t = b; return on((x - .03 * t * math.sin(a * 5), -.205 - .10 * math.sin(math.pi * min(1, t * .8)) * (1 - .5 * abs(a - .5)) - .03 * math.sin(a * 9 + t * 3) * t, .53 + .06 * a - h * t))
    def sheet(nx, nz, gap):
        P, C, F = [], [], []; at_ = [[np.array(at(i / (nx - 1), j / (nz - 1))) for j in range(nz)] for i in range(nx)]
        for side in (0, 1):
            b = len(P)
            for i in range(nx):
                for j in range(nz): d = np.cross(at_[min(i + 1, nx - 1)][j] - at_[max(i - 1, 0)][j], at_[i][min(j + 1, nz - 1)] - at_[i][max(j - 1, 0)]); P.append(at_[i][j] + unit(d) * gap * (1, -1)[side]); C.append(hi(i / (nx - 1), j) * (1 - .30 * ease(.8, 1, j / (nz - 1))))
            for i in range(nx - 1):
                for j in range(nz - 1): f = (b + i * nz + j, b + (i + 1) * nz + j, b + (i + 1) * nz + j + 1, b + i * nz + j + 1); F.append(f if side == 0 else f[::-1])
        e = [i * nz for i in range(nx)] + [(nx - 1) * nz + j for j in range(1, nz)] + [i * nz + nz - 1 for i in range(nx - 2, -1, -1)] + [j for j in range(nz - 2, 0, -1)]; m = nx * nz
        for a, b in zip(e, e[1:] + e[:1]): F.append((b, a, a + m, b + m))
        return np.array(P), F, np.array(C)
    P, F, C = sheet(nx, 7, .006); return Hard("sail", P, F, None, lambda Q: (lambda t: {"boat": 1 - t, "sail": t})(ease(.0, 1., (on((0, 0, .55))[2] - Q[:, 2]) / .34)), "Wood", high=sheet(97, 25, .0063), uv=1.3)
parts.append(cloth())

# ---------- the anchor and its chain; modelled standing on the point where the tentacle 2R holds it ----------
HOLD = "2R"; GRIP_S = 1.30; T_ = ARMS[HOLD]; GP, GD, GU, GW, GR = T_.on(GRIP_S); GRIP = GP - GU * (GR + .012); LINKS = 5; DROP = .30; BIG = 1.22; down = lambda x, y, z: GRIP + np.array([x, y, z]); big = lambda x, y, z: down(x * BIG, y * BIG, DROP + (z - DROP) * BIG)
a = Sculpt(big(-.33, -.15, .20), big(.33, .15, .98), .0075, sym=False); o = lambda *q: (*big(*q[:3]), *[r * BIG for r in q[3:]])
a.add(tube([o(0, 0, .37, .036), o(0, 0, .60, .038), o(0, 0, .88, .050)]), "iron"); a.add(tube([o(0, -.10, .43, .024), o(0, -.05, .43, .031), o(0, .05, .43, .031), o(0, .10, .43, .024)]), "stock", .01); a.add([ball(big(0, q, .43), .042) for q in (-.10, .10)], "stock", .008)
a.add(tube([o(.055 * math.cos(q), 0, DROP + .035 + .055 * math.sin(q), .017) for q in np.linspace(0, math.tau, 13)], 2), "ring", .008)
for i in (1, -1):
    a.add(tube([o(0, 0, .885, .052), o(i * .12, 0, .865, .044), o(i * .215, 0, .78, .036), o(i * .265, 0, .66, .024)]), "iron", .02); a.add(ball(big(i * .235, 0, .70), (.037, .080, .110), (0, i * -24, 0), 2.3), "iron", .012); a.add(tube([o(i * .255, 0, .66, .034), o(i * .283, 0, .575, .006)]), "iron", .015)
a.add([ball(big(*c), r * BIG) for c, r in (((.035, -.03, .72), .026), ((-.02, -.045, .80), .032), ((.02, -.05, .84), .022), ((-.14, -.04, .86), .024))], "shell", .006)
def rusty(k):
    x, y, z = ((k.P - GRIP - [0, 0, DROP]) / BIG + [0, 0, DROP]).T; n = len(x); m = np.sin(x * 31 + 2 * np.sin(z * 17)) * np.sin(z * 27 + y * 30 + 1); c = mix(flat(IRON, n), RUST, .8 * ease(.15, .6, m)); c = mix(c, IRON * 1.7, .5 * ease(.2, .7, np.abs(k.N[:, 0]) * (np.abs(x) > .2))); c = np.where((k.tag == "stock")[:, None], mix(flat(GOLD2, n), GOLD, .6), c); return np.where((k.tag == "shell")[:, None], rgb("e9e2d6"), c)
parts.append(Skin("anchor", a, rusty, "anchor", 2300, mat="Metal", even=2, ease_w=0))
def link(name, c, d, across, weights, L=.050, W=.030, r=.0125, seg=10, n=5):
    """One oval link: d along the chain, across: the direction of its width."""
    d = unit(d); q = unit(np.asarray(across) - d * (np.asarray(across) @ d)); m = np.cross(d, q); P, F = [], []
    for i in range(seg):
        t = math.tau * i / seg; e = d * math.cos(t) * L + q * math.sin(t) * W; o = unit(d * math.cos(t) / L + q * math.sin(t) / W)
        for j in range(n): b = math.tau * j / n; P.append(np.asarray(c) + e + r * (math.cos(b) * o + math.sin(b) * m))
    for i in range(seg):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) % seg * n + (j + 1) % n, (i + 1) % seg * n + j))
    P = np.array(P); f = F[0]
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ (P[f[0]] - np.asarray(c) - d * L) < 0: F = [f[::-1] for f in F]
    parts.append(Hard(name, P, F, flat(IRON * 1.25, len(P)), weights, "Metal"))
for j in range(LINKS): link("link%d" % j, down(0, 0, .02 + .070 * j), (0, 0, 1), ((1, 0, 0), (0, 1, 0))[j % 2], "chain")
for j in range(15):                                                                                                          # the turns around the tentacle
    q = j / 14 * math.tau * 2.1 + math.pi; p, d, u, w_, r = T_.on(GRIP_S - .13 * j / 14); out = u * math.cos(q) + w_ * math.sin(q); tan = w_ * math.cos(q) - u * math.sin(q); link("coil%d" % j, p + out * (r + .010), tan, (d, out)[j % 2], flesh, .042, .026, .011, 8, 4)

# ---------- bones ----------
B = {"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, 0, .70), (0, 0, .95), "root"), "belly": ((0, 0, .70), (0, 0, .5), "hips"), "head": ((0, 0, .90), (0, 0, 1.4), "hips"), "mantle": ((0, .05, 1.35), (0, .15, 1.9), "head"), "beak": ((0, -.52, .96), (0, -.75, .95), "head"), "jaw": ((0, -.50, .84), (0, -.70, .82), "head"), "boat": (SHIP.translation, SHIP @ V((0, -.4, 0)), "head"), "sail": (SHIP @ V((0, -.18, .53)), SHIP @ V((0, -.2, .25)), "boat"),
     "rope1": (END[2], END[3], "boat"), "rope2": (END[4], END[5], "rope1")}
for i, n in S2: B.update({"brow." + n: ((i * .26, -.66, 1.38), (i * .40, -.60, 1.46), "head"), "lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .08), "head"), "feel" + n: ((i * .13, -.60, .985), (i * .35, -.79, .80), "head"), "feelt" + n: ((i * .35, -.79, .80), (i * .53, -.77, .67), "feel" + n), "chin" + n: ((i * .10, -.58, .80), (i * .16, -.735, .60), "jaw"), "chint" + n: ((i * .16, -.735, .60), (i * .26, -.72, .53), "chin" + n)})
LEN = {}
for n, t in ARMS.items():
    J = [t.on(q)[0] for q in JOINT]; LEN[n] = [np.linalg.norm(b - a) for a, b in zip(J, J[1:])]
    for j, b in enumerate(BONES(n)): B[b] = (J[j], J[j + 1], "root" if j == 0 else BONES(n)[j - 1])
B["chain"] = (GRIP, down(0, 0, DROP), BONES(HOLD)[4]); B["anchor"] = (down(0, 0, DROP), big(0, 0, .85), "chain")
rig = Rig(B, axes=axes, springs=(("sail", {"head": 1.2, "hips": .6, "move hips": .5}, 9, .16, 1., 40), ("rope1", {"head": 1, "hips": 1, "move hips": .3}, 8, .15, .8, 30), ("rope2", {"head": 1, "hips": 1, "move hips": .4}, 11, .15, .7, 30), ("mantle", {"head": .7, "move hips": .25}, 13, .28, .5, 9), *((q + n, {"head": 1, "hips": 1, "move hips": .4}, 14, .2, .7, 30) for q in ("feel", "feelt", "chin", "chint") for n in "LR")))

# ---------- posing: "2L" = four points (outwards, sideways, up) of the curve after the root, then degrees of curl upwards and to the side ----------
FATNESS = [float(np.interp(q, ARMS["1L"].s, ARMS["1L"].r)) * 1.18 + .004 for q in JOINT]
def lay(n, pose, base):
    """World matrices of the five bones of tentacle n."""
    v = pose[n]; k, i = int(n[0]), 1 if n[1] == "L" else -1; rest = rig.B[BONES(n)[0]][0]; root = base @ rest; lift = pose.get("move root", (0, 0, 0)); turned = Matrix.Rotation(math.radians(pose.get("spin", (0,))[0]), 4, "Z")
    pts = [np.array(root)] + [np.array(turned @ V(polar(k, i, v[3 * j:3 * j + 3]))) for j in range(4)]
    for q in pts[3:]: q[2] -= .10 * float(ease(.35, .12, q[2]))                                                              # what lies on the ground is pressed against it; `low` below keeps it from sinking in
    line = spline(pts, 10); line = np.vstack([line, line[-1] + unit(line[-1] - line[-2]) * 2]); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at = np.array([[np.interp(q, far, line[:, j]) for j in range(3)] for q in np.r_[0, np.cumsum(LEN[n])]]); R_ = base.to_3x3().normalized().to_quaternion(); p = V(at[0]); out = []; total = [0, 0]
    for j, b in enumerate(BONES(n)):
        h, t, _ = rig.B[b]; d = V(at[j + 1] - at[j]).normalized(); share = (0, 0, .4, .8, 1)[j]
        now = (R_ @ (t - h)).normalized(); R2 = now.rotation_difference(d) @ R_; frame = R2 @ V(ARMS[n].on(JOINT[j])[3])
        if share: up = R2 @ V(ARMS[n].on(JOINT[j])[2]); d = Matrix.Rotation(math.radians(v[12] * share), 3, frame) @ d; d = Matrix.Rotation(math.radians(v[13] * share * i), 3, up) @ d; frame2 = (R2 @ (t - h)).normalized(); R2 = frame2.rotation_difference(d) @ R2
        low = FATNESS[j + 1] - lift[2]; z = p.z + d.z * LEN[n][j]
        if z < low: dz = max(-.999, min(.999, (low - p.z) / LEN[n][j])); f = V((d.x, d.y, 0)); f = f.normalized() if f.length > 1e-4 else V((0, -1, 0)); e = f * math.sqrt(1 - dz * dz) + V((0, 0, dz)); R2 = d.rotation_difference(e) @ R2; d = e
        out.append(Matrix.Translation(p) @ R2.to_matrix().to_4x4() @ Matrix.Translation(-h)); p = p + d * LEN[n][j]; R_ = R2
    return out
def apply(arm, rest, rig_, pose, frame):
    world = {}; special = {b for n in ARMS for b in BONES(n)} | {"chain", "anchor"}
    for n, (head, _, parent) in rig.B.items():
        if n in special: continue
        m = Matrix.Rotation(math.radians(100) * min(1, max(0, pose.get(n, (0,))[0])), 4, rig.axes[n]) if n in rig.axes else turn(pose.get(n, (0, 0, 0)))
        if "size " + n in pose: m = m @ Matrix.Diagonal((*pose["size " + n], 1))
        m = Matrix.Translation(pose.get("move " + n, (0, 0, 0))) @ about(head, m); world[n] = world[parent] @ m if parent else m
    for n in ARMS: world.update(zip(BONES(n), [world["root"] @ m for m in lay(n, pose, world["root"].inverted() @ world["hips"])]))
    grip = world[BONES(HOLD)[4]] @ V(GRIP); sx, sy, tw = pose.get("swing", (0, 0, 0)); full = DROP + .64 * BIG; out = V((grip.x, grip.y, 0)).normalized(); d = V((math.sin(math.radians(sx)), math.sin(math.radians(sy)), -1)).normalized(); room = grip.z - .07; room -= .11 * float(ease(.75, .25, room / full))            # the anchor hangs; near the ground it lies down
    if -d.z * full > room: dz = max(-.985, min(.5, -room / full)); f = V((d.x, d.y, 0)) * .6 + out * .5; f = f.normalized(); d = f * math.sqrt(1 - dz * dz) + V((0, 0, dz))
    flat_ = ease(.75, .25, room / full); side = V((math.cos(math.radians(tw)), math.sin(math.radians(tw)), 0)); lie = V((0, 0, 1)).cross(d); side = side.lerp(lie if lie.dot(side) > 0 else -lie, float(flat_)); side = (side - d * side.dot(d)).normalized(); m = Matrix((side, d.cross(side), d)).transposed().to_4x4(); world["chain"] = Matrix.Translation(grip) @ m @ Matrix.Translation(-V(GRIP)); world["anchor"] = world["chain"]
    for n, (_, _, parent) in rig.B.items():
        local = world[parent].inverted() @ world[n] if parent else world[n]; pb = arm.pose.bones[n]; pb.rotation_mode = "QUATERNION"; q0 = pb.rotation_quaternion.copy(); pb.matrix_basis = rest[n].inverted() @ local @ rest[n]
        if frame and pb.rotation_quaternion.dot(q0) < 0: pb.rotation_quaternion = -pb.rotation_quaternion
        for c in ("rotation_quaternion", "location", "scale"): pb.keyframe_insert(c, frame=frame)
kit.apply = apply

# ---------- clips ----------
def T(a, b, c, d, curl=0, side=0): return (*a, *b, *c, *d, curl, side)
LOOSE = T((.62, 0, .57), (.94, .02, .32), (1.24, 0, .15), (1.50, -.04, .11)); ALL = tuple(ARMS)
CARRY = T((.68, -.02, .74), (1.04, -.08, .88), (1.36, -.14, 1.14), (1.46, -.16, 1.50), 15)                       # holds the anchor up
BECKON = T((.66, 0, .66), (1.02, .02, .66), (1.33, .03, .86), (1.40, .05, 1.16), 45)
REST = {"1L": T((.62, .02, .55), (.94, .06, .30), (1.18, .20, .13), (1.30, .44, .10), 25, 30), "1R": T((.62, .0, .55), (.95, -.04, .30), (1.25, -.10, .13), (1.48, .04, .10), 35, 25), "2L": BECKON, "2R": CARRY, "3L": T((.62, 0, .57), (.95, -.04, .32), (1.25, -.14, .14), (1.50, -.08, .10), 10, 20), "3R": T((.62, 0, .57), (.95, .04, .32), (1.24, .16, .14), (1.44, .36, .10), 20, 30), "4L": T((.62, 0, .57), (.95, .04, .32), (1.25, .12, .14), (1.50, .10, .10), 20, -25), "4R": T((.62, 0, .57), (.95, -.02, .32), (1.25, -.12, .14), (1.47, -.26, .10), 10, -30)}
def bend(v, *more): return tuple(a + b for a, b in zip(v, more))
def every(v, **own): return {**{n: v for n in ALL}, **{k[1:]: q for k, q in own.items()}}
def sway(v, a, ph, side=.05, up=0., curl=14):
    """Writhing: a wave that runs towards the tip."""
    s1, s2, s3 = (math.sin(a + ph - q) for q in (0, .8, 1.7)); return bend(v, 0, 0, up * .3 * s1, 0, side * .35 * s1, up * .6 * s1, 0, side * s2, up * s2, 0, side * 1.6 * s3, up * 1.2 * s3, curl * math.sin(a + ph - 2.2), curl * 1.2 * math.sin(a + ph - 1.2))
PH = {"1L": 0, "1R": 2.2, "2L": 1.1, "2R": 3.9, "3L": 4.6, "3R": .7, "4L": 2.9, "4R": 5.4}
CALM = {"sail": (0, 0, 0), **REST}
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .8); blink = max(0, 1 - abs(t - .62) / .025); r = {n: sway(REST[n], a, PH[n], .055, .05 if n in ("2L", "2R") else 0, 16 if n != "2R" else 5) for n in ALL}
    return {"move hips": (0, 0, -.012 + .020 * q), "hips": (1.0 * late, 0, 2 * math.sin(a + 1)), "head": (-1.2 * q, 1.2 * math.sin(a + .7), 3 * math.sin(a + .4)), "size mantle": (1 + .030 * late, 1 + .030 * late, 1 - .012 * late), "size belly": (1 + .02 * q, 1 + .02 * q, 1), "boat": (.8 * late, 0, 0), "move boat": (0, 0, .004 * late), "sail": (6 * math.sin(a - 1.2), 0, 0), "rope1": (3 * late, 4 * math.sin(a - 1), 0), "rope2": (4 * math.sin(a - 1.5), 5 * math.sin(a - 1.8), 0),
            "beak": (-2 - 2 * q, 0, 0), "jaw": (4 + 4 * q, 0, 0), "brow.L": (0, 0, 0), "move brow.L": (0, 0, .005 * late), "move brow.R": (0, 0, .005 * late), "lid.L": (blink,), "lid.R": (blink,), **{b + n: (w * math.sin(a - p), 0, i * w * .8 * math.sin(a - p - .5)) for i, n in S2 for b, w, p in (("feel", 5, 0), ("feelt", 11, 1), ("chin", 5, .5), ("chint", 11, 1.4))}, "swing": (3 * math.sin(a - 1), 4 * math.sin(a - 2.2), 20 + 8 * math.sin(a - .5)), **r}
def angry(d=1.): return {"move brow.L": (-.012 * d, -.005 * d, -.030 * d), "move brow.R": (.012 * d, -.005 * d, -.030 * d), "brow.L": (0, -9 * d, 0), "brow.R": (0, 9 * d, 0)}
def gape(d): return {"jaw": (34 * d, 0, 0), "beak": (-20 * d, 0, 0)}
def push(v, out=0, side=0, up=0, curl=0): return bend(v, .3 * out, .3 * side, .3 * up, .7 * out, .7 * side, .7 * up, out, side, up, out, side, up, curl, 0)
STEP, FRAMES, PLANTED = .80, 24, .45; print("STRIDE %.2f m/s" % (STEP / (PLANTED * FRAMES / FPS)))
def walk(t):
    """Two beats: the front tentacles reach far out and haul the body forward, then the hind ones push while the front ones fly ahead."""
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); p = idle(0); p.update({"move hips": (.03 * math.sin(a - .5), -.13 * q, .05 + .065 * math.sin(a - .5)), "hips": (7 - 7 * math.sin(a + 1.1), 3 * math.sin(a - .4), 4 * math.cos(a)), "head": (-3 + 6 * math.sin(a + .3), -3 * math.sin(a - .8), -3 * math.cos(a)), "size mantle": (1 - .04 * late, 1 + .05 * late, 1 - .03 * late), "size belly": (1 - .03 * q, 1 + .05 * q, 1), "sail": (20 + 14 * math.sin(a - 1.2), 0, 0), "rope1": (14 + 12 * math.sin(a - 1), 6 * math.sin(a - 1), 0), "rope2": (10 + 14 * math.sin(a - 1.8), 8 * math.sin(a - 1.6), 0), "swing": (6 * math.sin(a - .6), 10 + 18 * math.sin(a - 1.4), 20 + 8 * q), "lid.L": (0,), "lid.R": (0,), **gape(.12 + .10 * q), **angry(.4),
                          **{b + n: (w * math.sin(a - o) - w * .8, 0, 0) for n in "LR" for b, w, o in (("feel", 10, .4), ("feelt", 18, 1.4), ("chin", 10, .9), ("chint", 18, 1.8))}})
    for n, ph in (("1L", 0), ("1R", .10), ("2L", .24), ("3L", .55), ("3R", .63), ("4L", .42), ("4R", .50)):
        u = (t + ph) % 1; phi = math.radians(AZ[int(n[0])])
        if u < PLANTED: w = u / PLANTED; dy, up, curl = STEP * (w - .5), 0, 10 - 25 * ease(0, .25, w)
        else: w = (u - PLANTED) / (1 - PLANTED); dy, up = STEP * (.5 - w * w * (3 - 2 * w)), math.sin(math.pi * w); curl = -15 + 25 * w + 75 * up * (1 - w)
        out, side = -math.cos(phi) * dy, math.sin(phi) * dy; p[n] = T((.62 + .25 * out, .25 * side, .57 + .08 * up), (.94 + .65 * out, .65 * side, .32 + .26 * up), (1.20 + .95 * out, .95 * side, .15 + .38 * up), (1.44 + out, side, .11 + .34 * up), curl, 10 * math.sin(a + PH[n]))
    p["2R"] = push(sway(CARRY, a, .6, .06, .08, 6), 0, .08 * q, 0); return p
START = idle(0)
def pose(**k): """Everything from the first frame of Idle, then the changes; under_scores stand for blanks and dots."""; return {**START, **{q.replace("__", ".").replace("_", " "): v for q, v in k.items()}}
AIM = T((.76, .20, .98), (.98, .46, 1.40), (1.02, .62, 1.82), (.84, .68, 2.14), 45); HIT_ = T((.96, -.02, .60), (1.40, -.08, .34), (1.80, -.14, .14), (2.15, -.20, .08), -50)
up_ = {"move hips": (0, .16, .06), "hips": (-9, 0, 0), "head": (-7, 0, 0), "1L": AIM, "1R": AIM, "2L": push(BECKON, 0, .12, .10), "2R": push(CARRY, 0, .10, .06), "swing": (0, 12, 20), **angry(), **gape(.5)}
blow = {"move hips": (0, -.36, -.10), "hips": (11, 0, 0), "head": (4, 0, 0), "1L": HIT_, "1R": HIT_, "2L": push(BECKON, 0, .25, .05), "2R": push(CARRY, .05, .20, .0), "swing": (0, -26, 20), **angry(), **gape(.8), "lid.L": (.12,), "lid.R": (.12,)}
def ring(o=0, s_=0, curl=0): return {n: push(REST[n], o, s_, 0, curl) for n in ("3L", "3R", "4L", "4R")}
punch = [(0, START), (4, {**START, "move hips": (0, .05, -.10), "hips": (4, 0, 0), "1L": T((.64, .06, .60), (.92, .20, .62), (1.02, .30, .80), (.86, .36, 1.02), 60), "1R": T((.64, .06, .60), (.92, .20, .62), (1.02, .30, .80), (.86, .36, 1.02), 60), **angry(.6)}), (10, {**START, **up_}), (12, {**START, **up_, "move hips": (0, .19, .08), "1L": push(AIM, -.06, .02, .05, 10), "1R": push(AIM, -.06, .02, .05, 10)}),
         (14, {**START, **blow, "move hips": (0, -.12, .03), "hips": (4, 0, 0), "1L": T((.84, .06, 1.04), (1.28, .10, 1.26), (1.68, .06, 1.18), (1.98, -.04, .92), 10), "1R": T((.84, .06, 1.04), (1.28, .10, 1.26), (1.68, .06, 1.18), (1.98, -.04, .92), 10)}), (16, {**START, **blow}), (18, {**START, **blow, "move hips": (0, -.37, -.12), "1L": push(HIT_, 0, 0, .04, 34), "1R": push(HIT_, 0, 0, .04, 34)}), (21, {**START, **blow, "1L": push(HIT_, 0, 0, 0, 20), "1R": push(HIT_, 0, 0, 0, 20)}), (29, {**START, "move hips": (0, -.12, -.04), "hips": (5, 0, 0), "1L": push(REST["1L"], .12, -.08, .10, 20), "1R": push(REST["1R"], .12, 0, .10, 20), **gape(.2), "swing": (0, 9, 20)}), (39, START)]
TALL = T((.52, 0, 1.13), (.74, .0, .80), (.88, .03, .42), (.98, .08, .06), 10, 15); FLOP = T((.70, 0, .40), (1.06, .02, .27), (1.40, .0, .15), (1.72, -.03, .11), -35)
high = {**every(TALL), "2R": T((.62, .05, 1.40), (1.02, .06, 1.60), (1.34, .08, 1.90), (1.40, .08, 2.26), 25), "2L": T((.62, .05, 1.40), (.98, .12, 1.58), (1.24, .18, 1.88), (1.20, .22, 2.20), 45), "move hips": (0, .06, .60), "hips": (-9, 0, 0), "head": (-6, 0, 0), "size mantle": (.96, .96, 1.07), "size belly": (.92, .92, 1.1), **angry(), **gape(.4)}
crash = {**every(FLOP), "2R": T((.76, .05, .62), (1.16, .12, .72), (1.46, .16, .96), (1.56, .16, 1.28), 10), "2L": T((.76, .05, .60), (1.18, .10, .58), (1.55, .12, .50), (1.86, .10, .44), -10), "chinL": (-45, 0, 0), "chinR": (-45, 0, 0), "move hips": (0, -.10, -.37), "hips": (9, 0, 0), "head": (5, 0, 0), "size head": (1.10, 1.10, .85), "size boat": (.92, .92, 1.15), "size mantle": (1.05, 1.05, .94), "size belly": (1.16, 1.16, .85), "move boat": (0, 0, -.03), **angry(), **gape(1), "lid.L": (.2,), "lid.R": (.2,), "swing": (0, -20, 20)}
wide = {n: push(v, 0, 0, .10, 60) for n, v in every(FLOP).items() if n[0] != "2"}
low_ = {**every(T((.60, 0, .48), (.84, .02, .30), (1.02, .06, .15), (1.10, .16, .11), 30, 20)), "2R": push(CARRY, -.06, 0, -.12), "2L": push(BECKON, -.10, 0, -.15, 20), "move hips": (0, 0, -.17), "size mantle": (1.05, 1.05, .94), "size belly": (1.07, 1.07, .94)}
slam = [(0, START), (8, {**START, **low_, **angry(.6)}), (19, {**START, **high}), (26, {**START, **high, "move hips": (0, .03, .66), "hips": (-3, 0, 0), "swing": (0, 8, 20)}), (29, {**START, **high, "move hips": (0, -.04, .55), "hips": (5, 0, 0), "size mantle": (.95, .95, 1.09), **{n: T((.70, 0, 1.15), (1.05, .02, .95), (1.38, .02, .66), (1.62, .0, .40), 20) for n in ALL if n != "2R"}}),
        (32, {**START, **crash}), (34, {**START, **crash, **wide, "move hips": (0, -.10, -.40), "size head": (1.14, 1.14, .80), "size boat": (.90, .90, 1.2)}), (38, {**START, **crash, "move hips": (0, -.10, -.32), "size head": (.99, .99, 1.02), "size boat": (1, 1, 1), "size mantle": (1, 1, 1), "size belly": (1.1, 1.1, .92), "move boat": (0, 0, .03), **gape(.6)}), (44, {**START, **crash, "move hips": (0, -.08, -.30), "size head": (1.01, 1.01, .99), "size boat": (1, 1, 1), "size mantle": (1, 1, 1), "move boat": (0, 0, 0), **gape(.3)}), (60, START)]
TUCK = T((.50, .06, .46), (.66, .18, .26), (.62, .36, .15), (.44, .52, .11), 40, 40); FLING = T((.70, -.02, .50), (1.10, -.08, .30), (1.46, -.16, .18), (1.80, -.26, .13), -45, 0)
tuck = {**{n: T((.50, .06 * i, .46), (.66, .18 * i, .26), (.62, .36 * i, .15), (.44, .52 * i, .11), 40, 40 * i) for n in ALL for i in ((1 if n[1] == "L" else -1),)}, "2R": T((.60, -.05, .72), (.80, -.10, 1.02), (.86, -.12, 1.36), (.72, -.10, 1.66), 25), "move hips": (0, .0, -.12), "hips": (6, 0, -34), "spin": (-34,), "head": (8, 0, -8), "size mantle": (1.07, 1.07, .92), "size belly": (.94, .94, 1), **angry(), "lid.L": (.25,), "lid.R": (.25,), "swing": (0, 0, 20)}
fling = lambda k, yaw, up, curl: {**{n: T((.70, -.05 * i * k, .50 + up * .3), (1.10, -.14 * i * k, .30 + up), (1.46, -.26 * i * k, .17 + up), (1.80, -.42 * i * k, .13 + up), curl, -16 * i * k) for n in ALL for i in ((1 if n[1] == "L" else -1),)}, "2R": T((.74, .05 * k, .72), (1.12, .16 * k, .82), (1.40, .24 * k, 1.05), (1.50, .28 * k, 1.38), 10), "spin": (yaw,), "hips": (0, 0, yaw), "move hips": (0, 0, .07), "head": (-7, 0, 6), "size mantle": (.96, .96, 1.05), "size belly": (1.08, 1.08, 1), **angry(), **gape(.9), "swing": (-24, 14, 20)}
wave = [(0, START), (9, {**START, "move hips": (0, 0, .06), "hips": (-4, 0, -8), "spin": (-8,), **{n: push(REST[n], -.18, 0, .10, 20) for n in ALL if n[0] != "2"}, "2L": push(BECKON, -.15, 0, -.10, 20), **angry(.5)}), (20, {**START, **tuck}), (28, {**START, **tuck, "move hips": (0, 0, -.16), "hips": (7, 0, -44), "spin": (-44,), "size mantle": (1.10, 1.10, .89)}), (32, {**START, **fling(1, 8, .0, -40)}), (35, {**START, **fling(.4, 34, .02, -25)}), (39, {**START, **fling(-.4, 38, .0, 20), **gape(.5)}), (48, {**START, **{n: push(REST[n], .06, 0, 0, 10) for n in ALL if n[0] != "2"}, "spin": (14,), "hips": (1, 0, 14), "swing": (12, -6, 20), **gape(.2)}), (60, START)]
def howl(j):
    k = (-1) ** j; r = {"1L": T((.74, .22, .96), (1.00, .55, 1.28), (1.20, .80, 1.62), (1.30, .92, 2.00), 55 + 8 * k, 12), "1R": T((.74, .22, .96), (1.00, .55, 1.28), (1.20, .80, 1.62), (1.30, .92, 2.00), 55 - 8 * k, 12), "2L": T((.68, .10, .90), (1.05, .25, 1.00), (1.40, .38, 1.25), (1.62, .42, 1.60), 45 - 8 * k), "2R": T((.68, .08, .92), (1.03, .22, 1.10), (1.34, .32, 1.38), (1.46, .36, 1.74), 25)}
    return {**r, **{n: T((.62, 0, .74), (.92, .02, .44), (1.18, .02, .16), (1.42, .0, .11), 20 + 8 * k, 10) for n in ("3L", "3R", "4L", "4R")}, "move hips": (.006 * k, .10, .24), "hips": (-15, 0, 0), "head": (-9 + 1.2 * k, 1.5 * k, 0), "size mantle": (1.05, 1.05, 1.03), "size belly": (1.04, 1.04, 1), **gape(1.15 + .06 * k), **angry(1.15), "swing": (4 * k, 10, 20), "sail": (20 + 8 * k, 0, 0)}
roar = [(0, START), (10, {**START, **low_, "hips": (9, 0, 0), "head": (9, 0, 0), "1L": push(REST["1L"], -.22, 0, .15, 50), "1R": push(REST["1R"], -.22, 0, .15, 50), "lid.L": (.5,), "lid.R": (.5,), **angry(.6)}), (20, {**START, **howl(0), "move hips": (0, .11, .27), **gape(.8)}), *[(24 + 3 * j, {**START, **howl(j)}) for j in range(7)], (52, {**START, "move hips": (0, .02, .03), "hips": (2, 0, 0), "head": (3, 0, 0), **gape(.25), "swing": (0, -8, 20)}), (62, START)]
hurt = [(0, START), (3, {**START, "move hips": (0, .13, -.09), "hips": (-9, 0, 5), "head": (-11, 7, 7), "size mantle": (1.07, 1.05, .92), "lid.L": (.9,), "lid.R": (.9,), **gape(.7), "1L": push(REST["1L"], -.15, .08, .28, 40), "1R": push(REST["1R"], -.12, .08, .20, 40), "2L": push(BECKON, -.08, .10, .10, 20), "2R": push(CARRY, -.05, .06, .04), "swing": (6, 16, 20)}), (8, {**START, "move hips": (0, .05, -.05), "hips": (3, 0, 2), "head": (4, -2, 2), "size mantle": (.98, .98, 1.03), "lid.L": (.35,), "lid.R": (.35,), **gape(.2), "swing": (-2, -8, 20)}), (15, START)]
def limp(n, z=0., k=1.):
    i = 1 if n[1] == "L" else -1; w = (.24, -.20, .28, -.26)[int(n[0]) - 1] * (1 if n[1] == "L" else -.8); return T((.72, .15 * w, .25 + z), (1.10, .7 * w, .14 + z * .6), (1.42, w * 1.0, .13 + z * .3), (1.72, w * .5, .10), -28 * k, 25 * (1 if w > 0 else -1))
DEAD = {**{n: limp(n) for n in ALL}, "move hips": (0, -.04, -.42), "hips": (4, 5, 0), "head": (9, 9, 6), "size head": (1.14, 1.12, .66), "size boat": (.90, .90, 1.36), "size mantle": (1.08, 1.08, .86), "size belly": (1.30, 1.30, .50), "lid.L": (1,), "lid.R": (1,), "boat": (6, 12, -14), "move boat": (.07, -.05, -.07), "move brow.L": (0, 0, .015), "move brow.R": (0, 0, .015), "jaw": (8, 0, 0), "beak": (-3, 0, 0), "sail": (10, 0, 0), "rope1": (-10, -10, 0), "rope2": (0, 0, 0), "swing": (0, 0, 50), **{b + n: (q, 0, 0) for b, q in (("feel", -34), ("chin", -62)) for n in "LR"}}
death = [(0, START), (6, {**START, **howl(0), "move hips": (0, .10, .12), "hips": (-10, 0, 4), "head": (-10, 6, 0), "lid.L": (.3,), "lid.R": (.3,), "brow.L": (0, 8, 0), "brow.R": (0, -8, 0), "move brow.L": (0, 0, .02), "move brow.R": (0, 0, .02)}), (18, {**START, "move hips": (.03, .03, .02), "hips": (2, -5, -3), "head": (-4, -8, -4), "lid.L": (.55,), "lid.R": (.55,), **{n: push(REST[n], .10, 0, 0, -10) for n in ("3L", "3R", "4L", "4R")}, "1L": T((.70, .06, .70), (1.06, .16, .80), (1.36, .24, .78), (1.60, .28, .62), 10), "1R": T((.70, .06, .62), (1.05, .14, .60), (1.36, .20, .44), (1.62, .24, .24), 0), "2L": push(BECKON, .10, .05, -.10, -20), "2R": push(CARRY, .15, .0, -.22, -10), **gape(.6), "move brow.L": (0, 0, .02), "move brow.R": (0, 0, .02)}),
         (32, {**START, **DEAD, **{n: limp(n, .10, .5) for n in ALL}, "2R": T((.72, .0, .46), (1.10, .0, .42), (1.42, .0, .36), (1.70, .0, .24), -10), "move hips": (0, -.03, -.20), "hips": (5, 1, 0), "head": (8, 2, 2), "size mantle": (1.06, 1.06, .93), "size belly": (1.08, 1.08, .9), "lid.L": (.85,), "lid.R": (.85,), "boat": (1, 2, -2), "move boat": (0, 0, -.01), **gape(.5)}), (40, {**START, **DEAD, "move hips": (0, -.04, -.43), "size head": (1.20, 1.18, .58), "size boat": (.86, .86, 1.5)}), (46, {**START, **DEAD, "size head": (1.11, 1.09, .72), "size boat": (.92, .92, 1.28), "head": (8, 8, 6)}), (54, {**START, **DEAD}), (62, {**START, **DEAD})]
CLIPS = {"Idle": (90, idle), "Walk": (FRAMES, walk), "Punch": punch, "Slam": slam, "Wave": wave, "Roar": roar, "Hit": hurt, "Death": death}
if __name__ == "__main__": kit.finish("Kraken", parts, rig, CLIPS, OUT, {"Skin": {"rough": .55}, "Eye": {"rough": .2, "relief": False}, "Glow": {"rough": .3, "relief": False, "glow": (RUNE, 1.3)}, "Wood": {"rough": .85}, "Metal": {"rough": .38, "metal": .35}}, size=1024)
