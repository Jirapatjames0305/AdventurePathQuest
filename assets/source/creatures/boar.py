"""Wild Boar: high shoulders, narrow hips, a wedge of a head, bristles along the back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT = start()[0]
COAT, DARK, LIGHT, SNOUT, HOOF, CREST = map(rgb, ("8a5a3c", "553526", "b98a62", "cf9186", "33292a", "38241d"))
s = Sculpt((0, -1.2, -.02), (.5, .92, 1.5), .0055)
s.add(loft([(-.64, .80, .46, .15), (-.46, .96, .37, .25), (-.2, 1.03, .32, .305), (.05, 1.11, .30, .335), (.25, 1.14, .32, .325), (.44, 1.08, .42, .27), (.58, .96, .50, .2)], (.16, .14)), "trunk")
s.add(loft([(.28, 1.04, .50, .2), (.48, 1.03, .45, .245), (.64, .94, .44, .21), (.78, .82, .455, .142), (.92, .725, .465, .1), (1.03, .69, .47, .092)], (.12, .03), 2.4), "head", .08)
s.add(ball((.13, -.53, .58), (.12, .16, .13)), "head", .06); s.add(ball((0, -1.035, .578), (.105, .032, .098), (8, 0, 0), 2.6), "nose", .012); s.cut(ball((.04, -1.07, .585), (.02, .03, .028)), .006)
s.add(ball((.13, -.62, .875), (.075, .09, .035), (30, 0, 0)), "head", .05)                                       # brow
s.add(tube([(.2, -.27, .66, .17, .12), (.185, -.23, .45, .12, .098), (.174, -.245, .28, .084), (.172, -.25, .17, .067), (.172, -.265, .07, .06)]), "fore", .05)
s.add(tube([(.16, .36, .66, .2, .12), (.175, .33, .48, .15, .1), (.18, .37, .34, .1), (.172, .455, .24, .069), (.172, .43, .14, .06), (.172, .405, .07, .06)]), "hind", .06)
for y in (-.30, .37): s.add([ball((.138, y, .042), (.041, .078, .054), (0, 0, 6)), ball((.206, y, .042), (.041, .078, .054), (0, 0, -6))], "hoof", .008)
s.add(ball((.185, -.395, 1.09), (.078, .034, .15), (-14, 20, 24)), "ear", .03); s.cut(ball((.19, -.437, 1.1), (.05, .034, .11), (-14, 20, 24)), .012)
s.add(tube([(0, .58, .8, .035), (0, .7, .74, .024), (0, .74, .6, .018), (0, .73, .5, .02)]), "tail", .03)
EYE, LOOK, R = (.146, -.665, .80), (.68, -.73, .02), .068; socket(s, EYE, R, LOOK, "head", 1.04, .66, 20)
s.cut(tube([(0, -1.05, .497, .008), (.075, -1.0, .497, .008), (.105, -.88, .497, .008), (.135, -.75, .515, .007)]), .006)      # mouth
def region(p, n, tag):
    f, z, x = -p[1], p[2], abs(p[0]); side = np.sign(p[0])
    if tag in ("hoof", "nose", "ear"): return None
    if tag == "tail": return (.14, .022, .02, (0, .1, -1), .04) if z < .62 else None
    if tag == "head" or f > .5:
        if f > .6 or z > .98 and x > .09: return None
        if x < .07 and z > .8: return .15, .028, .05, (0, 1, .1), .055
        return (.12, .028, .03, (.5 * side, .9, -.5), .055) if z < .74 and x > .1 else (.10, .026, .012, (.1 * side, 1, -.2), .06)     # whiskers, brow
    if x < .075 and z > .9 and f > -.45: return .21, .034, .085, (0, 1, .32), .058                                                   # bristles
    if tag == "fore" and z < .40 or tag == "hind" and z < .36: return None
    if n[2] < -.5: return .1, .026, .02, (0, .8, -.6), .07
    if math.sin(p[1] * 21 + 1) + math.sin(z * 25 + p[1] * 9) < -.7: return None
    return .15, .033, .010, (0, 1, -.62), .066
s.fur(region, 5)
def paint(k):
    Q = k.at(); f, z, x = -Q[:, 1], Q[:, 2], np.abs(Q[:, 0]); f1, z1, x1 = -k.P[:, 1], k.P[:, 2], np.abs(k.P[:, 0]); T = k.tag
    top = np.interp(f, [-.6, -.2, .25, .6, 1.], [.86, 1.03, 1.14, .98, .72]); t = (top - z) / .72
    c = mix(flat(DARK, len(f)), COAT, ease(.04, .28, t)); c = mix(c, LIGHT, .8 * ease(.55, .85, t)); c = mix(c, DARK, ease(.44, .26, z) * (T != "head"))
    c = mix(c, CREST, ease(.10, .05, x) * ease(.12, .03, t)); h = T == "head"
    c = mix(c, LIGHT, h * .85 * ease(.74, .60, z1) * ease(.4, .56, f1)); c = mix(c, DARK, h * .55 * ease(.12, .02, x1) * ease(.5, .62, f1) * ease(1., .85, f1))
    c = mix(c, LIGHT, h * .5 * ease(.94, .98, f1)); c = mix(c, DARK, (T == "ear") * .75); c = mix(c, SNOUT * .8, (T == "ear") * ease(.2, .8, -k.N[:, 1]) * .75)
    c = c * k.lockshade(.8, 1.16); c = np.where((T == "nose")[:, None], SNOUT * (1 - .35 * ease(.02, .0, np.hypot(x1 - .04, z1 - .585) - .02))[:, None], c); c = np.where((T == "hoof")[:, None], HOOF, c)
    d = np.linalg.norm(np.abs(k.P) * [1, 0, 0] + k.P * [0, 1, 1] - EYE, axis=1); c = mix(c, CREST * .6, ease(R * 1.38, R * 1.16, d)); c = mix(c, CREST * .7, .8 * ease(.014, .004, np.abs(z1 - np.interp(f1, [.75, .88, 1.05], [.515, .497, .497]))) * (f1 > .74) * h)
    return c * (1 - .16 * ease(.2, .95, -k.N[:, 2]))[:, None]
hips = lambda P: ease(-.18, .2, P[:, 1])
W = {"trunk": lambda P: (lambda n, h: {"neck": n, "hips": h * (1 - n), "chest": (1 - h) * (1 - n)})(ease(.36, .56, -P[:, 1]), hips(P)), "head": lambda P: (lambda h: {"head": h, "neck": 1 - h})(ease(.38, .56, -P[:, 1])), "nose": "head",
     "ear": "ear.*", "tail": (["tail1", "tail2"], .06), "fore": (["upperF*", "lowerF*", "pawF*"], .045), "hind": (["upperH*", "lowerH*", "pawH*"], .045), "hoof": lambda P: {"pawF*": (P[:, 1] < 0) * 1., "pawH*": (P[:, 1] >= 0) * 1.}}
parts = [Skin("body", s, paint, W, 9000, focus=((0, -.75, .75), .55, .5))]; axes = {}
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "head", ("d98a2b", "7a3c10"), (20, 50))); q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, DARK, "lid." + n); parts.append(q)
    parts.append(horn("tusk" + n, [(i * .088, -.84, .515, .026), (i * .135, -.875, .56, .024), (i * .15, -.88, .64, .017), (i * .135, -.86, .72, .003)], [rgb("d9c49a"), rgb("fff6e0"), rgb("fffaf0")], "head", 8))
    parts.append(horn("tooth" + n, [(i * .082, -.93, .50, .015), (i * .105, -.945, .535, .012), (i * .108, -.94, .575, .002)], [rgb("d9c49a"), rgb("fff6e0")], "head", 6))
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .34, .70), (0, 0, .74), "root"), "chest": ((0, 0, .74), (0, -.34, .78), "hips"), "mane": ((0, -.2, 1.08), (0, .1, 1.1), "chest"), "neck": ((0, -.34, .82), (0, -.48, .80), "chest"), "head": ((0, -.46, .80), (0, -1.03, .58), "neck"),
           "tail1": ((0, .58, .8), (0, .72, .7), "hips"), "tail2": ((0, .72, .7), (0, .73, .48), "tail1"), **{"ear." + n: ((i * .165, -.40, 1.0), (i * .22, -.40, 1.22), "head") for i, n in ((1, "L"), (-1, "R"))}, **{"lid." + n: ((i * EYE[0], EYE[1], EYE[2]), (i * EYE[0], EYE[1], EYE[2] + .05), "head") for i, n in ((1, "L"), (-1, "R"))}},
          {a + n: (up, *[(i * x, y, z) for x, y, z in j]) for i, n in ((1, "L"), (-1, "R")) for a, up, j in (("F", "chest", ((.19, -.28, .64), (.18, -.2, .42), (.17, -.25, .17), (.17, -.29, 0))), ("H", "hips", ((.165, .36, .62), (.18, .29, .41), (.17, .455, .24), (.17, .39, 0))))},
          springs=(("ear.L", {"neck": -.8, "head": -1}, 20, .3, .5, 14), ("ear.R", {"neck": -.8, "head": -1}, 17, .3, .5, 14), ("tail1", {"hips": 1, "move hips": 1}, 15, .3, .8, 20), ("tail2", {"hips": 1, "move hips": 1}, 11, .28, 1, 26)), axes=axes, tips=(.05, .085))
PIN = {"ear.L": (-9, 0, 0), "ear.R": (-9, 0, 0)}; UP = {"ear.L": (20, 0, 0), "ear.R": (20, 0, 0)}
GORE = {"move hips": (0, -.44, -.13), "hips": (-9, 0, 0), "chest": (-12, 0, 0), "neck": (-10, 0, 0), "head": (-18, 0, 10), **UP, "FL": (0, -.50, 0, 0), "FR": (0, -.44, 0, 0), "HL": (0, -.34, 0, 24), "HR": (0, -.30, .03, 28), "tail1": (40, 0, 0)}
clips = {**quad(.44, 13, .10, .035, .018, nod=5, planted=.42), "Attack": [(0, {}), (5, {"move hips": (0, .10, -.05), "chest": (6, 0, 0), "neck": (16, 0, 0), "head": (12, 0, 0), "FR": (0, .10, .07, 30), **PIN, "tail1": (30, 0, 0)}), (8, {"move hips": (0, .13, -.07), "chest": (8, 0, 0), "neck": (20, 0, 0), "head": (12, 0, 0), "FR": (0, -.10, .02, 0), **PIN, "tail1": (34, 0, 0)}),
         (13, {"move hips": (0, .17, -.085), "hips": (4, 0, 0), "chest": (9, 0, 0), "neck": (24, 0, 0), "head": (10, 0, 0), "FR": (0, .06, 0, 0), **PIN, "tail1": (44, 0, 0)}), (16, {"move hips": (0, -.28, -.03), "neck": (22, 0, 0), "head": (10, 0, 0), "FL": (0, -.42, .10, 0), "FR": (0, -.28, .08, 0), "HL": (0, -.02, 0, 30), "HR": (0, .02, 0, 30), **PIN}),
         (18, GORE), (21, {**GORE, "neck": (-13, 0, 0), "head": (-22, 0, 14)}), (28, {"move hips": (0, -.22, -.01), "neck": (4, 0, 0), "FL": (0, -.24, .06, 20), "FR": (0, -.2, .02, 10), "HL": (0, -.18, .03, 10), "HR": (0, -.2, .05, 10)}), (34, {})], "Hit": flinch(.9), "Death": fall(.45, .10)}
for c in ("Hit", "Death"):
    for _, p in clips[c]: p.update({e: (max(p[e][0], -9), 0, 0) for e in PIN if e in p})      # no further, or the mane pokes through the ears
finish("Boar", parts, rig, clips, OUT, {"Skin": {}, "Eye": {"rough": .3, "relief": False}})
