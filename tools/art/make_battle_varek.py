"""Admiral Varek in battle: 48x64. He is an enemy, so he stands on the left and faces RIGHT.

One sees his right side: the harpoon-blade is in the near hand, and the patch is on the far eye, his left one. He does not
breathe hard, sway or shout. In the idle row only the hem of the coat and the red light move.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, replace

import numpy as np

import make_varek
import palette
import pixel
import steady
from posing import lean
from rig import Point, Rig, add, between

W, H = 48, 64
GROUND = 62
RAMP = palette.RAMPS
RED, GOLD, PLATE, STEEL, COAT = make_varek.RED, make_varek.GOLD, RAMP["varek_plate"], RAMP["varek_blade"], RAMP["varek_coat"]
INK = make_varek.INK | {"I": "#8fb0c6", "K": "#5a2f2b", "C": "#ffe4d2"}
F = Rig(W, H)
Spots = list[tuple[float, float, str]]

# The near eye is at columns 8 to 10 of rows 9 to 11, the brow above it, the mouth in row 14.
HEAD = """
.......e.eff....
...e..effffffe..
....eefffefffff.
.e.eeffeeffefffe
..eeefeefffecffd
.eeeefeeewcbbecb
..eedfeefbwwbbbb
.deeedeebbbbwwbb
..deedaabbbbbPPP
.deedbabbbbb1PPP
..dedaab1bbbcPPP
...dda1bb1bbcaPa
...d.eb1bbbbccb.
.....eb22baabbb.
.....322bbbbbb..
......2222bb22..
......3322222...
........333.....
"""
FACES = {
    "stern": ("DDDd", "XXXb", "bWIb", "bbba", "MMMM"),
    "calm": ("dDDb", "bXXX", "bWIb", "bbba", "bMMM"),
    "shut": ("dDDb", "bbbb", "bXXX", "bbba", "bMMM"),
    "hurt": ("bdDD", "bXbb", "bbXX", "bXbb", "MKKM"),
    "down": ("dDDd", "bbbb", "XXXb", "bbIb", "bMMM"),
}
TORSO = """
....hhpmSuuuttSmph..
...ihhpmqquuuqqmmpg.
..ihhpmmuuqqqtsmmmpg
..ihhpmmuuuqttsmqmpg
..ihhpmmuuqQqtswmmpg
..ihhpmmuutqttwxsmpg
..ihhpmmutttqwxssmpg
..ihhhpmuttqSqxsslpg
..ihhhpmutqwqsssslpg
..ihhhpmswwxtsssslpg
...ihhpmwwxppppsslpg
...ihhhpwxutttssslpg
...ihhhpmuuttsssslog
...ihhhpmmppppppllog
...hhhhpwwwwwqqqwwvg
...hhhhpvvvvvqSqvvvg
...ihhhpxwwwwqqqwwvg
...ihhhpmwwqqqwwwlog
"""
PAD = """
...Q...Q.....
...p...p..Q..
.Q.puuupttp..
.ppuuuttttspp
puuuutttttsso
puttttttttsso
ppppppppppppo
oqoqoqoqoqoqo
pqpqpqpqpqpqo
qp.qpqpqp.qpo
q..q.qp.q..q.
"""
PAD_FAR = """
.Q..Q....
.p..p..Q.
.puuttpp.
puuttttso
ppppppppo
oqoqoqoqo
pq.pqpq.o
"""
WATCH = ".q.\nqWp\nqrp\n.p."
# The pocket watch: open with its pale face, half shut, shut.
CLOCK = {"open": """
..oqqo.
.oCCCCo
.qCC5Cq
.qCC5Cq
.oCCCCo
..oqqo.
...q...
""", "closing": """
.......
.qqpp..
.oqqqpo
.qCC5Cq
.oCCCCo
..oqqo.
...q...
""", "shut": """
.......
..oqqo.
.oQqqpo
.qqpopo
.oqppoo
..oooo.
...q...
"""}
KEYS = "qoq\nq.q\nq.q\nqoqo"


@dataclass
class Pose:
    """Joints in frame pixels. `head` and `chest` are where the top left of those grids go."""

    head: Point = (17, 1)
    chest: Point = (13, 17)
    hip: Point = (24, 36)
    near_hand: Point = (12.5, 39)
    far_hand: Point = (37, 38)
    near_foot: Point = (19, GROUND)
    far_foot: Point = (29, GROUND)
    bend: tuple = (1, 1, 2, -2)  # near knee, far knee, near elbow, far elbow: how far to the side, or the very spot
    blade: float | None = 38  # degrees below level that the harpoon-blade points to the right; None: not in his hand
    face: str = "stern"
    sway: float = 0  # how far the hem trails to the left
    step: int = 0  # of the red light
    slant: float = 0  # the upper body leans forward by this share of its height
    before: tuple[str, ...] = ("near",)  # arms that are drawn before the body
    watch: bool = True  # on its strap
    rune: float = 0  # how large the ring over his far hand is
    spots: list = field(default_factory=list)
    under: list = field(default_factory=list)
    open_far: bool = False  # his far hand, palm up
    kneel: bool = False  # his near knee on the ground
    chain: tuple | None = None  # from his near hand to this spot; the blade is at the other end
    flying: tuple | None = None  # where the blade is when it has left his hand
    held: str = ""  # what lies in his far hand


def head(face: str) -> str:
    brow, a, b, c, mouth = FACES[face]
    lines = [list(row) for row in HEAD.strip("\n").split("\n")]
    for row, col, marks in ((8, 7, brow), (9, 7, a), (10, 7, b), (11, 7, c), (14, 9, mouth)):
        lines[row][col:col + len(marks)] = marks
    return "\n".join("".join(row) for row in lines)


def weapon(hand: Point, degrees: float, light: int = 0) -> list[np.ndarray]:
    """The harpoon-blade: a steel spike, a wrapped grip, a brass wheel with two hooks, a coil, the red crystal, and a
    broad blade with barbs. `degrees` is where the point is: 0 to the right, 90 down."""
    a = math.radians(degrees)
    c, s = steady.cos(a), steady.sin(a)

    def at(u: float, v: float) -> Point:
        return hand[0] + c * u - s * v, hand[1] + s * u + c * v

    edge = [(11, -2), (12, -5), (14.6, -3.2), (17.4, -3), (19.4, -4.2), (20.4, -7.4), (24.4, -4.6), (30, -2.6), (36.4, 0),
            (30, 2.6), (24.4, 4.6), (20.4, 7.4), (19.4, 4.2), (17.4, 3), (14.6, 3.2), (12, 5), (11, 2)]
    mask = pixel.poly(W, H, [at(u, v) for u, v in edge])
    core = pixel.poly(W, H, [at(u, v * 0.55) for u, v in edge])
    steel = pixel.new(W, H)
    pixel.paint(steel, mask, STEEL[2])
    pixel.paint(steel, mask & pixel.poly(W, H, [at(11, 0), at(37, 0), at(37, -8), at(11, -8)]), STEEL[3])  # the edge toward the light
    pixel.paint(steel, mask & core, STEEL[1])
    pixel.paint(steel, mask & F.stroke(at(26, 0), at(34, 0)), STEEL[2])
    pixel.paint(steel, mask & (F.stroke(at(20.6, -6.4), at(23, -4.6)) | F.stroke(at(30, -2), at(33, -1))), STEEL[4])
    for one, two in (((17, 0.4), (20, 1.8)), ((20, 1.8), (22.6, 0.6)), ((22.6, 0.6), (25, 1.4))):  # cracks
        pixel.paint(steel, mask & F.stroke(at(*one), at(*two)), RED[2 if light else 1])
    gem = F.tone(pixel.poly(W, H, [at(11.6, 0), at(14, -1.7), at(17.4, 0), at(14, 1.7)]), RED[:4] if light else [RED[0], RED[0], RED[1], RED[2]])
    x, y = at(13.8, -0.4)
    pixel.put(gem, int(x), int(y), RED[4 if light else 3])
    coil = F.limb([at(5.6, 0), at(11.6, 0)], [3.6, 3], "varek_gold")
    rings = pixel.new(W, H)
    for u in (7.6, 9.6):
        pixel.paint(rings, F.stroke(at(u, -1.4), at(u, 1.4)) & (coil[..., 3] == 255), GOLD[1])
    hooks = []
    for v in (-1, 1):
        hooks.append(F.limb([at(4.4, v * 2), at(4.8, v * 6), at(8.4, v * 8)], [2.2, 2.2, 0.9], "varek_blade"))
    wheel = F.tone(F.limb_mask([at(4.4, 0)], [5.6]), GOLD)
    x, y = at(4.4, 0)
    pixel.put(wheel, int(x), int(y), GOLD[0])
    grip = F.limb([at(-6.4, 0), at(3, 0)], [2.6, 2.6], "varek_lining")
    wrap = pixel.new(W, H)
    pixel.paint(wrap, (grip[..., 3] == 255) & (np.add.outer(np.arange(H), np.arange(W)) % 3 == 0), RAMP["varek_lining"][1])
    end = F.limb([at(-7, 0), at(-10.4, 0)], [2.8, 1], "varek_blade")
    cap = F.limb([at(-6.6, 0)], [2.8], "varek_gold")
    return [F.layer(steel), F.layer(gem), *hooks, end, grip, wrap, cap, coil, rings, F.layer(wheel)]


def leg(hip: Point, foot: Point, bend: float | Point) -> list[np.ndarray]:
    """Black trousers, a plate with a golden rim on the knee, and high boots with a broad cuff. The foot points right."""
    fx, fy = foot
    ankle = (fx - 0.8, fy - 3)
    knee = bend if isinstance(bend, tuple) else between(hip, ankle, -bend)
    top = (knee[0] * 0.66 + ankle[0] * 0.34, knee[1] * 0.66 + ankle[1] * 0.34)
    shoe = pixel.poly(W, H, [(fx + 4.4, fy + 1), (fx + 4, fy - 1), (fx + 1.4, fy - 3), (fx - 3, fy - 3), (fx - 3.4, fy + 1)])
    boot = F.tone(shoe | F.limb_mask([top, ankle, (fx - 0.8, fy - 1)], [5.4, 4.8, 4.8]), RAMP["varek_patch"])
    pixel.paint(boot, shoe & ~pixel.shift(shoe, 0, -1), RAMP["varek_patch"][0])
    cuff = F.tone(pixel.poly(W, H, [add(top, -3.4, -1.4), add(top, 3.4, -1.4), add(top, 3.8, 1.8), add(top, -3.4, 1.8)]), RAMP["varek_patch"])
    pixel.paint(cuff, F.stroke(add(top, -3, 1), add(top, 3, 1)) & (cuff[..., 3] == 255), GOLD[1])
    band = F.limb_mask([add(ankle, -2.6, -1), add(ankle, 2.6, -1)], [1.2, 1.2])
    pixel.paint(boot, band & (boot[..., 3] == 255), RAMP["varek_patch"][1])
    plate = F.tone(pixel.poly(W, H, [add(knee, -2, -3.4), add(knee, 1, -4.2), add(knee, 3.4, -2.8), add(knee, 3.2, 1.4), add(knee, 0.8, 3.4), add(knee, -2, 1.6)]), PLATE)
    solid = plate[..., 3] == 255
    pixel.paint(plate, solid & ~pixel.shift(solid, 0, 1), GOLD[3])
    pixel.paint(plate, solid & ~pixel.shift(solid, 0, -1), GOLD[1])
    return [F.limb([hip, knee, top], [6.6, 6, 5], "varek_coat"), F.layer(boot), F.layer(cuff), F.layer(plate)]


def kneeling(hip: Point, knee: Point) -> list[np.ndarray]:
    """His near leg with the knee on the ground and the boot behind it."""
    kx, ky = knee
    shin = F.tone(F.limb_mask([(kx + 0.6, ky), (kx - 6, ky + 0.8), (kx - 9, ky + 0.4)], [5.4, 5, 5]) | pixel.poly(W, H, [(kx - 12.4, ky - 3), (kx - 8.6, ky - 2), (kx - 8, ky + 3.4), (kx - 12.6, ky + 3.4)]), RAMP["varek_patch"])
    plate = F.tone(F.limb_mask([add(knee, 0.6, -0.6)], [6]), PLATE)
    solid = plate[..., 3] == 255
    pixel.paint(plate, solid & ~pixel.shift(solid, 0, 1), GOLD[3])
    pixel.paint(plate, solid & ~pixel.shift(solid, 0, -1), GOLD[1])
    return [F.layer(shin), F.limb([hip, knee], [6.8, 6], "varek_coat"), F.layer(plate)]


def links(a: Point, b: Point, sag: float = 0) -> list[np.ndarray]:
    """An iron chain. Every second link is seen from its edge."""
    n = max(2, round(float(steady.hypot(b[0] - a[0], b[1] - a[1]))))
    dots = []
    for i in range(n + 1):
        t = i / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)
        dots.append((x - 0.5, y - 0.5, STEEL[3 if i % 4 < 2 else 1]))
        if i % 4 == 1:
            dots.append((x - 0.5, y + 0.5, STEEL[2]))
    return [F.layer(F.dots(dots))]


def gauntlet(shoulder: Point, hand: Point, bend: float | Point, far: bool, palm_up: bool = False, light: int = 0) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Black sleeve under two plates, then brass and iron to the fingers. Returns the arm and the hand."""
    elbow = bend if isinstance(bend, tuple) else between(shoulder, hand, bend)

    def way(a: Point, b: Point, t: float) -> Point:
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

    sleeve = F.limb([shoulder, elbow, way(elbow, hand, 0.3)], [6.4, 6, 5], "varek_coat", dark=2 if far else 1)
    upper = F.tone(F.limb_mask([way(shoulder, elbow, 0.35), way(shoulder, elbow, 0.72)], [6.8, 6.4]), PLATE)
    solid = upper[..., 3] == 255
    pixel.paint(upper, solid & ~F.limb_mask([way(shoulder, elbow, 0.1), way(shoulder, elbow, 0.6)], [7.4, 7.2]), GOLD[2])
    plate = F.tone(F.limb_mask([way(elbow, hand, 0.24), way(elbow, hand, 0.74)], [6.6, 5.4]), PLATE)
    solid = plate[..., 3] == 255
    pixel.paint(plate, solid & F.limb_mask([way(elbow, hand, 0.0)], [6.4]), GOLD[2])
    pixel.paint(plate, solid & F.limb_mask([way(elbow, hand, -0.06)], [5.6]), GOLD[3])
    pixel.paint(plate, solid & ~F.limb_mask([way(elbow, hand, 0.1), way(elbow, hand, 0.66)], [7.2, 6]), GOLD[2])
    x, y = way(elbow, hand, 0.5)
    for k in range(3):  # a crack in the iron, dark on this night
        pixel.put(plate, int(x - 0.6 + (k == 1)), int(y - 1 + k), RAMP["varek_red"][1])
    fist = F.tone(F.limb_mask([hand], [5.6]), PLATE)
    solid = fist[..., 3] == 255
    pixel.paint(fist, solid & ~pixel.shift(solid, 0, -1), RED[2])
    pixel.paint(fist, solid & ~pixel.shift(solid, -1, 0), RED[2])
    pixel.paint(fist, solid & ~pixel.shift(solid, 1, 0) & (np.arange(H)[:, None] > hand[1] - 1), RED[1])
    x, y = round(hand[0] - 0.5), round(hand[1] - 0.5)
    fingers = []
    if palm_up:  # four iron fingers, curled like a cup around the red light
        for dx, dy, tone in ((3, -1, 2), (4, -2, 3), (4, -3, 3), (3, -4, 4), (1, -2, 2), (1, -3, 3), (0, -4, 3), (-3, -1, 2), (-3, -2, 3), (-4, -3, 3)):
            fingers.append((x + dx, y + dy, PLATE[tone]))
        fingers += [(x + k, y - 1, RED[3 if k in (0, 1) else 2]) for k in (-2, -1, 0, 1, 2)] + [(x - 1, y - 2, RED[4 if light else 3]), (x + 2, y - 2, RED[3])]
    else:
        fingers += [(x - 1, y - 1, PLATE[4]), (x + 1, y - 1, PLATE[3]), (x, y - 1, PLATE[1]), (x, y, PLATE[1]), (x - 1, y, PLATE[3]), (x + 1, y, PLATE[2]), (x + 1, y + 1, RED[3])]
    return [sleeve, F.layer(upper), F.layer(plate)], [F.layer(fist), F.dots(fingers)]


