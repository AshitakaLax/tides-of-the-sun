"""Admiral Varek's dialogue busts: 64x64, facing three-quarter left, one file per mood.

The dialogue box turns every bust around, so that it looks at the text. Therefore the patch is over the FAR eye here, on
the left of the picture: in the game it is over his left eye, and he looks as he does in the portrait.

He never shouts. All that moves is one brow, one eyelid and the corners of his mouth.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from portrait import Easel, Mood

R = palette.RAMPS
HAIR, SKIN, COAT, LINING, GOLD, PLATE, PATCH, RED = (R["varek_" + name] for name in ("hair", "skin", "coat", "lining", "gold", "plate", "patch", "static"))
MID = palette.mix(SKIN[2], SKIN[1], 0.5)
STUBBLE, STUBBLE_DARK = palette.mix(SKIN[2], HAIR[2], 0.42), palette.mix(SKIN[1], HAIR[1], 0.4)
GRAY = palette.mix(STUBBLE, HAIR[2], 0.45)
SCAR = palette.mix(SKIN[1], LINING[2], 0.55)
for shade in (MID, STUBBLE, STUBBLE_DARK, GRAY, SCAR):
    palette.LINE_OF.setdefault(pixel.rgb(shade), SKIN[0])
INK = {
    "L": "#1f1418", "l": SKIN[1], "k": palette.mix(SKIN[1], SKIN[0], 0.5), "w": "#e9e6e4", "v": "#a9a3a6", "i": "#8fb2c4", "I": "#cfe6ee", "j": "#4e6f86", "p": "#16151c",
    "B": "#2f2b33", "b": HAIR[1], "h": HAIR[2],
    "M": "#5a2a28", "m": MID, "S": SKIN[0], "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "u": STUBBLE, "U": STUBBLE_DARK, "x": SCAR, "q": "#b07564",
    "1": GOLD[0], "2": GOLD[1], "3": GOLD[2], "4": GOLD[3], "5": GOLD[4],
    "P": PATCH[0], "Q": PATCH[1], "R": PATCH[2], "T": PATCH[3],
    "c": LINING[1], "C": LINING[2],
}

# The near eye: small, narrow, pale. The first row of each grid is the same row of the face.
EYES = {
    "level": """
...........
...LLLLLL..
.LLLLLLLLLL
LLwipIwvLL.
.vwiIiwvl..
..kkkkkl...
...llll....
""",
    "amused": """
...........
...........
..LLLLLLL..
LLLLLLLLLLL
.vwipIwvL..
.kkIiikkk..
..lllll....
""",
    "down": """
...........
...........
..LLLLLLL..
.LLLLLLLLLL
LLLipILLL..
..kjiikl...
...llll....
""",
    "kind": """
...........
...........
..LLLLLLL..
LLLLLLLLLLL
LvwIpIwvL..
.vwiIiwvl..
..kkkkkl...
""",
}
BROWS = {
    "low": """
........BBB.
.....BBBBBBB
..BBBBBBBBBb
BBBBBBBBbb..
BBBBBbb.....
.BBb........
""",
    "raised": """
.....BBBB...
...BBBBBBBB.
..BBBBBBBBBB
.BBBBb...bBB
BBBb........
BB..........
""",
    "heavy": """
............
......BBBBB.
...BBBBBBBBB
.BBBBBBBBBbb
BBBBBBBbb...
BBBb........
""",
    "eased": """
............
....BBBBBB..
..BBBBBBBBBB
.BBBBBb..bBB
BBBb........
............
""",
}
MOUTHS = {
    "flat": """
............
MMMMMMMMMMM.
M.......ssMM
.uqqqqqu....
..UUUUU.....
""",
    "thin smile": """
..........M.
.........MM.
MMMMMMMMMMs.
.uqqqqqqu...
..UUUUU.....
""",
    "curled": """
............
.MMMMMMM....
MMs..ssMMMM.
M.uqqqu..sMM
...UUUU.....
""",
    "closed": """
