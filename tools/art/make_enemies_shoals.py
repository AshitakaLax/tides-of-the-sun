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
from ray_body import Body, render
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


# Coral Golem ---------------------------------------------------------------------------------------
# A piece of reef that stood up one night. It has fish in its shoulders, it likes everybody, and it hugs too hard.

G = (92, 72)
GROUND = 70
MID = 42  # where it stands
CORAL, HORN, FAN, SPONGE, KNOB = (RAMP[n] for n in ("star_coral", "polyp_cream", "polyp_violet", "polyp_teal", "polyp_gold"))


@dataclass
class Golem:
    move: Point = (0, 0)
    lean: float = 0  # degrees, forward
    low: float = 0  # how far it has sat down, 0 to 1
    breath: float = 0
    near: tuple[Point, Point] = ((9, 40), (12, 55))  # elbow and hand of the arm before its body
    far: tuple[Point, Point] = ((67, 40), (69, 54))
    face: str = "warm"
    peep: float = 0  # how far the fish looks out of its shoulder
    fish: tuple[tuple[float, float, int], ...] = ()  # the ones that swim around: x, y, 1 to the right
    flowers: float = 0  # how far they are open
    crumbs: tuple[Point, ...] = ()
    front: bool = False  # both arms lie before its chest


GOLEM_FACES = {
    "warm": "..kkk......kkk.\n.kkWWk....kkWWk\n.kkWWk....kkWWk\n.kkkkk....kkkkk\n..kkk......kkk.\n...............\n....k......k...\n.....kkkkkk....",
    "blink": "...............\n...............\n.k...k....k...k\n..kkk......kkk.\n...............\n...............\n....k......k...\n.....kkkkkk....",
    "glee": "..kkk......kkk.\n.kkWWk....kkWWk\n.kkWWk....kkWWk\n.kkkkk....kkkkk\n..kkk......kkk.\n....kkkkkkkk...\n....kmmmmmmk...\n.....kmmmmk....\n......kkkk.....",
    "bliss": "...............\n..kkk......kkk.\n.k...k....k...k\n...............\n...............\n.cc.k......k.cc\n.cc..kkkkkk..cc",
    "hurt": ".k..........k..\n..kk......kk...\n....k....k.....\n..kk......kk...\n.k..........k..\n......kkkk.....\n.....k....k....",
    "oh": "..kkk......kkk.\n.kWWkk....kWWkk\n.kWWkk....kWWkk\n.kkkkk....kkkkk\n..kkk......kkk.\n.......kk......\n......kmmk.....\n.......kk......",
    "sleep": "...............\n...............\n.k...k....k...k\n..kkk......kkk.\n...............\n.cc..k....k..cc\n.cc...kkkk...cc",
}
FISH = "..ooo...\n.owoow.o\nokwoowoo\noowoowoo\n.owoow.o\n..ooo..."
LITTLE_FISH = ".bb..b\nbkbbbb\n.bb..b"
ANEMONE = {1: "ppp\npyp\n.g.", 2: "p.p.p\n.pyp.\npyYyp\n.pyp.\np.g.p", 3: ".pp.pp.\npqqpqqp\npqyyyqp\n.pyYyp.\npqyyyqp\npqqpqqp\n.pp.pp."}


def mirrored(rows: str) -> str:
    return "\n".join(row[::-1] for row in rows.split("\n"))


def maze(mask: np.ndarray, at: Point, img: np.ndarray, color: str, fine: float = 1) -> None:
    """The winding furrows of brain coral. They move with the thing they are cut into."""
    yy, xx = grids((mask.shape[1], mask.shape[0]))
    x, y = (xx + 0.5 - at[0]) * fine, (yy + 0.5 - at[1]) * fine
    f = steady.sin(np.round(x * 0.62 + 1.5 * steady.sin(np.round(y * 0.5 + 0.7, 6)), 6)) + steady.sin(np.round(y * 0.7 + 1.5 * steady.sin(np.round(x * 0.42, 6)), 6))
    inner = mask & pixel.shift(mask, 1, 1) & pixel.shift(mask, -1, -1) & pixel.shift(mask, -2, -2)
    pixel.paint(img, inner & (np.abs(np.round(f, 6)) < 0.2), color)