def bolts(hand: Point, step: int, size: float = 1) -> Spots:
    """Red static that jumps around a gauntlet: two short broken lines, never twice in the same place."""
    out: Spots = []
    for k in range(2):
        a = (step * 2.3 + k * 2.9 + hand[0] * 0.7) % 6.283
        x, y = hand[0] + steady.cos(a) * 3.6 * size, hand[1] + steady.sin(a) * 3.6 * size
        for i in range(3 + (step + k) % 2):
            turn = a + (0.9 if (i + step + k) % 2 else -0.7)
            out.append((x - 0.5, y - 0.5, RED[3 if i else 4]))
            x, y = x + steady.cos(turn) * 1.4, y + steady.sin(turn) * 1.4
            out.append((x - 0.5, y - 0.5, RED[2]))
    return out


def ring(cx: float, cy: float, rx: float, ry: float, tilt: float, phase: float) -> Spots:
    """A turning ring of runes: two thin lines with bright strokes between them. The half behind is darker."""
    c, s = steady.cos(tilt), steady.sin(tilt)

    def at(a: float, grow: float) -> tuple[int, int]:
        x, y = steady.cos(a) * rx * grow, steady.sin(a) * ry * grow
        return math.floor(cx + x * c - y * s), math.floor(cy + x * s + y * c)

    dots: dict[tuple[int, int], str] = {}
    n = 72
    for i in range(n):
        a = i / n * 2 * math.pi
        dots[at(a, 0.6)] = RED[1]
        dots[at(a, 1)] = RED[2]
    marks = max(5, round(rx))
    for i in range(marks):
        a = i / marks * 2 * math.pi + phase
        dots[at(a, 0.8)] = RED[4 if steady.sin(a) > -0.2 else 3]
        dots[at(a, 1)] = RED[3]
    return [(x, y, color) for (x, y), color in dots.items()]


