"""Ellie's dialogue busts: 64x64, facing three-quarter left, one file per mood."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

import palette
import pixel
from portrait import Easel, Part

R = palette.RAMPS
HAIR, SKIN = R["hair_honey"], R["skin"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.5)
for shade in (MID, BLUSH):
    palette.LINE_OF[pixel.rgb(shade)] = SKIN[0]
INK = {
    "L": "#3a1c26", "l": "#a45f45", "W": "#ffffff", "w": "#f6ece4", "v": "#d8b9ae",
    "i": "#5b3a1e", "j": "#96682a", "k": "#d6a53c", "K": "#f0cf6a", "p": "#33201f",
    "B": HAIR[0], "b": HAIR[1],
    "M": "#7c2f38", "m": "#a8513f", "R": "#b8404e", "t": "#fff6ea", "q": "#ea7f7c",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH, "e": palette.mix(SKIN[2], R["coral_pink"][2], 0.85),
    "T": "#ffffff", "u": "#a9e0f0", "U": "#5fb0d8",
    "g": R["green"][1], "G": R["green"][2], "h": R["green"][3],
    "c": R["coral_pink"][1], "C": R["coral_pink"][2], "D": R["coral_pink"][3], "Y": R["amber"][3], "y": R["amber"][2],
    "1": R["brass"][0], "2": R["brass"][1], "3": R["brass"][2], "4": R["brass"][3], "5": R["brass"][4],
}

# Far eye, near eye. The bottom row of every grid is the same row of the face.
EYES = {
    "open": ("""
..LLLL.
.LLLLLL
LLiiiiL
.WWppiw
.WWppjw
.jpppjw
.jjppkw
..kkkk.
..kKKk.
...lll.
""", """
...LLLLL..
.LLLLLLLL.
LLiiiiiiLL
L.WWppijwL
.wWWppijw.
.wjppppjw.
.wjjppjkw.
..jkkkkk..
..vkKKkv..
...llll...
"""),
    "wide": ("""
..LLLL.
.LLLLLL
LLiippL
LWWppiw
.WWppjw
.WWppjw
.jpppjw
.jjppWw
..kkkk.
..kKKk.
...lll.
""", """
...LLLLL..
.LLLLLLLL.
LLiippiiLL
L.WWppijwL
.wWWppijwL
.wWWppijw.
.wjppppjw.
.wjjppWWw.
..jkkkWW..
..vkKKkv..
...llll...
"""),
    "sad": ("""
...LLL.
.LLLLLL
LLiiiiL
LWWppjw
.WWppjw
.jpppjw
.jjpjkw
..kkkkw
..kKWw.
...lll.
""", """
..LLLL....
.LLLLLLL..
LLiiiiiiL.
LwWWppjwLL
.wWWppjwwL
.wjpppjww.
.wjjpjkww.
..jkkkkww.
..kKKWWw..
...llll...
"""),
    "fierce": ("""
LL.....
LLLLL..
.LLLLLL
.iippLL
.WWppjL
.WWppjw
.jppjkw
..kkKk.
...lll.
""", """
......LLL.
...LLLLLLL
.LLLLLLLLL
LLLiippiLL
L.WWppijwL
.wWWppijw.
.wjppjjkw.
..jkkKkk..
...llll...
"""),
    "aside": ("""
