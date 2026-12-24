"""Draws the first two enemies, in battle and on the map. Enemies stand on the left and face right.

Battle rows are idle, attack, hurt and defeat. A slime is one curve, a small wave about to break, so
every frame is one line of numbers. The crab-bot is joints and jaws.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from rig import Point, Rig, between

RAMP, LINE = palette.RAMPS, palette.LINE_OF

# Tide-Slime ----------------------------------------------------------------------------------------

# The wave from the back of its foot, over the crest, under the curl and down to the front of its foot.
# x runs from -0.5 to 0.5 and y from 0 at the ground to 1 at the crest. Points 5 to 8 are the curl.
WAVE = [(-0.44, 0.0), (-0.5, 0.1), (-0.45, 0.3), (-0.33, 0.55), (-0.17, 0.8), (0.06, 0.97), (0.28, 0.97), (0.45, 0.8), (0.47, 0.6),
        (0.38, 0.55), (0.33, 0.66), (0.22, 0.68), (0.2, 0.55), (0.3, 0.4), (0.44, 0.22), (0.5, 0.08), (0.46, 0.0)]
SHELL = """
.ab.
abca
aabb
"""
EYES = {"open": "kk.kk\nkg.kg\nkk.kk", "blink": ".....\n.....\nkk.kk", "angry": "k...k\nkk.kk\nkg.kg", "hurt": "k...k\n.k.k.\nk...k", "gone": ""}
EYES_SMALL = {"open": "k.k\nk.k", "blink": "...\nk.k"}


@dataclass
class Slime:
    w: float = 26
    h: float = 21
    lean: float = 0  # how far the crest leans to the right
    curl: Point = (0, 0)  # how far the curl reaches forward and down
    eyes: str = "open"
    x: float = 0
    lift: float = 0
    drops: tuple[Point, ...] = ()


def round_off(points: list[Point], times: int = 2) -> list[Point]:
    """Cuts every corner of a closed outline, which turns a few points into a soft curve."""
    for _ in range(times):
        points = [(a[0] * k + b[0] * (1 - k), a[1] * k + b[1] * (1 - k)) for a, b in zip(points, points[1:] + points[:1]) for k in (0.75, 0.25)]
    return points


def slime(p: Slime, size: int, foot: int, small: bool = False) -> np.ndarray:
    """One frame. Water is lit on its back and pale at the lower front, where the light comes out."""
    f = Rig(size, size)
    c, foam = RAMP["tide"], (RAMP["shallow"][3], RAMP["shallow"][4])
    mid, base = size / 2 + p.x, foot - p.lift

    def at(i: int) -> Point:
        x, y = WAVE[i]
        reach = {6: 0.5, 7: 1.0, 8: 1.0, 9: 0.8, 10: 0.4}.get(i, 0)
        return mid + x * p.w + p.lean * y ** 1.4 + p.curl[0] * reach, base - y * p.h + p.curl[1] * reach

    body = pixel.poly(size, size, round_off([at(i) for i in range(len(WAVE))]))
    img = pixel.new(size, size)
    pixel.paint(img, body, c[2])
    yy, xx = np.mgrid[0:size, 0:size]
    height = (base - yy - 0.5) / p.h
    core = body & pixel.shift(body, 1, 0) & pixel.shift(body, -1, 0) & pixel.shift(body, 0, 1) & pixel.shift(body, 0, -1)
    pixel.paint(img, body & ~pixel.shift(body, 0, -1) & (height < 0.5), c[1])
    pixel.paint(img, body & ~pixel.shift(body, -1, 0) & (height < 0.6), c[1])
    # The hollow under the curl is in shadow.
    hollow = body & (pixel.shift(body, 0, -1) == 0) & (height > 0.5)
    pixel.paint(img, hollow, c[1])
    # The pale front: a soft triangle with a broken edge.
    slope = (xx + 0.5 - mid) / p.w + (0.36 - height) * 0.5
    glow = core & (height < 0.4) & (slope > (0.3 if small else 0.27)) & (height > 0.08)
    pixel.paint(img, glow & ((slope > 0.36) | ((xx + yy) % 2 == 0)), c[3])
    # Light along its back.
    back = core & ~pixel.shift(core, 1, 0) & (xx < mid) & (height > 0.22) & (height < 0.8)
    pixel.paint(img, back, c[3])
    if not small:
        pixel.paint(img, pixel.shift(back, 1, 0) & core & (height > 0.36) & (height < 0.6), c[4])
    # Foam where the wave breaks: the crest and all of the curl.
    crest = f.limb_mask([at(4), at(5), at(6), at(7), at(8)], [1.6, 3, 4, 4, 3] if not small else [1, 1.8, 2.6, 2.6, 1.8]) & body if p.h > 7 else body & False
    pixel.paint(img, crest, foam[0])
    pixel.paint(img, crest & pixel.shift(crest, -1, -1) & ~((xx * 2 + yy) % 7 == 0), foam[1])
    # What it carried off: a shell, and grit of the Static that never sinks.
    if p.h > 12 and not small:
        shell = f.grid(SHELL, {"a": RAMP["coral_pink"][2], "b": RAMP["coral_pink"][3], "c": RAMP["coral_pink"][1]}, mid - p.w * 0.26, base - 7, line=False)
        img = np.where((shell[..., 3:] > 0) & core[..., None], shell, img)
    for i, (fx, fy) in enumerate(((-0.3, 0.42), (-0.05, 0.7), (0.02, 0.14), (-0.36, 0.14), (0.2, 0.12))[:3 if small else 5]):
        x, y = round(mid + p.w * fx + p.lean * fy), round(base - p.h * fy)
        if 0 <= x < size and 0 <= y < size and core[y, x]:
            pixel.put(img, x, y, RAMP["static"][3 if i % 2 else 2])
    out = pixel.stack([f.layer(img)], LINE)
    look = (EYES_SMALL if small else EYES)[p.eyes]
    ex, ey = round(mid + p.w * (0.02 if small else -0.03) + p.lean * 0.4), round(base - p.h * 0.52)
    if look:
        pixel.grid(out, ex, ey, look, {"k": c[0], "g": "#ffffff"})
    if not small and p.eyes in ("angry", "hurt"):
        pixel.grid(out, ex + 1, ey + 4, "mmm" if p.eyes == "angry" else ".m.", {"m": c[0]})
    for i, (x, y) in enumerate(p.drops):
        pixel.put(out, round(x), round(y), foam[1] if i % 2 else c[3])
        if i % 3 == 0:
            pixel.put(out, round(x), round(y) + 1, c[2])
            pixel.put(out, round(x) + 1, round(y) + 1, c[2])
            pixel.put(out, round(x) + 1, round(y), c[3])
    return out


def slime_poses() -> list[list[np.ndarray]]:
    a = Slime()
    idle = [a, replace(a, w=27, h=19.4, curl=(0, 0.6)), replace(a, eyes="blink"), replace(a, w=25, h=22.6, lean=0.8, curl=(0.4, 0))]
    attack = [replace(a, w=28, h=15, lean=-4, curl=(-2, -1), eyes="angry"),
              replace(a, w=20, h=26, lean=3, curl=(1, -1), x=-1, lift=2, eyes="angry", drops=((8, 29), (12, 30), (21, 30))),
              replace(a, w=23, h=20, lean=2, curl=(4, 8), x=-3, eyes="angry", drops=((28, 25), (29, 21), (25, 28), (27, 13), (30, 28))),
              replace(a, w=28, h=16, lean=1, curl=(0, 1))]
    hurt = [replace(a, w=22, h=22, lean=-7, curl=(-4, -2), x=1, eyes="hurt", drops=((25, 8), (28, 14), (22, 5), (29, 19))),
            replace(a, w=27, h=17, lean=-3, curl=(-2, 0), eyes="hurt", drops=((27, 11), (30, 17)))]
    defeat = [replace(a, w=28, h=12, lean=-1, curl=(0, 1), eyes="hurt", drops=((4, 15), (12, 12), (21, 13), (27, 16))),
              replace(a, w=29, h=6.6, eyes="blink", drops=((7, 19), (17, 16), (25, 20))),
              replace(a, w=28, h=3.6, eyes="gone", drops=((10, 23), (20, 21))), replace(a, w=18, h=2.4, eyes="gone")]
    return [[slime(p, 32, 31) for p in row] for row in (idle, attack, hurt, defeat)]


def slime_field() -> list[list[np.ndarray]]:
    a = Slime(w=18, h=14)
    return [[slime(p, 24, 23, small=True) for p in (a, replace(a, w=19, h=12.8), replace(a, eyes="blink"), replace(a, w=17, h=15, lean=0.5))]]


# Stray Crab-Bot ------------------------------------------------------------------------------------

DIAL = """
.4433.
453332
43eE32
33Ee21
.3221.
"""
SPROUT = ("""
...Y.....
..YoY.gg.
...Y.gGg.
.gg.g.g..
gGgg.gg..
.g.ggg...
....g....
""", """
....Y....
...YoY.gg
....Y.gGg
.....g.g.
.ggg..g..
gGg.gg...
....g....
""")
LENS = ".iii.\niEEli\niElli\nillei\n.iii."


@dataclass
class Crab:
    y: float = 0  # how far the body has sunk
    x: float = 0
    step: tuple[float, ...] = (0, 0, 0)  # lift of each leg
    near: Point = (35, 30)  # the big claw
    far: Point = (34, 18)
    near_turn: float = 0
    far_turn: float = -25
    jaw: float = 22  # how wide the claws stand open
    eye: str = "on"  # on, shut, dim or off
    stalk: float = 0  # how far the eyes lean
    sprout: int = 0
    sparks: tuple[Point, ...] = ()


def claw(f: Rig, at: Point, turn: float, jaw: float, size: float) -> list[np.ndarray]:
    upper = [(-5, 0), (-4.5, -4), (0, -6.6), (5.5, -5.6), (9.6, -1), (6, -2.6), (2, -2), (-1, 0.6)]
    lower = [(-5, 0), (-1, 0.4), (3, 1.4), (6.6, 0.8), (8.8, -0.8), (7.4, 3), (3, 5), (-2.6, 4.4)]

    def turned(points: list[Point], angle: float) -> list[Point]:
        a = math.radians(angle)
        return [(at[0] + size * (x * steady.cos(a) - y * steady.sin(a)), at[1] + size * (x * steady.sin(a) + y * steady.cos(a))) for x, y in points]

    low = f.cloth(turned(lower, turn + jaw / 2), "roof", line=True)
    high = f.cloth(turned(upper, turn - jaw / 2), "roof", line=True)
    bolt = f.dots([(at[0] - 2.2 * size, at[1], RAMP["brass"][1]), (at[0] - 2.2 * size - 1, at[1], RAMP["brass"][4]), (at[0] - 2.2 * size - 1, at[1] + 1, RAMP["brass"][2]), (at[0] - 2.2 * size, at[1] + 1, RAMP["brass"][1])])
    return [low, high, bolt]


def crab(p: Crab) -> np.ndarray:
    """A garden robot gone feral: brass shell, iron legs, and a flower pot nobody has emptied."""
    f = Rig(48, 48)
    brass, iron = RAMP["brass"], RAMP["iron"]
    cx, cy = 19 + p.x, 30 + p.y
    layers: list[np.ndarray] = []

    def leg(hip: Point, foot: Point, near: bool) -> None:
        side = -1 if foot[0] < hip[0] else 1
        knee = (foot[0] + side * 1.4, min(hip[1] + 3.4, foot[1] - 3))
        layers.append(f.limb([hip, knee, foot], [3, 3.2, 1.8] if near else [2.2, 2.4, 1.6], "iron" if near else "iron_far", dark=1 if near else 0, lit=1 if near else 0))

    for i, (hx, fx) in enumerate(((-7, -9), (2, 1.6), (9, 14))):
        leg((cx + hx, cy + 3), (19 + fx, 43 - p.step[(i + 1) % 3]), False)
    layers.append(f.limb([(cx + 9, cy - 2), (between((cx + 9, cy - 2), p.far, -3)), p.far], [3, 2.6, 2.6], "iron"))
    layers += claw(f, p.far, p.far_turn, p.jaw, 0.8)

    # The pot and its sprout, then the shell.
    layers.append(f.grid(SPROUT[p.sprout], {"g": RAMP["leaf"][2], "G": RAMP["leaf"][3], "Y": RAMP["amber"][3], "o": RAMP["amber"][1]}, cx - 10, cy - 22))
    layers.append(f.cloth([(cx - 9.6, cy - 15), (cx - 1.4, cy - 15), (cx - 2.4, cy - 8), (cx - 8.6, cy - 8)], "roof", lights=[((cx - 9, cy - 15), (cx - 2, cy - 15))]))
    for side in (0, 1):
        x = cx + 4 + side * 6
        layers.append(f.limb([(x, cy - 8), (x + p.stalk + 1, cy - 14)], [1.8, 1.8], "iron", lit=0, dark=0))
    yy, xx = np.mgrid[0:48, 0:48]
    dome = (((xx + 0.5 - cx) / 14.5) ** 2 + ((yy + 0.5 - cy) / 11.5) ** 2 <= 1) & (yy < cy + 1)
    shell = pixel.new(48, 48)
    pixel.paint(shell, dome, brass[2])
    inside = ((xx + 0.5 - cx + 3.4) / 12.6) ** 2 + ((yy + 0.5 - cy + 1.6) / 10) ** 2 <= 1
    pixel.paint(shell, dome & ~inside, brass[1])
    pixel.paint(shell, dome & (((xx + 0.5 - cx + 5.4) / 8) ** 2 + ((yy + 0.5 - cy + 4) / 5.6) ** 2 <= 1), brass[3])
    pixel.paint(shell, dome & f.stroke((cx - 9, cy - 6), (cx - 6, cy - 9)), brass[4])
    # Plate seams with rivets, and one plate that has gone green.
    seam = f.stroke((cx - 4, cy - 11), (cx - 6, cy)) | f.stroke((cx + 5, cy - 10), (cx + 7, cy))
    pixel.paint(shell, dome & seam, brass[0])
    for dx, dy in ((-3, -3), (-2, -8), (3, -8), (5, -3), (-8, -3), (9, -4)):
        pixel.put(shell, round(cx + dx), round(cy + dy), brass[1])
        pixel.put(shell, round(cx + dx) - 1, round(cy + dy) - 1, brass[4])
    for dx, dy in ((-12, -3), (-11, -4), (-11, -2), (-10, -3), (-12, -1), (9, -1), (10, -2)):
        pixel.put(shell, round(cx + dx), round(cy + dy), RAMP["moss"][1 + (dx + dy) % 2])
    layers.append(f.layer(shell))
    rim = f.limb_mask([(cx - 13, cy + 2), (cx + 13, cy + 2)], [5, 5])
    layers.append(f.layer(f.tone(rim, iron)))
    layers.append(f.dots([(cx + dx, cy + 2, iron[3]) for dx in (-11, -6, 5, 11)]))
    glow = {"on": (RAMP["amber"][3], RAMP["amber"][4], RAMP["amber"][2]), "shut": (iron[2], iron[2], iron[2]), "dim": (RAMP["amber"][1], RAMP["amber"][2], RAMP["amber"][1]),
            "off": (iron[0], iron[0], iron[0])}[p.eye]
    layers.append(f.grid(DIAL, {"5": brass[4], "4": brass[3], "3": brass[2], "2": brass[1], "1": brass[0], "e": glow[0], "E": glow[0]}, cx - 3, cy - 1))
    for side in (0, 1):
        x = cx + 4 + side * 6 + p.stalk
        layers.append(f.grid(LENS, {"i": iron[1], "E": glow[1], "l": glow[0], "e": glow[2]}, x - 2, cy - 19))

    for i, (hx, fx) in enumerate(((-10, -14), (-2, -4), (7, 8))):
        leg((cx + hx, cy + 5), (19 + fx, 46 - p.step[i]), True)
    layers.append(f.limb([(cx + 11, cy + 3), between((cx + 11, cy + 3), p.near, 3), p.near], [4, 3.4, 3.4], "iron"))
    layers += claw(f, p.near, p.near_turn, p.jaw, 1.0)
    out = pixel.stack(layers, LINE)
    for i, (x, y) in enumerate(p.sparks):
        pixel.put(out, round(x), round(y), RAMP["amber"][4])
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) if i % 2 == 0 else ():
            pixel.put(out, round(x) + dx, round(y) + dy, RAMP["amber"][3])
    return out


def crab_poses() -> list[list[np.ndarray]]:
    a = Crab()
    idle = [a, replace(a, y=1, near=(35, 31), far=(34, 18), jaw=14, sprout=1), replace(a, y=1, near=(35, 32), far=(34, 18), jaw=8, eye="shut"),
            replace(a, near=(35, 31), far=(34, 16), jaw=26, sprout=1)]
    attack = [replace(a, x=-2, y=2, near=(28, 27), near_turn=-35, far=(28, 13), far_turn=-60, jaw=50, stalk=-2, step=(0, 0, 1)),
              replace(a, x=1, y=-1, near=(35, 27), near_turn=-8, far=(33, 15), far_turn=-20, jaw=62, stalk=2, step=(1, 2, 0)),
              replace(a, x=2, near=(36, 30), near_turn=4, far=(35, 19), far_turn=8, jaw=-4, stalk=1, sparks=((45, 24), (44, 34), (44, 13))),
              replace(a, x=1, y=1, near=(35, 32), jaw=10, sprout=1)]
    hurt = [replace(a, x=-2, y=-1, near=(32, 24), near_turn=-50, far=(26, 14), far_turn=-80, jaw=44, eye="dim", stalk=-3, step=(0, 1, 3), sprout=1, sparks=((28, 20), (32, 38), (6, 20))),
            replace(a, x=-2, y=2, near=(32, 34), near_turn=15, far=(31, 20), far_turn=0, jaw=30, eye="shut", stalk=-1)]
    defeat = [replace(a, y=3, near=(33, 37), near_turn=20, far=(32, 24), far_turn=15, jaw=30, eye="dim", stalk=1, sparks=((26, 22), (12, 24), (30, 30))),
              replace(a, y=7, near=(34, 41), near_turn=10, far=(33, 32), far_turn=20, jaw=20, eye="dim", stalk=3, sprout=1, sparks=((20, 17), (30, 26))),
              replace(a, y=10, near=(35, 43), near_turn=2, far=(34, 38), far_turn=12, jaw=6, eye="off", stalk=4),
              replace(a, y=10, near=(35, 43), near_turn=2, far=(34, 38), far_turn=12, jaw=6, eye="off", stalk=4, sprout=1)]
    return [[crab(p) for p in row] for row in (idle, attack, hurt, defeat)]


CRAB_SMALL = """
.....Y..................
....YoY.................
.....Yg...L...L.........
......gg.iLl.iLl...A....
....RRRR..i...i...AB..A.
....rrrr..i...i...AB.AB.
.....rr...i...i...ABBBC.
....54443.i..i.....CCC..
...5444333333.......i...
..445444333322.....i....
..4444443333322...i.....
.44444433333222..AAAA...
.m44333333322221AABBBBA.
.mm3333333222211ABB.....
.IIIIIIIIIIIIIIiABB.....
..iiiiLEiiiiii..BBBCBBB.
...i..ee..i...i..CCCCC..
..i....i...i...i........
..i....i...i...i........
.i.....i...i....i.......
.i.....i...i....i.......
"""


def crab_field() -> list[list[np.ndarray]]:
    brass, iron = RAMP["brass"], RAMP["iron"]
    ink = {"5": brass[4], "4": brass[3], "3": brass[2], "2": brass[1], "1": brass[0], "i": iron[1], "I": iron[2], "g": RAMP["leaf"][2], "G": RAMP["leaf"][3],
           "R": RAMP["roof"][3], "r": RAMP["roof"][2], "A": RAMP["roof"][3], "B": RAMP["roof"][2], "C": RAMP["roof"][1], "Y": RAMP["amber"][3], "o": RAMP["amber"][1], "m": RAMP["moss"][1], "l": RAMP["amber"][3], "L": RAMP["amber"][4], "e": RAMP["amber"][3], "E": RAMP["amber"][2]}
    shut = ink | {"l": iron[2], "L": iron[2]}
    rows = CRAB_SMALL.strip("\n").split("\n")
    body, legs = rows[:16], rows[16:]
    f = Rig(24, 24)
    frames = []
    for dy, colors in ((0, ink), (1, ink), (1, shut), (0, ink)):
        img = pixel.new(24, 24)
        pixel.grid(img, 0, 23 - len(legs), "\n".join(legs), colors)
        pixel.over(img, f.grid("\n".join(body), colors, 0, 23 - len(rows) + dy, line=False))
        frames.append(pixel.outline(img, LINE))
    return [frames]


def main() -> None:
    pixel.save(pixel.sheet(slime_poses(), 4), "enemies/en_tide_slime.png")
    pixel.save(pixel.sheet(slime_field(), 4), "enemies/field_en_tide_slime.png")
    pixel.save(pixel.sheet(crab_poses(), 4), "enemies/en_stray_crab_bot.png")
    pixel.save(pixel.sheet(crab_field(), 4), "enemies/field_en_stray_crab_bot.png")


if __name__ == "__main__":
    main()
