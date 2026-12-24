"""Corin's dialogue busts in his harbor look: 64x64, facing three-quarter left, one file per mood.

Before b16 his coat is whole, his shoulder bare of any guard, and the only red is the clean cloth of his sash and lining.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from portrait import Easel, Look, Mood

R = palette.RAMPS
HAIR, SKIN, TEAL = R["hair_ink"], R["skin"], R["harbor_teal"]
MID = palette.mix(SKIN[2], SKIN[1], 0.45)
BLUSH = palette.mix(SKIN[2], R["coral_pink"][2], 0.42)
for shade in (MID, BLUSH):
    palette.LINE_OF[pixel.rgb(shade)] = SKIN[0]
INK = {
    "L": "#241624", "l": "#a45f45", "W": "#ffffff", "w": "#f4ede6", "v": "#cbbcbc",
    "i": "#6e3512", "j": "#cf8a1e", "k": "#f3bd3c", "K": "#ffe48c", "p": "#33161a",
    "B": HAIR[0], "b": HAIR[1],
    "M": "#7c2f38", "m": "#a8513f", "R": "#8e3440", "t": "#fff6ea", "q": "#ea7f7c",
    "S": SKIN[0], "n": palette.mix(SKIN[1], SKIN[0], 0.35), "s": SKIN[1], "a": SKIN[2], "A": SKIN[3], "f": MID,
    "r": BLUSH, "e": palette.mix(SKIN[2], R["coral_pink"][2], 0.8),
    "T": "#ffffff", "u": "#a9e0f0", "U": "#5fb0d8",
    "1": R["brass"][0], "2": R["brass"][1], "3": R["brass"][2], "4": R["brass"][3], "5": R["brass"][4],
    "6": R["leather"][0], "7": R["leather"][1], "8": R["leather"][2], "9": R["leather"][3],
    "c": R["cream"][1], "C": R["cream"][2], "D": R["cream"][3], "x": R["red"][2],
}

# Narrow, bright eyes under heavy lids: the outer corners sit higher than the inner ones.
EYES = {
    "easy": ("""
LLL....
LLLLLL.
.LLLLLL
.LiiiiL
.WWpijw
.jWppjw
.jjpkkw
..kKKk.
...ll..
""", """
.....LLLL.
...LLLLLLL
.LLLLLLLLL
LLLiiiiiLL
L.WWppijwL
..WWppijw.
..jjppkkw.
...kKKKk..
....lll...
"""),
    "narrow": ("""
LL.....
LLLLL..
.LLLLLL
.LLiiiL
.WWppjw
.jjpkkw
..kKKk.
...ll..
""", """
.....LLLL.
...LLLLLLL
.LLLLLLLLL
LLLiiiiLLL
L.WWppijw.
..jjppkkw.
...kKKKk..
....lll...
"""),
    "wink": ("""
LLL....
LLLLLL.
.LLLLLL
.LiiiiL
.WWpijw
.WWppjw
.jjpkkw
..kKKk.
...ll..
""", """
...LLLL...
.LLLLLLLL.
LLL....LLL
L.......LL
.........L
..........
"""),
    "aside": ("""
LL.....
LLLLLL.
.LLLLLL
.LwiiiL
.wwppjL
.wwppjw
.wwjkkw
...kkk.
...ll..
""", """
.....LLLL.
...LLLLLLL
.LLLLLLLLL
LLwwwiiiLL
L.wwwppjjL
..wwwppjj.
..wwwjkkw.
....wkkk..
....lll...
"""),
    "cold": ("""
LLL....
LLLLLLL
LLLLLLL
.LiiiiL
.wippjw
.vjjjjv
..vjjv.
...ll..
""", """
.....LLLLL
.LLLLLLLLL
LLLLLLLLLL
LLiiiiiLLL
L.vippjwL.
..vjjjjv..
...vjjv...
....lll...
"""),
    "round": ("""
.LLLL..
LLLLLLL
LwwwwwL
.wiiiww
.wWpjww
.wjpjkw
.wjjkkw
..wwww.
...ll..
""", """
...LLLLL..
.LLLLLLLL.
LLwwwwwwLL
L.wwiiiwwL
..wWWpijw.
..wWppjkw.
..wjjjkkw.
...wwwww..
....lll...
"""),
    "down": ("""
