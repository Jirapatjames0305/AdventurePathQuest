"""Lantern Angler: a round deep-sea fish that waddles on two fin-feet, with an underbite full of blunt teeth and a lamp on a stalk."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT = start()[0]
BACK_, NIGHT, VIOLET, TEAL, MINT, FIN, LIP, GUMS, TONGUE, IVORY = map(rgb, ("3b3f9c", "262560", "6a55c8", "2fb3b0", "a6efdc", "8a6fe6", "4a4fb4", "5a1a3c", "e0688c", "fff4d8")); LAMP, SPOT, DIM = rgb("fff2a8"), rgb("8ffff0"), rgb("6c7a72")
HINGE = (0, -.06, .84)                             # the middle of the round body, so that the jaw turns inside it
s = Sculpt((0, -.98, -.02), (.86, 1.06, 1.78), .0075)
s.add(ball((0, -.08, .86), (.545, .56, .55), p=2.15), "body")
s.add(loft([(-.70, .98, .74, .05), (-.52, 1.08, .62, .13), (-.30, 1.26, .42, .30), (-.05, 1.36, .34, .44)], (.08, .12), 2.1), "body", .16)
def blade(c, way, size, thick, rays, deep, tag, k=.03):
    """Fin: a flat fan that starts at c and spreads along `way`; size (length, half width), scalloped into rays."""
    c = np.array(c, float); d = unit(way[0]); n = unit(np.cross(d, way[1])); u = np.cross(n, d); L, w = size
    def f(X, Y, Z):
        q = [X - c[0], Y - c[1], Z - c[2]]; a, b, o = [sum(q[i] * e[i] for i in range(3)) for e in (d, u, n)]; r = np.sqrt((a / L) ** 2 + (b / w) ** 2); ang = np.arctan2(b / w, a / L); edge = 1 - deep * (.5 - .5 * np.cos(ang * rays * 2)); t = thick * (1.15 - .6 * np.clip(r, 0, 1)) * (.8 + .28 * np.cos(ang * rays * 2))
        return np.maximum(np.maximum((r - edge) * min(L, w) * .7, np.abs(o) - t), -a - .05)
    m = max(L, w) + .05; s.add(shape(f, c - m, c + m), tag, k)
blade((0, -.05, 1.30), ((0, .55, 1), (0, 1, 0)), (.33, .30), .030, 5, .20, "crest")
blade((0, .62, .87), ((0, 1, .18), (0, 0, 1)), (.36, .34), .030, 5, .24, "tail", .05)
blade((.50, .10, .80), ((.75, .62, -.12), (0, 0, 1)), (.31, .20), .028, 4, .20, "fin", .04)
EYE, LOOK, R = (.262, -.455, 1.195), (.40, -.90, .10), .142; s.add(ball((.255, -.36, 1.19), (.185, .19, .175)), "body", .09); socket(s, EYE, R, LOOK, "lid", 1.03, .80, 17, 1.15, .03)
s.add(ball((.075, -.60, 1.10), (.035, .035, .028)), "body", .03); s.cut(ball((.078, -.645, 1.105), (.016, .03, .013)), .008)                                    # nostrils
s.add(tube([(0, -.24, 1.40, .055), (0, -.29, 1.47, .035)]), "body", .06)                                                                              # root of the stalk

# ---------- mouth: everything under the lips and in front of the hinge is the jaw ----------
def lip(x): return .925 - .62 * np.minimum(np.abs(x), .5) ** 2                                                                                                  # corners down: a grump
s.add(tube([(0, -.615, lip(0) + .035, .045), (.2, -.565, lip(.2) + .035, .045), (.38, -.42, lip(.38) + .035, .04), (.50, -.20, lip(.5) + .035, .025)]), "lip", .03)
outer = s.copy(); low = Sculpt((0, -.98, -.02), (.86, 1.06, 1.78), .0075); low.add(ball((0, -.08, .86), (.545, .56, .55), p=2.15), "body")
low.add(ball((0, -.40, .70), (.40, .33, .24)), "body", .10)                                                                                                     # chin
RIM = [(0, -.735), (.2, -.685), (.37, -.535), (.49, -.32), (.525, -.10)]
low.cut(shape(lambda X, Y, Z: lip(X) - .035 - Z, (-.1, -.98, .55), (.86, .5, 1.78)), .012)
low.add(tube([(x, y, lip(x) - .055, .062 if i < 4 else .03) for i, (x, y) in enumerate(RIM)]), "lip", .03)
low.cut(ball((0, -.34, .86), (.40, .335, .21)), .03, "gums"); low.add(ball((0, -.42, .70), (.19, .22, .06), (8, 0, 0)), "tongue", .02)
low.cut(shape(lambda X, Y, Z: -Y - .07 + .10 * ease(.6, .3, Z), (-.1, -.3, 0), (.86, 1.06, 1.78)), .01)
Y_ = np.arange(low.D.shape[1]) * low.h + low.lo[1]; low.D += (.005 * ease(-.26, -.12, Y_))[None, :, None].astype(np.float32)                                   # its back end slides inside the body
s.cut(shape(lambda X, Y, Z: np.maximum(Z - lip(X), Y + .20 - .10 * ease(.6, .3, Z)), (-.1, -.98, .1), (.86, 0, 1.0)), .008, "gums")
s.add(tube([(.25, .04, .46, .15), (.29, .02, .27, .125), (.30, .01, .13, .10), (.30, -.02, .075, .072, .10)]), "leg", .07)
s.add([tube([(.30 + d * .3, -.01, .065, .058), (.30 + d * .8, -.15, .05, .058), (.30 + d, -.26 + abs(d) * .4, .042, .046)]) for d in (-.13, 0, .13)], "foot", .035)

def deep(P): i = tuple(np.clip(np.round((np.c_[np.abs(P[:, 0]), P[:, 1:]] - outer.lo) / outer.h).astype(int), 0, np.array(outer.D.shape) - 1).T); return outer.D[i]
def paint(k):
    P, N, T = k.P, k.N, k.tag; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = len(P); w = z + .05 * np.sin(y * 9) - .12 * ease(.1, .7, y)
    c = mix(flat(TEAL, n), MINT, ease(.62, .34, w)); c = mix(c, BACK_, ease(.60, .84, w)); c = mix(c, NIGHT, .75 * ease(1.10, 1.42, w) * ease(.0, .5, N[:, 2])); c = mix(c, VIOLET, .55 * ease(.10, .03, np.abs(w - .86)))
    for a, b, r in ((.16, .10, .07), (.33, .02, .055), (.24, .26, .05), (.10, .36, .045), (.42, .2, .04)): c = mix(c, VIOLET, .75 * ease(r * 1.2, r * .85, np.hypot(x - a, y - b)) * (z > 1.0))        # blotches on the back
    fan = (T == "crest") | (T == "tail") | (T == "fin"); far = np.where(T == "crest", ease(1.38, 1.66, z), np.where(T == "tail", ease(.66, .98, y), ease(.52, .78, x))); f = mix(mix(flat(BACK_, n), FIN, ease(0, .6, far)), rgb("ff9ad8"), .85 * ease(.6, 1, far)); c = np.where(fan[:, None], mix(c, f, ease(0, .25, far)), c)
    leg = T == "leg"; c = np.where(leg[:, None], mix(mix(flat(TEAL, n), BACK_, ease(.12, .26, z)), BACK_, .2), c); c = np.where((T == "foot")[:, None], mix(flat(FIN, n), rgb("ff9ad8"), ease(-.17, -.29, y)), c)
    c = np.where((T == "lip")[:, None], mix(flat(VIOLET, n), LIP, .25), c); g = (T == "gums") * ((k.name == "jaw") | (deep(P) < -.03)); c = np.where(g[:, None], mix(flat(GUMS, n), GUMS * .35, ease(-.45, -.15, y)), c); c = np.where((T == "tongue")[:, None], mix(flat(TONGUE, n), TONGUE * .7, ease(.03, .0, x)), c)
    d = np.linalg.norm(np.c_[x, y, z] - EYE, axis=1); c = mix(c, VIOLET, .8 * (T == "lid")); c = mix(c, NIGHT * .5, ease(R * 1.16, R * 1.05, d)); c = mix(c, NIGHT, ease(.024, .014, np.linalg.norm(np.c_[x, y, z] - [.078, -.64, 1.105], axis=1)))
    return c * (1 - .16 * ease(.3, .95, -N[:, 2]) * ~g)[:, None]
def trunk(P): t = ease(.42, .66, P[:, 1]); return {"tail1": t, "body": 1 - t}
def foot_w(P): t = ease(-.12, -.19, P[:, 1]); return {"toeH*": t, "pawH*": 1 - t}
def tail_w(P): t = ease(.70, .88, P[:, 1]); return {"tail2": t, "tail1": 1 - t}
def fin_w(P): t = ease(.47, .58, np.abs(P[:, 0])); return {"fin*": t, "body": 1 - t}
def crest_w(P): t = ease(1.34, 1.55, P[:, 2]); return {"crest": t, "body": 1 - t}
W = {"body": trunk, "crest": crest_w, "tail": tail_w, "fin": fin_w, "leg": (["upperH*", "lowerH*", "pawH*"], .06), "foot": foot_w, "*": "body"}
parts = [Skin("body", s, paint, W, 6600, focus=((0, -.45, 1.10), .55, .5), ease_w=5)]; JAW = Skin("jaw", low, paint, "jaw", 1700, ease_w=0); axes = {}

# ---------- teeth, eyes, lamp, glowing spots ----------
def ring(x): return np.interp(x, [q[0] for q in RIM], [q[1] for q in RIM])
def tooth(name, x, y, z, r, l, bone, i):
    """Blunt peg: round at the end."""
    up = np.sign(l); parts.append(horn(name, [(i * x, y, z - .05 * up, r * .9), (i * x, y - .004, z + l * .45, r), (i * x * .99, y + .004, z + l * .85, r * .74), (i * x * .98, y + .008, z + l, r * .28)], [IVORY * .72, IVORY, rgb("fffdf4")], bone, 7, k=2))
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "body", ("ffd84a", "ee8a1c"), (27, 58), "fffbe8", (.32, .34))); place(parts[-1].high, EYE * m + (coords(parts[-1].high) - EYE * m) * .96); parts[-1].uv = 2.4; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, mix(BACK_, VIOLET, .4), "lid." + n, 44, 170, 17); parts.append(q)
    for j, (x, r, l) in enumerate(((.075, .058, .15), (.195, .066, .20), (.315, .054, .14), (.415, .048, .15), (.485, .032, .09))): tooth("low%d%s" % (j, n), x, ring(x) + .012, lip(x) - .02, r, l, "jaw", i)
    for j, (x, r, l) in enumerate(((.13, .034, .09), (.25, .038, .11), (.36, .032, .09), (.44, .026, .07))): tooth("up%d%s" % (j, n), x, ring(x) + .150, lip(x) + .02, r, -l, "body", i)
    for j, (y, z, r) in enumerate(((.02, 1.04, .036), (-.12, 1.12, .030), (.29, 1.02, .034), (.13, 1.17, .026), (.42, .93, .026), (.30, 1.18, .022))):                   # lights on the flank, set on the skin
        x = next(x for x in np.arange(.70, .05, -.004) if s.look((x, y, z))[0] < 0); d = unit(s.look((x, y, z))[1]); P, F = globe((0, 0, 0), 1, 8, 5); P = P - np.outer(P @ d, d) * .5; parts.append(Hard("spot%d%s" % (j, n), (np.array((x, y, z)) + P * r) * m, F if i > 0 else [f[::-1] for f in F], flat(SPOT, len(P)), trunk, "Glow"))
STALK = [(0, -.27, 1.44), (0, -.28, 1.74), (0, -.37, 1.97), (0, -.53, 2.04), (0, -.62, 1.95)]; BULB = np.array((0, -.64, 1.85))
parts.append(horn("stalk", [(*p, r) for p, r in zip(STALK, (.040, .030, .025, .021, .030))], [BACK_, VIOLET, FIN], (["lure1", "lure2", "lure3"], .10), 7, k=3))
P, F = globe((0, 0, 0), 1, 14, 9); parts += [Hard("lamp", BULB + P * (.105, .105, .115), F, flat(LAMP, len(P)), "lamp", "Lamp"), Hard("dim", BULB + P * (.096, .096, .106), F, flat(DIM, len(P)), "lure3")]      # the lamp goes out by shrinking into a dull one
parts += [horn("wisp%d" % j, [(.05 * math.cos(q), -.64 + .05 * math.sin(q), 1.75, .014), (.085 * math.cos(q), -.64 + .085 * math.sin(q), 1.69, .012), (.075 * math.cos(q), -.64 + .075 * math.sin(q), 1.62, .004)], [VIOLET, rgb("ff9ad8")], "lure3", 5, k=2) for j, q in enumerate(np.radians((90, 210, 330)))]

side = ((1, "L"), (-1, "R"))
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, -.02, .42), (0, -.02, .7), "root"), "body": ((0, -.02, .60), (0, -.02, 1.2), "hips"), "jaw": (HINGE, (0, -.7, .70), "body"), "crest": ((0, .0, 1.36), (0, .2, 1.65), "body"), "tail1": ((0, .46, .86), (0, .70, .88), "body"), "tail2": ((0, .72, .88), (0, .98, .92), "tail1"),
           "lure1": (STALK[0], STALK[1], "body"), "lure2": (STALK[1], STALK[2], "lure1"), "lure3": (STALK[3], STALK[4], "lure2"), "lamp": (tuple(BULB), tuple(BULB - [0, 0, .1]), "lure3"),
           **{"fin" + n: ((i * .49, .08, .80), (i * .72, .26, .76), "body") for i, n in side}, **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .05), "body") for i, n in side}},
          {"H" + n: ("hips", (i * .25, .05, .46), (i * .29, .0, .27), (i * .30, .015, .12), (i * .30, -.05, 0)) for i, n in side}, axes=axes, tips=(.10, .22), ground=True,
          springs=(("lure1", {"body": -1, "move hips": -.6}, 11, .22, .5, 20), ("lure2", {"body": -1, "move hips": -.8}, 9, .2, .7, 28), ("lure3", {"body": -1, "move hips": -1}, 12, .18, .9, 40), ("crest", {"body": -1}, 18, .3, .5, 14), ("tail1", {"body": 1, "move hips": .6}, 13, .3, .5, 16), ("tail2", {"body": 1, "move hips": .8}, 11, .3, .7, 22)))

# ---------- clips ----------
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .35) / .04)
    return {"move hips": (0, 0, -.018 - .014 * q), "size body": (1 + .014 * q, 1 + .010 * q, 1 - .006 * q), "body": (1.2 * q, 1.5 * math.sin(a + 1), 0), "jaw": (3 + 3 * late, 0, 0), "lure1": (3 * late, 4 * math.sin(a + .4), 0), "lure2": (5 * math.sin(a - 1.2), 5 * math.sin(a - .3), 0), "lure3": (9 * math.sin(a - 1.9), 9 * math.sin(a - 1), 0), "crest": (3 * late, 0, 0),
            "tail1": (0, 0, 9 * math.sin(2 * a)), "tail2": (0, 0, 14 * math.sin(2 * a - .9)), "finL": (0, 8 * math.sin(2 * a), 10 * math.sin(2 * a - .6)), "finR": (0, -8 * math.sin(2 * a), -10 * math.sin(2 * a - .6)), "lid.L": (.12 + .88 * blink,), "lid.R": (.12 + .88 * blink,)}
STEP, FRAMES, DOWN = .47, 15, .36
print("STRIDE %.2f m/s" % (STEP / (DOWN * FRAMES / FPS)))
def walk(t):
    """Running waddle: it hops from foot to foot, with both in the air for a moment, and the lamp swings after it."""
    a = t * math.tau; roll = math.sin(a + .44); hop = -math.cos(2 * a - 2.26); late = lambda d: math.sin(2 * a - 2.26 - d)                    # lowest in the middle of each step
    p = {"move hips": (.05 * roll, 0, -.012 + .055 * hop), "hips": (6, 6 * roll, 10 * math.cos(a)), "body": (4 + 4 * late(.3), 6 * math.sin(a + .1), -5 * math.cos(a)), "size body": (1 - .018 * hop, 1 - .012 * hop, 1 + .03 * hop), "jaw": (8 + 6 * late(1.2), 0, 0), "crest": (8 * late(1.2), 8 * math.sin(a - .8), 0),
         "lure1": (-5 + 6 * late(1.0), -9 * math.sin(a - .6), 0), "lure2": (-4 + 10 * late(1.6), -13 * math.sin(a - 1.1), 0), "lure3": (16 * late(2.2), -20 * math.sin(a - 1.7), 0), "tail1": (6 * late(.8), 0, 16 * math.cos(a - .8)), "tail2": (9 * late(1.4), 0, 22 * math.cos(a - 1.6)),
         "finL": (0, 6 + 22 * late(.6), 12 * late(1.2)), "finR": (0, -6 - 22 * late(.6), -12 * late(1.2)), "lid.L": (.12,), "lid.R": (.12,)}
    for n, ph in (("HL", 0), ("HR", .5)):
        u = (t + ph) % 1
        if u < DOWN: w = u / DOWN; p[n] = (0, STEP * (w - .5), 0, 28 * max(0, w - .6) / .4)
        else: w = (u - DOWN) / (1 - DOWN); p[n] = (0, STEP * (.5 - w * w * (3 - 2 * w)), .17 * math.sin(math.pi * w) ** .8, 28 - 44 * w + 90 * w * (1 - w))
    return p
CALM = {"lid.L": (.12,), "lid.R": (.12,), "jaw": (3, 0, 0)}; ANGRY = {"lid.L": (.30,), "lid.R": (.30,)}
FLAP = lambda a, b=0: {"finL": (0, a, b), "finR": (0, -a, -b)}
GAPE = {"move hips": (0, .15, -.02), "hips": (-8, 0, 0), "body": (-20, 0, 0), "jaw": (44, 0, 0), "lid.L": (0,), "lid.R": (0,), **FLAP(-30, 24)}
CHOMP = {"move hips": (0, -.44, -.05), "hips": (8, 0, 0), "body": (13, 0, 0), "jaw": (-2, 0, 0), "lid.L": (.75,), "lid.R": (.75,), **FLAP(24, -20), "HL": (0, -.40, 0, 0), "HR": (0, -.14, 0, 22)}
OVER = {"move root": (-.40, 0, .50), "root": (0, 84, 0), "lid.L": (1,), "lid.R": (1,), "jaw": (20, 0, 0), "size lamp": (.02, .02, .02), "HL": (.02, -.05, .03, 20), "HR": (.03, .06, .02, 30), "lure1": (6, 16, 0), "lure2": (10, 22, 0), "lure3": (0, 30, 0), "tail2": (0, 0, 10), "finR": (0, 36, 0), "finL": (0, 0, 62)}
clips = {"Idle": (60, idle), "Walk": (FRAMES, walk),
         "Attack": [(0, CALM), (5, {"move hips": (0, .07, -.07), "body": (6, 0, 0), "jaw": (0, 0, 0), **ANGRY, **FLAP(12)}), (11, GAPE), (14, {**GAPE, "move hips": (0, .17, -.03), "body": (-23, 0, 0), "jaw": (50, 0, 0)}), (16, {**CHOMP, "move hips": (0, -.24, .06), "hips": (0, 0, 0), "body": (-8, 0, 0), "jaw": (52, 0, 0), "lid.L": (.2,), "lid.R": (.2,), "HL": (0, -.26, .09, 0), "HR": (0, -.04, 0, 20)}), (18, CHOMP), (20, {**CHOMP, "body": (9, 0, 0), "jaw": (5, 0, 0)}), (22, {**CHOMP, "jaw": (0, 0, 0)}),
                    (28, {"move hips": (0, -.16, -.03), "body": (-3, 0, 0), "jaw": (6, 0, 0), **ANGRY, "HL": (0, -.18, .05, 8), "HR": (0, -.05, 0, 8)}), (35, CALM)],
         "Hit": [(0, CALM), (3, {"move hips": (0, .11, -.05), "hips": (-5, 5, 5), "body": (-13, 7, 8), "jaw": (24, 0, 0), "lid.L": (1,), "lid.R": (1,), **FLAP(-34, 20)}), (7, {"move hips": (0, .05, -.04), "body": (5, -3, 0), "jaw": (4, 0, 0), "lid.L": (.4,), "lid.R": (.4,), **FLAP(8)}), (13, CALM)],
         "Death": [(0, {**CALM, "size lamp": (1, 1, 1)}), (4, {"move hips": (0, .09, -.02), "body": (-15, -5, 0), "jaw": (34, 0, 0), "lid.L": (.3,), "lid.R": (.3,), **FLAP(-36), "size lamp": (1.12, 1.12, 1.12)}), (10, {"move root": (.04, 0, .02), "root": (0, 9, 0), "move hips": (0, 0, -.09), "body": (6, 0, 0), "jaw": (12, 0, 0), **ANGRY, "lid.L": (.6,), "lid.R": (.6,), "size lamp": (.8, .8, .8)}),
                   (18, {**OVER, "root": (0, 90, 0), "size lamp": (1.02, 1.02, 1.02)}), (21, {**OVER, "root": (0, 76, 0), "move root": (-.38, 0, .53), "jaw": (28, 0, 0), "size lamp": (.5, .5, .5)}), (25, OVER), (28, {**OVER, "jaw": (17, 0, 0)}), (36, OVER)]}
finish("Angler", parts + [JAW], rig, clips, OUT, {"Skin": {"rough": .55}, "Eye": {"rough": .2, "relief": False}, "Glow": {"rough": .4, "relief": False, "glow": (rgb("3ff0e0"), 1.)}, "Lamp": {"rough": .3, "relief": False, "glow": (rgb("ffc23c"), 1.5)}})