def knob(at: Point, rx: float, ry: float, ramp: str, tilt: float = 0, fine: float = 1) -> np.ndarray:
    """A round lump of coral. Without `fine` it is smooth."""
    mask = oval(G, at, rx, ry, tilt)
    img = mass(mask, at, rx * 1.06, ry * 1.06, ramp, (0.3, 0.76, 1.06))
    if fine:
        maze(mask, at, img, RAMP[ramp][1], fine)
    return lined(img)


def twig(points: list[Point], wide: list[float], ramp: list[str]) -> np.ndarray:
    """A branch of staghorn with a pale tip."""
    line, widths = smooth(points, wide)
    mask = tube(G, line, widths)
    img = flat(mask, ramp[2])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), ramp[1])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), ramp[3])
    pixel.paint(img, mask & ball(G, line[-1], wide[-1] * 0.5 + 0.9), ramp[4])
    return lined(img)


def golem_arm(shoulder: Point, elbow: Point, hand: Point, dim: bool) -> list[np.ndarray]:
    """A thick branch, and at its end a lump with three blunt fingers."""
    line, widths = smooth([shoulder, elbow, hand], [11, 10, 12])
    mask = tube(G, line, widths)
    middle = ((shoulder[0] + hand[0]) / 2, (shoulder[1] + hand[1]) / 2)
    img = mass(mask, middle, 17, 22, "star_coral", (0.5, 0.9, 1.2) if dim else (0.34, 0.74, 1.2))
    for k in range(2, len(line) - 2, 3):  # polyps along it
        x, y = line[k]
        x += 2.4 if k % 2 else -2
        pixel.put(img, math.floor(x), math.floor(y), CORAL[3 if dim else 4])
        pixel.put(img, math.floor(x), math.floor(y) + 1, CORAL[1])
    way = math.degrees(float(steady.arctan2(hand[1] - elbow[1], hand[0] - elbow[0])))
    layers = [twig([hand, polar(hand, way + turn, 6), polar(hand, way + turn * 0.8, 9.4)], [6, 5.4, 4.4], CORAL) for turn in (-38, 0, 38)]
    return layers + [lined(img), knob(hand, 7.6, 7, "star_coral", way, 1.2)]


