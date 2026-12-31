"""Levi in battle: 40x52, facing left. His anchor-hammer is heavy, so it is lifted, dropped and leaned on, never waved.

He faces left, so his left arm is the near one: the layered shoulder guard and the gauntlet with three cyan lights.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

import make_levi
import palette
import pixel
import steady
from rig import Point, Rig, add, between

W, H = 40, 52
GROUND = 50
RAMP = palette.RAMPS
CYAN, BRASS, BRONZE, SKIN = RAMP["cyan"], RAMP["brass"], RAMP["dark_brass"], RAMP["skin_sun"]
INK = make_levi.INK | {"X": "#33201f", "O": "#8a5526", "M": "#7c3430", "%": "#b8544c", "P": palette.mix(SKIN[2], RAMP["coral_pink"][2], 0.6), "#": BRONZE[0]}
F = Rig(W, H)
Spots = list[tuple[float, float, str]]

# The eyes are at columns 2 and 7 of rows 9 to 11, as on every head in battle. Below them there is a beard.
HEAD = """
.....f...ff.e...
..f.fff.fffeee..
...fffdffffeedee
.ffffdfffdeeeeed
..ffdfffdeefdeee
.efffbddfeefeded
.effbbbbdfeeedee
..fbbbbbbdfeeede
..ebbbbbbbeededd
.dbbbbbbbbeeded.
.1bbbbbbbbbaeedd
.1bbbbbbb2aaeed.
.12bbbbb32aa2d..
.12333333222d...
..2222222221....
..122222221.....
....11111.......
"""
# Brows, then three rows for the far and the near eye, then the mouth from row 13 at column 3.
FACES = {
    "grin": ("dd .dd", "XX XW OW", "XX XW OW", ("WWWWM", ".WWM")),
    "fierce": ("Db .DD", "DD XX OW", "DD XX OW", (".MMMM", "M")),
    "call": ("DD .DD", "XD XW OW", "DX XW OW", ("MWWWM", "M%%%M", ".M%M")),
    "half": ("bD Db.", "Dd XX OW", "dD XX OW", (".MMM", ".MWM")),
    "hurt": ("bD Db.", "Xb bX Xb", "bX Xb bX", (".MMM", ".M%M", "..M")),
    "shut": ("dd .dd", "bb bb XX", "bb bb XX", (".MMM",)),
    "glad": ("dd .dd", "bb XX Xb", "bb XX bX", ("MWWWM", "MWWWM", ".MMM")),
    "wink": ("dd dd.", "XX XW OW", "bb XX bX", ("WWWWM", ".WWM")),
    "shy": ("bd db.", "bb XW OW", "bb XX XX", (".MM", "..WM")),
}


@dataclass
class Pose:
    """Joints in frame pixels. `head` is where the top left of the head grid goes, `far` is his right side."""

    head: Point
    chest: Point
    hip: Point
    far_hand: Point
    near_hand: Point
    hammer: tuple[Point, Point]  # the end of the haft and the middle of the iron head
    far_foot: Point = (14, GROUND)
    near_foot: Point = (25, GROUND)
    face: str = "grin"
    bend: tuple = (-1, -1, 2, 2)  # far knee, near knee, far elbow, near elbow: how far to the side, or the very spot
    sway: float = 0
    hem: float = 13  # how far the coat hangs below the hip
    order: str = "back"  # the hammer: behind him, "mid" in front of his body but behind his arms, or "front"
    over: tuple[str, ...] = ()  # arms that are drawn before the face
    sparks: list = field(default_factory=list)
    under: list = field(default_factory=list)  # light behind him


def head(face: str) -> str:
    brows, far, near, mouth = FACES[face]
    lines = [list(row) for row in HEAD.strip("\n").split("\n")]
    for row, col, marks in [(8, 2, brows.split()[0]), (8, 7, brows.split()[1])] + [(9 + i, 2, a) for i, a in enumerate(far.split())] + [
            (9 + i, 7, b) for i, b in enumerate(near.split())] + [(13 + i, 3, m) for i, m in enumerate(mouth)]:
        for k, ch in enumerate(marks):
            if ch != ".":
                lines[row][col + k] = ch
    return "\n".join("".join(row) for row in lines)


def hammer(a: Point, b: Point, light: int = 0) -> list[np.ndarray]:
    """From the end of the haft at `a` to the middle of the iron at `b`: a block with a curved claw at each corner,
    two turns of rope and the power cell between them. `light` is how brightly the cell burns."""
    n = float(steady.hypot(b[0] - a[0], b[1] - a[1]))
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n

    def at(u: float, v: float) -> Point:
        return b[0] + ux * u - uy * v, b[1] + uy * u + ux * v

    iron = np.zeros((H, W), bool)
    for v in (-1, 1):
        iron |= pixel.poly(W, H, [at(-4.4, v * -0.2), at(4.4, v * -0.2), at(4.4, v * 3.6), at(5, v * 8.6), at(-5, v * 8.6), at(-4.4, v * 3.6)])
        for u in (-1, 1):  # the flukes bend back toward the middle
            iron |= pixel.poly(W, H, [at(u * 2, v * 8.6), at(u * 5.4, v * 8.4), at(u * 7.8, v * 6.4), at(u * 8.2, v * 3.2), at(u * 6, v * 5), at(u * 3, v * 5)])
    block = F.tone(iron, RAMP["anchor_iron"])
    pixel.paint(block, F.stroke(at(-3, -8), at(-3, 8)) & iron, RAMP["anchor_iron"][3])
    weave = np.add.outer(np.arange(H), np.arange(W)) % 3 == 0
    for v in (-4.6, 4.6):
        rope = F.limb_mask([at(-5, v), at(5, v)], [1.7, 1.7]) & iron
        pixel.paint(block, rope, RAMP["canvas"][2])
        pixel.paint(block, rope & weave, RAMP["canvas"][1])
    cell = F.tone(F.limb_mask([b], [5.4]), BRASS)
    pixel.paint(cell, F.limb_mask([b], [3.4]), CYAN[2])
    pixel.paint(cell, F.limb_mask([add(b, -0.3, -0.3)], [2 + light]), CYAN[3])
    pixel.paint(cell, F.limb_mask([add(b, -0.5, -0.5)], [1.2 + light * 0.6]), CYAN[4])
    wrap = pixel.new(W, H)
    pixel.paint(wrap, F.limb_mask([(a[0] + ux * 1.6, a[1] + uy * 1.6), (a[0] + ux * n * 0.5, a[1] + uy * n * 0.5)], [2.8, 2.8]) & weave, RAMP["leather"][1])
    return [F.limb([a, at(-2, 0)], [2.8, 2.8], "wood"), wrap, F.limb([(a[0] - ux, a[1] - uy)], [2.4], "iron"), F.limb([at(-7.4, 0), at(-5.4, 0)], [3.2, 3.2], "brass"), F.layer(block), F.layer(cell)]


def leg(hip: Point, foot: Point, bend: float) -> list[np.ndarray]:
    """Dark blue trousers, leather to above the knee with a bronze plate on it, and a heavy boot with a buckle."""
    fx, fy = foot
    ankle = (fx + 0.8, fy - 2.6)
    knee = between(hip, ankle, bend)
    top = (hip[0] * 0.5 + knee[0] * 0.5, hip[1] * 0.5 + knee[1] * 0.5)
    shoe = pixel.poly(W, H, [(fx - 4.2, fy + 1), (fx - 3.8, fy - 1.2), (fx - 1.4, fy - 3), (fx + 3.2, fy - 3), (fx + 3.6, fy + 1)])
    boot = F.tone(shoe | F.limb_mask([ankle, (fx + 0.8, fy - 1)], [5.4, 5.2]), RAMP["sea_boot"])
    pixel.paint(boot, F.limb_mask([add(ankle, -2.4, -0.6), add(ankle, 2.4, -0.6)], [1.4, 1.4]), RAMP["leather"][2])
    buckle = [(ankle[0] - 1.6, ankle[1] - 0.6, BRASS[3]), (ankle[0] - 0.6, ankle[1] - 0.6, BRASS[2])]
    plate = F.tone(F.limb_mask([add(knee, -0.9, -0.4), add(knee, -0.7, 1)], [4.2, 3.2]), BRONZE)
    return [F.limb([hip, top], [6.4, 6], "prince_slops"), F.limb([top, knee, ankle], [6, 5.8, 4.8], "sea_boot"), F.layer(boot), F.dots(buckle), F.layer(plate)]


def fist(hand: Point, glove: str) -> np.ndarray:
    """Four fingers around something, in a glove that leaves their tips free."""
    img = F.tone(F.limb_mask([hand], [4.8]), RAMP[glove])
    x, y = round(hand[0] - 0.5), round(hand[1] - 0.5)
    for dx, dy, tone in ((-2, -1, 3), (-2, 0, 2), (-2, 1, 2), (-1, 1, 1), (-1, -1, 3), (-1, 0, 2)):
        if 0 <= x + dx < W and 0 <= y + dy < H and img[y + dy, x + dx, 3]:
            pixel.put(img, x + dx, y + dy, SKIN[tone])
    return F.layer(img)


def elbow_of(shoulder: Point, hand: Point, bend: float | Point) -> Point:
    return bend if isinstance(bend, tuple) else between(shoulder, hand, bend)


def bare_arm(shoulder: Point, hand: Point, bend: float | Point) -> list[np.ndarray]:
    """His right arm: a short white sleeve with a strap, and a bracer of plain leather and iron. The hand comes last."""
    elbow = elbow_of(shoulder, hand, bend)
    cuff = (shoulder[0] * 0.48 + elbow[0] * 0.52, shoulder[1] * 0.48 + elbow[1] * 0.52)
    wrist = (elbow[0] * 0.2 + hand[0] * 0.8, elbow[1] * 0.2 + hand[1] * 0.8)
    start = (elbow[0] * 0.62 + hand[0] * 0.38, elbow[1] * 0.62 + hand[1] * 0.38)
    return [F.limb([cuff, elbow, start], [5.8, 5, 4.6], "skin_sun"), F.limb([start, wrist], [5, 4.4], "sea_boot"), F.limb([cuff], [5.6], "leather", dark=0),
            F.limb([shoulder, (shoulder[0] * 0.5 + cuff[0] * 0.5, shoulder[1] * 0.5 + cuff[1] * 0.5)], [6, 5.8], "cream"), fist(hand, "leather")]


def bronze_arm(shoulder: Point, hand: Point, bend: float | Point, light: int = 0) -> list[np.ndarray]:
    """His left arm: bare to the elbow, then the gauntlet with its three lights. The hand comes last."""
    elbow = elbow_of(shoulder, hand, bend)

    def way(t: float) -> Point:
        return elbow[0] + (hand[0] - elbow[0]) * t, elbow[1] + (hand[1] - elbow[1]) * t

    plate = F.limb([way(-0.02), way(0.72)], [6.4, 5], "dark_brass")
    rim = pixel.new(W, H)
    pixel.paint(rim, F.limb_mask([way(0.02)], [6.4]) & (plate[..., 3] == 255) & ~F.limb_mask([way(0.24), way(0.8)], [6.8, 6.8]), BRONZE[3])
    lamps = []
    for t in (0.18, 0.62):
        x, y = way(t)
        lamps += [(x - 0.5 + dx, y - 0.5 + dy, CYAN[4] if (dx, dy) == (0, 0) else CYAN[2 if light or dx + dy < 2 else 1]) for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))]
    knuckle = F.tone(F.limb_mask([hand], [5]), BRONZE)
    x, y = round(hand[0] - 0.5), round(hand[1] - 0.5)
    for dx, dy, color in ((-2, -1, SKIN[3]), (-2, 0, SKIN[2]), (-2, 1, SKIN[1]), (0, -1, CYAN[3 + (light > 0)]), (0, 0, CYAN[2])):
        if 0 <= x + dx < W and 0 <= y + dy < H and knuckle[y + dy, x + dx, 3]:
            pixel.put(knuckle, x + dx, y + dy, color)
    return [F.limb([shoulder, elbow], [6, 5.6], "skin_sun"), plate, rim, F.dots(lamps), F.layer(knuckle)]


GUARD = """
...uutt..
.uKKIIIs.
uKKIIIIHs
KKIIIIIHH
uuuttttss
#KKIIIHH#
.uutttss.
..KIIHH..
"""
MEDAL = """
.tt.
tZts
ttss
.ss.
"""


def tails(p: Pose) -> list[np.ndarray]:
    """The skirts of the long coat, split behind, with a golden border."""
    (hx, hy), s, low = p.hip, p.sway, p.hip[1] + p.hem
    out = []
    for x0, x1, x2, dy, k in ((-6.4, -11.4, -1.6, -1.4, 0.6), (-1, 4, 16.4, 0, 1)):
        points = [(hx + x0, hy - 2), (hx + 7, hy - 2), (hx + x2 + s * k, low + dy), (hx + x1 + s * k, low + dy + 1.4), (hx + (x0 + x1) / 2, hy + 6)]
        img = F.cloth(points, "royal_blue", folds=[((hx + x0 + 4, hy + 2), (hx + (x1 + x2) / 2 + s * k, low + dy))], lights=[((hx + x0 + 2, hy + 1), (hx + x1 + 2 + s * k, low))], dark=2)
        mask = img[..., 3] == 255
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -1) & (np.arange(H)[:, None] > low - 5), BRASS[2])
        out.append(img)
    return out


def trunk(p: Pose) -> list[np.ndarray]:
    """White shirt open at the neck, blue coat with golden scrolls, baldric, teal sash and belt. The two loose ends of
    the sash are the last layers."""
    (cx, cy), (hx, hy) = p.chest, p.hip
    layers = [F.cloth([(cx - 6, cy - 0.6), (cx + 6, cy - 0.6), (hx + 5, hy - 1), (hx - 5, hy - 1)], "cream", line=False),
              F.cloth([(cx - 4.6, cy - 1.4), (cx + 2.4, cy - 1.4), (cx - 1.4, cy + 5.4)], "skin_sun", line=False, lit=0)]
    far = [(cx - 7.6, cy + 1.6), (cx - 5.4, cy - 1.4), (cx - 4, cy + 4), (hx - 3.4, hy - 1), (hx - 6, hy - 1)]
    near = [(cx + 2.6, cy - 1.8), (cx + 8, cy + 0.6), (cx + 8, cy + 6), (hx + 6.8, hy - 1), (hx + 2.6, hy - 1), (cx + 2.4, cy + 6)]
    layers += [F.cloth(far, "royal_blue", dark=0), F.cloth(near, "royal_blue", dark=2)]
    gold: Spots = []
    for x0, y0, x1, y1 in ((cx - 4.6, cy + 1, hx - 4, hy - 2), (cx + 3, cy + 1.4, hx + 3, hy - 2)):
        for k in range(12):
            t = k / 11
            gold.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, BRASS[3 if k % 3 else 2]))
    for t in (0.3, 0.55, 0.8):  # curls of thread on the wide side
        x, y = cx + 5.4 + (hx - cx) * t, cy + (hy - cy) * t
        gold += [(x, y, BRASS[2]), (x + 1, y - 1, BRASS[2]), (x + 1, y + 1, BRASS[2])]
    layers.append(F.dots(gold))
    layers.append(F.limb([(cx + 5, cy + 1.4), (cx - 1, cy + 6.4), (hx - 5, hy - 2.4)], [2.4, 2.4, 2.4], "leather", dark=0))
    layers.append(F.limb([(hx - 5.6, hy - 0.4), (hx + 6.4, hy - 0.4)], [2.8, 2.8], "teal", lit=0))
    layers.append(F.dots([(hx - 4 + k * 3, hy - 1, RAMP["teal"][3]) for k in range(3)] + [(hx - 3 + k * 3, hy - 1, RAMP["teal"][3]) for k in range(3)]))
    layers.append(F.limb([(hx - 5.4, hy + 1.6), (hx + 6.4, hy + 1.8)], [2.2, 2.2], "leather", line=False, lit=0))
    layers.append(F.dots([(hx - 1.6, hy + 1, BRASS[3]), (hx - 0.6, hy + 1, BRASS[3]), (hx - 1.6, hy + 2, BRASS[2]), (hx - 0.6, hy + 2, BRASS[2])]))
    layers.append(F.grid(MEDAL, INK, cx + 2, cy + 1.4))
    s = p.sway
    for dx, long, k in ((-3.8, 9, 1.0), (-2, 6, 0.6)):
        x = hx + dx
        layers.append(F.limb([(x, hy), (x - 1.4 + s * 0.4 * k, hy + long * 0.5), (x - 2.4 + s * k, hy + long)], [1.6, 2.2, 1.4], "teal", dark=1 if k == 1 else 2))
    return layers


def collar(p: Pose) -> list[np.ndarray]:
    cx, cy = p.chest
    return [F.cloth([(cx + 1.6, cy + 2.4), (cx + 2, cy - 2), (cx + 4.4, cy - 2.4), (cx + 5, cy + 0.2)], "royal_blue"), F.cloth([(cx - 6.6, cy + 1), (cx - 5.4, cy - 2.4), (cx - 3.6, cy - 1.8), (cx - 3.6, cy + 2.6)], "cream")]


def draw(p: Pose, light: int = 0) -> np.ndarray:
    (hx, hy), (cx, cy) = p.hip, p.chest
    iron = hammer(*p.hammer, light)
    layers = (iron if p.order == "back" else []) + tails(p)
    layers += leg((hx - 2.8, hy + 2), p.far_foot, p.bend[0]) + leg((hx + 3.2, hy + 2), p.near_foot, p.bend[1])
    far = bare_arm((cx - 6.4, cy + 2.8), p.far_hand, p.bend[2])
    near = bronze_arm((cx + 7.6, cy + 3.4), p.near_hand, p.bend[3], light) + [F.grid(GUARD, INK, cx + 4, cy - 1.6)]
    behind_face = ([] if "far" in p.over else far) + ([] if "near" in p.over else near)
    face = collar(p) + [F.grid(head(p.face), INK, *p.head)]
    if p.order == "back":
        layers += ([] if "far" in p.over else far) + trunk(p) + ([] if "near" in p.over else near) + face
    elif p.order == "mid":
        layers += trunk(p) + iron + behind_face + face
    else:
        layers += trunk(p) + behind_face + face + iron
    layers += (far if "far" in p.over else []) + (near if "near" in p.over else [])
    out = pixel.stack(layers, palette.LINE_OF)
    pixel.over(out, F.dots(p.sparks))
    if p.under:
        back = F.dots(p.under)
        pixel.over(back, out)
        return back
    return out


def moved(p: Pose, dx: float = 0, dy: float = 0, tool: bool = True, **changes) -> Pose:
    """The body and the hands shifted over feet that stay, and the hammer with them unless it rests on the ground."""
    bend = tuple(add(b, dx, dy) if isinstance(b, tuple) else b for b in p.bend)
    new = replace(p, head=add(p.head, dx, dy), chest=add(p.chest, dx, dy), hip=add(p.hip, dx * 0.6, dy * 0.6), far_hand=add(p.far_hand, dx, dy), near_hand=add(p.near_hand, dx, dy), bend=bend)
    if tool:
        new = replace(new, hammer=(add(p.hammer[0], dx, dy), add(p.hammer[1], dx, dy)))
    return replace(new, **changes)


def swing(cx: float, cy: float, r: float, start: float, stop: float, wide: float = 4) -> Spots:
    """The broad trail of something heavy, in degrees from straight up, counting toward the left."""
    out = []
    for i in range(110):
        t = i / 109
        a = math.radians(start + (stop - start) * t)
        for d in range(int(1 + t * wide)):
            out.append((cx - steady.sin(a) * (r - d), cy - steady.cos(a) * (r - d), "#ffffff" if d == 0 else CYAN[3] if d < 3 else CYAN[2]))
    return out


def burst(x: float, y: float, size: float) -> Spots:
    """Cyan sparks that jump from the ground."""
    out = []
    for k, a in enumerate((-82, -58, -34, -12, 14, 38, 62, 84)):
        for d in range(3, int(size) + (k % 3)):
            px, py = x + steady.sin(math.radians(a)) * d, y - steady.cos(math.radians(a)) * d * 0.8
            out.append((px, py, CYAN[4] if d < size * 0.5 else CYAN[3] if k % 2 else CYAN[2]))
    return out


def halo(x: float, y: float, r: float, turn: float = 0, count: int = 8, long: int = 3) -> Spots:
    """Rays around the raised gauntlet."""
    out = []
    for k in range(count):
        a = math.radians(360 / count * k + turn)
        for d in range(long + (k % 2)):
            out.append((x + steady.sin(a) * (r + d), y - steady.cos(a) * (r + d), CYAN[4] if d == 0 else CYAN[3] if d == 1 else CYAN[2]))
    return out


def spray(height: float, turn: float) -> Spots:
    """Drops of sea spray that rise on both sides of him."""
    out = []
    for k in range(12):
        x = (3 + k * 1.3 + turn * 2) % 11 if k % 2 else 28 + (k * 1.7 + turn * 3) % 11
        y = 49 - (k * 5.3 + turn * 7) % height
        out += [(x, y, CYAN[4]), (x, y + 1, CYAN[3])] + ([(x, y + 2, CYAN[2])] if k % 3 == 0 else [])
    return out


def sitting(breath: int) -> np.ndarray:
    """Fallen: he slid down the haft of his own hammer and scratches his neck. Nobody saw that, he hopes."""
    b = breath * 0.8
    p = Pose(head=(12, 15 + breath), chest=(21.6, 34 + b), hip=(22.6, 43.4), far_hand=(14, 45), near_hand=(30.6, 25 + b), hammer=((32, 17), (31, 42.6)), bend=(0, 0, -2, (35.4, 34 + b)), face="shy")
    (cx, cy), (hx, hy) = p.chest, p.hip
    legs = []
    for x, y in ((9, 45.4), (4.4, 47.8)):  # his toes point at the sky
        foot = F.tone(pixel.poly(W, H, [(x - 2.6, y - 3.4), (x - 1.4, y - 5), (x + 0.6, y - 4.4), (x + 1.4, y - 1.6), (x + 3, y - 1), (x + 3, y + 3), (x - 2, y + 3)]), RAMP["sea_boot"])
        legs.append([F.limb([(hx - 2, hy + 2), (x + 9, y + 0.4)], [6.2, 5.8], "prince_slops"), F.limb([(x + 6, y + 0.8), (x + 1, y + 0.6)], [5, 4.6], "sea_boot"), F.layer(foot),
                     F.dots([(x + 3, y - 1, BRASS[3]), (x + 3, y, BRASS[2])]), F.layer(F.tone(F.limb_mask([(x + 7.4, y - 1.2), (x + 8.6, y - 0.8)], [3.6, 3.6]), BRONZE))])
    coat = F.cloth([(hx - 4, hy - 1), (hx + 7, hy - 2), (hx + 10, GROUND - 2), (hx + 12, GROUND + 0.6), (hx - 8, GROUND + 0.6)], "royal_blue", folds=[((hx + 2, hy + 2), (hx + 3, GROUND)), ((hx + 6, hy), (hx + 8, GROUND))], dark=2)
    pixel.paint(coat, (coat[..., 3] == 255) & ~pixel.shift(coat[..., 3] == 255, 0, -1), BRASS[2])
    x, y = round(p.head[0]), round(p.head[1])
    face = [F.grid(head(p.face), INK, *p.head), F.dots([(x + dx, y + 12, INK["P"]) for dx in (2, 3, 6, 7)])]
    layers = hammer(*p.hammer) + [coat] + legs[0] + trunk(p)[:-2] + legs[1] + bare_arm((cx - 6, cy + 2.6), p.far_hand, p.bend[2]) + collar(p) + face
    out = pixel.stack(layers + bronze_arm((cx + 7, cy + 3.2), p.near_hand, p.bend[3]) + [F.grid(GUARD, INK, cx + 3.6, cy - 1.6)], palette.LINE_OF)
    if breath:
        pixel.over(out, F.dots([(9, 18, "#ffffff"), (9, 19, CYAN[3]), (8, 20, CYAN[2]), (9, 20, CYAN[3])]))
    return out


IDLE = Pose(head=(10, 3), chest=(19, 22), hip=(19.6, 34), far_hand=(6, 26.4), near_hand=(26, 36), hammer=((2, 28.6), (32, 12.4)), bend=(-1, -0.6, (6.6, 34), -6))
READY = Pose(head=(10, 7), chest=(20, 26), hip=(22, 36.6), far_hand=(21, 38), near_hand=(6.4, 32), hammer=((14, 41), (33, 31)), far_foot=(10, GROUND), near_foot=(30, GROUND), face="fierce", bend=(-2, -1.4, 2, -4), sway=0.6,
             hem=11, over=("near",))


def poses() -> list[list[np.ndarray]]:
    breath = ((0, 0), (0.5, 0.5), (1, 1), (0.5, 0.5))
    rows = [[draw(moved(IDLE, 0, dy, sway=w)) for dy, w in breath], [draw(moved(READY, 0, dy, sway=0.6 + w)) for dy, w in breath]]
    # Gather, lift, land with all of his weight, and stand there for a moment because the hammer does.
    gather = replace(READY, head=(11, 7), chest=(20.6, 26), hip=(21, 37), far_foot=(13, GROUND), near_foot=(28, GROUND), far_hand=(29, 29), near_hand=(30.6, 25), hammer=((27, 36), (31.4, 11)), bend=(-1, -2, -2, (35, 31)), order="mid",
                     over=("far", "near"), sway=-1)
    lift = replace(READY, head=(19, 6), chest=(27, 25.4), hip=(24.6, 36), far_foot=(15, GROUND), near_foot=(31, GROUND), far_hand=(18, 23), near_hand=(23.4, 27.6), hammer=((28, 32), (9.4, 13.4)), face="call", bend=(-3, -1, -2, -3), order="front",
                   over=("far", "near"), sway=2, under=swing(26, 28, 27, -34, 30))
    land = replace(READY, head=(15, 18), chest=(25, 35), hip=(29, 41), far_foot=(18, GROUND), near_foot=(34.6, GROUND), far_hand=(17.6, 40), near_hand=(24, 40.4), hammer=((31, 40.6), (8.4, 40.6)), face="call", bend=(-3, -1, -1, -2), order="front",
                   over=("far", "near"), hem=9, sway=1, sparks=burst(6, 50, 8), under=swing(25, 40, 24, 20, 78))
    rest = replace(land, head=(14, 12), chest=(23.6, 30), hip=(25.6, 38.6), far_hand=(16.6, 38.6), near_hand=(23, 35.4), hammer=((28, 33), (8.4, 41.6)), face="grin", hem=10, sparks=[(2, 46, CYAN[3]), (15, 47, CYAN[2]), (1, 41, CYAN[2])], under=[])
    rows.append([draw(gather), draw(lift, 1), draw(land, 1), draw(rest)])
    # The hammer stands on its head, he leans on it like on a cane, and the gauntlet goes up.
    call = Pose(head=(12, 3), chest=(21, 22), hip=(21.4, 34), far_hand=(8, 26), near_hand=(26.6, 35), hammer=((8, 22), (8.6, 42)), far_foot=(17, GROUND), near_foot=(27, GROUND), face="shut", bend=(-1, -1, -3, (33, 31)), order="mid")
    up = replace(call, near_hand=(32.6, 9), bend=(-1, -1, -3, (34, 21)), face="call", sway=1)
    rows.append([draw(moved(call, 0, 0.5, tool=False)), draw(replace(call, near_hand=(33, 21), bend=(-1, -1, -3, (34, 30)), face="fierce", sway=0.6, sparks=halo(33, 21, 4, 0, 6, 1)), 1),
                 draw(replace(up, sparks=halo(32.6, 9, 4.4, 0, 8, 2) + spray(14, 0)), 1), draw(replace(up, sway=2, hem=12, sparks=halo(32.6, 9, 4.6, 22, 8, 4) + spray(26, 1)), 2)])
    # Knocked back: the weight on his shoulder pulls him the rest of the way.
    hurt = Pose(head=(16, 6), chest=(24, 25), hip=(21, 36), far_hand=(10, 24), near_hand=(30, 38), hammer=((7, 21.6), (34, 33)), far_foot=(12, 47), near_foot=(25, GROUND), face="hurt", bend=(-1, -2, (13, 31), (35, 33)), sway=-2)
    rows.append([draw(hurt), draw(replace(moved(hurt, -1, 1, sway=-1), far_foot=(13, GROUND)))])
    # The iron as a wall in front of him.
    guard = Pose(head=(15, 11), chest=(24, 30), hip=(25, 39), far_hand=(17, 34.6), near_hand=(23, 36), hammer=((30, 36.4), (8.6, 32)), far_foot=(16, GROUND), near_foot=(33, GROUND), face="fierce", bend=(-3, -2, -2, -3), hem=10, order="front",
                 over=("far", "near"), sway=-1)
    clash = [(1, y, "#ffffff") for y in (28, 30, 32, 34)] + [(0, 26, CYAN[3]), (0, 31, CYAN[4]), (0, 37, CYAN[3]), (2, 23, CYAN[3]), (3, 21, CYAN[4]), (2, 42, CYAN[3])]
    rows.append([draw(guard), draw(moved(guard, 1, 0.6, sparks=clash), 1)])
    # On one knee, a hand on the haft. Several scratches.
    kneel = Pose(head=(13, 14), chest=(22, 33), hip=(23.6, 41.6), far_hand=(8.6, 32), near_hand=(23, 43), hammer=((9, 21), (8.6, 42.4)), far_foot=(17, GROUND), near_foot=(32, GROUND), face="half", bend=(-4, 0, -2, (31, 41)), hem=8, order="mid", sway=-0.6)
    rows.append([draw(moved(kneel, 0, dy, tool=False, far_hand=kneel.far_hand)) for dy in (0, 0.6, 1.4, 0.8)])
    rows.append([sitting(0), sitting(1)])
    # Left, right, both. Did you see that?
    lean = ((22, 27), (8.6, 43.4))
    rows.append([
        draw(replace(IDLE, hammer=lean, head=(11, 4), chest=(20, 23), hip=(20.6, 34.6), far_hand=(13, 36), near_hand=(27, 37), bend=(-1, -0.6, (7, 32), -6))),
        draw(replace(IDLE, hammer=lean, head=(10, 4), chest=(19, 23), hip=(20.4, 34.6), far_hand=(12, 36), near_hand=(32, 16), bend=(-1, -0.6, (6, 32), (35, 26.4)), face="wink", sway=0.6)),
        draw(replace(IDLE, hammer=lean, head=(11, 3), chest=(20, 22), hip=(20.6, 34), far_hand=(7, 15), near_hand=(33, 15.4), bend=(-1, -0.6, (4.6, 25.6), (36, 25.6)), face="glad", sway=1)),
        draw(replace(IDLE, hammer=lean, head=(11, 4), chest=(20, 23), hip=(20.6, 34.6), far_hand=(6.6, 17), near_hand=(33, 17), bend=(-1, -0.6, (4.4, 27), (36, 27)), face="wink", sway=0.4, sparks=halo(33, 17, 4.4, 22, 8, 1))),
    ])
    return rows


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/levi/battle_levi_default.png")
    make_levi.note("characters/levi/battle_levi_default.json", (W, H))


if __name__ == "__main__":
    main()
