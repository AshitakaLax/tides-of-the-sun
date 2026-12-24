"""Caelen's special animations on the map, facing left. The last frame of each stays on the screen.

He is clumsy with everything except the shield: compare `trip_and_recover` with `raise_shield` and `hold_beam`.
The sheet holds the five rows twice: soaked, as he is in b03 to b05, and below them dry.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_caelen import BODY, HEAD, HEM, INK, INKS, LEGS, SHIELD
from posing import Spot, Stage, lean, look, save

RAMP = palette.RAMPS
WOOD = dict(zip("1234", RAMP["wood"][1:]))
C = Stage(24, 32, INK | WOOD | {"K": "#8e3a3f", "P": "#ee8d7c"}, (4, 8))  # K an open mouth, P a blush
OWN = {name: ink | WOOD | {"K": "#8e3a3f", "P": "#ee8d7c"} for name, ink in INKS.items()}
STAND, WIDE = LEGS["side"][0], LEGS["side"][1]
DROP = RAMP["shallow"][3]

# Bent far over: the crown of his head, a shut eye, and the chin near his chest.
BOWED = """
......e..ff.....
....eeffeffee...
...eeffffeeeee..
..eefffeeeeeeed.
..eeffeeeeeeeed.
...beebeeeeeed..
..bbbeabeeeedd..
..bXXbbaeeed....
...bbbbWWd......
....bbWWa.......
"""
# His back is level, and the cloak hangs over it to the ground.
BENT = """
.......ghiihh...
.....gghiiihhhg.
....jpghhhihhhgg
....kpqghhhhhhgg
.....jkkghhhhhgg
......kkghhhhggg
.......kghhhhggg
.......qgghhgggg
"""
# A face for trouble, mouth open.
STARTLED = HEAD["left"].replace("....bbbWWad.....", "....KbbWWad.....").replace(".....Mbbb.......", ".....bbbb.......")
GRIT = """
......ff.e......
.....effeffe....
...eefffeeeee...
....efffeeeeed..
...eefeeeeeeed..
....ebebeeeeed..
....XXbbabeed...
....bbbWWbeed...
....WMbWWad.....
.....bbbb.......
"""
BLUSH = """
......ff.e......
.....effeffe....
...eefffeeeee...
....efffeeeeed..
...eefeeeeeeed..
....ebebeeeeed..
....bXXbabeed...
....bbPPWWeed...
....bbbPWWd.....
.....Mbbb.......
"""
ARM = {
    "chest": """
..pq.
bbqqp
.b.pp
""",
    "back": """
pq...
.pqq.
...bb
""",
    "up": """
.bb
.bb
pq.
pqq
.pq
""",
    "flail": """
bb....
.bpq..
..pqqp
""",
    "nape": """
