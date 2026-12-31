"""The homes of Ravenfall -> assets/buildings/home_*.glb, all on the same 6 x 5 m plot.
  Blender --background --factory-startup --python assets/source/make_homes.py

The game colours walls and roofs (scripts/world/cottage.gd). Pieces: town_kit.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from town_kit import *

BLUE, GREEN, RED = (0.36, 0.50, 0.62), (0.36, 0.52, 0.38), (0.66, 0.34, 0.28)


def home_a():
    """One storey under a big roof with two dormers."""
    b = Building()
    footing(b, 6.0, 4.6)
    storey(b, 5.9, 4.5, 0.4, 2.5, (4, 3))
    gable_roof(b, (0, 0, 2.9), 5.9, 4.5, 2.9, over=0.5, sag=0.18)
    for x, seed in ((-1.35, 1), (1.35, 2)):
        dormer(b, (x, -1.75, 3.5), w=1.25, flowers=seed)
    chimney(b, (2.1, 0.75, 4.1), 2.0)
    door(b, (0, -2.25, 0.4), color=GREEN)
    b.box("roof", (0, -2.78, 2.86), (1.9, 1.2, 0.12), 0.03, tilt=(0.38, 0))
    for s in (-1, 1):
        b.beam((s * 0.78, -2.28, 2.05), (s * 0.78, -3.15, 2.6), 0.13)
        window(b, (s * 1.95, -2.25, 1.75), shutters=GREEN, flowers=3 + s)
        window(b, (s * 2.95, 0.4, 1.75), RIGHT * s, shutters=GREEN)
        window(b, (s * 2.95, 0, 4.1), RIGHT * s, 0.6, 0.7)
    ivy(b, (2.62, -2.25, 0.3), FRONT, 0.8, 2.3, 4, True)
    b.export("home_a")


def home_b():
    """Two storeys, the upper one jutting out, narrow and tall."""
    b = Building()
    footing(b, 5.2, 4.5, seed=2)
    b.box("stone", (0, 0, 1.55), (5.1, 4.4, 2.4), 0.03)
    for x in (-2.4, -0.8, 0.8, 2.4):    # brackets under the jetty
        b.beam((x, -2.2, 2.15), (x, -2.62, 2.72), 0.17)
    storey(b, 5.7, 5.1, 2.75, 2.35, (4, 3))
    gable_roof(b, (0, 0, 5.1), 5.1, 5.7, 3.1, RIGHT, 0.45, 0.14)
    window(b, (0, -2.55, 6.15), w=0.85, h=1.0, arch=True, flowers=2)
    chimney(b, (-1.75, 1.2, 5.6), 2.5, seed=5)
    door(b, (-1.1, -2.2, 0.4), color=BLUE, frame="stone2")
    window(b, (1.1, -2.2, 1.65), w=1.3, h=1.05, shutters=BLUE, flowers=1, panes=(3, 2))
    for x in (-1.43, 1.43):
        window(b, (x, -2.55, 4.0), w=0.95, shutters=BLUE, flowers=int(x * 2) + 6)
    for s in (-1, 1):
        window(b, (s * 2.55, 0, 1.75), RIGHT * s, 0.75, 0.85)
        window(b, (s * 2.85, 0, 4.0), RIGHT * s, shutters=BLUE)
    b.export("home_b")


def home_c():
    """A long room with a gabled front wing and a porch."""
    b = Building()
    footing(b, 6.0, 4.0, seed=4)
    with b.at((0, 0.35, 0)):
        storey(b, 5.9, 3.8, 0.4, 2.4, (4, 2))
        gable_roof(b, (0, 0, 2.8), 5.9, 3.8, 2.5, over=0.5, sag=0.14)
        window(b, (2.95, 0, 1.7), RIGHT, shutters=RED)
        window(b, (-2.95, 0, 1.7), LEFT, shutters=RED)
        window(b, (2.95, 0, 3.75), RIGHT, 0.6, 0.7)
    with b.at((-1.45, -1.35, 0)):
        footing(b, 2.8, 2.2, seed=6)
        storey(b, 2.7, 2.2, 0.4, 2.9, (1, 1), braces=False)
        gable_roof(b, (0, 0.3, 3.3), 2.8, 2.7, 2.0, RIGHT, 0.4, 0.06, gables=(True, False))
        window(b, (0, -1.1, 1.85), w=1.25, h=1.15, shutters=RED, flowers=3, panes=(3, 2))
        window(b, (0, -1.12, 3.95), w=0.6, h=0.6, arch=True)
    # The porch beside the wing, with the door behind it.
    door(b, (1.0, -1.55, 0.4), color=RED)
    b.box("planks", (1.55, -2.05, 0.3), (2.9, 1.0, 0.2), 0.03)
    b.box("roof", (1.6, -2.15, 2.72), (3.1, 1.5, 0.13), 0.03, tilt=(0.32, 0))
    for x in (0.35, 2.9):
        b.box("timber", (x, -2.5, 1.35), (0.18, 0.18, 2.2), 0.04)
    railing(b, (1.75, -2.5, 0.4), (2.9, -2.5, 0.4), 0.7)
    window(b, (2.3, -1.55, 1.7), w=0.8, shutters=None, flowers=7)
    chimney(b, (1.7, 1.1, 3.6), 2.1, seed=8)
    ivy(b, (-2.8, -1.7, 0.2), LEFT, 1.0, 2.6, 11)
    b.export("home_c")


if __name__ == "__main__":
    home_a(); home_b(); home_c()
