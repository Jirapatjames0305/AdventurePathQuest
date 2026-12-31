"""Old Walrus: a mountain of wrinkled hide on two front flippers, a bristly moustache, two tusks (one chipped) and a buoy bell on a rope."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
OUT = start()[0]
HIDE, DARK, LIGHT, SNOUT, NOSE, BRISTLE, STRAW, FOLD, NAIL = map(rgb, ("8a6b60", "4c3a40", "c49c86", "ecc9ab", "54363a", "fff0cb", "cfa56a", "4a3236", "3b2c30"))
SHELL, PIT, ROPE, BRASS, BRASS2 = map(rgb, ("efe7d8", "6d6470", "dcb877", "ffc440", "a8641c"))
S2 = ((1, "L"), (-1, "R")); AX = unit((0, -.62, .60)); NECK = np.array([0, -.46, .96])
s = Sculpt((0, -1.25, -.02), (1.0, 1.32, 1.72), .0068)
s.add(loft([(-1.0, .22, .04, .12), (-.80, .40, .015, .25), (-.50, .72, .008, .41), (-.15, 1.02, .012, .53), (.15, 1.22, .06, .575), (.38, 1.34, .24, .53), (.56, 1.36, .50, .42)], (.14, .16), 2.2), "trunk")
s.add(loft([(.40, 1.38, .62, .40), (.62, 1.48, .84, .345), (.80, 1.52, .98, .30)], (.1, .1)), "trunk", .14)
s.add(ball((0, -.74, 1.285), (.315, .315, .285)), "head", .10); s.add(ball((.17, -.70, 1.10), (.17, .20, .16)), "head", .08)                       # skull, cheeks
s.add(ball((.122, -.985, 1.135), (.158, .140, .128), (0, -10, -14)), "pad", .035); s.add(ball((0, -1.0, 1.235), (.095, .075, .062), (14, 0, 0), 2.3), "nose", .025); s.add(ball((0, -.93, .985), (.115, .115, .085)), "chin", .03)
s.cut(ball((.040, -1.066, 1.225), (.017, .03, .022), (0, 30, 0)), .008); s.cut(ball((0, -1.03, 1.035), (.10, .10, .022)), .012, "mouth")
s.add(tube([(.085, -1.005, 1.405, .038), (.175, -.985, 1.445, .052), (.275, -.90, 1.415, .036)]), "brow", .035)
s.add(tube([(.36, -.24, .74, .24, .19), (.50, -.13, .46, .165), (.575, -.18, .22, .125), (.60, -.27, .10, .10)]), "fore", .09)
s.add(tube([(.60, -.25, .085, .115), (.66, -.42, .065, .125), (.70, -.52, .05, .11)]), "flipF", .04)
PAW = [(.565, -.545), (.625, -.605), (.70, -.63), (.775, -.60), (.83, -.53)]; s.add([tube([(.63 + (x - .66) * .3, -.36, .07, .050), ((x + .65) / 2, (y - .38) / 2, .052, .046), (x, y, .036, .038)]) for x, y in PAW], "flipF", .018)
s.add(tube([(.10, .88, .12, .10), (.17, 1.02, .07, .085), (.24, 1.12, .05, .075)]), "flipH", .05); TAIL = [(.17, 1.255), (.235, 1.27), (.30, 1.245), (.355, 1.20)]; s.add([tube([(.16, 1.0, .06, .045), ((x + .2) / 2, (y + 1.06) / 2, .045, .043), (x, y, .034, .032)]) for x, y in TAIL], "flipH", .016)
EYE, LOOK, R = (.182, -.985, 1.332), (.40, -.91, .06), .073; socket(s, EYE, R, LOOK, "rim", 1.04, .84, -6, 1.2)
# ---------- wrinkles: folds round the neck and shoulders, finer creases elsewhere ----------
ax = [(np.arange(q) * s.h + s.lo[j]).astype(np.float32) for j, q in enumerate(s.D.shape)]; X, Y, Z = np.meshgrid(*ax, indexing="ij", sparse=True)
def folds(X, Y, Z):
    f = -Y; ang = np.arctan2(X, Z - np.clip(.45 + .6 * f, .2, 1.0) + 1e-6); w = 15.5 * (f * .80 + Z * .42) + .55 * np.sin(ang * 3 + 1) + .22 * np.sin(ang * 7 + f * 5); big = 1 - ease(0, .42, np.abs(np.sin(w))); small = 1 - ease(0, .30, np.abs(np.sin(w * 1.15 + .9 * np.sin(ang * 4 + f * 4)))); near = ease(-.45, .25, f) * ease(.74, .58, f + .45 * (Z - 1.1)); return big * near, small * (1 - near) * ease(1.0, .60, f) * ease(-1.0, -.7, f)
BIG, SMALL = folds(X, Y, Z); m = np.isin(s.T, [i for i, t in enumerate(s.tags) if t in ("trunk", "fore")]); s.D += (m * (.020 * BIG + .011 * SMALL)).astype(np.float32)
SHELLS = []
for c, r in (((.40, -.33, 1.17), .052), ((.455, -.26, 1.10), .038), ((.375, -.24, 1.235), .034), ((.53, .22, .72), .050), ((.50, .30, .78), .036), ((.545, .27, .62), .032), ((.10, .16, 1.10), .042), ((.17, .13, 1.08), .030)):
    val, n, _ = s.look(np.array(c)); p = np.array(c) - n * val; SHELLS.append(p); s.add(tube([(*(p - n * .01), r * 1.05), (*(p + n * r * .75), r * .62)]), "shell", .010); s.cut(ball(p + n * r * 1.35, r * .55), .004, "pit")
def region(p, n, tag):
    i = np.sign(p[0]) or 1; x = abs(p[0])
    if np.linalg.norm(np.array([x, p[1], p[2]]) - EYE) < R * 1.25: return None
    if tag == "pad" and p[1] < -.90 and p[2] < 1.215 and x > .022: return .155 + .16 * x, .0215, .034, (i * (.10 + 2.6 * x), -.10, -1), .040       # moustache
    if tag == "brow" and p[2] > 1.41: return .095, .021, .034, (i * .9, -.35, .30), .036
    if tag == "chin" and p[2] < .97 and p[1] < -.93: return .075, .019, .02, (0, -.15, -1), .036
s.fur(region, 5)
def paint(k):
    Q = k.at(.35); x, y, z = np.abs(k.P[:, 0]), k.P[:, 1], k.P[:, 2]; T = k.tag; f = -y; n = len(z); L = k.lock >= 0
    top = np.interp(f, [-1.0, -.5, 0, .4, .8], [.22, .72, 1.12, 1.36, 1.55]); t = z / top; c = mix(flat(LIGHT, n), HIDE, ease(.18, .68, t)); c = mix(c, DARK, .62 * ease(.72, 1.0, t) * ease(.85, .3, f)); c = mix(c, LIGHT, .55 * ease(.35, .55, f) * ease(.95, .7, z) * ease(.42, .2, x))
    b = np.sin(x * 9 + 2 * np.sin(z * 7)) * np.sin(y * 8 + 1.5 * np.sin(x * 9)) * np.sin(z * 8 + y * 3); c = mix(c, DARK, .32 * ease(.18, .45, b)); c = mix(c, LIGHT, .40 * ease(-.18, -.45, b)); h = np.isin(T, ["head", "brow", "chin", "pad"]); c = mix(c, mix(flat(HIDE, n), LIGHT, .45), .8 * (T == "head")); c = mix(c, rgb("d9806c"), .38 * (T == "head") * ease(.13, .05, np.linalg.norm(np.c_[x, y, z] - [.27, -.90, 1.20], axis=1)))
    g, sm = folds(k.P[:, 0], y, z); m = np.isin(T, ["trunk", "fore"]); c = mix(c, FOLD, m * np.clip(.72 * g + .42 * sm, 0, 1)); c = mix(c, DARK, .75 * np.isin(T, ["flipF", "flipH"]) * ease(.0, .8, np.where(y < 0, (-y - .25) / .4, (y - .95) / .35)))
    c = mix(c, SNOUT, ((T == "pad") | (T == "chin")) * .95); c = mix(c, SNOUT, .75 * (T == "head") * ease(.15, .07, np.linalg.norm(np.c_[x * .9, y, z] - [.05, -.98, 1.22], axis=1))); c = np.where((T == "nose")[:, None], NOSE, c); c = np.where((T == "mouth")[:, None], rgb("6b2030"), c); c = np.where((T == "rim")[:, None], HIDE * .55, c)
    c = np.where((T == "shell")[:, None], mix(flat(SHELL, n), SHELL * .6, .5 + .5 * np.sin(np.arctan2(y * 40, z * 40) * 5)), c); c = np.where((T == "pit")[:, None], PIT, c)
    r_ = np.random.default_rng(2).uniform(-1, 1, 900)[np.maximum(k.lock, 0)]; c = np.where(L[:, None], mix(flat(STRAW, n), BRISTLE, np.clip(ease(-.1, .75, k.along) + .14 * r_, 0, 1)) * k.lockshade(.74, 1.0), c)
    return c * (1 - .22 * ease(.2, .95, -k.N[:, 2]))[:, None]
def spine(P):
    f = -P[:, 1]; a = ease(-.86, -.62, f); b = ease(-.52, -.22, f); c = ease(-.12, .28, f); t = (P - NECK) @ AX; n = ease(-.10, .14, t) * ease(.30, .45, f); h = ease(.12, .30, t) * ease(.45, .60, f); w = {"rear2": 1 - a, "rear1": a * (1 - b), "hips": a * b * (1 - c), "chest": c * (1 - n), "neck": n * (1 - h), "head": n * h}
    arm = .5 * ease(.36, .10, np.linalg.norm(np.abs(P) * [1, 0, 0] + P * [0, 1, 1] - [.48, -.20, .62], axis=1)); return {**{k: v * (1 - arm) for k, v in w.items()}, "upperF*": arm}
W = {"*": spine, "head": "head", "brow": "head", "nose": "head", "rim": "head", "pad": "head", "mouth": "jaw", "chin": "jaw", "fore": (["upperF*", "lowerF*", "pawF*"], .07), "flipF": lambda P: (lambda t: {"toeF*": t, "pawF*": 1 - t})(ease(-.38, -.50, P[:, 1])), "flipH": lambda P: (lambda t: {"fin.*": t, "rear2": 1 - t})(ease(.90, 1.04, P[:, 1]))}
parts = [Skin("body", s, paint, W, 9800, focus=((0, -.98, 1.20), .55, .8), ease_w=9)]; axes = {}

IVORY = [rgb("b99a68"), rgb("f3e3bd"), rgb("fff9ea")]
for i, n in S2:
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "head", ("a8672f", "4d2a14"), (40, 72), glint=(.44, .48))); parts[-1].uv = 3.4; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, HIDE * .85, "lid." + n, 38, tilt=10); parts.append(q)
    tusk = [(i * .098, -1.00, 1.07, .050), (i * .110, -1.045, .93, .053), (i * .128, -1.065, .77, .046), (i * .138, -1.045, .62, .034), (i * .136, -1.0, .49, .006)]
    parts.append(horn("tusk" + n, tusk if i > 0 else tusk[:3] + [(i * .134, -1.060, .705, .041)], IVORY if i > 0 else IVORY[:2], "head", 10, k=3, uv=1.5))
    for j, (x, y) in enumerate(PAW): parts.append(horn(f"nail{j}{n}", [(i * x, y + .016, .066, .016), (i * x, y - .018, .062, .013), (i * x, y - .042, .044, .004)], [NAIL, NAIL * 1.8], "toeF" + n, 5, k=1))
P = np.array([(-.134 + .041 * math.cos(q) * r, -1.060 + .041 * math.sin(q) * r, .705 - h) for r, h_ in ((1., None), (.45, None)) for j, q in enumerate(np.arange(8) * math.tau / 8) for h in ((.0 + .040 * (j % 3 == 0) + .016 * (j % 2) if r == 1 else .014 + .03 * (j in (2, 3))),)] + [(-.134, -1.060, .700)])      # the broken end, jagged
F = [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)] + [(8 + j, 8 + (j + 1) % 8, 16) for j in range(8)]; F = F if np.cross(P[F[8][1]] - P[F[8][0]], P[F[8][2]] - P[F[8][0]])[2] < 0 else [f[::-1] for f in F]; parts.append(Hard("chip", P, F, [IVORY[1] * (.62 + .2 * (j % 2)) for j in range(17)], "head", smooth=False))
for i, n in S2:                                                                                                              # single stiff whiskers beyond the moustache
    for j, (x, z, dx, dz) in enumerate(((.235, 1.17, .20, .035), (.25, 1.13, .23, -.035), (.245, 1.09, .20, -.10))): parts.append(horn(f"bristle{j}{n}", [(i * x, -1.0, z, .0075), (i * (x + dx * .55), -1.03, z + dz * .6 + .012, .006), (i * (x + dx), -1.01, z + dz * 1.4 - .02, .0015)], [STRAW, BRISTLE], "head", 4, k=2))

# ---------- rope and bell ----------
def hit(c, d, out=.02):
    """Where a ray from inside leaves the body."""
    c, d = np.array(c, float), unit(d); t = np.arange(.05, .9, .006); v = [s.look(c + d * q)[0] for q in t]; return c + d * (t[int(np.argmax(np.array(v) > 0))] + out)
def cord(name, rows, weights, sides=6, k=2, twist=24, colors=(ROPE, ROPE * .42)):
    """Rope: smooth, with the strands painted on."""
    low = horn("tmp" + name, rows, [ROPE], weights, sides, k=k); r = spline(rows, k * 4); r[:, 3] *= 1.02; P, F, C = [], [], []; long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:, :3], axis=0), axis=1))]; u = None; a_ = 24
    for i in range(len(r)):
        d = unit(r[min(i + 1, len(r) - 1), :3] - r[max(i - 1, 0), :3]); u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0))) if u is None else unit(u - d * (u @ d)); v = np.cross(d, u)
        for a in range(a_): q = math.tau * a / a_; P.append(r[i, :3] + r[i, 3] * (math.cos(q) * u + math.sin(q) * v)); C.append(mix(colors[1], colors[0], ease(-.75, .1, math.sin(3 * q - long[i] * twist * 2.2))))
        if i: F += [((i - 1) * a_ + a, (i - 1) * a_ + (a + 1) % a_, i * a_ + (a + 1) % a_, i * a_ + a) for a in range(a_)]
    bpy.data.objects.remove(low.high); F0 = [tuple(p.vertices) for p in low.low.data.polygons]; bpy.data.objects.remove(low.low); return Hard(name, low.P, F0, None, weights, high=(np.array(P), F, np.array(C)), uv=1.6)
UPV = unit(np.cross(AX, (1, 0, 0))); UPV = UPV if UPV[1] > 0 else -UPV; MID = NECK + AX * .10
ring = [(*hit(MID, UPV * math.cos(a) + np.array([1., 0, 0]) * math.sin(a), .010), .030) for a in np.linspace(0, math.tau, 21)]; ring[-1] = ring[0]; collar = lambda P: spine(P); parts.append(cord("rope", ring, collar, 6, 2))
LOW = np.array(ring[10][:3]); HANG = LOW + [0, -.035, -.015]; q = globe(HANG, .046, 9, 6); parts.append(Hard("knot", q[0], q[1], flat(ROPE * .85, len(q[0])), "bell"))
for j, (dx, dz) in enumerate(((.13, -.15), (.075, -.20))): parts.append(cord("fray%d" % j, [(*HANG, .022), (HANG[0] + dx * .7, HANG[1] - .03, HANG[2] + dz * .35, .021), (HANG[0] + dx, HANG[1] - .015, HANG[2] + dz, .020)], "bell", 5, 2)); e = HANG + [dx, -.015, dz]; parts.append(horn("tuft%d" % j, [(*e, .021), (*(e + [.006, 0, -.04]), .034), (*(e + [.010, 0, -.075]), .026)], [ROPE * .7, ROPE, BRISTLE], "bell", 7, k=1))
def lathe(name, c, rows, colors, weights, sides=14, mat="Skin"):
    """Turned shape round an upright axis: rows of (radius, height)."""
    P = [np.array(c) + [r * math.cos(a), r * math.sin(a), h] for r, h in rows for a in np.arange(sides) * math.tau / sides]; F = [(i * sides + a, i * sides + (a + 1) % sides, (i + 1) * sides + (a + 1) % sides, (i + 1) * sides + a) for i in range(len(rows) - 1) for a in range(sides)]; f = F[0]
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ (P[f[0]] - c - [0, 0, rows[0][1]]) < 0: F = [f[::-1] for f in F]
    return Hard(name, P, F, [colors[i] for i in range(len(rows)) for _ in range(sides)], weights, mat, uv=1.5)
BELL = HANG + [0, -.01, -.03]; B_ = [(.004, .0), (.030, -.004), (.052, -.024), (.064, -.060), (.070, -.100), (.086, -.135), (.100, -.152), (.100, -.166), (.082, -.164), (.058, -.10), (.002, -.06)]
parts.append(lathe("bell", BELL, B_, [BRASS2, BRASS, BRASS, BRASS * .92, BRASS2 * 1.3, BRASS, BRASS * 1.1, BRASS2, BRASS2 * .5, BRASS2 * .25, BRASS2 * .2], "bell", mat="Brass")); q = globe(BELL + [0, 0, -.165], .030, 8, 5); parts.append(Hard("clapper", q[0], q[1], flat(BRASS2 * .55, len(q[0])), "bell", "Brass"))

# ---------- bones and clips ----------
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .20, .42), (0, 0, .55), "root"), "chest": ((0, 0, .55), (0, -.40, .85), "hips"), "neck": (NECK, NECK + AX * .22, "chest"), "head": (NECK + AX * .22, (0, -.95, 1.28), "neck"), "jaw": ((0, -.80, 1.02), (0, -1.02, .99), "head"), "rear1": ((0, .30, .38), (0, .68, .24), "hips"), "rear2": ((0, .68, .24), (0, .95, .12), "rear1"), "bell": (HANG, HANG + [0, 0, -.15], "neck"),
           **{"fin." + n: ((i * .13, .95, .10), (i * .24, 1.18, .05), "rear2") for i, n in S2}, **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .05), "head") for i, n in S2}},
          {"F" + n: ("chest", (i * .40, -.24, .70), (i * .54, -.10, .42), (i * .60, -.26, .12), (i * .66, -.42, 0)) for i, n in S2}, springs=(("bell", {"neck": 1, "chest": 1, "hips": 1, "move hips": .5}, 11, .10, 1.1, 45),), axes=axes, tips=(.04, .13), bend={"F" + n: (i * .55, 1, .1) for i, n in S2})
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .35) / .035); slap = max(0, math.sin((t - .58) * math.tau * 4)) if .58 < t < .83 else 0
    return {"move hips": (.010 * math.sin(a + 1), 0, .004 + .010 * q), "chest": (1.0 * q, 1.2 * math.sin(a + 1), 0), "size chest": (1 + .018 * q, 1, 1 + .014 * q), "neck": (-1.8 * q, 0, 2 * math.sin(a + .5)), "head": (2.4 * late, 2 * math.sin(a + 1.2), 5 * math.sin(a + .7)), "jaw": (3 + 3 * late, 0, 0), "rear2": (0, 0, 5 * math.sin(a - .5)), "fin.L": (30 * slap, 0, 6 * q), "fin.R": (0, 0, -6 * q), "bell": (3 * math.sin(a - 1.4), 4 * math.sin(a - .6), 0), "lid.L": (blink,), "lid.R": (blink,)}
def grounded(p):
    """Turns the hind end so that it stays on the ground, whatever the trunk does."""
    z = p.get("move hips", (0, 0, 0))[2] + 1.0 * math.sin(math.radians(p.get("hips", (0, 0, 0))[0])); r = p.get("rear1", (0, 0, 0)); return {**p, "rear1": (r[0] - math.degrees(math.asin(max(-.6, min(.6, z / .88)))), r[1], r[2])}
STEP, FRAMES, PLANTED = .72, 20, .44; print("STRIDE %.2f m/s" % (STEP / (PLANTED * FRAMES / FPS)))
def walk(t):
    """Galumphing: lands on both flippers (t = 0), the hind end humps up behind them, then the belly throws the chest and the flippers ahead."""
    a = t * math.tau; hump = math.sin(math.pi * t / .56) ** 2 if t < .56 else 0.; fly = math.sin(math.pi * (t - .40) / .60) ** 2 if t > .40 else 0.; late = math.sin(a - 1.0)
    p = {"move hips": (0, -.11 * math.cos(a), .015 + .045 * hump + .05 * fly), "hips": (6 * hump - 13 * fly, 0, 0), "chest": (7 * hump - 9 * fly, 0, 0), "size chest": (1 + .03 * hump, 1, 1 - .03 * hump), "neck": (4 - 9 * hump + 9 * fly, 0, 0), "head": (2 + 7 * math.sin(a - 1.2), 2 * math.sin(a), 0), "jaw": (6 + 8 * fly, 0, 0),
         "move rear1": (0, .05 - .19 * hump, .13 * hump), "rear1": (17 * hump, 0, 0), "rear2": (-32 * hump + 6 * fly, 0, 0), "fin.L": (18 * hump, 0, 16 * hump), "fin.R": (18 * hump, 0, -16 * hump), "bell": (24 * late, 10 * math.sin(a - 2), 0)}
    for n, ph in (("FL", 0), ("FR", .03)):
        i = 1 if n == "FL" else -1; u = (t + ph) % 1
        if u < PLANTED: w = u / PLANTED; p[n] = (0, STEP * (w - .5), 0, 28 * max(0, w - .55) / .45)
        else: w = (u - PLANTED) / (1 - PLANTED); p[n] = (i * .12 * math.sin(math.pi * w), STEP * (.5 - w * w * (3 - 2 * w)), .24 * math.sin(math.pi * w), 28 + 60 * w * (1 - w) - 28 * w)
    return grounded(p)
REAR = {"move hips": (0, .10, .07), "hips": (-17, 0, 0), "chest": (-17, 0, 0), "neck": (-12, 0, 0), "head": (-2, 0, 0), "jaw": (26, 0, 0), "fin.L": (0, 0, 10), "fin.R": (0, 0, -10), "FL": (.10, .02, .42, 46), "FR": (.10 * -1, .02, .42, 46)}
STAB = {"move hips": (0, -.24, -.06), "hips": (8, 0, 0), "chest": (11, 0, 0), "neck": (12, 0, 0), "move neck": (0, -.05, 0), "head": (-12, 0, 0), "jaw": (10, 0, 0), "FL": (.12, -.14, 0, 0), "FR": (-.12, -.14, 0, 0), "lid.L": (.35,), "lid.R": (.35,)}
attack = [(0, {}), (4, {"move hips": (0, .03, -.05), "chest": (5, 0, 0), "neck": (6, 0, 0), "FL": (.02, 0, 0, 0), "FR": (-.02, 0, 0, 0)}), (11, REAR), (14, {**REAR, "chest": (-19, 0, 0), "neck": (-16, 0, 0), "head": (-6, 0, 0), "FL": (.12, .02, .46, 50), "FR": (-.12, .02, .46, 50)}), (16, {**STAB, "move hips": (0, -.08, .03), "hips": (-5, 0, 0), "chest": (-3, 0, 0), "neck": (0, 0, 0), "move neck": (0, -.03, 0), "head": (-8, 0, 0), "FL": (.12, -.10, .22, 20), "FR": (-.12, -.10, .22, 20)}), (18, STAB), (20, {**STAB, "chest": (12, 0, 0), "move hips": (0, -.25, -.07)}), (24, {**STAB, "chest": (10, 0, 0), "neck": (11, 0, 0)}),
          (30, {"move hips": (0, -.10, -.02), "hips": (3, 0, 0), "chest": (5, 0, 0), "neck": (2, 0, 0), "head": (0, 0, 0), "FL": (.05, -.06, .05, 12), "FR": (-.06, -.08, 0, 0)}), (38, {})]
hurt = [(0, {}), (3, {"move hips": (.02, .08, -.04), "hips": (-3, 3, 3), "chest": (-6, 0, 6), "neck": (-13, 0, 8), "head": (-6, 10, 9), "jaw": (22, 0, 0), "fin.L": (20, 0, 0), "fin.R": (20, 0, 0), "lid.L": (.95,), "lid.R": (.95,)}), (8, {"move hips": (0, .03, -.03), "chest": (3, 0, 2), "neck": (6, 0, 0), "head": (4, 0, 0), "lid.L": (.3,), "lid.R": (.3,)}), (15, {})]
DOWN = {"move root": (-.46, 0, .56), "root": (0, 84, 0), "chest": (2, 0, 0), "neck": (8, 0, -12), "head": (10, -4, -10), "jaw": (10, 0, 0), "rear1": (0, 0, -5), "rear2": (0, 0, -10), "fin.L": (0, 10, 8), "fin.R": (0, -14, -14), **SHUT, "FL": (-.30, -.12, .10, 40), "FR": (.22, .02, .16, 60)}
ground = lambda keys: [(f, grounded(p)) for f, p in keys]
death = [(0, {}), (4, {"move hips": (0, .07, .02), "hips": (-5, 0, 0), "chest": (-10, 0, 0), "neck": (-14, 0, 0), "head": (-8, 8, 0), "jaw": (26, 0, 0), "FL": (.03, 0, .10, 24), "lid.L": (.3,), "lid.R": (.3,)}), (12, {"move root": (.03, 0, .01), "root": (0, 9, 0), "move hips": (0, -.03, -.12), "chest": (8, 0, 0), "neck": (10, 0, 0), "head": (6, 6, 0), "jaw": (12, 0, 0), "FL": (.08, -.04, 0, 0), "FR": (.02, 0, 0, 10), "lid.L": (.65,), "lid.R": (.65,)}),
         (18, {**DOWN, "move root": (-.18, 0, .30), "root": (0, 44, 0), "neck": (4, 0, 6), "head": (4, 0, 8), "FL": (-.14, -.05, .06, 20), "FR": (.08, 0, .16, 40)}), (23, {**DOWN, "root": (0, 91, 0), "neck": (4, 0, -20), "FR": (.26, .02, .24, 60), "fin.R": (0, -30, -14)}), (27, {**DOWN, "root": (0, 79, 0), "FR": (.20, .02, .22, 60)}), (32, DOWN), (42, DOWN)]
kit.finish("Walrus", parts, rig, {"Idle": (72, idle), "Walk": (FRAMES, walk), "Attack": ground(attack), "Hit": ground(hurt), "Death": death}, OUT, {"Skin": {"rough": .75}, "Eye": {"rough": .25, "relief": False}, "Brass": {"rough": .35, "metal": .4, "relief": False}}, size=768)
