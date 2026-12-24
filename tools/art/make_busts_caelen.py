"""Caelen's dialogue busts: 64x64, facing three-quarter left, one file per mood. Dry: only `pier` is soaked."""

from __future__ import annotations

import numpy as np

import palette
import pixel
from portrait import Easel, Look, Mood

R = palette.RAMPS
HAIR, SKIN = R["hair_brown"], R["skin"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.5)
for shade in (MID, BLUSH):
    palette.LINE_OF[pixel.rgb(shade)] = SKIN[0]
INK = {
    "L": "#33202a", "l": "#a45f45", "W": "#ffffff", "w": "#f2ecea", "v": "#c9bcc4",
    "i": "#1f3a78", "j": "#3a74bc", "k": "#6fb0e4", "K": "#b4e0f6", "p": "#1b2348",
    "B": HAIR[0], "b": HAIR[1],
    "M": "#7c2f38", "m": "#a8513f", "R": "#b8404e", "t": "#fff6ea", "q": "#ea7f7c",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH, "e": palette.mix(SKIN[2], R["coral_pink"][2], 0.85),
    "T": "#ffffff", "u": "#a9e0f0", "U": "#5fb0d8",
    "c": R["cream"][1], "C": R["cream"][2], "D": R["cream"][3], "O": R["cream"][0],
    "1": R["brass"][0], "2": R["brass"][1], "3": R["brass"][2], "4": R["brass"][3], "5": R["brass"][4],
    "6": R["leather"][0], "7": R["leather"][1], "8": R["leather"][2], "9": R["leather"][3],
}

EYES = {
    "open": ("""
..LLLL.
LLLLLLL
LiiiiiL
.WWppjw
.WWppjw
.jpppjw
.jjpkkw
..kKKk.
..ll...
""", """
..LLLLLL..
LLLLLLLLL.
L.iiiiiiLL
..WWppijwL
.wWWppijw.
.wjppppjw.
.wjjppkkw.
..kkKKKk..
...llll...
"""),
    "soft": ("""
.......
.LLLLL.
LLLLLLL
LiiiiiL
.WWppjw
.jpppjw
.jjpkkw
..kKKk.
..lll..
""", """
..........
..LLLLLL..
LLLLLLLLL.
L.iiiiiiLL
.wWWppijwL
.wjppppjw.
.wjjppkkw.
..lkKKkl..
...llll...
"""),
    "aside": ("""
.LLLLL.
LLLLLLL
LiiiwwL
Wppjwww
WWpjwww
jppkww.
.kKk...
..ll...
""", """
..LLLLLL..
LLLLLLLLL.
LLiiiiwwLL
.WWppjwwwL
.WWppjwww.
.jpppkwww.
..kKKkww..
...llll...
"""),
    "round": ("""
..LLLL.
.LLLLLL
LLwwwwL
LwwiiwL
.wWWpjw
.wWWpjw
.wjppjw
.wwjkww
..wwww.
...ll..
""", """
..LLLLLL..
.LLLLLLLL.
LLwwwwwwLL
L.wwiijwwL
.wwWWppjww
.wwWWppjww
.wwjpppjww
.wwwjkkwww
..wwwwww..
...llll...
"""),
    "fierce": ("""
LLL....
LLLLLL.
..LLLLL
.WWppLL
.WWppjL
.jppjkw
..kKKk.
...ll..
""", """
.....LLLL.
..LLLLLLLL
LLLLLLLLL.
LLLippijwL
.wWWppijw.
.wjppjkkw.
..jkKKKk..
...llll...
"""),
    "wince": ("""
LLLL...
..LLLL.
....LLL
..LLL..
.LL....
.......
""", """
.....LLLL.
.LLLLLLLLL
LLLippijwL
.wWWppjkw.
..jkKKkww.
...llll...
"""),
}
BROWS = {
    "calm": ("""
.BBBB
BBBb.
""", """
..BBBBBb
BBBBBbBB
""", 4),
    "high": ("""
.BBBB
BBB..
""", """
..BBBBB.
BBBB.bBB
""", 7),
    "sad": ("""
...BBB
.BBBB.
BBB...
""", """
.BBB....
BBBBBBB.
...BBBBB
""", 5),
    "low": ("""
BBb...
BBBBB.
..BBBB
""", """
.....BBB
.BBBBBBB
BBBBBB..
""", 3),
}
MOUTHS = {
    "soft": ("""
......m
.MMMMM.
..ff...
""", 20, 43),
    "smile": ("""
m.......m
MM.....MM
..MMMMM..
...fff...
""", 19, 42),
    "shy": ("""
......MM
.MM.MM..
M..M....
..ff....
""", 20, 42),
    "gasp": ("""
..MMM..
.MRRRM.
.MRRRM.
.MqqqM.
..MMM..
""", 20, 42),
    "firm": ("""
.MMMMMMM
m.......
...ff...
""", 20, 43),
    "grit": ("""
MMMMMMMM.
MttvttvtM
MMMMMMMMM
MtvttvtM.
.MMMMMM..
""", 19, 41.6),
}
EXTRAS = {
    "blush": [("rrrr\n.rrr", 16, 39), (".rrrr\nrrrr.", 25, 39)],
    "deep blush": [("errer\nrerer\n.rrr.", 16, 39), (".rrer\nrrerr\n.rrrr", 25, 39), ("rrr\nrrr", 21, 39)],
    "sweat": [("..U.\n.UTU\nUTuU\nUuuU\n.UU.", 37, 21)],
    "cold sweat": [("..U.\n.UTU\nUTuU\nUuuU\n.UU.", 37, 25), (".U.\nUTU\nUuU\n.U.", 15, 38)],
}
NOSE = """
.ff.
Aaf.
Anf.
nnn.
"""
PLASTER = """
...nnnn.
nnnDDDCn
nDDCvDCn
nDCvDvCn
.nDvCDCn
.nDDCCnn
.nnnn...
"""
CLASP = """
..1111.
.134421
1345542
1445332
1343321
.12221.
..111..
"""
FIST = """
..666666.....
.69999988666.
6988888888876
6666668888876
6999998888876
.666666888876
.699998888876
..66666888776
.699998888766
"""

