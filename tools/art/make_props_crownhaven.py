"""Two small things of Crownhaven Atoll: Marmalade, who is not Captain Isolde's favorite cat, and
Corin's purse, thrown and lying where it fell.

Every state is one row of four frames, and a `.json` beside each picture names the rows. The cat
faces left and the game mirrors her.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from make_props_verbena import save

RAMP = palette.RAMPS
LINE = palette.LINE_OF
SIZE = 16

# Marmalade -----------------------------------------------------------------------------------------
# An orange cat of great dignity. She sits like a statue of herself, and carries her tail like a flag.
# The collar is royal blue with a bell, like the buttons of the guard. Somebody must have bought it.
# Letters: a shade, b fur, c light, d stripes, w her white bib and socks, n nose, X eye, B and t collar.

CAT = {"a": RAMP["marmalade"][1], "b": RAMP["marmalade"][2], "c": RAMP["marmalade"][3], "d": palette.mix(RAMP["marmalade"][1], RAMP["marmalade"][0], 0.35),
       "w": RAMP["marmalade"][4], "v": palette.mix(RAMP["marmalade"][4], RAMP["marmalade"][3], 0.55), "n": RAMP["coral_pink"][2], "X": RAMP["marmalade"][0],
       "g": RAMP["palace_garden"][4], "B": RAMP["court_blue"][2], "t": RAMP["brass"][3]}
for _shade in ("d", "v"):
    LINE.setdefault(pixel.rgb(CAT[_shade]), RAMP["marmalade"][0])

HEAD = """
.b....b..
.cb..ba..
.cbdbdba.
.bgXbgXba
.bbbbbbba
.wwwnwwba
..wwwwwa.
"""
DOZY = HEAD.replace("bgXbgXba", "bXXbXXba")
TWITCH = HEAD.replace(".b....b..\n.cb..ba..", "......b..\ncc...ba..")
SITTING = """
..BBtBB.........
..cwwbbbb.......
..wwwbbdbb......
..wwbbbbdbb.....
..wwbbbbdbba....
..wwbbbbbbba....
..ww.wwbbba.....
"""
TAILS = ("""
.bb.
..ba
..ba
.bba
bba.
""", """
....
.b..
.ba.
.ba.
bba.
""", """
....
....
bb..
.ba.
bba.
""")
# Curled up, with the tip of her tail over her paws. Only her back goes up and down.
SLEEP = ("""
................
........cbbb....
......ccbdbdbb..
..b..bcbbdbdbbb.
..cbbbabbbbbdbba
.cbdbdbabbbbdbba
.bbbbbbabbbbbbba
.XXbXXbabbbbbbba
.wwnwwbabbbbdbaa
..wwwwaccccbbba.
..cdccdccdcba...
""", """
.......ccbbb....
......cbdbdbbb..
..b..cbbdbdbbdb.
..b..bcbbdbdbbba
..cbbbabbbbbdbba
.cbdbdbabbbbdbba
.bbbbbbabbbbbbba
.XXbXXbabbbbbbba
.wwnwwbabbbbdbaa
..wwwwaccccbbba.
..cdccdccdcba...
""")
WALK_BODY = """
............bb..
..b..b.......ba.
..cbbba......ba.
..cbdbba.....ba.
..gXbbba....bba.
.wwbbbba....ba..
.wnwbbbcbbcbba..
..wwwBBbdbbbbda.
...BtBwbdbbbbda.
.....wwbbbbbbba.
.....bbwwwwbbba.
"""
WALK_TAIL = """
...........bb...
..b..b.....aba..
..cbbba.....ba..
..cbdbba....ba..
..gXbbba....bba.
.wwbbbba....ba..
.wnwbbbcbbcbba..
..wwwBBbdbbbbda.
...BtBwbdbbbbda.
.....wwbbbbbbba.
.....bbwwwwbbba.
"""
LEGS = ("""
....bb..a.bb.a..
...bb...a.bb..a.
...ww...v.ww..v.
""", """
.....bb.a.bb.a..
.....bba..bba...
.....wwv..wwv...
""", """
.....a.bb.a.bb..
....a...bba..bb.
....v...wwv..ww.
""", """
.....abb..abb...
.....a.bb.a.bb..
.....v.ww.v.ww..
""")
# A paw to the mouth, then over the ear. There is no hurry, and nobody is to look.
WASH = ("""
.b....b.........
.cb..ba.........
.cbdbdba........
.bXXbXXba.......
.bbbbbbba.......
.wwwnwwba.......
.wwwwwwa........
.bbBBtB.........
..bbwbbbb.......
""", """
.b....b.........
.cb..ba.........
.cbdbdba........
.bXXbXXba.......
.wwbbbbba.......
.wwnnwwba.......
.bbwwwwa........
.bbBBtB.........
..bbwbbbb.......
""", """
................
.ww...b.........
.wwwbba.........
.bbdbdba........
.bbXbXXba.......
.bbbbbbba.......
.bbwnwwba.......
.bbBBtB.........
..bbwbbbb.......
""", """
..w...b.........
.www.ba.........
.wwbdbba........
.bbdbbba........
.bbXbXXba.......
.bbbbbbba.......
.bbwnwwa........
.bbBBtB.........
..bbwbbbb.......
""")

def standing(rows: str) -> np.ndarray:
    """A grid with its last row just above the bottom of the frame, where the outline goes."""
    img = pixel.new(SIZE, SIZE)
    lines = rows.strip("\n").split("\n")
    assert all(len(line) == SIZE for line in lines), lines
    pixel.grid(img, 0, SIZE - 1 - len(lines), rows, CAT)
    return pixel.outline(img, LINE)


def sitting(front: str, tail: str) -> np.ndarray:
    """`front` is the head, and the chest down to where the front legs begin."""
    img = pixel.new(SIZE, SIZE)
    pixel.grid(img, 11, 10, tail, CAT)
    pixel.grid(img, 0, 8, SITTING, CAT)
    pixel.grid(img, 0, 1, front, CAT)
    return pixel.outline(img, LINE)


def cat(state: str, i: int) -> np.ndarray:
    if state == "sit":
        return sitting((HEAD, HEAD, DOZY, TWITCH)[i], TAILS[(0, 1, 2, 1)[i]])
    if state == "sleep":
        return standing(SLEEP[(0, 0, 1, 1)[i]])
    if state == "wash":
        return sitting(WASH[i], TAILS[(1, 1, 2, 2)[i]])
    body = (WALK_BODY, WALK_BODY, WALK_TAIL, WALK_TAIL)[i]
    return standing(body.strip("\n") + "\n" + LEGS[i].strip("\n"))


# The purse -----------------------------------------------------------------------------------------
# A hundred marks in soft leather, pulled shut with a teal cord that did not hold.

PURSE_INK = {"p": RAMP["leather"][1], "q": RAMP["leather"][2], "r": RAMP["leather"][3], "o": RAMP["leather"][0], "h": RAMP["harbor_teal"][2], "H": RAMP["harbor_teal"][3],
             "s": RAMP["brass"][1], "t": RAMP["brass"][2], "u": RAMP["brass"][3], "z": RAMP["brass"][4]}
# Mouth up, mouth left, mouth down, mouth right: it turns over once in four frames.
TURNS = ("""
..r.rq.p..
..rqrqpp..
...HhhhH..
..rrqqpp.h
.rrqqqqpp.
.rqqqqqpp.
.rqqqqqpp.
.qqqqqppp.
..qqqppp..
""", """
...rrrqq..
rrhrrqqqp.
.rHrqqqqpp
rohqqqqqpp
.ohqqqqqpp
qqhqqqqppp
.h.qqqppp.
h...pppp..
""", """
..rrrqq...
.rrqqqqp..
.rqqqqqpp.
.rqqqqqpp.
.qqqqqppp.
..qqqppp..
h.HhhhHp..
.hqooop...
..q.p.pp..
""", """
..rrrq....
.rrqqqqhrr
rrqqqqqHq.
rqqqqqqhoq
rqqqqqphop
qqqqqpphpp
.qqpppp.h.
..pppp...h
""")
COIN = """
ut
ts
"""
EDGE = """
u
t
"""
FLYING_AT = ((3, 5), (4, 4), (3, 3), (2, 4))
FLYING_COINS = (((COIN, 8, 1), (EDGE, 4, 2)), ((EDGE, 1, 10), (COIN, 2, 1), (COIN, 4, 13)), ((COIN, 4, 13), (EDGE, 9, 13), (EDGE, 1, 6), (COIN, 13, 11)), ((COIN, 13, 11), (EDGE, 10, 13), (COIN, 1, 13)))
LYING = """
......rrq.......
....rrqqqqh.....
...rrqqqqqHrq...
..rrqqqqqphoop..
..rqqqqqpphooq..
..qqqqqppphqp...
...qqppppp.h....
"""
SPILLED = """
................
................
..........uu....
.........utts...
....uu..ss.uu...
..u.tts...utts..
.ts.......ss....
"""


def purse(state: str, i: int) -> np.ndarray:
    img = pixel.new(SIZE, SIZE)
    if state == "fly":
        for coin, x, y in FLYING_COINS[i]:
            pixel.grid(img, x, y, coin, PURSE_INK)
        img = pixel.outline(img, LINE)
        bag = pixel.new(SIZE, SIZE)
        pixel.grid(bag, *FLYING_AT[i], TURNS[i], PURSE_INK)
        pixel.over(img, pixel.outline(bag, LINE))
        return img
    pixel.grid(img, 0, 5, LYING, PURSE_INK)
    img = pixel.outline(img, LINE)
    coins = pixel.new(SIZE, SIZE)
    pixel.grid(coins, 0, 8, SPILLED, PURSE_INK)
    pixel.over(img, pixel.outline(coins, LINE))
    if i in (1, 2):  # one coin catches the light
        arms = ((0, 0), (0, -1), (-1, 0), (1, 0), (0, 1)) if i == 1 else ((0, 0),)
        for dx, dy in arms:
            pixel.put(img, 11 + dx, 12 + dy, PURSE_INK["z"])
    return img


def main() -> None:
    save("marmalade", {state: [cat(state, i) for i in range(4)] for state in ("sit", "sleep", "walk", "wash")})
    save("purse", {state: [purse(state, i) for i in range(4)] for state in ("fly", "lie")})


if __name__ == "__main__":
    main()
