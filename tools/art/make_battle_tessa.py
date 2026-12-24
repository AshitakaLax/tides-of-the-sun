"""Tessa in battle. She is the smallest and never quite stands on both heels. The ribbon does the hitting."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

import palette
import pixel
import steady
import walker
from fighter import GROUND, H, W, Fighter, Pose
from portrait import Easel
from rig import Point, add, between

RAMP = palette.RAMPS
INK = walker.colors(hair="hair_caramel", main="raspberry", second="cream", third="lapel", wood="white", glow="cyan") | {
    "1": RAMP["bow"][0], "2": RAMP["bow"][1], "3": RAMP["bow"][2], "4": RAMP["bow"][3], "5": RAMP["bow"][4], "Y": "#cf8f2c", "K": "#e8737a",
    "M": "#8f2c40", "T": RAMP["brass"][3], "P": palette.mix(RAMP["skin"][2], RAMP["coral_pink"][2], 0.55)}

HEAD = """
.....eefffe.....
...eeffffeeee...
..efffffefeeed..
..effffeefeeeed.
.eefffeefeeeeed.
.efffeeefeeeeed.
.eefeeefeeefeed.
.effeefeebefeed.
.febbefbbbbefed.
.fbbbbbbbbbbeed.
.bbbbbbbbbbbeed.
.bbbbbbbbbbbed..
.PPbbbbbbPPbed..
..bbbbbbbbbad...
...bbbbbbbad....
.....aaaa.......
"""
# Three rows for the far and the near eye, then the mouth: rows from the thirteenth down, at column 4.
FACES = {
    "grin": ("XX XW YW", "XX XW YW", ("MWWM", ".MM.")),
    "smile": ("XX XW YW", "XX XW YW", (".MM.",)),
    "fierce": ("bX XX YW", "XX XW YW", ("MWWM",)),
    "call": ("XX XW YW", "XX XW YW", ("MWWM", "MKKM")),
    "wink": ("XX XW YW", "bb XX bb", ("MWWM", ".MM.")),
    "half": ("bb XX YW", "bb XX YW", (".MM.",)),
    "hurt": ("Xb bX Xb", "bX Xb bX", (".MM.", ".KK.")),
    "shut": ("bb bb XX", "bb bb XX", (".MM.",)),
    "glad": ("bb XX Xb", "bb XX bX", ("MWWM", "MKKM")),
}
CURL = """
..fe.
.e..e
.e..d
.d...
.d...
"""
BOW = """
34..34
433.33
332132
.3132.
.2TT..
..st..
"""
WING = """
.4T
4Tt
.ts
"""
SATCHEL = """
.rrrq.
rqqqqp
ppTppp
qqtqqp
.pppp.
"""
F = Fighter(INK)
E = Easel(W, H, INK)
STAR = """
o..T..o
nooToon
.TTTTT.
.TXTXT.
..TTT..
.tT.Tt.
"""
KITTEN = """
.u...u.
.uk.ku.
uuuuuuu
uXuuXuu
kuukuku
.uuuuu.
.RRRRR.
.uuRuu.
"""


def head(face: str) -> str:
    far, near, mouth = FACES[face]
    lines = [list(row) for row in HEAD.strip("\n").split("\n")]
    for i, (a, b) in enumerate(zip(far.split(), near.split())):
        lines[9 + i][2:4], lines[9 + i][7:9] = a, b
    for i, row in enumerate(mouth):
        for j, ch in enumerate(row):
            if ch != ".":
                lines[13 + i][4 + j] = ch
    return "\n".join("".join(row) for row in lines)


def pigtail(root: Point, side: int, sway: float, lift: float) -> np.ndarray:
    """A thick bouncing pigtail with a pointed end. `lift` throws it up, `sway` blows it to the right."""
    path = [root, add(root, side * 3.4 + sway * 0.2, -0.6 - lift * 0.4), add(root, side * 5.6 + sway * 0.6, 3.0 - lift),
            add(root, side * 5.2 + sway, 7.6 - lift * 1.8), add(root, side * 7.0 + sway * 1.2, 10.4 - lift * 2.4)]
    mask = F.limb_mask(path, [3.0, 5.0, 5.2, 3.2, 1.0])
    img = F.tone(mask, RAMP["hair_caramel"])
    for shift, tone in ((1.4, 1), (-1.0, 3)):  # a dark and a light lock along its length
        for a, b in zip(path[1:], path[2:4]):
            pixel.paint(img, F.stroke(add(a, shift, 0), add(b, shift, 0)) & mask, RAMP["hair_caramel"][tone])
    return F.layer(img)


def wand(low: Point, top: Point) -> list[np.ndarray]:
    """A striped baton with gold rings and a crystal at each end."""
    dx, dy = top[0] - low[0], top[1] - low[1]
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    mask = F.limb_mask([low, top], [2.0, 2.0])
    img = pixel.new(W, H)
    pixel.paint(img, mask, INK["3"])
    along = np.mgrid[0:H, 0:W]
    far = (along[1] + 0.5 - low[0]) * ux + (along[0] + 0.5 - low[1]) * uy
    pixel.paint(img, mask & (far.astype(int) % 4 < 2), INK["h"])
    pixel.paint(img, mask & ((far < 2.6) | (far > n - 2.6)), INK["t"])
    pixel.paint(img, mask & ((far < 1.2) | (far > n - 1.2)), INK["T"])
    ends = [F.limb([add(p, ux * s * 0.8, uy * s * 0.8), add(p, ux * s * 3.2, uy * s * 3.2)], [2.8, 1.0], "cyan", dark=0) for p, s in ((low, -1), (top, 1))]
    return [*ends, F.layer(img)]


def ribbon(*points: tuple[float, float], share: tuple[float, float] = (0, 1)) -> np.ndarray:
    """Two pixels of ribbon along a curve, pink where it leaves the wand and lilac at its end."""
    img = pixel.new(W, H)
    line = E.curve([(x, y) for x, y in points], closed=False)
    shades = ((RAMP["bow"][3], RAMP["bow"][2]), (RAMP["bow"][3], RAMP["ribbon"][2]), (RAMP["ribbon"][3], RAMP["ribbon"][2]), (RAMP["ribbon"][3], RAMP["ribbon"][1]))
    for low in (True, False):
        for i, (a, b) in enumerate(zip(line, line[1:])):
            t = share[0] + (share[1] - share[0]) * i / len(line)
            light, shade = shades[min(3, int(t * 4))]
            steep = abs(b[1] - a[1]) > abs(b[0] - a[0]) * 1.4
            stroke = F.stroke(a, b)
            if low:
                pixel.paint(img, pixel.shift(stroke, 1, 0) if steep else pixel.shift(stroke, 0, 1), shade)
            else:
                pixel.paint(img, stroke, light)
    return img


def leg(hip: Point, foot: Point, bend: float) -> list[np.ndarray]:
    """White tights and a small ankle boot that points left, with a wing and a jewel at the heel."""
    fx, fy = foot
    ankle = (fx + 0.5, fy - 3.4)
    knee = between(hip, ankle, bend)
    shoe = pixel.poly(W, H, [(fx - 2.8, fy + 1), (fx - 2.4, fy - 0.8), (fx - 0.8, fy - 2.2), (fx + 2.2, fy - 2.2), (fx + 2.4, fy + 1)])
    boot = F.tone(shoe | F.limb_mask([ankle, (fx + 0.5, fy - 1)], [3.4, 3.4]), RAMP["leather"])
    pixel.paint(boot, F.limb_mask([add(ankle, -1.2, 0), add(ankle, 1.4, 0)], [1.3, 1.3]), RAMP["leather"][3])
    return [F.limb([hip, knee, ankle], [4.0, 3.4, 2.8], "white"), F.layer(boot), F.grid(WING, INK, fx + 1.6, fy - 5.4), F.dots([(fx + 0.6, fy - 2.2, RAMP["cyan"][3])])]


def arm(shoulder: Point, hand: Point, bend: float) -> list[np.ndarray]:
    """A puffed sleeve, a bare forearm and a glove without fingers. The last layer is the hand."""
    elbow = between(shoulder, hand, bend)
    puff = (shoulder[0] * 0.6 + elbow[0] * 0.4, shoulder[1] * 0.6 + elbow[1] * 0.4)
    wrist = (elbow[0] * 0.3 + hand[0] * 0.7, elbow[1] * 0.3 + hand[1] * 0.7)
    n = max(((hand[0] - elbow[0]) ** 2 + (hand[1] - elbow[1]) ** 2) ** 0.5, 1)
    tip = add(hand, (hand[0] - elbow[0]) / n * 1.4, (hand[1] - elbow[1]) / n * 1.4)
    fist = F.tone(F.limb_mask([wrist, hand], [3.0, 3.2]), RAMP["leather"])
    pixel.over(fist, F.tone(F.limb_mask([tip, tip], [2.4, 2.4]), RAMP["skin"], dark=0))
    return [F.limb([puff, elbow, wrist], [2.8, 2.8, 2.4], "skin"), F.limb([shoulder, puff], [4.4, 5.0], "cream"), F.layer(fist)]


def draw(p: Pose) -> np.ndarray:
    hx, hy = p.hip
    cx, cy = p.chest
    head_x, head_y = round(p.head[0]), round(p.head[1])
    s, lift = p.sway, p.extra.get("lift", 0)
    layers = [pigtail((head_x + 1.6, head_y + 6), -1, s, lift), pigtail((head_x + 13.6, head_y + 6), 1, s, lift)]
    layers += leg((hx - 1.6, hy + 2), p.far_foot, p.bend[0]) + leg((hx + 2.0, hy + 2), p.near_foot, p.bend[1])
    far_arm = arm((cx - 3.6, cy + 1.6), p.far_hand, p.bend[2])
    near_arm = arm((cx + 4.0, cy + 1.8), p.near_hand, p.bend[3])
    stick = wand(*p.tool)
    in_front, near = p.extra.get("in_front"), p.extra.get("near")
    if not in_front:
        layers += stick
    layers += far_arm
    # Ruffled shorts, and the pink skirt that is open in front.
    w = s * 0.5
    frill = [(hx - 3, hy - 1), (hx + 4, hy - 1), (hx + 7.6 + w, hy + 4.6), (hx + 5 + w, hy + 5.8), (hx + 2 + w, hy + 5.2), (hx - 1 + w, hy + 5.8), (hx - 4 + w, hy + 5.2), (hx - 6.6 + w, hy + 4.6)]
    layers.append(F.cloth(frill, "cream", folds=[((hx + 0.5, hy), (hx + 0.5 + w, hy + 7)), ((hx + 4 + w, hy + 4), (hx + 4.4 + w, hy + 7)), ((hx - 3 + w, hy + 4), (hx - 3.4 + w, hy + 7))]))
    left = [(hx - 3.4, hy - 1), (hx - 0.2, hy - 1), (hx - 1.6 + w, hy + 4), (hx - 6.6 + w, hy + 3.6)]
    right = [(hx + 1.6, hy - 1), (hx + 4.4, hy - 1), (hx + 7.8 + w, hy + 3.6), (hx + 2.6 + w, hy + 4)]
    layers += [F.cloth(left, "raspberry", line=False), F.cloth(right, "raspberry", folds=[((hx + 4, hy), (hx + 5.6 + w, hy + 5))], line=False)]
    # Blouse, then the cropped vest with its blue lapels.
    layers.append(F.cloth([(cx - 3.4, cy), (cx + 4, cy), (hx + 3.8, hy), (hx - 3, hy)], "cream", folds=[((cx, cy + 3), (hx + 0.5, hy))], line=False))
    vest_l = [(cx - 4.4, cy), (cx - 1, cy), (cx - 0.6, cy + 5.6), (cx - 4, cy + 6)]
    vest_r = [(cx + 1.4, cy), (cx + 5, cy), (cx + 5, cy + 6), (cx + 1.4, cy + 6)]
    layers += [F.cloth(vest_l, "raspberry", line=False), F.cloth(vest_r, "raspberry", line=False)]
    layers.append(F.limb([(hx - 3.2, hy), (hx + 4.0, hy + 0.4)], [1.8, 1.8], "leather", line=False, lit=0))
    layers.append(F.dots([(hx - 1, hy, RAMP["brass"][3]), (hx, hy, RAMP["brass"][2])]))
    layers.append(F.grid(SATCHEL, INK, hx + 3.6 + w * 0.5, hy + 0.6))
    layers += near_arm
    lapels = F.dots([(cx - 3, cy, INK["o"]), (cx - 2, cy + 1, INK["o"]), (cx - 2, cy + 2, INK["n"]), (cx + 4, cy, INK["o"]), (cx + 3, cy, INK["o"]), (cx + 2, cy + 1, INK["o"]), (cx + 3, cy + 1, INK["n"]),
                     (cx + 2, cy + 2, INK["n"]), (cx, cy + 1, INK["T"]), (cx, cy + 2, INK["t"]), (cx + 1, cy + 1, INK["t"]), (cx - 1, cy + 1, INK["T"])])
    layers.append(lapels)
    layers.append(F.grid(head(p.face), INK, head_x, head_y))
    layers += [F.grid(BOW, INK, head_x - 2, head_y + 1), F.grid(BOW, INK, head_x + 11, head_y + 1)]
    if in_front:
        layers += stick + far_arm[-1:]
    elif near:
        layers += near_arm[-1:]
    out = pixel.new(W, H)
    for line in p.extra.get("behind", []):
        pixel.over(out, ribbon(*line))
    pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    pixel.over(out, F.grid(CURL, INK, head_x + 5, head_y - 5, line=False))
    for line in p.extra.get("before", []):
        pixel.over(out, ribbon(*line))
    for rows, x, y in p.extra.get("critters", []):
        pixel.over(out, pixel.outline(F.grid(rows, INK | {"u": "#fffaf0", "k": "#e88a94", "R": "#d8413f"}, x, y, line=False), palette.LINE_OF))
    pixel.over(out, F.dots(p.extra.get("sparks", [])))
    return out


def spark(x: float, y: float, large: bool = False) -> list[tuple[float, float, str]]:
    """A glint of her pastel light."""
    arms = [(x + dx, y + dy, RAMP["ribbon"][3]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] if large else []
    return arms + [(x, y, "#ffffff" if large else RAMP["brass"][3])]


def lying(breath: int) -> np.ndarray:
    """Fallen flat on her front, one boot still in the air, the ribbon in a heap over her."""
    layers = [
        F.limb([(22, 42), (27, 43)], [3.6, 3.0], "white"),
        F.limb([(27, 43.4), (28.6, 40)], [3.0, 2.8], "white"),
        F.limb([(28.2, 38.6), (29.4, 36.6)], [3.6, 3.0], "leather"),
        F.grid(WING, INK, 25, 35),
        F.limb([(23, 45), (29, 45.6)], [3.2, 3.0], "white"),
        F.limb([(28.6, 45.4), (30, 45.4)], [3.4, 3.0], "leather"),
        pigtail((10.6, 31 + breath), 1, 0, -0.6 + breath),
        F.cloth([(18, 38), (22, 37 + breath), (26, 41), (26.6, GROUND + 0.6), (17, GROUND + 0.6)], "cream", folds=[((24, 41), (25, 46))]),
        F.cloth([(18, 37.6), (21.6, 36.6 + breath), (24.6, 40.6), (24.4, GROUND), (17, GROUND)], "raspberry", folds=[((21, 39), (22, 46))]),
        F.cloth([(12, 37 + breath), (17, 36 + breath), (20, 39), (19.4, GROUND + 0.6), (12, GROUND + 0.6)], "raspberry", folds=[((15, 42), (18, 44))]),
        F.limb([(19.4, 38), (19, 46)], [1.8, 1.8], "leather", lit=0),
        F.dots([(12, 41, INK["o"]), (13, 42, INK["o"]), (13, 43, INK["n"])]),
        F.grid(head("half" if breath else "shut"), INK, 0, 31 + breath),
        F.grid(BOW, INK, 9, 31 + breath),
        F.limb([(14, 43), (11, 45)], [3.6, 3.0], "cream"),
        F.limb([(9.6, 45.6)], [3.0], "leather"),
    ]
    out = pixel.new(W, H)
    pixel.over(out, pixel.stack(layers, palette.LINE_OF))
    pixel.over(out, F.grid(CURL, INK, 5, 26 + breath, line=False))
    pixel.over(out, ribbon((31, 33), (26, 33 + breath), (23, 38), (26, 41), (20, 43), (15, 40 + breath), (14, 45)))
    return out


def poses() -> list[list[np.ndarray]]:
    held = {"in_front": True}
    idle = Pose(head=(8, 9), chest=(16, 25), hip=(16, 32), far_foot=(13, GROUND), near_foot=(19.6, GROUND), far_hand=(7.4, 32), near_hand=(25, 30),
                bend=(-0.6, -0.6, 2, 1.4), face="grin", tool=((9.6, 39), (4, 25)))
    trail = [(10, 40), (15, 43), (22, 43), (28, 38), (29, 31), (26, 26)]
    rows = [[draw(replace(idle, head=(8, 9 + h), chest=(16, 25 + c), sway=w, extra=held | {"lift": up, "behind": [[(x, y + (k % 2) * d) for k, (x, y) in enumerate(trail)]]}))
             for h, c, w, up, d in ((0, 0, 0, 0, 0), (1, 1, 0.5, 1.4, 1), (0, 0, 1, 0, 2), (-1, 0, 0.5, -1, 1))]]
    # Ready: a runner before the start, the wand drawn back, everything about to go.
    ready = Pose(head=(5, 13), chest=(14, 28), hip=(18.5, 34), far_foot=(8, GROUND), near_foot=(25, GROUND - 0.4), face="fierce", sway=3, bend=(-2.4, 1.4, 1.6, 1.8),
                 far_hand=(5.6, 36), near_hand=(25, 27), tool=((23, 31), (28.6, 18)))
    whip = [(30, 15), (25, 6), (13, 4), (5, 9)]
    rows.append([draw(replace(ready, head=(5, 13 + d), chest=(14, 28 + d), sway=3 + w, near_hand=(25, 27 + d), tool=((23, 31 + d), (28.6, 18 + d)),
                              extra={"near": True, "lift": 2 + w, "before": [[(x, y + d * (k % 2)) for k, (x, y) in enumerate(whip)]]}))
                 for d, w in ((0, 0), (1, 1), (1, 2), (0, 1))])
    # Attack: coil, spring onto one foot, flick, land laughing.
    rows.append([
        draw(replace(ready, head=(9, 12), chest=(17.5, 27), hip=(17, 34), far_foot=(12, GROUND), near_foot=(22, GROUND), sway=-2, face="grin", near_hand=(26, 22), tool=((24.6, 27), (28.6, 13)),
                     extra={"near": True, "lift": 0, "behind": [[(29, 11), (23, 4), (9, 5), (2, 16), (4, 27)]]})),
        draw(replace(ready, head=(5, 8), chest=(13.6, 23.4), hip=(17, 30), far_foot=(12, GROUND), near_foot=(28, 36), bend=(-0.4, -2, 1.4, 1), sway=4, face="call", far_hand=(23, 26), near_hand=(6, 24),
                     tool=((9, 26), (1.4, 14)), extra={"near": True, "lift": 5, "before": [[(2, 11), (8, 3), (20, 2), (29, 7), (30, 20)]]})),
        draw(replace(ready, head=(6, 14), chest=(14, 29), hip=(18, 35), far_foot=(7, GROUND), near_foot=(26, GROUND), bend=(-2.4, 0.4, 1.4, -1), sway=5, face="call", far_hand=(24, 24), near_hand=(5, 34),
                     tool=((8, 33), (1.6, 40)), extra={"near": True, "lift": 4, "before": [[(2, 42), (6, 45), (11, 42), (9, 38), (4, 40), (3, 45), (14, 46), (30, 44)], [(1, 33), (2, 24), (8, 14), (18, 9)]],
                                                       "sparks": spark(1, 36, True) + spark(14, 42)})),
        draw(replace(idle, head=(7, 11), chest=(15, 27), hip=(16, 34), face="grin", sway=1, extra=held | {"lift": 3, "behind": [trail]}, tool=((9.6, 41), (4, 27)), far_hand=(7.4, 34))),
    ])
    # Cast: the ribbon goes up like a lasso, and what she called climbs out of it.
    call = replace(idle, face="call", far_hand=(5.4, 22), near_hand=(25.4, 24), tool=((6.4, 27), (3.4, 12)), bend=(-0.6, -0.6, -1.4, 1.4))
    rows.append([
        draw(replace(idle, face="shut", head=(8, 11), chest=(16, 27), hip=(16, 34), far_hand=(11.4, 35), near_hand=(18, 34), bend=(-0.6, -0.6, 2, 2.6), tool=((12.6, 43), (12, 32)),
                     extra=held | {"lift": -1, "before": [[(3, 44), (14, 46), (28, 43), (30, 38)]], "behind": [[(3, 44), (6, 38), (20, 36), (30, 38)]]})),
        draw(replace(call, extra=held | {"lift": 1, "before": [[(3, 12), (1, 5), (8, 1), (13, 3)], [(1, 36), (10, 41), (24, 39), (31, 33)]], "behind": [[(1, 36), (6, 31), (24, 28), (31, 33)]]})),
        draw(replace(call, head=(8, 8), chest=(16, 24), hip=(16, 31), extra=held | {"lift": 3, "before": [[(3, 11), (4, 4), (12, 1), (23, 2), (30, 9), (30, 20)], [(1, 38), (12, 43), (25, 40), (30, 31)]],
                     "behind": [[(30, 20), (28, 26), (30, 31)], [(1, 38), (4, 33), (12, 31)]], "sparks": spark(27, 23, True) + spark(1, 24)})),
        draw(replace(call, head=(8, 8), chest=(16, 24), hip=(16, 31), face="wink", extra=held | {"lift": 2, "before": [[(3, 11), (4, 4), (12, 1), (22, 2), (27, 5)], [(1, 40), (12, 44), (25, 41), (30, 32)]],
                     "behind": [[(27, 5), (30, 8), (30, 14)], [(1, 40), (4, 35), (12, 33)]], "critters": [(KITTEN, 23, 17)], "sparks": spark(1, 32, True)})),
    ])
    # Hurt: thrown back on one heel, arms and pigtails flying forward.
    rows.append([
        draw(replace(idle, head=(12, 10), chest=(19.4, 26), hip=(17, 33), far_foot=(6, 41), near_foot=(20, GROUND), bend=(0.6, -0.4, -1, -1), sway=-4, face="hurt", far_hand=(10, 26), near_hand=(28, 34),
                     tool=((12, 31), (3, 23)), extra=held | {"lift": 6, "before": [[(3, 20), (6, 13), (4, 6), (9, 2)]]})),
        draw(replace(idle, head=(11, 12), chest=(18.4, 28), hip=(17, 34), far_foot=(9, 44), near_foot=(20, GROUND), bend=(0.4, -0.6, -1, -1), sway=-2, face="hurt", far_hand=(10, 30), near_hand=(27, 36),
                     tool=((12, 36), (3, 28)), extra=held | {"lift": 3, "before": [[(3, 26), (5, 18), (3, 11), (6, 6)]]})),
    ])
    # Defend: tucked in behind a wheel of spinning ribbon.
    guard = Pose(head=(13, 15), chest=(20.4, 30), hip=(22, 36), far_foot=(17, GROUND), near_foot=(26, GROUND), face="fierce", sway=1, bend=(-2.4, -1.6, 1.6, 2.4),
                 far_hand=(12, 32), near_hand=(15, 34), tool=((14.6, 33), (8, 32)))
    rows.append([draw(replace(guard, head=(12, 15 + low), chest=(19.6, 30 + low), sway=low - 1, extra=held | {"lift": low * 1.4, "before": wheel(6.6, 32, low * 1.2)})) for low in (0, 1)])
    # Low health: bent double, hands on her knees, the pigtails hanging.
    tired = Pose(head=(6, 17), chest=(16, 31), hip=(21, 34), far_foot=(15, GROUND), near_foot=(23, GROUND), face="half", sway=0, bend=(-1.6, -1.6, 1, 1.4),
                 far_hand=(8.6, 37), near_hand=(20.4, 40), tool=((7, 45), (9.4, 34.4)))
    rows.append([draw(replace(tired, head=(6, 17 + h), chest=(16, 31 + c), extra=held | {"lift": -1.4, "before": [[(5, 46), (2, 44), (4, 41), (1, 38)]], "behind": [[(24, 44), (28, 43), (30, 46)]], "sparks": drop}))
                 for h, c, drop in ((0, 0, []), (1, 0, [(4, 24, RAMP["shallow"][3])]), (1, 1, [(3, 27, RAMP["shallow"][3])]), (0, 1, [(3, 31, RAMP["shallow"][3])]))])
    rows.append([lying(0), lying(1)])
    # Victory: the pose of the portrait, on one foot.
    cheer = replace(idle, head=(9, 9), far_foot=(16, GROUND), near_foot=(26, 39), bend=(-0.2, -2.6, -1.2, 1), far_hand=(5.6, 21), near_hand=(27, 28), tool=((7, 26), (3, 11)), sway=1)
    arc = [(3, 9), (9, 2), (20, 1), (28, 5), (30, 15)]
    rows.append([
        draw(replace(idle, head=(8, 12), chest=(16, 28), hip=(16, 35), far_foot=(11, GROUND), near_foot=(21.6, GROUND), bend=(-2, -2, 2, 2), face="glad", far_hand=(7.4, 35), tool=((9.6, 42), (4, 28)), near_hand=(25, 34),
                     extra=held | {"lift": -1, "behind": [trail]})),
        draw(replace(cheer, face="glad", extra=held | {"lift": 5, "before": [arc], "behind": [[(6, 40), (14, 43), (25, 44), (31, 36)]]})),
        draw(replace(cheer, extra=held | {"lift": 2, "before": [arc], "behind": [[(6, 41), (14, 44), (25, 43), (31, 35)]], "critters": [(STAR, 1, 32)], "sparks": spark(29, 21, True)})),
        draw(replace(cheer, face="wink", extra=held | {"lift": 1, "before": [arc], "behind": [[(6, 42), (14, 43), (25, 44), (31, 36)]], "critters": [(STAR, 1, 31)], "sparks": spark(29, 24) + spark(3, 41, True)})),
    ])
    return rows


def wheel(x: float, y: float, turn: float) -> list[list[Point]]:
    """The ribbon as a shield: a spiral that is higher than it is wide."""
    a = turn + np.linspace(0, 4.4 * np.pi, 26)
    r = np.linspace(0.2, 1, 26)
    return [[(x + steady.cos(t) * k * 6.2, y + steady.sin(t) * k * 13) for t, k in zip(a, r)]]


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/tessa/battle_tessa_default.png")


if __name__ == "__main__":
    main()
