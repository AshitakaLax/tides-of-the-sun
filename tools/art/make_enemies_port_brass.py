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
from clockwork import LINE, RAMP, ball, blade, bolts, bulk, flat, gear, lens, lined, poly, polar, puff, sparks, spring, stamp, tube, turned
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
    bolts: tuple[tuple[Point, ...], ...] = ()  # crooked grey lightning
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
    for path in p.bolts:
        mask = tube(M, list(path), [1.2] * len(path))
        pixel.paint(out, pixel.grow(mask) & (out[..., 3] == 0), PALE[1])
        pixel.paint(out, mask, "#ffffff")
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
        for points, inner, name in ((LOWER, LOWER_IN, "neon_cyan"), (UPPER, UPPER_IN, "neon_pink")):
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
                tube_glow(out, tube(N, [*place[1], place[1][0]], [1.5] * (len(inner) + 1)), "neon_cyan" if name == "neon_pink" else "neon_pink", p.glow, far)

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
        tube_glow(img, feeler, "neon_cyan", p.glow)
        f.append(img)
    f.append(lined(bulk(ball(N, head, 5.2), RAMP["limewash"], deep=2, lit=1)))
    looks = {"on": "kkk.kk\nkWk.Wk\nkkk.kk", "off": "......\n......\nkkk.kk", "hurt": "k....k\n.k..k.\nk....k"}[p.eye]
    f.append(stamp(N, looks, {"k": IRON[0], "W": "#ffffff"}, head[0] - 2.6, head[1] - 1, line=False))
    pixel.over(out, pixel.stack(f, LINE))
    wing(-1, False)
    f = [lined(bulk(ball(N, (cx - 1.4, cy), 2.6), BRASS, deep=1, lit=1))]
    pixel.over(out, pixel.stack(f, LINE))
    for k, spot in enumerate(p.glints):
        sparks(out, (spot,), "neon_pink" if k % 2 else "neon_cyan")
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


def main() -> None:
    save("en_rogue_parrot", parrot_poses())
    save("en_gear_mite", mite_poses())
    save("en_neon_moth", moth_poses())


if __name__ == "__main__":
    main()