def golem(p: Golem) -> np.ndarray:
    drop = p.low * 13
    base = (MID + p.move[0], GROUND + p.move[1])
    up = lambda x, y: turned([(x - 38, y - GROUND + drop + (p.breath if y < 48 else 0))], base, p.lean)[0]
    yy, xx = grids(G)
    layers: list[np.ndarray] = []
    head = up(44, 27)
    # What grows on its back: a sea fan and three sponges.
    root = up(19, 26)
    ribs = [(a, 17 - abs(a + 113) * 0.07) for a in range(-168, -58, 14)]
    fan = np.zeros((G[1], G[0]), bool)
    for a, long in ribs:
        line, _ = smooth([root, polar(root, a + p.lean + 4, 9), polar(root, a + p.lean, long)], [2, 2, 2])
        fan |= tube(G, line, [1.7] * len(line))
    web = poly(G, [root] + [polar(root, a + p.lean, long - 1.4) for a, long in ribs])
    img = flat(web | fan, FAN[1])
    pixel.paint(img, web & ((xx + yy) % 3 == 0), FAN[0])
    pixel.paint(img, fan, FAN[2])
    pixel.paint(img, fan & ~pixel.shift(fan, 1, 1), FAN[3])
    layers.append(lined(img))
    for x, high, wide in ((57, 15, 6), (63, 10, 5.4), (52, 11, 5)):
        a, b = up(x, 30), up(x + (x - 55) * 0.3, 30 - high)
        mask = tube(G, [a, b], [wide - 1, wide])
        img = flat(mask, SPONGE[1])
        pixel.paint(img, mask & pixel.shift(mask, -2, 0), SPONGE[2])
        pixel.paint(img, mask & ~pixel.shift(mask, 1, 0), SPONGE[3])
        top = (b[0], b[1] - wide * 0.3)
        pixel.paint(img, oval(G, top, wide * 0.55, 1.7), SPONGE[3])
        pixel.paint(img, oval(G, top, wide * 0.3, 0.9), SPONGE[0])
        layers.append(lined(img))
    shoulders = up(19, 38), up(57, 36)
    hands = [tuple((q[0] + MID - 38 + p.move[0], q[1] + p.move[1]) if p.low else up(*q) for q in arm) for arm in (p.near, p.far)]
    if not p.front:
        layers += golem_arm(shoulders[1], *hands[1], True)
    # Feet: when it sits they come forward.
    for x in (51, 27):
        x += p.low * (7 if x > 38 else -4) + p.move[0] + MID - 38
        layers.append(knob((x, GROUND - 6), 9.6, 6.6, "star_coral", 0, 1.1))
        layers += [knob((x + (k - 1) * 5.4 + 1.6, GROUND - 2.8), 2.9, 2.5, "star_coral", 0, 0) for k in range(3)]
    # Its body, with a belly of golden brain coral and a few star polyps.
    mask = shaped(G, [up(x, y) for x, y in ((21, 30), (32, 23), (47, 23), (58, 31), (61, 45), (56, 60), (39, 64), (21, 60), (15, 45))])
    middle = up(36, 42)
    img = mass(mask, middle, 26, 25, "star_coral", (0.32, 0.72, 1.04))
    maze(mask, middle, img, CORAL[1], 0.8)
    layers.append(lined(img))
    layers.append(knob(up(43, 52), 10.6, 8.4, "polyp_gold", 0, 0.95))
    for x, y in ((25, 52), (29, 58), (58, 50)):
        q = up(x, y)
        layers.append(stamp(G, ".t.\ntTt\n.t.", {"t": SPONGE[2], "T": SPONGE[4]}, q[0] - 1.5, q[1] - 1.5))
    # Its head sits between its shoulders and carries a crown of staghorn.
    for x, y, tip, wide in ((36, 19, (30, 7), 4.4), (42, 17, (41, 4), 4.8), (50, 19, (55, 7.4), 4.4)):
        a, b = up(x, y), up(*tip)
        half = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        side = up((x + tip[0]) / 2 + (tip[0] - 42) * 0.55 + (2.6 if x == 42 else 0), (y + tip[1]) / 2 - 5)
        layers.append(twig([half, side], [2.8, 2.6], HORN))
        layers.append(twig([a, half, b], [wide, wide - 1, wide - 1.4], HORN))
    mask = shaped(G, [up(x, y) for x, y in ((29, 26), (33, 18), (44, 15.6), (55, 18.4), (59, 27), (56, 36), (44, 39), (32, 36))])
    img = mass(mask, head, 17, 14, "star_coral", (0.12, 0.42, 0.98))
    maze(mask & (yy < head[1] - 5.4), head, img, CORAL[2], 1.05)
    layers.append(lined(img))
    layers.append(stamp(G, GOLEM_FACES[p.face], {"k": EYE, "W": GOLD[4], "m": "#b2486e", "c": CORAL[2]}, head[0] - 5.4, head[1] - 3.4, line=False))
    if p.front:
        layers += golem_arm(shoulders[1], *hands[1], True)
    layers += golem_arm(shoulders[0], *hands[0], False)
    # The near shoulder: a lump of violet coral with holes in it, and somebody lives in the largest.
    at = up(18, 30)
    layers.append(knob((at[0] + 6, at[1] + 4), 6.4, 6, "polyp_violet", p.lean, 0.95))
    layers.append(knob(at, 10.4, 9.4, "polyp_violet", p.lean, 0.95))
    door = (at[0] + 4, at[1] - 2.6)
    img = pixel.new(*G)
    for x, y, rx, ry in ((door[0], door[1], 3.6, 3.2), (at[0] - 4.4, at[1] + 4, 1.9, 1.6), (at[0] + 1.4, at[1] + 5.4, 1.4, 1.2), (at[0] - 5.4, at[1] - 3.4, 1.3, 1.1)):
        hole = oval(G, (x, y), rx, ry)
        pixel.paint(img, pixel.shift(hole, 0, 1) | pixel.shift(hole, 1, 0), FAN[3])
        pixel.paint(img, hole, FAN[0])
    layers.append(img)
    if p.peep > -1:
        one = stamp(G, FISH, {"o": RAMP["polyp_orange"][2], "w": "#ffffff", "k": EYE}, door[0] - 5.4 - p.peep, door[1] - 3.2)
        one[(xx > door[0] + 0.4) & ~oval(G, door, 3.6, 3.2)] = 0
        layers.append(one)
    if p.flowers:
        look = 1 if p.flowers < 0.4 else 2 if p.flowers < 0.8 else 3
        for i, (x, y) in enumerate(((44, 13), (31, 18), (57, 19), (11, 33), (24, 23), (66, 36), (29, 56), (56, 55), (15, 52), (70, 56))):
            if look == 1 and i % 2:
                continue
            petals = (PINK, KNOB, HORN, SPONGE)[i % 4]
            rows = ANEMONE[look if i % 3 or look < 3 else 2]
            q, n = up(x, y), rows.index("\n")
            layers.append(stamp(G, rows, {"p": petals[2], "q": petals[3], "y": KNOB[2] if i % 4 != 1 else CORAL[2], "Y": KNOB[4], "g": SPONGE[1]}, q[0] - n / 2, q[1] - n / 2))
    for i, (x, y, way) in enumerate(p.fish):
        rows, ink = (FISH, {"o": RAMP["polyp_orange"][2], "w": "#ffffff", "k": EYE}) if i == 0 else (LITTLE_FISH, {"b": SKY[2] if i % 2 else KNOB[2], "k": EYE})
        layers.append(stamp(G, mirrored(rows) if way > 0 else rows, ink, x + MID - 38, y))
    for layer in layers:  # what has sunk lower than the ground is not to be seen
        layer[GROUND + 1:] = 0
    out = pixel.stack(layers, LINE)
    for i, (x, y) in enumerate(p.crumbs):
        x += MID - 38
        pixel.rect(out, round(x), round(y), 2, 2, (CORAL, HORN)[i % 2][3])
        pixel.put(out, round(x) + 1, round(y) + 1, (CORAL, HORN)[i % 2][1])
    return out


