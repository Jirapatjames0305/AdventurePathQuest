"""The clips of the heroes -> assets/characters/hero/clips.glb: the skeleton of tailor.py and no mesh.
  Blender -b --factory-startup --python assets/source/heroes/bones.py
The moves are KayKit's (Adventurers, CC0). Every joint is turned as far from the T-pose as theirs is; the hips are then moved so that
the lowest point of our longer-legged body is as high above the ground as the lowest of theirs. What hangs or flies is worked out here,
frame by frame, and written into the clips: the game has nothing to compute."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from tailor import *
import tailor
# name -> how fast the hero moves in it (m/s, the wind in his cape), and the seconds the game gives it (its cloth swings at that pace; 0: as long as the clip is).
# * after the name: it goes round and round
CLIPS = {"2H_Ranged_Aiming*": (0, 0), "Idle*": (0, 0), "2H_Melee_Idle*": (0, 0), "Walking_A*": (2, 0), "Running_A*": (6, 0), "Running_B*": (6, 0), "1H_Melee_Attack_Slice_Horizontal": (0, .6), "1H_Melee_Attack_Stab": (4, .5),
         "2H_Melee_Attack_Chop": (0, .9), "2H_Melee_Attack_Spin": (0, .6), "2H_Melee_Attack_Spinning": (0, .6), "Dualwield_Melee_Attack_Chop": (0, .6), "Block_Attack": (0, .5), "Spellcast_Shoot": (0, .6),
         "Spellcast_Long": (0, 1.1), "Throw": (0, .6), "Dodge_Forward": (7, .35), "Dodge_Backward": (-7, .4), "Jump_Full_Short": (0, .5), "Cheer": (0, 0), "Death_A": (0, 0), "Sit_Floor_Idle*": (0, 0)}
# Shots with the bow, made here: how high he aims, how far the bow is tipped over (degrees)
SHOTS = {"Bow_Shoot": (0, 8), "Bow_Fan": (0, 62), "Bow_Up": (52, 5)}
STANDS = {"Idle_Staff": (".r", -1, (.22, .05, -.97), (.30, -.86, -.42), (0, .06, 1)), "Idle_Bow": (".l", 1, (.26, .16, -.95), (.24, -.46, -.86), (.10, -.80, .55))}      # see stand()
CLIPS.update({n + "*": (0, 0) for n in STANDS})
CLIPS.update({n: (0, s) for n, s in zip(SHOTS, (.7, .6, 1.0))}); RELEASE = .45      # the part of a shot at which the string is let go
# KayKit's heroes are stout and hold their arms away from the belly; ours hang: what is left of the arms' reach to the side (upper, lower) and of the upper arm's to the back
RELAX = {"Idle": (.20, .24, .5), "2H_Melee_Idle": (.5, .5, 1), "Walking_A": (.45, .40, 1), "Running_A": (.62, .55, 1), "Running_B": (.62, .55, 1)}
FPS = 30
KAYKIT = os.path.join(HERE, "..", "..", "characters", "kaykit_adventurers", "Knight.glb")
LEGS = rest("upperleg.l").z / .52        # our hip joint above the ground, and KayKit's
JUMP = .7 / .85         # the scales in the game, KayKit's and ours: a jump stays as high as it was
BONES = [n + s for n in JOINTS for s in ((".l", ".r") if sided(n) else ("",))]
REST = {b: rest(b) for b in BONES}
def parent(b): n, _, s = b.partition("."); up = JOINTS[n][1]; return up and (up + "." + s if sided(up) else up)

# ---------- KayKit's clips: turns away from the T-pose ----------
def read():
    bpy.context.scene.render.fps = FPS; bpy.ops.import_scene.gltf(filepath=KAYKIT); arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    skin = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() == arm and not o.parent_type == "BONE"]; rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}; out = {}
    for name in [n for n in CLIPS if n not in SHOTS and n.rstrip("*") not in STANDS]:
        act = bpy.data.actions[name.rstrip("*")]; arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; frames = []
        for t in arm.animation_data.nla_tracks: t.mute = True
        for f in range(round(act.frame_range[0]), round(act.frame_range[1]) + 1):
            bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); low = 9
            for o in skin: e = o.evaluated_get(dg); P = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get("co", P); m = np.array(e.matrix_world); low = min(low, (P.reshape(-1, 3) @ m[2, :3] + m[2, 3]).min())
            R = {b: (arm.pose.bones[b].matrix @ rest[b].inverted()).to_3x3() for b in BONES if b in rest}
            frames.append((R, arm.pose.bones["hips"].matrix.translation - rest["hips"].translation, float(low)))
        if name.rstrip("*") in RELAX: relax(frames, *RELAX[name.rstrip("*")], name.startswith("Idle"))
        out[name] = frames
    for name, how in STANDS.items(): out[name + "*"] = stand(out["Idle*"], *how)
    aim = out.pop("2H_Ranged_Aiming*")[24][0]
    for name, (high, tip) in SHOTS.items(): out[name] = shot(out["Idle_Bow*"][0][0], aim, high, tip)
    return out
def relax(frames, upper, lower, back, idle):
    for R, *_ in frames:
        C = R["chest"].copy()
        for s, x in ((".l", 1), (".r", -1)):
            for b, k in (("upperarm", upper), ("lowerarm", lower)):
                d = C.transposed() @ (R[b + s] @ V((x, 0, 0))); e = V((d.x * k, d.y * (back if b == "upperarm" else 1), d.z)); R[b + s] = C @ d.rotation_difference(e).to_matrix() @ C.transposed() @ R[b + s]
            if idle:       # weapons point down a little
                for b in ("hand", "handslot"): R[b + s] = C @ turn(x=34).to_3x3() @ C.transposed() @ R[b + s]
def stand(frames, s, x, upper, lower, grip):
    """Standing with one arm held another way. upper, lower: where the arm's two halves point; grip: where the front of the fist points. All seen from the chest, for the left side."""
    out = []
    for R, *more in frames:
        R = {k: m.copy() for k, m in R.items()}; C = R["chest"]; a, b, g = (C @ V((q[0] * x, q[1], q[2])).normalized() for q in (upper, lower, grip))
        for n, d in (("upperarm", a), ("lowerarm", b)): R[n + s] = (R[n + s] @ V((x, 0, 0))).rotation_difference(d).to_matrix() @ R[n + s]
        R["hand" + s] = frame(b * x, -g); w = (b * x - g * g.dot(b * x)).normalized(); R["handslot" + s] = Matrix((w, -g, w.cross(-g))).transposed(); out.append((R, *more))
    return out

