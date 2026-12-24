"""Caelen in battle. `pier` is the soaked look of b03 to b05: dark wet cloth, drips, no charm. `default` is
the look of the portrait: dry, with the charm on its cord."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

import palette
import pixel
import steady
import walker
from fighter import GROUND, Fighter, Pose, head
from rig import Point, add

RAMP = palette.RAMPS
INK: dict[str, str] = {}
CLOTH: dict[str, str] = {}


def wear(look: str) -> None:
    """Everything drawn from here on is in this look."""
    wet = "_wet" if look == "pier" else ""
    CLOTH.update({name: name + wet for name in ("hair_brown", "blue", "cream")}, look=look)
    INK.update(walker.colors(hair=CLOTH["hair_brown"], main=CLOTH["blue"], second=CLOTH["cream"], third="steel", wood="umber", glow="amber"))
    INK.update({"B": "#ecd9b4", "Y": "#3f7fc8", "K": "#c4615e", "T": RAMP["brass"][3], "C": RAMP["wood"][4], "D": RAMP["wood"][2]})


wear("pier")

HEAD = """
......e..ff.....
...e.eeffe.ee...
...eefffeffee...
..eefffeffeeeed.
.eefffefeeeeeed.
..efffeefeeeeeed
.eeffefeeeedeed.
.ebfebeefebeeed.
.ebbebbeebbdeed.
.bbbbbbbbbbeded.
.bbbbbbbbbbbdd..
.bbbbbbbaaabad..
.bbbbbbaBBBaad..
..bbbbbaBWBa....
...bbbbbaaa.....
.....aaa........
"""
SHIELD = """
......t......
....ttuts....
..ttunnmtss..
.tunnnnmmmss.
tunnrnnmrmmts
tunrnntmnrmts
tunnnntmnnmts
tunntuZstnmts
tuuutZZzsssts
tunntzZystmts
tunnntysnnmts
tunrnntmnrmts
tunnrnnmrmmts
.tunnnnmmmss.
.tunnnnmmmss.
..tunnnmmss..
..tunnnmmss..
...tunnmss...
....tunss....
.....tss.....
......s......
"""
GUARD = """
...oo..
..onnm.
.onnmmt
onnmmss
ttttsss
.onnmm.
.tttss.
"""
CHARM = """
.C.
DCD
.D.
"""
F = Fighter(INK)
F_DROP = RAMP["shallow"][3]


def sword(hilt: Point, tip: Point) -> list[np.ndarray]:
    dx, dy = tip[0] - hilt[0], tip[1] - hilt[1]
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    base = (hilt[0] + ux * 2.5, hilt[1] + uy * 2.5)
    return [
        F.limb([base, (tip[0] - ux * 2, tip[1] - uy * 2), tip], [2.6, 2.4, 1.0], "steel"),
        F.limb([(base[0] - uy * 2.6, base[1] + ux * 2.6), (base[0] + uy * 2.6, base[1] - ux * 2.6)], [1.7, 1.7], "brass", dark=0),
        F.limb([(hilt[0] - ux * 2.6, hilt[1] - uy * 2.6)], [2.0], "brass", dark=0),
    ]


def draw(p: Pose) -> np.ndarray:
    hx, hy = p.hip
    cx, cy = p.chest
    s = p.sway
    shield = p.extra.get("shield", (p.near_hand[0] - 6, p.near_hand[1] - 9))
    layers = []
    foot_y = p.extra.get("hem", hy + 12)
    cloak = [(cx - 4, cy - 1), (cx + 5, cy - 1.5), (cx + 9.5, cy + 5), (hx + 11.5 + s, foot_y - 5), (hx + 13 + s * 1.4, foot_y),
             (hx + 10.5 + s, foot_y - 1), (hx + 8.5 + s, foot_y + 2.4), (hx + 5 + s * 0.6, foot_y - 0.4), (hx + 1 + s * 0.4, foot_y + 2), (hx - 4, foot_y), (cx - 6.5, cy + 8)]
    layers.append(F.cloth(cloak, CLOTH["blue"], lit=1, dark=2,
                          folds=[((cx + 5, cy + 5), (hx + 6 + s, foot_y + 1)), ((cx + 8, cy + 6), (hx + 10.5 + s, foot_y)), ((cx + 1, cy + 6), (hx + 2 + s * 0.5, foot_y + 1))],
                          lights=[((cx + 7, cy + 4), (hx + 8.6 + s, foot_y - 1))]))
    layers += F.leg((hx - 2, hy + 1), p.far_foot, p.bend[0], "umber", "leather", 4.6, 0.5)
    layers += F.leg((hx + 2.6, hy + 1), p.near_foot, p.bend[1], "umber", "leather", 4.6, 0.5)
    blade = sword(*p.tool)
    far_arm = F.arm((cx - 4.5, cy + 3), p.far_hand, p.bend[2], CLOTH["cream"], "leather", "leather", 4.4)
    if not p.extra.get("sword_front"):
        layers += blade + far_arm
    # Tunic with its blue border, breastplate with a rising sun, belt and pouch.
    sway = s * 0.4
    skirt = [(hx - 4.4, hy - 3), (hx + 5, hy - 3), (hx + 6.6 + sway, hy + 5.6), (hx + 1 + sway, hy + 6.4), (hx + 0.4 + sway, hy + 3), (hx - 0.6 + sway, hy + 6.4), (hx - 5.8 + sway, hy + 5.6)]
    img = F.cloth(skirt, CLOTH["cream"], folds=[((hx + 3, hy), (hx + 4 + sway, hy + 6))])
    mask = img[..., 3] == 255
    yy = np.arange(48)[:, None]
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -2) & (yy > hy + 1), RAMP[CLOTH["blue"]][3])
    layers.append(img)
    layers.append(F.cloth([(cx - 4.6, cy), (cx + 5.4, cy), (hx + 4.8, hy - 2), (hx - 4.2, hy - 2)], CLOTH["cream"], line=False))
    layers.append(F.cloth([(cx - 5, cy), (cx + 5.6, cy), (cx + 5.2, cy + 6), (cx + 1, cy + 7.4), (cx - 4.6, cy + 6)], "leather", lit=1, dark=1))
    layers.append(F.dots([(cx - 3 + i, cy + 4 + (i in (0, 4)), RAMP["brass"][2 + (i == 2)]) for i in range(5)] + [(cx - 1, cy + 3, RAMP["brass"][3])]))
    layers.append(F.limb([(hx - 4.2, hy - 1.2), (hx + 4.8, hy - 1.0)], [1.9, 1.9], "leather", line=False, lit=0, dark=1))
    layers.append(F.dots([(hx - 1, hy - 2, RAMP["brass"][3]), (hx - 1, hy - 1, RAMP["brass"][2]), (hx, hy - 2, RAMP["brass"][2])]))
    layers.append(F.grid("lkk\nkkj\njjj", INK, hx - 4, hy))
    layers.append(F.grid(GUARD, INK, cx - 9, cy - 1))
    if p.extra.get("sword_front"):
        layers += blade + far_arm[-1:]
    near_arm = F.arm((cx + 5.4, cy + 3), p.near_hand, p.bend[3], CLOTH["blue"], "leather", "leather", 4.4)
    layers += near_arm
    collar = [(cx - 5.5, cy + 1.4), (cx - 4, cy - 2), (cx + 5, cy - 2.6), (cx + 7.6, cy + 2), (cx + 6.4, cy + 4), (cx + 1.6, cy + 3), (cx - 3, cy + 3.4)]
    layers.append(F.cloth(collar, CLOTH["blue"], folds=[((cx - 3, cy + 2), (cx + 4, cy + 1)), ((cx + 2, cy + 2), (cx + 6, cy + 1))], lights=[((cx - 3, cy), (cx + 3, cy - 1))]))
    layers.append(F.grid("ut\nts", INK, cx - 4, cy + 1))
    layers.append(F.grid("ut\nts", INK, cx + 2, cy + 1))
    if CLOTH["look"] == "default":  # the carved charm on its cord
        layers.append(F.dots([(cx - 1, cy + 3, RAMP["leather"][0]), (cx, cy + 4, RAMP["leather"][0])]))
        layers.append(F.grid(CHARM, INK, cx - 1, cy + 4))
    if shield and p.extra.get("shield_back"):
        layers.append(F.grid(head(HEAD, p.face), INK, *p.head))
        layers.append(F.grid(SHIELD, INK, *shield))
    else:
        if shield:
            layers.append(F.grid(SHIELD, INK, *shield))
        layers.append(F.grid(head(HEAD, p.face), INK, *p.head))
    out = pixel.stack(layers, palette.LINE_OF)
    sparks, drops = p.extra.get("sparks", []), p.extra.get("drops", [])
    if CLOTH["look"] == "default":  # nothing drips, and light never crosses his face
        drops = []
        sparks = [spot for spot in sparks if not (0 <= spot[0] - p.head[0] <= 11 and 6 <= spot[1] - p.head[1] <= 16)]
    pixel.over(out, F.dots(sparks + [(x, y, F_DROP) for x, y in drops]))
    return out


def slash(cx: float, cy: float, r: float, start: float, stop: float) -> list[tuple[float, float, str]]:
    """The bright trail of the blade, in degrees from straight up, counting toward the left."""
    out = []
    for i in range(60):
        t = i / 59
        a = np.radians(start + (stop - start) * t)
        for d, color in ((0, "#ffffff"), (1, "#e4ecf0"), (2, "#ffdf8a")):
            if d <= t * 2.6:
                out.append((cx - steady.sin(a) * (r - d), cy - steady.cos(a) * (r - d), color))
    return out


def ring(cx: float, cy: float, rx: float, ry: float, count: int) -> list[tuple[float, float, str]]:
    """A thin amber ring with motes on it."""
    out = []
    for i in range(count):
        a = 2 * np.pi * i / count
        out.append((cx + steady.cos(a) * rx, cy + steady.sin(a) * ry, ("#ffc764", "#fff6d2", "#f08c2a")[i % 3]))
    return out


def lying(breath: int) -> np.ndarray:
    """Fallen: face down on his cloak, the shield still upright behind him."""
    y = 38 + breath
    layers = [
        F.grid(SHIELD, INK, 19, 24),
        F.limb([(25, 41), (28, 43)], [4.6, 4.2], "umber"),
        F.limb([(27.6, 43), (29, 45)], [4, 3.6], "leather"),
        F.cloth([(10, y - 2), (16, y - 4), (22, y - 2), (27, y + 3), (29, GROUND - 1), (26, GROUND + 0.6), (22, GROUND - 0.6), (18, GROUND + 0.6), (10, GROUND + 0.6)], CLOTH["blue"],
                folds=[((14, y), (20, GROUND)), ((19, y - 1), (26, GROUND - 1))], lights=[((13, y - 2), (18, y - 3)), ((17, y), (23, GROUND - 2))], dark=2),
        F.grid(head(HEAD, "shut"), INK, 0, 30 + breath),
        F.limb([(13, 43), (9, 45)], [4, 3.6], CLOTH["cream"]),
        F.limb([(7, 45.4)], [3.4], "leather"),
    ]
    out = pixel.stack(layers, palette.LINE_OF)
    return out


def poses() -> list[list[np.ndarray]]:
    idle = Pose(head=(6, 2), chest=(14.5, 19), hip=(15, 30), far_foot=(10.5, GROUND), near_foot=(19.5, GROUND),
                far_hand=(6.5, 30), near_hand=(18, 30), tool=((6.5, 30), (2, 43)))
    drips = (((26, 44), (4, 20)), ((26, 46), (3, 23)), ((22, 45), (27, 40)), ((22, 46), (28, 43)))
    rows = [[draw(replace(idle, head=(6, 2 + h), chest=(14.5, 19 + c), near_hand=(18, 30 + c), sway=w, extra={"drops": d}))
             for (h, c, w), d in zip(((0, 0, 0), (0, 1, 0.4), (1, 1, 0.8), (1, 0, 0.4)), drips)]]
    ready = Pose(head=(6, 4), chest=(15, 21.5), hip=(17, 32), far_foot=(9, GROUND), near_foot=(23, GROUND), far_hand=(5, 27), near_hand=(14, 32), sway=0.6,
                 face="fierce", tool=((22, 17), (29, 5)), bend=(-2, -1, 2, 2))
    ready = replace(ready, far_hand=(23, 18), bend=(-2, -1, -3, 2))
    rows.append([draw(replace(ready, head=(6, 4 + d), chest=(15, 21.5 + d), near_hand=(14, 32 + d), sway=0.6 + w, far_hand=(23, 18 + d), tool=((23, 18 + d), (29, 5 + d)), extra={"drops": e}))
                 for d, w, e in ((0, 0, ((27, 44),)), (1, 0.5, ((27, 46),)), (1, 1, ((24, 45),)), (0, 0.5, ((24, 46),)))])
    front = {"sword_front": True, "shield": (15, 24)}
    rows.append([
        draw(replace(ready, head=(9, 4), chest=(18, 21.5), hip=(18, 32), far_foot=(11, GROUND), far_hand=(25, 15), tool=((25, 15), (29, 2)), near_hand=(15, 31), sway=-1)),
        draw(replace(ready, head=(5, 5), chest=(13.5, 22), hip=(15.5, 32), far_foot=(7, GROUND), far_hand=(6, 20), near_hand=(21, 32), tool=((6, 20), (2, 6)), face="call", sway=1.5,
                     extra=front | {"sparks": slash(15, 21, 18, -48, 34)})),
        draw(replace(ready, head=(4, 7), chest=(12.5, 24), hip=(15.5, 33), far_foot=(6, GROUND), near_foot=(24, GROUND), far_hand=(6, 36), near_hand=(21, 33), tool=((7, 36), (1, 45)), face="call", sway=2.4,
                     extra=front | {"shield": (16, 25), "sparks": slash(17, 28, 16, 30, 118)})),
        draw(replace(ready, head=(5, 5), chest=(14, 22), sway=1.4, far_hand=(6, 32), tool=((6, 32), (2, 44)), extra={"drops": ((27, 45),)})),
    ])
    raise_it = replace(ready, face="call", far_hand=(24, 30), tool=((24, 30), (28, 42)), near_hand=(10, 25), bend=(-2, -1, -2, 1))
    rows.append([
        draw(replace(ready, face="shut", near_hand=(13, 33), extra={"sparks": ring(13.5, 34, 9, 3, 14)})),
        draw(replace(raise_it, near_hand=(11, 29), extra={"shield": (4, 20), "shield_back": True, "sparks": ring(10, 30, 11, 5, 22)})),
        draw(replace(raise_it, head=(8, 4), extra={"shield": (2, 15), "shield_back": True, "sparks": ring(8.5, 24, 8, 12, 30) + ring(8.5, 24, 5, 7, 18)})),
        draw(replace(raise_it, head=(8, 3), chest=(15.5, 21), sway=2, extra={"shield": (2, 14), "shield_back": True, "sparks": ring(8.5, 23, 11, 15, 44) + ring(8.5, 23, 7, 10, 26)})),
    ])
    rows.append([
        draw(replace(idle, head=(11, 3), chest=(18, 20), hip=(16.5, 31), face="hurt", far_hand=(9, 27), tool=((9, 27), (2, 35)), near_hand=(22, 29), sway=-2, extra={"drops": ((4, 14), (29, 12), (2, 22))})),
        draw(replace(idle, head=(10, 4), chest=(17, 21), hip=(16, 31), face="hurt", far_hand=(8, 29), tool=((8, 29), (2, 40)), near_hand=(21, 30), sway=-1, extra={"drops": ((3, 18), (30, 16))})),
    ])
    guard = Pose(head=(10, 12), chest=(18, 29), hip=(18, 37), far_foot=(10, GROUND), near_foot=(24, GROUND), face="fierce", far_hand=(25, 34), near_hand=(11, 35),
                 tool=((25, 34), (30, 23)), bend=(-3, -2, -2, 2), sway=-0.6, extra={"shield": (2, 24), "shield_back": True, "hem": 45})
    rows.append([draw(guard), draw(replace(guard, head=(10, 13), chest=(18, 30), extra=guard.extra | {"sparks": [(8, 33, "#ffffff"), (5, 29, "#fff6d2"), (12, 38, "#fff6d2")]}))])
    kneel = Pose(head=(8, 14), chest=(16, 31), hip=(17, 38), far_foot=(10, GROUND), near_foot=(24, GROUND), face="half", far_hand=(5.5, 37), near_hand=(17, 38), sway=-0.6,
                 tool=((5.5, 31), (5.5, GROUND)), bend=(-3, 0, 2, 2), extra={"shield": (13, 27), "hem": 45})
    kneel = replace(kneel, far_hand=(5.5, 31))
    rows.append([draw(replace(kneel, head=(8, 14 + h), chest=(16, 31 + c), extra=kneel.extra | {"drops": d}))
                 for h, c, d in ((0, 0, ()), (1, 0, ((9, 32),)), (1, 1, ((9, 36),)), (0, 1, ((9, 41),)))])
    rows.append([lying(0), lying(1)])
    cheer = replace(idle, face="glad", far_hand=(7, 17), tool=((7, 17), (4, 3)), near_hand=(19, 30), bend=(-1, -1, 2, 2))
    rows.append([
        draw(replace(idle, head=(6, 4), chest=(14.5, 21), hip=(15, 31), face="glad")),
        draw(replace(cheer, sway=1)),
        draw(replace(cheer, sway=1.6, extra={"sparks": [(3, 2, "#ffffff"), (1, 2, "#e4ecf0"), (5, 2, "#e4ecf0"), (3, 0, "#e4ecf0"), (3, 4, "#e4ecf0")]})),
        draw(replace(cheer, head=(6, 3), chest=(14.5, 20), sway=0.6, extra={"drops": ((26, 45),)})),
    ])
    return rows


def main() -> None:
    for look in ("pier", "default"):
        wear(look)
        pixel.save(pixel.sheet(poses(), 4), f"characters/caelen/battle_caelen_{look}.png")


if __name__ == "__main__":
    main()