.bb.
..bq
.pqq
pqq.
""",
}
SITTING = """
......hhkg......
.....ihhhhg.....
.....jpqhhhg....
.....kpqqhhg....
.....jkkqphhg...
..vwwwwkkhhhgg..
.qqvwwwvvghhhgg.
rqqpvvvvgggggggg
"""


def caelen(head: tuple[float, float] = (0, 0), body: tuple[float, float] = (0, 0), face: str = HEAD["left"], eyes: str = "open", cloth: str = BODY["left"], legs: str = STAND,
           hem: int = 0, shield: tuple[float, float] | None = (3, 11), arm: str = "", arm_at: tuple[float, float] = (0, 0), lean_by: float = 0, behind: list[np.ndarray] | None = None,
           before: list[np.ndarray] | None = None, over: list[Spot] | None = None) -> np.ndarray:
    dx, dy = body
    layers = list(behind or [])
    upper = [C.part(HEM["left"][hem], dx, 20 + dy)] if hem >= 0 else []
    upper += [C.foot(legs)] if not lean_by else []
    upper += [C.part(cloth, dx, 11 + dy), C.part(look(face, eyes), head[0], 1 + head[1], line=True)]
    if arm:
        upper.append(C.part(ARM[arm], *arm_at, line=True))
    if shield:
        upper.append(C.part(SHIELD, shield[0], shield[1] + 1, line=True))
    if lean_by:
        upper = [C.foot(legs)] + [C.layer(lean(layer, lean_by, 30)) if layer is not upper[0] else lean(layer, lean_by, 30) for layer in upper]
    return C.stack(layers + upper + list(before or []), over)


def drops(*spots: tuple[float, float]) -> list[Spot]:
    return [(x, y, DROP) for x, y in spots]


def bow(wet: bool = True) -> list[np.ndarray]:
    """Deep, correct and a little too long. Water runs out of his hair when he is soaked."""
    low = dict(face=BOWED, cloth=BENT, arm="chest", legs="....rqq.rqqp....", hem=-1)
    run = drops if wet else lambda *spots: []
    return [
        caelen(over=run((17, 29))),
        caelen(eyes="shut", arm="chest", arm_at=(4, 12), shield=(12, 11)),
        caelen(head=(-2, 2), body=(0, 1), eyes="shut", arm="chest", arm_at=(3, 14), shield=(13, 12)),
        caelen(head=(-4, 7), body=(-1, 3), **low, arm_at=(3, 18), shield=(12, 11)),
        caelen(head=(-5, 9), body=(-1, 3), **low, arm_at=(3, 18), shield=(12, 11), over=run((1, 28), (4, 29))),
        caelen(head=(-5, 9), body=(-1, 3), **low, arm_at=(3, 18), shield=(12, 11), over=run((2, 30))),
    ]


def pond(wide: float, back: bool, ripple: int = 0) -> np.ndarray:
    """A small tide pool: the whole of it to lie behind him, or only the near water that covers his legs."""
    sea = RAMP["shallow"]
    img = pixel.new(24, 32)
    yy, xx = np.mgrid[0:32, 0:24]
    water = ((xx + 0.5 - 12) / wide) ** 2 + ((yy + 0.5 - 28) / 3.6) ** 2 <= 1
    near = water if back else water & (yy >= 29)
    pixel.paint(img, near, sea[2])
    pixel.paint(img, near & ((xx + ripple) % 8 < 3) & (yy % 2 == 0), sea[3])
    pixel.paint(img, water & near & ~pixel.shift(water, 0, 1), sea[4])
    pixel.paint(img, water & near & ~pixel.shift(water, 0, -1), sea[1])
    if not back:  # a bright line where the water touches him
        pixel.paint(img, near & (yy == 29) & ((xx + ripple) % 5 < 3), sea[4])
    return img


def splash(img: np.ndarray, tall: float) -> np.ndarray:
    """A crown of water around him."""
    sea = RAMP["shallow"]
    out = img.copy()
    for k, (x, up) in enumerate(((2, 9), (4, 14), (8, 9), (13, 11), (17, 16), (20, 12), (21, 7))):
        top = 28 - up * tall
        for y in range(int(top), 29):
            for dx in range(1 if y < top + 3 else 2):
                pixel.put(out, x + dx, y, sea[4] if dx == 0 and y < top + 4 else sea[3] if (y + k) % 3 else sea[2])
        pixel.put(out, x + k % 2, int(top) - 2, sea[4])
    pixel.over(out, pond(11, False))
    return out


def trip_and_recover(wet: bool = True) -> list[np.ndarray]:
    """One step back, to do it properly. There is a tide pool behind him, or a fountain."""
    step = """
....wwv.........
...wwvvv........
..qqp.vvw.......
.rqq...qqp......
.......rqqp.....
"""
    kick = """
qq..............
rqqww...........
.qqpwwvv........
...pqqvvw.......
......pqqp......
"""
    legs_up = """