# ---------- shooting ----------
def frame(x, y):
    """The turn that brings +X to x and +Y as near to y as it can."""
    x = x.normalized(); y = (y - x * x.dot(y)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
def reach(root, goal, a, b, pole, x):
    """Two bones a and b long, from root to goal, the elbow towards pole -> their turns. x: 1 for the left arm."""
    d = goal - root; L = min(d.length, (a + b) * .998); d.normalize(); q = (a * a - b * b + L * L) / (2 * L); w = (pole - d * d.dot(pole)).normalized(); elbow = root + d * q + w * math.sqrt(max(a * a - q * q, 0)); end = root + d * L
    def along(v): v = v.normalized(); n = v.cross(w); return frame(v * x, n.cross(v) if n.length > .1 else V((0, 1, 0)))
    return along(elbow - root), along(end - elbow)
def shot(idle, legs, high, tip, n=27):
    """Reach over the shoulder, nock, draw, let go, and back to standing. Returns frames like read()'s; the fourth value is where string and arrow are."""
    frames = []; way = V((0, -math.cos(math.radians(high)), math.sin(math.radians(high)))); over = Matrix.Rotation(math.radians(tip), 3, way); up = over @ V((0, 0, 1)); up = (up - way * up.dot(way)).normalized(); long = [(REST[b] - REST[a]).length for a, b in (("upperarm.l", "lowerarm.l"), ("lowerarm.l", "hand.l"), ("hand.l", "handslot.l"))]
    for i in range(n):
        t = i / (n - 1); on = ease(0, .16, t) * (1 - ease(.72, 1, t)); R = {}
        for b in legs: R[b] = idle[b].to_quaternion().slerp(legs[b].to_quaternion(), on).to_matrix() if b in idle else legs[b]
        lean = turn(x=0).to_3x3() if not high else Matrix.Rotation(math.radians(-high * .35), 3, V((1, 0, 0)))
        for b, yaw in (("spine", -58), ("chest", -72)): R[b] = idle[b].to_quaternion().slerp((lean @ turn(z=yaw).to_3x3()).to_quaternion(), on).to_matrix()
        R["head"] = idle["head"].to_quaternion().slerp((Matrix.Rotation(math.radians(-high * .7), 3, V((1, 0, 0))) @ turn(z=-10).to_3x3()).to_quaternion(), on).to_matrix()
        M = place(R, REST["hips"]); L, S = M["chest"] @ REST["upperarm.l"], M["chest"] @ REST["upperarm.r"]
        hand = frame(way, -up); gripped = REST["handslot.l"] - REST["hand.l"]; wrist = L + way * (sum(long[:2]) * .985) - V((0, 0, .02)); bow = wrist + hand @ gripped
        a, b = reach(L, wrist, long[0], long[1], V((0, .2, -1)), 1); left = {"upperarm.l": a, "lowerarm.l": b, "hand.l": hand, "handslot.l": hand}
        # the right hand: quiver -> string -> cheek. The arrow lies on the fist, not in the arm
        quiver = M["chest"] @ REST["arrow"]; nocked = bow - way * STRING * HELD + up * .064; pulled = bow - way * .47 + up * .02;
        draw = ease(.32, RELEASE - .03, t); fetch = ease(.17, .30, t)
        pinch = quiver.lerp(nocked, fetch) + V((0, 0, .10 * math.sin(math.pi * fetch))) if t < .31 else nocked.lerp(pulled, draw); after = ease(RELEASE, RELEASE + .10, t); pinch = pinch if t <= RELEASE else pulled - way * .10 * after + up * .02 * after
        point = (M["chest"].to_3x3() @ ARROW_WAY).lerp((bow + up * .064 - pinch).normalized() if fetch == 1 and t <= RELEASE else way, fetch).normalized(); fingers = frame(-point, -up) if fetch > .5 else frame(-(M["chest"].to_3x3() @ V((0, .55, .25))).lerp(way, fetch * 2), -up)
        wrist = pinch - fingers @ (REST["handslot.r"] - REST["hand.r"]); a, b = reach(S, wrist, long[0], long[1], M["chest"].to_3x3() @ V((-1, .25, .35)), -1); right = {"upperarm.r": a, "lowerarm.r": b, "hand.r": fingers, "handslot.r": fingers}
        for b, q in {**left, **right}.items(): R[b] = idle[b].to_quaternion().slerp(q.to_quaternion(), on).to_matrix()
        held = {}
        if .17 <= t <= RELEASE: held["arrow"] = (pinch, ARROW_WAY.rotation_difference(point).to_matrix())
        if .31 <= t <= RELEASE: held["string.l"] = (pinch, None)
        frames.append((R, V(), 0.0, held))
    return frames

# ---------- our body in such a pose ----------
def place(R, at):
    """Turns of the bones and the place of the hips -> matrix of each bone. A bone without a turn goes along with its parent."""
    M = {}
    for b in BONES:
        up = parent(b); q = M[up] @ REST[b] if up else at
        turned = R[b] if b in R else (M[up].to_3x3() if up else Matrix.Identity(3))
        M[b] = Matrix.Translation(q) @ turned.to_4x4() @ Matrix.Translation(-REST[b])
    return M
class Skinned:
    """The bare skin, to find its lowest point."""
    def __init__(s, body):
        P = [p for p in body.P]; s.P = np.array([[*grown(p), 1] for p in P]); s.W = np.zeros((len(P), len(BONES)))
        for i, p in enumerate(P):
            for n, w in weigh(p, None).items(): s.W[i, BONES.index(n)] = w
    def points(s, M, pick): return np.einsum("ij,jkl,il->ik", s.W[pick], np.array([M[b] for b in BONES]), s.P[pick])[:, :3]
    def heights(s, M): Z = np.array([M[b][2][:] for b in BONES]); return ((s.P @ Z.T) * s.W).sum(1)
    def near(s, M):
        """What cloth has to pass: every third point of the legs, and the hands."""
        if not hasattr(s, "legs"): g = lambda *n: s.W[:, [BONES.index(b + e) for b in n for e in (".l", ".r")]].sum(1) > .5; s.legs, s.hands = np.flatnonzero(g("upperleg", "lowerleg", "foot"))[::3], np.flatnonzero(g("hand"))[::3]
        return {"legs": s.points(M, s.legs), "hands": s.points(M, s.hands)}
    def low(s, M): return float(s.heights(M).min())
    def lie(s, R, at):
        """A hero on his back is turned about his feet until his back or head touches the ground too: our legs are longer than KayKit's."""
        w = ease(.35, .75, 1 - (R["chest"] @ V((0, 0, 1))).z)
        if not w: return R, at
        top, a, b = s.P[:, 2] > .75, -35.0, 35.0
        def gap(q): h = s.heights(place({k: tilt(q) @ m for k, m in R.items()}, at)); return h[top].min() - h[~top].min()
        tilt = lambda q: turn(x=q).to_3x3(); down = gap(a) > gap(b)
        for _ in range(12): m = (a + b) / 2; a, b = (m, b) if (gap(m) > 0) == down else (a, m)
        return {k: tilt(a * w) @ m for k, m in R.items()}, at

# ---------- what hangs ----------
# chain -> its bones, the end of the last one, how strongly it keeps its shape, how much of its weight and of the wind it feels, the side of the body it stays on (1 behind, -1 in front)
CHAINS = {"apron": (("apron1", "apron2"), (0, -.27, .30), .04, 1.0, .35, -1), "train": (("train1", "train2"), (0, .28, .30), .04, 1.0, .7, 1),
          "cape": (("cape1", "cape2", "cape3"), (0, .335, .28), .05, 1.0, 1.0, 1), "scarf": (("scarf1", "scarf2"), (-.74, .44, 1.36), .10, .35, .8, 0), "plume": (("plume",), (0, .25, 2.62), .45, .25, .6, 0)}
ROBE = .08              # a robe stands off this much from its middle line
FAST, PUSH = 3.6, .035  # the most cloth moves by itself (m/s), and is pushed in one step (m)
CARRY = .85             # how much of the body's turning the cloth goes along with: in a whirl he would turn right through it
FLOOR = .05
REACH = 1.45            # the hems hang lower than the last bone ends
STEPS = 4               # per frame
def flat(M):
    """The way the hero faces, as a turn about the upright axis."""
    d = M.to_3x3() @ V((0, 1, 0)); return Matrix.Rotation(math.atan2(-d.x, d.y), 3, "Z") if math.hypot(d.x, d.y) > .3 else Matrix.Identity(3)
def solids(M, side):
    """Balls the cloth must not enter: (middle, radius)."""
    out = [(M[b] @ grown((0, 0, z)), r) for b, z, r in (("hips", .88, .185), ("spine", 1.05, .175), ("chest", 1.30, .185))]
    for s, x in ((".l", .115), (".r", -.115)):
        out += [(M["upperleg" + s] @ grown((x, 0, z)), r * SLIM + (.075 if side < 0 else 0)) for z, r in ((.74, .15), (.65, .145), (.56, .135))] + [(M["lowerleg" + s] @ grown((x, 0, z)), r * SLIM + (.075 if side < 0 else 0)) for z, r in ((.48, .125), (.40, .13), (.32, .13), (.24, .115), (.15, .11))]
        out.append((M["foot" + s] @ grown((x, .02 if side > 0 else -.08, .06)), .12))
    return out
def keep_out(p, q, balls, turn_, side):
    """Pushes the lower end q of a piece of cloth, held at p, out of all balls: to the back or front of hips turned by turn_."""
    inv = turn_.transposed(); a, b = inv @ p, inv @ q
    for _ in range(3):
        for c, r in balls:
            c = inv @ c
            for t in (.35, .7, 1.0):
                w = a.lerp(b, t); h = r * r - (w.z - c.z) ** 2
                if h > 0 and abs(w.x - c.x) < r + .25:
                    lack = side * (c.y - w.y) + math.sqrt(h)
                    if 0 < lack < .6: b.y += side * lack / t * .9
    return turn_ @ b
def cloth(poses, speed, loop, seconds):
    """Adds the turns of the chains to every pose [(R, M)]."""
    n = len(poses); dt = (seconds or (n - 1) / FPS) / (n - 1) / STEPS; pace = dt * 120; tour = [(i, k) for i in range(n - 1) for k in range(STEPS)] if loop else [(i, k) for i in range(n) for k in range(STEPS)]; rounds = 5 if loop else 1
    for name, (bones, end, stiff, weight, wind, side) in CHAINS.items():
        pts = [REST[b] for b in bones] + [grown(end, "plume" if name == "plume" else None)]; long = [(b - a).length for a, b in zip(pts, pts[1:])]; up = parent(bones[0]); P = old = was = None
        for lap in range(rounds):
            for i, k in ([(0, 0)] * 90 if lap == 0 else []) + tour:
                j = min(i + 1, n - 1); t = k / STEPS; A, B = poses[i][1], poses[j][1]
                def mid(b): return Matrix.LocRotScale(A[b].translation.lerp(B[b].translation, t), A[b].to_quaternion().slerp(B[b].to_quaternion(), t), None) if t else A[b]
                U = mid(up); balls = ([(x[0].lerp(y[0], t), x[1]) for x, y in zip(poses[i][2 + (side < 0)], poses[j][2 + (side < 0)])] if side else []); face = flat(mid("hips"))
                if name == "cape": balls += [(x.lerp(y, t) - face @ V((0, .25, 0)), .25 + ROBE) for x, y in zip(poses[i][4]["train"], poses[j][4]["train"])]      # and not the robe under it
                if P is None: P = [U @ p for p in pts]; old = [p.copy() for p in P]
                way = flat(U); q = Matrix.Identity(3) if was is None else Matrix.Identity(3).to_quaternion().slerp((way @ was.transposed()).to_quaternion(), CARRY).to_matrix(); c = U @ grown((0, 0, 1.2)); P, old, was = [c + q @ (p - c) for p in P], [c + q @ (p - c) for p in old], way
                T = U.to_3x3(); new = [U @ pts[0]]; phase = math.tau * (i + t) / max(n - 1, 1) * max(1, round((n - 1) / FPS * 2.2))
                for q in range(1, len(pts)):
                    v = (P[q] - old[q]) * .955 ** pace; v *= min(1, FAST * dt / max(v.length, 1e-9)); blow = face @ V((.18 * math.sin(phase + q), 1, .10 * math.sin(phase * 2 + 1.3 * q))) * speed * wind * 1.7
                    p = P[q] + v + (V((0, 0, -9.8 * weight)) + blow) * dt * dt; want = new[-1] + T @ (pts[q] - pts[q - 1]); p = p.lerp(want, 1 - (1 - stiff) ** pace); d = (p - new[-1]).normalized()
                    p = new[-1] + d * long[q - 1]
                    if side:
                        H = mid("hips").to_3x3(); push = keep_out(p=new[-1], q=p, balls=balls, turn_=H, side=side) - p if (H @ V((0, 0, 1))).z > .5 or side < 0 else V()
                        p += push * min(1, PUSH * pace / max(push.length, 1e-9)); d = (p - new[-1]).normalized(); drop = (new[-1].z - FLOOR) / (REACH if q == len(pts) - 1 else 1)
                        if d.z * long[q - 1] < -drop:        # lies on the ground: the end slides out until it is no lower
                            z = max(-1.0, min(1.0, -drop / long[q - 1])); f = V((d.x, d.y, 0)) if math.hypot(d.x, d.y) > .05 else V(face @ V((0, 1, 0))); f = f.normalized() * math.sqrt(1 - z * z); d = V((f.x, f.y, z))
                        p = new[-1] + d * long[q - 1]
                    T = (T @ (pts[q] - pts[q - 1])).rotation_difference(d).to_matrix() @ T; new.append(p)
                    if k == 0 and lap == rounds - 1: poses[i][0][bones[q - 1]] = T.copy()
                old, P = P, new
        if loop:
            for b in bones: poses[-1][0][b] = poses[0][0][b].copy()
        if side: clear(poses, loop, name, bones, pts, long, side, end)
def clear(poses, loop, name, bones, pts, long, side, end):
    """The last word: turns each piece of cloth outwards by what it lacks to pass the skin (with the armour on it), and the cape the robe and the hands too.
    What a frame needs is given to its neighbours as well and then smoothed, so that nothing jumps."""
    n = len(poses); up = parent(bones[0]); hold = []; wide = .46 if name == "cape" else .17; plates = {"apron": .14, "train": .06, "cape": .11}[name]; names = [up, *bones]; stands = min(M["hips"][2][2] for _, M, *_ in poses) > .3
    line = [a.lerp(b, w) for a, b in zip(pts, pts[1:]) for w in (0, .25, .5, .75)] + [pts[-1], pts[-2].lerp(pts[-1], REACH)]; rest = np.array([[*p, 1] for p in line])      # the cloth bends softly, its bones do not
    drawn = [V(JOINTS[b][0]) for b in bones] + [V(end)]; drawn = [a.lerp(b, w) for a, b in zip(drawn, drawn[1:]) for w in (0, .25, .5, .75)] + [drawn[-1], drawn[-2].lerp(drawn[-1], REACH)]
    W = np.array([[w.get(b, 0) for b in names] for w in (drape(p, name, ".l") for p in drawn)])
    for R, M, _, _, more in poses:
        H = np.array(M["hips"].to_3x3()); upright = ease(.5, .8, H[2, 2]) if side > 0 else 1.0; things = [(more["legs"], plates, 1)]
        if name == "cape": things += [(np.array([p + M["hips"].to_3x3() @ V((x, 0, 0)) for p in more["train"] for x in (-.3, -.15, 0, .15, .3)]), .10, 1), (more["hands"], .05, 0)]
        hold.append((H, upright, [(P @ H, m, always) for P, m, always in things]))
    def hang(i):
        """Where the bones begin and where the cloth is, seen from the hips."""
        R, M, *_ = poses[i]; H = hold[i][0]; at = [M[up] @ pts[0]]; T = [M[up]]
        for q, b in enumerate(bones): T.append(Matrix.Translation(at[-1]) @ R[b].to_4x4() @ Matrix.Translation(-pts[q])); at.append(T[-1] @ pts[q + 1])
        return np.array(at) @ H, np.einsum("ij,jkl,il->ik", W, np.array(T), rest)[:, :3] @ H
    for q, b in [(q, b) for _ in range(3) for q, b in enumerate(bones)]:
        lack = []; last = q == len(bones) - 1
        for i in range(n):
            H, upright, things = hold[i]; at, C = hang(i); p = at[q]; c = C[q * 4 + 1:] - p; r = np.maximum.accumulate(np.hypot(c[:, 1], c[:, 2])); have = np.unwrap(np.arctan2(side * c[:, 1], -c[:, 2])); need = 0.0
            for P, m, always in things:
                w = P - p; far = np.hypot(w[:, 1], w[:, 2]); ok = (far > .13) & (far < (r[-1] if last else long[q] * 1.1)) & (np.abs(w[:, 0] - np.interp(far, r, c[:, 0])) < wide) & (w[:, 2] < .12)
                if ok.any():
                    a = float((np.arctan2(side * w[ok, 1], -w[ok, 2]) + np.arcsin(m / far[ok]) - np.interp(far[ok], r, have)).max())
                    need = max(need, a if always else a * (1 - ease(.5, .9, a)))      # a hand far behind the back goes through all the same
            if last and name == "cape" and stands:        # nor does its hem go into the ground
                R, M, *_ = poses[i]; X = M["hips"].to_3x3() @ V((1, 0, 0)); hem = [R[b] @ (grown((x, .43, .13)) - pts[q]) for x in (-.55, 0, .55)]; foot = (H @ p)[2]
                need = max(need, next((a for a in np.arange(0, 1.2, .05) if foot + min((Matrix.Rotation(a, 3, X) @ h).z for h in hem) > -.02), 0))
            lack.append(min(need, 1.2) * upright)
        def near(f, k): return [f([lack[(i + j) % (n - 1)] if loop else lack[min(max(i + j, 0), n - 1)] for j in range(-k, k + 1)]) for i in range(n)]
        lack = near(max, 2); lack = near(lambda v: sum(x * y for x, y in zip(v, (1, 2, 3, 2, 1))) / 9, 2)
        for a, (R, M, *_) in zip(lack, poses): R[b] = Matrix.Rotation(side * a, 3, M["hips"].to_3x3() @ V((1, 0, 0))) @ R[b]
    if name == "train":
        for i, p in enumerate(poses): p[4]["train"] = [V(hold[i][0] @ c) for c in hang(i)[1][1:]]
# what is stiff and stands behind the hero -> the points of it that would touch the ground first when he lies on his back
BEHIND = {"halo": [(math.sin(a) * r / 1.16, .457, 1.86 + math.cos(a) * r / 1.16) for a, r in ((math.tau * k / 12, .92 if k in (0, 1, 2, 3, 9, 10, 11) else .58) for k in range(12))],
          "float": [(math.sin(a) * r, .44, 1.80 + math.cos(a) * r) for a, r in ((math.tau * k / 16, .82 if 4 < k < 12 else 1.12) for k in range(16))],
          "wing.l": [(.12, .32, .80), (.5, .42, 1.1), (.9, .45, 1.3), (1.2, .45, 1.85), (.46, .38, 1.80)], "wing.r": [(-.12, .32, .80), (-.5, .42, 1.1), (-.9, .45, 1.3), (-1.2, .45, 1.85), (-.46, .38, 1.80)]}
BEHIND = {b: [grown(p, b.partition(".")[0]) for p in rim] for b, rim in BEHIND.items()}
def upright(poses, loop):
    """Turns a shield in its own plane until its tip points down, unless he lies."""
    f = math.radians(28); n = V((0, -math.cos(f), math.sin(f))); up = Matrix.Rotation(math.radians(-20), 3, n) @ V((-1, 0, 0)); turns = []; N = len(poses)
    for R, *_ in poses: m, u = R["hand.l"] @ n, R["hand.l"] @ up; z = V((0, 0, 1)) - m * m.z; turns.append(math.atan2(u.cross(z).dot(m), u.dot(z)) * ease(.35, .75, z.length) * (1 - ease(.2, .6, (R["chest"] @ V((0, -1, 0))).z)))
    for i, (R, *_) in enumerate(poses):
        a = sum(w * turns[(i + k) % (N - 1) if loop else min(max(i + k, 0), N - 1)] for k, w in zip(range(-3, 4), (1, 2, 3, 4, 3, 2, 1))) / 16; R["shield.l"] = Matrix.Rotation(a, 3, R["hand.l"] @ n) @ R["hand.l"]
def flap(poses, speed, loop):
    """Wings and floating stones."""
    n = len(poses) - 1; beats = max(1, round(n / FPS * (1.5 if speed else .5)))
    for i, (R, M, *_) in enumerate(poses):
        a = math.tau * beats * i / n; C = M["chest"].to_3x3(); lies = ease(.3, .9, (C @ V((0, -1, 0))).z); show = 0 if loop else math.sin(math.pi * i / n) ** 2; back = 16 * min(1, abs(speed) / 6) * (1 if loop else show)
        for s, x in ((".l", 1), (".r", -1)):      # one wing down is a turn about Y
            R["wing" + s] = C @ turn(y=x * (5 * math.sin(a) - 16 * show), z=x * lerp(back, -20, lies)).to_3x3(); R["wingtip" + s] = R["wing" + s] @ turn(y=x * (8 * math.sin(a - 1.1) - 14 * show), z=x * lerp(back * .7, 0, lies)).to_3x3()
        shift = poses[i][4]["shift"] = {"float": V((0, 0, .035 * math.sin(math.tau * max(1, round(n / FPS * .5)) * i / n)))}; M = place(R, M["hips"] @ REST["hips"])
        for b, rim in BEHIND.items():      # and is moved towards his front as far as it would stick in the ground
            T = M[parent(b)].to_3x3(); low = min((M[b] @ V(p)).z for p in rim); ahead = (T @ V((0, -1, 0))).z
            if low < .03 and ahead > .2: shift[b] = shift.get(b, V()) + V((0, -min((.03 - low) / ahead, .5), 0))

# ---------- all together ----------
def build():
    moves = read(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = FPS; skin = Skinned(Body()); arm = skeleton(); arm.animation_data_create(); bones = arm.pose.bones
    for b in bones: b.rotation_mode = "QUATERNION"
    for name, frames in moves.items():
        loop = name.endswith("*"); name_ = name.rstrip("*"); speed, seconds = CLIPS[name]; poses = []; far = frames[-1][1] if name.startswith("Dodge") else V()
        for i, (R, move_, low, *held) in enumerate(frames):
            move_ = move_ - far * i / (len(frames) - 1)       # in a dodge the game moves the hero, not the clip
            at = REST["hips"] + V((move_.x * LEGS, move_.y * LEGS, 0)); R, at = skin.lie(R, at); M = place(R, at); at.z += max(low, 0) * JUMP - skin.low(M)
            for s in (".l", ".r"): R["knee" + s] = R["upperleg" + s].to_quaternion().slerp(R["lowerleg" + s].to_quaternion(), .5).to_matrix()
            M = place(R, at); poses.append((R, M, solids(M, 1), solids(M, -1), skin.near(M)))
        cloth(poses, speed, loop, seconds); flap(poses, speed, loop); upright(poses, loop)
        act = bpy.data.actions.new(name_); arm.animation_data.action = act; last = {}
        for i, (R, M, _, _, more) in enumerate(poses):
            M = place(R, M["hips"] @ REST["hips"])
            for b in BONES:
                up = parent(b); q = ((M[up].to_3x3().transposed() if up else Matrix.Identity(3)) @ M[b].to_3x3()).to_quaternion()
                if b in last and q.dot(last[b]) < 0: q.negate()
                last[b] = q; bones[b].rotation_quaternion = q; bones[b].keyframe_insert("rotation_quaternion", frame=i)
            bones["hips"].location = M["hips"] @ REST["hips"] - REST["hips"]; bones["hips"].keyframe_insert("location", frame=i)
            for b, (at, way) in (frames[i][3].items() if len(frames[i]) > 3 else ()):      # string and arrow, wherever the hand has them
                if way: M[b] = way.to_4x4(); bones[b].rotation_quaternion = (M[parent(b)].to_3x3().transposed() @ way).to_quaternion(); bones[b].keyframe_insert("rotation_quaternion", frame=i)
                up = M[parent(b)]; more["shift"][b] = up.inverted() @ (at + M["hips"] @ REST["hips"] - REST["hips"]) - REST[b]
            for b in (*BEHIND, "string.l", "arrow"): bones[b].location = more["shift"].get(b, (0, 0, 0)); bones[b].keyframe_insert("location", frame=i)
        t = arm.animation_data.nla_tracks.new(); t.name = name_; arm.animation_data.action = None; t.strips.new(name_, 0, act)
        print("CHECK", name_, len(poses), "frames, hips", round(min(p[1]["hips"].to_translation().z for p in poses), 2))
    for b in bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "clips.glb"), use_selection=True, export_yup=True, export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=True)

build()
