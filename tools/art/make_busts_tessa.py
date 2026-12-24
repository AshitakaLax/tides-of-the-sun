"""Tessa's dialogue busts: 64x64, facing three-quarter left, one file per mood."""

from __future__ import annotations

import numpy as np

import palette
import pixel
from portrait import Easel, Look, Mood

R = palette.RAMPS
HAIR, SKIN, BOW, PINK, BLUE, GOLD = R["hair_caramel"], R["skin"], R["bow"], R["raspberry"], R["lapel"], R["brass"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.5)
for shade in (MID, BLUSH):
    palette.LINE_OF.setdefault(pixel.rgb(shade), SKIN[0])
INK = {
    "L": "#3a1c26", "l": "#a45f45", "W": "#ffffff", "w": "#f6ece4", "v": "#d8b9ae",
    "i": "#6a4315", "j": "#a87322", "k": "#e3b03c", "K": "#fbe081", "p": "#38211c",
    "B": HAIR[0], "b": HAIR[1],
    "M": "#7c2f38", "m": "#a8513f", "R": "#b8404e", "t": "#fff6ea", "q": "#ea7f7c",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH, "e": palette.mix(SKIN[2], R["coral_pink"][2], 0.85),
    "T": "#ffffff", "u": "#a9e0f0", "U": "#5fb0d8",
    "1": GOLD[0], "2": GOLD[1], "3": GOLD[2], "4": GOLD[3], "5": GOLD[4],
    "c": BOW[0], "C": BOW[1], "D": BOW[2], "E": BOW[3], "F": BOW[4],
    "6": R["leather"][0], "7": R["leather"][1], "8": R["leather"][2], "9": R["leather"][3],
    "x": R["white"][0], "X": R["white"][1], "y": R["white"][2], "Y": R["white"][3],
}

