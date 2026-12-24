"""Corin in battle, in his harbor look. Two hook-backed cutlasses of plain steel, one in each hand."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

import palette
import pixel
import steady
import walker
from fighter import GROUND, Fighter, Pose, head
from rig import Point, add

RAMP = palette.RAMPS
INK = walker.colors(hair="hair_ink", main="harbor_coat", second="harbor_vest", third="harbor_teal", metal="brass") | {
    "Y": "#e09a24", "K": "#c4615e", "T": RAMP["brass"][4]}

HEAD = """
.....e...ee.....
..e.eef.ffee.e..
...eeffffeeeee..
.eeeffffeefeeeee
...effeefeeeeed.
.eeffeefeeeefeed
eeffeefeeeefeeed
..febeefeebfeed.
.eebbeeebbbeeedd
.eebbbebbbbeeedd
..bbbbebbbbbeedd
.bbbbbbbbbbbedd.
.bbbbbbbaabbed.d
..bbbbbabbadd...
...bbbbbaa.d....
.....aaa........
"""
COMPASS = """
..t
.t.
tTt
tut
.s.
"""
F = Fighter(INK)
WHITE, WIND = "#ffffff", ("#e2faec", "#86cfc4", "#79d3e6")
Spots = list[tuple[float, float, str]]


def hook(hand: Point, tip: Point, bow: float = 2.4) -> list[np.ndarray]:
    """A curved blade with a barb on its back that points to the hilt. `bow` is how far the blade swings out to
    one side; the barb sits on the other one."""
    dx, dy = tip[0] - hand[0], tip[1] - hand[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n

    def at(along: float, side: float) -> Point:
        return hand[0] + ux * along - uy * side, hand[1] + uy * along + ux * side

    sign = 1 if bow > 0 else -1
    blade = [at(2.4, 0), at(n * 0.42, bow * 0.8), at(n * 0.72, bow), at(n * 0.9, bow * 0.5), at(n, -bow * 0.25)]
    return [
        F.limb([at(n * 0.72, bow - sign * 0.8), at(n * 0.62, bow - sign * 3.6)], [2.2, 1.0], "steel"),
        F.limb(blade, [2.4, 2.7, 2.7, 2.0, 0.9], "steel"),
        F.limb([at(-2.2, sign * 0.3), at(1, 0)], [1.6, 1.6], "leather", dark=0),
        F.limb([at(-2.8, sign * 0.4)], [2.0], "brass", dark=0),
        F.limb([at(1.6, -2.8), at(2.2, 0), at(1.6, 2.8)], [1.4, 1.8, 1.4], "brass", dark=0),
    ]


def tails(p: Pose) -> list[np.ndarray]:
    """The skirt of the coat, split behind: two long points with a teal edge."""
    (hx, hy), s = p.hip, p.sway
    low = p.extra.get("hem", hy + 12)
    out = []
    for x0, x1, x2, dy, k in ((-4.6, -4.4, 0.2, -1.6, 0.5), (0.6, 7, 12.6, 0, 1)):
        points = [(hx + x0, hy - 2), (hx + 5.6, hy - 2), (hx + x2 + s * k, low + dy), (hx + x1 + s * k, low + dy + 1.6), (hx + (x0 + x1) / 2, hy + 6)]
        img = F.cloth(points, "harbor_coat", folds=[((hx + x0 + 3, hy + 2), (hx + (x1 + x2) / 2 + s * k, low + dy))], lit=1, dark=2)
        mask = img[..., 3] == 255
        edge = mask & ~pixel.shift(mask, 0, -1) & (np.arange(48)[:, None] > low - 5)
        pixel.paint(img, edge, RAMP["harbor_teal"][2])
        out.append(img)
    return out


def sash_ends(p: Pose) -> list[np.ndarray]:
    (hx, hy), s = p.hip, p.sway
    long = p.extra.get("sash", 8)
    return [F.limb([(hx + 1.6, hy - 1), (hx + 2.6 + s * 0.4, hy + long * 0.5), (hx + 2.2 + s * 0.9, hy + long)], [2.4, 2.6, 2.2], "red"),
            F.limb([(hx + 0.6, hy - 1), (hx + 0.2 + s * 0.3, hy + long * 0.4), (hx + 0.2 + s * 0.6, hy + long * 0.68)], [2.2, 2.4, 2.0], "red")]


def trunk(p: Pose) -> list[np.ndarray]:
    """Vest with brass clasps under an open coat with teal lapels, a strap and the sash."""
    (cx, cy), (hx, hy) = p.chest, p.hip
    teal = RAMP["harbor_teal"]
    layers = [F.cloth([(cx - 4.4, cy - 0.6), (cx + 4, cy - 0.6), (hx + 4, hy - 0.6), (hx - 3.8, hy - 0.6)], "harbor_vest", line=False),
              F.cloth([(cx - 4, cy - 1), (cx + 2.6, cy - 1), (cx - 1, cy + 4.2)], "skin", line=False, lit=0, dark=0)]
    layers.append(F.limb([(cx - 4, cy + 3), (cx, cy + 6.4), (hx + 4, hy - 2.6)], [1.6, 1.6, 1.6], "leather", line=False, lit=0, dark=0))
    layers.append(F.dots([(cx - 1.4 + (hx - cx) * t, cy + (hy - cy) * t, RAMP["brass"][3 if t < 0.8 else 2]) for t in (0.44, 0.84)]))
    far = [(cx - 5.6, cy + 0.6), (cx - 3.6, cy - 1.6), (cx - 2.8, cy + 4), (hx - 3.2, hy - 1), (hx - 5, hy - 1)]
    near = [(cx + 2, cy - 1.8), (cx + 6.6, cy + 0.6), (cx + 6.4, cy + 6), (hx + 5.6, hy - 1), (hx + 3, hy - 1), (cx + 3, cy + 5)]
    layers += [F.cloth(far, "harbor_coat", dark=0), F.cloth(near, "harbor_coat", dark=2)]
    lapels = pixel.new(32, 48)
    pixel.paint(lapels, F.stroke((cx - 3.4, cy), (cx - 2.8, cy + 6)), teal[2])
    pixel.paint(lapels, F.stroke((cx + 2, cy), (cx + 2.4, cy + 6)), teal[2])
    pixel.paint(lapels, F.stroke((cx + 3, cy + 1), (cx + 3.2, cy + 4)), teal[1])
    layers.append(lapels)
    layers.append(F.limb([(hx - 4.2, hy - 0.6), (hx + 4.8, hy - 0.4)], [2.9, 2.9], "red", line=False))
    layers.append(F.limb([(hx - 4, hy + 1.4), (hx + 5, hy + 1.8)], [1.4, 1.4], "leather", line=False, lit=0, dark=0))
    layers.append(F.dots([(hx - 1.4, hy + 1.2, RAMP["brass"][3])]))
    return layers


def draw(p: Pose) -> np.ndarray:
    (hx, hy), (cx, cy) = p.hip, p.chest
    far_tip, far_bow = p.extra.get("far", (None, 0))
    near_tip, near_bow = p.extra.get("near", (None, 0))
    layers = tails(p) + list(p.extra.get("belt", []))
    layers += F.leg((hx - 1.8, hy + 1), p.far_foot, p.bend[0], "harbor_slops", "leather", 4.2, 0.42)
    layers += F.leg((hx + 2.4, hy + 1), p.near_foot, p.bend[1], "harbor_slops", "leather", 4.2, 0.42)
    far_arm = F.arm((cx - 4, cy + 2), p.far_hand, p.bend[2], "harbor_coat", "harbor_teal", "leather", 4.2)
    near_arm = F.arm((cx + 5.4, cy + 2.4), p.near_hand, p.bend[3], "harbor_coat", "harbor_teal", "leather", 4.2)
    for arm, hand in ((far_arm, p.far_hand), (near_arm, p.near_hand)):  # bare fingers in the gloves
        arm.append(F.dots([(hand[0] - 1.6, hand[1] - 0.6, RAMP["skin"][3]), (hand[0] - 1.6, hand[1] + 0.4, RAMP["skin"][2])]))
    far_side = (hook(p.far_hand, far_tip, far_bow) if far_tip else []) + far_arm
    near_side = (hook(p.near_hand, near_tip, near_bow) if near_tip else []) + near_arm
    front = p.extra.get("front", "")  # arms before the head: "far", "near" or both
    if "far" not in front:
        layers += far_side
    layers += trunk(p) + sash_ends(p)
    if "near" not in front:
        layers += near_side
    layers.append(F.grid(COMPASS, INK, cx - 0.4, cy + 2.6))
    layers.append(F.cloth([(cx + 2, cy + 1.6), (cx + 3, cy - 3), (cx + 6.4, cy - 2.6), (cx + 7, cy + 1.6), (cx + 4, cy + 3)], "harbor_coat"))
    layers.append(F.cloth([(cx - 5.4, cy + 1.4), (cx - 5, cy - 2), (cx - 3, cy - 2), (cx - 3, cy + 1.6)], "harbor_coat"))
    layers.append(F.grid(head(HEAD, p.face), INK, *p.head))
    if p.face in ("open", "wink", "shut"):  # one corner of the mouth goes up
        layers.append(F.dots([(round(p.head[0]) + 7, round(p.head[1]) + 12, INK["M"])]))
    if "far" in front:
        layers += far_side
    if "near" in front:
        layers += near_side
    out = pixel.stack(layers + list(p.extra.get("before", [])), palette.LINE_OF)
    pixel.over(out, F.dots(p.extra.get("sparks", [])))
    return out


def moved(p: Pose, dx: float = 0, dy: float = 0, **changes) -> Pose:
    """The body, the hands and the blades shifted over feet that stay."""
    extra = dict(p.extra)
    for key in ("far", "near"):
        if key in extra:
            tip, bow = extra[key]
            extra[key] = (add(tip, dx, dy), bow)
    extra |= changes.pop("extra", {})
    new = replace(p, head=add(p.head, dx, dy), chest=add(p.chest, dx, dy), hip=add(p.hip, dx * 0.6, dy * 0.6),
                  far_hand=add(p.far_hand, dx, dy), near_hand=add(p.near_hand, dx, dy), extra=extra)
    return replace(new, **changes)


def slash(cx: float, cy: float, r: float, start: float, stop: float) -> Spots:
    """The trail of a blade, in degrees from straight up, counting toward the left. Plain steel light."""
    out = []
    for i in range(60):
        t = i / 59
        a = math.radians(start + (stop - start) * t)
        for d, color in ((0, WHITE), (1, "#e4ecf0"), (2, "#86cfc4")):
            if d <= t * 2.6:
                out.append((cx - steady.sin(a) * (r - d), cy - steady.cos(a) * (r - d), color))
    return out


def breeze(turn: float, rise: float, wide: float = 14) -> Spots:
    """Harbor wind that climbs around him in two loose turns, with a few drops of spray. It never crosses his face."""
    out = []
    for i in range(180):
        t = i / 179
        a = t * max(4, rise * 0.36) + turn
        if steady.cos(a) > -0.1:
            x, y = 16 + steady.sin(a) * wide, 44.6 - t * rise + steady.cos(a) * 2
            if y > 24:
                out += [(x, y, WIND[0 if (i // 14) % 3 else 1]), (x, y + 1, WIND[1 + (i // 14) % 2])]
    for k in range(5):
        x, y = 2 + (k * 7 + turn * 5) % 29, 40 - rise * (0.1 + k * 0.2)
        if y > 24:
            out += [(x, y, WIND[2]), (x, y - 1, WIND[0])]
    return out


COIN = {"flat": "tut\nsts", "edge": "T\nu\nt\ns", "face": ".tt.\ntTut\ntuts\n.ss."}


def coin(kind: str, x: float, y: float) -> list[np.ndarray]:
    return [F.grid(COIN[kind], INK, x, y)]


def lying(breath: int) -> np.ndarray:
    """Fallen: face down on his arm, one hook standing in the ground behind him."""
    y = 38 + breath
    layers = hook((25, 25), (26.4, 45), 2.4) + [
        F.limb([(24, 41), (28, 43)], [4.6, 4.2], "harbor_slops"),
        F.limb([(27, 43), (29, 45)], [4.2, 3.8], "leather"),
        F.cloth([(10, y - 2), (16, y - 4), (22, y - 2), (27, y + 3), (29, GROUND - 1), (25, GROUND + 0.6), (22, GROUND - 1), (18, GROUND + 0.6), (10, GROUND + 0.6)], "harbor_coat",
                folds=[((14, y), (18, GROUND)), ((21, y - 1), (26, GROUND - 1))], lights=[((13, y - 2), (18, y - 3))], dark=2),
        F.limb([(20.6, y - 2.4), (19.4, GROUND - 4), (20.4, GROUND - 0.4)], [2.4, 2.8, 2.2], "red"),
        F.grid(head(HEAD, "shut"), INK, 0, 30 + breath),
        F.limb([(15, 43), (10, 45)], [4, 3.8], "harbor_coat"),
        F.limb([(8.6, 45.2), (8, 45.2)], [2.4, 2.4], "harbor_teal", line=False, lit=0, dark=0),
        F.limb([(6.6, 45.4)], [3.4], "leather"),
        F.dots([(5, 45, RAMP["skin"][3]), (5, 46, RAMP["skin"][2])]),
    ]
    return pixel.stack(layers, palette.LINE_OF)


BELTED = {"belt": hook((20, 31), (29, 42), 1.8)}  # a hook he does not hold hangs at the back of his belt
IDLE = Pose(head=(6, 2), chest=(14.5, 19), hip=(15, 30), far_foot=(11, GROUND), near_foot=(19.5, GROUND), far_hand=(6.6, 30), near_hand=(21, 28), bend=(-1, -0.6, 2, 3),
            extra={"far": ((3, 44), -2.2), "near": ((29, 13), 2.4)})
READY = Pose(head=(8, 5), chest=(16.5, 22), hip=(18, 32), far_foot=(8.5, GROUND), near_foot=(25, GROUND), far_hand=(6, 24), near_hand=(16, 34), face="fierce", sway=0.4, bend=(-2, -1.4, 2, 3),
             extra={"far": ((3.4, 7), 1.6), "near": ((2.6, 42), 2.2), "hem": 43})


def poses() -> list[list[np.ndarray]]:
    rows = [[draw(moved(IDLE, 0, dy, sway=w)) for dy, w in ((0, 0), (0.5, 0.5), (1, 1), (0.5, 0.5))]]
    rows.append([draw(moved(READY, 0, dy, sway=w)) for dy, w in ((0, 0), (0.5, 0.5), (1, 1), (0.5, 0.5))])
    # Coil, leap, cut twice, land.
    coil = replace(READY, head=(8, 7), chest=(17, 24), hip=(19, 33), far_foot=(12, GROUND), near_foot=(25, GROUND), far_hand=(17, 33), near_hand=(26, 22), sway=-1, bend=(-3, -2, -2, 2),
                   extra={"far": ((3.6, 39), 2.2), "near": ((28, 6), 2.2), "hem": 44})
    leap = replace(READY, head=(8, 3), chest=(16, 20), hip=(18.5, 29), far_foot=(9, 40), near_foot=(27, 40), far_hand=(5.6, 17), near_hand=(10, 31), sway=0.4, face="call", bend=(-5, -1, -2, 2),
                   extra={"far": ((2.8, 1.6), 1.0), "near": ((3, 45), 1.6), "hem": 37, "sash": 7, "sparks": slash(17, 22, 19, -56, 4)})
    cut = replace(READY, head=(8, 9), chest=(17, 26), hip=(19.6, 34), far_foot=(8.5, GROUND), near_foot=(27, GROUND), far_hand=(12, 31), near_hand=(13.6, 36), sway=0, face="call", bend=(-3, -1, 2, 2),
                  extra={"far": ((4, 19.6), 1.6), "near": ((3.4, 45), -1.6), "hem": 43, "sash": 7, "sparks": slash(18, 32, 17, 56, 116)})
    land = replace(moved(READY, -1, 0.5), sway=1.4)
    rows.append([draw(coil), draw(leap), draw(cut), draw(land)])
    # Harbor wind: hooks crossed low, then thrown wide while coat and sash fly.
    still = replace(READY, head=(8, 4), chest=(16.5, 21), hip=(17, 31), far_foot=(12, GROUND), near_foot=(21, GROUND), far_hand=(11, 32), near_hand=(19, 32), face="shut", bend=(-1, -1, 2, -2), sway=0,
                    extra={"far": ((22, 44), 1.8), "near": ((8, 44), -1.8), "front": "near"})
    wide = replace(still, head=(8, 3), chest=(16.5, 20), hip=(17, 30.5), far_hand=(6.4, 21), near_hand=(26, 21), face="glad", bend=(-1, -1, -1, 1), sway=1,
                   extra={"far": ((4.6, 4), 1.2), "near": ((27.6, 4), -1.2), "hem": 40})
    rows.append([draw(replace(still, extra=still.extra | {"sparks": breeze(0, 4, 13)})),
                 draw(moved(still, 0, -0.5, sway=0.8, face="open", extra={"sparks": breeze(1.6, 14), "hem": 42})),
                 draw(replace(wide, extra=wide.extra | {"sparks": breeze(3.2, 26)})),
                 draw(replace(wide, sway=1.6, extra=wide.extra | {"hem": 38, "sparks": breeze(4.8, 38)}))])
    # Knocked off one foot, arms flung out.
    hurt = replace(IDLE, head=(13, 6), chest=(20, 23), hip=(16.5, 32), far_foot=(8, 43), near_foot=(20, GROUND), far_hand=(10, 27), near_hand=(26, 33), face="hurt", sway=-2.4, bend=(-1, -2, -2, 2),
                   extra={"far": ((2.4, 14), 1.6), "near": ((29.6, 45), 1.6), "sash": 7})
    rows.append([draw(hurt), draw(replace(moved(hurt, -1, 1, sway=-1.4), far_foot=(9, GROUND)))])
    # Both hooks crossed before him.
    guard = Pose(head=(13, 11), chest=(20, 28), hip=(20, 36), far_foot=(12, GROUND), near_foot=(26, GROUND), far_hand=(13, 34), near_hand=(5.6, 36), face="fierce", bend=(-3, -2, 2, 1), sway=-2,
                 extra={"far": ((3, 20), 1.2), "near": ((14, 19), -1.2), "hem": 45, "front": "far near", "sash": 6})
    clash = [(x, y, WHITE) for x, y in ((9, 27), (8, 26), (10, 26), (8, 28), (10, 28))] + [(x, y, "#fff6c4") for x, y in ((9, 23), (9, 24), (6, 27), (5, 27), (13, 30), (7, 24), (11, 24))]
    rows.append([draw(guard), draw(moved(guard, 0.4, 0.8, extra={"sparks": clash}))])
    # On one knee, leaning on a hook, his other hand at the compass.
    kneel = Pose(head=(8, 13), chest=(16, 30), hip=(17.5, 38), far_foot=(11, GROUND), near_foot=(24.5, GROUND), far_hand=(5.4, 33), near_hand=(14.4, 36), face="half", bend=(-3, 0, 2, 3), sway=-0.6,
                 extra={"far": ((4.6, 47), -1.2), "hem": 45, "sash": 6, "belt": hook((21, 37), (29, 45), 1.4)})
    rows.append([draw(replace(moved(kneel, 0, dy), head=(8, 13 + h), far_hand=kneel.far_hand, extra=kneel.extra)) for h, dy in ((0, 0), (1, 0), (1, 0.8), (0, 0.8))])
    rows.append([lying(0), lying(1)])
    # He flips a coin and never looks at the result.
    rest = replace(IDLE, far_hand=(6, 26), bend=(-1, -0.6, 3, 3), extra={"near": ((29, 13), 2.4)} | BELTED)
    rows.append([draw(moved(rest, 0, 1, extra={"before": coin("flat", 4, 21)})),
                 draw(replace(rest, far_hand=(5.4, 21), extra=rest.extra | {"before": coin("edge", 4, 9), "sparks": [(4, 15, "#fff6c4"), (4, 17, "#f8d970")]})),
                 draw(replace(rest, far_hand=(5.4, 21), face="wink", sway=0.6, extra=rest.extra | {"before": coin("face", 2, 2), "sparks": [(1, 1, WHITE)]})),
                 draw(replace(rest, far_hand=(6, 23), face="wink", sway=0.4))])
    return rows


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/corin/battle_corin_harbor.png")


if __name__ == "__main__":
    main()
