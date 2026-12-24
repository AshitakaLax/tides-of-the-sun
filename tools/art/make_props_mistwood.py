"""Things that move on the maps of Mistwood Isle: the three baby raptors at their mischief, their
mother, the stick for the game of fetch, and the basket of the lift.

Every state is one row of four frames, and a `.json` beside each picture names the rows. The animals
face left and the game mirrors them.

In the quest a raptor's tail says which mango it wants, so the three moods of a tail differ in shape
and not only in movement: a flagpole, a flash of lightning, a snail's shell.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import saurians
from make_props_verbena import oval, save
from rig import Point, Rig
from saurians import SIZE, face, layer

RAMP = palette.RAMPS
LINE = palette.LINE_OF

# The three babies ----------------------------------------------------------------------------------

SITTING = {"slim": """
....cbbb........
...eebbbbb......
..eeebbdbbb.....
..eeebbbbdbb....
.kbbeebbbbbdb...
.k.hgeebbbbbba..
...eeebbbbbbba..
....eebcbbbbaa..
....ebbbbbbbaa..
...bbbbbaabaa...
.kkbbbb.kkaa....
""", "fat": """
....cbbb........
...eebbbbb......
..eeeebdbbb.....
.eeeeebbbdbbb...
kbbeeebbbbbbdb..
k.hgeeebbbbbbba.
.eeeeeebbbbbbba.
.eeeeebcbbbbbaa.
..eeebbbbbbbbaa.
...bbbbbbaabaa..
.kkbbbb..kkaa...
"""}
TAIL_UP = ("""
.g..g..g..
.gh.gh.gh.
..ghghgh..
..hgghgh..
...ghgh...
....gh....
....cba...
....dba...
....cba...
....cba...
....dba...
....cba...
....cba...
....dba...
....cba...
...cbba...
..cbbba...
bbbbba....
bbbba.....
""", """
..g..g..g.
.gh.gh.gh.
..ghghgh..
..hgghgh..
...ghgh...
....gh....
....cba...
....dba...
....cba...
....cba...
....dba...
....cba...
....cba...
....dba...
....cba...
...cbba...
..cbbba...
bbbbba....
bbbba.....
""")
TAIL_TWITCH = ("""
.g.g..W.....
ghghg..W....
.hgghb.W....
..ghbbb.....
....abbbb...
......abbbb.
.......cbbba
....ccbbba..
..cbbbba....
..cbbbb.....
...abbbbbb..
......abbbbb
.........bbb
........bbbb
""", """
............
.W......g.g.
W......ghghg
W.....bhggh.
.W...bbbgh..
...cbbbb....
..cbbb......
..abbbbb....
....abbbbbb.
........bbba
........cbba
......cbbbb.
.......bbbbb
........bbbb
""")
TAIL_CURL = ("""
...ccbb...
.ccbdbbba.
.cba..bdba
cba.....ba
cb..gh..ba
cd.ghgb.da
cb.hgbb.ba
.cb.dbb.ba
.ccbbb..ba
...bb..cda
......ccba
.....cbba.
bbbbbbbba.
bbbbbaa...
""", """
...ccbb...
.ccbdbbba.
.cba..bdba
cba.....ba
cb.hg...ba
cd.ghgb.da
cb..gbb.ba
.cb.dbb.ba
.ccbbb..ba
...bb..cda
......ccba
.....cbba.
bbbbbbbba.
bbbbbaa...
""")
TAIL_REST = ("""
.......gh.
......hghg
bb..cbbgh.
bbbbbdbh..
bbbaaa....
""", """
.......hg.
bb....hghg
bbbbbbbbgh
bbbaaabb..
""")
CROUCHED_LEGS = """
...bbbb..aa...
....bbb..aa...
...kbb.kkaa...
"""

CABLE = ("""
....qrq.................
qqrq...qqzqqqrqqqqzqqqrq
""", """
...qrq..................
...q..q.................
qqr....qqzqqqrqqqqzqqqrq
""")
SPARKS = (((2, 14, "Z"), (0, 16, "z"), (6, 21, "Z"), (1, 13, "z")), ((7, 13, "z"), (0, 19, "Z"), (3, 14, "z"), (8, 21, "z")),
          ((1, 15, "Z"), (5, 13, "z"), (9, 20, "z"), (0, 14, "z")), ((4, 13, "Z"), (0, 17, "z"), (7, 21, "Z"), (8, 14, "z")))
MANGO = ("""
...7..
.4467.
455667
455666
.5566.
""", """
...7..
...67.
4.0667
450666
.5566.
""", """
......
....7.
..0667
..0666
.5566.
""", """
......
......
......
...06.
..566.
""")
MARKS = {"W": "#fffaf0", "q": RAMP["jungle_bark"][2], "r": RAMP["jungle_bark"][3], "z": RAMP["cable_cyan"][3], "Z": RAMP["cable_cyan"][2],
         "4": RAMP["amber_glow"][3], "5": RAMP["amber_glow"][2], "6": RAMP["hearth"][2], "7": RAMP["fern"][2], "0": RAMP["cream"][3]}


def baby(name: str, state: str, i: int) -> np.ndarray:
    ink = saurians.RAPTORS[name] | MARKS
    fat, eye = name == "crumb", "shut" if name == "toast" else "open"
    jaw = "open" if fat else "shut"
    if state == "chew":
        # Down on the elbows, with a cable that was somebody's evening.
        tug = (0, 1, 0, -1)[i]
        bite = "open" if i % 2 else "shut"
        glee = "glad" if name != "toast" and i == 3 else eye
        rump = layer((saurians.FAT if fat else saurians.BODY)["left"], ink, 6, 12)
        rump[21:] = 0
        layers = [layer(saurians.TAILS["level"], ink, 14, 11 + i % 2), layer(CROUCHED_LEGS, ink, 9, 0, foot=True), rump,
                  layer(face(name, glee, bite), ink, 1 + tug, 11, line=True), layer(CABLE[i % 2], ink, 0, 0, line=True, foot=True)]
        out = pixel.stack(layers, LINE)
        for x, y, color in SPARKS[i]:
            pixel.put(out, x, y, MARKS[color])
            if color == "Z":
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    pixel.put(out, x + dx, y + dy, MARKS["z"])
        return out
    if state == "happy":
        up = (0, 3, 4, 2)[i]
        body = (saurians.FAT if fat else saurians.BODY)["left"]
        legs = saurians.LEGS["left"][0 if i == 0 else 2]
        layers = [layer(saurians.TAILS["level"], ink, 13, 8 - up + i % 2), pixel.move(layer(legs, ink, 6, 0, foot=True), 0, -max(up - 1, 0)),
                  layer(body, ink, 4, 10 - up), layer(face(name, "glad", "open"), ink, 1, 4 - up + (i == 0), line=True)]
        return pixel.stack(layers, LINE)
    if state == "tail_twitch":
        # Flat on the ground like a cat behind a bush, with a tail like a flash of lightning.
        layers = [layer(TAIL_TWITCH[i % 2], ink, 11, 1), layer(CROUCHED_LEGS, ink, 9, 0, foot=True), layer((saurians.FAT if fat else saurians.BODY)["left"], ink, 6, 12),
                  layer(CROUCHED_LEGS, ink, 9, 0, foot=True), layer(face(name, "open", jaw), ink, 1, 13, line=True)]
        return pixel.stack(layers, LINE)
    # Everything else is done sitting down, so that only the tail and the face talk.
    tail, at = {"tail_up": (TAIL_UP[i // 2], (13, 2)), "tail_curl": (TAIL_CURL[i // 2], (13, 7))}.get(
        state, (TAIL_REST[i // 2], (13, 17 + i // 2)))
    nod = 0
    if state == "sit":
        eye = "shut" if name == "toast" or i == 3 else "open"
        nod = (0, 1, 2, 1)[i] if name == "toast" else 0
        jaw = "open" if fat and i % 2 else "shut"
    elif state == "eat":
        eye, jaw, nod = "glad" if i else ("glad" if name == "toast" else "open"), "open" if i in (0, 2) else "shut", (1, 2, 1, 2)[i]
    elif state.startswith("tail"):
        eye, nod = ("open", -1) if state == "tail_up" else ("glad", 0)
    rest = layer(tail, ink, *at)
    layers = [rest, layer(SITTING["fat" if fat else "slim"], ink, 3, 12), layer(face(name, eye, jaw), ink, 1, 5 + nod, line=True)]
    if state == "eat":
        layers.append(layer(MANGO[i], ink, 1, 12 + nod, line=True))
    return pixel.stack(layers, LINE)


FAMILY = ("chew", "sit", "happy", "tail_up", "tail_twitch", "tail_curl", "eat")


# Their mother --------------------------------------------------------------------------------------
# Taller than Corin and covered in feathers. She has the teal of one, the sand of another and the
# red-brown of the third, and she was here before everybody.

DAM_HEAD = {"awake": """
...............gg..gg.......
............gg.ghggghgg.....
..........cccgggghhgghgg....
.......cccccccbggghhgghhg...
....cccccccbbbbbbbgghhggh...
..cccccbbbbbAAAAAbbbghhgg...
.cckkbbbbbbbbyyyXAbbbbghg...
ccbbbbbbbbbbbyyXXybbbbbbd...
cbbbbbbbbbbbbayyyabbbbbbdd..
bbbbbbbbbbbbbbbbbbbdbbbbbdd.
aAAAAAbbbbbbbbbbbbbbdbbbbbb.
.ttAttAAAAAAAAbbbbbbbbbbbba.
..eteeteeteeteAbbbbbbbbbba..
...eeeeeeeeeeeebbbbbbbbba...
....ffffeeeeeeeeebbbbbba....
........fffffeeeeebbbba.....
""", "soft": """
................gg.gg.......
.............ggghgghgg......
..........cccgggghhgghg.....
.......cccccccbggghhgghhg...
....cccccccbbbbbbbgghhggh...
..cccccbbbbbbbbbbbbbghhgg...
.cckkbbbbbbbbbbbbbbbbbghg...
ccbbbbbbbbbbXbbbbXbbbbbbd...
cbbbbbbbbbbbbXXXXbbbbbbbdd..
bbbbbbbbbbbbbbbbbbbdbbbbbdd.
abbbbbbbbbbbbbbbbbbbdbbbbbb.
.aAAbbbbbbbbbAbbbbbbbbbbbba.
..eeAAAAAAAAAbbbbbbbbbbbba..
...eeeeeeeeeeeebbbbbbbbba...
....ffffeeeeeeeeebbbbbba....
........fffffeeeeebbbba.....
"""}
FOOT = """
.k..bbb..
k..bbba..
..bbbbba.
bbbabbabb
kkkakkakk
"""
DAM = dict(zip("Aabc", RAMP["raptor_dam"])) | {"g": RAMP["raptor_toast"][2], "h": RAMP["raptor_toast"][1], "d": RAMP["raptor_toast"][1], "e": RAMP["raptor_belly"][2],
                                              "f": RAMP["raptor_belly"][1], "k": RAMP["umber"][1], "y": RAMP["amber_glow"][2], "X": RAMP["eye"][0], "t": "#fffaf0"}


def feathers(f: Rig, root: list[Point], tips: list[Point], ramp: str) -> np.ndarray:
    """Long feathers side by side, each lying on the next: a lit edge, a flat blade, a dark tip."""
    img = pixel.new(f.w, f.h)
    shades = RAMP[ramp]
    for n, ((ax, ay), (bx, by)) in enumerate(zip(root, tips)):
        mask = f.limb_mask([(ax, ay), ((ax + bx * 2) / 3, (ay + by * 2) / 3), (bx, by)], [3, 3.6, 1.4])
        pixel.paint(img, mask, shades[2])
        pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), shades[1])
        pixel.paint(img, f.stroke(((ax * 2 + bx) / 3, (ay * 2 + by) / 3), (bx, by)) & mask, shades[3] if n % 2 else shades[1])
    return f.layer(img)


def spread(a: Point, b: Point, count: int) -> list[Point]:
    return [(a[0] + (b[0] - a[0]) * n / (count - 1), a[1] + (b[1] - a[1]) * n / (count - 1)) for n in range(count)]


def striped(f: Rig, img: np.ndarray, lines: list[tuple[Point, Point]]) -> np.ndarray:
    """Bars of the third child's color across her back."""
    solid = img[..., 3] == 255
    for a, b in lines:
        for dx in (0, 1):
            pixel.paint(img, f.stroke((a[0] + dx, a[1]), (b[0] + dx, b[1])) & solid, DAM["d"])
    return img


