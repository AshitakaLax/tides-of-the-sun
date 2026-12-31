"""Warden Prime, the machine that keeps the vault under the Causeway: a lantern as big as a gatehouse.

Somebody once ordered it to protect the vault from everyone, and nobody ever took the order back. Its chest is a
great lamp behind six shutters that close over it like the lids of an eye; it looks at you through one searchlight.
The three small lamps on its shoulder used to say good morning. A siphon has bitten into its back. In battle it
faces right. Rows: idle, attack, hurt and defeat with the BLUE shutters, which lie shut and flat like a wall; the same
four with the RED ones, which are the insides of the same shutters, flared like fins in front of a hot lamp; and
`turn`, in which the shutters swing over from one to the other. When it is beaten the siphon lets go, the searchlight
becomes a night-light, and it bows.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from cave_things import MARK
from clockwork import LINE, RAMP, ball, bulk, flat, lined, poly, polar, puff, sparks, stamp, tube, turned
from growth import mass, smooth
from rig import Point

W, H = 128, 112
SIZE = (W, H)
GROUND = H - 1
IRON, FAR, BRASS, BLUE, RED, AMBER, CRYSTAL = (RAMP[n] for n in ("warden_iron", "warden_far", "crown_brass", "shutter_blue", "shutter_red", "amber", "crystal"))
PATINA = RAMP["verdigris"]
DARK = "#0c0f26"
LINE.setdefault(pixel.rgb(DARK), IRON[0])
HIP = (62, 92)
NECK = (67, 34)
CHEST = (65, 55)  # the middle of the lamp
RX, RY = 27, 19  # of its window

# From the rim to the heart.
GLOWS = {
    "hot": [RED[1], RED[2], "#ff8a3a", "#ffc84e", "#fff0a8", "#ffffff"],
    "red": [RED[0], RED[1], RED[2], RED[3], AMBER[3], AMBER[4]],
    "cold": ["#14335e", "#1c6aa0", "#2fa6c8", CRYSTAL[2], CRYSTAL[3], "#ffffff"],
    "white": [CRYSTAL[1], CRYSTAL[2], CRYSTAL[3], "#ffffff", "#ffffff", "#ffffff"],
    "warm": ["#8a4a22", "#cf7a2c", "#f2a640", "#ffc968", "#ffe6a0", "#fffbe0"],
    "low": ["#5a3024", "#a05a26", "#d98a34", "#f4b04c", "#ffd27c", "#fff0c4"],
    "off": [DARK, "#1a1d3a", "#262b4c", "#333a5e", "#454e74", "#5b668c"],
}


@dataclass
class Warden:
    move: Point = (0, 0)
    lean: float = 0  # of the body, in degrees to the right
    head: Point = (0, 0)
    nod: float = 0
    eye: str = "cold"
    lid: float = 0.32  # how much of the eye its upper lid hides
    brow: float = 10  # how the lid slants, in degrees; down toward the front is stern
    open: tuple[float, ...] = (0, 0, 0, 0, 0, 0)  # each shutter: 0 shut, 1 flared, below 0 it has sunk into the frame
    flap: float = 0  # the flared ones move by some degrees
    lamp: str = "cold"
    seam: int = 0  # how much light leaks out between the shutters, 0 to 3
    near: tuple[Point, Point, str] = ((12, 71), (17, 99), "fist")  # elbow, hand and what the hand does
    far: tuple[Point, Point, str] = ((113, 69), (110, 97), "fist")
    turn: tuple[float, float] = (0, 0)  # of the two hands
    lights: str = "..."  # its three small lamps: r is red, g is green, a dot is dark
    siphon: str = "bites"  # bites, springs, lies
    kneel: float = 0  # how far it goes down on its knees
    droop: float = 0  # how far the shoulders hang
    front: bool = False  # the near arm lies over the chest and the head
    beam: tuple[Point, float] | None = None  # where the searchlight points, and how wide it is there
    sight: Point | None = None  # a thin line that looks for its target
    waves: tuple[float, ...] = ()  # sheets of light that leave the chest, by distance
    rays: float = 0
    sparks: tuple[Point, ...] = ()
    rivets: tuple[Point, ...] = ()
    puffs: tuple[tuple[float, float, float], ...] = ()
    motes: tuple[tuple[float, float, int], ...] = ()


def curve(points: list[Point]) -> list[Point]:
    """A soft closed outline through a few points."""
    n = len(points)
    line, _ = smooth([points[-2], points[-1], *points, points[0], points[1]], [1] * (n + 4), 5)
    return line[10:-10]


def shaped(points: list[Point]) -> np.ndarray:
    return poly(SIZE, curve(points))


def oval(at: Point, rx: float, ry: float, tilt: float = 0) -> np.ndarray:
    return poly(SIZE, turned([(steady.cos(math.radians(a)) * rx, steady.sin(math.radians(a)) * ry) for a in range(0, 360, 8)], at, tilt))


def rivet(img: np.ndarray, mask: np.ndarray, spots: list[Point], ramp: list[str]) -> None:
    for x, y in spots:
        x, y = round(x), round(y)
        if 0 < x < W - 1 and 0 < y < H - 1 and mask[y, x]:
            pixel.put(img, x, y, ramp[4])
            if mask[y + 1, x + 1]:
                pixel.put(img, x + 1, y + 1, ramp[0])


def patina(img: np.ndarray, mask: np.ndarray, spots: list[tuple[float, float, float]]) -> None:
    """Old brass has gone green where nobody polishes it."""
    for x, y, r in spots:
        patch = (ball(SIZE, (x, y), r) | ball(SIZE, (x + r, y + 0.6), r * 0.6)) & mask
        pixel.paint(img, patch, PATINA[2])
        pixel.paint(img, patch & ~pixel.shift(patch, -1, -1), PATINA[1])


# The lamp in its chest and the shutters before it --------------------------------------------------

EDGES = (-19, -12.4, -5.4, 2.4, 8.4, 14, 19)  # where one shutter ends and the next begins, in the middle of the window
LEFT = (True, False, True, False, True, False)  # on which corner each of them hangs
FAN = (64, 60, 32, 28, -4, -8)  # the angle at which it stands when it is flared
SWING = 126  # how far it swings


CHIPS = ((14, 3), (-20, 2), (9, 2), (-4, 3), (12, 2), (-3, 2))  # where the paint has come off: how far from the middle, how wide


def glow(img: np.ndarray, at: Point, rx: float, ry: float, name: str, tilt: float = 0, inside: np.ndarray | None = None) -> None:
    colors = GLOWS[name]
    for k, part in enumerate((1, 0.86, 0.7, 0.52, 0.34, 0.17)):
        ring = oval((at[0] - (1 - part) * 1.6, at[1] - (1 - part) * 1.2), rx * part, ry * part, tilt)
        pixel.paint(img, ring if inside is None else ring & inside, colors[k])


def lamp(p: Warden, at) -> list[np.ndarray]:
    """The window: a brass ring, the glass, and the bars of an old lantern in front of it."""
    centre = at(*CHEST)
    ring = oval(centre, RX + 5.4, RY + 5.4, p.lean)
    hole = oval(centre, RX, RY, p.lean)
    img = bulk(ring, BRASS, deep=2, lit=1, glint=True)
    inner = oval(centre, RX + 1.6, RY + 1.6, p.lean)
    pixel.paint(img, inner, BRASS[1])
    pixel.paint(img, inner & ~pixel.shift(inner, -1, -1), BRASS[3])
    patina(img, ring & ~inner, [(*at(40, 71), 2.4), (*at(82, 36.6), 2), (*at(57, 78), 2)])
    rivet(img, ring & ~inner, [at(CHEST[0] + steady.cos(math.radians(a)) * (RX + 3.4), CHEST[1] + steady.sin(math.radians(a)) * (RY + 3.4)) for a in range(18, 360, 36)], BRASS)
    pixel.paint(img, pixel.grow(hole) & ring, BRASS[0])
    pixel.paint(img, hole, GLOWS[p.lamp][0])
    glow(img, centre, RX - 1, RY - 1, p.lamp, p.lean, hole)
    # Lantern bars.
    lit = p.lamp not in ("off",)
    for x in (-15, 0, 15):
        bow = [at(CHEST[0] + x * k, CHEST[1] + y) for k, y in ((0.6, -RY), (1, -7), (1, 7), (0.6, RY))]
        bar = tube(SIZE, bow, [1.8] * 4) & hole
        pixel.paint(img, bar, IRON[0] if lit else FAR[1])
        pixel.paint(img, bar & ~pixel.shift(bar, 1, 0) & hole, GLOWS[p.lamp][1] if lit else FAR[2])
    return [lined(img)]


def slat(k: int, open_: float, flap: float) -> tuple[list[Point], list[Point], float]:
    """One shutter: its upper and its lower edge from the hinge to the tip, and how much of its front is seen."""
    side = 1 if LEFT[k] else -1
    turn = math.radians(SWING * open_)
    c, s = steady.cos(turn), steady.sin(turn)
    up, low = [], []
    fan = (FAN[k] + flap * (1 if k < 3 else -1)) * min(max(open_ - 0.56, 0) / 0.3, 1) * side
    grown = 1 + 0.46 * s * open_
    flat_out = min(max(open_ - 0.5, 0) / 0.3, 1)
    for i in range(15):
        t = i / 14
        x = RX * 2 * t
        bow = math.sqrt(max(1 - (2 * t - 1) ** 2, 0))
        # Shut, both edges are arcs from corner to corner. Flared, the shutter is a fin that is widest near its middle.
        mid = (EDGES[k] + EDGES[k + 1]) / 2 * bow * (1 - flat_out) + (-3.4 if k < 3 else 2.4) * bow * flat_out
        fin = float(np.interp(t, (0, 0.2, 0.62, 0.86, 1), (1.6, 3.6, 6.2, 5.4, 1.8)))
        half = (EDGES[k + 1] - EDGES[k]) / 2 * bow * grown * (1 - flat_out) + fin * flat_out
        px = x * c * (1 + 0.14 * s)
        for edge, y in ((up, mid - half), (low, mid + half)):
            (qx, qy), = turned([(px * side, y)], (0, 0), fan)
            edge.append((CHEST[0] - side * RX + qx, CHEST[1] + qy))
    return up, low, c


def shutters(p: Warden, at) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Those that still lie over the window, and those that stand out to the sides."""
    inside, outside = [], []
    hole = oval(at(*CHEST), RX + 0.4, RY + 0.4, p.lean)
    leak = {0: None, 1: "#1c6aa0", 2: CRYSTAL[2], 3: "#ffffff"}[p.seam]
    if p.lamp in ("warm", "low") and p.seam:
        leak = AMBER[2] if p.seam == 1 else AMBER[3]
    for k in (0, 5, 1, 4, 2, 3):
        if p.open[k] < 0:  # sunk into the frame
            continue
        up, low, c = slat(k, p.open[k], p.flap)
        if abs(c) < 0.12:  # seen from its edge
            c = -0.12 if c < 0 else 0.12
        ramp = BLUE if c > 0 else RED
        mask = poly(SIZE, [at(*q) for q in up + low[::-1]])
        img = flat(mask, ramp[2])
        yy, xx = np.mgrid[0:H, 0:W]
        cx, cy = at(*CHEST)
        edge = lambda line, wide: tube(SIZE, [at(*q) for q in line], [wide] * len(line)) & mask
        shut = p.open[k] < 0.06
        if c > 0:
            # Enamel on iron: the upper ones catch the light, the lower ones lie in the shade of those above.
            deep = k > 3 or k == 3 and not shut
            pixel.paint(img, mask, ramp[1] if deep else ramp[2])
            pixel.paint(img, edge(low, 2), ramp[0] if deep else ramp[1])
            pixel.paint(img, edge(up, 2), ramp[2] if deep else ramp[1] if k == 3 else ramp[3])
            if shut:  # one long gloss runs down over all of them
                gloss = np.abs(xx - cx + 12 + (yy - cy) * 0.5) < (4.2 if k < 3 else 2.6)
                pixel.paint(img, mask & gloss & ~edge(low, 2), ramp[4] if k == 0 else ramp[3] if k < 4 else ramp[2])
                pixel.paint(img, mask & (xx - cx > 17 + (yy + k) % 2) & (k < 4), ramp[1])
                pixel.paint(img, mask & (np.abs(xx - cx - CHIPS[k][0]) + abs(k * 0) < CHIPS[k][1]) & edge(low, 3), IRON[3])
        else:
            # The inside is lit by the lamp: bright at the hinge and darker toward the tip, with a rib of brass.
            mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(up, low)]
            root = poly(SIZE, [at(*q) for q in up[:7] + low[:7][::-1]]) & mask
            pixel.paint(img, root, ramp[3])
            pixel.paint(img, edge(low, 3.6), ramp[1])
            pixel.paint(img, edge(up, 2), ramp[3])
            pixel.paint(img, edge(up[:8], 2), ramp[4])
            pixel.paint(img, edge(mid[2:12], 1.4), ramp[1])
            pixel.paint(img, edge(low[3:], 1.5), BLUE[2])  # its blue front, seen from the edge
        if shut:
            img[~hole] = 0
        (inside if c > 0 else outside).append(lined(img))
    if max(p.open) < 0.06 and min(p.open) >= 0:
        rows = [3] if p.seam < 2 else [1, 2, 4, 5, 3]
        img = pixel.new(W, H)
        for k in rows:  # light between shutters that are shut
            ends = range(0, 15) if k == 3 else range(2, 13)
            line = [at(CHEST[0] - RX + RX * 2 * t / 14, CHEST[1] + EDGES[k] * math.sqrt(max(1 - (t / 7 - 1) ** 2, 0))) for t in ends]
            wide = (1.2 if k != 3 else 1.7) + (0.8 if p.seam == 3 else 0)
            pixel.paint(img, tube(SIZE, line, [wide] * len(line)) & hole, leak or BLUE[0])
        inside.append(img)
    # The pins in the two corners.
    for side in (-1, 1):
        pin = lined(bulk(ball(SIZE, at(CHEST[0] + side * (RX + 1), CHEST[1]), 3.6), BRASS, deep=1, lit=1))
        (outside if outside else inside).append(pin)
    return inside, outside


