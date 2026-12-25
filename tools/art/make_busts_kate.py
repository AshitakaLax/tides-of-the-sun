"""Kate's dialogue busts: 64x64, facing three-quarter left, one file per mood."""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from portrait import Easel, Look, Mood

R = palette.RAMPS
HAIR, SKIN, COAT, TAN, CREAM = R["hair_gold"], R["skin"], R["coat"], R["tan_cuff"], R["sweater"]
GOLD, LEATHER = R["dark_brass"], R["backpack"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.55)
FRECKLE = palette.mix(SKIN[1], R["coral_pink"][1], 0.25)
RAINBOW = ("#7fd8ea", "#c2f3e4", "#f7ee9c", "#ffb765", "#f0859f", "#b58be0")
for shade in (MID, BLUSH, FRECKLE):
    palette.LINE_OF.setdefault(pixel.rgb(shade), SKIN[0])
for shade in RAINBOW:
    palette.LINE_OF.setdefault(pixel.rgb(shade), GOLD[0])
INK = {
    "L": "#3b2220", "l": "#a8644a", "W": "#ffffff", "w": "#f6ece4", "v": "#d8b9ae",
    "i": "#24503c", "j": "#35805a", "k": "#5fb87c", "K": "#b4eaa6", "p": "#1c2f2c",
    "B": palette.mix(HAIR[0], HAIR[1], 0.45), "b": HAIR[1],
    "M": "#7c2f38", "m": "#a8513f", "R": "#b23a48", "t": "#fff6ea", "q": "#ea7f7c",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH, "x": FRECKLE,
    "T": "#ffffff", "u": "#a9e0f0", "U": "#5fb0d8",
    "1": GOLD[0], "2": GOLD[1], "3": GOLD[2], "4": GOLD[3], "5": GOLD[4],
    "6": R["leather"][0], "7": R["leather"][1], "8": R["leather"][2], "9": R["leather"][3],
    "c": CREAM[0], "C": CREAM[1], "D": CREAM[2], "E": CREAM[3], "o": palette.mix(CREAM[1], TAN[1], 0.5),
    "h": HAIR[1], "H": HAIR[2], "G": HAIR[3],
}