def leg(f: Rig, hip: Point, foot: Point, far: bool = False, tap: int = 0) -> list[np.ndarray]:
    ramp = "raptor_dam_far" if far else "raptor_dam"
    ink = DAM | (dict(zip("Aabc", RAMP["raptor_dam_far"])) if far else {})
    knee, ankle = (foot[0] - 2, hip[1] + 11), (foot[0] + 6, foot[1] - 8)
    rows = FOOT if not tap else FOOT.replace(".k..bbb\nk..bbba", "k...bbb\n.kkbbba")
    return [f.grid(rows, ink, foot[0] - 6, foot[1] - 4), f.limb([ankle, (foot[0] + 1, foot[1] - 2)], [4, 3.6], ramp),
            f.limb([(knee[0], knee[1] + 1), ankle], [6.5, 4], ramp), f.limb([hip, ((hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2 - 0.5), knee], [13, 12, 7], ramp)]


def mother(state: str, i: int) -> np.ndarray:
    f = Rig(64, 64)
    breath = (0, 0, 1, 1)[i]
    sway = (0, 1, 2, 1)[i]
    if state == "idle":
        chest, rump, head, eyes = (31, 29 - breath), (43, 31), (1, 2 - breath), "awake"
        neck = [(22, 13 - breath), (27, 20 - breath), chest]
        tail = [rump, (52, 28 + sway * 0.5), (59, 23 + sway)]
        arm = [(29, 32 - breath), (25, 38 - breath), (18, 37 - breath)]
    elif state == "bow":
        dip = (0, 2, 3, 2)[i]
        chest, rump, head, eyes = (30, 39 + dip), (43, 32), (1, 35 + dip), "soft"
        neck = [(20, 45 + dip), (25, 42 + dip), chest]
        tail = [rump, (51, 25 - sway * 0.5), (57, 15 - sway)]
        arm = [(29, 45 + dip), (28, 52 + dip * 0.7), (20, 58)]
    else:
        rub = (0, 2, 3, 1)[i]
        chest, rump, head, eyes = (31, 33), (44, 32), (rub, 28 + (0, 1, 0, -1)[i]), "soft"
        neck = [(21 + rub, 38), (27, 34), chest]
        tail = [rump, (53, 29 - sway), (60, 24 - sway * 2)]
        arm = [(30, 38), (27, 45), (20, 47)]
    tx, ty = tail[2]
    px, py = tail[1]
    ux, uy = (tx - px) / 10, (ty - py) / 10
    # Blades on both sides of the last third of the tail, like a palm frond.
    fan = pixel.new(64, 64)
    for n in (0, 1, 2):
        rx, ry = tx - ux * (6 - 3 * n), ty - uy * (6 - 3 * n)
        for side in (-1, 1):
            blade = f.limb([(rx, ry), (rx + ux * 3 - uy * side * 3, ry + uy * 3 + ux * side * 3), (rx + ux * 6.5 - uy * side * 4.5, ry + uy * 6.5 + ux * side * 4.5)], [2.4, 3, 1.2], "raptor_toast")
            pixel.over(fan, blade)
    fan[fan[..., 3] == pixel.INNER, 3] = 255
    wing = feathers(f, spread(arm[2], arm[1], 4) + spread(arm[1], arm[0], 3)[1:], spread((arm[2][0] + 6, arm[2][1] + 8), (arm[1][0] + 10, arm[1][1] + 9), 4)
                    + spread((arm[1][0] + 13, arm[1][1] + 6), (arm[0][0] + 12, arm[0][1] + 8), 2), "raptor_teal")
    if state == "bow":
        wing[62:] = 0
    body = f.limb([neck[0], neck[1], chest, rump, tail[1], tail[2]], [10, 11, 17, 16, 7, 3], "raptor_dam")
    slope = (rump[1] - chest[1]) / (rump[0] - chest[0])
    body = striped(f, body, [((x, chest[1] + slope * (x - chest[0]) - 11), (x - 3, chest[1] + slope * (x - chest[0]) - 3)) for x in (33, 38, 43)]
                   + [((49, tail[1][1] - 6), (47, tail[1][1] + 1)), ((54, tail[1][1] - 6), (53, tail[1][1]))])
    solid = body[..., 3] == 255
    throat = f.limb_mask([(neck[0][0] - 4, neck[0][1] + 1), (neck[1][0] - 4, neck[1][1] + 1), (chest[0] - 6, chest[1] + 3), (chest[0], chest[1] + 9)], [6, 5, 7, 5]) & solid
    # Down on the breast, in rows of short feathers.
    pixel.paint(body, throat, DAM["e"])
    pixel.paint(body, throat & ~pixel.shift(throat, -2, 0), DAM["f"])
    ticks = np.zeros((64, 64), bool)
    for y in range(4, 60, 4):
        ticks[y, (y // 4 % 2) * 3::6] = True
        ticks[y + 1, (y // 4 % 2) * 3 + 1::6] = True
    coat = solid & (body[..., :3] == pixel.rgb(DAM["b"])).all(axis=2)
    pixel.paint(body, ticks & coat & ~pixel.shift(~solid, 0, 3), DAM["a"])
    hand = f.grid("kbb\nk.b\nkb.", DAM, arm[2][0] - 2, arm[2][1] - 1)
    hips = (rump[0] - 1, rump[1] + 5)
    layers = [fan, *leg(f, (hips[0] + 4, hips[1] + 1), (hips[0] + 5, 61), far=True), body, *leg(f, hips, (hips[0] - 6, 62), tap=state == "idle" and i == 2),
              wing, f.limb(arm, [6, 4.5, 3], "raptor_dam"), hand, f.grid(DAM_HEAD[eyes], DAM, *head)]
    return pixel.stack(layers, LINE)


# The stick -----------------------------------------------------------------------------------------

STICK = ("""
................
................
................
................
................
...........gG...
..........gG....
.xwwxwwwwxwwxw..
.wvvvwvvvvvvwv..
.....w..........
......w.........
""", """
................
.xw.............
.wwv............
..wxv...........
...wwv..gG......
....wxv.gG......
.....wwvG.......
......wxv.......
......vwwv......
.....w..wxv.....
.........wwv....
..........wxv...
...........wv...
""", """
................
.......xw.......
.......wv.......
.......wv.......
.....w.xv.......
......wwv.......
.......wv.......
.......xv.......
.......wvw......
.......wvGg.....
.......wv.Gg....
.......xv.......
.......wv.......
.......wv.......
""", """
................
.............xw.
............xwv.
...........wwv..
..........xwv...
.........wwv....
........xwvG....
.......wwv.gG...
......xwv...g...
.....wwvw.......
....xwv..w......
...wwv..........
..xwv...........
..wv............
""")
STICK_INK = {"x": RAMP["wood"][4], "w": RAMP["wood"][3], "v": RAMP["wood"][1], "g": RAMP["fern"][3], "G": RAMP["fern"][2]}


def stick(state: str, i: int) -> np.ndarray:
    img = pixel.new(16, 16)
    if state == "lie":
        pixel.grid(img, 0, 4, STICK[0], STICK_INK)
    else:
        pixel.grid(img, 0, 1 if i in (1, 3) else 0, STICK[i], STICK_INK)
    return pixel.outline(img, LINE)


# The basket of the lift ----------------------------------------------------------------------------
# It is open at the front: whoever stands on the boards in the middle has the back wall behind them
# and a post of the wall on either side.

LIFT_W, LIFT_H = 48, 64
RIM, FLOOR = 33, 58  # rows of the rim and of the front edge of the boards


def weave(img: np.ndarray, mask: np.ndarray, shades: list[str]) -> None:
    """Basketwork: strands that go over one post and under the next."""
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        over = ((x // 3) + (y // 2)) % 2
        color = shades[2] if over else shades[1]
        if over and y % 2 == 0:
            color = shades[3]
        if x % 3 == 2 and not over:
            color = shades[0]
        pixel.put(img, int(x), int(y), color)


def basket(state: str, i: int) -> np.ndarray:
    moving = state == "moving"
    dx = (0, 1, 0, -1)[i] if moving else 0
    f = Rig(LIFT_W, LIFT_H)
    woven, wood, cream, orchid, moss = RAMP["woven"], RAMP["wood"], RAMP["cream"], RAMP["orchid"], RAMP["mossy"]
    dark = [palette.mix(shade, RAMP["indoor_dark"][0], 0.55) for shade in woven]
    img = pixel.new(LIFT_W, LIFT_H)
    cx = 23 + dx
    # The ropes: one up to the cable, four down to the rim, the two at the back darker.
    ropes = pixel.new(LIFT_W, LIFT_H)
    for a, b, shades in (((cx, 12), (16 + dx, RIM - 5), dark), ((cx + 1, 12), (31 + dx, RIM - 5), dark), ((cx, 12), (5 + dx, RIM), cream), ((cx + 1, 12), (42 + dx, RIM), cream)):
        line = f.stroke(a, b)
        for y, x in zip(*np.nonzero(line)):
            pixel.put(ropes, int(x), int(y), shades[2 if (x + y) % 3 else 1])
    for y in range(0, 9):
        x = 23 + (dx if y > 4 else 0)
        pixel.put(ropes, x, y, cream[3 if (y // 2) % 2 else 2])
        pixel.put(ropes, x + 1, y, cream[1 if (y // 2) % 2 else 2])
    pixel.over(img, pixel.outline(ropes, LINE))
    # The block that holds them, with a ribbon for luck.
    block = pixel.new(LIFT_W, LIFT_H)
    pixel.grid(block, cx - 3, 6, """
..uuuu..
.uttttts
.utsstts
.utttsss
..wwwv..
..wwwv..
""", {"u": RAMP["brass"][3], "t": RAMP["brass"][2], "s": RAMP["brass"][1], "w": wood[3], "v": wood[1]})
    flutter = i % 2 if moving else 0
    pixel.grid(block, cx + 4, 9, ("""
pq...
.pqq.
..rrq
...rr
""", """
.pqq.
pqrrq
...rr
.....
""")[flutter], {"p": orchid[3], "q": orchid[2], "r": moss[2]})
    pixel.over(img, pixel.outline(block, LINE))
    # The inside: the back of the rim, the wall in shadow, the boards.
    inside = oval(f, 24 + dx, RIM + 1, 19.5, 5.4) | pixel.poly(LIFT_W, LIFT_H, [(4.5 + dx, RIM + 1), (43.5 + dx, RIM + 1), (40 + dx, FLOOR), (8 + dx, FLOOR)])
    room = pixel.new(LIFT_W, LIFT_H)
    weave(room, inside, dark)
    back = oval(f, 24 + dx, RIM + 1, 20.5, 6.4) & ~oval(f, 24 + dx, RIM + 3, 19.5, 6)
    pixel.paint(room, back, woven[1])
    pixel.paint(room, back & ~pixel.shift(back, 0, 1), woven[2])
    boards = pixel.poly(LIFT_W, LIFT_H, [(11 + dx, 51), (37 + dx, 51), (39 + dx, FLOOR + 1), (9 + dx, FLOOR + 1)])
    pixel.paint(room, boards, wood[2])
    for x in range(12, 38, 5):
        pixel.paint(room, f.stroke((x + dx + (x - 24) * -0.1, 51), (x + dx, FLOOR)) & boards, wood[1])
    pixel.paint(room, boards & ~pixel.shift(boards, 0, 1), wood[1])
    pixel.over(img, pixel.outline(room, LINE))
    # The front wall, left and right of the way in.
    for side in (-1, 1):
        wall = pixel.poly(LIFT_W, LIFT_H, [(3, RIM + 2), (14, RIM + 5), (14, FLOOR + 4), (10, FLOOR + 3.5), (6, FLOOR)])
        rim = pixel.poly(LIFT_W, LIFT_H, [(2, RIM), (6, RIM + 1), (15, RIM + 4), (15, RIM + 8), (6, RIM + 5), (2, RIM + 3.5)])
        if side > 0:
            wall, rim = wall[:, ::-1], rim[:, ::-1]
        wall, rim = pixel.shift(wall, dx, 0), pixel.shift(rim, dx, 0)
        front = pixel.new(LIFT_W, LIFT_H)
        weave(front, wall, woven)
        shade = wall & ~pixel.shift(wall, -2 if side > 0 else -1, 0)
        pixel.paint(front, shade, woven[1])
        post = wall & ~pixel.shift(wall, side * 2, 0)
        pixel.paint(front, post, wood[2])
        pixel.paint(front, post & ~pixel.shift(post, 1, 0), wood[3])
        for y, x in zip(*np.nonzero(wall & ~post)):
            row = y - (RIM + 14) + (abs(x - dx - 23.5) > 15)  # a woven band that follows the bend of the wall
            if 0 <= row < 6:
                zig = abs((x - dx) % 6 - 3)
                pixel.put(front, int(x), int(y), moss[2] if row in (0, 5) else orchid[3] if row - 1 == zig else orchid[1] if row - 1 > zig else orchid[2])
        pixel.paint(front, rim, woven[2])
        pixel.paint(front, rim & ~pixel.shift(rim, 0, 1), woven[4])
        pixel.paint(front, rim & ~pixel.shift(rim, 0, -1), woven[1])
        for x in range(3, 46, 3):
            pixel.paint(front, rim & (np.arange(LIFT_W)[None, :] == x + dx) & pixel.shift(rim, 0, 1), woven[1])
        pixel.over(img, pixel.outline(front, LINE))
    # The sill, and a lamp like a seed pod.
    sill = pixel.new(LIFT_W, LIFT_H)
    pixel.rect(sill, 15 + dx, FLOOR, 18, 1, wood[3])
    pixel.rect(sill, 15 + dx, FLOOR + 1, 18, 2, wood[2])
    pixel.over(img, pixel.outline(sill, LINE))
    lit = not moving or i != 2
    lamp = pixel.new(LIFT_W, LIFT_H)
    cyan = RAMP["cable_cyan"]
    pixel.grid(lamp, 40 + dx, RIM + 6, """
.l.
lfl
gzz
gzy
.y.
""", {"l": RAMP["fern"][1], "f": RAMP["fern"][2], "g": cyan[4 if lit else 3], "z": cyan[3 if lit else 2], "y": cyan[2 if lit else 1]})
    pixel.over(img, pixel.outline(lamp, LINE))
    if not moving:
        # On the ground: a shadow to the right, and moss that has got used to it.
        for x in range(8, 46):
            if (x + 1) % 2 and img[63, x, 3] == 0:
                pixel.put(img, x, 63, "#2f4a4c")
            if x % 2 and img[62, x, 3] == 0 and x > 32:
                pixel.put(img, x, 62, "#2f4a4c")
    return img


def main() -> None:
    save("raptor_family", {f"{name}_{state}": [baby(name, state, i) for i in range(4)] for name in saurians.RAPTORS for state in FAMILY})
    save("raptor_mother", {state: [mother(state, i) for i in range(4)] for state in ("idle", "bow", "nuzzle")})
    save("stick", {state: [stick(state, i) for i in range(4)] for state in ("fly", "lie")})
    save("basket_lift", {state: [basket(state, i) for i in range(4)] for state in ("still", "moving")})


if __name__ == "__main__":
    main()
