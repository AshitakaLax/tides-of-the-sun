"""The small enemies of Crownhaven Atoll, in battle and on the map: a lamp that flies, a lobster that carries its
castle, a guard as wide as a door, a light in a bell and a tick that drinks light.

They stand on the left and face right. Battle rows are idle, attack, hurt and defeat. None of them is evil, and all
of them walk, float or scuttle away in the end, or at least sit down.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, RAMP, ball, bulk, burst, flat, key, lined, poly, polar, puff, sparks, stamp, tube, turned
from growth import mass, smooth
from rig import Point

BRASS, STEEL, IRON, FAR, CRYSTAL, AMBER, GLASS, NAVY, RED = (RAMP[n] for n in ("crown_brass", "steel", "iron", "iron_far", "crystal", "amber", "dome_glass", "royal_blue", "beacon_red"))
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


def above(size: Size, y: float) -> np.ndarray:
    return np.broadcast_to(np.arange(size[1])[:, None] < y, (size[1], size[0]))


def cone(out: np.ndarray, eye: Point, to: Point, near: float, wide: float, colors: list[str], start: float = 0) -> None:
    """A beam of light in flat bands that breaks into bars before it ends."""
    size = (out.shape[1], out.shape[0])
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    dx, dy = to[0] - eye[0], to[1] - eye[1]
    n = math.sqrt(dx * dx + dy * dy)
    nx, ny = -dy / n, dx / n
    far = np.round(((xx + 0.5 - eye[0]) * dx + (yy + 0.5 - eye[1]) * dy) / n, 6)
    for k, color in enumerate(colors):
        part = 1 - k / len(colors)
        mask = poly(size, [(eye[0] + nx * near * part, eye[1] + ny * near * part), (to[0] + nx * wide * part, to[1] + ny * wide * part), (to[0] - nx * wide * part, to[1] - ny * wide * part), (eye[0] - nx * near * part, eye[1] - ny * near * part)])
        bars = (far.astype(int) % 6 < 6 - np.clip((far - n * 0.55) / (n * 0.45) * 5, 0, 5).astype(int)) | (far < n * 0.55)
        pixel.paint(out, mask & bars & (far >= start), color)


# Malfunctioning Security Drone ---------------------------------------------------------------------
# A lamp from the vault's long corridor. It has caught nobody in a hundred years, and it is very strict about it.

D = (52, 58)  # it hangs in the air: the lowest rows stay empty until it lands


@dataclass
class Drone:
    move: Point = (0, 0)
    tilt: float = 0
    spin: float = 0  # the angle of its two blades
    blur: bool = True
    droop: float = 0  # how far the blades hang when they stand still
    lid: float = -3.4  # where its upper lid ends, in pixels from the middle of the eye
    frown: float = 10  # how the lid slants
    look: Point = (0, 0)
    light: str = "on"  # on, bright, low or shut
    mouth: str = "strict"
    near: str = "hip"  # hip, point, up, lap or loose
    far: str = "hip"
    beam: Point | None = None
    sparks: tuple[Point, ...] = ()
    puffs: tuple[tuple[float, float, float], ...] = ()


DRONE_ARMS = {"hip": ((-16, 9), (-8.4, 12)), "point": ((-4, 14), (10, 10)), "up": ((-17, 2), (-15, -7)), "lap": ((-13, 13), (-4, 15)), "loose": ((-14, 10), (-15.4, 15.6))}


def drone(p: Drone) -> np.ndarray:
    c = (25 + p.move[0], 28 + p.move[1])
    at = lambda x, y: turned([(x, y)], c, p.tilt)[0]
    go = lambda points: turned(points, c, p.tilt)
    layers = []

    def arm(kind: str, side: int, ramp: list[str]) -> None:
        elbow, hand = DRONE_ARMS[kind]
        points = go([(-side * 8, 6), (side * elbow[0], elbow[1]), (side * hand[0], hand[1])])
        layers.append(lined(flat(tube(D, points, [1.8, 1.8, 1.8]), ramp[2])))
        layers.append(lined(bulk(ball(D, points[-1], 2.2), ramp, deep=1, lit=1, glint=False)))
        if kind == "point":
            layers.append(lined(flat(tube(D, [points[-1], (points[-1][0] + side * 4.4, points[-1][1] - 1)], [1.6, 1.4]), ramp[3])))

    arm(p.far, -1, RAMP["dark_brass"])
    # The mast, a bent wire and the brass roof of a street lamp.
    layers.append(lined(flat(tube(D, go([(-5, -10), (-9, -16), (-6.4, -19)]), [1.1, 1.1, 1.1]) | ball(D, at(-6, -19.4), 1.3), BRASS[3])))
    layers.append(lined(bulk(tube(D, go([(0, -12), (0, -19)]), [3, 2.4]), STEEL, deep=1, lit=0)))
    # The globe: its glass is the white of the eye.
    globe = ball(D, c, 10.8)
    glass = {"on": GLASS, "bright": [GLASS[0], GLASS[3], GLASS[4], "#ffffff", "#ffffff"], "low": [GLASS[0], GLASS[1], GLASS[2], GLASS[3], GLASS[3]], "shut": [GLASS[0], GLASS[1], GLASS[2], GLASS[3], GLASS[3]]}[p.light]
    img = flat(globe, glass[3])
    pixel.paint(img, globe & ~pixel.shift(globe, -2, -2), glass[2])
    pixel.paint(img, globe & ~pixel.shift(globe, -1, -1), glass[1])
    eye = at(3 + p.look[0], 0.6 + p.look[1])
    iris = ball(D, eye, 5.8) & globe
    pixel.paint(img, iris, CRYSTAL[0])
    pixel.paint(img, ball(D, eye, 4.8) & globe, CRYSTAL[1 if p.light != "bright" else 2])
    pixel.paint(img, ball(D, (eye[0] + 0.6, eye[1] + 0.8), 3.8) & globe, CRYSTAL[2 if p.light != "bright" else 3])
    pixel.paint(img, ball(D, eye, 2.3), "#141c44" if p.light != "bright" else "#ffffff")
    pixel.rect(img, math.floor(eye[0] - 2.6), math.floor(eye[1] - 2.6), 2, 2, "#ffffff")
    # A lid of brass with a straight edge: this is where the strictness comes from.
    if p.light == "shut":
        lid, under = globe & poly(D, go([(-14, -14), (14, -14), (14, 3), (-14, 3)])), globe & poly(D, go([(-14, 14), (14, 14), (14, 3), (-14, 3)]))
    else:
        a = steady.sin(math.radians(p.frown)) * 14
        lid = globe & poly(D, go([(-14, -14), (14, -14), (14, p.lid + a), (-14, p.lid - a)]))
        under = globe & poly(D, go([(-14, 14), (14, 14), (14, 5.6), (-14, 6.6)]))
    for part, tone in ((lid, BRASS), (under, BRASS)):
        pixel.paint(img, part, tone[2])
        pixel.paint(img, part & ~pixel.shift(globe, 2, 2), tone[3])
        pixel.paint(img, part & ~pixel.shift(globe, -2, -2), tone[1])
    pixel.paint(img, lid & ~pixel.shift(lid, 0, -1) & pixel.shift(globe, 0, 1), BRASS[0])
    pixel.paint(img, pixel.shift(lid & ~pixel.shift(lid, 0, -1), 0, -1) & lid, BRASS[3])
    pixel.paint(img, under & ~pixel.shift(under, 0, 1), BRASS[0])
    if p.light == "shut":  # a sleeping eye with three short lashes
        for x, out_ in ((-5, -1.6), (2, 0), (8, 1.6)):
            pixel.paint(img, tube(D, go([(x, 3), (x + out_, 5.4)]), [1, 1]) & globe, BRASS[0])
    layers.append(lined(img))
    # Ribs at both sides, the roof and the cup it would stand on.
    for x, bend in ((-9.6, -2.4), (10.4, 1.6)):
        layers.append(lined(bulk(tube(D, go([(x * 0.86, -7), (x + bend * 0.5, 0), (x * 0.86, 7)]), [2, 2, 2]), BRASS, deep=0, lit=1, glint=False)))
    layers.append(lined(bulk(shaped(D, go([(-11, -6), (-9, -10), (-3, -13.6), (3, -13.6), (9, -10), (11, -6), (0, -7.6)])), BRASS, deep=1, lit=1)))
    layers.append(lined(bulk(shaped(D, go([(-9, 6.4), (0, 8), (9, 6.4), (7.4, 12), (3, 16), (-3, 16), (-7.4, 12)])), BRASS, deep=2, lit=1)))
    mouths = {"strict": ".kkkkk.\nk.....k", "open": ".kkkk.\nkooook\nkooook\n.kkkk.", "wavy": "k..k..k\n.kk.kk.", "calm": ".kkkkk."}
    x, y = at(2, 10.6)
    layers.append(stamp(D, mouths[p.mouth], {"k": BRASS[0], "o": RED[1]}, x - 2.6, y - 1, line=False))
    layers.append(lined(flat(ball(D, at(0, 17.6), 1.7), RED[2] if p.light != "shut" else GLASS[2])))
    arm(p.near, 1, BRASS)
    out = pixel.stack(layers, LINE)
    rotor(out, at(0, -20), p)
    if p.beam:
        cone(out, (eye[0], eye[1]), p.beam, 3, 11, [CRYSTAL[1], CRYSTAL[2], CRYSTAL[3], "#ffffff"], 4)
    for x, y, r in p.puffs:
        pixel.over(out, pixel.outline(puff(D, (x, y), r), LINE))
    sparks(out, p.sparks)
    return out


def rotor(out: np.ndarray, hub: Point, p: Drone) -> None:
    layers = []
    if p.blur:  # where the blades have just been
        ring = oval(D, hub, 19, 3.6, p.tilt) & ~oval(D, hub, 17, 2.4, p.tilt)
        yy, xx = np.mgrid[0:D[1], 0:D[0]]
        ring &= ((xx + int(p.spin / 9)) // 5 % 3 != 0) & (out[..., 3] == 0)
        pixel.paint(out, ring, STEEL[2])
    for side in (0, 180):
        a = math.radians(p.spin + side)
        x, y = steady.cos(a) * 18, steady.sin(a) * 3
        far = turned([(x, y + p.droop)], hub, p.tilt)[0]
        near = turned([(x * 0.2, y * 0.2)], hub, p.tilt)[0]
        blade = tube(D, [near, ((near[0] + far[0]) / 2, (near[1] + far[1]) / 2 - p.droop * 0.12), far], [1.6, 3.2, 2.6])
        layers.append(lined(bulk(blade, STEEL, deep=1, lit=0, glint=False)))
    layers.append(lined(bulk(ball(D, hub, 2.4), RED, deep=1, lit=1, glint=False)))
    pixel.over(out, pixel.stack(layers, LINE))


def drone_poses() -> list[list[np.ndarray]]:
    a = Drone()
    idle = [a, replace(a, spin=62, move=(0, -1)), replace(a, spin=118, move=(0, 0)),
            replace(a, spin=158, blur=False, droop=2, move=(0, 3), tilt=7, look=(0.6, 0), lid=-2, sparks=((25, 6),))]  # the rotor stutters
    attack = [replace(a, spin=30, tilt=-12, move=(-1, 0), lid=-1.6, frown=14, near="up"),
              replace(a, spin=80, tilt=10, move=(-7, -1), lid=-3.6, frown=12, near="point", mouth="open", light="bright"),
              replace(a, spin=130, tilt=12, move=(-8, 0), lid=-4.4, frown=8, near="point", mouth="open", light="bright", beam=(52, 40)),
              replace(a, spin=10, tilt=4, move=(-3, 0), lid=-3)]
    hurt = [replace(a, spin=20, blur=False, tilt=-24, move=(1, 1), lid=-6, frown=-16, mouth="wavy", near="loose", far="up", light="low", look=(-1, 1), sparks=((40, 14), (44, 34))),
            replace(a, spin=70, tilt=-10, move=(-1, 2), lid=-3, frown=-10, mouth="wavy", near="loose", light="low", sparks=((42, 20),))]
    down = replace(a, spin=176, blur=False, droop=5, move=(0, 10), tilt=-3, light="shut", mouth="calm", near="lap", far="lap")
    defeat = [replace(a, spin=40, tilt=18, move=(1, -2), lid=-6.4, frown=-14, mouth="open", near="up", far="up", light="bright", sparks=((8, 14), (44, 24), (14, 42))),
              replace(a, spin=150, blur=False, droop=3, tilt=-9, move=(0, 7), lid=-1.4, frown=-6, mouth="wavy", near="loose", far="loose", light="low", puffs=((38, 14, 2.6),)),
              replace(down, puffs=((7, 54, 2.8), (43, 54, 2.8))), down]
    return [[drone(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Armored Reef-Stalker ------------------------------------------------------------------------------
# A blue lobster as old as the harbor. It has let half a reef move in on its back and looks after all of it.

R = (84, 60)
R_LEFT = 3  # its places are written down for a frame that begins here
R_GROUND = 59
BODY = RAMP["stalker"]
PLATE = RAMP["atoll_sand"]
PINK, GOLD, LILAC = RAMP["bougainvillea"], RAMP["coral_gold"], RAMP["violet"]
STARFISH = "..o..\n.ooo.\noopoo\n.ooo.\n.o.o."


@dataclass
class Stalker:
    move: Point = (0, 0)  # of body and castle together
    sink: float = 0  # how far it crouches
    head: Point = (0, 0)
    eye: str = "open"  # open, wide, half, shut
    near: tuple[float, float, float] = (55, 47, -6)  # the claw with the shield: x, y and its angle
    far: tuple[float, float, float] = (66, 32, -66)
    jaw: float = 16
    feelers: float = 0
    step: tuple[float, ...] = (0, 0, 0)
    hidden: float = 0  # 1: head and claws are inside
    rock: bool = False
    peek: bool = False
    burst: Point | None = None
    chips: tuple[Point, ...] = ()
    bubbles: tuple[tuple[float, float, int], ...] = ()


def claw(at: Point, angle: float, jaw: float, shield: bool) -> list[np.ndarray]:
    ramp = BODY if shield else [BODY[0], palette.mix(BODY[0], BODY[1], 0.6), BODY[1], BODY[2], BODY[3]]
    scale = 1 if shield else 0.74
    go = lambda points, extra=0.0: turned(turned(points, (0, 0), extra), at, angle, scale)
    layers = [lined(bulk(shaped(R, go([(-2, 3), (8, 4), (15, 2), (19, -2), (16, 6), (9, 10), (1, 9)], jaw)), ramp, deep=1, lit=1, glint=False)),
              lined(bulk(shaped(R, go([(-8, -4), (0, -10), (9, -9), (17, -4), (19, 1), (11, 0), (6, 3), (-3, 7), (-9, 4)])), ramp, deep=2, lit=1))]
    if shield:  # a scallop has settled on it
        fan = shaped(R, go([(-7, 3), (-8, -5), (-1, -10.6), (7, -7), (6, 0), (0, 5)]))
        img = bulk(fan, PLATE, deep=1, lit=1, glint=False)
        for a in (-150, -118, -88, -58, -26):
            pixel.paint(img, tube(R, [go([(-2, 4)])[0], go([polar((-2, 4), a, 15)])[0]], [1, 1]) & fan, PLATE[1])
        layers.append(lined(img))
    return layers


def castle(p: Stalker) -> list[np.ndarray]:
    """Shell plates like the tiles of a roof, and on them towers of coral."""
    x, y = 24 + p.move[0], 37 + p.move[1] + p.sink
    layers = []

    def tower(points: list[Point], wide: list[float], ramp: list[str], mouth: bool) -> None:
        line = [(x + a, y + b) for a, b in points]
        img = bulk(tube(R, line, wide), ramp, deep=2, lit=1, glint=False)
        layers.append(lined(img))
        if mouth:
            top = line[-1]
            layers.append(lined(flat(oval(R, (top[0], top[1] - wide[-1] * 0.3), wide[-1] * 0.56, wide[-1] * 0.3), ramp[0])))

    if not p.rock:
        # A sea fan for a flag.
        for a in (-128, -108, -88, -70, -52):
            q = polar((x + 1, y - 18), a, 17 if a != -128 else 13)
            layers.insert(0, lined(flat(tube(R, [(x + 1, y - 16), q], [1.6, 1.4]), GOLD[2])))
        for r in (8, 13):
            arc = ball(R, (x + 1, y - 18), r) & ~ball(R, (x + 1, y - 18), r - 1.2) & above(R, y - 18 - r * 0.3)
            layers.append(flat(arc, GOLD[1]))
    for points, wide in (([(-11, -12), (-12, -22)], [5.4, 5]), ([(-6.6, -14), (-6.4, -27)], [6, 5.6]), ([(-15, -9), (-17.4, -16)], [4.6, 4.4])):
        tower(points, wide, LILAC, True)
    mound = shaped(R, [(x + a, y + b) for a, b in ((-21, 8), (-20, -4), (-13, -15), (0, -20), (12, -15), (18.6, -4), (19.6, 8), (0, 12))])
    layers.append(lined(mass(mound, (x - 2, y - 2), 23, 21, "stalker_rock", (0.34, 0.78, 1.12))))
    # Rows of shell plates, lower ones over the feet.
    for row, (py, count, half) in enumerate(((-6, 4, 14.4), (1.4, 4, 18.4), (8.4, 5, 20.4))):
        for k in range(count):
            px = -half + (k + 0.5) * 2 * half / count
            w = half / count + 1
            fan = shaped(R, [(x + px + a * w, y + py + b) for a, b in ((-1, -4), (0, -6.4), (1, -4), (1, 1), (0.5, 3.6), (-0.5, 3.6), (-1, 1))])
            light = px < half * 0.34
            img = flat(fan, PLATE[2] if light else PLATE[1])
            pixel.paint(img, fan & ~pixel.shift(fan, 1, 1), PLATE[3] if light else PLATE[2])
            for d in (-0.4, 0.4):
                pixel.paint(img, tube(R, [(x + px, y + py - 5), (x + px + d * w, y + py + 3)], [1, 1]) & fan, PLATE[1] if light else palette.mix(PLATE[0], PLATE[1], 0.5))
            pixel.paint(img, fan & ~pixel.shift(fan, 0, -1), PLATE[1] if light else palette.mix(PLATE[0], PLATE[1], 0.5))
            layers.append(lined(img))
    # Staghorn on the right, a brain coral in front, and somebody who only came for the view.
    for points in ([(9, -13), (12, -20), (10, -27)], [(12, -19), (17, -23), (18, -28)], [(9, -14), (5, -20), (4, -25)], [(11, -23), (14, -27)]):
        layers.append(lined(bulk(tube(R, [(x + a, y + b) for a, b in points], [4.4, 3.6, 2.8][: len(points)]), PINK, deep=1, lit=1, glint=False)))
    brain = ball(R, (x - 3, y - 15), 7) & above(R, y - 11)
    img = mass(brain, (x - 3, y - 14), 8, 8, "macchia", (0.3, 0.7, 1.1))
    for k in range(5):
        wave = [(x - 10 + n * 2, y - 20 + k * 2.6 + (n % 2) * 1.2 + abs(n - 3.5) * 0.4) for n in range(8)]
        pixel.paint(img, tube(R, wave, [1] * 8) & brain, RAMP["macchia"][1])
    layers.append(lined(img))
    layers.append(stamp(R, STARFISH, {"o": GOLD[2], "p": GOLD[3]}, x + 6, y - 9))
    return layers


def stalker(p: Stalker) -> np.ndarray:
    p = replace(p, move=(p.move[0] + R_LEFT, p.move[1]), near=(p.near[0] + R_LEFT, *p.near[1:]), far=(p.far[0] + R_LEFT, *p.far[1:]))
    mx, my = p.move[0], p.move[1] + p.sink
    layers = []
    hx, hy = 49 + mx + p.head[0] - p.hidden * 13, 38 + my + p.head[1] + p.hidden * 4
    dim = [BODY[0], palette.mix(BODY[0], BODY[1], 0.6), BODY[1], BODY[2], BODY[3]]
    if p.hidden < 0.9:
        elbow = (57 + mx, 43 + my)
        layers.append(lined(bulk(tube(R, [(46 + mx, 44 + my), elbow, (p.far[0] - 3, p.far[1] + 4)], [5, 5, 4]), dim, deep=1, lit=0)))
        layers += claw((p.far[0], p.far[1]), p.far[2], p.jaw, False)
    # Feet: far ones first, then the near ones.
    for near in (False, True):
        for k, hip in enumerate((12, 23, 34)):
            x = hip + mx + (0 if near else 5)
            lift = p.step[k] if near else p.step[2 - k]
            foot = (hip + (0 if near else 5) + (-5, 0, 4)[k] + R_LEFT + (mx - R_LEFT) * 0.3, R_GROUND - 1 - lift - (0 if near else 1.6))
            top = (x, 46 + my)
            knee = ((top[0] + foot[0]) / 2 + (-3, 1, 4)[k], min(top[1] + 1, foot[1] - 4))
            legs = tube(R, [top, knee, foot], [4.6, 4, 1.6] if near else [4, 3.4, 1.4])
            layers.append(lined(bulk(legs, BODY if near else dim, deep=1, lit=1 if near else 0, glint=False)))
    # The tail, rolled in under the castle.
    if not p.rock:
        for k, (x, y, r) in enumerate(((5.6, 53, 2.6), (6.4, 49, 3.4), (10, 45, 4.4))):
            layers.append(lined(bulk(ball(R, (x + mx, y + my), r), BODY, deep=1, lit=1, glint=False)))
    end = -8 if p.hidden > 0.9 else 0  # inside, nothing sticks out
    body = shaped(R, [(8 + mx, 44 + my), (24 + mx, 41 + my), (44 + end + mx, 42 + my), (50 + end + mx, 46 + my), (42 + end + mx, 51 + my), (24 + mx, 52 + my), (10 + mx, 50 + my)])
    layers.append(lined(bulk(body, dim, deep=2, lit=0)))
    if p.hidden < 0.9:
        # Its head: a long helmet with a beak, two eyes on stalks and feelers that never lie still.
        for a, b, c in ((-100, -34, 26), (-74, 30, 24)):
            root = (hx + 9, hy - 3)
            mid = polar(root, a + p.feelers, c * 0.6)
            tip = polar(mid, a + b + p.feelers * 1.6, c * 0.62)
            line, wide = smooth([root, mid, tip], [1.8, 1.4, 1])
            layers.append(lined(flat(tube(R, line, wide), BODY[3])))
        helmet = shaped(R, [(hx - 12, hy - 1), (hx - 7, hy - 8), (hx + 3, hy - 8), (hx + 10, hy - 3), (hx + 13, hy + 1), (hx + 9, hy + 5), (hx + 2, hy + 9), (hx - 9, hy + 9)])
        layers.append(lined(mass(helmet, (hx, hy), 14, 11, "stalker", (0.34, 0.8, 1.14))))
        for x, y in ((hx - 5, hy - 3), (hx - 1, hy + 1), (hx - 6, hy + 2)):
            layers.append(stamp(R, "c.\nc.", {"c": BODY[4]}, x, y, line=False))
        layers.append(stamp(R, "k.k.k\n.k.k.", {"k": BODY[0]}, hx + 3, hy + 4, line=False))
        for ex, ey, r in ((hx + 5.4, hy - 12.4, 3), (hx - 1.4, hy - 13.4, 3.6)):
            layers.append(lined(flat(tube(R, [(ex - 1, ey + 8), (ex, ey + 2)], [2.8, 2.6]), BODY[2])))
            white = ball(R, (ex, ey), r)
            img = flat(white, "#fff7e4")
            pixel.paint(img, white & ~pixel.shift(white, -1, -1), PLATE[1])
            if p.eye == "shut":
                img = bulk(white, BODY, deep=1, lit=1, glint=False)
                pixel.paint(img, tube(R, [(ex - r + 1, ey + 1), (ex + r - 1, ey + 1)], [1, 1]) & white, BODY[0])
            else:
                pixel.rect(img, math.floor(ex + 0.4), math.floor(ey - 0.6), 2, 2 if p.eye != "wide" else 3, "#1c1a3a")
                lid = {"open": 0.7, "half": 1.8, "wide": -1}[p.eye]
                pixel.paint(img, white & above(R, ey - r + lid + 1.4), BODY[2])
            layers.append(lined(img))
    layers += castle(p)
    if p.peek:  # two eyes in the dark between plates and ground
        gap = shaped(R, [(29 + mx, 44 + my), (38 + mx, 43 + my), (41 + mx, 48 + my), (31 + mx, 49 + my)])
        layers.append(lined(flat(gap, "#1c1a3a")))
        layers.append(stamp(R, "ww.ww\nww.ww", {"w": "#fff7e4"}, 33 + mx, 45 + my, line=False))
    if p.hidden < 0.9:
        elbow = (46 + mx, 52 + my)
        layers.append(lined(bulk(tube(R, [(40 + mx, 48 + my), elbow, (p.near[0] - 5, p.near[1] + 3)], [6, 6, 5]), BODY, deep=1, lit=1, glint=False)))
        layers += claw((p.near[0], p.near[1]), p.near[2], p.jaw, True)
    out = pixel.stack(layers, LINE)
    if p.burst:
        burst(out, (p.burst[0] + R_LEFT, p.burst[1]), 11, R_GROUND)
    for i, (x, y) in enumerate(p.chips):
        pixel.over(out, pixel.outline(stamp(R, ("aab\n.bb", "ab\nbb")[i % 2], {"a": PLATE[3], "b": PLATE[2]}, x + R_LEFT, y, line=False), LINE))
    for x, y, r in p.bubbles:
        x += R_LEFT
        ring = ball(R, (x, y), r + 0.6) & ~ball(R, (x, y), r - 0.5)
        pixel.paint(out, ring, RAMP["lagoon"][3])
        pixel.put(out, math.floor(x - r * 0.4), math.floor(y - r * 0.4), "#ffffff")
    return out


def stalker_poses() -> list[list[np.ndarray]]:
    a = Stalker()
    idle = [a, replace(a, sink=1, feelers=4, near=(55, 48, -4)), replace(a, sink=1, feelers=9, head=(0, 0.6), eye="half", near=(55, 48, -2)), replace(a, feelers=5, near=(55, 47.4, -4))]
    attack = [replace(a, move=(-2, 0), sink=2, head=(-1, 1), feelers=-14, near=(58, 30, -84), far=(63, 34, -80), jaw=30, step=(0, 0, 2)),
              replace(a, move=(-1, -1), head=(1, -1), feelers=14, near=(60, 18, -56), far=(64, 38, -50), jaw=36, step=(0, 3, 0)),
              replace(a, move=(0, 0), sink=2, head=(1, 1), feelers=-8, near=(58, 50, 20), far=(64, 37, -30), jaw=6, burst=(66, 59)),
              replace(a, move=(-1, 0), sink=1, near=(56, 48, 6), jaw=10)]
    hurt = [replace(a, move=(-2, 0), sink=1, head=(-3, 2), eye="shut", feelers=-24, near=(50, 48, -24), far=(57, 28, -96), jaw=30, chips=((66, 20), (70, 34), (42, 4))),
            replace(a, move=(-2, 0), head=(-1, 1), eye="half", feelers=-10, near=(54, 47, -14), chips=((72, 56),))]
    home = Stalker(hidden=1, sink=3)
    defeat = [replace(a, move=(-2, 0), head=(-2, 0), eye="wide", feelers=20, near=(58, 40, -56), far=(62, 28, -90), jaw=34, chips=((70, 22), (40, 3))),
              replace(a, sink=3, hidden=0.5, head=(0, 1), eye="shut", feelers=-30, near=(47, 52, -4), far=(46, 44, -20), jaw=6, bubbles=((64, 30, 2), (68, 22, 1))),
              replace(home, sink=6, bubbles=((52, 38, 2), (56, 28, 2), (54, 17, 1))),
              replace(home, move=(-1, 0), sink=1, peek=True, step=(2.4, 0, 2.4), bubbles=((52, 18, 1),))]
    return [[stalker(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Brass Sentry --------------------------------------------------------------------------------------
# A clockwork guard as wide as the door it stands before. It is sorry, but nobody may pass.

S = (90, 71)
S_GROUND = 69
S_OFF = (9, 7)  # its places are written down for a frame that begins here
CLOTH = RAMP["cream"]
FACES = {
    "calm": ("kkkkk\nkaaAk\n.kkk.", "kkkkk\nkaaAk\n.kkk."), "open": (".kkk.\nkaWAk\nkaaAk\n.kkk.", ".kkk.\nkaWAk\nkaaAk\n.kkk."),
    "firm": ("kk...\nkkkkk\nkaWAk\n.kkk.", "...kk\nkkkkk\nkaWAk\n.kkk."), "hurt": ("k....\n.kk..\nkk...", "....k\n..kk.\n...kk"), "shut": (".....\nk...k\n.kkk.", ".....\nk...k\n.kkk."),
}
MUSTACHE = """
...mmm.mmm...
.mMMMmmMMMMm.
mMMmm.m.mmMMm
mmm.......mmm
.m.........m.
"""


@dataclass
class Sentry:
    move: Point = (0, 0)
    lean: float = 0
    drop: float = 0  # how far it has sat down
    head: Point = (0, 0)
    nod: float = 0
    face: str = "calm"
    hat: tuple[float, float, float] = (0, 0, 0)
    ding: int = 0
    key: float = 0
    palm: tuple[Point, Point, float, float] = ((61, 40), (60, 22), 4, 1)  # elbow, hand, its turn and its size
    near: tuple[Point, Point] = ((6, 42), (14, 49))
    step: float = 0
    sit: bool = False
    push: tuple[float, ...] = ()
    puffs: tuple[tuple[float, float, float], ...] = ()
    sparks: tuple[Point, ...] = ()


def glove(at: Point, turn: float, big: float, size: Size = S, ramp: list[str] = CLOTH) -> list[np.ndarray]:
    """An open hand in a white glove. It says: halt."""
    go = lambda points: turned(points, at, turn, big)
    layers = []
    for x, long, a in ((-4.6, 8, -10), (-1.5, 10, -3), (1.6, 9.6, 3), (4.6, 7.4, 11)):
        tip = (x + steady.sin(math.radians(a)) * long, -3 - steady.cos(math.radians(a)) * long)
        layers.append(lined(bulk(tube(size, go([(x, -2), tip]), [3.6 * big, 3.2 * big]), ramp, deep=1, lit=1, glint=False)))
    layers.append(lined(bulk(tube(size, go([(-4, 4), (-8, 0.6), (-9, -3)]), [4.6 * big, 3.8 * big, 3.2 * big]), ramp, deep=1, lit=1, glint=False)))
    palm = shaped(size, go([(-6, -3), (0, -4.4), (6, -3), (6.6, 2), (4.6, 6.4), (0, 7), (-4.6, 6.4), (-6.6, 2)]))
    img = bulk(palm, ramp, deep=1, lit=1, glint=False)
    pixel.paint(img, tube(size, go([(-3, 2.6), (0, 1), (4, 1.4)]), [1, 1, 1]) & palm, ramp[1])
    layers.append(lined(img))
    return layers


def sentry(p: Sentry) -> np.ndarray:
    pivot = (42, 67)

    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - 33, y - 60)], pivot, p.lean)
        return qx + p.move[0], qy + p.move[1] + p.drop

    def on(x: float, y: float) -> Point:
        root = at(33, 22)
        (qx, qy), = turned([(x - 33, y - 22)], root, p.lean * 0.6 + p.nod)
        return qx + p.head[0], qy + p.head[1]

    go = lambda points: [at(*q) for q in points]
    layers = key(S, at(11, 34), 180 + p.lean, p.key, 0.9, "steel")
    dark = RAMP["dark_brass"]

    def arm(shoulder: Point, elbow: Point, hand: Point, ramp: list[str]) -> None:
        layers.append(lined(bulk(tube(S, [shoulder, elbow], [6.6, 6]), ramp, deep=1, lit=1, glint=False)))
        layers.append(lined(bulk(tube(S, [elbow, hand], [6, 7]), ramp, deep=1, lit=1, glint=False)))
        layers.append(lined(bulk(ball(S, elbow, 3.6), STEEL, deep=1, lit=1, glint=False)))

    def boot(x: float, y: float, near: bool) -> None:
        shoe = shaped(S, [(x - 7, y), (x - 6, y - 4), (x - 1, y - 6), (x + 5, y - 4.6), (x + 9, y - 0.6), (x + 8, y + 1), (x - 6, y + 1)]) & above(S, S_GROUND + 0.5)
        layers.append(lined(bulk(shoe, NAVY, deep=1, lit=1)))

    def sole(hip: Point, foot: Point) -> None:
        layers.append(lined(bulk(tube(S, [hip, foot], [8, 7.4]), dark, deep=1, lit=1, glint=False)))
        layers.append(lined(bulk(oval(S, (foot[0] + 2, foot[1] - 2), 4, 6.4, 8) & above(S, S_GROUND + 0.5), NAVY, deep=1, lit=1)))

    if p.sit:
        sole((53 + p.move[0], 62), (68 + p.move[0], 65))
    else:
        layers.append(lined(flat(tube(S, [at(43, 54), (53, 65)], [7, 6.4]), dark[1])))
        boot(52 + p.step, S_GROUND - 0.6, False)
        layers.append(lined(flat(tube(S, [at(23, 54), (32, 65)], [7, 6.4]), dark[2])))
        boot(30, S_GROUND, True)
    # Its body is a door with a round top: two panels of blue enamel, hinges, a lock.
    slab = shaped(S, go([(12, 27), (16, 21.6), (26, 19), (42, 19), (51, 21.6), (54, 27), (54.6, 42), (53, 56), (44, 58), (22, 58), (13, 56), (11.4, 42)]))
    img = bulk(slab, BRASS, deep=3, lit=2)
    for x0, x1 in ((16.6, 30.6), (35.4, 49.4)):
        panel = shaped(S, go([(x0, 30), (x0 + 3, 25), ((x0 + x1) / 2, 23.6), (x1 - 3, 25), (x1, 30), (x1, 52), (x1 - 1, 54), (x0 + 1, 54), (x0, 52)]))
        pixel.paint(img, pixel.grow(panel) & slab, BRASS[0])
        pixel.paint(img, pixel.shift(panel, 1, 1) & slab & ~panel, BRASS[3])
        pixel.paint(img, panel, NAVY[2])
        pixel.paint(img, panel & ~pixel.shift(panel, 2, 2), NAVY[1])
        pixel.paint(img, panel & ~pixel.shift(panel, -1, -1), NAVY[3])
        shine = tube(S, go([(x0 + 4, 40), (x0 + 9, 29)]), [2, 2]) & panel
        pixel.paint(img, shine, NAVY[3])
    middle = tube(S, go([(33, 21), (33, 57)]), [1, 1]) & slab
    pixel.paint(img, middle, BRASS[0])
    layers.append(lined(img))
    for y in (29, 50):
        layers.append(lined(bulk(tube(S, go([(11.6, y), (17, y)]), [3.4, 2.4]), STEEL, deep=1, lit=1, glint=False)))
    lock = shaped(S, go([(29, 39), (33, 37), (37, 39), (37.4, 45), (33, 48), (28.6, 45)]))
    layers.append(lined(bulk(lock, STEEL, deep=1, lit=1, glint=False)))
    x, y = at(33, 42)
    layers.append(stamp(S, ".kk.\nkkkk\n.kk.\n.kk.", {"k": STEEL[0]}, x - 2, y - 2, line=False))
    # A small head on a wide collar.
    layers.append(lined(bulk(tube(S, [on(26, 21), on(40, 21)], [4.4, 4.4]), STEEL, deep=1, lit=1, glint=False)))
    face = shaped(S, [on(*q) for q in ((23.6, 14), (24.6, 6), (33, 4), (41.4, 6), (43, 14), (40, 20.6), (33, 22), (26, 20.6))])
    layers.append(lined(mass(face, on(33, 13), 11, 10, "crown_brass", (0.3, 0.76, 1.12))))
    for rows, (x, y) in zip(FACES[p.face], (on(28.4, 9.8), on(35.6, 9.8))):
        layers.append(stamp(S, rows, {"k": BRASS[0], "a": AMBER[2], "A": AMBER[1], "W": AMBER[4]}, x, y, line=False))
    x, y = on(27.4, 14.8)
    layers.append(stamp(S, MUSTACHE, {"m": NAVY[1], "M": NAVY[3]}, x, y, line=False))
    # The bell of a front desk for a hat.
    hx, hy, tilt = p.hat
    c = on(33 + hx, 6.4 + hy)
    turn = p.lean * 0.6 + p.nod + tilt
    dome = shaped(S, turned([(-10, 0), (-9, -5), (-4, -8.4), (4, -8.4), (9, -5), (10, 0), (0, 1.4)], c, turn))
    layers.append(lined(bulk(tube(S, turned([(0, -8), (0, -10.6)], c, turn), [2.4, 3.4]), BRASS, deep=1, lit=1, glint=False)))
    layers.append(lined(mass(dome, (c[0], c[1] - 3), 11, 8, "steel", (0.3, 0.7, 1.08))))
    layers.append(lined(bulk(tube(S, turned([(-10.4, 0.6), (10.4, 0.6)], c, turn), [2.4, 2.4]), BRASS, deep=1, lit=0, glint=False)))
    # The arm at its side, and the one that matters.
    place = lambda q: (q[0] + p.move[0] + S_OFF[0], q[1] + p.move[1] + S_OFF[1])
    arm(at(13, 29), place(p.near[0]), place(p.near[1]), BRASS)
    layers.append(lined(bulk(ball(S, place(p.near[1]), 4.2), CLOTH, deep=1, lit=1, glint=False)))
    elbow, hand, turn, big = p.palm
    elbow, hand = place(elbow), place(hand)
    wrist = turned([(0, 9)], hand, turn, big)[0]
    arm(at(52, 29), elbow, wrist, BRASS)
    layers += glove(hand, turn, big)
    cuff = turned([(-4.4, 0), (4.4, 0)], wrist, turn, big)
    layers.append(lined(bulk(tube(S, cuff, [4, 4]), NAVY, deep=1, lit=1, glint=False)))
    out = pixel.stack(layers, LINE)
    for i in range(p.ding):  # its hat rings: short lines around it
        for a in (-150, -122, -90, -58, -30):
            ray = tube(S, [polar((c[0], c[1] - 2), a, 13 + i * 4), polar((c[0], c[1] - 2), a, 15 + i * 4)], [1.2, 1.2]) & (out[..., 3] == 0)
            pixel.paint(out, ray, RAMP["bellmetal"][3])
    yy, xx = np.mgrid[0:S[1], 0:S[0]]
    for r in p.push:
        c0 = (hand[0] - 14, hand[1])
        wave = ball(S, c0, r) & ~ball(S, (c0[0] - 2, c0[1]), r - 0.6) & (np.abs(yy - c0[1]) < r * 0.62) & (xx > c0[0]) & (out[..., 3] == 0)
        pixel.paint(out, wave, CLOTH[3])
    for x, y, r in p.puffs:
        pixel.over(out, pixel.outline(puff(S, (x + S_OFF[0], y + S_OFF[1]), r), LINE))
    sparks(out, tuple((x + S_OFF[0], y + S_OFF[1]) for x, y in p.sparks))
    return out


def sentry_poses() -> list[list[np.ndarray]]:
    a = Sentry()
    idle = [a, replace(a, head=(0, 0.6), key=0.25, palm=((61, 40), (60, 22.6), 4, 1)), replace(a, head=(0, 1), key=0.5, face="open", palm=((61, 40.6), (60, 23), 6, 1)), replace(a, head=(0, 0.6), key=0.75, palm=((61, 40), (60, 22.6), 5, 1))]
    # It bows, it steps forward, and then there is a very large hand.
    attack = [replace(a, lean=-3, move=(-3, 0), head=(0, 2), nod=10, face="shut", key=0.2, palm=((62, 42), (55, 31), -20, 0.96)),
              replace(a, lean=5, move=(-3, 0), head=(1, 0), face="firm", ding=1, key=0.5, step=2, palm=((62, 40), (65, 27), 8, 1.24), near=((5, 40), (7, 50))),
              replace(a, lean=9, move=(-3, 0), head=(1, 0), face="firm", ding=2, key=0.8, step=4, palm=((60, 40), (65, 29), 10, 1.42), near=((5, 38), (4, 48)), push=(27,)),
              replace(a, lean=3, move=(-1, 0), face="calm", key=0, step=1, palm=((62, 41), (61, 25), 6, 1.06))]
    hurt = [replace(a, lean=-9, move=(1, 0), head=(-2, 1), nod=-10, face="hurt", hat=(-2, -4, -16), key=0.4, palm=((63, 34), (62, 17), 26, 1), near=((4, 38), (3, 48)), sparks=((60, 48), (50, 6))),
            replace(a, lean=-4, move=(-1, 0), head=(-1, 1), nod=-4, face="hurt", hat=(-1, -1, -6), key=0.4, palm=((62, 38), (61, 21), 14, 1), sparks=((62, 50),))]
    # In the end the spring has run down. It sits, and all its steam goes out in one long sigh.
    seat = replace(a, sit=True, drop=1.6, move=(-2, 0), lean=-2, head=(0, 2), nod=6, face="shut", hat=(1, 1, 6), key=0, near=((8, 44), (20, 55)), palm=((58, 45), (46, 51), 96, 0.9))
    defeat = [replace(hurt[0], ding=1, face="open", palm=((62, 40), (62, 24), 20, 1)),
              replace(seat, drop=-2, move=(0, 0), lean=-6, nod=-6, face="hurt", hat=(-1, -2, -10), palm=((60, 40), (62, 30), 40, 0.96), near=((5, 42), (8, 53)), puffs=((8, 22, 3.6), (56, 14, 3.6), (62, 10, 2.4))),
              replace(seat, puffs=((9, 16, 4.6), (4, 10, 3), (55, 10, 4.6), (62, 5, 3.4))), replace(seat, head=(0, 2.6), nod=8, puffs=((6, 6, 2.6), (62, 3, 2.4)))]
    return [[sentry(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Glass Wisp ----------------------------------------------------------------------------------------
# A light that flew into a bell to see what rang, and has not found the way out.

W = (58, 62)
AIR = ["#123f52", "#1b6673", "#2f9a9a", "#74d6c4", "#ffe9a0", "#fff8dc"]  # inside the bell, from its wall to the light
HEART = ["#e8a04a", "#ffd772", "#fff2b0", "#ffffff"]
for _shade in (*AIR, *HEART):
    LINE.setdefault(pixel.rgb(_shade), AIR[0])


@dataclass
class Wisp:
    move: Point = (0, 0)
    tilt: float = 0
    spirit: Point = (0, 2)  # where the light is, seen from the middle of the bell
    size: float = 6
    face: str = "dreamy"
    glow: float = 1
    sway: float = 0
    bell: Point | None = None  # when it has come down
    fallen: float = 0
    free: bool = False
    rays: float = 0
    rings: int = 0
    motes: tuple[tuple[float, float, int], ...] = ()


WISP_FACES = {"dreamy": "k..k\nk..k\n....\n.kk.", "shut": "....\nk..k\n....\n.kk.", "wide": "k..k\nk..k\n.kk.\n.kk.", "hurt": "k..k\n.kk.\nk..k\n....", "glad": ".k..k.\nk.kk.k\n......\n..kk.."}


def spirit(p: Wisp, c: Point, tail: list[Point]) -> np.ndarray:
    """A drop of light with a tail, painted in rings toward its white heart."""
    img = pixel.new(*W)
    line, wide = smooth([c, *tail], [p.size * 1.7, *[max(p.size * 1.1 - k * p.size * 0.42, 1) for k in range(len(tail))]])
    drop = ball(W, c, p.size) | tube(W, line, wide)
    pixel.paint(img, drop, HEART[1])
    pixel.paint(img, drop & ~pixel.shift(drop, -1, -1), HEART[0])
    inner = ball(W, (c[0] - 0.4, c[1] - 0.4), p.size - 1.2) | tube(W, line, [max(w - 2.6, 0.5) for w in wide])
    pixel.paint(img, inner & drop, HEART[2])
    pixel.paint(img, ball(W, (c[0] - 0.6, c[1] - 0.6), p.size - 2.4), HEART[3])
    rows = WISP_FACES[p.face].split("\n")
    pixel.over(img, stamp(W, WISP_FACES[p.face], {"k": "#1b6673"}, c[0] - len(rows[0]) / 2 + 0.7, c[1] - 2, line=False))
    return img


def wisp(p: Wisp) -> np.ndarray:
    c = p.bell or (29 + p.move[0], 28 + p.move[1])
    tilt = p.tilt
    go = lambda points: turned(points, c, tilt)
    out = pixel.new(*W)
    s = go([p.spirit])[0] if not p.free else (29 + p.spirit[0], 28 + p.spirit[1])
    sway = p.sway
    if not p.free:  # threads of light hang out of the bell
        for k, (x, long) in enumerate(((-7, 13), (0, 19), (7, 12))):
            points = [go([(x, 10)])[0]]
            for n in (1, 2, 3):
                points.append((points[0][0] + steady.sin(sway + n * 1.5 + k) * 1.6 * n * 0.7 - tilt * 0.06 * n, points[0][1] + long * n / 3 * p.glow))
            line, wide = smooth(points, [4, 3, 2, 1])
            mask = tube(W, line, wide)
            pixel.paint(out, pixel.grow(mask) & (out[..., 3] == 0), AIR[2])
            pixel.paint(out, mask, AIR[4])
            pixel.paint(out, tube(W, line[:12], [1] * 12) & mask, "#ffffff")
    wall = shaped(W, go([(-3, -18), (-9, -15), (-12.4, -7), (-13.4, 3), (-17, 11), (0, 13.4), (17, 11), (13.4, 3), (12.4, -7), (9, -15), (3, -18)]))
    img = flat(wall, AIR[0])
    if p.free:
        for color, reach in ((AIR[1], 17), (AIR[2], 11), (AIR[3], 5)):  # an empty glass, only the sky in it
            pixel.paint(img, wall & ball(W, go([(-9, -4)])[0], reach), color)
        pixel.paint(img, wall & (~pixel.shift(wall, -2, -2)), AIR[1])
    else:
        for color, r in zip(AIR[1:], (19, 14.6, 10.6, 8.4, 7)):
            pixel.paint(img, wall & ball(W, s, r * p.glow * p.size / 6), color)
    layers = [lined(img)]
    if not p.free:
        layers.append(spirit(p, s, [(s[0] - 3 + steady.sin(sway) * 1.4, s[1] + p.size + 1), (s[0] + 1.6 * steady.cos(sway), s[1] + p.size + 5)]))
    shine = pixel.new(*W)
    for points, wide, color in (([(-9.6, -10), (-10.6, -3), (-11, 3)], 1.8, "#ffffff"), ([(-6.4, -14), (-8, -12)], 1.6, "#ffffff"), ([(9.8, -4), (10.6, 4)], 1.2, AIR[3]), ([(-12.6, 7), (-9, 8.6)], 1.2, "#ffffff")):
        pixel.paint(shine, tube(W, go(points), [wide] * len(points)) & wall, color)
    layers.append(shine)
    # Its rim and its handle are gold, and so is the ring on top.
    rim, wide = smooth(go([(-17, 10.6), (-9, 13), (0, 13.8), (9, 13), (17, 10.6)]), [2.6] * 5)
    layers.append(lined(bulk(tube(W, rim, wide), BRASS, deep=1, lit=1)))
    band, wide = smooth(go([(-13.2, 1), (-6, 3.4), (0, 4), (6, 3.4), (13.2, 1)]), [1] * 5)
    cap = shaped(W, go([(-5, -16.4), (-3, -19.4), (3, -19.4), (5, -16.4), (0, -15.4)]))
    layers.append(lined(bulk(cap, BRASS, deep=1, lit=1)))
    top = go([(0, -21.6)])[0]
    layers.append(lined(bulk(ball(W, top, 2.8) & ~ball(W, top, 1.1), BRASS, deep=0, lit=1, glint=False)))
    glass = pixel.stack(layers, LINE)
    pixel.over(out, glass)
    if p.rays:
        for i in range(12):
            a = i * 30 + 15
            r0 = 20 + (i % 2) * 2
            r1 = r0 + p.rays * (7 if i % 2 else 4)
            ray = tube(W, [polar(s, a, r0), polar(s, a, r1)], [1.8, 1]) & (out[..., 3] == 0)
            pixel.paint(out, ray, AIR[4])
    for i in range(p.rings):  # the bell rings
        for side in (-1, 1):
            arc = ball(W, c, 20 + i * 3) & ~ball(W, c, 19 + i * 3)
            yy, xx = np.mgrid[0:W[1], 0:W[0]]
            arc &= (np.abs(yy - c[1] - 4) < 6) & ((xx - c[0]) * side > 0) & (out[..., 3] == 0)
            pixel.paint(out, arc, BRASS[3])
    if p.free:
        tail = [(s[0] - 2 + steady.sin(sway) * 2, s[1] + p.size + 2), (s[0] + 2.4 * steady.cos(sway), s[1] + p.size + 6), (s[0] - 1.4, s[1] + p.size + 10)]
        body = spirit(p, s, tail)
        halo = pixel.grow(body[..., 3] > 0)
        pixel.paint(out, halo & (body[..., 3] == 0), AIR[2])
        pixel.over(out, body)
    for x, y, size in p.motes:
        x, y = x + 5, y + 3
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if size else ():
            pixel.put(out, round(x) + dx, round(y) + dy, AIR[3])
        pixel.put(out, round(x), round(y), "#ffffff" if size else AIR[4])
    return out


def wisp_poses() -> list[list[np.ndarray]]:
    a = Wisp(motes=((6, 12, 1), (42, 30, 0), (39, 8, 0)))
    idle = [a, replace(a, move=(0, -1), tilt=3, spirit=(1, 1), sway=1.4, motes=((5, 16, 0), (43, 24, 1), (40, 6, 0))), replace(a, move=(0, -2), tilt=0, spirit=(0, 3), sway=2.8, face="shut", motes=((6, 21, 0), (43, 18, 0), (37, 5, 1))),
            replace(a, move=(0, -1), tilt=-3, spirit=(-1, 2), sway=4.4, motes=((5, 8, 0), (42, 36, 1), (41, 12, 0)))]
    attack = [replace(a, move=(-3, 1), tilt=-12, spirit=(-1, 3), size=4.4, glow=0.9, face="shut", sway=0.6, motes=((8, 6, 0), (42, 40, 0))),
              replace(a, move=(0, -2), tilt=6, spirit=(1, 0), size=7.4, glow=1.1, face="wide", sway=2, rays=0.5, motes=()),
              replace(a, move=(1, -2), tilt=10, spirit=(1, -1), size=8.6, glow=1.2, face="wide", sway=3, rays=1, motes=()),
              replace(a, move=(0, -1), tilt=3, spirit=(0, 1), size=6.4, sway=4, motes=((4, 20, 1), (44, 14, 1)))]
    hurt = [replace(a, move=(-4, 1), tilt=-24, spirit=(4, 4), size=5, face="hurt", sway=5, rings=2, motes=()), replace(a, move=(-2, 0), tilt=12, spirit=(-3, 3), size=5.4, face="hurt", sway=1, rings=1, motes=())]
    # It slips out below, and the bell comes down without it.
    out = Wisp(free=True, bell=(27, 46), tilt=-14, spirit=(7, -7), size=5.6, face="glad", sway=1, motes=((14, 10, 0), (40, 6, 1)))
    defeat = [replace(a, move=(-3, 0), tilt=22, spirit=(2, 6), size=5.4, face="wide", sway=2, rings=1, motes=((40, 14, 1),)),
              replace(out, bell=(23, 33), tilt=28, spirit=(9, 18), size=5, face="wide", sway=2, motes=((40, 30, 0), (20, 52, 0))),
              out, replace(out, spirit=(3, -15), size=5, sway=2.6, motes=((12, 22, 0), (37, 16, 1), (30, 28, 0)))]
    return [[wisp(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Siphon Tick ---------------------------------------------------------------------------------------
# Whoever made the siphons made these as well: small, fat and always thirsty.

T = (48, 34)
T_GROUND = 33
DARK = ["#2b2a40", "#4e3a3c", "#75553f", "#a57c48"]  # the blackened brass of the siphons
for _shade in DARK:
    LINE.setdefault(pixel.rgb(_shade), DARK[0])
STOLEN = ["#16235e", "#2347a8", "#3f86ea", "#86d0ff", "#f0fbff"]
for _shade in STOLEN:
    LINE.setdefault(pixel.rgb(_shade), STOLEN[0])


@dataclass
class Tick:
    move: Point = (0, 0)
    fat: float = 11
    turn: float = 0  # how far the light has swirled
    belly: str = "full"  # full, bright or none
    slack: float = 0  # how far its tongs hang open
    head: Point = (0, 0)
    beak: float = 24  # its angle; 0 is straight ahead
    long: float = 9
    eye: str = "on"  # on, dim, wide, shut
    step: tuple[float, ...] = (0, 0, 0)
    drops: tuple[tuple[float, float], ...] = ()
    burst: float = 0
    sparks: tuple[Point, ...] = ()


def turn_about(q: Point, root: Point, angle: float) -> Point:
    return turned([(q[0] - root[0], q[1] - root[1])], root, angle)[0]


def tick(p: Tick) -> np.ndarray:
    bx, by = 17 + p.move[0], 17.6 + p.move[1]
    hx, hy = 29 + p.move[0] + p.head[0], 22 + p.move[1] + p.head[1]
    layers = []

    def leg(k: int, near: bool) -> None:
        lift = p.step[k if near else 2 - k]
        hip = ((20, 23.6, 27)[k] + p.move[0], 26 + p.move[1] - (0 if near else 1))
        foot = ((6.6, 18.4, 31.6)[k] + (0 if near else 3.4) + p.move[0] * 0.4, T_GROUND - 0.6 - lift - (0 if near else 1.4))
        knee = ((11, 19, 30.6)[k] + (0 if near else 3) + p.move[0], (24.6, 27.6, 25)[k] + p.move[1] - lift * 0.8)
        layers.append(lined(bulk(tube(T, [hip, knee, foot], [2.4, 2.8, 1.2]), IRON if near else FAR, deep=1, lit=1 if near else 0, glint=False)))
        if near:
            layers.append(stamp(T, "bb\nbB", {"b": BRASS[3], "B": BRASS[2]}, knee[0] - 1, knee[1] - 1, line=False))

    for k in range(3):
        leg(k, False)
    if p.belly != "none":
        glass = ball(T, (bx, by), p.fat)
        img = flat(glass, STOLEN[1])
        # Two arms of light turn around each other.
        yy, xx = np.mgrid[0:T[1], 0:T[0]]
        dx, dy = xx + 0.5 - bx, yy + 0.5 - by
        r = steady.hypot(dx, dy)
        swirl = np.round((steady.arctan2(dy, dx) / math.pi + r * 0.075 - p.turn / 180) % 1, 6)
        lift = 1 if p.belly == "bright" else 0
        pixel.paint(img, glass & (swirl < 0.5), STOLEN[2 + lift])
        pixel.paint(img, glass & (swirl < 0.26) & (r > 2), STOLEN[min(3 + lift, 4)])
        pixel.paint(img, glass & (r < 2.4 + lift), STOLEN[4])
        pixel.paint(img, glass & (r > p.fat - 1.5) & (dx + dy > 0), STOLEN[0] if not lift else STOLEN[1])
        shine = tube(T, [(bx - p.fat * 0.62, by - p.fat * 0.1), (bx - p.fat * 0.46, by - p.fat * 0.5), (bx - p.fat * 0.14, by - p.fat * 0.7)], [1.8, 2.2, 1.6]) & glass
        pixel.paint(img, shine, "#ffffff")
        layers.append(lined(img))
    # Two tongs of iron hold the glass, as they hold the cores. Without it they hang open.
    for a0, a1, side in ((-28, -112, -1), (34, 112, 1)):
        hold = [polar((bx, by), a0 + (a1 - a0) * n / 6, p.fat + 0.2) for n in range(7)]
        hold = [hold[0]] + [turn_about(q, hold[0], -p.slack * side) for q in hold[1:]]
        layers.append(lined(bulk(tube(T, hold, [4, 4, 3.6, 3.2, 2.6, 2, 1.2]), IRON, deep=1, lit=1, glint=False)))
    # A collar, the head and its long beak.
    layers.append(lined(bulk(tube(T, [(hx - 5.6, hy - 4), (hx - 6.4, hy + 3.4)], [4, 4]), DARK, deep=1, lit=1, glint=False)))
    skull = shaped(T, [(hx - 5.6, hy - 2.4), (hx - 2, hy - 6.4), (hx + 3.4, hy - 5.4), (hx + 6, hy), (hx + 3.6, hy + 4.4), (hx - 3, hy + 4.6)])
    layers.append(lined(bulk(skull, IRON, deep=1, lit=1, glint=False)))
    look = {"on": ".ddd.\ndRRrd\ndRrrd\ndrrrd\n.ddd.", "wide": "ddddd\ndRRRd\ndRRrd\ndRrrd\nddddd", "dim": ".ddd.\nddddd\ndRrrd\ndrrrd\n.ddd.", "shut": ".....\n.....\nd...d\nddddd\n....."}[p.eye]
    layers.append(stamp(T, look, {"d": RED[0], "r": RED[2], "R": RED[4]}, hx - 1, hy - 3.6, line=False))
    # The eye that is struck out, scratched into its neck.
    layers.append(stamp(T, "b.b\n.r.", {"b": BRASS[3], "r": RED[2]}, hx - 7.4, hy - 1.4, line=False))
    for k in range(3):
        leg(k, True)
    root = (hx + 5, hy + 1.6)
    layers.append(lined(bulk(tube(T, [root, polar(root, p.beak, p.long)], [3.2, 1.2]), STEEL, deep=1, lit=1, glint=False)))
    layers.append(lined(bulk(ball(T, root, 2), DARK, deep=1, lit=1, glint=False)))
    out = pixel.stack(layers, LINE)
    for x, y in p.drops:
        pixel.over(out, pixel.outline(stamp(T, ".a.\naab\nabb\n.b.", {"a": STOLEN[3], "b": STOLEN[2]}, x - 1.5, y - 2, line=False), LINE))
    if p.burst:  # like a soap bubble: only a few bent pieces of its skin, and then drops
        for i in range(9):
            a = i * 40 + 12
            r = p.fat + p.burst * 5
            if a % 360 < 60:
                continue
            piece = [polar((bx, by), a + d, r) for d in (-9, 0, 9)]
            pixel.paint(out, tube(T, piece, [1.2] * 3), STOLEN[3 if i % 2 else 4])
            x, y = polar((bx, by), a + 20, r + 3)
            pixel.put(out, round(x), round(y), STOLEN[3])
    sparks(out, p.sparks, "crystal")
    return out


def tick_poses() -> list[list[np.ndarray]]:
    a = Tick()
    idle = [a, replace(a, turn=45, move=(0, -0.6), fat=11.3), replace(a, turn=90, move=(0, -1), fat=11.6, beak=18, eye="wide"), replace(a, turn=135, move=(0, -0.6), fat=11.3, beak=20)]
    attack = [replace(a, turn=20, move=(-3, 0), fat=10.4, head=(-1, -3), beak=-22, eye="wide", step=(0, 0, 3)),
              replace(a, turn=60, move=(2, 1), fat=10.4, head=(1, 0), beak=16, long=10, eye="on", step=(2, 0, 0)),
              replace(a, turn=130, move=(1, 0), fat=11.8, belly="bright", head=(1, 0), beak=14, long=10, drops=((42, 19), (38, 13))),
              replace(a, turn=180, move=(0, -1), fat=12, belly="bright", beak=30)]
    hurt = [replace(a, turn=-30, move=(-2, -2), fat=10.6, head=(-1, -2), beak=-40, eye="shut", step=(3, 0, 4), sparks=((37, 12), (38, 28))), replace(a, turn=-10, move=(-1, 0), head=(0, 0), beak=-4, eye="dim", sparks=((38, 16),))]
    defeat = [replace(a, turn=60, move=(0, -1), fat=12.8, belly="bright", head=(1, 0), beak=-20, eye="wide", step=(2, 0, 2)),
              replace(a, belly="none", slack=10, head=(-1, 1), beak=-30, eye="wide", burst=0.4, sparks=((8, 8),)),
              replace(a, belly="none", slack=18, move=(-1, 1), head=(0, 0), beak=30, eye="shut", burst=1),
              replace(a, belly="none", slack=26, move=(-3, 0), head=(0, 0), beak=38, eye="dim", step=(3, 0, 3), sparks=((14, 7),))]
    return [[tick(p) for p in row] for row in (idle, attack, hurt, defeat)]


# On the map -----------------------------------------------------------------------------------------
# 24x24, four frames. They face right and wait: in their own way each of them is at work.

F = (24, 24)


def small(parts: list[tuple[str, dict[str, str], float, float]]) -> np.ndarray:
    return pixel.stack([stamp(F, rows, ink, x, y) for rows, ink, x, y in parts], LINE)


def letters(keys: str, *colors: str) -> dict[str, str]:
    return dict(zip(keys, colors))


METAL = letters("dblh", BRASS[1], BRASS[2], BRASS[3], BRASS[4])
DRONE_SMALL = """
...lhbbb...
.lhbbbbbbd.
lbbbbbbbbbd
dkkkkkkkkkd
bwbbbbbbbkd
bwwikkibbbd
bwwikkiwwdd
.bwwiiwwdd.
.lbbbbbbdd.
..bbkkkdd..
...bbddd...
....rr.....
"""


def drone_field() -> list[np.ndarray]:
    ink = METAL | letters("kwir", BRASS[0], GLASS[3], CRYSTAL[2], RED[2])
    blades = (("hsssssssssssd", 5), ("..hssssssd", 6), ("....hsd", 8), ("hss.......\n..ssssss..\n.......ssd", 6))
    out = []
    for i, bob in enumerate((1, 0, 0, 2)):
        rows, x = blades[i]
        img = small([("s\ns\ns", letters("s", STEEL[1]), 11, 5 + bob), (rows, letters("hsd", STEEL[3], STEEL[2], STEEL[1]), x, (4 if i < 3 else 3) + bob), ("rR\nrr", letters("rR", RED[2], RED[3]), 11, 4 + bob),
                     ("lb\nb.", METAL, 4, 17 + bob), ("bd\n.d", METAL, 18, 17 + bob), (DRONE_SMALL, ink, 6, 8 + bob)])
        pixel.put(img, 9, 13 + bob, "#ffffff")
        for x in ((), (3, 4, 18, 19), (4, 5, 6, 16, 17, 18), ())[i]:  # where the blades have just been
            pixel.put(img, x, 5 + bob, STEEL[2])
        out.append(img)
    return out


STALKER_CASTLE = """
....o.o.o.....
.V..ooooo.p.p.
vVv..oo..pp.pp
vvvV..o...ppp.
vvvVV.gg..pp..
.vv.ggGGg.pp..
.vvgGGgGGgp...
..wgGgGGggWw..
.wWWggggwWwww.
.wwwswwwswwws.
wWwwwsWwwsWwws
wwwswwwswwwsss
suswuswuswusuu
"""
STALKER_CLAW = """
.wWwBB..
wWuWwBBB
wuWuwBBb
wWuWwb..
bwwwbb.b
.bbbbbbb
..bbbbb.
"""


def stalker_field() -> list[np.ndarray]:
    ink = letters("soVvgGpwWubB", PLATE[1], GOLD[2], LILAC[0], LILAC[3], RAMP["macchia"][2], RAMP["macchia"][3], PINK[2], PLATE[2], PLATE[3], PLATE[0], BODY[2], BODY[3])
    dark = letters("bB", BODY[1], BODY[2])
    feelers = ("..B\n.B.\n.B.\nB..", ".B.\n.B.\n.B.\nB..", "B..\nB..\n.B.\nB..", ".B.\n.B.\n.B.\nB..")
    out = []
    for i, (bob, half) in enumerate(((0, False), (1, False), (1, True), (0, False))):
        img = small([("B..b\nB..b\nBB.b\n.Bbb\n..bb", dark, 19, 8 + bob), (".b..b..b\n.b..b..b", dark, 3, 21), (feelers[i], ink, 17, 4 + bob), ("bBBbb..\nbBBBbb.\nbbbbbbb", ink, 13, 13 + bob),
                     (STALKER_CASTLE, ink, 1, 7 + bob), ("ww.ww\nww.ww\n.b..b", ink | letters("w", "#fff7e4"), 14, 9 + bob), ("b..b..b\nb..b..b", ink, 2, 21), (STALKER_CLAW, ink, 15, 16)])
        for x in (15, 18):
            pixel.put(img, x, 10 + bob, "#1c1a3a")
            pixel.put(img, x, 9 + bob, BODY[2] if half else "#1c1a3a")
            if half:
                pixel.put(img, x - 1, 9 + bob, BODY[2])
        out.append(img)
    return out


SENTRY_SMALL = """
...lbbbbbd...
.lbNNNkNNNbd.
lbNnnNkNnnNbd
lbNnnNkNnnNbd
lbNnnsssnnNbd
lbNnnskssnNbd
lbNnnnsNnnNbd
lbNnnNkNnnNbd
lbNNNNkNNNNbd
.bbbbbbbbbdd.
"""
SENTRY_HEAD = """
...b....
.hhss...
hhsssst.
bbbbbbbd
.lbbbbd.
.kakakd.
.mmbmmd.
.mbbbmd.
"""


def sentry_field() -> list[np.ndarray]:
    ink = METAL | letters("Nnskhtam", NAVY[1], NAVY[2], STEEL[3], BRASS[0], STEEL[4], STEEL[2], AMBER[2], NAVY[3])
    cloth = letters("cC", CLOTH[2], CLOTH[1])
    keys = (("ss\ns.\nss", 1), ("ss\nss\nss", 1), ("s\ns\ns", 2), ("ss\nss\nss", 1))
    out = []
    for i, (nod, eyes) in enumerate(((0, "a"), (0, "a"), (1, "a"), (1, "k"))):
        up = 6 + (i == 2)
        out.append(small([(keys[i][0], ink, keys[i][1], 13), ("nnnn", ink, 6, 22), ("nnnn", ink, 12, 22), (SENTRY_SMALL, ink, 5, 12), ("lb\nbb\nbb\nbd\ncc\ncc", ink | cloth, 3, 13),
                          (SENTRY_HEAD, ink | {"a": ink[eyes]}, 7, 4 + nod), ("bb\nbd", ink, 18, 14), ("c.c.c.\nc.c.c.\nccccCc\nccccC.\n.cCC..", cloth, 17, up), ("NNNN", ink, 18, up + 6)]))
    return out


WISP_SMALL = """
......bb......
.....b..b.....
.....bbbb.....
....eeeeee....
...eWeddeee...
..eWddddede...
..eWddcccdde..
..eWdcyyycde..
..eddyWWWydd..
.eedcyWWWycde.
.eddcyWWWycde.
.eWdcyyyycdde.
eeddccyycccdde
lbbbbbbbbbbbbd
"""


def wisp_field() -> list[np.ndarray]:
    ink = METAL | letters("edcyW", AIR[1], AIR[2], AIR[3], HEART[1], "#ffffff")
    threads = ("..y...y...\n..y...y..y\n......y...", "..y..y...y\n.....y..y.\n....y.....", ".y...y..y.\n..y..y....\n......y...", "...y..y.y.\n..y...y..y\n.......y..")
    out = []
    for i, bob in enumerate((1, 0, 0, 1)):
        img = pixel.new(*F)
        pixel.grid(img, 7, 18 + bob, threads[i], {"y": HEART[1]})
        pixel.over(img, small([(WISP_SMALL, ink, 5, 3 + bob)]))
        pixel.grid(img, 11, 11 + bob, "k.k\n...\n.k." if i != 2 else "...\nk.k\n.k.", {"k": AIR[1]})
        x, y = ((2, 6), (21, 9), (3, 13), (20, 5))[i]
        pixel.put(img, x, y, AIR[4])
        out.append(img)
    return out


TICK_SMALL = """
...iiIIIii....
..iiAAAiiii...
.aWAaaaaiii...
aWAaaAAaa.ii..
aWaaAWWAaacIIi
aAaaAWWaaciRRr
aaAaaAaaaciRrr
.aAAaaaAaciiii
..aaAAAa.c.ii.
"""


def tick_field() -> list[np.ndarray]:
    base = letters("iIcRr", IRON[2], IRON[3], DARK[3], RED[4], RED[2])
    legs = ("..bi...bi..bi.\n.i....i.....i.\ni.....i.....i.", ".bi...bi....bi\ni.....i.....i.\ni....i.....i..")
    out = []
    for i, bob in enumerate((1, 0, 0, 1)):  # the light in its belly swells and sinks
        deep, light = ((STOLEN[1], STOLEN[2]), (STOLEN[1], STOLEN[3]), (STOLEN[2], STOLEN[3]), (STOLEN[2], STOLEN[3]))[i]
        out.append(small([(TICK_SMALL, base | letters("aAW", deep, light, STOLEN[4]), 3, 10 + bob), ("bb..\n.bss\n...ss", letters("bs", DARK[3], STEEL[3]), 17, 17 + bob), (legs[i in (1, 2)], letters("bi", BRASS[3], IRON[2]), 4, 20)]))
    return out


def main() -> None:
    save("en_security_drone", drone_poses())
    save("en_reef_stalker", stalker_poses())
    save("en_brass_sentry", sentry_poses())
    save("en_glass_wisp", wisp_poses())
    save("en_siphon_tick", tick_poses())
    save("field_en_security_drone", [drone_field()])
    save("field_en_reef_stalker", [stalker_field()])
    save("field_en_brass_sentry", [sentry_field()])
    save("field_en_glass_wisp", [wisp_field()])
    save("field_en_siphon_tick", [tick_field()])


if __name__ == "__main__":
    main()
