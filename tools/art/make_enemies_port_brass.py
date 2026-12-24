"""The small enemies of Port Brass, in battle and on the map: three machines that have run wild and two
bandits.

They stand on the left and face right. Battle rows are idle, attack, hurt and defeat. The machines come
apart when they are beaten, and the bandits sit down and see stars.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, RAMP, ball, blade, bulk, flat, gear, lens, lined, poly, polar, sparks, spring, stamp, tube, turned
from rig import Point, Rig, between

BRASS, DARK, STEEL, IRON, ENAMEL = (RAMP[n] for n in ("brass", "dark_brass", "steel", "iron", "enamel"))
AMBER = RAMP["amber"]
OFF = [IRON[0], RAMP["iron_far"][1], RAMP["iron_far"][2], IRON[2], IRON[3]]
PALE = [RAMP["static"][0], RAMP["static"][1], RAMP["static"][3], "#dfe1e2", "#ffffff"]


def save(name: str, rows: list[list[np.ndarray]]) -> None:
    h, w = rows[0][0].shape[:2]
    pixel.save(pixel.sheet(rows, 4), f"enemies/{name}.png")
    if not name.startswith("field_"):
        (pixel.ASSETS / f"enemies/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


# Rogue Clockwork Parrot ----------------------------------------------------------------------------
# A toy from the bell tower's choir. The small horn on its back says again whatever it has heard.

P = (48, 44)
PX, PY = 4, 4  # the poses are written for 40x40
NOTE = "..kk\n..kwk\n..k.k\n.kk..\nkkk..\n.k..."


@dataclass
class Parrot:
    move: Point = (0, 0)
    tilt: float = 0
    head: Point = (0, 0)
    look: float = 0
    beak: float = 0
    eye: str = "on"  # on, shut, dim or off
    wing: tuple[float, float] | None = None  # angle and spread; folded without
    tail: float = 142
    legs: str = "stand"  # stand, tuck or splay
    horn: float = 0  # how far it blares: it grows by a pixel or two
    crest: float = 0
    neck: bool = False
    notes: tuple[Point, ...] = ()
    sparks: tuple[Point, ...] = ()
    feathers: tuple[tuple[float, float, float, str], ...] = ()


def parrot(p: Parrot) -> np.ndarray:
    pivot = (19, 26)

    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - pivot[0], y - pivot[1])], pivot, p.tilt)
        return qx + p.move[0] + PX, qy + p.move[1] + PY

    ground = P[1] - 3
    layers = []
    if p.wing:
        for i in range(3):
            layers.append(blade(P, at(23, 20), p.wing[0] + 34 + p.wing[1] * i / 2, 14, 5, "toy_blue"))
    for a, long, ramp in ((9, 13, "toy_blue"), (-9, 14, "toy_green"), (0, 17, "toy_red")):
        layers.append(blade(P, at(14, 28), p.tail + p.tilt + a, long, 5, ramp))
    # The horn behind its shoulder.
    layers.append(lined(bulk(tube(P, [at(15, 23), at(10.4, 17.6)], [3, 2.6]), DARK, deep=1, lit=1)))
    size = 4.6 + p.horn
    mouth = at(7 - p.horn * 0.3, 12 - p.horn * 0.4)
    layers.append(lined(bulk(poly(P, [at(10, 19), at(12.4, 17), (mouth[0] + size * 0.78, mouth[1] - size * 0.7), (mouth[0] - size * 0.7, mouth[1] + size * 0.8)]), BRASS, deep=1, lit=1)))
    layers.append(lined(bulk(ball(P, mouth, size), BRASS, deep=1, lit=1)))
    layers.append(flat(ball(P, mouth, size - 1.7), BRASS[0]))
    layers.append(flat(ball(P, (mouth[0] + 0.8, mouth[1] + 0.8), size - 2.8), BRASS[1]))
    # Legs.
    for hip, foot, ramp in ((at(22, 32), (24 + PX, ground), "dark_brass"), (at(17, 33), (17 + PX, ground), "brass")):
        if p.legs == "tuck":
            foot = (hip[0] - 4, hip[1] + 4)
        elif p.legs == "splay":
            foot = (hip[0] + (7 if ramp == "brass" else 9), ground)
        layers.append(lined(flat(tube(P, [hip, foot], [2.4, 2]) | tube(P, [(foot[0] - 2, foot[1]), (foot[0] + 3, foot[1])], [1.7, 1.4]), RAMP[ramp][2])))
    # Body: a tin barrel of faded red with a pale belly.
    shell = tube(P, [at(16, 29), at(19, 24.6), at(22, 19)], [11, 16, 14])
    body = bulk(shell, RAMP["toy_red"], deep=2, lit=1)
    belly = shell & tube(P, [at(22, 31), at(25.6, 24)], [6, 7])
    pixel.paint(body, belly, RAMP["toy_red"][3])
    pixel.paint(body, belly & ~pixel.shift(belly, -1, -1), RAMP["toy_red"][2])
    seam = tube(P, [at(11, 26), at(26, 30)], [1, 1]) & shell
    pixel.paint(body, seam, RAMP["toy_red"][0])
    layers.append(lined(body))
    # Head.
    hx, hy = at(24.6, 11.6)
    hx, hy = hx + p.head[0], hy + p.head[1]
    if p.neck:
        layers.append(spring(P, at(22, 17), (hx - 1, hy + 4), 6, 3.4))
    go = lambda points, extra=0.0: turned(points, (hx, hy), p.look + extra)
    for a, long, ramp in ((-104, 8, "toy_green"), (-136, 9, "toy_blue"), (-164, 8, "toy_green")):
        layers.append(blade(P, go([(-2, -4)])[0], a + p.look - p.crest, long, 3.6, ramp))
    if p.beak > 2:
        layers.append(lined(flat(poly(P, [*go([(3, 1), (10, 2)], -p.beak * 0.4), *go([(9, 5), (3, 4)], p.beak * 0.6)]), RAMP["red"][1])))
    layers.append(lined(bulk(poly(P, go([(3, 1.6), (8, 3), (7, 6.4), (3, 5.4)], p.beak * 0.6)), DARK, deep=1, lit=0)))
    skull = ball(P, (hx, hy), 7.2)
    img = bulk(skull, RAMP["toy_red"], deep=2, lit=1)
    layers.append(lined(img))
    layers.append(lined(bulk(ball(P, go([(2.6, 0.8)])[0], 4.3), ENAMEL, deep=1, lit=0)))
    upper = poly(P, go([(4, -3.6), (8.6, -2.6), (11.4, 1), (11.6, 5), (10, 8), (8.6, 4.4), (4, 3)], -p.beak * 0.4))
    layers.append(lined(bulk(upper, BRASS, deep=1, lit=1)))
    eye = go([(2, 0)])[0]
    glass = {"on": AMBER, "shut": OFF, "dim": [AMBER[0], AMBER[0], AMBER[1], AMBER[2], AMBER[2]], "off": OFF}[p.eye]
    img = flat(ball(P, eye, 2.5), glass[0])
    pixel.paint(img, ball(P, eye, 1.6), glass[2])
    if p.eye == "on":
        pixel.put(img, math.floor(eye[0] - 0.6), math.floor(eye[1] - 0.6), glass[4])
    if p.eye == "shut":
        pixel.paint(img, ball(P, eye, 2.5), ENAMEL[2])
        pixel.paint(img, tube(P, [(eye[0] - 1.6, eye[1] + 0.6), (eye[0] + 1.6, eye[1] + 0.6)], [1, 1]), ENAMEL[0])
    layers.append(img)
    # The near wing.
    shoulder = at(20, 20)
    if p.wing:
        a, spread = p.wing
        for i in range(4):
            layers.append(blade(P, shoulder, a + spread * (1 - i / 3), 12 + i * 1.6, 5, "toy_blue"))
        for i in range(2):
            layers.append(blade(P, shoulder, a + spread * (0.75 - i * 0.5), 8.4, 5, "toy_green"))
    else:
        for i, (long, ramp) in enumerate(((16, "toy_blue"), (14, "toy_blue"), (10, "toy_green"))):
            layers.append(blade(P, at(20 + i * 1.2, 19 + i * 0.6), 124 + p.tilt - i * 9, long, 5.4, ramp))
    layers.append(lined(bulk(ball(P, shoulder, 3.4), BRASS, deep=1, lit=1)))
    out = pixel.stack(layers, LINE)
    for x, y, angle, ramp in p.feathers:
        pixel.over(out, pixel.stack([blade(P, (x + PX, y + PY), angle, 7, 3.6, ramp)], LINE))
    for x, y in p.notes:
        pixel.over(out, pixel.outline(stamp(P, NOTE, {"k": BRASS[4], "w": BRASS[3]}, x + PX, y + PY, line=False), LINE))
    sparks(out, tuple((x + PX, y + PY) for x, y in p.sparks))
    return out


def parrot_poses() -> list[list[np.ndarray]]:
    a = Parrot()
    idle = [a, replace(a, head=(0, 1), tail=144), replace(a, head=(1, 1), look=12, tail=146, crest=8, eye="shut"), replace(a, head=(0.6, 0.6), look=6, tail=144, crest=4)]
    attack = [replace(a, tilt=-8, move=(-2, 2), head=(-1, 1), beak=0, wing=(-120, -46), horn=0.6, crest=10),
              replace(a, tilt=14, move=(2, -4), head=(0, 1), look=-14, beak=36, wing=(-112, -56), legs="tuck", horn=2, crest=-16, tail=158, notes=((-2, 20), (35, 24))),
              replace(a, tilt=32, move=(-3, 0), head=(1, 1), look=6, beak=20, wing=(-168, -34), legs="tuck", horn=1.4, crest=20, tail=160),
              replace(a, tilt=4, move=(0, -2), head=(1, 0), beak=8, wing=(160, 34), legs="tuck", horn=0.4, tail=136)]
    hurt = [replace(a, tilt=-20, move=(-3, 0), head=(-2, 1), look=-24, beak=30, eye="shut", wing=(-140, -50), crest=-20, neck=True, sparks=((33, 12), (30, 30)), feathers=((35, 22, 40, "toy_green"), (33, 5, -50, "toy_blue"))),
            replace(a, tilt=-8, move=(-2, 1), head=(-1, 2), look=-6, beak=8, eye="shut", wing=(150, 40), sparks=((34, 18),))]
    # In the end it sits with its legs stretched out, and its head has rolled away on the spring.
    heap = replace(a, tilt=-22, move=(-5, 5), head=(17, 14), look=14, eye="off", wing=(140, 34), legs="splay", neck=True, crest=-10, tail=168, feathers=((24, 38, 190, "toy_green"),))
    defeat = [replace(a, tilt=-10, move=(-1, 1), head=(0, -2), look=-14, beak=34, eye="dim", wing=(-150, -40), neck=True, horn=1.4, sparks=((8, 5), (36, 18), (29, 33))),
              replace(a, tilt=-20, move=(-4, 4), head=(11, 4), look=20, beak=24, eye="dim", wing=(160, 30), legs="splay", neck=True, tail=164, sparks=((38, 4), (24, 30)), feathers=((34, 30, 60, "toy_green"),)),
              heap, replace(heap, look=20, head=(17, 14.6))]
    return [[parrot(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Gear Mite -----------------------------------------------------------------------------------------
# Cogs that have crept out of the works and walk about on their own. A grey light turns inside them.

M = (48, 40)


@dataclass
class Mite:
    x: float = 0
    y: float = 0
    turn: float = 0
    rear: float = 0  # how far the head cog is raised
    step: tuple[float, float, float] = (0, 0, 0)
    jaw: float = 0
    light: str = "on"  # on, bright, dim or off
    sparks: tuple[Point, ...] = ()
    rings: tuple[float, ...] = ()


def mite(p: Mite) -> np.ndarray:
    layers = []
    cx, cy = 18 + p.x, 18 + p.y
    hx, hy = 33 + p.x, 22 + p.y - p.rear
    ground = M[1] - 3

    def leg(hip: float, reach: float, lift: float, near: bool) -> None:
        """Two thin rods with a brass joint that stands out to the side."""
        top = (cx + hip, cy + (8 if near else 7))
        foot = (19 + hip + reach + p.x * 0.4, ground - lift - (0 if near else 2))
        knee = ((top[0] + foot[0]) / 2 + (2.4 if reach > 0 else -2.4), (top[1] + foot[1]) / 2 - 2.4)
        rods = tube(M, [top, knee, foot], [2.6, 2.4, 1.6] if near else [2, 2, 1.4])
        layers.append(lined(bulk(rods, IRON, deep=0, lit=1) if near else flat(rods, RAMP["iron_far"][2])))
        if near:
            layers.append(lined(flat(ball(M, knee, 1.5), BRASS[3])))

    legs = ((-9, -6), (0, 1), (11, 5))
    for i, (hip, reach) in enumerate(legs):
        leg(hip + 4, reach + 1, p.step[(i + 1) % 3], False)
    glass = {"on": PALE, "bright": [PALE[1], PALE[2], PALE[3], "#ffffff", "#ffffff"], "dim": [PALE[0], PALE[0], PALE[1], PALE[1], PALE[2]], "off": OFF}[p.light]
    # Feelers, jaws and the head cog.
    for dx, lean in ((-1, -2), (2, 3)):
        layers.append(lined(flat(tube(M, [(hx + dx, hy - 5), (hx + dx + lean, hy - 11)], [1.4, 1.2]) | ball(M, (hx + dx + lean, hy - 11.4), 1.4), DARK[3])))
    for way in (-1, 1):
        a = way * (18 + p.jaw)
        q = polar((hx, hy + 2), a, 7)
        layers.append(lined(bulk(tube(M, [q, polar((hx, hy + 2), a * 0.9, 10), polar((hx, hy + 2), a * 0.35, 12)], [2.6, 2.2, 1.2]), STEEL, deep=0, lit=1, glint=False)))
    layers.append(gear(M, (cx - 2.4, cy + 1), 13, 12, -p.turn, "dark_brass", deep=2.6))  # a second plate behind
    for i, (hip, reach) in enumerate(legs):
        leg(hip, reach, p.step[i], True)
    layers.append(gear(M, (cx, cy), 12, 12, p.turn, "brass", spokes=6, deep=2.6))
    layers += lens(M, (cx, cy), 3.4, glass, "iron", 1.4)
    layers.append(gear(M, (hx, hy), 7.6, 9, p.turn * 1.4 + 10, "dark_brass", deep=1.8))
    layers += lens(M, (hx + 1, hy), 3.4, glass, "iron", 1.3)
    out = pixel.stack(layers, LINE)
    for r in p.rings:  # grey rings leave its eye, broken like bad reception
        ring = ball(M, (hx + 2, hy), r) & ~ball(M, (hx + 2, hy), r - 1.4)
        yy, xx = np.mgrid[0:M[1], 0:M[0]]
        ring &= (xx > hx + 4) & ((yy + int(r)) % 4 != 0) & (out[..., 3] == 0)
        pixel.paint(out, ring, PALE[3])
        pixel.paint(out, pixel.shift(ring, 1, 0) & (out[..., 3] == 0), PALE[1])
    sparks(out, p.sparks)
    return out


def apart(i: int) -> np.ndarray:
    """The cogs roll away from one another and fall over."""
    layers = []
    spots = (((15, 23, 12, 12, 20), (34, 22, 7.6, 9, -30)), ((13, 24, 12, 12, 38), (39, 28.4, 7.6, 9, 60)))[i]
    for k, (x, y, r, teeth, turn) in enumerate(spots):
        layers.append(gear(M, (x, y), r, teeth, turn, "brass" if k == 0 else "dark_brass", spokes=6 if k == 0 else 0, deep=2.4 if k == 0 else 1.8))
    for x, y, a in (((6, 34, 8), (26, 31, -40), (43, 34, 10)), ((24, 35, 4), (27, 32.4, -24), (45, 35, 0)))[i]:
        layers.append(lined(bulk(tube(M, [polar((x, y), a, -3.4), polar((x, y), a, 3.4)], [2, 2]), IRON, deep=0, lit=1)))
    for x, y in ((27, 25),) if i == 0 else ((29, 33.4),):
        layers += lens(M, (x, y), 2.4, OFF if i else [PALE[0], PALE[0], PALE[1], PALE[2], PALE[3]], "iron", 1.3)
    out = pixel.move(pixel.stack(layers, LINE), 0, 2)
    if i == 0:
        sparks(out, ((26, 9), (43, 13), (5, 9)))
    return out


def mite_poses() -> list[list[np.ndarray]]:
    a = Mite()
    idle = [a, replace(a, turn=7.5, y=1, jaw=8), replace(a, turn=15, y=1, jaw=14, light="bright"), replace(a, turn=22.5, jaw=6)]
    attack = [replace(a, x=-3, y=2, turn=30, rear=1, jaw=30, light="dim", step=(0, 1, 2)),
              replace(a, x=-1, y=-2, turn=60, rear=5, jaw=44, light="bright", step=(0, 0, 5), rings=(9,), sparks=((26, 4),)),
              replace(a, x=1, y=0, turn=100, rear=4, jaw=50, light="bright", step=(0, 2, 3), rings=(9, 13.4)),
              replace(a, turn=120, rear=1, jaw=10, rings=(12,))]
    hurt = [replace(a, x=-3, y=-2, turn=-20, rear=5, jaw=40, light="dim", step=(3, 0, 5), sparks=((41, 8), (29, 31), (4, 6))), replace(a, x=-2, y=1, turn=-10, jaw=16, light="dim", sparks=((43, 12),))]
    defeat = [mite(replace(a, x=-1, y=1, turn=14, rear=3, jaw=50, light="bright", step=(0, 3, 0), sparks=((42, 5), (4, 7), (24, 33)))), mite(replace(a, y=4, turn=30, rear=-3, jaw=60, light="dim", sparks=((27, 8),))), apart(0), apart(1)]
    return [[mite(p) for p in row] for row in (idle, attack, hurt)] + [defeat]


# Neon Moth -----------------------------------------------------------------------------------------
# A sign that got tired of hanging over a door. Two glass tubes for wings on a little iron fitting.

N = (56, 46)
UPPER = [(0, 0), (2, -10), (9, -17), (17, -18), (21, -13), (19, -6), (11, -1), (0, 0)]
UPPER_IN = [(4, -4), (7, -10), (12, -13), (16, -12), (15, -7), (9, -4)]
LOWER = [(0, 2), (9, 2), (15, 6), (15, 12), (9, 15), (3, 11), (0, 2)]
LOWER_IN = [(5, 6), (10, 7), (10, 11), (6, 10)]


@dataclass
class Moth:
    y: float = 0
    x: float = 0
    flap: float = 1  # 1 is wide open, near 0 is shut
    lift: float = 0  # how far the wings point up, in degrees
    glow: str = "on"  # on, bright, low or off
    lean: float = 0
    eye: str = "on"
    glints: tuple[Point, ...] = ()
    sparks: tuple[Point, ...] = ()
    crack: bool = False
    down: float = 1  # below 1 the wings lie flat on the ground


def tube_glow(img: np.ndarray, mask: np.ndarray, name: str, glow: str, far: bool = False) -> None:
    """A tube of light: its white heart, its color and a dark rim of the same color."""
    ramp = RAMP[name]
    glass = [IRON[0], RAMP["iron_far"][2], RAMP["static"][2], RAMP["static"][3], PALE[3]]
    line, side, heart = {"on": (ramp[1], ramp[2], ramp[3]), "bright": (ramp[2], ramp[3], ramp[4]), "low": (ramp[0], ramp[1], ramp[2]), "off": (glass[0], glass[1], glass[3])}[glow]
    if far:
        line, side, heart = (ramp[0], ramp[1], ramp[2]) if glow in ("on", "bright") else (line, side, side)
    pixel.paint(img, pixel.grow(mask, True) & ~mask, line if glow != "off" else glass[0])
    pixel.paint(img, mask, side)
    pixel.paint(img, mask & pixel.shift(mask, 1, 1) & pixel.shift(mask, 0, 1) | mask & ~pixel.shift(mask, 1, 1), heart)


def moth(p: Moth) -> np.ndarray:
    cx, cy = 31 + p.x, 23 + p.y
    out = pixel.new(*N)

    def wing(side: int, far: bool) -> None:
        for points, inner, name in ((LOWER, LOWER_IN, "tube_cyan"), (UPPER, UPPER_IN, "tube_pink")):
            shaped = []
            for loop in (points, inner):
                shaped.append([(x * side * p.flap * (0.62 if far else 1.06), y * p.down) for x, y in loop])
            place = [turned(loop, (cx + side * 1.4, cy), side * p.lift + p.lean) for loop in shaped]
            inside = poly(N, place[0])
            # A thin wire net holds the glass.
            yy, xx = np.mgrid[0:N[1], 0:N[0]]
            net = inside & ((xx + yy) % 5 == 0)
            pixel.paint(out, net & (out[..., 3] == 0), RAMP["iron_far"][2] if not far else RAMP["iron_far"][1])
            tube_glow(out, tube(N, place[0], [2.2] * len(points)), name, p.glow, far)
            if p.flap > 0.45:
                tube_glow(out, tube(N, [*place[1], place[1][0]], [1.5] * (len(inner) + 1)), "tube_cyan" if name == "tube_pink" else "tube_pink", p.glow, far)

    wing(1, True)
    f = []
    # The fitting: a ribbed iron body with a ceramic cap, a loose plug for a tail, two white lamps as eyes.
    tail = turned([(-1, 6), (-3, 12), (-8, 14)], (cx, cy), p.lean)
    f.append(lined(flat(tube(N, tail, [1.4, 1.4, 1.4]), IRON[1])))
    f.append(lined(flat(poly(N, turned([(-13, 12), (-8, 12), (-8, 16), (-13, 16)], (cx, cy), p.lean)), DARK[3])))
    f.append(flat(tube(N, turned([(-15, 13), (-13, 13)], (cx, cy), p.lean), [1, 1]) | tube(N, turned([(-15, 15), (-13, 15)], (cx, cy), p.lean), [1, 1]), STEEL[2]))
    body = tube(N, turned([(-1, 9), (0, 3), (1, -3)], (cx, cy), p.lean), [4, 7, 8])
    img = bulk(body, IRON, deep=2, lit=1)
    for y in (1, 4, 7):
        a, b = turned([(-6, y), (6, y)], (cx, cy), p.lean)
        pixel.paint(img, tube(N, [a, b], [1, 1]) & body, IRON[0])
    f.append(lined(img))
    head = turned([(2.4, -7)], (cx, cy), p.lean)[0]
    for a, b in ((-1.6, -4), (2, 4.4)):
        feeler = tube(N, [(head[0] + a, head[1] - 3), (head[0] + b * 0.8, head[1] - 9), (head[0] + b * 1.7, head[1] - 11)], [1.2, 1.2, 1.2])
        img = pixel.new(*N)
        tube_glow(img, feeler, "tube_cyan", p.glow)
        f.append(img)
    f.append(lined(bulk(ball(N, head, 5.2), RAMP["limewash"], deep=2, lit=1)))
    looks = {"on": "kkk.kk\nkWk.Wk\nkkk.kk", "off": "......\n......\nkkk.kk", "hurt": "k....k\n.k..k.\nk....k"}[p.eye]
    f.append(stamp(N, looks, {"k": IRON[0], "W": "#ffffff"}, head[0] - 2.6, head[1] - 1, line=False))
    pixel.over(out, pixel.stack(f, LINE))
    wing(-1, False)
    f = [lined(bulk(ball(N, (cx - 1.4, cy), 2.6), BRASS, deep=1, lit=1))]
    pixel.over(out, pixel.stack(f, LINE))
    for k, spot in enumerate(p.glints):
        sparks(out, (spot,), "tube_pink" if k % 2 else "tube_cyan")
    if p.crack:
        pixel.paint(out, tube(N, [(cx - 17, cy - 9), (cx - 14, cy - 7), (cx - 15, cy - 4)], [1, 1, 1]), "#ffffff")
    sparks(out, p.sparks)
    return out


def moth_poses() -> list[list[np.ndarray]]:
    a = Moth()
    idle = [a, replace(a, flap=0.72, y=-1, lift=6), replace(a, flap=0.4, y=-2, lift=12), replace(a, flap=0.74, y=-1, lift=4)]
    attack = [replace(a, flap=0.24, x=-4, y=2, lift=18, glow="low", lean=-8), replace(a, flap=0.8, x=2, y=-2, glow="on", lean=6), replace(a, flap=1.08, x=3, y=1, lift=-6, glow="bright", lean=6, glints=((52, 8), (50, 34), (5, 40), (3, 6))), replace(a, flap=0.86, x=1, glints=((51, 12), (8, 41)))]
    hurt = [replace(a, x=-4, y=1, flap=0.6, lift=-16, glow="low", eye="hurt", lean=-22, sparks=((44, 11), (47, 28))), replace(a, x=-2, y=2, flap=0.8, lift=-8, glow="low", eye="hurt", lean=-8, sparks=((38, 14),))]
    fallen = replace(a, x=-1, y=12, flap=1.1, lift=14, down=0.5, glow="off", eye="off", lean=0, crack=True)
    defeat = [replace(a, x=-2, y=1, flap=0.9, lift=-6, glow="bright", eye="hurt", lean=-12, sparks=((45, 9), (8, 38))), replace(a, x=-2, y=5, flap=0.7, lift=-26, glow="low", eye="hurt", lean=-20, down=0.8, sparks=((42, 14),)), fallen, fallen]
    return [[moth(p) for p in row] for row in (idle, attack, hurt, defeat)]


# What both bandits share ---------------------------------------------------------------------------

FAIR, TAN = RAMP["skin"], RAMP["skin_tan"]
STAR = "..y..\n.yyy.\nyyxyy\n.y.y."
# Three rows for the near and the far eye, then the mouth.
FACES = {
    "open": ("XX WX WY", "XX WX WY", "bMMb"), "sly": ("bb XX WY", "bb XX WY", "MMMb"), "grin": ("XX WX WY", "XX WX WY", "WWWW"), "shout": ("XX WX WY", "XX WX WY", "bKKb"),
    "hurt": ("Xb bX Xb", "bX Xb bX", "KKKb"), "dizzy": ("bX XX Xb", "Xb XX bX", "bKKb"), "calm": ("bb bb XX", "bb bb XX", "bMMb"),
}


def wear(rows: str, look: str) -> str:
    """A head grid with an expression. In the grid 11 is the near eye, 22 the far eye and 3333 the mouth."""
    near, far, mouth = FACES[look]
    lines, eye = [], 0
    for row in rows.strip("\n").split("\n"):
        if "11" in row:
            row = row.replace("11", near.split()[eye]).replace("22", far.split()[eye])
            eye += 1
        lines.append(row.replace("3333", mouth))
    return "\n".join(lines)


def stars(out: np.ndarray, at: Point, wide: float, turn: float) -> None:
    """Three little stars that walk around a head."""
    size = (out.shape[1], out.shape[0])
    for i in range(3):
        a = math.radians(turn + 120 * i)
        x, y = at[0] + steady.cos(a) * wide, at[1] + steady.sin(a) * wide * 0.3
        pixel.over(out, pixel.outline(stamp(size, STAR, {"y": BRASS[3], "x": BRASS[4]}, x - 2, y - 2, line=False), LINE))


def shoe(rig: Rig, hip: Point, foot: Point, bend: float, cloth: str, boot: str, thick: float, low: float = 0.45) -> list[np.ndarray]:
    """A leg with its boot, whose toe points right. `low` is where the boot starts on the shin."""
    fx, fy = foot
    k = thick / 4.4
    ankle = (fx - 0.6, fy - 2.2 * k)
    knee = between(hip, ankle, bend)
    top = (knee[0] * (1 - low) + ankle[0] * low, knee[1] * (1 - low) + ankle[1] * low)
    sole = pixel.poly(rig.w, rig.h, [(fx + 4 * k, fy + 1), (fx + 3.4 * k, fy - 1.2 * k), (fx + k, fy - 2.6 * k), (fx - 2.6 * k, fy - 2.6 * k), (fx - 2.8 * k, fy + 1)])
    img = rig.tone(sole | rig.limb_mask([top, ankle], [thick, thick - 0.6]), RAMP[boot])
    pixel.paint(img, rig.limb_mask([(top[0] - thick * 0.4, top[1]), (top[0] + thick * 0.4, top[1])], [1.8, 1.8]), RAMP[boot][3])
    return [rig.limb([hip, knee, top], [thick + 0.8, thick, thick - 0.4], cloth), rig.layer(img)]


def cask(size: tuple[int, int], at: Point, angle: float, roll: float = 0, scale: float = 1) -> list[np.ndarray]:
    """A barrel. At 0 it stands upright, at 90 it lies on its side; `roll` moves the staves around it."""
    go = lambda points: turned(points, at, angle, scale)
    wood = RAMP["wood"]
    mask = poly(size, go([(-7, -12), (7, -12), (9.6, -5), (10, 0), (9.6, 5), (7, 12), (-7, 12), (-9.6, 5), (-10, 0), (-9.6, -5)]))
    img = bulk(mask, wood, deep=2, lit=2)
    for k in range(5):
        x = steady.sin(math.radians(-80 + (k * 36 + roll) % 180)) * 9.6
        pixel.paint(img, tube(size, go([(x * 0.72, -12), (x, 0), (x * 0.72, 12)]), [1, 1, 1]) & mask, wood[1])
    layers = [lined(img)]
    for y in (-7.6, 7.6):
        layers.append(lined(bulk(tube(size, go([(-10, y), (10, y)]), [2.6 * scale, 2.6 * scale]) & mask, IRON, deep=1, lit=1)))
    return layers


# Dockside Bandit -----------------------------------------------------------------------------------
# A half-grown pickpocket. Hat, boots and sack are all too large, and the grin is the largest of them.

B = (52, 52)
BX, BY = 2, 4  # the poses are written for 48x48
BR = Rig(*B)
B_INK = palette.keys(uhij="plum") | dict(zip("aBbc", (FAIR[1], FAIR[1], FAIR[2], FAIR[3]))) | dict(zip("efg", RAMP["redbrown"][1:])) | {
    "X": RAMP["eye"][0], "W": "#fffaf0", "Y": RAMP["leaf"][2], "M": "#8f4038", "K": "#7a2f3a", "y": BRASS[2], "Z": BRASS[3], "q": RAMP["toy_green"][2], "n": FAIR[1]}
TRICORN = """
.......jjjih........
.....jjjiiiihh......
....jjiiiiiiihh.....
....jiiiqqiiihh.....
ZZ.jjiiiqqiiiihh..yy
jiZZyiiiiiiiiihyyyyh
.jiiiZZyyyyyyyyiiihh
..jiiiiiiiiiiiiiihh.
...hhhiiiiiiiihhh...
......hhhhhhhh......
"""
URCHIN = """
....gg.fgg......
..gggfgffffgg...
.gfffffffffffe..
.gffefffeffeffe.
..gffccbbbbbbb..
.gffefbbbbbbbbb.
.ffeffb11bb22bb.
ggfeabb11bb22bbb
.gfebab11bb22bcn
...fabbbbbbbbbbn
...eabnbnbbnbbb.
....abbb3333bb..
.....aabbbbbb...
.......aaaa.....
"""
COIN = (".ZZ.\nZyyo\nZyyo\n.oo.", ".Z.\nZyo\nZyo\n.o.", "Z\ny\ny\no")


@dataclass
class Thief:
    head: Point = (17, 11)
    chest: Point = (22.6, 22)
    hip: Point = (22, 34)
    far_foot: Point = (27, 46)
    near_foot: Point = (19, 46)
    far_hand: Point = (28, 30)
    near_hand: Point = (32, 28)
    bend: tuple[float, float] = (-1.4, -1.4)  # far knee, near knee
    elbow: tuple[float, float] = (-2, 3.4)
    face: str = "grin"
    hat: Point = (0, 0)  # how far it has slipped
    sack: Point = (-11, 5)
    fat: float = 1  # how full the sack is
    reach: bool = False  # an open hand with fingers
    sit: bool = False
    stars: float | None = None
    coins: tuple[tuple[float, float, int], ...] = ()


def coin(out: np.ndarray, x: float, y: float, look: int) -> None:
    ink = {"Z": BRASS[4], "y": BRASS[3], "o": BRASS[2]}
    pixel.over(out, pixel.outline(stamp((out.shape[1], out.shape[0]), COIN[look % 3], ink, x - 1.5, y - 2, line=False), LINE))


def thief(p: Thief) -> np.ndarray:
    move = lambda q: (q[0] + BX, q[1] + BY)
    p = replace(p, **{name: move(getattr(p, name)) for name in ("head", "chest", "hip", "far_foot", "near_foot", "far_hand", "near_hand")})
    (cx, cy), (hx, hy) = p.chest, p.hip
    layers = []
    # The sack on his back, with a patch, and its neck over the far shoulder.
    sx, sy = cx + p.sack[0], cy + p.sack[1]
    sack = poly(B, [(sx + x * p.fat, sy + y * p.fat) for x, y in ((3, -9), (7, -7), (7.4, 2), (5, 8), (-2, 9.4), (-7, 6.4), (-8, 0), (-5, -5.6))])
    img = bulk(sack, RAMP["canvas"], deep=2, lit=1)
    for a, b in (((2, -7), (-3, 1)), ((5, -6), (4, 3))):
        pixel.paint(img, tube(B, [(sx + a[0], sy + a[1]), (sx + b[0], sy + b[1])], [1, 1]) & sack, RAMP["canvas"][1])
    pixel.paint(img, poly(B, [(sx - 5, sy + 1), (sx - 0.6, sy + 0.4), (sx, sy + 5), (sx - 4.4, sy + 5.4)]) & sack, RAMP["toy_blue"][2])
    pixel.paint(img, tube(B, [(sx - 4.4, sy + 5.4), (sx, sy + 5)], [1, 1]) & sack, RAMP["toy_blue"][1])
    layers.append(lined(img))
    if not p.sit:
        layers.append(lined(bulk(tube(B, [(sx + 4, sy - 7.6), (cx - 2, cy - 1)], [4, 3.4]), RAMP["canvas"], deep=1, lit=1)))
    layers += shoe(BR, (hx + 2, hy), p.far_foot, p.bend[0], "olive_far", "umber", 4.6, 0.6)

    def arm(shoulder: Point, hand: Point, bend: float) -> None:
        """A rolled sleeve, a thin bare arm and a hand."""
        elbow = between(shoulder, hand, bend)
        layers.append(BR.limb([elbow, hand], [3.4, 3], "skin"))
        layers.append(BR.limb([shoulder, elbow], [4.8, 4.8], "cream"))
        cuff = between(shoulder, elbow, 0)
        layers.append(BR.limb([(cuff[0] * 0.3 + elbow[0] * 0.7, cuff[1] * 0.3 + elbow[1] * 0.7), elbow], [4.6, 4.6], "red", line=False, lit=0))
        layers.append(BR.limb([hand], [4], "skin"))
        if p.reach:
            for a in (-52, -12, 28):
                layers.append(BR.limb([hand, polar(hand, a, 3.8)], [1.6, 1.4], "skin", line=False, lit=0, dark=0))

    arm((cx + 3, cy + 2), p.far_hand, p.elbow[0])
    layers += shoe(BR, (hx - 1.6, hy), p.near_foot, p.bend[1], "olive", "umber", 4.8, 0.6)
    # A striped shirt that somebody larger has worn before.
    body = poly(B, [(cx - 4, cy - 1), (cx + 4, cy - 1), (cx + 5.6, cy + 4), (hx + 5.4, hy + 1), (hx + 2, hy + 3), (hx - 5, hy + 2), (cx - 5.4, cy + 4)])
    img = bulk(body, RAMP["cream"], deep=1, lit=1, glint=False)
    for k in range(4):
        y = cy + 2.4 + k * 3.4
        x = cx + (hx - cx) * (y - cy) / max(hy - cy, 1)
        stripe = tube(B, [(x - 7, y - 0.6), (x, y + 0.6), (x + 7, y - 0.4)], [1.4, 1.4, 1.4]) & body
        pixel.paint(img, stripe, RAMP["red"][2])
        pixel.paint(img, stripe & ~pixel.shift(body, -1, -1), RAMP["red"][1])
    layers.append(lined(img))
    # A rope for a belt.
    layers.append(lined(flat(tube(B, [(hx - 4.6, hy - 1.4), (hx + 5, hy - 1.4)], [2, 2]), RAMP["canvas"][2])))
    layers.append(lined(flat(tube(B, [(hx + 3, hy - 1), (hx + 3.6, hy + 3)], [1.4, 1.2]), RAMP["canvas"][3])))
    layers.append(BR.grid(wear(URCHIN, p.face), B_INK, p.head[0], p.head[1] - 4))
    scarf = poly(B, [(cx - 5, cy - 2), (cx + 6, cy - 2.4), (cx + 6, cy + 0.6), (cx + 2, cy + 4), (cx - 2, cy + 1.6), (cx - 5, cy + 1)])
    layers.append(lined(bulk(scarf, RAMP["red"], deep=1, lit=1, glint=False)))
    arm((cx - 2.6, cy + 3), p.near_hand, p.elbow[1])
    x, y = p.head[0] - 2 + p.hat[0], p.head[1] - 7 + p.hat[1]
    layers.append(blade(B, (x + 5, y + 5), -122, 9, 3.6, "toy_green"))
    layers.append(BR.grid(TRICORN, B_INK, x, y))
    out = pixel.stack(layers, LINE)
    for spot in p.coins:
        coin(out, spot[0] + BX, spot[1] + BY, spot[2])
    if p.stars is not None:
        stars(out, (p.head[0] + 8, p.head[1] - 5), 12, p.stars)
    return out


def thief_poses() -> list[list[np.ndarray]]:
    a = Thief()
    low = replace(a, head=(17, 12), chest=(22.6, 23), near_hand=(32, 30))
    # He tosses a coin while he waits.
    idle = [replace(a, face="sly", coins=((34.5, 25, 0),)), replace(a, near_hand=(32, 26), coins=((36.5, 18, 1),)), replace(low, coins=((37.5, 12, 2),)), replace(low, face="sly", coins=((36.5, 21, 1),))]
    attack = [replace(a, head=(14, 17), chest=(20, 28), hip=(17, 37), far_foot=(24, 46), near_foot=(12, 46), near_hand=(26, 34), far_hand=(28, 32), bend=(-4, -4), elbow=(-2, 3), face="sly", sack=(-11, 3)),
              replace(a, head=(24, 9), chest=(28, 21), hip=(22, 31), far_foot=(33, 44), near_foot=(10, 45), near_hand=(40, 25), far_hand=(39, 19), bend=(-3, 1), elbow=(-1, 1), sack=(-13, 2), reach=True),
              replace(a, head=(24, 15), chest=(28, 26), hip=(20, 34), far_foot=(33, 46), near_foot=(8, 46), near_hand=(42, 30), far_hand=(41, 25), bend=(-4, 0), elbow=(0, 1), sack=(-14, 0), reach=True),
              replace(a, head=(16, 10), chest=(21, 21), hip=(21, 33), near_foot=(16, 46), near_hand=(35, 15), far_hand=(29, 29), elbow=(-2, 4), coins=((37.5, 9, 0),), fat=1.08)]
    hurt = [replace(a, head=(11, 11), chest=(18, 22), hip=(20, 34), far_foot=(29, 45), near_foot=(18, 46), near_hand=(30, 21), far_hand=(29, 17), elbow=(3, 2), face="hurt", hat=(-2, -4), sack=(-10, 8), coins=((40, 14, 1), (37, 30, 2))),
            replace(a, head=(14, 12), chest=(20, 23), near_hand=(30, 9.6), far_hand=(28, 31), elbow=(-2, 5), face="hurt", hat=(0, 1))]
    # He sits down hard, and his hat slides over his forehead.
    sit = replace(a, head=(14, 20), chest=(19, 31), hip=(18, 42), far_foot=(35, 45), near_foot=(33, 46), near_hand=(24, 43), far_hand=(27, 42), bend=(-2, -2), elbow=(3, -2), face="dizzy", hat=(1, 2), sack=(-11, 7), fat=0.86, sit=True)
    defeat = [replace(hurt[0], head=(10, 12), hat=(-4, -6), coins=((42, 18, 0), (38, 32, 1), (33, 8, 2))),
              replace(sit, head=(13, 16), chest=(18, 27), hip=(18, 39), far_foot=(35, 42), near_foot=(32, 44), near_hand=(10, 40), far_hand=(30, 28), hat=(-2, -5), face="hurt", coins=((38, 24, 1), (43, 36, 0))),
              replace(sit, stars=10, coins=((41, 45, 0), (5, 45, 0))), replace(sit, stars=70, head=(15, 20), coins=((41, 45, 0), (5, 45, 0)))]
    return [[thief(p) for p in row] for row in (idle, attack, hurt, defeat)]


# Bandit Bruiser ------------------------------------------------------------------------------------
# As wide as he is tall. He has never been asked to carry fewer than one barrel.

R = (64, 60)
RR = Rig(*R)
R_INK = dict(zip("aBbc", (TAN[1], TAN[1], TAN[2], TAN[3]))) | dict(zip("hij", RAMP["hair_black"][1:])) | dict(zip("prs", RAMP["red"][1:])) | {
    "q": RAMP["red"][1], "X": RAMP["eye"][0], "W": "#fffaf0", "Y": RAMP["umber"][2], "M": "#5e2a2c", "K": "#5e2030", "n": TAN[1], "y": BRASS[3], "o": BRASS[2]}
BRUTE = """
.....ssssrr.....
...sssrrrrrrr...
..ssrrrrrrrrrr..
q.srrrrrrrrrrrr.
rqppppppppppppp.
rrqabbbbbbbbbb..
.qhhbhhhbbhhhb..
..hhbb11bb22bbb.
.jhhab11bb22bbcn
.yhiab11bb22bbnn
.ohiijjjjbjjjj..
..hiijiihhiiihh.
..hiiih3333iih..
...hiiihhhhiih..
...hhiiiiiiihh..
....hhiiiiihh...
......hhhhh.....
"""


@dataclass
class Brute:
    head: Point = (27, 12)
    chest: Point = (31, 30)
    hip: Point = (30, 45)
    far_foot: Point = (38, 58)
    near_foot: Point = (23, 58)
    far_hand: Point = (45, 42)
    near_hand: Point = (15, 29)
    elbow: tuple[float, float] = (-3, 4)
    bend: tuple[float, float] = (-1.4, 1)
    face: str = "open"
    barrel: tuple[float, float, float] | None = (15, 17, 74)  # its middle and how it is turned
    roll: float = 0
    front: bool = False  # the barrel is in front of him
    worn: bool = False  # the barrel is around him
    stars: float | None = None


def brute(p: Brute) -> np.ndarray:
    (cx, cy), (hx, hy) = p.chest, p.hip
    layers = []
    barrel = cask(R, p.barrel[:2], p.barrel[2], p.roll, 1.24 if p.worn else 1) if p.barrel else []

    def arm(shoulder: Point, hand: Point, bend: float) -> None:
        """A round shoulder, a forearm like a loaf and a leather band."""
        elbow = between(shoulder, hand, bend)
        wrist = (elbow[0] * 0.3 + hand[0] * 0.7, elbow[1] * 0.3 + hand[1] * 0.7)
        layers.append(RR.limb([shoulder, elbow], [9.4, 7.4], "skin_tan"))
        layers.append(RR.limb([elbow, ((elbow[0] + wrist[0]) / 2, (elbow[1] + wrist[1]) / 2), wrist], [7, 8, 5.6], "skin_tan"))
        layers.append(RR.limb([wrist], [5.8], "leather"))
        layers.append(RR.limb([hand], [6.6], "skin_tan"))

    layers += shoe(RR, (hx + 5, hy), p.far_foot, p.bend[0], "umber", "leather", 7.4, 0.5)
    arm((cx + 9, cy + 1), p.far_hand, p.elbow[0])
    if not p.front and not p.worn:
        layers += barrel
    layers += shoe(RR, (hx - 5, hy), p.near_foot, p.bend[1], "umber", "leather", 7.8, 0.5)
    if p.worn:
        layers += barrel
    else:
        # An undershirt over a round belly, and a vest that has not met itself in years.
        body = tube(R, [(cx, cy + 2), ((cx + hx) / 2 + 1.6, (cy + hy) / 2 + 2), (hx, hy)], [20, 26, 22])
        layers.append(lined(bulk(body, RAMP["cream"], deep=2, lit=0, glint=False)))
        seat = body & (np.arange(R[1])[:, None] > hy)
        img = bulk(seat, RAMP["umber"], deep=1, lit=0)
        pixel.paint(img, tube(R, [(hx + 0.6, hy + 4), (hx, hy + 12)], [1, 1]) & seat, RAMP["umber"][1])
        layers.append(img)
        for points, lit in (([(cx - 14, cy - 12), (cx + 1, cy - 9), (cx + 0.6, cy + 4), (hx - 1.6, hy + 1), (hx - 16, hy + 1)], 2),
                            ([(cx + 8, cy - 10), (cx + 16, cy - 8), (hx + 17, hy), (hx + 11.6, hy), (cx + 11, cy + 6)], 0)):
            layers.append(lined(bulk(body & poly(R, points), RAMP["teal"], deep=1, lit=lit)))
        belt = body & tube(R, [(hx - 13, hy + 0.6), (hx, hy + 2.6), (hx + 13, hy + 0.6)], [3.8, 3.8, 3.8])
        layers.append(lined(bulk(belt, RAMP["leather"], deep=1, lit=1)))
        layers.append(stamp(R, "yyyyy\nyoooo\nyo.oo\nyoooo\noooon", {"y": BRASS[3], "o": BRASS[2], "n": BRASS[1]}, hx + 1, hy))
    layers.append(RR.grid(wear(BRUTE, p.face), R_INK, *p.head))
    if p.front:
        layers += barrel
    arm((cx - 9, cy + 1), p.near_hand, p.elbow[1])
    out = pixel.stack(layers, LINE)
    if p.stars is not None:
        stars(out, (p.head[0] + 8, p.head[1] + 1), 14, p.stars)
    return out


def brute_poses() -> list[list[np.ndarray]]:
    a = Brute()
    low = replace(a, head=(27, 13), chest=(31, 31), near_hand=(15, 30), barrel=(15, 18, 75))
    idle = [a, low, replace(low, far_hand=(45, 43), barrel=(15, 18, 76), face="calm"), replace(a, near_hand=(15, 29.4), barrel=(15, 17.4, 75))]
    # The barrel goes up, over and away.
    attack = [replace(a, head=(25, 17), chest=(29, 34), hip=(28, 47), near_foot=(18, 58), far_hand=(41, 15), near_hand=(14, 16), elbow=(3, 4), barrel=(28, 11, 84), face="shout"),
              replace(a, head=(29, 16), chest=(33, 33), hip=(28, 46), far_foot=(42, 58), near_foot=(16, 58), far_hand=(54, 28), near_hand=(41, 34), barrel=(50, 22, 100), roll=40, elbow=(-3, -3), front=True, face="shout"),
              replace(a, head=(31, 20), chest=(34, 36), hip=(26, 46), far_foot=(40, 58), near_foot=(13, 58), far_hand=(51, 40), near_hand=(43, 44), barrel=(54, 48, 90), roll=90, elbow=(-2, -3), front=True, face="shout"),
              replace(a, head=(29, 15), chest=(33, 32), hip=(28, 46), far_foot=(41, 58), near_foot=(18, 58), far_hand=(53, 36), near_hand=(44, 41), elbow=(-3, -3), barrel=None, face="grin")]
    hurt = [replace(a, head=(20, 13), chest=(27, 31), hip=(29, 46), far_foot=(40, 57), near_hand=(16, 33), far_hand=(47, 28), elbow=(4, 5), barrel=(12, 13, 50), face="hurt"),
            replace(a, head=(25, 13), chest=(30, 31), barrel=(14, 17, 66), face="hurt", far_hand=(44, 38))]
    # It comes down again, and he is under it.
    stuck = replace(a, head=(23, 14), chest=(31, 37), hip=(30, 50), far_foot=(50, 57), near_foot=(46, 58), far_hand=(50, 47), near_hand=(12, 48), elbow=(-3, 4), barrel=(31, 42, 4), worn=True, face="dizzy")
    defeat = [replace(hurt[0], barrel=(22, 9, 20), near_hand=(12, 22), far_hand=(44, 18)),
              replace(a, head=(23, 8), chest=(30, 29), hip=(29, 46), barrel=(30, 34, -6), worn=True, near_hand=(9, 26), far_hand=(50, 24), face="hurt"),
              replace(stuck, stars=0), replace(stuck, head=(24, 14), stars=60)]
    return [[brute(p) for p in row] for row in (idle, attack, hurt, defeat)]


# On the map ----------------------------------------------------------------------------------------
# 24x24, four frames of waiting. All of them look to the right.

F = (24, 24)
FR = Rig(*F)
PARROT_SMALL = """
..........gB........
.........BBrsr......
.yyy.....rssrrr.....
yYzzy...rrwwrrzz....
yzooy...rrwXwzzzz...
yzoozy..rrwwwyzzyy..
.yyyzy.qrrrrrq.yyy..
....yzrrrrrr...yy...
....rBYzrrrss..y....
...rBBzyrrsss.......
...bBBggrrsss.......
..bBBgggrrsss.......
..bBBggrrrss........
.rrbBqrrrrs.........
rrr..qqrrq..........
rr...y..y...........
.....yy.yy..........
"""
THIEF_SMALL = """
...g...jji........
...gg.jjiiih......
....gjjiigih......
..z.jiiiiiih..z...
..iyzyyyyyyyyyi...
...hiiiiiiiiih....
....ffbXbbXbb.....
.mm.fabXbbXbbb....
mllmfabbbbbbb.....
lllkmrsssrr.......
lllllkrrrrv.......
lppllkwwrwv.......
lppllkrrrrq.......
klllkkwwwwv.......
.kkkk.tttttt......
......gggGG.......
"""
THIEF_LEGS = """
.....gg..GG...
.....nn..nn...
.....nnn.nnn..
"""
BRUTE_SMALL = """
.......ssrrr........
......ssrrrrr.......
.....qqqqqqqqq......
......hbXbbXb.......
......habXbbXbb.....
......hiiihiih......
.....tThiiiihTT.....
....TtTwhiihwTTT....
....TtTwwhhwwtTT....
....tTTwwwwwwvTT....
....tTTwwwwwwvTT....
.....TTwwwwwvvT.....
.....llllYyllll.....
.....ggggyyggg......
"""
CASK_SMALL = """
.ixxxxxxi..
uiwwwwwwiu.
xiwwwwwwiw.
xivvvvvviw.
wiwwwwwwiw.
wivvvvvviv.
.iuuuuuui..
"""
BRUTE_LEGS = """
.....gggg..gggg.....
.....nnnn..nnnn.....
.....nnnnn.nnnnn....
"""


def parrot_field() -> list[np.ndarray]:
    red, green, blue = RAMP["toy_red"], RAMP["toy_green"], RAMP["toy_blue"]
    ink = dict(zip("qrs", red[1:])) | {"g": green[2], "B": blue[2], "b": blue[1], "w": ENAMEL[2], "X": AMBER[2], "y": BRASS[2], "z": BRASS[3], "Y": BRASS[4], "o": BRASS[1]}
    out = []
    for i, dy in enumerate((0, 1, 1, 0)):
        rows = PARROT_SMALL.strip("\n").split("\n")
        if i == 2:
            rows[4] = rows[4].replace("X", "k")
        legs = "\n".join(rows[-2:])
        body = "\n".join(rows[:-2])
        out.append(pixel.stack([FR.grid(legs, ink, 2, 21), FR.grid(body, ink | {"k": ENAMEL[0]}, 2, 6 + dy)], LINE))
    return out


def mite_field() -> list[np.ndarray]:
    out = []
    for i, dy in enumerate((0, 1, 1, 0)):
        turn = i * 11.25
        layers = []
        for hip, foot, ramp in ((6, 5.5, "iron_far"), (13, 13.5, "iron_far"), (4, 2.5, "iron"), (10, 10.5, "iron"), (17, 18.5, "iron")):
            knee = ((hip + foot) / 2 + (1 if foot > hip else -1), 18 + dy)
            layers.append(lined(flat(tube(F, [(hip, 15 + dy), knee, (foot, 21.6)], [1.6, 1.6, 1.4]), RAMP[ramp][3])))
        layers.append(lined(flat(tube(F, [(18, 11 + dy), (20, 7 + dy)], [1.1, 1.1]) | tube(F, [(16.4, 11 + dy), (16, 7 + dy)], [1.1, 1.1]), DARK[3])))
        layers.append(gear(F, (8.5, 11.5 + dy), 7.6, 9, turn, "brass", deep=1.8))
        layers += lens(F, (8.5, 11.5 + dy), 2.6, PALE, "iron", 0.4)
        layers.append(gear(F, (17.6, 14 + dy), 4.6, 7, 10 - turn, "dark_brass", deep=1.4))
        layers += lens(F, (18, 14 + dy), 2, PALE, "iron", 0.3)
        out.append(pixel.stack(layers, LINE))
    return out


def moth_field() -> list[np.ndarray]:
    out = []
    for flap, dy in ((1, 0), (0.72, -1), (0.42, -1), (0.72, 0)):
        img = pixel.new(*F)
        cx, cy = 12.5, 12.5 + dy
        for side, far in ((1, True), (-1, False)):
            for loop, name in ((LOWER, "tube_cyan"), (UPPER, "tube_pink")):
                points = [(cx + side * (0.8 + x * 0.46 * flap * (0.8 if far else 1)), cy + y * 0.5) for x, y in loop]
                tube_glow(img, tube(F, points, [1.5] * len(points)), name, "on", far)
        body = [lined(bulk(tube(F, [(cx, cy - 1), (cx - 0.4, cy + 5)], [4, 2.4]), IRON, deep=1, lit=1)), lined(bulk(ball(F, (cx + 0.6, cy - 3), 2.9), RAMP["limewash"], deep=1, lit=1)),
                stamp(F, "X.X", {"X": IRON[0]}, cx, cy - 3, line=False)]
        for a, b in ((-0.6, -2.6), (1.8, 3.8)):
            body.insert(0, flat(tube(F, [(cx + a, cy - 5), (cx + b, cy - 9)], [1, 1]), RAMP["tube_cyan"][2]))
        pixel.over(img, pixel.stack(body, LINE))
        out.append(img)
    return out


def thief_field() -> list[np.ndarray]:
    plum, canvas = RAMP["plum"], RAMP["canvas"]
    ink = dict(zip("hij", plum[1:])) | dict(zip("klm", canvas[1:])) | {
        "g": RAMP["olive"][2], "G": RAMP["olive"][1], "f": RAMP["redbrown"][2], "a": FAIR[1], "b": FAIR[2], "X": RAMP["eye"][0], "y": BRASS[2], "z": BRASS[3], "p": RAMP["toy_blue"][2],
        "q": RAMP["red"][1], "r": RAMP["red"][2], "s": RAMP["red"][3], "w": RAMP["cream"][2], "v": RAMP["cream"][1], "t": canvas[1], "n": RAMP["umber"][2]}
    out = []
    for i, dy in enumerate((0, 0, 1, 1)):
        layers = [FR.grid(THIEF_LEGS, ink, 3, 20, line=False), FR.grid(THIEF_SMALL, ink, 2, 4 + dy)]
        layers.append(FR.limb([(10.4, 15.4 + dy), (13, 17.4 + dy)], [2.6, 2.6], "cream", lit=0, dark=0))
        layers.append(FR.limb([(15, 16.6 + dy)], [2.4], "skin", lit=0, dark=0))
        img = pixel.stack(layers, LINE)
        spot = ((17, 14), (18, 10), (19, 7), (18, 12))[i]  # his coin goes up and comes down
        pixel.over(img, pixel.outline(stamp(F, "zY\nyz", {"Y": BRASS[4], "z": BRASS[3], "y": BRASS[2]}, *spot, line=False), LINE))
        out.append(img)
    return out


def brute_field() -> list[np.ndarray]:
    teal, black = RAMP["teal"], RAMP["hair_black"]
    ink = {"q": RAMP["red"][1], "r": RAMP["red"][2], "s": RAMP["red"][3], "h": black[1], "i": black[2], "a": TAN[1], "b": TAN[2], "X": RAMP["eye"][0], "t": teal[3], "T": teal[2],
           "w": RAMP["cream"][2], "v": RAMP["cream"][1], "l": RAMP["leather"][1], "Y": BRASS[3], "y": BRASS[2], "g": RAMP["umber"][2], "n": RAMP["leather"][2],
           "u": RAMP["wood"][1], "v": RAMP["wood"][1], "x": RAMP["wood"][3]}
    wood = ink | {"i": IRON[3], "w": RAMP["wood"][2]}
    out = []
    for i, dy in enumerate((0, 1, 1, 0)):
        rows = BRUTE_SMALL.replace("X", "a") if i == 2 else BRUTE_SMALL
        layers = [FR.grid(BRUTE_LEGS, ink, 2, 20, line=False), FR.limb([(18, 13 + dy), (19.6, 17 + dy)], [3.6, 3.4], "skin_tan", lit=0)]
        layers.append(FR.grid(CASK_SMALL, wood, 1, 5 + dy))
        layers.append(FR.grid(rows, ink, 2, 6 + dy))
        layers.append(FR.limb([(7, 14.6 + dy), (4.6, 15.4 + dy), (4.4, 12.6 + dy)], [3.8, 3.6, 3.2], "skin_tan"))
        out.append(pixel.stack(layers, LINE))
    return out


def main() -> None:
    save("en_rogue_parrot", parrot_poses())
    save("en_gear_mite", mite_poses())
    save("en_neon_moth", moth_poses())
    save("en_dock_bandit", thief_poses())
    save("en_bandit_bruiser", brute_poses())
    save("field_en_rogue_parrot", [parrot_field()])
    save("field_en_gear_mite", [mite_field()])
    save("field_en_neon_moth", [moth_field()])
    save("field_en_dock_bandit", [thief_field()])
    save("field_en_bandit_bruiser", [brute_field()])


if __name__ == "__main__":
    main()
