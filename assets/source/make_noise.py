"""Soft blotches for the town's surfaces -> assets/materials/blotches.png
  python3 assets/source/make_noise.py   (needs numpy and pillow)

Tiles every 64 units. Red: one layer; green: three layers, each twice as fine. Reading them from an image
is much cheaper than working them out for every pixel of the screen (shaders/masonry.gdshaderinc).
"""
import os
import numpy as np
from PIL import Image

SIZE, UNITS = 512, 64
rng = np.random.default_rng(7)


def layer(cells):
    grid = rng.random((cells, cells))
    at = np.arange(SIZE) * cells / SIZE
    i = at.astype(int); f = at - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
    fx, fy = f[None, :], f[:, None]
    top = grid[np.ix_(i, i)] * (1 - fx) + grid[np.ix_(i, j)] * fx
    low = grid[np.ix_(j, i)] * (1 - fx) + grid[np.ix_(j, j)] * fx
    return top * (1 - fy) + low * fy


one = layer(UNITS)
three = one * 0.5 + layer(UNITS * 2) * 0.3 + layer(UNITS * 4) * 0.2
image = np.stack([one, three, np.zeros_like(one)], -1)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "materials", "blotches.png")
Image.fromarray((image * 255).round().astype("uint8")).save(out)
