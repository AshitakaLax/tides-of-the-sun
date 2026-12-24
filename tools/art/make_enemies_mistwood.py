"""The five small enemies of Mistwood Isle, in battle and on the map.

None of them is wicked. The golem would rather sleep, the beetles are charged and cannot help it, the frog
wants an audience, the snake is a cable with ideas, and the attendant only wants everybody to queue. They stand
on the left and face right. Battle rows are idle, attack, hurt and defeat, and nobody dies in the last one.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, RAMP, ball, bulk, flat, lined, poly, polar, sparks, stamp, tube, turned
from growth import along, carve, crack, flower, leaf, mass, moss_on, smooth, strand, tufts
from rig import Point, Rig

STONE, MOSS, FERN, VINE, AMBER, CYAN, ORCHID = (RAMP[n] for n in ("temple_stone", "mossy", "fern", "vine_thick", "amber_glow", "cable_cyan", "orchid"))
INK = "#1d1a30"


def save(name: str, rows: list[list[np.ndarray]]) -> None:
    h, w = rows[0][0].shape[:2]
    pixel.save(pixel.sheet(rows, 4), f"enemies/{name}.png")
    if not name.startswith("field_"):
        (pixel.ASSETS / f"enemies/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


def rounded(size: tuple[int, int], points: list[Point]) -> np.ndarray:
    """A soft closed outline through a few points."""
    n = len(points)
    line, _ = smooth([points[-2], points[-1], *points, points[0], points[1]], [1] * (n + 4), 5)
    return poly(size, line[10:-10])


def on(mask: np.ndarray, layer: np.ndarray) -> np.ndarray:
    """Only what lies on the mask."""
    out = layer.copy()
    out[~mask] = 0
    return out


def flying(out: np.ndarray, leaves: tuple[tuple[float, float, float], ...], ramp: str = "fern") -> None:
    size = (out.shape[1], out.shape[0])
    for i, (x, y, a) in enumerate(leaves):
        pixel.over(out, pixel.stack([leaf(size, (x, y), a, 6.4 - i % 2, 4.2, ramp if i % 3 else "mossy")], LINE))


# Vine-Golem ----------------------------------------------------------------------------------------
# A heap of vines and moss that has grown around one stone of the temple. The stone has its face, and a snail
# has slept on its back for so long that neither of them remembers how that began.

G = (72, 60)
SNAIL = """
..kkk..k.k
.kpppk.s.s
kpooopksss
kpokopksEs
koppopksss
.koooossss
sssssssss.
"""
SNAIL_INK = {"k": RAMP["amber"][0], "o": RAMP["amber"][2], "p": RAMP["amber"][3], "s": RAMP["cream"][3], "E": RAMP["amber"][0]}
GOLEM_EYES = {"sleepy": "DDDDD\nDAWAD\n.DDD.", "shut": ".....\nD...D\n.DDD.", "awake": "DDDDD\nAWWAD\nAWWAD\n.DDD.", "tight": "DD...\n..DDD\nDD..."}
GOLEM_MOUTHS = {"line": ".DDDD.\n......", "yawn": ".DDDD.\nDKKKKD\nDKKKKD\n.DDDD.", "small": "..DD..", "grin": "D....D\n.DDDD."}


@dataclass
class Golem:
    move: Point = (0, 0)
    squash: float = 0  # pixels taken from its height
    face: Point = (0, 0)
    tilt: float = 0
    eye: str = "sleepy"
    mouth: str = "line"
    near: tuple[Point, Point] = ((9, 40), (13, 53))
    far: tuple[Point, Point] = ((57, 38), (56, 53))
    snail: Point | None = (0, 0)
    leaves: tuple[tuple[float, float, float], ...] = ()
    dust: tuple[tuple[float, float, float], ...] = ()


def slab(at: Point, tilt: float, eye: str, mouth: str) -> np.ndarray:
    """The stone: a corner is broken off, and a wave is cut into its brow."""
    go = lambda points: turned(points, at, tilt)
    mask = poly(G, go([(-11, -9), (-9, -11), (8, -11), (11.4, -7), (11.4, 7), (9, 10), (-9, 10), (-11, 8)]))
    img = mass(mask, at, 17, 16, "temple_stone", (0.34, 0.74, 1.06))
    crack(img, mask, go([(3, -11), (4, -7), (8, -6)]), "temple_stone")
    x, y = at
    carve(img, mask, ".xx...xx..\nx..x.x..x.\n....x....x", x - 8, y - 10, "temple_stone")
    ink = {"D": STONE[0], "A": AMBER[2], "W": AMBER[4], "K": "#2a1c2a"}
    lift = 2 * steady.sin(math.radians(tilt))
    for dx, way in ((-7, -1), (3, 1)):
        rows = GOLEM_EYES[eye]
        if eye == "tight" and way < 0:
            rows = "\n".join(r[::-1] for r in rows.split("\n"))
        pixel.grid(img, round(x + dx), round(y - 3 + way * lift * 2), rows, ink)
    pixel.grid(img, round(x - 3), round(y + 4), GOLEM_MOUTHS[mouth], ink)
    moss_on(img, mask, [(*go([(-9, -9)])[0], 4), (*go([(10, 9)])[0], 3)])
    return lined(img)


def golem(p: Golem) -> np.ndarray:
    # The numbers of the poses leave no room on the left for a falling golem.
    side = lambda spots: tuple((x + 4, *rest) for x, *rest in spots)
    p = replace(p, move=(p.move[0] + 4, p.move[1]), near=side(p.near), far=side(p.far), leaves=side(p.leaves), dust=side(p.dust))
    q = p.squash
    low = lambda x, y: (x + p.move[0], y + p.move[1] + q * (54 - y) / 40)
    layers = []

    def limb(shoulder: Point, joint: Point, fist: Point, far: bool) -> None:
        points = [low(*shoulder), joint, fist]
        layers.append(strand(G, points, [11, 10, 8], "jungle" if far else "vine_thick", "twist", offset=3))
        layers.append(strand(G, [(x + 3, y - 1) for x, y in points], [3.4, 3.4, 3], "root_bark"))
        knot = ball(G, fist, 6.6) & (np.arange(G[1])[:, None] < G[1] - 1)
        for a in (150, 100, 30):
            layers.append(leaf(G, polar(fist, a, 3), a, 9, 5.4, "jungle" if far else "fern"))
        layers.append(lined(tufts(knot, fist, 8, 8, "fern" if far else "mossy", 4, 3, 0.2 if far else 0)))

    limb((46, 26), *p.far, True)
    for x, y, a, ramp in ((14, 18, -140, "fern"), (24, 11, -112, "vine_thick"), (36, 11, -70, "fern"), (10, 24, -160, "vine_thick"), (47, 15, -42, "vine_thick")):
        layers.append(leaf(G, low(x, y), a, 11, 7, ramp))
    body = rounded(G, [low(*c) for c in ((6, 40), (8, 24), (17, 13), (30, 9), (42, 13), (51, 24), (54, 40), (52, 52), (40, 57.6), (20, 57.6), (8, 52))]) & (np.arange(G[1])[:, None] < G[1] - 1)
    layers.append(lined(tufts(body, low(28, 34), 27, 27 - q * 0.5, "mossy", 6, 1)))
    # Vines run over the moss.
    for points, widths, ramp in (([(4, 46), (18, 50), (34, 47), (53, 52)], [5, 7, 7, 5], "vine_thick"), ([(8, 30), (18, 38), (30, 42), (50, 44)], [5, 6.4, 6.4, 4.6], "vine_thick"), ([(12, 20), (20, 26), (26, 36), (24, 50), (17, 57)], [3, 4, 4, 4, 3], "root_bark")):
        layers.append(strand(G, [low(*c) for c in points], widths, ramp, "twist" if ramp != "root_bark" else "bark", tuck=(4, 4)))
    for x, y, a in ((14, 47, 60), (40, 48, 110), (30, 41, 70), (47, 43, 40)):
        layers.append(leaf(G, low(x, y), a, 8, 5, "fern"))
    at = low(38, 30)
    layers.append(slab((at[0] + p.face[0], at[1] + p.face[1]), p.tilt, p.eye, p.mouth))
    # A fringe of moss hangs over the stone.
    fringe = np.zeros((G[1], G[0]), bool)
    for k, long in enumerate((6, 8, 6, 5, 7, 5)):
        x, y = low(25 + k * 5, 17)
        fringe |= tube(G, [(x + p.face[0] * 0.5, y + p.face[1] * 0.5), (x + p.face[0] * 0.6 + p.tilt * 0.05, y + p.face[1] * 0.5 + long)], [7, 2.4])
    layers.append(lined(tufts(fringe, low(34, 20), 22, 14, "mossy", 4.4, 2, -0.08)))
    limb((17, 25), *p.near, False)
    if p.snail is not None:
        x, y = low(17 + p.snail[0], 8.4 + p.snail[1])
        layers.append(stamp(G, SNAIL, SNAIL_INK, x - 5, y - 2))
    out = pixel.stack(layers, LINE)
    bud = low(9, 27)
    flower(out, *bud, "open")
    puffs(out, p.dust)
    flying(out, p.leaves)
    return out


def puffs(out: np.ndarray, spots: tuple[tuple[float, float, float], ...]) -> None:
    """Little clouds of dust along the ground."""
    size = (out.shape[1], out.shape[0])
    rock = RAMP["rock"]
    for x, y, r in spots:
        mask = (ball(size, (x, y), r) | ball(size, (x + r, y + r * 0.3), r * 0.7) | ball(size, (x - r, y + r * 0.3), r * 0.6)) & (np.arange(size[1])[:, None] < size[1] - 1)
        pixel.paint(out, pixel.grow(mask) & ~mask & (out[..., 3] == 0), rock[1])
        pixel.paint(out, mask, rock[3])
        pixel.paint(out, mask & ~pixel.shift(mask, -1, -1), rock[2])
        pixel.paint(out, ball(size, (x - r * 0.2, y - r * 0.2), r * 0.45), rock[4])


def pile(eye: str, i: int) -> np.ndarray:
    """All it is in the end: a heap of leaves, a stone that sleeps on it, and the snail on top."""
    layers = []
    heap = rounded(G, [(8, 58), (10, 50), (18, 43), (30, 40), (44, 41), (56, 46), (63, 53), (64, 58), (36, 59.4)]) & (np.arange(G[1])[:, None] < G[1] - 1)
    for x, y, a, ramp in ((12, 49, -150, "fern"), (59, 49, -30, "vine_thick"), (22, 43, -120, "vine_thick"), (52, 44, -56, "fern")):
        layers.append(leaf(G, (x, y), a, 11, 7, ramp))
    layers.append(lined(tufts(heap, (34, 53), 34, 17, "mossy", 5.6, 1)))
    for x, y, a, ramp in ((17, 50, 20, "fern"), (28, 55, 160, "vine_thick"), (48, 54, 24, "fern"), (57, 54, 150, "vine_thick"), (40, 56, -10, "fern"), (12, 55, 10, "vine_thick")):
        layers.append(leaf(G, (x, y), a, 10, 6, ramp))
    layers.append(slab((37, 39 + (0 if i else -2)), 7, eye, "small" if i else "yawn"))
    layers.append(strand(G, [(24, 53), (36, 50), (51, 52)], [4, 6, 4], "vine_thick", "twist"))
    layers.append(stamp(G, SNAIL, SNAIL_INK, 32, 22 + (0 if i else -3)))
    out = pixel.stack(layers, LINE)
    flower(out, 16, 46, "open")
    if i:
        flower(out, 54, 49, "small")
    return out


def golem_poses() -> list[list[np.ndarray]]:
    a = Golem()
    idle = [a, replace(a, squash=1, face=(0, 0.6)), replace(a, squash=2, face=(0, 1.4), eye="shut", mouth="yawn", snail=(0, 0.4)), replace(a, squash=1, face=(0, 0.6), eye="shut")]
    # It stands up with a sigh, lets itself fall, and lies there for a moment. It rather likes that part.
    attack = [replace(a, move=(-2, 2), squash=-3, face=(-1, -2), tilt=-9, eye="awake", mouth="grin", near=((8, 22), (12, 10)), far=((52, 20), (53, 9)), snail=(1, -1)),
              replace(a, move=(4, 3), squash=4, face=(5, 3), tilt=8, eye="awake", mouth="yawn", near=((28, 22), (45, 13)), far=((55, 26), (56, 15)), snail=(-2, -4), leaves=((8, 10, 200), (18, 2, 250))),
              replace(a, move=(6, 0), squash=17, face=(5, 5), tilt=5, eye="shut", mouth="line", near=((36, 50), (55, 52)), far=((58, 44), (57, 50)), snail=(-2, -7), dust=((57, 55, 4), (46, 57, 3), (6, 55, 3.4)), leaves=((10, 20, 210), (56, 34, 330), (30, 12, 260))),
              replace(a, move=(2, 0), squash=7, face=(2, 3), eye="sleepy", near=((22, 48), (30, 53)), snail=(0, 0))]
    hurt = [replace(a, move=(-3, 0), face=(-3, -2), tilt=-13, eye="tight", mouth="yawn", near=((7, 34), (9, 47)), far=((54, 32), (56, 44)), snail=(-1, -4), leaves=((52, 12, 320), (58, 22, 10), (47, 5, 280), (4, 14, 200))),
            replace(a, move=(-1, 0), face=(-1, 0), tilt=-5, eye="tight", near=((7, 38), (10, 51)), leaves=((58, 32, 30), (54, 18, 350)))]
    defeat = [golem(replace(a, move=(-2, 1), face=(-1, -2), tilt=-8, eye="awake", mouth="yawn", near=((7, 34), (8, 49)), far=((54, 34), (56, 48)), snail=(0, -3), leaves=((50, 8, 300), (6, 12, 220)))),
              golem(replace(a, move=(0, 1), squash=13, face=(-3, 1), tilt=10, eye="sleepy", mouth="yawn", near=((8, 48), (6, 54)), far=((56, 46), (58, 54)), snail=(4, -6), leaves=((50, 14, 300), (8, 18, 220), (58, 28, 20), (30, 4, 260), (18, 10, 130)))),
              pile("sleepy", 0), pile("shut", 1)]
    return [[golem(p) for p in row] for row in (idle, attack, hurt)] + [defeat]


# Static-Charged Beetle -----------------------------------------------------------------------------
# As shiny as a new coin and just as proud of it. It has rubbed against a cable, and now its horns crackle.

B = (54, 42)
SHELL, SHEEN, GOLD = RAMP["beetle"], RAMP["beetle_sheen"], RAMP["brass"]
BOLT = [CYAN[1], CYAN[3], CYAN[4]]


@dataclass
class Beetle:
    move: Point = (0, 0)
    tilt: float = 0
    legs: int = 0  # which feet are off the ground
    wings: float = 0  # how far its wing cases are open, in degrees
    charge: int = 1  # lit spots on its back
    arc: int = 0  # the shape of the spark between its horns, 0 for none
    eye: str = "open"
    air: bool = False
    left: bool = False
    sparks: tuple[Point, ...] = ()
    dust: tuple[tuple[float, float, float], ...] = ()


def bolt(out: np.ndarray, a: Point, b: Point, shape: int, wide: float = 1) -> None:
    """A small zigzag of lightning."""
    size = (out.shape[1], out.shape[0])
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.sqrt(dx * dx + dy * dy) or 1
    kinks = {1: (0, 2.4, -2, 0), 2: (0, -2.6, 1.6, 0), 3: (0, 1.8, 2.4, 0), 4: (0, -1.6, -2.8, 0)}[shape]
    line = [(a[0] + dx * k / 3 - dy / n * off, a[1] + dy * k / 3 + dx / n * off) for k, off in enumerate(kinks)]
    mask = tube(size, line, [wide] * 4)
    pixel.paint(out, pixel.grow(mask) & (out[..., 3] == 0), BOLT[0])
    pixel.paint(out, mask, BOLT[1])
    for x, y in (line[0], line[-1], line[1]):
        pixel.put(out, math.floor(x), math.floor(y), BOLT[2])


def beetle(p: Beetle) -> np.ndarray:
    middle = (19, 24)

    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - middle[0], y - middle[1])], middle, p.tilt)
        qx += p.move[0] + 5
        return (B[0] - qx if p.left else qx), qy + p.move[1] + 6

    ground = B[1] - 1.6
    layers = []

    def leg(i: int, far: bool) -> None:
        hip = at((8, 16, 25)[i] + far * 2, 27)
        up = (i + far) % 2 == p.legs - 1
        foot = at((3.4, 15, 29)[i] + far * 3 + (2 if up else 0), 34)
        foot = (foot[0], min(foot[1] + 3, B[1] - 6)) if p.air else (foot[0], ground - (2.4 if up else 0) - far)
        side = (1 if i == 2 else -1) * (-1 if p.left else 1)
        knee = ((hip[0] + foot[0]) / 2 + side * 2.6, (hip[1] + foot[1]) / 2 - 2)
        layers.append(lined(flat(tube(B, [hip, knee, foot], [2.6, 2.2, 1.6]), SHELL[1 if far else 2])))

    for i in range(3):
        leg(i, True)
    if p.wings > 12:  # thin wings under the raised cases
        for a, long in ((-176 + p.wings * 0.8, 20), (-186 + p.wings * 0.4, 22)):
            layers.append(leaf(B, at(23, 21), a + p.tilt, long, 8, "cable_cyan", vein=True))
    belly = rounded(B, [at(*c) for c in ((6, 26), (17, 23), (30, 25), (28, 30), (17, 31.4), (8, 30))])
    layers.append(lined(bulk(belly, SHEEN, deep=1, lit=0, glint=False)))
    # Head, horns and the neck plate.
    hx, hy = at(33, 24)
    way = -1 if p.left else 1

    def horn(points: list[Point], far: bool) -> None:
        line = [at(*c) for c in points]
        ramp = SHEEN if not far else [SHEEN[0], SHEEN[0], SHEEN[1], SHEEN[2]]
        mask = tube(B, *smooth(line, [3.6, 3, 2.6, 1.6][: len(line)]))
        layers.append(lined(bulk(mask, ramp, deep=1, lit=1, glint=False)))
        layers.append(lined(flat(ball(B, line[-1], 1.5), GOLD[3])))

    horn([(31, 20), (27.4, 15), (26.4, 9), (28.6, 4.6)], True)
    skull = ball(B, (hx, hy), 5.6)
    layers.append(lined(bulk(skull, SHELL, deep=2, lit=1)))
    horn([(35.6, 21), (40, 17.4), (41.4, 12), (39.6, 7)], False)
    jaw = [at(36.6, 27.4), at(39, 28.8)]
    layers.append(lined(flat(tube(B, jaw, [2.2, 1.6]), GOLD[2])))
    ex, ey = at(34.4, 23.2)
    if p.eye == "open":
        img = flat(ball(B, (ex, ey), 3.1), "#fdfbf2")
        pixel.paint(img, ball(B, (ex + way * 0.7, ey + 0.2), 1.7), INK)
        pixel.put(img, math.floor(ex + way * 0.7 - 0.6), math.floor(ey - 0.8), "#ffffff")
        layers.append(lined(img))
    else:
        layers.append(stamp(B, "D..\n.DD\nD.." if not p.left else "..D\nDD.\n..D", {"D": SHELL[4]}, ex - 1.4, ey - 1.4, line=False))
    plate = rounded(B, [at(*c) for c in ((23, 16.4), (27, 17), (30, 21), (30, 27), (26, 28.4), (23, 24))])
    layers.append(lined(bulk(plate, SHEEN, deep=1, lit=1)))
    # The wing cases: near and far. Opened, they turn upward around the neck.
    hinge = at(25, 18)
    dome = ((3, 27), (3.4, 21), (7, 14.6), (14.6, 11.6), (21.6, 13.4), (25.6, 19), (26, 26.6), (15, 28.6))
    for far in ((True, False) if p.wings else (False,)):
        turn = (p.wings * (0.62 if far else 1)) * (-1 if p.left else 1)
        points = turned([(x - hinge[0], y - hinge[1]) for x, y in (at(*c) for c in dome)], hinge, turn)
        case = rounded(B, points)
        centre = (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points))
        img = mass(case, centre, 14, 11, "beetle", (0.42, 0.9, 1.16))
        if far:
            img = flat(case, SHELL[1])
        else:
            rim = case & ~pixel.shift(case, 0, -3) & ~pixel.shift(case, -way, -3)  # a violet sheen along its lower edge
            pixel.paint(img, rim, SHEEN[1])
            pixel.paint(img, rim & ~pixel.shift(case, 0, -2), SHEEN[2])
            gleam = turned([(x - hinge[0], y - hinge[1]) for x, y in (at(7.4, 17.6), at(10, 15), at(13.6, 13.8))], hinge, turn)
            pixel.paint(img, tube(B, gleam, [1.4, 1.8, 1.4]) & case, SHELL[4])
            for k, (x, y) in enumerate(((20.6, 20.6), (14.4, 20), (8.4, 21.6))):
                (sx, sy), = turned([(c[0] - hinge[0], c[1] - hinge[1]) for c in (at(x, y),)], hinge, turn)
                lit = k < p.charge
                pixel.paint(img, ball(B, (sx, sy), 2.3) & case, SHELL[0] if not lit else CYAN[1])
                pixel.paint(img, ball(B, (sx, sy), 1.5) & case, SHELL[1] if not lit else CYAN[3])
        layers.append(lined(img))
    for i in range(3):
        leg(i, False)
    out = pixel.stack(layers, LINE)
    if p.arc:  # it runs from horn to horn
        a, b = at(29.6, 4.6), at(38.6, 7)
        bolt(out, a, b, p.arc)
        for k, (x, y) in enumerate(((a[0] - way * 2, a[1] - 3), (b[0] + way * 3, b[1] - 2), ((a[0] + b[0]) / 2, a[1] - 4))):
            if (k + p.arc) % 3:
                pixel.put(out, round(x), round(y), BOLT[1])
    sparks(out, tuple((x + 5, y + 6) for x, y in p.sparks), "cable_cyan")
    puffs(out, tuple((x + 5, y + 6, r) for x, y, r in p.dust))
    return out


def upside_down(i: int) -> np.ndarray:
    """On its back, all six legs in the air. It looks more surprised than hurt."""
    layers = []
    rock = (-3, 3)[i % 2]
    c = (24, 31)
    go = lambda points: turned([(x - 19, y - 25) for x, y in points], c, rock)
    shell = rounded(B, go([(4, 22), (8, 20), (30, 20), (33, 23), (30, 30), (24, 34), (14, 34), (7, 30)])) & (np.arange(B[1])[:, None] < B[1] - 1)
    img = mass(shell, c, 17, 11, "beetle", (0.3, 0.66, 1.1))
    pixel.paint(img, shell & ~pixel.shift(shell, 0, -2), SHEEN[1])
    head = go([(34, 26)])[0]
    for points in ([(35, 28), (40, 30), (42, 26), (41, 21)], [(33, 29), (36, 33.4), (40, 33.6)]):
        line = go(points)
        layers.append(lined(bulk(tube(B, *smooth(line, [3.2, 2.6, 2.4, 1.6][: len(line)])), SHEEN, deep=1, lit=1, glint=False)))
        layers.append(lined(flat(ball(B, line[-1], 1.4), GOLD[3])))
    layers.append(lined(bulk(ball(B, head, 5), SHELL, deep=2, lit=1)))
    eye = go([(36, 26.6)])[0]
    face = flat(ball(B, eye, 2.8), "#fdfbf2")
    pixel.paint(face, ball(B, (eye[0], eye[1] + (0.8 if i % 2 else -0.6)), 1.5), INK)
    layers.append(lined(face))
    layers.append(lined(img))
    under = rounded(B, go([(8, 21.6), (18, 18.4), (30, 20.6), (28, 25), (18, 26), (10, 25)]))
    soft = bulk(under, RAMP["ribbon_lilac"], deep=1, lit=1, glint=False)
    for x in (13, 18, 23):
        pixel.paint(soft, tube(B, go([(x, 18), (x - 1, 26)]), [1, 1]) & under, RAMP["ribbon_lilac"][1])
    layers.append(lined(soft))
    for k, x in enumerate((11, 15, 20, 24, 28)):
        way = 1 if (k + i) % 2 else -1
        hip = go([(x, 21)])[0]
        knee = (hip[0] + way * 2.4 + (k - 2) * 1.2, hip[1] - 5.4)
        foot = (knee[0] - way * 3 + (k - 2) * 1.4, knee[1] - 5 + (k % 2))
        layers.append(lined(flat(tube(B, [hip, knee, foot], [2.4, 2.2, 1.6]), SHELL[2 if k % 2 else 3])))
    out = pixel.stack(layers, LINE)
    if i == 0:
        sparks(out, ((43, 18), (8, 20)), "cable_cyan")
    return out


def beetle_poses() -> list[list[np.ndarray]]:
    a = Beetle(arc=1)
    idle = [a, replace(a, move=(0, 1), charge=2, arc=2), replace(a, move=(0, 1), charge=3, arc=3), replace(a, charge=2, arc=4)]
    attack = [replace(a, move=(-3, 1), tilt=7, charge=3, arc=2, legs=1, wings=16, sparks=((4, 8),)),
              replace(a, move=(1, -4), tilt=-9, charge=3, arc=3, wings=40, air=True, sparks=((5, 28), (41, 24)), dust=((8, 33, 2.4),)),
              replace(a, move=(3, 0), tilt=13, charge=3, arc=4, wings=26, legs=2, sparks=((41, 8), (30, 4), (42, 30))),
              replace(a, move=(1, 0), tilt=2, charge=0, arc=1, wings=8, legs=1)]
    hurt = [replace(a, move=(-1, -1), tilt=-13, charge=1, arc=0, eye="shut", air=True, sparks=((40, 10), (40, 30))), replace(a, move=(-2, 0), tilt=-6, charge=1, arc=0, eye="shut", legs=1)]
    run = replace(a, left=True, move=(6, 0), tilt=0, charge=0, arc=0, legs=2, dust=((35, 32, 2.6), (41, 30, 1.8)))
    return [[beetle(p) for p in row] for row in (idle, attack, hurt)] + [[beetle(replace(a, move=(0, 0), tilt=-30, charge=1, arc=0, eye="shut", air=True, sparks=((38, 6),))), upside_down(0), upside_down(1), beetle(run)]]


# Dart-Frog Mimic -----------------------------------------------------------------------------------
# A frog that plays an orchid, or an orchid that plays a frog. It takes a bow either way.

O = (54, 52)
FROG, BLUE = RAMP["frog_gold"], RAMP["frog_blue"]
FROG_EYES = {"open": "WWWW\nWDDW\nWDDW\n.WW.", "half": "GGGG\nGGGG\nWDDW\n.WW.", "shut": "gggg\ngggg\nDDDD\n.gg.", "hurt": "D..D\n.DD.\n.DD.\nD..D"}


@dataclass
class Frog:
    move: Point = (0, 0)
    crouch: float = 0
    flare: float = 1  # how wide the petals are open
    turn: float = 0  # of the petals
    eyes: tuple[str, str] = ("open", "open")
    mouth: str = "smile"  # smile, song, big or oh
    pouch: float = 0
    near: tuple[Point, Point] = ((9, 34), (15, 32))  # elbow and hand
    far: tuple[Point, Point] = ((36, 30), (42, 24))
    air: bool = False
    notes: tuple[tuple[float, float, int], ...] = ()
    petals: tuple[tuple[float, float, float], ...] = ()


def petal(size: tuple[int, int], base: Point, angle: float, long: float, wide: float, ramp: str = "orchid", spots: bool = True) -> np.ndarray:
    """A broad petal with a pale rim and dark freckles near its heart."""
    colors = RAMP[ramp]
    half = [(0, 0.16), (0.2, 0.34), (0.5, 0.5), (0.78, 0.44), (0.94, 0.2)]
    points = [(t * long, -w * wide) for t, w in half] + [(long, 0)] + [(t * long, w * wide) for t, w in half[::-1]]
    mask = poly(size, turned(points, base, angle))
    img = flat(mask, colors[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 2, 2), colors[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), colors[4])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), colors[1])
    pixel.paint(img, tube(size, turned([(0, 0), (long * 0.72, 0)], base, angle), [1, 1]) & mask, colors[1])
    if spots:
        for t, w in ((0.4, -0.2), (0.5, 0.22), (0.62, -0.12)):
            x, y = turned([(t * long, w * wide)], base, angle)[0]
            pixel.put(img, math.floor(x), math.floor(y), colors[0])
    return lined(img)


def frog(p: Frog) -> np.ndarray:
    dx, dy = p.move[0] + 3, p.move[1] + p.crouch + 4
    at = lambda x, y: (x + dx, y + dy)
    ground = O[1] - 1
    layers = []
    # Hind legs, folded like springs.
    for x, foot, far in ((32, 38, True), (13, 7, False)):
        knee = (x + dx + (4 if far else -4), 38 + (dy - 4) * 0.6)
        toe = (foot + dx, ground - 1) if not p.air else (foot + dx - 5, min(ground - 1, 43 + dy))
        ramp = [BLUE[0], BLUE[0], BLUE[1], BLUE[2]] if far else BLUE
        layers.append(lined(bulk(tube(O, [at(x, 38), knee], [7, 6.4]), ramp, deep=1, lit=1, glint=False)))
        layers.append(lined(bulk(tube(O, [knee, (x + dx, ground - 3), toe], [6, 4, 2.6]), ramp, deep=1, lit=0, glint=False)))
        for a in (-3, 0.6, 4):
            layers.append(lined(flat(ball(O, (toe[0] + a, toe[1]), 1.3), ramp[3])))
    # The flower opens behind its head.
    c = at(22, 21)
    f = p.flare
    for a, long, wide in ((-90, 21, 13), (-90 - 58 * f, 21, 15), (-90 + 58 * f, 21, 15), (-90 - 118 * f, 18, 11), (-90 + 118 * f, 18, 11)):
        layers.append(petal(O, c, a + p.turn, long, wide * (0.6 + 0.4 * min(f, 1.1))))
    body = rounded(O, [at(*q) for q in ((14, 27), (22, 25), (30, 27), (32, 35), (29, 42), (22, 43.6), (15, 42), (12, 35))]) & (np.arange(O[1])[:, None] < ground)
    img = bulk(body, FROG, deep=2, lit=2)
    belly = ball(O, at(23, 36), 6.6) & body
    pixel.paint(img, belly, RAMP["cream"][3])
    pixel.paint(img, belly & ~pixel.shift(belly, -1, -1), RAMP["cream"][2])
    for x, y in ((14, 30), (13.6, 37), (30, 31)):
        pixel.paint(img, ball(O, at(x, y), 1.4) & body, BLUE[0])
    layers.append(lined(img))
    # A collar of leaves.
    for a in (150, 118, 62, 30):
        layers.append(leaf(O, at(22, 26), a, 9, 5, "fern"))
    if p.pouch:
        sac = ball(O, at(24, 28 + p.pouch * 0.3), 3.4 + p.pouch)
        layers.append(lined(bulk(sac, RAMP["dawn_pink"], deep=2, lit=2)))
    # Head: as wide as its smile.
    skull = rounded(O, [at(*q) for q in ((11, 20), (15, 14), (22, 13), (30, 14), (34, 20), (31, 26), (22, 28.4), (13, 26))])
    img = bulk(skull, FROG, deep=2, lit=2)
    for x, y in ((22, 15.6), (13.6, 19), (31, 19)):
        pixel.paint(img, ball(O, at(x, y), 1.3) & skull, BLUE[0])
    layers.append(lined(img))
    for (x, y), look in zip((at(15.6, 12.6), at(28.6, 12.6)), p.eyes):
        layers.append(lined(bulk(ball(O, (x, y), 4.4), FROG, deep=1, lit=1)))
        ink = {"W": "#fffdf4", "D": INK, "G": FROG[1], "g": FROG[3]}
        layers.append(stamp(O, FROG_EYES[look], ink, x - 2, y - 2, line=False))
    x, y = at(23, 22)
    lip, dark, tongue = RAMP["orchid"][1], "#3a1230", RAMP["rose"][2]
    if p.mouth == "smile":
        layers.append(stamp(O, "L..........L\n.LL......LL.\n...LLLLLL...", {"L": lip}, x - 6, y - 1, line=False))
    elif p.mouth == "oh":
        layers.append(stamp(O, ".LLLL.\nLKKKKL\nLKTTKL\n.LLLL.", {"L": lip, "K": dark, "T": tongue}, x - 3, y - 1, line=False))
    else:
        rows = "..LLLLLL..\n.LKKKKKKL.\nLKKKKKKKKL\nLKKTTTTKKL\n.LKTTTTKL.\n..LLLLLL.." if p.mouth == "song" else ".LLLLLLLLLL.\nLKKKKKKKKKKL\nLKKKKKKKKKKL\nLKKKTTTTKKKL\nLKKTTTTTTKKL\n.LKKTTTTKKL.\n..LLLLLLLL.."
        layers.append(stamp(O, rows, {"L": lip, "K": dark, "T": tongue}, x - len(rows.split("\n")[0]) / 2, y - 2, line=False))
    for shoulder, (elbow, palm_at) in ((at(31, 30), p.far), (at(14, 30), p.near)):
        elbow, palm_at = at(*elbow), at(*palm_at)
        layers.append(lined(bulk(tube(O, [shoulder, elbow, palm_at], [3.6, 3.2, 2.8]), BLUE, deep=1, lit=1, glint=False)))
        a0 = math.degrees(steady.arctan2(palm_at[1] - elbow[1], palm_at[0] - elbow[0]))
        for a in (-50, 0, 50):
            layers.append(lined(flat(ball(O, polar(palm_at, a0 + a, 3), 1.4), BLUE[3])))
    out = pixel.stack(layers, LINE)
    for x, y, pair in p.notes:
        x, y = x + 3, y + 2
        pixel.over(out, pixel.outline(stamp(O, ("..oo\n..ooo\n..o.o\n.oo..\nooo..\n.o...", "..oooo\n..o..o\n.oo.oo\nooo.oo\n.o..o.")[pair], {"o": FROG[4]}, x, y, line=False), LINE))
    for x, y, a in p.petals:
        pixel.over(out, pixel.stack([petal(O, (x + 3, y + 4), a, 6, 4.6, spots=False)], LINE))
    return out


def bud(i: int) -> np.ndarray:
    """The curtain falls: it folds its petals over its head. For a moment one eye still looks out."""
    layers = []
    ground = O[1] - 1
    for x, way in ((15, -1), (35, 1)):
        layers.append(lined(bulk(tube(O, [(x + 4 * -way, 46), (x, 44), (x + way * 3, ground - 1)], [6, 5.4, 2.6]), BLUE, deep=1, lit=1, glint=False)))
        for a in (-2.6, 0.8, 4):
            layers.append(lined(flat(ball(O, (x + way * 3 + a * way, ground - 1), 1.3), BLUE[3])))
    c = (25, 49)
    for a, long, wide in ((-90, 31, 14), (-112, 27, 13), (-68, 27, 13)):
        layers.append(petal(O, c, a, long - i, wide))
    if i == 0:  # is anybody still clapping?
        for x in (19.4, 30.4):
            layers.append(lined(bulk(ball(O, (x, 27), 4.8), FROG, deep=1, lit=1)))
            layers.append(stamp(O, FROG_EYES["open"], {"W": "#fffdf4", "D": INK}, x - 1.4, 25, line=False))
        for x, a, long in ((25, -90, 18), (17, -86, 19), (33, -94, 19)):
            layers.append(petal(O, (x, 50), a, long, 12))
    else:
        layers.append(petal(O, (19, 50), -80, 28, 13))
        layers.append(petal(O, (32, 50), -101, 27, 13))
    for a in (-148, -120, -60, -32):
        layers.append(leaf(O, (25, 49), a, 15, 7, "fern"))
    return pixel.stack(layers, LINE)


def frog_poses() -> list[list[np.ndarray]]:
    a = Frog()
    idle = [a, replace(a, crouch=1, flare=1.03, far=((36, 30), (42, 25))), replace(a, crouch=1, flare=1.08, eyes=("open", "shut"), far=((36, 29), (41, 21)), mouth="smile"), replace(a, flare=1.03, far=((36, 29), (42, 23)))]
    # It takes a breath, sings its highest note with both arms out, and bows.
    attack = [replace(a, crouch=4, flare=0.72, eyes=("shut", "shut"), mouth="oh", near=((9, 36), (17, 33)), far=((35, 36), (28, 33))),
              replace(a, move=(3, -5), flare=1.12, turn=4, eyes=("half", "half"), mouth="big", pouch=2, near=((6, 26), (4, 17)), far=((38, 25), (41, 16)), air=True, notes=((40, 3, 0), (1, 2, 1))),
              replace(a, move=(3, 0), flare=1.16, turn=7, eyes=("shut", "shut"), mouth="big", pouch=3.4, near=((5, 29), (3, 22)), far=((38, 26), (41, 21)), notes=((41, 7, 1), (36, 0, 0), (2, 6, 0))),
              replace(a, move=(1, 0), crouch=3, flare=0.94, turn=8, eyes=("half", "half"), near=((9, 37), (19, 37)), far=((37, 33), (43, 36)))]
    hurt = [replace(a, move=(-3, 1), flare=0.82, turn=-24, eyes=("hurt", "hurt"), mouth="oh", near=((8, 28), (5, 22)), far=((35, 26), (37, 19)), petals=((42, 10, -30), (40, 30, 40))),
            replace(a, move=(-1, 1), flare=0.92, turn=-10, eyes=("hurt", "half"), mouth="oh", near=((8, 32), (12, 27)), petals=((43, 38, 20),))]
    # The faint of a great artist, hand to the brow.
    defeat = [frog(replace(a, move=(-2, 0), flare=0.96, turn=-12, eyes=("shut", "half"), mouth="oh", near=((7, 27), (14, 13)), far=((37, 27), (43, 20)), petals=((42, 6, -40),))),
              frog(replace(a, move=(-1, 0), crouch=5, flare=0.56, turn=-4, eyes=("shut", "shut"), mouth="smile", near=((8, 30), (15, 16)), far=((35, 36), (38, 40)), petals=((40, 14, -10), (5, 12, 200)))), bud(0), bud(1)]
    return [[frog(p) for p in row] for row in (idle, attack, hurt)] + [defeat]


# Cable Snake ---------------------------------------------------------------------------------------
# A sun cable that tore loose from the temple wall and thought it over. Its head is the plug.

C = (60, 48)
SHEATH = RAMP["sheath"]
PLUG = RAMP["signal"]
LIVE = {"on": (CYAN[1], CYAN[2], CYAN[3]), "bright": (CYAN[2], CYAN[3], CYAN[4]), "low": (CYAN[0], CYAN[1], CYAN[2]), "off": (SHEATH[0], SHEATH[1], SHEATH[1])}


@dataclass
class Snake:
    coil: float = 0  # breath: the loops rise a little
    neck: tuple[Point, ...] = ((15, 34), (18, 24), (27, 17))
    head: Point = (38, 17)
    turn: float = 6
    glow: str = "on"
    eye: str = "open"
    flick: int = 0  # the copper tongue
    tail: float = 0
    lunge: bool = False
    sparks: tuple[Point, ...] = ()
    arcs: tuple[tuple[Point, Point, int], ...] = ()


def cable(points: list[Point], widths: list[float], glow: str, start: float = 0, size: tuple[int, int] = C) -> np.ndarray:
    """Dark rubber with a yellow ring and a torn window after every few pixels, where the light shows."""
    line, wide = smooth(points, widths)
    mask = tube(size, line, wide)
    far, side, light, _ = along(size, mask, line, wide)
    img = flat(mask, SHEATH[2])
    pixel.paint(img, mask & (light > 0.3), SHEATH[3])
    pixel.paint(img, mask & (light > 0.72), SHEATH[4])
    pixel.paint(img, mask & (light < -0.4), SHEATH[1])
    run = (far + start + side * side * 1.6) % 17
    ring = mask & (run < 3)
    gold = RAMP["signal"]
    pixel.paint(img, ring, gold[2])
    pixel.paint(img, ring & (light > 0.3), gold[3])
    pixel.paint(img, ring & (light < -0.4), gold[1])
    slit = mask & (run > 7.4) & (run < 13.6) & (np.abs(side) < 0.62)
    core = mask & (run > 8.6) & (run < 12.4) & (np.abs(side) < 0.36)
    dark, base, heart = LIVE[glow]
    pixel.paint(img, slit, SHEATH[0])
    pixel.paint(img, mask & (run > 8.2) & (run < 12.8) & (np.abs(side) < 0.5), base if glow != "off" else dark)
    pixel.paint(img, core, heart)
    return lined(img)


def plug(at: Point, turn: float, eye: str, flick: int) -> list[np.ndarray]:
    """A yellow housing, a dark face with two steel pins, a ribbed neck, two round eyes and a wire for a tongue."""
    go = lambda points: turned(points, at, turn)
    layers = []
    if flick:
        for way in (-1, 1):
            layers.append(flat(tube(C, go([(6, 0.4), (10 + flick, 0.8), (14 + flick, 0.8 + way * 2.4)]), [1, 1, 1]), RAMP["copper"][2]))
    steel = RAMP["steel"]
    for y in (-4, 4):
        pin = poly(C, go([(6, y - 1.6), (15, y - 1.6), (16, y - 0.6), (16, y + 0.6), (15, y + 1.6), (6, y + 1.6)]))
        img = flat(pin, steel[2])
        pixel.paint(img, pin & ~pixel.shift(pin, 0, 1), steel[3])
        hole = go([(13.4, y + 0.3)])[0]
        pixel.put(img, math.floor(hole[0]), math.floor(hole[1]), steel[0])
        layers.append(lined(img))
    layers.append(lined(bulk(poly(C, go([(-13, -3.4), (-7, -4.4), (-7, 4.4), (-13, 3.4)])), SHEATH, deep=1, lit=1)))
    for x in (-11.4, -9.2):
        layers.append(flat(tube(C, go([(x, -3), (x, 3)]), [1, 1]), SHEATH[0]))
    skull = poly(C, go([(-8, -4.6), (-5, -6), (5, -7), (5, 7.4), (-5, 6.4), (-8, 4.6)]))
    img = bulk(skull, PLUG, deep=2, lit=2, glint=False)
    pixel.paint(img, tube(C, go([(-3, 4), (5, 3.6)]), [1, 1]) & skull, PLUG[0])
    layers.append(lined(img))
    face = poly(C, go([(4.4, -7.6), (8, -7.6), (8, 7.8), (4.4, 7.8)]))
    layers.append(lined(bulk(face, SHEATH, deep=1, lit=1)))
    x, y = go([(-1, -5)])[0]
    for dx, dy, r in ((3.6, -0.8, 2.7), (-2.4, 0, 3.3)):
        spot = (x + dx, y + dy)
        if eye == "open" or eye == "wide":
            img = flat(ball(C, spot, r), "#fdfbf2")
            pixel.paint(img, ball(C, (spot[0] + 0.7, spot[1] + 0.3), r * (0.62 if eye == "open" else 0.34)), INK)
            pixel.put(img, math.floor(spot[0]), math.floor(spot[1] - 0.9), "#ffffff")
        else:
            img = flat(ball(C, spot, r), PLUG[3])
            pixel.paint(img, tube(C, [(spot[0] - r * 0.7, spot[1] + 0.6), (spot[0] + r * 0.7, spot[1] + (0.6 if eye == "shut" else -0.8))], [1, 1]), INK)
        layers.append(lined(img))
    return layers


def torn(at: Point, turn: float) -> list[np.ndarray]:
    """Its tail: copper strands that stand out where the cable broke."""
    return [flat(tube(C, [at, polar(at, turn + a, 5.4)], [1.2, 1.2]), RAMP["copper"][2 + k % 2]) for k, a in enumerate((-38, -12, 14, 40))]


def snake(p: Snake) -> np.ndarray:
    r = p.coil
    layers = []
    tip = (5, 38 - p.tail)
    layers += torn((tip[0] - 1, tip[1] - 1), -128 - p.tail * 3)
    layers.append(cable([tip, (9, 43), (20, 45), (34, 44.4), (44, 41)], [4.4, 6, 7, 7.4, 7.4], p.glow))  # the lowest loop
    layers.insert(0, cable([(44, 41), (46, 36), (38, 33 - r), (24, 33 - r), (12, 36 - r)], [7.4, 7.6, 7.6, 7.6, 7.6], p.glow, 42))  # the back of it
    front = cable([(12, 36 - r), (12, 40 - r), (22, 41 - r), (32, 38.6 - r), (33, 34 - r), (25, 31 - r), p.neck[0]], [7.6, 7.8, 8, 8, 8, 8, 8], p.glow, 78)
    neck = cable([*p.neck, p.head], [8, 7.6, 7, 6.4][-len(p.neck) - 1:], p.glow, 130)
    layers += [neck, front] if not p.lunge else [front, neck]
    layers += plug(p.head, p.turn, p.eye, p.flick)
    out = pixel.stack(layers, LINE)
    for a, b, shape in p.arcs:
        bolt(out, a, b, shape)
    sparks(out, p.sparks, "cable_cyan")
    return out


def unplugged(i: int) -> np.ndarray:
    """Only a cable, after all. It lies where it fell, and its eyes are shut."""
    layers = torn((3, 41), -160)
    layers.append(cable([(4, 42), (12, 38), (24, 39), (34, 42), (44, 40)], [5, 6.6, 7.4, 7.6, 7.6], "off"))
    layers.append(cable([(44, 40), (47, 43), (38, 45), (24, 44.6), (14, 44)], [7.6, 7.6, 7.6, 7.4, 7.4], "off", 44))
    layers.append(cable([(14, 44), (10, 40), (18, 35), (30, 36), (37, 39)], [7.4, 7.4, 7.2, 7, 6.4], "off", 80))
    layers += plug((42, 38.6 + i * 0.6), 5 + i * 3, "shut", 0)
    return pixel.stack(layers, LINE)


def snake_poses() -> list[list[np.ndarray]]:
    a = Snake()
    idle = [a, replace(a, coil=0.6, neck=((15, 34), (18, 25), (27, 18)), head=(38, 18.4), turn=9, tail=1), replace(a, coil=1, glow="bright", neck=((15, 34), (18, 25), (27, 19)), head=(38, 19), turn=11, flick=2, tail=2),
            replace(a, coil=0.6, neck=((15, 34), (18, 25), (27, 18)), head=(38, 18), turn=8, flick=4, tail=1)]
    attack = [replace(a, coil=1, neck=((14, 34), (25, 27), (25, 15)), head=(18, 15), turn=-12, glow="bright", eye="wide", tail=4, sparks=((32, 8), (6, 26))),
              replace(a, neck=((14, 34), (15, 22), (26, 15)), head=(39, 20), turn=24, glow="bright", eye="wide", flick=2, lunge=True, tail=2, arcs=(((55, 12), (58, 22), 1),)),
              replace(a, neck=((14, 34), (18, 26), (30, 25)), head=(41, 29), turn=10, glow="bright", eye="open", lunge=True, arcs=(((57, 27), (56, 36), 2),), sparks=((54, 17), (44, 13), (56, 43))),
              replace(a, neck=((15, 34), (17, 25), (26, 20)), head=(37, 22), turn=12, glow="low", flick=2)]
    hurt = [replace(a, neck=((14, 34), (10, 24), (18, 14)), head=(27, 13), turn=-32, glow="low", eye="wide", tail=5, sparks=((44, 12), (36, 28), (8, 12))),
            replace(a, neck=((14, 34), (13, 25), (22, 17)), head=(32, 16), turn=-10, glow="low", eye="squint", tail=2, sparks=((46, 22),))]
    defeat = [snake(replace(a, neck=((14, 34), (12, 24), (21, 15)), head=(32, 13), turn=-22, glow="bright", eye="wide", tail=5, sparks=((50, 5), (50, 24), (6, 14)))),
              snake(replace(a, neck=((14, 34), (16, 24), (28, 22)), head=(39, 27), turn=38, glow="low", eye="squint", sparks=((50, 14),))), unplugged(0), unplugged(1)]
    return [[snake(p) for p in row] for row in (idle, attack, hurt)] + [defeat]


# Stone Attendant -----------------------------------------------------------------------------------
# It has shown guests to their places since the temple was opened, and there is an order to these things.

A = (58, 54)


@dataclass
class Attendant:
    move: Point = (0, 0)
    lean: float = 0
    head: Point = (0, 0)
    nod: float = 0
    eye: str = "calm"  # calm, shut, stern or hurt
    mouth: str = "line"
    near: tuple[Point, Point, str] = ((10, 32), (23, 32), "towel")  # elbow, hand, what the hand does
    far: tuple[Point, Point, str] | None = None  # behind its back without
    cap: Point | None = (0, 0)
    step: tuple[float, float] = (0, 0)
    sit: bool = False
    dust: tuple[tuple[float, float, float], ...] = ()
    chips: tuple[tuple[float, float, float], ...] = ()
    lines: tuple[tuple[Point, Point], ...] = ()


CAP = "..kkkkkk..\n.kttttttk.\nktttccttuk\nktttccttuk\nkuuuuuuuuk"
ATTENDANT_EYES = {"calm": "DDDD\nDCWD", "shut": "....\nDDDD", "stern": "DDD.\nDCWD\n.DD.", "hurt": "DD..\n..DD\nDD.."}
ATTENDANT_MOUTHS = {"line": "DDDDD", "smile": "D...D\n.DDD.", "oh": ".DD.\nDKKD\n.DD."}


def mitt(at: Point, turn: float, kind: str) -> list[np.ndarray]:
    """White gloves, in pale stone."""
    go = lambda points: turned(points, at, turn)
    pale = RAMP["limewash"]
    if kind == "push":  # the flat of the hand, fingers up
        layers = [lined(bulk(tube(A, go([(x, -1), (x * 1.1, -7.4)]), [3, 2.8]), pale, deep=1, lit=1, glint=False)) for x in (-3.4, 0, 3.4)]
        return layers + [lined(bulk(tube(A, go([(-4, 2), (-6.4, -1.6)]), [3, 2.6]), pale, deep=1, lit=1)), lined(bulk(rounded(A, go([(-5, -2), (5, -2), (5, 3), (0, 5), (-5, 3)])), pale, deep=1, lit=1))]
    if kind == "show":  # after you
        layers = [lined(bulk(tube(A, go([(0, y), (6.4, y * 1.2 - 1)]), [2.8, 2.6]), pale, deep=1, lit=1)) for y in (-2, 0.8)]
        return layers + [lined(bulk(ball(A, at, 3.4), pale, deep=1, lit=1))]
    return [lined(bulk(ball(A, at, 3.6), pale, deep=1, lit=1))]


def attendant(p: Attendant) -> np.ndarray:
    drop = 10 if p.sit else 0
    hip = (22, 42)

    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - hip[0], y - hip[1])], hip, p.lean)
        return qx + p.move[0] + 5, qy + p.move[1] + 6 + (drop if y < 40 else drop * 0.4)

    ground = A[1] - 1
    layers = []

    def arm(shoulder: Point, joint: Point, hand: Point) -> None:
        layers.append(lined(bulk(tube(A, [at(*shoulder), at(*joint), at(*hand)], [6, 5.4, 4.8]), STONE, deep=1, lit=1, glint=False)))

    if p.far:
        arm((30, 25), p.far[0], p.far[1])
        layers += mitt(at(*p.far[1]), p.lean, p.far[2])
    else:
        arm((14, 25), (8, 30), (12, 36))  # folded behind its back
    for x, lift, far in ((27, p.step[1], True), (17, p.step[0], False)):
        if p.sit:
            leg = tube(A, [(x + 2 + p.move[0], ground - 4), (x + 17, ground - 3.4)], [6, 5])
            sole = tube(A, [(x + 18, ground - 6), (x + 18, ground - 3)], [5, 5.4])
            layers += [lined(bulk(leg, STONE, deep=1, lit=1, glint=False)), lined(bulk(sole, STONE, deep=1, lit=1, glint=False))]
        else:
            foot = (x + 5 + p.move[0] * (0.4 if far else 0) + lift, ground)
            mask = rounded(A, [(foot[0] - 4, ground - 4), (foot[0] + 1, ground - 5), (foot[0] + 6, ground - 3), (foot[0] + 6, ground), (foot[0] - 4, ground)]) & (np.arange(A[1])[:, None] < ground)
            layers.append(lined(bulk(mask, STONE, deep=1, lit=1, glint=False)))
    foot_y = 43 if not p.sit else 35
    robe = poly(A, [at(13, 22), at(31, 22), at(33, 28), at(34, foot_y), at(11, foot_y), at(12, 28)])
    img = mass(robe, at(22, 30), 15, 17, "temple_stone", (0.34, 0.78, 1.1))
    hem = poly(A, [at(10, foot_y - 4), at(35, foot_y - 4), at(35, foot_y), at(10, foot_y)]) & robe
    pixel.paint(img, hem, RAMP["jungle_water"][2])
    pixel.paint(img, hem & ~pixel.shift(hem, 0, 1), RAMP["jungle_water"][3])
    pixel.paint(img, tube(A, [at(25, 24), at(25.6, foot_y - 5)], [1, 1]) & robe, STONE[1])
    for y in (28, 32.6):  # buttons that hold a little light
        bx, by = at(28.4, y)
        pixel.rect(img, round(bx) - 1, round(by) - 1, 2, 2, CYAN[2] if p.eye != "hurt" else CYAN[1])
        pixel.put(img, round(bx) - 1, round(by) - 1, CYAN[4])
    layers.append(lined(img))
    # Head: a square stone, very straight. Its bow tie is moss.
    neck = at(23, 20)
    look = lambda x, y: (lambda q: (q[0] + p.head[0], q[1] + p.head[1]))(turned([(x - 23, y - 20)], neck, p.lean * 0.6 + p.nod)[0])
    skull = poly(A, [look(*q) for q in ((13, 6), (15, 4), (31, 4), (33, 6), (33, 18), (30, 21), (16, 21), (13, 18))])
    img = mass(skull, look(23, 13), 14, 13, "temple_stone", (0.3, 0.74, 1.08))
    pixel.paint(img, tube(A, [look(14.6, 9), look(14.6, 16)], [1.2, 1.2]) & skull, STONE[1])
    layers.append(lined(img))
    ink = {"D": STONE[0], "C": CYAN[2], "W": CYAN[4], "K": "#2a1c2a", "L": STONE[4]}
    for x, way in ((20, -1), (28, 1)):
        rows = ATTENDANT_EYES[p.eye]
        if way > 0 and p.eye in ("stern", "hurt"):
            rows = "\n".join(r[::-1] for r in rows.split("\n"))
        ex, ey = look(x, 11)
        layers.append(stamp(A, rows, ink, ex - 1.6, ey - 0.6, line=False))
        if p.eye in ("calm", "shut"):  # one brow a little higher than the other
            layers.append(stamp(A, "DDD", ink, ex - 1, ey - (3.6 if way > 0 else 2.6), line=False))
    layers.append(stamp(A, "LL\nMS".replace("M", "L"), ink | {"S": STONE[1]}, *look(25, 13), line=False))
    layers.append(stamp(A, ATTENDANT_MOUTHS[p.mouth], ink, *look(22.4, 17), line=False))
    tie = look(24, 22)
    layers.append(stamp(A, "mm...mm\nmmmgmmm\nnn.g.nn", {"m": MOSS[3], "g": MOSS[1], "n": MOSS[2]}, tie[0] - 3, tie[1] - 1))
    if p.cap is not None:
        cx, cy = look(18 + p.cap[0], 0.4 + p.cap[1])
        layers.append(leaf(A, (cx + 2, cy + 3), -128, 8, 5, "fern"))
        layers.append(stamp(A, CAP, {"k": RAMP["jungle_water"][0], "t": RAMP["jungle_water"][2], "u": RAMP["jungle_water"][1], "c": CYAN[3]}, cx, cy, line=False))
    kind = p.near[2]
    arm((15, 25), p.near[0], p.near[1])
    if kind == "towel":  # a folded leaf over its forearm, for guests with wet hands
        x, y = at(15.4, p.near[1][1])
        cloth = poly(A, [(x - 3, y - 4), (x + 3.4, y - 4), (x + 4, y + 2), (x + 3, y + 6), (x + 0.6, y + 10), (x - 2.6, y + 6), (x - 3.6, y + 2)])
        img = bulk(cloth, FERN, deep=1, lit=1, glint=False)
        pixel.paint(img, tube(A, [(x, y - 3), (x + 0.6, y + 8)], [1, 1]) & cloth, FERN[1])
        for dy in (0, 3):
            pixel.paint(img, tube(A, [(x, y + dy + 1), (x + 3, y + dy - 1)], [1, 1]) & cloth, FERN[1])
        layers.append(lined(img))
    if kind == "cap":  # hat in hand
        x, y = at(*p.near[1])
        layers.append(stamp(A, CAP, {"k": RAMP["jungle_water"][0], "t": RAMP["jungle_water"][2], "u": RAMP["jungle_water"][1], "c": CYAN[3]}, x - 1, y - 4, line=False))
    layers += mitt(at(*p.near[1]), p.lean, kind)
    out = pixel.stack(layers, LINE)
    for a, b in p.lines:
        stroke = tube(A, [(a[0] + 2, a[1] + 6), (b[0] + 2, b[1] + 6)], [1.6, 1]) & (out[..., 3] == 0)
        pixel.paint(out, stroke, RAMP["cream"][3])
    for x, y, a in p.chips:
        bit = poly(A, turned([(-2.4, -1.4), (1, -2.2), (2.6, 0), (0.6, 2), (-2, 1.6)], (x + 5, y + 6), a))
        pixel.over(out, pixel.outline(bulk(bit, STONE, deep=1, lit=1, glint=False), LINE))
    puffs(out, tuple((x + 5, y + 6, r) for x, y, r in p.dust))
    return out


def attendant_poses() -> list[list[np.ndarray]]:
    a = Attendant()
    idle = [a, replace(a, head=(0, 0.6)), replace(a, head=(0, 1), eye="shut"), replace(a, head=(0, 0.6), nod=2)]
    # If I may. After you. No, further back. Thank you.
    attack = [replace(a, lean=9, head=(1, 1), nod=6, eye="shut", mouth="smile", near=((13, 32), (22, 30), "show")),
              replace(a, move=(4, 0), lean=5, eye="stern", near=((24, 27), (34, 25), "push"), far=((36, 27), (40, 22), "push"), step=(-3, 4)),
              replace(a, move=(4, 0), lean=12, head=(1, 0), eye="stern", near=((25, 25), (34, 20), "push"), far=((34, 24), (38, 14), "push"), step=(-7, 6), lines=(((1, 18), (9, 18)), ((0, 26), (7, 26)), ((2, 34), (8, 34))), dust=((6, 45, 2.6),)),
              replace(a, move=(1, 0), lean=-2, eye="shut", mouth="smile", near=((13, 32), (22, 31), "fold"), far=((34, 31), (28, 32), "fold"))]
    hurt = [replace(a, move=(-3, 0), lean=-13, head=(-1, 0), nod=-6, eye="hurt", mouth="oh", cap=(-3, -1.4), near=((7, 28), (4, 35), "fold"), far=((36, 24), (39, 17), "fold"), step=(-1, 3), chips=((40, 8, 10), (44, 28, 60))),
            replace(a, move=(-1, 0), lean=-5, eye="hurt", mouth="line", cap=(-1, 0), near=((9, 31), (12, 37), "fold"), chips=((43, 34, 40),))]
    seat = Attendant(sit=True, move=(-3, 0), eye="calm", mouth="smile", cap=None, near=((12, 30), (22, 29), "cap"))
    defeat = [replace(a, move=(-2, 0), lean=-9, nod=-4, eye="hurt", mouth="oh", cap=(-1, -1.4), near=((8, 28), (5, 24), "fold"), far=((36, 24), (40, 21), "fold"), step=(-3, 3), chips=((42, 34, 10),)),
              replace(seat, lean=-7, eye="hurt", mouth="oh", cap=(1, 0), near=((8, 30), (6, 36), "fold"), dust=((5, 44, 3), (40, 44, 2.6))), seat, replace(seat, lean=8, nod=16, head=(2, 3), eye="shut")]
    return [[attendant(p) for p in row] for row in (idle, attack, hurt, defeat)]


# On the map ----------------------------------------------------------------------------------------
# 24x24, four frames of idle each. Drawn by hand, dot for dot; a frame is the picture and what moves on it.

F = (24, 24)
FR = Rig(*F)


def small(parts: list[tuple[str, dict[str, str], float, float]]) -> np.ndarray:
    return pixel.stack([FR.grid(rows, ink, x, y) for rows, ink, x, y in parts], LINE)


def letters(keys: str, *colors: str) -> dict[str, str]:
    return dict(zip(keys, colors))


GOLEM_HEAP = """
......mmmmmm......
....mmMMMMmmmm....
...mMMmmmmmmnnn...
..mmmssssssssnnv..
.vmm.SttttttssnVv.
vVmm.SttttttsuvVv.
vVvm.SttttttsuvVv.
.vVv.StttttssuVv..
bvVvv.uuuuuu.vVvb.
bbvVVvvvvvvvvVvbb.
.bbvvVVVVVVVvvbb..
"""
GOLEM_FEET = """
mmmbbvvvvvvvbbmmm.
mMMmnnbbnnbbnmMMm.
.mmn..nn..nn..mmn.
"""


def golem_field() -> list[np.ndarray]:
    ink = letters("mMnvVbstSu", MOSS[2], MOSS[3], MOSS[1], VINE[2], VINE[3], VINE[1], STONE[1], STONE[2], STONE[3], STONE[1])
    snail = "kpk.s\npopks\nkppss\nsssss"
    leaves = "V..V\nvV.v\n.vV."
    out = []
    for i, (bob, eyes, mouth) in enumerate(((0, "A..A", ".DD."), (1, "A..A", ".DD."), (1, "D..D", ".DD.\n.DD."), (0, "D..D", ".DD."))):
        out.append(small([(leaves, ink, 13, 6 + bob), (GOLEM_FEET, ink, 3, 20), (GOLEM_HEAP, ink, 3, 9 + bob), (snail, SNAIL_INK, 7, 6 + bob)]))
        pixel.grid(out[-1], 10, 14 + bob, eyes, {"A": AMBER[3], "D": STONE[0]})
        pixel.grid(out[-1], 10, 16 + bob, mouth, {"D": STONE[0]})
    return out


BEETLE_BODY = """
...bbbbb....
..bBwwBBb...
.bBwBBBBbb..
.bBBBBBBBbb.
bBBBBBBBBbb.
bbBBBBBBbbd.
pPPPPPPPPpp.
"""


def beetle_field() -> list[np.ndarray]:
    ink = letters("bBwdpP", SHELL[2], SHELL[3], SHELL[4], SHELL[1], SHEEN[1], SHEEN[2])
    horns = "g....g.\nP....P.\nP....P.\npP..Pp.\n.pPPp..\n..pp..."
    head = "bBBb\nBWWB\nBWDB\nbbbg"
    legs = ("d..d...d.\nd..d...dd", ".d..d.d..\n.d..d.dd.")
    out = []
    for i, (bob, lit) in enumerate(((0, 1), (0, 2), (1, 3), (1, 2))):
        y = 13 + bob
        out.append(small([(legs[0], letters("d", SHELL[2]), 5, 21), (horns, letters("gPp", GOLD[3], SHEEN[2], SHEEN[1]), 14, y - 4), (head, ink | letters("WDg", "#fdfbf2", INK, GOLD[2]), 15, y + 3), (BEETLE_BODY, ink, 4, y)]))
        for k in range(3):
            pixel.rect(out[-1], 12 - k * 3, y + 3 + (k == 1), 2, 2, CYAN[3] if k < lit else SHELL[0])
        for k, (dx, dy) in enumerate(((1, 0), (2, (1, -1, 0, 1)[i]), (3, (0, -1, 1, -1)[i]), (4, 0))):
            pixel.put(out[-1], 14 + dx, y - 4 + dy, CYAN[4] if (k + i) % 2 else CYAN[2])
    return out


FROG_BLOOM = """
......oOOo......
.....oOOOOo.....
.oOOooOOOOooOOo.
oOOOOooOOooOOOOo
oOOOOooooooOOOOo
oOOOooooooooOOOo
.oooooooooooooo.
.oOOo......oOOo.
.oOOOo....oOOOo.
..ooo......ooo..
"""
FROG_FACE = """
.ggg....ggg.
gGGGg..gGGGg
gGGGggggGGGg
ggGGGGGGGGgg
gGGGGGGGGGGg
gGGGGGGGGGgh
.ggggggggghh
..hhhhhhhh..
"""


def frog_field() -> list[np.ndarray]:
    gold = letters("gGhW", FROG[2], FROG[3], FROG[1], "#fffdf4")
    blue = letters("bBd", BLUE[2], BLUE[3], BLUE[1])
    body = "..gccccg..\n.bgcwwcgd.\nbbbcwwcddd\nbb.cccc.dd\nBBb....bBB"
    out = []
    for i, (bob, wave) in enumerate(((0, 0), (1, 1), (1, 2), (0, 1))):
        arm = ("bb..\n.bb.\n..BB", ".bBB\nbb..", "..BB\n.bb.\nb...")[wave]
        parts = [(FROG_BLOOM, letters("oO", ORCHID[2], ORCHID[3]), 4, 1 + bob), (body, gold | blue | letters("cw", RAMP["cream"][2], RAMP["cream"][3]), 7, 18), ("lLlLl\n.l.l.", letters("lL", FERN[2], FERN[3]), 9, 16 + bob), (arm, blue, 17, (17, 16, 14)[wave] + bob), (FROG_FACE, gold, 6, 7 + bob)]
        img = small(parts)
        for x, wink in ((7, False), (14, i == 2)):
            pixel.grid(img, x, 8 + bob, "...\nDDD" if wink else "WDW\nWDW", {"W": "#fffdf4", "D": INK})
        pixel.grid(img, 9, 12 + bob, "p....p\n.pppp.", {"p": ORCHID[0]})
        out.append(img)
    return out


SNAKE_COIL = """
...sSSYYSSSs....
..sSCCyySSCCSs..
.ySsssyyssssSSY.
.yYss......ssYy.
sSSYYSSCCSSYYSSs
sSSyySCCCSSyySSs
.sssyyssssyysss.
SSCCSSYYSSSCCSS.
sSCCSSyySSSCCSss
.ssssyysssssss..
"""


def snake_field() -> list[np.ndarray]:
    ink = letters("sSyYC", SHEATH[1], SHEATH[2], PLUG[2], PLUG[3], CYAN[3])
    neck = "..SSs\n.SCCs\n.SSs.\n.YYy.\n.SSs."
    head = "..YYYYkk.\n.yYYYYkK.\n.yYYYYkK.\n.yYYYYkK.\n..yyyykk."
    pins = "TTTt\n....\n....\nTTTt"
    out = []
    for i, (bob, tongue) in enumerate(((0, 0), (1, 0), (1, 1), (0, 2))):
        glow = ink | {"C": CYAN[(3, 3, 4, 3)[i]]}
        parts = [("cc\nc.\nrs", letters("crs", RAMP["copper"][2], RAMP["copper"][3], SHEATH[2]), 2, 11), (neck, glow, 5, 7 + bob), (SNAKE_COIL, glow, 3, 13), (pins, letters("Tt", RAMP["steel"][3], RAMP["steel"][2]), 17, 5 + bob), (head, ink | letters("kK", SHEATH[2], SHEATH[3]), 9, 4 + bob)]
        img = small(parts)
        if tongue:
            pixel.grid(img, 18, 6 + bob, "ccc.\n..cc" if tongue == 1 else "cccc\n....", {"c": RAMP["copper"][2]})
        pixel.grid(img, 10, 3 + bob, "kWWkWW\nkWDkWD\nkkkkkk" if i != 3 else "kYYkYY\nkDDkDD\nkkkkkk", {"W": "#fdfbf2", "D": INK, "Y": PLUG[3], "k": PLUG[0]})
        out.append(img)
    return out


def attendant_field() -> list[np.ndarray]:
    ink = letters("tTshk", STONE[2], STONE[3], STONE[1], STONE[3], STONE[0])
    water = RAMP["jungle_water"]
    pale = RAMP["limewash"]
    head = "TTTTTTTTTt\nTttttttttt\nTtttttttts\nTtttttttts\nTtttttttts\nttttttttss\n.tsssssss."
    robe = "..ttttttt..\n.Tttttttts.\n.Tttttttts.\nTttttttttts\nuuuuuuuuuuu\nvvvvvvvvvvv"
    cap = "..uuuu\n.uuCuv\nvvvvvv"
    out = []
    for i, (bob, eyes) in enumerate(((0, 1), (0, 1), (1, 0), (1, 1))):
        parts = [("kk\nss", ink | {"k": STONE[1]}, 8, 21), ("kk\nss", ink | {"k": STONE[1]}, 14, 21), ("tt\nts\nt.", ink, 4, 14 + bob), (robe, ink | letters("uv", water[2], water[1]), 7, 15), (head, ink, 7, 6 + bob), ("..l\n.Ll\nLl.", letters("lL", FERN[2], FERN[3]), 7, 1 + bob), (cap, letters("uvC", water[2], water[1], CYAN[3]), 9, 3 + bob), ("lL.\nlL.\nllL\n.l.", letters("lL", FERN[2], FERN[3]), 7, 17), ("tttPP\ntttpP", ink | letters("Pp", pale[3], pale[2]), 7, 16)]
        img = small(parts)
        face = "DD.DD" if not eyes else "DD.DD\nCD.CD"
        pixel.grid(img, 10, (8 if eyes else 9) + bob, face, {"D": STONE[0], "C": CYAN[3]})
        pixel.grid(img, 11, 11 + bob, "DDD", {"D": STONE[0]})
        pixel.grid(img, 10, 13 + bob, "mm.mm\nmmnmm", {"m": MOSS[3], "n": MOSS[1]})
        out.append(img)
    return out


def main() -> None:
    save("en_vine_golem", golem_poses())
    save("en_static_beetle", beetle_poses())
    save("en_dart_frog", frog_poses())
    save("en_cable_snake", snake_poses())
    save("en_stone_attendant", attendant_poses())
    save("field_en_vine_golem", [golem_field()])
    save("field_en_static_beetle", [beetle_field()])
    save("field_en_dart_frog", [frog_field()])
    save("field_en_cable_snake", [snake_field()])
    save("field_en_stone_attendant", [attendant_field()])


if __name__ == "__main__":
    main()