MOODS = {
    "neutral": Mood(),
    "gentle_smile": Mood("soft", "calm", "smile", bow=-7, extras=("blush",)),
    "embarrassed": Mood("aside", "sad", "shy", bow=6, shrug=1, extras=("deep blush", "sweat")),
    "startled": Mood("round", "high", "gasp", bow=-7, dx=1, dy=-1, shrug=2),
    "resolute": Mood("fierce", "low", "firm", bow=3, dx=-1, dy=1),
    "pained": Mood("wince", "low", "grit", bow=8, dy=2, shrug=1, extras=("cold sweat",), hand=True),
}


def shoulders(e: Easel, hand: bool) -> list[np.ndarray]:
    """Collar, breastplate, the shoulder guard on his right and the cloak pinned over both shoulders."""
    neck = e.part("skin", (25.5, 40, 0), (26, 50), (24, 60, 0), (43, 60, 0), (40, 50), (40, 38, 0))
    neck.blob(1, (24, 42, 0), (26, 51), (32, 54), (41, 55, 0), (42, 38, 0))
    chest = e.part("leather", (14, 58, 0), (52, 56, 0), (54, 70, 0), (12, 70, 0))
    chest.blob(1, (38, 56), (54, 56), (54, 68), (40, 68))
    for ray in ((24, 58), (28.5, 57), (33, 58)):
        chest.pen(R["brass"][2], (28.5, 66), ray)
    guard = e.part("steel", (17, 52), (9, 54.5), (4.4, 61), (3.6, 70, 0), (18, 70, 0), (21, 58))
    guard.strand(3, 4, (18, 53.5), (10, 56.5), (6.5, 64))
    guard.strand(4, 1.6, (13, 55), (8.6, 59))
    guard.strand(1, 3, (20, 56), (17, 62), (17, 68))
    guard.pen(R["brass"][2], (3, 63), (9, 62.5), (18, 63.5))
    guard.pen(R["brass"][1], (3, 64), (9, 63.5), (18, 64.5))
    collar = e.part("cream", (25, 49.5, 0), (22, 52), (25, 60, 0), (31, 63, 0), (28, 56))
    collar.strand(1, 2, (25, 51), (27, 57), (30.5, 62))
    near = e.part("cream", (39.5, 46.5, 0), (45, 49.5), (42, 57), (31, 63.5, 0), (35, 57))
    near.strand(1, 3, (44.5, 50), (41, 57), (33, 62))
    far_cloak = e.part("blue", (22.5, 50.5, 0), (15, 53), (13.5, 57), (18, 61), (27.5, 65.5, 0), (29.5, 61.5, 0), (24.5, 57))
    far_cloak.strand(3, 2.4, (22, 52.5), (16.5, 54.5), (16, 58))
    far_cloak.strand(1, 2, (21.5, 54), (22.5, 59), (28, 64))
    cloak = e.part("blue", (43.5, 47.5, 0), (51, 50.5), (58, 54.5), (61.6, 61), (62, 71, 0), (30, 71, 0), (28.5, 64, 0), (37, 61), (42, 55.5))
    cloak.strand(1, 9, (63, 58), (55, 63), (40, 69))
    cloak.strand(1, 3, (52, 52), (47, 58.5), (34, 64.5))
    cloak.strand(0, 1.3, (57, 55), (50, 61.5), (40, 65))
    cloak.strand(3, 2.4, (45, 50), (42.5, 57), (33, 63))
    cloak.strand(3, 2.4, (50.5, 52), (57, 55.5), (60, 60.5))
    layers = [neck.layer(), chest.layer(), guard.layer(), collar.layer(), near.layer(), far_cloak.layer(), cloak.layer(),
              e.stamp(CLASP, 17, 55), e.stamp(CLASP, 41, 56)]
    if hand:
        arm = e.part("cream", (44, 58, 0), (52, 59), (59, 63), (63, 73, 0), (42, 73, 0)).rim(3, 0, -1)
        arm.strand(1, 2.4, (48, 63), (54, 63), (60, 68))
        bracer = e.part("leather", (34, 58), (40, 56.4), (48, 58, 0), (49, 73, 0), (34, 73, 0)).rim(3, 0, -1)
        bracer.strand(1, 3, (36, 63), (42, 62), (49, 64))
        bracer.pen(R["brass"][2], (45, 57), (46, 62), (46, 66))
        layers += [arm.layer(), bracer.layer(), e.stamp(FIST, 25, 55)]
    return layers


