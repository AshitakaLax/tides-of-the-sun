"""Corin's special animations on the map, facing left. The last frame of each stays on the screen.

`toss_compass_chain` throws to the left, where Ellie stands. For `lean_on_post` something solid must stand right behind
him, on his right in the picture: his back meets it at the right edge of the 24 pixels.
Coordinates are those of the 16x24 map frame, which lies at (4, 8) of the 24x32 frame.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_corin import BODY, FLUKE, HEAD, HEM, INK, LEGS, SIDE_ARM
from posing import Spot, Stage, lean, save

RAMP = palette.RAMPS
BRASS, STEEL = RAMP["brass"], RAMP["steel"]
C = Stage(24, 32, INK, (4, 8))
STAND, WIDE = LEGS["side"][0], LEGS["side"][1]
Point = tuple[float, float]

OPEN = HEAD["left"]
SMILE = OPEN.replace("....bbbbbb.d....", "....bbMbbb.d....").replace(".....Mbbb.......", "....bMbbb.......")
WINK = SMILE.replace("...bXbbbabeeed..", "...bbbbbabeeed..").replace("...bGbbbbadd.d..", "...XXbbbbadd.d..")
FOOT_UP = """
.....wwwv.......
.....wwwwwv.....
.....rrq.wwqq...
.....qqp..rqp...
....rqqp...p....
"""
FOLDED = """
.ihhhhg.
bnohhhhg
qhhhnobb
.gggggg.
"""
# The chain hanging from a finger, in a fist, whirling through the air, and stretched out in flight.
LINK = dict(zip("234", BRASS[1:])) | {"5": BRASS[4], "o": "#010203"}  # o is the open middle
CHAIN = {"hang": "..5..\n.4o3.\n.2o4.\n3ooo2\n4ooo3\n.3o2.\n..5..", "fist": ".45.\n3oo2\n.24.", "air": "..454.\n.3ooo2\n4oooo5\n2ooo3.\n.542..", "flat": ".4532\n3ooo4\n.243."}


def arm(*points: Point, far: bool = False) -> list[np.ndarray]:
    """Sleeve, teal cuff and hand along two or three joints."""
    spots = [(x + 4.5, y + 8.5) for x, y in points]
    (ax, ay), (bx, by) = spots[-2:]
    n = math.hypot(bx - ax, by - ay)
    wrist = (bx - (bx - ax) / n * 1.8, by - (by - ay) / n * 1.8)
    sleeve = C.tone(C.limb_mask([*spots[:-1], wrist], [2.8] * len(spots)), RAMP["harbor_coat"], lit=0 if far else 1)
    if far:
        pixel.paint(sleeve, sleeve[..., 3] == 255, RAMP["harbor_coat"][1])
    hand = C.limb_mask([spots[-1]], [2.2])
    img = pixel.new(24, 32)
    pixel.paint(img, hand, RAMP["skin"][1 if far else 2])
    cuff = C.dots([(wrist[0] - 0.5, wrist[1] - 0.5, RAMP["harbor_teal"][2]), (wrist[0] - 0.5 - (by - ay) / n, wrist[1] - 0.5 + (bx - ax) / n, RAMP["harbor_teal"][3])])
    return [C.layer(sleeve), cuff, C.layer(img)]


def blade(hand: Point, tip: Point, bow: float = 1.6) -> list[np.ndarray]:
    """A small hook: a curved blade, one pixel of barb on its back, a brass guard."""
    (x0, y0), (x1, y1) = (hand[0] + 4.5, hand[1] + 8.5), (tip[0] + 4.5, tip[1] + 8.5)
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    at = lambda u, v: (x0 + ux * u - uy * v, y0 + uy * u + ux * v)
    sign = 1 if bow > 0 else -1
    barb = at(n * 0.62, bow - sign * 2.4)
    return [C.limb([at(1.8, 0), at(n * 0.6, bow), at(n, 0)], [1.9, 2.0, 1.1], "steel"), C.dots([(barb[0] - 0.5, barb[1] - 0.5, STEEL[2])]),
            C.dots([(at(1.8, v)[0] - 0.5, at(1.8, v)[1] - 0.5, BRASS[2 + (v < 0)]) for v in (-1.2, 0, 1.2)] + [(at(-1.6, 0)[0] - 0.5, at(-1.6, 0)[1] - 0.5, BRASS[3])])]


def corin(face: str = OPEN, head: Point = (0, 0), body: Point = (0, 0), legs: str = STAND, hem: int = 0, arms: list[np.ndarray] | None = None, far: list[np.ndarray] | None = None,
          belted: bool = True, lean_by: float = 0, chain: tuple[str, float, float] | None = None, under: list[Spot] | None = None, over: list[Spot] | None = None) -> np.ndarray:
    """`belted` hooks hang at his belt. `under` is drawn behind him and has no outline, like `over`."""
    dx, dy = body
    upper = [C.part(HEM["left"][hem], dx, 20 + dy)]
    if belted:
        upper.append(pixel.move(C.part("\n".join(row[::-1] for row in FLUKE.strip("\n").split("\n"))), round(11 + dx), round(15 + dy)))
    middle = [C.foot(legs)]
    top = [*(far or []), C.part(BODY["left"], dx, 11 + dy), *(arms if arms is not None else [C.part(SIDE_ARM, 7 + dx, 12 + dy, line=True)]), C.part(face, head[0], 1 + head[1], line=True)]
    if lean_by:
        upper, top = ([lean(layer, lean_by, 30) for layer in part] for part in (upper, top))
    out = C.stack(upper + middle + top, over)
    if chain:
        img = pixel.new(24, 32)
        pixel.grid(img, round(chain[1] + 4), round(chain[2] + 8), CHAIN[chain[0]], LINK)
        img = pixel.outline(img, palette.LINE_OF)
        img[(img[..., :3] == pixel.rgb(LINK["o"])).all(axis=2)] = 0
        pixel.over(out, img)
    if under:
        back = C.dots(under)
        pixel.over(back, out)
        return back
    return out


def toss_compass_chain() -> list[np.ndarray]:
    """A spare chain out of his pocket, exactly like his own. He throws it as if it were nothing."""
    glint = [(8, 21, BRASS[3]), (9, 21, BRASS[4]), (8, 22, BRASS[2]), (9, 22, BRASS[3])]
    return [
        corin(arms=arm((8, 13), (9.4, 16), (7, 18))),
        corin(SMILE, arms=arm((8, 13), (5, 14.6), (0.6, 10)), chain=("hang", -2, 11)),
        corin(SMILE, head=(1, 0), body=(1, 0), legs=WIDE, hem=1, arms=arm((9, 13), (11.4, 16), (14, 17.6)), chain=("fist", 13, 19)),
        corin(SMILE, head=(-1, 0), body=(-1, 0), legs=WIDE, hem=2, arms=arm((7, 13), (3, 14.6), (-0.8, 10)), chain=("air", -3, 2)),
        corin(SMILE, head=(-1, 0), body=(-1, 0), legs=WIDE, hem=1, arms=arm((7, 13), (3, 14), (-0.8, 11)), chain=("flat", -3, -4)),
        corin(WINK, arms=arm((8, 13), (9.6, 16.4), (6, 16.4)), over=glint),
    ]


def lean_on_post() -> list[np.ndarray]:
    """One foot up, arms folded, all the time in the world."""
    fold = [C.part(FOLDED, 4, 14, line=True)]
    rest = dict(legs=FOOT_UP, arms=fold, lean_by=0.2)
    return [
        corin(),
        corin(head=(1, 0), body=(1, 0), legs=WIDE, hem=1, arms=arm((9, 13), (10, 16), (8, 19))),
        corin(lean_by=0.12, arms=arm((8, 13), (9, 16.4), (5.6, 16)), hem=1),
        corin(SMILE, **rest, head=(0, 1), body=(0, 1)),
        corin(WINK, **rest),
        corin(SMILE, **rest),
    ]


def whirl(x: float, y: float, r: float, turn: float) -> list[Spot]:
    """The path of a spinning blade: two bright arcs."""
    out = []
    for side in (0, math.pi):
        for k in range(int(r * 2.4)):
            a = turn + side + k / (r * 1.05)
            out.append((x + 4 + steady.cos(a) * r, y + 8 + steady.sin(a) * r, STEEL[4 if k < r else 3 if k < r * 1.7 else 2]))
    return out


def twirl_hooks() -> list[np.ndarray]:
    """Out of the belt, around twice, one over the shoulder. Nobody asked him to."""
    near, far = ((8, 13), (5, 16), (1, 17)), ((7, 13), (10.6, 15), (14, 14.6))
    return [
        corin(arms=arm((8, 13), (11, 15.4), (13, 16)), hem=1),
        corin(SMILE, belted=False, legs=WIDE, hem=2, far=blade((14, 14.6), (17.6, 7), 1.4) + arm(*far, far=True), arms=blade((1.4, 14), (-2.6, 21), 1.4) + arm((8, 13), (4.6, 16), (1.4, 14))),
        corin(SMILE, belted=False, legs=WIDE, hem=1, far=blade((14, 14.6), (17.6, 18.6), 1) + arm(*far, far=True), arms=blade((1, 17), (-3, 14), 1) + arm(*near), over=whirl(1, 17, 5, 0.2), under=whirl(14, 14.6, 5, 1.2)),
        corin(SMILE, belted=False, legs=WIDE, hem=2, far=blade((14, 14.6), (11, 20), 1) + arm(*far, far=True), arms=blade((1, 17), (3, 22.6), 1) + arm(*near), over=whirl(1, 17, 5, 1.8), under=whirl(14, 14.6, 5, 2.8)),
        corin(SMILE, head=(0, 1), body=(0, 1), belted=False, legs=WIDE, hem=1, far=arm((6, 14), (3, 15), (1, 17)) + blade((1, 17), (-3, 21), -1.4), arms=blade((11, 15), (16, 8), 1.4) + arm((8, 14), (10, 17), (11, 15))),
        corin(WINK, belted=False, far=blade((2, 17), (-1, 22.4), 1.2) + arm((6, 13), (4, 15), (2, 17)), arms=blade((11.4, 15), (16.4, 7), 1.6) + arm((8, 13), (10, 16.6), (11.4, 15))),
    ]


def main() -> None:
    save("corin", [("toss_compass_chain", toss_compass_chain()), ("lean_on_post", lean_on_post()), ("twirl_hooks", twirl_hooks())])


if __name__ == "__main__":
    main()
