"""Ellie's special animations on the map, facing left. The last frame of each stays on the screen."""

from __future__ import annotations


import numpy as np

import steady
from make_ellie import BODY, HEAD, INK, LEGS, SLEEVE, STAFF, TAIL
from posing import Spot, Stage, look, save

E = Stage(24, 32, INK, (4, 8))
STAND = LEGS["side"][0]
CROUCH = """
.....qqqpp......
....rqqp.pp.....
"""
# Down on one knee: tunic and hem spread on the ground, one boot behind her.
KNEEL = """
.....kklkkj.....
....klkktkkj....
....jkklkkjj....
....gqqqqqpg....
...gghiqrqppg...
..gghhiqqqpgg...
..jkllkkpppjqq..
.rqqppjkllkrqqp.
"""
REACH = ("""
.kkkk
bkkkj
bb...
""", """
.....kk
..kkkkk
bbkkkj.
.bb....
""")
ARM_UP = """
bb...
bbk..
.kkk.
..kkj
...kj
"""
ARM_CALL = """
...bb
..kbb
.kkk.
kkkj.
kkj..
"""
GREENS = ("#fdffd8", "#e6f58a", "#b6e65c", "#8fce4a")  # her own yellow-green light, as in battle


def ellie(head: tuple[float, float] = (0, 0), body: tuple[float, float] = (0, 0), cloth: str = BODY["left"], legs: str = STAND, staff: tuple[float, float] = (1, 1),
          grip: tuple[float, float] | None = (2, 15), arm: str = SLEEVE, arm_at: tuple[float, float] = (8, 15), eyes: str = "open", hair: tuple[float, float] = (0, 0),
          over: list[Spot] | None = None) -> np.ndarray:
    face = look(HEAD["left"], eyes)
    layers = [E.part(STAFF, *staff), E.foot(legs), E.part(cloth, body[0], 13 + body[1]), E.part(TAIL["left"], head[0] + hair[0], 12 + head[1] + hair[1], line=True)]
    layers += [E.part(face, head[0], 4 + head[1], line=True), E.part(arm, *arm_at, line=True)]
    if grip:
        layers.append(E.part("bb\nab", *grip))
    return E.stack(layers, over)


def mote(x: float, y: float, large: bool = False) -> list[Spot]:
    if not large:
        return [(x, y, GREENS[1])]
    return [(x + dx, y + dy, GREENS[2]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [(x, y, GREENS[0])]


def kneel_to_animal() -> list[np.ndarray]:
    """She goes down on one knee beside her staff and holds out a hand. She waits for the animal to come."""
    down = dict(cloth=KNEEL, legs=".", body=(0, 2))
    return [
        ellie(),
        ellie(head=(-1, 2), body=(0, 1), legs=CROUCH, arm_at=(7, 17), grip=(2, 16)),
        ellie(head=(-1, 3), **down, arm_at=(7, 18), grip=(2, 17)),
        ellie(head=(-1, 3), **down, arm=REACH[0], arm_at=(2, 18), grip=None),
        ellie(head=(-2, 4), **down, arm=REACH[1], arm_at=(-3, 18), grip=None, eyes="soft"),
        ellie(head=(-2, 4), **down, arm=REACH[1], arm_at=(-3, 19), grip=None, eyes="shut"),
    ]


def shine(x: int, y: int, size: int) -> list[Spot]:
    """Short rays around the raised lantern, clear of the staff below it and of her hair."""
    out = []
    for dx, dy in ((-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (-1, 1)):
        for r in range(3 if dx and dy else 4, 4 + size - (1 if dx and dy else 0)):
            out.append((x + dx * r, y + dy * r, "#e0ffec" if r < 5 else "#7cf2b4"))
    return out


def raise_staff() -> list[np.ndarray]:
    """The staff goes up in both hands, and the lantern answers."""
    up = dict(head=(0, -1), body=(0, -1), arm=ARM_UP, arm_at=(1, 9), grip=None, staff=(0, -4), legs=LEGS["side"][2])
    return [
        ellie(),
        ellie(head=(-1, 1), body=(0, 1), staff=(0, 3), grip=(1, 17), arm_at=(6, 16), legs=CROUCH, eyes="shut"),
        ellie(**up | dict(arm_at=(2, 11), staff=(1, -1))),
        ellie(**up, over=shine(6, 6, 1)),
        ellie(**up | dict(hair=(0, -1)), over=shine(6, 6, 3) + mote(15, 5, True) + mote(20, 10) + mote(17, 1)),
        ellie(**up, over=shine(6, 6, 1) + mote(14, 4) + mote(19, 8)),
    ]


BUTTERFLY = ("CC.CC\ncCxCc\n.cxc.", ".C.C.\n.CxC.\n..x..")


def ribbon(phase: float, low: float, high: float) -> list[Spot]:
    """Her ribbon of light, climbing around her from `low` to `high`. It is hidden where it passes behind her,
    and it never crosses her face."""
    out = []
    n = 60
    for i in range(n):
        t = i / (n - 1)
        a = t * 7.5 + phase
        x, y = 12 + steady.sin(a) * (10.5 - 2 * t), low - t * (low - high)
        if steady.cos(a) > -0.15 and not (7 < x < 18 and 13 < y < 22):
            out.append((x, y, GREENS[0] if steady.sin(a) < 0.2 else GREENS[1]))
            if 0.12 < t < 0.9:
                out.append((x, y + 1, GREENS[3]))
    return sorted(out, key=lambda spot: spot[2] != GREENS[3])


def butterfly(x: int, y: int, look: int) -> list[Spot]:
    colors = {"C": "#ffc764", "c": "#f08c2a", "x": "#5a2430"}
    return [(x + dx, y + dy, colors[c]) for dy, row in enumerate(BUTTERFLY[look].split("\n")) for dx, c in enumerate(row) if c != "."]


def call_wildlife() -> list[np.ndarray]:
    """She asks. Light climbs around her, her hand goes up, and something small is already on its way."""
    call = dict(arm=ARM_CALL, arm_at=(11, 9), grip=(2, 14))
    return [
        ellie(head=(0, 1), eyes="shut", over=ribbon(3.6, 30, 24)),
        ellie(head=(0, 1), eyes="shut", arm_at=(9, 14), over=ribbon(4.6, 30, 17)),
        ellie(**call | dict(arm_at=(11, 11)), hair=(0, -1), over=ribbon(5.6, 30, 9) + mote(21, 12)),
        ellie(head=(0, -1), body=(0, -1), legs=LEGS["side"][2], **call, hair=(0, -1), over=ribbon(6.6, 30, 3) + mote(18, 5, True) + mote(3, 5)),
        ellie(head=(0, -1), body=(0, -1), legs=LEGS["side"][2], **call, over=ribbon(7.6, 22, 4) + mote(12, 3) + butterfly(18, 1, 0)),
        ellie(**call | dict(arm_at=(11, 10)), over=mote(2, 6) + mote(11, 5) + mote(21, 25) + butterfly(18, 12, 0)),
    ]


def main() -> None:
    save("ellie", [("kneel_to_animal", kneel_to_animal()), ("raise_staff", raise_staff()), ("call_wildlife", call_wildlife())])


if __name__ == "__main__":
    main()