def coat(p: Pose) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """The long skirts: what hangs behind his legs, red inside, and the two front edges. The hem is torn."""
    (hx, hy), s = p.hip, p.sway
    low = GROUND - 2
    back = F.cloth([(hx - 8, hy - 2), (hx + 7, hy - 2), (hx + 9, low - 5), (hx + 5, low - 3), (hx + 2, low - 6), (hx - 2, low - 3), (hx - 6, low - 5)], "varek_lining",
                   folds=[((hx - 2, hy), (hx - 3, low)), ((hx + 3, hy), (hx + 4, low))])
    near = [(hx - 9.6, hy - 2), (hx - 2.4, hy - 2), (hx - 2.8, hy + 8), (hx - 4.4 - s * 0.4, low - 3), (hx - 6.4 - s * 0.7, low + 0.6), (hx - 7.6 - s * 0.8, low - 3.6), (hx - 10.4 - s, low + 1),
            (hx - 12 - s, low - 3), (hx - 15.6 - s * 1.2, low), (hx - 14 - s * 0.8, hy + 13), (hx - 11.4, hy + 5)]
    far = [(hx + 5, hy - 2), (hx + 9, hy - 2), (hx + 10.6 - s * 0.3, hy + 10), (hx + 12.4 - s * 0.6, low - 2), (hx + 10.4 - s * 0.5, low - 3.6), (hx + 9.4 - s * 0.5, low - 0.6), (hx + 7.4 - s * 0.4, low - 3), (hx + 6.4, hy + 8)]
    out = []
    for points, folds, lights in ((near, [((hx - 5.6, hy + 2), (hx - 8 - s * 0.8, low)), ((hx - 8.4, hy + 5), (hx - 11.4 - s, low))], [((hx - 8, hy), (hx - 10.4 - s * 0.7, low - 6))]),
                                  (far, [((hx + 8, hy + 2), (hx + 9.6 - s * 0.5, low))], [])):
        img = F.cloth(points, "varek_coat", folds=folds, lights=lights, dark=1)
        mask = img[..., 3] == 255
        rows = np.arange(H)[:, None]
        hem = mask & ~pixel.shift(mask, 0, -1) & (rows > low - 6)
        pixel.paint(img, hem, GOLD[1])
        pixel.paint(img, hem & (np.arange(W) % 3 == 0), GOLD[2])
        front = mask & ~pixel.shift(mask, -1, 0) if points is near else mask & ~pixel.shift(mask, 1, 0)
        pixel.paint(img, front & (rows < low - 1), GOLD[2])
        pixel.paint(img, front & (rows < low - 1) & (rows % 5 == 0), GOLD[3])
        out.append(img)
    return [back], out


