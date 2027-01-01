"""The icons of what the monsters of Saltmere Coast leave behind.

  Blender -b --factory-startup --python assets/source/items/coast_materials.py -- [names] [--out folder]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math, random
import studio
from studio import mat, reset, shoot
WANTED = studio.ARGS[:]
studio.ARGS[:] = ["-"]   # materials.py draws its own icons when it is loaded, unless others are asked for
from materials import PI, V, ball, blend, chunk, frames, grad, grid, hx, mesh, mix, noise, paint, smoothly, star, step, tube, turn


def along(points, radii, n, flat=1.0):
    """Balls for blend(), strung on a smooth path; flat: their depth."""
    points = [V(p) for p in points]
    return [(smoothly(points, i / n), (r, r * flat, r)) for i in range(n + 1) for r in [smoothly(radii, i / n)]]


def cord(points, r, m, a, b, n=90, twist=150):
    """A twisted rope."""
    return tube(points, [r] * len(points), m, lambda t, k: mix(a, b, .5 + .5 * math.sin(t * twist + k * 2)), n=n, seg=12,
                cross=lambda k, t: 1 + .1 * math.sin(t * twist + k * 2))


# --- common -----------------------------------------------------------------
def crab_claw():
    shell = paint("shell", .2, coat=.9, rim=(hx("ffb06a"), .3))
    ivory = paint("ivory", .3, coat=.6)
    joint = paint("joint", .5, coat=.2)
    deep, red, orange, cream = hx("a81a1c"), hx("ee3b22"), hx("ff8a3c"), hx("fff0d0")
    def skin(p):
        k = noise.noise(p * 5) * .25
        return grad([(-.2, deep), (.35, red), (.8, orange), (1.1, hx("ffc07a"))], .42 + p.z * .42 - p.y * .35 + k)
    palm = [((-.28, 0, -.28), (.46, .34, .44)), ((-.02, 0, -.02), (.5, .36, .46)), ((-.4, 0, -.5), (.34, .28, .3)), ((.05, 0, .22), (.4, .32, .34))]
    blend(palm + along([(.0, 0, .2), (.1, 0, .62), (.42, 0, .98), (.92, 0, 1.0)], [.36, .32, .22, .06], 26, .85), shell, skin, voxel=.028, rounds=8)
    blend(along([(.3, -.02, -.12), (.72, -.02, -.02), (1.02, -.02, .3), (1.04, -.02, .66)], [.27, .25, .17, .045], 26, .85), shell, skin, voxel=.024, rounds=6)
    # Pale points on both fingers, and teeth between them.
    for tip, way in (((.93, 0, .99), (1, 0, -.12)), ((1.045, -.02, .66), (-.1, 0, 1))):
        tube([V(tip) - V(way) * .16, V(tip), V(tip) + V(way) * .16], [.098, .07, .004], ivory, lambda t, a: mix(hx("f0b080"), hx("ffffff"), t * 1.4))
    for path, side in (([(.24, 0, .42), (.42, 0, .66), (.72, 0, .84)], (.75, 0, -.8)), ([(.5, 0, .14), (.72, 0, .24), (.88, 0, .46)], (-.65, 0, .6))):
        for i in range(5):
            p, d = smoothly([V(q) for q in path], .08 + i * .21), V(side).normalized()
            s = .085 - .008 * i
            tube([p - d * .1, p + d * .03, p + d * .13], [s * 1.2, s, .006], ivory, lambda t, a: mix(hx("ffd9a8"), hx("fffdf0"), t * 1.3), n=12)
    # Knobs on the back.
    for x, z, r in ((-.42, .02, .075), (-.22, .28, .085), (-.12, .58, .07), (.08, .84, .06), (-.02, .06, .055), (-.3, -.2, .06), (.1, .36, .05), (-.05, -.24, .045)):
        y = -.34 if x > -.15 or z < 0 else -.2
        ball((x, y, z), (r, r * .8, r), shell, lambda p: mix(orange, hx("ffe0a0"), .3 + (p.z - z) / r * .5))
    # The arm it broke from: a soft joint, a ring of shell, torn flesh.
    tube([V((-.42, 0, -.55)), V((-.58, 0, -.7)), V((-.7, 0, -.8))], [.26, .2, .22], joint, lambda t, a: mix(cream, hx("d98a62"), .5 + .5 * math.sin(t * 26)), seg=32, cross=lambda a, t: 1 + .06 * math.sin(t * 26))
    tube([V((-.64, 0, -.75)), V((-.76, 0, -.86)), V((-.94, 0, -1.0))], [.23, .3, .25], shell, lambda t, a: mix(orange, deep, t + .25 * math.cos(a)), seg=40, cross=lambda a, t: 1 + .07 * math.sin(a * 5) * t)
    tube([V((-.9, 0, -.97)), V((-.95, 0, -1.01)), V((-.99, 0, -1.04))], [.2, .19, .1], joint, lambda t, a: mix(cream, hx("f2b48c"), t), seg=32)
    shoot("crab_claw", view=(.12, -1, .12))


def jelly_drop():
    low, top, white = hx("e0309a"), hx("ffb0e4"), hx("ffffff")
    def drop(k):
        """The outline of the drop, k times as big, leaning over as it wobbles."""
        def f(u, v):
            a, h = u * 2 * PI, v
            r = .8 * math.sin(PI * h ** .62) ** .85 * (1 - .28 * step(.5, .95, h)) * (1 + .05 * math.sin(3 * a + 1) * (1 - h)) + .0005
            r *= 1 + .05 * math.sin(h * 15)
            z = -.72 + 1.9 * h
            return V((math.cos(a) * r * k + .34 * step(.55, 1.05, h) ** 1.5 + .07 * math.sin(h * 6), math.sin(a) * r * k * .9, (z + .15) * k - .15))
        return f
    grid(drop(1), 72, 72, paint("jelly", .05, coat=1, clear=.66, glow=.14), lambda u, v: mix(low, top, v * 1.15), close=True)
    grid(drop(.76), 60, 60, paint("core", .45, glow=.32), lambda u, v: grad([(0, hx("b81e8c")), (.45, hx("ff5cb8")), (1, hx("ffd0ee"))], v), close=True)
    # Four rings of light, as in a moon jelly.
    ring = mat("ring", hx("ffc2ec"), .3, glow=.75)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        o, s = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
        flat = [o * (.2 + .125 * math.cos(b)) + s * .1 * math.sin(b) * (1 + .25 * math.cos(b)) for b in (k * PI / 10 for k in range(21))]
        tube([q + V((.02, -.71 + .3 * q.length_squared, -.2)) for q in flat], [.021] * 21, ring, n=60, seg=10, up=V((0, -1, .01)))
    bubble = paint("bubble", .1, coat=1, glow=.5, ramp=[(0, hx("ff9ae0")), (.45, hx("ffc8f0")), (.8, white)])
    for x, y, z, r in ((-.42, -.52, .16, .075), (.46, -.52, .06, .06), (.06, -.55, .42, .06), (.2, -.42, .62, .042), (-.36, -.56, -.45, .05), (.42, -.55, -.42, .075)):
        ball((x, y, z), r, bubble)
    # A soft window of light, the splash below, and drops thrown off.
    shine = mat("shine", (1, 1, 1), .1, glow=.9)
    tube([V((-.44, -.5, .3)), V((-.53, -.47, .12)), V((-.565, -.46, -.08))], [.02, .036, .02], shine)
    ball((-.57, -.45, -.24), .034, shine)
    wet = paint("wet", .06, coat=1, glow=.2)
    blend([((0, 0, -.74), (.78, .6, .1)), ((-.72, -.12, -.75), (.24, .2, .09)), ((.74, -.1, -.75), (.28, .22, .09)), ((.25, -.52, -.76), (.34, .2, .08)), ((-.34, -.48, -.76), (.26, .2, .08))], wet, lambda p: mix(hx("b81e8c"), hx("ff86cf"), (p.z + .84) * 5), voxel=.024, rounds=8)
    for x, z, r in ((-.84, .3, .1), (.88, .42, .13), (-.62, .78, .065), (1.02, -.02, .06)):
        ball((x, -.1, z), (r, r, r * 1.15), wet, lambda p: mix(low, top, (p.z - z) / r * .5 + .6))
    shoot("jelly_drop", view=(0, -1, .16))


def sea_feather():
    vane = paint("vane", .5, sheen=.5, glow=.08)
    quill = paint("quill", .25, coat=.8)
    spine = [V((-.8, 0, -1.1)), V((-.52, -.05, -.55)), V((-.2, -.08, 0)), V((.24, -.05, .52)), V((.9, .05, .92))]
    fr = frames(spine, 200, V((0, -1, 0)))
    white, pale, sky, blue = hx("ffffff"), hx("cfeaff"), hx("4fb4f5"), hx("1c55c8")
    splits = {1: ((.44, .035), (.72, .03)), -1: ((.35, .03), (.6, .035), (.86, .02))}
    def tone(t, u, side):
        c = grad([(0, white), (.35, pale), (.62, sky), (1, blue)], t + .16 * (u - .5))
        band = max(step(.03, .0, abs(t - .6 + u * .05)), step(.022, .0, abs(t - .73 + u * .05)))
        c = mix(c, white, .75 * band)
        return mix(c, blue, .14 * (.5 + .5 * math.sin(t * 330)) + (.12 if side < 0 else 0))
    for side in (1, -1):
        def f(u, v, side=side):
            t = .2 + .8 * v
            # Barbs sweep towards the tip; the vane is split here and there.
            wide = (.52 if side > 0 else .42) * math.sin(PI * min(v * .93 + .07, 1) ** .62) ** .75
            for at, w in splits[side]:
                d = (v - at) / w
                if -1 < d < 1:
                    wide *= 1 - .62 * (1 - abs(d)) ** .8 * u
            p, d, s, up = fr[min(int(t * 200), 200)]
            q, e, _, _ = fr[min(int((t + .13 * u * wide / .4) * 200), 200)]
            k = t * 200 % 1
            nxt = fr[min(int(t * 200) + 1, 200)][0]
            root = p.lerp(nxt, k)
            out = d.cross(V((0, -1, 0))).normalized() * side
            return root + out * wide * u + d * .34 * u ** 1.25 * wide / .4 + V((0, .13 * u * u - .012 * math.sin(v * 330 / 1.25 * 1.0), 0))
        grid(f, 20, 420, vane, lambda u, v, side=side: tone(.2 + .8 * v, u, side), solid=.014)
    tube(spine, [.055, .05, .036, .024, .006], quill, lambda t, a: grad([(0, hx("ffe2a8")), (.25, hx("fff8e6")), (1, hx("e2f4ff"))], t), n=120, seg=16)
    # Down at the root.
    rnd = random.Random(3)
    down = paint("down", .8, sheen=.8)
    for i in range(46):
        t = rnd.uniform(.13, .27)
        p, d, _, _ = fr[int(t * 200)]
        out = d.cross(V((0, -1, 0))).normalized() * rnd.choice((1, -1))
        l = rnd.uniform(.16, .34)
        tube([p, p + out * l * .6 + d * l * .1 + V((0, rnd.uniform(-.12, .05), 0)), p + out * l + d * l * rnd.uniform(.1, .8) + V((0, rnd.uniform(-.15, .05), 0))], [.022, .02, .003], down, lambda k, a: mix(hx("d8ecfa"), white, k), n=10, seg=8)
    dew = paint("dew", .05, coat=1, glow=.45, ramp=[(0, hx("6fd0ff")), (.5, hx("c4f0ff")), (.9, white)])
    for x, z, r in ((.06, -.02, .075), (.42, .42, .055), (-.34, .02, .05), (.8, .1, .1), (.5, -.3, .06), (-.55, .55, .07)):
        ball((x, -.13, z), (r, r * .7, r), dew)
    shoot("sea_feather", view=(.1, -1, .08))


# --- uncommon ---------------------------------------------------------------
def coral_branch():
    skin = paint("skin", .42, coat=.45, glow=.1, rim=(hx("ffd0c8"), .4))
    polyp = paint("polyp", .4, coat=.4, glow=.25)
    deep, pink, light = hx("d42a62"), hx("ff6f91"), hx("ffe6dc")
    rnd = random.Random(11)
    buds = []
    def limb(points, r0, r1, h0, h1):
        pts = [V(p) for p in points]
        tube(pts, [r0, (r0 * .6 + r1 * .4), r1], skin, lambda t, a: grad([(0, deep), (.55, pink), (1, light)], h0 + (h1 - h0) * t + .05 * math.sin(a * 3 + t * 9)),
             n=40, seg=24, cross=lambda a, t: 1 + .07 * math.sin(t * 17 + a * 2) + .05 * math.sin(a * 4 + t * 7))
        ball(pts[-1], r1 * 1.16, skin, lambda p: grad([(0, deep), (.55, pink), (1, light)], h1 + .06))
        fr = frames(pts, 20)
        for _ in range(int(4 + r0 * 34)):
            t, a = rnd.uniform(.05, .92), rnd.uniform(0, 2 * PI)
            p, d, s, u = fr[int(t * 20)]
            n = s * math.cos(a) + u * math.sin(a)
            if n.y < .1:
                buds.append((p + n * (r0 + (r1 - r0) * t) * 1.0, n, rnd.uniform(.026, .042)))
    limb([(0, 0, -.85), (-.03, -.05, -.45), (.05, -.05, -.1)], .24, .19, 0, .36)
    limb([(.03, -.05, -.15), (.13, -.08, .4), (.06, -.05, 1.05)], .185, .1, .34, 1)
    limb([(0, -.04, -.35), (-.38, -.1, -.08), (-.56, -.06, .5)], .165, .1, .22, .85)
    limb([(.04, -.03, -.25), (.46, .02, -.02), (.68, .05, .48)], .16, .095, .25, .85)
    limb([(-.45, -.1, .02), (-.78, -.12, .16), (-.95, -.1, .5)], .115, .08, .5, .95)
    limb([(-.53, -.08, .32), (-.34, -.14, .58), (-.32, -.12, .86)], .1, .075, .65, 1)
    limb([(.55, .03, .12), (.86, -.04, .16), (1.02, -.04, .42)], .11, .078, .5, .95)
    limb([(.64, .04, .35), (.52, -.04, .66), (.58, -.04, .92)], .095, .072, .7, 1)
    limb([(.1, -.08, .35), (.28, -.18, .5), (.32, -.2, .74)], .1, .07, .6, .95)
    limb([(.0, -.1, -.45), (.24, -.36, -.36), (.36, -.42, -.12)], .1, .07, .25, .8)
    for p, n, r in buds:
        ball(p, (r, r, r * .7), polyp, lambda q, p=p, n=n, r=r: mix(hx("ff9aa6"), hx("fffaf0"), (q - p).dot(n) / r + .5), axis=n, seg=12)
    # The stone it grew on, sand, and a small shell.
    stone, edge = mat("rock", hx("5a6a92"), .7), mat("rockedge", hx("a8bbe4"), .5)
    for x, y, z, r in ((0, -.05, -.95, .4), (-.38, -.08, -1.0, .25), (.4, -.1, -1.0, .27), (.12, -.4, -1.04, .2), (-.2, -.36, -1.04, .2)):
        chunk((x, y, z), (r, r, r * .6), stone, edge, rnd)
    valve((.44, -.42, -.9), .2, (0, -1, .35), paint("shell", .3, coat=.7), lambda t, k: mix(hx("ffb84a"), hx("fff2cc"), t * .6 + .4 * k), lean=.35)
    shoot("coral_branch", view=(0, -1, .14))


def valve(at, r, face, m, col, deep=.42, lean=0.0, ribs=9, solid=.03, inside=False):
    """One half of a scallop, hinge below. face: where its back looks (inside: its hollow).
    col(from hinge 0..1 rim, rib 0..1)."""
    q = V(face).to_track_quat("Z", "Y")
    def f(u, v):
        a = (u - .5) * PI * 1.32
        k = .5 + .5 * math.cos((u - .5) * 2 * PI * ribs)
        l = v * (.94 + .06 * k) * (1 - .16 * abs(math.sin(a)) ** 3)
        x, y = math.sin(a + lean) * l, math.cos(a + lean) * l - .45
        z = deep * math.sin(PI * min(v * .82 + .18, 1)) * (1 - .3 * abs(u * 2 - 1) ** 2) + .06 * k * v
        return V(at) + q @ V((x * r, y * r, (-z if inside else z) * r))
    return grid(f, ribs * 14, 28, m, lambda u, v: col(v, .5 + .5 * math.cos((u - .5) * 2 * PI * ribs)), solid=solid * r / .5)


def glow_lure():
    hide = paint("hide", .35, coat=.6, rim=(hx("5ad0e8"), .45))
    glass = paint("glass", .05, coat=1, clear=.72, glow=.35, ramp=[(0, hx("fff2a0")), (.5, hx("ffd23c")), (.95, hx("ff9a2a"))])
    heart = paint("heart", .3, glow=1.5, ramp=[(0, hx("ffffff")), (.45, hx("fffac0")), (.95, hx("ffd84a"))])
    dark, teal, spot = hx("14264e"), hx("2a6f94"), hx("58f0e0")
    stalk = [V((-.92, .05, -1.0)), V((-.78, 0, -.35)), V((-.5, 0, .35)), V((.05, 0, .72)), V((.5, 0, .5)), V((.56, 0, .22))]
    tube(stalk, [.2, .15, .115, .095, .085, .1], hide, lambda t, a: mix(dark, teal, .25 + .75 * t + .2 * math.sin(a) + .15 * math.sin(t * 60)), n=160, seg=32,
         cross=lambda a, t: 1 + .05 * math.sin(t * 60) + .22 * step(.1, 0, t) * (1 + .5 * math.sin(a * 5)))
    light = mat("light", spot, .3, glow=1.2)
    fr = frames(stalk, 100)
    for i, t in enumerate((10, 19, 28, 37, 46, 55, 64, 73, 82)):
        p, d, s, u = fr[t]
        r = smoothly([.2, .15, .115, .095, .085, .1], t / 100)
        side = V((0, -1, 0)) + s * (.35 if i % 2 else -.35)
        ball(p + side.normalized() * r * .95, (.045 - .002 * i, .045 - .002 * i, .022), light, axis=side)
    # Torn root.
    ball((-.93, .05, -1.03), (.19, .17, .07), paint("flesh", .4, coat=.4), lambda p: mix(hx("ff8fa0"), hx("c03a62"), (p.x + .93) * 2 + .5))
    # The bulb hangs in a crown of small leaves of skin.
    c = V((.56, 0, -.32))
    ball(c, (.5, .5, .54), glass, seg=64)
    ball(c, (.29, .29, .31), heart, seg=48)
    for i in range(9):
        a = i * 2 * PI / 9 + .2
        o = V((math.cos(a), math.sin(a), 0))
        tube([c + V((0, 0, .58)) + o * .05, c + V((0, 0, .5)) + o * .24, c + V((0, 0, .3)) + o * .44, c + V((0, 0, .1)) + o * .56], [.07, .085, .055, .004], hide, lambda t, k: mix(teal, spot, t * .9), n=24, seg=14)
    ball(c + V((0, 0, .54)), (.17, .17, .1), hide, lambda p: teal)
    # Feelers below, each with a spark.
    for x, l, s in ((-.22, .4, -.12), (0, .54, .05), (.22, .4, .16)):
        p = c + V((x, -.05, -.5 + abs(x) * .28))
        way = [p, p + V((s * .4, -.03, -l * .5)), p + V((s * 1.3, 0, -l))]
        tube(way, [.036, .025, .016], hide, lambda t, a: mix(teal, spot, t), n=24, seg=10)
        ball(way[-1], .055, light)
    bit = mat("bit", hx("fff0a0"), .3, glow=1.6)
    for x, z, r in ((-.12, -.62, .035), (1.2, .12, .04), (1.14, -.72, .03), (-.14, .08, .03), (.98, .5, .028)):
        ball((x, -.2, z), r, bit)
    twinkle = mat("twinkle", (1, 1, 1), .5, glow=2)
    star((.38, -1.2, -.08), .17, twinkle)
    shoot("glow_lure", view=(0, -1, .1), halo=hx("ffd84a"), halo_strength=.6)


def walrus_tusk():
    ivory = paint("ivory", .24, coat=.7)
    path = [V((-.78, 0, .92)), V((-.42, -.04, .62)), V((.1, -.06, .12)), V((.48, -.04, -.45)), V((.62, 0, -1.08))]
    radii = [.33, .33, .28, .2, .1]
    chips = ((.42, 2.2, .02, .4), (.61, .5, .018, .45), (.72, 1.9, .015, .4), (.86, .2, .02, .6))
    crack = lambda t, a: math.exp(-((a - 1.35 - .16 * math.sin(t * 31) - .07 * math.sin(t * 83)) / .045) ** 2) * step(.4, .46, t) * step(.92, .8, t)
    def nick(t, a):
        return sum(math.exp(-((t - c) / w) ** 2 - (math.remainder(a - b, 2 * PI) / k) ** 2) for c, b, w, k in chips)
    def cross(a, t):
        groove = -.05 * max(math.sin(a * 6 + math.sin(t * 4) * .5), 0) ** 3 * step(1, .3, t)
        return 1 + groove - .13 * nick(t, a) - .08 * crack(t, a) + .06 * math.cos(a * 2)
    def col(t, a):
        c = grad([(0, hx("b98452")), (.16, hx("e8c890")), (.4, hx("fbecc8")), (.8, hx("fff2d8")), (1, hx("fff8ea"))], t + .04 * math.sin(a * 3))
        c = mix(c, hx("c8995e"), .4 * max(math.sin(a * 6 + math.sin(t * 4) * .5), 0) ** 3 * step(1, .3, t))
        return mix(c, hx("8a5a34"), min(.5 * nick(t, a) + .85 * crack(t, a), 1))
    tube(path, radii, ivory, col, n=240, seg=120, cross=cross)
    # The chipped tip: a slanting, stepped break with a rough face.
    p, d, s, u = frames(path, 60)[-1]
    def broken(k, v):
        a = k * 2 * PI
        r = .1 * (1 + .06 * math.cos(2 * a)) * (1 - max(v - .15, 0) / .85)
        x, y = math.cos(a) * r, math.sin(a) * r
        h = .13 + 1.15 * x + .5 * y + .035 * round(3 * noise.noise((x * 16, y * 16, 3)))
        return p + s * x + u * y + d * max(h, .01) * min(v / .15, 1)
    grid(broken, 48, 14, paint("break", .55), lambda k, v: mix(hx("fff4dc"), hx("cf9a5e"), step(.15, .3, v) * (.6 + .8 * noise.noise((k * 9, v * 6, 2)))), close=True, smooth=False)
    for x, z, r in ((.86, -1.06, .05), (.95, -.88, .035), (.36, -1.12, .04)):
        chunk((x, -.05, z), (r, r, r * 1.3), mat("chip", hx("fff0d0"), .4), mat("chipedge", hx("ffffff"), .4), random.Random(int(r * 1000)), .008)
    # The hollow root.
    p, d, s, u = frames(path, 60)[0]
    ball(p, (.29, .29, .05), paint("root", .7), lambda q: mix(hx("5a321e"), hx("a87446"), (q - p).length / .3), axis=d)
    # Rope: four turns, a knot, two loose ends.
    hemp = paint("hemp", .6, sheen=.4)
    a0, b0 = hx("f2c878"), hx("8a5426")
    fr = frames(path, 100)
    for t in (15, 19, 23, 27):
        p, d, s, u = fr[t]
        r = smoothly(radii, t / 100) * 1.08
        cord([p + (s * math.cos(a) * 1.06 + u * math.sin(a)) * r + d * .03 * math.sin(a) for a in (i * PI / 12 for i in range(25))], .056, hemp, a0, b0, 150, 130)
    p, d, s, u = fr[21]
    k = p + V((-.03, -.4, .0))
    ball(k, (.12, .085, .1), hemp, lambda q: mix(b0, a0, .6 + .4 * math.sin(q.x * 60 + q.z * 60)))
    cord([k, k + V((-.2, -.08, -.02)), k + V((-.36, -.06, -.26)), k + V((-.32, -.05, -.62))], .05, hemp, a0, b0, 80, 60)
    cord([k, k + V((.04, -.1, -.2)), k + V((-.06, -.1, -.42)), k + V((.02, -.08, -.6))], .05, hemp, a0, b0, 80, 60)
    for e in (k + V((-.32, -.05, -.64)), k + V((.02, -.08, -.62))):
        for i in range(7):
            tube([e, e + V((-.03 + i * .01, 0, -.08)), e + V(((i - 3) * .03, -.01, -.17))], [.018, .016, .004], hemp, lambda t, a: mix(b0, a0, t + .3), n=8, seg=6)
    shoot("walrus_tusk", view=(-.1, -1, .16))


# --- rare -------------------------------------------------------------------
def pearl():
    outer = paint("outer", .35, coat=.6)
    nacre = paint("nacre", .16, coat=1, glow=.03, rim=(hx("b8c8ff"), .5))
    gold = mat("gold", hx("ffcf6a"), .25, 1)
    back = lambda v, k: mix(grad([(0, hx("6a2f9a")), (.6, hx("b05ad8")), (1, hx("f0b0f0"))], v + .12 * math.sin(v * 24)), hx("4a1f7a"), .5 * (1 - k))
    lining = lambda v, k: mix(grad([(0, hx("d878c8")), (.5, hx("ffc4e0")), (1, hx("fff6f2"))], v), hx("c890e0"), .32 * (1 - k))
    # The upper half stands open behind, the lower lies in front.
    R = 1.08
    up, low = (0, -1, .1), (0, -.42, 1)
    valve((0, .42, .36), R, up, nacre, lining, inside=True)
    valve((0, .47, .36), R * 1.03, up, outer, back, inside=True)
    def dish(size, drop, m, col, solid):
        def f(u, v):
            a, k = u * 2 * PI, .5 + .5 * math.cos(u * 2 * PI * 16)
            front = .5 - .5 * math.sin(a)
            r = size * v * (.95 + .05 * k * front)
            return V((math.cos(a) * r * 1.02, math.sin(a) * r * .82 - .28, -.62 + drop + .42 * v ** 2.2 + .035 * k * v * front))
        return grid(f, 192, 24, m, lambda u, v: col(v, .5 + .5 * math.cos(u * 2 * PI * 16)), close=True, solid=solid)
    dish(.98, 0, nacre, lining, .02)
    dish(1.02, -.06, outer, back, .05)
    # The soft bed, frilled, and the pearl.
    bed = paint("bed", .3, coat=.7, sheen=.3)
    grid(lambda u, v: V((math.cos(u * 2 * PI) * .74 * v, math.sin(u * 2 * PI) * .56 * v - .32, -.44 + .2 * v ** 3 + .06 * v ** 3 * math.sin(u * 2 * PI * 13))), 208, 20, bed,
         lambda u, v: mix(hx("e0508c"), hx("ffb4cc"), v ** 2 + .1 * math.sin(u * 2 * PI * 13)), close=True, solid=.05)
    lustre = paint("lustre", .1, coat=1, glow=.06, ramp=[(0, hx("f4e8ec")), (.25, hx("f0dce8")), (.5, hx("eab8dc")), (.72, hx("b0acf0")), (.95, hx("7cc4ec"))])
    ball((0, -.42, -.06), .43, lustre, seg=72)
    # Gold at the hinge, small pearls beside.
    for x in (-.3, 0, .3):
        ball((x, .4, -.24), (.13, .1, .1), gold)
    small = paint("small", .1, coat=1, glow=.05, ramp=[(0, hx("eef2f8")), (.5, hx("b8dcf4")), (.9, hx("8c98f0"))])
    for x, y, z, r in ((-.52, -.62, -.22, .105), (.5, -.66, -.24, .085), (.62, -.45, -.18, .06)):
        ball((x, y, z), r, small)
    twinkle = mat("twinkle", (1, 1, 1), .5, glow=2)
    star((.27, -1.6, .42), .17, twinkle)
    star((-.62, -1.6, .72), .12, twinkle)
    star((.76, -1.6, .02), .1, twinkle)
    shoot("pearl", view=(.06, -1, .3), halo=hx("ffc4f0"), halo_strength=.45)


# --- epic -------------------------------------------------------------------
def heart_line(a, k=1.0):
    """The outline of a heart, a from 0 (notch) round to 2 pi; about 2 wide."""
    s = math.sin(a)
    return k * 1.02 * s ** 3, k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16 + k * .12


def barnacle(at, way, r, m, dark, seed=0):
    """A small ribbed crater."""
    q = V(way).to_track_quat("Z", "Y")
    prof = [(1, -.1), (.92, .25), (.72, .75), (.52, 1.0), (.4, .96), (.34, .6), (0, .5)]
    def f(u, v):
        w, h = prof[round(v * 6)]
        a = u * 2 * PI
        w *= 1 + .1 * math.sin(a * 6 + seed) * (1 if v < .6 else .3)
        return V(at) + q @ V((math.cos(a) * w * r, math.sin(a) * w * r, h * r * (1 + (.12 * math.sin(a * 6 + seed) if .3 < v < .7 else 0))))
    grid(f, 48, 6, m, close=True)
    ball(V(at) + q @ V((0, 0, .62 * r)), (r * .36, r * .36, r * .1), dark, axis=way, seg=16)


def tide_heart():
    # The gem: a clear cut shell, inside it deep water with a wave of light.
    cut = paint("cut", .04, coat=1, clear=.8, glow=.22)
    edge = mat("edge", hx("c4fff4"), .1, glow=.9)
    n = 28
    rings = [(1.0, .0), (.97, -.13), (.78, -.36), (.52, -.46)]
    at = lambda i, k, y: V((heart_line((i + .5) * 2 * PI / n, k)[0], y, heart_line((i + .5) * 2 * PI / n, k)[1]))
    vs = [at(i, k, y) for k, y in rings for i in range(n)]
    tone = lambda i, j, more=0: mix(hx("0a86a8"), hx("7afff0"), .38 + more + .3 * math.sin(i * 2.4 + j * 1.7) + .28 * (vs[j * n + i].z) - .1 * j)
    fs, cs = [], []
    for j in range(3):
        for i in range(n):
            k = (i + 1) % n
            a, b, c, d = j * n + i, j * n + k, j * n + n + k, j * n + n + i
            fs += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
            cs += [tone(i, j), tone(k, j, .12)]
    fs.append(tuple(range(3 * n, 4 * n)))
    cs.append(hx("4ae8dc"))
    mesh(vs, fs, cut, fcol=cs, smooth=False)
    for j in (1, 2, 3):
        loop = [vs[j * n + i % n] for i in range(n + 1)]
        tube(loop, [.011] * (n + 1), edge, n=n * 6, seg=6)
    for i in range(0, n, 2):
        tube([vs[n + i], vs[2 * n + i].lerp(vs[n + i], .5), vs[2 * n + i]], [.008] * 3, edge, n=4, seg=6)
    water = paint("water", .3, glow=.55)
    def deepwater(u, v):
        x, z = heart_line(u * 2 * PI, .93 * v)
        return V((x, -.04 - .1 * (1 - v * v), z))
    grid(deepwater, 96, 24, water, lambda u, v: grad([(0, hx("16c8d0")), (.55, hx("0a8cc0")), (1, hx("0a4a9a"))], v + .1 * noise.noise((v * 4, u * 9, 1))), close=True)
    # The wave: a curling breaker, bands from deep blue to foam.
    band = [mat("band%d" % i, hx(c), .3, glow=g) for i, (c, g) in enumerate((("0d6fd0", .7), ("18b4e4", .9), ("5cf0ea", 1.1), ("f4ffff", 1.5)))]
    for i in range(4):
        pts, fat = [], []
        for s in range(41):
            t = s / 40
            a = -2.75 + t * 6.6
            r = (.64 - .09 * i) * (1 - t) ** .7 + .03
            pts.append(V((.03 + math.cos(a) * r * 1.0, -.2 - .035 * i, .1 + math.sin(a) * r * .84)))
            fat.append((.066 - .012 * (i == 3)) * math.sin(PI * min(t * 1.02 + .02, 1) ** .6) ** .6 + .004)
        tube(pts, fat, band[i], n=130, seg=12)
    for i in range(9):   # foam thrown off the back of the crest
        a = -.35 + i * .27
        ball((.03 + math.cos(a) * (.44 + .03 * (i % 2)), -.32, .1 + math.sin(a) * .37), .034 + .014 * (i % 3), band[3], seg=16)
    for x, z, r in ((-.42, .42, .04), (-.55, .28, .028), (.44, .42, .035), (.34, .56, .024), (-.2, .56, .026), (.5, .1, .025), (.02, -.56, .034), (-.1, -.44, .022)):
        ball((x, -.3, z), r, band[3], seg=16)
    # The setting: a gold frame with a roped edge, claws, and barnacles all in gold.
    gold, old = mat("gold", hx("ffc850"), .22, 1), mat("old", hx("d8892a"), .35, 1)
    hollow = mat("hollow", hx("3a1a0c"), .7)
    line = lambda k, y, m=96: [V((heart_line(i * 2 * PI / m, k)[0], y, heart_line(i * 2 * PI / m, k)[1])) for i in range(m + 1)]
    tube(line(1.08, .04), [.105] * 97, gold, n=300, seg=18, up=V((0, -1, 0)))
    tube(line(1.19, .1), [.075] * 97, old, n=360, seg=14, up=V((0, -1, 0)), cross=lambda a, t: 1 + .16 * math.sin(t * 2 * PI * 60 + a))
    tube(line(1.0, -.06), [.032] * 97, gold, n=300, seg=10, up=V((0, -1, 0)))
    grid(lambda u, v: V((heart_line(u * 2 * PI, 1.12 * v)[0], .14, heart_line(u * 2 * PI, 1.12 * v)[1])), 96, 8, old, close=True)
    middle = V((0, 0, .1))
    for a in (1.75, PI, 2 * PI - 1.75):
        x, z = heart_line(a)
        p, inn = V((x, 0, z)), (middle - V((x, 0, z))).normalized()
        tube([p - inn * .2, p - inn * .06 + V((0, -.16, 0)), p + inn * .1 + V((0, -.24, 0)), p + inn * .2 + V((0, -.25, 0))], [.1, .1, .075, .02], gold, n=24)
    rnd = random.Random(8)
    for a, r, out in ((1.02, .19, 1.13), (1.28, .13, 1.2), (1.45, .1, 1.08), (.86, .1, 1.2), (4.05, .17, 1.13), (3.83, .12, 1.18), (4.28, .12, 1.18), (5.35, .15, 1.15), (5.58, .1, 1.18), (5.13, .1, 1.14), (2.2, .13, 1.14), (2.42, .09, 1.2), (2.0, .08, 1.16)):
        x, z = heart_line(a, out)
        o = (V((x, 0, z)) - middle).normalized()
        barnacle((x, -.05, z), o * .75 + V((rnd.uniform(-.2, .2), -.9, rnd.uniform(-.2, .2))), r, gold, hollow, rnd.random() * 6)
    # A pearl in the notch and a drop at the point.
    lustre = paint("lustre", .1, coat=1, glow=.05, ramp=[(0, hx("f2f0f6")), (.45, hx("cfe4f4")), (.8, hx("94b4f0")), (.95, hx("70e0e0"))])
    x, z = heart_line(0, 1.08)
    ball((0, -.06, z + .08), (.23, .14, .23), gold)
    tube([V((math.cos(a) * .19, -.17, z + .08 + math.sin(a) * .19)) for a in (i * PI / 12 for i in range(25))], [.028] * 25, old, n=72, seg=10, up=V((0, -1, 0)))
    ball((0, -.18, z + .08), .15, lustre)
    x, z = heart_line(PI, 1.19)
    tube([V((0, .02, z + .05)), V((0, 0, z - .06)), V((0, 0, z - .17))], [.13, .085, .02], gold)
    twinkle = mat("twinkle", (1, 1, 1), .5, glow=2)
    star((-.52, -1.4, .62), .19, twinkle)
    star((.6, -1.4, -.12), .11, twinkle)
    shoot("tide_heart", view=(.16, -1, .14), halo=hx("3af0e4"), halo_strength=.75)


for draw in (crab_claw, jelly_drop, sea_feather, coral_branch, glow_lure, walrus_tusk, pearl, tide_heart):
    if not WANTED or draw.__name__ in WANTED:
        reset()
        draw()