# Far eye, near eye. The bottom row of every grid is the same row of the face. They are the roundest in the party.
EYES = {
    "open": ("""
..LLLL.
.LLLLLL
LLiiiiL
.WWippw
.WWpppj
.jjpppk
.jkpppk
.jkkpWw
..kkkk.
..kKKk.
...lll.
""", """
...LLLLL..
.LLLLLLLL.
LLiiiiiiLL
L.WWippjwL
.wWWpppjj.
.wjjpppkj.
.wjkpppkk.
.wjkkpkWW.
..jkkkkWk.
..vkKKkkv.
...llll...
"""),
    "sad": ("""
...LLL.
.LLLLLL
LLiiiiL
LWWippw
.WWppjw
.jjpppk
.jkkpWw
..kkkWw
..kKKk.
...lll.
""", """
..LLLL....
.LLLLLLL..
LLiiiiiiL.
LwWWippwLL
.wWWpppjwL
.wjjpppkw.
.wjkkpkWW.
..jkkkkWW.
..vkKKkkw.
...llll...
"""),
    "fierce": ("""
LL.....
LLLLL..
.LLLLLL
.iiiiLL
.WWppjL
.WWpppk
.jjppkk
.jkkkWw
..kKKk.
...lll.
""", """
......LLL.
...LLLLLLL
.LLLLLLLLL
LLLiiiiiLL
L.WWpppjjL
.wWWpppkj.
.wjjpppkk.
.wjkkkkWW.
..vkKKkkv.
...llll...
"""),
    "aside": ("""
.LLLLL.
LLLLLLL
LiiiwLL
Wppjwww
Wpppwww
ippjwww
.jkkww.
..lll..
""", """
..LLLLLL..
.LLLLLLLL.
LLiiiiwwLL
LWWppjwwwL
.WWpppwww.
.ippppwww.
.jjkkjww..
..kKKkw...
...llll...
"""),
    "joy": ("""
..LLL..
.LLLLL.
LL...LL
L.....L
.......
.......
""", """
...LLLL...
..LLLLLL..
.LL....LL.
LL......LL
L........L
..........
..........
"""),
    "shut": ("""
LL...LL
.LLLLL.
..LLL..
.L...L.
""", """
LL......LL
.LL....LL.
..LLLLLL..
.L..LL..L.
"""),
}
EYES["wink"] = (EYES["open"][0], """
LL........
.LLL....LL
...LLLLLL.
.L..LLL..L
..........
""")
# Far brow, near brow, and how many rows the brows sit above the eyes' usual top.
BROWS = {
    "calm": ("""
.BBBB
BBb..
""", """
..BBBBB.
BBBB..bB
""", 4),
    "high": ("""
.BBBb
BB...
""", """
..BBBBB.
BBBb.bBB
""", 5),
    "sad": ("""
...BBB
.BBBB.
BB....
""", """
.BB.....
BBBBBB..
...BBBBb
""", 4),
    "low": ("""
bB....
.BBBB.
...BBB
""", """
.....bBB
.BBBBBB.
BBBB....
""", 4),
    "cocked": ("""
.BBBB
BBb..
""", """
.....bBB
.BBBBBB.
BBBB....
""", 4),
}
# Rows, and the place of their top left pixel.
MOUTHS = {
    "soft": ("""
m.......m
.MMMMMMM.
..MttRM..
...fff...
""", 19, 41),
    "huge": ("""
mMMMMMMMMMm
.MtttttttM.
.MttttttRM.
.MRRRRRRRM.
..MRqqqRM..
...MMMMM...
""", 17.6, 40),
    "cheeky": ("""
........mm
mMMMMMMMM.
.MttttttM.
.MRRRRRM..
..MqqqM...
...MMM....
""", 18.6, 40),
    "firm": ("""
mMMMMMMMm
.MttttttM
..MMMMMM.
...fff...
""", 19, 41),
    "pout": ("""
..MMM..
.MqqqM.
M.MMM.M
..fff..
""", 20.4, 41),
    "waver": ("""
..MMMM..
.MRRRRMM
.M.MM..M
..fff...
""", 20, 41.4),
    "smug": ("""
m......mM
MM...MMM.
.MMMMM...
...ff....
""", 19, 41),
}
EXTRAS = {
    "blush": [("rrrr\n.rrr", 16, 38), (".rrrrr\nrrrrr.", 31, 38)],
    "puffed blush": [("rere\nerer\n.rrr", 15, 39), (".rererr\nrrererr\n.rrrrr.", 31, 38)],
    "tears": [("Tu\nuU", 17, 38), ("TuuT\nuTuU\n.uU.", 28, 37.4), ("Tu\nTu\nuU\n.u", 34, 40), ("T\nu\nU", 18, 41)],
    "glint": [("..T..\n..T..\nTTETT\n..T..\n..T..", 38, 22)],
}
NOSE = """
.f.
Af.
nn.
"""
BOW_FAR = """
..ccc......ccc..
.cEEDc....cDDDc.
cEEDDDc..cEDDDCc
cEDDDCCccEDDDCCc
cDDDCCcEDcDDCCCc
.cDDCCcDCcDCCCc.
.cDCCCcccCCCCc..
..cccc.cDccccc..
......cDCc......
"""
BOW_NEAR = """
..ccc..........
.cFFEc...cccc..
cFFEEDc.cFFEEc.
cFEEDDCcFFEEEDc
cEEDDCcEcEEDDDc
.cDDCCcDcDDDDCc
..ccCCccDDDCCCc
....cccccDCCCc.
.........cccc..
"""
BELL = """
..111..
.13431.
1354321
1344321
1111111
1331221
.11111.
"""
STAR = """
....1....
...141...
11.1431.1
145544331
.1344321.
..13321..
.1432221.
.121.121.
..1...1..
"""
WING = """
......xx
...xxxYx
.xxYYYYx
xYYyYYyx
.xxxYyx.
..xyyx..
...xx...
"""
SMALL_STAR = """
..4..
44544
.333.
.3.3.
"""
FIST = """
...6666.....
..699986666.
.69998899986
.SAAS8SAAS86
SAaaSSAaaS86
SaafSSaafS86
SSffSSSffS76
.SSS66SSS776
...67777776.
....666666..
"""

MOODS = {
    "neutral": Mood(),
    "huge_grin": Mood("open", "high", "huge", bow=-6, extras=("blush",)),
    "wink": Mood("wink", "high", "cheeky", bow=-8, dx=1, extras=("blush", "glint")),
    "determined": Mood("fierce", "low", "firm", bow=4, dx=-1, dy=1),
    "pouting": Mood("aside", "low", "pout", bow=5, dy=1, shrug=2, extras=("puffed blush",)),
    "teary": Mood("sad", "sad", "waver", bow=5, dy=1, shrug=1, extras=("blush", "tears")),
    "proud": Mood("shut", "high", "smug", bow=-10, dy=1, extras=("blush",), hand=True, frown=-4),
}


