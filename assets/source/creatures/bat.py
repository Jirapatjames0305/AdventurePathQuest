"""Bat and Cave Bat: a ball of fur with big ears, and thin wings held between real finger bones."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
OUT, *variant = start(); CAVE = "cave_bat" in variant
FUR, DARK, LIGHT, SKIN, BONE, PINK = map(rgb, ("8478b8", "544a88", "cfc6ee", "a487cc", "5d5194", "e79cc4") if CAVE else ("80593c", "472e22", "c79e74", "9a604a", "4c3127", "e59084"))
IRIS = ("2fd0c8", "086a78") if CAVE else ("ffdc55", "ea9012"); GUMS, NOSE, IVORY = rgb("5a1626"), rgb("3a2430"), rgb("fff6e4")
s = Sculpt((0, -.50, .98), (.42, .34, 2.14), .0048)
s.add(ball((0, .06, 1.30), (.205, .185, .225)), "body"); s.add(ball((0, -.085, 1.56), (.265, .235, .225)), "body", .07); s.add(ball((.13, -.17, 1.49), (.12, .12, .1)), "body", .05)
s.add(ball((0, -.315, 1.485), (.088, .072, .058)), "face", .045); s.add(ball((0, -.275, 1.41), (.088, .078, .04)), "face", .03); s.add(ball((0, -.382, 1.515), (.032, .02, .021)), "nose", .012)
s.cut(ball((0, -.36, 1.436), (.068, .075, .021)), .008, "mouth"); s.cut(tube([(.04, -.37, 1.437, .017), (.075, -.335, 1.45, .012), (.105, -.29, 1.475, .004)]), .008, "mouth")
s.add(tube([(.12, -.06, 1.70, .05, .075), (.165, -.055, 1.80, .042, .1), (.215, -.05, 1.92, .032, .082), (.262, -.045, 2.05, .012, .016)]), "ear", .035)
s.cut(tube([(.142, -.115, 1.755, .04, .042), (.17, -.108, 1.82, .042, .067), (.213, -.095, 1.92, .036, .054), (.25, -.075, 2.01, .012, .012)]), .012)
EYE, LOOK, R = (.108, -.262, 1.572), (.34, -.93, .06), .074; socket(s, EYE, R, LOOK, "lid", 1.05, .72, 17, 1.13)
s.add(tube([(.085, .03, 1.13, .045), (.09, -.01, 1.05, .024), (.09, -.045, 1.02, .022)]), "foot", .04)
def region(p, n, tag):
    x, y, z = abs(p[0]), p[1], p[2]; side = np.sign(p[0])
    if tag != "body" or np.linalg.norm([x - EYE[0], y - EYE[1], z - EYE[2]]) < R * 1.5: return None
    if z > 1.74 and x < .07: return .13, .024, .05, (.15 * side, -.35, 1), .042                                # tuft on the crown
    if y < -.23 and z > 1.42 and x < .2: return None
    if x > .15 and 1.40 < z < 1.56 and y < .02: return .12, .025, .035, (.75 * side, .35, -.6), .042         # cheeks
    if z < 1.42 and y < -.02: return .105, .026, .03, (.12 * side, -.1, -1), .042                              # chest
    return (.10, .026, .016, (.25 * side, .55, -.6), .046)
s.fur(region, 3)
def paint(k):
    Q = k.at(); x, y, z = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]; x1, y1, z1 = np.abs(k.P[:, 0]), k.P[:, 1], k.P[:, 2]; T = k.tag
    c = mix(flat(FUR, len(z)), DARK, .85 * ease(1.62, 1.80, z)); c = mix(c, DARK, .5 * ease(.0, .2, y)); c = mix(c, LIGHT, .9 * ease(.02, -.10, y) * ease(1.44, 1.36, z))
    c = mix(c, LIGHT, .7 * ease(.1, .2, x) * ease(1.58, 1.46, z) * ease(.02, -.08, y)); c = c * k.lockshade(.76, 1.2, .97)
    f = T == "face"; c = mix(c, LIGHT, .8 * ease(-.24, -.32, y1) * ease(1.56, 1.5, z1) * ease(.16, .08, x1)); c = np.where((T == "mouth")[:, None], GUMS, c)
    c = np.where((T == "nose")[:, None], NOSE, c); ear = (T == "ear") * (k.lock < 0) * ease(1.68, 1.76, z1); c = mix(c, DARK, ear); c = mix(c, PINK, ear * ease(.35, .8, -k.N[:, 1]) * ease(2.04, 1.96, z1)); c = np.where((T == "foot")[:, None], mix(c, BONE, ease(1.14, 1.08, z1)), c)
    d = np.linalg.norm(k.P * [0, 1, 1] + np.abs(k.P) * [1, 0, 0] - EYE, axis=1); c = mix(c, DARK * .5, ease(R * 1.4, R * 1.15, d)); return c * (1 - .15 * ease(.3, .95, -k.N[:, 2]))[:, None]
def body_w(P): h = ease(1.36, 1.49, P[:, 2] - .25 * P[:, 1]); return {"head": h, "body": 1 - h}
def face_w(P): j = ease(1.449, 1.43, P[:, 2] - .25 * np.maximum(np.abs(P[:, 0]) - .04, 0)) * ease(-.24, -.31, P[:, 1]); return {"jaw": j, "head": 1 - j}
W = {"body": body_w, "face": face_w, "mouth": face_w, "nose": "head", "lid": "head", "ear": "ear*", "foot": "foot*"}
parts = [Skin("body", s, paint, W, 3850 if CAVE else 4100, focus=((0, -.3, 1.52), .34, .55), even=5, ease_w=3)]; axes = {}

# Wings are laid out flat, u away from the body and v towards the leading edge, then tilted.
UP, N = np.array([0, -.62, .785]), np.array([0, -.785, -.62])
def lay(uv, i=1): uv = np.asarray(uv, float); return uv[..., :1] * [i, 0, 0] + uv[..., 1:2] * UP + (uv[..., 2:3] * N if uv.shape[-1] > 2 else 0) + [0, .05, 1.42]
S, E, H = (.13, .04), (.35, -.03), (.50, .20); HIP = (.10, -.31)
RAYS = {"f1": (H, (.74, .31), (.97, .20)), "f2": (H, (.735, .10), (.885, -.14)), "f3": (H, (.60, -.09), (.645, -.36))}
def ray(name, t): r = spline(RAYS[name], 12); j = np.linspace(0, 1, len(r)); return np.stack([np.interp(t, j, r[:, a]) for a in (0, 1)], -1)
def ray_w(name, t): b = ease(.38, .62, t); return {name + "a*": 1 - b, name + "b*": b}
def patch(edge0, side_a, side_b, dip, sag, edge_w=None):
    """Skin between two sides that start on edge0; the free edge is scalloped by dip. s runs outwards, t across."""
    def at(s, t):
        q = s * (1 - dip * 4 * t * (1 - t)); a, b = side_a[0](q), side_b[0](q); a0, b0 = side_a[0](0 * q), side_b[0](0 * q); p = a + (b - a) * t[..., None] + (1 - q)[..., None] * (edge0(t) - a0 - (b0 - a0) * t[..., None])
        return np.concatenate([p, (sag * np.sin(np.pi * t) * np.sin(np.pi * np.clip(s, 0, 1) * .8))[..., None]], -1)
    def weights(s, t):
        q = s * (1 - dip * 4 * t * (1 - t)); out = {}
        for side, m in ((side_a, 1 - t), (side_b, t)):
            for b, w in side[1](q).items(): out[b] = out.get(b, 0) + w * m
        if edge_w:                                   # along the arm the skin belongs to the arm
            e = (1 - q) ** 1.5 * np.clip(6 * np.minimum(t, 1 - t), 0, 1); out = {b: w * (1 - e) for b, w in out.items()}
            for b, w in edge_w(t).items(): out[b] = out.get(b, 0) + w * e
        return out
    return at, weights
def same(p): return lambda t: np.broadcast_to(np.asarray(p, float), t.shape + (2,))
finger = lambda n: (lambda t: ray(n, t), lambda t: ray_w(n, t))
def arm_line(t): return np.stack([np.interp(t, [0, .5, 1], [H[a], E[a], S[a]]) for a in (0, 1)], -1)
flank = (lambda t: np.array(S) + (np.array(HIP) - S) * t[..., None], lambda t: {"body": 1 + 0 * t})
PATCHES = {"tip": patch(same(H), finger("f1"), finger("f2"), .20, .03), "mid": patch(same(H), finger("f2"), finger("f3"), .22, .035), "in": patch(arm_line, finger("f3"), flank, .20, .045, lambda t: {"fore*": 1 - ease(.42, .58, t), "arm*": ease(.42, .58, t)}),
           "front": patch(lambda t: np.array(H) + (np.array(E) - H) * t[..., None], (lambda q: np.array(H) + (np.array(S) - H) * q[..., None] * 1., lambda q: {"fore*": 1 - q, "arm*": q}), (lambda q: np.array(E) + (np.array(S) - E) * q[..., None], lambda q: {"fore*": .5 * (1 - q), "arm*": .5 + .5 * q}), 0, .0)}
def membrane(name, i, tag):
    at, wts = PATCHES[name]; near = [None]
    def grid(ns, nt):
        s_, t_ = np.meshgrid(np.linspace(.0, 1, ns), np.linspace(0, 1, nt), indexing="ij"); s_, t_ = s_.ravel(), t_.ravel(); p = at(s_, t_); thin = .005 * np.sin(np.pi * np.clip(t_, 0, 1)) ** .5 * np.clip((1 - s_) * 5, .15, 1); P, F = [], []
        for side in (1, -1): q = p.copy(); q[:, 2] += side * thin; P.append(lay(q, i))
        n = ns * nt; quad_ = [(a * nt + b, a * nt + b + 1, (a + 1) * nt + b + 1, (a + 1) * nt + b) for a in range(ns - 1) for b in range(nt - 1)]
        c = (P[0][quad_[len(quad_) // 2][1]] - P[0][quad_[len(quad_) // 2][0]]); d = P[0][quad_[len(quad_) // 2][3]] - P[0][quad_[len(quad_) // 2][0]]; flip = np.cross(c, d) @ N < 0
        F = [f[::-1] if flip else f for f in quad_] + [tuple(v + n for v in (f if flip else f[::-1])) for f in quad_]; return np.vstack(P), F, np.r_[s_, s_], np.r_[t_, t_]
    lo = grid(8, 7) if name != "front" else grid(4, 3); hi = grid(40, 36); s_, t_ = hi[2], hi[3]
    edge = np.minimum(t_, 1 - t_) * (.25 + s_); vein = np.maximum(0, 1 - np.abs(np.abs(t_ - .5) - .17 - .05 * np.sin(s_ * 7)) / .022) * ease(.2, .5, s_)
    c = mix(flat(SKIN, len(s_)), BONE, .75 * ease(.16, .0, edge)); c = mix(c, LIGHT, .35 * ease(.25, .5, edge) * ease(.2, .8, s_)); c = mix(c, BONE, .3 * vein); c = mix(c, BONE, .7 * ease(.9, 1, s_) + .5 * (name in ("in",)) * ease(.75, 1, t_))
    w = wts(lo[2], lo[3]); parts.append(Hard("skin_" + name + tag, lo[0], lo[1], None, lambda P, w=w: w, high=(hi[0], hi[1], c)))
for i, n in ((1, "L"), (-1, "R")):
    m = np.array([i, 1, 1]); parts.append(eye("eye" + n, np.array(EYE) * m, R, LOOK * m, "head", IRIS, (33, 72), glint=(.42, .46))); q, axes["lid." + n] = lid("lid" + n, np.array(EYE) * m, R, LOOK * m, DARK, "lid." + n, 41); parts.append(q)
    for name in PATCHES: membrane(name, i, n)
    limb = lambda name, pts, rs, w, sides=6, k=2: parts.append(horn(name + n, [(*lay((*p, 0), i), r) for p, r in zip(pts, rs)], [FUR * .8, BONE, BONE], w, sides, k=k))
    limb("arm", [(.08, .03), S, (.25, .0), E, (.42, .08), H], [.05, .044, .033, .03, .025, .026], (["arm*", "fore*"], .04), 7)
    for f, pts in RAYS.items(): limb(f, spline(pts, 3), [.019, .017, .015, .014, .011, .008, .003], ([f + "a*", f + "b*"], .06), 5, 1)
    parts.append(horn("thumb" + n, [(*lay((*p, -.006), i), r) for p, r in (((.495, .20), .02), ((.50, .275), .016), ((.535, .32), .003))], [BONE, IVORY, IVORY], "fore*", 5, k=2))
    parts.append(horn("fang" + n, [(i * .040, -.368, 1.462, .015), (i * .040, -.380, 1.43, .012), (i * .037, -.376, 1.392, .002)], [IVORY], "head", 5, k=2))
    parts += [horn("claw%d%s" % (j, n), [(i * .09 + j * .02, -.05, 1.018, .011), (i * .09 + j * .026, -.085, 1.012, .009), (i * .09 + j * .028, -.10, .985, .002)], [BONE, IVORY], "foot*", 4, k=1) for j in (-1, 0, 1)]
if CAVE:
    ICE = [rgb("2f8fd8"), rgb("9ff4ff")]
    for j, (b, w, L, r) in enumerate((((0, -.05, 1.75), (0, -.05, 1), .32, .046), ((.06, -.03, 1.74), (.36, .0, 1), .21, .034), ((-.06, -.03, 1.74), (-.4, .0, 1), .19, .033), ((0, .22, 1.40), (0, 1, .9), .12, .036), ((.07, .21, 1.33), (.5, 1, .6), .09, .028), ((-.07, .21, 1.34), (-.5, 1, .6), .095, .028))): parts.append(gem("gem%d" % j, b, w, L, r, ICE, "head" if j < 3 else "body", spin=j))
    for i, n in ((1, "L"), (-1, "R")):
        for j, (uv, w, L, r) in enumerate((((.49, .20), (-.25, 1), .17, .030), ((.455, .165), (-.7, 1), .12, .024))): parts.append(gem("wrist%d%s" % (j, n), lay(uv, i), lay(w, i) - lay((0, 0), i), L, r, ICE, "fore*", spin=j))
P3 = lambda uv, i: tuple(lay(uv, i)); B = {"root": ((0, 0, 0), (0, 0, .3), None), "body": ((0, .06, 1.34), (0, .06, 1.5), "root"), "head": ((0, .0, 1.46), (0, -.02, 1.7), "body"), "jaw": ((0, -.24, 1.45), (0, -.37, 1.42), "head")}
for i, n in ((1, "L"), (-1, "R")):
    B.update({"lid." + n: ((i * EYE[0], *EYE[1:]), (i * EYE[0], EYE[1], EYE[2] + .06), "head"), "ear" + n: ((i * .13, -.06, 1.72), (i * .25, -.05, 2.03), "head"), "foot" + n: ((i * .085, .03, 1.13), (i * .09, -.03, 1.03), "body"), "arm" + n: (P3(S, i), P3(E, i), "body"), "fore" + n: (P3(E, i), P3(H, i), "arm" + n)})
    for f, (a, b, c) in RAYS.items(): B[f + "a" + n] = (P3(a, i), P3(b, i), "fore" + n); B[f + "b" + n] = (P3(b, i), P3(c, i), f + "a" + n)
rig = Rig(B, springs=(("earL", {"head": -1, "body": -1}, 20, .28, .7, 22), ("earR", {"head": -1, "body": -1}, 17, .28, .7, 22), ("footL", {"body": -1, "move body": .5}, 13, .25, 1, 26), ("footR", {"body": -1, "move body": .5}, 11, .25, 1, 26)), axes=axes, ground=False)

# "wing.L": (raised, folded 0..1, tilted, tips bent) in degrees, becomes the turns of eight bones.
plain = kit.apply
def spin(axis, deg): return Matrix.Rotation(math.radians(deg), 4, V(axis))
def apply(arm, rest, rig_, pose, frame):
    pose = dict(pose); droop = pose.pop("droop", (0,))[0]; pose.update({n: (.93 * pose.get(n, (0,))[0],) for n in SHUT})
    for i, n in ((1, "L"), (-1, "R")):
        up, fold, tilt, bend = pose.pop("wing." + n, (0, 0, 0, 0)); flat_ = lambda d: spin(N, d * i); lift = lambda d: spin((0, 1, 0), -d * i); deg = lambda m: tuple(math.degrees(a) for a in m.to_euler("XYZ"))
        pose["arm" + n] = deg(spin((0, 0, 1), droop * i) @ lift(up) @ spin((1, 0, 0), tilt) @ flat_(-34 * fold)); pose["fore" + n] = deg(lift(up * .15 + bend * .3) @ flat_(62 * fold))
        for f, a, b in (("f1", -92, -14), ("f2", -62, 0), ("f3", -34, 6)): pose[f + "a" + n] = deg(lift(bend * .5) @ flat_(a * fold)); pose[f + "b" + n] = deg(lift(bend * .8) @ flat_(b * fold))
    plain(arm, rest, rig_, pose, frame)
kit.apply = apply
glow_animate = kit.animate
def animate(arm, body, rig_, clips_):
    t = bpy.data.materials["Eye"].node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); t.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .3 if CAVE else .55; glow_animate(arm, body, rig_, clips_)
kit.animate = animate
def wings(*w, r=None): return {"wing.L": w, "wing.R": r or w}
def beat(t, flaps, amp, mid):
    a = t * math.tau * flaps      # the wing goes down in the first half, spread, and comes up folded
    return a, wings(mid + amp * math.cos(a), .06 + .6 * max(0, math.sin(a - math.pi + .2)), 10 * math.sin(a), 24 * math.sin(a))
def idle(t):
    a, p = beat(t, 3, 40, 8); s1 = math.sin(t * math.tau); blink = max(0, 1 - abs(t - .4) / .045)
    return {**p, "move body": (.02 * s1, 0, .045 * math.sin(a - .5) + .03 * s1), "body": (3 * math.sin(a), 0, 3 * s1), "head": (-2 * math.sin(a - .4), 5 * math.sin(t * math.tau + 1), 0), "earL": (5 * math.sin(a - 1), 0, 0), "earR": (5 * math.sin(a - 1.2), 0, 0), "footL": (10 * math.sin(a - 1), 0, 0), "footR": (10 * math.sin(a - 1.4), 0, 0), "lid.L": (blink,), "lid.R": (blink,)}
def walk(t):
    a, p = beat(t, 2, 46, 8)
    return {**p, "move body": (0, 0, .06 * math.sin(a - .5)), "body": (24 + 4 * math.sin(a), 3 * math.sin(t * math.tau), 0), "head": (-20 - 3 * math.sin(a - .4), 0, 0), "earL": (-14 + 6 * math.sin(a - 1), 0, 0), "earR": (-14 + 6 * math.sin(a - 1.2), 0, 0), "footL": (24 + 8 * math.sin(a - 1), 0, 0), "footR": (24 + 8 * math.sin(a - 1.4), 0, 0)}
print("STRIDE 3.20 m/s")
START = {k: v for k, v in idle(0).items() if k[:4] == "wing" or k[:4] == "move"}
JAW = lambda d: {"jaw": (d, 0, 0)}
bite = [(0, START), (4, {"move body": (0, .10, .05), "body": (-10, 0, 0), "head": (6, 0, 0), **wings(-30, .05, 0, 10), **JAW(4)}), (9, {"move body": (0, .24, .22), "body": (-24, 0, 0), "head": (16, 0, 0), **wings(58, .15, -8, -12), **JAW(14)}), (13, {"move body": (0, .20, .20), "body": (-6, 0, 0), "head": (2, 0, 0), **wings(66, .25, -10, 8), **JAW(34)}),
        (16, {"move body": (0, -.48, -.10), "body": (40, 0, 0), "head": (-44, 0, 0), "footL": (-50, 0, 0), "footR": (-50, 0, 0), **wings(40, .18, -62, 6), "droop": (12,), **JAW(38)}), (18, {"move body": (0, -.95, -.30), "body": (26, 0, 0), "head": (-14, 0, 0), "footL": (-60, 0, 0), "footR": (-60, 0, 0), **wings(26, .06, -52, 6), "droop": (16,), **JAW(4), "lid.L": (.35,), "lid.R": (.35,)}),
        (20, {"move body": (0, -.90, -.30), "body": (18, 0, 0), "head": (-4, 0, 10), "footL": (-40, 0, 0), "footR": (-40, 0, 0), **wings(6, .06, -40, 10), "droop": (12,), **JAW(0)}), (25, {"move body": (0, -.46, -.02), "body": (-10, 0, 0), "head": (4, 0, 0), **wings(-34, .05, 0, 12), **JAW(6)}), (29, {"move body": (0, -.13, .04), **wings(20, .5, 0, -14)}), (34, START)]
hurt = [(0, START), (3, {"move body": (0, .16, .03), "body": (-22, 8, 8), "head": (14, 14, 8), **wings(56, .55, -10, 10, r=(40, .7, -10, 10)), **JAW(24), "lid.L": (.95,), "lid.R": (.95,)}), (7, {"move body": (0, .07, -.05), "body": (4, -4, 2), "head": (4, 0, 0), **wings(-24, .08, 0, 10), "lid.L": (.3,), "lid.R": (.3,)}), (13, START)]
DEAD = {"move body": (0, .10, -1.13), "body": (-84, 0, 24), "head": (-4, 24, 0), **wings(-14, .04, -38, 0, r=(4, .2, -38, 0)), "droop": (13,), "earL": (-44, 10, 0), "earR": (-36, -6, 0), "footL": (-30, 0, 0), "footR": (-10, 0, 0), **JAW(12), **SHUT}
dead = [(0, START), (4, {"move body": (0, .16, .08), "body": (-30, 10, 6), "head": (16, 14, 0), **wings(60, .5, 0, 10), **JAW(26), "lid.L": (.5,), "lid.R": (.5,)}), (9, {"move body": (.0, .18, -.15), "body": (-52, 6, 16), "head": (14, 10, 0), **wings(62, .4, -10, 18), "droop": (-20,), **JAW(14), **SHUT}),
        (15, {**DEAD, "body": (-92, 0, 24), "head": (-16, 6, 0), **wings(30, .2, -30, 10), "droop": (-34,)}), (18, {**DEAD, "move body": (0, .10, -.99), "body": (-78, 0, 24), "head": (8, 14, 0), **wings(0, .1, -38, 0), "droop": (4,)}), (22, DEAD), (36, DEAD)]    # falls on its back and bounces once
finish("CaveBat" if CAVE else "Bat", parts, rig, {"Idle": (45, idle), "Walk": (16, walk), "Attack": bite, "Hit": hurt, "Death": dead}, OUT, {"Skin": {}, "Eye": {"rough": .3, "relief": False}, **({"Glow": {"rough": .25, "relief": False, "glow": (rgb("4fd8ff"), .5)}} if CAVE else {})})
