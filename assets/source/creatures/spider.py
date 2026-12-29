"""Forest Spider and Cave Spider: a fuzzy jumping spider with two big front eyes and thick front legs."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insect import *
OUT, *kind = start(); CAVE = "cave_spider" in kind
FUR, DARK, LIGHT, MARK, FANG, SKIN = map(rgb, ("b9b6cc", "77748f", "ecebf7", "2f74e6", "3fc4e0", "5d5a75") if CAVE else ("51445f", "2b2434", "cbbdd9", "b04bf0", "27c79a", "2a2233"))
IRIS = ("7dfff0", "0fa3a8") if CAVE else ("f03038", "8c0a1e")
TIP = {1: (.67, -.77), 2: (.83, -.42), 3: (.85, .20), 4: (.66, .72)}; HIP = {1: (.17, -.33), 2: (.2, -.20), 3: (.2, -.06), 4: (.17, .06)}; FAT = {1: 1.28, 2: 1.0, 3: .95, 4: 1.05}
def leg(n):
    (a, b), (c, d) = HIP[n], TIP[n]; at = lambda t, z: (a + (c - a) * t, b + (d - b) * t, z); return at(0, .37), at(.44, .60 if n > 1 else .62), at(1, .0)
s = Sculpt((0, -.95, -.02), (.98, .98, .95), .0055)
s.add(loft([(-.12, .56, .27, .13), (.02, .655, .24, .225), (.2, .70, .24, .262), (.36, .68, .26, .255), (.46, .62, .30, .22)], (.12, .10), 2.5), "head")
s.add(loft([(-.76, .52, .36, .09), (-.62, .66, .27, .21), (-.42, .74, .22, .285), (-.22, .70, .24, .25), (-.08, .56, .31, .13)], (.12, .1), 2.1), "abdomen", .05)
s.add(tube([(0, .72, .42, .05), (.0, .78, .40, .03)]), "abdomen", .04)
for n in TIP:
    h, k, t = map(np.array, leg(n)); q = FAT[n]; at = lambda a, b, w, up=0: tuple(a + (b - a) * w + [0, 0, up])
    s.add(tube([(*h, 0.057 * q), (*at(h, k, .5, .035), 0.072 * q), (*at(h, k, .9, .012), 0.055 * q), (*at(k, t, .05), 0.052 * q), (*at(k, t, .36, .035), 0.055 * q), (*at(k, t, .6, .025), 0.040 * q), (*at(k, t, .85, 0), .034 * q), (t[0], t[1], .036, .036 * q)]), "leg%d" % n, .03)
s.add(ball((.082, -.475, .315), (.076, .062, .115), (10, 0, 4)), "fang", .008)
s.add(tube([(.2, -.42, .34, .04), (.235, -.54, .36, .042), (.215, -.62, .26, .046), (.19, -.625, .16, .04)]), "palp", .015)
BIG, WAY, R = (.105, -.47, .515), (.20, -.97, .05), .094; MID, MWAY, MR = (.222, -.415, .632), (.55, -.80, .22), .052; TOP, TWAY, TR = (.2, -.2, .665), (.75, -.2, .6), .034
socket(s, BIG, R, WAY, "rim", 1.02, .90, 14, 1.16); socket(s, MID, MR, MWAY, "rim", 1.0, .92, 0, 1.2); socket(s, TOP, TR, TWAY, "rim", 1., .95, 0, 1.2)
EYES = ((BIG, R), (MID, MR), (TOP, TR)); KNEE = {n: leg(n) for n in TIP}
def region(p, n, tag):
    i = np.sign(p[0]) or 1; x = abs(p[0]); q = np.array([x, p[1], p[2]])
    if tag in ("rim", "fang") or any(np.linalg.norm(q - e) < r * (1.32 if r > .05 else 1.6) for e, r in EYES): return None
    if tag[:3] == "leg":
        h, k, t = map(np.array, KNEE[int(tag[3])]); d = unit(k - h) if np.linalg.norm(q[:2] - h[:2]) < np.linalg.norm(k[:2] - h[:2]) else unit(t - k); near = np.linalg.norm(q[:2] - t[:2])
        if near < .03 or q[2] < .05: return None
        return .088 if int(tag[3]) > 1 else .10, .0185, .024, tuple(d + n * .15), .040
    if tag == "palp": return (.09, .018, .03, (0, -.5, -1), .038) if q[1] < -.47 else None
    if tag == "head":
        if n[2] < -.4 or q[1] < -.40 and q[2] < .44: return None
        if q[1] < -.36: return .12, .021, .055, (.35 * i * (x > .02), .5, 1), .045                       # tuft over the eyes
        return .13, .027, .032, (.25 * i * (x > .02), 1, -.1), .054
    if n[2] < -.75: return None
    if q[2] > .55: return .105, .0235, .026, (0, 1, .05), .040
    return .15, .031, .038, (0, 1, -.3), .058
s.fur(region, 7)
def paint(k):
    Q = k.at(.15); x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]; T = k.tag; c = mix(flat(FUR, len(x)), DARK, ease(.52, .28, z)); ab, hd = T == "abdomen", T == "head"
    c = mix(c, LIGHT, ab * .75 * ease(.05, .0, np.abs(y - .13 - .25 * x)) * ease(.35, .5, z))                                    # pale collar
    spot = np.zeros(len(x))
    G = k.at(.65); u, v = np.abs(G[:, 0]), G[:, 1]
    for b, w in ((.255, .15), (.395, .125), (.525, .09)): spot = np.maximum(spot, ease(1.15, .85, np.abs(v - b - .55 * u) / .034) * ease(w + .02, w - .01, u))
    c = mix(c, MARK, ab * spot * ease(.5, .58, z)); c = mix(c, DARK * .7, ab * ease(1.9, 1.4, np.hypot(x / .15, (y - .44) / .20)) * (1 - spot) * .85 * ease(.5, .58, z))
    c = mix(c, LIGHT, hd * .7 * ease(.05, .015, np.abs(x - .13 - .1 * (y + .2))) * ease(.6, .66, z) * ease(-.34, -.28, y)); c = mix(c, LIGHT, hd * .8 * ease(-.35, -.39, y) * ease(.58, .63, z) * ease(.12, .05, x))
    c = mix(c, LIGHT, ab * .6 * ease(1.15, .8, np.hypot(x / .11, (y - .42) / .17)) * ease(.36, .28, z))                         # pale belly mark
    for n in TIP:
        h, kn, t = map(np.array, KNEE[n]); m = T == "leg%d" % n; u = np.linalg.norm(np.c_[x, y] - h[:2], axis=1) / np.linalg.norm(t[:2] - h[:2]); c = mix(c, LIGHT, m * .9 * np.maximum(ease(.07, .02, np.abs(u - .40)), ease(.06, .02, np.abs(u - .72)))); c = mix(c, DARK, m * np.maximum(.7 * ease(.07, .02, np.abs(u - .55)), ease(.86, .95, u)))
    c = mix(c, LIGHT, (T == "palp") * ease(-.45, -.6, y) * .8); c = c * k.lockshade(.72, 1.22, .85)
    f = T == "fang"; g = mix(flat(FANG, len(x)), FANG * .35, ease(.34, .42, k.P[:, 2])); g = mix(g, FANG * .3 + .62, .55 * ease(.05, .0, np.hypot(np.abs(k.P[:, 0]) - .095, k.P[:, 2] - .34))); c = np.where(f[:, None], g, c); c = np.where((T == "rim")[:, None], SKIN * .4 + FUR * .4, c)
    q = np.abs(k.P) * [1, 0, 0] + k.P * [0, 1, 1]
    for e, r in EYES: c = mix(c, SKIN * .45, ease(r * 1.4, r * 1.15, np.linalg.norm(q - e, axis=1)))
    return c * (1 - .15 * ease(.2, .95, -k.N[:, 2]))[:, None]
waist = lambda P: (lambda w: {"abdomen": w, "chest": 1 - w})(ease(.03, .15, P[:, 1]))
parts = [Skin("body", s, paint, {"head": waist, "abdomen": waist, "rim": "chest", "fang": "fang*", "palp": "palp*", **{"leg%d" % n: (["upper%d*" % n, "lower%d*" % n], .05) for n in TIP}}, 11000, focus=((0, -.46, .5), .4, .5), ease_w=3)]; axes = {}
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, BIG * m, R, WAY * m, "chest", IRIS, (40, 63), glint=(.34, .42))); q, axes["lid." + n] = lid("lid" + n, BIG * m, R, WAY * m, FUR * .8, "lid." + n, 58); parts.append(q)
    parts.append(eye("mid" + n, MID * m, MR, MWAY * m, "small" + n, IRIS, (40, 70))); parts.append(eye("top" + n, TOP * m, TR, TWAY * m, "tiny" + n, IRIS, (40, 70)))
    parts.append(horn("tip" + n, [(i * .085, -.505, .235, .026), (i * .08, -.525, .18, .02), (i * .055, -.515, .125, .003)], [SKIN * .5, rgb("1a1420"), rgb("e8e0d8")], "fang" + n, 7))
if CAVE:
    A, B = rgb("1c74c4"), rgb("9beaf8")
    for j, (x, y, z, l, r, w) in enumerate(((.0, .30, .68, .34, .072, (0, .25, 1)), (.11, .39, .65, .25, .056, (.55, .35, 1)), (-.11, .37, .65, .28, .060, (-.6, .25, 1)), (.03, .49, .67, .17, .040, (.1, .7, 1)), (.045, -.07, .68, .15, .036, (.2, .15, 1)), (-.05, -.01, .68, .11, .028, (-.4, .3, 1)))): parts.append(gem("gem%d" % j, (x, y, z), w, l, r, [A, B], "abdomen" if y > .1 else "chest"))
side = ((1, "L"), (-1, "R")); up = lambda n: "chest"
for q in parts:
    if q.mat == "Eye": q.uv = 3.2 if q.name[:3] == "eye" else 2.2                                              # sharp pupils
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .06, .42), (0, .06, .6), "root"), "chest": ((0, .06, .42), (0, -.45, .46), "hips"), "abdomen": ((0, .09, .44), (0, .74, .46), "hips"),
           **{"fang" + n: ((i * .09, -.44, .42), (i * .08, -.5, .2), "chest") for i, n in side}, **{b + n: ((i * c[0], *c[1:]), (i * c[0], c[1], c[2] + .05), "chest") for i, n in side for b, c in (("small", MID), ("tiny", TOP))}, **{"palp" + n: ((i * .2, -.42, .34), (i * .19, -.62, .16), "chest") for i, n in side}, **{"lid." + n: ((i * BIG[0], *BIG[1:]), (i * BIG[0], BIG[1], BIG[2] + .05), "chest") for i, n in side}},
          {"%d%s" % (k, n): ("chest", *[(i * x, y, z) for x, y, z in leg(k)]) for k in TIP for i, n in side}, springs=(("abdomen", {"chest": .5, "move hips": .5}, 13, .3, .6, 16),), axes=axes, bend={"%d%s" % (k, n): (i * .35, 0, 1) for k in TIP for i, n in side})
def idle(t):
    a = t * math.tau; q, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .35) / .04); tap = max(0, math.sin((t - .55) * math.tau * 5)) if .55 < t < .75 else 0
    return {"move hips": (0, 0, -.012 - .010 * q), "chest": (1.5 * q, 0, 5 * math.sin(a + .5)), "abdomen": (-2 * late, 3 * q, 0), "size abdomen": (1 + .014 * q, 1, 1 + .014 * q), "palpL": (-26 * tap + 6 * q, 0, 0), "palpR": (-20 * max(0, math.sin(a * 4 + 2)) * (t < .3), 0, 0), "fangL": (4 * late, 0, 3 * late), "fangR": (4 * late, 0, -3 * late), "1L": (0, -.03 * tap, .07 * tap), "lid.L": (blink,), "lid.R": (blink,)}
move = lambda a: {"move hips": (.012 * math.sin(a), 0, -.018 - .016 * math.cos(2 * a)), "hips": (0, 2.5 * math.sin(a), 4 * math.cos(a)), "chest": (2 * math.sin(2 * a), 0, -3 * math.cos(a)), "abdomen": (3 * math.sin(2 * a - 1), 0, -7 * math.cos(a - .5)), "palpL": (12 * math.sin(2 * a), 0, 0), "palpR": (-12 * math.sin(2 * a), 0, 0)}
OPEN = {"fangL": (-40, 0, 16), "fangR": (-40, 0, -16), "palpL": (-30, 0, 24), "palpR": (-30, 0, -24)}
RISE = {"move hips": (0, .16, .08), "chest": (-30, 0, 0), "abdomen": (22, 0, 0), **OPEN, **feet({1: (.14, .26, 1.26), 2: (0, .02, 0)})}
BITE = {"move hips": (0, -.42, -.02), "chest": (4, 0, 0), "abdomen": (-12, 0, 0), "fangL": (4, 0, 0), "fangR": (4, 0, 0), "palpL": (-34, 0, 44), "palpR": (-34, 0, -44), **feet({1: (.16, -.34, .02), 2: (0, -.26, 0), 3: (0, -.16, 0), 4: (0, -.12, 0)})}
CURL = {k: tuple(np.array(q) - (*TIP[k], 0)) for k, q in {1: (.30, -.66, -.10), 2: (.44, -.32, .0), 3: (.34, .06, -.16), 4: (.46, .46, -.04)}.items()}      # legs curl in, fanned and at different heights
part = lambda f, z=0: {n: (x - .04 * f, y, q - .18 * f) if n[1] == "L" else (x, y, q) for n, (x, y, q) in feet({k: (v[0] * f, v[1] * f, v[2] * f + z) for k, v in CURL.items()}).items()};      # the left legs lie underneath
GONE = {"size " + b + n: (.02, .02, .02) for b in ("small", "tiny") for n in "LR"}
down = {"move root": (.12, .05, .60), "root": (-10 if CAVE else 0, 143, 0), "chest": (4, 0, 0), "abdomen": (-6, 0, 0), "palpL": (30, 0, 14), "palpR": (30, 0, -14), "fangL": (14, 0, 0), "fangR": (14, 0, 0), "lid.L": (.98,), "lid.R": (.98,), **GONE, **part(1)}
clips = {"Idle": (60, idle), "Walk": gait(4, 12, .48, .13, move),
         "Attack": [(0, {}), (4, {"move hips": (0, .04, -.06), "chest": (6, 0, 0), **feet({1: (0, 0, 0)})}), (10, RISE), (14, {**RISE, "move hips": (0, .19, .07), "chest": (-33, 0, 0), **feet({1: (.18, .30, 1.27), 2: (0, .02, 0)})}), (16, {**BITE, "move hips": (0, -.22, .10), "chest": (-6, 0, 0), **OPEN, **feet({1: (0, -.32, .42), 2: (0, -.18, .08), 3: (0, -.08, 0), 4: (0, -.02, 0)})}), (18, BITE), (21, {**BITE, "chest": (6, 0, 0), "fangL": (18, 0, -4), "fangR": (18, 0, 4), "move hips": (0, -.43, -.04)}), (27, {"move hips": (0, -.18, 0), **feet({1: (0, -.16, .10), 2: (0, -.12, 0), 3: (0, -.07, .06), 4: (0, -.06, 0)})}), (33, {})],
         "Hit": [(0, {}), (3, {"move hips": (0, .13, -.07), "hips": (0, 5, 4), "chest": (-12, 8, 8), "abdomen": (14, 0, 0), **OPEN, "lid.L": (.95,), "lid.R": (.95,), **feet({1: (-.04, .10, .22), 2: (.03, .0, .0)})}), (7, {"move hips": (0, .07, -.05), "chest": (4, 0, 3), "lid.L": (.4,), "lid.R": (.4,), **feet({1: (0, .04, 0)})}), (13, {})],
         "Death": [(0, {}), (4, {"move hips": (0, .08, .04), "chest": (-16, 0, 0), **OPEN, "lid.L": (.5,), "lid.R": (.5,), **feet({1: (0, .1, .4), 2: (.04, 0, .1)})}), (10, {"move root": (.10, .05, .52), "root": (0, 80, 0), **part(.4), "lid.L": (.6,), "lid.R": (.6,)}), (15, {**down, "move root": (.08, .05, .70), "root": (0, 140, 0), **part(.5, .05)}), (18, {**down, "root": (0, 153, 0), "move root": (.1, .05, .62), **part(.8)}), (25, down), (28, {**down, **part(.93)}), (36, down)]}
finish("CaveSpider" if CAVE else "Spider", parts, rig, clips, OUT, {"Skin": {}, "Eye": {"rough": .32, "relief": False, "glow": ((1, .5, .5), .55 if not CAVE else .7)}, **({"Glow": {"rough": .2, "relief": False, "glow": ((.5, .8, 1), .8)}} if CAVE else {})})
