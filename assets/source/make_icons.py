"""Draws the flat icons of the UI as SVG: assets/icons/ui (white, coloured by
the theme) and assets/icons/skills (drawn for a coloured card).

Run from the project folder: python3 assets/source/make_icons.py
"""
import math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "icons"))
INK = "#1b2036"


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


def shape(d, fill, width=2.4):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def stroke(d, colour, width, faint=1.0):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" opacity="{faint}"/>'


def blade(tip=4, wide=4.5, colour="#e9eef7", hilt="#e8b64c"):
    """A sword pointing up, its middle at 32,32."""
    return (shape(f"M{32 - wide} {tip + 7}L32 {tip}L{32 + wide} {tip + 7}V42H{32 - wide}Z", colour) + stroke(f"M32 {tip + 8}V40", "#9fb0cc", 1.8)
            + shape("M21 42H43V46.500H21Z", hilt) + shape("M29.500 46.500H34.500V56H29.500Z", "#7a4a2b") + shape("M28 56H36V60H28Z", hilt))


def knife(colour="#e9eef7"):
    return shape("M28 26L32 8L36 26V38H28Z", colour) + stroke("M32 14V36", "#9fb0cc", 1.6) + shape("M25 38H39V42H25Z", "#c9ced9") + shape("M29.500 42H34.500V54H29.500Z", "#54331f")


def arrow(feather="#6fd17a"):
    return (stroke("M32 14V54", INK, 6) + stroke("M32 14V54", "#c98f52", 3) + shape("M32 3L39 17L32 14L25 17Z", "#e9eef7")
            + shape("M32 44L25 50V60L32 54L39 60V50Z", feather))


def star(x, y, big, small, points, fill, spin=0.0):
    at = []
    for i in range(points * 2):
        r, a = (big if i % 2 == 0 else small), math.pi * i / points - math.pi / 2 + spin
        at.append(f"{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f}")
    return shape("M" + "L".join(at) + "Z", fill)


