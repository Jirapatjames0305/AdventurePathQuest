"""Slime: a wobbling drop of clear jelly with a heart inside. The crystal kind carries crystals on its back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = start(); OUT, CRYSTAL = a[0], len(a) > 1
DEEP, BODY, PALE, CORE, IRIS = [rgb(c) for c in (("1c4fae", "2f7cf0", "8accff", "e9fbff", "35d9e6") if CRYSTAL else ("1f7a2c", "57c43c", "d3f78a", "f3ffb4", "ffd23c"))]
s = Sculpt((0, -.72, -.02), (.72, .72, 1.05), .007)
s.add(ball((0, .02, .36), (.53, .52, .40), p=2.25), "body"); s.add(ball((0, .05, .64), (.30, .29, .24)), "body", .22); s.add(tube([(0, .06, .8, .10), (.0, .10, .90, .055), (.0, .17, .945, .03), (0, .215, .925, .018)]), "body", .12)   # drop with a curl on top
s.add(ball((0, .02, .045), (.60, .58, .07)), "foot", .12)
for q, r, l in ((-78, .11, .56), (-48, .085, .60), (-14, .12, .55), (22, .09, .60), (52, .115, .56), (84, .09, .57)):                                                                # a wavy skirt of drips
    x, y = l * math.cos(math.radians(q)), l * math.sin(math.radians(q)) + .02; s.add(ball((x, y, .05), (r, r, .065)), "foot", .07); s.add(tube([(x * .86, y * .86, .34, .03), (x * .96, y * .96, .19, .05), (x, y, .06, .07)]), "foot", .07)
for c, r in (((.36, .28, .60), .05), ((.47, .1, .43), .035), ((.21, .38, .70), .03), ((.42, -.18, .57), .028)): s.add(ball(c, r), "bubble", .012)
EYE, LOOK, R = (.205, -.415, .50), (.34, -.94, .12), .105; socket(s, EYE, R, LOOK, "lid", 1.03, .92, 22, 1.14, .03)
s.cut(shape(lambda X, Y, Z: np.maximum(np.maximum((np.hypot(X / 1.3, Z - .355) - .088) * .8, Z - .35 - .9 * X * X), Y + .435), (-.2, -.75, .2), (.2, -.4, .45)), .014, "mouth")          # smile
def paint(k):
    P, N = k.P, k.N; z = P[:, 2]; c = mix(flat(DEEP, len(P)), BODY, ease(-.05, .42, z)); c = mix(c, PALE, (.45 if CRYSTAL else .75) * ease(.55, .98, z)); c = mix(c, PALE, .35 * ease(.10, .02, z)); c = mix(c, PALE, .55 * ease(.35, .95, -N[:, 1] * .4 - N[:, 0] * .35 + N[:, 2] * .75) * ease(.3, .6, z))
    c = mix(c, PALE, .8 * (k.tag == "bubble")); c = mix(c, rgb("2a1030"), .92 * (k.tag == "mouth")); c = mix(c, rgb("f0708a"), .95 * (k.tag == "mouth") * ease(.312, .296, z) * ease(-.40, -.44, P[:, 1])); d = np.linalg.norm(np.c_[np.abs(P[:, 0]), P[:, 1:]] - EYE, axis=1); return mix(c, DEEP * .5, ease(R * 1.32, R * 1.12, d))
def W(P): z = P[:, 2]; t, m = ease(.55, .92, z), ease(.12, .5, z); return {"tip": t, "mid": m * (1 - t), "low": (1 - m) * (1 - t)}
def skirt(P): m = ease(.12, .5, P[:, 2]); return {"mid": m, "low": 1 - m}
parts = [Skin("body", s, paint, {"foot": skirt, "*": W}, 5200, "Jelly", focus=((0, -.42, .46), .4, .5), ease_w=2)]; axes = {}
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "mid", ("26303c", "0d1218"), (30, 58), "f8fbff", (.30, .34))); q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, BODY * .8, "lid." + n, 40, 205, 20); parts.append(q)
def lump(name, c, r, color, bone): P, F = globe(c, 1, 12, 8); c = np.array(c); return Hard(name, c + (P - c) * r, F, flat(color, len(P)), bone, "Core")
parts += [horn("fang" + n, [(i * .062, -.492, .362, .017), (i * .06, -.498, .335, .013), (i * .056, -.496, .300, .002)], [rgb("fffaf0")] * 2, "mid", 6, "Eye") for i, n in ((1, "L"), (-1, "R"))]
parts += [lump("heart", (0, .10, .40), (.17, .15, .16), CORE, "heart"), lump("seed", (.26, .14, .26), .05, CORE, "heart"), lump("seed2", (-.24, .20, .33), .04, CORE, "heart"), lump("seed3", (-.10, .24, .60), .035, CORE, "heart")]
if CRYSTAL:
    for j, (b, w, l, r, bone) in enumerate((((0, .22, .72), (0, .55, 1), .46, .085, "tip"), ((.17, .20, .66), (.55, .35, 1), .34, .065, "mid"), ((-.18, .22, .64), (-.65, .4, .9), .37, .07, "mid"), ((.06, .40, .52), (.15, 1, .6), .32, .066, "mid"), ((-.22, .38, .42), (-.6, 1, .35), .24, .05, "mid"), ((.34, .28, .44), (1, .7, .55), .25, .052, "mid"), ((-.40, .10, .42), (-1, .15, .5), .20, .044, "mid"))): parts.append(gem("gem%d" % j, b, w, l, r, (rgb("2f86ff"), rgb("c8f8ff")), bone, spin=j))
rig = Rig({"root": ((0, 0, 0), (0, 0, .1), None), "low": ((0, 0, 0), (0, 0, .25), "root"), "mid": ((0, .02, .22), (0, .03, .6), "low"), "tip": ((0, .05, .64), (0, .12, .95), "mid"), "heart": ((0, .1, .40), (0, .1, .55), "mid"),
           **{"lid." + n: ((i * EYE[0], EYE[1], EYE[2]), (i * EYE[0], EYE[1], EYE[2] + .05), "mid") for i, n in ((1, "L"), (-1, "R"))}}, axes=axes)
def sq(h, lean=0, top=0, y=0, z=0, eyes=0, low=None):
    """Squash or stretch to height h with the same volume."""
    w = h ** -.5 if h > .5 else 1.41 - .1 * (.5 - h); return {"size low": (w, w, h), "move root": (0, y, z), "mid": (lean, 0, 0), "tip": (lean * .7 + top, 0, 0), "lid.L": (eyes,), "lid.R": (eyes,)}
def idle(t):
    a = t * math.tau; p = sq(1 + .045 * math.sin(2 * a), 1.5 * math.sin(a)); b = max(0, 1 - abs(t - .4) / .045); p.update({"mid": (1.5 * math.sin(a), 3 * math.sin(a + .7), 0), "tip": (7 * math.sin(2 * a - 1), 10 * math.sin(a - .3), 0), "move heart": (.02 * math.sin(a), 0, .03 * math.sin(2 * a - 1.2)), "lid.L": (b,), "lid.R": (b,)}); return p
HOP, AIR = 1.45, .62
def walk(t):
    """One hop: it stays on the spot of ground while it is down and makes up for that in the air."""
    if t < 1 - AIR: u = t / (1 - AIR); h = 1 - .26 * math.sin(math.pi * min(1, u * 1.15)) + .16 * ease(.75, 1, u); z = 0; y = HOP * (1 - AIR) * (u - .5)
    else: u = (t - 1 + AIR) / AIR; h = 1.16 - .16 * ease(0, .9, u); z = .40 * 4 * u * (1 - u); y = HOP * (1 - AIR) * (.5 - u)
    p = sq(float(h), 0, 0, y, z); p["mid"] = (9 * math.sin(math.tau * (t - .15)), 0, 0); p["tip"] = (-20 * math.sin(math.tau * (t - .33)), 0, 0); p["move heart"] = (0, 0, -.05 * math.sin(math.tau * (t - .3))); return p
print("STRIDE %.2f m/s" % (HOP / (20 / FPS)))
clips = {"Idle": (60, idle), "Walk": (20, walk), "Attack": [(0, sq(1)), (6, sq(.70, -8, -10, .06)), (10, sq(.60, -13, -14, .08)), (13, sq(1.28, 14, -30, -.12, .30)), (16, sq(1.12, 24, -26, -.42, .34)), (18, sq(.62, 0, 34, -.56)), (21, sq(.66, -3, 26, -.56)), (25, sq(1.14, -5, -14, -.34, .10)), (29, sq(.86, 3, 10, -.08)), (32, sq(1.05, 0, -5)), (35, sq(1))],
         "Hit": [(0, sq(1)), (3, sq(.78, -18, -28, .14, 0, 1)), (6, sq(1.14, 9, 22, .06, 0, .7)), (9, sq(.93, -4, -10, .02)), (13, sq(1))],
         "Death": [(0, sq(1)), (4, sq(.8, -14, -26, .08, 0, .6)), (9, sq(1.22, 4, 12, .04, 0, .8)), (14, sq(.72, 0, -8, 0, 0, 1)), (20, sq(.34, 0, 10, 0, 0, 1)), (25, sq(.24, 0, 4, 0, 0, 1)), (36, sq(.22, 0, 2, 0, 0, 1))]}
G = (rgb("3fb4ff"), 1.1) if CRYSTAL else (rgb("8cff5a"), .5)
finish("CrystalSlime" if CRYSTAL else "Slime", parts, rig, clips, OUT, {"Jelly": {"rough": .12, "alpha": .74}, "Skin": {"rough": .3, "relief": False}, "Eye": {"rough": .15, "relief": False}, "Core": {"rough": .4, "glow": G, "relief": False}, **({"Glow": {"rough": .2, "glow": (rgb("3aa8ff"), .9), "relief": False}} if CRYSTAL else {})})