def pigtail_far(e: Easel) -> np.ndarray:
    tail = e.part("hair_caramel", (17, 17), (11, 15.5), (5, 18), (1.4, 24), (0.6, 31), (3, 37), (0.4, 43, 0), (6.4, 40), (8, 45.6, 0), (10, 39), (11, 32), (14, 27))
    tail.strand(1, 4, (13, 20), (9.6, 28), (9, 34), (7, 42))
    tail.strand(1, 1.6, (6, 20), (3.4, 27), (4, 34), (4, 39))
    tail.strand(3, 2.6, (12, 17), (6, 20), (3, 26), (2.6, 32))
    tail.strand(3, 1.6, (12, 20), (8, 25), (7, 32), (6, 38))
    tail.strand(4, 1.2, (9, 18.4), (5.6, 21), (4, 25))
    return tail.layer()


def pigtail_near(e: Easel) -> np.ndarray:
    tail = e.part("hair_caramel", (46, 17), (53, 14.5), (59.4, 17.6), (63, 24), (63.4, 32), (60.6, 38), (63.6, 43.6, 0), (58, 41.6), (57.6, 48, 0), (53.6, 43), (50.4, 47.6, 0), (50.6, 38), (49, 29))
    tail.strand(1, 5, (62, 21), (61, 30), (57, 38), (57, 46))
    tail.strand(1, 1.8, (50, 22), (54, 30), (54, 38), (52, 45))
    tail.strand(3, 3, (49, 18), (55, 19), (58, 25), (57.4, 33))
    tail.strand(3, 1.8, (50, 25), (52, 32), (51.6, 41))
    tail.strand(4, 1.4, (52.6, 17.4), (56, 20), (57.6, 25))
    return tail.layer()


def ends(e: Easel, far: bool) -> np.ndarray:
    """The two ends of a bow, which hang down over the pigtail."""
    if far:
        end = e.part("bow", (12, 22, 0), (16, 23, 0), (12.4, 31), (10.4, 37.4, 0), (8, 34.4, 0), (4.6, 36, 0), (8, 28))
        end.strand(1, 1.8, (15, 24), (11.4, 30), (9.6, 36))
        end.strand(3, 1.4, (12, 24), (9, 29), (7, 34))
    else:
        end = e.part("bow", (47, 27, 0), (50.4, 26, 0), (53.6, 33), (54, 41, 0), (51.4, 38.6, 0), (48.4, 40, 0), (49, 33))
        end.fill(end.mask, 3)
        end.strand(2, 2, (50, 27), (52, 33), (52.6, 40))
    return end.layer()


def back(e: Easel) -> np.ndarray:
    skull = e.part("hair_caramel", (14, 26), (15, 16), (20.4, 9), (28, 6), (36, 6), (42.4, 11), (45.6, 18), (46.4, 28), (45.6, 35), (43, 41), (36, 44), (20, 40))
    skull.blob(1, (44, 22), (43, 32), (39, 40), (37, 46), (53, 46), (55, 20), (48, 15))
    return skull.layer()


