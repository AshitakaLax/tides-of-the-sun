"""Levi's dialogue busts: 64x64, facing three-quarter left, one file per mood.

He is a grown man: a longer face, smaller eyes, a beard. The haft of the hammer lies across his shoulders while he shows
off, and it is gone when he means what he says.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from portrait import Easel, Look, Mood, Part

R = palette.RAMPS
HAIR, SKIN, BEARD, CYAN, GOLD, BRONZE = R["hair_sandy"], R["skin_sun"], R["beard"], R["cyan"], R["brass"], R["dark_brass"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.6)
EDGE = palette.mix(SKIN[1], BEARD[3], 0.6)
for shade in (MID, BLUSH, EDGE):
    palette.LINE_OF.setdefault(pixel.rgb(shade), SKIN[0])
INK = {
    "L": "#33201f", "l": "#96563a", "W": "#ffffff", "w": "#f4ebe2", "v": "#cdb6a6",
    "i": "#44260f", "j": "#80501f", "k": "#b27a36", "K": "#e6b872", "p": "#28150f",
    "B": "#4a2c1d", "b": "#7a5231",
    "M": "#561f24", "m": "#8a4732", "G": R["leather"][0], "H": R["leather"][1], "I": R["leather"][2], "J": R["leather"][3], "R": "#8f3136", "t": "#fffaf0", "g": "#d9c9bd", "q": "#dd7a70",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH, "e": palette.mix(SKIN[2], R["coral_pink"][2], 0.9),
    "x": BEARD[1], "y": BEARD[2], "z": BEARD[3],
    "T": "#ffffff", "u": "#a9e0f0", "U": "#5fb0d8",
    "1": GOLD[0], "2": GOLD[1], "3": GOLD[2], "4": GOLD[3], "5": GOLD[4],
    "6": BRONZE[0], "7": BRONZE[1], "8": BRONZE[2], "9": BRONZE[3], "0": BRONZE[4],
    "c": CYAN[1], "C": CYAN[2], "D": CYAN[3], "E": CYAN[4],
}

EYES = {
    "open": ("""
.LLLL..
LLLLLLL
LiiiiLL
.WWpijw
.WWppjw
..jpkkw
..kKk..
..lll..
""", """
...LLLLL..
.LLLLLLLLL
LLiiiiiiLL
L.WWppijwL
..WWppjjw.
..jjppkkw.
...kKKk...
...llll...
"""),
    "lazy": ("""
.......
.LLLLL.
LLLLLLL
LiipijL
.WWppjw
..jpkkw
..kKk..
..lll..
""", """
..........
...LLLLLL.
.LLLLLLLLL
LLiippiiLL
..WWppjjw.
..jjppkkw.
...kKKk...
...llll...
"""),
    "bright": ("""
.LLLL..
LLLLLL.
LiiiiLL
.WWpijw
.WWppjw
.jjpkKw
..kKKk.
.lllll.
""", """
...LLLLL..
.LLLLLLLL.
LLiiiiiLLL
L.WWppijLL
..WWppjjw.
..jjppkKw.
...kKKKk..
..llllll..
"""),
    "wink": ("""
.LLLL..
LLLLLLL
LiiiiLL
.WWpijw
.WWppjw
..jpkkw
..kKk..
..lll..
""", """
...LLLL...
.LLLLLLLL.
LLL....LLL
L........L
..........
..........
"""),
    "aside": ("""
.LLLL..
LLLLLLL
LiiwwwL
Wppjwww
Wppjwww
jpkkww.
.kKk...
..lll..
""", """
...LLLLL..
.LLLLLLLL.
LLiiiwwwLL
LWWppjwwwL
.WWppjwww.
.jjpkkwww.
..kKKwww..
...llll...
"""),
    "round": ("""
..LLL..
.LLLLL.
LLwwwLL
.wiiiww
.wWWpjw
.wWppjw
.wjpkkw
..wkkw.
..wwww.
...ll..
""", """
...LLLL...
..LLLLLLL.
.LLwwwwLLL
L.wwiiiwwL
..wWWppjw.
..wWppjjw.
..wjppkkw.
..wwkkkww.
...wwwww..
....lll...
"""),
    "fierce": ("""