# Iron ----------------------------------------------------------------------------------------------

# The crowned anchor of the house, or what a hundred years of cleaning have left of it.
CREST = """
...x..x.....
...xx.xx..x.
...xxxxxx...
............
.....xx.....
....x..x....
.....xx.....
..xxxxxx.x..
.....xx.....
.....xx.....
.x...xx.....
.xx..xx...x.
..xx.xx..x..
....xxxx....
"""


def torso(p: Warden, at) -> list[np.ndarray]:
    layers = []
    # The skirt below the lamp, with the crest.
    skirt = shaped([at(*q) for q in ((38, 72), (64, 74), (91, 71), (96, 83), (92, 95), (80, 101.4), (64, 103), (48, 101), (37, 94), (33, 83))])
    img = mass(skirt, at(62, 84), 34, 22, "warden_far", (0.3, 0.8, 1.2))
    layers.append(lined(img))
    plate = shaped([at(*q) for q in ((52, 78), (67, 80), (82, 77.6), (84, 88), (79, 97.4), (68, 102), (57, 98.8), (51, 90))])
    img = bulk(plate, BRASS, deep=2, lit=1, glint=False)
    x, y = (round(v) for v in at(61, 84))
    mark = np.zeros_like(plate)
    for dy, row in enumerate(CREST.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch == "x" and 0 <= y + dy < H and 0 <= x + dx < W:
                mark[y + dy, x + dx] = True
    mark &= plate
    pixel.paint(img, pixel.shift(mark, 1, 1) & plate & ~mark, BRASS[3])
    pixel.paint(img, mark, BRASS[1])
    patina(img, plate, [(*at(55, 95), 2.2), (*at(79, 83), 1.8)])
    layers.append(lined(img))
    # The barrel around the lamp.
    body = shaped([at(*q) for q in ((29, 55), (32, 40), (43, 29), (61, 25), (81, 26), (94, 34), (100, 48), (100, 63), (94, 75), (81, 81.6), (64, 83.6), (45, 81), (33, 71))])
    img = mass(body, at(59, 51), 37, 33, "warden_iron", (0.3, 0.76, 1.08))
    for line in (((95, 34), (100, 54), (94, 76)),):  # seams of its plates
        run, wide = smooth([at(*q) for q in line], [1, 1, 1])
        pixel.paint(img, tube(SIZE, run, wide) & body, IRON[0])
    layers.append(lined(img))
    return layers


def pauldron(centre: Point, r: float, tilt: float, far: bool) -> list[np.ndarray]:
    """A round shoulder of two plates that lie over one another, with a brass rim."""
    ramp = "warden_far" if far else "warden_iron"
    go = lambda points: turned(points, centre, tilt, r / 18)
    layers = []
    low = shaped(go([(-18, 6), (-17, -4), (0, -8), (17, -4), (18, 6), (12, 14), (0, 16.6), (-12, 14)]))
    layers.append(lined(mass(low, centre, r * 1.1, r, ramp, (0.36, 0.86, 1.3))))
    rim = poly(SIZE, curve(go([(-18.4, 4), (-9, 9), (0, 10.4), (9, 9), (18.4, 4), (17.6, 8), (9, 13), (0, 14.6), (-9, 13), (-17.6, 8)])))
    layers.append(lined(bulk(rim, BRASS, deep=1, lit=1, glint=not far)))
    top = shaped(go([(-18.6, 5), (-17, -6), (-9, -15), (0, -17.6), (9, -15), (17, -6), (18.6, 5), (9, 9), (0, 10.4), (-9, 9)]))
    img = mass(top, (centre[0], centre[1] - 1), r * 1.04, r * 1.02, ramp, (0.34, 0.76, 1.06))
    if not far:  # what a hundred years of small boats have scratched into it
        for a, b in (((-9, -3), (-4, -8)), ((-6, -1), (-3, -4)), ((6, -2), (10, -5))):
            line = tube(SIZE, go([a, b]), [1, 1]) & top
            pixel.paint(img, pixel.shift(line, 1, 1) & top, IRON[4])
            pixel.paint(img, line, IRON[1])
    rivet(img, top, go([(-14.6, 3.6), (-7.4, 6.6), (7.4, 6.6), (14.6, 3.6)]), IRON)
    layers.append(lined(img))
    return layers


def mitt(at: Point, turn: float, kind: str, far: bool) -> list[np.ndarray]:
    """A hand of cast iron: three thick fingers and a thumb."""
    name = "warden_far" if far else "warden_iron"
    ramp = RAMP[name]
    go = lambda points: turned(points, at, turn)
    finger = lambda points, wide: lined(bulk(tube(SIZE, go(points), wide), ramp, deep=1, lit=1, glint=False))
    layers = []
    if kind == "fist":
        mask = shaped(go([(-9, -6), (0, -8), (9, -6), (10.4, 1), (9, 8), (0, 9.4), (-9, 8), (-10.4, 1)]))
        img = mass(mask, at, 13, 12, name, (0.36, 0.8, 1.14))
        for x in (-3.4, 3.4):
            pixel.paint(img, tube(SIZE, go([(x, 0), (x, 9)]), [1.2, 1.2]) & mask, ramp[0])
        pixel.paint(img, tube(SIZE, go([(-9, -0.6), (9.6, -0.6)]), [1.2, 1.2]) & mask, ramp[0])
        pixel.paint(img, tube(SIZE, go([(-9, 0.6), (8, 0.6)]), [1, 1]) & mask, ramp[3])
        return [lined(img)]
    if kind == "point":  # the first finger out, the others folded
        layers.append(finger([(4, -3), (12, -3.4), (19, -3)], [6.6, 6, 4.8]))
        mask = shaped(go([(-9, -6), (0, -8), (7, -6), (8.6, 1), (7, 8), (0, 9), (-9, 7), (-10, 1)]))
        img = mass(mask, at, 12, 12, name, (0.36, 0.8, 1.14))
        for y in (1.6, 5.4):
            pixel.paint(img, tube(SIZE, go([(0, y - 1), (8.4, y - 1.4)]), [1.2, 1.2]) & mask, ramp[0])
        layers.append(lined(img))
        layers.append(finger([(-3, -2), (4, 0.6)], [5, 4.6]))
        return layers
    # Open or loose: the fingers hang out of the palm.
    spread = 1.5 if kind == "open" else 1
    for x in (-6, 0, 6):
        layers.append(finger([(x, 1), (x * spread, 10 - abs(x) * 0.16), (x * spread * 0.98 + 0.4, 13.4 - abs(x) * 0.2)], [6, 5.6, 5]))
    mask = shaped(go([(-9, -6), (0, -8), (9, -6), (9.8, 1), (7, 6), (0, 7), (-7, 6), (-9.8, 1)]))
    layers.append(lined(mass(mask, at, 13, 11, name, (0.36, 0.8, 1.14))))
    layers.append(finger([(7 if not far else -7, -1), (10.4 if not far else -10.4, 5)], [5.4, 4.6]))
    return layers


def arm(shoulder: Point, elbow: Point, at: Point, kind: str, turn: float, far: bool) -> list[np.ndarray]:
    name = "warden_far" if far else "warden_iron"
    dx, dy = at[0] - elbow[0], at[1] - elbow[1]
    n = math.sqrt(dx * dx + dy * dy) or 1
    ux, uy = dx / n, dy / n
    wrist = (at[0] - ux * 6, at[1] - uy * 6)
    mid = ((elbow[0] + wrist[0]) / 2, (elbow[1] + wrist[1]) / 2)
    layers = [lined(bulk(tube(SIZE, [shoulder, elbow], [10, 9]), RAMP["warden_far"], deep=2, lit=1, glint=False))]
    layers += mitt(at, turn, kind, far)
    # The forearm is a bell that grows toward the hand.
    sleeve = tube(SIZE, [elbow, wrist], [11, 19 if not far else 17.6])
    cap = poly(SIZE, [(wrist[0] + ux * d + s * uy * 14, wrist[1] + uy * d - s * ux * 14) for d, s in ((0.6, -1), (0.6, 1), (-50, 1), (-50, -1))])
    layers.append(lined(mass(sleeve & cap, mid, n / 2 + 6, n / 2 + 6, name, (0.4, 0.84, 1.16))))
    band = lambda d0, d1, w: poly(SIZE, [(wrist[0] + ux * d + s * uy * w, wrist[1] + uy * d - s * ux * w) for d, s in ((d0, -1), (d0, 1), (d1, 1), (d1, -1))])
    layers.append(lined(bulk(band(-2.6, 2, 10.6 if not far else 9.8), BRASS, deep=1, lit=1, glint=not far)))
    joint = ball(SIZE, elbow, 6.2)
    img = bulk(joint, BRASS, deep=2, lit=1, glint=False)
    pixel.paint(img, ball(SIZE, elbow, 2), BRASS[0])
    layers.append(lined(img))
    return layers


def leg(hip: Point, foot: Point, far: bool) -> list[np.ndarray]:
    name = "warden_far" if far else "warden_iron"
    x, y = foot
    layers = [lined(bulk(tube(SIZE, [hip, (x, y - 8)], [17, 15]), RAMP[name], deep=2, lit=1, glint=False))]
    layers.append(lined(bulk(tube(SIZE, [(x - 7, y - 9), (x + 7, y - 9)], [4, 4]), BRASS, deep=1, lit=1, glint=not far)))
    shoe = shaped([(x - 14, y - 1), (x - 12, y - 6), (x - 5, y - 9.6), (x + 5, y - 9.6), (x + 13, y - 6.4), (x + 16, y - 1), (x + 14, y + 1), (x, y + 1.4), (x - 12, y + 1)]) & (np.arange(H)[:, None] < GROUND)
    img = mass(shoe, (x, y - 1), 18, 11, name, (0.38, 0.8, 1.1))
    pixel.paint(img, shoe & (np.arange(H)[:, None] > GROUND - 3), RAMP[name][1])
    layers.append(lined(img))
    return layers


# The head: a searchlight under a hood --------------------------------------------------------------

def head(p: Warden, on) -> list[np.ndarray]:
    tilt = p.lean * 0.5 + p.nod
    layers = []
    # A neck like a turntable.
    layers.append(lined(bulk(tube(SIZE, [on(59, 34), on(76, 34)], [8, 8]), FAR, deep=2, lit=1)))
    layers.append(lined(bulk(tube(SIZE, [on(58, 31.6), on(78, 31.6)], [3, 3]), BRASS, deep=1, lit=1)))
    # Its drum and the roof of a lantern on top, with a ring to carry it by.
    c = on(66, 3.4)
    ring = ball(SIZE, c, 3.8) & ~ball(SIZE, c, 1.9)
    layers.append(lined(bulk(ring, BRASS, deep=1, lit=1, glint=False)))
    drum = poly(SIZE, [on(*q) for q in ((54, 13), (58, 11), (78, 10), (80, 31), (60, 32.6), (54, 29))])
    layers.append(lined(mass(drum, on(63, 20), 17, 15, "warden_iron", (0.36, 0.78, 1.1))))
    for x in (56.6, 60.6):  # cooling fins at the back
        layers.append(flat(tube(SIZE, [on(x, 15), on(x, 28)], [1, 1]), IRON[0]))
    # The eye.
    eye = on(75, 21.6)
    rim = oval(eye, 11.4, 12, tilt)
    img = bulk(rim, BRASS, deep=2, lit=1)
    patina(img, rim, [(eye[0] - 7, eye[1] + 7.6, 1.8)])
    layers.append(lined(img))
    glass = oval((eye[0] + 0.6, eye[1]), 8.4, 9, tilt)
    img = flat(pixel.grow(glass), BRASS[0])
    pixel.paint(img, glass, GLOWS[p.eye][0])
    glow(img, (eye[0] + 0.8, eye[1] + 0.4), 7.8, 8.4, p.eye, tilt, glass)
    # The upper lid, and a lower one that follows it a little.
    cover = p.lid * 20 - 10
    lid = glass & poly(SIZE, turned([(-14, -16), (14, -16), (14, cover), (-14, cover)], eye, tilt + p.brow))
    under = glass & poly(SIZE, turned([(-14, 16), (14, 16), (14, 9.6 - p.lid * 6), (-14, 9.6 - p.lid * 6)], eye, tilt - p.brow * 0.3))
    pixel.paint(img, lid, IRON[2])
    pixel.paint(img, lid & ~pixel.shift(glass, 1, 1), IRON[1])
    pixel.paint(img, under, IRON[2])
    pixel.paint(img, (lid & ~pixel.shift(lid, 0, -1) & pixel.shift(glass, 0, 1)) | (under & ~pixel.shift(under, 0, 1)), IRON[0])
    layers.append(img)
    # The hood is the peak of its cap.
    peak = shaped([on(*q) for q in ((53, 14), (56, 8), (66, 5), (79, 7), (88, 11.6), (93, 17), (88, 16.4), (79, 13), (68, 12), (58, 14.4))])
    layers.append(lined(mass(peak, on(68, 12), 25, 9, "warden_iron", (0.3, 0.7, 1.02))))
    layers.append(lined(bulk(tube(SIZE, [on(55.6, 14.2), on(66, 11.8), on(77, 12.4)], [2.6, 2.6, 2.4]), BRASS, deep=1, lit=0, glint=False)))
    return layers


# The siphon on its back ----------------------------------------------------------------------------

COLLAR = ["#2b2a40", "#4e3a3c", "#75553f", "#a57c48"]
for _shade in COLLAR:
    LINE.setdefault(pixel.rgb(_shade), COLLAR[0])


def siphon(p: Warden, at) -> list[np.ndarray]:
    """The same make as those at the cores: iron tongs, a collar with the mark, red lights and a pipe."""
    tongs, pipe, red = RAMP["iron"], RAMP["slate"], RAMP["red"]
    on = p.siphon == "bites"
    base, turn = (at(33.6, 23.4), -20 + p.lean) if on else ((22, 12), -58) if p.siphon == "springs" else ((14, 104), 118)
    go = lambda points: turned(points, base, turn)
    if p.siphon == "lies":
        hose = [(1, 90), (4, 97), (2, 104), go([(0, -7)])[0]]
    else:
        end = go([(0, -7)])[0]
        hose = [end, (end[0] - 9, end[1] - 4 if on else end[1] + 2), (8, 26 if on else 34), (3, 52), (6, 76), (2, 94), (5, 111)]
    line, wide = smooth(hose, [5.4] * len(hose))
    img = bulk(tube(SIZE, line, wide), pipe, deep=1, lit=1, glint=False)
    for k in range(3, len(line) - 1, 4):
        pixel.put(img, round(line[k][0]), round(line[k][1]), pipe[0])
    layers = [lined(img)]
    spread = 0 if on else 3
    for side in (-1, 1):
        layers.append(lined(bulk(tube(SIZE, go([(side * 6, -1), (side * (9 + spread), 5), (side * (7 + spread * 1.6), 12), (side * (2.6 + spread * 2), 15)]), [5, 4.6, 3.4, 1.4]), tongs, deep=1, lit=1, glint=False)))
    collar = poly(SIZE, go([(-9, -5), (9, -5), (9, 3), (-9, 3)]))
    layers.append(lined(bulk(collar, COLLAR, deep=1, lit=1, glint=False)))
    x, y = base[0], base[1] - 1
    if on:
        layers.append(stamp(SIZE, MARK, {"k": COLLAR[0], "b": RAMP["brass"][2], "w": "#fff2d0", "e": COLLAR[0], "r": red[2]}, x - 4, y - 3, line=False))
    for side in (-1, 1):
        q = go([(side * 8.4, 5)])[0]
        layers.append(stamp(SIZE, "dd\ndd", {"d": red[0]}, q[0] - 1, q[1] - 1))
        layers.append(stamp(SIZE, "ab\nbb", {"a": red[3] if on else red[1], "b": red[2] if on else red[0]}, q[0] - 1, q[1] - 1, line=False))
    return layers


LAMPS = ((43.4, 82), (43.8, 88), (45, 94))


def service(p: Warden, at) -> list[np.ndarray]:
    """Three small lamps that used to say: good morning, please wait, come in."""
    layers = [lined(bulk(tube(SIZE, [at(*q) for q in LAMPS], [6.4] * 3), BRASS, deep=1, lit=1, glint=False))]
    looks = {"r": RED[:4], "g": [*RAMP["moss"][:3], RAMP["moss"][4]], "a": [AMBER[0], AMBER[1], AMBER[3], AMBER[4]]}
    for (x, y), look in zip(LAMPS, p.lights):
        c = at(x, y)
        ramp = looks.get(look, [IRON[0], "#20284a", "#2f3b62", "#6079ab"])
        x0, y0 = math.floor(c[0] + 0.5), math.floor(c[1] + 0.5)
        layers.append(stamp(SIZE, ".kkk.\nkhbbk\nkbbsk\nkbssk\n.kkk.", {"k": BRASS[0], "h": ramp[3], "b": ramp[2], "s": ramp[1]}, x0 - 3, y0 - 3, line=False))
    return layers


def draw(p: Warden) -> np.ndarray:
    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - HIP[0], y - HIP[1])], HIP, p.lean)
        return qx + p.move[0], qy + p.move[1] + p.kneel

    def on(x: float, y: float) -> Point:
        root = at(*NECK)
        (qx, qy), = turned([(x - NECK[0], y - NECK[1])], root, p.lean * 0.5 + p.nod)
        return qx + p.head[0], qy + p.head[1]

    place = lambda q: (q[0] + p.move[0], q[1] + p.move[1])
    inside, outside = shutters(p, at)
    layers: list[np.ndarray] = []
    layers += siphon(p, at) if p.siphon == "springs" else []
    layers += leg(at(80, 92), (84, GROUND - 1), True)
    layers += arm(at(101, 45 + p.droop), place(p.far[0]), place(p.far[1]), p.far[2], p.turn[1], True)
    layers += pauldron(at(101, 41 + p.droop), 13.6, 12 + p.lean, True)
    layers += leg(at(48, 93), (45, GROUND - 0.6), False)
    layers += siphon(p, at)[:1] if p.siphon == "bites" else []
    layers += torso(p, at) + service(p, at)
    near = arm(at(23, 48 + p.droop), place(p.near[0]), place(p.near[1]), p.near[2], p.turn[0], False)
    shoulder = pauldron(at(24, 41 + p.droop), 16, -10 + p.lean, False)
    layers += lamp(p, at) + inside
    if not p.front:
        layers += near + shoulder
    layers += siphon(p, at)[1:] if p.siphon == "bites" else []
    layers += outside
    layers += head(p, on)
    if p.front:
        layers += near + shoulder
    layers += siphon(p, at) if p.siphon == "lies" else []
    out = pixel.stack(layers, LINE)
    extras(out, p, at, on)
    return out