def draw(p: Pose) -> np.ndarray:
    (hx, hy), (cx, cy) = p.hip, p.chest
    lining, panels = coat(p)
    near_arm, near_fist = gauntlet((cx + 2.4, cy + 6.6), p.near_hand, p.bend[2], False, light=1)
    far_arm, far_fist = gauntlet((cx + 19.6, cy + 6.4), p.far_hand, p.bend[3], True, p.open_far, p.rune > 0)
    low = lining + leg((hx + 3, hy + 1), p.far_foot, p.bend[1]) + (kneeling((hx - 2.6, hy + 1), (hx - 5, GROUND - 3)) if p.kneel else leg((hx - 2.6, hy + 1), p.near_foot, p.bend[0])) + panels
    if p.watch:
        low.append(F.grid(WATCH, INK, hx + 3, hy + 3))
    low.append(F.grid(KEYS, INK, hx - 2, hy + 3))
    top = []
    if "far" not in p.before:
        top += far_arm + far_fist
    pad_far = F.grid(PAD_FAR, INK, cx + 16, cy)
    top.append(pad_far)
    collar_back = F.cloth([(cx + 4, cy + 3), (cx + 3.6, cy - 5), (cx + 7, cy - 6), (cx + 17, cy - 5), (cx + 18.6, cy - 3), (cx + 17, cy + 3)], "varek_lining", dark=0)
    top += [collar_back, F.grid(TORSO, INK, cx, cy)]
    top.append(F.cloth([(cx + 14.6, cy + 2), (cx + 15.6, cy - 4), (cx + 18.4, cy - 3.4), (cx + 18.4, cy + 1)], "varek_coat"))
    top.append(F.dots([(cx + 17 + (k > 2), cy - 4 + k, GOLD[2]) for k in range(5)]))
    top.append(F.grid(head(p.face), INK, *p.head))
    near_collar = F.cloth([(cx + 1.4, cy + 2), (cx + 2.4, cy - 5.4), (cx + 5.4, cy - 5.4), (cx + 9, cy + 1), (cx + 6, cy + 4)], "varek_coat")
    top.append(near_collar)
    top.append(F.dots([(cx + 5 + k * 0.7, cy - 5 + k, GOLD[3 if k % 2 else 2]) for k in range(6)] + [(cx + 3, cy - 6, GOLD[2]), (cx + 4, cy - 6, GOLD[3])]))
    if "far" in p.before:
        top += far_arm + far_fist
    if p.held:
        x, y = p.far_hand
        top.append(F.grid(CLOCK[p.held], INK, x - 3, y - 8))
    arm = near_arm + (links(p.near_hand, *p.chain) if p.chain else []) + (weapon(p.flying or p.near_hand, p.blade, p.step % 2) if p.blade is not None else []) + near_fist
    pad = F.grid(PAD, INK, cx - 5, cy - 1)
    top += arm + [pad] if "near" in p.before else []
    if "near" not in p.before:
        top = arm + [pad] + top
    if p.slant:
        top = [lean(layer, p.slant, round(hy)) for layer in top]
    out = pixel.stack(low + top, palette.LINE_OF)
    lights = bolts(p.near_hand, p.step) + bolts(p.far_hand, p.step + 3) if not p.slant else []
    pixel.over(out, F.dots(lights + p.spots))
    if p.rune:
        x, y = p.far_hand[0], p.far_hand[1] - 9
        pixel.over(out, F.dots(ring(x, y, 8 * p.rune, 4.4 * p.rune, -0.3, p.step * 0.35) + [(x - 0.5, y + 3 - k, RED[4 if k % 2 else 3]) for k in range(2)]))
    if p.under:
        back = F.dots(p.under)
        pixel.over(back, out)
        return back
    return out


