"""Tessa's special animations on the map, facing left. The last frame of each stays on the screen.

She rates her own landings: `vault` and `cartwheel` end with both arms in the air.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
from make_tessa import BODY, BOW, CURL, HEAD, INK, LEGS, SATCHEL, SIDE_TAIL, SLEEVE, TAIL, WAND, flip
from portrait import Easel
from posing import Spot, Stage, look, save

R = palette.RAMPS
E = Stage(24, 32, INK | {"C": "#d8413f", "D": R["bow"][4]}, (4, 8))
E_LINE = Easel(24, 32, INK)  # for its curves
STAND = LEGS["side"][0]
PINK, LILAC = (R["bow"][3], R["bow"][2]), (R["ribbon"][3], R["ribbon"][1])

CROUCH = """
.....qqpwv......
....rqqp.pp.....
"""
# Off the ground: legs apart, tucked, and stretched down again.
LEAP = """
.......wwwvvv.......
.qqwwwww...vvvvpp...
rrqpww.......vvpqq..
................pp..
"""
TUCK = """
....wwwwv.......
...qqwwwv.......
..rqqpqpv.......
....rqqp........
"""
REACH = """
......wwv.......
.....wwvv.......
....qqpvv.......
...rqq.pp.......
......rqp.......
"""
ARMS = {
    "side": SLEEVE,
    "up": """
bp...
.bb..
..kk.
..jkk
""",
    "front": """
.....k
pbbkkk
bb.jkj
""",
    "back": """
kk....
jkkbb.
...bbp
.....b
""",
    "ahead": """
bp...
.bb..
..bkk
....k
""",
    "brow": """