.ssss..
saaaas.
LaaaaaL
LLLLLLL
.vjjjL.
..jpk..
...ll..
""", """
...sssss..
.ssaaaaas.
LaaaaaaaaL
LLLLLLLLLL
.LvjjjjvL.
...jppk...
....lll...
"""),
    "warm": ("""
.LLLL..
LLLLLL.
LiiiiLL
.WWpijL
.WWppjw
.jjpkKw
.jkKKkw
..www..
.lllll.
""", """
...LLLL...
.LLLLLLLL.
LLiiiiiLLL
L.WWppijLL
..WWppijw.
..jjppkKw.
..jkkKKkw.
...wwww...
..llllll..
"""),
}
BROWS = {
    "easy": ("""
BB....
BBBBB.
..BBBB
""", """
...BBBBb.
.BBBBBBBb
BBBB...bB
""", 5),
    "one up": ("""
......
BBB...
BBBBB.
..BBBB
""", """
..BBBBB..
.BBBBBBBb
BBB...bBB
........b
""", 8),
    "up": ("""
.BBB..
BBBBBB
B...BB
""", """
..BBBBB..
.BBBBBBBb
BBB...bBB
""", 8),
    "low": ("""
.......
BBBBB..
.BBBBBB
""", """
.....BBBB
..BBBBBBB
BBBBBB...
""", 3),
    "flat": ("""
.......
BBBBBB.
bBBBBBB
""", """
...BBBBB.
BBBBBBBBB
BBBB....b
""", 3),
    "sad": ("""
....BB
..BBBB
BBBB..
""", """
BBB.....
BBBBBB..
...BBBBB
""", 5),
    "open": ("""
.BBBB.
BBBBBB
""", """
.BBBBBB.
BBBBBBBB
B.....bB
""", 6),
}
MOUTHS = {
    "half": ("""
.........m
.......MM.
.MMMMMM...
...ff.....
""", 18, 42),
    "grin": ("""
........MM
......MMtM
.MMMMttttM
..MtttttM.
...MMMMM..
....ff....
""", 18, 40.6),
    "laugh": ("""
.........M
.M...MMMMM
.MMMMttttM
.MtttttqM.
..MRRqqM..
...MMMM...
""", 18, 40.6),
    "flat": ("""
.MMMMMM.
m......m
...ff...
""", 19, 43),
    "cold": ("""
m.......M
.MMMMMMM.
...ff....
""", 18, 42),
    "gasp": ("""
..MMM.
.MRRRM
.MRRRM
.MqqM.
..MM..
""", 20, 42),
    "press": ("""
..MMMM..
.M....MM
M..ff..m
""", 19, 43),
    "true": ("""
