"""Admiral Varek's special animations on the map: 32x40. He stands to the left of whoever he talks to, so all of them
face RIGHT, unlike those of the crew. The last frame of each stays on the screen.

Coordinates are those of his 24x32 map frame, which lies at (4, 8) of the 32x40 frame. In `hold_out_hand` the palm ends
at the right edge of the frame, 14 pixels above the ground: there Corin's `take_vareks_hand` meets it.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_battle_varek import ring
from make_varek import ARM, BODY, COLLAR, EPAULET_SIDE, GOLD, HEAD, HILT, INK, LEGS, RED, SKIRT, turned
from posing import Spot, Stage, lean, save

W, H = 32, 40
R = palette.RAMPS
PLATE, STEEL = R["varek_plate"], R["varek_blade"]
V = Stage(W, H, INK, (4, 8))
STAND, WIDE = LEGS["side"][0], LEGS["side"][1]
Point = tuple[float, float]

SHUT = HEAD["right"].replace("....deeefefabbXWb.......", "....deeefefabbbbb.......").replace("....deedeebbabXbbb......", "....deedeebbabXXbb......")
DOWN = HEAD["right"].replace("....deeefefabbXWb.......", "....deeefefabbbbb.......").replace("....deedeebbabXbbb......", "....deedeebbabXWbb......")
WATCH = {"open": "opqo\nqCCp\nqC5p\noppo", "closing": "....\noqqo\nqCCp\noppo", "shut": "....\n.op.\noQqo\n.po."}


def arm(*points: Point, palm: str = "fist", far: bool = False) -> list[np.ndarray]:
    """Black sleeve, brass and iron from the elbow on, and a hand with red light in it. `palm` is fist, open or none."""
    spots = [(x + 4.5, y + 8.5) for x, y in points]
    (ax, ay), (bx, by) = spots[-2:]
    n = float(steady.hypot(bx - ax, by - ay))
    ux, uy = (bx - ax) / n, (by - ay) / n
    sleeve = V.tone(V.limb_mask([*spots[:-1], (ax + ux * n * 0.3, ay + uy * n * 0.3)], [3.4] * len(spots)), R["varek_coat"], lit=0 if far else 1)
    iron = V.tone(V.limb_mask([(ax + ux * n * 0.34, ay + uy * n * 0.34), (bx - ux * 1.4, by - uy * 1.4)], [3.8, 3.4]), PLATE)
    solid = iron[..., 3] == 255
    pixel.paint(iron, solid & V.limb_mask([(ax + ux * n * 0.26, ay + uy * n * 0.26)], [3.8]), GOLD[2])
    hand = V.tone(V.limb_mask([(bx, by)], [3.2]), PLATE)
    solid = hand[..., 3] == 255
    pixel.paint(hand, solid & ~pixel.shift(solid, 0, -1), RED[2])
    layers = [V.layer(sleeve), V.layer(iron), V.layer(hand)]
    x, y = math.floor(bx), math.floor(by)
    if palm == "fist":
        layers.append(V.dots([(x, y, RED[3]), (x - 1, y - 1, PLATE[4])]))
    elif palm == "open":  # flat, palm up, the fingers a little curled
        layers.append(V.layer(V.dots([(x - 1, y, PLATE[2]), (x, y, PLATE[2]), (x + 1, y, PLATE[3]), (x + 2, y, PLATE[3]), (x + 3, y, PLATE[2]), (x + 3, y - 1, PLATE[4]), (x - 1, y - 2, PLATE[3]),
                                      (x - 1, y + 1, RED[2]), (x, y + 1, RED[2]), (x + 1, y + 1, RED[1])])))
        layers.append(V.dots([(x, y - 1, RED[3]), (x + 1, y - 1, RED[3]), (x + 2, y - 1, RED[2])]))
    return layers


def blade(hand: Point, degrees: float) -> list[np.ndarray]:
    """The harpoon-blade as small as he is here: spike, grip, brass wheel with steel hooks, crystal, barbs, point."""
    x, y = hand[0] + 4.5, hand[1] + 8.5
    c, s = steady.cos(math.radians(degrees)), steady.sin(math.radians(degrees))

    def at(u: float, v: float) -> Point:
        return x + c * u - s * v, y + s * u + c * v

    edge = [(4.6, -1), (6, -2.4), (8, -1.6), (10, -3.6), (12.4, -2), (18, 0), (12.4, 2), (10, 3.6), (8, 1.6), (6, 2.4), (4.6, 1)]
    mask = pixel.poly(W, H, [at(u, v) for u, v in edge])
    steel = pixel.new(W, H)
    pixel.paint(steel, mask, STEEL[2])
    pixel.paint(steel, mask & pixel.poly(W, H, [at(4, -0.2), at(19, -0.2), at(19, -5), at(4, -5)]), STEEL[3])
    pixel.paint(steel, mask & V.stroke(at(7, 0), at(12, 0)), RED[1])
    gx, gy = at(5.8, 0)
    pixel.put(steel, int(gx), int(gy), RED[3])
    hooks = V.limb([at(2.4, -3.2), at(2, 0), at(2.4, 3.2)], [1, 1.6, 1], "varek_blade")
    grip = V.limb([at(-4.6, 0), at(1, 0)], [1.7, 1.7], "varek_lining")
    wheel = V.limb([at(2.2, 0)], [2.8], "varek_gold")
    end = V.dots([(at(-5.6, 0)[0] - 0.5, at(-5.6, 0)[1] - 0.5, STEEL[3])])
    return [V.layer(steel), hooks, grip, end, wheel]


def chain(a: Point, b: Point, sag: float = 0) -> np.ndarray:
    n = max(2, round(float(steady.hypot(b[0] - a[0], b[1] - a[1]))))
    dots = [(a[0] + 4 + (b[0] - a[0]) * i / n, a[1] + 8 + (b[1] - a[1]) * i / n + sag * 4 * i / n * (1 - i / n), STEEL[3 if i % 3 else 1]) for i in range(n + 1)]
    return V.layer(V.dots(dots))


def varek(face: str = HEAD["right"], head: Point = (0, 0), body: Point = (0, 0), legs: str = STAND, trail: int = 0, near: list[np.ndarray] | None = None,
          far: list[np.ndarray] | None = None, sheathed: bool = True, lean_by: float = 0, lights: list[Spot] | None = None, over: list[Spot] | None = None,
          front: list[np.ndarray] | None = None) -> np.ndarray:
    """`near` arm, `far` arm; `front` lies before everything; `lights` and `over` have no outline."""
    dx, dy = body[0], body[1] + 1
    low = ([V.part(turned(HILT["left"]), 4 + dx, 17 + dy, line=True)] if sheathed else []) + [V.foot(pixel_rows(legs)), V.part(SKIRT["right"][trail], dx, 19 + dy)]
    top = [*(far or []), V.part(BODY["right"], dx, 10 + dy), V.part(COLLAR["right"], dx, 7 + dy)]
    arms = near if near is not None else [V.part(ARM, 11 + dx, 14 + dy, line=True)]
    top += [V.part(face, head[0], head[1] + 1, line=True), *arms, V.part(EPAULET_SIDE, 8 + dx, 9 + dy, line=True), *(front or [])]
    if lean_by:
        top = [lean(layer, lean_by, 29) for layer in top]
    return V.stack(low + top, (lights or []) + (over or []))


def pixel_rows(rows: str) -> str:
    """The legs of the map sprite face left."""
    return turned(rows)


def crackle(x: float, y: float, step: int) -> list[Spot]:
    """Red static around a hand, as on the map."""
    ways = (((-2, -3), (2, 1)), ((3, -2), (-2, 1)), ((-1, -4), (3, 0)), ((2, 2), (-3, -1)), ((3, -3), (-2, 2)))[step % 5]
    return [(x + 4 + dx, y + 8 + dy, RED[3 - k]) for k, (dx, dy) in enumerate(ways)]


def runes(x: float, y: float, size: float, phase: float) -> list[Spot]:
    return ring(x + 5, y + 8.5, 4.6 * size, 2.7 * size, -0.3, phase)


REST = crackle(12, 21, 0)
FAR = ((14, 13), (17.4, 17), (21.4, 14))


def raise_gauntlet_rune_ring() -> list[np.ndarray]:
    """His left hand comes up, open, and the runes begin to turn over it."""
    up = arm(*FAR, palm="open", far=True)
    return [
        varek(lights=REST),
        varek(far=arm((14, 14), (16, 18), (19, 18), palm="open", far=True), lights=crackle(20, 18, 1)),
        varek(far=up, trail=1, lights=crackle(22, 15, 2), over=runes(22, 8, 0.5, 0)),
        varek(far=up, trail=1, over=runes(22, 6, 1, 0.3) + crackle(12, 21, 1)),
        varek(far=up, trail=1, over=runes(22, 6, 1, 0.8) + crackle(12, 21, 2)),
        varek(SHUT, far=up, trail=1, over=runes(22, 6, 1, 1.3) + crackle(12, 21, 3)),
    ]


def pulse(r: float, broken: bool, tone: int) -> list[Spot]:
    """A thin red circle that runs outward from his fist, and stays inside the frame."""
    out = []
    n = max(12, round(r * 7))
    for i in range(n):
        a = i / n * 2 * math.pi
        if broken and (i // 5) % 3 == 0:
            continue
        x, y = 16 + steady.cos(a) * r, 24 + steady.sin(a) * r
        if 0 <= x < W and 0 <= y < H:
            out.append((math.floor(x), math.floor(y), RED[tone]))
    return out


def null_pulse() -> list[np.ndarray]:
    """The hand closes. For half a second nothing in the picture moves or crackles; then the red circle goes out."""
    up = arm(*FAR, palm="open", far=True)
    fist = arm((14, 13), (17, 17), (20, 15.4), far=True)
    quiet = arm((14, 13), (17, 17), (20, 15.4), palm="none", far=True)
    return [
        varek(far=up, trail=1, over=runes(22, 6, 1, 1.3)),
        varek(far=up, trail=1, over=runes(22, 10, 0.5, 1.6) + [(26, 18, RED[4]), (27, 18, RED[4])]),
        varek(SHUT, far=quiet),
        varek(SHUT, far=fist, over=pulse(7, False, 3) + pulse(6, True, 4)),
        varek(SHUT, far=fist, trail=1, over=pulse(12, False, 3) + pulse(10.4, True, 2)),
        varek(far=fist, trail=1, over=pulse(15.4, True, 2) + crackle(20, 15, 3)),
    ]


def harpoon_throw() -> list[np.ndarray]:
    """Drawn, swung back, thrown on its chain, hauled in, and lowered. He never hurries."""
    drawn = dict(sheathed=False)
    return [
        varek(near=arm((12, 13), (13, 18), (17, 18)), trail=0),
        varek(near=blade((7, 16), -14) + arm((11, 13), (8, 18), (7, 16)), head=(-1, 0), body=(-1, 0), legs=WIDE, trail=1, lean_by=-0.06, **drawn),
        varek(near=blade((16.4, 16), 2) + arm((12, 13), (11, 18), (16.4, 16)), head=(1, 1), body=(1, 0), legs=WIDE, trail=2, lean_by=0.1, over=[(17 + k, 29, RED[3 if k < 5 else 4]) for k in range(9)], **drawn),
        varek(near=[chain((21, 15), (28, 14.4))] + arm((12, 13), (17, 14), (21, 15)), head=(1, 1), body=(1, 0), legs=WIDE, trail=2, lean_by=0.14, **drawn),
        varek(near=[chain((13, 19), (28, 17), 1.6)] + arm((12, 13), (9, 17), (13, 19)), head=(-1, 0), body=(-1, 0), legs=WIDE, trail=0, lean_by=-0.05, **drawn),
        varek(near=blade((12, 20), 36) + arm((12, 13), (11, 17), (12, 20)), lights=crackle(12, 20, 2), **drawn),
    ]


def check_watch() -> list[np.ndarray]:
    """He opens it, looks at it, and closes it. It always says the same time."""
    def held(kind: str, x: float = 18.6, y: float = 17) -> dict:
        return dict(far=arm((14, 14), (15, 18), (x, y + 1), palm="none", far=True), front=[V.part(WATCH[kind], x - 1, y - 4, line=True)])
    return [
        varek(lights=REST),
        varek(DOWN, **held("shut", 17, 19), head=(0, 0)),
        varek(DOWN, **held("open"), head=(1, 1)),
        varek(SHUT, **held("open"), head=(1, 1)),
        varek(DOWN, **held("closing"), head=(1, 1)),
        varek(**held("shut", 17, 19)),
    ]


def hold_out_hand() -> list[np.ndarray]:
    """He offers his open gauntlet, politely, and waits. While he waits the red light is almost out."""
    return [
        varek(lights=REST),
        varek(near=arm((12, 13), (13, 18), (18, 18), palm="open")),
        varek(near=arm((12, 13), (16, 18), (22, 17), palm="open"), head=(1, 0), trail=1, lean_by=0.03),
        varek(near=arm((12, 13), (16, 18), (23, 17), palm="open"), head=(1, 1), trail=1, lean_by=0.03),
    ]


def main() -> None:
    save("varek", [(f.__name__, f()) for f in (raise_gauntlet_rune_ring, null_pulse, harpoon_throw, check_watch, hold_out_hand)])


if __name__ == "__main__":
    main()
