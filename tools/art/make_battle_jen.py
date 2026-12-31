"""Jen in battle. The book is ahead of her, the orrery staff at her back, and nothing she does is in a hurry."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

import palette
import pixel
import steady
import walker
from fighter import FACES, GROUND, H, W, Fighter, Pose, head
from rig import Point, add, between

RAMP = palette.RAMPS
GOLD, LIGHT = RAMP["crown_brass"], RAMP["crystal"]
INK = walker.colors(hair="sage_hair", main="sage_robe", second="sage_violet", third="sage_scarf", metal="crown_brass", wood="sage_teal") | {
    "Y": "#9a6238", "K": "#c4615e", "M": "#a34a4a", "T": GOLD[4], "B": RAMP["cream"][3], "C": RAMP["cream"][1], "n": RAMP["sage_hair"][1],
    "1": RAMP["dome_glass"][1], "2": RAMP["dome_glass"][3]}
FACES |= {
    "sage": ("XX XW YW", "XX XW YW", "aM"),
    "sage reads": ("bX XX YW", "XX XX YY", "aM"),
    "sage low": ("bb XX YY", "bb XX YY", "MM"),
    "sage shut": ("bb bb XX", "bb bb XX", "aM"),
    "sage calls": ("XX XW YW", "XX XW YW", "MK"),
    "sage smiles": ("bb XX YW", "XX XW YW", "MM"),
}

# Her brows say most of what she says: columns and rows of the head, far one first.
BROWS = {
    "calm": ((3, 7), (4, 7), (7, 7), (8, 6), (9, 6), (10, 7)),
    "up": ((3, 6), (4, 6), (7, 6), (8, 5), (9, 5), (10, 6)),
    "low": ((3, 7), (4, 8), (7, 8), (8, 7), (9, 7), (10, 7)),
    "sad": ((3, 7), (4, 6), (7, 6), (8, 6), (9, 7), (10, 7)),
    "one": ((3, 7), (4, 7), (7, 6), (8, 5), (9, 5), (10, 6)),
}
BROW_OF = {"sage": "calm", "sage reads": "low", "sage low": "sad", "sage shut": "sad", "sage calls": "low", "sage smiles": "one", "glad": "up", "hurt": "sad"}

HEAD = """
.....effffe.....
...eefffdeeee...
..eeffedbeffee..
.eeffedbbdeftee.
.effedbbbbdeffed
.efedbbbbbbdeftd
.fedbbbbbbbbdeed
.febbbbbbbbbbdtd
.fbbbbbbbbbbbded
.fbbbbbbbbbbbed.
.fbbbbbbbbbbbed.
.fbbbbbbbbbbaed.
.ebbbbbbbbbabfd.
.d.bbbbbbbaabt..
.d..bbbbbaa.f...
......aaa...d...
"""
OPEN_BOOK = """
.BBB...BBB.
qBBBBCBBBBp
qBCCBCBCCBp
qBBBBCBBBBp
qBCCBCBCBBp
qBBBCCCBBBp
qqBBCpCBBqp
.pqqqpqqqp.
"""
SHUT_BOOK = """
qqqqqqC.
qrrtrrqC
qrtTtrqB
qrrtrrqB
qrrrrqqB
qrqqqqqC
pppppppp
"""
# Seen from its edge, so that a finger can keep the place.
LAP_BOOK = """
..qqqqqqqqq.
.qrrrrrrrrqp
qrrrtTtrrqBp
qrrrrrrrqBCp
qqqqqqqqBCp.
pppppppppp..
"""
F = Fighter(INK)
Spots = list[tuple[float, float, str]]


def circle(cx: float, cy: float, r: float) -> np.ndarray:
    return pixel.disc(W, H, cx, cy, r)


def orrery(cx: float, cy: float, turn: float = 0, tilt: float = -14, wide: float = 2.4, lit: int = 1) -> np.ndarray:
    """The open head of the staff. A second ring stands askew in the first, and two planets run on it.
    `turn` is where they are, `lit` how bright the crystal is: asleep, awake or casting."""
    img = pixel.new(W, H)
    whole, hole = circle(cx, cy, 5.6), circle(cx, cy, 4.3)
    pixel.paint(img, pixel.grow(whole) & ~whole, GOLD[0])
    rim = whole & ~hole
    yy, xx = np.mgrid[0:H, 0:W]
    slope = (xx + 0.5 - cx) + (yy + 0.5 - cy)
    pixel.paint(img, rim, GOLD[2])
    pixel.paint(img, rim & (slope < -3.4), GOLD[3])
    pixel.paint(img, rim & (slope > 4), GOLD[1])
    c, s = steady.cos(math.radians(tilt)), steady.sin(math.radians(tilt))

    def spot(t: float) -> tuple[int, int]:
        x, y = steady.cos(t) * 7.2, steady.sin(t) * wide
        return math.floor(cx + x * c - y * s), math.floor(cy + x * s + y * c)

    path = [(spot(k * math.pi / 40), k) for k in range(80)]
    shades = {0: (LIGHT[0], LIGHT[1], LIGHT[1]), 1: (LIGHT[1], LIGHT[2], LIGHT[4]), 2: (LIGHT[2], LIGHT[3], LIGHT[4])}[lit]
    for (x, y), k in path:  # a line where it leaves the first ring, then the ring itself: dark behind, bright in front
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < W and 0 <= y + dy < H and not img[y + dy, x + dx, 3] and not whole[y + dy, x + dx]:
                pixel.put(img, x + dx, y + dy, GOLD[0])
    for (x, y), k in sorted(path, key=lambda item: item[1] < 40):
        pixel.put(img, x, y, GOLD[1 if k >= 40 else 3 if k > 16 else 2])
    x0, y0 = math.floor(cx), math.floor(cy)
    for dx, dy, tone in ((0, -3, 1), (0, 3, 0), (-1, -1, 1), (-1, 0, 1), (-1, 1, 0), (1, -1, 1), (1, 0, 0), (1, 1, 0), (0, -2, 2), (0, -1, 2), (0, 0, 2), (0, 1, 1), (0, 2, 0)):
        pixel.put(img, x0 + dx, y0 + dy, shades[tone])
    for t, color in ((turn, RAMP["coral_gold"][3]), (turn + 2.6, LIGHT[3])):
        pixel.put(img, *spot(t), color)
    return img


def staff(foot: Point, top: Point, **ring) -> np.ndarray:
    """The brown staff with brass at both ends, and its orrery beyond `top`."""
    dx, dy = top[0] - foot[0], top[1] - foot[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    at = lambda d: (top[0] - ux * d, top[1] - uy * d)
    wood = F.limb([foot, top], [2.0, 2.0], "leather", lit=0)
    parts = [wood, F.limb([foot, (foot[0] + ux * 2, foot[1] + uy * 2)], [1.4, 1.9], "crown_brass", lit=0), F.limb([at(4.4), at(0)], [2.0, 2.6], "crown_brass", dark=1)]
    out = pixel.stack(parts, palette.LINE_OF)
    pixel.over(out, orrery(top[0] + ux * 6.4, top[1] + uy * 6.4, **ring))
    return out


def ribbon(points: list[Point], widths: list[float]) -> np.ndarray:
    """A long loose end of the scarf."""
    mask = F.limb_mask(points, widths)
    img = F.tone(mask, RAMP["sage_scarf"], lit=1, dark=1)
    pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), RAMP["sage_scarf"][3])
    return F.layer(img)


def scarf_end(p: Pose) -> list[np.ndarray]:
    """It trails behind her in any wind, and there is always some. `wave` lifts its end."""
    x, y = p.chest[0] + 3, p.chest[1]
    s, w = p.extra.get("scarf", 12), p.extra.get("wave", 0)
    drop = p.extra.get("drop", 21)
    return [ribbon([(x, y), (x + s * 0.2, y + drop * 0.42), (x + s * 0.56, y + drop * 0.74 - w * 0.4), (x + s, y + drop * 0.86 - w), (x + s * 1.3, y + drop - w * 1.4)], [3, 4.6, 5.4, 4.8, 2.6])]


def mane(p: Pose) -> list[np.ndarray]:
    """Hair down her back to the waist."""
    hx, hy = p.head
    s = p.sway
    a, long = (hx + 12.4, hy + 8), p.extra.get("hair", 17)
    img = F.limb([a, add(a, 1.8 + s * 0.5, long * 0.36), add(a, 1.6 + s, long * 0.7), add(a, 2.6 + s * 1.6, long)], [6, 6.6, 5.4, 2], "sage_hair", lit=1, dark=2)
    mask = img[..., 3] == 255
    pixel.paint(img, F.stroke(add(a, 1, 2), add(a, 2.4 + s * 1.2, long * 0.8)) & mask, RAMP["sage_hair"][1])
    return [img]


def pins(p: Pose) -> list[np.ndarray]:
    x, y = p.head
    out = []
    for ax, ay, bx, by in ((12.6, 3, 16.4, 0.6), (13.4, 5, 18, 4), (13.6, 7, 17.4, 7.4)):
        img = pixel.new(W, H)
        pixel.paint(img, F.stroke((x + ax, y + ay), (x + bx, y + by)), GOLD[2])
        pixel.put(img, math.floor(x + bx + 0.5), math.floor(y + by + 0.5), GOLD[3])
        out.append(F.layer(img))
    return out


def arm(shoulder: Point, hand: Point, bend: float, near: bool) -> list[np.ndarray]:
    """A teal cap, a wide pale sleeve that ends below the elbow, a bare forearm with a bangle, and the hand."""
    elbow = between(shoulder, hand, bend)
    dx, dy = hand[0] - elbow[0], hand[1] - elbow[1]
    n = math.hypot(dx, dy) or 1
    wrist = (hand[0] - dx / n * 2.6, hand[1] - dy / n * 2.6)
    mouth = (elbow[0] + dx * 0.16, elbow[1] + dy * 0.16)
    hang = [(mouth[0] - 2.6, mouth[1] - 1), (mouth[0] + 2.4, mouth[1] - 1.6), (elbow[0] + 2.8, elbow[1] + 5.4), (elbow[0] - 0.4, elbow[1] + 3.6)]
    sleeve = F.tone(F.limb_mask([shoulder, elbow, mouth], [4.2, 4.8, 5]) | pixel.poly(W, H, hang), RAMP["sage_robe"], dark=1)
    band = F.dots([(wrist[0] - 0.5, wrist[1] - 0.5, GOLD[3]), (wrist[0] - 0.5 - dy / n, wrist[1] - 0.5 + dx / n, GOLD[2]), (wrist[0] - 0.5 + dy / n, wrist[1] - 0.5 - dx / n, GOLD[3])])
    out = [F.limb([mouth, hand], [2.8, 2.6], "skin", lit=0), F.layer(sleeve), band, F.limb([hand, hand], [3.4, 3.4], "skin")]
    cap = F.tone(F.limb_mask([shoulder], [5.2]), RAMP["sage_teal"])
    top = F.limb_mask([add(shoulder, 0, -0.6)], [5]) & (np.arange(H)[:, None] < shoulder[1] - (0 if near else -1))
    pixel.paint(cap, top, GOLD[2])
    pixel.paint(cap, top & ~pixel.shift(top, 0, 1), GOLD[3])
    out.append(F.layer(cap))
    if not near:
        out.append(F.dots([(shoulder[0] - 1.4, shoulder[1] - 1, INK["2"]), (shoulder[0] - 0.4, shoulder[1] - 1, INK["1"])]))
    return out


def skirt(p: Pose) -> list[np.ndarray]:
    """The long robe, open in front over dark trousers: teal corners with a gold hem, and the violet front."""
    (hx, hy), s = p.hip, p.sway * 0.6
    low = p.extra.get("hem", hy + 12)
    back = p.extra.get("train", 7.4)
    shape = [(hx - 3.6, hy - 1), (hx + 4.4, hy - 1), (hx + back * 0.8 + s, (hy + low) / 2), (hx + back + 1 + s, low - 1.4), (hx + back * 0.5 + s, low + 1), (hx + 1.4 + s * 0.4, low - 0.6), (hx - 0.4, hy + 3)]
    lining = F.cloth([(hx - 3, hy), (hx + 3, hy), (hx + 5 + s, low - 0.6), (hx - 4.4 + s * 0.4, low - 0.8)], "sage_teal", lit=0)
    far = F.cloth([(hx - 4, hy - 1), (hx - 1, hy - 1), (hx - 3 + s * 0.3, low - 1), (hx - 8 + s * 0.3, low - 0.6), (hx - 6.6 + s * 0.2, (hy + low) / 2)], "sage_robe", dark=0)
    solid = far[..., 3] == 255
    pixel.paint(far, solid & ~pixel.shift(solid, 0, -1) & (np.arange(H)[:, None] > low - 4), GOLD[2])
    robe = F.cloth(shape, "sage_robe", folds=[((hx + 2, hy + 1), (hx + 4 + s, low)), ((hx + 4, hy + 1), (hx + back * 0.86 + s, low - 3))], dark=1)
    solid = robe[..., 3] == 255
    corner = pixel.poly(W, H, [(hx + back * 0.34 + s, low + 1.6), (hx + back * 0.7 + s, low - 6), (hx + back + 3 + s, low - 6), (hx + back + 3 + s, low + 1.6)]) & solid
    pixel.paint(robe, corner, RAMP["sage_teal"][2])
    pixel.paint(robe, corner & ~pixel.shift(corner, 1, 0), GOLD[2])
    hem = solid & ~pixel.shift(solid, 0, -1) & (np.arange(H)[:, None] > low - 5)
    pixel.paint(robe, hem, GOLD[2])
    lx = p.extra.get("front", -1.6)
    panel = F.cloth([(hx - 2.8, hy - 1), (hx + 0.6, hy - 1), (hx + 1.6 + lx + s * 0.3, low - 3), (hx - 0.4 + lx + s * 0.3, low - 0.4), (hx - 2.6 + lx + s * 0.3, low - 2.6)], "sage_violet")
    solid = panel[..., 3] == 255
    pixel.paint(panel, solid & ~pixel.shift(solid, 0, -1), GOLD[2])
    star = (hx - 0.8 + lx * 0.8 + s * 0.2, low - 5)
    marks = F.dots([(star[0], star[1], GOLD[3]), (star[0] - 1, star[1] - 1, GOLD[2]), (star[0] + 1, star[1] - 1, GOLD[2]), (star[0], star[1] - 2, GOLD[3])])
    return [lining, far, robe, panel, marks]


def trunk(p: Pose) -> list[np.ndarray]:
    (cx, cy), (hx, hy) = p.chest, p.hip
    body = F.cloth([(cx - 4, cy - 1), (cx + 4.4, cy - 1), (hx + 3.8, hy - 1), (hx - 3.4, hy - 1)], "sage_robe", line=False)
    front = F.cloth([(cx - 3.6, cy), (cx + 0.6, cy), (hx + 0.6, hy - 1), (hx - 3, hy - 1)], "sage_violet", line=False, lit=0, dark=0)
    edge = pixel.new(W, H)
    pixel.paint(edge, F.stroke((cx + 0.4, cy), (hx + 0.2, hy - 2)), GOLD[2])
    jewel = F.dots([(cx - 2, cy + 3.6, INK["2"]), (cx - 2, cy + 4.6, GOLD[2])])
    sash = F.limb([(hx - 3, hy - 2), (hx + 3.6, hy - 1.8)], [2.8, 2.8], "sage_teal", line=False, dark=0)
    belt = F.limb([(hx - 3.4, hy), (hx + 4, hy + 0.4)], [1.6, 1.6], "leather", line=False, lit=0, dark=0)
    return [body, front, edge, jewel, sash, belt, F.dots([(hx - 1.6, hy - 0.4, GOLD[3]), (hx - 0.6, hy - 0.4, GOLD[2])])]


def collar(p: Pose) -> list[np.ndarray]:
    """The scarf round her neck, and the braid that falls over it."""
    cx, cy = p.chest
    loop = [(cx - 5, cy - 1), (cx - 3, cy - 3.4), (cx + 4, cy - 3.6), (cx + 5.6, cy - 0.6), (cx + 3, cy + 2.4), (cx - 1.4, cy + 3), (cx - 4.4, cy + 1.6)]
    return [F.cloth(loop, "sage_scarf", folds=[((cx - 4, cy), (cx + 0.6, cy + 1.4)), ((cx + 1, cy + 1), (cx + 5, cy - 1))], lights=[((cx - 3, cy + 1), (cx + 2, cy + 2)), ((cx - 3, cy - 1), (cx + 1, cy))])]


def face(p: Pose) -> list[np.ndarray]:
    x, y = round(p.head[0]), round(p.head[1])
    smile = [(x + 7, y + 12, INK["M"])] if p.face in ("sage", "sage reads", "sage smiles") else []  # one corner only
    return [F.grid(head(HEAD, p.face), INK, x, y), F.dots(smile), F.dots([(x + dx, y + dy, INK["n"]) for dx, dy in BROWS[p.extra.get("brow", BROW_OF[p.face])]])]


def braid(p: Pose) -> np.ndarray:
    x, y = p.head[0] + 12, p.head[1] + 12
    s = p.sway * 0.3
    rows = ("fe", "de", "fd", "ee", "fd", "de", "tu", "ed")
    img = pixel.new(W, H)
    for k, row in enumerate(rows):
        for i, letter in enumerate(row):
            pixel.put(img, round(x + i + s * k / 4), round(y + k), INK[letter])
    return F.layer(img)


def book(p: Pose) -> list[np.ndarray]:
    if not p.extra.get("book"):
        return []
    kind, dx, dy = p.extra["book"]
    rows = {"open": OPEN_BOOK, "shut": SHUT_BOOK, "lap": LAP_BOOK}[kind]
    return [F.grid(rows, INK, p.far_hand[0] + dx, p.far_hand[1] + dy)]


def draw(p: Pose) -> np.ndarray:
    (hx, hy), (cx, cy) = p.hip, p.chest
    out = pixel.new(W, H)
    pixel.over(out, F.dots(p.extra.get("behind", [])))
    rod = staff(*p.tool, **p.extra.get("ring", {}))
    ahead = p.extra.get("ahead", False)  # the staff before her
    if not ahead:
        pixel.over(out, rod)
    layers = scarf_end(p) + mane(p)
    layers += F.leg((hx - 1.4, hy + 2), p.far_foot, p.bend[0], "sage_slops", "leather", 4, 0.3)
    layers += skirt(p)[:2]
    layers += F.leg((hx + 1.8, hy + 2), p.near_foot, p.bend[1], "sage_slops", "leather", 4, 0.3)
    layers += skirt(p)[2:]
    far = arm((cx - 4, cy + 1.4), p.far_hand, p.bend[2], False)
    near = arm((cx + 4, cy + 1.6), p.near_hand, p.bend[3], True)
    layers += trunk(p)
    tome = book(p)
    late = p.extra.get("late", False)  # the far arm and the book pass before the face
    first = far[:3] + far[4:] + tome + far[3:4]  # her fingers lie over the edge of the book
    if not late:
        layers += first
    layers += collar(p) + (pins(p) if p.extra.get("pins", True) else []) + [*face(p)]
    layers += [braid(p)]
    if late:
        layers += first
    if not ahead:
        layers += near
        pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    else:
        pixel.over(out, pixel.stack(layers, palette.LINE_OF))
        pixel.over(out, rod)
        pixel.over(out, pixel.stack(near, palette.LINE_OF))
    pixel.over(out, F.dots(p.extra.get("sparks", [])))
    return out


def moved(p: Pose, dx: float = 0, dy: float = 0, **changes) -> Pose:
    """The body and the hands shifted over feet that stay. The staff stands still."""
    extra = p.extra | changes.pop("extra", {})
    new = replace(p, head=add(p.head, dx, dy), chest=add(p.chest, dx, dy), hip=add(p.hip, dx * 0.6, dy * 0.6),
                  far_hand=add(p.far_hand, dx, dy), near_hand=add(p.near_hand, dx, dy), extra=extra)
    return replace(new, **changes)


IDLE = Pose(head=(6, 2), chest=(14.6, 20), hip=(14.8, 31), far_foot=(11.4, GROUND), near_foot=(18.4, GROUND), far_hand=(6, 31.4), near_hand=(25, 28), face="sage", bend=(-1, -0.6, 3, 3),
            tool=((26, GROUND + 0.4), (26, 14)), extra={"pins": False, "book": ("open", -5, -8.6)})


def stars(points: list[Point], shown: int, great: int = 0) -> Spots:
    """A star diagram: thin cyan lines from star to star. Every other one has short arms, and `great` says which."""
    out = []
    for a, b in list(zip(points, points[1:]))[:shown]:
        n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, LIGHT[3 if i % 3 else 2]) for i in range(1, n)]
    for k, (x, y) in enumerate(points[:shown + 1]):
        out += [(x + dx, y + dy, LIGHT[3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (k + great) % 2] + [(x, y, "#ffffff")]
    return out


def dial(part: float, turn: float) -> tuple[Spots, Spots]:
    """The face of a clock lying on the ground around her: what is behind her feet and what is before them."""
    back, front = [], []
    for k in range(int(96 * part)):
        a = k * 2 * math.pi / 96 + math.pi * 0.75
        x, y = 15.5 + steady.cos(a) * 15, 41.6 + steady.sin(a) * 4.6
        (front if steady.sin(a) > 0 else back).append((x, y, LIGHT[3 if k % 8 < 5 else 2]))
    for k in range(int(12 * part)):
        a = k * math.pi / 6 + turn + math.pi * 0.75
        x, y = 15.5 + steady.cos(a) * 12, 41.6 + steady.sin(a) * 3.2
        (front if steady.sin(a) > 0 else back).append((x, y, "#ffffff" if k % 3 == 0 else LIGHT[2]))
    return back, front


def motes(step: int) -> Spots:
    """Sparks of the same light that rise from the open pages and from the dial."""
    return [(x, y - step, LIGHT[4 if k % 2 else 3]) for k, (x, y) in enumerate(((3, 18), (9, 19), (1, 35), (29, 30), (28, 22), (30, 38)))]


def ward(cx: float, cy: float, r: float, turn: float) -> Spots:
    """Defending: the near half of a dial stands before her like a shield."""
    out = []
    for k in range(101):
        a = math.radians(100 + k * 1.6)
        for d in (0, 1):
            out.append((cx + steady.cos(a) * (r - d) - 0.5, cy + steady.sin(a) * (r - d) - 0.5, LIGHT[4 if (k + turn) % 25 < 5 else 3 - d]))
    for k in range(7):
        a = math.radians(104 + k * 24 + turn)
        out += [(cx + steady.cos(a) * (r - d) - 0.5, cy + steady.sin(a) * (r - d) - 0.5, LIGHT[2]) for d in (3, 4)]
    return out


def flash(x: float, y: float, r: int) -> Spots:
    """A long thin star, where the lance of light begins."""
    out = []
    for d in range(-r, r + 1):
        out += [(x + d, y, LIGHT[4 if abs(d) < r * 0.6 else 3]), (x, y + d * 0.7, LIGHT[4 if abs(d) < r * 0.5 else 3])]
    return out + [(x + dx, y + dy, LIGHT[3]) for dx in (-1, 1) for dy in (-1, 1)] + [(x + 2 * dx, y + 2 * dy, LIGHT[2]) for dx in (-1, 1) for dy in (-1, 1)]


def sitting(dy: float) -> np.ndarray:
    """Fallen: back on her heels, the staff on the ground with its light out, one finger in the book."""
    out = staff((1.6, 46.2), (19.6, 42.8), lit=0, turn=1, tilt=70, wide=1.6)
    p = Pose(head=(6, 14 + dy), chest=(15, 31 + dy * 0.6), hip=(17.4, 41), face="sage shut", sway=-0.4)
    (cx, cy), (hx, hy) = p.chest, p.hip
    layers = [ribbon([(cx + 3, cy), (cx + 6.4, cy + 5), (cx + 7.4, cy + 10), (cx + 10.6, 45.6)], [3, 4, 4, 2.6])]
    layers += mane(replace(p, extra={"hair": 16}))
    layers += [F.limb([(26, 45), (22, 45)], [3.6, 3.6], "leather"),
               F.cloth([(hx - 3, hy - 4), (hx + 4, hy - 4), (hx + 8.6, 44), (hx + 8, GROUND + 0.8), (4.4, GROUND + 0.8), (4, 43.4), (8, 40.4)], "sage_robe",
                       folds=[((hx + 1, hy), (hx + 5, 46)), ((hx - 4, hy + 1), (hx - 8, 46))]),
               F.cloth([(hx - 6.4, hy - 1.4), (hx - 2, hy - 2), (9.4, GROUND + 0.8), (5, GROUND + 0.8), (6, 42)], "sage_violet")]
    corner = F.cloth([(hx + 4, GROUND + 0.8), (hx + 6, 42), (hx + 8.8, 43.4), (hx + 8, GROUND + 0.8)], "sage_teal")
    layers += [corner, F.dots([(x, 46, GOLD[2]) for x in range(5, 25)])]
    layers += trunk(p)
    far, near = arm((cx - 4, cy + 1.4), (3.4, 41), 2, False), arm((cx + 4, cy + 1.6), (15.4, 40.4), 3, True)
    layers += far[:3] + far[4:] + [F.grid(LAP_BOOK, INK, 3, 37)] + far[3:4]
    layers += collar(p) + pins(p) + [*face(p), braid(p)] + near
    layers.append(F.dots([(13, 40, RAMP["skin"][3]), (12, 40, RAMP["skin"][2]), (13, 41, RAMP["skin"][1]), (11, 41, RAMP["skin"][0]), (12, 41, RAMP["skin"][1])]))  # the finger between the pages
    pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    return out


def poses() -> list[list[np.ndarray]]:
    breath = ((0, 0, 0), (0.5, 0.4, 1.4), (1, 0.8, 2.4), (0.5, 0.4, 1))
    rows = [[draw(moved(IDLE, 0, dy, sway=w, extra={"wave": v, "ring": {"turn": 0.5 + k * 1.57}})) for k, (dy, w, v) in enumerate(breath)]]
    # The staff laid across both hands, the ring ahead of her.
    ready = Pose(head=(10, 4), chest=(18, 22), hip=(18.6, 33), far_foot=(11, GROUND), near_foot=(24, GROUND), far_hand=(12.4, 30), near_hand=(20.6, 35), face="sage", bend=(-1.6, -1, 1, 3), sway=1,
                 tool=((29, 41.6), (11.6, 28.4)), extra={"ahead": True, "scarf": 8.6, "drop": 15, "hem": 44})
    rows.append([draw(moved(ready, 0, dy, sway=1 + w, tool=(add(ready.tool[0], 0, dy), add(ready.tool[1], 0, dy)), extra={"wave": v, "ring": {"tilt": -50, "turn": 0.5 + k * 1.57}}))
                 for k, (dy, w, v) in enumerate(breath)])
    # Attack: she lifts the staff, sets it straight, lets the light go once, and stands as before.
    lift = replace(ready, head=(6, 3), chest=(14.6, 21), hip=(16, 32), far_foot=(11, GROUND), near_foot=(20.6, GROUND), far_hand=(7.6, 32), near_hand=(24.6, 24), bend=(-1, -1, 3, 2), sway=0,
                   tool=((23.4, 40.6), (25.4, 14)), extra={"pins": False, "book": ("shut", -5, -8), "scarf": 10, "drop": 18, "ring": {"tilt": 10, "turn": 1}})
    thrust = replace(ready, head=(9, 5), chest=(17, 23), hip=(19, 33.4), far_foot=(8.6, GROUND), near_foot=(26, GROUND), far_hand=(13, 26.6), near_hand=(22, 29), bend=(-2, -1, 1, 2), sway=2, face="sage calls",
                     tool=((30, 31.6), (12.4, 26.4)), extra={"ahead": True, "scarf": 9, "drop": 15, "wave": 4, "hem": 44, "ring": {"tilt": -84, "turn": 2, "lit": 2}})
    shot = moved(thrust, -1, 0.6, tool=((29, 32), (11.4, 26.8)), sway=2.6, extra={"wave": 6, "ring": {"tilt": -84, "turn": 4, "lit": 2, "wide": 3}, "sparks": flash(5, 24, 10)})
    rows.append([draw(lift), draw(thrust), draw(shot), draw(moved(IDLE, 0, 0.5, sway=0.6, extra={"book": ("shut", -4, -7.6), "wave": 2, "ring": {"turn": 5, "tilt": -4}}))])
    # Cast: the book opens by itself, the rings turn, and the diagram comes to light around her.
    call = moved(IDLE, 1, 0, far_hand=(6.6, 34), sway=1, tool=((26, GROUND + 0.4), (25.6, 14)), extra={"book": ("open", -5, -12), "ring": {"lit": 2, "turn": 1}})
    row = [draw(replace(call, face="sage reads", extra=call.extra | {"wave": 2}))]
    for dy, w, part, turn, rise, face, ring, signs in (
            (-0.3, 1.6, 0.45, 0, -13, "sage", {"tilt": 14, "turn": 3, "wide": 1}, stars([(1, 15), (6, 10), (2, 5)], 1)),
            (-0.6, 2.2, 1, 0.26, -14, "sage calls", {"tilt": 22, "turn": 5, "wide": 2.8}, stars([(1, 15), (6, 10), (2, 5), (7, 1)], 3, 1) + motes(0)),
            (-0.6, 2.8, 1, 0.52, -14, "sage calls", {"tilt": -40, "turn": 7, "wide": 1.8}, stars([(1, 15), (6, 10), (2, 5), (7, 1)], 3) + motes(1))):
        back, front = dial(part, turn)
        row.append(draw(moved(call, 0, dy, sway=w, face=face, extra={"book": ("open", -5, rise), "wave": 2 + w * 2, "ring": ring | {"lit": 2}, "behind": back, "sparks": front + signs})))
    rows.append(row)
    # Hurt: a step back, the book held tight.
    hurt = replace(IDLE, head=(13, 4), chest=(20, 22), hip=(17.6, 32), far_foot=(9.4, 43.6), near_foot=(21, GROUND), far_hand=(15.4, 31), near_hand=(11.4, 28), face="hurt", sway=-2.4, bend=(-1, -2, 2, -2),
                   tool=((16.6, GROUND + 0.4), (8.8, 17)), extra={"pins": True, "ahead": True, "book": ("shut", -6, -5), "scarf": 7, "drop": 9, "wave": 5, "ring": {"tilt": -14, "turn": 2}})
    rows.append([draw(hurt), draw(replace(moved(hurt, -1, 1, sway=-1.2, tool=((16.6, GROUND + 0.4), (8.2, 18)), extra={"wave": 1}), far_foot=(10.4, GROUND)))])
    # Defend: low behind the staff, and half a dial of light before her.
    guard = Pose(head=(15, 10), chest=(21.6, 28), hip=(20.6, 36.4), far_foot=(13, GROUND), near_foot=(26, GROUND), far_hand=(9, 35), near_hand=(11, 40), face="sage", bend=(-3, -2, 1, 3), sway=0.4,
                 tool=((8.6, GROUND + 0.4), (8.6, 28.6)), extra={"ahead": True, "scarf": 6, "drop": 13, "hem": 45, "train": 6, "pins": False})
    rows.append([draw(replace(guard, extra=guard.extra | {"sparks": ward(17, 29, 16, 0), "ring": {"lit": 2, "tilt": 0, "turn": 1}})),
                 draw(moved(guard, 0, 0.8, extra={"sparks": ward(17, 29, 16, 8), "ring": {"lit": 2, "tilt": 0, "turn": 2.6}}))])
    # Low: on one knee, her weight on the staff behind her.
    kneel = Pose(head=(5, 15), chest=(14.2, 32), hip=(17, 38.6), far_foot=(9.6, GROUND), near_foot=(23, GROUND), far_hand=(9.6, 41), near_hand=(25, 27), face="sage low", bend=(-3, 0, 3, -1), sway=-0.6,
                 tool=((26, GROUND + 0.4), (25.8, 19.4)), extra={"book": ("shut", -5, -6), "hem": 46, "scarf": 9, "drop": 13, "ring": {"lit": 1, "turn": 1, "wide": 1.6}, "pins": True})
    rows.append([draw(replace(moved(kneel, 0, dy), head=(5, 15 + h), near_hand=kneel.near_hand)) for h, dy in ((0, 0), (1, 0), (1, 0.8), (0, 0.8))])
    rows.append([sitting(0), sitting(1)])
    # Victory: the book shuts, and something behind it is not quite a smile.
    snap = [(x, y, RAMP["cream"][3]) for x, y in ((1, 19), (2, 20), (6, 18), (6, 19), (11, 19), (10, 20))]
    hide = moved(IDLE, 0, 0.5, far_hand=(9.4, 22), bend=(-1, -0.6, -6, 3), extra={"late": True, "book": ("shut", -5, -7.4), "wave": 2})
    rows.append([draw(moved(IDLE, 0, 0.5, face="sage reads", extra={"wave": 1})),
                 draw(moved(IDLE, 0, 0.5, face="sage", extra={"book": ("shut", -4, -8.6), "sparks": snap, "wave": 2, "ring": {"turn": 2}})),
                 draw(replace(hide, face="sage smiles", extra=hide.extra | {"ring": {"turn": 3.6}})),
                 draw(replace(moved(hide, 0, 0.5), face="glad", extra=hide.extra | {"ring": {"turn": 5.2}, "wave": 3}))])
    return rows


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/jen/battle_jen_default.png")


if __name__ == "__main__":
    main()