M.......M
mM.....Mm
.MMMMMMM.
...qqq...
""", 18, 41.6),
}
EXTRAS = {
    "blush": [("rrrr\n.rrr", 15, 38), (".rrrr\nrrrr.", 27, 39)],
    "sweat": [("..U.\n.UTU\nUTuU\nUuuU\n.UU.", 37, 23)],
}
NOSE = """
.ff.
Aaf.
Anf.
nnn.
"""
COMPASS = """
...111...
.1134311.
.14DDD31.
13DD6DC21
14D6xDC31
13xDDCC21
.13CCC21.
.1122211.
...111...
"""
CHAIN = """
.....44
....42.
...44..
...2...
..44...
..2....
.44....
.2.....
"""

MOODS = {
    "neutral": Mood("easy", "easy", "half", bow=-3),
    "crooked_grin": Mood("narrow", "one up", "grin", bow=-8, dy=-1),
    "wink": Mood("wink", "one up", "laugh", bow=5, dx=-1),
    "guarded": Mood("aside", "low", "flat", bow=4, dy=1, shrug=2),
    "cold_smile": Mood("cold", "flat", "cold", bow=-6),
    "stunned": Mood("round", "up", "gasp", bow=-6, dx=1, dy=-1, shrug=2),
    "ashamed": Mood("down", "sad", "press", bow=11, dy=3, shrug=1),
    "small_true_smile": Mood("warm", "open", "true", bow=-2, dy=0.6, extras=("blush",)),
}


def coat(e: Easel) -> list[np.ndarray]:
    """Bare neck and an open shirt, the vest, and the coat with its high collar and embroidered lapels."""
    neck = e.part("skin", (25.5, 40, 0), (26, 50), (22, 56, 0), (28, 68, 0), (34, 68, 0), (42, 54, 0), (40, 48), (40, 38, 0))
    neck.blob(1, (24, 42, 0), (26, 51), (32, 54), (41, 54, 0), (42, 38, 0))
    neck.pen(1, (27, 56), (30, 58), (31, 62))
    vest = e.part("harbor_vest", (14, 56, 0), (24, 53, 0), (30, 66, 0), (42, 52, 0), (54, 56, 0), (52, 72, 0), (12, 72, 0))
    vest.strand(1, 3, (43, 55), (38, 62), (35, 70))
    shirt = [e.part("harbor_vest", (24, 50, 0), (21.6, 54), (24.4, 62, 0), (30.6, 67, 0), (28, 58)), e.part("harbor_vest", (41, 48, 0), (44.6, 51), (41.6, 59), (31.4, 67, 0), (35, 58.6))]
    for flap in shirt:
        flap.rim(3, -1, 0)
    back = e.part("harbor_coat", (20, 46, 0), (24, 51), (38, 50), (43, 41, 0), (51, 41, 0), (53, 52), (40, 58), (22, 56))
    back.fill(back.mask, 1)
    far = e.part("harbor_coat", (20, 50, 0), (12, 53), (5.6, 58), (3, 71, 0), (24, 71, 0), (24, 62), (23, 55))
    far.strand(3, 3, (18, 52), (10, 56), (6, 64)).strand(1, 3, (15, 58), (14, 64), (15, 71))
    near = e.part("harbor_coat", (46, 49, 0), (54, 51.6), (60.6, 57), (63, 71, 0), (37, 71, 0), (40, 62), (44, 55))
    near.strand(1, 7, (64, 58), (59, 65), (56, 72)).strand(3, 2.6, (50, 51.6), (56, 54.4), (60, 59)).strand(1, 2, (52, 57), (51, 64), (50, 71))
    left = e.part("harbor_teal", (19, 45.6, 0), (15.6, 50), (17, 57), (22.6, 71, 0), (26.6, 71, 0), (24.6, 60), (23.6, 52))
    left.rim(R["red"][2], 1, 0).strand(1, 2, (18, 48), (18.6, 57), (23, 68))
    right = e.part("harbor_teal", (51.6, 40.6, 0), (54.6, 46), (53, 53), (43, 71, 0), (36.6, 71, 0), (39.6, 60), (45, 51))
    right.rim(R["red"][2], -1, 0).strand(1, 2.4, (53.4, 46), (51.6, 54), (43, 68))
    for lapel, spots in ((left, ((20, 53), (21.6, 60))), (right, ((49, 48), (46.6, 54), (42.4, 60)))):  # curls of thread
        for x, y in spots:
            lapel.fill(e.pen((x - 1.6, y + 1.4), (x, y - 1), (x + 1.6, y + 0.6)), 3)
    strap = e.part("leather", (10, 54.6, 0), (14, 52.8, 0), (30, 62), (40, 71, 0), (32, 71, 0), (22, 63))
    strap.strand(3, 1.4, (12.6, 54), (24, 61.4), (35, 70)).rim(1, 0, 1)
    return [back.layer(), neck.layer(), vest.layer(), *(flap.layer() for flap in shirt), far.layer(), near.layer(), left.layer(), strap.layer(), right.layer(),
            e.stamp(CHAIN, 44, 47, True), e.stamp(COMPASS, 39, 54, True)]


def head(e: Easel) -> list[np.ndarray]:
    nape = e.part("hair_ink", (42, 24), (52, 22), (54, 31), (57, 38.6, 0), (51.6, 38), (53, 45, 0), (47.6, 42), (45, 48.6, 0), (41, 41))
    nape.fill(nape.mask, 1)
    nape.strand(2, 2, (51, 28), (51, 34), (54.6, 37.6))
    nape.strand(0, 1.4, (47, 32), (48, 38), (47.6, 42))
    face = e.part("skin", (15.5, 18), (14.6, 26), (15.4, 30), (14.6, 34.5), (15.8, 40), (18.6, 45.4), (22, 49.4), (25.4, 50.2), (31, 48), (38, 43), (42.2, 37), (44, 27), (44, 16), (30, 10))
    ear = e.part("skin", (42, 31), (44.5, 29), (48, 29.6), (48.6, 33.4), (46, 38.8), (42.5, 39.5))
    ear.strand(1, 2.6, (46.6, 30), (46.4, 34), (43.6, 37))
    # Black, untidy, and always in his eyes: one long lock falls between them.
    hair = e.part("hair_ink", (13.2, 41, 0), (10.8, 33), (7.6, 31.8, 0), (10, 25.6), (5.2, 23, 0), (9.4, 16.6), (10.6, 11.6), (15.6, 7.2), (21.6, 4.6), (23.6, 0.6, 0), (28, 3.4), (34, 2.8), (41.4, 0.4, 0), (42, 4.2),
                  (47.6, 6.2), (54.6, 9, 0), (52.4, 15.4), (54.4, 19), (59.4, 24.6, 0), (54.2, 25.4), (58, 35.6, 0), (52, 32), (53.6, 41, 0), (47.8, 34.4), (45, 31), (43.6, 43, 0), (40.4, 35), (39.6, 26),
                  (38, 19.6, 0), (35.6, 28.4, 0), (32, 18.6, 0), (30, 25, 0), (28, 18.4, 0), (23.4, 33.6, 0), (21, 19.6, 0), (17.8, 28.4, 0), (16.6, 20, 0), (15.2, 31))
    face.blob(MID, (40.5, 27), (39, 37), (32.5, 44), (26, 48), (27, 52), (36, 49), (46, 38), (46, 24))
    face.fill(pixel.shift(hair.mask, 1, 2), MID)
    face.blob(3, (16, 34), (15.4, 38), (17.6, 42), (20.4, 41.5), (20, 38))
    for width, *path in ((2.6, (12.4, 34), (12, 24), (17, 14)), (2.4, (17.6, 24), (18.6, 16), (25, 9.6)), (2.6, (23, 29), (24, 17), (31, 8.5)), (2, (29, 22), (29.4, 15), (34, 8.6)),
                         (2.6, (33.6, 24), (34.6, 15), (38, 8)), (2.6, (39, 24), (40, 15), (40, 8)), (5, (49, 12), (50.6, 21), (48, 30)), (3, (42.6, 38), (42.4, 28), (44, 17)),
                         (1.8, (13, 11), (18, 10), (25, 6.6)), (1.8, (24, 3.6), (29, 5.6), (34, 6)), (2, (54, 22), (49, 18), (44, 10))):
        hair.strand(1, width, *path)
    for width, *path in ((2, (10.8, 21), (14, 15.5), (20, 10.6)), (2.6, (20.2, 25), (20.8, 17), (27, 10)), (2.4, (25.6, 26), (26.2, 17), (32, 9.6)), (1.8, (31.2, 20), (32, 15), (36, 9)),
                         (2.2, (36.6, 24), (37.4, 16), (39, 9.4)), (2, (45, 25), (45, 17), (42.6, 9.6)), (1.6, (48.6, 28), (51, 24), (52, 19)), (1.4, (38, 2.4), (34, 5), (29, 6.8))):
        hair.strand(3, width, *path)
    for width, *path in ((1.5, (13, 18), (15.6, 14.6), (19, 12)), (1.6, (21, 18), (22.4, 14.4), (26, 11)), (1.4, (27, 17), (28.6, 13.4), (31, 10.6)), (1.3, (37.6, 17), (38.2, 13.4), (39, 11))):
        hair.strand(4, width, *path)
    hair.strand(0, 1.2, (50, 14), (51, 20), (49.6, 26))
    hair.strand(0, 1.1, (28, 10), (24.6, 15), (23.4, 24))
    return [nape.layer(), face.layer(), ear.layer(), hair.layer()]


LOOK = Look(EYES, BROWS, MOUTHS, EXTRAS, lid=29)


def bust(m: Mood) -> np.ndarray:
    e = Easel(64, 64, INK)
    e.pose(0, 0, 1 - m.shrug)
    layers = coat(e)
    e.pose(-m.bow, m.dx, m.dy + 1, (34, 52))
    skull = head(e)
    return pixel.stack(layers[:1] + skull[:1] + layers[1:] + skull[1:] + LOOK.draw(e, m) + [e.stamp(NOSE, 20, 37)], palette.LINE_OF)


def main() -> None:
    for name, mood in MOODS.items():
        pixel.save(bust(mood), f"characters/corin/bust_{name}.png")


if __name__ == "__main__":
    main()