LL.....
LLLLL..
.LLLLLL
..iiiLL
.WWppjw
.vjpkkw
..kkk..
..lll..
""", """
......LLL.
...LLLLLLL
.LLLLLLLLL
LLLiiiiLL.
L.WWppjjw.
..vjppkkw.
...kkkk...
...llll...
"""),
    "soft": ("""
.......
.LLLLL.
LLLLLLL
LiiiiiL
.WWppjw
..jpkKw
..kKK..
..lll..
""", """
..........
..LLLLLL..
LLLLLLLLL.
L.iiiiiiLL
..WWppijwL
..jjppkKw.
...kKKKw..
...llll...
"""),
}
BROWS = {
    "calm": ("""
.BBBB.
BBBBBB
Bb....
""", """
..BBBBBb.
BBBBBBBBB
BBBb...bB
""", 4),
    "cocked": ("""
......
.BBBBB
BBBBBB
bB....
""", """
...BBBB..
.BBBBBBBb
BBBBb.bBB
BB......b
""", 6),
    "high": ("""
.BBBB.
BBBBBB
Bb....
""", """
..BBBBB..
.BBBBBBBb
BBBb..bBB
""", 7),
    "sad": ("""
...BBB
.BBBBB
BBBB..
bb....
""", """
.BB......
BBBBBB...
BBBBBBBBb
....bBBBB
""", 5),
    "low": ("""
bB.....
BBBBB..
.BBBBBB
...BBBB
""", """
......BBb
..BBBBBBB
BBBBBBBB.
BBBBb....
""", 3),
    "true": ("""
...BB.
.BBBBB
BBBBb.
""", """
..BBBB...
BBBBBBBB.
b...bBBBB
""", 5),
}
# The mouth sits in the beard, with the moustache above it.
MOUTHS = {
    "smile": ("""
...........m
M........MMM
MMM....MMMx.
.xMMMMMMx...
...qqqq.....
""", 17.4, 40.6),
    "grin": ("""
...........MM
M.......MMMtM
MMMMMMMMttttM
MtttttttttgM.
.MtttttttgM..
..MMtttgMM...
....MMMM.....
....qqq......
""", 17, 39.4),
    "smirk": ("""
..........MM
.......MMMtM
M..MMMMttttM
.MMMtttttgM.
...MMMMMMM..
.....qqq....
""", 17.6, 40),
    "waver": ("""
.........MM
MMM...MMMtM
.MtMMMttgM.
.MMtttMMM..
...MMMqq...
""", 18, 41),
    "gentle": ("""
M........M
MMM....MMM
..MMMMMM..
...qqqq...
""", 18.4, 41.4),
    "teeth": ("""
..MMMMMMMM..
.MttgttgttM.
MgttgttgttgM
MMMMMMMMMMMM
MtgttgttgtgM
.MttgttgttM.
..MMMMMMMM..
""", 17.6, 40),
    "oh": ("""
