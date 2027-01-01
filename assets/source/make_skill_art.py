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


# ---------- the sixteen ----------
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


def noise():
    """R: soft noise, G: the edges between cells (cracks), B: coarse noise. It tiles."""
    size = 256; r = np.random.default_rng(3); g = 7; cells = [((i + r.uniform(.1, .9)) / g, (j + r.uniform(.1, .9)) / g) for i in range(g) for j in range(g)]; y, x = np.mgrid[0:size, 0:size] / size; D = []
    for cx, cy in cells: dx, dy = np.abs(x - cx), np.abs(y - cy); D.append(np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)))
    D = np.sort(np.array(D), 0); edge = 1 - soft(.0, .035, D[1] - D[0]); Image.fromarray((np.dstack([fbm(6, 5, 1, size), edge, fbm(3, 3, 2, size)]) * 255).astype(np.uint8)).save(f"{ROOT}/vfx/noise.png")


SKILLS = [heavy, sweep, charge, finisher, fireball, burst, meteor, knives, shadow, assassinate, whirlwind, leap, quake, volley, evade, rain]
if __name__ == "__main__":
    for make in SKILLS:
        if len(sys.argv) < 2 or make.__name__ in sys.argv[1:]: card, job = make(); card.save(make.__name__, RIMS[job])
    if len(sys.argv) < 2 or "noise" in sys.argv[1:]: noise()
