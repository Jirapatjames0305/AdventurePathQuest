"""Barrel Hermit: a hermit crab that moved into an old wooden barrel. The barrel stands tilted on its back, with iron hoops, a broken stave, barnacles and a strand of seaweed."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sand_crab import *
OUT = start()[0]
BODY, LIGHT, DEEP, LIMB, TEAL, CREAM, PEACH, WOOD, PALE, DARK, HOLE, IRON, RUST, SHELL, WEED, SPROUT = map(rgb, ("5a62d0", "8f9cf2", "343a8c", "2aa3b0", "6fdccf", "fff0d0", "f7b6a0", "a8713f", "d8a263", "6b4123", "2a1712", "59606e", "a8623a", "e9e2d2", "2f8a4c", "9ccf4e"))
# ---- the barrel stands on its open end around the origin and is then tilted and carried to its place
TILT = frame((0, -.17, .47), (-42, 0, 0)) @ frame((0, 0, 0), (0, 10, 0)); LONG, STAVES, WALL = .92, 13, .05; HOOPS = (.095, .335, .60, .825); GAP, CHIP = 9, 3
girth = lambda z: .325 + .105 * np.sin(np.pi * np.clip(z / LONG, 0, 1)) ** .9
def stave(x, y): a = (np.arctan2(y, x) / math.tau * STAVES) % STAVES; n = np.floor(a).astype(int) % STAVES; return n, np.abs(a - np.floor(a) - .5) * 2            # which stave, and how near its edge
LEAN = np.array([.006, -.004, .009, 0, -.007, .004, .008, -.005, .002, -.008, .007, -.003, .004]); ENDS = np.array([.00, .02, -.01, .03, .01, -.012, .018, 0, .025, -.008, .015, .005, .02])
def wall(X, Y, Z):
    r = np.hypot(X, Y); n, e = stave(X, Y); side = r - girth(Z) - LEAN[n] + .020 * ease(.80, 1., e) + .0035 * np.sin(X * 60 + n * 2) * np.sin(Y * 60 + n) * (np.sin(Z * 9 + n) > 0)
    a = (np.arctan2(Y, X) / math.tau * STAVES) % 1; low = ENDS[n] * .6 + np.where(n == GAP, .26 + .10 * np.abs(a * 3 % 1 - .5), 0); top = LONG - ENDS[n] * .5 - np.where(n == CHIP, .15 + .10 * np.abs(a * 2 % 1 - .5), 0)
    inside = np.maximum(r - girth(Z) + WALL, np.minimum(Z - .50, np.maximum(LONG - .075 + .010 * ease(.8, 1., np.abs((X / .115) % 1 - .5) * 2) - Z, -9.)))
    room = np.maximum(r - girth(Z) + WALL, Z - .50); lid_ = np.maximum(r - girth(Z) + WALL, LONG - .070 + .014 * ease(.82, 1., np.abs((X / .13) % 1 - .5) * 2) - Z)      # the room inside, and the recess over the planks of the closed end
    return np.maximum(np.maximum(side, np.maximum(low - Z, Z - top)), np.maximum(-room, -lid_)) * .85
b = Sculpt((-.62, -.66, .08), (.62, .86, 1.44), .0075, sym=False)
b.add(moved(shape(wall, (-.47, -.47, -.02), (.47, .47, LONG + .02)), TILT), "wood", 0)
def hoop(h): return lambda X, Y, Z: (lambda r: np.maximum(np.abs(r - girth(Z) - .004) - .017, np.abs(Z - h) - .029) - .004)(np.hypot(X, Y))
for h in HOOPS: b.add(moved(shape(hoop(h), (-.48, -.48, h - .05), (.48, .48, h + .05)), TILT), "hoop", .004)
for h in HOOPS:
    for a in (-60, -20, 40, 100, 160, 220): a = math.radians(a + h * 90); r = girth(h) + .024; b.add(moved(ball((r * math.cos(a), r * math.sin(a), h), .015), TILT), "hoop", .006)
BARN = []
for a, z, r in ((12, .46, .060), (28, .52, .044), (5, .55, .038), (24, .41, .036), (17, .63, .030), (168, .71, .056), (182, .675, .036), (156, .67, .030), (173, .635, .026), (-78, .70, .056), (-64, .725, .030), (-70, .655, .036), (-88, .745, .026)):
    a = math.radians(a); g = girth(z); p = np.array([g * math.cos(a), g * math.sin(a), z]); o = np.array([math.cos(a), math.sin(a), 0]); q = put(TILT, p); d = put(TILT, p + o) - q; BARN.append((q, d, r))
    b.add(tube([(*(q - d * .01), r), (*(q + d * r * .55), r * .84), (*(q + d * r * 1.05), r * .55)], 3), "barnacle", .006); b.cut(tube([(*(q + d * r * .7), r * .16), (*(q + d * r * 1.7), r * .42)], 3), .005, "pore")
# ---- the crab
HIP = {1: (.17, -.42, .27), 2: (.19, -.28, .27), 3: (.18, -.14, .27)}; KNEE = {1: (.45, -.50, .42), 2: (.54, -.22, .42), 3: (.49, .06, .40)}; TIP = {1: (.60, -.60, 0), 2: (.73, -.18, 0), 3: (.64, .24, 0)}
EYE, WAY, R = np.array((.115, -.665, .665)), (.10, -.95, .26), .088
s = Sculpt((0, -.80, .08), (.42, .20, .84), .0055)
s.add(ball((0, -.16, .33), (.20, .26, .16)), "body"); s.add(ball((0, -.40, .345), (.235, .215, .165), p=2.2), "body", .06); s.add(ball((0, -.505, .32), (.185, .135, .125)), "face", .03)
s.add(tube([(0, -.30, .505, .05), (0, -.45, .505, .055), (0, -.56, .455, .03)]), "body", .05)                                                                                                    # the keel of its back shield
s.add(tube([(.085, -.50, .41, .062), (.100, -.575, .52, .046), (.113, -.640, .62, .052)]), "stalk", .04); socket(s, EYE, R, WAY, "stalk", 1.0, .97, 0, 1.2)
smile = lambda X, Y, Z: (lambda mid: np.maximum(np.maximum(Z - mid - .007, mid - .007 - .034 * np.sqrt(np.clip(1 - (X / .055) ** 2, 0, 1)) - Z), np.maximum(X - .085, Y + .55)) * .8)(.300 + 3.2 * X ** 2)
s.cut(shape(smile, (0, -.72, .24), (.10, -.54, .36)), .006, "mouth")
L = Sculpt((0, -.80, -.02), (.84, .40, .52), .005)
def segs(n): h, k, t = (np.array(q[n], float) for q in (HIP, KNEE, TIP)); return h, k, t, (lambda a, b, w, u=0: tuple(a + (b - a) * w + [0, 0, u]))
for n in TIP:
    h, k, t, on = segs(n); tag = "leg%d" % n
    L.add(tube([(*h, .056), (*on(h, k, .5, .012), .076), (*on(h, k, .88), .058)]), tag, .01); L.add(ball(k, .058), tag, .010)
    L.add(tube([(*on(k, t, .06), .048), (*on(k, t, .30, .012), .064), (*on(k, t, .55, .006), .050)]), tag, .010); L.add(tube([(*on(k, t, .57, .004), .046), (*on(k, t, .74, .004), .040), (*on(k, t, .985), .010)]), tag, .004)
BIG, SMALL = frame((-.44, -.66, .33), (-16, -12, 22), 1.16), frame((.41, -.64, .30), (-18, 14, -26), .74)
lo, hi = (-.86, -1.36, .02), (.76, -.30, .86); A = Sculpt(lo, hi, .0062, sym=False); J = Sculpt(lo, hi, .0062, sym=False); ARM = {}
for i, n, M, r in ((1, "L", SMALL, .8), (-1, "R", BIG, 1.)):
    w = M[:3, 3]; a, e = np.array((i * .17, -.48, .27)), np.array((i * (.41 if i > 0 else .45), -.47, .31)); ARM[n] = a, e, w
    A.add(tube([(*a, .058 * r), (*((a + e) / 2 + [0, 0, .01]), .084 * r), (*(a * .15 + e * .85), .066 * r)]), "arm" + n, .01); A.add(ball(e, .080 * r), "arm" + n, .012); A.add(tube([(*(e * .8 + w * .2), .066 * r), (*(e * .45 + w * .55), .086 * r), (*w, .064 * r)]), "arm" + n, .012); claw(A, J, M, n, 1.12 if i < 0 else 1.)
    for y, z, x in ((-.10, .115, .0), (-.17, .148, .035), (-.17, .148, -.035), (-.235, .128, .0)): A.add(moved(ball((x, y, z), .024), M), "claw" + n, .014)                      # knobs on the back of the palm
rng = np.random.default_rng(5); TONE = rng.uniform(-1, 1, STAVES)
def old(k):
    P = k.P; q = back(TILT, P); x, y, z = q.T; T = k.tag; n = len(x); r = np.hypot(x, y); i, e = stave(x, y); t = TONE[i]
    c = mix(flat(WOOD, n), PALE, np.clip(.38 + .42 * t, 0, 1)); c = mix(c, DARK, np.clip(-.45 * t, 0, 1)); grain = np.sin(z * 7 + i * 2.1 + 26 * np.arctan2(y, x) + 1.3 * np.sin(z * 11 + i)); c = mix(c, DARK, .30 * ease(.55, .95, grain)); c = mix(c, DARK, .85 * ease(.82, .97, e))
    c = mix(c, PALE, .55 * ease(.05, .0, z)); c = mix(c, WEED * .8 + WOOD * .2, .55 * ease(.22, .02, z) * ease(-.2, .5, np.sin(i * 2.3 + z * 20)))                                       # worn and green where it drags
    end = (z > LONG - .10) & (r < girth(z) - WALL * .8); f = mix(flat(WOOD, n), PALE, .5 + .3 * np.sin(np.floor(x / .13) * 2.4)); f = mix(f, DARK, .85 * ease(.80, .96, np.abs((x / .13) % 1 - .5) * 2)); f = mix(f, DARK, .30 * ease(.5, .95, np.sin(x * 90 + 1.5 * np.sin(y * 14)))); f = mix(f, DARK, .6 * ease(.055, .0, girth(z) - WALL - r)); c = np.where(end[:, None], f, c)
    room = (z < .515) & (r < girth(z) - WALL * .7); c = np.where(room[:, None], mix(flat(DARK, n), HOLE, ease(.0, .16, z)), c)
    m = mix(flat(IRON, n), IRON * 1.9, .7 * ease(.2, .9, k.N[:, 2])); m = mix(m, RUST, .75 * ease(.35, .8, np.sin(x * 13 + z * 21) * np.sin(y * 17 + 1) + .25)); c = np.where((T == "hoop")[:, None], m, c)
    for p, d, w in BARN: h = (P - p) @ d / w; c = np.where(((T == "barnacle") & (np.linalg.norm(P - p, axis=1) < w * 1.7))[:, None], mix(flat(SHELL * .62, n), SHELL, ease(.1, .8, h)), c)
    c = np.where((T == "pore")[:, None], rgb("8d7480"), c); return c * (1 - .18 * ease(.2, .95, -k.N[:, 2]))[:, None]
def paint(k):
    P = k.P; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; T = k.tag; n = len(x); up = k.N[:, 2]
    c = mix(flat(DEEP, n), BODY, ease(.20, .36, z)); c = mix(c, LIGHT, .8 * ease(.35, 1., up) * ease(.36, .50, z)); c = mix(c, TEAL, .85 * (T == "body") * ease(.036, .022, np.abs(np.hypot(x, (y + .42) * 1.1) - .165)) * ease(.36, .42, z))
    f = mix(flat(PEACH, n), CREAM, .55 * ease(.26, .36, z)); f = mix(f, rgb("ff7f86"), .7 * ease(.044, .020, np.hypot(x - .118, z - .332))); c = np.where((T == "face")[:, None], mix(f, BODY, ease(.375, .40, z)), c)
    c = np.where((T == "stalk")[:, None], mix(flat(BODY, n), LIGHT, ease(.45, .70, z)), c); c = mix(c, TEAL, (T == "stalk") * .8 * ease(.024, .014, np.abs(z - .505 - .3 * (y + .56)))); c = np.where((T == "mouth")[:, None], rgb("4a1530"), c)
    for i in TIP:
        h, kn, t, on = segs(i); u = np.linalg.norm(np.c_[x, y] - kn[:2], axis=1) / np.linalg.norm(t[:2] - kn[:2]); m = T == "leg%d" % i; inner = np.linalg.norm(np.c_[x, y] - h[:2], axis=1) < np.linalg.norm(kn[:2] - h[:2])
        l = mix(flat(LIMB, n), TEAL, .8 * ease(.1, .95, up)); l = mix(l, BODY, .95 * ease(.24, .15, u)); l = mix(l, BODY, .9 * ~inner * ease(.075, .05, np.abs(u - .56))); l = mix(l, CREAM, ~inner * ease(.76, .82, u)); c = np.where(m[:, None], l, c)
    for i, tag in ((1, "L"), (-1, "R")): m = T == "arm" + tag; l = mix(flat(LIMB, n), TEAL, .8 * ease(.1, .95, up)); l = mix(l, BODY, .9 * ease(.090, .078, np.linalg.norm(P - ARM[tag][1], axis=1))); c = np.where(m[:, None], l, c)
    for M, tag in ((SMALL, "L"), (BIG, "R")): c = clawpaint(c, k, M, tag, BODY, LIGHT, DEEP, CREAM)
    return c * (1 - .15 * ease(.2, .95, -up))[:, None]
stem = lambda P: (lambda w: {"stalk*": w, "chest": 1 - w})(ease(.42, .50, P[:, 2])); hold = {**{q: "chest" for q in ("body", "face", "mouth")}, "stalk": stem, **{"leg%d" % n: (["upper%d*" % n, "lower%d*" % n], .012) for n in TIP}, **{"arm" + n: (["armU" + n, "armF" + n], .03) for n in "LR"}, **{q + n: q + n for q in ("claw", "pinch") for n in "LR"}}
parts = [Skin("crab", s, paint, hold, 2700, focus=((0, -.62, .58), .3, .5), ease_w=1, even=8), Skin("barrel", b, old, "barrel", 6000, ease_w=0, even=2), Skin("legs", L, paint, hold, 2700, pieces=6, ease_w=1, even=6), Skin("arms", A, paint, hold, 3000, pieces=2, ease_w=1, even=6), Skin("fingers", J, paint, hold, 1000, pieces=2, ease_w=0, even=6)]
side = ((1, "L"), (-1, "R")); stalked(parts, EYE, R, WAY, ("ffc83a", "d9780f"), (31, 47), BODY * .5 + LIGHT * .5)
for i, n in side: parts.append(horn("feeler" + n, [(i * .055, -.60, .395, .017), (i * .13, -.76, .47, .012), (i * .25, -.86, .60, .010), (i * .37, -.87, .72, .004)], [BODY, PEACH, rgb("ff8a5c")], "feeler" + n, 5))
def strand(name, line, w, bones, colors):
    """A ribbon of seaweed through (angle, height, lift) on the barrel: wavy edges, two sides."""
    r = spline([put(TILT, ((girth(z) + u) * math.cos(math.radians(a)), (girth(z) + u) * math.sin(math.radians(a)), z)) for a, z, u in line], 5); mid = put(TILT, (0, 0, .45)); P, C, n = [], [], len(r)
    for i, p in enumerate(r):
        d = unit(r[min(i + 1, n - 1)] - r[max(i - 1, 0)]); o = p - mid; o = unit(o - d * (o @ d)); u = np.cross(o, d); t = i / (n - 1); h = w * (.72 + .28 * math.cos(i * math.tau / 5)) * min(1, 3.5 * (1 - t) + .10) * min(1, 6 * t + .3)
        for q, lift, k in ((-h, .012 * math.sin(i * 1.9), .8), (0, .012, 1.25), (h, -.012 * math.sin(i * 1.9), .8)): P.append(p + u * q + o * lift); C.append((colors[0] + (colors[1] - colors[0]) * t) * k)
    F = [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n - 1) for j in (0, 1)]; k = len(P); q = P[0], P[1], P[3]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ (P[1] - mid) < 0: F = [f[::-1] for f in F]
    parts.append(Hard(name, P + [p - unit(p - mid) * .006 for p in P], F + [tuple(j + k for j in f[::-1]) for f in F], np.clip(C + C, 0, 1), bones))
HANG = put(TILT, ((girth(.72) + .03) * math.cos(math.radians(-30)), (girth(.72) + .03) * math.sin(math.radians(-30)), .72))
loose = lambda P: (lambda w: {"weed": w, "barrel": 1 - w})(ease(HANG[2] + .02, HANG[2] - .22, P[:, 2]))
strand("weed1", [(120, .90, .015), (75, .93, .03), (20, .90, .035), (-12, .80, .035), (-28, .62, .045), (-34, .42, .06), (-32, .20, .085)], .050, loose, (WEED, SPROUT)); strand("weed2", [(60, .93, .02), (30, .88, .04), (12, .74, .05), (4, .58, .07), (4, .46, .10)], .036, loose, (WEED * .8, SPROUT * .8)); strand("weed3", [(100, .91, .022), (140, .86, .035), (156, .72, .05), (160, .56, .075)], .038, "barrel", (WEED, SPROUT))
TOP = put(TILT, (0, 0, LONG)); MID = put(TILT, (0, 0, .45)); AXIS = unit(TOP - TILT[:3, 3])
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, -.12, .32), (0, .1, .32), "root"), "barrel": (tuple(TILT[:3, 3]), tuple(TOP), "hips"), "weed": (tuple(HANG), tuple(HANG - [0, 0, .3]), "barrel"), "chest": ((0, -.20, .32), (0, -.55, .34), "hips"),
           **{"stalk" + n: ((i * .088, -.52, .44), (i * .113, -.65, .63), "chest") for i, n in side}, **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .05), "stalk" + n) for i, n in side}, **{"feeler" + n: ((i * .055, -.60, .395), (i * .25, -.86, .60), "chest") for i, n in side},
           **{q: v for (i, n), M in zip(side, (SMALL, BIG)) for a, e, w in [ARM[n]] for q, v in (("armU" + n, (a, e, "chest")), ("armF" + n, (e, w, "armU" + n)), ("claw" + n, (w, put(M, (0, -.25, 0)), "armF" + n)), ("pinch" + n, (put(M, HINGE), put(M, (0, -.5, .1)), "claw" + n)))}},
          {"%d%s" % (k, n): ("chest", *[(i * q[k][0], *q[k][1:]) for q in (HIP, KNEE, TIP)]) for k in TIP for i, n in side}, bend={"%d%s" % (k, n): (i * .3, 0, 1) for k in TIP for i, n in side},
          springs=(("weed", {"hips": 1, "barrel": 1, "move hips": .6}, 9, .2, 1.2, 26), ("feelerL", {"chest": 1, "hips": 1}, 15, .22, .9, 24), ("feelerR", {"chest": 1, "hips": 1}, 13, .22, .9, 24), ("stalkL", {"chest": .7}, 17, .25, .7, 16), ("stalkR", {"chest": .7}, 15, .25, .7, 16)))
def hide(f): return {"move chest": tuple(AXIS * .26 * f)}                       # back up into the barrel
def arms(big=(0, 0, 0), bf=(0, 0, 0), bc=(0, 0, 0), snap=0, small=(0, 0, 0), sf=(0, 0, 0), sc=(0, 0, 0), nip=0):
    """Shoulder, elbow and wrist of the heavy (right) and the small claw; snap and nip open the fingers."""
    return {"armUR": big, "armFR": bf, "clawR": bc, "pinchR": (-snap, 0, 0), "armUL": small, "armFL": sf, "clawL": sc, "pinchL": (-nip, 0, 0)}
def idle(t):
    """Looks left, looks right, then sinks back a little and comes out again."""
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); look = 15 * float(ease(.04, .14, t) - 2 * ease(.32, .44, t) + ease(.58, .66, t)); shy = float(ease(.60, .70, t) - ease(.82, .95, t)); blink = max(0, 1 - abs(t - .38) / .035) + max(0, 1 - abs(t - .70) / .04)
    return {"move hips": (0, 0, -.012 - .010 * q), "hips": (0, .8 * q, 0), "barrel": (1.2 * late + 2 * shy, 1.4 * math.sin(a + .8), 0), **hide(.34 * shy), "chest": (1.5 * q - 3 * shy, 0, look * .45), "stalkL": (4 * late - 8 * shy, 5 * q, look), "stalkR": (4 * late - 8 * shy, 5 * late, look), "feelerL": (7 * math.sin(3 * a), 0, 6 * q), "feelerR": (7 * math.sin(3 * a + 2), 0, -6 * late), "weed": (3 * late, 3 * q, 0),
            **arms((2 * late, 3 * q, 0), (0, 0, 0), (-3 * late, 0, 0), 8 + 5 * late, (3 * late, -3 * q, 0), (0, 0, 0), (-4 * q, 0, 0), 10 + 8 * math.sin(2 * a)), **wink(min(1, blink))}
move = lambda a: {"move hips": (.030 * math.sin(a), 0, -.030 + .024 * math.cos(2 * a)), "hips": (3 + 2 * math.sin(2 * a), 4 * math.sin(a), 5 * math.cos(a)), "barrel": (4 * math.sin(2 * a - .9), 10 * math.sin(a - .6), 0), "chest": (1.5 * math.sin(2 * a), 0, -3 * math.cos(a)), "stalkL": (6 * math.sin(2 * a - 1), -4 * math.sin(a), 0), "stalkR": (6 * math.sin(2 * a - 1.4), -4 * math.sin(a), 0), "feelerL": (10 * math.sin(2 * a - 1), 0, 0), "feelerR": (10 * math.sin(2 * a - 2), 0, 0), "weed": (8 * math.sin(2 * a - 1.8), 5 * math.sin(a - 1.4), 0),
                  **arms((-5 + 4 * math.sin(2 * a), 6 - 4 * math.sin(a), 0), (0, 0, 0), (4 * math.sin(2 * a - 1), 0, 0), 9 + 5 * math.sin(2 * a), (-5 - 4 * math.sin(2 * a), -7 - 4 * math.sin(a), 0), (0, 0, 0), (0, 0, 0), 12 - 8 * math.sin(2 * a))}
STEP, FRAMES, PLANTED = .46, 12, .44; print("STRIDE %.2f m/s" % (STEP / (PLANTED * FRAMES / FPS)))
def walk(t):
    """A hurried trot: long steps, each foot on the ground for less than half of the cycle; the middle legs reach further out, past their neighbours."""
    p = move(t * math.tau)
    for n in TIP:
        for i, s_ in side:
            u = (t + .5 * ((n + (s_ == "R")) % 2) + .04 * (n - 1)) % 1; w = (u - PLANTED) / (1 - PLANTED); out = i * (.05 if n == 2 else -.02)
            p["%d%s" % (n, s_)] = (out, STEP * (u / PLANTED - .5), 0) if u < PLANTED else (out, STEP * (.5 - w * w * (3 - 2 * w)), .12 * math.sin(math.pi * w))
    return p
STERN = wink(.24)
REAR = {"move hips": (0, .13, .02), "hips": (-9, -5, -8), "barrel": (-4, 0, 0), "chest": (-11, 0, -6), **arms((-46, 18, 0), (-40, 0, 0), (-20, 0, 0), 30, (0, -14, -10), (0, 0, 0), (0, 0, 0), 16), **STERN}
BLOW = {"move hips": (0, -.24, -.05), "hips": (9, 4, 9), "barrel": (10, 0, 0), "chest": (4, 0, 5), **arms((-8, -6, 12), (6, 0, 6), (14, 0, 0), -3, (8, -16, -20), (0, 0, 0), (0, 0, 0), 4), **STERN, **feet({1: (0, -.17, 0), 2: (0, -.12, 0), 3: (0, -.05, 0)})}
LIMP = {k: (x - TIP[k][0], y - TIP[k][1], z) for k, x, y, z in ((1, .32, -.82, .12), (2, .47, -.76, .20), (3, .52, -.56, .34))}; part = lambda f, z=0: feet({k: (v[0] * f, v[1] * f, v[2] * f + z) for k, v in LIMP.items()})
def sag(f): return {n: (x - .30 * f * (n[1] == "L"), y, z - .04 * f * (n[1] == "L")) for n, (x, y, z) in part(f).items()}      # the barrel comes to rest on its right side, so the left legs sink across the opening
FALLEN = {"move root": (.50, -.20, .255), "root": (-43, -68, 0), **hide(1.25), "stalkL": (42, 0, 8), "stalkR": (42, 0, -8), "feelerL": (30, 0, 10), "feelerR": (30, 0, -10), "weed": (0, 0, 0), **arms((18, 10, 0), (10, 0, 0), (12, 0, 0), 12, (20, 20, -34), (10, 0, -14), (10, 0, 0), 14), **wink(1), **sag(1)}
clips = {"Idle": (90, idle), "Walk": (FRAMES, walk),
         "Attack": [(0, idle(0)), (5, {"move hips": (0, .06, -.05), "hips": (3, 0, 0), **hide(.15), **arms((6, 0, 0), snap=5), **STERN}), (11, REAR), (14, {**REAR, "hips": (-11, -6, -9), "move hips": (0, .15, .02), **arms((-52, 20, 0), (-44, 0, 0), (-24, 0, 0), 38, (0, -16, -12), (0, 0, 0), (0, 0, 0), 20)}),
                    (16, {**REAR, "move hips": (0, -.08, .03), "hips": (0, 0, 2), "chest": (-3, 0, 0), **arms((-28, 6, 6), (-16, 0, 3), (-6, 0, 0), 36, (4, -16, -16)), **feet({1: (0, -.10, .07), 2: (0, -.06, .03), 3: (0, -.02, 0)})}), (18, BLOW), (21, {**BLOW, "barrel": (13, 0, 0), "move hips": (0, -.24, -.04)}), (28, {"move hips": (0, -.10, 0), "hips": (2, 0, 2), "barrel": (-3, 0, 0), **arms((0, 0, 3), snap=7), **feet({1: (0, -.09, .05), 2: (0, -.06, 0), 3: (0, -.02, .04)})}), (35, idle(0))],
         "Hit": [(0, idle(0)), (3, {"move hips": (0, .09, -.07), "hips": (-5, -5, -5), "barrel": (-7, 4, 0), **hide(1.15), "chest": (-6, 0, 0), "stalkL": (-16, 0, -8), "stalkR": (-16, 0, 8), **arms((-12, 14, 0), (0, 0, 0), (-10, 0, 0), 20, (-14, -16, 0), (0, 0, 0), (-12, 0, 0), 26), **wink(.95)}), (8, {"move hips": (0, .05, -.04), "barrel": (4, -2, 0), **hide(.6), "chest": (0, 0, 0), **wink(.35)}), (15, idle(0))],
         "Death": [(0, idle(0)), (4, {"move hips": (0, .05, .0), "hips": (-5, 0, 0), "barrel": (-5, 0, 0), "chest": (-6, 0, 0), **arms((-26, 12, 0), snap=26, small=(-26, -12, 0), nip=26), **wink(.4)}), (11, {"move root": (0, -.05, -.09), "root": (-16, -6, 0), "move hips": (0, .02, -.04), **hide(.4), **arms((4, 6, 0), snap=16, small=(4, -6, 0), nip=16), **wink(.8), **part(.4)}),
                   (17, {**FALLEN, "move root": (.20, -.16, .04), "root": (-46, -24, 0), **hide(1.), **sag(.8)}), (23, {**FALLEN, "move root": (.55, -.20, .27), "root": (-43, -80, 0)}), (27, {**FALLEN, "move root": (.47, -.20, .185), "root": (-43, -62, 0)}), (31, FALLEN), (38, FALLEN)]}
finish("Hermit", parts, rig, clips, OUT, {"Skin": {"rough": .55}, "Eye": {"rough": .25, "relief": False, "glow": ((1, .5, .5), .2)}})
