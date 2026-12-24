"""Kate's special animations on the map, mostly facing left. The last frame of each stays on the screen.

She talks to statues as she talks to everybody, and her Tyrannosaurus has very small arms.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from make_kate import BODY, CRYSTAL, HEAD, INK, LEGS, LOCKS, PACK_FRONT, PACK_SIDE, SIDE_LOCKS, SLEEVE, WIDE_SLEEVE, flip
from posing import Spot, Stage, look, save

R = palette.RAMPS
AMBER = R["amber_glow"]
E = Stage(24, 32, INK | {"K": "#5a1f2c", "R": "#e8737a", "O": R["roof"][2], "L": R["skin"][0]}, (4, 8))
STAND = LEGS["side"][0]
FRONT = LEGS["front"]
At = tuple[float, float]

FACES = {
    "open": HEAD["down"],
    "laugh": HEAD["down"].replace("ebXbbXbeed..", "ebbbbbbeed..").replace("PXbbXPeeed", "XXbbXXeeed").replace("ebbMMbaeed", "ebMRRMaeed"),
    "shut": HEAD["down"].replace("bXbbXbeed..", "bbbbbbeed..").replace("PXbbXPeeed", "XXbbXXeeed"),
}
PROFILES = {
    "open": HEAD["left"],
    "calm": HEAD["left"].replace("...MMbb", "..bbMbb"),
    "soft": look(HEAD["left"].replace("...MMbb", "..bbMbb"), "soft"),
    "low": look(HEAD["left"].replace("...MMbb", "..bbMbb"), "shut"),
    "laugh": look(HEAD["left"], "shut").replace("...MMbb", "..MWMbb"),
    "talk": HEAD["left"].replace("...MMbb", "..MWMbb"),
}
# The jaws of a Tyrannosaurus, as far as a girl of nine can open them.
ROAR = """
....efffe.......
...essffeee.....
..eS45Sfeeee....
.beS67Sqqqed....
.bbXbbbeefeed...
bbbbPbbefeeed...
bWMWMMbeefeed...
.KKRRMbdeefed...
.KRRRMbeefed....
bWRWMMba........
bbbbbba.........
.aaaa...........
"""
CROUCH = """
.....onnnm......
....2211.21.....
...t321.t321....
"""
FRONT_CROUCH = """
....onn..nmm....
....322..221....
...3t2....2s1...
"""
KNEEL = """
.....onnnnm.....
....onnnnm221...
....nnnmm2211...
"""
SIT = """
....onnnnnm.....
.22onnnnnmm.....
t321............
"""
KNEES_UP = """
.....nn.........
....onnn........
...onnmnnm......
...onm.onmm.....
..322.nnnmm.....
.t321...........
"""
# One enormous foot in the air: the near one, and the far one in the shade.
FOOT = """
...oonnn
.322nnnm
t3221mm.
t32221..
.3221...
"""
FAR_FOOT = """
...nnmmm
.211mmmm
s2111mm.
s21111..
.2111...
"""
ARMS = {
    "hang": SLEEVE,
    "up": """
bb..
bb..
pp..
.xw.
.ihh
..hh
""",
    "out": """
...ihh
bpxhh.
b.....
""",
    "wave": """
.bb..
.pb..
..xv.
..ihh
...hh
""",
    "tiny": """
.ihh
xhhg
pb..
""",
    "write": """
..ih
.xhh
bp..
b...
""",
    "hug": """
...ih
..xhh
bpxh.
""",
    "hip": """
