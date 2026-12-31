"""Jen's dialogue busts: 64x64, facing three-quarter left, one file per mood.

A grown woman: a longer face, smaller eyes and a longer neck than the children have. Her moods differ by little,
an eyebrow or one corner of the mouth, and only when she laughs does she forget to be careful.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from portrait import Easel, Look, Mood, Part

R = palette.RAMPS
HAIR, SKIN, GOLD, TEAL, CLOTH = R["sage_hair"], R["skin"], R["crown_brass"], R["sage_teal"], R["sage_robe"]
VIOLET, MINT = R["sage_violet"], R["sage_scarf"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.36)
for shade in (MID, BLUSH):
    palette.LINE_OF[pixel.rgb(shade)] = SKIN[0]
INK = {
    "L": "#2a161f", "l": "#a45f45", "W": "#ffffff", "w": "#f4ebe4", "v": "#cfb9b2",
    "i": "#472519", "j": "#7d4a2b", "k": "#b57d47", "K": "#e2b377", "p": "#24121a",
    "B": HAIR[0], "b": HAIR[1],
    "M": "#84323c", "m": "#b0594a", "q": "#d6766a", "R": "#8e3440", "t": "#fff6ea", "Q": "#ea7f7c",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH,
    "1": GOLD[0], "2": GOLD[1], "3": GOLD[2], "4": GOLD[3], "5": GOLD[4],
    "g": R["dome_glass"][0], "G": R["dome_glass"][1], "h": R["dome_glass"][2], "H": R["dome_glass"][3],
}

# Almond eyes with a long outer lash, far and near. The bottom row of every grid is the same row of the face.
EYES = {
    "calm": ("""
..LLLL.
.LLLLLL
LLiiiiL
.WWppjw
.WWppkw
.wjpKkw
..jkkw.
...lll.
""", """
...LLLL...
.LLLLLLLL.
LLiiiiLLLL
L.WWppjwLL
..WWppkjw.
..wjppKkw.
...jkKkw..
....llll..
"""),
    # Past the person she talks to, with the lower lids up: the smile has gone into them.
    "aside": ("""
..LLLL.
.LLLLLL
LLwiiiL
LwwWppj
.wwWppk
..wjkKl
...lll.
""", """
...LLLL...
.LLLLLLLL.
LLwwiiiLLL
L.wwWppjLL
..wwWppkj.
..lwjkKkl.
...lllll..
"""),
    "level": ("""
.LLLLL.
LLLLLLL
LLLLLLL
.WippjL
.WWppkw
.wjpKkw
..jkkw.
...lll.
""", """
...LLLL...
.LLLLLLLL.
LLLLLLLLLL
LLiippiLLL
L.WWppjwL.
..WWppkjw.
..wjpKkw..
....llll..
"""),
    "reading": ("""
LL.....
LLLLLL.
.LLLLLL
.LiiiiL
.WppjwL
.WppkKw
..jkkw.
...lll.
""", """
.....LLLL.
..LLLLLLLL
.LLLLLLLLL
LLLiiiiLL.
L.WppjwwL.
..WppkKww.
...jkkw...
....llll..
"""),
    "down": ("""
..ssss.
.aaaaaL
LLLLLLL
LwiiijL
.WjppkL
.wjpkw.
..jkk..
...lll.
""", """
..ssssss..
.aaaaaaaL.
LLLLLLLLLL
LLwiijjiLL
..wWjppkL.
..wwjpkkw.
...wjkkw..
....llll..
"""),
    "shut": ("""
..LLL..
.LLLLL.
LLL..LL
L.....L
.......
""", """
...LLLL...
..LLLLLLL.
.LLL..LLLL
LL......LL
L........L
..........
"""),
    "soft": ("""
..LLLL.
.LLLLLL
LiiiiLL
.WWppjL
.WWppkw
.jjpkKw
.jkKKKw
..kKKw.
..llll.
""", """
...LLLL...
.LLLLLLLL.
LLiiiiiLLL
L.WWppijLL
..WWppjkw.
..jjppkKw.
..jkkKKKw.
...kKKKw..
...lllll..
"""),
}
BROWS = {
    "calm": ("""
