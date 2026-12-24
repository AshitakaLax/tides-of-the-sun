"""Champ's and Sophie's dialogue busts: 64x64, facing three-quarter left, one file per mood.

The dogs share eyes, brows and the way a head is put together. Skull, muzzle, ears and gear are their own:
Champ is lean and brindle with a white blaze and teal cloth, Sophie broad and solid red-brown with red cloth.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

import palette
import pixel
from portrait import Easel, Part

R = palette.RAMPS
DARK = "#2a1820"
MOUTH = {"M": "#5a1c2c", "R": "#a83a4a", "q": "#ea7f7c", "Q": "#ffaea0", "t": "#fff6ea"}
METAL = {"1": R["brass"][0], "2": R["brass"][1], "3": R["brass"][2], "4": R["brass"][3], "5": R["brass"][4]}


@dataclass
class Dog:
    """Shapes in the head's own pixels, upright and with folded ears."""

    fur: str
    cloth: str
    glow: str
    skull: list[tuple]
    muzzle: list[tuple]
    eyes: tuple[tuple[float, float], tuple[float, float]]  # top left of the far and the near eye
    nose: tuple[float, float]
    lip: tuple[float, float]  # under the nose, where the lips part
    corner: tuple[float, float]  # of the mouth, on the near side
    ear_shift: tuple[float, float]  # far and near ear, sideways
    ink: dict[str, str] = field(default_factory=dict)


@dataclass
class Mood:
    eyes: str = "open"
    brows: str = "calm"
    mouth: str = "closed"
    ears: str = "fold"
    bow: float = 0  # the head in degrees, down toward the left when positive
    dx: float = 0
    dy: float = 0
    chest: float = 0  # the body, up


def inks(fur: str, glow: str) -> dict[str, str]:
    a = R[fur]
    return MOUTH | METAL | {
        "N": DARK, "n": "#4a3a46", "H": "#8d8096", "h": "#c9bfd0", "X": "#1d1019",
        "L": DARK, "W": "#ffffff", "w": "#efe6e0", "p": "#2f1b2e", "j": "#9a4a1c", "k": "#e0862c", "K": "#ffc764",
        "F": a[2], "f": a[1], "G": a[3], "B": a[0], "s": R["white"][1], "S": R["white"][0], "V": R["white"][2],
        "x": R[glow][1], "y": R[glow][2], "Y": R[glow][3], "Z": R[glow][4], "o": R["amber"][2],
    }


CHAMP = Dog("brindle", "teal", "cyan",
            [(17, 6.8), (25, 6), (33, 6.8), (38.6, 11), (41.2, 17), (42.4, 24), (41, 31.5), (37, 37.5), (31, 41), (23, 43), (15, 42), (10.6, 37), (8, 30), (7.2, 22), (8, 15.5), (11.4, 10)],
            [(16, 24), (19.5, 22), (23.5, 24.5), (27, 29.5), (30, 34), (29.6, 38.6), (25, 42), (17, 42.6), (9.6, 41), (5.6, 36.6), (6.4, 30.4), (10.6, 26.4)],
            ((9, 16.6), (24, 16.6)), (9, 26), (13.6, 35), (31, 34.6), (0, 0))
SOPHIE = Dog("redbrown", "red", "amber",
             [(17, 7), (26, 5.8), (36, 6.6), (42.6, 11), (45.6, 18), (46.4, 26), (45, 34), (40, 40.4), (32, 43.6), (23, 44.4), (14.6, 42.4), (9.6, 36), (7.6, 28), (7.6, 19), (9.6, 12)],
             [(15.6, 23), (21, 20.6), (26.6, 23), (31.6, 28.4), (34.6, 33), (33.6, 39), (27.6, 43), (17, 43.6), (8.6, 41), (4.4, 35.6), (5.8, 29)],
             ((9.6, 15.6), (27, 15.6)), (10.6, 24), (15.6, 33.4), (36.6, 32), (-0.4, 4))