def streak(x0: int, x1: int, y: int) -> Spots:
    """What the blade leaves in the air: a short level line, red at the tail."""
    return [(x, y, "#ffffff" if x > (x0 + x1 * 2) / 3 else RED[3] if x > (x0 + x1) / 2 else RED[2]) for x in range(x0, x1)]


def poses() -> list[list[np.ndarray]]:
    idle = Pose()
    hems = (0, 1.2, 2, 0.8)
    rows = [[draw(replace(idle, sway=s, step=k)) for k, s in enumerate(hems)]]
    # The point comes up and looks at somebody. Nothing else changes.
    ready = replace(idle, near_hand=(10, 35), blade=8, bend=(1, 1, 2.4, -2), far_hand=(38, 41), near_foot=(17, GROUND), far_foot=(30, GROUND))
    rows.append([draw(replace(ready, sway=s + 1, step=k + 1)) for k, s in enumerate(hems)])
    # The harpoon-blade goes out on its chain, and comes back with whatever it has caught.
    back = replace(idle, chest=(16, 17), head=(20, 1), hip=(26, 36))
    stride = replace(idle, near_foot=(9, GROUND), far_foot=(31, GROUND), hip=(20, 39), chest=(9, 20), head=(13, 4))
    rows.append([
        draw(replace(back, near_hand=(10, 14), bend=(1, 1, (8, 25), -2), blade=4, before=(), far_hand=(42, 32), slant=-0.14, near_foot=(18, GROUND), far_foot=(33, GROUND), sway=-1)),
        draw(replace(stride, near_hand=(23, 28), bend=((10, 49), (31, 50), (13, 32), -2), blade=-2, far_hand=(31, 44), slant=0.2, sway=1, spots=streak(34, 46, 19) + streak(36, 47, 35))),
        draw(replace(stride, near_hand=(34, 27), bend=((10, 49), (31, 50), (22, 25), -2), blade=None, far_hand=(28, 44), slant=0.26, sway=3, chain=((60, 25),))),
        draw(replace(idle, near_hand=(15, 36), bend=(1, 1, 5, -2), blade=None, far_hand=(34, 33), slant=-0.08, chain=((58, 33), 3), near_foot=(16, GROUND), far_foot=(31, GROUND), sway=1, before=("far", "near"))),
    ])
    # He opens his hand, and the runes begin to turn.
    call = replace(idle, far_hand=(39, 32), bend=(1, 1, 2, (37, 36)), open_far=True)
    rows.append([
        draw(replace(call, far_hand=(38, 35), sway=0.6)),
        draw(replace(call, rune=0.5, sway=1.4, step=1)),
        draw(replace(call, rune=1, sway=2.6, step=2)),
        draw(replace(call, rune=1, sway=3.4, step=4, face="shut")),
    ])
    rows.append([
        draw(replace(idle, face="hurt", slant=-0.12, near_foot=(17, GROUND), near_hand=(12, 40), sway=-1.6)),
        draw(replace(idle, face="hurt", slant=-0.06, near_foot=(18, GROUND), sway=-0.6)),
    ])
    # The blade upright before him, both hands on it.
    guard = replace(idle, near_hand=(38, 38), far_hand=(38, 44), bend=(1, 1, 3, -1), blade=-88, near_foot=(17, GROUND), far_foot=(30, GROUND), before=("far", "near"), head=(16, 2), chest=(12, 18))
    rows.append([draw(replace(guard, sway=0.6)), draw(replace(guard, sway=1.4, step=1))])
    # He lowers the weapon. It costs him something not to lean on it.
    tired = replace(idle, face="down", blade=25, hip=(23, 40), near_foot=(17, GROUND), far_foot=(31, GROUND), slant=0.08, far_hand=(33, 47), bend=(2, 3, 2, -2))
    rows.append([draw(replace(tired, head=(17, 6 + a), chest=(12, 21 + b), near_hand=(11, 46), sway=s, step=k)) for k, (a, b, s) in enumerate(((0, 0, 0), (1, 0, 0.6), (1, 1, 1), (0, 1, 0.4)))])
    kneel = Pose(head=(18, 14), chest=(13, 29), hip=(23, 48), near_hand=(11, 54), far_hand=(38, 46), far_foot=(33, GROUND), bend=(1, (34, 50), 3, -3), blade=2, face="down", kneel=True,
                 watch=False, before=("far", "near"))
    rows.append([draw(kneel), draw(replace(kneel, head=(18, 15), step=1, sway=0.6))])
    # He opens his watch, looks at it, and closes it. It always says the same time.
    clock = replace(idle, far_hand=(36, 32), bend=(1, 1, 2, (39, 35)), face="down", watch=False, before=("far", "near"))
    rows.append([
        draw(replace(clock, held="open", head=(18, 2))),
        draw(replace(clock, held="open", head=(18, 2), sway=1, step=1)),
        draw(replace(clock, held="closing", head=(18, 2), sway=1.6, step=2)),
        draw(replace(clock, held="shut", face="stern", far_hand=(36, 34), sway=0.8, step=3)),
    ])
    return rows


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/varek/battle_varek_lantern.png")
    (pixel.ASSETS / "characters/varek/battle_varek_lantern.json").write_text(json.dumps({"frame": [W, H]}) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