# Far eye, near eye. The bottom row of every grid is the same row of the face.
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
    "wide": ("""
..LLLL.
.LLwwLL
.LwiiwL
LwWWipw
LWWWppj
.WWpppj
.jjpppk
.jkppWW
.jkkkWW
.wkKKk.
..kKKw.
...lll.
""", """
...LLLL...
..LLLLLLL.
.LLwiiwwLL
LLWWWippwL
L.WWWpppj.
.wWWppppj.
.wjjpppkk.
.wjkppkWW.
.wjkkkkWW.
.wwkKKkkw.
..wkKKkw..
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
    "up": ("""
..LLLL.
.LLWiiL
LLWWppL
.wippjw
.wjppkw
.wjkkkw
.wwKKww
..wwww.
...lll.
""", """
...LLLLL..
.LLLWWiLL.
LLwWWpppLL
L.wippppwL
.wwjpppkw.
.wwjkkkkw.
.wwwkKKww.
..vwwwwwv.
...llll...
"""),
    "joy": ("""
..LLL..
.LLLLL.
LLL..LL
L.....L
.......
.......
""", """
...LLLL...
..LLLLLLL.
.LLL...LLL
LL......LL
L........L
..........
..........
"""),
    "squeeze": ("""
LL.....
.LLL...
...LLL.
..LLL..
.LL....
.......
""", """
......LLL
...LLLL..
.LLLL....
...LLLL..
......LL.
.........
"""),
}
# Far brow, near brow, and how many rows the brows sit above the eyes' usual top.
BROWS = {
    "calm": ("""
.BBBB
BBb..
""", """
..BBBBB.
BBBb..bB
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
m........m
MM.....MMM
.MMMMMMM..
...fff....
""", 18.6, 40.4),
    "laugh": ("""
mMMMMMMMMMMMm
.MtttttttttM.
.MtttttttttM.
.MRtttttttRM.
..MRRqqqRRM..
..MRqqqqqRM..
...MRqqqRM...
....MMMMM....
""", 16.4, 38.6),
    "wonder": ("""
..MMMMM..
.MtttttM.
MRRRRRRRM
MRRRRRRRM
MRRqqqRRM
.MRqqqRM.
..MMMMM..
...fff...
""", 18.4, 39.2),
    "growl": ("""
mMMMMMMMMMMm
MtMttMttMttM
MttttttttttM
MMttMttMttM.
..MMMMMMMM..
....ffff....
""", 17, 39.6),
    "hmm": ("""
......m
.MMMMM.
MMM....
...ff..
""", 19.6, 41),
    "waver": ("""
..MMMM..
.MRRRRMM
.M.MM..M
..fff...
""", 20, 41.4),
    "roar": ("""
..MMMMMMMMMM..
.MtttttttttMM.
MRtMtttMtttRRM
MRRRtRRRtRRRRM
MRRRRRRRRRRRRM
MRRRRqqqqRRRRM
.MRRqqqqqqRRM.
.MRqqqqqqqqRM.
.MttRqqqqRttM.
..MttttttttM..
...MMMMMMMM...
""", 16, 37),
}
EXTRAS = {
    "blush": [("rrrr\nrrrr\n.rrr", 15, 37.4), (".rrrrr.\nrrrrrrr\nrrrrrr.\n.rrrr..", 30, 37.4)],
    "freckles": [("x.x\n...\n.x.", 16, 37.4), (".x..x.\n......\nx.x..x\n...x..", 30, 37.4)],
    "tears": [("Tu\nuU", 17, 38), ("TuuT\nuTuU\n.uU.", 28, 37.4), ("Tu\nTu\nuU\n.u", 34, 40), ("T\nu\nU", 18, 41)],
    "stars": [("..T..\n..T..\nTTGTT\n..T..\n..T..", 38, 22)],
}
NOSE = """
.f.
Af.
nn.
"""
ROLL = """
....cccccc..
..ccEEEEDDc.
.cEEDDDDDDCc
.cEDDcccDDCc
cEDDcEDDcDCc
cEDcEDccDcCc
cEDcDcDDDcCc
cEDcDDccDcCc
cEDDcDDDcDCc
.cEDDcccDCCc
.cEDDDDDDCc.
..cCDDDCCc..
...cccccc...
"""
TOOTH = """
.6776.
.1431.
.cEDc.
.cEDc.
cEDCc.
cEDc..
cDc...
.c....
"""
BUCKLE = """
.1111.
134431
14..41
13..31
122221
.1111.
"""
PATCH = """
.PPPPP
PQQQQP
PQXQQP
PQQXQP
PQQQQP
PPPPP.
"""
# A hand like a claw, two fingers curled; the glove ends at the knuckles.
CLAW = """
..SSS...SSS..SSS..
.SAAaS.SAAaSSAAAS.
SAaSaASAaSaASaSaAS
SaS.SaaSS.SaaS.SaaS
.S..SaaS..SaaS.SaaS
...SaaS..SaaS.SaaS.
..7aas777aas77aas6.
.7998889988899888S.
.79888888888888876a
.7988888888888876aS
.7988888888888876S.
..78888888888776...
..77888888877776...
...666666666666....
"""
# Her chin rests on a glove, one finger along the cheek.
THINK = """
......SS....
.....SAaS...
.....SAaS...
.....SAaS...
.....SAaS...
..SSSSaaS...
.SAaaaaaS66.
SAaaSaa99986
SaaSAa998886
SsaaSs988876
.SSsS7888776
...667777766
.....66666..
"""

MOODS = {
    "neutral": Mood("open", "high", "soft"),
    "eyes_shut_laugh": Mood("joy", "high", "laugh", bow=-7, extras=("tilt",), shrug=1),
    "amazed": Mood("wide", "high", "wonder", bow=-4, frown=-2, dy=-1),
    "fierce": Mood("fierce", "low", "growl", bow=5, dx=-1, dy=1),
    "thoughtful": Mood("up", "cocked", "hmm", bow=-5, dx=1, hand=True),
    "teary": Mood("sad", "sad", "waver", bow=6, dy=1, shrug=1, extras=("tears",)),
    "roaring": Mood("fierce", "low", "roar", bow=-9, dy=0, shrug=2, extras=("claws",)),
}


def back(e: Easel) -> np.ndarray:
    """All of her hair behind the shoulders: waves on both sides, wider than she is."""
    hair = e.part("hair_gold", (30, 4), (19, 6), (10, 13), (7, 22), (4, 29), (6, 35), (2.4, 41), (3, 47), (0, 52, 0), (5.6, 51.6), (4, 58, 0), (10, 56), (12, 66, 0), (52, 66, 0), (55, 57), (61, 60, 0), (59, 53), (63.4, 53, 0), (60.6, 47), (62, 41), (57.6, 35), (59.4, 28), (56, 20), (52, 12), (43, 5))
    hair.blob(1, (12, 40), (9, 48), (14, 58), (12, 68), (50, 68), (52, 56), (48, 40), (30, 34))
    for width, *path in ((2.2, (6, 31), (8, 37), (4.6, 43), (6, 50)), (2.2, (57, 26), (55, 34), (59, 41), (57.6, 50))):
        hair.strand(1, width, *path)
    for width, *path in ((2.2, (8, 23), (6, 29), (8, 36), (4.4, 42), (4, 48)), (2, (55, 19), (57.4, 27), (55.6, 33)), (2, (57.6, 37), (60.4, 42), (58.6, 48), (61, 52))):
        hair.strand(3, width, *path)
    return hair.layer()


def map_roll(e: Easel) -> list[np.ndarray]:
    """The top of the pack behind her shoulder, with the rolled map in it."""
    pack = e.part("backpack", (46, 50), (52, 48.6), (60, 50), (64, 56), (65, 70, 0), (44, 70, 0)).rim(3, 0, -1)
    return [pack.layer(), e.stamp(ROLL, 51, 40)]


def shoulders(e: Easel) -> list[np.ndarray]:
    """The orange coat with its tan collar, the straps of the pack, the ribbed turtleneck and the fossil tooth."""
    far = e.part("coat", (20, 52), (12, 53), (7, 57), (5, 70, 0), (24, 70, 0), (24, 56))
    far.strand(3, 2.6, (17, 54), (10.6, 56), (8, 62))
    far.strand(1, 1.8, (12, 58), (10.6, 63), (11, 70))
    near = e.part("coat", (43, 51), (50, 52), (56.4, 55.6), (59, 62), (60, 70, 0), (40, 70, 0), (41, 56))
    near.strand(1, 4.4, (58.6, 58), (57, 64), (56, 70))
    near.strand(3, 2, (46, 53), (51, 54.6), (54.6, 58.6))
    chest = e.part("sweater", (24, 53, 0), (41, 52, 0), (43, 70, 0), (21, 70, 0))
    chest.strand(1, 3, (39, 55), (39.4, 61), (40, 70))
    neck = e.part("sweater", (25, 43), (24, 48), (25, 52.4), (28.6, 54.6), (34, 54.6), (38.6, 52), (40, 47), (40, 41))
    neck.blob(1, (25, 42), (25, 48), (31, 51), (40, 46.6), (41, 40))
    neck.fill(neck.mask & e.blob((24, 50, 0), (31, 52.6), (40, 48.4, 0), (42, 60, 0), (22, 60, 0)), 3)
    for x in (27, 30, 33, 36):
        neck.strand(1, 1.2, (x, 50.6), (x + 0.4, 53), (x + 0.4, 56))
    layers = [far.layer(), near.layer(), chest.layer(), e.stamp("o.o\no.o\n.o.", 36, 58), e.stamp("o.o\no.o\n.o.", 25, 60), neck.layer()]
    for (x, y), side in (((12, 52), -1), ((49.4, 51), 1)):
        strap = e.part("leather", (x - 2, y, 0), (x + 2.4, y - 0.6, 0), (x + 3 + side, y + 9), (x + 2.6 + side, 70, 0), (x - 2 + side, 70, 0), (x - 2 + side * 0.6, y + 8)).rim(3, -1, 0).rim(1, 1, 0)
        layers += [strap.layer(), e.stamp(BUCKLE, x - 2 + side, y + 5.4)]
    lapel_l = e.part("tan_cuff", (25, 47.6, 0), (21.6, 49.4), (16.6, 54.6, 0), (20, 58, 0), (19.4, 60.4, 0), (23.6, 70, 0), (25.4, 62), (26, 54))
    lapel_l.strand(3, 1.8, (23.6, 50), (19, 54), (20.6, 60))
    lapel_l.strand(1, 1.6, (25, 53), (24, 60), (23, 68))
    lapel_r = e.part("tan_cuff", (40, 46, 0), (43.6, 48), (48, 53.4, 0), (44, 57.6, 0), (45, 60, 0), (40.6, 70, 0), (38.6, 62), (38.6, 53))
    lapel_r.strand(1, 2.4, (48, 53), (43, 60), (41, 68))
    lapel_r.strand(3, 1.6, (41, 48), (43, 52.6), (40.6, 58))
    layers += [lapel_l.layer(), lapel_r.layer(), e.stamp("45\n34", 20, 55), e.stamp("45\n34", 43, 54)]
    cord = pixel.new(e.w, e.h)
    pixel.paint(cord, e.pen((25.6, 53.4), (27.6, 55.6), (30, 56.6)) | e.pen((39, 52), (36.6, 55), (33.4, 56.6)), R["leather"][1])
    layers += [e.layer(cord, False), e.stamp(TOOTH, 29, 56), e.stamp(PATCH, 53, 56, True, {"P": R["paint_teal"][1], "Q": R["paint_teal"][3], "X": R["paint_teal"][1]})]
    return layers


def ring(e: Easel, ramp: str, x: float, y: float, rx: float, ry: float, tilt: float):
    """An oval, turned by `tilt` degrees."""
    a = math.radians(tilt)
    c, s = steady.cos(a), steady.sin(a)
    spots = [(float(steady.cos(k * math.pi / 4)) * rx, float(steady.sin(k * math.pi / 4)) * ry) for k in range(8)]
    return e.part(ramp, *[(float(x + px * c - py * s), float(y + px * s + py * c)) for px, py in spots])


def goggles(e: Easel) -> list[np.ndarray]:
    """Dark brass cups on a leather strap. The lenses hold a rainbow."""
    strap = e.part("backpack", (8.6, 21, 0), (11, 15.6), (18, 11.6), (28, 10.4), (40, 11), (49, 16), (53.6, 22, 0), (52.6, 25.4, 0), (48, 21), (40, 17), (28, 15.4), (18, 17), (12, 20.6), (9, 26, 0))
    strap.rim(3, 0, -1).rim(1, 0, 1)
    layers = [strap.layer()]
    for x, y, rx, ry, tilt in ((18.6, 14, 6.4, 5.2, -14), (37.6, 14, 8, 5.8, 12)):
        cup = ring(e, "dark_brass", x, y + 1, rx + 1.4, ry + 1, tilt)
        cup.fill(cup.mask, 1)
        rim = ring(e, "dark_brass", x, y, rx + 0.6, ry + 0.4, tilt)
        rim.rim(3, 0, -1).rim(3, -1, 0).rim(1, 0, 1).rim(1, 1, 0)
        glass = ring(e, "cyan", x, y, rx - 1.4, ry - 1.4, tilt)
        for k, color in enumerate(RAINBOW):
            left = x - rx + 0.6 + k * (rx * 2 - 1.4) / 6
            glass.blob(color, (left + 2.6, y - 8, 0), (left + 22, y - 8, 0), (left + 22, y + 8, 0), (left - 2.6, y + 8, 0))
        glass.strand("#ffffff", 1.6, (x - rx + 3, y + 0.6), (x - rx + 4, y - 2), (x - rx + 7, y - 3))
        layers += [cup.layer(), rim.layer(), glass.layer()]
    bridge = e.part("dark_brass", (25, 11.4, 0), (30.4, 11.4, 0), (30.4, 15.4, 0), (25, 15.4, 0)).rim(3, 0, -1).rim(1, 0, 1)
    return layers + [bridge.layer()]


def head(e: Easel) -> list[np.ndarray]:
    """A round face, a parting in the middle, one small lock on the forehead, and waves that fall in front of her shoulders."""
    face = e.part("skin", (15, 18), (13.6, 26), (14, 31), (13.6, 35), (15, 39.8), (18.6, 44), (23, 46.8), (27, 47.2), (32, 45.4), (37.8, 41.6), (42, 36), (44, 27), (43.6, 16), (30, 10))
    left = e.part("hair_gold", (28, 5), (18, 7), (10.6, 13), (8, 21), (9.4, 28), (6.4, 33), (8, 38.6), (5, 43.6), (7, 49), (12.6, 53.6, 0), (12, 47.6), (14, 42.6), (12, 38), (13.6, 33.6), (14, 29), (17, 25), (21.6, 22), (27.4, 17, 0))
    right = e.part("hair_gold", (26, 5), (36, 4.6), (46, 9), (52.6, 17), (54, 25), (51, 31.6), (54, 38), (51, 44.6), (53, 50), (48.6, 56, 0), (47.6, 50.6), (43.6, 54.6, 0), (45, 48), (42.4, 43), (43.8, 37), (42.4, 32), (39.4, 26), (34, 21.6), (27, 17.4, 0))
    crown = e.part("hair_gold", (30, 3.6), (22, 4.8), (16, 5, 0), (14, 9.6), (9.4, 14), (8, 20, 0), (28, 17, 0), (54, 22, 0), (51, 14), (47.6, 9), (47, 5.6, 0), (39, 4.4))
    tuft = e.part("hair_gold", (27.6, 15.6, 0), (23.6, 18.6), (22.4, 22.6), (25.6, 27, 0), (25.4, 22.6), (29.6, 18, 0))
    face.blob(MID, (40, 27), (38.6, 36), (32, 42.4), (26, 45.2), (27, 49), (36, 47), (46, 37), (46, 24))
    for part in (left, right, tuft):
        face.fill(pixel.shift(part.mask, 1, 2), MID)
    face.blob(3, (15, 32), (14.6, 35), (17, 39.4), (20, 39.4), (20, 36))
    for width, *path in ((2.4, (12, 22), (12.6, 29), (9.4, 34), (10.8, 39)), (2, (18, 23), (14, 28), (12, 34), (12.8, 40), (9.6, 45), (11, 51)), (1.6, (7.4, 45), (9, 49), (11.6, 52))):
        left.strand(1, width, *path)
    for width, *path in ((2.6, (10, 20), (10.8, 28), (7.8, 33.6), (9.4, 39), (6.8, 45)), (1.8, (24, 20), (17.6, 23), (14.4, 28)), (1.6, (12.8, 41), (10, 45), (9.6, 49))):
        left.strand(3, width, *path)
    for width, *path in ((3.2, (53, 22), (49.8, 31), (52.8, 38), (49.8, 45), (51.6, 51)), (2, (38, 20), (45, 28), (45, 36), (46.6, 43), (46, 50)), (1.6, (44, 39), (44, 44), (46, 49))):
        right.strand(1, width, *path)
    for width, *path in ((2.6, (44, 20), (48.6, 27), (47.4, 33), (50, 39), (48.4, 45), (49.6, 52)), (2, (32, 19), (40, 24), (43.6, 31)), (1.6, (50.6, 20), (52, 26), (50, 30))):
        right.strand(3, width, *path)
    for width, *path in ((1.8, (26, 4.6), (17, 8.6), (11, 17)), (1.6, (28, 4), (26, 9), (22, 14)), (1.6, (29.6, 4), (32, 8.6), (33, 14)), (2, (33, 4.4), (43, 8.6), (50, 17)), (1.4, (39, 5), (47, 8.6), (52, 16))):
        crown.strand(1, width, *path)
    for width, *path in ((2.2, (27, 5), (20.6, 9), (15, 15)), (1.8, (29, 5), (28.6, 9), (27, 14)), (2.4, (31, 5), (38, 8.4), (43, 14)), (1.6, (36, 5), (45.6, 9.4), (50.6, 16)), (1.6, (23, 5.4), (15, 9.6), (10.6, 15))):
        crown.strand(3, width, *path)
    for part, width, *path in ((left, 1.6, (13, 17), (10.8, 22), (11.4, 27)), (left, 1.4, (8.6, 33), (9.8, 37), (7.6, 42)), (right, 1.6, (46, 22), (49, 28), (48, 33)), (right, 1.4, (49.6, 38), (48.6, 44), (49.6, 48)),
                               (crown, 1.4, (25, 6.4), (20.6, 9), (17.6, 12)), (crown, 1.6, (33, 6.4), (38, 8.6), (41, 12))):
        part.strand(4, width, *path)
    tuft.strand(3, 1.6, (27, 17), (23.8, 20), (24, 25))
    tuft.strand(1, 1.2, (28.6, 18), (25.6, 21), (25.4, 26))
    wisps = pixel.new(e.w, e.h)
    for path in (((8.6, 22), (5.4, 21), (3.4, 23.6), (4.4, 26)), ((53.4, 19), (57, 18), (59.6, 20.6), (59, 23))):
        pixel.paint(wisps, e.pen(*path), HAIR[2])
    return [e.layer(wisps), face.layer(), left.layer(), right.layer(), crown.layer(False), tuft.layer()]


LOOK = Look(EYES, BROWS, MOUTHS, EXTRAS)


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)

    def turn(share: float = 1) -> None:
        e.pose(-m.bow * share, m.dx, m.dy + 3, (33, 50))

    turn(0.6)  # long hair lags behind the head
    layers = [back(e)]
    e.pose(0, 0, -m.shrug)
    layers += map_roll(e) + shoulders(e)
    turn()
    face = LOOK.draw(e, Mood(m.eyes, m.brows, m.mouth, m.bow, m.dx, m.dy, m.shrug, ("blush", *[x for x in m.extras if x in EXTRAS]), m.hand, m.frown))
    marks = [e.stamp(*mark) for mark in EXTRAS["freckles"]]
    layers += head(e) + [face[0], face[1], *marks, e.stamp(NOSE, 21, 36.6)] + face[2:] + goggles(e)
    e.pose()
    if m.hand:
        layers.append(e.stamp(THINK, 12, 45))
    if "claws" in m.extras:
        layers += [pixel.flip(e.stamp(CLAW, 46, 49)), e.stamp(CLAW, 45, 47)]
    return pixel.stack(layers, palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/kate/bust_{name}.png")


if __name__ == "__main__":
    main()