EYES = {
    "open": ("""
..LLLL.
.LLLLLL
LjppjLL
LWWppjL
LWWppkL
LjppkkL
.LkKkL.
..LLL..
""", """
..LLLLL..
.LLLLLLL.
LLjppjjLL
LWWppjjkL
LWWpppjkL
.jppppkkL
.LkkKKkL.
..LLLLL..
"""),
    "wide": ("""
..LLLL.
.LLLLLL
LwppjLL
LWWppjL
LWWppkL
LppppkL
LjppkkL
.LkKkL.
..LLL..
""", """
..LLLLL..
.LLLLLLL.
LLjpppjLL
LWWpppjkL
LWWpppjkL
LpppppkkL
LjpppkWkL
.LkkKKkL.
..LLLLL..
"""),
    "happy": ("""
..LLL..
.LLLLL.
LL...LL
L.....L
.......
""", """
...LLL...
.LLLLLLL.
LLL...LLL
L.......L
.........
"""),
    "sad": ("""
....LL.
..LLLLL
.LppjjL
LWWppjL
LWWppkL
LpppkwL
.LkkwL.
..LLL..
""", """
.LLL.....
LLLLLLL..
LjppjjLL.
LWWppjjLL
LWWpppjkL
LppppkkwL
.LjkkwwL.
..LLLLL..
"""),
    "half": ("""
.......
..fff..
.LLLLL.
LLLLLLL
LWWpjkL
LWWpkkL
.LkKkL.
..LLL..
""", """
.........
..fffff..
.LLLLLLL.
LLLLLLLLL
LWWppjkkL
LWWppkkkL
.LjkKKkL.
..LLLLL..
"""),
    "stern": ("""
.......
LL.....
LLLLL..
LWpjLLL
LWppjLL
.jppkL.
..LLL..
""", """
.........
......LLL
..LLLLLLL
LLLLppjLL
.LWWppkL.
.LjppkkL.
..LLLLL..
"""),
    "side": ("""
..LLLL.
.LLLLLL
LLLLLLL
LwwWWpL
LwwWWpL
LwwjppL
.LwkkL.
..LLL..
""", """
..LLLLL..
.LLLLLLL.
LLLLLLLLL
LwwwWWppL
LwwwWWppL
LwwwjpppL
.LwwkkkL.
..LLLLL..
"""),
    "shut": ("""
L.....L
LL...LL
.LLLLL.
..LLL..
.......
.......
""", """
L.......L
LL.....LL
LLLLLLLLL
..LLLLL..
.........
.........
"""),
}
BROWS = {
    "": ("", "", 0),
    "calm": ("""
.GGG.
ffff.
""", """
..GGGG.
.ffffff
""", 3),
    "high": ("""
.GGG
ffff
""", """
.GGGG..
ffffff.
""", 5),
    "sad": ("""
...BB
.BBBG
BBGG.
""", """
BBB.....
GGBBBB..
..GGGBBB
""", 4),
    "low": ("""
BB....
.BBBB.
...BBB
""", """
.....BBB
..BBBBB.
BBBB....
""", 3),
    "one": ("""
.....
fffff
""", """
..BBBB.
BBBGGBB
BGG....
""", 5),
}
NOSE = """
..NNNNNN..
.NnHhHnnN.
NnHHHnnnnN
NnnnnnnnnN
NXXnnnnXXN
.NXnnnnXN.
..NNNNNN..
"""
MEDAL = """
...111...
.1134411.
.4xyyyx2.
14yYZYy21
13yZZZy21
13yYZYy21
.2xyyyx2.
.1122211.
...111...
"""
SUN = """
.....1.....
..1.141.1..
.14144414..
..1455541..
.145ooo521.
1444oZo4221
.135ooo321.
..1333321..
.13122213..
..1.121.1..
.....1.....
"""