def shoulders(e: Easel, hand: bool) -> list[np.ndarray]:
    """Puffed sleeves, the ruffled blouse with its star, and the pink vest with blue lapels."""
    neck = e.part("skin", (27, 40, 0), (27.4, 50), (26, 58, 0), (40, 58, 0), (37.6, 49), (37.6, 40, 0))
    neck.blob(1, (25.4, 42, 0), (27.4, 49), (32, 51.5), (39, 54, 0), (40, 40, 0))
    far = e.part("cream", (15, 52), (8.4, 53), (4, 58), (3, 70, 0), (17, 70, 0), (19, 57))
    far.strand(3, 3, (15, 53.4), (8.6, 55.4), (5.8, 61))
    far.strand(1, 1.6, (10.6, 56), (8, 61), (8, 68))
    near = e.part("cream", (48, 50.5), (55, 52), (60.6, 57), (62.6, 70, 0), (45, 70, 0), (44, 57))
    near.strand(1, 4.6, (62, 58), (60, 65), (58, 70))
    near.strand(1, 1.8, (52, 54), (55, 60), (55, 68))
    near.strand(3, 2.4, (50, 52), (55, 54), (58.4, 60))
    blouse = e.part("cream", (26, 50, 0), (40, 49, 0), (42, 70, 0), (21, 70, 0))
    blouse.strand(1, 1.6, (27, 57), (27.6, 62), (27, 68))
    blouse.strand(1, 1.6, (36, 57), (35.6, 62), (36, 68))
    blouse.strand(3, 1.6, (30, 58), (30.6, 63), (30, 68))
    vest_l = e.part("raspberry", (25.6, 48.6, 0), (18.6, 50.6), (12.6, 54.4), (12, 70, 0), (24, 70, 0), (27, 58))
    vest_l.strand(3, 2.6, (17.6, 53), (14.8, 57), (14.4, 68))
    vest_l.strand(1, 2, (21, 58), (20.4, 63), (21, 70))
    vest_r = e.part("raspberry", (40.4, 46.6, 0), (46, 48.6), (52, 53), (53.6, 70, 0), (36.4, 70, 0), (38, 60))
    vest_r.strand(1, 5, (52.4, 55), (52, 62), (52, 70))
    vest_r.strand(3, 2, (46, 50.6), (48.4, 55), (48, 62))
    for vest, edge in ((vest_l, ((18.6, 50.4), (12.8, 54.4), (12.4, 69))), (vest_r, ((45.6, 48.4), (51.8, 53), (53, 69)))):
        vest.pen(GOLD[2], *edge)
    lapel_l = e.part("lapel", (26.4, 46.4, 0), (23.4, 48), (19.6, 53.4), (21, 58.4, 0), (25.4, 63, 0), (27.4, 57), (28, 52))
    lapel_l.strand(3, 1.6, (24.4, 48), (21.6, 53), (22, 57))
    lapel_l.pen(GOLD[3], (26.4, 47), (23.4, 48.6), (20, 53.6), (21.2, 58.4), (25.4, 62.6))
    lapel_r = e.part("lapel", (39.4, 44.6, 0), (42.6, 46.6), (45.6, 52), (43.6, 57.6, 0), (37.4, 63, 0), (36.4, 57), (37.6, 50))
    lapel_r.strand(1, 2.4, (44.4, 52), (42, 57), (37.6, 61))
    lapel_r.strand(3, 1.4, (40, 47), (40, 53), (38, 58))
    lapel_r.pen(GOLD[3], (39.8, 45.4), (42.4, 47), (45.2, 52), (43.4, 57.2), (37.4, 62.6))
    ruffle = e.part("cream", (26.4, 49.4), (25.4, 53), (28, 56.4), (31, 55.2), (34, 56.6), (37.6, 54.4), (39, 50.4), (38, 47.6), (32, 51.4))
    ruffle.fill(ruffle.mask, 3)
    for x in (28, 31.4, 34.8):
        ruffle.strand(1, 1.3, (x, 51.4), (x - 0.4, 54), (x + 0.4, 57))
    layers = [neck.layer(), far.layer(), near.layer(), blouse.layer(), vest_l.layer(), vest_r.layer(), lapel_l.layer(), lapel_r.layer(), ruffle.layer(),
              e.stamp(SMALL_STAR, 21, 52), e.stamp(SMALL_STAR, 39, 50), e.stamp(WING, 44, 55), e.stamp(STAR, 27, 52)]
    if hand:
        cuff = e.part("leather", (33, 56), (38, 55), (42, 57.6), (47, 64), (50, 72, 0), (38, 72, 0), (33, 63)).rim(3, 0, -1)
        cuff.strand(1, 2.6, (35, 64), (39, 68), (42, 74))
        cuff.pen(GOLD[2], (43, 57), (41, 62), (36, 66))
        cuff.pen(GOLD[1], (44, 58), (42, 63), (37, 67))
        layers += [cuff.layer(), e.stamp(FIST, 25, 51)]
    return layers


