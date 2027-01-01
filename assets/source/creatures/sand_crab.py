"""Sand Crab: a plump round crab with eyes on short stalks, a spotted shell and one claw far too big for it.
The claw, the stalked eyes and the placing of solids are shared with hermit.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insect import *

def frame(at, rot, scale=1.): return np.array(Matrix.Translation(at) @ turn(rot) @ Matrix.Scale(scale, 4))
def put(M, p): return np.asarray(p, float) @ M[:3, :3].T + M[:3, 3]
def back(M, p): return (np.asarray(p, float) - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
def moved(prim, M):
    """A solid built around the origin, turned, scaled and carried to its place."""
    f, lo, hi = prim; I = np.linalg.inv(M); k = np.linalg.norm(M[:3, 0]); box = put(M, [[(lo, hi)[(n >> i) & 1][i] for i in range(3)] for n in range(8)])
    return (lambda X, Y, Z: f(*[(I[i, 0] * X + I[i, 1] * Y + I[i, 2] * Z + I[i, 3]).astype(np.float32) for i in range(3)]) * k), box.min(0), box.max(0)
HINGE = (0, -.235, .06)
def claw(s, jaw, M, n, fat=1.):
    """A crab claw that points along -Y from its wrist and opens upwards. The palm goes into s, the moving finger into jaw."""
    t = lambda *rows: moved(tube([(*r, r[3] * .80 * fat) for r in rows]), M)
    s.add(t((0, .0, 0, .062), (0, -.07, .005, .118), (0, -.17, .008, .152), (0, -.25, -.01, .135), (0, -.31, -.045, .092)), "claw" + n, .015)
    s.add(t((0, -.27, -.055, .088), (0, -.38, -.082, .064), (0, -.47, -.066, .043), (0, -.545, -.012, .010)), "claw" + n, .03)
    jaw.add(t((0, -.215, .055, .072), (0, -.30, .118, .082), (0, -.41, .122, .066), (0, -.50, .078, .043), (0, -.565, .000, .010)), "pinch" + n, .015)
    for y, z, r in ((-.335, -.012, .026), (-.40, -.018, .022), (-.455, -.014, .017)): s.add(moved(ball((0, y, z), r), M), "claw" + n, .012)
    for y, z, r in ((-.36, .052, .024), (-.425, .054, .020)): jaw.add(moved(ball((0, y, z), r), M), "pinch" + n, .012)
def clawpaint(c, k, M, n, base, shine, deep, tip):
    """Dark at the wrist, bright on the back of the palm, pale finger tips and teeth."""
    m = (k.tag == "claw" + n) | (k.tag == "pinch" + n); q = back(M, k.P); x, y, z = q.T; l = mix(flat(base, len(x)), shine, .8 * ease(.02, .14, z) * ease(-.33, -.2, y)); l = mix(l, deep, .65 * ease(-.02, -.14, z) * ease(-.36, -.2, y)); l = mix(l, deep, .75 * ease(-.05, .0, y))
    l = mix(l, tip, ease(-.385, -.41, y + .12 * z)); 
    return np.where(m[:, None], l, c)
def wink(l, r=None): return {"lid.L": (138 * l, 0, 0), "lid.R": (138 * (l if r is None else r), 0, 0)}      # these lids turn further than the kit's, because the eyes are round and wide open
def stalked(parts, EYE, R, WAY, iris, pupil, skin, bone="stalk"):
    """Both eyes with their lids, each on the bone of its stalk."""
    for i, n in ((1, "L"), (-1, "R")):
        m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, WAY * m, bone + n, iris, pupil, white="fff8ea", glint=(.30, .34))); q, _ = lid("lid" + n, EYE * m, R, WAY * m, skin, "lid." + n, 72, 212); parts.append(q)
    for q in parts:
        if q.mat == "Eye": q.uv = 3.2

def main():
    OUT = start()[0]
    SHELL, SHINE, DEEP, SPOT, BELLY, CREAM, LIMB, JOINT, BLUSH, MOUTH, CLAW = map(rgb, ("f2602f", "ff9c56", "bf3420", "b02c1c", "ffd9a6", "fff0d2", "ee6a3a", "b93a24", "ff8a70", "5a1620", "e2452a"))
    HIP = {1: (.33, -.07, .25), 2: (.36, .08, .25), 3: (.32, .22, .25)}; KNEE = {1: (.63, -.15, .37), 2: (.68, .11, .37), 3: (.57, .36, .36)}; TIP = {1: (.79, -.24, 0), 2: (.86, .14, 0), 3: (.69, .54, 0)}
    s = Sculpt((0, -.50, .08), (.60, .50, .84), .0055)
    s.add(ball((0, -.02, .28), (.445, .355, .165), p=2.2), "belly")
    lid_ = ball((0, .01, .325), (.525, .415, .312), p=2.2); s.add((lambda X, Y, Z: np.maximum(lid_[0](X, Y, Z), (.305 + .10 * np.abs(X) ** 2 + .05 * ease(-.2, -.4, Y) - Z)), *lid_[1:]), "shell", .012)      # the shell overhangs the belly
    ring = [(.525 * math.cos(a), .01 + .415 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 13)]
    s.add(tube([(x * .965, .01 + (y - .01) * .965, .327 + .10 * x * x + .05 * float(ease(-.2, -.4, y)), .026) for x, y in ring], 4), "rim", .03)                                                             # rounded hem
    for a, r in ((-48, .040), (-28, .046), (-8, .040)): a = math.radians(a); x, y = .525 * math.cos(a), .01 + .415 * math.sin(a); s.add(tube([(x * .93, y * .93, .365, r), (x * 1.07, y * 1.07, .385, r * .55), (x * 1.13, y * 1.13, .40, .008)]), "rim", .03)      # blunt points on the edge
    EYE, WAY, R = np.array((.152, -.315, .728)), (.14, -.95, .24), .100
    s.add(tube([(.125, -.215, .55, .078), (.138, -.262, .63, .058), (.150, -.300, .69, .064)]), "stalk", .05); socket(s, EYE, R, WAY, "stalk", 1.0, .97, 0, 1.2)
    SPOTS = [((0, .10, .60), .085), ((.19, .02, .58), .062), ((.17, .24, .52), .055), ((.34, .14, .50), .058), ((.33, -.10, .51), .042), ((0, -.12, .59), .040), ((.07, .33, .46), .042), ((.44, .02, .42), .034), ((.30, .30, .42), .036)]; at = []
    for p, r in SPOTS:
        p = np.array(p, float)
        for _ in range(6): v, n, _t = s.look(p); p = p - n * v
        at.append((p, r)); s.add(ball(p - n * (r * 1.25 - .012), r * 1.25), "shell", .02)                                                                                                      # every spot is a low bump
    smile = lambda X, Y, Z: (lambda mid: np.maximum(np.maximum(Z - mid - .008, mid - .008 - .042 * np.sqrt(np.clip(1 - (X / .085) ** 2, 0, 1)) - Z), np.maximum(X - .125, Y + .325)) * .8)(.232 + 2.4 * X ** 2)
    s.cut(shape(smile, (0, -.42, .16), (.14, -.30, .30)), .006, "mouth")
    L = Sculpt((0, -.50, -.02), (.98, .70, .46), .005)
    def segs(n): h, k, t = (np.array(q[n], float) for q in (HIP, KNEE, TIP)); return h, k, t, (lambda a, b, w, u=0: tuple(a + (b - a) * w + [0, 0, u]))
    for n in TIP:
        h, k, t, on = segs(n); tag = "leg%d" % n
        L.add(tube([(*h, .060), (*on(h, k, .45, .012), .074), (*on(h, k, .88), .056)]), tag, .01); L.add(ball(k, .056), tag, .010)
        L.add(tube([(*on(k, t, .06), .046), (*on(k, t, .28, .012), .056), (*on(k, t, .52, .008), .046)]), tag, .010); L.add(tube([(*on(k, t, .54, .006), .040), (*on(k, t, .72, .004), .034), (*on(k, t, .99), .008)]), tag, .004)
    BIG, SMALL = frame((.60, -.43, .36), (-24, 14, -24), 1.2), frame((-.56, -.42, .32), (-20, -14, 26), .62)
    lo, hi = (-.86, -1.10, .04), (.92, -.10, .92); A = Sculpt(lo, hi, .0062, sym=False); J = Sculpt(lo, hi, .0062, sym=False); ARM = {}
    for i, n, M, r in ((1, "L", BIG, 1.), (-1, "R", SMALL, .74)):
        w = M[:3, 3]; a, b = np.array((i * .34, -.20, .29)), np.array((i * (.61 if i > 0 else .57), -.25, .33)); ARM[n] = a, b, w
        A.add(tube([(*a, .062 * r), (*((a + b) / 2 + [0, 0, .01]), .085 * r), (*(a * .15 + b * .85), .068 * r)]), "arm" + n, .01); A.add(ball(b, .080 * r), "arm" + n, .012); A.add(tube([(*(b * .8 + w * .2), .066 * r), (*(b * .45 + w * .55), .086 * r), (*w, .064 * r)]), "arm" + n, .012); claw(A, J, M, n)
    def paint(k):
        P = k.P; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; T = k.tag; n = len(x); up = k.N[:, 2]; q = np.c_[x, y, z]
        c = mix(flat(DEEP, n), SHELL, ease(.31, .42, z)); c = mix(c, SHINE, .8 * ease(.55, 1., up) * ease(.44, .62, z))
        for p, r in at: c = mix(c, SPOT, .92 * (T == "shell") * ease(r * 1.05, r * .86, np.linalg.norm(q - p, axis=1)))
        c = mix(c, SHINE * .5 + CREAM * .5, .85 * ((T == "rim") | (T == "shell")) * np.maximum(ease(.030, .018, np.abs(z - .322 - .10 * x * x - .05 * ease(-.2, -.4, y))), ease(.56, .60, np.hypot(x, y * 1.2)))); b = mix(flat(BELLY, n), CREAM, ease(-.25, -.36, y)); b = mix(b, SHELL * .8, .6 * ease(.22, .13, z)); b = mix(b, BLUSH, .75 * ease(.052, .025, np.hypot(x - .185, (z - .268) * 1.2)) * (y < -.2)); c = np.where((T == "belly")[:, None], b, c)
        st = mix(flat(SHELL, n), SHINE, ease(.60, .77, z)); c = np.where((T == "stalk")[:, None], st, c); c = np.where((T == "mouth")[:, None], MOUTH, c)
        for i in TIP:
            h, kn, t, on = segs(i); u = np.linalg.norm(np.c_[x, y] - kn[:2], axis=1) / np.linalg.norm(t[:2] - kn[:2]); m = T == "leg%d" % i; inner = np.linalg.norm(np.c_[x, y] - h[:2], axis=1) < np.linalg.norm(kn[:2] - h[:2])
            l = mix(flat(LIMB, n), SHINE, .7 * ease(.2, .95, up)); l = mix(l, JOINT, .85 * ease(.20, .10, u)); l = mix(l, JOINT, .85 * ~inner * ease(.05, .02, np.abs(u - .53))); l = mix(l, CREAM, ~inner * ease(.60, .68, u)); c = np.where(m[:, None], l, c)
        for i, tag in ((1, "L"), (-1, "R")):
            a, b_, w = ARM[tag]; m = T == "arm" + tag; l = mix(flat(LIMB, n), SHINE, .7 * ease(.2, .95, up)); l = mix(l, JOINT, .8 * ease(.05, .015, np.abs(np.linalg.norm(P - b_, axis=1) - .075))); c = np.where(m[:, None], l, c)
        for M, tag in ((BIG, "L"), (SMALL, "R")): c = clawpaint(c, k, M, tag, CLAW, SHELL * .6 + SHINE * .4, DEEP * .8, CREAM)
        return c * (1 - .15 * ease(.2, .95, -up))[:, None]
    stem = lambda P: (lambda w: {"stalk*": w, "hips": 1 - w})(ease(.56, .63, P[:, 2]))
    hold = {**{q: "hips" for q in ("shell", "belly", "rim", "mouth")}, "stalk": stem, **{"leg%d" % n: (["upper%d*" % n, "lower%d*" % n], .012) for n in TIP}, **{"arm" + n: (["armU" + n, "armF" + n], .03) for n in "LR"}, **{b + n: b + n for b in ("claw", "pinch") for n in "LR"}}
    parts = [Skin("body", s, paint, hold, 4600, focus=((0, -.33, .62), .35, .5), ease_w=1, even=8), Skin("legs", L, paint, hold, 2700, pieces=6, ease_w=1, even=6), Skin("arms", A, paint, hold, 3000, pieces=2, ease_w=1, even=6), Skin("fingers", J, paint, hold, 1000, pieces=2, ease_w=0, even=6)]
    stalked(parts, EYE, R, WAY, ("3fc4b8", "0f6f7c"), (31, 47), SHELL * .5 + SHINE * .5); side = ((1, "L"), (-1, "R"))
    rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, 0, .32), (0, -.3, .32), "root"), **{"stalk" + n: ((i * .13, -.235, .58), (i * .15, -.315, .73), "hips") for i, n in side}, **{"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .05), "stalk" + n) for i, n in side},
               **{b: v for (i, n), M in zip(side, (BIG, SMALL)) for a, e, w in [ARM[n]] for b, v in (("armU" + n, (a, e, "hips")), ("armF" + n, (e, w, "armU" + n)), ("claw" + n, (w, put(M, (0, -.25, 0)), "armF" + n)), ("pinch" + n, (put(M, HINGE), put(M, (0, -.5, .1)), "claw" + n)))}},
              {"%d%s" % (k, n): ("hips", *[(i * q[k][0], *q[k][1:]) for q in (HIP, KNEE, TIP)]) for k in TIP for i, n in side}, springs=(("stalkL", {"hips": 1, "move hips": .5}, 17, .22, .9, 20), ("stalkR", {"hips": 1, "move hips": .5}, 14, .22, .9, 20)), bend={"%d%s" % (k, n): (i * .3, 0, 1) for k in TIP for i, n in side})
    def arms(big=(0, 0, 0), bf=(0, 0, 0), bc=(0, 0, 0), snap=0, small=(0, 0, 0), sf=(0, 0, 0), sc=(0, 0, 0), nip=0):
        """Shoulder, elbow and wrist of the big (left) and the small claw; snap and nip open the fingers."""
        return {"armUL": big, "armFL": bf, "clawL": bc, "pinchL": (-snap, 0, 0), "armUR": small, "armFR": sf, "clawR": sc, "pinchR": (-nip, 0, 0)}
    def idle(t):
        a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .42) / .04); nip = lambda c: max(0, 1 - abs(t - c) / .05); n1 = nip(.62) + nip(.76)
        return {"move hips": (0, 0, -.014 - .012 * q), "hips": (1.5 * q, 1.5 * math.sin(a + 1), 2 * math.sin(a + .5)), "size hips": (1 + .012 * q, 1, 1 - .012 * q), "stalkL": (3 * late, 5 * math.sin(a + 1), 0), "stalkR": (4 * late, 5 * math.sin(a + .4), 0),
                **arms((2 * late, -3 - 3 * q, 0), (0, 0, 2 * q), (-3 * late, 0, 0), 9 + 6 * late, (3 * late, 5 + 5 * late, 0), (0, 0, 0), (-10 * n1, 0, 0), 6 + 24 * n1), **wink(blink)}
    move = lambda a: {"move hips": (.030 * math.sin(a), 0, -.010 + .020 * math.cos(2 * a)), "hips": (2 * math.sin(2 * a), 6 * math.sin(a), 7 * math.cos(a)), "stalkL": (7 * math.sin(2 * a - 1), -7 * math.sin(a - .7), 0), "stalkR": (7 * math.sin(2 * a - 1.4), -7 * math.sin(a - .7), 0),
                      **arms((-4 + 4 * math.sin(2 * a), -8 + 5 * math.sin(a), 0), (0, 0, 0), (5 * math.sin(2 * a - 1), 0, 0), 14 + 8 * math.sin(2 * a), (-6 - 5 * math.sin(2 * a), 12 + 6 * math.sin(a), 0), (0, 0, 0), (0, 0, 0), 16 - 14 * math.sin(2 * a))}
    STERN = wink(.24)
    REAR = {"move hips": (0, .10, .05), "hips": (-20, 10, 8), **arms((-52, -22, 0), (-38, 0, 0), (-22, 0, 0), 34, (0, 18, 14), (0, 0, 0), (0, 0, 0), 20), **STERN, **feet({1: (0, -.02, .02)})}
    BLOW = {"move hips": (0, -.22, -.055), "hips": (15, -5, -12), **arms((-6, 6, -14), (4, 0, -8), (20, 0, 0), -3, (8, 22, 22), (0, 0, 0), (0, 0, 0), 4), **STERN, **feet({1: (0, -.17, 0), 2: (0, -.11, 0), 3: (0, -.05, 0)})}
    CURL = {k: (x - TIP[k][0], y - TIP[k][1], z) for k, x, y, z in ((1, .46, -.16, -.06), (2, .52, .09, -.09), (3, .43, .31, -.06))}; part = lambda f, z=0: feet({k: (v[0] * f, v[1] * f, v[2] * f + z) for k, v in CURL.items()})
    down = {"move root": (0, .02, .65), "root": (6, 172, 0), "stalkL": (78, 0, 10), "stalkR": (78, 0, -10), **wink(1), **arms((16, 14, 10), (0, 0, 8), (10, 0, -10), 16, (10, -14, -8), (0, 0, 0), (12, 0, 10), 20), **part(1)}
    clips = {"Idle": (60, idle), "Walk": gait(3, 8, .30, .10, move),
             "Attack": [(0, idle(0)), (5, {"move hips": (0, .05, -.06), "hips": (6, 0, 0), **arms((8, 0, 0), snap=6), **STERN}), (11, REAR), (14, {**REAR, "hips": (-23, 11, 9), "move hips": (0, .12, .055), **arms((-58, -24, 0), (-42, 0, 0), (-26, 0, 0), 42, (0, 20, 16), (0, 0, 0), (0, 0, 0), 24)}),
                        (16, {**REAR, "move hips": (0, -.08, .03), "hips": (2, 2, -4), **arms((-26, -8, -6), (-14, 0, -4), (-8, 0, 0), 40, (4, 20, 18)), **feet({1: (0, -.09, .06), 2: (0, -.05, .03), 3: (0, -.02, 0)})}), (18, BLOW), (21, {**BLOW, "hips": (12, -4, -11), "move hips": (0, -.22, -.04)}), (28, {"move hips": (0, -.10, 0), "hips": (3, 0, -3), **arms((0, 0, -4), snap=8), **feet({1: (0, -.09, .05), 2: (0, -.05, 0), 3: (0, -.02, .04)})}), (34, idle(0))],
             "Hit": [(0, idle(0)), (3, {"move hips": (0, .11, -.09), "hips": (-13, 7, 9), "size hips": (1.05, 1, .92), **arms((-12, -14, 0), (0, 0, 0), (-14, 0, 0), 26, (-14, 16, 0), (0, 0, 0), (-14, 0, 0), 30), **wink(.95)}), (7, {"move hips": (0, .05, -.03), "hips": (5, -2, 3), **wink(.4)}), (13, idle(0))],
             "Death": [(0, idle(0)), (4, {"move hips": (0, .06, .03), "hips": (-14, 0, 0), **arms((-30, -16, 0), (-10, 0, 0), (0, 0, 0), 34, (-30, 20, 0), nip=34), **wink(.4)}), (10, {"move root": (.10, .02, .62), "root": (0, 82, 0), **part(.3, .05), **arms((-20, -14, 0), snap=30, small=(-20, 16, 0), nip=30), "stalkL": (30, 0, 0), "stalkR": (30, 0, 0), **wink(.7)}),
                       (15, {**down, "move root": (.02, .02, .70), "root": (2, 160, 0), **part(.25)}), (18, {**down, "root": (6, 187, 0), **part(.6)}), (22, {**down, "root": (6, 164, 0), **part(.85)}), (27, down), (36, down)]}
    finish("SandCrab", parts, rig, clips, OUT, {"Skin": {"rough": .42}, "Eye": {"rough": .25, "relief": False, "glow": ((1, .5, .5), .2)}})
if __name__ == "__main__": main()
