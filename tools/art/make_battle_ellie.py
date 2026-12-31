"""Ellie in battle."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

import palette
import pixel
import steady
import walker
from fighter import GROUND, Fighter, Pose, head
from rig import add

INK = walker.colors(hair="hair_honey", main="green", second="cream") | {"Y": "#b07a2c", "K": "#e8737a", "T": palette.RAMPS["brass"][3]}
RAMP = palette.RAMPS

HEAD = """
......efffee....
....eeffffeeee..
...effffeefeeed.
..effffeefeeedd.
.eeffeeefeeeeed.
.hihhihihhihhidd
.effeefeefeeeedd
.efbfebefebfeed.
.fbbbbebbbbfeed.
.fbbbbbbbbbeded.
.bbbbbbbbbbeed..
.bbbbbbbbbbeed..
..cbabbbabbfd...
..bbbbbbbbaed...
...bbbbbbaad....
.....aaa........
"""
LANTERN = """
....hi.ii
..hhi.ih.
.hh.hhi..
vv.s.h...
v.zzzv...
vyzZzyv..
vyzzzyw..
.vyyywv..
..vvw....
"""
SATCHEL = """
.rrrq.
rrRrqp
qqqtqp
pqTqqp
.pppp.
"""
BROOCH = """
.tT.
ttut
stts
.ss.
"""
F = Fighter(INK)
NECK: list[str] = []  # what she wears on a cord from b14 on: see make_battle_ellie_charm.py


def draw(p: Pose) -> np.ndarray:
    hx, hy = p.hip
    cx, cy = p.chest
    head_x, head_y = p.head
    s = p.sway
    layers = []
    # Ponytail, blown back from a green tie.
    tie = (head_x + 12.5, head_y + 9.5)
    layers.append(F.limb([tie, add(tie, 3.0 + s * 0.4, 2.0), add(tie, 5.0 + s, 5.5), add(tie, 4.4 + s * 1.5, 9.5)], [3.2, 5.0, 4.4, 1.6], "hair_honey", lit=1, dark=1))
    layers.append(F.dots([(tie[0], tie[1] + d, RAMP["green"][3 if d else 2]) for d in (-1, 0, 1)]))
    # Staff and the arm that holds it, on the far side.
    foot, top = p.tool
    staff = [F.limb([foot, top], [2.0, 2.0], "wood", lit=0, dark=1), F.grid(LANTERN, INK, top[0] - 4, top[1] - 8)]
    in_front = p.extra.get("in_front")
    if not in_front:
        layers += staff
    layers += F.leg((hx - 2, hy + 2), p.far_foot, p.bend[0], "green", "leather")
    layers += F.leg((hx + 2.4, hy + 2), p.near_foot, p.bend[1], "green", "leather")
    far_arm = F.arm((cx - 4.5, cy + 2), p.far_hand, p.bend[2], "cream", "leather")
    layers += far_arm
    # Underdress, tunic and its gold hem.
    sway = s * 0.5
    under = [(hx - 4, hy - 2), (hx + 5, hy - 2), (hx + 8 + sway, hy + 7.4), (hx + 4 + sway, hy + 8.6), (hx - 3 + sway, hy + 8.6), (hx - 7 + sway, hy + 7.4)]
    layers.append(F.cloth(under, "cream", folds=[((hx - 2, hy), (hx - 3 + sway, hy + 9)), ((hx + 3, hy), (hx + 4 + sway, hy + 9))]))
    tunic = [(hx - 4, hy - 2), (hx + 5, hy - 2), (hx + 7.6 + sway, hy + 5.4), (hx + 1.5 + sway, hy + 6.4), (hx + 0.5 + sway, hy + 4), (hx - 0.5 + sway, hy + 6.4), (hx - 6.6 + sway, hy + 5.4)]
    img = F.cloth(tunic, "green", folds=[((hx + 4, hy), (hx + 5 + sway, hy + 7)), ((hx + 0.5, hy), (hx + 0.5 + sway, hy + 5))],
                  lights=[((hx - 2, hy), (hx - 3.5 + sway, hy + 5))], lit=1, dark=2)
    mask = img[..., 3] == 255
    hem = mask & ~pixel.shift(mask, 0, -1) & (np.arange(48)[:, None] > hy + 2)
    pixel.paint(img, hem, RAMP["brass"][2])
    layers.append(img)
    body = [(cx - 4, cy), (cx + 5, cy), (hx + 4.6, hy - 1), (hx - 3.6, hy - 1)]
    layers.append(F.cloth(body, "green", folds=[((cx + 2, cy), (hx + 1, hy))], line=False, lit=1, dark=2))
    layers.append(F.limb([(hx - 3.4, hy - 1.5), (hx + 4.4, hy - 1.2)], [2.4, 2.4], "green", line=False, lit=1, dark=0))
    layers.append(F.limb([(hx - 3.6, hy + 0.2), (hx + 4.6, hy + 0.4)], [1.4, 1.4], "leather", line=False, lit=0, dark=0))
    layers.append(F.dots([(hx - 1, hy + 2, RAMP["cream"][3]), (hx - 1, hy + 1, RAMP["leather"][3])]))
    layers.append(F.limb([(cx - 3, cy + 2), (hx + 3, hy - 1)], [1.6, 1.6], "leather", line=False, lit=0, dark=0))
    layers.append(F.grid(SATCHEL, INK, hx + 3.4 + sway * 0.4, hy))
    # Shawl over both shoulders, one end hanging, and the compass brooch on her left.
    shawl = [(cx - 5.5, cy + 1), (cx - 2, cy - 2.4), (cx + 4, cy - 2.4), (cx + 7.4, cy + 1), (cx + 8 + s * 0.4, cy + 4.6), (cx + 4, cy + 5),
             (cx + 2.4, cy + 8.4), (cx + 0.6, cy + 5), (cx - 3, cy + 5.4), (cx - 6, cy + 4)]
    near_arm = F.arm((cx + 5, cy + 2.6), p.near_hand, p.bend[3], "cream", "leather")
    layers += near_arm
    layers.append(F.cloth(shawl, "cream", folds=[((cx - 4, cy + 3), (cx + 1, cy + 2)), ((cx + 2, cy + 4), (cx + 7, cy + 2)), ((cx - 2, cy), (cx + 2, cy + 1))], lit=1, dark=1))
    layers.append(F.grid(BROOCH, INK, cx + 0.5, cy))
    if NECK:
        layers += cord(cx, cy)
    layers.append(F.grid(head(HEAD, p.face), INK, head_x, head_y))
    if in_front:  # both hands on the staff, before the body
        layers += staff + [far_arm[-1], near_arm[-1]]
    out = pixel.stack(layers, palette.LINE_OF)
    pixel.over(out, F.dots(p.extra.get("sparks", [])))
    return out


def cord(cx: float, cy: float) -> list[np.ndarray]:
    """The cord around her neck and what hangs on it, on the side away from the compass."""
    return [F.limb([(cx - 3.6, cy - 1), (cx - 2.4, cy + 2.4), (cx - 0.4, cy - 0.6)], [1.1, 1.1, 1.1], "leather", line=False, lit=0, dark=0), *(F.grid(rows, INK, cx - 4, cy + 2) for rows in NECK)]


BLUEBIRD = """
..nn..
.nXno.
knnnoo
.uunoo
.uuu.o
..q...
"""
BIRD_INK = {"n": "#3f93d6", "o": "#24598f", "X": "#2f1b2e", "k": "#3a2a30", "u": "#f3ede0", "q": "#a5703a"}


def spark(x: float, y: float, size: int = 0) -> list[tuple[float, float, str]]:
    """A mote of her yellow-green light. Larger ones have four short arms."""
    if not size:
        return [(x, y, "#e6f58a")]
    return [(x, y, "#fdffd8")] + [(x + dx, y + dy, "#b6e65c") for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]


def ribbon(phase: float, height: float) -> list[tuple[float, float, str]]:
    """The ribbon of light that climbs around her while she calls. It is hidden where it passes behind."""
    out = []
    for i in range(70):
        t = i / 69
        a = t * 8.0 + phase
        x, y = 16 + steady.sin(a) * (13 - 7 * t), 45 - t * height
        if steady.cos(a) > -0.2 and not (9 < x < 21 and 12 < y < 23):  # never across her face
            out += [(x, y + 1, "#8fce4a"), (x, y, "#fdffd8" if steady.sin(a) < 0 else "#e6f58a")]
    return sorted(out, key=lambda dot: dot[2] != "#8fce4a")


def halo(x: float, y: float, r: float) -> list[tuple[float, float, str]]:
    """Short rays around the lantern, except where her face and the staff are."""
    out = []
    for k in range(3, 8):
        a = k * np.pi / 4
        for d in (0, 1) if k % 2 else (0, 1, 2):
            out.append((x + steady.cos(a) * (r + d), y + steady.sin(a) * (r + d), "#e0ffec" if d == 0 else "#7cf2b4"))
    return out


def swing(cx: float, cy: float, r: float, start: float, stop: float) -> list[tuple[float, float, str]]:
    """The bright trail a fast weapon leaves, in degrees from straight up, counting toward the left."""
    out = []
    for i in range(48):
        t = i / 47
        a = np.radians(start + (stop - start) * t)
        for d, color in ((0, "#fdffd8"), (1, "#b6f0c0"), (2, "#7cf2b4")):
            if d <= t * 2.6:
                out.append((cx - steady.sin(a) * (r - d), cy - steady.cos(a) * (r - d), color))
    return out


def lying(breath: int) -> np.ndarray:
    """Fallen: on her side, head to the left, staff on the sand in front of her."""
    y = 40 + breath
    layers = [
        F.limb([(14, 37), (28, 38)], [2, 2], "wood", lit=0),
        F.grid(LANTERN, INK, 23, 30),
        F.limb([(12, 33 + breath), (19, 31 + breath), (24, 35 + breath)], [4, 5, 2], "hair_honey"),
        F.limb([(24, 41), (28, 43.5)], [4.4, 4], "leather"),
        F.limb([(28.5, 43), (29, 45)], [3.6, 3.4], "leather"),
        F.cloth([(17, y - 3), (26, y - 2.5), (27, GROUND), (17, GROUND + 0.5)], "cream"),
        F.cloth([(16, y - 3.4), (24.5, y - 3), (25, GROUND - 1), (16, GROUND)], "green", folds=[((18, y), (24, y + 1))], lights=[((17, y - 2), (23, y - 1.6))]),
        F.cloth([(12, y - 4), (17, y - 4.6), (20, y - 1), (18, GROUND), (12, GROUND + 0.5)], "cream", folds=[((14, y), (18, y + 1)), ((13, y + 3), (17, y + 3))]),
        F.grid(BROOCH, INK, 14, y),
        *(F.grid(rows, INK, 10, y) for rows in NECK),
        F.grid(head(HEAD, "shut"), INK, 1, 30 + breath),
        F.limb([(13, 44), (8, 45.4)], [3.6, 3.2], "cream"),
        F.limb([(6.6, 45.6), (6.6, 45.6)], [3, 3], "skin"),
    ]
    return pixel.stack(layers, palette.LINE_OF)


def poses() -> list[list[np.ndarray]]:
    idle = Pose(head=(9, 7), chest=(17.5, 24), hip=(17.5, 32), far_foot=(13.5, GROUND), near_foot=(20.5, GROUND),
                far_hand=(8, 30), near_hand=(20, 34.5), tool=((6.5, GROUND), (7, 13)))
    held = {"in_front": True}
    ready = Pose(head=(8, 9), chest=(17, 26), hip=(18, 33.5), far_foot=(11, GROUND), near_foot=(23, GROUND), face="fierce", sway=2,
                 far_hand=(9, 29), near_hand=(18, 34), tool=((25, 39), (5, 19)), extra=held)
    rows = [[draw(replace(idle, head=(9, 7 + h), chest=(17.5, 24 + c), sway=w)) for h, c, w in ((0, 0, 0), (0, 1, 1), (1, 1, 2), (1, 0, 1))]]
    rows.append([draw(replace(ready, head=(8, 9 + d), chest=(17, 26 + d), sway=2 + w, far_hand=(9, 28.6 + d), near_hand=(18, 34.4 + d), tool=((25, 39 + d), (5, 19 + d))))
                 for d, w in ((0, 0), (1, 1), (1, 2), (0, 1))])
    rows.append([
        draw(replace(ready, head=(9, 9), chest=(18.5, 26), hip=(18.5, 33.5), sway=-1, far_hand=(18, 26), near_hand=(23, 21), bend=(-1, -1, -1, 2), tool=((13, 33), (26, 12)))),
        draw(replace(ready, head=(7, 8), chest=(16, 25), hip=(17, 33), far_foot=(9, GROUND), face="call", sway=3, far_hand=(6.6, 25), near_hand=(8.4, 32), tool=((9.5, 37), (4.5, 14)),
                     extra=held | {"sparks": swing(17, 27, 22, -40, 30)})),  # the staff passes in front of her, never across her eyes
        draw(replace(ready, head=(5, 11), chest=(14.5, 28), hip=(16.5, 34), far_foot=(7.5, GROUND), near_foot=(24, GROUND), face="call", sway=5, far_hand=(8, 35), near_hand=(16, 32), tool=((26, 27), (4.5, 38)),
                     extra=held | {"sparks": swing(18, 32, 18, 35, 95) + spark(2, 25) + spark(10, 41, 1)})),
        draw(replace(ready, sway=1)),
    ])
    reach = replace(idle, face="call", far_hand=(8, 26), near_hand=(5, 26), tool=((6.5, 44), (7, 12)), bend=(-1, -1, 2, 1), sway=3)
    rows.append([
        draw(replace(idle, face="shut", head=(9, 9), chest=(17.5, 25), near_hand=(13, 31), sway=1, extra={"sparks": ribbon(4.4, 14)})),
        draw(replace(reach, near_hand=(8, 30), extra={"sparks": ribbon(5.4, 26)})),
        draw(replace(reach, head=(9, 6), chest=(17.5, 23), sway=2.6, extra={"sparks": ribbon(6.6, 36) + halo(7, 9, 5) + spark(17, 3, 1) + spark(28, 14)})),
        draw(replace(reach, head=(9, 6), chest=(17.5, 23), sway=3.4, extra={"sparks": ribbon(7.8, 42) + halo(7, 9, 6) + spark(21, 3, 1) + spark(29, 9, 1) + spark(2, 20)})),
    ])
    rows.append([
        draw(replace(idle, head=(13, 8), chest=(20, 25), hip=(18.5, 33), face="hurt", sway=-3, far_hand=(11, 27), near_hand=(26, 30), tool=((8, 45), (12, 13)))),
        draw(replace(idle, head=(12, 9), chest=(19, 26), hip=(18, 33.5), face="hurt", sway=-1, far_hand=(10, 29), near_hand=(25, 32), tool=((7, 46), (10, 14)))),
    ])
    guard = Pose(head=(10, 12), chest=(18, 29), hip=(18.5, 36), far_foot=(12, GROUND), near_foot=(23, GROUND), face="fierce", sway=1,
                 far_hand=(8, 25), near_hand=(9, 35), tool=((8, 45), (8, 14)), bend=(-2, -2, 2, 3))
    rows.append([draw(guard), draw(replace(guard, head=(10, 13), chest=(18, 30), sway=2))])
    kneel = Pose(head=(7, 17), chest=(16.5, 34), hip=(18.5, 39), far_foot=(11, GROUND), near_foot=(25, GROUND), face="half", sway=0,
                 far_hand=(7, 32), near_hand=(16, 42), tool=((6, GROUND), (6, 19)), bend=(-3, 0, 2, 2))
    rows.append([draw(replace(kneel, head=(7, 17 + h), chest=(16.5, 34 + c))) for h, c in ((0, 0), (1, 0), (1, 1), (0, 1))])
    rows.append([lying(0), lying(1)])
    cheer = replace(idle, face="glad", far_hand=(9, 20), near_hand=(25, 20), tool=((9, 36), (8, 12)), bend=(-1, -1, 2, -2))
    rows.append([
        draw(replace(idle, face="glad", head=(9, 9), chest=(17.5, 26), hip=(17.5, 33), sway=1)),
        draw(replace(cheer, head=(9, 6), chest=(17.5, 23), hip=(17.5, 31), sway=-1)),
        with_bird(draw(cheer), 23, 10),
        with_bird(draw(replace(cheer, head=(9, 8), chest=(17.5, 25), sway=1, near_hand=(25, 21))), 23, 11),
    ])
    return rows


def with_bird(img: np.ndarray, x: int, y: int) -> np.ndarray:
    pixel.over(img, pixel.outline(F.grid(BLUEBIRD, BIRD_INK, x, y, line=False), {}))
    return img


def main() -> None:
    pixel.save(pixel.sheet(poses(), 4), "characters/ellie/battle_ellie_default.png")


if __name__ == "__main__":
    main()
