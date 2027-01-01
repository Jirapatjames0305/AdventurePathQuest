"""Bear and Crystal Bear: a heavy round body with a shoulder hump, a big round head, a jaw that opens, broad paws with claws."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
ARG = start(); OUT = ARG[0]; ICE = ARG[1:] == ["crystal_bear"]
COAT, DARK, LIGHT, MUZZLE, NOSE, CLAW, EAR = map(rgb, ("5f7396", "36435f", "9dbdd8", "b9d6e8", "1f2638", "d6f4fa", "8fb0cc") if ICE else ("85583a", "4d3022", "b5845a", "d0a47a", "241a1c", "4a3c38", "b98468"))
s = Sculpt((0, -1.1, -.02), (.52, .82, 1.32), .0055)
s.add(loft([(-.60, .80, .44, .19), (-.44, .93, .34, .31), (-.16, .955, .30, .355), (.1, .985, .32, .35), (.28, 1.0, .38, .325), (.44, .96, .48, .26)], (.17, .14)), "trunk")
s.add(ball((0, -.17, .925), (.20, .23, .17)), "trunk", .10)                                                          # hump
s.add(loft([(.24, 1.0, .46, .27), (.42, 1.02, .54, .265), (.58, 1.03, .62, .23)], (.1, .1)), "trunk", .08)       # neck
s.add(ball((0, -.62, .895), (.285, .262, .262)), "head", .06); s.add(ball((.14, -.64, .785), (.145, .14, .125)), "head", .06)
s.add(loft([(.68, .945, .655, .16), (.80, .915, .66, .135), (.90, .89, .67, .118), (.975, .87, .69, .098)], (.05, .06), 2.4), "head", .05)
s.add(ball((.095, -.83, 1.0), (.08, .045, .034), (18, 0, 12)), "head", .04)                                       # brow
s.add(ball((0, -.968, .85), (.064, .036, .045), (10, 0, 0), 2.3), "nose", .012); s.cut(ball((.03, -1.0, .845), (.013, .02, .012)), .006)
s.add(ball((.205, -.56, 1.125), (.098, .045, .098), (-8, 14, 16)), "ear", .03); s.cut(ball((.211, -.61, 1.133), (.064, .034, .066), (-8, 14, 16)), .012)
s.add(tube([(.2, -.24, .72, .17, .12), (.225, -.19, .46, .125), (.225, -.225, .2, .092), (.225, -.24, .1, .085)]), "fore", .06)
s.add(tube([(.18, .32, .62, .21, .14), (.225, .25, .42, .15, .13), (.225, .35, .22, .095), (.225, .35, .1, .085)]), "hind", .07)
for y in (-.27, .32):
    s.add(ball((.225, y, .066), (.10, .13, .066), (0, 0, 0), 2.4), "paw", .03)
    s.add([ball((.225 + d, y - .10 + abs(d) * .35, .05), (.034, .055, .049)) for d in (-.069, -.023, .023, .069)], "paw", .010)
s.add(ball((0, .60, .72), (.055, .07, .06)), "tail", .03)
EYE, LOOK, R = (.125, -.816, .945), (.42, -.9, .04), .058; socket(s, EYE, R, LOOK, "head", 1.04, .80, 12)
def region(p, n, tag):
    f, z, x = -p[1], p[2], abs(p[0]); side = np.sign(p[0])
    if tag in ("paw", "nose", "ear"): return None
    if tag == "tail": return .09, .026, .02, (0, .6, -.8), .05
    if tag == "head":
        if f > .76 or z < .74 and f > .62: return None
        if x > .17: return .12, .032, .028, (.5 * side, .75, -.6), .055                                                          # cheeks
        return .09, .028, .012, (.25 * side, 1, .15), .058
    if tag == "fore" and z < .24 or tag == "hind" and z < .26: return None
    if tag in ("fore", "hind") and z < .5: return .12, .03, .016, (0, .45, -1), .062
    if n[2] < -.5: return .1, .028, .02, (0, .8, -.6), .07
    if f > .3 and z < .72: return .15, .036, .03, (.2 * side, .35, -1), .06                                                      # chest
    if x < .16 and z > .95: return .15, .036, .035, (.12 * side, 1, .05), .062
    if math.sin(p[1] * 19 + 1) + math.sin(z * 23 + p[1] * 9) < -.9: return None
    return .15, .036, .014, (0, 1, -.75), .066
s.fur(region, 7)

# ---------- mouth: the jaw is everything under the lips and before the hinge; its back end slides inside the throat ----------
HINGE = (.74, .76); outer = s.copy(); lip = lambda f: np.interp(f, [.66, .74, .84, .92, 1.0], [.772, .755, .745, .752, .765])
def roof(X, Y, Z): f = -Y; w = np.interp(f, [.7, .97], [.115, .055]); return np.maximum(Z - lip(f) - .038 * ease(1, .55, X / w) * ease(.94, .89, f), HINGE[0] - .012 - f)
def below(X, Y, Z): f = -Y; w = np.interp(f, [.7, .97], [.115, .055]); return -np.maximum(Z - lip(f) + .022 * ease(1, .6, X / w) * ease(.94, .89, f), HINGE[0] - .075 - f)
box = np.array([0, -1.08, .5]), np.array([.4, -.6, .88])
low = s.copy(); low.D = low.D + (.012 * ease(-.74, -.715, np.arange(s.D.shape[1]) * s.h + s.lo[1]))[None, :, None].astype(np.float32); s.cut(shape(roof, *box), .004)
def inside(X, Y, Z): return -below(X, Y, Z)
b = np.zeros(low.D.shape, bool); w, g = low._win(*box, 0); b[w] = True; low.D[~b] = 9; low.D[w] = np.maximum(low.D[w], inside(*g))
low.add(ball((0, -.83, .742), (.056, .115, .018), (4, 0, 0)), "tongue", .006)
def deep(P): i = tuple(np.clip(np.round((np.abs(P) * [1, 0, 0] + P * [0, 1, 1] - outer.lo) / outer.h).astype(int), 0, np.array(outer.D.shape) - 1).T); return outer.D[i]

def paint(k):
    Q = k.at(); f, z, x = -Q[:, 1], Q[:, 2], np.abs(Q[:, 0]); f1, z1, x1 = -k.P[:, 1], k.P[:, 2], np.abs(k.P[:, 0]); T = k.tag; h = T == "head"
    top = np.interp(f, [-.6, -.4, 0, .3, .6], [.80, .93, .97, 1.02, 1.08]); t = (top - z) / .66
    c = mix(flat(mix(COAT, DARK, .35), len(f)), COAT, ease(.0, .3, t)); c = mix(c, LIGHT, (.95 if ICE else .7) * ease(.55, .9, t)); c = mix(c, DARK, .85 * ease(.46, .22, z))
    if ICE: c = mix(c, LIGHT, .8 * ease(.30, .44, f) * ease(.80, .66, z) * (T != "fore"))
    else: c = mix(c, MUZZLE, .75 * ease(.30, .42, f) * ease(.06, .0, np.abs(z - .60 - x * .5) - .035) * (T == "trunk"))                     # collar
    c = mix(c, COAT * 1.08, h * .8); c = mix(c, LIGHT, h * .45 * ease(.15, .22, x) * ease(.92, .8, z)); m = h * ease(.79, .86, f1 + (z1 < .82) * .05 - np.maximum(z1 - .87, 0) * .9); c = mix(c, MUZZLE, m * .95)
    c = mix(c, DARK, h * .4 * ease(.05, .01, x1) * ease(.88, .94, z1)); c = mix(c, DARK, (T == "ear") * .45); c = mix(c, EAR, (T == "ear") * ease(.25, .75, -k.N[:, 1]) * .9)
    c = c * k.lockshade(.80, 1.16); c = np.where((T == "nose")[:, None], NOSE, c)
    d = np.linalg.norm(np.abs(k.P) * [1, 0, 0] + k.P * [0, 1, 1] - EYE, axis=1); c = mix(c, NOSE, .9 * ease(R * 1.38, R * 1.14, d)); c = mix(c, NOSE, .8 * h * ease(.010, .003, np.abs(z1 - lip(f1) - .045 * ease(.875, .80, f1))) * ease(.80, .825, f1)); c = mix(c, NOSE, .6 * h * ease(.007, .002, x1) * (f1 > .93) * (z1 > .75) * (z1 < .83))
    c = c * (1 - .16 * ease(.2, .95, -k.N[:, 2]))[:, None]; dep = deep(k.P); red = mix(flat(rgb("7c2a3a"), len(f)), rgb("3a1220"), ease(.84, .72, f1)); red = np.where((T == "tongue")[:, None], rgb("d9687a") * (1 - .25 * ease(.012, .0, x1))[:, None], red)
    red = mix(red, NOSE, .85 * ease(.935, .95, f1)); return mix(c, red, ease(-.006, -.012, dep) * (f1 > .6) * (T != "nose"))
hips = lambda P: ease(-.2, .2, P[:, 1])
feet = lambda P: (lambda t, a: {"toeF*": t * a, "pawF*": (1 - t) * a, "toeH*": t * (1 - a), "pawH*": (1 - t) * (1 - a)})(np.where(P[:, 1] < 0, ease(-.31, -.36, P[:, 1]), ease(.28, .23, P[:, 1])), (P[:, 1] < 0) * 1.)
def trunk(P):      # the skin round the shoulder goes half way with the foreleg
    n, h = ease(.32, .56, -P[:, 1]), hips(P); a = .55 * ease(.34, .08, np.linalg.norm(np.abs(P) * [1, 0, 0] + P * [0, 1, 1] - [.25, -.21, .52], axis=1)); return {"upperF*": a, "neck": n * (1 - a), "hips": h * (1 - n) * (1 - a), "chest": (1 - h) * (1 - n) * (1 - a)}
def skull(P): h = ease(.42, .60, -P[:, 1]); return {"head": h, "neck": 1 - h}
W = {"trunk": trunk, "head": skull, "nose": "head", "ear": "ear.*", "tail": "tail1", "fore": (["upperF*", "lowerF*", "pawF*"], .06), "hind": (["upperH*", "lowerH*", "pawH*"], .06), "paw": feet}
plain = lambda k: np.full((len(k.P), 3), .5); shell = Skin("uncut", outer, plain, "head").high; shell2 = shell.copy(); shell2.data = shell.data.copy(); bpy.context.collection.objects.link(shell2)
parts = [Skin("body", s, paint, W, 9400, focus=((0, -.74, .93), .58, .7), shell=shell, ease_w=12)]; JAW = Skin("jaw", low, paint, "jaw", 900, shell=shell2, ease_w=0); axes = {}
def clear(e, c, look):
    """Keeps only the upper glint, so that the pupil stays round at a distance."""
    f = unit(look); side = unit(np.cross((0, 0, 1), f)); up = np.cross(f, side); P = coords(e.high) - c; P /= np.linalg.norm(P, axis=1)[:, None]
    for i in np.where(P @ unit(f - side * .3 - up * .25) > math.cos(math.radians(9)))[0]: e.high.data.color_attributes["Col"].data[int(i)].color = (*rgb("0c0a10"), 1)
BONE = [rgb("d8c7a0"), rgb("fff8e8")]; TALON = [CLAW * .7, CLAW] if ICE else [rgb("cdb88e"), rgb("fff3d6")]
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, EYE * m, R, LOOK * m, "head", ("7ff5e6", "1f9d9a") if ICE else ("a8662c", "4a2611"), (40, 72), glint=(.46, .46))); clear(parts[-1], EYE * m, LOOK * m); parts[-1].uv = 3.6; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, LOOK * m, mix(COAT, DARK, .3), "lid." + n); parts.append(q)
    for j, (f, x, a, l) in enumerate(((.925, .062, .017, .062), (.905, .022, .009, .02), (.86, .082, .011, .026), (.81, .092, .011, .024))): parts.append(horn(f"up{j}{n}", [(i * x, -f, lip(f) + .012, a), (i * x, -f - .004, lip(f) - l * .45, a * .7), (i * x, -f, lip(f) - l, .002)], BONE, "head", 6, k=2))
    for j, (f, x, a, l) in enumerate(((.905, .058, .015, .05), (.895, .020, .009, .018), (.84, .078, .010, .022))): parts.append(horn(f"dn{j}{n}", [(i * x, -f, lip(f) - .02, a), (i * x, -f, lip(f) + l * .45, a * .7), (i * x, -f, lip(f) + l, .002)], BONE, "jaw", 6, k=2))
    for y, a in ((-.27, "F"), (.32, "H")):
        for j, d in enumerate((-.069, -.023, .023, .069)): Y = y - .142 + abs(d) * .35; parts.append(horn(f"claw{a}{j}{n}", [(i * (.225 + d), Y + .012, .056, .015), (i * (.225 + d * 1.05), Y - .03, .048, .012), (i * (.225 + d * 1.07), Y - .062, .014, .002)], TALON, "toe" + a + n, 5, k=2))
if ICE:
    G = [rgb("1c62b4"), rgb("7fe2fb")]
    for j, (x, y, z, dx, dy, l, r, b) in enumerate(((0, -.22, 1.0, 0, .25, .34, .062, "chest"), (.13, -.25, .97, .55, .1, .25, .05, "chest"), (-.14, -.17, .97, -.6, .3, .28, .052, "chest"), (.07, -.06, .93, .3, .55, .22, .045, "chest"), (-.06, .10, .92, -.25, .5, .24, .048, "hips"), (.10, .20, .90, .5, .5, .18, .04, "hips"), (-.02, .33, .89, 0, .8, .19, .042, "hips"),
                                                     (.0, -.37, .97, 0, -.2, .17, .038, "chest"))): parts.append(gem(f"gem{j}", (x, y, z), (dx, dy, 1), l, r, G, b, spin=j))
both2 = ((1, "L"), (-1, "R"))
rig = Rig({"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, .30, .64), (0, 0, .68), "root"), "chest": ((0, 0, .68), (0, -.32, .76), "hips"), "neck": ((0, -.32, .78), (0, -.50, .82), "chest"), "head": ((0, -.49, .82), (0, -.95, .82), "neck"), "jaw": ((0, -HINGE[0], HINGE[1]), (0, -.95, .70), "head"), "tail1": ((0, .56, .76), (0, .69, .72), "hips"),
           **{"ear." + n: ((i * .18, -.55, 1.06), (i * .21, -.55, 1.21), "head") for i, n in both2}, **{"lid." + n: ((i * EYE[0], EYE[1], EYE[2]), (i * EYE[0], EYE[1], EYE[2] + .05), "head") for i, n in both2}},
          {a + n: (up, *[(i * x, y, z) for x, y, z in j]) for i, n in both2 for a, up, j in (("F", "chest", ((.21, -.24, .70), (.225, -.17, .45), (.225, -.225, .17), (.225, -.30, 0))), ("H", "hips", ((.19, .32, .60), (.225, .23, .42), (.225, .355, .20), (.225, .27, 0))))},
          springs=(("ear.L", {"neck": -.8, "head": -1}, 20, .3, .5, 12), ("ear.R", {"neck": -.8, "head": -1}, 17, .3, .5, 12), ("tail1", {"hips": 1, "move hips": 1}, 15, .3, .8, 18)), axes=axes, tips=(.15, .12))
CROUCH = {"move hips": (0, .07, -.07), "hips": (3, 0, 0), "chest": (6, 0, 0), "neck": (10, 0, 0), "head": (-4, 0, 0), "jaw": (6, 0, 0), **BACK}
UP = {"move hips": (0, .05, -.03), "hips": (-20, 0, 0), "chest": (-20, 0, -14), "neck": (8, 0, 10), "head": (14, 0, 0), "jaw": (30, 0, 0), **BACK, "FL": (.02, -.02, .42, 40), "FR": (-.46, -.12, .78, -35), "HL": (0, -.03, 0, 0), "HR": (0, .03, 0, 0)}
BLOW = {"move hips": (0, -.38, -.05), "hips": (-11, 0, 0), "chest": (-6, 0, 18), "neck": (0, 0, -10), "head": (4, 0, -8), "jaw": (36, 0, 0), **BACK, "FL": (.03, -.28, .16, 30), "FR": (.03, -.90, .56, -5), "HL": (0, -.24, 0, 14), "HR": (0, -.10, 0, 36)}
clips = {**quad(.44, 14, .13, .045, .022, nod=5, planted=.42), "Attack": [(0, {}), (5, CROUCH), (12, {**UP, "FR": (-.26, .0, .52, 20), "jaw": (18, 0, 0)}), (15, UP), (18, BLOW), (21, {**BLOW, "chest": (4, 0, 20), "FR": (.28, -.50, .22, 30), "FL": (.02, -.26, .02, 10), "hips": (-3, 0, 0), "head": (0, 0, -8), "jaw": (26, 0, 0)}), (27, {"move hips": (0, -.10, -.04), "HL": (0, -.10, .05, 20), "HR": (0, -.02, 0, 12), "FL": (.01, -.12, .04, 15), "chest": (3, 0, 4), "neck": (4, 0, 0), "FR": (.06, -.12, .03, 10), "jaw": (8, 0, 0)}), (34, {})],
         "Hit": flinch(.9), "Death": fall(.5, .3, .10)}
finish("CrystalBear" if ICE else "Bear", parts + [JAW], rig, clips, OUT, {"Skin": {}, "Eye": {"rough": .3, "relief": False}, "Glow": {"rough": .25, "relief": False, "glow": (rgb("2fb4e8"), .4)}} if ICE else {"Skin": {}, "Eye": {"rough": .3, "relief": False}})