def head(e: Easel) -> list[np.ndarray]:
    """A round face, a fringe that falls in points, one lock on each side, and the curl on top."""
    face = e.part("skin", (15, 18), (13.8, 26), (14.2, 31), (13.8, 35), (15.4, 39.6), (19, 43.8), (23, 46.4), (27, 46.8), (32, 45), (37.6, 41.4), (41.6, 36), (43.6, 27), (43.6, 16), (30, 10))
    hair = e.part("hair_caramel", (30, 5), (21, 7), (14, 12.6), (11, 20), (10.4, 28), (11.8, 34), (9.4, 40.6, 0), (14, 37), (15, 31), (15.4, 23.4, 0), (17.6, 25, 0), (20.4, 18, 0), (24, 24.6, 0), (26.4, 17, 0),
                  (29.6, 23, 0), (32, 16.6, 0), (36.4, 22.4, 0), (37.4, 18, 0), (40.6, 25), (41, 32), (39.4, 38), (42, 46.6, 0), (45, 40), (47.4, 32), (47.4, 22), (44.4, 12.6), (38.6, 7), (33, 4.6))
    ear = e.part("skin", (41, 31), (43.4, 29), (46, 30), (46, 34), (43.6, 37.4), (41, 37)).strand(1, 2, (44.6, 31), (44, 34), (42.6, 36))
    face.blob(MID, (40, 27), (38.5, 36), (32, 42.2), (26, 45), (27, 49), (36, 47), (46, 37), (46, 24))
    face.fill(pixel.shift(hair.mask, 1, 2), MID)
    face.blob(3, (15, 33), (14.6, 36), (17, 40.4), (20, 40.4), (20, 37))
    for width, *path in ((4.4, (46, 13), (45.6, 24), (44, 34), (42, 45)), (3, (11, 26), (12.4, 32), (13, 36), (10, 41)), (2, (15.4, 24), (15.6, 18), (19.6, 12)), (2.4, (22.6, 24), (22, 17), (26, 9)),
                         (2.2, (28.6, 24), (28.4, 15), (31, 8)), (2.4, (35.4, 23), (35, 15), (33.4, 8)), (1.8, (40.4, 27), (41, 19), (37.6, 10))):
        hair.strand(1, width, *path)
    for width, *path in ((2.6, (12.6, 24), (14, 16.6), (20.6, 10)), (2.6, (18.4, 25), (18.6, 16), (25, 8.6)), (2.6, (25, 24.6), (25.4, 15), (29.6, 8)), (2.4, (31, 23), (31.4, 14), (32.4, 8.6)),
                         (2.4, (38.6, 21), (38.4, 14.4), (35, 8.8)), (1.6, (43.4, 24), (44, 31), (42, 40))):
        hair.strand(3, width, *path)
    for width, *path in ((1.6, (15, 18), (17.6, 13.4), (21.6, 10.2)), (1.6, (19.6, 17.6), (21.4, 13), (24.6, 10)), (1.2, (26.4, 14.6), (28.4, 11))):
        hair.strand(4, width, *path)
    curl = e.pen((30.4, 5.4), (28.6, 3.4), (29.6, 1.2), (32.4, 0.2), (35.8, 1.4))
    curl |= e.pen((31.4, 5.4), (29.6, 3.6), (30.6, 1.8), (32.4, 1.2), (35.2, 2))
    img = pixel.new(e.w, e.h)
    pixel.paint(img, curl, HAIR[2])
    pixel.paint(img, curl & ~pixel.shift(curl, 1, 1), HAIR[3])
    return [e.layer(img), face.layer(), ear.layer(), hair.layer()]


def bows(e: Easel) -> list[np.ndarray]:
    return [e.stamp(BOW_FAR, 7, 9), e.stamp(BELL, 11, 17), e.stamp(BOW_NEAR, 40, 10), e.stamp(BELL, 43, 18)]


LOOK = Look(EYES, BROWS, MOUTHS, EXTRAS)


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)

    def turn(share: float = 1) -> None:
        e.pose(-m.bow * share, m.dx, m.dy + 2, (33, 50))

    turn(0.5)  # the pigtails lag behind the head
    layers = [pigtail_far(e), ends(e, True), pigtail_near(e), ends(e, False)]
    turn()
    layers.append(back(e))
    e.pose(0, 0, 1 - m.shrug)
    layers += shoulders(e, m.hand)
    turn()
    return pixel.stack(layers + head(e) + [e.stamp(NOSE, 21, 37)] + LOOK.draw(e, m) + bows(e), palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/tessa/bust_{name}.png")


if __name__ == "__main__":
    main()