.LLLLL.
LLLLLLL
LiiiiwL
Wppjwww
Wppjwww
jpjkww.
.kKk...
..lll..
""", """
..LLLLLL..
.LLLLLLLL.
LLiiiiwwLL
LWWppjwwwL
.WWppjwww.
.jppjkwww.
..kKKkww..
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
# Far brow, near brow, and how many rows the brows sit above the eyes' usual top.
BROWS = {
    "calm": ("""
.BBBB
BBb..
""", """
..BBBBB.
BBBB..bB
""", 3),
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
""", 3),
}
# Rows, and the place of their top left pixel.
MOUTHS = {
    "soft": ("""
m.....m
.MMMMM.
..fff..
""", 20, 42),
    "grin": ("""
mMMMMMMMm
.MtttttM.
.MMRRRMM.
..MqqqM..
...MMM...
""", 19, 41.4),
    "waver": ("""
..MMMM..
.M....MM
..fff...
""", 20, 42),
    "firm": ("""
.......m
.MMMMMM.
..fff...
""", 20, 42),
    "wail": ("""
..MMMMM..
.MtttttM.
MRRRRRRRM
MRRqqqRRM
.MqqqqqM.
..MMMMM..
""", 20, 40.4),
    "shy": ("""
.MM..MM.
M..MM..m
...ff...
""", 20, 41.4),
}
CHEEKS = {
    0: [],
    1: [("rrrr\n.rrr", 16, 38), (".rrrrr\nrrrrr.", 31, 38)],
    2: [("errer\nrerer\n.rrr.", 16, 38), (".rrerrer\nrrerrerr\n.rrrrrr.", 30, 38), ("rrr\nrrr", 21, 38)],
}
TEARS = {
    "": [],
    "stream": [("Tu\nTu\nuU\nTu\nTu\nuU", 18, 38), ("TuU\nTuU\nTuU\n.Tu\n.TuU\n.TuU\n..Tu\n..uU", 31, 38)],
    "beads": [("uT\nTu", 15, 36), ("Tu.\nTTu\n.uU", 36, 36), ("T\nu", 17, 41), ("Tu\nuU", 38, 41)],
}
NOSE = """
.f.
Af.
nn.
"""
FLOWER = """
..DD.D..
.DCCDCD.
DCCcCcCD
.DcYYcCc
DCCyYcC.
DCcCCcCc
.CCc.Cc.
"""
BROOCH = """
..11111..
.1344431.
134525431
145525542
142212241
145525532
134525321
.1333321.
..11111..
"""
HAND = """
..SSSSS.....
.SAAAAASS...
SAaaaaaaaS..
SSSSSaaaaaS.
SAAAASaaaaaS
.SSSSaaaaaaS
.SAAASaaaaaS
..SSSSaaaafS
"""


@dataclass
class Mood:
    eyes: str = "open"
    brows: str = "calm"
    mouth: str = "soft"
    bow: float = 0  # the head in degrees, forward and down when positive
    dx: float = 0
    dy: float = 0
    shrug: float = 0  # shoulders up
    blush: int = 0
    tears: str = ""
    hand: bool = False  # on the compass, her habit when she is nervous
    frown: int = 0  # brows this many rows nearer to the eyes


MOODS = {
    "neutral": Mood(),
    "bright_smile": Mood("wide", "high", "grin", bow=-6, blush=1),
    "worried": Mood("sad", "sad", "waver", bow=4, dy=1, shrug=1, hand=True),
    "determined": Mood("fierce", "low", "firm", bow=3, dx=-1, dy=1),
    "crying": Mood("shut", "sad", "wail", bow=7, dy=1, shrug=1, blush=1, tears="stream", frown=-4),
    "joyful_tears": Mood("joy", "high", "grin", bow=-7, blush=1, tears="beads", frown=-2),
    "blushing": Mood("aside", "sad", "shy", bow=7, dy=1, shrug=2, blush=2),
}


def ponytail(e: Easel) -> list[np.ndarray]:
    """Loose and windblown, and the round back of the head."""
    wisp = e.part("hair_honey", (49, 36, 0), (53, 42), (52, 49), (48, 55, 0), (56, 51), (57, 42), (52, 33, 0))
    wisp.fill(wisp.mask, 1)
    tail = e.part("hair_honey", (47, 34), (50, 29.5), (55, 28.5), (60, 32), (61.5, 38), (60, 44), (62.5, 50, 0), (57.5, 47.5), (54.5, 53, 0), (54, 46), (51, 41))
    tail.strand(1, 5, (62.5, 32), (59, 40), (56, 45), (56, 54))
    tail.strand(1, 2, (50, 33), (56, 38), (58, 44), (62, 50))
    tail.strand(3, 3.4, (50, 32), (56, 32), (58.5, 37), (57, 42))
    tail.strand(4, 1.4, (53, 31.5), (57, 33), (58, 36))
    back = e.part("hair_honey", (14, 26), (15.5, 16), (21, 9), (29, 5.4), (38, 4.5), (46, 10), (50, 19), (50.5, 29), (49, 36), (45, 41), (36, 44), (20, 40))
    back.blob(1, (45, 22), (44, 32), (40, 40), (38, 46), (54, 46), (56, 20), (49, 15))
    back.strand(3, 2.6, (39, 6), (45, 11), (47.5, 18), (47, 24))
    back.strand(1, 1.4, (40, 8), (45, 16), (46.5, 27))
    back.strand(0, 1.3, (49, 17), (49, 26), (46, 34), (41, 41))
    return [wisp.layer(), tail.layer(), back.layer(), e.stamp(".GG\n.hG\nhG.\nGg.", 47, 32, True)]


def shoulders(e: Easel, hand: bool) -> list[np.ndarray]:
    neck = e.part("skin", (26.5, 40, 0), (27, 49), (25, 58, 0), (41, 58, 0), (38, 48), (38, 40, 0))
    neck.blob(1, (25, 42, 0), (27, 49), (32, 51.5), (39, 54, 0), (40, 40, 0))
    tunic = e.part("green", (24.5, 50, 0), (27, 54.5), (31, 57.5), (36, 55), (39.5, 48.5, 0), (43, 51), (46, 68, 0), (18, 68, 0), (20.5, 53))
    tunic.pen(R["brass"][2], (24.5, 51), (27, 55.5), (31, 58.5), (36, 56), (40, 49))
    tunic.blob(1, (33, 58), (39, 54), (44, 50), (44, 66), (33, 66))
    shawl = e.part("cream", (21.5, 52, 0), (14, 54), (9, 58), (6.5, 69, 0), (57, 69, 0), (55.5, 58.5), (50, 54), (42.5, 50, 0), (39, 55.5), (31, 62), (25.5, 58))
    shawl.strand(1, 5, (56, 59), (46, 63), (32, 65))
    shawl.strand(1, 2.4, (46, 53), (41, 58), (32, 62))
    shawl.strand(1, 1.8, (14, 56), (19, 60), (27, 62))
    shawl.strand(1, 2, (10, 61), (16, 64.5), (24, 65))
    shawl.strand(3, 3, (21, 53), (13, 56), (9, 62))
    shawl.strand(3, 2.4, (51, 56), (43, 60), (35, 62))
    layers = [neck.layer(), tunic.layer(), shawl.layer(), e.stamp(BROOCH, 22, 55, True)]
    if hand:
        sleeve = e.part("cream", (33, 62), (40, 58), (48, 59), (58, 63), (62, 72, 0), (32, 72, 0)).rim(3, 0, -1)
        sleeve.strand(1, 2, (40, 62), (46, 63.5), (54, 62))
        layers += [sleeve.layer(), e.stamp(HAND, 25, 56)]
    return layers


def head(e: Easel) -> list[np.ndarray]:
    """Face, bangs swept from a parting, a long lock on each side, the braided band and its flower."""
    face = e.part("skin", (15, 18), (14, 26), (14.8, 30), (14.2, 34), (15.3, 38.5), (18.5, 43), (22.8, 46.8), (26.5, 47.4), (31.5, 45.8), (37.5, 42), (41.8, 36), (44, 27), (44, 16), (30, 10))
    bangs = e.part("hair_honey", (31, 5), (21, 7.5), (13.5, 14), (10.6, 22), (10.4, 31), (12.6, 35), (12, 41.5, 0), (15, 36), (14.6, 30), (15.6, 22, 0), (17, 26, 0), (20, 20, 0), (21.5, 24.5, 0), (25, 19, 0),
                   (27.5, 23.5, 0), (30, 18, 0), (35, 22.5, 0), (36, 18.5, 0), (40, 24), (40.6, 32), (39.5, 38), (41, 45.5, 0), (44, 39), (46.5, 32), (47, 23), (44.5, 13), (39, 7.5), (33, 4), (35.5, 1.6), (38, 1.6, 0), (33.5, 1), (30, 2.6), (28.5, 5.5, 0))
    face.blob(MID, (40, 27), (38.5, 36), (32, 42.5), (26, 45.5), (27, 49), (36, 47), (46, 37), (46, 24))
    face.fill(pixel.shift(bangs.mask, 1, 2), MID)
    face.blob(3, (16, 33), (15, 36), (17, 40), (20, 40), (20, 37))
    bangs.strand(1, 4.5, (46, 13), (45, 24), (43, 34), (41, 45))
    bangs.strand(1, 3, (11, 26), (12, 32), (13.5, 36), (12, 42))
    bangs.strand(1, 2, (15.6, 24), (15, 18), (18.5, 12.5))
    bangs.strand(1, 2.2, (20, 22), (20, 17), (24, 10.5))
    bangs.strand(1, 1.6, (22.5, 25), (23, 19), (26, 13))
    bangs.strand(1, 2.4, (25, 21), (26, 15), (30, 8))
    bangs.strand(1, 2.2, (30, 20), (30.5, 14), (32, 8))
    bangs.strand(1, 2.4, (36, 21), (36, 15), (33.5, 9))
    bangs.strand(1, 1.6, (40.5, 27), (41, 19), (38, 12))
    bangs.strand(3, 2.4, (12.5, 24), (14, 17), (20, 10.5))
    bangs.strand(3, 2.6, (17.5, 22), (18.5, 15), (25, 9))
    bangs.strand(3, 2, (24, 18), (25, 14), (28, 10))
    bangs.strand(3, 2.4, (28, 19), (28.5, 14), (30.5, 9))
    bangs.strand(3, 2.6, (33.5, 19), (33.5, 14), (32.5, 10))
    bangs.strand(3, 2.4, (39, 20), (38.5, 14.5), (35, 9.5))
    bangs.strand(4, 1.5, (17.5, 18), (19.5, 13.5), (23, 10.5))
    bangs.strand(4, 1.3, (13.5, 19), (15.5, 14.5))
    bangs.strand(4, 1.2, (28.2, 15), (29.5, 11.5))
    bangs.strand(3, 1.6, (43, 24), (43.5, 31), (41.5, 38))
    layers = [face.layer(), bangs.layer()]

    band = e.pen((30, 5), (37.5, 8.5), (43, 16), (45.5, 26))
    band |= pixel.shift(band, 1, 0) | pixel.shift(band, 2, 0)
    img = pixel.new(e.w, e.h)
    for y, x in zip(*np.nonzero(band)):
        pixel.put(img, int(x), int(y), R["green"][(3, 2, 1, 2)[(2 * int(x) + int(y)) % 4]])
    pixel.paint(img, pixel.shift(band, 1, 0) & ~band, R["green"][0])
    return layers + [img, e.stamp(FLOWER, 42, 25, True)]


def features(e: Easel, m: Mood) -> list[np.ndarray]:
    layers = [e.stamp(rows, x, y) for rows, x, y in CHEEKS[m.blush]]
    freckles = [(17, 39), (19, 40), (25, 39), (31, 39), (33, 38), (35, 39)]
    layers.append(e.dots([(*(round(v) for v in e.at(x, y)), MID) for x, y in freckles]))
    for rows, x in zip(EYES[m.eyes], (16, 27)):
        layers.append(e.stamp(rows, x, 38 - len(rows.strip("\n").split("\n"))))
    *brows, up = BROWS[m.brows]
    for rows, x in zip(brows, (17, 28)):
        layers.append(e.stamp(rows, x, 28 - up - m.frown))
    layers.append(e.stamp(NOSE, 21, 37))
    layers.append(e.stamp(*MOUTHS[m.mouth]))
    return layers + [e.stamp(rows, x, y) for rows, x, y in TEARS[m.tears]]


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)

    def turn() -> None:
        e.pose(-m.bow, m.dx, m.dy + 1, (33, 50))

    turn()
    layers = ponytail(e)
    e.pose(0, 0, 1 - m.shrug)
    layers += shoulders(e, m.hand)
    turn()
    return pixel.stack(layers + head(e) + features(e, m), palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/ellie/bust_{name}.png")


if __name__ == "__main__":
    main()
