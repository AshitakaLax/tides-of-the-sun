"""Tessa in battle. She is the smallest and never quite stands on both heels. The ribbon does the hitting."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

import palette
import pixel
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
..T
.Tt
Tts
ts.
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
..T..
.ttt.
TtTtt
.ttt.
.t.t.
"""
KITTEN = """
u...u
uu.uu
uuuuu
XuuXu
uukuu
.RRR.
.uuu.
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
    return F.limb(path, [3.0, 5.0, 5.4, 3.6, 1.0], "hair_caramel")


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
    return [F.limb([hip, knee, ankle], [4.0, 3.4, 2.8], "white"), F.layer(boot), F.grid(WING, INK, fx + 1.4, fy - 6.4), F.dots([(fx + 0.6, fy - 2.2, RAMP["cyan"][3])])]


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
    in_front = p.extra.get("in_front")
    if not in_front:
        layers += stick + far_arm
    # Ruffled shorts, and the pink skirt that is open in front.
    w = s * 0.5
    frill = [(hx - 3, hy - 1), (hx + 4, hy - 1), (hx + 8 + w, hy + 5), (hx + 5 + w, hy + 6.4), (hx + 2 + w, hy + 5.8), (hx - 1 + w, hy + 6.4), (hx - 4 + w, hy + 5.8), (hx - 7 + w, hy + 5)]
    layers.append(F.cloth(frill, "cream", folds=[((hx + 0.5, hy), (hx + 0.5 + w, hy + 7)), ((hx + 4 + w, hy + 4), (hx + 4.4 + w, hy + 7)), ((hx - 3 + w, hy + 4), (hx - 3.4 + w, hy + 7))]))
    left = [(hx - 3.4, hy - 1), (hx - 0.2, hy - 1), (hx - 1.6 + w, hy + 4), (hx - 6.6 + w, hy + 3.6)]
    right = [(hx + 1.6, hy - 1), (hx + 4.4, hy - 1), (hx + 7.8 + w, hy + 3.6), (hx + 2.6 + w, hy + 4)]
    layers += [F.cloth(left, "raspberry"), F.cloth(right, "raspberry", folds=[((hx + 4, hy), (hx + 5.6 + w, hy + 5))])]
    # Blouse, then the cropped vest with its blue lapels.
    layers.append(F.cloth([(cx - 3.4, cy), (cx + 4, cy), (hx + 3.8, hy), (hx - 3, hy)], "cream", folds=[((cx, cy + 3), (hx + 0.5, hy))], line=False))
    vest_l = [(cx - 4.4, cy), (cx - 1, cy), (cx - 0.6, cy + 5.6), (cx - 4, cy + 6)]
    vest_r = [(cx + 1.4, cy), (cx + 5, cy), (cx + 5, cy + 6), (cx + 1.4, cy + 6)]
    layers += [F.cloth(vest_l, "raspberry"), F.cloth(vest_r, "raspberry")]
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


def poses() -> list[list[np.ndarray]]:
    idle = Pose(head=(8, 10), chest=(16, 26), hip=(16, 33), far_foot=(13.5, GROUND), near_foot=(19, GROUND), far_hand=(7.4, 33), near_hand=(25, 31),
                bend=(-0.6, -0.6, 2, 1.4), face="grin", tool=((9.6, 40), (4, 26)))
    trail = [(10, 41), (15, 43), (22, 43), (28, 38), (29, 31), (26, 27)]
    rows = [[draw(replace(idle, head=(8, 10 + h), chest=(16, 26 + c), sway=w, extra={"lift": up, "in_front": True, "behind": [[(x, y + (k % 2) * d) for k, (x, y) in enumerate(trail)]]}))
             for h, c, w, up, d in ((0, 0, 0, 0, 0), (1, 1, 0.5, 1.4, 1), (0, 0, 1, 0, 2), (-1, 0, 0.5, -1, 1))]]
    return rows


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/tessa/battle_tessa_default.png")


if __name__ == "__main__":
    main()