..BBB.
BBBBBB
B.....
""", """
...BBBBB.
.BBBBBBBB
BBBb....b
""", 5),
    "one up": ("""
......
......
......
bBBBB.
BBBBBB
""", """
...BBBB..
.BBBBBBBB
BBB....BB
b.......b
""", 8),
    "low": ("""
......
BBBB..
.BBBBB
....BB
""", """
.....BBBB
..BBBBBBB
BBBBBB...
BB.......
""", 4),
    "sad": ("""
....BB
..BBBB
BBBB..
BB....
""", """
.BBB.....
BBBBBB...
...BBBBB.
......bBB
""", 5),
    "glad": ("""
.BBBB.
BBBBBB
B....B
""", """
..BBBBB..
.BBBBBBBB
BBB...bBB
""", 7),
    "soft": ("""
..BBBB
BBBBB.
BB....
""", """
..BBB....
BBBBBBBB.
BB...BBBB
""", 5),
}
MOUTHS = {
    "private": ("""
........m
M......M.
.MMMMMM..
..qqqq...
...ff....
""", 19, 41),
    "kept in": ("""
.........ss
........M.s
.......MM..
mMMMMMMM...
...ff......
""", 19, 40),
    "level": ("""
......MMm
MMMMMMM..
..qqqq...
...ff....
""", 19, 42),
    "small": ("""
.MMMMMM
m......
..qqq..
...ff..
""", 19, 42),
    "pressed": ("""
.MMMMMm.
m.....mM
..fff...
""", 20, 42),
    "laugh": ("""
m..........m
MMMMMMMMMMMM
.MtttttttttM
.MttttttttM.
..MRRRRRRM..
...MQQQQM...
....MMMM....
""", 18.6, 39.6),
    "true": ("""