ihh.
.hhh
.vx.
pb..
""",
}
# Her map: flat on the ground, from the first line to the smoke, and then held up for everybody.
SHEET = """
.llkkkkkkk
lkkkkkkkkj
kkkkkkkkj.
"""
DRAWN = ("""
.llkkkkkkk
lkk1kkkkkj
kk1kkkkkj.
""", """
.llk11kkkk
lkk1kk1kkj
kk1kkkk1j.
""", """
.llkOOkkRk
lkk1OO1kkj
kk1kkkk1j.
""")
VOLCANO = """
lkkkkkkRRkkk
lkkkkRRRkkkj
lkkkkOOkkkkj
lkkk1OO1kkkj
lkkk1kO1kkkj
lkk1kkkk1kkj
lk1kkkkkk1kj
lkuuuuuuuukj
kjjjjjjjjjjj
"""
ROLL = """
.kkkkkj
kJkkkkj
kkjjjjj
"""
PENCIL = """
.s
s.
1.
"""


def glow(x: float, y: float, size: int) -> list[Spot]:
    """Light around the crystal: loose pixels in a ring that grows."""
    ring = {1: [(0, -2), (-2, 0), (2, 0)], 2: [(0, -3), (-3, 0), (3, 0), (-2, -2), (2, -2), (0, 3)], 3: [(0, -5), (0, -4), (-5, 0), (-4, 0), (5, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3)]}[size]
    return [(x + dx, y + dy, AMBER[3 if abs(dx) + abs(dy) < 5 else 2]) for dx, dy in ring]


def swirl(points: list[At]) -> np.ndarray:
    """A thread of gold-orange light."""
    img = E.stroke_of([(x, y + 1) for x, y in points], AMBER[2])
    pixel.over(img, E.stroke_of(points, AMBER[3]))
    return img


def dust(x: float, y: float = 30) -> list[Spot]:
    """What a very large foot does to the ground."""
    return [(x, y, R["sand"][3]), (x - 1, y - 1, R["sand"][4]), (x + 1, y - 2, R["sand"][3])]


def finish(layers: list[np.ndarray], over: list[Spot] | None = None, behind: np.ndarray | None = None, before: np.ndarray | None = None) -> np.ndarray:
    out = behind.copy() if behind is not None else pixel.new(24, 32)
    pixel.over(out, E.stack(layers))
    if before is not None:
        pixel.over(out, before)
    pixel.over(out, E.dots(over or []))
    return out


def front(face: str = "open", up: float = 0, low: float = 0, legs: str = FRONT[0], arms: tuple[str, str] = ("up", "up"), arms_at: tuple[At, At] = ((-3, 9), (15, 9)), hair: int = 0, gem: At = (0, 0),
          items: list[np.ndarray] | None = None, over: list[Spot] | None = None, behind: np.ndarray | None = None, before: np.ndarray | None = None) -> np.ndarray:
    """Kate from the front. `up` lifts all of her, `low` bends her knees."""
    y = low - up
    gems = E.part(CRYSTAL, 13 + gem[0], 19 + y + gem[1], line=True)
    layers = [E.part(PACK_FRONT, 0, 11 + y), E.foot(legs, 0, round(up)), gems]
    for i, name in enumerate(arms):
        if name:
            rows = WIDE_SLEEVE if name == "hang" else ARMS[name]
            layers.append(E.part(flip_wide(rows) if i else rows, arms_at[i][0], arms_at[i][1] + y, line=True))
    layers += [E.part(BODY["down"], 0, 15 + y), E.part(LOCKS[hair], 0, 15 + y, line=True), E.part(FACES[face], 0, 7 + y, line=True), *(items or [])]
    return finish(layers, over, behind, before)


def flip_wide(rows: str) -> str:
    """Mirrored, with every row as long as the longest."""
    lines = rows.strip("\n").split("\n")
    width = max(map(len, lines))
    return flip("\n".join(row.ljust(width, ".") for row in lines))


def side(face: str = "open", up: float = 0, head: At = (0, 0), body: At = (0, 0), legs: str = STAND, legs_x: float = 0, near: str = "hang", near_at: At = (7, 16), far: str = "", far_at: At = (0, 0), hair: int = 0,
         pack: At = (0, 0), gem: At = (0, 0), rows: str = "", items: list[np.ndarray] | None = None, under: list[np.ndarray] | None = None, over: list[Spot] | None = None, behind: np.ndarray | None = None,
         before: np.ndarray | None = None) -> np.ndarray:
    """Kate facing left. Arms are placed in the map frame and move with the body."""
    hx, hy = head[0], head[1] - up
    bx, by = body[0], body[1] - up
    px, py = 10 + bx + pack[0], 11 + by + pack[1]
    layers = [*(under or [])]
    if far:
        layers.append(E.part(ARMS[far], far_at[0] + bx, far_at[1] + by, line=True))
    layers += [E.foot(legs, legs_x, round(up)), E.part(BODY["left"], bx, 15 + by), E.part(rows or PROFILES[face], hx, 7 + hy, line=True), E.part(PACK_SIDE, px, py, line=True),
               E.part(CRYSTAL, px + 2 + gem[0], py + 8 + gem[1], line=True), E.part(SIDE_LOCKS[hair], 8 + hx, 14 + hy, line=True), *(items or [])]
    if near:
        layers.append(E.part(ARMS[near], near_at[0] + bx, near_at[1] + by, line=True))
    return finish(layers, over, behind, before)


def arms_up_cheer() -> list[np.ndarray]:
    """Down, and then as high as nine years go. Twice."""
    star = [(2, 6, AMBER[3]), (21, 4, AMBER[3]), (12, 2, AMBER[4])]
    return [
        front(low=1, legs=FRONT_CROUCH, arms=("hang", "hang"), arms_at=((1, 15), (12, 15)), hair=0),
        front("laugh", up=4, legs=FRONT[1], hair=1, arms_at=((-3, 7), (15, 7)), gem=(1, -2)),
        front("laugh", up=6, legs=FRONT[2], hair=1, arms_at=((-3, 7), (15, 7)), gem=(1, 0), over=star),
        front("laugh", low=1, legs=FRONT_CROUCH, arms_at=((-3, 9), (15, 9)), gem=(0, 1)),
        front("laugh", up=3, legs=FRONT[3], hair=1, arms_at=((-3, 7), (15, 7)), gem=(1, -1), over=star[:2]),
        front("laugh", arms_at=((-3, 8), (15, 8)), over=star),
    ]


def draw_on_map() -> list[np.ndarray]:
    """Every map can use one more volcano."""
    down = dict(head=(0, 3), body=(0, 3), legs=KNEEL, gem=(0, -2))

    def drawing(sheet: str, hand: At, face: str = "calm") -> np.ndarray:
        x, y = hand
        return side(face, near="write", near_at=(x, y), under=[E.part(sheet, -4, 20)], items=[E.part(PENCIL, x - 1, y + 5, line=True)], **down)

    return [
        side(near="out", near_at=(3, 15), items=[E.part(ROLL, -2, 14, line=True)], pack=(0, 1)),
        side("calm", near="write", near_at=(4, 15), under=[E.part(SHEET, -4, 20)], **down),
        drawing(DRAWN[0], (2, 14)),
        drawing(DRAWN[1], (4, 14)),
        drawing(DRAWN[2], (3, 14), "laugh"),
        front("laugh", arms=("hang", "hang"), arms_at=((0, 15), (13, 15)), items=[E.part(VOLCANO, 2, 15, line=True), E.part("bb\npb", 0, 18, line=True), E.part("bb\nbp", 14, 18, line=True)], hair=1),
    ]


def raise_amber() -> list[np.ndarray]:
    """The crystal goes up, and the light comes round to see who called."""
    def held(x: float, y: float) -> np.ndarray:
        return E.part(".!.\n!Zz\n!Zz\n.zy", x, y, line=True)

    def ring(y: float) -> tuple[np.ndarray, np.ndarray]:
        return swirl([(1, y), (4, y - 3), (12, y - 4), (20, y - 3), (22, y)]), swirl([(1, y), (5, y + 3), (13, y + 4), (19, y + 3), (22, y)])

    low, middle, high = ring(27), ring(24), ring(21)
    lift = dict(arms=("up", "hang"), arms_at=((-2, 8), (12, 15)))
    return [
        front(arms=("hang", "hang"), arms_at=((1, 15), (12, 15))),
        front("shut", arms=("hang", "hang"), arms_at=((3, 15), (10, 15)), items=[held(6, 14), E.part("bb.bb\npbbbp", 5, 17, line=True)], over=glow(11, 23, 1)),
        front(items=[held(-3, 5)], over=glow(2, 13, 1), **lift),
        front(items=[held(-3, 4)], hair=1, over=glow(2, 13, 2), behind=low[0], before=low[1], **lift),
        front("laugh", items=[held(-3, 4)], hair=1, over=glow(2, 13, 3), behind=high[0], before=high[1], gem=(0, -1), **lift),
        front("laugh", items=[held(-3, 4)], over=glow(2, 13, 2), behind=middle[0], before=middle[1], **lift),
    ]


def talk_to_statue() -> list[np.ndarray]:
    """Hello! What is your name? She waits for the answer, and it seems to be a good one."""
    return [
        side("talk", far="wave", far_at=(-1, 8), near="hip", near_at=(6, 16)),
        side("talk", far="wave", far_at=(-2, 7), near="hip", near_at=(6, 16), head=(0, -1), hair=1),
        side("calm", head=(-2, 1), body=(-1, 0), near="hip", near_at=(6, 16)),
        side("soft", head=(-2, 2), body=(-1, 0), near="hip", near_at=(6, 16)),
        side("laugh", up=1, near="hip", near_at=(6, 16), far="out", far_at=(0, 15), hair=1, gem=(1, -1)),
        side("open", near="out", near_at=(1, 15), hair=0),
    ]


def sit_quietly() -> list[np.ndarray]:
    """She sits down beside somebody and says nothing. It helps."""
    return [
        side("calm", head=(0, 0)),
        side("soft", head=(0, 1), body=(0, 0)),
        side("soft", head=(0, 3), body=(0, 2), legs=CROUCH, near_at=(7, 15)),
        side("soft", head=(1, 4), body=(1, 4), legs=SIT, near="write", near_at=(5, 15), pack=(0, -1), gem=(0, -2)),
        side("low", head=(1, 4), body=(2, 4), legs=KNEES_UP, near="hug", near_at=(3, 14), pack=(0, -1), gem=(0, -2)),
        side("soft", head=(1, 5), body=(2, 4), legs=KNEES_UP, near="hug", near_at=(3, 14), pack=(0, -1), gem=(0, -2)),
    ]


def t_rex_impression() -> list[np.ndarray]:
    """Very big feet. Very small arms."""
    small = dict(near="tiny", near_at=(4, 15), far="tiny", far_at=(2, 15))
    stride = LEGS["side"][1]
    noise = E.stroke_of([(0, 10), (2, 12)], R["white"][3])
    for a, b in (((0, 17), (2, 17)), ((0, 24), (2, 22))):
        pixel.over(noise, E.stroke_of([a, b], R["white"][3]))
    return [
        side("open", **small),
        side("talk", up=1, head=(2, -1), body=(1, 0), hair=1, gem=(1, -1), items=[E.part(FOOT, -1, 15, line=True)], **small),
        side("talk", head=(-1, 3), body=(0, 2), legs=stride, hair=1, pack=(0, -1), over=dust(3) + dust(1, 28) + dust(6, 31) + dust(19, 31), gem=(1, -2), **small),
        side("talk", up=1, head=(2, -1), body=(1, 0), hair=1, gem=(1, -1), under=[E.part(FAR_FOOT, -1, 15, line=True)], **small),
        side("laugh", head=(3, 1), body=(1, 2), legs=stride, pack=(0, -1), over=dust(3) + dust(1, 28) + dust(6, 31) + dust(19, 31), gem=(0, -2), **small),
        side(head=(0, -2), body=(0, 1), legs=stride, rows=ROAR, hair=1, before=noise, near="tiny", near_at=(5, 16), far="tiny", far_at=(3, 16)),
    ]


def main() -> None:
    save("kate", [("arms_up_cheer", arms_up_cheer()), ("draw_on_map", draw_on_map()), ("raise_amber", raise_amber()), ("talk_to_statue", talk_to_statue()), ("sit_quietly", sit_quietly()),
                  ("t_rex_impression", t_rex_impression())])


if __name__ == "__main__":
    main()
