"""The small enemies of the Starlight Shoals, in battle and on the map: a jellyfish that is there three times, a
shark of cut glass, a startled knot of wind, a reef that hugs too hard and a scrap of night.

They stand on the left and face right. Battle rows are idle, attack, hurt and defeat. None of them is evil, and none
of them dies: they fold up, dart off, blow away, sit down or turn silver again.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, RAMP, ball, bulk, flat, lined, poly, polar, puff, sparks, stamp, tube, turned
from growth import mass, smooth
from rig import Point

GLOW, FRILL, GOLD, VIOLET, SKY, GLASS, CLOUD, INK = (RAMP[n] for n in ("star_glow", "jelly_frill", "star_lantern", "star_violet", "high_sky", "prism_glass", "storm_cloud", "gloam"))
PINK = ["#a84f7c", "#f08fae", "#ffc2d0", "#ffe4e6", "#ffffff"]
EYE = "#1c2450"  # their eyes are the dark of deep water, never black
BEAD = "#ffeaa6"  # small lights on cool things
for _shade in PINK:
    LINE.setdefault(pixel.rgb(_shade), PINK[0])
LINE.setdefault(pixel.rgb(BEAD), VIOLET[0])
SPARKLE, WARM = "#f4fcff", "#fffae4"  # white on glass and in the heart of a light, each with a cool line
LINE.setdefault(pixel.rgb(SPARKLE), GLASS[0])
LINE.setdefault(pixel.rgb(WARM), GLOW[0])
GLASS = [*GLASS[:4], SPARKLE]
Size = tuple[int, int]


def save(name: str, rows: list[list[np.ndarray]]) -> None:
    h, w = rows[0][0].shape[:2]
    pixel.save(pixel.sheet(rows, 4), f"enemies/{name}.png")
    if not name.startswith("field_"):
        (pixel.ASSETS / f"enemies/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


def curve(points: list[Point]) -> list[Point]:
    """A soft closed outline through a few points."""
    n = len(points)
    line, _ = smooth([points[-2], points[-1], *points, points[0], points[1]], [1] * (n + 4), 5)
    return line[10:-10]


def shaped(size: Size, points: list[Point]) -> np.ndarray:
    return poly(size, curve(points))


def oval(size: Size, at: Point, rx: float, ry: float, tilt: float = 0) -> np.ndarray:
    return poly(size, turned([(steady.cos(math.radians(a)) * rx, steady.sin(math.radians(a)) * ry) for a in range(0, 360, 10)], at, tilt))


def grids(size: Size) -> tuple[np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    return yy, xx


def motes(out: np.ndarray, spots: tuple[tuple[float, float, int], ...], ramp: list[str]) -> None:
    for x, y, big in spots:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if big else ():
            pixel.put(out, round(x) + dx, round(y) + dy, ramp[3])
        pixel.put(out, round(x), round(y), ramp[4] if big else ramp[3])


# Mirage Jellyfish ----------------------------------------------------------------------------------
# A bell of light that likes company. When it is alone it makes two more of itself, and all three are a little vain.

J = (64, 58)


@dataclass
class Jelly:
    move: Point = (0, 0)
    wide: float = 1  # its bell: broad when it lets go, tall when it pushes
    tall: float = 1
    tilt: float = 0
    sway: float = 0
    face: str = "calm"
    long: float = 1  # its arms
    arms: bool = True  # the two outer ones
    light: float = 1
    copies: tuple[Point, ...] = ()  # how far away the others are
    fold: float = 0
    drop: tuple[float, float, float] | None = None  # when only a drop of light is left: x, y, size
    motes: tuple[tuple[float, float, int], ...] = ()


JELLY_FACES = {
    "calm": ".ee....ee.\n.ee....ee.\n.ee....ee.\nc..e..e..c\n....ee....",
    "shut": "..........\ne..e..e..e\n.ee....ee.\nc........c\n....ee....",
    "sly": "..........\neee....eee\n.ee....ee.\nc..e..ee.c\n....ee....",
    "bright": ".ee....ee.\n.ee....ee.\n.ee....ee.\nc..eeee..c\n....ee....",
    "hurt": "e........e\n.ee....ee.\ne........e\nc...ee...c\n...e..e...",
    "oh": ".ee....ee.\n.ee....ee.\n.ee....ee.\nc...ee...c\n....ee....",
}
CLOVER = "...vvvvv...\n.vvv.v.vvv.\nv...vvv...v\n.vvv.v.vvv.\n...vvvvv..."


def jelly_alone(p: Jelly) -> np.ndarray:
    c = (32 + p.move[0], 26 + p.move[1])
    rx, ry = 18.4 * p.wide * (1 - 0.62 * p.fold), 19 * p.tall * (1 + 0.1 * p.fold)
    go = lambda points: turned(points, c, p.tilt)
    layers = []

    def arm(x: float, long: float, wide: list[float], ramp: list[str], out_: float, k: int, bead: bool) -> None:
        """An arm hangs down in a slow wave and rolls up a little at its end."""
        n = len(wide)
        points = []
        for i in range(n):
            t = i / (n - 1)
            side = steady.sin(p.sway + t * 3.4 + k * 0.9) * 2.6 * t
            points.append((x * (1 - 0.7 * p.fold) + side + out_ * t * t * (1 - p.fold), 1 + long * t * p.long))
        if out_:
            tip = points[-1]
            way = 1 if out_ > 0 else -1
            points += [(tip[0] + way * 3, tip[1] - 0.4), (tip[0] + way * 3.6, tip[1] - 3.4)]
            wide = wide + [1.4, 1]
        line, widths = smooth(go(points), wide)
        mask = tube(J, line, widths)
        img = flat(mask, ramp[2])
        pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), ramp[1])
        pixel.paint(img, mask & ~pixel.shift(mask, 1, 0) & pixel.shift(mask, -1, 0), ramp[3])
        layers.append(lined(img))
        if bead:
            layers.append(lined(flat(ball(J, line[-1], 1.7), BEAD)))

    if p.arms:
        arm(-13.4, 19, [3.4, 3, 2.6, 2.2, 1.8], GLOW, -5, 0, False)
        arm(13.4, 19, [3.4, 3, 2.6, 2.2, 1.8], GLOW, 5, 2, False)
    arm(-7.6, 17, [2.6, 2.2, 1.8, 1.4], VIOLET, 0, 1, True)
    arm(7.6, 17, [2.6, 2.2, 1.8, 1.4], VIOLET, 0, 4, True)
    arm(-2.4, 23, [5.4, 3.6, 5.4, 3.4, 4.8, 3, 3.6, 1.6], FRILL, 0, 3, False)
    arm(3, 20, [5.4, 3.6, 5.2, 3.4, 4.6, 2.6, 1.6], PINK, 0, 5, False)
    # The hem: a row of petals under the rim.
    hem = np.zeros((J[1], J[0]), bool)
    for k in range(5):
        x = (k - 2) / 2
        hem |= ball(J, go([(x * rx * 0.88, 2 + 2.6 * (1 - x * x))])[0], rx * 0.24 + 0.6)
    img = flat(hem, FRILL[2])
    pixel.paint(img, hem & ~pixel.shift(hem, 0, -1), FRILL[1])
    pixel.paint(img, hem & ~pixel.shift(hem, 1, 1), FRILL[3])
    layers.append(lined(img))
    # The bell.
    rim = [(steady.cos(math.radians(a)) * rx, steady.sin(math.radians(a)) * (ry if a > 180 else 3.6)) for a in range(0, 360, 12)]
    bell = poly(J, go(rim))
    img = flat(bell, GLOW[2])
    pixel.paint(img, bell & ~pixel.shift(bell, -2, -1) & ~pixel.shift(bell, -1, -2), GLOW[1])
    pixel.paint(img, bell & ~pixel.shift(bell, 3, 2), GLOW[3])
    heart = go([(1, -5)])[0]
    pixel.paint(img, bell & oval(J, heart, 13.4 * p.wide * p.light, 9.6 * p.light, p.tilt), GLOW[3])
    pixel.paint(img, bell & oval(J, heart, 10.4 * p.wide * p.light, 7 * p.light, p.tilt), WARM)
    if p.light > 1.1:
        pixel.paint(img, bell & oval(J, heart, 8, 5.4, p.tilt), "#ffffff")
    if p.fold < 0.5:  # on its crown four rings lie like the leaves of a clover
        x, y = go([(0.4, -ry * 0.74)])[0]
        crown = stamp(J, CLOVER, {"v": VIOLET[2]}, x - 5, y - 2.4, line=False)
        crown[~bell] = 0
        pixel.over(img, crown)
    shine = tube(J, go([(-rx * 0.8, -ry * 0.24), (-rx * 0.66, -ry * 0.56), (-rx * 0.42, -ry * 0.78)]), [1.4, 2, 1.2]) & bell
    pixel.paint(img, shine, "#ffffff")
    layers.append(lined(img))
    x, y = heart
    ink = {"e": EYE, "W": "#ffffff", "c": PINK[2]}
    if p.fold < 0.8:
        layers.append(stamp(J, JELLY_FACES[p.face], ink, x - 3.6, y - 2.4, line=False))
    return pixel.stack(layers, LINE)


def drop_of_light(size: Size, x: float, y: float, r: float) -> np.ndarray:
    """What is left of it in the end: one drop with a face, and it goes up."""
    mask = ball(size, (x, y), r) | poly(size, [(x - r * 0.86, y - r * 0.4), (x + 0.6, y - r * 2.3), (x + r * 0.86, y - r * 0.4)])
    img = flat(mask, GLOW[2])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), GLOW[1])
    pixel.paint(img, ball(size, (x - 0.4, y - 0.2), r - 1.2), WARM)
    pixel.paint(img, ball(size, (x - 0.8, y - 0.8), r - 2.6), "#ffffff")
    if r > 4:
        pixel.grid(img, math.floor(x - 2), math.floor(y - 1), "e..e\ne..e\n....\n.ee.", {"e": EYE})
    return pixel.outline(img, LINE)


def jelly(p: Jelly) -> np.ndarray:
    out = pixel.new(*J)
    if p.drop:
        x, y, r = p.drop
        pixel.over(out, drop_of_light(J, x, y, r))
        for k in range(8):  # thin rays around it
            ray = tube(J, [polar((x, y - 1), k * 45 + 22, r + 3.6), polar((x, y - 1), k * 45 + 22, r + (6.4 if k % 2 else 5))], [1.2, 1]) & (out[..., 3] == 0)
            pixel.paint(out, ray, GOLD[3])
    else:
        body = jelly_alone(p)
        for dx, dy in p.copies:  # the others are made of nothing but light
            other = jelly_alone(replace(p, arms=False))
            solid = other[..., 3] > 0
            bright = other[..., :3].astype(int).sum(axis=2)
            for level, color in ((0, GLOW[1]), (400, "#6fd2d6"), (560, GLOW[2]), (690, GLOW[3])):
                pixel.paint(other, solid & (bright >= level), color)
            pixel.over(out, other, round(dx), round(dy))
        pixel.over(out, body)
    motes(out, p.motes, GOLD)
    return out


def jelly_poses() -> list[list[np.ndarray]]:
    a = Jelly()
    idle = [replace(a, wide=1.03, tall=0.97, motes=((6, 16, 1), (58, 34, 0))), replace(a, move=(0, -1), wide=0.98, tall=1.02, sway=1.5, long=1.04, motes=((6, 13, 0), (58, 30, 1))),
            replace(a, move=(0, -3), wide=0.93, tall=1.07, sway=3, long=1.08, face="shut", motes=((7, 9, 0), (57, 26, 0), (52, 6, 1))), replace(a, move=(0, -1.6), wide=1, tall=1, sway=4.6, long=1.02, motes=((57, 21, 0), (52, 3, 0), (8, 40, 1)))]
    attack = [replace(a, move=(0, 3), wide=1.1, tall=0.84, sway=0.6, long=0.8, face="shut", light=0.86),
              replace(a, move=(0, -1), wide=0.94, tall=1.08, sway=1.6, face="bright", light=1.16, copies=((-6, 1), (6, 1)), motes=((8, 8, 1), (56, 8, 1))),
              replace(a, move=(0, -2), sway=2.6, face="sly", light=1.1, copies=((-10, 2), (10, 2)), motes=((4, 6, 1), (60, 6, 1), (32, 2, 0))),
              replace(a, move=(0, -1), sway=3.6, face="sly", motes=((5, 16, 1), (59, 16, 1), (9, 34, 0), (56, 38, 0), (3, 26, 0)))]
    hurt = [replace(a, move=(-5, 1), tilt=-20, wide=0.9, tall=1.04, sway=4, face="hurt", light=0.86, long=0.9, motes=((50, 14, 1), (54, 28, 0), (47, 40, 0))), replace(a, move=(-2, 0), tilt=8, sway=5.4, face="hurt", light=0.92, motes=((56, 20, 0),))]
    defeat = [replace(a, move=(0, -1), wide=1.06, tall=1, sway=1, face="oh", light=1.18, motes=((8, 14, 1), (56, 14, 1), (32, 1, 0))), replace(a, move=(0, 0), fold=0.72, sway=2, long=0.72, face="shut", light=1, motes=((16, 20, 0), (48, 16, 1), (46, 38, 0))),
              Jelly(drop=(32, 30, 7), motes=((18, 40, 0), (45, 44, 1), (24, 48, 0))), Jelly(drop=(33, 14, 5.4), motes=((32, 27, 1), (34, 36, 0), (31, 44, 0)))]
    return [[jelly(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Prism Shark ---------------------------------------------------------------------------------------
# Hardly longer than an arm, very fast, and proud of every one of its corners.

K = (64, 52)
SPINE = {  # x is forward, y down, seen from the side
    "nose": (28, -1), "brow": (18, -9), "back": (5, -11), "loin": (-10, -7.4), "root": (-21, -3), "low": (-21, 2), "vent": (-10, 6.4), "belly": (3, 9.6), "chin": (15, 7), "lip": (25, 3.2), "snout": (25.4, 2.8), "hinge": (14, 1.8),
    "a": (15, -2.6), "b": (3, -1), "c": (-9, -0.6),
    "fin0": (6, -10.6), "fin1": (-7, -21), "fin2": (-7, -8.4), "finm": (-1.6, -12),
    "tail1": (-31, -14), "tail2": (-26, -0.6), "tail3": (-29, 10), "tailm": (-23, -1),
    "arm0": (10, 7), "arm1": (-5, 19), "arm2": (0, 8), "armm": (3, 11.6),
    "far0": (15, 7), "far1": (8, 16), "far2": (8, 8.4),
}
FACETS = [  # corners and the shade of the glass; a letter means one of the colors that glass makes of light
    ("tail1 root tail2", 3), ("tail1 tail2 tailm", 2), ("low tail3 tail2", 1), ("root low tail2", 2),
    ("fin0 fin1 finm", 3), ("fin1 fin2 finm", "v"), ("fin0 finm fin2", 2),
    ("root loin c", 2), ("root c low", 1), ("low c vent", "v"), ("loin back c", 3), ("back b c", 2), ("vent c b", 1), ("vent b belly", "p"),
    ("back brow b", "g"), ("brow a b", 4), ("belly b a", 2), ("belly a hinge chin", 2), ("brow nose a", 3), ("nose snout a", "m"), ("a snout hinge", 3), ("chin hinge lip", 2),
]
TINT = {"p": "#ffc3dc", "g": "#ffedb0", "m": "#c4f7dd", "v": "#cfc6ff"}
SHADE = {"p": "#f7a3c8", "g": "#fbd98a", "m": "#a0ecc9", "v": "#b8acf6"}
for _shade in (*TINT.values(), *SHADE.values()):
    LINE.setdefault(pixel.rgb(_shade), GLASS[0])


@dataclass
class Shark:
    move: Point = (0, 0)
    tilt: float = 0
    swim: float = 0  # where its tail is in its stroke
    bend: float = 3
    mouth: float = 0
    face: str = "keen"
    clear: bool = False
    flip: bool = False
    size: float = 1
    turn: int = 0  # which facets have the light
    rainbows: tuple[tuple[float, float], ...] = ()  # x and length
    lines: tuple[tuple[float, float, float], ...] = ()  # of speed: x, y, length
    flare: Point | None = None
    sparks: tuple[Point, ...] = ()


SHARK_EYES = {"keen": "kkkkk\nkWWkk\nkWkkk\n.kkk.", "wide": ".kkk.\nkWWkk\nkWkkk\nkkkWk\n.kkk.", "shut": ".....\nk...k\n.kkk.", "hurt": "kk...\n..kk.\n..kk.\nkk...", "glad": ".kkk.\nk...k\n....."}


def rainbow(out: np.ndarray, x: float, wide: float, size: Size) -> None:
    """A little one, as glass throws it: four stripes of light on the floor below."""
    for k, color in enumerate(("#ff9fc4", "#ffe08a", "#8ff0d8", "#a9a2f0")):
        for q in range(round(wide) - (k in (0, 3)) * 2):
            y = size[1] - 5 + k
            if out[y, min(max(round(x) + q - k, 0), size[0] - 1), 3] == 0:
                pixel.put(out, round(x) + q - k, y, color)


def shark(p: Shark) -> np.ndarray:
    at = (34 + p.move[0], 26 + p.move[1])

    def place(q: Point) -> Point:
        x, y = q
        back = max(16 - x, 0) / 48
        y += steady.sin(p.swim + back * 2.6) * p.bend * back * 1.7
        x += abs(steady.sin(p.swim + 1.2)) * 2 * (1 if x < -24 else 0)
        x, y = turned([(x * p.size, y * p.size)], (0, 0), p.tilt)[0]
        return at[0] + (-x if p.flip else x), at[1] + y

    v = {name: place(q) for name, q in SPINE.items()}
    if p.mouth:  # the lower jaw drops
        for name, share in (("chin", 0.5), ("lip", 1)):
            x, y = SPINE[name]
            v[name] = place((x - 3 * share * p.mouth, y + 6 * share * p.mouth))
    layers = []
    out = pixel.new(*K)

    def facets(rows) -> np.ndarray:
        img = pixel.new(*K)
        for i, (names, tone) in enumerate(rows):
            mask = poly(K, [v[n] for n in names.split()])
            if isinstance(tone, str):
                color = TINT[tone] if (i + p.turn) % 3 else SHADE[tone]
            else:
                color = GLASS[min(tone + (1 if (i * 2 + p.turn) % 5 == 0 else 0), 4)]
            pixel.paint(img, mask, color)
        return img

    fins = [("far0 far1 far2", 1)]
    arm = [("arm0 arm1 armm", 3), ("arm1 arm2 armm", "p"), ("arm0 armm arm2", 2)]
    whole = pixel.new(*K)
    if p.clear:  # only its edges are left, and what shines on them
        edges, body = (np.zeros((K[1], K[0]), bool) for _ in range(2))
        for names, _ in FACETS + arm:
            q = [v[n] for n in names.split()]
            body |= poly(K, q)
        for names in ("tail1 tailm", "fin0 fin2", "fin1 finm", "loin c", "c vent", "back b", "b belly", "brow a", "a nose", "arm0 arm2", "c b", "b a"):
            edges |= tube(K, [v[n] for n in names.split()], [0.9, 0.9])
        yy, xx = grids(K)
        slope = (xx + yy * 2 + p.turn * 9) % 30
        pixel.paint(whole, edges & body, GLASS[1])
        pixel.paint(whole, body & (slope < 2) | body & edges & (slope < 9), GLASS[3])
        pixel.paint(whole, body & ~(pixel.shift(body, -1, 0) & pixel.shift(body, 0, -1)), GLASS[2])
        pixel.paint(whole, body & ~(pixel.shift(body, 1, 0) & pixel.shift(body, 0, 1)), "#ffffff")
        out = whole
    else:
        layers.append(lined(facets(fins)))
        if p.mouth:
            layers.append(lined(flat(poly(K, [v["hinge"], v["snout"], v["lip"]]), "#b2486e")))
        layers.append(lined(facets(FACETS)))
        if p.mouth:
            layers.append(flat(tube(K, [v["snout"], v["hinge"], v["lip"]], [1, 1, 1]), GLASS[0]))
        else:
            layers.append(flat(tube(K, [place((25.4, 3)), place((19, 3.8)), place((14.4, 1.6))], [1, 1, 1]), GLASS[0]))
        for x in (23, 18.6) if p.mouth else (21.6,):  # small teeth
            layers.append(flat(poly(K, [place((x - 1.5, 2.8)), place((x + 1.5, 2.8)), place((x, 6))]), "#ffffff"))
        layers.append(lined(facets(arm)))
        out = pixel.stack(layers, LINE)
    x, y = place((15.4, -4))
    rows = SHARK_EYES[p.face]
    if p.flip:
        rows = "\n".join(row[::-1] for row in rows.split("\n"))
    if p.size > 0.6:
        pixel.grid(out, math.floor(x - 2), math.floor(y - 2), rows, {"k": "#ffffff" if p.clear else EYE, "W": "#ffffff"})
    for q, long in p.rainbows:
        rainbow(out, q, long, K)
    for q, r, long in p.lines:
        mask = tube(K, [(q, r), (q + long, r)], [1.2, 0.8]) & (out[..., 3] == 0)
        pixel.paint(out, mask, GLASS[3])
    if p.flare:
        for k, (r, color) in enumerate(((7, GLASS[3]), (4, "#ffffff"))):
            for a in (0, 45, 90, 135):
                long = r * (1.5 if a % 90 == 0 else 0.8)
                pixel.paint(out, tube(K, [polar(p.flare, a, -long), p.flare, polar(p.flare, a, long)], [0.8, 3 - k, 0.8]), color)
    sparks(out, p.sparks, "prism_glass")
    return out


def shark_poses() -> list[list[np.ndarray]]:
    a = Shark()
    idle = [replace(a, rainbows=((12, 9), (44, 7))), replace(a, swim=1.6, move=(0, -1), turn=1, rainbows=((14, 10), (43, 6))), replace(a, swim=3.1, move=(0, -1), turn=2, rainbows=((16, 11), (42, 5))), replace(a, swim=4.7, turn=3, rainbows=((14, 10), (43, 6)))]
    attack = [replace(a, move=(-1, 0), tilt=-14, swim=1.4, bend=5, face="keen", turn=1), replace(a, move=(1, 0), tilt=6, swim=4.4, bend=4, mouth=0.9, face="wide", turn=2, lines=((0, 10, 9), (2, 30, 11), (0, 20, 7))),
              replace(a, move=(2, 0), tilt=10, swim=5.4, bend=3, mouth=0.3, turn=3, flare=(50, 12), lines=((0, 12, 12), (0, 26, 9)), rainbows=((8, 16), (38, 12))), replace(a, move=(0, 0), tilt=-3, swim=0.4, turn=0)]
    hurt = [replace(a, move=(-2, 1), tilt=-22, swim=2, bend=6, mouth=0.5, face="hurt", turn=2, sparks=((56, 10), (58, 28), (48, 38))), replace(a, move=(-1, 0), tilt=-8, swim=3.4, face="hurt", turn=1, sparks=((58, 20),))]
    defeat = [replace(a, move=(0, 0), tilt=-6, swim=1, face="wide", turn=2, flare=(24, 8), sparks=((50, 8), (10, 30))), replace(a, clear=True, face="shut", swim=2, turn=0, sparks=((52, 10),)),
              replace(a, clear=True, face="glad", flip=True, move=(-6, -3), tilt=-12, swim=4, turn=1, size=0.92, lines=((46, 30, 12), (50, 20, 13)), sparks=((44, 12),)), replace(a, clear=True, face="glad", flip=True, move=(-15, -11), tilt=-14, swim=5, turn=2, size=0.66, lines=((40, 20, 22), (36, 27, 15), (44, 13, 12)), sparks=((44, 34), (58, 18)))]
    return [[shark(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Storm Elemental -----------------------------------------------------------------------------------
# A gust that was tied into a knot when somebody turned the relay on, and has been surprised ever since.

E = (60, 58)


@dataclass
class Storm:
    move: Point = (0, 0)
    turn: float = 0  # the wind that runs through it
    left: tuple[float, float] = (-164, 1)  # where its two loops point, and how large they are
    right: tuple[float, float] = (-16, 1)
    face: str = "oh"
    puffed: float = 0
    nod: Point = (0, 0)
    ends: float = 1  # how far its whirl reaches down
    bolts: tuple[int, ...] = ()
    waves: tuple[float, ...] = ()  # rings of sound
    loose: float = 0  # 1: only the wind is left
    puffs: tuple[tuple[float, float, float], ...] = ()
    streams: tuple[tuple[float, float, float], ...] = ()


STORM_FACES = {
    "oh": ".kk....kk.\nk........k\n.WWW..WWW.\nWWWWWWWWWW\nWWkWWWWkWW\nWWkWWWWkWW\n.WWW..WWW.\n....kk....\n...kmmk...\n....kk....",
    "side": ".kk....kk.\nk........k\n.WWW..WWW.\nWWWWWWWWWW\nWWWkWWWWkW\nWWWkWWWWkW\n.WWW..WWW.\n....kk....\n...kmmk...\n....kk....",
    "puff": "..........\nk........k\n.kk....kk.\n..........\nkkk....kkk\n..........\nqqq....qqq\nqqq.kk.qqq\nqqq.kk.qqq\n..........",
    "shout": "kk......kk\n..k....k..\n.WWW..WWW.\n.WkW..WkW.\n.WWW..WWW.\n...kkkk...\n..kmmmmk..\n..kmmmmk..\n..kmmmmk..\n...kkkk...",
    "hurt": "..........\nk........k\n.kk....kk.\n...k..k...\n.kk....kk.\nk........k\n....kk....\n...kmmk...\n....kk....\n..........",
    "yawn": "..........\n..........\n.k.k..k.k.\n..k....k..\n....kk....\n...kmmk...\n..kmmmmk..\n..kmmmmk..\n...kmmk...\n....kk....",
    "sleep": "..........\n..........\n..........\nk..k..k..k\n.kk....kk.\n..........\n....kk....\n..........\n..........\n..........",
}


def band(size: Size, points: list[Point], wide: list[float], turn: float, ramp: list[str] = SKY) -> np.ndarray:
    """A ribbon of wind: pale lines run along it."""
    line, widths = smooth(points, wide)
    mask = tube(size, line, widths)
    img = flat(mask, ramp[2])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), ramp[1])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), ramp[3])
    n = len(line)
    for k in range(3):  # bright pieces of the stream
        start = round((turn / 360 + k / 3) % 1 * n)
        piece = line[start:start + max(n // 7, 3)]
        if len(piece) > 1:
            pixel.paint(img, tube(size, piece, [1.6] * len(piece)) & mask, ramp[4])
    return lined(img)


def cloud(size: Size, at: Point, r: float, shades: tuple[float, float] = (0.36, 0.8)) -> np.ndarray:
    return lined(mass(ball(size, at, r), at, r * 1.1, r * 1.1, "storm_cloud", (*shades, 1.12)))


def storm(p: Storm) -> np.ndarray:
    c = (30 + p.move[0], 27 + p.move[1])
    out = pixel.new(*E)
    if p.loose < 1:
        layers = []
        # Below the knot it is a small whirlwind, and that is what it stands on.
        for k in range(4, -1, -1):
            y = c[1] + 11 + k * 4.1 * p.ends
            x = c[0] + steady.sin(math.radians(p.turn * 3 + k * 58)) * (0.6 + k * 0.5)
            wide = 11.6 - k * 2.1
            ringed = oval(E, (x, y), wide, 3.5 - k * 0.3, -6)
            img = flat(ringed, SKY[2])
            pixel.paint(img, ringed & ~pixel.shift(ringed, 0, -1) & ~pixel.shift(ringed, -1, -1), SKY[1])
            pixel.paint(img, ringed & ~pixel.shift(ringed, 1, 1), SKY[3])
            gleam = x + steady.sin(math.radians(p.turn * 3 + k * 100)) * wide * 0.6
            pixel.paint(img, ringed & pixel.shift(ringed, 0, -1) & oval(E, (gleam, y + 0.6), wide * 0.34, 1.1, -6), SKY[4])
            layers.append(lined(img))
        for angle, big in (p.left, p.right):
            top = polar(c, angle, 23 * big)
            side = 1 if abs((angle + 180) % 360 - 180) < 90 else -1
            a, b = polar(c, angle - 25 * side, 18 * big), polar(c, angle + 27 * side, 18 * big)
            layers.append(band(E, [c, a, top, b, (c[0], c[1] + 2)], [3, 5.6 * big, 5 * big, 5.6 * big, 3], p.turn))
        # Its hair: a cloud that curls over at the top.
        h = (c[0] + p.nod[0] * 0.5, c[1] + p.nod[1])
        curl = [(h[0] - 3, h[1] - 9), (h[0] - 3, h[1] - 17), (h[0] + 3, h[1] - 21.4), (h[0] + 8, h[1] - 18.6), (h[0] + 6, h[1] - 15.6)]
        layers.append(band(E, curl, [10, 9, 6, 3.6, 2], p.turn * 0, CLOUD))
        for x, y, r in ((-9, -5, 6), (9, -5, 6), (-10, 3.4, 5), (10, 3.4, 5), (0, -9, 7)):
            layers.append(cloud(E, (h[0] + x, h[1] + y), r))
        f = (c[0] + p.nod[0], c[1] + p.nod[1])
        r = 11 + p.puffed
        face = ball(E, f, r)
        img = mass(face, f, r * 1.05, r * 1.05, "storm_cloud", (0.1, 0.5, 0.94))
        pixel.paint(img, oval(E, (f[0] + 0.6, f[1] + 0.4), r - 2, r - 2.8) & face, VIOLET[2])
        pixel.paint(img, oval(E, (f[0] + 0.2, f[1]), r - 3.4, r - 4.4) & face, VIOLET[3])
        layers.append(lined(img))
        layers.append(stamp(E, STORM_FACES[p.face], {"k": EYE, "W": "#ffffff", "m": "#d0628e", "q": PINK[2]}, f[0] - 3.6, f[1] - 5.6, line=False))
        # The knot lies under its chin.
        knot = oval(E, (f[0], c[1] + 11.6), 5, 3.8)
        img = flat(knot, SKY[2])
        pixel.paint(img, knot & ~pixel.shift(knot, -1, -1), SKY[1])
        pixel.paint(img, knot & ~pixel.shift(knot, 1, 1), SKY[4])
        layers.append(lined(img))
        out = pixel.stack(layers, LINE)
    for x, y, long in p.streams:  # a breeze, and nothing else
        points = [(x - long / 2, y + 1.6), (x - long / 6, y - 1.4), (x + long / 5, y + 0.6), (x + long / 2 - 2, y - 1), (x + long / 2, y - 4), (x + long / 2 - 3.4, y - 4)]
        pixel.over(out, pixel.stack([band(E, points, [1.2, 2.6, 3, 2.6, 2, 1], p.turn)], LINE))
    for x, y, r in p.puffs:
        pixel.over(out, pixel.stack([cloud(E, (x - r * 0.9, y + 1), r * 0.7), cloud(E, (x + r, y + 0.6), r * 0.74), cloud(E, (x, y), r)], LINE))
        if r > 5:
            pixel.grid(out, round(x - 4), round(y - 2), "k.k..k.k\n.k....k.\n........\n...kk...", {"k": EYE})
    for k in p.bolts:  # small lightning, no brighter than a firefly
        x, y, way = ((8, 40, 1), (50, 36, -1), (14, 8, 1), (47, 9, -1), (54, 24, -1), (5, 22, 1))[k]
        pixel.grid(out, x - 1, y - 3, "..h\n.h.\nhhh\n.h.\nh.." if way > 0 else "h..\n.h.\nhhh\n.h.\n..h", {"h": BEAD})
    yy, xx = grids(E)
    for i, r in enumerate(p.waves):
        far = steady.hypot((xx + 0.5 - c[0]), (yy + 0.5 - c[1]) * 1.1)
        side = np.abs(xx + 0.5 - c[0]) > np.abs(yy + 0.5 - c[1]) * 1.1
        ring = (far < r) & (far >= r - 1.8) & side & (out[..., 3] == 0)
        pixel.paint(out, ring, SKY[4] if i == 0 else SKY[2])
    return out


def storm_poses() -> list[list[np.ndarray]]:
    a = Storm()
    idle = [replace(a, bolts=(0,)), replace(a, turn=40, move=(0, -1), left=(-160, 1.03), right=(-20, 1.03)), replace(a, turn=80, move=(0, -2), left=(-156, 1.05), right=(-24, 1.05), face="side", bolts=(1,)), replace(a, turn=120, move=(0, -1), left=(-160, 1.02), right=(-20, 1.02))]
    attack = [replace(a, turn=30, move=(-2, 1), face="puff", puffed=1.4, left=(170, 0.96), right=(10, 0.96)), replace(a, turn=80, move=(0, 0), face="puff", puffed=2, left=(-118, 1), right=(-62, 1), nod=(0, 2), bolts=(2, 3)),
              replace(a, turn=150, move=(1, 2), face="shout", left=(-180, 0.94), right=(0, 0.94), nod=(1, 0), waves=(27.6, 24)), replace(a, turn=200, move=(0, 0), face="side", waves=(29,), bolts=(4,))]
    hurt = [replace(a, turn=60, move=(-4, 0), face="hurt", left=(-140, 0.86), right=(-50, 1.05), nod=(-2, 1), bolts=(3, 4)), replace(a, turn=100, move=(-2, 0), face="hurt", left=(-166, 0.94), right=(-26, 1), nod=(-1, 0), bolts=(1,))]
    defeat = [replace(a, turn=40, move=(0, 0), face="oh", left=(-150, 0.9), right=(-30, 0.9), ends=1.1, bolts=(2, 3)), replace(a, turn=90, move=(0, 1), face="yawn", left=(164, 0.84), right=(16, 0.84), ends=0.9, nod=(0, -1)),
              Storm(loose=1, turn=60, puffs=((29, 27, 8),), streams=((16, 44, 24), (43, 14, 22), (46, 40, 18))), Storm(loose=1, turn=150, puffs=((40, 22, 3.4),), streams=((24, 40, 30), (24, 16, 22), (47, 34, 18)))]
    return [[storm(p) for p in row] for row in (idle, attack, hurt, defeat)]


def main() -> None:
    save("en_mirage_jelly", jelly_poses())
    save("en_prism_shark", shark_poses())
    save("en_storm_elemental", storm_poses())


if __name__ == "__main__":
    main()
