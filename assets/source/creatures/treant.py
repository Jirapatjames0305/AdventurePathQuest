"""Treant: a walking stump. Bark with real grooves, a face in the trunk, two root legs, long branch arms and a crown of leaves."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
OUT = start()[0]
BARK, DEEP, RIDGE, HEART, LEAF, SHADE, SUN, MOSS = map(rgb, ("7a5636", "33211a", "ab8354", "2b120e", "4f8f3c", "28563a", "a5cc4e", "7f9f3a"))
def wood(rows, groove, seed, k=6):
    """A limb like tube(), with bark: long wavy grooves around it and shorter cracks across."""
    r = spline(rows, k); r[:, 3] = np.maximum(r[:, 3], .004); long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:, :3], axis=0), axis=1))]; n = max(5, round(r[:, 3].max() * math.tau / .105)); axis = unit(r[-1, :3] - r[0, :3]); u = unit(np.cross(axis, (0, 1, .1))); v = np.cross(axis, u)
    def f(X, Y, Z):
        d = np.full(X.shape, 9., np.float32); at = np.zeros_like(d); a0 = np.zeros_like(d); thick = np.zeros_like(d)
        for i, (a, b) in enumerate(zip(r[:-1], r[1:])):
            ab = b[:3] - a[:3]; L = max(ab @ ab, 1e-9); q = [X - a[0], Y - a[1], Z - a[2]]; t = np.clip((q[0] * ab[0] + q[1] * ab[1] + q[2] * ab[2]) / L, 0, 1); q = [q[j] - ab[j] * t for j in range(3)]; rr = a[3] + (b[3] - a[3]) * t; e = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - rr; m = e < d
            d = np.where(m, e, d); at = np.where(m, long[i] + t * (long[i + 1] - long[i]), at); thick = np.where(m, rr, thick); a0 = np.where(m, np.arctan2(sum(q[j] * v[j] for j in range(3)), sum(q[j] * u[j] for j in range(3))), a0)
        w = n * a0 / 2 + .75 * np.sin(at * 6 + seed) + .45 * np.sin(at * 15 + 2 * a0 + seed * 2); g = np.abs(np.sin(w)); across = np.abs(np.sin(at * 11 + 2.4 * np.sin(a0 * 3 + seed) + 1.6 * np.sin(a0 * 2 + 1)))
        cut = np.maximum(1 - ease(0, .62, g), .55 * (1 - ease(0, .22, across)) * ease(.2, .7, g)); return (d + groove * np.minimum(1, thick / r[:, 3].max() + .25) * (cut - .25)) * .85
    m = r[:, 3].max() + .02; return f, r[:, :3].min(0) - m, r[:, :3].max(0) + m
s = Sculpt((-1.08, -.62, -.03), (1.08, .62, 1.98), .0085, sym=False)
s.add(wood([(0, .02, .58, .255), (.01, .02, .78, .325), (-.01, 0, 1.02, .345), (0, -.01, 1.28, .355), (.02, .02, 1.56, .345), (.02, .04, 1.78, .29), (.03, .06, 1.92, .22)], .036, 1), "trunk")
rng = np.random.default_rng(2)
for i, n in ((1, "L"), (-1, "R")):
    s.add(wood([(i * .16, .02, .80, .17), (i * .23, -.04, .60, .165), (i * .265, -.075, .42, .135), (i * .265, -.02, .26, .115), (i * .265, 0, .13, .13)], .022, 3 + i), "leg", .07)
    for a, L, r in ((-95, .33, .075), (-35, .27, .06), (-150, .25, .055), (30, .25, .06), (100, .25, .06)):          # root toes
        a = math.radians(a + rng.uniform(-8, 8)); c, d = math.cos(a) * i, math.sin(a); s.add(wood([(i * .265, 0, .14, r * 1.25), (i * .265 + c * L * .45, d * L * .45, .075, r), (i * .265 + c * L * .8, d * L * .8, .04, r * .62), (i * .265 + c * L, d * L, .018, r * .28)], .012, a), "foot", .035)
    s.add(wood([(i * .16, .03, 1.50, .15), (i * .36, .04, 1.49, .135), (i * .56, .07, 1.33, .105), (i * .70, .05, 1.12, .095)], .018, 5 + i), "arm", .08)
    s.add(wood([(i * .70, .05, 1.12, .10), (i * .76, -.04, .96, .085), (i * .80, -.14, .80, .08), (i * .81, -.19, .71, .095)], .014, 7 + i), "arm", .03)
    s.add(tube([(i * .69, .06, 1.13, .06), (i * .80, .12, 1.18, .035), (i * .86, .15, 1.24, .02)]), "arm", .03); s.add(ball((i * .705, .05, 1.12), .105), "arm", .04)
    s.add(tube([(i * .02, -.375, 1.425, .05), (i * .13, -.395, 1.475, .056), (i * .25, -.325, 1.55, .04), (i * .32, -.24, 1.60, .02)]), "face", .03)       # brow
    s.add(ball((i * .20, -.29, 1.21), (.085, .07, .06), (0, i * -20, 0)), "face", .05)
    s.cut(ball((i * .135, -.365, 1.385), (.088, .115, .066), (0, i * 12, 0)), .02, "hollow")
for c, rr in (((.30, -.20, .92), .06), ((-.33, .10, 1.22), .07), ((.12, .37, 1.2), .08), ((-.13, .35, .86), .055)):    # knot holes
    out = unit((c[0], c[1], 0)); s.add(ball(np.array(c) - out * .03, rr), "trunk", .03); s.cut(ball(np.array(c) + out * (rr * .72), rr * .62), .02, "hollow")
s.add(ball((0, -.40, 1.285), (.05, .075, .07), (18, 0, 0)), "face", .035); s.add(ball((0, -.445, 1.262), (.046, .04, .04)), "face", .02)
tri = lambda x, p, o=0: np.abs(((x / p + o) % 1) * 2 - 1)
def mouth(X, Y, Z):
    a = np.abs(X); mid = 1.085 + .35 * a ** 1.5; hi = mid + (.062 - .02 * tri(X, .095)) * np.clip((.235 - a) / .09, 0, 1); lo = mid - (.068 - .028 * tri(X, .11, .3)) * np.clip((.235 - a) / .07, 0, 1); return np.maximum(np.maximum(Z - hi, lo - Z), np.maximum(a - .24, Y + .20)) * .8
s.cut(shape(mouth, (-.25, -.5, .96), (.25, -.18, 1.24)), .008, "mouth")
s.add(tube([(-.2, -.30, 1.0, .02), (-.1, -.355, .965, .035), (0, -.37, .955, .04), (.1, -.355, .965, .035), (.2, -.30, 1.0, .02)]), "face", .04)      # lower lip
def region(p, n, tag):
    x, y, z = p
    if tag in ("face", "trunk") and y < -.24 and .84 < z < .965 and abs(x) < .20: return .20 - .35 * abs(x), .032, .04, (0, -.12, -1), .046              # beard of moss
    if n[2] > .42 and z > 1.40 and abs(x) > .24 and tag in ("arm", "trunk"): return .10, .030, .022, (np.sign(x) * .9, -.25, -.4), .05
    if n[2] > .5 and tag == "foot" and z > .10 and math.sin(x * 23 + y * 17) > .1: return .08, .026, .015, (np.sign(x), -.4, -.5), .05
s.fur(region, 6)
def paint(k):
    q = k.P
    for _ in range(26): q = q + .8 * (k.near(q) - q)
    rise = np.einsum("ij,ij->i", k.P - q, k.N); x, y, z = k.P.T; T = k.tag; n = len(z)
    c = mix(flat(BARK, n), DEEP, ease(.001, -.0055, rise)); c = mix(c, RIDGE, .75 * ease(.0008, .006, rise)); c = c * (1 + .13 * np.sin(x * 9 + z * 5) * np.sin(z * 7 + y * 8))[:, None]
    c = mix(c, DEEP, .45 * ease(.35, .0, z)); c = mix(c, RIDGE, .35 * (T == "face")); c = mix(c, MOSS, .55 * ease(.35, .85, k.N[:, 2]) * ease(.1, .5, np.sin(x * 13 + 1) * np.sin(y * 11 + z * 3) + .35) * (T != "face"))
    c = np.where(((T == "hollow"))[:, None], mix(flat(DEEP, n), HEART, .6), c); c = np.where((T == "mouth")[:, None], HEART, c)
    m = k.lock >= 0; return np.where(m[:, None], mix(flat(SHADE, n), mix(flat(MOSS, n), SUN, .45), ease(0, .85, k.along)), c)
def trunk_w(P): h = ease(1.0, .72, P[:, 2]); return {"hips": h, "chest": 1 - h}
def face_w(P): j = ease(1.07, 1.03, P[:, 2]) * ease(.70, .97, P[:, 2]) * ease(-.16, -.28, P[:, 1]) * ease(.27, .17, np.abs(P[:, 0])); t = trunk_w(P); return {"jaw": j, "hips": t["hips"] * (1 - j), "chest": t["chest"] * (1 - j)}
W = {"*": face_w, "leg": (["upperK*", "lowerK*", "pawK*"], .11), "foot": lambda P: (lambda t: {"toeK*": t, "pawK*": 1 - t})(ease(-.05, -.12, P[:, 1])), "arm": (["clav*", "armU*", "armF*", "hand*"], .06)}
parts = [Skin("bark", s, paint, W, 6300, focus=((0, -.36, 1.25), .42, .45), ease_w=14)]; axes = {}

g = Sculpt((-.90, -.66, 1.28), (.90, .72, 2.80), .0115, sym=False)
for c, r in (((0, .05, 2.13), (.46, .42, .32)), ((.40, .02, 2.05), (.27, .29, .22)), ((-.42, .05, 2.09), (.27, .28, .23)), ((.12, .03, 2.45), (.29, .28, .20)), ((-.18, .10, 2.38), (.27, .26, .20)), ((-.17, -.29, 2.06), (.24, .20, .17)), ((.20, -.30, 2.13), (.22, .19, .17)), ((.05, .42, 2.08), (.32, .22, .21))): g.add(ball(c, r), "crown", .05)
g.add(ball((.45, .10, 1.64), (.13, .13, .085)), "tuftL", .02); g.add(ball((-.44, .12, 1.63), (.10, .10, .07)), "tuftR", .02)
def leaves(p, n, tag):
    small = tag != "crown"; out = np.array([p[0], p[1] - .05, 0]) * 1.3
    if n[2] < -.75: return None
    return (.13, .043, .05, out + [0, 0, .25 - 1.0 * (n[2] < .5)], .062) if small else (.20, .062, .075, out + [0, 0, -.75 + .5 * (n[2] > .85)], .098)
g.fur(leaves, 9, soft=.005)
def green(k):
    Q = k.at(.3); z = Q[:, 2]; n = len(z); up = ease(-.35, .75, k.N[:, 2]); t = ease(1.75, 2.55, z); t = np.where(k.tag == "crown", t, .85); c = mix(flat(SHADE, n), LEAF, ease(.05, .55, .5 * up + .55 * t)); r = np.random.default_rng(1).uniform(-1, 1, 900)[np.maximum(k.lock, 0)]
    c = mix(c, SUN, np.clip(.75 * ease(.55, 1.15, .5 * up + .6 * t) + .16 * r, 0, 1)); return c * np.where(k.lock >= 0, .62 + .58 * ease(0, .8, k.along), .5)[:, None]
parts.append(Skin("leaves", g, green, {"crown": "crown", "tuftL": "armUL", "tuftR": "armUR"}, 4300, mat="Leaves", pieces=3, even=3, ease_w=0))

def leaf(name, base, way, L, w, bone, lean=(0, 0, 1)):
    d = unit(way); u = unit(np.cross(d, lean)); up = np.cross(u, d); b = np.array(base, float); top = [b, b + d * L * .35 + u * w - up * .012, b + d * L * .45 + up * .018, b + d * L * .35 - u * w - up * .012, b + d * L + up * -.03]; F = [(0, 1, 2), (0, 2, 3), (1, 4, 2), (3, 2, 4)]
    P = top + [p - up * .004 for p in top]; F = F + [tuple(i + 5 for i in f[::-1]) for f in F]; P = np.array(P)
    if np.cross(P[1] - P[0], P[2] - P[0]) @ up < 0: F = [f[::-1] for f in F]
    parts.append(Hard(name, P, F, np.array([SHADE, LEAF, LEAF * .8, LEAF, SUN] * 2), bone, "Leaves", False))
EYE, R = (.132, -.318, 1.383), .062
WOOD = [BARK * .7, BARK, RIDGE]
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); look = np.array((.16, -.98, .05)); parts.append(eye("eye" + n, EYE * m, R, look * m, "chest", ("ffe45e", "f59a12"), (32, 74), glint=(.44, .50))); parts[-1].uv = 3.; q, axes["lid." + n] = lid("lid" + n, EYE * m, R, look * m, BARK * .75, "lid." + n, 34); parts.append(q)
    for j, (dx, dy, L) in enumerate(((-.055, -.05, .25), (0, -.075, .29), (.055, -.045, .26), (-.06, .055, .17))):                    # twig fingers
        b = np.array([.81 + dx * .7, -.19 + dy * .6, .68]); e = b + unit((dx * 2.2, dy * 1.6 - .1, -.75)) * L; k = (b + e) / 2 + [dx * .45, dy * .55 - .012, 0]; parts.append(horn("finger%d%s" % (j, n), [(*((b + [0, 0, .04]) * m), .034), (*(k * m), .024), (*((k * .45 + e * .55) * m), .021), (*(e * m), .005)], WOOD, (["hand*", "fing*"], .03), 6, k=2))
    for j, (b, w, L) in enumerate((((.86, .15, 1.23), (.7, .3, .6), .15), ((.85, .14, 1.22), (.2, .8, .5), .13), ((.84, .14, 1.22), (.4, -.6, .5), .12))): leaf("sprig%d%s" % (j, n), b * m, w * m, L, .042, "armU" + n)
for j, (x, z, up, L) in enumerate(((-.13, 1.15, 1, .062), (.055, 1.143, 1, .058), (.155, 1.165, 1, .045), (-.05, 1.015, -1, .055), (.10, 1.022, -1, .06), (-.165, 1.05, -1, .042))): y = -.335 + .55 * x * x; parts.append(horn("tooth%d" % j, [(x, y + .015, z + up * .02, .026), (x, y - .008, z - up * L * .4, .018), (x + .006, y - .01, z - up * L, .002)], [RIDGE, rgb("e8cf9c")], "chest" if up > 0 else "jaw", 5, k=1))
for j, rows in enumerate(([(.10, .05, 2.45, .04), (.17, .04, 2.66, .026), (.15, .05, 2.80, .006)], [(-.40, .05, 2.2, .04), (-.62, .07, 2.36, .026), (-.72, .06, 2.52, .005)], [(.42, .1, 2.12, .04), (.62, .12, 2.28, .024), (.76, .10, 2.35, .005)])):
    parts.append(horn("twig%d" % j, rows, WOOD, "crown", 6, k=2)); e = np.array(rows[1][:3]); f = np.array(rows[2][:3])
    for i in (-1, 1): leaf("tip%d%d" % (j, i), e + (f - e) * .5, (f - e) + np.array([0, i * .14, .03]), .16, .045, "crown", (.2, 0, 1) if j else (1, 0, .3))

B = {"root": ((0, 0, 0), (0, 0, .3), None), "hips": ((0, 0, .66), (0, 0, .9), "root"), "chest": ((0, 0, .90), (0, 0, 1.6), "hips"), "crown": ((0, .04, 1.80), (0, .04, 2.5), "chest"), "jaw": ((0, -.12, 1.07), (0, -.36, .98), "chest")}
for i, n in ((1, "L"), (-1, "R")):
    B.update({"clav" + n: ((i * .12, .03, 1.50), (i * .34, .04, 1.49), "chest"), "armU" + n: ((i * .34, .04, 1.49), (i * .70, .05, 1.12), "clav" + n), "armF" + n: ((i * .70, .05, 1.12), (i * .81, -.17, .76), "armU" + n), "hand" + n: ((i * .81, -.17, .76), (i * .81, -.21, .60), "armF" + n), "fing" + n: ((i * .81, -.21, .58), (i * .81, -.23, .40), "hand" + n), "lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .06), "chest")})
rig = Rig(B, {"K" + n: ("hips", (i * .20, 0, .74), (i * .265, -.075, .42), (i * .265, 0, .15), (i * .265, -.03, 0)) for i, n in ((1, "L"), (-1, "R"))}, axes=axes, tips=(.2, .26),
          springs=(("crown", {"chest": .8, "hips": .8, "move hips": .4}, 10, .22, .7, 12), ("fingL", {"armUL": .5, "armFL": .5}, 16, .4, .3, 18), ("fingR", {"armUR": .5, "armFR": .5}, 16, .4, .3, 18)))
kit_animate = kit.animate
def animate(arm, body, rig_, clips_):
    t = bpy.data.materials["Eye"].node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); t.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .9; kit_animate(arm, body, rig_, clips_)
kit.animate = animate
def arms(x, y=0, z=0, fore=0, curl=0, right=None):
    """Both arms: x swings forward when negative, z spreads outwards; right: other values for the right arm."""
    out = {}
    for i, n, (a, b, c, f, g_) in ((1, "L", (x, y, z, fore, curl)), (-1, "R", right or (x, y, z, fore, curl))): out.update({"clav" + n: (a * .25, -i * c * .25, i * b * .25), "armU" + n: (a * .75, -i * c * .75, i * b * .75), "armF" + n: (f, 0, 0), "hand" + n: (f * .3, 0, 0), "fing" + n: (g_, 0, 0)})
    return out
def idle(t):
    a = t * math.tau; s_, late = math.sin(a), math.sin(a - .9); blink = max(0, 1 - abs(t - .4) / .035)
    return {"move hips": (0, 0, -.022 - .012 * s_), "hips": (0, 1.2 * math.sin(a + 1), 0), "chest": (1.4 * s_, 1.2 * late, 2.5 * math.sin(a + .4)), "crown": (1.5 * late, 2.2 * math.sin(a - 1.4), 0), "jaw": (2 + 2 * s_, 0, 0), **arms(-6 + 3 * late, 0, 2 + 2 * s_, -8 + 4 * late, -6 + 6 * math.sin(a - 1.6), (-5 - 3 * late, 0, 2 + 2 * late, -8 - 4 * late, -6 + 6 * math.sin(a - 2.2))), "lid.L": (blink,), "lid.R": (blink,)}
STEP, FRAMES, PLANTED = .80, 24, .46; print("STRIDE %.2f m/s" % (STEP / (PLANTED * FRAMES / FPS)))
def walk(t):
    a = t * math.tau; b = math.cos(2 * a - 1.0); sw = math.cos(a)            # the left foot lands at t = 0
    p = {"move hips": (.055 * math.sin(a), 0, -.07 - .025 * b), "hips": (3, 4 * math.sin(a), 9 * sw), "chest": (7 + 2 * math.sin(2 * a - .5), -7 * math.sin(a), -17 * sw), "crown": (-2 + 3 * math.sin(2 * a - 1.6), 5 * math.sin(a - 2.4), 0), "jaw": (3 + 3 * math.sin(2 * a), 0, 0),
         **arms(-8 + 28 * sw, 0, 2, -14 + 8 * math.cos(a - .8), -10 + 10 * math.cos(a - 1.4), (-8 - 28 * sw, 0, 2, -14 - 8 * math.cos(a - .8), -10 - 10 * math.cos(a - 1.4)))}
    for n, ph in (("KL", 0), ("KR", .5)):
        u = (t + ph) % 1
        if u < PLANTED: w = u / PLANTED; p[n] = (0, STEP * (w - .5), 0, 14 * max(0, w - .7) / .3)
        else: w = (u - PLANTED) / (1 - PLANTED); p[n] = (0, STEP * (.5 - w * w * (3 - 2 * w)), .14 * math.sin(math.pi * w), 14 * (1 - w) ** 2 - 16 * w * w * (1 - w))
    return p
JAW = lambda d: {"jaw": (d, 0, 0)}
SLAM = {"move hips": (0, -.28, -.21), "hips": (15, 0, 0), "chest": (31, 0, 0), "crown": (-29, 0, 0), **arms(-38, 0, -10, -16, -20), **JAW(16), "KL": (0, -.40, 0, 0), "KR": (0, 0, 0, 0)}
UP = {"move hips": (0, .07, -.04), "hips": (-5, 0, 0), "chest": (-14, 0, 0), **arms(-172, 0, -6, -16, -14), **JAW(8)}
attack = [(0, idle(0)), (5, {"move hips": (0, .02, -.09), "hips": (4, 0, 0), "chest": (6, 0, 0), **arms(-50, 0, 8, -34, -20), "lid.L": (.25,), "lid.R": (.25,)}), (11, UP), (14, {**UP, "chest": (-18, 0, 0), "move hips": (0, .08, -.03), **arms(-180, 0, -6, -22, -20), **JAW(18), "KL": (0, -.14, .10, 0)}), (16, {"move hips": (0, -.10, -.08), "hips": (6, 0, 0), "chest": (6, 0, 0), **arms(-132, 0, -8, -20, -10), **JAW(18), "KL": (0, -.34, .06, 0)}),
          (18, SLAM), (20, {**SLAM, "move hips": (0, -.28, -.19), "chest": (28, 0, 0)}), (24, {**SLAM, "move hips": (0, -.27, -.20), "chest": (29, 0, 0)}), (30, {"move hips": (0, -.14, -.06), "hips": (6, 0, 0), "chest": (10, 0, 0), **arms(-34, 0, 2, -14, -6), **JAW(4), "KL": (0, -.18, .07, 0)}), (37, idle(0))]
hurt = [(0, idle(0)), (3, {"move hips": (0, .10, -.05), "hips": (-5, 0, 4), "chest": (-13, 5, 12), **arms(-30, 0, 20, -30, -20, (-12, 0, 26, -34, -16)), **JAW(20), "lid.L": (.9,), "lid.R": (.9,)}), (8, {"move hips": (0, .04, -.05), "chest": (5, -1, 3), **arms(4, 0, 4, -8, 0), **JAW(5), "lid.L": (.3,), "lid.R": (.3,)}), (15, idle(0))]
DOWN = arms(14, 0, 24, 17, 0, (12, 0, 34, 18, 0))
FALLEN = {"root": (-77, 0, 10), "move root": (0, .25, .27), "hips": (0, 0, 0), "chest": (-3, 0, 4), "crown": (4, 0, 0), **DOWN, **JAW(12), **SHUT, "KL": (0, -.10, .05, 14), "KR": (.03, .03, .10, 24)}
death = [(0, idle(0)), (4, {"move hips": (0, .06, -.04), "hips": (-3, 0, 0), "chest": (-10, 0, 6), "crown": (-4, 0, 0), **arms(-40, 0, 26, -26, -20), **JAW(20), "lid.L": (.4,), "lid.R": (.4,)}), (10, {"root": (-9, 0, 2), "move hips": (0, .02, -.03), "chest": (-4, 0, 2), **arms(-62, 0, 34, -20, -20), **JAW(14), "lid.L": (.7,), "lid.R": (.7,)}),
         (16, {"root": (-38, 0, 6), "move root": (0, .10, .08), "chest": (2, 0, 2), "crown": (6, 0, 0), **arms(-70, 0, 30, -14, -10), **JAW(10), **SHUT, "KL": (0, -.06, .03, 6), "KR": (0, .02, .05, 10)}), (20, {**FALLEN, "root": (-81, 0, 10), **arms(-50, 0, 28, -14, -10)}), (23, {**FALLEN, "root": (-72, 0, 10), **arms(-6, 0, 26, 4, -4)}),
         (26, {**FALLEN, **DOWN}), (28, {**FALLEN, **arms(4, 0, 24, 8, -8, (3, 0, 34, 10, -8))}), (31, FALLEN), (36, FALLEN)]      # the arms fall after the trunk and bounce once
finish("Treant", parts, rig, {"Idle": (75, idle), "Walk": (FRAMES, walk), "Attack": attack, "Hit": hurt, "Death": death}, OUT, {"Skin": {"rough": .95}, "Leaves": {"rough": .85}, "Eye": {"rough": .3, "relief": False}}, size=768)