def head(e: Easel) -> list[np.ndarray]:
    nape = e.part("hair_brown", (42, 26), (51, 24), (52.5, 32), (54.5, 37.5, 0), (49.5, 38), (50, 45, 0), (45.5, 42), (43.5, 48.5, 0), (40.5, 41))
    nape.fill(nape.mask, 1)
    nape.strand(2, 2, (50, 28), (49.5, 34), (52.5, 37))
    nape.strand(0, 1.4, (46, 32), (47, 38), (46, 42))
    face = e.part("skin", (15.5, 18), (14.6, 26), (15.4, 30), (14.6, 34.5), (15.6, 40), (18.6, 45), (22.4, 48.6), (26.5, 49.4), (32, 47.6), (38.5, 43), (42.4, 37), (44, 27), (44, 16), (30, 10))
    ear = e.part("skin", (42, 31), (44.5, 28), (48.4, 28.6), (48.8, 33), (46, 38.4), (42.5, 39.5))
    ear.strand(1, 2.6, (46.6, 30), (46.4, 34), (43.6, 37))
    # Tousled hair that never lies flat: tufts all round, one long lock between the eyes.
    hair = e.part("hair_brown", (12.6, 36.5, 0), (11.6, 29), (8, 27, 0), (10.8, 21.5), (8.4, 16.5, 0), (13.4, 13.5), (13.6, 7.5, 0), (20, 7.6), (23, 2.4, 0), (28, 4.8), (34.5, 0.8, 0), (36, 4.2), (43.5, 4.4, 0),
                  (43.4, 8), (50.4, 11.5, 0), (48.8, 16), (54, 22, 0), (50.8, 25), (52.6, 31.5, 0), (47.5, 28), (44, 30.5), (43.4, 38.5, 0), (40.8, 31), (39.8, 23.5), (38, 17.5, 0), (35.4, 23, 0), (32.6, 17, 0),
                  (29.6, 22, 0), (28, 17.5, 0), (24.6, 28, 0), (21.8, 18, 0), (18, 23.4, 0), (16.8, 18.5, 0), (14.4, 27))
    face.blob(MID, (40.5, 27), (39, 37), (32.5, 44), (26, 47.4), (27, 51), (36, 49), (46, 38), (46, 24))
    face.fill(pixel.shift(hair.mask, 1, 2), MID)
    face.blob(3, (16, 34), (15.4, 38), (17.6, 42), (20.4, 41.5), (20, 38))
    # Locks fall from a crown at the back: shade between them, light where they bend.
    for width, *path in ((3, (12, 29), (12.6, 21), (18, 14)), (2.4, (17, 22), (18.5, 16), (25, 10)), (2.6, (22.6, 22), (23.5, 15), (31, 8.5)), (2.4, (28.6, 21), (29, 15), (34, 9)),
                         (2.6, (33, 21), (34, 14), (37, 9)), (2.6, (38.6, 22), (40, 15), (39, 9)), (6, (47, 12), (48, 21), (46, 30)), (3, (42, 37), (42, 28), (44, 18)),
                         (1.8, (13, 9), (18, 9.5), (24, 7)), (1.8, (24, 3.6), (28, 6), (33, 6.5)), (2, (52, 22), (48, 19), (43, 11))):
        hair.strand(1, width, *path)
    for width, *path in ((2.4, (11, 20), (14, 15.5), (20, 11)), (2.8, (19.6, 23), (20, 17), (26.5, 10.5)), (2.6, (25.6, 23), (26, 17), (31.5, 10)), (2.2, (31, 20), (31.6, 15), (35.5, 9.5)),
                         (2.4, (36, 22), (37, 16), (38, 10)), (2, (44.6, 24), (44.5, 17), (42, 10)), (1.8, (34, 2.4), (32, 5.6), (27, 7)), (1.6, (42.5, 5.5), (39, 6.6), (36.5, 6.4))):
        hair.strand(3, width, *path)
    for width, *path in ((1.6, (12.6, 18), (15.5, 14.6), (19, 12)), (1.8, (20.6, 18), (22, 14.6), (26, 11)), (1.5, (26.8, 17), (28.4, 13.4), (30.6, 11))):
        hair.strand(4, width, *path)
    hair.strand(0, 1.2, (49, 14), (50, 20), (48.6, 26))
    return [nape.layer(), face.layer(), ear.layer(), hair.layer()]


LOOK = Look(EYES, BROWS, MOUTHS, EXTRAS, lid=29)


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)
    e.pose(0, 0, 1 - m.shrug)
    layers = shoulders(e, m.hand)
    e.pose(-m.bow, m.dx, m.dy + 1, (34, 52))
    skull = head(e)
    return pixel.stack(skull[:1] + layers + skull[1:] + LOOK.draw(e, m) + [e.stamp(NOSE, 20, 37), e.stamp(PLASTER, 30, 38.4)], palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/caelen/bust_{name}.png")


if __name__ == "__main__":
    main()