def golem_poses() -> list[list[np.ndarray]]:
    a = Golem()
    idle = [a, replace(a, breath=-0.6, peep=1, near=((9, 39), (12, 54))), replace(a, breath=-1.2, peep=2, near=((8, 39), (11, 53)), far=((68, 39), (70, 53))), replace(a, breath=-0.6, peep=1, face="blink", near=((9, 39), (12, 54)))]
    attack = [replace(a, lean=-5, near=((7, 32), (11, 16)), far=((70, 31), (72, 15)), face="glee", breath=-1, peep=1), replace(a, move=(5, 0), lean=9, near=((14, 47), (30, 55)), far=((70, 38), (72, 50)), face="glee", peep=0),
              replace(a, move=(5, 0), lean=5, near=((21, 53), (45, 52)), far=((64, 47), (46, 45)), front=True, face="bliss", peep=-1.4), replace(a, move=(2, 0), lean=1, near=((8, 40), (13, 55)), far=((67, 38), (72, 50)), face="oh", peep=1)]
    hurt = [replace(a, move=(0, 0), lean=-10, near=((9, 42), (9, 56)), far=((67, 33), (74, 44)), face="hurt", peep=-1.4, crumbs=((74, 18), (66, 9), (78, 30), (70, 24))), replace(a, move=(-1, 0), lean=-4, face="hurt", peep=0, crumbs=((76, 40), (72, 56)))]
    rest = replace(a, low=1, near=((9, 56), (9, 63)), far=((68, 55), (74, 63)))
    defeat = [replace(a, low=0.4, near=((8, 48), (10, 59)), far=((68, 47), (73, 58)), face="oh", peep=3, crumbs=((78, 40), (3, 36))), replace(rest, face="blink", peep=2, flowers=0.3), replace(rest, face="sleep", peep=-2, flowers=0.6, fish=((62, 12, 1), (4, 18, 0))),
              replace(rest, face="sleep", peep=-2, flowers=1, fish=((66, 8, 0), (3, 12, 1), (17, 4, 1), (76, 24, 0)))]
    return [[golem(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Gloam Fry -----------------------------------------------------------------------------------------
# A child of the great ray: a scrap of night with a bright hem. Somewhere below the dark it is silver.

N = (48, 38)
SILVER, RIM = [*RAMP["silver_ray"][:4], SPARKLE], RAMP["gloam_rim"]
LINE[pixel.rgb(SILVER[3])] = SILVER[0]


@dataclass
class Fry:
    body: Body
    eye: str = "keen"
    bare: float = 0  # how much of the dark has come off, from its nose backward
    flakes: tuple[tuple[float, float, int], ...] = ()
    glints: tuple[Point, ...] = ()


FRY_EYES = {"keen": ("LL.\nWLL\nLLL", ".LL\nLWL\nLLL"), "wide": ("LLL\nWWL\nLLL", "LLL\nWWL\nLLL"), "shut": ("...\nL.L\n.L.", "...\nL.L\n.L."), "hurt": ("L..\n.L.\nL..", "..L\n.L.\n..L"), "glad": (".L.\nL.L\n...", ".L.\nL.L\n...")}
FLAKES = ("dd.\nddd\n.dd", ".d\ndd\nd.", "ddd\n.d.", "d")


def fry(p: Fry, size: Size = N) -> np.ndarray:
    b = p.body
    seen = render(b, size, 0.8)
    yy, xx = grids(size)
    img = pixel.new(*size)
    light = np.round(seen.light + (((xx + yy) % 2) - 0.5) * 0.04, 6)
    for level, shade in ((-9, 1), (0.6, 2), (0.86, 3)):  # darker than any night around it
        pixel.paint(img, seen.mask & (light > level), INK[shade])
    pixel.paint(img, seen.edge & seen.mask, RIM[2])
    pixel.paint(img, seen.edge & seen.mask & ((seen.light > 0.2) | (np.abs(seen.span) > 0.7)), RIM[3])
    if p.bare:
        bare = seen.mask & (np.round(seen.chord + 0.16 * steady.sin(seen.span * 21) + 0.1 * steady.sin(seen.span * 47), 6) < p.bare * 1.3) & ((seen.part != 4) | (p.bare > 0.8))
        for level, shade in ((-9, 1), (0.1, 2), (0.52, 3)):
            pixel.paint(img, bare & (light > level), SILVER[shade])
        mantle = bare & (seen.part == 1) & (np.abs(seen.span) < 0.72) & (seen.chord > 0.34) & (seen.chord < 0.86)
        pixel.paint(img, mantle, SILVER[1])  # its back is the color of evening, as on the great one
        pixel.paint(img, mantle & (light > 0.6), SILVER[2])
        pixel.paint(img, bare & seen.edge & (seen.light > 0.2), SILVER[4])
    img = pixel.outline(img, LINE)
    silver = p.bare > 0.4
    ink = {"L": EYE if silver else GOLD[3], "G": EYE if silver else GOLD[2], "W": "#ffffff"}
    for side, rows in zip((1, -1), FRY_EYES[p.eye]):
        x, y, _ = (float(v) for v in seen.place(12.0, side * 11.5, 5.0))
        if b.size < 0.26:
            pixel.grid(img, math.floor(x - 0.5), math.floor(y - 0.5), "W\nL" if p.eye != "glad" else "L", ink)
        else:
            pixel.grid(img, math.floor(x - 1), math.floor(y - 1), rows, ink)
    for x, y, look in p.flakes:
        pixel.over(img, pixel.stack([stamp(size, FLAKES[look], {"d": INK[2]}, x, y)], LINE))
    sparks(img, p.glints, "silver_ray")
    return img


def fry_poses() -> list[list[np.ndarray]]:
    b = Body(at=(25, 21), yaw=-62, pitch=6, lift=40, left=(14, 24), right=(14, 24), size=0.34, long=34, horns=(5, 0), tail=(0, 8))
    a = Fry(b)
    flap = lambda root, curl, **k: replace(b, left=(root, curl), right=(root, curl), **k)
    idle = [replace(a, body=flap(26, 24, at=(25, 23)), flakes=((5, 22, 3),)), replace(a, body=flap(8, 6, at=(25, 20), tail=(4, 4))), replace(a, body=flap(-14, -26, at=(25, 18.6), tail=(6, 0)), flakes=((3, 26, 3),)), replace(a, body=flap(4, 22, at=(25, 20), tail=(3, 4)), eye="shut")]
    attack = [replace(a, body=flap(48, 34, at=(21, 23), pitch=24, yaw=-64)), replace(a, body=flap(-4, -10, at=(26, 18), pitch=-14, yaw=-44, long=40), eye="wide", flakes=((2, 12, 2), (6, 27, 1))), replace(a, body=flap(-26, -60, at=(29, 17), pitch=-20, yaw=-52), eye="wide", flakes=((4, 9, 3), (8, 25, 2))),
              replace(a, body=flap(10, 14, at=(26, 20)))]
    hurt = [replace(a, body=flap(30, 40, at=(22, 21), pitch=20, roll=-16, yaw=-66), eye="hurt", flakes=((41, 8, 0), (43, 20, 1), (39, 29, 2))), replace(a, body=flap(14, 24, at=(24, 21), roll=-8), eye="hurt", flakes=((42, 27, 2),))]
    defeat = [replace(a, body=flap(20, 20, at=(25, 19), pitch=8), eye="shut", bare=0.5, flakes=((8, 29, 0), (37, 28, 1), (24, 33, 2))), replace(a, body=flap(-6, -16, at=(25, 16), pitch=8), eye="glad", bare=1, flakes=((6, 33, 2), (19, 34, 2), (36, 33, 2)), glints=((42, 8), (7, 10))),
              replace(a, body=flap(24, 20, at=(20, 17), yaw=-128, pitch=6, size=0.28), eye="glad", bare=1, glints=((36, 20), (31, 28), (42, 12))), replace(a, body=flap(-4, -10, at=(12, 9), yaw=-134, pitch=10, size=0.2, long=30), eye="glad", bare=1, glints=((25, 15), (34, 22), (41, 30)))]
    return [[fry(p) for p in row] for row in (idle, attack, hurt, defeat)]


# On the map ----------------------------------------------------------------------------------------

F = (24, 24)


def small(parts: list[tuple[str, dict[str, str], float, float]]) -> np.ndarray:
    return pixel.stack([stamp(F, rows, ink, x, y) for rows, ink, x, y in parts], LINE)


BELL_SMALL = """
....GGGGGgg....
..GWGvvvvGggg..
.GWGGGGGGGGggd.
.GGcccccccccgd.
GGcckccccckccgd
GGcckccckcccggd
GGqcccccccqccgd
.GgGccccccggdd."""[1:]
SHARK_SMALL = """
.........vv..........
.........vvl.........
........vvlll........
......gglllyyyy......
....lllwllyyyylll....
.lllllwwllllywkwll...
llvvvllppllllkkwmmm..
.bvvvvppppllllllmm...
...bbbpppplbbbbb.....
.......pp...bb.......
......pp............."""[1:]
CLOUD_SMALL = """
....cC......
...cC.c.....
...cc.......
.cccCCccc...
ccCllllccc..
cClhhhhhlcc.
clhkhhkhlcc.
cChkhhkhlcc.
cclhhohhlcc.
.cclllllcd..
..ccdddcd..."""[1:]
REEF_SMALL = """
.......h..h..h......
...t...hh.h.hh......
...tt...hhhhh..s.s..
..ttt.rrRRRRrr.s.s..
.ttt.rRRRRRRRRrsss..
.vVVvRkkRRRkkRrrr...
vVoovRkkRRRkkRrrrr..
vowovRRRRRRRRRrrrr..
vVoovrRkRRRkRrrdrr..
.vvv.rrRkkkRrrrdrr..
rRr.rrgGGGGgrrr.dr..
RRr.rgGgGGgGgrr.rr..
rRr.rgGGgGGggrd.rrd.
rrrr.rgggggrrd.rrrr.
.rrr.rrrrrrrrd..rrd.
....rRrrddrRrrd.....
....rrrd..rrrrd....."""[1:]


def small_ones() -> dict[str, list[np.ndarray]]:
    out: dict[str, list[np.ndarray]] = {}
    ink = {"G": GLOW[3], "g": GLOW[2], "d": GLOW[1], "W": "#ffffff", "v": VIOLET[2], "c": WARM, "k": EYE, "q": PINK[2], "f": FRILL[2], "F": FRILL[3], "p": PINK[2], "y": BEAD}
    legs = ("g....v.f..p.v..g\ng....v.ff.p.v..g\n.g..y..f..p..y.g\n.g.....f..pp..g.\ng......f.....g..", ".g...v.f.p..v.g.\n.g..v..ff.p.v.g.\ng...y..f..p.y..g\ng......f.pp....g\n.g.....f......g.",
            ".g..v..f.p..v.g.\ng...v.ff.pp.v..g\ng...y..f..p.y..g\n.g.....f..p...g.\n.......f........", "g...v..f..p..v.g\n.g..v..ff.p..v.g\n.g...y.f.pp.y.g.\ng......f..p...g.\ng......f.......g")
    rows = BELL_SMALL.replace("cckccckcccggd", "cckccccckccgd")
    out["mirage_jelly"] = [small([(legs[i], ink, 4, 13 + bob), ("FffFfffFfffFfffF\nf.ff.fff.fff.ff.", ink, 4, 11 + bob), ("\n".join(row.replace("k", "c") if k == 4 else row for k, row in enumerate(rows.split("\n"))) if i == 3 else rows, ink, 4, 3 + bob)]) for i, bob in enumerate((1, 0, -1, 0))]
    ink = {"l": GLASS[3], "b": GLASS[1], "w": SPARKLE, "k": EYE, "v": TINT["v"], "p": TINT["p"], "y": TINT["g"], "m": TINT["m"], "g": GLASS[2]}
    tails = ("b..\nlb.\n.lb\n.bb\nbb.\nb..", ".b.\n.lb\n.lb\nbb.\nb..", "..b\n.lb\n.lb\n.bb\n.bb\n..b", ".b.\n.lb\n.lb\n.bb\nbb.\nb..")
    out["prism_shark"] = []
    for i, bob in enumerate((0, 0, -1, -1)):
        img = small([(tails[i], ink, 1, 9 + bob), (SHARK_SMALL, ink, 2, 5 + bob)])
        for k, color in enumerate(("#ff9fc4", "#ffe08a", "#8ff0d8")):  # the little rainbow that swims along below it
            pixel.rect(img, 7 + i % 2 - k, 20 + k, 5, 1, color)
        out["prism_shark"].append(img)
    ink = {"c": CLOUD[2], "C": CLOUD[3], "d": CLOUD[1], "l": VIOLET[2], "h": VIOLET[4], "k": EYE, "o": "#d0628e", "s": SKY[2], "S": SKY[4], "D": SKY[1]}
    loops = (("ssS.\ns..s\nS..s\n.s.s\n..ss", 0), ("sSs.\ns..s\ns..s\n.S.s\n..ss", -1))
    whirl = ("sSSsssss\n.DDDDDD.\n.ssSSss.\n..DDDD..\n..Ssss..\n...DD...\n...sS...", "ssSSssss\n.DDDDDD.\n.sssSSs.\n..DDDD..\n...sSs..\n...DD...\n..Ss....", "sssSSsss\n.DDDDDD.\n.Sssss..\n..DDDD..\n..ssSs..\n...DD...\n...Ss...", "ssssSSss\n.DDDDDD.\n.sSSsss.\n..DDDD..\n.ssss...\n...DD...\n....sS..")
    out["storm_elemental"] = []
    for i, bob in enumerate((1, 0, 0, 1)):
        rows, dy = loops[i // 2]
        out["storm_elemental"].append(small([(rows, ink, 1, 5 + bob + dy), (mirrored(rows), ink, 18, 5 + bob + dy), (whirl[i], ink, 8, 14 + bob), (CLOUD_SMALL, ink, 6, 2 + bob)]))
    ink = {"r": CORAL[2], "R": CORAL[3], "d": CORAL[1], "h": HORN[3], "t": FAN[2], "v": FAN[2], "V": FAN[3], "o": RAMP["polyp_orange"][2], "w": "#ffffff", "k": EYE, "g": KNOB[2], "G": KNOB[3], "s": SPONGE[2]}
    out["coral_golem"] = []
    for i, bob in enumerate((1, 0, 0, 1)):
        rows = REEF_SMALL.split("\n")
        if i == 3:  # it blinks
            rows = [row.replace("kkRRRkk", "RRRRRRR") if k == 5 else row for k, row in enumerate(rows)]
        if bob:  # its feet stay where they are while it breathes
            rows = rows[:14] + rows[15:]
        out["coral_golem"].append(small([("\n".join(rows), ink, 2, 5 + bob)]))
    b = Body(at=(12.5, 11), yaw=-62, pitch=6, lift=40, size=0.18, long=34, horns=(5, 0), tail=(0, 8))
    wings = ((26, 24), (8, 6), (-14, -26), (4, 22))
    out["gloam_fry"] = [fry(Fry(replace(b, left=w, right=w, at=(12, 14 - i % 3))), F) for i, w in enumerate(wings)]
    return out


def main() -> None:
    save("en_mirage_jelly", jelly_poses())
    save("en_prism_shark", shark_poses())
    save("en_storm_elemental", storm_poses())
    save("en_coral_golem", golem_poses())
    save("en_gloam_fry", fry_poses())
    for name, frames in small_ones().items():
        save(f"field_en_{name}", [frames])


if __name__ == "__main__":
    main()
