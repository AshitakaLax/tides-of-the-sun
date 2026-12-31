"""Levi's special animations on the map. He faces left, and only `flex` faces the player. The last frame of each stays
on the screen.

`offer_flower` holds the flower out to the left. `lift_pillar` ends with both palms two pixels below the top edge of the
frame: whatever he carries is drawn by somebody else, with its lower edge there.
Coordinates are those of the 20x28 map frame, which lies at (4, 8) of the 28x36 frame.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
from make_levi import BODY, GUARD, HAMMER, HEAD, HEM, INK, LEGS
from posing import Spot, Stage, lean, look, save, tilt

RAMP = palette.RAMPS
BRASS, BRONZE, CYAN, SKIN, IRON = RAMP["brass"], RAMP["dark_brass"], RAMP["cyan"], RAMP["skin_sun"], RAMP["anchor_iron"]
W, H = 28, 36
C = Stage(W, H, INK | {"%": "#7a2c33", "P": "#ec8b78", "V": "#4a2c1d"}, (4, 8))  # % an open mouth, P a blush, V a brow
STAND, WIDE = LEGS["side"][0], LEGS["side"][1]
Point = tuple[float, float]
WHITE, DROP, DUST = "#fffaf0", RAMP["shallow"][3], RAMP["canvas"][3]


def row(grid: str, number: int, text: str) -> str:
    lines = grid.strip("\n").split("\n")
    lines[number] = text.ljust(20, ".")
    return "\n".join(lines)


GRIN = HEAD["left"].strip("\n")
CALM = row(GRIN, 9, "....M3222111")
GLAD = look(GRIN, "shut")
SING = row(row(GLAD, 9, "....%%222111"), 10, "...2%%2221")
SPEAK = row(row(GRIN, 9, "....%%322111"), 10, "...3%%2221")
GRIT = row(row(row(GRIN, 5, "...VVbbbfdeeeedd"), 6, "...bXVbbddbeeede"), 9, "....WWW22111")
SHUT = row(look(GRIT, "shut"), 6, "...bbVbbddbeeede")
BOWED = look(CALM, "shut")
MUTE = row(row(row(row(row(GRIN, 4, "...eVVffdfeedeed"), 6, "...bXWbbddbeeede"), 7, "...bXWb2dabedd"), 8, "...bPP321abedd"), 9, "....%3222111")
LOST = row(row(row(MUTE, 6, "...bWXbbddbeeede"), 7, "...bWXb2dabedd"), 9, "....%%222111")

FRONT = HEAD["down"].strip("\n")
WINK = row(row(FRONT, 6, "...edbXbbbbbded"), 7, "...d2bXbbXXb2dd")
LAUGH = row(row(row(FRONT, 6, "...edbbbbbbbded"), 7, "...d2XXbbXXb2dd"), 10, ".....12WWW21")

SQUAT = """
....xwwwwwvvv.......
...xwwvv.vwwwv......
...ttB.....ttB......
...ECB.....ECB......
.ECCCB...ECCCB......
"""
SQUAT_FRONT = """
....xwwwwwwwwwv.....
...xwwv.....vwwv....
...ttB.......ttB....
...EC.........CB....
..CCB.........CCB...
"""
KNEE = """
...xwwwvv...........
..xwwvvvwwvv........
..ttB...vwwwv.......
..ECB....ttBBBB.....
ECCCB....BBBBCCB....
"""
FLOWER = """
.PPP.
PPRPP
PRtRP
PPRPR
.RPR.
..g.g
..gg.
.gg..
..g..
"""
PALMS = {"bare": "bbbba\n.aaa.", "bronze": "KKKII\n.III."}
NOTES = ("""
.NN
.N.N
.N..
NN..
NN..
""", """
.NNNN
.N..N
.N..N
NN.NN
NN.NN
""")
PLANTS = dict(zip("gG", RAMP["leaf"][1:3])) | {"P": RAMP["coral_pink"][3], "R": RAMP["coral_pink"][2], "t": BRASS[4]}


def spot(x: float, y: float) -> Point:
    return x + 4.5, y + 8.5


def grid_of(rows: str, x: float, y: float, ink: dict[str, str]) -> np.ndarray:
    img = pixel.new(W, H)
    pixel.grid(img, round(x + 4), round(y + 8), rows, ink)
    return pixel.inner_line(img, palette.LINE_OF)


def hammer(end: Point, middle: Point, bright: bool = False) -> list[np.ndarray]:
    """From the end of the haft to the middle of the iron, at any angle."""
    a, b = spot(*end), spot(*middle)
    n = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n

    def at(u: float, v: float) -> Point:
        return b[0] + ux * u - uy * v, b[1] + uy * u + ux * v

    iron = pixel.poly(W, H, [at(-2.6, -6.6), at(2.6, -6.6), at(2.6, 6.6), at(-2.6, 6.6)])
    for v in (-1, 1):
        for u in (-1, 1):
            iron |= pixel.poly(W, H, [at(u, v * 6.8), at(u * 3.8, v * 6.6), at(u * 4.8, v * 2.8), at(u * 3, v * 4), at(u, v * 4)])
    block = C.tone(iron, IRON)
    weave = np.add.outer(np.arange(H), np.arange(W)) % 2 == 0
    for v in (-3.5, 3.5):
        rope = C.limb_mask([at(-3, v), at(3, v)], [1.3, 1.3]) & iron
        pixel.paint(block, rope, RAMP["canvas"][3])
        pixel.paint(block, rope & weave, RAMP["canvas"][2])
    cell = C.tone(C.limb_mask([b], [4.4]), BRASS)
    pixel.paint(cell, C.limb_mask([b], [2.6]), CYAN[3])
    x, y = math.floor(b[0] - 0.5), math.floor(b[1] - 0.5)
    pixel.put(cell, x, y, CYAN[4])
    if bright:
        pixel.put(cell, x + 1, y, CYAN[4])
        pixel.put(cell, x, y + 1, CYAN[4])
    return [C.limb([a, at(-2, 0)], [2.1, 2.1], "wood"), C.layer(block), C.layer(cell)]


def shouldered(dx: float = 0, dy: float = 0) -> list[np.ndarray]:
    """As on the map: across his back, the iron behind his head."""
    return [C.limb([spot(1 + dx, 18 + dy), spot(14 + dx, 9 + dy)], [2.1, 2.1], "wood"), C.part(HAMMER["outer"], 12 + dx, dy, line=True)]


def standing(x: float = 16, turn: float = -2) -> list[np.ndarray]:
    """Set down behind him with the iron on the floor."""
    return hammer((x + turn, 7), (x, 22))


def bronze(shoulder: Point, elbow: Point, hand: Point, light: bool = False, guard: Point | None = (0, 0), rows: str = "side", palm: bool = False) -> list[np.ndarray]:
    """His left arm: a bare muscle, the gauntlet with its lights, and the plates over his shoulder."""
    s, e, h = spot(*shoulder), spot(*elbow), spot(*hand)
    way = lambda t: (e[0] + (h[0] - e[0]) * t, e[1] + (h[1] - e[1]) * t)
    fist = C.tone(C.limb_mask([h], [3]), BRONZE)
    if palm:
        fist = C.part(PALMS["bronze"], hand[0] - 2, hand[1])
    (x, y), (u, v) = way(0.3), way(0.78)
    lamps = [(x - 0.5, y - 0.5, CYAN[4 if light else 3]), (u - 0.5, v - 0.5, CYAN[3 if light else 2])]
    layers = [C.limb([s, e], [3.4, 3.4], "skin_sun"), C.limb([e, way(0.8)], [3.8, 3.2], "dark_brass"), C.layer(fist), C.dots(lamps)]
    if guard is not None:
        layers.append(C.part(GUARD[rows], *guard, line=True))
    return layers


def bare(shoulder: Point, elbow: Point, hand: Point, palm: bool = False) -> list[np.ndarray]:
    """His right arm: a short white sleeve, a bare elbow, a leather bracer."""
    s, e, h = spot(*shoulder), spot(*elbow), spot(*hand)
    way = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    fist = C.part(PALMS["bare"], hand[0] - 2, hand[1]) if palm else C.tone(C.limb_mask([h], [2.8]), SKIN)
    return [C.limb([way(s, e, 0.3), e, way(e, h, 0.4)], [3.2, 3.2, 3], "skin_sun"), C.limb([way(e, h, 0.3), way(e, h, 0.78)], [3.2, 2.8], "sea_boot"),
            C.limb([s, way(s, e, 0.42)], [3.4, 3.6], "cream"), C.layer(fist)]


def levi(face: str = GRIN, head: Point = (0, 0), body: Point = (0, 0), legs: str = STAND, hem: int = 0, back: list[np.ndarray] | None = None, far: list[np.ndarray] | None = None,
         near: list[np.ndarray] | None = None, front: list[np.ndarray] | None = None, high: bool = False, kneels: bool = False, nod: float = 0, sway: float = 0, over: list[Spot] | None = None) -> np.ndarray:
    """`back` lies behind him, `front` before his body, `high` puts his near arm before his face. `nod` bows his head."""
    dx, dy = body
    coat = C.part(HEM["left"][hem], dx, 22 + dy)
    if kneels:
        coat[H - 1:] = 0
    stance, trunk = C.foot(legs, dx if kneels else 0), C.part(BODY["left"], dx, 13 + dy)
    face_layer = C.part(face, head[0], 1 + head[1])
    face_layer = C.layer(tilt(face_layer, nod, 16 + round(head[0])) if nod else face_layer)
    near = near if near is not None else bronze((8.5 + dx, 15 + dy), (9 + dx, 18.6 + dy), (8 + dx, 21.6 + dy), guard=(6 + dx, 14 + dy))
    upper = [*(far or []), trunk, *(front or []), face_layer, *near] if high else [*(far or []), trunk, *(front or []), *near, face_layer]
    under = [*(back or []), coat]
    if sway:
        under, upper = ([lean(layer, sway, 33) for layer in part] for part in (under, upper))
    order = [*under, *upper[:len(far or []) + 1], stance, *upper[len(far or []) + 1:]] if kneels else [*under, stance, *upper]
    return C.stack(order, over)


def facing(face: str, head: Point = (0, 0), body: Point = (0, 0), legs: str = LEGS["front"][0], hem: int = 0, back: list[np.ndarray] | None = None, right: list[np.ndarray] | None = None,
           left: list[np.ndarray] | None = None, over: list[Spot] | None = None) -> np.ndarray:
    """He looks at the player. `right` and `left` are his own arms; his left one is on the right of the picture."""
    dx, dy = body
    return C.stack([*(back or []), C.part(HEM["down"][hem], dx, 22 + dy), C.foot(legs), C.part(BODY["down"], dx, 13 + dy), *(right or []), *(left or []), C.part(face, head[0], 1 + head[1], line=True)], over)


def spark(x: float, y: float, size: int = 1) -> list[Spot]:
    out = [(x, y, WHITE)]
    for k in range(1, size + 1):
        out += [(x + a * k, y + b * k, CYAN[4 if k == 1 else 3]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return [(a + 4, b + 8, color) for a, b, color in out]


def dust(*places: Point) -> list[Spot]:
    return [(x + 4, y + 8, DUST) for x, y in places]


def shoulder_hammer() -> list[np.ndarray]:
    """Everybody can see that it weighs as much as he does, and that he does not mind."""
    return [
        levi(head=(2, 0), body=(2, 0), legs=WIDE, back=[], far=[*hammer((5.4, 7), (3, 21.6)), *bare((7.4, 15.6), (3.4, 18), (4.6, 13))]),
        levi(GRIT, head=(-1, 3), body=(0, 2), legs=SQUAT, hem=1, far=bare((5, 17.6), (2, 20), (5, 21)), front=hammer((13, 19), (1, 21.6)), near=bronze((8.5, 17), (12, 20), (9, 20.4), guard=(6, 16))),
        levi(GRIT, head=(3, 0), body=(2, 0), legs=WIDE, hem=2, far=[*hammer((11, 19), (1.6, 8)), *bare((7, 15.6), (2.4, 18), (5, 13.6))], near=bronze((10.5, 15), (13, 19), (8, 17.6), guard=(8, 14))),
        levi(SHUT, head=(0, 0), legs=WIDE, hem=1, back=hammer((4, 3), (11.6, -3.4)), far=bare((5, 15), (0, 10), (4, 2.6)), near=bronze((9.5, 15), (15.4, 9), (9.4, -1), guard=(7, 13)), high=True),
        levi(SHUT, head=(0, 3), body=(0, 2), legs=SQUAT, hem=2, back=shouldered(0, 3), far=bare((5, 18), (1, 20.6), (2.6, 18.4)), near=bronze((8.5, 17), (13, 20), (11, 23), guard=(6, 16)), over=dust((0, 25), (-2, 24), (16, 25), (18, 24), (19, 26))),
        levi(GRIN, back=shouldered(), far=bare((5.4, 16), (1.6, 19), (2.4, 16.6)), near=bronze((8.5, 15), (13.6, 18), (10.4, 21.4), guard=(6, 14))),
    ]


def flex() -> list[np.ndarray]:
    """Mostly to make other people smile."""
    rest = standing(15, 1)
    guard = dict(rows="front")
    hip = bronze((14, 15.6), (18.6, 18.4), (14.6, 21), guard=(13, 14), **guard)
    fist_up = lambda lift=0.0, light=False: bronze((14.6, 16), (20, 15.4 - lift), (19, 8 - lift), light=light, guard=(13, 14), **guard)
    arm_up = lambda lift=0.0: bare((4.4, 16), (-1, 15.4 - lift), (0, 8 - lift))
    return [
        facing(FRONT, back=rest, right=bare((4.4, 16), (0.4, 18.4), (4, 21)), left=hip),
        facing(FRONT, head=(0, 2), body=(0, 2), legs=SQUAT_FRONT, hem=1, back=rest, right=bare((4.4, 17.6), (0.6, 21), (7, 21)), left=bronze((14.6, 17.6), (18.4, 21), (11.4, 21), guard=(13, 16), **guard)),
        facing(WINK, hem=2, back=rest, right=arm_up(), left=hip),
        facing(LAUGH, head=(0, -1), hem=1, back=rest, right=arm_up(1), left=fist_up(1, True), over=spark(21, 2, 1)),
        facing(WINK, head=(0, 1), body=(0, 1), legs=SQUAT_FRONT, hem=2, back=rest, right=arm_up(-1), left=fist_up(-1, True), over=spark(20, 4, 2)),
        facing(WINK, back=rest, right=arm_up(), left=fist_up(0, True), over=spark(-1, 3) + spark(22, 5)),
    ]


def offer_flower() -> list[np.ndarray]:
    """The flower arrives. The words do not. Behind him the hammer slides to the floor, and he does not notice."""
    hang = bare((5, 16), (4, 19), (4.4, 22))
    held = lambda x, y: bronze((8.5, 15.6), ((8.5 + x) / 2 + 2, 19.6), (x, y), guard=(6, 14))
    flower = lambda x, y: [grid_of(FLOWER, x - 2, y - 9, PLANTS)]
    pose = lambda face, x, y, back, **more: levi(face, back=back, far=hang, front=flower(x, y), near=held(x, y), **more)
    fallen = [C.part(HAMMER["whole"], 14, 13, line=True)]
    blush = [(12 + 4, 0 + 8, DROP), (12 + 4, 1 + 8, WHITE), (12 + 4, 2 + 8, DROP), (13 + 4, 2 + 8, DROP)]
    return [
        levi(back=standing(), far=hang, near=bronze((8.5, 15.6), (12.4, 18.6), (15, 21), guard=(6, 14))),
        pose(GLAD, 1, 21, standing(), legs=WIDE, hem=1),
        pose(GRIN, -1, 17, standing()),
        pose(SPEAK, -1, 16, standing(), head=(1, 0)),
        pose(MUTE, -1, 17, hammer((12, 12), (17.6, 21.4)), head=(1, 0), hem=1),
        pose(LOST, -1, 18, fallen, head=(1, 1), over=blush + dust((21, 25), (22, 23), (12, 26))),
    ]


def lift_pillar() -> list[np.ndarray]:
    """It falls, he is there. His hands stay where they are; the rest of him trembles a little."""
    dropped = [C.part(HAMMER["whole"], 16, 13, line=True)]

    def hold(face: str, low: float, palms: float, shake: float = 0, **more) -> np.ndarray:
        """`low` is how far his body sinks, `palms` the height of his hands."""
        far = bare((4.6 + shake, 15.6 + low), (-0.6, palms + 8.4), (1.6, palms), palm=True)
        near = bronze((9.6 + shake, 15.6 + low), (16, palms + 8.4), (13.6, palms), guard=(7 + shake, 13 + low), palm=True, light=True)
        return levi(face, head=(shake, low + 0.6), body=(shake, low), back=dropped, far=far, near=near, high=True, **more)

    sweat = lambda *places: [(x + 4, y + 8, DROP) for x, y in places]
    return [
        levi(SPEAK, head=(1, 0), back=hammer((14, 9), (18, 21)), far=bare((5, 15.6), (-0.6, 13), (0.4, 6)), near=bronze((9, 15.6), (15, 14), (15.6, 7), guard=(6, 14)), legs=WIDE, hem=1, high=True),
        hold(SHUT, 3, 1, legs=SQUAT, hem=2, over=dust((-1, 25), (-3, 24), (16, 25), (18, 24))),
        hold(SHUT, 2, -3, legs=SQUAT, hem=1, over=sweat((18, 7), (19, 9))),
        hold(GRIT, 1, -6, legs=SQUAT, hem=0, over=sweat((-2, 8))),
        hold(GRIT, 1, -6, 1, legs=SQUAT, hem=1, over=sweat((19, 5), (18, 7))),
        hold(GRIN, 1, -6, legs=SQUAT, hem=0),
    ]


def kneel() -> list[np.ndarray]:
    """One knee, a bowed head, the hammer planted before him: for once he does not show off."""
    planted = hammer((2.6, 8), (2.6, 21.6))
    down = dict(legs=KNEE, body=(6, 4), hem=0, kneels=True)
    hold = [*planted, *bare((11, 19), (6, 21), (2.8, 14))]
    heart = lambda y: bronze((14.5, 18.6 + y), (18.4, 22 + y), (12.4, 21 + y), guard=(12, 18), light=True)
    return [
        levi(CALM, back=shouldered(), far=bare((5.4, 16), (1.6, 19), (2.4, 16.6))),
        levi(CALM, body=(4, 1), head=(4, 1), legs=WIDE, hem=1, far=[*planted, *bare((9, 16.6), (5, 18.6), (2.8, 14))]),
        levi(CALM, head=(6, 4), near=bronze((14.5, 19), (15.4, 22), (10.4, 22.6), guard=(12, 18)), far=hold, **down),
        levi(BOWED, head=(5, 5), nod=0.2, near=heart(0.6), far=hold, **down),
        levi(BOWED, head=(4, 6), nod=0.3, near=heart(0), far=hold, **down),
    ]


def strum_shanty() -> list[np.ndarray]:
    """The haft is no lute, and the ropes have two notes. It is meant to be slightly terrible."""
    def play(face: str, strum: Point, lift: float = 0, bright: bool = False, notes: tuple = (), **more) -> np.ndarray:
        lute = hammer((-2.8, 7.4 + lift), (9.6, 19.4), bright)
        fingers = C.layer(C.tone(C.limb_mask([spot(0.4, 10.8 + lift)], [3.2]), SKIN))
        near = bronze((10, 15), (17, 17), strum, guard=(8, 13), light=bright)
        sheet = [grid_of(NOTES[kind], x, y, {"N": color}) for kind, x, y, color in notes]
        return levi(face, far=[*sheet, *bare((5, 16), (0.4, 18.6), (-0.4, 12.6 + lift))], front=[*lute, fingers], near=near, **more)

    gold, white, blue = BRASS[4], WHITE, CYAN[4]
    return [
        play(GRIN, (13.4, 19)),
        play(SING, (12, 22), 0, True, ((0, -2, 1, white),), hem=1, sway=0.05),
        play(SING, (13.4, 16.6), -1, False, ((0, -3, -3, white), (1, 17, 2, gold)), hem=2, head=(0, 1)),
        play(SING, (12, 22), 0, True, ((1, -3, -5, blue), (0, 18, -2, gold)), hem=1, sway=-0.05),
        play(SING, (17, 7), -2, True, ((0, -3, -1, gold), (1, 5, -7, white), (0, 19, -4, blue)), legs=WIDE, hem=2, head=(0, -1)),
        play(GLAD, (13.4, 18), 0, False, ((0, -3, -2, white),)),
    ]


def main() -> None:
    save("levi", [("shoulder_hammer", shoulder_hammer()), ("flex", flex()), ("offer_flower", offer_flower()), ("lift_pillar", lift_pillar()), ("kneel", kneel()), ("strum_shanty", strum_shanty())])


if __name__ == "__main__":
    main()
