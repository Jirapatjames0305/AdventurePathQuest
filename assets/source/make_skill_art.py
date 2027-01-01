"""Paints the skills' icons (assets/icons/skills/*.png, 256 px) from light, flames, slashes and our own
pictures of weapons, and the noise that the skills' effects read (assets/vfx/noise.png).

Run from the project folder: python3 assets/source/make_skill_art.py [name ...]   (needs numpy and pillow)
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
N, OUT = 640, 256
Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N * 2 - 1      # -1..1, Y down
rng = np.random.default_rng(7)


# ---------- tools ----------
def fbm(cells=4, octaves=5, seed=0, size=N, wrap=False):
    """Soft noise, 0..1."""
    r = np.random.default_rng(seed); out = np.zeros((size, size), np.float32); k, total = 1.0, 0
    for _ in range(octaves):
        g = r.random((cells, cells), np.float32)
        g = np.pad(g, 2, mode="wrap")
        step = size / cells; big = Image.fromarray(g).resize((round(step * (cells + 4)),) * 2, Image.BICUBIC); o = round(step * 2)
        out += np.asarray(big)[o:o + size, o:o + size] * k; total += k; k *= .5; cells = min(cells * 2, size // 2)
    out = out / total; return np.clip((out - out.min()) / (np.ptp(out) + 1e-6), 0, 1)


def sample(a, x, y):
    return a[np.clip(((y + 1) * N / 2).astype(int), 0, N - 1), np.clip(((x + 1) * N / 2).astype(int), 0, N - 1)]


def soft(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def blur(m, r):
    """Gaussian blur (pillow has none for float pictures); wide ones are done on a quarter of the size."""
    m = np.asarray(m, np.float32); k = 4 if r >= 8 else 1
    if k > 1: m = m.reshape(N // k, k, N // k, k).mean((1, 3))
    s = r / k; pad = int(3 * s) + 1; q = np.pad(m, pad, mode="edge"); fy, fx = np.fft.fftfreq(q.shape[0])[:, None], np.fft.rfftfreq(q.shape[1])
    q = np.fft.irfft2(np.fft.rfft2(q) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)), q.shape)[pad:-pad, pad:-pad].astype(np.float32)
    return q if k == 1 else np.asarray(Image.fromarray(q).resize((N, N), Image.BICUBIC))


def col(c):
    return np.array(c, np.float32)


class Card:
    """A picture in linear light; `light` adds, `paint` covers."""
    def __init__(s, deep, mid, at=(0, 0), seed=1):
        d = np.hypot(X - at[0], Y - at[1]); n = fbm(3, 5, seed); a = np.arctan2(Y - at[1], X - at[0])
        rays = .5 + .5 * np.sin(a * 11 + n * 6); k = np.exp(-d * d * 1.5) * (.55 + .5 * n) + .10 * rays * np.exp(-d * 1.1)
        s.p = col(deep) * (1 - k[..., None] * .6) + col(mid) * k[..., None]
    def light(s, m, c, k=1.0): s.p = s.p + np.clip(m, 0, None)[..., None] * col(c) * k; return s
    def paint(s, m, c): m = np.clip(m, 0, 1)[..., None]; s.p = s.p * (1 - m) + (c if getattr(c, "ndim", 0) == 3 else col(c)) * m; return s
    def glow(s, m, c, k=1.0, white=.8):
        """A bright shape with a halo."""
        s.light(blur(m, 34), c, 1.3 * k); s.light(blur(m, 12), c, 1.0 * k); s.light(m, c, 1.1 * k); return s.light(blur(m, 2) ** 2, (1, 1, 1), white * k)
    def sprite(s, name, at, size, angle=0, rim=(1, 1, 1), halo=.9, dim=1.0, tint=None, alpha=1.0):
        im = Image.open(f"{ROOT}/icons/items/{name}.png").convert("RGBA"); w = round(size * N / 2); im = im.resize((w, w), Image.LANCZOS).rotate(angle, Image.BICUBIC, expand=True)
        full = Image.new("RGBA", (N, N)); full.paste(im, (round((at[0] + 1) * N / 2 - im.width / 2), round((at[1] + 1) * N / 2 - im.height / 2))); a = np.asarray(full).astype(np.float32) / 255
        m = a[..., 3]; rgb = a[..., :3] ** 2.0 * 1.25 * dim; solid = soft(.45, .95, m)
        if tint is not None: rgb = rgb.mean(2, keepdims=True) * col(tint) * 2.2
        s.light(blur(solid, 22), rim, halo * alpha); s.light(blur(solid, 7), rim, halo * .8 * alpha); return s.paint(solid * alpha, rgb)
    def save(s, name, rim):
        v = np.hypot(X, Y); p = s.p * (1 - .55 * soft(.75, 1.45, v))[..., None]
        p = 1 - np.exp(-p * 1.35); p = np.clip(p, 0, 1) ** (1 / 1.75); g = p.mean(2, keepdims=True); p = np.clip(g + (p - g) * 1.15, 0, 1)
        r = .27; qx, qy = np.abs(X) - 1 + r, np.abs(Y) - 1 + r; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
        edge = soft(-.085, -.05, d); shade = np.clip(.75 - .45 * Y - .15 * X, .25, 1.3)[..., None]
        p = p * (1 - .55 * soft(-.16, -.05, d))[..., None]; p = p * (1 - edge[..., None]) + np.clip(col(rim) * shade, 0, 1) * edge[..., None]
        a = 1 - soft(-.012, .004, d); im = Image.fromarray((np.dstack([np.clip(p, 0, 1), a]) * 255).astype(np.uint8), "RGBA").resize((OUT, OUT), Image.LANCZOS); im.save(f"{ROOT}/icons/skills/{name}.png")


def slash(at, r, a0, a1, width, squash=1.0, tilt=0.0, seed=3):
    """A crescent from angle a0 to a1 (degrees, clockwise on the picture), thin at the start and brightest at its outer edge and end."""
    t = math.radians(tilt); x, y = X - at[0], Y - at[1]; u, v = x * math.cos(t) + y * math.sin(t), (-x * math.sin(t) + y * math.cos(t)) / squash
    d = np.hypot(u, v); p = ((np.degrees(np.arctan2(v, u)) - a0) % 360) / (a1 - a0); inside = (p >= 0) & (p <= 1); w = width * np.clip(p, 0, 1) ** .7 * (1 - soft(.9, 1, p)) + 1e-4
    q = (r - d) / w; body = soft(-.06, .02, q) * (1 - soft(0, 1, q)) ** 1.3; grain = .55 + .6 * sample(fbm(6, 4, seed), np.clip(d / r * 2 - 1, -1, 1), np.clip(p * .6 - .5, -1, 1)); return np.where(inside, body * grain * (.25 + .75 * p), 0)


def rays(at, count, inner, outer, width, seed=0, span=(0, 360)):
    """Streaks flying out of a point."""
    im = Image.new("F", (N, N)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(count):
        a = math.radians(r.uniform(*span)); i = r.uniform(inner * .6, outer * .7); o = min(i + r.uniform(.12, .5) * outer, outer * 1.15); w = r.uniform(.4, 1) * width
        c, s = math.cos(a), math.sin(a); P = lambda q, k: ((at[0] + c * q - s * k + 1) * N / 2, (at[1] + s * q + c * k + 1) * N / 2)
        d.polygon([P(i, 0), P((i + o) / 2, w), P(o, 0), P((i + o) / 2, -w)], fill=float(r.uniform(.5, 1)))
    return blur(np.asarray(im), 1)


def poly(points):
    im = Image.new("F", (N, N)); ImageDraw.Draw(im).polygon([((x + 1) * N / 2, (y + 1) * N / 2) for x, y in points], fill=1.0); return blur(np.asarray(im), 1)


def ring(at, r, w, squash=1.0):
    return np.exp(-((np.hypot(X - at[0], (Y - at[1]) / squash) - r) / w) ** 2)


def ball(at, r):
    return 1 - soft(.96, 1.02, np.hypot(X - at[0], Y - at[1]) / r)


def flames(c, at, r, way, long, seed, hot=(1.0, .86, .35), mid=(1.0, .33, .04), low=(.55, .04, .02), k=1.0):
    """A ball of fire at `at` with a tail of `long` towards `way` (degrees)."""
    t = math.radians(way); x, y = X - at[0], Y - at[1]; u, v = x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)
    n = fbm(5, 5, seed); m = fbm(4, 4, seed + 9); u2, v2 = u + (n - .5) * .35 * soft(0, long, u), v + (m - .5) * .55 * soft(-.1, long, u)
    wide = r * np.clip(1 - np.clip(u2, 0, None) / long, 0, 1) ** .75; d = np.where(u2 < 0, np.hypot(u2, v2) / r, np.abs(v2) / (wide + 1e-3)); h = np.clip(1.15 - d, 0, 1) * (1 - soft(long * .55, long, u2)) * (.65 + .6 * sample(n, u * 1.2 - .2, v * 2.2))
    c.light(blur(h, 40), mid, 1.0 * k); c.paint(soft(.02, .2, h), low); c.paint(soft(.15, .42, h), np.array(mid) * 1.3); c.paint(soft(.42, .72, h), np.array(hot) * 1.6); return c.light(soft(.7, 1.05, h), (1, .95, .8), 1.4 * k)


def blast(c, at, r, seed, hot, mid, low, rays_=26):
    """An explosion: lumps of fire round a white heart, and streaks."""
    a = np.arctan2(Y - at[1], X - at[0]); d = np.hypot(X - at[0], Y - at[1]) / r; n = fbm(6, 5, seed); lump = .78 + .22 * np.abs(np.sin(a * 3.5 + n * 3)) + (n - .5) * .55; h = np.clip(lump * 1.15 - d, 0, 1)
    c.glow(rays(at, rays_, r * .8, r * 1.9, .018, seed), mid, .9); c.light(blur(soft(0, .3, h), 40), mid, 1.0); c.paint(soft(.02, .1, h), low); c.paint(soft(.12, .3, h), np.array(mid) * 1.3); c.paint(soft(.32, .6, h), np.array(hot) * 1.5); return c.light(np.exp(-(d / .42) ** 2), (1, 1, .95), 2.2)


def bolt(at, size, angle, name="spark_05"):
    im = Image.open(f"{ROOT}/vfx/{name}.png").convert("RGBA"); w = round(size * N / 2); im = im.resize((w, w), Image.LANCZOS).rotate(angle, Image.BICUBIC, expand=True); full = Image.new("RGBA", (N, N)); full.paste(im, (round((at[0] + 1) * N / 2 - im.width / 2), round((at[1] + 1) * N / 2 - im.height / 2)))
    return np.asarray(full)[..., 3].astype(np.float32) / 255


def cracks(at, reach, seed, count=8, squash=.5):
    """Jagged lines running out over the ground."""
    im = Image.new("F", (N, N)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for i in range(count):
        a = math.tau * (i + r.uniform(-.25, .25)) / count; x, y = at; w = .035
        for k in range(6):
            a += r.uniform(-.55, .55); q = reach / 6 * r.uniform(.7, 1.3); x2, y2 = x + math.cos(a) * q, y + math.sin(a) * q * squash
            d.line([((x + 1) * N / 2, (y + 1) * N / 2), ((x2 + 1) * N / 2, (y2 + 1) * N / 2)], fill=1.0, width=max(1, round(w * N / 2))); x, y, w = x2, y2, w * .72
    return blur(np.asarray(im), 1.2)


def rock(c, at, r, seed, lit=(.52, .40, .34), dark=(.10, .06, .07), sides=9):
    """A chunk with facets, lit from the upper left."""
    q = np.random.default_rng(seed); ang = np.sort(q.uniform(0, math.tau, sides) * .25 + np.arange(sides) * math.tau / sides); P = [(at[0] + math.cos(a) * r * q.uniform(.78, 1.08), at[1] + math.sin(a) * r * q.uniform(.78, 1.08)) for a in ang]; m = (at[0] - r * .15, at[1] - r * .2)
    for i in range(sides):
        a, b = P[i], P[(i + 1) % sides]; nx, ny = (a[0] + b[0]) / 2 - m[0], (a[1] + b[1]) / 2 - m[1]; l = np.clip(.45 - (nx * .6 + ny * .8) / r * .55 + q.uniform(-.08, .08), .02, 1); c.paint(poly([m, a, b]), col(dark) * (1 - l) + col(lit) * l)
    return c


def shaft(c, tail, tip, colour, size=1.0):
    """An arrow of light."""
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L; P = lambda q, k: (tail[0] + dx * q - dy * k, tail[1] + dy * q + dx * k); w = .022 * size; h = .2 * size
    c.glow(poly([P(-.35, 0), P(L * .5, w * 2.6), P(L, 0), P(L * .5, -w * 2.6)]), colour, .55, .2); c.paint(poly([P(0, w), P(L - h * .6, w), P(L - h * .6, -w), P(0, -w)]), (.85, .62, .34))
    for s in (-1, 1): c.paint(poly([P(-.02, 0), P(-.13 * size, s * .085 * size), P(.10 * size, s * .085 * size), P(.2 * size, 0)]), np.array(colour) * (1.15 if s < 0 else .7))
    return c.glow(poly([P(L, 0), P(L - h, .085 * size), P(L - h * .7, 0), P(L - h, -.085 * size)]), colour, .5, .6).paint(poly([P(L, 0), P(L - h, .075 * size), P(L - h * .7, 0), P(L - h, -.075 * size)]), (.9, 1, .95))


FIRE = ((1.0, .80, .28), (1.0, .28, .03), (.42, .03, .02))
GOLD = ((1.0, .92, .50), (1.0, .55, .08), (.45, .16, .02))
BLUE, VIOLET, TEAL, GREEN, RED = (.25, .62, 1.0), (.58, .25, 1.0), (.15, .85, .85), (.30, 1.0, .42), (1.0, .10, .16)
RIMS = {"beginner": (.80, .66, .44), "knight": (.50, .72, 1.0), "mage": (.78, .58, 1.0), "rogue": (.36, .82, .80), "barbarian": (1.0, .60, .36), "archer": (.60, .92, .50)}


# ---------- the first sixteen ----------
def heavy():
    c = Card((.10, .05, .02), (.55, .28, .08), (.3, .4)); blast(c, (.34, .42), .42, 3, *GOLD); c.glow(slash((-.25, .55), 1.15, 255, 345, .34), (1, .7, .25), .9)
    return c.sprite("beginner_club", (-.16, -.14), 1.5, -98, (1, .7, .3), .5), "beginner"
def sweep():
    c = Card((.01, .03, .10), (.06, .26, .62)); c.glow(slash((0, .12), .84, 150, 470, .40, .62, -14, 5), BLUE, 1.1); c.glow(slash((0, .05), .62, 330, 620, .20, .62, -14, 8), (.5, .85, 1), .7)
    c.sprite("sword_legendary", (.06, -.06), 1.55, 0, BLUE, .7); front = slash((0, .12), .84, 20, 165, .30, .62, -14, 5); return c.glow(front, BLUE, .9).glow(rays((0, .1), 18, .5, 1.0, .012, 4), (.6, .9, 1), .7), "knight"
def charge():
    c = Card((.01, .03, .10), (.10, .28, .70), (.2, 0))
    for i in range(9): y = -.75 + i * .19; c.glow(poly([(-1.1, y + .01), (.1, y - .03), (.3, y), (.1, y + .03)]), BLUE, .35 + .25 * (i % 3), .4)
    c.glow(slash((-.35, 0), 1.18, -62, 62, .34, 1, 0, 6) + slash((-.35, 0), 1.18, -62, 62, .34, 1, 0, 6)[::-1], BLUE, .8)
    def shield(k, s=1.0): return poly([(.1 + x * s * .52 * k, y * s * .66 * k - .02) for x, y in [(0, -1), (.55, -.84), (1, -.74), (1, 0), (.8, .5), (.45, .82), (0, 1.05), (-.45, .82), (-.8, .5), (-1, 0), (-1, -.74), (-.55, -.84)]])
    m = shield(1); c.light(blur(m, 24), BLUE, 1.2); g = np.clip(.95 - .5 * Y - .5 * (X - .1), .2, 1.6)[..., None]; c.paint(m, col((1.0, .62, .18)) * g); c.paint(shield(.84), col((.03, .13, .50)) * g * 1.3); c.paint(shield(.84) * (X > .1), col((.02, .08, .34)) * g * 1.2)
    star = poly([(.1 + math.sin(i * math.pi / 8) * (.36 if i % 4 == 0 else .2 if i % 2 == 0 else .08), -.03 - math.cos(i * math.pi / 8) * (.42 if i % 4 == 0 else .2 if i % 2 == 0 else .08)) for i in range(16)]); return c.glow(star, (1, .75, .3), .7), "knight"
def finisher():
    c = Card((.10, .05, .01), (.75, .42, .08), (0, .3)); beam = np.exp(-(X / (.20 + .05 * Y)) ** 2) * (1 - soft(.45, .75, Y)); c.light(blur(beam, 14), (1, .62, .15), 1.5); c.light(np.exp(-(X / .08) ** 2) * (Y < .6), (1, .9, .6), .9)
    c.glow(cracks((0, .62), .95, 5, 9, .38), (1, .5, .08), .8); blast(c, (0, .62), .36, 8, *GOLD, 30); c.glow(ring((0, .62), .72, .03, .36), (1, .7, .2), .8)
    return c.sprite("sword_legendary", (0, -.14), 1.5, -135, (1, .75, .3), .9), "knight"
def fireball():
    c = Card((.12, .02, .01), (.60, .14, .02), (-.2, .2)); flames(c, (-.24, .24), .50, -45, 1.55, 11); c.glow(slash((-.24, .24), .40, 60, 250, .16, 1, 0, 3), (1, .6, .1), .5); return c.glow(rays((-.2, .2), 26, .5, 1.1, .016, 6), (1, .5, .1), .8), "mage"
def burst():
    c = Card((.04, .01, .12), (.34, .10, .80)); 
    for i in range(6): c.glow(bolt((math.cos(i * 1.047) * .52, math.sin(i * 1.047) * .52), .95, 90 - i * 60, "spark_05" if i % 2 else "spark_06"), VIOLET, .6)
    c.glow(ring((0, 0), .78, .022), VIOLET, .9); c.glow(ring((0, 0), .66, .010), (.8, .6, 1), .6)
    for i in range(8): a = i * math.pi / 4 + .39; c.glow(poly([(math.cos(a) * .78 + math.cos(a + k) * r, math.sin(a) * .78 + math.sin(a + k) * r) for k, r in ((0, .13), (1.57, .05), (3.14, .13), (4.71, .05))]), (1, .7, .95), .5)
    return blast(c, (0, 0), .40, 21, (.95, .62, 1.0), (.50, .14, 1.0), (.14, .02, .38), 34), "mage"
def meteor():
    c = Card((.10, .01, .03), (.60, .12, .03), (-.15, .25), 4); flames(c, (-.18, .20), .62, -50, 1.9, 31, k=.9); flames(c, (.62, .30), .13, -50, .6, 5, k=.5); flames(c, (-.62, -.42), .11, -50, .5, 6, k=.5)
    rock(c, (-.20, .22), .46, 12, (.50, .27, .18), (.05, .02, .03), 11); c.glow(cracks((-.24, .18), .48, 9, 7, 1.0) * ball((-.20, .22), .44), (1, .38, .04), 1.0); return c.glow(rays((-.2, .25), 22, .6, 1.2, .016, 3), (1, .5, .1), .7), "mage"
def knives():
    c = Card((.01, .06, .07), (.03, .36, .40), (0, .7))
    for a, k in ((-34, .6), (34, .6), (0, .9)):
        t = math.radians(a); c.glow(poly([(math.sin(t) * .1, .9), (math.sin(t) * 1.0 - math.cos(t) * .10, .8 - math.cos(t) * 1.1), (math.sin(t) * 1.5, .85 - math.cos(t) * 1.75), (math.sin(t) * 1.0 + math.cos(t) * .10, .8 - math.cos(t) * 1.1)]), TEAL, k * .8, .3)
    c.sprite("dagger_epic", (-.46, .04), 1.15, 79, TEAL, .6); c.sprite("dagger_epic", (.46, .04), 1.15, 11, TEAL, .6); return c.sprite("dagger_epic", (0, -.12), 1.35, 45, TEAL, .9).glow(rays((0, .9), 20, .7, 1.8, .012, 9, (215, 325)), TEAL, .7), "rogue"
def shadow():
    c = Card((.03, .01, .08), (.22, .06, .50), (.2, -.2)); n = fbm(4, 5, 3)
    for i in range(7): y = -.9 + i * .28; c.glow(poly([(-1.1, y + .62), (.3, y - .02), (.9, y - .25), (.3, y + .05)]), (.45, .15, 1), .35 + .2 * (i % 2), .3)
    c.light(blur(soft(.5, .75, n) * soft(.9, -.4, X), 8), (.25, .05, .5), .9)
    for i, k in enumerate((.25, .42, .62)): c.sprite("dagger_epic", (-.52 + i * .2, .46 - i * .17), 1.4, 0, VIOLET, .3, tint=(.45, .2, 1.0), alpha=k)
    return c.sprite("dagger_epic", (.16, -.10), 1.55, 0, (.7, .35, 1), .9), "rogue"
def assassinate():
    c = Card((.08, .0, .02), (.50, .02, .07)); blast(c, (0, 0), .24, 14, (1, .45, .40), (1, .05, .10), (.25, 0, .03), 30)
    for s in (1, -1):
        m = poly([(-1.02, -.86), (-.05, -.10), (1.02, .86), (.05, .10)]); m = m if s > 0 else m[:, ::-1]; c.glow(m, RED, 1.0, 1.0)
    return c.sprite("dagger_legendary", (0, 0), 1.5, 0, RED, .6).glow(rays((0, 0), 22, .4, 1.1, .014, 2), (1, .3, .25), .8), "rogue"
def whirlwind():
    c = Card((.09, .03, .01), (.50, .20, .06), (0, .1))
    for i in range(7): t = i / 6; r = .20 + .72 * t; y = .74 - 1.36 * t; c.glow(slash((.10 * math.sin(i * 1.7), y), r, 160 + i * 47, 480 + i * 47, .20 + .12 * t, .34, -8, i), (1, .62, .30), .75, .7)
    c.sprite("axe_legendary", (0, -.05), 1.25, 18, (1, .6, .25), .7)
    for i in (1, 3, 5): t = i / 6; r = .20 + .72 * t; y = .74 - 1.36 * t; c.glow(slash((.10 * math.sin(i * 1.7), y), r, 10, 175, .13, .34, -8, i + 9), (1, .72, .40), .8)
    return c.glow(rays((0, .75), 20, .3, 1.3, .014, 3, (200, 340)), (1, .6, .2), .6), "barbarian"
def leap():
    c = Card((.10, .03, .01), (.62, .22, .05), (.2, .5)); c.glow(cracks((.22, .62), .95, 3, 9, .36), (1, .42, .05), .8); blast(c, (.22, .60), .36, 17, *FIRE, 30); c.glow(ring((.22, .62), .66, .03, .34), (1, .55, .15), .8); c.glow(slash((-.55, .75), 1.22, 265, 352, .42, 1, 0, 2), (1, .5, .12), .9)
    for i, p in enumerate([(-.62, .35), (.82, .12), (-.35, .78), (.72, -.25)]): rock(c, p, .09 + .03 * (i % 2), i + 4)
    return c.sprite("axe_legendary", (.02, -.02), 1.4, -105, (1, .55, .2), .8), "barbarian"
def quake():
    c = Card((.10, .02, .01), (.65, .20, .04), (0, .1)); c.light(soft(-.35, .7, Y) * .6, (1, .28, .04)); blast(c, (0, -.02), .34, 23, *FIRE, 34)
    for i, (x, y, r) in enumerate([(-.74, .18, .24), (.74, .16, .25), (-.46, -.10, .20), (.47, -.12, .21), (-.30, -.58, .11), (.34, -.62, .12), (0, -.80, .09), (-.80, -.42, .10), (.82, -.44, .10)]): rock(c, (x, y), r, i + 20)
    ground = (Y > .34 + .05 * np.sin(X * 9) + .05 * np.sin(X * 23)); c.paint(blur(ground.astype(np.float32), 1), col((.15, .07, .05)) * (1.3 - .6 * Y)[..., None] * (.6 + .8 * fbm(8, 4, 2))[..., None]); return c.glow(cracks((0, .48), 1.25, 31, 11, .46) * soft(.30, .42, Y), (1, .36, .03), 1.3), "barbarian"
def volley():
    c = Card((.01, .07, .03), (.08, .40, .12), (0, .8))
    for a in (-44, 44, -23, 23, 0): t = math.radians(a); shaft(c, (math.sin(t) * .35, .95 - math.cos(t) * .35), (math.sin(t) * 1.45, .95 - math.cos(t) * (1.72 if a == 0 else 1.55)), GREEN, 1.5 if a == 0 else 1.2)
    return c.glow(rays((0, 1), 24, .6, 1.9, .012, 5, (215, 325)), (.6, 1, .5), .7), "archer"
def evade():
    c = Card((.01, .07, .05), (.06, .38, .24), (.1, -.1)); c.glow(slash((-.1, .1), .88, 60, 290, .26, .8, 20, 4), (.3, 1, .65), .9); c.glow(slash((-.05, .15), .62, 80, 300, .15, .8, 20, 7), (.6, 1, .8), .6); c.sprite("bow_legendary", (-.05, .04), 1.55, 0, GREEN, .6); shaft(c, (-.35, .35), (.80, -.80), GREEN, 1.5); return c.glow(rays((.7, -.7), 18, .2, .8, .012, 5), (.6, 1, .5), .7), "archer"
def rain():
    c = Card((.01, .06, .05), (.07, .36, .20), (0, .6)); c.glow(ring((0, .62), .80, .03, .36), GREEN, .9); c.glow(ring((0, .62), .56, .015, .36), (.6, 1, .6), .7); blast(c, (0, .60), .26, 40, (.85, 1, .55), (.20, .85, .22), (.02, .25, .08), 24)
    for x, y, s in ((-.78, .0, .9), (.60, -.14, .9), (-.42, .50, 1.1), (.34, .46, 1.1), (-.05, .18, 1.5), (.86, .36, .9)): shaft(c, (x + .30, y - .88), (x, y), GREEN, s * 1.15)
    return c, "archer"


# ---------- the twenty-eight of the weapon paths ----------
WATER, FOAM, SPARK, EMBER, STEELY = (.05, .62, .80), (.72, 1.0, .96), (1.0, .88, .30), (1.0, .48, .12), (.80, .86, .98)


def turn(points, at, deg, size=1.0):
    """Points of a shape that looks to the right, turned clockwise, scaled and moved."""
    t = math.radians(deg); return [(at[0] + (x * math.cos(t) - y * math.sin(t)) * size, at[1] + (x * math.sin(t) + y * math.cos(t)) * size) for x, y in points]
def curve(points, n=14):
    """A smooth line through the points."""
    P = np.array([points[0], *points, points[-1]], np.float32); out = []
    for i in range(1, len(P) - 2):
        for t in np.arange(n) / n: a, b, d, e = P[i - 1:i + 3]; out.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    return np.array(out + [P[-1]])
def stroke(points, w0, w1=0.0, w2=None):
    """A line whose half width goes from w0 over w1 (the middle) to w2."""
    P = np.array(points, np.float32); w = np.interp(np.linspace(0, 1, len(P)), (0, 1) if w2 is None else (0, .5, 1), (w0, w1) if w2 is None else (w0, w1, w2)); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-6; Q = np.stack([-D[:, 1], D[:, 0]], 1) * w[:, None]
    im = Image.new("F", (N, N)); d = ImageDraw.Draw(im); px = lambda p: ((p[0] + 1) * N / 2, (p[1] + 1) * N / 2)
    for i in range(len(P) - 1): d.polygon([px(P[i] + Q[i]), px(P[i + 1] + Q[i + 1]), px(P[i + 1] - Q[i + 1]), px(P[i] - Q[i])], fill=1.0)
    for p, r in zip(P, w * N / 2): d.ellipse([px(p)[0] - r, px(p)[1] - r, px(p)[0] + r, px(p)[1] + r], fill=1.0)
    return blur(np.asarray(im), 1)
def cut(at, deg, long, w, bend=.12):
    """A swift cut: thin at both ends, a little bent."""
    return stroke(turn([(u * long, bend * (u * u - .4) * long) for u in np.linspace(-1, 1, 30)], at, deg), .002, w, .002)
def jag(a, b, seed, w=.03, wild=.22, twigs=3):
    """Lightning from a to b."""
    r = np.random.default_rng(seed); P = [np.array(a, np.float32), np.array(b, np.float32)]; amp = wild * float(np.linalg.norm(P[1] - P[0]))
    for _ in range(4):
        Q = [P[0]]
        for p, q in zip(P, P[1:]): d = q - p; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6); Q += [(p + q) / 2 + n * r.uniform(-.5, .5) * amp, q]
        P = Q; amp *= .55
    m = stroke(P, w, w * .55)
    for i in r.integers(3, 13, twigs): d = P[-1] - P[0]; t = r.choice((-1, 1)) * r.uniform(.5, .9); e = np.array([d[0] * math.cos(t) - d[1] * math.sin(t), d[0] * math.sin(t) + d[1] * math.cos(t)]) * r.uniform(.2, .35); m = np.maximum(m, jag(P[i], P[i] + e, seed + int(i) + 1, w * .4, wild, 0))
    return m
def puff(c, at, r, lit, dark, seed=0):
    """A lump of cloud, smoke or foam, lit from the upper left."""
    n = fbm(6, 4, seed); d = np.hypot(X - at[0], Y - at[1]) / r + (n - .5) * .35; l = np.clip(.55 - .55 * ((X - at[0]) * .6 + (Y - at[1]) * .8) / r + (n - .5) * .5, 0, 1)[..., None]
    return c.paint(1 - soft(.84, 1.0, d), col(dark) * (1 - l) + col(lit) * l)
def drop(c, at, r, deg=-90, colour=WATER, lit=FOAM):
    """A drop flying towards `deg`, its tail behind it."""
    m = poly(turn([(math.cos(a) * (1 if math.cos(a) > 0 else 2.2), math.sin(a) * (1 if math.cos(a) > 0 else 1 + math.cos(a) * .95)) for a in np.linspace(0, math.tau, 40)], at, deg, r)); c.light(blur(m, 10), colour, .5); c.paint(m, np.array(colour) * 1.1)
    return c.paint(ball((at[0] - r * .25, at[1] - r * .25), r * .42), lit)
def fire(c, h, hot=FIRE[0], mid=FIRE[1], low=FIRE[2]):
    """Paints a height map as fire."""
    c.light(blur(h, 34), mid, 1.0); c.paint(soft(.02, .2, h), low); c.paint(soft(.15, .42, h), np.array(mid) * 1.3); c.paint(soft(.42, .72, h), np.array(hot) * 1.6); return c.light(soft(.7, 1.05, h), (1, .95, .8), 1.3)
def facet(c, points, lit, at, deg, size):
    """A flat painted piece of a weapon with a dark outline."""
    m = poly(turn(points, at, deg, size)); c.paint(soft(.02, .3, blur(m, 5)), (.02, .02, .04)); return c.paint(m, lit)
def quarrel(c, tip, deg, size=1.0, colour=GREEN, alpha=.5, long=0.0):
    """A crossbow bolt: short, thick, with a steel head; `long` makes its shaft longer."""
    e = -1.02 - long; c.glow(poly(turn([(e - 1, 0), (-.5, .07), (-.1, 0), (-.5, -.07)], tip, deg, size)), colour, alpha, .1); facet(c, [(e, .034), (-.2, .034), (-.2, -.034), (e, -.034)], (.30, .14, .05), tip, deg, size); c.paint(poly(turn([(e, -.004), (-.2, -.004), (-.2, -.034), (e, -.034)], tip, deg, size)), (.80, .48, .22))
    for s in (1, -1):
        facet(c, [(e + .36, s * .012), (e + .22, s * .115), (e - .08, s * .115), (e + .04, s * .012)], np.array(colour) * (.35 if s > 0 else .95), tip, deg, size)
        for k in (.10, .20): c.paint(poly(turn([(e + k, s * .02), (e + k - .10, s * .115), (e + k - .08, s * .115), (e + k + .02, s * .02)], tip, deg, size)), np.array(colour) * (.12 if s > 0 else .45))
    facet(c, [(0, 0), (-.26, .105), (-.20, 0), (-.26, -.105)], (.40, .46, .55), tip, deg, size); return c.paint(poly(turn([(0, 0), (-.26, -.105), (-.20, 0)], tip, deg, size)), (1, 1, 1))


def flurry():
    c = Card((.01, .03, .10), (.05, .20, .52))
    for at, a, w in (((.04, -.34), 8, .085), ((.10, .22), -38, .085), ((.24, -.02), -88, .095)): m = cut(at, a, 1.0, w, .2); c.glow(m, BLUE, 1.0, .5); c.glow(cut((at[0], at[1] + .01), a, .9, w * .35, .2), (.7, .9, 1), .6, 1.0)
    return c.sprite("reinforced_sword", (-.14, .18), 1.45, 0, BLUE, .5).glow(rays((.16, -.08), 24, .4, 1.1, .016, 12), (.6, .9, 1), .8), "knight"
def thrust():
    c = Card((.01, .03, .10), (.08, .26, .70), (.5, 0))
    for i in range(10): y = -.80 + i * .178; c.glow(poly([(-1.1, y + .012), (.15 + .1 * (i % 3), y * .55), (.5, y * .22), (.15, y * .55 - .02)]), BLUE, .3 + .2 * (i % 3), .3)
    for x, r, k in ((-.12, .62, .6), (.18, .44, .8), (.42, .27, 1.0)): c.glow((np.exp(-((np.hypot((X - x) / .32, Y) - r) / .035) ** 2)), (.45, .8, 1), .55 * k)
    c.sprite("sword_epic", (-.20, 0), 1.62, -45, BLUE, .7); star = poly([(.66 + math.cos(i * math.pi / 4) * (r := (.46 if i % 4 == 0 else .62) if i % 2 == 0 else .07), math.sin(i * math.pi / 4) * r) for i in range(8)])
    return c.glow(star, (.6, .85, 1), .9, 1.0).light(np.exp(-(np.hypot(X - .66, Y) / .15) ** 2), (1, 1, 1), 1.6), "knight"
def swordstorm():
    c = Card((.01, .02, .09), (.03, .15, .48)); c.light(np.exp(-(np.hypot(X, Y) / .26) ** 2), (.5, .85, 1), 1.5); c.glow(ring((0, 0), .22, .016), BLUE, .8)
    for i in range(6): c.glow(slash((0, 0), .86, i * 60 - 78, i * 60 - 12, .24, 1, 0, i), BLUE, .6, .3)
    for i in range(6):
        t = math.radians(i * 60); at, d = (math.cos(t) * .58, math.sin(t) * .58), i * 60 + 62; c.light(blur(poly(turn([(.5, 0), (.3, .09), (-.4, .09), (-.4, -.09), (.3, -.09)], at, d)), 14), BLUE, 1.6)
        for p, k in (([(.48, 0), (.32, .085), (-.20, .065), (-.20, 0)], (.16, .46, 1.0)), ([(.48, 0), (.32, -.085), (-.20, -.065), (-.20, 0)], (.80, 1.1, 1.3)), ([(-.16, .17), (-.24, .15), (-.24, -.15), (-.16, -.17)], (.55, .85, 1.2)), ([(-.24, .035), (-.42, .035), (-.42, -.035), (-.24, -.035)], (.20, .40, .95))): facet(c, p, k, at, d, 1)
    return c.glow(rays((0, 0), 18, .2, .6, .010, 4), (.6, .9, 1), .7), "knight"
def cleave():
    c = Card((.09, .05, .01), (.70, .40, .09), (.1, -.3)); n = fbm(8, 4, 2); ground = soft(-.02, .02, Y + .08 + .03 * np.sin(X * 13)); c.paint(ground, col((.20, .11, .06)) * (.5 + 1.0 * n)[..., None] * np.clip(1.25 - .7 * Y, .3, 1.5)[..., None])
    mid = .12 * np.sin(Y * 11) + .05 * np.sin(Y * 31) - .28 * (Y - .1); w = np.clip((Y + .06) * .40, 0, 1); gap = (1 - soft(-.015, .015, np.abs(X - mid) - w)) * ground; c.light(blur(gap, 30), GOLD[1], 1.5); c.paint(blur(np.abs(X - mid) < w + .05, 1) * ground, (.42, .24, .12)); c.paint(gap, np.array(GOLD[1]) * 1.2); c.light(np.exp(-((X - mid) / (w * .6 + .01)) ** 2) * ground, (1, .8, .4), 1.6)
    c.glow(cracks((0, .0), 1.0, 12, 8, .6) * ground, GOLD[1], .7); A, d = (.02, .10), -62
    for p, k in (([(0, 0), (.28, .25), (1.15, .25), (1.15, 0)], (.34, .38, .50)), ([(0, 0), (.28, -.25), (1.15, -.25), (1.15, 0)], (.92, .95, 1.0)), ([(.30, .04), (1.15, .04), (1.15, -.04), (.30, -.04)], (.50, .56, .70)), ([(1.10, .42), (1.24, .30), (1.24, -.30), (1.10, -.42)], (1.0, .62, .16)), ([(1.24, .06), (1.8, .06), (1.8, -.06), (1.24, -.06)], (.42, .12, .08))): facet(c, p, k, A, d, .84)
    c.light(stroke(turn([(.02, -.02), (.28, -.25), (1.15, -.25)], A, d, .84), .012, .012), (1, .9, .6), 1.2); c.glow(rays(A, 26, .25, .95, .018, 6, (150, 390)), GOLD[1], .9); return c.light(np.exp(-(np.hypot(X - A[0], Y - A[1]) / .17) ** 2), (1, .9, .6), 2.0), "knight"
def warcry():
    c = Card((.02, .03, .09), (.10, .20, .46), (.3, -.3)); far = np.cos(np.arctan2(Y + .02, X + .02) + math.radians(48))
    for i in range(4): c.glow(ring((-.02, .02), .62 + i * .20, .034 - .004 * i) * soft(.55, .85, far), (1, .72, .28), 1.1 - .12 * i)
    P = curve([(-.84, -.10), (-.76, .28), (-.46, .58), (-.08, .50), (.12, .18), (.20, -.10)], 20); e = math.radians(-76); u, v = (X - .21) * math.cos(e) + (Y + .14) * math.sin(e), -(X - .21) * math.sin(e) + (Y + .14) * math.cos(e); m = stroke(P, .035, .13, .30) * (1 - soft(-.01, .01, u)); c.light(blur(m, 26), GOLD[1], 1.0); c.paint(soft(.02, .3, blur(m, 5)), (.05, .02, .01)); g = np.clip(1.0 - .9 * (Y - .1) - .2 * X, .25, 1.7)[..., None]; c.paint(m, col((1.0, .58, .13)) * g)
    c.paint(stroke(P + np.array([-.03, -.04]), .010, .03, .05) * m, (1, .93, .62))
    for q, w in ((.30, .115), (.52, .155), (.74, .225)): i = int(q * (len(P) - 1)); d = P[i + 1] - P[i - 1]; c.paint(stroke([P[i] - np.array([-d[1], d[0]]) / np.linalg.norm(d) * w, P[i] + np.array([-d[1], d[0]]) / np.linalg.norm(d) * w], .045, .045) * m, col((.12, .32, 1.0)) * g)
    q = np.hypot(u / .11, v / .34); c.paint(1 - soft(.97, 1.03, q), (1, .80, .36)); c.paint(1 - soft(.76, .82, q), (.16, .05, .02)); c.light(np.exp(-(q / .6) ** 2), (1, .7, .3), 1.0)
    return c.glow(rays((.24, -.18), 26, .5, 1.2, .018, 3, (-100, 10)), (1, .8, .4), .8), "knight"


def flamewave():
    c = Card((.10, .02, .01), (.42, .08, .02), (.3, 0)); n, m = fbm(7, 5, 71), fbm(4, 4, 72); y = (Y + .04) / .86; lead = .76 - .62 * y * y - X + (m - .5) * .05; end = np.clip(1 - y * y, 0, 1) ** .6
    for k, f, s, w in ((.8, 4.0, .3, 1.5), (1.15, 5.5, .0, .95)):
        t = np.abs(np.sin((Y - .22 * lead * Y) * f * 1.57 + s + (m - .5) * 2.2)); long = w * end * (.30 + .70 * t) * (.75 + .5 * n) + .01; h = np.where(lead > 0, 1.12 - lead / long, 1 + lead / .035) * soft(0, .25, end); fire(c, np.clip(h * k * (.72 + .5 * n), 0, 1.1))
    c.glow((np.exp(-((lead - .035) / .022) ** 2)) * end, (1, .8, .4), .8, .8)
    for i, (x, v, r) in enumerate(((-.62, -.62, .07), (-.74, .60, .06), (-.30, .76, .06))): flames(c, (x, v), r, 180, .30, i + 3, k=.5)
    return c.glow(rays((-1.6, 0), 30, 1.6, 2.6, .018, 8, (-28, 28)), EMBER, .8), "mage"
def waterorb():
    c = Card((.00, .04, .08), (.01, .24, .32)); r = .54; d = np.hypot(X, Y - .04) / r; z = np.sqrt(np.clip(1 - d * d, 0, 1)); m = ball((0, .04), r); a = np.arctan2(Y - .04, X); n = fbm(4, 5, 9); spin = lambda s, f: curve([(math.cos(s + k * .5) * (.60 + .055 * k) , .04 + f * math.sin(s + k * .5) * (.60 + .055 * k)) for k in range(6)])
    for i in range(5): P = spin(i * math.tau / 5, 1); w = stroke(P, .012, .085, .015); c.light(blur(w, 12), WATER, .8); c.paint(w, (.03, .55, .68)); c.paint(stroke(P - P * .035, .004, .028, .004), FOAM); p = P[-1] * 1.07; drop(c, p, .052, i * 72 + 150 + 70); drop(c, P[46] * 1.16, .032, i * 72 + 130)
    c.light(blur(m, 28), WATER, 1.2); l = np.clip(.45 - .6 * (X * .6 + Y * .8) / r + .15 * z, 0, 1)[..., None]; c.paint(m, col((.0, .07, .22)) * (1 - l) + col((.04, .66, .78)) * l); s = np.sin(a * 2 + d * 7.0 + n * 4); c.paint(soft(.35, .55, s) * m * .6, (.06, .80, .86)); c.paint(soft(.86, .96, s) * m, FOAM); c.light(m * soft(.74, 1, d), FOAM, .8)
    c.paint(blur((np.hypot((X + .20) / .15, (Y + .24) / .085) < 1).astype(np.float32), 4), (1.2, 1.3, 1.3)); return c.glow(rays((0, .04), 18, .9, 1.25, .014, 3), FOAM, .5), "mage"
def geyser():
    c = Card((.00, .04, .08), (.01, .24, .34), (0, .3)); n = fbm(5, 5, 14); c.glow(ring((0, .66), .76, .03, .30), WATER, .9); c.glow(ring((0, .66), .52, .02, .30), FOAM, .6)
    for s in (-1, 1):
        for x, top, y, k in ((.34, -.76, -.14, .065), (.62, -.60, .08, .075), (.50, -.30, .36, .055), (.80, -.40, .34, .05)): P = curve([(s * .06, -.05), (s * x * .38, top + .04), (s * x * .82, top + .16), (s * x, y)]); m = stroke(P, .07, k, .014); c.light(blur(m, 10), WATER, .4); c.paint(m, (.03, .50, .66)); c.paint(stroke(P - np.array([0, k * .4]), .01, k * .35, .004), FOAM); drop(c, (s * x, y + .07), k * .8, 90)
    w = .17 + .16 * soft(.25, .72, Y) + .05 * soft(.1, -.7, Y); u = (X + (n - .5) * .08) / w; m = (1 - soft(.9, 1.0, np.abs(u))) * soft(-.76, -.70, Y + .16 * u * u - .10 * n) * (1 - soft(.70, .76, Y + X * X * .8)); c.light(blur(m, 26), WATER, 1.0); s = sample(fbm(9, 4, 15), u * .8, Y * .22)
    c.paint(m, col((.0, .22, .42)) * (1 - s[..., None]) + col((.08, .78, .86)) * s[..., None]); c.paint(m * soft(.55, .72, s) * (1 - u * u), FOAM); c.paint(m * np.exp(-((u + .5) / .16) ** 2), FOAM); c.paint(m * soft(-.40, -.72, Y), (1.1, 1.3, 1.3))
    for i, (x, y, r) in enumerate([(-.44, .64, .11), (.44, .64, .11), (-.28, .68, .15), (.28, .68, .15), (-.10, .74, .15), (.11, .75, .14)]): puff(c, (x, y), r, (1.1, 1.3, 1.3), (.05, .55, .70), i + 3)
    for x, y, r in ((-.20, -.86, .035), (.24, -.84, .04), (-.50, -.74, .03), (.56, -.78, .03), (-.80, -.10, .03), (.86, -.16, .03)): drop(c, (x, y), r, -90 + x * 60)
    return c.glow(rays((0, .6), 18, .4, 1.2, .012, 3, (205, 335)), FOAM, .5), "mage"
def tidal():
    c = Card((.00, .05, .10), (.03, .36, .46), (.3, -.3)); n = fbm(6, 5, 24); O = curve([(-1.2, .30), (-.80, -.05), (-.50, -.48), (-.05, -.76), (.42, -.66), (.68, -.34), (.66, -.04)], 16); I = curve([(.66, -.04), (.48, -.26), (.22, -.28), (.02, -.06), (.02, .26), (.24, .52), (.62, .62), (1.2, .58)], 16); m = poly([*map(tuple, O), *map(tuple, I), (1.2, 1.2), (-1.2, 1.2)]); c.light(blur(m, 30), WATER, 1.0)
    g = soft(.9, -.8, Y)[..., None]; c.paint(m, (col((.0, .13, .30)) * (1 - g) + col((.03, .66, .78)) * g) * (.75 + .5 * n)[..., None])
    for k in range(1, 7): t = k / 7; J = np.array([O[round(q * (len(O) - 1))] * (1 - t) + I[round((1 - q) * (len(I) - 1) * .78)] * t for q in np.linspace(0, 1, 60)]); c.paint(stroke(J, .006, .020, .012) * m * (.9 if k % 2 else .55), (.30, .95, .95) if k % 2 else (.0, .30, .48))
    c.paint(stroke(I[:70], .012, .030, .008) * .9, FOAM); c.paint(stroke(O[20:], .008, .03, .05), FOAM)
    for i, q in enumerate(np.linspace(.50, 1, 9)): p = O[round(q * (len(O) - 1))]; puff(c, (p[0] + .02, p[1]), .075 + .05 * q * (1 + .4 * (i % 2)), (1.2, 1.35, 1.35), (.10, .65, .78), i)
    for i in range(10): puff(c, (-.95 + i * .21, .84 + .05 * math.sin(i * 2.1)), .15, (1.0, 1.25, 1.25), (.04, .48, .62), i + 30)
    for x, y, r in ((.80, .12, .05), (.60, .16, .035), (.86, -.16, .035), (.72, .34, .04), (-.34, -.80, .035), (.44, .06, .03)): drop(c, (x, y), r, 90)
    return c, "mage"
def bolt_():
    c = Card((.05, .02, .13), (.34, .16, .72), (0, .3)); c.glow(jag((-.55, -1.0), (-.72, .1), 5, .014) + jag((.62, -1.0), (.70, .0), 6, .014), VIOLET, .8); c.glow(cracks((-.06, .70), .95, 5, 9, .34), SPARK, .6); blast(c, (-.06, .70), .24, 9, (1, .95, .6), (.80, .45, 1.0), (.20, .05, .45), 26)
    Z = [(.16, -1.1), (.62, -1.1), (.20, -.30), (.52, -.34), (-.10, .74), (.06, .02), (-.30, .08)]; m = poly(Z); c.light(blur(m, 36), VIOLET, 1.8); c.light(blur(m, 14), SPARK, 1.4); c.paint(soft(.05, .4, blur(m, 6)), (1, .62, .08)); c.paint(m, np.array(SPARK) * 1.5); c.light(soft(.55, 1, blur(m, 12)), (1, 1, .9), 1.5)
    return c.glow(rays((-.06, .70), 22, .3, 1.0, .014, 4, (180, 360)), SPARK, .8), "mage"
def chain():
    c = Card((.05, .02, .13), (.28, .12, .62)); P = [(-.56, .44), (.04, -.54), (.60, .36)]
    for i, (a, b) in enumerate(((0, 1), (1, 2), (2, 0))): c.glow(jag(P[a], P[b], 41 + i, .034, .24, 3), SPARK, 1.0, 1.0); c.glow(jag(P[a], P[b], 51 + i, .012, .34, 1), VIOLET, 1.0)
    for i, p in enumerate(P):
        c.light(np.exp(-(np.hypot(X - p[0], Y - p[1]) / .34) ** 2), VIOLET, .8); d = np.hypot(X - p[0], Y - p[1]) / .21; l = np.clip(1 - d * 1.15, 0, 1)[..., None] ** 1.5; c.paint(ball(p, .21), col((.20, .04, .70)) * (1 - l) + col((1.6, 1.4, .8)) * l); c.glow(ring(p, .21, .016), SPARK, .7)
        for k in range(4): t = k * 1.57 + i + .5; c.glow(jag((p[0] + math.cos(t) * .2, p[1] + math.sin(t) * .2), (p[0] + math.cos(t) * .36, p[1] + math.sin(t) * .36), 60 + k + i * 5, .012, .3, 0), SPARK, .6)
    return c, "mage"
def thunder():
    c = Card((.02, .01, .07), (.12, .06, .30), (0, .3)); c.light(soft(.2, 1.0, Y), VIOLET, .2)
    for i, (x, y, w, s) in enumerate([(-.58, .62, .020, -.10), (.60, .58, .020, .10), (-.24, .86, .034, -.06), (.28, .84, .030, .04)]): c.glow(jag((x - s * 2, -.15), (x, y), 80 + i, w, .20, 3), SPARK, 1.1, 1.0); c.light(np.exp(-(np.hypot(X - x, (Y - y) * 2) / .12) ** 2), (1, .9, .6), 1.0)
    for i, (x, y, r) in enumerate([(-.66, -.22, .24), (.66, -.22, .25), (-.38, -.46, .32), (.36, -.50, .32), (0, -.58, .36), (-.40, -.16, .25), (.38, -.16, .25), (0, -.18, .30)]): puff(c, (x, y), r, (.34, .27, .62), (.03, .02, .10), i + 5)
    c.light(np.exp(-(((Y + .06) / .14) ** 2 + (X / .7) ** 2)), (.9, .6, 1), .4); return c.glow(jag((-.52, -.34), (.50, -.44), 99, .014, .2, 3), SPARK, .7), "mage"
def ward():
    c = Card((.03, .02, .14), (.20, .16, .76)); r = .74; d = np.hypot(X, Y) / r; m = ball((0, 0), r); z = np.sqrt(np.clip(1 - d * d, .02, 1)); k = np.arcsin(np.clip(d, 0, 1)) / (d + 1e-3) * 3.3; x, y = X / r * k, Y / r * k; c.paint(m, col((.10, .08, .46)) * np.clip(1 - .7 * Y, .3, 1.7)[..., None])
    f = lambda u, v: np.maximum(np.abs(u - np.round(u)), np.maximum(np.abs((u - np.round(u)) * .5 + (v - 0) * .866), np.abs((u - np.round(u)) * .5 - v * .866))); h = 1.732; v1 = y - h * np.round(y / h); v2 = y - h * (np.round(y / h - .5) + .5); hx = np.minimum(f(x, v1), f(x + .5, v2)); c.light(soft(.43, .49, hx) * m * (.35 + .9 * d ** 2), (.55, .55, 1), 1.2)
    c.glow(m * soft(.80, 1.0, d) * .8, (.48, .36, 1), .9, .5); c.glow(ring((0, 0), r, .018), (.70, .65, 1), .9, .8)
    R = [[(0, -.36), (0, .36)], [(0, -.36), (.24, -.12), (0, .08)], [(0, .08), (-.24, -.12), (0, -.36)], [(-.22, .36), (0, .14), (.22, .36)]]
    for p in R: c.glow(stroke(p, .030, .030), (.72, .60, 1), .8, .9)
    for i in range(6): a = i * 60 - 60; t = math.radians(a); c.glow(stroke(turn([(-.08, -.05), (.0, .06), (.08, -.05)] if i % 2 else [(-.07, .05), (0, -.07), (.07, .05), (-.07, .05)], (math.cos(t) * .55, math.sin(t) * .55), a + 90), .014, .014), (.6, .7, 1), .8)
    c.light(blur((np.hypot((X + .34) / .20, (Y + .48) / .09) < 1).astype(np.float32), 8), (1, 1, 1), .9); return c.glow(rays((0, 0), 22, .80, 1.15, .014, 5), (.6, .5, 1), .8), "mage"


VENOM = (.45, 1.0, .10)
def venom():
    c = Card((.01, .05, .02), (.05, .20, .04), (0, .3)); ink = (.01, .07, .01); c.sprite("dagger_rare", (0, -.27), 1.5, -135, VENOM, .7)
    a = np.arctan2((Y - .74) / .17, X / .70); pool = 1 - soft(.96, 1.02, np.hypot(X / .70, (Y - .74) / .17) + .08 * np.sin(a * 5)); c.light(blur(pool, 24), VENOM, .8); c.paint(soft(.02, .3, blur(pool, 5)), ink); c.paint(pool, col(VENOM) * np.clip(.75 - 1.6 * (Y - .74), .3, 1)[..., None]); c.paint(ring((0, .72), .36, .03, .22) * pool, (.85, 1.1, .5))
    for x, y0, y1, w in ((-.13, -.06, .20, .036), (.13, -.10, .10, .030), (.0, .20, .50, .056)): m = np.maximum(stroke([(x, y0), (x, (y0 + y1) / 2), (x, y1)], w * 1.3, w * .55, w * 1.35), ball((x, y1), w * 1.5)); c.light(blur(m, 14), VENOM, .6); c.paint(soft(.02, .3, blur(m, 4)), ink); c.paint(m, VENOM); c.paint(stroke([(x - w * .35, y0), (x - w * .5, y1)], w * .2, w * .4), (1, 1.2, .8))
    for x, y, r in ((-.52, .42, .13), (.50, .36, .16), (-.68, .06, .07), (.72, -.02, .09), (-.40, .70, .09), (.36, .70, .07), (-.56, -.34, .05), (.62, -.40, .06)): c.paint(ball((x, y), r) * .7, np.array(VENOM) * .35); c.glow(ring((x, y), r * .92, .016), VENOM, .8); c.paint(ball((x - r * .35, y - r * .35), r * .24), (1, 1, .9))
    return c, "rogue"
def knifestorm():
    c = Card((.01, .04, .06), (.02, .24, .30)); c.glow(slash((0, 0), .46, 0, 170, .24, 1, 0, 4) + slash((0, 0), .46, 180, 350, .24, 1, 0, 5), TEAL, .9)
    for i in range(8): a = i * 45 - 90; t = math.radians(a); c.glow(poly(turn([(.05, 0), (.4, .07), (.9, 0), (.4, -.07)], (0, 0), a)), TEAL, .7, .3); c.sprite("dagger_common", (math.cos(t) * .58, math.sin(t) * .58), .68, -a - 45, TEAL, .6, tint=(.75, .95, 1.0))
    return c.glow(rays((0, 0), 30, .3, 1.1, .012, 6), (.5, 1, 1), .7).light(np.exp(-(np.hypot(X, Y) / .15) ** 2), (.7, 1, 1), 1.6), "rogue"
def cross():
    c = Card((.00, .04, .05), (.01, .22, .27)); c.glow(rays((0, -.1), 22, .5, 1.1, .018, 10), TEAL, .8)
    for s in (1, -1):
        for o, l, w in ((0, 1.1, .075), (.17, .8, .022), (-.17, .8, .022)): c.glow(cut((s * o * .7, -.10 + o * .7), -45 * s, l, w, .06 * s), TEAL, .9, .8)
    for s in (1, -1):
        at, d = (-.06 * s, .02), -45 if s > 0 else -135
        for p, k in (([(-.46, .15), (-.46, .10), (-.88, .13), (-.88, .18)], (.16, .42, .48)), ([(-.46, -.15), (-.46, -.10), (-.88, -.13), (-.88, -.18)], (.35, .85, .90)), ([(-.62, .14), (-.70, .14), (-.70, -.14), (-.62, -.14)], (.50, .16, .55)), ([(.72, 0), (.30, .12), (-.40, .19), (-.40, 0)], (.20, .28, .38)), ([(.72, 0), (.30, -.12), (-.40, -.19), (-.40, 0)], (.90, 1.0, 1.05)), ([(-.36, .24), (-.48, .24), (-.48, -.24), (-.36, -.24)], (1.0, .62, .18))): facet(c, p, k, at, d, 1.0)
        c.glow(stroke(turn([(.72, 0), (.30, -.12 * s), (-.34, -.19 * s)], at, d), .010, .008), TEAL, .6)
    return c.light(np.exp(-(np.hypot(X, Y + .04) / .10) ** 2), (.7, 1, 1), 1.2), "rogue"
def frenzy():
    c = Card((.07, .0, .07), (.46, .03, .30)); r = np.random.default_rng(17)
    for i in range(15): a = r.uniform(-75, 15) + (90 if i % 4 == 3 else 0); k = i / 14; c.glow(cut((r.uniform(-.34, .34), r.uniform(-.34, .34)), a, r.uniform(.55, .95), .016 + .034 * k, r.uniform(-.25, .25)), RED if i % 2 else (.80, .18, 1.0), .35 + .6 * k, .25 + .9 * k)
    return c.glow(rays((0, 0), 30, .3, 1.15, .014, 2), (1, .3, .6), .8), "rogue"
def smoke():
    c = Card((.03, .02, .07), (.24, .14, .44)); q = np.random.default_rng(6); c.glow(rays((0, .1), 26, .6, 1.25, .018, 4), (.7, .5, 1), .7)
    for i in range(15): t = i * math.tau / 15; k = .60 + .08 * (i % 3); puff(c, (math.cos(t) * k, .06 + math.sin(t) * k * .92), q.uniform(.20, .28), (.60, .52, .80), (.09, .06, .17), i)
    for i in range(9): t = i * math.tau / 9 + .3; puff(c, (math.cos(t) * .36, .06 + math.sin(t) * .34), q.uniform(.22, .28), (.42, .35, .62), (.05, .03, .11), i + 20)
    c.paint(blur((np.hypot(X / .46, (Y - .02) / .36) < 1).astype(np.float32), 22), (.015, .008, .04))
    for s in (-1, 1): e = poly([(s * x, y) for x, y in ((.07, .08), (.17, -.03), (.36, -.16), (.33, .04), (.20, .12))]); c.glow(e, (.95, .35, 1.0), 1.1, 1.0)
    return c, "rogue"


def axethrow():
    c = Card((.07, .015, .01), (.22, .05, .02))
    for i in range(3): a = i * 120 + 10; c.glow(slash((0, 0), .88, a - 112, a, .26, 1, 0, i + 2), (1, .30, .04), .6, .8)
    c.glow(ring((0, 0), .88, .012), (1, .75, .4), .6)
    for a, k in ((80, .35), (40, .6)): c.sprite("axe_rare", (0, 0), 1.45, a, EMBER, .2, tint=(1.0, .50, .20), alpha=k)
    return c.sprite("axe_rare", (0, 0), 1.45, 0, (1, .65, .3), .8).glow(rays((0, 0), 20, .75, 1.2, .014, 3), (1, .6, .2), .8), "barbarian"
def bloodstorm():
    c = Card((.05, .0, .01), (.18, .01, .03), (0, 0)); n = fbm(6, 5, 33); t = (.84 - Y) / 1.56; mid = .10 * np.sin(Y * 5); w = .07 + .66 * np.clip(t, 0, 1) ** 1.3; u = (X - mid) / w; m = (1 - soft(.86, 1.0, np.abs(u) + (n - .5) * .3)) * (t > 0) * (1 - soft(.96, 1.02, t + .10 * (1 - np.clip(u * u, 0, 1)) - .08)); c.light(blur(m, 30), RED, .7)
    s = .5 + .5 * np.sin((Y - .17 * w * np.sqrt(np.clip(1 - u * u, 0, 1)) * 2 + X * .22) * 30 + n * 4); l = (np.clip(.75 - .5 * u, .15, 1.2) * (.25 + .85 * s))[..., None]; c.paint(m, col((.10, .0, .01)) * (1 - l) + col((1.0, .07, .08)) * l)
    for y in (-.62, -.28, .06, .36, .62): k = .07 + .66 * ((.84 - y) / 1.56) ** 1.3; c.glow(slash((.10 * math.sin(y * 5), y), k * 1.12, 5, 190, .14 * k + .05, .30, -7, int(y * 9) + 9), (1, .25, .20), .7, .9)
    for x, y, a, z in ((-.62, -.20, 150, .66), (.66, .0, -20, .66), (-.44, .42, 200, .56), (.46, .54, -60, .50), (.06, -.42, 30, .74)): c.sprite("dagger_common", (x, y), z, a, RED, .9, tint=(1.2, .95, .95))
    return c.glow(ring((.08, .82), .46, .03, .22), RED, .9).glow(rays((0, .8), 20, .4, 1.5, .012, 5, (200, 340)), (1, .3, .2), .7), "barbarian"
def smash():
    c = Card((.09, .02, .01), (.48, .16, .03), (0, .5)); A, at, d, z = (.0, .58), (-.22, -.10), 70, .88; c.glow(slash((.9, -.1), 1.35, 120, 215, .34, 1, 0, 4), EMBER, .8, .4); c.glow(cracks(A, 1.0, 6, 9, .45), EMBER, .7)
    star = lambda k: poly([(A[0] + math.cos(i * math.pi / 11) * (r := (.66 if i % 4 == 0 else .48) if i % 2 == 0 else .24) * k * 1.15, A[1] + math.sin(i * math.pi / 11) * r * k * .85) for i in range(22)]); S = star(1); c.light(blur(S, 26), FIRE[1], 1.3); c.paint(soft(.05, .4, blur(S, 5)), (.55, .05, .01)); c.paint(S, (1.0, .36, .03)); c.paint(star(.78), (1.1, .80, .20)); c.paint(star(.5), (1.6, 1.5, 1.1))
    for p, k in (([(-.07, -.30), (.07, -.30), (.07, -1.6), (-.07, -1.6)], (.34, .15, .07)), ([(-.07, -.30), (-.01, -.30), (-.01, -1.6), (-.07, -1.6)], (.70, .36, .16)), ([(-.42, -.28), (.42, -.28), (.42, .28), (-.42, .28)], (.26, .28, .36)), ([(-.42, -.28), (.42, -.28), (.42, .06), (-.42, .06)], (.48, .52, .62)), ([(-.42, -.28), (.42, -.28), (.42, -.14), (-.42, -.14)], (.95, .98, 1.05)),
                 ([(.40, -.30), (.48, -.38), (.66, -.38), (.66, .38), (.48, .38), (.40, .30)], (.66, .28, .06)), ([(.48, -.38), (.66, -.38), (.66, .10), (.48, .10)], (1.1, .66, .20)), ([(-.40, -.30), (-.48, -.38), (-.60, -.38), (-.60, .38), (-.48, .38), (-.40, .30)], (.66, .28, .06)), ([(-.48, -.38), (-.60, -.38), (-.60, .10), (-.48, .10)], (1.1, .66, .20)), ([(.0, -.20), (.18, 0), (.0, .20), (-.18, 0)], (1.0, .58, .14)), ([(.0, -.12), (.11, 0), (.0, .12), (-.11, 0)], (.95, .06, .06))): facet(c, p, k, at, d, z)
    for i, p in enumerate([(-.78, .34), (-.60, .74), (.64, .74), (.80, .36), (-.78, -.30)]): rock(c, p, .08 + .03 * (i % 3), i + 3)
    return c.glow(rays(A, 26, .5, 1.1, .020, 8, (150, 390)), (1, .65, .2), .9), "barbarian"
def tremor():
    c = Card((.10, .03, .01), (.60, .22, .05), (.4, .1)); g = .50 + .10 * X; ground = soft(-.01, .01, Y - g); c.light(blur((np.abs(Y - g) < .05) * 1.0, 24), FIRE[1], 1.3)
    for i, (x, h, w) in enumerate([(-.84, .22, .10), (-.62, .40, .13), (-.34, .62, .17), (.0, .88, .21), (.42, 1.22, .27)]):
        y = .56 + .10 * x; lean = .30 * h; top = (x + lean, y - h); a, b, k = (x - w, y + .1), (x + w, y + .12), (x + w * .15, y + .12); m = poly([a, top, b]); c.light(blur(m, 16), EMBER, .6); c.paint(soft(.02, .3, blur(m, 5)), (.03, .01, .01)); c.paint(poly([a, top, k]), (.95, .66, .48)); c.paint(poly([k, top, b]), (.13, .06, .06)); c.paint(poly([a, (x - w * .2 + lean * .45, y - h * .45), k]), (.50, .33, .26))
    c.paint(ground, col((.17, .08, .05)) * (1.35 - .7 * Y)[..., None] * (.6 + .8 * fbm(8, 4, 2))[..., None]); c.glow(stroke([(x, .52 + .10 * x + .03 * math.sin(x * 19)) for x in np.linspace(-1.1, .9, 40)], .012, .045), FIRE[1], 1.2); c.glow(cracks((.2, .58), 1.0, 14, 9, .36) * ground, FIRE[1], .9)
    for i, p in enumerate([(-.58, -.24), (-.20, -.46), (.16, -.72), (.84, .18), (-.86, -.02), (.86, -.50)]): rock(c, p, .07 + .025 * (i % 3), i + 3)
    return c.glow(rays((.3, .5), 24, .5, 1.3, .016, 8, (200, 350)), (1, .6, .2), .8), "barbarian"
def roar():
    c = Card((.11, .03, .01), (.70, .26, .04), (0, .1)); mirror = lambda p: p + [(-x, y) for x, y in reversed(p)]
    for i in range(3): c.glow(ring((0, .16), .74 + i * .17, .022), EMBER, .9 - .15 * i)
    c.glow(rays((0, .16), 30, .7, 1.4, .022, 5), (1, .6, .2), .9)
    for k, r, t in ((.90, .0, (.30, .09, .03)), (.76, .5, (.52, .19, .06))): m = poly([(math.cos(a) * k * q, .04 + math.sin(a) * k * q) for i in range(36) for a, q in [((i + r) * math.tau / 36, 1.0 if i % 2 else .76)]]); c.paint(soft(.02, .3, blur(m, 5)), (.05, .01, .01)); c.paint(m, col(t) * np.clip(1.2 - .8 * Y, .3, 2)[..., None])
    for s in (-1, 1): c.paint(ball((s * .42, -.48), .15), (.60, .25, .09)); c.paint(ball((s * .42, -.46), .08), (.16, .05, .03))
    F = mirror([(0, -.56), (.24, -.54), (.46, -.34), (.52, -.04), (.50, .34), (.36, .68), (.16, .80), (0, .82)]); m = poly(F); c.paint(soft(.02, .3, blur(m, 6)), (.05, .01, .01)); c.paint(m, col((.90, .46, .15)) * np.clip(1.0 - .7 * Y - .25 * X, .25, 1.6)[..., None])
    c.paint(poly(mirror([(0, -.50), (.07, -.48), (.10, -.14), (0, -.12)])), (1.0, .66, .30)); M = mirror([(0, .08), (.20, .06), (.37, .16), (.36, .42), (.22, .66), (0, .71)]); m = poly(M); c.paint(soft(.02, .4, blur(m, 5)), (.12, .02, .01)); c.paint(m, (.20, .01, .01)); c.light(m * np.exp(-(np.hypot(X, Y - .40) / .22) ** 2), FIRE[1], 2.6); c.light(m * np.exp(-(np.hypot(X, Y - .38) / .11) ** 2), (1, .9, .5), 2.2)
    c.paint(poly(mirror([(0, -.17), (.15, -.16), (.11, -.03), (0, .04)])), (.08, .02, .02))
    for s in (-1, 1):
        for p in ([(.33, .11), (.19, .07), (.25, .38)], [(.14, .07), (.03, .08), (.085, .19)], [(.30, .57), (.17, .68), (.20, .38)], [(.13, .69), (.03, .70), (.08, .58)]): c.paint(poly([(s * x, y) for x, y in p]), (1.3, 1.2, 1.0))
        c.paint(poly([(s * x, y) for x, y in ((.12, -.14), (.42, -.36), (.45, -.24), (.38, -.12), (.20, -.07))]), (.10, .02, .01)); c.glow(poly([(s * x, y) for x, y in ((.17, -.14), (.39, -.27), (.36, -.14), (.24, -.10))]), (1, .75, .15), .8, .8); c.paint(poly([(s * x, y) for x, y in ((.09, -.20), (.45, -.46), (.48, -.33), (.14, -.13))]), (.36, .13, .04))
    return c, "barbarian"


def pin():
    c = Card((.01, .06, .04), (.07, .38, .18)); d = -38; t = math.radians(d); u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t); R = [(np.exp(-((np.hypot((u - x) / .34, v) - r) / .030) ** 2), u - x, k) for x, r, k in ((-.52, .36, .7), (-.06, .50, .9), (.40, .62, 1.0))]
    for m, q, k in R: c.glow(m * (q > 0), GREEN, .8 * k)
    c.glow(poly(turn([(-1.3, 0), (0, .05), (1.0, 0), (0, -.05)], (0, 0), d)), (.7, 1, .5), 1.0, .6); tip = (math.cos(t) * 1.0, math.sin(t) * 1.0); quarrel(c, tip, d, 1.3, GREEN, .7, .28)
    for m, q, k in R: c.glow(m * (q <= 0), (.5, 1, .55), 1.0 * k)
    return c.glow(rays(tip, 20, .2, .8, .014, 4), (.8, 1, .6), .8).light(np.exp(-(np.hypot(X - tip[0], Y - tip[1]) / .06) ** 2), (1, 1, .9), .9), "archer"
def rapid():
    c = Card((.01, .07, .03), (.09, .42, .14), (.3, 0))
    for i in range(12): y = -.84 + i * .155; c.glow(poly([(-1.1, y + .008), (.1 + .25 * (i % 4), y), (-1.1, y - .008)]), (.6, 1, .5), .3 + .2 * (i % 3), .3)
    for x, y, s in ((.42, -.50, 1.05), (.62, .52, 1.05), (.88, .0, 1.35)): c.glow(poly([(-1.2, y + .05), (x - .3, y + .09), (x, y), (x - .3, y - .09), (-1.2, y - .05)]), GREEN, .5, .1); c.glow(slash((x - .42 * s, y), .44 * s, -55, 55, .10, 1, 0, 3), (.7, 1, .5), .7); quarrel(c, (x, y), 0, s, GREEN, .5)
    return c, "archer"
def firebolt():
    c = Card((.10, .03, .01), (.52, .16, .03), (.3, .3)); d = 40; t = math.radians(d); A = (.40, .34); flames(c, A, .40, d + 180, 1.55, 44, k=.9); blast(c, (A[0] + .06, A[1] + .05), .34, 19, *FIRE, 34)
    quarrel(c, (.60, .50), d, 1.45, GREEN, .2); c.light(np.exp(-(np.hypot(X - .56, Y - .47) / .17) ** 2), (1, .85, .45), 1.6)
    for x, y, r, s in ((-.30, -.62, .07, 3), (.56, -.26, .08, 4), (-.44, .30, .08, 5)): flames(c, (x, y), r, d + 180, .36, s, k=.5)
    return c.glow(rays(A, 24, .4, 1.1, .018, 8), (1, .6, .15), .9), "archer"
def barrage():
    c = Card((.02, .07, .02), (.16, .40, .08), (-.6, -.6)); O = (-1.0, -1.0); L = [(-38, 1.55, .62), (38, 1.55, .62), (-25, 1.25, .5), (25, 1.25, .5), (-13, 1.15, .5), (12, 1.12, .5), (-27, 1.85, .78), (27, 1.85, .78), (0, 1.45, .62), (-14, 1.80, .78), (14, 1.80, .78), (0, 2.30, 1.0), (-15, 2.30, .95), (15, 2.30, .95)]
    for a, r, s in L: t = math.radians(45 + a); p = (O[0] + math.cos(t) * r, O[1] + math.sin(t) * r); c.glow(poly([O, (p[0] - math.sin(t) * .03, p[1] + math.cos(t) * .03), (p[0] + math.sin(t) * .03, p[1] - math.cos(t) * .03)]), (.75, 1, .35), .22, .1)
    for a, r, s in L: t = math.radians(45 + a); quarrel(c, (O[0] + math.cos(t) * r, O[1] + math.sin(t) * r), 45 + a, s * .86, GREEN, .25)
    return c.light(np.exp(-(np.hypot(X + .95, Y + .95) / .42) ** 2), (1, 1, .6), 2.2).glow(rays(O, 26, .4, 2.2, .012, 7, (0, 90)), (.9, 1, .5), .6), "archer"
def snare():
    c = Card((.01, .07, .04), (.06, .38, .18), (0, .2)); C, q = (0, .22), .58; r = np.hypot(X, (Y - C[1]) / q); a = np.arctan2((Y - C[1]) / q, X); web = (np.exp(-(np.sin(a * 6) * r / .035) ** 2) + sum(np.exp(-((r * (1 + .05 * np.abs(np.sin(a * 6))) - k) / .016) ** 2) for k in (.20, .38, .56))) * (r < .68); c.light(np.exp(-(r / .6) ** 2), GREEN, .7); c.glow(np.clip(web, 0, 1), GREEN, .8, .4); c.glow(ring(C, .92, .02, q), GREEN, .9)
    P = lambda t, k=1.0, up=0.0: (math.cos(t) * .70 * k, C[1] + math.sin(t) * .70 * k * q - up); T = np.linspace(0, math.tau, 80)
    def tooth(t, h): c.paint(soft(.02, .3, blur(poly([P(t - .13), P(t, .90, h), P(t + .13)]), 4)), (.02, .03, .03)); c.paint(poly([P(t - .13), P(t, .90, h), P(t)]), (1.0, 1.05, 1.1)); c.paint(poly([P(t), P(t, .90, h), P(t + .13)]), (.36, .42, .48))
    def jaw(t): J = [P(k) for k in t]; c.paint(stroke(J, .085, .085), (.02, .03, .03)); c.paint(stroke(J, .065, .065), (.34, .39, .46)); c.paint(stroke([(x, y - .025) for x, y in J], .020, .020), (.95, 1.0, 1.05))
    for i in range(7): tooth(math.pi * (1 + (i + .5) / 7), .42)
    jaw(T[40:]); c.paint(ball((0, C[1]), .16) , (.02, .05, .03)); c.glow(ball((0, C[1]), .12), GREEN, 1.0)
    jaw(T[:41])
    for i in range(7): tooth(math.pi * (i + .5) / 7, .40)
    for s in (-1, 1): c.paint(ball((s * .72, C[1]), .125), (.02, .03, .03)); c.paint(ball((s * .72, C[1]), .10), (.62, .68, .76)); c.paint(ball((s * .72, C[1]), .045), (.12, .14, .17))
    return c.glow(rays((0, .2), 18, .6, 1.3, .012, 5, (200, 340)), (.6, 1, .5), .7), "archer"


# ---------- what always works (Skills.PASSIVES) ----------
SKY, ROSE = (.45, .80, 1.0), (1.0, .32, .45)


def heart(at, size):
    x, y = (X - at[0]) / size, -(Y - at[1]) / size; x, y = x * 1.9, y * 1.9 + .1; return blur(((x * x + y * y - 1) ** 3 < x * x * y ** 3).astype(np.float32), 1.5)
def shield(at, size):
    return poly([(at[0] + x * size * .8, at[1] + y * size) for x, y in [(0, -1), (.55, -.84), (1, -.74), (1, 0), (.8, .5), (.45, .82), (0, 1.05), (-.45, .82), (-.8, .5), (-1, 0), (-1, -.74), (-.55, -.84)]])
def up(c, at, size, colour):
    """An arrow pointing up: more of something."""
    return c.glow(poly([(at[0] + x * size, at[1] + y * size) for x, y in [(0, -1), (.8, -.1), (.34, -.1), (.34, .9), (-.34, .9), (-.34, -.1), (-.8, -.1)]]), colour, .8, .5)


def might():
    c = Card((.10, .04, .01), (.62, .26, .05)); blast(c, (0, .05), .40, 51, *GOLD, 30); c.sprite("sword_epic", (-.02, 0), 1.45, 0, (1, .7, .3), .8); return up(c, (.56, .40), .34, GOLD[1])
def basic():
    c = Card((.03, .05, .10), (.20, .32, .50)); c.glow(slash((-.1, .2), 1.0, 230, 380, .30, 1, 0, 4), SKY, .8); c.sprite("bow_epic", (.06, -.04), 1.3, 0, SKY, .4, dim=.8); return c.sprite("sword_epic", (0, 0), 1.5, 90, (1, .9, .6), .6)
def haste():
    c = Card((.01, .07, .07), (.05, .42, .40))
    for i in range(3): c.glow(slash((-.25 + i * .12, .25 - i * .06), .95 - i * .2, 215, 375, .22, .9, -10, i + 2), TEAL, .9 - i * .15)
    return c.sprite("dagger_rare", (.12, -.06), 1.3, 0, TEAL, .7).glow(rays((-.3, .4), 16, .4, 1.4, .012, 8, (270, 360)), TEAL, .6)
def mind():
    c = Card((.02, .03, .13), (.16, .22, .80)); c.glow(ring((0, 0), .74, .035), SKY, .9)
    for i in range(12): a = i * math.tau / 12; c.glow(poly([(math.cos(a + k) * r, math.sin(a + k) * r) for r, k in ((.56, .04), (.66, .04), (.66, -.04), (.56, -.04))]), SKY, .5)
    for a, l, w in ((-90, .52, .045), (25, .36, .055)): t = math.radians(a); c.glow(poly([(-math.sin(t) * w, math.cos(t) * w), (math.cos(t) * l, math.sin(t) * l), (math.sin(t) * w, -math.cos(t) * w)]), (.9, .9, 1), .8)
    return c.glow(ball((0, 0), .09), VIOLET, 1.2)
def tough():
    c = Card((.10, .01, .03), (.62, .08, .14)); m = heart((0, .08), .98); c.glow(rays((0, 0), 26, .7, 1.2, .014, 5), ROSE, .6); c.light(blur(m, 26), ROSE, 1.2); c.paint(m, col((.95, .10, .18)) * np.clip(.95 - .7 * Y - .3 * X, .25, 1.6)[..., None])
    return c.glow(ball((-.36, -.30), .11), (1, .7, .75), .5)
def armour():
    c = Card((.03, .04, .07), (.24, .32, .44)); m = shield((0, 0), .74); g = np.clip(.95 - .5 * Y - .5 * X, .2, 1.6)[..., None]; c.light(blur(m, 26), SKY, 1.0); c.paint(m, col((.72, .78, .88)) * g); c.paint(shield((0, 0), .60), col((.22, .28, .38)) * g * 1.3)
    for y in (-.34, 0, .34): c.paint(shield((0, 0), .60) * np.exp(-((Y - y) / .02) ** 2), (.05, .07, .10))
    for x, y in ((-.28, -.17), (.28, -.17), (-.22, .17), (.22, .17)): c.glow(ball((x, y), .055), (.8, .9, 1), .4)
    return c
def leech():
    c = Card((.02, .08, .03), (.08, .46, .18)); c.glow(slash((0, 0), .88, 20, 200, .24, 1, 0, 5), GREEN, .9); c.glow(slash((0, 0), .88, 200, 380, .24, 1, 0, 6), GREEN, .9); m = heart((0, .04), .60); c.light(blur(m, 20), GREEN, 1.3)
    c.paint(m, col((.25, .90, .38)) * np.clip(1 - .7 * Y, .3, 1.5)[..., None]); return c.glow(poly([(-.06, -.2), (.06, -.2), (.06, .26), (-.06, .26)]) + poly([(-.23, -.03), (.23, -.03), (.23, .09), (-.23, .09)]), (1, 1, .9), .5)
def boss():
    c = Card((.06, .01, .09), (.36, .08, .50)); c.sprite("golem_core", (0, .02), 1.35, 0, VIOLET, .9); c.glow(cracks((0, .02), .62, 4, 8, 1.0), (1, .6, .3), .7); return c.sprite("sword_legendary", (.02, -.05), 1.5, -135, (1, .7, .3), .6)
def opener():
    c = Card((.02, .05, .11), (.12, .34, .66))
    for a in range(0, 360, 45): t = math.radians(a); l = .92 if a % 90 == 0 else .48; c.glow(poly([(math.cos(t) * l, math.sin(t) * l), (-math.sin(t) * .09, math.cos(t) * .09), (math.sin(t) * .09, -math.cos(t) * .09)]), (1, .85, .45), .8)
    return c.glow(ring((0, 0), .58, .02), SKY, .8).glow(ball((0, 0), .13), (1, .95, .8), .9)
def finish():
    c = Card((.08, 0, .02), (.46, .02, .06)); c.glow(slash((.15, .15), 1.05, 170, 320, .34, 1, 0, 9), RED, 1.1); c.sprite("axe_epic", (.02, .0), 1.45, 0, RED, .7)
    for x, y, r in ((.58, .44, .09), (.44, .66, .06), (.72, .68, .05)): c.glow(ball((x, y), r), RED, .7)
    return c
def fury():
    c = Card((.12, .02, .01), (.66, .12, .02)); flames(c, (0, .34), .52, -90, 1.5, 61); m = heart((0, .36), .46); c.paint(m, (.5, .01, .03)); c.glow(cracks((0, .36), .34, 8, 6, 1.0) * m, (1, .6, .1), .9); return c.glow(rays((0, .3), 22, .5, 1.3, .016, 4, (200, 340)), (1, .5, .1), .8)
def feet():
    c = Card((.01, .07, .06), (.08, .44, .32)); c.glow(slash((.2, .55), 1.1, 190, 290, .22, .7, -10, 4), (.5, 1, .8), .7)
    for i, (x, y) in enumerate(((-.40, .36), (.02, -.02), (.44, -.40))):
        u, v = (X - x) * .76 + (Y - y) * .64, (X - x) * .64 - (Y - y) * .76; w = .12 - .03 * np.cos((v + .05) * 9)   # a sole, pointing up to the right
        sole = (np.abs(u - (.13 if i % 2 else -.13)) < w * np.sqrt(np.clip(1 - (v / .30) ** 2, 0, 1))) & (np.abs(v + .09) > .025); c.glow(blur(sole.astype(np.float32), 1.5), (.45, 1, .75), .45 + .2 * i, .5)
    return c.glow(rays((-.9, .8), 18, .3, 1.8, .012, 7, (290, 340)), (.6, 1, .8), .6)
def gold():
    c = Card((.08, .05, .01), (.56, .38, .06)); c.glow(rays((0, .1), 26, .6, 1.3, .014, 6), GOLD[1], .7); return up(c.sprite("gold", (-.08, .08), 1.45, 0, GOLD[1], .9), (.58, -.42), .32, GREEN)


PASSIVES = [might, basic, haste, mind, tough, armour, leech, boss, opener, finish, fury, feet, gold]
STEEL = (.74, .76, .84)


def noise():
    """R: soft noise, G: the edges between cells (cracks), B: coarse noise. It tiles."""
    size = 256; r = np.random.default_rng(3); g = 7; cells = [((i + r.uniform(.1, .9)) / g, (j + r.uniform(.1, .9)) / g) for i in range(g) for j in range(g)]; y, x = np.mgrid[0:size, 0:size] / size; D = []
    for cx, cy in cells: dx, dy = np.abs(x - cx), np.abs(y - cy); D.append(np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)))
    D = np.sort(np.array(D), 0); edge = 1 - soft(.0, .035, D[1] - D[0]); Image.fromarray((np.dstack([fbm(6, 5, 1, size), edge, fbm(3, 3, 2, size)]) * 255).astype(np.uint8)).save(f"{ROOT}/vfx/noise.png")


SKILLS = [heavy, sweep, charge, finisher, fireball, burst, meteor, knives, shadow, assassinate, whirlwind, leap, quake, volley, evade, rain,
          flurry, thrust, swordstorm, cleave, warcry,
          flamewave, waterorb, geyser, tidal, bolt_, chain, thunder, ward,
          venom, knifestorm, cross, frenzy, smoke,
          axethrow, bloodstorm, smash, tremor, roar,
          pin, rapid, firebolt, barrage, snare]
if __name__ == "__main__":
    for make in SKILLS:
        name = make.__name__.strip("_")   # `bolt` is already a tool
        if len(sys.argv) < 2 or name in sys.argv[1:]: card, job = make(); card.save(name, RIMS[job])
    for make in PASSIVES:
        if len(sys.argv) < 2 or make.__name__ in sys.argv[1:]: make().save(make.__name__, STEEL)
    if len(sys.argv) < 2 or "noise" in sys.argv[1:]: noise()