def extras(out: np.ndarray, p: Warden, at, on) -> None:
    clear = lambda: out[..., 3] == 0
    yy, xx = np.mgrid[0:H, 0:W]
    ramp = {"cold": CRYSTAL, "white": CRYSTAL}.get(p.lamp, AMBER)
    centre = at(*CHEST)
    for i, r in enumerate(p.waves):  # sheets of light, as wide as the window, leave the chest to the right
        ring = oval((centre[0] - 10, centre[1]), r, r * 0.92) & ~oval((centre[0] - 14, centre[1]), r, r * 0.92) & (xx > centre[0]) & (np.abs(yy - centre[1]) < r * 0.74)
        broken = ring & ((yy // 3 + i) % (5 - i) != 0) if i else ring
        pixel.paint(out, pixel.grow(broken) & ~broken & clear(), ramp[1])
        pixel.paint(out, broken, ramp[4])
        pixel.paint(out, broken & ~pixel.shift(broken, 1, 0), ramp[2])
    if p.sight:
        eye = on(77, 22)
        line = tube(SIZE, [eye, p.sight], [2, 1.4]) & (steady.hypot(xx - eye[0], yy - eye[1]) > 9)
        run = ((xx - eye[0]) // 6).astype(int)
        pixel.paint(out, pixel.grow(line) & clear() & (run % 3 != 2), RED[1])
        pixel.paint(out, line & (run % 3 != 2), RED[3])
    if p.beam:
        (tx, ty), wide = p.beam
        eye = on(77, 22)
        dx, dy = tx - eye[0], ty - eye[1]
        n = math.sqrt(dx * dx + dy * dy)
        nx, ny = -dy / n, dx / n
        hot = [RED[2], AMBER[2], AMBER[3], "#ffffff"] if p.eye in ("hot", "red") else [CRYSTAL[1], CRYSTAL[2], CRYSTAL[3], "#ffffff"]
        far = ((xx - eye[0]) * dx + (yy - eye[1]) * dy) / n
        for k, part in enumerate((1, 0.78, 0.5, 0.2)):
            cone = poly(SIZE, [(eye[0] + nx * 5 * part, eye[1] + ny * 5 * part), (tx + nx * wide * part, ty + ny * wide * part), (tx - nx * wide * part, ty - ny * wide * part), (eye[0] - nx * 5 * part, eye[1] - ny * 5 * part)])
            cone &= far > 7
            stripes = (far.astype(int) % 7 < 7 - np.clip((far - n * 0.62) / (n * 0.38) * 6, 0, 6).astype(int)) | (far < n * 0.62)
            pixel.paint(out, cone & stripes, hot[k])
    if p.rays:
        for i in range(9):
            a = -64 + i * 16
            r0, r1 = 40 + (i % 2) * 3, 40 + (i % 2) * 3 + p.rays * (8 if i % 2 else 12)
            ray = tube(SIZE, [polar(centre, a, r0), polar(centre, a, r1)], [2, 1]) & clear()
            pixel.paint(out, ray, ramp[4 if i % 2 else 3])
    for x, y in p.rivets:
        pixel.over(out, pixel.outline(stamp(SIZE, "gl\nls", {"g": BRASS[4], "l": BRASS[3], "s": BRASS[1]}, x, y, line=False), LINE))
    for x, y, r in p.puffs:
        pixel.over(out, pixel.outline(puff(SIZE, (x, y), r), LINE))
    for x, y, size in p.motes:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if size else ():
            pixel.put(out, round(x) + dx, round(y) + dy, AMBER[3] if size > 1 else AMBER[2])
        pixel.put(out, round(x), round(y), AMBER[4] if size else AMBER[3])
    sparks(out, p.sparks, "crystal" if p.lamp in ("cold", "white") else "amber")


# Poses ---------------------------------------------------------------------------------------------

SHUT = (0.0,) * 6
FLARED = (1.0,) * 6
SLEEPY = (0.0, 0.0, 0.0, -1.0, -1.0, -1.0)  # the upper ones have come down over a lamp that burns low


def ending(first: Warden) -> list[Warden]:
    """The same in both looks: the siphon springs off, the light turns warm, and it bows as it once did to visitors."""
    away = Warden(lean=1, nod=4, head=(0, 1), move=(-1, 0), kneel=1, eye="warm", lid=0.44, brow=-12, lamp="warm", open=(0, 0, 0.16, -1, -1, 0), siphon="springs", lights="..g",
                  near=((10, 70), (13, 95), "loose"), far=((115, 68), (114, 93), "loose"), puffs=((16, 30, 4), (8, 22, 2.6), (108, 26, 3)))
    bow = Warden(lean=13, nod=15, head=(3, 6), move=(-10, 0), kneel=5, droop=3, eye="warm", lid=0.45, brow=-12, lamp="warm", open=SLEEPY, siphon="lies", lights="agg",
                 near=((28, 78), (62, 87), "fist"), far=((117, 76), (118, 100), "loose"), turn=(-80, 0), front=True, motes=((112, 24, 1), (30, 18, 0), (121, 44, 0)))
    return [first, away, bow, replace(bow, lean=15, nod=20, head=(4, 8), kneel=6, eye="low", lid=0.72, brow=-6, lamp="low", lights="..g", motes=((114, 17, 0), (28, 12, 1), (120, 38, 1)))]


def poses() -> list[list[Warden]]:
    rows = []
    # BLUE: shut, upright, both fists on the ground.
    b = Warden()
    rows.append([b, replace(b, kneel=0.6, seam=1), replace(b, kneel=1, seam=1, nod=2, lid=0.4, lights="g.."), replace(b, kneel=0.6, nod=1)])
    rows.append([replace(b, lean=-5, move=(0, 0), nod=-5, lid=0.6, brow=16, seam=1, near=((9, 46), (17, 20), "fist"), far=((115, 44), (114, 19), "fist"), turn=(180, 180)),
                 replace(b, lean=7, move=(-4, 0), nod=3, kneel=4, eye="white", lamp="white", lid=0.1, brow=14, seam=3, rays=1, near=((13, 76), (18, 100), "fist"), far=((115, 75), (113, 100), "fist"), puffs=((8, 107, 3.4), (30, 107, 2.6), (124, 106, 3))),
                 replace(b, lean=9, move=(-5, 0), nod=4, kneel=4, eye="white", lamp="white", lid=0.1, brow=14, seam=3, waves=(66, 58), near=((14, 76), (19, 100), "fist"), far=((116, 75), (114, 100), "fist"), puffs=((4, 105, 2.4), (32, 106, 2))),
                 replace(b, lean=3, move=(-2, 0), nod=1, kneel=2, lid=0.3, seam=2, near=((11, 73), (18, 100), "fist"), far=((115, 72), (113, 99), "fist"))])
    rows.append([replace(b, lean=-9, move=(3, 0), nod=-7, lid=0.75, brow=-18, open=(0, 0, 0.24, 0, 0, 0), near=((7, 68), (10, 91), "open"), far=((109, 60), (109, 80), "open"), turn=(10, -30), rivets=((106, 34), (116, 50), (100, 16)), sparks=((104, 60), (118, 34))),
                 replace(b, lean=-4, move=(1, 0), nod=-3, lid=0.6, brow=-14, open=(0, 0, 0.1, 0, 0, 0), near=((9, 70), (13, 97), "fist"), rivets=((118, 104),))])
    rows.append(ending(replace(b, lean=-8, move=(3, 0), nod=-6, eye="white", lid=0, brow=0, lamp="white", open=(0.2, 0.1, 0.34, 0.3, 0.12, 0.2), siphon="springs", near=((7, 68), (10, 91), "open"), far=((109, 60), (109, 80), "open"), turn=(10, -30),
                               sparks=((40, 10), (28, 26), (108, 30)), rivets=((50, 5), (112, 46)))))
    # RED: the shutters flared, hunched forward, both hands free.
    r = Warden(open=FLARED, droop=4, lamp="hot", eye="hot", lean=3, move=(-2, 1), head=(1, 2), nod=5, brow=22, lid=0.34, near=((12, 69), (24, 91), "open"), far=((115, 68), (110, 92), "open"), turn=(-10, 6), lights="r..")
    rows.append([r, replace(r, flap=3, kneel=0.6), replace(r, flap=6, kneel=1, nod=5, lights=".r."), replace(r, flap=3, kneel=0.6)])
    rows.append([replace(r, lean=-7, move=(0, 0), nod=-5, lid=0.46, flap=12, near=((9, 60), (13, 82), "fist"), far=((112, 62), (112, 84), "open"), turn=(0, -10)),
                 replace(r, lean=11, move=(-9, 0), head=(1, 3), nod=2, kneel=4, lid=0.5, brow=18, flap=-6, near=((18, 78), (32, 100), "fist"), far=((109, 74), (114, 100), "fist"), turn=(-14, 0), sight=(128, 50)),
                 replace(r, lean=8, move=(-10, 0), head=(-1, 2), nod=1, kneel=4, lid=0.12, brow=16, flap=-14, near=((19, 78), (32, 100), "fist"), far=((109, 74), (113, 100), "fist"), turn=(-14, 0), beam=((128, 50), 10)),
                 replace(r, lean=5, move=(-4, 0), nod=4, kneel=3, flap=2, near=((13, 76), (25, 98), "fist"), far=((110, 74), (114, 98), "fist"), turn=(-8, 0), puffs=((112, 20, 3), (120, 13, 2)))])
    rows.append([replace(r, lean=-8, move=(3, 0), head=(0, 1), nod=-7, eye="red", lamp="red", lid=0.75, brow=-18, flap=-16, near=((7, 64), (11, 86), "open"), far=((109, 62), (109, 82), "open"), turn=(16, -30), rivets=((106, 30), (118, 24), (50, 8)), sparks=((112, 20), (30, 34))),
                 replace(r, lean=-1, move=(0, 0), head=(0, 1), nod=-2, eye="red", lid=0.6, brow=-14, flap=-7, sparks=((116, 26),))])
    rows.append(ending(replace(r, lean=-8, move=(3, 0), head=(0, 1), nod=-6, eye="white", lid=0, brow=0, lamp="white", flap=-20, siphon="springs", near=((7, 66), (10, 89), "open"), far=((109, 60), (109, 80), "open"), turn=(10, -30),
                               sparks=((40, 10), (28, 26), (108, 24)), rivets=((50, 5), (116, 14)))))
    # The change. The shutters swing over one after the other, and the light behind them goes from cold to hot.
    way = lambda t, **more: replace(b, droop=4 * t, lean=3 * t, move=(-2 * t, t), head=(t, 2 * t), nod=5 * t, near=((12, 71 - 2 * t), (17 + 7 * t, 99 - 8 * t), "fist" if t < 0.5 else "open"), far=((113 + 2 * t, 69 - t), (110, 97 - 5 * t), "fist" if t < 0.5 else "open"), turn=(-10 * t, 6 * t), **more)
    rows.append([way(0.1, open=(0.2, 0.28, 0.4, 0.38, 0.3, 0.22), lamp="cold", lid=0.6, kneel=1, seam=1),
                 way(0.4, open=(0.5, 0.56, 0.64, 0.62, 0.56, 0.5), lamp="white", eye="white", lid=0.8, kneel=2),
                 way(0.7, open=(0.8, 0.84, 0.88, 0.86, 0.82, 0.8), lamp="red", eye="red", lid=0.6, brow=16, kneel=1, lights="r.."),
                 way(1, open=(0.96, 0.98, 1.02, 1.02, 0.98, 0.96), lamp="hot", eye="hot", lid=0.1, brow=20, flap=9, lights="r..")])
    return rows


# On the map ----------------------------------------------------------------------------------------

F = 48
SMALL_CREST = "x.x\n.x.\nxxx\n.x.\nxxx"


def field(frame: int, rests: bool) -> np.ndarray:
    """48x48, drawn in a corner of the large frame. Resting it has bowed, and its lamp is a night-light."""
    dy = (0, 0, 1, 1)[frame]
    bow = 3 if rests else 0
    metal = lambda mask, at, r, ramp="warden_iron", steps=(0.34, 0.78, 1.1): lined(mass(mask, at, r, r, ramp, steps))
    brass = lambda mask: lined(bulk(mask, BRASS, deep=1, lit=1, glint=False))
    layers = []
    if not rests:
        layers.append(lined(bulk(tube(SIZE, [(12, 9), (6, 9), (3, 16), (2, 30), (3, 45)], [3, 3, 3, 3, 3]), RAMP["slate"], deep=1, lit=1, glint=False)))
    cut = np.arange(H)[:, None] < F - 1
    for x, ramp in ((31, "warden_far"), (18, "warden_iron")):
        layers.append(metal(shaped([(x - 5, 46.6), (x - 4, 42), (x, 41), (x + 5, 42), (x + 6.4, 46.6), (x, 47.4)]) & cut, (x, 46), 7, ramp))
    # Arms, the far one first.
    for shoulder, hand, ramp in (((37, 21), (41.4, 38 + bow), "warden_far"), ((9, 22), (6.4, 39 + bow), "warden_iron")):
        sy = shoulder[1] + dy + bow
        layers.append(lined(bulk(tube(SIZE, [(shoulder[0], sy), hand], [5, 7.4]), RAMP[ramp], deep=1, lit=1, glint=False)))
        layers.append(metal(ball(SIZE, (hand[0], hand[1] + 2.4), 4.3) & cut, (hand[0], hand[1] + 2), 5, ramp))
        layers.append(brass(tube(SIZE, [(hand[0] - 3.4, hand[1] - 1.4), (hand[0] + 3.4, hand[1] - 1.4)], [2, 2])))
        if ramp == "warden_far":
            layers.append(metal(ball(SIZE, (shoulder[0], sy - 1.6), 5.6), (shoulder[0], sy - 1.6), 6, ramp))
    y = 27 + dy + bow
    layers.append(metal(ball(SIZE, (23.6, y + 5), 11) & cut, (23, y + 5), 12, "warden_far"))
    layers.append(brass(ball(SIZE, (24.6, y + 9), 6.2) & (np.arange(H)[:, None] > y + 7)))
    layers.append(stamp(SIZE, SMALL_CREST, {"x": BRASS[1]}, 23, y + 9, line=False))
    layers.append(metal(shaped([(11, y), (12, y - 8), (19, y - 12), (30, y - 11), (37, y - 5), (37, y + 4), (31, y + 9), (22, y + 10), (13, y + 7)]), (23, y - 1), 14.5))
    window = oval((25, y), 9.8, 7)
    layers.append(brass(oval((25, y), 11.8, 9)))
    lamp_ = pixel.new(W, H)
    pixel.paint(lamp_, pixel.grow(window), BRASS[0])
    if rests:
        glow(lamp_, (25, y), 9.8, 7, "low" if frame in (0, 1) else "warm", inside=window)
        pixel.paint(lamp_, window & (np.arange(H)[:, None] < y + 1), BLUE[2])
        for k in (-4, -1):
            pixel.paint(lamp_, window & (np.arange(H)[:, None] == y + k), BLUE[1])
        pixel.paint(lamp_, window & (np.arange(H)[:, None] == y - 6), BLUE[3])
        pixel.paint(lamp_, window & (np.arange(H)[:, None] == y + 1), BLUE[0])
    else:
        rows = np.arange(H)[:, None] - (y - 7)
        for k, shade in enumerate((3, 2, 2, 0, 2, 2, 2, 0, 1, 1, 0, 1, 1, 0)):
            pixel.paint(lamp_, window & (rows == k), BLUE[shade])
        pixel.paint(lamp_, window & (rows == 7), CRYSTAL[1] if frame in (1, 2) else BLUE[0])
        yy, xx = np.mgrid[0:H, 0:W]
        pixel.paint(lamp_, window & (np.abs(xx - 20 + (yy - y) * 0.5) < 1.6) & (rows % 3 != 0), BLUE[3])
    layers.append(lamp_)
    layers.append(metal(ball(SIZE, (9.6, y - 6.6), 6.6), (9.6, y - 6.6), 7))
    layers.append(brass(tube(SIZE, [(4.4, y - 2.6), (9.6, y - 0.8), (14.6, y - 2.6)], [1.8] * 3)))
    # The head.
    hx, hy = (30, y - 11) if rests else (26, y - 15)
    layers.append(brass(ball(SIZE, (hx - 2, hy - 6), 1.8) & ~ball(SIZE, (hx - 2, hy - 6), 0.7)))
    layers.append(metal(poly(SIZE, [(hx - 6, hy - 4), (hx + 3, hy - 5), (hx + 4, hy + 4.6), (hx - 5, hy + 5)]), (hx - 2, hy), 7))
    layers.append(brass(ball(SIZE, (hx + 2.6, hy), 4.8)))
    if rests:
        layers.append(stamp(SIZE, ".kkk.\nkiiik\nkiiik\nkwwwk\n.kkk.", {"k": BRASS[0], "i": IRON[2], "w": AMBER[2] if frame < 2 else AMBER[3]}, hx + 0.4, hy - 2, line=False))
    else:
        c = CRYSTAL
        layers.append(stamp(SIZE, ".kkk.\nkiiik\nkcwck\nkcccd\n.kkd.", {"k": BRASS[0], "i": IRON[1], "c": c[2], "w": c[4], "d": c[1]}, hx + 0.4, hy - 2, line=False))
    slope = 3 if rests else 0
    layers.append(metal(shaped([(hx - 7, hy - 3 - slope), (hx - 4, hy - 6.4 - slope * 0.6), (hx + 3, hy - 6.6), (hx + 9, hy - 2.6 + slope), (hx + 9.6, hy - 1 + slope), (hx + 3, hy - 3.4), (hx - 2, hy - 3 - slope * 0.5)]), (hx, hy - 3), 9, steps=(0.3, 0.66, 0.98)))
    if rests:
        layers.append(lined(bulk(tube(SIZE, [(2, 46), (6, 44.6), (9, 46)], [2.6] * 3), RAMP["iron"], deep=1, lit=1, glint=False)))
    else:  # the siphon on its back
        layers.append(lined(bulk(poly(SIZE, [(10, y - 19), (16, y - 20.4), (17, y - 16.6), (11, y - 15)]), COLLAR, deep=1, lit=1, glint=False)))
        for a, b in (((11.6, y - 15), (10.6, y - 11)), ((16, y - 16), (17.6, y - 12))):
            layers.append(lined(flat(tube(SIZE, [a, b], [1.8, 1.4]), RAMP["iron"][2])))
        layers.append(stamp(SIZE, "r.r", {"r": RAMP["red"][3 if frame % 2 else 2]}, 12, y - 18, line=False))
    out = pixel.stack(layers, LINE)[:F, :F].copy()
    if rests:
        x, up = ((40, 10), (41, 7), (40, 4), (39, 13))[frame]
        pixel.put(out, x, up, AMBER[3])
    return out


def main() -> None:
    drawn: dict[str, np.ndarray] = {}
    rows = []
    for row in poses():
        for p in row:
            if repr(p) not in drawn:
                drawn[repr(p)] = draw(p)
        rows.append([drawn[repr(p)] for p in row])
    pixel.save(pixel.sheet(rows, 4), "enemies/boss_warden_prime.png")
    (pixel.ASSETS / "enemies/boss_warden_prime.json").write_text(json.dumps({"frame": [W, H]}) + "\n")
    pixel.save(pixel.sheet([[field(i, rests) for i in range(4)] for rests in (False, True)], 4), "enemies/field_boss_warden_prime.png")
    (pixel.ASSETS / "enemies/field_boss_warden_prime.json").write_text(json.dumps({"frame": [F, F], "states": ["idle", "resting"]}) + "\n")


if __name__ == "__main__":
    main()