.qq..qp.........
rqq.qqp.........
.qwvwwv.........
..vwwwv.........
"""
    sit = dict(cloth=SITTING, legs=".", hem=-1)
    back = [pond(11, True)]
    first = caelen(head=(1, 0), body=(1, 0), face=STARTLED, legs=step, arm="flail", arm_at=(-1, 11), shield=(12, 9), hem=1)
    fall = caelen(head=(0, 1), body=(0, 1), face=STARTLED, legs=kick, arm="flail", arm_at=(-1, 10), shield=(9, 9), hem=2, lean_by=0.24, over=drops((1, 9), (3, 6)) if wet else [])
    C.ink = OWN["pier"]  # from here on he is wet in any case
    sunk = C.stack(back + [C.part(legs_up, 0, 13), C.part(look(STARTLED, "shut"), 3, 8, line=True)])
    return [
        first,
        fall,
        splash(sunk, 1.0),
        splash(caelen(head=(1, 6), body=(1, 4), eyes="shut", face=HEAD["left"], shield=None, **sit, behind=back), 0.5),
        caelen(head=(1, 4), body=(1, 3), shield=None, **sit, behind=back, before=[pond(11, False)], over=drops((4, 12), (19, 10), (21, 19), (2, 20))),
        caelen(head=(1, 4), body=(1, 3), face=BLUSH, shield=None, arm="nape", arm_at=(12, 8), **sit, behind=back, before=[pond(11, False, 3)], over=drops((4, 21), (20, 24))),
    ]


def flash(x: float, y: float, size: int, turn: float = 0) -> list[Spot]:
    """Amber light at the gem of the shield, all around it but not over his face."""
    amber = RAMP["amber"]
    out = []
    for k in range(8):
        a = math.radians(k * 45 + turn)
        for r in range(6, 6 + size):
            px, py = x + steady.cos(a) * r * 0.8, y + steady.sin(a) * r * 1.15
            if not (px > 7 and py < 20):
                out.append((px, py, amber[4] if r == 6 else amber[3] if r == 7 else amber[2]))
    return out


def raise_shield() -> list[np.ndarray]:
    """No stumbling here. The shield comes up, and the light in it wakes."""
    set_ = dict(legs=WIDE, body=(1, 1), hem=1)
    return [
        caelen(),
        caelen(head=(1, 2), body=(1, 2), legs=WIDE, shield=(5, 12), hem=1, eyes="soft"),
        caelen(head=(0, 1), **set_, shield=(-1, 9), arm="chest", arm_at=(3, 13)),
        caelen(head=(0, 1), **set_, shield=(-3, 5), arm="up", arm_at=(2, 11), over=flash(4, 18, 1)),
        caelen(head=(0, 1), **set_ | dict(hem=2), shield=(-3, 5), arm="up", arm_at=(2, 11), over=flash(4, 18, 3, 22)),
        caelen(head=(0, 1), **set_, shield=(-3, 5), arm="up", arm_at=(2, 11), over=flash(4, 18, 1)),
    ]


FLAT_SHIELD = """
.......tuuuuut..
...ttunnyzynnntt
tuunnmmyyymmnnts
..ssttttttttttss
"""


def hold_beam() -> list[np.ndarray]:
    """The whole pier leans on his shield. His knees say no, and he does not listen to them."""
    out = []
    for i, (sink, crumbs) in enumerate(((0, ()), (1, ((3, 6), (19, 4))), (2, ((4, 12), (18, 10), (12, 2))), (1, ((2, 20), (20, 17), (13, 7))), (2, ((3, 27), (19, 25))), (1, ()))):
        flat = C.part(FLAT_SHIELD, -1, sink - 1, line=True)
        hands = [C.part("bb\nbb\npq\npq\nqq", 2, 3 + sink, line=True), C.part("bb\nbb\nqp\nqp\nqq", 11, 3 + sink, line=True)]
        layers = [C.part(HEM["left"][i % 3], 0, 20 + sink), C.foot("""
....vwv..wwvv...
...vww....wwvv..
..rqqp...rqqp...
"""), C.part(BODY["left"], 0, 11 + sink), C.part(GRIT, 0, 3 + sink, line=True), *hands, flat]
        spots = [(x, y, RAMP["rock"][2 + k % 2]) for k, (x, y) in enumerate(crumbs)]
        if i % 2:
            spots += drops((20, 12 + sink))
        out.append(C.stack(layers, spots))
    return out


LOG = """
.333.
12231
.111.
"""
CHARM = """
.4.
334
.21
"""


def carve_wood() -> list[np.ndarray]:
    """He cannot sleep, so he carves. The knife goes away from him, thumb behind the blade."""
    out = []
    steel = RAMP["steel"]
    curls = (((1, 27), (3, 29)), ((0, 24), (2, 28), (5, 29)), ((1, 26), (3, 29), (5, 29)), ((0, 25), (2, 29), (4, 29), (6, 28)))
    for i, x in enumerate((4, 1, 4, 1)):
        layers = [C.part(SITTING, 1, 15), C.part(look(HEAD["left"], "soft"), 0, 6, line=True), C.part(LOG, 1, 17, line=True), C.part("bbpq\nbb.p", x + 3, 16, line=True), C.part("bb", 5, 19, line=True)]
        blade = [(x + 6 - k, 23 + (k > 2), steel[4 if k == 1 else 3]) for k in range(1, 5)]
        out.append(C.stack(layers, blade + [(cx, cy, RAMP["wood"][3 + (k + i) % 2]) for k, (cx, cy) in enumerate(curls[i])]))
    pile = [(cx, cy, RAMP["wood"][3 + k % 2]) for k, (cx, cy) in enumerate(((1, 29), (3, 30), (4, 29), (6, 30), (0, 30)))]
    for i, y in enumerate((10, 9)):  # he holds it up to look at it
        layers = [C.part(SITTING, 1, 15), C.part(look(HEAD["left"], "open" if i == 0 else "soft"), 1, 6, line=True), C.part("bb..\nbbq.\n.pqq\n..pq", 1, y + 3, line=True), C.part(CHARM, 0, y, line=True)]
        out.append(C.stack(layers, pile + ([(3, y + 5, RAMP["amber"][4])] if i else [])))
    return out


def main() -> None:
    rows = []
    for look, wet in (("pier", True), ("default", False)):
        for name, animation in (("bow", lambda: bow(wet)), ("trip_and_recover", lambda: trip_and_recover(wet)), ("raise_shield", raise_shield), ("hold_beam", hold_beam), ("carve_wood", carve_wood)):
            C.ink = OWN[look]
            rows.append((name, animation()))
    save("caelen", rows, ["caelen_pier", "caelen_default"])


if __name__ == "__main__":
    main()