..bbb
.ppb.
bb...
bkk..
.kkk.
""",
}
STAMP = """
.C.
.C.
TTt
"""
SLIP = """
BBBBB
BjjjB
BBBBB
BjjBB
BBBBB
"""
SEALED = """
BBBBB
BjCBB
BCCCB
BjCBB
BBBBB
"""
# The wheel, seen from the front: on her side with the crown to the left, and upside down.
SIDE_HEAD = """
..fffeed..
.ffeebbba.
ffefebXXb.
feeeebbbb.
fefefbbbbM
eeeeebbbbM
eeefebXXb.
deeeebbba.
.ddedbbba.
..ddddaa..
"""
SIDE_BODY = """
.kkjk....
oghhqihkk
Tkkkqihkj
nhhgqikkj
.hggqhgkk
.kjj.ggjj
"""
SIDE_LEGS = """
.......qp
.....wqqr
...wwv.pp
wwwv.....
vv.......
.vvv.....
...vvpp..
.....pqq.
......pp.
"""
OVER_HEAD = """
....abMMbb..
...abbbbbbb.
...bXbbXbbd.
...bXbbXbbd.
...ebbbbbbd.
...eebebeed.
...eefeeeed.
....eeeeed..
.....dddd...
"""
OVER_BODY = """
...kkjkkjkkj....
....ihhkhhhg....
.....qTqqqp.....
.....ihkhhg.....
.....ihkhhg.....
....kooTTnnj....
"""
OVER_LEGS = """
.qq..........pp.
rqqp........qpqq
...ww......wv...
....wwv..wwv....
......wwwv......
"""
SPARKS = ("#ffffff", R["brass"][3], R["ribbon"][3])


def band(points: list[Spot], shades: tuple[str, str] = PINK) -> list[Spot]:
    """A ribbon through the points, two pixels thick."""
    path = np.zeros((32, 24), bool)
    line = E_LINE.curve(points, closed=False)
    for a, b in zip(line, line[1:]):
        path |= E.stroke(a, b)
    light = [(int(x), int(y), shades[0]) for y, x in zip(*np.nonzero(path))]
    return [(x, y + 1, shades[1]) for x, y, _ in light] + light


def star(x: float, y: float, large: bool = False) -> list[Spot]:
    if not large:
        return [(x, y, SPARKS[1])]
    return [(x + dx, y + dy, SPARKS[2]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [(x, y, SPARKS[0])]


def wand_at(x: float, y: float) -> np.ndarray:
    return E.part(WAND, x, y, line=True)


def finish(layers: list[np.ndarray], curl: tuple[float, float], over: list[Spot] | None, behind: list[Spot] | None) -> np.ndarray:
    out = E.dots(behind or [])
    pixel.over(out, E.stack(layers))
    pixel.over(out, E.part(CURL, *curl))
    pixel.over(out, E.dots(over or []))
    return out


def side(up: float = 0, head: tuple[float, float] = (0, 0), body: tuple[float, float] = (0, 0), legs: str | None = STAND, legs_at: tuple[float, float] | None = None, arm: str = "side",
         arm_at: tuple[float, float] = (9, 14), far: str = "", far_at: tuple[float, float] = (0, 0), tail: int = 0, tail_at: tuple[float, float] = (0, 0), eyes: str = "open",
         wand: np.ndarray | None = None, items: list[np.ndarray] | None = None, bag: bool = True, over: list[Spot] | None = None, behind: list[Spot] | None = None) -> np.ndarray:
    """Tessa facing left. `up` lifts all of her off the ground."""
    hx, hy = head[0], head[1] - up
    bx, by = body[0], body[1] - up
    layers = [E.part(ARMS[far], far_at[0], far_at[1] - up, line=True)] if far else []
    layers += [wand] if wand is not None else []
    if legs_at:
        layers.append(E.part(legs, legs_at[0], legs_at[1] - up))
    elif legs:
        layers.append(E.foot(legs, 0, round(up)))
    layers += [E.part(SIDE_TAIL[tail], 10 + hx + tail_at[0], 6 + hy + tail_at[1], line=True), E.part(look(HEAD["left"], eyes), hx, 5 + hy, line=True), E.part(BODY["left"], bx, 14 + by)]
    layers += [E.part(SATCHEL, 10 + bx, 17 + by, line=True)] if bag else []
    layers += list(items or [])
    layers += [E.part(ARMS[arm], arm_at[0], arm_at[1] - up, line=True), E.part(flip(BOW), 9 + hx, 5 + hy, line=True)]
    return finish(layers, (5 + hx, 1 + hy), over, behind)


def front(facing: str = "down", up: float = 0, legs: str = LEGS["front"][0], pose: str = "cheer", tail: int = 0, wink: bool = False, wand: bool = False, over: list[Spot] | None = None,
          behind: list[Spot] | None = None) -> np.ndarray:
    """Tessa from the front or from behind, with her arms in the air or a hand at her brow."""
    face = HEAD[facing]
    if wink:
        face = face.replace("bXbbXbad", "bXbbbbad").replace("bXbbXba", "bXbbXXa")
    layers = [E.foot(legs, 0, round(up)), E.part(face, 0, 5 - up, line=True), E.part(TAIL[tail], 0, 7 - up), E.part(flip(TAIL[tail]), 12, 7 - up), E.part(BODY[facing], 0, 14 - up)]
    if wand:
        layers.append(wand_at(-2, 4 - up) if pose == "cheer" else wand_at(14, 14 - up))
    if pose == "cheer":
        layers += [E.part(ARMS["up"], -1, 11 - up, line=True), E.part(flip(ARMS["up"]), 12, 11 - up, line=True)]
    else:
        layers.append(E.part(flip(SLEEVE), 11, 14 - up, line=True))
    layers += [E.part(BOW, 2, 5 - up, line=True), E.part(flip(BOW), 11, 5 - up, line=True)]
    if pose == "salute":
        layers.append(E.part(ARMS["brow"], 0, 9 - up, line=True))
    return finish(layers, (7, 1 - up), over, behind)


def vault() -> list[np.ndarray]:
    """Down, off, and over: the ribbon draws the way she took. Then the landing, which gets a ten."""
    return [
        side(head=(-1, 3), body=(0, 2), legs=CROUCH, arm="back", arm_at=(8, 16), eyes="open", tail_at=(0, -1), wand=wand_at(14, 9)),
        side(up=3, head=(-1, 1), body=(0, 0), legs=LEAP, legs_at=(-2, 18), arm="back", arm_at=(8, 14), far="front", far_at=(-1, 13), tail=1, wand=wand_at(-3, 9), over=band([(20, 28), (22, 24), (19, 20), (22, 17)])),
        side(up=7, head=(-1, 1), body=(0, 0), legs=TUCK, legs_at=(0, 17), arm="back", arm_at=(8, 14), far="front", far_at=(-1, 13), tail=1, tail_at=(0, -1), wand=wand_at(-3, 6), over=band([(22, 31), (23, 24), (18, 19), (15, 24), (20, 26)])),
        side(up=5, head=(0, 0), body=(0, 0), legs=REACH, legs_at=(-1, 18), arm="back", arm_at=(8, 14), far="front", far_at=(-1, 13), tail=1, tail_at=(0, -3), wand=wand_at(-3, 9), over=band([(18, 7), (21, 12), (19, 18), (22, 24), (19, 30)])),
        side(head=(-1, 3), body=(0, 2), legs=CROUCH, arm="back", arm_at=(8, 15), far="front", far_at=(-1, 16), tail=1, tail_at=(0, -2), eyes="shut", wand=wand_at(-3, 12), behind=band([(1, 28), (8, 30), (18, 29), (22, 25), (20, 20)])),
        front(wand=True, behind=band([(3, 12), (8, 6), (17, 5), (22, 11), (20, 20), (22, 27), (15, 30)]), over=star(1, 26) + star(21, 28, True)),
    ]


def wheel_side(turned: bool) -> np.ndarray:
    """Halfway to her hands, or halfway back to her feet."""
    light = str.maketrans("fdca", "dfac")

    def grid(rows: str, x: float, y: float, line: bool = False) -> np.ndarray:
        if not turned:
            return E.part(rows, x, y, line=line)
        width = max(map(len, rows.strip("\n").split("\n")))
        return E.part(flip("\n".join(row.ljust(width, ".") for row in rows.strip("\n").split("\n"))).translate(light if rows is SIDE_HEAD else {}), 16 - x - width, y, line=line)

    layers = [grid("..bbkk\n.bb.jk\nbp....", 0, 2, True), grid(SIDE_LEGS, 11, 6), grid("kk\nkj\nbb\nbb\nbb\npb", 6, 17), grid(SIDE_BODY, 5, 10, True),
              grid(SIDE_HEAD, -3, 8, True), grid("eee..\ndeeee\n..ddd", -2, 3), grid("eed\need\ned.\ned.\nd..", -2, 18), grid("43\n33\nt.", -2, 6, True), grid("t.\n33\n32", -2, 16, True)]
    path = [(20, 8), (14, 3), (5, 4), (1, 10)] if not turned else [(3, 8), (9, 3), (18, 4), (22, 10)]
    return finish(layers, (99, 0), None, band(path, LILAC))


def cartwheel() -> list[np.ndarray]:
    arm = "kk.\nkkj\n.kk\n.bb\n.bb\nbb.\nbb.\nbb.\nbb.\npp.\nbb."
    over = [E.part(OVER_LEGS, 0, 0), E.part(OVER_BODY, 0, 4, True), E.part(flip(arm), 1, 9), E.part(arm, 12, 9), E.part("ee.\need\nede\n.ed\n.d.", 2, 17, True), E.part(".ee\need\needd\n.ed\n..d", 11, 17, True),
            E.part(OVER_HEAD, 0, 10, True), E.part("t..\n332\n3.4", 3, 16, True), E.part("..t\n332\n4.3", 10, 16, True)]
    return [
        front(tail=0, behind=band([(20, 18), (23, 24), (18, 30), (8, 29)])),
        wheel_side(False),
        finish(over, (99, 0), None, band([(2, 22), (0, 12), (6, 4), (16, 3), (22, 10), (22, 20)], LILAC)),
        wheel_side(True),
        side(head=(-1, 3), body=(0, 2), legs=CROUCH, arm="back", arm_at=(8, 15), far="front", far_at=(-1, 16), tail=1, tail_at=(0, -2), eyes="shut", behind=band([(3, 30), (12, 30), (22, 26), (21, 19)])),
        front(tail=0, wand=True, behind=band([(3, 12), (8, 6), (17, 5), (22, 11), (20, 20), (22, 27), (15, 30)]), over=star(2, 27, True) + star(21, 24)),
    ]


def coil(phase: float, low: float, high: float, turns: float, wide: float = 10.5) -> tuple[list[Spot], list[Spot]]:
    """Loops of ribbon around her: what lies behind her, and what passes in front. Never across her face."""
    behind, before = [], []
    n = 110
    for i in range(n):
        t = i / (n - 1)
        a = t * turns + phase
        x, y = 12 + math.sin(a) * wide * (1 - 0.25 * t), low - t * (low - high) + math.cos(a) * 1.4
        light, shade = PINK if t < 0.45 else (R["ribbon"][3], R["ribbon"][2]) if t < 0.75 else LILAC
        hidden = math.cos(a) < 0 or (6 < x < 18 and 11 < y < 23)
        (behind if hidden else before).extend([(x, y + 1, shade), (x, y, light)])
    return (sorted(behind, key=lambda s: s[2] in (PINK[0], LILAC[0])), sorted(before, key=lambda s: s[2] in (PINK[0], LILAC[0])))


def ribbon_twirl() -> list[np.ndarray]:
    """Once around on her toes, and the ribbon keeps going when she has stopped."""
    out = []
    for i, (facing, low, high, turns) in enumerate((("left", 29, 25, 3.4), ("down", 29, 20, 5), ("right", 29, 12, 7), ("up", 29, 5, 9), ("left", 28, 3, 9.4), ("left", 23, 3, 7))):
        behind, before = coil(-1.2 + i * 1.5, low, high, turns)
        if facing in ("down", "up"):
            out.append(front(facing, up=1 if i else 0, legs=LEGS["front"][2], tail=1, behind=behind, over=before))
        elif facing == "right":
            shape = side(up=1, legs=LEGS["side"][2], far="ahead", far_at=(-1, 10), tail=1, bag=False)
            img = E.dots(behind)
            pixel.over(img, pixel.flip(shape))
            pixel.over(img, E.dots(before))
            out.append(img)
        else:
            last = i == 5
            out.append(side(up=0 if last or not i else 1, legs=STAND if last or not i else LEGS["side"][2], far="ahead", far_at=(-1, 10), tail=0 if last else 1, eyes="shut" if last else "open",
                            behind=behind, over=before + (star(2, 7, True) + star(21, 12) if last else [])))
    return out


def salute() -> list[np.ndarray]:
    """Heels together, hand to the brow. The bells ring a moment longer than she stands still."""
    low = band([(19, 28), (13, 30), (5, 29), (2, 25), (4, 22)], LILAC)
    return [
        side(wand=wand_at(1, 14), behind=low),
        front(pose="turn", up=3, legs=LEGS["front"][3], tail=0, wand=True, behind=low),
        front(pose="salute", tail=1, wand=True, behind=low),
        front(pose="salute", wand=True, behind=low),
        front(pose="salute", wand=True, wink=True, behind=low, over=star(17, 17, True)),
        front(pose="salute", wand=True, wink=True, behind=low),
    ]


def stamp_slip() -> list[np.ndarray]:
    """The slip on her palm, the stamp up, down, and a red star on it. Signed for."""
    def paper(rows: str, x: float, y: float) -> list[np.ndarray]:
        return [E.part(rows, x, y, line=True), E.part("bb\nap", x + 3, y + 4, line=True)]

    hit = [(x, y, R["brass"][3]) for x, y in ((0, 21), (1, 19), (0, 29), (2, 30), (10, 29))]
    reach = dict(arm="front", arm_at=(5, 15))
    return [
        side(items=[E.part(SLIP, 0, 14, line=True)], **reach),
        side(items=[E.part(SLIP, 0, 16, line=True), E.part(STAMP, -2, 6, line=True)], far="ahead", far_at=(-1, 9), **reach),
        side(head=(0, 1), body=(0, 1), items=[E.part(SLIP, 0, 17, line=True), E.part(STAMP, 1, 14, line=True)], arm="front", arm_at=(5, 17), tail=1, tail_at=(0, -1), eyes="shut", over=hit),
        side(items=[E.part(SEALED, 0, 16, line=True), E.part(STAMP, -2, 7, line=True)], far="ahead", far_at=(-1, 10), **reach),
        side(items=paper(SEALED, -3, 6), over=star(3, 25, True), tail=1),
        side(items=paper(SEALED, -3, 14), eyes="shut"),
    ]


def hop_in_place() -> list[np.ndarray]:
    """She cannot wait. The pigtails always arrive last."""
    def trail(y: float) -> list[Spot]:
        return band([(4, 27 - y), (10, 30 - y / 2), (18, 29 - y / 2), (22, 24)], LILAC)

    hold = lambda up: wand_at(1, 14 - up)
    return [
        side(wand=hold(0), behind=trail(0)),
        side(head=(0, 2), body=(0, 2), legs=CROUCH, arm_at=(9, 16), tail=1, tail_at=(0, -1), eyes="shut", wand=hold(-2), behind=trail(0)),
        side(up=4, legs=REACH, legs_at=(0, 19), arm="back", arm_at=(8, 14), far="ahead", far_at=(-1, 10), tail=0, tail_at=(0, 2), wand=wand_at(-2, 2), behind=trail(3)),
        side(up=6, legs=TUCK, legs_at=(1, 18), arm="back", arm_at=(8, 13), far="ahead", far_at=(-1, 10), tail=1, wand=wand_at(-2, 0), behind=trail(5), over=star(1, 27) + star(21, 10, True)),
        side(up=3, legs=REACH, legs_at=(0, 19), arm="back", arm_at=(8, 13), far="ahead", far_at=(-1, 10), tail=1, tail_at=(0, -4), wand=wand_at(-2, 3), behind=trail(2)),
        side(wand=hold(0), behind=trail(0), tail=1, tail_at=(0, -1)),
    ]




def main() -> None:
    save("tessa", [("vault", vault()), ("cartwheel", cartwheel()), ("ribbon_twirl", ribbon_twirl()), ("salute", salute()), ("stamp_slip", stamp_slip()), ("hop_in_place", hop_in_place())])


if __name__ == "__main__":
    main()