M........M
mM......Mm
.MMMMMMMM.
...qqqq...
....ff....
""", 18.6, 40.4),
}
EXTRAS = {
    "blush": [("rr\nrr", 18, 37), (".rrrrr\nrrrrr.", 30, 37)],
}
NOSE = """
.f..
Aaf.
.nn.
"""

MOODS = {
    "neutral": Mood("calm", "calm", "private", bow=-3),
    "hidden_smile": Mood("aside", "calm", "kept in", bow=3, dy=0.6),
    "raised_eyebrow": Mood("level", "one up", "level", bow=-6),
    "focused": Mood("reading", "low", "small", bow=5, dx=-1, dy=1),
    "regretful": Mood("down", "sad", "pressed", bow=9, dy=2.4, shrug=1),
    "laughing": Mood("shut", "glad", "laugh", bow=-8, dx=-1, dy=-0.4, extras=("blush",)),
    "tender": Mood("soft", "soft", "true", bow=5, dy=1, extras=("blush",)),
}


def plait(e: Easel, width: float, *points: tuple, bead: bool = True, twist: bool = False) -> np.ndarray:
    """A braid along a curve: strands that slant to the middle from both sides, with a gold bead near its end.
    With `twist` they all slant one way, like a cord, which is all that a thin one has room for."""
    line = np.array(e.curve(list(points), closed=False))
    steps = np.concatenate([[0], np.cumsum(steady.hypot(*(line[1:] - line[:-1]).T))])
    yy, xx = np.mgrid[0:e.h, 0:e.w]
    img = pixel.new(e.w, e.h)
    far = (xx[..., None] + 0.5 - line[:, 0]) ** 2 + (yy[..., None] + 0.5 - line[:, 1]) ** 2
    near = far.argmin(axis=2)
    ahead, behind = np.minimum(near + 1, len(line) - 1), np.maximum(near - 1, 0)
    dx, dy = line[ahead, 0] - line[behind, 0], line[ahead, 1] - line[behind, 1]
    side = np.round((dy * (xx + 0.5 - line[near, 0]) - dx * (yy + 0.5 - line[near, 1])) / steady.hypot(dx, dy), 6)
    mask = far.min(axis=2) <= (width / 2) ** 2
    if twist:
        beat, right = steps[near] + side * 1.1, side > 0
    else:
        beat, right = steps[near] - np.abs(side) * 0.9 + np.where(side > 0, 2, 0), side > 0
    dark = beat % (3 if twist else 4) < 1
    pixel.paint(img, mask, palette.mix(HAIR[3], HAIR[4], 0.3))
    pixel.paint(img, mask & right, palette.mix(HAIR[2], HAIR[3], 0.5))
    pixel.paint(img, mask & dark, HAIR[1])
    if bead:
        end = steps[-1]
        band = mask & (steps[near] > end - 5.4) & (steps[near] < end - 2.8)
        pixel.paint(img, band, GOLD[2])
        pixel.paint(img, band & ~right, GOLD[3])
    return e.layer(img)


def pins(e: Easel) -> list[np.ndarray]:
    """Three brass pins in the knot at the back of her head."""
    out = []
    for (ax, ay), (bx, by) in (((45, 11.6), (54, 4.4)), ((47, 14.6), (57.4, 10.4)), ((48, 18), (57.6, 17.4))):
        shaft = pixel.new(e.w, e.h)
        pixel.paint(shaft, e.pen((ax, ay), (bx, by)), GOLD[2])
        tip = e.limb_mask([e.at(bx - (bx - ax) * 0.18, by - (by - ay) * 0.18), e.at(bx, by)], [2.6, 1.8])
        pixel.paint(shaft, tip, GOLD[2])
        pixel.paint(shaft, tip & ~pixel.shift(tip, 0, 1), GOLD[3])
        out.append(e.layer(shaft))
    return out


def back(e: Easel) -> list[np.ndarray]:
    """Long hair down her back, with a few strands in the wind."""
    long = e.part("sage_hair", (14, 26), (22, 10), (40, 8), (51, 17), (54, 27), (55.4, 36), (59.4, 43), (62.4, 49, 0), (58.8, 49), (61, 56), (60, 66, 0), (8, 66, 0), (7, 57), (4.4, 54, 0), (8.4, 48), (11, 36))
    long.fill(long.mask, 1)
    for tone, width, *path in ((2, 3.4, (52, 24), (53.6, 36), (57, 48), (57.6, 62)), (2, 2.4, (47, 40), (51, 50), (52, 64)), (0, 1.6, (50, 34), (53.6, 46), (55, 60)), (0, 1.4, (45, 44), (48, 54), (48, 64)),
                               (3, 1.6, (54, 34), (57.6, 44), (59, 54)), (2, 2.4, (11.6, 40), (10.4, 50), (10, 62)), (0, 1.4, (14, 42), (13, 52), (13.6, 62))):
        long.strand(tone, width, *path)
    wisps = []
    for width, *path in ((1.7, (52, 31, 0), (56.6, 38), (63, 41, 0)), (1.6, (11, 34, 0), (7.6, 43), (1.6, 46, 0)), (1.7, (57, 50, 0), (60.6, 54), (63.4, 59.6, 0))):
        lock = Part(e, "sage_hair", e.strand(width, *path, tip=True))
        wisps.append(lock.fill(lock.mask, 2).rim(3, 0, -1).layer())
    return [*pins(e), *wisps, long.layer()]


def clothes(e: Easel) -> list[np.ndarray]:
    """Long neck, teal collar with a gold edge, the scarf, the violet front, and the gold guard on her right shoulder."""
    neck = e.part("skin", (27, 38, 0), (27.6, 47), (25, 53, 0), (32.6, 61, 0), (42.6, 52, 0), (39, 46), (39, 36, 0))
    neck.blob(1, (25, 38, 0), (27, 48), (32, 51.4), (39.6, 50, 0), (41, 36, 0))
    neck.pen(1, (29.6, 54), (31.6, 56), (32.4, 59))
    robe = e.part("sage_robe", (20, 53, 0), (10, 56), (6, 70, 0), (60, 70, 0), (57, 57), (46, 52, 0))
    robe.strand(1, 5, (58, 56), (54, 61), (52, 70)).strand(1, 2, (22, 60), (23, 64), (23, 70)).strand(1, 2, (47, 58), (46.6, 64), (46, 70))
    front = e.part("sage_violet", (24.6, 56, 0), (42.6, 55, 0), (42, 70, 0), (25, 70, 0))
    front.rim(1, 2, 0).rim(1, 3, 0).rim(GOLD[3], -1, 0).rim(GOLD[2], 1, 0)
    sleeve = e.part("sage_teal", (50, 54, 0), (57, 55.6), (61.6, 61), (62, 70, 0), (52, 70, 0)).rim(3, 0, -1).rim(1, 1, 0)
    cap = e.part("crown_brass", (47.6, 51.4, 0), (54, 52), (59.6, 56), (61, 60.6, 0), (55, 58.6), (49, 58, 0)).rim(3, 0, -1).rim(1, 0, 1)
    behind = e.part("sage_teal", (24.6, 47, 0), (30, 50), (39, 47), (43.4, 41, 0), (45, 48), (38, 54), (27, 54))
    behind.fill(behind.mask, 1)
    left = e.part("sage_teal", (25.4, 43.4, 0), (22, 47), (22, 53), (29.6, 61, 0), (32.6, 60, 0), (28.4, 54), (26.6, 49))
    left.rim(GOLD[3], 1, 0).rim(3, -1, 0)
    right = e.part("sage_teal", (42.4, 40.6, 0), (45.8, 45), (45.4, 53), (36, 61, 0), (32.6, 60, 0), (37.8, 54), (40.6, 48))
    right.rim(GOLD[3], -1, 0).rim(1, 1, 0)
    scarf = e.part("sage_scarf", (21.4, 46.6, 0), (15.4, 50), (14.6, 54.4), (21, 57.8), (32, 59.6), (43.6, 57.6), (52, 53.4), (52.6, 49), (46.6, 44.6, 0), (46.4, 49.6), (40, 54), (32, 55.4), (25, 52.6), (21.8, 49.6))
    scarf.strand(1, 1.8, (16, 51), (23, 56), (32.6, 57.8), (42, 55.8)).strand(1, 1.8, (50.6, 50), (47, 54), (40, 57.4))
    scarf.strand(3, 1.8, (19.4, 48), (20.4, 51.6), (26, 54.6)).strand(3, 2, (34, 56.6), (42, 54.4), (48.4, 50)).strand(3, 1.4, (16, 53.4), (22, 56.8), (29, 58.4))
    scarf.pen(0, (21, 52.6), (27, 56), (35, 56.8))
    jewel = e.stamp("""