def ears(e: Easel, d: Dog, kind: str) -> list[np.ndarray]:
    """Each ear is an inside and a folded flap; laid back or hanging, only the outside shows."""
    far, near = d.ear_shift
    ramp = R[d.fur]
    deep, pink = palette.mix(ramp[0], R["coral_pink"][0], 0.4), palette.mix(ramp[1], R["coral_pink"][1], 0.45)
    out = []

    def inside(side: float, outer: int, *points: tuple) -> None:
        p = e.part(d.fur, *[(x + side, *rest) for x, *rest in points])
        p.fill(p.mask, pink).rim(deep, 0, -6).rim(deep, -3 * outer, 0).rim(1, outer, 0)
        out.append(p.layer())

    def flap(side: float, shaded: bool, *points: tuple) -> None:
        p = e.part(d.fur, *[(x + side, *rest) for x, *rest in points])
        if shaded:
            p.fill(p.mask, 2).rim(1, 1, 0).rim(1, 0, 1).rim(1, 0, 2)
        else:
            p.rim(1, 0, 1).rim(1, 1, 0)
        p.rim(3, 0, -1)
        out.append(p.layer())

    far_kind, near_kind = kind.split() if " " in kind else (kind, kind)
    if far_kind == "fold":
        inside(far, -1, (18, 8), (15, 4.5), (9, 6), (6.5, 11), (7.5, 18), (12, 15))
        flap(far, True, (18.5, 8, 0), (15.5, 3.2), (11, 2.6), (5.6, 6), (2, 14, 0), (7, 12), (10.5, 9.6), (13.5, 9.4))
    elif far_kind == "up":
        inside(far, -1, (18.5, 8, 0), (17, 1), (12.4, -3.4), (8.6, 1), (6.8, 9), (7.6, 18, 0))
        flap(far, True, (17, 2.4), (14.6, -3.4), (10, -4), (5.4, 1.4, 0), (10.4, 1.4))
    elif far_kind == "back":
        flap(far, True, (17, 8.4, 0), (11, 7.4), (4.6, 11), (0.6, 18.6, 0), (6, 19), (9, 17.6, 0))
    else:
        flap(far, True, (16, 8.4, 0), (9.4, 7.8), (4.6, 13), (3.4, 20.6), (5.6, 25, 0), (9.6, 19), (11, 13, 0))
    if near_kind == "fold":
        inside(near, 1, (31, 8), (35, 4.4), (43, 6), (45.6, 11), (42, 18), (36, 14))
        flap(near, False, (31, 8, 0), (35.4, 2.8), (41, 2.4), (47.6, 5.6), (50.6, 14.6, 0), (45, 12), (40.4, 9.4), (36, 9.6))
    elif near_kind == "up":
        inside(near, 1, (31, 8, 0), (33.4, 1), (39, -3.6), (43.6, 1), (45.4, 9), (41.6, 18, 0))
        flap(near, False, (34, 2.4), (37, -3.4), (42, -4.2), (48.6, 1.6, 0), (42.6, 1.8))
    elif near_kind == "back":
        flap(near, False, (32, 8.4, 0), (39.6, 7.4), (47, 11), (54, 19.4, 0), (46, 19.4), (40.6, 18, 0))
    else:
        flap(near, False, (32, 8, 0), (40, 7.4), (46.6, 12.6), (49.4, 21), (47.4, 27.4, 0), (42, 21.6), (39, 15, 0))
    return out


STRIPES = [
    ((26, 7), (25.4, 10), (22.6, 13.4)), ((31, 7.4), (30, 10.6), (26.6, 14)), ((36, 9.4), (34.6, 12), (31, 14.6)), ((16.4, 8), (15.6, 11), (16.6, 14)),
    ((11.6, 11), (12, 13), (14.6, 15.4)), ((40.4, 16), (37, 17.6), (34, 18)), ((42, 21), (38.4, 22.6), (35, 22)), ((42, 26), (37.6, 27.4), (33, 25.4), (31, 26.6)),
    ((41, 31), (36.4, 31.6), (32, 29.6)), ((38, 36), (34.6, 35.6), (32.4, 33.6)), ((8, 24), (10.4, 26), (12, 25.4)), ((8.4, 19), (9.4, 21)),
]


def breadth(d: Dog) -> tuple[int, int]:
    """How much broader than Champ the dog is at the far and the near side of its neck."""
    return (0, 0) if d is CHAMP else (-3, 3)


