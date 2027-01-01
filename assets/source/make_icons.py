"""Draws the flat icons of the UI as SVG: assets/icons/ui (white, coloured by
the theme).

Run from the project folder: python3 assets/source/make_icons.py
"""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "icons"))


def line(d, width=5):
    return f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def solid(d):
    return f'<path d="{d}" fill="#fff" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>'


def ring(x, y, r, width=5):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#fff" stroke-width="{width}"/>'


def dot(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>'


def turn(angle, body, x=32, y=32, move=(0, 0), size=1.0):
    return f'<g transform="translate({x + move[0]} {y + move[1]}) rotate({angle}) scale({size}) translate({-x} {-y})">{body}</g>'


UI = {
    "skills": line("M32 18C26 12 16 11 7 13V50C16 48 26 49 32 55C38 49 48 48 57 50V13C48 11 38 12 32 18V54") + line("M15 23C19 23 22 24 25 26M15 33C19 33 22 34 25 36M49 23C45 23 42 24 39 26M49 33C45 33 42 34 39 36", 4),
    "wide": line("M24 32H8M15 23L6 32L15 41M40 32H56M49 23L58 32L49 41M32 14V50", 7),
    "quick": ring(32, 34, 21, 7) + line("M32 21V34L41 40M25 6H39", 7),
    "far": line("M10 14L28 32L10 50M32 14L50 32L32 50", 8),
    "guard": solid("M32 6L54 14V31C54 45 44 54 32 59C20 54 10 45 10 31V14Z"),
    "linger": line("M16 8H48M16 56H48M20 8C20 24 32 26 32 32C32 38 20 40 20 56M44 8C44 24 32 26 32 32C32 38 44 40 44 56", 6) + solid("M26 52L32 42L38 52Z"),
    "pierce": line("M8 42L32 18M30 50L56 24M18 14L36 14L36 32M42 20H60V38", 7),
    "status": line("M10 54H54") + line("M17 52V36", 8) + line("M32 52V14", 8) + line("M47 52V26", 8),
    "bag": line("M22 20V16A10 10 0 0 1 42 16V20") + line("M16 20H48A4 4 0 0 1 52 24V50A6 6 0 0 1 46 56H18A6 6 0 0 1 12 50V24A4 4 0 0 1 16 20Z") + line("M22 56V40H42V56") + line("M22 31H42", 4),
    "rest": line("M8 16V52") + line("M8 44H56V52") + line("M56 44V36A8 8 0 0 0 48 28H28V44") + dot(18, 33, 6),
    "potion": line("M24 9H40") + line("M27 10V24L15 44A8 8 0 0 0 22 56H42A8 8 0 0 0 49 44L37 24V10") + solid("M21 42H43L47 48A5 5 0 0 1 42 54H22A5 5 0 0 1 17 48Z"),
    "smith": turn(45, solid("M16 12H44L52 22V26H16Z") + line("M32 28V58", 7)),
    "party": dot(23, 21, 9) + solid("M7 52A16 16 0 0 1 39 52Z") + dot(44, 24, 7) + solid("M44 52H57A13 13 0 0 0 42 36A20 20 0 0 1 44 52Z"),
    "grid": line("M12 12H52V52H12Z") + line("M25.500 12V52M38.500 12V52M12 25.500H52M12 38.500H52", 4),
    "coords": line("M32 57C20 42 14 34 14 25A18 18 0 0 1 50 25C50 34 44 42 32 57Z") + dot(32, 25, 6),
    "minimap": line("M9 16L24 10L40 16L55 10V48L40 54L24 48L9 54Z") + line("M24 10V48M40 16V54", 4),
    "compass": ring(32, 32, 23) + solid("M43 21L36 36L21 43L28 28Z"),
    "sound": solid("M10 25H20L33 13V51L20 39H10Z") + line("M41 24A11 11 0 0 1 41 40") + line("M47 15A23 23 0 0 1 47 49"),
    "menu": line("M12 18H52M12 32H52M12 46H52", 7),
    "settings": ring(32, 32, 13, 7) + "".join(turn(a, line("M32 6V13", 9)) for a in range(0, 360, 45)),
    "quest": line("M18 10H46A6 6 0 0 1 52 16V20H42") + line("M42 16V48A6 6 0 0 1 36 54H14A6 6 0 0 1 9 47H31") + line("M18 10A6 6 0 0 0 14 16V46") + line("M22 24H34M22 34H34", 4),
    "moon": solid("M40 8A25 25 0 1 0 56 42A21 21 0 0 1 40 8Z"),
    "crown": solid("M9 20L21 32L32 13L43 32L55 20L50 46H14Z") + line("M15 53H49"),
    "heart": solid("M32 55C14 42 8 33 8 23A12 12 0 0 1 32 18A12 12 0 0 1 56 23C56 33 50 42 32 55Z"),
    "speed": line("M8 22H36A8 8 0 1 0 28 14") + line("M8 34H50A8 8 0 1 1 42 43") + line("M8 46H26A6 6 0 1 1 20 53"),
    "star": solid("M32 7L39.500 23.500L57 25.500L44 37.500L47.500 55L32 46L16.500 55L20 37.500L7 25.500L24.500 23.500Z"),
    "sword": turn(45, solid("M28 6L32 1L36 6V40H28Z") + line("M20 43H44", 6) + line("M32 46V58", 6)),
    "staff": turn(30, line("M32 26V62", 6) + solid("M32 3L40 13L32 23L24 13Z") + line("M21 8A14 14 0 0 0 32 27A14 14 0 0 0 43 8", 4)),
    "dagger": turn(45, solid("M26 18L32 4L38 18V36H26Z") + line("M20 39H44", 6) + line("M32 42V56", 7)),
    "axe": turn(28, line("M32 6V60", 6) + solid("M34 10C44 10 50 5 54 3C60 16 58 28 52 37C48 32 42 30 34 30Z"), size=.92),
    "bow": turn(45, line("M20 32C20 14 32 6 32 2M20 32C20 50 32 58 32 62") + line("M32 2V62", 2.5) + line("M8 32H56", 4) + solid("M50 25L60 32L50 39Z")),
}

os.makedirs(f"{ROOT}/ui", exist_ok=True)
for name, body in UI.items():
    with open(f"{ROOT}/ui/{name}.svg", "w") as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 64 64">{body}</svg>\n')
