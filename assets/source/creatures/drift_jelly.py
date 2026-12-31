"""Drift Jelly: a jellyfish that swims through the air. A clear bell with a glowing heart and a frilled rim, four ruffled arms and six thin tentacles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT = start()[0]
PINK, LILAC, DEEP, PALE, CREAM, BLUSH = map(rgb, ("ff86bf", "b48cf2", "7a4fc4", "ffd3ec", "fff3fb", "ff5f96")); GOLD = rgb("fff0b0")
BASE, LOBES = 1.40, 11                             # height of the bell's opening, waves of its rim
def around(X, Y): return np.arctan2(X, -Y)         # 0 in front, so that the frill is the same on both sides

# ---------- the bell ----------
s = Sculpt((0, -.60, 1.24), (.60, .60, 2.06), .006)
s.add(ball((0, 0, 1.56), (.415, .405, .445), p=2.15), "bell")
s.cut(shape(lambda X, Y, Z: Z - BASE + .02, (-.6, -.6, 1.05), (.6, .6, 1.42)), .03)
def frill(X, Y, Z):
    """Rim: a ring that swells into lobes, wavy up and down."""
    w = np.cos(LOBES * around(X, Y)); r = .034 + .015 * w; return (np.hypot((np.hypot(X, Y) - .415 - .022 * w) * .8, (Z - BASE + .012 + .022 * w) * .85) - r) * .8
s.add(shape(frill, (-.54, -.54, 1.28), (.54, .54, 1.50)), "rim", .07)
s.cut(ball((0, 0, 1.33), (.36, .36, .13)), .03, "under")
EYE, LOOK, R = (.172, -.352, 1.605), (.36, -.92, .16), .106; socket(s, EYE, R, LOOK, "lid", 1.03, .96, 8, 1.13, .03)
s.cut(shape(lambda X, Y, Z: np.maximum(np.maximum((np.hypot(X / 1.25, Z - 1.512) - .050) * .8, Z - 1.508 - 1.2 * X * X), Y + .33), (-.12, -.55, 1.42), (.12, -.30, 1.56)), .010, "mouth")
def paint(k):
    P, T = k.P, k.tag; z, a = P[:, 2], around(P[:, 0], P[:, 1]); up = ease(1.42, 1.98, z)
    c = mix(flat(LILAC, len(P)), PINK, ease(.05, .75, up)); c = mix(c, PALE, .55 * ease(.80, 1, up)); c = mix(c, DEEP, .30 * ease(1.60, 1.44, z))
    ray = ease(.80, .97, np.cos(LOBES * a)) * ease(1.93, 1.82, z); c = mix(c, PALE, .50 * ray * (1 - ease(-.1, -.3, P[:, 1]) * ease(1.76, 1.70, z)))                                                # stripes run down to the lobes
    for x, y, r in ((.17, .10, .052), (.05, .21, .036), (.25, -.03, .034), (.12, -.09, .030), (.22, .22, .030)): c = mix(c, CREAM, .85 * ease(r * 1.15, r * .85, np.hypot(np.abs(P[:, 0]) - x, P[:, 1] - y)) * (z > 1.6))
    c = mix(c, CREAM, .85 * ease(1.455, 1.40, z)); c = mix(c, PINK, .55 * ease(1.375, 1.35, z)); c = np.where((T == "under")[:, None], mix(PINK, DEEP, .5), c)
    q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; c = mix(c, BLUSH, .75 * ease(.055, .02, np.linalg.norm((q - [.245, -.335, 1.49]) * [1, 1, 1.35], axis=1)))
    c = mix(c, DEEP * .45, ease(R * 1.30, R * 1.10, np.linalg.norm(q - EYE, axis=1))); m = T == "mouth"; c = np.where(m[:, None], rgb("4a1440"), c); return mix(c, rgb("ff7d9c"), m * ease(1.488, 1.478, z))
def bell_w(P): r = ease(1.52, 1.39, P[:, 2]); return {"rim": r, "bell": 1 - r}
parts = [Skin("body", s, paint, {"lid": "bell", "mouth": "bell", "*": bell_w}, 4600, "Jelly", focus=((0, -.38, 1.58), .36, .6), ease_w=2)]; axes = {}
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "bell", ("7a5cd0", "2a1850"), (34, 60), "fbf8ff", (.32, .36))); q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, mix(PINK, DEEP, .35), "lid." + n, 62); parts.append(q)
def glow(name, c, r, bone, n=(10, 7)): P, F = globe((0, 0, 0), 1, *n); return Hard(name, np.array(c) + P * r, F, flat(GOLD, len(P)), bone, "Core")
parts.append(glow("heart", (0, .03, 1.66), (.105, .105, .10), "core", (14, 9)))
parts += [glow("petal%d" % j, (.135 * math.cos(q), .03 + .135 * math.sin(q), 1.70), (.062, .062, .045), "core") for j, q in enumerate(np.radians((45, 135, 225, 315)))]   # the four rings of a moon jelly

# ---------- arms and tentacles: chains of bones; each hangs from the bell on its own springs ----------
CHAINS = {}                                        # name -> (way out, points where the bones meet)
def outwards(q): return np.array([math.cos(q), math.sin(q), 0]), np.array([-math.sin(q), math.cos(q), 0])
def ruffle(name, q, length, turns=3.6, ns=22, nt=7):
    """Arm: a ribbon with a thick middle and two wavy edges, twisted a little on its way down."""
    out, side = outwards(q); line = spline([out * r + [0, 0, z] for r, z in ((.07, 1.50), (.10, 1.36), (.135, 1.36 - length * .5), (.115, 1.36 - length))], 8); CHAINS[name] = out, [line[4], line[14], line[-1]]; bm = bmesh.new(); C = []
    for face in (1, -1):
        for t in np.linspace(0, 1, ns):
            p = np.array([np.interp(t, np.linspace(0, 1, len(line)), line[:, a]) for a in range(3)]); w = (.105 * ease(0, .3, t) * (1 - .5 * t) + .025) * math.sqrt(1 - .96 * ease(.86, 1, t)); u = side * math.cos(.9 * t) + out * math.sin(.9 * t); n = np.cross(u, (0, 0, 1))
            for v in np.linspace(-1, 1, nt):
                e = abs(v); wave = e ** 1.5 * .060 * (1 - .4 * t) * math.sin(math.tau * turns * t + (1.8 if v > 0 else 0)) * ease(.05, .3, t); bm.verts.new(p + u * v * w + n * (wave + face * (.004 + .018 * (1 - e ** 1.5) * (1 - .5 * t)))); C.append(mix(mix(mix(PINK, LILAC, .25 + .5 * t), DEEP, .35 * (1 - e) * (1 - t)), CREAM, .9 * ease(.4, .9, e)))
    bm.verts.ensure_lookup_table(); g = ns * nt; F = []
    for a in range(ns - 1):
        for b in range(nt - 1): f = (a * nt + b, a * nt + b + 1, (a + 1) * nt + b + 1, (a + 1) * nt + b); F += [f, tuple(x + g for x in f[::-1])]
    rim = [a * nt for a in range(ns)] + [(ns - 1) * nt + b for b in range(1, nt)] + [a * nt + nt - 1 for a in range(ns - 2, -1, -1)] + list(range(nt - 2, 0, -1)); F += [(a, b, b + g, a + g) for a, b in zip(rim, rim[1:] + rim[:1])]
    for f in F: bm.faces.new([bm.verts[x] for x in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); parts.append(Hard(name, [v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], C, ([name + "a", name + "b"], .09)))
def thread(name, q, L):
    """Tentacle: thin, a little wavy, with a glowing drop at its end."""
    out, side = outwards(q); line = [(*(out * r + side * b + [0, 0, 1.41 - L * t]), w) for t, r, b, w in ((0, .315, 0, .022), (.17, .345, .012, .021), (.36, .36, -.012, .018), (.55, .345, -.02, .0155), (.75, .33, .012, .013), (.92, .345, .018, .011), (1, .35, .010, .010))]
    J = [np.array(line[i][:3]) for i in (0, 2, 4, 6)]; CHAINS[name] = out, J; parts.append(horn(name, line, [LILAC, mix(PINK, LILAC, .4), PALE], ([name + c for c in "abc"], .13), 6, k=2)); parts.append(glow("drop" + name, J[-1] - [0, 0, .015], (.026, .026, .034), name + "c", (7, 5)))
for j, q in enumerate((45, 135, 225, 315)): ruffle("arm%d" % j, math.radians(q), (.50, .56, .54, .47)[j])
for j, (q, l) in enumerate(((-62, .88), (-2, .98), (58, 1.02), (122, .95), (182, 1.02), (242, .92))): thread("ten%d" % j, math.radians(q), l)
B = {"root": ((0, 0, 0), (0, 0, .3), None), "body": ((0, 0, BASE), (0, 0, 1.6), "root"), "bell": ((0, 0, BASE), (0, 0, 1.8), "body"), "rim": ((0, 0, 1.46), (0, 0, 1.36), "bell"), "core": ((0, .03, 1.60), (0, .03, 1.75), "bell"),
     **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .05), "bell") for i, n in ((1, "L"), (-1, "R"))}}
for name, (_, J) in CHAINS.items():
    for j, (a, b) in enumerate(zip(J[:-1], J[1:])): B[name + "abc"[j]] = (tuple(a), tuple(b), name + "abc"[j - 1] if j else "body")
rig = Rig(B, axes=axes, ground=False)

# ---------- motion: a clip is written as a few numbers per frame, and the chains swing after them ----------
# x, y, z: metres; tilt, roll, spin: degrees, + tilt turns the face down; pulse: 1 draws the rim together; flat: the bell's height; eyes: 1 shut.
# out, fore: degrees by which the three joints of a chain lean away from the middle or forwards; curl: sideways bend of a chain that lies flat.
REST = dict(x=0, y=0, z=0, tilt=0, roll=0, spin=0, pulse=0, flat=1, eyes=0, out=(0, 0, 0), fore=(0, 0, 0), curl=0)
def turned(v): v = V(v); return Matrix.Rotation(math.radians(v.length), 4, v.normalized()) if v.length > 1e-6 else Matrix()
def swim(states, loop=False, speed=(13, 10.5, 8.5), damp=.32, drag=95):
    """States of all frames -> poses. Every joint is a damped spring that follows the joint above it and is left behind when the bell speeds up."""
    states = [{**REST, **q} for q in states]; n = len(states); state = (lambda i: states[i % (n - 1)]) if loop else (lambda i: states[min(max(i, 0), n - 1)]); poses = []; dt = 1 / FPS / 6; first = (n - 1) * 3 if loop else 0
    def goal(q, out, j): return np.array([out[1] * q["out"][j] - q["fore"][j], -out[0] * q["out"][j]])
    A = np.array([[goal(states[0], o, j) for j in range(3)] for o, _ in CHAINS.values()]); W = np.zeros_like(A)
    for i in range(first + n):
        q = state(i); at = lambda k: np.array([state(k)["x"], state(k)["y"]]); push = (at(i + 1) - 2 * at(i) + at(i - 1)) * FPS * FPS
        if i >= first:
            u, f = q["pulse"], q["flat"]; w = 1 - .17 * u; wide = min(1.25, f ** -.4) * (1 - .03 * u); p = {"move body": (q["x"], q["y"], q["z"]), "body": (q["tilt"], q["roll"], q["spin"]), "size bell": (wide, wide, f * (1 + .07 * u)), "size rim": (w, w, 1 + .25 * u), "move core": (0, 0, .02 * u), "lid.L": (q["eyes"],), "lid.R": (q["eyes"],)}
            keep = 1 if loop or f < .5 else min(1, (n - 1 - i) / 5)
            for c, (name, (o, J)) in enumerate(CHAINS.items()):
                last = turn(p["body"])
                for j in range(len(J) - 1): a = goal(states[0], o, j) * (1 - keep) + A[c, j] * keep; m = Matrix.Rotation(math.radians(q["curl"] * (j + .5) * (1 if c % 2 else -1)), 4, "Z") @ turned((*a, 0)); p[name + "abc"[j]] = tuple(math.degrees(e) for e in (last.inverted() @ m).to_euler("XYZ")); last = m
                if name[0] == "t": r = .315 * (wide * w - 1); p["move " + name + "a"] = (o[0] * r, o[1] * r, 0)      # it sits on the rim
            poses.append((len(poses), p))
        for _ in range(6):
            for c, (o, J) in enumerate(CHAINS.values()):
                for j in range(len(J) - 1):
                    lead = A[c, j - 1] - goal(q, o, j - 1) if j else np.array([q["tilt"], q["roll"]]) * .5; k = speed[j] * (1 + .05 * (c % 3)); W[c, j] += (k * k * (goal(q, o, j) + .75 * lead - A[c, j]) - 2 * damp * k * W[c, j] + drag * np.array([-push[1], push[0]])) * dt; A[c, j] += W[c, j] * dt
    return poses
def looped(frames, state): poses = swim([state(i / frames) for i in range(frames + 1)], True); return frames, lambda t: poses[int(round(t * frames)) % frames][1]
def keyed(*keys, **k):
    K = [(t, {n: v if isinstance(v, tuple) else (v,) for n, v in {**REST, **q}.items()}) for t, q in keys]; return swim([{n: v if isinstance(REST[n], tuple) else v[0] for n, v in between(K, i).items()} for i in range(K[-1][0] + 1)], **k)
def beat(u): u %= 1; return float(ease(0, .28, u) * (1 - ease(.34, 1, u)))                       # quick squeeze, slow opening
def idle(t):
    a = t * math.tau; b = beat(2 * t); return dict(x=.02 * math.sin(a), z=.05 * math.sin(2 * a - 2), tilt=2 * math.sin(a), roll=3 * math.sin(a + 1), pulse=b, eyes=max(0, 1 - abs(t - .72) / .04), out=(13 - 17 * b, 9 - 9 * b, 5 - 5 * b), fore=(3 * math.sin(a), 6 * math.sin(a - .8), 9 * math.sin(a - 1.6)))
def walk(t):
    a = t * math.tau; b = beat(t); return dict(y=-.05 * math.sin(a - 1.6), z=.07 * math.sin(a - 1.9), tilt=17 + 5 * math.sin(a - .6), roll=2 * math.sin(a), pulse=1.15 * b, out=(12 - 20 * b, 6 - 8 * b, 3), fore=(-17, -30, -38))
print("STRIDE 1.80 m/s")                           # it floats: this is only the speed at which the strokes look right
LOW = -1.335; DEAD = dict(y=.05, z=LOW, flat=.26, eyes=1, out=(84, 88, 89), curl=24, spin=10)
clips = {"Idle": looped(72, idle), "Walk": looped(30, walk),
         "Attack": keyed((0, {}), (5, dict(y=.08, z=.10, tilt=8, pulse=.7, out=(-4, -4, 0), fore=(-14, -30, -30))), (9, dict(y=.20, z=.24, tilt=20, pulse=1.2, fore=(-34, -80, -115), eyes=.35)), (12, dict(y=.20, z=.24, tilt=12, pulse=1.1, fore=(-20, -80, -125), eyes=.35)),
                         (15, dict(y=-.30, z=.04, tilt=-32, pulse=-.5, out=(5, 5, 5), fore=(86, 92, 94))), (20, dict(y=-.42, z=-.02, tilt=-30, pulse=-.3, out=(6, 6, 6), fore=(76, 78, 76))), (27, dict(y=-.14, z=.02, tilt=-6, pulse=.6, fore=(16, 24, 30))), (36, {}), speed=(40, 36, 32), damp=.6, drag=20),
         "Hit": keyed((0, {}), (3, dict(y=.17, z=.05, tilt=-20, roll=9, pulse=1.1, eyes=1, fore=(20, 26, 30))), (7, dict(y=.08, z=-.03, tilt=7, roll=-4, pulse=-.2, eyes=.4)), (14, {}), speed=(20, 17, 14), damp=.5),
         "Death": keyed((0, {}), (4, dict(y=.10, z=.10, tilt=-16, roll=8, pulse=1.1, flat=1.05, eyes=.6)), (9, dict(y=.09, z=-.02, tilt=6, roll=-5, pulse=-.4, flat=.86, eyes=1, out=(30, 34, 36))), (17, {**DEAD, "z": LOW + .10, "flat": .50, "out": (78, 88, 92)}), (20, {**DEAD, "flat": .20, "pulse": -.35}), (24, {**DEAD, "flat": .31}), (28, DEAD), (38, DEAD), speed=(24, 22, 20), damp=1., drag=0)}
finish("DriftJelly", parts, rig, clips, OUT, {"Jelly": {"rough": .14, "alpha": .74}, "Skin": {"rough": .4, "relief": False}, "Eye": {"rough": .15, "relief": False}, "Core": {"rough": .4, "glow": (rgb("ffb84a"), 1.7), "relief": False}})
