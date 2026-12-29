"""Shroom: a stout little mushroom with a face, a ragged ring under its red cap and two feet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT = start()[0]
RED, DARKRED, ORANGE, CREAM, SHADE, SPOT, FOOT, MOSS, MOUTH = map(rgb, ("c92f22", "7d1620", "ee6a33", "f1dfb8", "b08d62", "fff4d8", "8b6240", "6d9a3a", "3a1620"))
rng = np.random.default_rng(3); TOP = np.array((0, .06, .93)); TILT = np.array(turn((-9, 3, 0)).to_3x3())
s = Sculpt((-.72, -.72, -.02), (.72, .8, 1.5), .0075, sym=False)
s.add(tube([(0, .01, .41, .27), (0, 0, .52, .25), (0, .02, .70, .20), (0, .05, .90, .19)]), "stem")
for a in range(7): q = math.tau * a / 7 + .3; s.add(ball((.2 * math.cos(q), .2 * math.sin(q) + .01, .27), (.09, .09, .08)), "stem", .07)                       # swollen foot of the stem
for i in (1, -1): s.add(tube([(i * .13, .01, .27, .095), (i * .15, 0, .1, .078)]), "foot", .025); s.add(ball((i * .165, -.055, .075), (.125, .185, .085), (0, 0, i * -10)), "foot", .03)
for i in (1, -1): s.add(tube([(i * .235, -.02, .44, .05), (i * .335, -.05, .40, .05), (i * .385, -.10, .35, .062)]), "arm", .04)                                           # stubby arms
def local(X, Y, Z): d = [X - TOP[0], Y - TOP[1], Z - TOP[2]]; return [d[0] * TILT[0, i] + d[1] * TILT[1, i] + d[2] * TILT[2, i] for i in range(3)]
def cap(X, Y, Z):
    x, y, z = local(X, Y, Z); a = np.arctan2(y, x); R = .60 + .018 * np.sin(3 * a + 1) + .012 * np.sin(7 * a); r = np.hypot(x, y); up = np.sqrt((r / R) ** 2 + (np.maximum(z, 0) / .47) ** 2 + (np.minimum(z, 0) / .115) ** 2); return (up - 1) * .30
def under(X, Y, Z):
    x, y, z = local(X, Y, Z); a = np.arctan2(y, x); r = np.hypot(x, y); return (np.sqrt((r / .515) ** 2 + ((z + .13) / .20) ** 2) - 1) * .19 + .016 * (.5 + .5 * np.cos(a * 34)) * ease(.1, .3, r)                               # hollow with gills
C = Sculpt((-.72, -.72, -.02), (.72, .8, 1.5), .0075, sym=False); box = ((-.7, -.65, .62), (.7, .78, 1.49)); C.add(shape(cap, *box), "cap", 0); C.cut(shape(under, *box), .015, "gill")
SPOTS = []
for lat, lon, r in ((82, 20, .125), (52, -95, .115), (48, -20, .10), (50, 48, .12), (46, 118, .105), (52, 190, .115), (22, -62, .085), (20, -128, .07), (17, -8, .08), (19, 80, .085), (18, 155, .08), (24, 222, .075), (33, -160, .05), (32, 15, .045), (68, 130, .05)):
    e, o = math.radians(lat), math.radians(lon); d = np.array((math.cos(e) * math.cos(o), math.cos(e) * math.sin(o), math.sin(e))); p = d * (.60, .60, .47); n = unit(d / (.60, .60, .47)); SPOTS.append((TOP + TILT @ p, TILT @ n, r))
def wart(c, n, r, seed):
    u = unit(np.cross(n, (.3, 1, .2))); v = np.cross(n, u)
    def f(X, Y, Z): d = [X - c[0], Y - c[1], Z - c[2]]; x, y, z = [sum(d[i] * e[i] for i in range(3)) for e in (u, v, n)]; a = np.arctan2(y, x); R = r * (1 + .13 * np.sin(3 * a + seed) + .07 * np.sin(5 * a + 2 * seed)); return (np.sqrt((np.hypot(x, y) / R) ** 2 + (z / .042) ** 2) - 1) * .036
    return shape(f, c - r * 1.35, c + r * 1.35)
C.add([wart(c, n, r, i * 1.7) for i, (c, n, r) in enumerate(SPOTS)], "spot", .006)
def ring(X, Y, Z):                                                                                                                                                      # ragged skirt on the stem
    a = np.arctan2(Y - .03, X); r = np.hypot(X, Y - .03); t = np.clip((.735 - Z) / .15, 0, 1); hem = .60 + .022 * np.sin(9 * a) + .012 * np.sin(5 * a + 1); return np.maximum(np.abs(r - .20 - .13 * t ** 1.4 - .012 * t * np.sin(9 * a + .6)) - .013, np.maximum(hem - Z, Z - .75)) * .8
s.add(shape(ring, (-.4, -.4, .55), (.4, .45, .77)), "ring", .012)
for x, y, z, h, r in ((-.17, .19, .30, .15, .095), (-.25, .09, .28, .09, .066)): s.add(tube([(x * .9, y * .9, z - .02, .03), (x * 1.15, y * 1.15, z + h * .7, .022)]), "baby", .015); s.add(ball((x * 1.18, y * 1.18, z + h * .8), (r * 1.15, r * 1.15, r * .42), (12, -16, 0)), "babycap", .004)
EYE, LOOK, R = (.105, -.232, .475), (.30, -.95, .10), .076
for i in (1, -1): socket(s, np.array(EYE) * [i, 1, 1], R, np.array(LOOK) * [i, 1, 1], "lid", 1.02, .84, 22 * i, 1.17, .02)
s.cut(shape(lambda X, Y, Z: np.maximum((np.hypot(X / 1.2, Z - .325) - .062) * .8, np.maximum(Z - .335 - .6 * X * X, Y + .235)), (-.13, -.45, .2), (.13, -.2, .42)), .01, "mouth")
def noise(P, f, seed=0): r = np.random.default_rng(seed); return sum(np.sin(P @ (unit(r.normal(size=3)) * f * (1 + .35 * i)) + r.uniform(0, 6)) for i in range(5)) / 5
def paint(k):
    P, N, T = k.P, k.N, k.tag; z = P[:, 2]; a = np.arctan2(P[:, 1] - .02, P[:, 0]); c = mix(flat(SHADE, len(P)), CREAM, ease(.10, .42, z)); c = mix(c, SHADE, .45 * ease(.60, .80, z)); c = mix(c, SHADE, .35 * ease(.2, .9, np.sin(a * 23 + 2 * np.sin(z * 9))) * ease(.5, .2, z)); c = mix(c, SHADE, .22 * ease(.1, .6, noise(P, 26)))
    c = mix(c, SPOT, .7 * (T == "ring")); c = np.where((T == "foot")[:, None], mix(flat(FOOT, len(P)), SHADE, ease(.10, .24, z)), c); c = np.where((T == "arm")[:, None], CREAM * .93, c); c = np.where((T == "baby")[:, None], CREAM, c); c = np.where((T == "babycap")[:, None], mix(flat(CREAM, len(P)), ORANGE * .8, ease(.0, .5, N[:, 2])), c)
    c = mix(c, MOSS, .85 * ease(.12, .5, noise(P, 17, 4) + .5 * ease(.32, .16, z) - .32) * ease(.40, .22, z) * ((T == "stem") | (T == "foot"))); c = mix(c, rgb("e88a78"), .55 * ease(.075, .03, np.linalg.norm(np.c_[np.abs(P[:, 0]) - .205, P[:, 1] + .185, z - .365], axis=1)))
    c = np.where((T == "mouth")[:, None], mix(flat(MOUTH, len(P)), rgb("d9606a"), ease(.30, .285, z)), c); d = np.linalg.norm(np.c_[np.abs(P[:, 0]), P[:, 1:]] - EYE, axis=1); c = mix(c, SHADE * .35, .9 * ease(R * 1.33, R * 1.14, d)); return c * (1 - .2 * ease(.3, .95, -N[:, 2]))[:, None]
def paintcap(k):
    P, N, T = k.P, k.N, k.tag; q = (P - TOP) @ TILT; h = q[:, 2] / .47; r = np.hypot(q[:, 0], q[:, 1]) / .6; a = np.arctan2(q[:, 1], q[:, 0]); c = mix(flat(RED, len(P)), ORANGE, .75 * ease(.55, 1., h)); c = mix(c, DARKRED, .75 * ease(.30, -.12, h)); c = mix(c, DARKRED, .28 * ease(.2, .8, np.sin(a * 31 + 3 * noise(P, 6))) * ease(.8, .1, h)); c = mix(c, ORANGE, .25 * ease(.1, .6, noise(P, 14, 2)))
    near = np.min([np.linalg.norm(P - s0, axis=1) - r0 for s0, _, r0 in SPOTS], 0); c = mix(c, DARKRED, .5 * ease(.03, .0, near)); c = np.where((T == "spot")[:, None], mix(flat(SPOT, len(P)), SHADE, .5 * ease(.1, .6, noise(P, 34, 8)) + .25 * ease(-.03, .0, near)), c)
    g = mix(flat(CREAM * .92, len(P)), SHADE * .55, ease(.1, .9, .5 + .5 * np.cos(a * 34))); return np.where((T == "gill")[:, None], mix(g, SHADE * .5, ease(.75, .3, r)), c)
def stem(P): t, h = ease(.55, .78, P[:, 2]), ease(.22, .46, P[:, 2]); return {"cap": .55 * t, "stem": h * (1 - .55 * t), "low": (1 - h)}
W = {"*": stem, "foot": lambda P: (lambda h: {"foot.*": 1 - h, "low": h})(ease(.12, .24, P[:, 2])), "arm": lambda P: (lambda h: {"arm.*": h, "stem": 1 - h})(ease(.22, .29, np.abs(P[:, 0]))), "baby": "low", "babycap": "low"}
def capw(P): q = (P - TOP) @ TILT; f = ease(.25, .62, np.hypot(q[:, 0], q[:, 1])) * .8; F, L = ease(-.15, .15, -q[:, 1]), ease(-.15, .15, q[:, 0]); return {"cap": 1 - f, "rimF": f * F * .7, "rimB": f * (1 - F) * .7, "rim.L": f * L * .3, "rim.R": f * (1 - L) * .3}
parts = [Skin("body", s, paint, W, 5200, focus=((0, -.25, .44), .32, .5), pieces=1), Skin("cap", C, paintcap, capw, 3600)]; axes = {}
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "stem", ("5a3520", "1c0f0c"), (32, 58), "fffaf0")); q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, SHADE, "lid." + n, 42, 190, 20); parts.append(q)
parts += [horn("fang" + n, [(i * .036, -.25, .345, .012), (i * .036, -.256, .325, .009), (i * .034, -.254, .300, .0015)], [rgb("fffaf0")] * 2, "stem", 6) for i, n in ((1, "L"), (-1, "R"))]
rig = Rig({"root": ((0, 0, 0), (0, 0, .1), None), "low": ((0, 0, .12), (0, 0, .3), "root"), "stem": ((0, 0, .26), (0, .03, .7), "low"), "cap": ((0, .05, .76), (0, .08, 1.3), "stem"), "rimF": ((0, -.2, .98), (0, -.55, .92), "cap"), "rimB": ((0, .3, 1.0), (0, .62, .98), "cap"), "rim.L": ((.25, .05, .98), (.6, .05, .93), "cap"), "rim.R": ((-.25, .05, .98), (-.6, .05, .93), "cap"),
           **{a + "." + n: ((i * p[0], *p[1:]), (i * q[0], *q[1:]), up) for i, n in ((1, "L"), (-1, "R")) for a, p, q, up in (("foot", (.15, 0, .20), (.165, -.15, .05), "root"), ("arm", (.25, -.02, .43), (.38, -.10, .35), "stem"), ("lid", EYE, (EYE[0], EYE[1], EYE[2] + .05), "stem"))}},
          springs=(("rimF", {"cap": .8, "stem": .8, "low": .6, "move low": .7}, 17, .25, .9, 20), ("rimB", {"cap": .8, "stem": .8, "low": .6, "move low": -.7}, 15, .25, .9, 20)), axes=axes)
def idle(t):
    a = t * math.tau; b = max(0, 1 - abs(t - .62) / .045); u = math.sin(2 * a); w = 1 - .018 * u
    return {"size low": (w, w, 1 + .035 * u), "stem": (1.5 * math.sin(a), 2.5 * math.sin(a), 0), "cap": (3 * math.sin(2 * a - 1), 3.5 * math.sin(a - .6), 0), "rimF": (-4 * math.sin(2 * a - 1.6), 0, 0), "rimB": (4 * math.sin(2 * a - 1.6), 0, 0), "arm.L": (6 * math.sin(2 * a), 8 * math.sin(a), 0), "arm.R": (6 * math.sin(2 * a), 8 * math.sin(a), 0), "lid.L": (b,), "lid.R": (b,)}
STEP, N, DOWN = .44, 14, .4
def walk(t):
    a = t * math.tau; p = {"move low": (.035 * math.sin(a), 0, .035 * abs(math.sin(a)) - .012), "low": (4, -7 * math.sin(a), 5 * math.cos(a)), "stem": (3, -4 * math.sin(a), 0), "cap": (4 * math.sin(2 * a - 1), 9 * math.sin(a - .8), 0), "rimF": (-6 * math.sin(2 * a - 1.7), 0, 0), "rimB": (6 * math.sin(2 * a - 1.7), 0, 0), "arm.L": (30 * math.cos(a), 0, 0), "arm.R": (-30 * math.cos(a), 0, 0)}
    for n, ph in (("L", 0), ("R", .5)):
        u = (t + ph) % 1
        if u < DOWN: p["move foot." + n] = (0, STEP * (u / DOWN - .5), 0); p["foot." + n] = (0, 0, 0)
        else: w = (u - DOWN) / (1 - DOWN); p["move foot." + n] = (0, STEP * (.5 - w * w * (3 - 2 * w)), .10 * math.sin(math.pi * w)); p["foot." + n] = (-24 * math.sin(math.tau * w), 0, 0)
    return p
print("STRIDE %.2f m/s" % (STEP / (DOWN * N / FPS)))
def P(low=0, stem=0, cap=0, y=0, z=0, h=1., arms=0, feet=(0, 0, 0, 0), eyes=0): w = h ** -.5; return {"low": (low, 0, 0), "stem": (stem, 0, 0), "cap": (cap, 0, 0), "move low": (0, y, z), "size low": (w, w, h), "arm.L": (arms, 0, 0), "arm.R": (arms, 0, 0), "move foot.L": (0, feet[0], feet[1]), "move foot.R": (0, feet[2], feet[3]), "lid.L": (eyes,), "lid.R": (eyes,)}
clips = {"Idle": (60, idle), "Walk": (N, walk), "Attack": [(0, P()), (6, P(-10, -10, -10, .10, -.02, .92, -50)), (11, P(-16, -16, -16, .15, -.03, .86, -80)), (14, P(-4, -8, -14, -.05, .10, 1.10, -40, (-.12, .08, -.02, .03))), (18, P(20, 25, 26, -.36, -.02, .95, 60, (-.34, 0, -.24, 0))), (21, P(19, 22, 34, -.36, -.03, .90, 60, (-.34, 0, -.24, 0))), (27, P(4, 2, -8, -.14, .02, 1.04, 0, (-.20, .05, -.10, 0))), (31, P(-3, -2, 4, -.02, 0, 1., 0)), (35, P())],
         "Hit": [(0, P()), (3, P(-9, -12, -18, .08, -.02, .86, -70, eyes=1)), (7, P(4, 5, 10, .02, 0, 1.05, 10, eyes=.4)), (13, P())],
         "Death": [(0, P()), (4, P(-10, -12, -16, .07, -.01, .92, -70, eyes=.6)), (9, P(8, 6, 10, .02, -.03, .82, 0, eyes=.8)), (17, {**P(0, -4, -20, 0, 0, 1, -60, eyes=1), "root": (-64, 0, 10), "move root": (0, .30, .2), "foot.L": (34, 0, 14), "foot.R": (28, 0, -16)}), (20, {**P(0, -4, -30, 0, 0, 1, -10, eyes=1), "root": (-50, 0, 10), "move root": (0, .30, .2), "foot.L": (34, 0, 14), "foot.R": (28, 0, -16)}), (24, {**P(0, -4, -24, 0, 0, 1, 20, eyes=1), "root": (-56, 0, 10), "move root": (0, .30, .2), "foot.L": (34, 0, 14), "foot.R": (28, 0, -16)}), (36, {**P(0, -4, -24, 0, 0, 1, 20, eyes=1), "root": (-56, 0, 10), "move root": (0, .30, .2), "foot.L": (34, 0, 14), "foot.R": (28, 0, -16)})]}
finish("Shroom", parts, rig, clips, OUT, {"Skin": {"rough": .75}, "Eye": {"rough": .2, "relief": False}})