FLAME = "M32 5C34 16 48 20 50 36A18 18 0 0 1 14 38C13 29 19 25 20 17C25 19 27 23 27 27C31 21 33 14 32 5Z"
SKILLS = {
    "heavy": star(38, 42, 22, 10, 8, "#ffd65a", .2) + stroke("M8 34A26 26 0 0 1 28 8", "#fff", 5, .8) + turn(128, shape("M26 6C27 1 37 1 38 6L36 34H28Z", "#b98a5a") + shape("M29 34H35V58H29Z", "#7a5030") + stroke("M30 12L33 15M31 22L34 24", "#7a5030", 2.4), size=.95),
    "sweep": stroke("M10 40A24 24 0 0 1 50 14", "#fff", 7, .9) + stroke("M54 24A24 24 0 0 1 20 53", "#bfe4ff", 5, .75) + turn(52, blade(), size=.8),
    "charge": stroke("M4 22H14M2 32H14M4 42H14", "#fff", 4, .9) + shape("M20 12L39 6L58 12V30C58 44 50 52 39 58C28 52 20 44 20 30Z", "#e8b64c") + shape("M26 17L39 13L52 17V30C52 39 47 45 39 50C31 45 26 39 26 30Z", "#5f8fe0") + star(39, 29, 9, 4, 4, "#fff"),
    "finisher": star(32, 40, 25, 12, 9, "#ffb03a") + star(32, 40, 15, 8, 9, "#fff0b0", .3) + turn(180, blade(), move=(0, -3), size=.86),
    "fireball": turn(42, shape(FLAME, "#ff7a2c") + turn(0, shape(FLAME, "#ffd65a", 0), move=(0, 8), size=.58)),
    "burst": f'<circle cx="32" cy="32" r="23" fill="none" stroke="#fff" stroke-width="3" opacity=".7"/>' + star(32, 32, 29, 9, 4, "#c9a2ff") + star(32, 32, 17, 6, 4, "#fff", math.pi / 4) + "".join(turn(a, shape("M32 2L35 7L32 12L29 7Z", "#ffe59a"), size=1.0) for a in (45, 135, 225, 315)),
    "meteor": stroke("M58 4L32 30M60 18L40 36M46 4L28 24", "#ffb03a", 7, .95) + stroke("M58 4L34 28", "#fff0b0", 3) + shape("M12 34L22 26L34 28L41 38L38 50L27 57L14 54L7 44Z", "#8a5a44") + stroke("M16 40L24 36M22 48L31 46M30 36L33 41", "#ffd65a", 3),
    "knives": turn(-38, knife(), y=58, move=(-3, 0), size=.92) + turn(38, knife(), y=58, move=(3, 0), size=.92) + turn(0, knife("#fff"), move=(0, 1)),
    "shadow": turn(60, knife("#6b5aa8"), move=(-14, 6), size=.9).replace("<g ", '<g opacity=".45" ', 1) + turn(60, knife("#a493e0"), move=(-6, 3), size=.95).replace("<g ", '<g opacity=".7" ', 1) + turn(60, knife("#fff"), move=(4, -2)) + stroke("M4 16H22M2 26H14", "#fff", 3, .8),
    "assassinate": f'<circle cx="32" cy="32" r="21" fill="none" stroke="{INK}" stroke-width="8"/><circle cx="32" cy="32" r="21" fill="none" stroke="#ff5d5d" stroke-width="4.500"/>' + stroke("M32 3V13M32 51V61M3 32H13M51 32H61", "#ff5d5d", 4.5) + turn(45, knife("#fff"), size=.85),
    "whirlwind": "".join(shape(f"M{32 - w + s} {y}C{32 - w + s} {y - 5} {32 + w + s} {y - 5} {32 + w + s} {y}C{32 + w + s} {y + 6} {32 - w + s} {y + 6} {32 - w + s} {y}Z", c, 2) for w, y, s, c in ((5, 56, 4, "#c7d6e8"), (9, 47, 0, "#d5e1ef"), (14, 37, -3, "#e2ebf5"), (20, 26, 1, "#eef4fa"), (26, 13, 0, "#ffffff"))) + stroke("M14 14H50M18 27H44M22 38H38", "#8fa8c8", 2.4),
    "leap": stroke("M6 50C10 20 26 8 40 12", "#fff", 4, .85) + shape("M30 12H46V32L58 40V48H28Z", "#a5673a") + shape("M28 48H58V53H28Z", "#4a2d1c") + shape("M28 10H48V17H28Z", "#e8d3b0") + stroke("M22 58L14 62M36 59V63M52 58L60 62", "#ffd65a", 4),
    "quake": shape("M3 44L17 40L25 47L35 38L45 46L61 41V60H3Z", "#8a5a34") + stroke("M34 40L28 48L36 52L31 60", "#ffb03a", 4.5) + shape("M10 28L19 22L25 30L18 37L10 35Z", "#b98a5a") + shape("M38 24L47 14L56 22L52 33L42 34Z", "#c99a66") + shape("M26 12L32 7L37 13L31 19Z", "#b98a5a"),
    "volley": turn(-30, arrow(), y=60, move=(-2, 0), size=.92) + turn(30, arrow(), y=60, move=(2, 0), size=.92) + turn(0, arrow("#fff"), size=.96),
    "evade": stroke("M6 44C16 52 30 50 36 42M4 34C12 40 22 39 27 33M14 56C24 61 38 59 44 51", "#fff", 4, .85) + turn(50, arrow(), move=(5, -6), size=.88),
    "rain": "".join(turn(180, arrow(c), move=(x, y), size=.62) for x, y, c in ((-17, 9, "#6fd17a"), (0, 16, "#ffffff"), (17, 8, "#6fd17a"))) + shape("M14 28A9 9 0 0 1 15 11A13 13 0 0 1 39 7A11 11 0 0 1 52 28Z", "#dfe8f5"),
}

for folder, icons, size in (("ui", UI, 96), ("skills", SKILLS, 192)):
    os.makedirs(f"{ROOT}/{folder}", exist_ok=True)
    for name, body in icons.items():
        with open(f"{ROOT}/{folder}/{name}.svg", "w") as file:
            file.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 64 64">{body}</svg>\n')
