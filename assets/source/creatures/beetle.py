"""Horned Beetle and Crystal Beetle: a stout rhinoceros beetle with a forked horn, grooved wing cases and hooked feet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insect import *
OUT, *kind = start(); GEM = "crystal_beetle" in kind
SHELL, SHINE, DEEP, LIMB, JOINT, BELLY, FUZZ, HORN, TIPC = map(rgb, ("7a3fc0", "c98cf2", "3a1c6e", "4a3568", "8a6ab0", "38284e", "8fd8e8", "4a3568", "8a6ab0") if GEM else ("3f9a3c", "a9dc5a", "1c5a3a", "3b3a2c", "7a6a3e", "33302a", "d9a24a", "4a3a22", "a8823e"))
IRIS = ("8ffff0", "10a5a8") if GEM else ("ffd24a", "c9780f")
HIP = {1: (.15, -.24, .20), 2: (.17, -.02, .19), 3: (.16, .20, .19)}; KNEE = {1: (.37, -.40, .33), 2: (.42, .02, .31), 3: (.38, .34, .31)}; TIP = {1: (.55, -.60, 0), 2: (.63, .06, 0), 3: (.55, .62, 0)}
s = Sculpt((0, -.98, -.02), (.72, .74, .98), .005)
s.add(loft([(-.58, .36, .20, .12), (-.46, .47, .145, .235), (-.26, .55, .12, .30), (-.06, .555, .12, .315), (.10, .49, .13, .28)], (.13, .10), 2.2), "shell")
s.add(loft([(.09, .47, .13, .25), (.20, .56, .125, .275), (.32, .54, .14, .25), (.43, .42, .17, .17)], (.06, .09), 2.2), "neck", .004)
L = Sculpt((0, -.98, -.02), (.72, .74, .98), .005)                                         # the legs are a skin of their own, so that they never pull on the shell
s.add(ball((0, -.47, .265), (.155, .135, .125)), "head", .014)
s.add(tube([(0, -.545, .20, .085, .10), (0, -.60, .175, .045, .085)]), "head", .03)                                     # muzzle shield
if not GEM:
    s.add(tube([(0, -.50, .33, .07), (0, -.60, .41, .058), (0, -.70, .53, .047), (0, -.745, .66, .042), (0, -.735, .74, .044)]), "horn", .03)
    s.add(tube([(0, -.735, .73, .042), (.065, -.75, .80, .034), (.125, -.715, .865, .022), (.135, -.665, .90, .008)]), "horn", .02); s.add(tube([(0, -.72, .55, .03), (0, -.785, .60, .022), (0, -.80, .645, .008)]), "horn", .015)
    s.add(tube([(0, -.30, .53, .062), (0, -.37, .61, .042), (0, -.445, .645, .026), (0, -.50, .64, .008)]), "neckhorn", .03)
def segs(n):
    h, k, t = (np.array(q[n]) for q in (HIP, KNEE, TIP)); return h, k, t, (lambda a, b, w, u=0: tuple(a + (b - a) * w + [0, 0, u]))
for n in TIP:
    h, k, t, at = segs(n); out = unit([t[0] - k[0], t[1] - k[1], 0]); f = 1.2 if n == 1 else 1.0; tag = "leg%d" % n
    L.add(tube([(*h, .05 * f), (*at(h, k, .45, .012), .064 * f), (*at(h, k, .9), .044 * f)]), tag, .02); L.add(ball(k, .046 * f), tag, .008)
    L.add(tube([(*at(k, t, .04), .036 * f), (*at(k, t, .35, .02), .043 * f), (*at(k, t, .56, .012), .050 * f)]), tag, .008)
    for w, g in ((.36, .06), (.54, .075)): p = np.array(at(k, t, w, .015)); L.add(tube([(*p, .024), (*(p + out * g + [0, 0, .012]), .005)]), tag, .012)
    for a, b, r in ((.58, .72, .028), (.73, .86, .025), (.87, .98, .022)): L.add(tube([(*at(k, t, a, .012), r * .8), (*at(k, t, b, .014), r * 1.05)]), tag, .003)
    side = np.array([-out[1], out[0], 0]); e = np.array([t[0], t[1], .024])
    for q in (1, -1): L.add(tube([(*(e - out * .02), .016), (*(e + side * q * .035 + out * .025 + [0, 0, .012]), .013), (*(e + side * q * .045 + out * .065 + [0, 0, -.018]), .004)]), tag, .006)
s.cut(tube([(0, -.652, .168, .009), (.05, -.64, .170, .008), (.092, -.595, .182, .005)]), .006, "mouth")
EYE, WAY, R = (.130, -.545, .312), (.36, -.91, .16), .066; socket(s, EYE, R, WAY, "head", 1.04, .84, 14, 1.18)
g = np.meshgrid(*[(np.arange(n) * s.h + s.lo[i]).astype(np.float32) for i, n in enumerate(s.D.shape)], indexing="ij"); X, Y, Z = g; m = s.T == s.tags.index("shell")
wide = np.interp(Y, [-.1, .06, .26, .46, .58], [.28, .315, .30, .235, .12]); along = ease(.60, .48, Y) * ease(-.08, .0, Y); top = ease(.26, .32, Z)
dent = .017 * np.exp(-(X / .012) ** 2)                                                                                      # the seam between the wing cases
for c in (.26, .50, .72): dent = np.maximum(dent, .010 * np.exp(-((X - c * wide) / .015) ** 2) * along)
s.D += m * top * dent; ridge = .30 - .10 * ease(.3, .58, Y); s.D += m * .010 * np.exp(-((Z - ridge + .05) / .026) ** 2) * (Y > -.12)       # hem of the wing cases
del g, X, Y, Z, wide, along, top, dent, ridge, m
def region(p, n, tag):
    i = np.sign(p[0]) or 1; x = abs(p[0])
    if tag == "neck" and p[1] > -.115 and p[2] > .2: return .075, .015, .030, (.1 * i, 1, .25), .028                          # golden collar
    if tag in ("neck", "shell") and p[2] < .215 and n[2] < .1 and abs(p[1]) < .42: return .085, .018, .022, (.3 * i, .3, -1), .029
    if tag in ("neck", "head") and -.45 < p[1] < -.40 and p[2] < .36 and x > .08 and math.dist((x, p[1], p[2]), EYE) > R * 1.75: return .07, .015, .02, (.6 * i, -.6, -.4), .03
fuzz = s.copy(); fuzz.fur(region, 3, .004); fuzz.D = np.maximum(np.maximum(fuzz.D, -(s.D + .014)), np.where(fuzz.who >= 0, -9, .004)).astype(np.float32)      # only the locks: matte, while the shell shines
def paint(k):
    P = k.P; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; T = k.tag; n = len(x); up = k.N[:, 2]; case = (T == "shell") | (T == "neck") | (T == "neckhorn")
    c = mix(flat(DEEP, n), SHELL, ease(.22, .44, z)); c = mix(c, SHINE, .75 * ease(.45, 1., up) * ease(.38, .54, z)); c = mix(c, DEEP * .5, (T == "shell") * ease(.012, .004, x) * ease(.3, .36, z) * .9)
    w = np.interp(y, [-.1, .06, .26, .46, .58], [.28, .315, .30, .235, .12])
    for q in (.26, .50, .72): c = mix(c, DEEP, (T == "shell") * .75 * ease(.015, .004, np.abs(x - q * w)) * ease(.60, .48, y) * ease(-.08, 0, y) * ease(.28, .34, z))
    c = mix(c, DEEP * .8, (T == "neck") * .7 * ease(.03, .0, np.abs(y + .11))); c = mix(c, SHINE, (T == "neck") * .35 * ease(.05, .02, np.abs(x - .13)) * ease(.42, .48, z)); c = mix(c, HORN, (T == "neckhorn") * ease(-.33, -.40, y)); c = mix(c, TIPC, (T == "neckhorn") * ease(-.44, -.5, y))
    c = mix(c, BELLY, case * ease(.215, .185, z)); c = np.where((T == "head")[:, None], mix(flat(DEEP, n), SHELL, .8 * ease(.18, .36, z)), c)
    hc = mix(flat(HORN, n), TIPC, ease(.55, .88, z)); hc = mix(hc, SHELL, ease(.45, .36, z)); c = np.where((T == "horn")[:, None], hc, c)
    for i in TIP:
        h, kn, t, at = segs(i); u = np.linalg.norm(P[:, :2] * 0 + np.c_[x, y] - kn[:2], axis=1) / np.linalg.norm(t[:2] - kn[:2]); m = T == "leg%d" % i; inner = np.linalg.norm(np.c_[x, y] - h[:2], axis=1) < np.linalg.norm(kn[:2] - h[:2])
        l = mix(flat(LIMB, n), SHELL, .75 * inner * ease(0, .8, up)); l = mix(l, JOINT, .9 * ease(.16, .06, u)); l = mix(l, JOINT, .8 * ~inner * np.maximum.reduce([ease(.03, .01, np.abs(u - q)) for q in (.575, .725, .865)])); l = mix(l, JOINT, .4 * ~inner * ease(.3, .9, up)); c = np.where(m[:, None], l, c)
    c = np.where((T == "mouth")[:, None], HORN * .35, c); f = k.lock >= 0; c = np.where(f[:, None], FUZZ * k.lockshade(.55, 1.15), c); d = np.linalg.norm(np.c_[x, y, z] - EYE, axis=1); c = mix(c, DEEP * .3, ease(R * 1.4, R * 1.14, d) * (T == "head"))
    return c * (1 - .15 * ease(.2, .95, -up))[:, None]
hold = {**{q: "hips" for q in ("shell",)}, "neck": lambda P: (lambda w: {"hips": w, "chest": 1 - w})(ease(-.10, -.06, P[:, 1])), "neckhorn": "chest", "head": "head", "mouth": "head", "horn": "head", **{"leg%d" % n: (["upper%d*" % n, "lower%d*" % n], .012) for n in TIP}}
parts = [Skin("body", s, paint, hold, 7000, focus=((0, -.5, .35), .4, .5), ease_w=1, even=10), Skin("legs", L, paint, hold, 3800, pieces=6, ease_w=1, even=6), Skin("fuzz", fuzz, paint, hold, 3200, "Fuzz", pieces=600, ease_w=0, even=2)]; axes = {}; both_sides = ((1, "L"), (-1, "R"))
for i, n in both_sides:
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, WAY * m, "head", IRIS, (37, 60), glint=(.30, .36))); q, axes["lid." + n] = lid("lid" + n, EYE * m, R, WAY * m, DEEP * .6 + SHELL * .3, "lid." + n, 50); parts.append(q)
    parts.append(horn("feeler" + n, [(i * .10, -.555, .215, .013), (i * .17, -.62, .225, .010), (i * .215, -.665, .20, .010), (i * .235, -.70, .175, .013)], [LIMB, JOINT], "feeler" + n, 6))
    for j, a in enumerate((-.5, .1, .7)): b = np.array([i * .232, -.695, .178]); parts.append(horn("fan%d%s" % (j, n), [(*b, .010), (*(b + [i * .03 * math.cos(a), -.045, .035 * math.sin(a)]), .016), (*(b + [i * .055 * math.cos(a), -.08, .06 * math.sin(a)]), .008)], [JOINT, FUZZ], "feeler" + n, 6))
    jaw = [rgb("1c8cae"), rgb("7fe4f2")] if GEM else [HORN, rgb("d8a850")]; parts.append(horn("jaw" + n, [(i * .062, -.605, .150, .024), (i * .098, -.665, .142, .021), (i * .082, -.735, .148, .015), (i * .026, -.765, .160, .004)], jaw, "head", 7))
if GEM:
    A, B = rgb("1683ad"), rgb("86e2f2"); g = lambda *a: parts.append(gem("gem%d" % len(parts), *a[:4], [A, B], a[4]))
    parts.append(horn("spike", [(0, -.50, .33, .075), (0, -.60, .42, .066), (0, -.70, .55, .055), (0, -.735, .68, .046), (0, -.72, .76, .040)], [A * .7, A, (A + B) / 2], "head", 6, "Glow", False, k=1))
    g((0, -.72, .73), (.75, -.05, 1), .20, .042, "head"); g((0, -.72, .73), (-.75, -.05, 1), .20, .042, "head"); g((0, -.70, .56), (0, -1, .55), .13, .034, "head"); g((0, -.30, .52), (0, -.75, 1), .17, .044, "chest")
    for x, y, z, w, l, r in ((.10, .10, .525, (.4, .1, 1), .20, .042), (.17, .02, .49, (.8, -.1, 1), .14, .032), (.13, .24, .50, (.6, .4, 1), .15, .034), (-.12, .16, .515, (-.5, .25, 1), .23, .046), (-.19, .06, .47, (-.9, -.1, 1), .13, .030), (-.08, .30, .505, (-.2, .6, 1), .14, .032), (.14, -.22, .50, (.7, -.2, 1), .11, .028), (-.14, -.24, .49, (-.7, -.3, 1), .12, .028)): g((x, y, z), w, l, r, "chest" if y < -.1 else "hips")
for q in parts:
    if q.mat == "Eye": q.uv = 3.2 if q.name[:3] == "eye" else 2.2                                              # sharp pupils
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .10, .30), (0, .5, .30), "root"), "chest": ((0, -.08, .30), (0, -.40, .30), "hips"), "head": ((0, -.41, .27), (0, -.62, .22), "chest"), **{"feeler" + n: ((i * .10, -.555, .215), (i * .235, -.70, .175), "head") for i, n in both_sides}, **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .05), "head") for i, n in both_sides}},
          {"%d%s" % (k, n): ("chest" if k == 1 else "hips", *[(i * q[k][0], *q[k][1:]) for q in (HIP, KNEE, TIP)]) for k in TIP for i, n in both_sides}, springs=(("feelerL", {"head": 1, "chest": 1}, 18, .25, .7, 22), ("feelerR", {"head": 1, "chest": 1}, 15, .25, .7, 22)), axes=axes, bend={"%d%s" % (k, n): (i * .4, 0, 1) for k in TIP for i, n in both_sides})
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .4) / .04); tap = max(0, math.sin((t - .6) * math.tau * 4)) if .6 < t < .85 else 0
    return {"move hips": (0, 0, -.010 - .010 * q), "hips": (1.2 * q, 0, 0), "chest": (1.2 * late, 0, 0), "head": (4 * late, 0, 7 * math.sin(a + .6)), "feelerL": (10 * math.sin(3 * a), 0, 8 * q), "feelerR": (10 * math.sin(3 * a + 2), 0, -8 * late), "1R": (0, -.03 * tap, .05 * tap), "lid.L": (blink,), "lid.R": (blink,)}
move = lambda a: {"move hips": (.014 * math.sin(a), 0, -.012 - .013 * math.cos(2 * a)), "hips": (1.5 * math.sin(2 * a), 4 * math.sin(a), 4 * math.cos(a)), "chest": (0, 0, -3 * math.cos(a)), "head": (3 * math.sin(2 * a - .8), 0, -3 * math.cos(a)), "feelerL": (14 * math.sin(2 * a), 0, 0), "feelerR": (14 * math.sin(2 * a + 1), 0, 0)}
STERN = {"lid.L": (.28,), "lid.R": (.28,)}
UPF = {"feelerL": (-62, 0, 0), "feelerR": (-62, 0, 0)}
LOW = {"move hips": (0, .12, -.015), "hips": (3, 0, 0), "chest": (5, 0, 0), "head": (19, 0, 14), **STERN, **UPF, **feet({1: (.03, 0, 0)})}
TOSS = {"move hips": (0, -.40, .05), "hips": (-13, 0, 0), "chest": (-10, 0, 0), "head": (-30, 0, 0), **STERN, **feet({1: (-.02, -.40, .06), 2: (0, -.30, 0), 3: (0, -.20, 0)})}
CURL = {n: (x - TIP[n][0], HIP[n][1] * 1.3 - TIP[n][1], z) for n, x, z in ((1, .24, -.10), (2, .30, -.15), (3, .24, -.11))}; part = lambda f, z=0: feet({k: (v[0] * f, v[1] * f, v[2] * f + z) for k, v in CURL.items()})
down = {"move root": (0, .04, .565), "root": (0 if GEM else 9, 174, 0), "head": (52, 0, 0), "lid.L": (.98,), "lid.R": (.98,), "feelerL": (20, 0, 0), "feelerR": (20, 0, 0), **part(1)}
clips = {"Idle": (60, idle), "Walk": gait(3, 11, .40, .09, move),
         "Attack": [(0, {}), (6, {**LOW, "move hips": (0, .07, -.03), "head": (13, 0, 12)}), (12, LOW), (14, {**LOW, "move hips": (0, .14, -.02)}), (16, {"move hips": (0, -.24, -.01), "hips": (3, 0, 0), "chest": (4, 0, 0), "head": (19, 0, 6), **STERN, **UPF, **feet({1: (0, -.26, .06), 2: (0, -.16, 0), 3: (0, -.08, .03)})}), (18, TOSS), (21, {**TOSS, "hips": (-16, 0, 0), "head": (-36, 0, 0), "move hips": (0, -.40, .07)}), (28, {"move hips": (0, -.18, 0), "head": (6, 0, 0), **feet({1: (0, -.18, .05), 2: (0, -.15, 0), 3: (0, -.09, .04)})}), (34, {})],
         "Hit": [(0, {}), (3, {"move hips": (0, .10, -.06), "hips": (-5, 6, 4), "chest": (-6, 0, 5), "head": (-12, 8, 8), "lid.L": (.95,), "lid.R": (.95,), **feet({1: (0, .05, .05)})}), (7, {"move hips": (0, .05, -.05), "head": (8, 0, 0), "lid.L": (.35,), "lid.R": (.35,)}), (13, {})],
         "Death": [(0, {}), (4, {"move hips": (0, .07, .03), "hips": (-12, 0, 0), "head": (-20, 0, 0), "lid.L": (.5,), "lid.R": (.5,), **feet({1: (.03, 0, .16)})}), (10, {"move root": (.12, .04, .42), "root": (0, 78, 0), "head": (24, 0, 0), "lid.L": (.7,), "lid.R": (.7,), **part(.3, .05)}), (15, {**down, "move root": (.03, .04, .60), "root": (0, 160, 0), **part(.25)}), (18, {**down, "root": (0, 188, 0), **part(.6)}), (22, {**down, "root": (0, 166, 0), **part(.85)}), (27, down), (36, down)]}
finish("CrystalBeetle" if GEM else "Beetle", parts, rig, clips, OUT, {"Skin": {"rough": .32, "metal": .15}, "Fuzz": {"rough": .95}, "Eye": {"rough": .3, "relief": False, "glow": ((1, .5, .5), .5 if GEM else .25)}, **({"Glow": {"rough": .2, "relief": False, "glow": ((.5, .8, 1), .4)}} if GEM else {})})
