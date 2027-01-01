"""Greedy Pelican: a fat pear of a bird with a huge bill, a stuffed throat pouch and somebody's fish still sticking out of it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT = start()[0]
CREAM, SHADE, WARM, SLATE, MIST, BILL, TIP, POUCH, FOLD, FOOT, SKIN, GUM = map(rgb, ("fbf3e2", "cfc3bd", "ffe2b4", "3f5f8a", "8fb0cf", "ff9420", "e5482c", "ffbf4a", "f07a35", "f58a26", "ffd08a", "8e2a35"))
BOX = (0, -1.04, -.02), (.62, .72, 1.60)
s = Sculpt(*BOX, .006)
s.add(ball((0, .05, .555), (.415, .43, .35)), "body"); s.add(ball((0, -.09, .73), (.31, .29, .25)), "body", .10); s.add(ball((0, .30, .60), (.24, .21, .18)), "body", .10)
s.add(tube([(0, -.06, .86, .19), (0, -.01, 1.0, .145), (0, -.02, 1.12, .135)]), "neck", .08)
s.add(ball((0, -.09, 1.215), (.205, .205, .185)), "head", .06); s.add(ball((.105, -.17, 1.15), (.09, .10, .08)), "head", .05)
s.add(loft([(.20, 1.265, 1.125, .125), (.34, 1.225, 1.105, .125), (.52, 1.165, 1.082, .115), (.70, 1.118, 1.045, .128), (.84, 1.082, 1.005, .118), (.93, 1.05, .985, .07)], (.08, .07), 2.6), "bill", .02)
s.add(tube([(0, -.24, 1.255, .035), (0, -.50, 1.165, .030), (0, -.75, 1.105, .028), (0, -.90, 1.065, .026)]), "bill", .03)                           # ridge along the bill
s.add(tube([(0, -.88, 1.055, .042, .055), (0, -.945, 1.015, .038, .048), (0, -.962, .955, .022, .028), (0, -.945, .92, .008)]), "nail", .02)
for x, y, r in ((.026, -.36, .010),): s.cut(ball((x + .03, y, 1.222), (r, .035, r)), .008)
for i, (x, tx, ty, tz, r) in enumerate(((0, 0, .17, 1.50, .046), (.045, .11, .13, 1.475, .040), (.03, .055, .25, 1.40, .040))):                        # tousled crest
    s.add(tube([(x, -.07 + .05 * i, 1.36 - .02 * i, r), (x + (tx - x) * .35, ty * .35 - .02, (1.36 + tz) / 2 + .055, r * .95), (x + (tx - x) * .8, ty * .8, tz + .02, r * .7), (tx, ty, tz - .02, .008)]), "crest", .012)
for i, (x, yaw, L) in enumerate(((.17, 38, .17), (.095, 20, .20), (0, 0, .22))): a = math.radians(yaw); s.add(ball((x, .46 + .04 * i, .695 + .014 * i), (.066, L, .026), (30, 0, -yaw)), "tail", .010)
s.add(ball((.155, .035, .335), (.115, .125, .12)), "thigh", .04)
s.add(tube([(.155, .06, .27, .046), (.155, .10, .215, .038), (.155, .06, .12, .032), (.155, .03, .055, .036)]), "shank", .015)
s.add(ball((.155, -.105, .020), (.120, .150, .021), p=2.3), "foot", .012)
for tx, ty in ((.045, -.215), (.158, -.262), (.262, -.205)): s.add(tube([(.155, .03, .040, .036), ((.155 + tx) / 2, ty * .45, .036, .029), (tx, ty, .026, .026)]), "foot", .012)
s.add(tube([(.155, .03, .035, .028), (.155, .085, .022, .018)]), "foot", .012)
for x in (.100, .212): s.cut(ball((x, -.285, .02), (.036, .045, .05)), .010)
EYE, LOOK, R = (.122, -.205, 1.288), (.50, -.86, .10), .084; socket(s, EYE, R, LOOK, "lid", 1.05, .86, -4, 1.17)
def region(p, n, tag):
    side = np.sign(p[0]); f, z, x = -p[1], p[2], abs(p[0])
    if tag == "thigh": return (.10, .036, .022, (.1 * side, .3, -1), .062) if z > .27 and z < .36 else None
    if tag == "neck" and z < .95 or tag == "body" and z > .82: return .17, .052, .030, (.4 * side, .1 - .5 * (f > 0), -1), .088      # ruff
    if tag == "body" and z < .82: return (.17, .054, .016, (.12 * side, .45, -.9), .115) if x < .33 or z < .5 or f < -.2 else None
s.fur(region, 5, .006)

# ---------- the lower bill with the pouch: a mesh of its own, hollow ----------
j = Sculpt((0, -1.0, .58), (.36, -.06, 1.24), .006)
j.add(ball((0, -.50, .905), (.215, .285, .185), (8, 0, 0)), "pouch"); j.add(ball((0, -.29, .97), (.135, .17, .15)), "pouch", .08); j.add(ball((.15, -.60, .855), (.10, .12, .10)), "pouch", .035); j.add(ball((.165, -.38, .885), (.08, .09, .10)), "pouch", .035)
j.add(ball((.04, -.47, .755), (.11, .12, .08)), "pouch", .04)
j.cut(ball((0, -.55, 1.055), (.105, .29, .085), (10, 0, 0)), .012, "inside")
j.add(tube([(.125, -.19, 1.150, .030), (.133, -.30, 1.098, .031), (.127, -.50, 1.063, .029), (.137, -.70, 1.024, .029), (.105, -.85, .985, .029), (0, -.905, .962, .031)]), "rail", .012)
def paint(k):
    Q = k.at(.25); x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]; P = k.P; x1, y1, z1 = np.abs(P[:, 0]), P[:, 1], P[:, 2]; T = k.tag; n = len(x); is_ = lambda t: (T == t)
    c = mix(flat(CREAM, n), SHADE, .75 * ease(.55, .22, z)); c = mix(c, WARM, .55 * ease(-.12, -.30, y) * ease(.95, .75, z) * is_("body")); c = mix(c, WARM, .45 * is_("neck") * ease(1.02, .9, z))
    c = c * k.lockshade(.84, 1.10, .97)
    c = mix(c, SLATE, is_("crest") * ease(.02, .12, y1) * .95); c = mix(c, MIST, is_("tail") * ease(.42, .50, y1)); c = mix(c, SLATE, is_("tail") * ease(.52, .60, y1))
    q = np.c_[x1, y1, z1]; d = np.linalg.norm(q - EYE, axis=1); face = is_("head") | is_("lid") | is_("neck")
    c = mix(c, SKIN, face * .95 * ease(R * 1.62, R * 1.42, np.linalg.norm((q - EYE) * [1, 1, 1.05], axis=1))); c = mix(c, SKIN, face * ease(-.215, -.235, y1) * ease(1.30, 1.27, z1))
    b = is_("bill"); g = mix(flat(BILL, n), POUCH, .6 * ease(.75, 1., k.N[:, 2]) * ease(.05, .02, x1)); g = mix(g, TIP, .75 * ease(-.70, -.92, y1)); g = mix(g, POUCH, .6 * ease(-.30, -.22, y1)); g = mix(g, GUM, .8 * ease(-.5, -.8, k.N[:, 2])); c = np.where(b[:, None], g, c)
    c = np.where(is_("nail")[:, None], TIP, c); leg = is_("shank") | is_("foot"); w = mix(flat(FOOT, n), TIP, .45 * ease(-.10, -.25, y1) * is_("foot")); w = mix(w, POUCH, .55 * is_("foot") * ease(.030, .022, z1) * ease(.4, .9, k.N[:, 2])); c = np.where(leg[:, None], w, c)
    c = mix(c, GUM * .5, .85 * ease(R * 1.22, R * 1.08, d)); return c * (1 - .15 * ease(.2, .95, -k.N[:, 2]))[:, None]
def paint_jaw(k):
    x, y, z = np.abs(k.P[:, 0]), k.P[:, 1], k.P[:, 2]; T = k.tag; n = len(x); c = mix(flat(POUCH, n), FOLD, .75 * ease(.92, 1.04, z)); c = mix(c, FOLD, .55 * ease(.80, .73, z))
    line = np.abs(np.sin(y * 38 + 5 * (z - .9) + 1.2 * np.sin(z * 16))); c = mix(c, FOLD, .55 * ease(.22, .04, line) * ease(.78, .86, z)); c = mix(c, rgb("ffe08a"), .5 * ease(.10, .03, np.hypot(x - .16, z - .89) + .4 * np.abs(y + .55)))
    c = np.where((T == "inside")[:, None], GUM, c); r = mix(flat(BILL, n), TIP, .8 * ease(-.70, -.92, y)); return np.where((T == "rail")[:, None], r, c) * (1 - .15 * ease(.2, .95, -k.N[:, 2]))[:, None]
SPINE = ["hips", "neck", "neck2", "head"]
W = {"body": (SPINE, .07), "neck": (SPINE, .07), "head": "head", "lid": "head", "bill": "head", "nail": "head", "crest": "crest", "tail": "tail", "thigh": lambda P: (lambda t: {"upperK*": t, "hips": 1 - t})(ease(.42, .30, P[:, 2])), "shank": (["upperK*", "lowerK*", "pawK*"], .03), "foot": lambda P: (lambda t: {"toeK*": t, "pawK*": 1 - t})(ease(-.08, -.14, P[:, 1]))}
def sack(P): t = ease(1.03, .90, P[:, 2] + .12 * (P[:, 1] + .5)); h = ease(-.30, -.20, P[:, 1]); return {"pouch": t * (1 - .5 * h), "jaw": (1 - t) * (1 - h) + 0 * h, "head": h * (1 - .5 * t)}
parts = [Skin("body", s, paint, W, 5600, focus=((0, -.30, 1.22), .5, .5), ease_w=6), Skin("jaw", j, paint_jaw, {"rail": "jaw", "*": sack}, 1500, focus=((0, -.5, .95), .5, .3), ease_w=4)]; axes = {}

# ---------- folded wings: three rows of broad feathers ----------
w = Sculpt((0, -.32, .20), (.60, .76, 1.04), .006)
def feather(a, b, wide, thick, bow=.03):
    a, b = np.array(a), np.array(b); return tube([(*(a + (b - a) * t + [bow * math.sin(math.pi * t), 0, .5 * bow * math.sin(math.pi * t)]), wide * q, thick * q ** .5) for t, q in ((0, .7), (.3, 1.), (.65, 1.), (.88, .72), (1, .30))], 4)
for i in range(4): w.add(feather((.375, .06, .73 - .05 * i), (.265 + .035 * i, .62 - .055 * i, .665 - .085 * i), .058, .024), "long", .006)
for i in range(4): w.add(feather((.382, -.04, .76 - .05 * i), (.393 + .018 * i, .405 - .065 * i, .665 - .085 * i), .060, .028), "mid", .006)
for i in range(4): w.add(feather((.358, -.13, .81 - .045 * i), (.430 + .005 * i, .185 - .055 * i, .715 - .080 * i), .058, .032), "small", .008)
w.add(ball((.312, -.12, .80), (.080, .125, .11), (0, 20, 0)), "small", .03)
w.fur(lambda p, n, tag: (.13, .046, .022, (.1, .8, -.6), .082) if tag == 'small' and n[0] > .1 and p[1] < .06 else None, 4, .005)
def paint_wing(k):
    y, z, T = k.P[:, 1], k.P[:, 2], k.tag; n = len(y); c = mix(flat(CREAM, n), SHADE, .5 * ease(.62, .48, z)); c = np.where((T == "mid")[:, None], mix(flat(MIST, n), SLATE, .55 * ease(.12, .36, y + .5 * (.65 - z))), c)
    c = np.where((T == "long")[:, None], mix(flat(SLATE, n), SLATE * .62, ease(.35, .6, y)), c); q = k.P
    for _ in range(16): q = q + .8 * (k.near(q) - q)
    rise = np.einsum("ij,ij->i", k.P - q, k.N); return np.clip(c * (1 + .30 * ease(.0, .004, rise) - .38 * ease(-.0005, -.006, rise))[:, None], 0, 1)
parts.append(Skin("wings", w, paint_wing, (["wing*", "tip*"], .08), 2300, pieces=2, ease_w=2))

# ---------- the stolen fish ----------
f = Sculpt((-.02, -.80, .92), (.52, -.34, 1.50), .005, sym=False); A, D = np.array([.03, -.50, 1.03]), unit((.72, -.18, .62)); at = lambda t, u=0, o=0: A + D * t + u * unit((-.62, 0, .72)) + o * np.array([0, 1, 0])
f.add(tube([(*at(0), .075), (*at(.10), .070), (*at(.20), .048), (*at(.27), .026), (*at(.31), .024)]), "fish")
for u in (1, -1): f.add(tube([(*at(.29), .024), (*at(.36, .05 * u), .034), (*at(.42, .10 * u), .026), (*at(.455, .135 * u), .008)]), "fin", .015)
def flat_fin(k):
    m = k.tag == "fin"; k.P[:, 1] = np.where(m, at(.3)[1] + (k.P[:, 1] - at(.3)[1]) * .75, k.P[:, 1]); t = (k.P - A) @ D; up = (k.P - A) @ unit((-.62, 0, .72)); n = len(t)
    c = mix(flat(rgb("e8f4f4"), n), rgb("3fb6c9"), ease(-.015, .02, up)); c = mix(c, rgb("1f7f9f"), .7 * ease(.02, .045, up)); g = mix(flat(rgb("2fa0b8"), n), rgb("ff7a6b"), ease(.36, .43, t)); return np.where(m[:, None], g, c)
parts.append(Skin("fish", f, flat_fin, "fish", 420, ease_w=0, even=4))
LID = mix(SKIN, BILL, .55)
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "head", ("ffd84a", "e88a12"), (36, 62), glint=(.36, .10), white="fff8ea")); parts[-1].uv = 3.4; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, LID, "lid." + n, 20, tilt=7); parts.append(q)
side = ((1, "L"), (-1, "R"))
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .08, .46), (0, .0, .75), "root"), "neck": ((0, -.05, .88), (0, -.02, 1.0), "hips"), "neck2": ((0, -.02, 1.02), (0, -.04, 1.12), "neck"), "head": ((0, -.05, 1.14), (0, -.09, 1.38), "neck2"), "jaw": ((0, -.20, 1.12), (0, -.88, .97), "head"), "pouch": ((0, -.42, 1.03), (0, -.48, .78), "jaw"), "fish": ((.05, -.50, 1.05), (.28, -.56, 1.25), "jaw"),
           "crest": ((0, .0, 1.37), (0, .14, 1.5), "head"), "tail": ((0, .36, .64), (0, .66, .80), "hips"), **{b + n: ((i * p[0], *p[1:]), (i * q[0], *q[1:]), up) for i, n in side for b, p, q, up in (("lid.", EYE, (EYE[0], EYE[1], EYE[2] + .06), "head"),)},
           **{"wing" + n: ((i * .32, -.14, .82), (i * .40, .14, .66), "hips") for i, n in side}, **{"tip" + n: ((i * .40, .14, .66), (i * .31, .56, .56), "wing" + n) for i, n in side}},
          {"K" + n: ("hips", (i * .15, .0, .43), (i * .155, .115, .235), (i * .155, .035, .065), (i * .155, -.06, 0)) for i, n in side},
          springs=(("crest", {"hips": 1, "neck": 1, "neck2": 1, "head": 1}, 16, .22, .6, 26), ("pouch", {"hips": 1, "neck": 1, "neck2": 1, "head": 1, "move hips": .6}, 11, .22, .5, 20), ("fish", {"head": 1, "neck": 1}, 20, .2, .4, 20), ("tail", {"hips": 1, "move hips": .6}, 14, .3, .6, 16)), axes=axes, tips=(.10, .17), bend={"KL": (0, 1, 0), "KR": (0, 1, 0)})
SHUT = {"lid.L": (.62,), "lid.R": (.62,)}; WIDE = {}
def flap(up, spread, tip=0, r=None): u, q, t = r or (up, spread, tip); return {"wingL": (0, -up, -spread), "wingR": (0, u, q), "tipL": (0, -tip * .4, -tip), "tipR": (0, t * .4, t)}
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = .62 * max(0, 1 - abs(t - .28) / .045); wag = max(0, math.sin((t - .5) * math.tau * 5)) * (.5 < t < .7); gulp = math.exp(-((t - .84) / .045) ** 2)
    return {"move hips": (0, 0, -.010 - .008 * q), "hips": (1.2 * q, 0, 0), "size hips": (1 + .010 * q, 1 + .008 * q, 1), "neck": (-2 * q - 6 * gulp, 0, 3 * math.sin(a + .5)), "head": (2 * late - 4 * gulp, 0, 9 * math.sin(a + .6)), "jaw": (1.5 + 1.5 * late + 5 * gulp, 0, 0), "pouch": (4 * late, 3 * math.sin(a - .6), 0), "size pouch": (1 + .02 * late + .08 * gulp, 1, 1 + .02 * late - .06 * gulp),
            "fish": (10 * wag, 0, 16 * wag * math.sin(t * 60)), "crest": (3 * late, 0, 4 * q), "tail": (3 * late, 0, 12 * wag), **flap(2 + 1.5 * late, 1 + q), "lid.L": (blink,), "lid.R": (blink,)}
STRIDE, N, PLANT = .51, 12, .42; print("STRIDE %.2f m/s" % (STRIDE / (PLANT * N / FPS)))
def walk(t):
    """A hurried run-waddle: both feet leave the ground for a moment, wings half out for balance."""
    a = t * math.tau; roll = math.sin(a - .1); late = math.sin(a - 1.1); hop = math.sin(2 * a - .5)
    p = {"move hips": (.040 * roll, 0, -.050 - .022 * hop), "hips": (13 + 2.5 * math.sin(2 * a), 9 * roll, 9 * math.cos(a)), "neck": (2 + 5 * math.sin(2 * a - .5), -5 * roll, -5 * math.cos(a)), "head": (-12 - 5 * math.sin(2 * a - 1), -4 * roll, -4 * math.cos(a)), "jaw": (5 + 4 * math.sin(2 * a - 1), 0, 0), "pouch": (10 * math.sin(2 * a - 1.4), 20 * late, 6 * late),
         "fish": (0, 8 * late, 12 * math.sin(2 * a - 1)), "crest": (-10 + 9 * math.sin(2 * a - 1.4), 7 * late, 0), "tail": (6 + 4 * math.sin(2 * a), 0, -13 * roll), **flap(44 + 13 * math.sin(2 * a - .8) + 9 * roll, 42, 14, (44 + 13 * math.sin(2 * a - .8) - 9 * roll, 42, 14))}
    for n, ph in (("KL", 0), ("KR", .5)):
        u = (t + ph) % 1; i = 1 if n == "KL" else -1
        if u < PLANT: w = u / PLANT; p[n] = (-i * .03, STRIDE * (w - .5), 0, 40 * max(0, w - .5) / .5)
        else: w = (u - PLANT) / (1 - PLANT); p[n] = (-i * .03, STRIDE * (.5 - w * w * (3 - 2 * w)), .13 * math.sin(math.pi * w), 40 + 50 * w * (1 - w) - 40 * w)
    return p
REAR = {"move hips": (0, .10, -.02), "hips": (-20, 0, 0), "neck": (-24, 0, 0), "neck2": (-16, 0, 0), "head": (-14, 0, 0), "jaw": (30, 0, 0), "size pouch": (1.05, 1, 1.08), **flap(48, 34, 20), "tail": (10, 0, 0)}
SLAM = {"move hips": (0, -.17, -.07), "hips": (27, 0, 0), "neck": (22, 0, 0), "neck2": (12, 0, 0), "head": (-14, 0, 0), "jaw": (3, 0, 0), "size pouch": (1.14, 1.05, .82), **flap(66, 60, 26), "tail": (-16, 0, 0), "lid.L": (.12,), "lid.R": (.12,), "KL": (.02, -.08, 0, 0), "KR": (-.02, -.08, 0, 0)}
DEAD = {"move root": (0, -.12, .47), "root": (-94, 0, 0), "hips": (0, 0, 0), "crest": (62, 0, 0), "neck": (-25, 0, 0), "neck2": (-18, 0, 6), "head": (8, 0, 38), "jaw": (20, 0, 0), "pouch": (-14, 0, 0), **flap(0, 64, 4, (4, 72, 6)), "tail": (-104, 0, 0), **SHUT, "KL": (.05, -.24, .16, -12), "KR": (-.05, -.18, .20, 8)}
clips = {"Idle": (66, idle), "Walk": (N, walk),
         "Attack": [(0, {}), (5, {"move hips": (0, .03, -.05), "hips": (5, 0, 0), "neck": (8, 0, 0), "head": (2, 0, 0), **flap(12, 8)}), (11, REAR), (14, {**REAR, "hips": (-23, 0, 0), "neck": (-28, 0, 0), "head": (-20, 0, 0)}), (18, SLAM), (20, {**SLAM, "head": (-19, 0, 0), "hips": (24, 0, 0), "size pouch": (.96, 1, 1.08)}), (23, SLAM), (29, {"move hips": (0, -.05, -.02), "hips": (8, 0, 0), "neck": (6, 0, 0), "head": (-10, 0, 0), "jaw": (8, 0, 0), **flap(16, 10), "KL": (0, -.03, .02, 0), "KR": (0, -.03, 0, 0)}), (36, {})],
         "Hit": [(0, {}), (3, {"move hips": (0, .09, .01), "hips": (-12, 0, 6), "neck": (-14, 0, 8), "head": (10, 10, 10), "jaw": (26, 0, 0), **flap(70, 50, 24), **SHUT}), (5, {"move hips": (0, .08, -.03), "hips": (-8, 0, 4), "neck": (-4, 0, 4), "head": (6, 5, 5), "jaw": (12, 0, 0), **flap(22, 30, 6)}), (8, {"move hips": (0, .04, -.03), "neck": (4, 0, 0), "jaw": (8, 0, 0), **flap(56, 38, 18)}), (11, {"move hips": (0, .01, -.01), **flap(12, 8)}), (14, {})],
         "Death": [(0, {}), (4, {"move hips": (0, .06, -.01), "hips": (-12, 0, 0), "neck": (-14, 0, 6), "head": (-8, 8, 0), "jaw": (28, 0, 0), **flap(74, 50, 24), "lid.L": (.2,), "lid.R": (.2,)}), (10, {"move root": (0, .10, .04), "root": (-42, 0, 0), "tail": (-92, 0, 0), "neck": (10, 0, 0), "head": (16, 0, 0), "jaw": (22, 0, 0), **flap(84, 62, 26), "lid.L": (.3,), "lid.R": (.3,), "KL": (.02, -.14, .10, -10), "KR": (-.02, -.10, .14, -10)}),
                   (15, {**DEAD, "root": (-100, 0, 0), "neck": (-18, 0, 0), "head": (-4, 0, 14), **flap(20, 74, 0), "move root": (0, .0, .48), "KL": (.05, -.30, .22, -30), "KR": (-.05, -.26, .26, -20)}), (19, {**DEAD, "root": (-90, 0, 0), "head": (14, 0, 30), **flap(0, 88, 18), "move root": (0, -.10, .53), "KL": (.05, -.16, .12, 10), "KR": (-.05, -.12, .14, 20)}), (24, DEAD), (36, DEAD)]}
finish("Pelican", parts, rig, clips, OUT, {"Skin": {}, "Eye": {"rough": .3, "relief": False}})