............
M........M..
MMMMMMMMMM..
.uqqqqqqu...
...UUUU.....
""",
}
NOSE = """
...aam..
...Aam..
...Aam..
..AAam..
..AAam..
..AAaam.
.AAAaam.
.AAAaams
SAAAaass
SAaaasSs
.SsaSSs.
..SS....
"""
SPIKE = """
...1...
...51..
..1531.
..1531.
.154321
.154321
1543221
1543221
"""
COVER = """
..PPPPP..
.PQRRRQP.
PQTRRRRQP
PRTRRRTQP
PRRRRRRQP
PQRRRRTQP
PQRRRRQP.
.PQTRQP..
..PPPP...
"""

MOODS = {
    "neutral_stern": Mood("level", "low", "flat"),
    "cold_amusement": Mood("amused", "raised", "thin smile", bow=-2),
    "contempt": Mood("down", "heavy", "curled", bow=-7, dx=1),
    "listening": Mood("kind", "eased", "closed", bow=6, dx=-1, dy=1),
}


def spike(e: Easel, x: float, y: float) -> np.ndarray:
    return e.stamp(SPIKE, x - 3, y - 7)


def epaulette(e: Easel, x: float, y: float, w: float, far: bool, cord: float = 13) -> list[np.ndarray]:
    """A plate with a golden border, three spikes, and heavy cords that hang over the arm."""
    cords = e.part("varek_gold", (x, y + 7, 0), (x + w, y + 7, 0), (x + w, y + 7 + cord, 0), (x, y + 7 + cord, 0))
    for k in range(int(w) + 1):
        if k % 3 == 0:
            cords.pen(0, (x + k, y + 7), (x + k, y + 7 + cord))
        elif k % 3 == 1:
            cords.pen(1 if far else 3, (x + k, y + 9), (x + k, y + 14))
        else:
            cords.pen(1, (x + k, y + 9), (x + k, y + 7 + cord))
    plate = e.part("varek_plate", (x - 1, y + 3), (x + 3, y - 0.6), (x + w / 2, y - 1.6), (x + w, y, 0), (x + w + 1, y + 9, 0), (x + w / 2, y + 9.6), (x - 1, y + 9, 0))
    plate.rim(3, 0, -1).strand(3, 2, (x + 1, y + 2.6), (x + 5, y + 1), (x + 9, y + 1)).strand(1, 3, (x + 3, y + 6.4), (x + w / 2, y + 6.8), (x + w, y + 6))
    plate.rim(GOLD[1], 0, 1).fill(pixel.shift(plate.mask, 0, -1) & ~pixel.shift(plate.mask, 0, -3), GOLD[2 if far else 3])
    return [cords.layer(), *(spike(e, x + sx, y + sy) for sx, sy in ((1.6, 1), (w / 2, 0), (w - 1.6, 1))), plate.layer()]


def shoulders(e: Easel) -> list[np.ndarray]:
    neck = e.part("varek_skin", (22, 36, 0), (21, 46), (20, 56, 0), (44, 56, 0), (45, 44), (43, 32, 0))
    neck.fill(neck.mask, 1)
    neck.strand(SKIN[2], 2.4, (27, 49), (30, 51), (36, 50)).strand(0, 2, (40, 40), (38, 47), (39, 52))
    coat = e.part("varek_coat", (12, 47, 0), (4, 50), (-2, 56), (-2, 66, 0), (66, 66, 0), (66, 53), (58, 49), (48, 45, 0))
    stand = e.part("varek_patch", (19.6, 46, 0), (24, 50.4), (31, 51.6), (39, 49), (44.6, 43.4, 0), (46, 51), (32, 60, 0), (18.4, 54, 0))
    stand.rim(3, 0, -1).strand(1, 3, (22, 56), (32, 58), (45, 50)).strand(3, 1.4, (33, 53), (39, 51.4), (43, 48))
    plate = e.part("varek_plate", (16, 53, 0), (24, 57), (31, 60, 0), (38, 56), (47, 50, 0), (50, 66, 0), (14, 66, 0))
    plate.strand(3, 3, (20, 57), (25, 60), (27, 65)).strand(4, 1.2, (21, 57.6), (24.6, 60)).strand(1, 5, (45, 55), (40, 61), (37, 68))
    edge = plate.mask & ~pixel.shift(plate.mask, 0, 1)
    plate.fill(edge | pixel.shift(edge, 0, 1), GOLD[2]).fill(edge, GOLD[3])
    # The far half of the collar shows its crimson inside, the near half its black outside.
    far = e.part("varek_lining", (21, 40, 0), (15, 39.6), (10, 41.4, 0), (11.6, 49), (15, 57), (17, 66, 0), (25, 66, 0), (21, 57), (19.4, 49))
    far.strand(3, 2, (13.4, 43), (14.6, 49), (18, 57)).strand(1, 3.4, (19.6, 42), (19, 50), (22.6, 62))
    trim = far.mask & (~pixel.shift(far.mask, 1, 0) | ~pixel.shift(far.mask, 0, 1))
    far.fill(pixel.shift(trim, 1, 0), GOLD[1]).fill(trim, GOLD[3])
    lapel = e.part("varek_lining", (46, 55, 0), (56, 52, 0), (58, 60), (55, 66, 0), (39, 66, 0), (41, 60))
    lapel.strand(1, 3, (55, 55), (55, 60), (51, 67)).strand(3, 1.6, (45, 58), (43, 62), (42, 66))
    lapel.rim(GOLD[3], -1, 0).rim(GOLD[1], 1, 0)
    near = e.part("varek_coat", (51, 30, 0), (45.6, 34), (41.4, 40.6, 0), (42.6, 48), (49.6, 58.6, 0), (56, 50.6, 0), (57.4, 43), (55.4, 36))
    near.blob(1, (41, 40), (50, 33), (49, 44), (52, 58), (44, 54)).strand(3, 2.6, (52.4, 33), (54.8, 40), (53.8, 49)).strand(4, 1.2, (53, 34), (55.4, 40), (55, 45))
    front = e.blob((38, 28, 0), (50.4, 28, 0), (49.6, 34), (45, 40), (46, 47), (51, 60, 0), (38, 60, 0))
    trim = near.mask & front & (~pixel.shift(near.mask, 1, 0) | ~pixel.shift(near.mask, 0, 1))
    near.fill(pixel.shift(trim, 1, 0), GOLD[1]).fill(trim, GOLD[3]).fill(near.mask & ~pixel.shift(near.mask, 0, -1) & (np.arange(e.h)[:, None] > 48), GOLD[2])
    star = e.dots([(51, 50, GOLD[3]), (50, 51, GOLD[3]), (51, 51, GOLD[4]), (52, 51, GOLD[2]), (51, 52, GOLD[2])])
    wheel = e.stamp("..4..\n.434.\n43234\n.334.\n..3..", 47, 59, True)
    return [neck.layer(), coat.layer(), stand.layer(), plate.layer(), far.layer(), *epaulette(e, -3, 49, 12, True), lapel.layer(), wheel, *epaulette(e, 53.6, 48, 14, False), near.layer(), star]


def head(e: Easel, behind: bool = False) -> list[np.ndarray]:
    """`behind` is for the status picture, which is turned around as a whole: there the light comes from behind his ear."""
    nape = e.part("varek_hair", (41, 18), (50, 18), (54.6, 26), (53, 33), (56, 38.6, 0), (51, 38), (52, 44.6, 0), (47, 42), (44.6, 46, 0), (42.4, 38))
    if not behind:
        nape.fill(nape.mask, 1)
    nape.strand(2, 2.2, (50, 23), (50.6, 32), (54, 37)).strand(2, 1.6, (47.6, 34), (48, 39), (51, 43)).strand(0, 1.4, (46, 34), (46.4, 40), (45, 44))
    face = e.part("varek_skin", (17.6, 12), (16.2, 18), (16, 23), (14.8, 26.4), (15.4, 31), (17, 34), (17.6, 39), (19.4, 43.6), (22.6, 47.4), (26, 48.6), (30.6, 48), (36, 44.6), (41, 39.6), (43.6, 33), (45, 22), (42, 10), (28, 6))
    ear = e.part("varek_skin", (42.6, 25), (45, 22.6), (48.4, 23), (49.2, 27), (47.4, 32.4), (44.6, 35.4), (42.4, 33))
    ear.strand(1, 2.4, (47, 24.6), (47.2, 28), (44.8, 32.4)).strand(3, 1.2, (45, 23.6), (48, 24))
    # Light from the top left: the forehead and the ridge of the cheek. The side of the head falls into shade.
    if not behind:
        face.blob(MID, (39, 12), (38, 22), (37.4, 30), (34, 35), (30, 39), (30, 45), (28, 50), (40, 46), (48, 34), (48, 12))
        face.blob(1, (42.4, 14), (41, 24), (41, 32), (38, 38), (33, 43), (30, 50), (44, 44), (50, 30), (48, 14))
        face.blob(3, (19, 13), (18.4, 18), (20.6, 20.6), (26, 19), (28, 15), (24, 12))
        face.blob(3, (26, 31), (29, 31.6), (34, 30.4), (36, 30), (33.6, 33.6), (28.6, 35), (26, 33.4))
    else:
        face.blob(MID, (13, 24), (19, 25), (22.4, 33), (24, 39), (29, 44), (34, 46), (26, 52), (14, 44))
        face.blob(3, (36, 14), (40, 19), (40.4, 24), (37, 24.6), (33, 18))
        face.blob(3, (30, 31), (34, 30), (39, 28.6), (40, 31), (36.6, 34.4), (32, 35))
    # Gray stubble: the lip, the chin, along the jaw and up to the ear. The hollow of the cheek lies above it.
    beard = e.blob((17.4, 38.4), (21, 37.6), (25.6, 38), (31, 40.6), (35.6, 38), (39.6, 33), (41, 27, 0), (45, 27, 0), (45, 36), (38, 45), (30, 50), (23, 50), (17, 44))
    face.fill(beard, STUBBLE)
    dark = ((14, 36), (18.6, 40), (21, 44), (27, 46.6), (36, 43.6), (38, 48), (20, 52), (14, 46)) if behind else ((40.6, 26), (39.6, 34), (34, 40.6), (31, 45), (26, 46.6), (24, 50), (40, 48), (47, 34), (46, 26))
    face.fill(beard & e.blob(*dark), STUBBLE_DARK)
    for x, y in ((19.4, 41), (21.6, 39), (22, 44.6), (24.6, 46.4), (33, 43.4), (36, 40.4), (38.6, 37), (40.6, 33), (28, 47)):
        face.fill(e.pen((x, y), (x + 0.4, y + 1)), GRAY)
    face.strand(1, 2, (31.6, 34.4), (33.4, 37), (32.6, 40))  # the fold beside his mouth
    # Swept back from a widow's peak.
    hair = e.part("varek_hair", (15.4, 25.6, 0), (13.4, 20), (13.6, 14.6), (15.6, 9.6), (13.4, 6, 0), (18.6, 6.8), (22, 2.4), (20.6, -0.6, 0), (26.4, 2), (33, 0.6), (38, 1), (42.6, -1, 0), (42.4, 2.4), (48, 5.4), (54, 5.4, 0), (52, 9), (55.4, 14), (60.6, 16.4, 0),
                  (55.4, 18.6), (56, 23), (60, 27.4, 0), (53.4, 26.4), (51, 25), (48, 21.6), (45, 22), (44.6, 27), (42.4, 33, 0), (41, 26), (40.4, 20), (37, 15.6), (32.4, 12.6), (28.6, 13), (25.4, 16.4, 0), (22.6, 13), (19.6, 12.6), (17.2, 17))
    face.fill(pixel.shift(hair.mask, 0, 1) & ~hair.mask, MID)
    for width, *path in ((2.4, (24.6, 15), (28, 9), (36, 6)), (2.4, (30, 12), (36, 9.6), (44, 9)), (2.8, (38, 15), (44, 13.6), (52, 15)), (2.8, (42, 20), (47, 18.6), (55, 21)), (2, (16, 18), (17.6, 12), (22, 7)), (2, (22, 12.6), (23, 8), (28, 4)), (2.4, (50, 24), (54, 24), (58, 27)),
                         (2, (43, 30), (43, 24), (42, 19)), (2, (40, 3.4), (46, 6), (52, 11))):
        hair.strand(1, width, *path)
    for width, *path in ((2.4, (20, 12), (21, 7.6), (27, 3)), (2.4, (26, 14), (30, 8.6), (38, 5)), (2.4, (32.6, 12), (39, 8), (47, 8.4)), (2.6, (39, 17), (45, 12), (54, 14.6)), (2, (44, 20.4), (50, 17.6), (58, 17)), (1.8, (14.6, 21), (15, 15), (18.6, 9)), (1.6, (42, 27), (41.8, 22), (40, 17))):
        hair.strand(3, width, *path)
    for width, *path in ((1.5, (21.6, 9), (24, 5.6), (28, 3.4)), (1.6, (28.4, 10.4), (32, 7), (37, 5)), (1.6, (35.4, 10), (40, 7.6), (45, 7.8)), (1.6, (42, 14), (46, 11.6), (51, 12.4)), (1.2, (15, 17.4), (16, 13.4), (18, 10))):
        hair.strand(4, width, *path)
    hair.strand(0, 1, (25.6, 14.4), (28.4, 9.6), (34, 6.6))
    hair.strand(0, 1, (47, 21), (51, 20), (55, 22.4))
    # One strand falls in front of his temple.
    wisp = e.part("varek_hair", (24, 14, 0), (20.4, 14.6), (17.8, 17.4), (17, 21), (18, 24.4, 0), (15.6, 21), (16.4, 16), (19.4, 12.4), (24, 11, 0)).rim(3, -1, 0)
    return [nape.layer(), face.layer(), ear.layer(), hair.layer(), wisp.layer()]


def strap(e: Easel) -> list[np.ndarray]:
    band = e.part("varek_patch", (20.6, 23.6, 0), (27.6, 17), (34, 12.6), (42, 9.4), (50, 8.6), (53.4, 10.4, 0), (52.6, 11.6, 0), (43, 11.6), (35.4, 14.6), (29.4, 18.8), (22.6, 25.6, 0))
    band.rim(3, 0, -1).rim(1, 0, 1)
    over = e.part("varek_hair", (37, 7, 0), (41.4, 7.4), (45, 10), (48, 14, 0), (43, 11.8), (39.6, 9.6)).strand(3, 1.4, (38, 7.6), (42, 8.6), (46, 12))
    last = e.part("varek_hair", (50, 6, 0), (53, 7.4), (56, 12, 0), (52, 10)).strand(3, 1.2, (51, 7), (53, 8.6), (55, 11))
    return [band.layer(), over.layer(), last.layer()]


def whole_head(e: Easel, m: Mood, behind: bool = False) -> list[np.ndarray]:
    """The hair at his nape first: it lies behind his collar."""
    nape, skull, ear, hair, wisp = head(e, behind)

    def scars(*spots: tuple[float, float]) -> np.ndarray:
        return e.dots([(*(round(v) for v in e.at(x, y)), SCAR) for x, y in spots])

    return [
        nape, skull, ear,
        scars((22, 16), (22, 17), (23, 18), (23, 19), (39, 28), (38, 29), (37, 30), (36, 31), (35, 32), (34, 33), (33, 34), (37, 34), (36, 35), (35, 36), (38, 41), (37, 42), (36, 43)),
        e.stamp(NOSE, 19, 26, ink={"A": SKIN[2], "a": SKIN[3], "m": SKIN[2]} if behind else None),
        e.stamp(EYES[m.eyes], 26, 23), e.stamp(BROWS[m.brows], 25, 20), e.stamp(MOUTHS[m.mouth], 20, 39.4),
        scars((22, 32), (23, 31), (24, 31), (25, 30)),
        hair, *strap(e), e.stamp(COVER, 15.4, 23), wisp,
    ]


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)
    e.pose(0, 0, 1)
    body = shoulders(e)
    e.pose(-m.bow, m.dx, m.dy + 2, (34, 46))
    nape, *skull = whole_head(e, m)
    return pixel.stack([nape, *body, *skull], palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/varek/bust_{name}.png")


if __name__ == "__main__":
    main()