def chest(e: Easel, d: Dog) -> list[np.ndarray]:
    """The neck, the white on the chest and a strap of the harness, for a picture that ends there."""
    champ = d is CHAMP
    a, b = breadth(d)
    neck = e.part(d.fur, (12, 34), (9 + a, 46), (5 + a, 56), (4 + a, 74, 0), (56 + b, 74, 0), (55 + b, 54), (48 + b, 42), (41, 24))
    neck.strand(1, 12, (54 + b, 44), (52 + b, 58), (48, 74))
    if champ:
        for path in (((55, 50), (50, 52), (46, 58)), ((56, 56), (52, 58), (48, 64)), ((7, 52), (10, 56), (15, 58)), ((5, 58), (9, 62), (14, 64)), ((49, 42), (46, 45), (44, 50))):
            neck.strand(0, 2, *path)
    else:
        neck.strand(3, 3, (3, 60), (5, 53), (9, 47))
    strap = Part(e, "leather", e.strand(5.4, (52 + b, 42), (47 + b, 54), (34, 68), (30, 80)))
    strap.rim(3, -1, 0).rim(1, 1, 0)
    patch = e.part("white", (11.6, 59.4, 0), (16, 60), (21, 65), (22, 73), (17, 73, 0), (13.4, 66))
    return [neck.layer(), patch.layer(False), strap.layer()]


def knot_ends(e: Easel, d: Dog) -> list[np.ndarray]:
    """The two ends of the bandana, which fly out behind the neck."""
    _, b = breadth(d)
    ends = []
    for path in (((45, 33, 0), (48, 27), (52, 23.6), (57.4, 22.4, 0), (55.6, 28), (49, 34)), ((46, 32.6, 0), (52, 31), (59.4, 35.6, 0), (54, 38.6), (48, 37.4))):
        ends.append(e.part(d.cloth, *[(x + b * 0.6, *rest) for x, *rest in path]).rim(1, 0, 1).rim(1, 0, 2).rim(3, 0, -1).layer())
    return ends


def bandana(e: Easel, d: Dog) -> list[np.ndarray]:
    """The bandana with its knot, and the collar over it."""
    champ = d is CHAMP
    a, b = breadth(d)
    scarf = e.part(d.cloth, (12.6 + a, 42), (20, 46), (29, 46.4), (37.6, 41.6), (43 + b, 30, 0), (47.6 + b, 32.4), (47 + b, 41), (41, 51.6), (32, 59), (25.6, 67, 0), (18, 60), (12.4 + a, 51))
    scarf.strand(1, 5, (48 + b, 38), (42, 50), (30, 60), (25, 68))
    scarf.strand(1, 1.8, (15 + a, 50), (21, 55), (28, 55))
    scarf.strand(1, 1.8, (43 + b, 38), (37, 48), (28, 52))
    scarf.strand(3, 2.2, (14 + a, 46), (20, 51), (28, 51.6))
    scarf.strand(3, 2, (45 + b, 36), (40, 46.6), (33, 52))
    knot = e.part(d.cloth, (43.6 + b, 30), (47 + b, 29), (49.4 + b, 32), (48 + b, 35.6), (44.4 + b, 35)).rim(3, 0, -1).rim(1, 0, 1)
    collar = Part(e, "leather", e.strand(4.6, (10 - a, 38 - a), (15 + a, 43.4 - a / 3), (22, 46.4), (30, 46), (38, 40.4), (43 + b, 28)))
    collar.rim(3, 0, -1).rim(1, 0, 1)
    studs = [(17, 44.4), (34.4, 43), (39, 38)] if champ else [(15, 43.4), (36, 42), (41, 37)]
    dots = [(*(round(v) for v in e.at(x + i, y + j)), R["brass"][3 - i - j]) for x, y in studs for i in (0, 1) for j in (0, 1)]
    return [scarf.layer(), knot.layer(), collar.layer(), e.dots(dots)]


def charm(e: Easel, d: Dog) -> list[np.ndarray]:
    if d is CHAMP:
        return [e.stamp("23\n.2\n.2", 23, 48, True), e.stamp(MEDAL, 19.6, 51, True)]
    return [e.stamp(SUN, 19, 52, True)]