.343.
34h42
3hHG2
.3G2.
""", 31, 60, True)
    guard = e.part("crown_brass", (1.4, 66, 0), (2, 57.6), (6, 52), (11.4, 49), (16, 48, 0), (19, 53), (20.6, 59), (18.6, 66, 0))
    guard.strand(1, 5, (19.4, 53), (17.4, 59), (15, 67)).strand(3, 2.4, (4, 58), (7.6, 52.8), (14.2, 50)).strand(1, 1.4, (3, 62.6), (9, 63.6), (16, 61.4))
    guard.pen(4, (6.2, 53.4), (9.6, 51.2))
    guard.pen(1, (12.6, 58), (13, 54.4), (16, 53.4), (16.8, 56), (15, 57))
    stone = e.stamp("""
.ggg..
gHHhg.
gHhhGg
ghhGGg
.gGGg.
..gg..
""", 5, 54)
    return [behind.layer(), robe.layer(), front.layer(), neck.layer(), sleeve.layer(), cap.layer(), left.layer(), right.layer(), guard.layer(), jewel, scarf.layer(), stone]


def head(e: Easel) -> list[np.ndarray]:
    face = e.part("skin", (17, 18), (15.8, 25), (16.8, 29.6), (16, 33.6), (16.8, 38.4), (19.2, 43), (22.8, 47), (25.8, 48.2), (30.6, 46.6), (37, 42), (41, 36), (43, 27), (42, 15), (30, 9))
    ear = e.part("skin", (40.6, 31), (43, 28.6), (45.6, 29.6), (45.8, 33.4), (43.6, 38), (40.8, 38.4))
    ear.strand(1, 2.6, (44, 30), (43.6, 33.6), (41.6, 37)).rim(1, 0, 1)
    # Two soft wings from a parting, the near one gathered back to the pins.
    hair = e.part("sage_hair", (27.4, 14.4, 0), (22.4, 18.6), (18.4, 24.4), (17, 31), (17.6, 38), (15.2, 45), (15.6, 51.6, 0), (12, 46), (12.4, 38), (10.8, 30), (11.2, 20), (15.4, 11), (22.6, 5.4), (32, 3), (41.6, 5),
                  (48.6, 11), (51.6, 19), (50.4, 27.4), (46.6, 31.6), (43.8, 29), (42, 32, 0), (41, 24.6), (36.6, 17.6))
    face.blob(MID, (39.6, 27), (38.4, 35.6), (32.4, 42.4), (26, 46.6), (27, 50), (36, 47.6), (45, 37), (45, 24))
    face.fill(pixel.shift(hair.mask, 1, 2), MID)
    face.blob(3, (17.4, 33), (17, 36.4), (18.6, 40), (21, 39.6), (20.6, 36))
    for width, *path in ((2.4, (13.6, 42), (14, 30), (17, 20), (25, 11)), (2.6, (11.6, 27), (13.6, 17), (20, 9.6)), (3, (30, 14), (37, 17), (41.6, 25)), (2.6, (29, 9), (38, 10), (45, 18), (47, 27)),
                         (3, (44, 8), (49.6, 15), (50, 24)), (1.8, (27, 12), (27.4, 9), (30, 5))):
        hair.strand(1, width, *path)
    for width, *path in ((2.4, (15.4, 36), (15.6, 27), (19.4, 18), (25.6, 12.4)), (2.6, (13, 23), (16.4, 14), (23, 8)), (2.6, (30.4, 11.6), (38, 13), (43.6, 21), (44.6, 28)), (2.4, (31, 6), (40, 7), (46.4, 13.6), (48.4, 21))):
        hair.strand(3, width, *path)
    for width, *path in ((1.4, (15, 20), (17.6, 14.4), (22, 10)), (1.3, (33, 8), (39, 9.4), (43, 13)), (1.2, (34, 13), (39, 15.6), (42, 20))):
        hair.strand(4, width, *path)
    hair.strand(0, 1.2, (27.4, 14), (28, 9), (31, 5.4))
    earring = e.stamp("4\n3\n5\n2", 41, 38, True)
    band = plait(e, 3.2, (31, 10.6), (38, 11.4), (44.6, 15.4), (49.4, 21), bead=False, twist=True)
    braid = plait(e, 5, (45.6, 27), (46.6, 36), (46, 45), (47.6, 53), (47, 62))
    thin = plait(e, 3, (13.6, 34), (12.6, 43), (13.6, 50), (13.4, 57), twist=True)
    return [face.layer(), ear.layer(False), earring, thin, hair.layer(), band, braid]


LOOK = Look(EYES, BROWS, MOUTHS, EXTRAS, columns=(17, 27), lid=27)


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)

    def turn() -> None:
        e.pose(-m.bow, m.dx, m.dy + 1, (33, 52))

    turn()
    layers = back(e)
    e.pose(0, 0, 1 - m.shrug)
    layers += clothes(e)
    turn()
    return pixel.stack(layers + head(e) + [e.stamp(NOSE, 21, 37)] + LOOK.draw(e, m), palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/jen/bust_{name}.png")


if __name__ == "__main__":
    main()
