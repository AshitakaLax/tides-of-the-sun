"""The other two enemies of Verbena Cay: the Wind-Imp and the Grey Gull, in battle and on the map.

They stand on the left and face right. Battle rows are idle, attack, hurt and defeat. The imp is a
whirlwind in a hat that is not its own. The gull is an ordinary gull that the Static got into: when
it is beaten, the grey falls off and it is only surprised.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from rig import Point, Rig, between

RAMP, LINE = palette.RAMPS, palette.LINE_OF
IMP, STRAW, STATIC, EDGE = RAMP["imp"], RAMP["hair_honey"], RAMP["static"], RAMP["static_edge"]


def save(name: str, rows: list[list[np.ndarray]]) -> None:
    h, w = rows[0][0].shape[:2]
    pixel.save(pixel.sheet(rows, 4), f"enemies/{name}.png")
    if not name.startswith("field_"):
        (pixel.ASSETS / f"enemies/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


# Wind-Imp ------------------------------------------------------------------------------------------

FACE = """
.....cccccb.......
...ccddccccbb.....
..cdddccccccbba...
.cdddccccccccbba..
.cdccccccccccbba..
.cc111bccc111bba..
.cc222bccc222bba..
.cb222bccc222baa..
.cb333bbbb333baa..
..bmmmmmmmmmmbaa..
..bnnnnnnnnnnaa...
...aooooooooaa....
....aaaaaaaa......
"""
# Three pixels for each of four rows; `333` is the lower lid.
IMP_EYES = {"smug": ("kkk", "YXW", "YXX", "bYb"), "wide": ("YYY", "YXX", "YXX", "YYY"), "blink": ("ccc", "ccc", "kkk", "bbb"), "hurt": ("kcc", "ckk", "ckk", "kbb"),
            "dizzy": ("ckk", "kck", "kkc", "bbb")}
IMP_MOUTHS = {"grin": ("bkWWWWWWkb", "bbkWkWWkkb", "bbkkkkbb"), "open": ("bkWWWWWWkb", "bkrrrrrrkb", "bkrrrrkb"), "oh": ("bbbbkkkbbb", "bbbbkrkbbb", "bbbbkkbb"), "flat": ("bbbbbbbbbb", "bbkkkkkkbb", "bbbbbbbb")}
HAT = """
.......xxxxxw.........
......xxxwwwwwv.......
......xxwwwwwwv.......
......RRRRRRRRr.......
.xxxxxwwwwwwwwwwwwwv..
xxwwwwwwwwwwwwwwwwwwvv
..vvvvvvvvvvvvvvvvvv..
"""
COIN = ".Tt.\nTttS\nTttS\n.SS."


@dataclass
class Imp:
    x: float = 0
    y: float = 0  # how far it hovers below its usual height
    lean: float = 0  # how far the head is ahead of the tail
    phase: float = 0
    eyes: str = "smug"
    mouth: str = "grin"
    near: Point = (8, 27)
    far: Point = (30, 21)
    hat: tuple[float, float] | None = (0, 0)  # moved away from the head
    ears: float = 0  # how far they are blown back
    girth: float = 15
    coin: Point | None = None
    lines: tuple[tuple[float, float, int], ...] = ()  # streaks of wind: x, y and length


def whirl(f: Rig, cx: float, foot: float, top: float, bottom: float, width: float, phase: float) -> np.ndarray:
    """A small whirlwind that stands on its point, with bands of light running round it."""
    img = pixel.new(f.w, f.h)
    for y in range(max(round(top), 0), min(round(bottom) + 1, f.h)):
        t = (y - top) / max(bottom - top, 1)
        # Every fourth row or so a turn of the wind stands out.
        half = width / 2 * (1 - t) ** 0.75 + 0.9 + (1.1 if (y + phase * 1.6) % 5 < 1.6 and 0.1 < t < 0.85 else 0)
        mid = cx + (foot - cx) * t + steady.sin(t * 5.5 + phase) * 2.2 * t
        for x in range(round(mid - half), round(mid + half)):
            side = (x + 0.5 - mid) / half
            band = (y * 1.0 - side * 1.6 + phase * 1.6) % 5
            pixel.put(img, x, y, IMP[4] if band < 1 and side < 0.6 else IMP[3] if band < 2.4 and side < 0.75 else IMP[1] if side > 0.55 or band > 4.2 else IMP[2])
    return f.layer(img)


def imp_face(eyes: str, mouth: str) -> str:
    out = FACE
    for n, row in enumerate(IMP_EYES[eyes], 1):
        out = out.replace(str(n) * 3, row)
    for letter, row in zip("mno", IMP_MOUTHS[mouth]):
        out = out.replace(letter * len(row), row)
    return out


def imp(p: Imp) -> np.ndarray:
    f = Rig(40, 40)
    ink = {"a": IMP[1], "b": IMP[2], "c": IMP[3], "d": IMP[4], "k": IMP[0], "Y": RAMP["amber"][3], "X": RAMP["eye"][0], "W": "#ffffff", "r": RAMP["coral_pink"][2]}
    straw = {"v": STRAW[1], "w": STRAW[2], "x": STRAW[3], "R": RAMP["red"][2], "r": RAMP["red"][1]}
    hx, hy = 10 + p.x + p.lean, 9 + p.y
    mid = hx + 8.4
    layers = []
    shoulder = (mid, hy + 14)
    layers.append(f.limb([(mid + 2, shoulder[1]), between((mid + 2, shoulder[1]), p.far, -1.6), p.far], [2.8, 2.2, 3.6], "imp"))
    for (dx, dy), (bx, by) in (((-6.4, 5), (-5 - p.ears, -4 + p.ears * 0.7)), ((6.6, 5), (6.4 - p.ears, -4.4 + p.ears * 0.5))):
        root = (mid + dx, hy + dy)
        layers.append(f.limb([root, (root[0] + bx * 0.6, root[1] + by * 0.3), (root[0] + bx, root[1] + by)], [5, 3.6, 1.4], "imp"))
    layers.append(whirl(f, mid, 19 + p.x * 0.4, hy + 11, 38, p.girth, p.phase))
    layers.append(f.grid(imp_face(p.eyes, p.mouth), ink, hx, hy))
    if p.hat:
        layers.append(f.grid(HAT, straw, hx - 2 + p.hat[0], hy - 5 + p.hat[1]))
    layers.append(f.limb([(mid - 4, shoulder[1] + 0.6), between((mid - 4, shoulder[1]), p.near, 2), p.near], [2.8, 2.4, 4], "imp"))
    if p.coin:
        brass = RAMP["brass"]
        layers.append(f.grid(COIN, {"T": brass[4], "t": brass[3], "S": brass[1]}, p.coin[0], p.coin[1]))
    out = pixel.stack(layers, LINE)
    for i, (x, y, n) in enumerate(p.lines):
        for k in range(n):
            px, py = round(x + k), round(y - (1 if k == n - 1 else 0))
            if 0 <= px < 40 and 0 <= py < 40 and not out[py, px, 3]:
                pixel.put(out, px, py, IMP[4] if i % 2 else RAMP["cyan"][3])
    return out


def peeking(wisp: int, eyes: bool) -> np.ndarray:
    """The hat on the ground, and what is left of the imp beneath it."""
    f = Rig(40, 40)
    straw = {"v": STRAW[1], "w": STRAW[2], "x": STRAW[3], "R": RAMP["red"][2], "r": RAMP["red"][1]}
    puff = (pixel.disc(40, 40, 11, 36, 3) | pixel.disc(40, 40, 19.5, 34, 5.4) | pixel.disc(40, 40, 28, 36, 3.2) | pixel.disc(40, 40, 32.4, 37.4, 1.6)) & (np.arange(40)[:, None] < 39)
    layers = [f.layer(f.tone(puff, IMP))]
    if eyes:
        layers.append(f.grid("YX..YX\nYX..YX", {"Y": RAMP["amber"][3], "X": RAMP["eye"][0]}, 17, 35, line=False))
    layers.append(f.grid(HAT, straw, 8, 27))
    out = pixel.stack(layers, LINE)
    for i in range(wisp):
        x, y = 9 + i * 9, 24 - i * 3 % 7
        pixel.grid(out, x, y, ".dd.\nd..d\n..dd", {"d": IMP[3]})
    return out


def imp_poses() -> list[list[np.ndarray]]:
    a = Imp()
    idle = [a, replace(a, y=1, phase=1.6, near=(8, 28), far=(31, 22)), replace(a, y=1.4, phase=3.2, near=(9, 29), far=(31, 24), eyes="blink", hat=(0, 0.6)),
            replace(a, y=0.4, phase=4.8, near=(8, 28), far=(31, 22))]
    attack = [replace(a, x=-5, y=4, lean=-1, phase=1, near=(10, 30), far=(14, 28), ears=-1, eyes="smug", girth=18, lines=((26, 20, 5), (29, 27, 6))),
              replace(a, x=3, y=0, lean=4, phase=2.5, near=(30, 23), far=(36, 18), ears=3, mouth="open", eyes="wide", hat=(-2, -1), girth=13, lines=((2, 15, 8), (0, 21, 9), (4, 27, 7))),
              replace(a, x=4, y=3, lean=4, phase=4, near=(37, 31), far=(37, 24), ears=3, mouth="open", hat=(-1, 0), girth=14, lines=((28, 13, 8), (31, 36, 7), (1, 24, 7))),
              replace(a, x=-1, y=1, phase=5.2, near=(8, 28), far=(33, 21), eyes="smug", coin=(32, 13), lines=((1, 34, 6),))]
    hurt = [replace(a, x=-4, y=1, lean=-3, phase=1, near=(8, 23), far=(30, 21), ears=-2, eyes="hurt", mouth="oh", hat=(3, -5), girth=13, lines=((27, 16, 5), (28, 31, 5))),
            replace(a, x=-2, y=3, lean=-1, phase=2.6, near=(13, 31), far=(29, 29), eyes="hurt", mouth="flat", hat=(1, -2), girth=16)]
    defeat = [imp(replace(a, x=-2, y=4, phase=1.5, near=(9, 27), far=(31, 26), eyes="dizzy", mouth="oh", hat=(1, -6), girth=17, lines=((3, 34, 6), (28, 35, 7)))),
              imp(replace(a, x=-1, y=12, phase=3, near=(12, 37), far=(29, 36), eyes="dizzy", mouth="flat", hat=(0, -5), girth=21, lines=((1, 30, 6), (30, 31, 7), (8, 22, 6)))),
              peeking(3, False), peeking(0, True)]
    return [[imp(p) for p in row] for row in (idle, attack, hurt)] + [defeat]


IMP_SMALL = """
........xxxx............
.......xxwwwv...........
.......RRRRRr...........
...xxxwwwwwwwwwv........
....vvvvvvvvvvv.........
.bb.cddcccccccb..bb.....
.abbcdccccccccbabba.....
...bcckkcckkccbab.......
....ccYXccYXccba........
....cbYXbbYXbbba........
....bbkWWWWWkbaa........
.....bbkkkkkbaa.........
......aaaaaaa...........
"""


def imp_field() -> list[list[np.ndarray]]:
    ink = {"a": IMP[1], "b": IMP[2], "c": IMP[3], "d": IMP[4], "k": IMP[0], "Y": RAMP["amber"][3], "X": RAMP["eye"][0], "W": "#ffffff", "v": STRAW[1], "w": STRAW[2], "x": STRAW[3], "R": RAMP["red"][2],
           "r": RAMP["red"][1]}
    out = []
    for i, dy in enumerate((0, 1, 1, 0)):
        f = Rig(24, 24)
        rows = IMP_SMALL.replace("YX", "kk") if i == 2 else IMP_SMALL
        hands = [f.limb([(7, 14 + dy), (5 - i % 2, 17 + dy)], [2, 2.6], "imp"), f.limb([(14, 14 + dy), (17 + i % 2, 15 + dy)], [2, 2.6], "imp")]
        out.append(pixel.stack([hands[1], whirl(f, 11, 11, 13 + dy, 22, 8.4, i * 1.6), hands[0], f.grid(rows, ink, 1, 1 + dy)], LINE))
    return [out]


# Grey Gull -----------------------------------------------------------------------------------------

@dataclass
class Gull:
    body: Point = (0, 0)
    head: Point = (0, 0)
    beak: float = 0  # how wide it is open
    lid: str = "half"  # half, wide, shut or soft
    wing: str = "folded"  # folded, back, spread or droop
    legs: tuple[float, float] = (0, 0)
    sit: bool = False
    healed: bool = False
    glitch: tuple[tuple[int, int, int], ...] = ()  # rows that the Static has pushed aside: y, height and distance
    rings: tuple[float, ...] = ()  # the cry, as distances from the beak
    flakes: tuple[Point, ...] = ()


PALE = palette.mix(STATIC[3], "#e4ecf0", 0.55)
LINE.setdefault(pixel.rgb(PALE), STATIC[0])
HORN = [STATIC[0], "#7d6a63", "#a08a78", "#bfac96"]  # a beak without its color
for shade in HORN[1:]:
    LINE.setdefault(pixel.rgb(shade), HORN[0])
RAMP["gull_grey"] = [STATIC[0], STATIC[1], STATIC[2], STATIC[3]]
RAMP["gull_pale"] = [STATIC[0], STATIC[2], STATIC[3], PALE]
LIDS = {"half": "kkkk\nggXX\n.gX.", "wide": "kwwk\nkwXk\n.kk.", "shut": "....\nkkkk\n....", "hurt": "k..k\n.kk.\nk..k", "soft": ".XX.\n.XX.\n....", "calm": "....\nk..k\n.kk."}


def push(img: np.ndarray, y: int, height: int, by: int) -> None:
    """The Static moves a few rows sideways and leaves a red mark where they were torn."""
    part = img[y:y + height].copy()
    img[y:y + height] = 0
    if by > 0:
        img[y:y + height, by:] = part[:, :-by]
    else:
        img[y:y + height, :by] = part[:, -by:]
    solid = np.nonzero(img[y, :, 3])[0]
    if len(solid):
        pixel.put(img, int(solid[-1 if by > 0 else 0]), y, EDGE[2])


def gull(p: Gull) -> np.ndarray:
    f = Rig(48, 40)
    coat, belly = ("slate", "white") if p.healed else ("gull_grey", "gull_pale")
    bill = RAMP["amber"] if p.healed else HORN
    bx, by = p.body
    drop = 6 if p.sit else 0
    at = lambda x, y: (x + bx, y + by + drop)
    layers = []
    # Legs, with one foot turned in.
    if not p.sit:
        for (x, lift), far in (((26, p.legs[1]), True), ((19, p.legs[0]), False)):
            foot = (x + 2 - lift * 0.4, 38 - lift)
            shade = bill[1] if far else bill[2]
            img = pixel.new(48, 40)
            for a, b in ((at(x, 29), (x + 0.6, foot[1] - 3)), ((x + 0.6, foot[1] - 3), foot)):
                pixel.paint(img, f.stroke(a, b) | f.stroke((a[0] + 1, a[1]), (b[0] + 1, b[1])), shade)
            pixel.paint(img, f.stroke(foot, (foot[0] + 4, foot[1])), shade)
            layers.append(f.layer(img))
    if p.wing == "spread":
        layers.append(f.cloth([at(24, 20), at(30, 10), at(29, 3), at(35, 7), at(38, 6), at(36, 13), at(30, 22)], coat, lit=0, folds=[(at(30, 9), at(33, 15))]))
    # Tail, body and neck.
    layers.append(f.cloth([at(14, 21), at(3, 23), at(1.4, 26), at(4, 28.4), at(14, 29)], coat, folds=[(at(3, 26), at(12, 26))]))
    trunk = f.limb_mask([at(15, 25), at(22, 24.4), at(28, 21.4)], [9, 15, 13])
    layers.append(f.layer(f.tone(trunk, RAMP[belly], dark=2)))
    hx, hy = 32 + bx + p.head[0], 13 + by + drop + p.head[1]
    layers.append(f.limb([at(27, 21), (hx - 1, hy + 3)], [12, 9], belly, line=False, lit=1))
    head = f.limb_mask([(hx - 1, hy), (hx + 1.4, hy + 0.4)], [11.4, 11])
    layers.append(f.layer(f.tone(head, RAMP[belly])))
    # Beak: a heavy hook and a lower half that drops.
    gape = p.beak
    layers.append(f.layer(_painted(f, pixel.poly(48, 40, [(hx + 4.6, hy + 1.4), (hx + 8.4, hy + 1.8 + gape), (hx + 7, hy + 3.4 + gape), (hx + 4, hy + 4.2)]), bill[1])))
    if gape > 1:
        layers.append(_painted(f, pixel.poly(48, 40, [(hx + 4.6, hy + 1.4), (hx + 8.4, hy + 1.6), (hx + 7, hy + 2 + gape), (hx + 4.6, hy + 3.4)]), RAMP["coral_pink"][1] if p.healed else EDGE[1]))
    upper = pixel.poly(48, 40, [(hx + 4, hy - 1.2), (hx + 8, hy - 0.8 - gape * 0.3), (hx + 10.4, hy + 0.8 - gape * 0.3), (hx + 10.4, hy + 3.4 - gape * 0.3), (hx + 8.4, hy + 1.8 - gape * 0.2), (hx + 4, hy + 2)])
    beak = _painted(f, upper, bill[2])
    pixel.paint(beak, upper & ~pixel.shift(upper, 0, 1), bill[3])
    layers.append(f.layer(beak))
    eye = {"k": RAMP[belly][0], "X": RAMP["eye"][0] if p.healed else EDGE[1], "w": "#ffffff", "g": EDGE[3]}
    layers.append(f.grid(LIDS[p.lid], eye, hx - 1, hy - 3, line=False))
    # The near wing.
    dark = RAMP["slate"][1] if p.healed else STATIC[1]
    if p.wing == "folded" or p.wing == "droop":
        low = 5 if p.wing == "droop" else 0
        points = [at(27, 17 + low * 0.3), at(30, 21 + low * 0.5), at(25, 27 + low), at(14, 29 + low), at(2.4, 28 + low), at(8, 23 + low), at(16, 18 + low * 0.4)]
        folds = [(at(24, 24 + low * 0.8), at(11, 26 + low)), (at(20, 27 + low), at(9, 28 + low))]
    elif p.wing == "back":
        points = [at(28, 18), at(26, 25), at(17, 24), at(9, 16), at(3, 7), at(9, 9), at(17, 13)]
        folds = [(at(24, 21), at(11, 14)), (at(20, 23), at(10, 16))]
    else:
        points = [at(27, 19), at(23, 27), at(15, 24), at(9, 14), at(2, 4), at(8, 5), at(7, 1), at(13, 4), at(14, 0.6), at(19, 6), at(24, 13)]
        folds = [(at(22, 22), at(8, 6)), (at(23, 19), at(14, 5)), (at(18, 24), at(9, 14))]
    wing = f.cloth(points, coat, folds=folds)
    solid = wing[..., 3] == 255
    yy, xx = np.mgrid[0:40, 0:48]
    tips = solid & ((xx < 9 + bx) if p.wing in ("folded", "droop") else (yy < 8 + by + drop))
    pixel.paint(wing, tips & (wing[..., :3] == pixel.rgb(RAMP[coat][2])).all(axis=2), dark)
    layers.append(wing)
    out = pixel.stack(layers, LINE)
    for y, h, d in p.glitch:
        push(out, y, h, d)
    for i, r in enumerate(p.rings):
        for k in range(-30, 31):
            a = k / 30 * 1.1
            x, y = hx + 7 + steady.cos(a) * r, hy + 1.6 + steady.sin(a) * (r + 2) * 1.3
            if (k + i * 5) % 15 > 2 and x < 47.4:
                pixel.put(out, math.floor(x), math.floor(y), STATIC[3] if i % 2 else PALE)
                pixel.put(out, math.floor(x) + 1, math.floor(y), STATIC[1])
    for i, (x, y) in enumerate(p.flakes):
        pixel.rect(out, round(x), round(y), 2 if i % 3 else 3, 1, STATIC[2 if i % 2 else 3])
        if i % 3 == 0:
            pixel.put(out, round(x), round(y) + 1, EDGE[2])
    return out


def _painted(f: Rig, mask: np.ndarray, color: str) -> np.ndarray:
    img = pixel.new(f.w, f.h)
    pixel.paint(img, mask, color)
    return img


def gull_poses() -> list[list[np.ndarray]]:
    a = Gull()
    idle = [a, replace(a, body=(0, 0.6), head=(0, 0.6), glitch=((24, 2, -2),)), replace(a, body=(0, 1), head=(0, 1), lid="shut"), replace(a, body=(0, 0.4), head=(0, 0.6), glitch=((12, 1, 2),))]
    attack = [replace(a, body=(-2, 0), head=(-3, -1), lid="shut", wing="back"), replace(a, body=(-1, -1), head=(-3, -1), beak=5, lid="wide", wing="spread", rings=(5,)),
              replace(a, body=(-1, -1), head=(-3, 0), beak=6, lid="wide", wing="spread", rings=(5, 8.6, 12), glitch=((23, 2, -2),)), replace(a, body=(-1, 0.6), head=(-2, 1), beak=1.6, wing="back", rings=(11,))]
    hurt = [replace(a, body=(-3, -1), head=(-3, -1), beak=3, lid="hurt", wing="spread", legs=(3, 0), glitch=((16, 2, 3), (27, 2, -3)), flakes=((40, 8), (43, 20), (38, 27), (3, 32))),
            replace(a, body=(-2, 1), head=(-1, 2), lid="hurt", wing="back", glitch=((20, 1, 2),), flakes=((41, 26), (2, 30)))]
    defeat = [replace(a, body=(-2, 1), head=(-1, 3), lid="hurt", wing="droop", beak=2, glitch=((14, 2, 2), (24, 3, -2)), flakes=((6, 14), (38, 9), (42, 27), (12, 8), (30, 4))),
              replace(a, body=(-1, 0), head=(0, 3), lid="shut", wing="droop", sit=True, flakes=((5, 20), (12, 14), (24, 9), (39, 13), (43, 25), (3, 32), (33, 35), (14, 36))),
              replace(a, body=(-1, 0), head=(0, 1), lid="calm", sit=True, healed=True, flakes=((4, 37), (12, 38), (38, 38), (43, 36))), replace(a, body=(-1, 0), head=(0, 0), lid="soft", sit=True, healed=True)]
    return [[gull(p) for p in row] for row in (idle, attack, hurt, defeat)]


GULL_SMALL = """
..............ddddc.....
.............ddddddb....
.............ddkkkdb....
.............dddrXdnnn..
.............ddddddmmnn.
.............cddddcbmmn.
............dddddcb.....
.......bccccddddcb......
.....bccccccccdddc......
...aabbccccccccddcb.....
.aaaabbbbccccccdccb.....
aaaaaabbbbbbccccccb.....
..aaaaaabbbbbbcccb......
.....aaaaaaabbccb.......
........bbbbbbbb........
"""
GULL_LEGS = """
.........m...m..........
.........m...m..........
.........mm..mm.........
"""


def gull_field() -> list[list[np.ndarray]]:
    ink = {"a": STATIC[1], "b": STATIC[2], "c": STATIC[3], "d": PALE, "k": STATIC[0], "X": EDGE[1], "r": EDGE[3], "m": "#7d6a63", "n": "#a08a78"}
    out = []
    for i, dy in enumerate((0, 1, 1, 0)):
        f = Rig(24, 24)
        rows = GULL_SMALL.replace("rX", "kk") if i == 2 else GULL_SMALL
        img = pixel.stack([f.grid(GULL_LEGS, ink, 0, 20, line=False), f.grid(rows, ink, 0, 5 + dy)], LINE)
        if i % 2:
            push(img, *((13, 2, 1) if i == 1 else (7, 1, -1)))
        out.append(img)
    return [out]


def main() -> None:
    save("en_wind_imp", imp_poses())
    save("field_en_wind_imp", imp_field())
    save("en_grey_gull", gull_poses())
    save("field_en_grey_gull", gull_field())


if __name__ == "__main__":
    main()