..MMMM..
.MRRRRM.
.MRRRRM.
.MRqqRM.
..MMMM..
""", 19.4, 41),
}
EXTRAS = {
    "blush": [("rrrr\n.rrr", 15.4, 35.6), (".rrrr.\nrrrrr.", 28, 36)],
    "deep blush": [("rer\nerer\n.rer", 15.2, 34.6), (".rerer.\nrererer\n.rerer.", 28, 35), (".rr\nrrr", 21, 35)],
}
SWEAT = "...U.\n..UTU\n.UTTU\nUTTuU\nUTuuU\n.UUU."
NOSE = """
..ff.
..aff
.Aaff
.Aafn
Aaaan
nnsnn
"""
MEDAL = """
...222...
.2244322.
.2435332.
243353332
235555532
233353332
.2335322.
.2232222.
...222...
"""
FIST = """
...66666666...
..6900980988..
.690098098897.
66888878878876
6SAaSAaSAaSa76
6SaaSaaSaaSs76
6SSaSSaSSaSS76
.6888CDC888776
.6888DED888776
..688CDC88776.
...777777776..
"""

# His right hand over his heart, the fingers free of the glove.
HEART = """
............GGGG..SSS...
........GGGGJJJJGSAAaS..
....66GGJJJJIIIIGAAaaS..
...6994JJIIIIIHHGaaasSSS
..69883IIIIIIIIIGnnnAAaS
.698834IIHIIHIIHGAAaaaaS
69883JIIIIIIIIIIGaaaassS
G8834JIIIIIIIIIIGnnnAAaS
GI834IIIHIIHIIHHGAAaaaaS
GG34IIIIIIIIIIHHGaaaassS
"""

MOODS = {
    "neutral": Mood("open", "calm", "smile", bow=-3, extras=("hammer",)),
    "big_grin": Mood("bright", "cocked", "grin", bow=-7, dy=-1, extras=("hammer",)),
    "flexing_smirk": Mood("wink", "cocked", "smirk", bow=-2, dx=-5, extras=("flex",)),
    "flustered": Mood("aside", "sad", "waver", bow=5, dy=1, shrug=2, extras=("deep blush", "sweat")),
    "sincere": Mood("soft", "true", "gentle", bow=3, dx=1, extras=("heart",)),
    "angry": Mood("fierce", "low", "teeth", bow=4, dx=-1, dy=1, shrug=1, extras=("hammer",)),
    "speechless": Mood("round", "high", "oh", bow=-3, dx=1, dy=-1, shrug=1, extras=("blush",)),
}


def haft(e: Easel) -> list[np.ndarray]:
    """The handle across his shoulders, behind his neck: leather on the left, brass and two cyan slits on the right."""
    def along(x: float) -> float:
        return 54 - (x + 2) * 0.33

    def bar(ramp: str, x0: float, x1: float, thick: float) -> Part:
        return Part(e, ramp, e.limb_mask([(x0, along(x0)), (x1, along(x1))], [thick, thick])).rim(3, 0, -1).rim(1, 0, 1).rim(1, 0, 2)

    wood = bar("wood", -3, 52, 5.4)
    wrap = bar("leather", -3, 14, 6)
    for x in range(-2, 16, 4):
        wrap.pen(0, (x, along(x) - 3), (x + 2.4, along(x) + 3))
    neck = bar("dark_brass", 52, 61, 7.4)
    for x in (54.4, 58):
        neck.fill(e.pen((x, along(x) - 1.6), (x, along(x) + 1.6)), CYAN[3]).fill(e.pen((x + 1, along(x) - 1.6), (x + 1, along(x) + 1.6)), CYAN[2])
    iron = e.part("anchor_iron", (60.6, 22, 0), (66, 20, 0), (66, 50, 0), (62.6, 48, 0), (60, 34)).rim(3, -1, 0)
    return [wood.layer(), wrap.layer(), iron.layer(), neck.layer()]


def shoulders(e: Easel) -> list[np.ndarray]:
    """An open shirt, the blue coat with its golden scrolls, a leather guard on his right and layered bronze on his left."""
    neck = e.part("skin_sun", (22, 40, 0), (22, 50), (17, 56, 0), (25, 70, 0), (32, 70, 0), (43, 54, 0), (42, 46), (42, 36, 0))
    neck.blob(1, (22, 44, 0), (24, 53), (32, 56.4), (43, 53, 0), (43, 38, 0))
    neck.pen(1, (24, 60), (26.4, 62), (27, 66)).pen(3, (20, 58), (22.6, 61))
    shirt_far = e.part("cream", (20, 47, 0), (13.6, 52), (17, 60), (24.6, 71, 0), (28, 71, 0), (24, 62), (21, 54))
    shirt_far.strand(1, 2.2, (20.6, 50), (21, 57), (26, 69)).rim(3, -1, 0)
    shirt = e.part("cream", (42, 46, 0), (45.6, 50), (41, 59), (32, 71, 0), (28, 71, 0), (34, 61), (39, 54))
    shirt.strand(1, 2.4, (44.6, 50), (40, 60), (33, 70))
    far = e.part("royal_blue", (14, 52.6, 0), (7, 55), (1.4, 60), (-2, 72, 0), (24, 72, 0), (18.6, 62))
    far.strand(3, 2.6, (12, 55), (6, 58.4), (2.6, 65)).strand(1, 2.2, (12, 60), (14, 66), (14, 72))
    pad = e.part("leather", (12, 52.4, 0), (5, 54.6), (-1, 60), (-2, 65, 0), (6, 66, 0), (13, 62, 0)).rim(3, 0, -1).rim(1, 0, 1).rim(1, 1, 0)
    pad.pen(1, (0, 62.6), (6, 63), (12, 59.6))
    near = e.part("royal_blue", (47, 47, 0), (54, 51), (62, 56), (66, 72, 0), (30, 72, 0), (38, 61), (43, 54))
    near.strand(1, 8, (64, 56), (58, 63), (46, 72)).strand(1, 2, (48, 55), (45, 63), (41, 71))
    stand = e.part("royal_blue", (44, 40, 0), (50.6, 39.4, 0), (52, 46), (48, 54), (37, 71, 0), (31.6, 71, 0), (40, 58), (44.4, 49))
    stand.strand(3, 2, (46, 42), (47, 48), (43, 56))
    border = stand.mask & ~pixel.shift(stand.mask, 1, 0)
    for k, tone in ((0, GOLD[2]), (1, GOLD[3])):
        stand.fill(pixel.shift(border, k, 0), tone)
    stand.rim(GOLD[3], 0, -1)
    for x, y in ((48, 45), (45.4, 52), (41, 59)):  # curls of golden thread
        stand.fill(e.pen((x - 1.4, y + 1.6), (x, y - 1), (x + 1.4, y + 0.6)), GOLD[3])
    hem = e.part("royal_blue", (14, 52, 0), (17.6, 60), (25, 72, 0), (18.6, 72, 0), (11, 58)).rim(GOLD[3], 1, 0).rim(GOLD[2], 2, 0)
    for x, y in ((13.4, 57), (17, 64)):
        hem.fill(e.pen((x - 1.4, y + 1.4), (x, y - 1), (x + 1.4, y + 0.6)), GOLD[2])
    strap = e.part("leather", (55, 52, 0), (58, 56, 0), (40, 66), (30, 73, 0), (23, 73, 0), (38, 62)).rim(3, 0, -1).rim(1, 0, 1)
    cap = e.part("dark_brass", (49, 53.6), (53, 48.6), (59, 47.6), (66, 51, 0), (66, 63, 0), (57, 63.4), (50.4, 60))
    cap.strand(3, 3, (51.4, 53), (56, 50), (63, 51.4)).strand(4, 1.4, (53.6, 51.6), (57, 50), (61, 50.6)).strand(1, 3.4, (52, 59.4), (58, 61.6), (66, 61))
    lame = e.part("dark_brass", (52, 60.6), (58, 63), (66, 62.4, 0), (66, 74, 0), (54, 74, 0)).rim(3, 0, -1).rim(1, -1, 0)
    cap.fill(e.pen((50, 58.4), (55, 61.2), (66, 60.6)), GOLD[3])
    for x, y in ((53, 56), (58, 58), (62.6, 57.6)):  # rivets
        cap.fill(pixel.disc(e.w, e.h, *e.at(x, y), 1), BRONZE[4])
        cap.fill(pixel.disc(e.w, e.h, *e.at(x + 1, y + 1), 1), BRONZE[1])
    return [neck.layer(), shirt_far.layer(), shirt.layer(), far.layer(), pad.layer(), hem.layer(), near.layer(), stand.layer(), strap.layer(), lame.layer(), cap.layer(), e.stamp(MEDAL, 42, 55, True)]


def head(e: Easel) -> list[np.ndarray]:
    nape = e.part("hair_sandy", (42, 22), (52, 22), (54, 32), (58, 38, 0), (52.6, 38.4), (55, 45.6, 0), (49, 43), (47, 49, 0), (42, 44))
    nape.fill(nape.mask, 1)
    nape.strand(2, 2, (51, 27), (51, 34), (55.6, 37.6))
    nape.strand(0, 1.4, (47, 32), (49, 39), (47.4, 45))
    face = e.part("skin_sun", (16, 16), (14.8, 24), (15.6, 28), (14.4, 33), (15, 38), (16.6, 43), (19.4, 47.6), (23.6, 50.6), (28, 51), (33, 49), (39, 44), (42.8, 37), (44, 27), (44, 14), (30, 8))
    ear = e.part("skin_sun", (42, 28.6), (44.6, 26.4), (48.4, 27), (49, 31), (46.4, 37), (42.6, 38))
    ear.strand(1, 2.6, (46.8, 28), (46.6, 32), (43.8, 35.6))
    face.blob(MID, (41, 22), (39.6, 34), (33, 40), (27, 44), (28, 50), (38, 48), (46, 36), (46, 20))
    face.blob(3, (16.4, 31), (15.6, 34.6), (17.6, 38), (20.4, 37.6), (20, 34.6))
    face.blob(3, (21, 17), (19.6, 20), (20, 22.6), (24, 22.8), (25.6, 19.4), (24, 16.6))
    # The beard begins under the ear, runs along the jaw and closes over the lip.
    beard = e.part("beard", (43.6, 27.6, 0), (45, 33.6), (42.8, 40.4), (39, 46.4), (35.4, 49.4, 0), (34, 52.4), (31.4, 52.8, 0), (29.6, 54.8), (26.6, 54.4, 0), (24.6, 55), (22.6, 53, 0), (20, 52), (18, 49), (16, 45), (14.4, 40), (14.6, 35.6, 0),
                   (16, 38.6), (18, 39.6), (21, 37.6), (25, 37.2), (29.6, 39), (34, 39.4), (38.4, 35.6), (40.6, 27.6, 0))
    beard.blob(1, (45, 30), (42, 38), (35.6, 44.6), (30, 48), (27, 57), (37, 53), (46, 42))
    for width, *path in ((1.8, (16, 41), (17.6, 46), (21, 50)), (1.6, (34, 41), (34, 45), (30.6, 50)), (1.6, (20, 47), (22, 51), (24.6, 53.4)), (1.4, (27, 47.6), (27.6, 51), (26.6, 54)), (1.4, (37.6, 38), (37, 42), (34, 46))):
        beard.strand(1, width, *path)
    for width, *path in ((1.8, (19, 39.6), (23, 38.2), (26, 38.6)), (1.8, (15.8, 38), (16.4, 42.6), (18.6, 47)), (1.6, (22, 48.4), (23.6, 51), (26, 53)), (1.6, (41.4, 30), (40.4, 35), (37.6, 40)), (1.4, (30, 41), (31.6, 44), (30, 48))):
        beard.strand(3, width, *path)
    for x, y in ((18, 43), (20.6, 46.6), (24.4, 47.6), (32.6, 45.6), (36.4, 42.6), (39, 38.6), (29, 50), (25.6, 51), (33, 41)):  # single hairs
        beard.pen(3, (x, y), (x + 0.6, y + 2)).pen(1, (x + 1.6, y + 0.6), (x + 2, y + 2.4))
    # Where it meets the cheeks there is no line, only a paler edge.
    cheek = face.mask & ~beard.mask
    soft = beard.mask & (pixel.shift(cheek, 0, 1) | pixel.shift(cheek, 1, 0) | pixel.shift(cheek, -1, 0)) & (np.arange(e.h)[:, None] < e.at(20, 47)[1])
    beard.fill(soft, EDGE)
    whiskers = beard.layer()
    whiskers[(whiskers[..., 3] == pixel.INNER) & face.mask] = 0
    # Swept back from the forehead by a year of wind, with a few locks that came loose.
    hair = e.part("hair_sandy", (13.6, 35, 0), (12, 28.6), (7.4, 28.6, 0), (10, 23.6), (5, 20.6, 0), (9.4, 16.4), (10.6, 10.6), (14.4, 6.6), (14, -0.4, 0), (19.6, 3.4), (26, -0.6, 0), (28.4, 2.4), (35, 1), (43, 1.4, 0), (43, 4.8),
                  (49, 7.6), (56, 8, 0), (52.8, 12.6), (60, 17, 0), (54.4, 19), (60, 26.4, 0), (53.4, 25.6), (55, 33.6, 0), (48.6, 29.4), (45.6, 27.6), (43.4, 32.6, 0), (41.6, 26), (40.4, 19.6), (37, 15.4), (31, 12.8), (26.4, 13.6),
                  (24.6, 17.6, 0), (22.6, 14.4), (18.8, 18), (17.4, 23.6, 0), (16.4, 20), (14.8, 26))
    face.fill(pixel.shift(hair.mask, 1, 2) & ~hair.mask, MID)
    lock = e.part("hair_sandy", (36, 12), (38.6, 16), (39.4, 21.4), (37.8, 27, 0), (37, 21.4), (33.6, 16.4), (31, 12, 0))
    for width, *path in ((2.4, (12.6, 30), (11.6, 22), (16, 12)), (2.2, (7.6, 21), (11.6, 18), (15.4, 10)), (2, (16.4, 20), (18, 13), (23, 7)), (2.2, (24, 14), (25, 8), (29, 4)), (2.6, (34, 13), (34, 8), (31, 4)),
                         (2.6, (41, 22), (40.6, 14), (35, 7)), (3, (47, 28), (47, 19), (41, 9)), (2.6, (56, 25), (50.6, 20), (46, 12)), (2, (56.6, 16.6), (50, 13), (44, 6.6)), (1.8, (53, 9), (46, 7.6), (39, 4))):
        hair.strand(1, width, *path)
    for width, *path in ((2.2, (10, 26), (10.6, 19), (14.4, 10)), (2.4, (15.4, 22), (16, 13.6), (21, 5.6)), (2, (15, 1.6), (16.6, 5), (14.6, 9)), (2.6, (21, 14.6), (21.6, 9), (26, 3)), (2.4, (29.6, 12), (29.4, 7), (30.4, 3)),
                         (2.8, (38, 16), (37, 10), (33, 4.6)), (2.6, (44, 24), (43.6, 15), (38, 6)), (2.4, (52, 23.6), (48.6, 16), (42.6, 7)), (1.8, (57.4, 17.6), (52, 15), (47, 9)), (1.6, (52.6, 31), (50.4, 26), (49, 21))):
        hair.strand(3, width, *path)
    for width, *path in ((1.5, (12.4, 17), (14, 13), (16.6, 9.4)), (1.6, (21.6, 11), (23, 7), (26, 4)), (1.8, (36, 11.4), (35, 7.6), (32.6, 5)), (1.6, (42, 14.6), (40.6, 10), (37.4, 6.4)), (1.4, (48, 14), (45.6, 10), (42.6, 7.4))):
        hair.strand(4, width, *path)
    hair.strand(0, 1.1, (30.6, 12.6), (31.6, 8), (30.4, 4))
    hair.strand(0, 1.1, (51.6, 27), (49.6, 21), (46, 15))
    lock.strand(3, 1.6, (33.6, 13), (37, 17), (38.2, 23)).rim(1, 1, 0)
    return [nape.layer(), face.layer(), ear.layer(), whiskers, hair.layer(), lock.layer()]


LOOK = Look(EYES, BROWS, MOUTHS, EXTRAS, lid=26)


def flexed(e: Easel) -> list[np.ndarray]:
    """His left arm, bent beside his head: a good deal of muscle, and the gauntlet with its lights."""
    arm = e.part("skin_sun", (43, 62), (46.6, 53.4), (52.6, 50), (58.6, 53), (66, 58, 0), (66, 72, 0), (42, 72, 0))
    arm.strand(3, 3.6, (46, 58.6), (49.6, 53.6), (54.6, 53)).strand(1, 4, (46, 68), (54, 63), (66, 66)).pen(1, (58, 54), (56.6, 57), (52.6, 59))
    plate = e.part("dark_brass", (51.4, 35, 0), (61.6, 34, 0), (65, 42), (68, 56), (62, 59.4), (57, 56), (53, 45))
    plate.strand(3, 2.6, (53, 36), (54.4, 44), (58, 54)).strand(1, 4, (62, 36), (65, 46), (66, 58)).fill(e.pen((53, 41), (58, 42.4), (65, 40.6)), GOLD[3]).fill(e.pen((53, 42), (58, 43.4), (65, 41.6)), 0)
    lamp = "..444..\n.4CDC2.\n4CDEDC2\n4CEDCC2\n4CDCCc2\n.4CCc2.\n..222.."
    return [arm.layer(), plate.layer(), e.stamp(lamp, 56, 46, True), e.stamp(FIST, 49, 24, True)]


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)
    e.pose(0, 0, 2 - m.shrug)
    layers = (haft(e) if "hammer" in m.extras else []) + shoulders(e)
    muscle = flexed(e) if "flex" in m.extras else []
    if muscle:
        layers = layers[:-3] + layers[-1:]
    hand = [e.stamp(HEART, 10, 53)] if "heart" in m.extras else []
    e.pose(-m.bow, m.dx, m.dy + 2, (34, 50))
    skull = head(e)
    marks = Mood(m.eyes, m.brows, m.mouth, extras=tuple(x for x in m.extras if x in EXTRAS))
    face = LOOK.draw(e, marks) + [e.stamp(NOSE, 19.6, 32)]
    drop = [e.stamp(SWEAT, 41, 13)] if "sweat" in m.extras else []
    return pixel.stack(skull[:1] + layers + hand + skull[1:4] + face + skull[4:] + muscle + drop, palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/levi/bust_{name}.png")


if __name__ == "__main__":
    main()