def skull(e: Easel, d: Dog, m: Mood) -> list[np.ndarray]:
    champ = d is CHAMP
    head = e.part(d.fur, *d.skull)
    right = d.skull[6][0]
    dark = e.blob((right - 1.6, 14), (right - 5, 28), (right - 12, 38), (24, 42.6), (26, 48), (46, 46), (54, 26), (50, 12))
    head.fill(dark, 1)
    if champ:
        for path in STRIPES:
            stripe = e.strand(2.2, *path)
            head.fill(stripe, 1).fill(stripe & dark, 0)
        head.strand(3, 2.6, (12.6, 13.6), (14.6, 9.6), (19, 8.6))
        head.strand(3, 2, (22, 8.4), (25, 8), (28, 8.6))
        head.strand(3, 2.4, (29.6, 27), (32.6, 28), (35, 30))
    else:
        head.strand(3, 5, (11, 16), (14, 10), (24, 7.6), (33, 8))
        head.strand(2, 2, (20, 9), (22, 13), (21, 17))
        head.strand(1, 2, (24.6, 9), (24.4, 13), (25.6, 17))
        head.strand(3, 3, (36, 24), (38.6, 28), (37, 33))
    return [head.layer()]


def muzzle(e: Easel, d: Dog, m: Mood) -> list[np.ndarray]:
    """The lower jaw and tongue first, then the upper lips over them, then nose and lip lines."""
    champ = d is CHAMP
    lx, ly = d.lip
    cx, cy = d.corner
    layers = []
    fur = "white" if champ else d.fur
    if m.mouth in ("pant", "grin"):
        drop = 10 if m.mouth == "grin" else 7
        jaw = e.part(fur, (lx - 5, ly + 1), (lx - 5, ly + drop), (lx + 1, ly + drop + 4), (lx + 9, ly + drop + 3.4), (cx - 3, ly + drop - 1), (cx + 0.6, cy, 0), (lx + 4, ly))
        jaw.rim(1, 0, 1).rim(1, 1, 0).rim(1, 0, 2)
        left = 4 if m.mouth == "grin" else 0.6
        jaw.blob(MOUTH["M"], (lx - left, ly + 1), (lx - left + 1, ly + drop - 1), (lx + 2, ly + drop + 1.4), (lx + 9, ly + drop + 0.6), (cx - 3.4, ly + drop - 4), (cx, cy, 0), (lx + 4, ly))
        layers.append(jaw.layer())
        long = 8.6 if m.mouth == "pant" else 1.6
        lx += m.mouth == "pant"
        tongue = e.part("coral_pink", (lx - 1.6, ly + 3), (lx + 5, ly + 1.6), (lx + 9.6, ly + 3.6), (lx + 8.6, ly + drop), (lx + 7, ly + drop + long), (lx + 2.8, ly + drop + long + 0.8), (lx - 0.4, ly + drop + long - 2), (lx - 1.6, ly + drop - 1))
        tongue.fill(tongue.mask, MOUTH["q"]).rim(MOUTH["Q"], -1, 0)
        tongue.pen(MOUTH["R"], (lx + 3.6, ly + 4), (lx + 3.4, ly + drop + long - 3))
        layers.append(tongue.layer())
        lx = d.lip[0]
        if m.mouth == "grin":
            layers += [e.stamp("t\nt", lx - 3, ly + 3.6), e.stamp(".t\n.t\ntt\ntt", cx - 7, cy + 4.4)]
    top = e.part(fur, *d.muzzle)
    if m.mouth in ("pant", "grin"):  # the lips lift, so what is below them is cut away
        cut = e.blob((lx, ly + 2, 0), (lx - 4, ly + 4.6), (lx - 9, ly + 3), (lx - 12, 60, 0), (54, 60, 0), (cx + 3, cy - 1, 0), (cx - 4, cy + 3), (lx + 6, ly + 4.4))
        top = Part(e, fur, top.mask & ~cut)
    x, y = d.nose
    if champ:
        top.fill(top.mask, 2)
        top.strand(3, 4, (11, 29), (14, 25), (20, 24.6))
        top.blob(1, (28, 27), (26, 34), (20, 38), (10, 39), (10, 46), (34, 46), (34, 30))
        top.blob(2, (18, 33), (24, 32.6), (27.4, 35.6), (22, 39), (17, 37.6))
    else:
        top.blob(3, (10, 30), (12, 25), (20, 21.6), (26, 24), (29, 29), (23, 31), (14, 32))
        top.blob(1, (32, 28), (30, 36), (22, 40), (9, 39.4), (10, 48), (38, 48), (40, 32))
        top.blob(2, (20, 32), (27, 31), (31, 34), (25, 38.6), (19, 36.6))
    layers.append(top.layer(champ))
    if champ:
        blaze = e.part("white", (19.6, 8.6, 0), (21.2, 13.4), (21.2, 18), (24, 25.6), (18, 29), (12, 27), (16.4, 20), (18, 14))
        layers.append(blaze.fill(blaze.mask, 3).layer(False))
    layers.append(e.stamp(NOSE, x, y))
    line = R["white"][0] if champ else R[d.fur][0]
    lips = pixel.new(e.w, e.h)
    pixel.paint(lips, e.pen((lx, ly - 2), (lx, ly + 1)), DARK)
    if m.mouth in ("pant", "grin", "closed", "smile"):
        lift = 0 if m.mouth != "smile" else 1
        pixel.paint(lips, e.pen((lx, ly + 1), (lx + 3.6, ly + 3.6), (lx + 9, ly + 4), (cx - 2, cy + 2), (cx + lift, cy - 1.4 - lift)), DARK)
        pixel.paint(lips, e.pen((lx, ly + 1), (lx - 2.4, ly + 3.2), (lx - 6, ly + 2.6)), DARK)
    elif m.mouth == "flat":
        pixel.paint(lips, e.pen((lx, ly + 1), (lx + 4, ly + 3), (cx - 6, ly + 3.4), (cx - 2, ly + 5)), DARK)
        pixel.paint(lips, e.pen((lx, ly + 1), (lx - 3, ly + 3), (lx - 6.4, ly + 4)), DARK)
    layers.append(lips)
    freckles = [(lx + 5, ly), (lx + 8, ly + 1), (lx + 7, ly - 2), (lx - 4, ly)]
    layers.append(e.dots([(*(round(v) for v in e.at(*p)), line) for p in freckles]))
    return layers


