"""Reef Turtle: a big sea turtle on sturdy flippers, with plates on its shell and a small coral garden on top."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT = start()[0]
TEAL, DEEP, CHEEK, BELLY, OCHRE, GOLD, BROWN, SEAM, MOSS, SPROUT, PINK, ROSE, YELLOW, AMBER, STAR, PEARL = map(rgb, ("3cb39a", "1c7a78", "a9e6b4", "ffe6ae", "d98f34", "f7c964", "9a5a2c", "4b2a20", "4f9a3a", "b5dc55", "ff6fa3", "ffc0d4", "ffd22e", "e0701c", "ff5a3c", "fff0d0"))
s = Sculpt((0, -1.10, -.02), (.94, .90, .92), .006)
s.add(ball((0, .06, .305), (.50, .58, .17), p=2.3), "belly")
s.add(tube([(0, -.36, .35, .16), (0, -.56, .41, .150), (0, -.70, .52, .145)]), "neck", .05)
s.add(ball((0, -.775, .605), (.225, .235, .205)), "head", .06); s.add(ball((.115, -.84, .510), (.130, .14, .110)), "head", .05); s.add(ball((0, -.945, .532), (.125, .105, .098)), "head", .06); s.add(ball((0, -1.02, .557), (.05, .034, .05)), "head", .035)
s.add(tube([(.030, -.955, .725, .022), (.095, -.955, .762, .030), (.170, -.890, .782, .031), (.222, -.80, .745, .018)]), "head", .03)                    # stern brow
s.cut(ball((.030, -1.045, .589), (.010, .02, .009)), .006)
s.add(tube([(.28, -.36, .33, .12), (.42, -.39, .325, .115), (.52, -.42, .27, .10)]), "fore", .05); s.add(ball((.555, -.45, .205), (.20, .155, .075), (0, 40, -24)), "fore", .05)
s.add(ball((.675, -.585, .046), (.145, .245, .046), (0, 0, 18), 2.3), "paddleF", .04); s.add(ball((.765, -.785, .036), (.090, .130, .032), (0, 0, 30)), "paddleF", .05)
s.add(tube([(.28, .40, .32, .13), (.42, .36, .27, .125), (.485, .39, .18, .110), (.485, .47, .09, .10)]), "hind", .05)
s.add(ball((.525, .41, .044), (.135, .185, .044), (0, 0, 24), 2.3), "paddleH", .04)
s.add(tube([(0, .58, .28, .080), (0, .72, .25, .052), (0, .84, .20, .014)]), "tail", .04)
EYE, LOOK, R = (.130, -.918, .640), (.46, -.88, .10), .086; socket(s, EYE, R, LOOK, "head", 1.04, .94, 5, 1.16)
lip = lambda x: .490 + .010 * np.cos(np.clip(x / .045, 0, math.pi)) + .8 * np.maximum(x - .06, 0) ** 1.3                                                # a small beak, then a line that turns up a little
g = np.meshgrid(*[(np.arange(n) * s.h + s.lo[i]).astype(np.float32) for i, n in enumerate(s.D.shape)], indexing="ij"); X, Y, Z = g; before = s.D.copy()
s.D = np.maximum(s.D, np.where((Y < -.80) & (X < .165), np.minimum(.009 - np.abs(Z - lip(X)), before + .020), -9)).astype(np.float32)
SPOTS = {"head": [(0, -.80, .82), (.11, -.71, .78), (0, -.63, .76), (.20, -.72, .66), (.12, -.60, .68)], "paddleF": [(.62, -.50, .09), (.74, -.47, .08), (.62, -.63, .09), (.735, -.60, .09), (.68, -.75, .08), (.79, -.71, .07), (.775, -.84, .06), (.62, -.38, .09)], "fore": [(.36, -.42, .44), (.46, -.36, .42), (.48, -.49, .37), (.57, -.39, .33), (.57, -.53, .28), (.66, -.43, .22), (.65, -.55, .17), (.60, -.30, .20)], "paddleH": [(.44, .47, .08), (.54, .47, .08), (.50, .37, .08), (.58, .37, .08), (.56, .28, .06)], "hind": [(.52, .30, .30), (.58, .40, .20), (.52, .52, .14), (.42, .24, .28), (.56, .28, .15)]}
def scales(q, tag):
    """Distance to the seams between the big skin scales; 0 at a seam."""
    d = np.sort(np.stack([np.linalg.norm(q - np.array(c), axis=-1) for c in SPOTS[tag]]), 0); return np.where(d[0] < .115, np.minimum((d[1] - d[0]) / 2, .115 - d[0]), 0)
Q = np.stack(g, -1)
for t in SPOTS:
    m = (s.T == s.tags.index(t)) & (np.abs(s.D) < .04); s.D[m] -= .007 * ease(.004, .022, scales(Q[m], t))
del g, X, Y, Z, Q, before
def paint(k):
    x, y, z = np.abs(k.P[:, 0]), k.P[:, 1], k.P[:, 2]; T = k.tag; n = len(x); q = np.c_[x, y, z]; up = k.N[:, 2]; h = T == "head"; limb = np.isin(T, ["fore", "hind", "paddleF", "paddleH"])
    c = mix(flat(TEAL, n), DEEP, .5 * ease(.37, .08, z) * ~h); c = mix(c, CHEEK, .55 * limb * ease(.10, .03, z))
    for t in SPOTS: m = T == t; c = mix(c, mix(flat(DEEP, n), TEAL, .30), .95 * m * ease(.005, .012, scales(q, t)) * ease(-.35, .1, up)); c = mix(c, CHEEK, .55 * m * ease(.006, .001, scales(q, t)) * (scales(q, t) > 0))
    c = mix(c, CHEEK, h * .95 * ease(.625, .56, z + .10 * ease(-.80, -.62, y)) * ease(-.62, -.72, y)); c = mix(c, rgb("ff9f8a"), h * .55 * ease(.065, .03, np.linalg.norm(q - [.215, -.875, .530], axis=1))); c = mix(c, CHEEK, h * .8 * ease(-.95, -1.0, y) * ease(.66, .58, z))
    c = mix(c, CHEEK, (T == "neck") * ease(.1, -.6, up)); c = np.where((T == "belly")[:, None], mix(flat(BELLY, n), OCHRE, .5 * ease(.020, .006, np.abs(np.sin(y * 13)) * .08)), c)
    mouth = h * ease(.011, .006, np.abs(z - lip(x))) * (y < -.80) * (x < .163); c = mix(c, DEEP * .35, mouth * .95); c = mix(c, DEEP * .3, h * ease(.016, .010, np.linalg.norm(q - [.030, -1.045, .589], axis=1)))
    d = np.linalg.norm(q - EYE, axis=1); c = mix(c, DEEP * .4, .9 * h * ease(R * 1.3, R * 1.13, d)); return c * (1 - .18 * ease(.2, .95, -up))[:, None]
def paddle(a, y0): return lambda P: (lambda t: {"toe%s*" % a: t, "paw%s*" % a: 1 - t})(ease(y0, y0 - .14, P[:, 1]))
def limb(a, x0, x1): return lambda P: (lambda b, up, lo: {"hips": 1 - b, "upper%s*" % a: b * (1 - up), "lower%s*" % a: b * up * (1 - lo), "paw%s*" % a: b * up * lo})(ease(x0, x1, np.abs(P[:, 0])), ease(.34, .22, P[:, 2]) if a == "F" else ease(.30, .18, P[:, 2]), ease(.17, .07, P[:, 2]))
def nape(P): n, h = ease(-.40, -.56, P[:, 1]), ease(-.60, -.74, P[:, 1]); return {"hips": 1 - n, "neck": n * (1 - h), "head": n * h}
W = {"belly": "hips", "neck": nape, "head": nape, "fore": limb("F", .28, .44), "hind": limb("H", .28, .42), "paddleF": paddle("F", -.58), "paddleH": paddle("H", .44), "tail": "tail1"}
parts = [Skin("body", s, paint, W, 4600, focus=((0, -.88, .65), .4, .55), ease_w=5)]; axes = {}

# ---------- shell: plates come from the nearest of a few centres, a ring of rim plates runs round them ----------
MID = np.array([(0, -.36), (0, -.07), (0, .22), (0, .50), (.30, -.24), (.35, .07), (.29, .38)]); CY = .06
def plates(x, y):
    x = np.abs(x); rho = np.sqrt((x / .62) ** 2 + ((y - CY) / .66) ** 2); d = np.stack([np.hypot(x - a, y - b) for a, b in MID]); near = np.argmin(d, 0); d = np.sort(d, 0); a = np.arctan2(x / .62, -(y - CY) / .66) / math.pi * 10; inner = rho < .80
    return np.where(inner, near, 20 + np.floor(a).astype(int)), np.where(inner, np.minimum((d[1] - d[0]) / 2, (.80 - rho) * .62), np.minimum((rho - .80) * .62, np.minimum(a % 1, 1 - a % 1) * .2)), rho
h = Sculpt((0, -.74, .20), (.82, .92, .98), .006)
h.add(ball((0, CY, .32), (.545, .585, .47), p=2.15), "shell"); h.add(ball((0, CY, .345), (.62, .66, .080), p=2.15), "shell", .05); h.cut(ball((0, CY, .22), (.52, .55, .10)), .02)
g = np.meshgrid(*[(np.arange(n) * h.h + h.lo[i]).astype(np.float32) for i, n in enumerate(h.D.shape)], indexing="ij"); who, edge, rho = plates(g[0], g[1]); top = ease(.28, .34, g[2])
h.D = (h.D + top * ease(1.02, .86, rho) * (.018 * (1 - ease(.0, .020, edge)) - .016 * ease(.01, .10, edge)) + .010 * (1 - ease(0, .022, np.where(rho > .8, edge, 9))) * ease(.93, 1.02, rho)).astype(np.float32); del g, who, edge, rho, top
def crown(x, y): return .32 + .47 * np.maximum(1 - (np.abs(x) / .545) ** 2.15 - (np.abs(y - CY) / .585) ** 2.15, .02) ** (1 / 2.15)
def region(p, n, tag):
    x, y = abs(p[0]), p[1]; rho = math.hypot(x / .62, (y - CY) / .66); i = np.sign(p[0]) or 1; out = np.array([p[0], y - CY, 0])
    if rho > .86 and p[2] > .31 and math.sin(math.atan2(x, -(y - CY)) * 6.0 - .3) > .30 and n[2] > -.2: return .095, .030, .018, out + [0, 0, -.55], .052           # moss hangs over the rim
    if n[2] > .5 and min(math.hypot(x - a, y - b) for a, b in ((.09, .10), (.17, .34), (.18, -.03), (.22, .28))) < .105: return .080, .032, .020, (.3 * i, .5 * np.sign(y - CY), -.2), .054                     # and grows between the corals
h.fur(region, 6, .006)
def paint_shell(k):
    x, y, z = k.P.T; n = len(x); who, edge, rho = plates(x, y); up = k.N[:, 2]; r = np.random.default_rng(4).uniform(-1, 1, 60)[who]; rim = rho > .80
    c = mix(flat(BROWN, n), OCHRE, ease(.012, .040, edge)); c = mix(c, GOLD, .85 * ease(.045, .105, edge + .012 * r)); c = mix(c, BROWN, .30 * ~rim * ease(.008, .003, np.abs(edge - .052))); c = mix(c, mix(flat(OCHRE, n), GOLD, ease(.02, .06, edge) * .75), rim * ease(.008, .02, edge))
    c = c * (1 + .09 * r)[:, None]; c = mix(c, SEAM, ease(.013, .005, edge)); c = mix(c, BROWN * .7, ease(.1, -.5, up)); m = k.lock >= 0
    return np.where(m[:, None], mix(flat(MOSS, n), SPROUT, ease(.1, .9, k.along)), c) * (1 - .15 * ease(.2, .95, -up))[:, None]
parts.append(Skin("shell", h, paint_shell, "hips", 3300, ease_w=0, even=5))

# ---------- the coral garden ----------
G = Sculpt((-.40, -.42, .62), (.42, .46, 1.24), .0055, sym=False); base = lambda x, y, d=-.03: (x, y, float(crown(x, y)) + d)
def branch(root, tips, r):
    for t in tips: a, b = np.array(root), np.array(t); m = a + (b - a) * .5 + [0, 0, -.18 * np.linalg.norm(b[:2] - a[:2])] ; G.add(tube([(*a, r * 1.15), (*m, r), (*b, r * .95)]), "pink", .025); G.add(ball(b, r * 1.22), "pink", .012)
A = base(-.09, .10); fork = (-.10, .10, 1.00); G.add(tube([(*A, .070), (-.095, .10, .90, .056), (*fork, .050)]), "pink")
branch(fork, [(-.23, .08, 1.10), (-.05, .02, 1.17), (-.12, .20, 1.15)], .036); branch((-.095, .10, .94), [(.03, .14, 1.07), (-.21, .20, 1.02), (-.17, -.02, 1.01)], .036)
B2 = base(.17, .34); branch(B2, [(.12, .37, .97), (.21, .28, .95), (.24, .41, .90)], .036)
def pipe(x, y, tx, ty, L, r):
    a = np.array(base(x, y)); d = unit((tx, ty, 1)); b = a + d * (L + .03); G.add(tube([(*a, r * .85), (*((a + b) / 2), r * .88), (*b, r * 1.10)]), "tube", .010); G.cut(ball(b + d * r * 1.15, (r * .80, r * .80, r * 1.75)), .006, "hole")
for q in ((.15, -.02, .10, -.05, .27, .064), (.26, .03, .42, .0, .19, .056), (.16, -.13, .12, -.45, .17, .054), (.06, -.09, -.25, -.35, .13, .045), (.23, .13, .3, .35, .12, .044), (-.24, .30, -.35, .35, .14, .052), (-.16, .37, .0, .5, .17, .050), (-.28, .21, -.6, .0, .10, .042)): pipe(*q)
C = np.array((-.27, -.18))                                                                      # starfish: its arms follow the shell
def on(p, d=0): e = .01; n = unit((-(crown(p[0] + e, p[1]) - crown(p[0] - e, p[1])) / (2 * e), -(crown(p[0], p[1] + e) - crown(p[0], p[1] - e)) / (2 * e), 1)); return np.array([*p, crown(*p)]) + n * (.018 + d)
for i in range(5):
    a = math.tau * i / 5 + .35; w = np.array((math.cos(a) * .88, math.sin(a))); G.add(tube([(*on(C), .046), (*on(C + w * .055), .040), (*on(C + w * .105, .002), .027), (*on(C + w * .150, .012 * (i % 2)), .011)]), "star", .022)
def paint_garden(k):
    P = k.P; x, y, z = P.T; n = len(x); T = k.tag; low = z - crown(x, y); c = mix(flat(PINK * .72, n), PINK, ease(.0, .10, low)); tips = np.array([(-.23, .08, 1.10), (-.05, .02, 1.17), (-.12, .20, 1.15), (.03, .14, 1.07), (-.21, .20, 1.02), (-.17, -.02, 1.01), (.12, .37, .97), (.21, .28, .95), (.24, .41, .90)]); c = mix(c, ROSE, .95 * ease(.075, .025, np.min(np.linalg.norm(P[:, None] - tips[None], axis=2), 1)))
    t = mix(flat(AMBER, n), YELLOW, ease(-.01, .085, low)); c = np.where((T == "tube")[:, None], t, c); c = np.where((T == "hole")[:, None], AMBER * .55, c)
    q = P[:, :2] - C; r = np.linalg.norm(q, axis=1); a = np.arctan2(q[:, 1], q[:, 0] / .88) - .35; off = np.abs(np.sin(a * 2.5)) * r; f = mix(flat(STAR * .8, n), STAR, ease(.0, .6, k.N[:, 2])); dots = ease(.017, .011, np.hypot(off, (r % .050) - .025)); f = mix(f, PEARL, .9 * dots * (r < .135) * ease(.2, .5, k.N[:, 2])); return np.where((T == "star")[:, None], f, c) * (1 - .2 * ease(.2, .95, -k.N[:, 2]))[:, None]
parts.append(Skin("garden", G, paint_garden, "hips", 3000, pieces=9, ease_w=0, even=5))
side = ((1, "L"), (-1, "R"))
for i, n in side:
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "head", ("c98a3a", "5a2f18"), (42, 74), glint=(.38, .34))); parts[-1].uv = 3.2; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, mix(TEAL, DEEP, .55), "lid." + n, 42, tilt=5); parts.append(q)
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .28, .32), (0, -.30, .37), "root"), "neck": ((0, -.46, .37), (0, -.66, .49), "hips"), "head": ((0, -.66, .49), (0, -1.0, .56), "neck"), "tail1": ((0, .62, .27), (0, .84, .20), "hips"), **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .06), "head") for i, n in side}},
          {a + n: ("hips", *[(i * x, y, z) for x, y, z in j]) for i, n in side for a, j in (("F", ((.34, -.38, .33), (.53, -.30, .36), (.620, -.48, .12), (.675, -.55, 0))), ("H", ((.32, .40, .31), (.47, .29, .26), (.485, .47, .11), (.52, .42, 0))))},
          springs=(("tail1", {"hips": 1, "move hips": 1}, 13, .3, .8, 18),), axes=axes, tips=(.08, .34), bend={a + n: v for i, n in side for a, v in (("F", (i * .35, .9, 1)), ("H", (i * .5, -1, .3)))})
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .35) / .04) + max(0, 1 - abs(t - .44) / .035)
    return {"move hips": (0, 0, -.012 - .010 * q), "hips": (.8 * q, 1.0 * math.sin(a + .7), 0), "neck": (-3 * q, 0, 6 * math.sin(a + .5)), "move neck": (0, -.012 * late, 0), "head": (3 * late, 4 * math.sin(a + .2), 8 * math.sin(a + .3)), "tail1": (0, 0, 16 * math.sin(2 * a)), "lid.L": (blink,), "lid.R": (blink,)}
STRIDE, N, PLANT = .66, 18, .5; print("STRIDE %.2f m/s" % (STRIDE / (PLANT * N / FPS)))
def walk(t):
    """Rowing: the fore flippers pull almost together and heave the body forward, then the hind ones push while the fore ones reach."""
    a = t * math.tau; pull = math.sin(a - .3)                                                         # 1 in the middle of the pull
    p = {"move hips": (.018 * math.sin(a + .5), -.045 * math.sin(a - .9), -.030 + .032 * pull), "hips": (-5.5 * pull, 4 * math.sin(a + .9), 4 * math.cos(a + .4)), "neck": (4 + 8 * math.sin(a - .7), 0, -3 * math.cos(a + .4)), "move neck": (0, -.045 * math.sin(a - 1.2), 0), "head": (-4 - 5 * math.sin(a - 1.1), -3 * math.sin(a + .9), 0), "tail1": (8 * math.sin(a - 1.2), 0, 14 * math.sin(a - .6))}
    for n, ph, mid in (("FL", 0, .06), ("FR", -.12, .06), ("HL", .44, -.08), ("HR", .56, -.08)):       # mid: where the middle of the step lies
        u = (t + ph) % 1; f = n[0] == "F"; i = 1 if n[1] == "L" else -1
        if u < PLANT: w = u / PLANT; p[n] = (0, mid + STRIDE * (w - .5), 0, 9 * max(0, w - .7) / .3)
        else: w = (u - PLANT) / (1 - PLANT); e = w * w * (3 - 2 * w); p[n] = (i * (.10 if f else .03) * math.sin(math.pi * w), mid + STRIDE * (.5 - e), (.20 if f else .11) * math.sin(math.pi * w), 9 + 24 * w * (1 - w) - 9 * w)
    return p
LOW = {"move hips": (0, .05, -.05), "hips": (2, 0, 0), "neck": (8, 0, 0), "move neck": (0, .08, 0), "head": (-4, 0, 0), "lid.L": (.25,), "lid.R": (.25,)}
REAR = {"move hips": (0, .10, .03), "hips": (-27, 0, 0), "neck": (-10, 0, 0), "move neck": (0, .05, 0), "head": (14, 0, 0), "tail1": (-10, 0, 0), "FL": (.05, -.04, .62, -30), "FR": (-.05, -.04, .58, -30)}
SLAM = {"move hips": (0, -.20, -.10), "hips": (5, 0, 0), "neck": (20, 0, 0), "move neck": (0, -.09, 0), "head": (14, 0, 0), "tail1": (16, 0, 0), "lid.L": (.45,), "lid.R": (.45,), "FL": (.07, -.26, 0, 0), "FR": (-.07, -.26, 0, 0), "HL": (0, -.05, 0, 12), "HR": (0, -.05, 0, 12)}
HIDE = {"move neck": (0, .21, -.02), "move head": (0, .10, -.02)}
DEAD = {"move hips": (.03, 0, -.11), "hips": (2, 14, 0), "neck": (30, 0, 10), "move neck": (0, -.04, 0), "head": (2, 12, 14), "tail1": (10, 0, 14), "lid.L": (1,), "lid.R": (1,), "FL": (.09, -.10, 0, 0), "FR": (-.10, .16, 0, 0), "HL": (.10, .16, 0, 0), "HR": (-.12, .06, 0, 0)}
clips = {"Idle": (75, idle), "Walk": (N, walk),
         "Attack": [(0, {}), (5, LOW), (12, REAR), (15, {**REAR, "hips": (-30, 0, 0), "head": (6, 0, 0), "FL": (.05, -.06, .68, -34), "FR": (-.05, -.06, .66, -34)}), (18, SLAM), (20, {**SLAM, "move hips": (0, -.20, -.07), "head": (8, 0, 0)}), (24, {**SLAM, "move hips": (0, -.19, -.09)}), (31, {"move hips": (0, -.07, -.03), "neck": (5, 0, 0), "FL": (.02, -.11, .05, 0), "FR": (-.03, -.15, 0, 0)}), (38, {})],
         "Hit": [(0, {}), (3, {**HIDE, "move hips": (0, .08, -.07), "hips": (-3, 4, 3), "neck": (4, 0, 0), "head": (6, 0, 0), "lid.L": (1,), "lid.R": (1,), "FL": (0, .06, 0, 0), "FR": (0, .06, 0, 0)}), (7, {**HIDE, "move hips": (0, .06, -.08), "neck": (3, 0, 0), "lid.L": (.5,), "lid.R": (.5,), "FL": (0, .05, 0, 0), "FR": (0, .05, 0, 0)}), (15, {})],
         "Death": [(0, {}), (4, {**HIDE, "move hips": (0, .07, -.05), "hips": (-5, -4, 0), "lid.L": (.8,), "lid.R": (.8,)}), (11, {"move hips": (0, .03, -.04), "hips": (-3, -5, 0), "neck": (-14, 0, -6), "move neck": (0, -.05, 0), "head": (-8, -6, 0), "lid.L": (.4,), "lid.R": (.4,)}), (19, {**DEAD, "move hips": (.02, 0, -.11), "hips": (3, 13, 0), "neck": (6, 0, 6), "head": (-8, 4, 8), "lid.L": (.75,), "lid.R": (.75,)}), (22, {**DEAD, "move hips": (.03, 0, -.09), "hips": (1, 7, 0), "neck": (22, 0, 8)}), (27, DEAD), (38, DEAD)]}
finish("ReefTurtle", parts, rig, clips, OUT, {"Skin": {"rough": .8}, "Eye": {"rough": .3, "relief": False}})