def bust(who: str, m: Mood) -> np.ndarray:
    d = DOGS[who]
    e = Easel(64, 64, inks(d.fur, d.glow))
    base = 5 if who == "champ" else 3
    e.pose(0, base, 1 - m.chest)
    layers = knot_ends(e, d) + chest(e, d) + bandana(e, d) + charm(e, d)
    e.pose(-m.bow, base + m.dx, 1 + m.dy, (28, 40))
    return pixel.stack(layers + head(e, d, m), palette.LINE_OF)


def head(e: Easel, d: Dog, m: Mood) -> list[np.ndarray]:
    layers = ears(e, d, m.ears) + skull(e, d, m) + muzzle(e, d, m)
    for rows, (x, y) in zip(EYES[m.eyes], d.eyes):
        layers.append(e.stamp(rows, x, y + 8 - len(rows.strip("\n").split("\n"))))
    *brows, up = BROWS[m.brows]
    for rows, (x, y), aside in zip(brows, d.eyes, (0.6, 1)):
        if rows:
            layers.append(e.stamp(rows, x + aside, y - up))
    return layers


DOGS = {"champ": CHAMP, "sophie": SOPHIE}
WHO = {
    "champ": {
        "tongue_out": Mood("open", "high", "pant", "fold", bow=-5),
        "alert_ears": Mood("wide", "high", "closed", "up", bow=-3, dy=5),
        "head_tilt": Mood("wide", "one", "closed", "up fold", bow=16, dy=3),
        "worried": Mood("sad", "sad", "flat", "back", bow=6, dy=3),
        "proud": Mood("half", "high", "smile", "fold", bow=-11, dy=1, chest=2),
        "asleep": Mood("shut", "", "closed", "flop", bow=8, dy=14, chest=-8),
    },
    "sophie": {
        "calm": Mood("open", "calm", "closed", "fold"),
        "big_grin": Mood("happy", "high", "grin", "fold", bow=-4),
        "side_eye": Mood("side", "one", "flat", "fold", bow=2, dy=1),
        "stern": Mood("stern", "low", "flat", "fold", bow=5, dy=3),
        "soft_eyes": Mood("wide", "sad", "closed", "back", bow=5, dy=4),
        "asleep": Mood("shut", "", "closed", "flop", bow=6, dy=14, chest=-8),
    },
}


def main() -> None:
    for who, moods in WHO.items():
        for name, mood in moods.items():
            pixel.save(bust(who, mood), f"characters/{who}/bust_{name}.png")


if __name__ == "__main__":
    main()
