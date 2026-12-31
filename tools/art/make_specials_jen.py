"""Jen's special animations on the map, facing left. The last frame of each stays on the screen.

`write_note` is for the moment when something heavy falls beside her: a gust takes her scarf, and she finishes
the sentence. `hand_squeeze` reaches to the left: whoever it is for stands on the next tile there.
Coordinates are those of the 16x24 map frame, which lies at (4, 8) of the 24x32 frame.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_jen import BODY, BOOK, CRYSTAL, HAIR, HEAD, INK, LEGS, SLEEVE, STAFF, TRAIL, orrery, scarf
from posing import Spot, Stage, look, save

RAMP = palette.RAMPS
LIGHT, PAPER = RAMP["crystal"], RAMP["cream"]
J = Stage(24, 32, INK, (4, 8))
STAND = LEGS["side"][0]
Point = tuple[float, float]

OPEN = HEAD["left"]
SMILE = OPEN.replace("...bbbbbded.....", "...bbMbbded.....")
READS = look(OPEN, "soft")
GLAD = look(OPEN, "shut")

# The spellbook: ajar, open to us with two written pages, and lying open on her hand.
AJAR = """
..BB..
.BCBqq
.BBBqu
.BCBqq
..BBqp
...ppp
"""
SPREAD = """
.BBB.BBB.
qBBBCBBBq
qCCBCBCCq
qBBBCBBBq
qBCCCCBBq
qqqqpqqqq
"""
LYING = """
.BBB.BBB.
qBCBCBCBq
qBBBCBBBq
qqqqpqqqq
"""
# The head of the staff once its rings have opened.
WIDE_RING = """
...uuuuu...
..u.....t..
.u.......t.
u.........t
u.........t
u.........t
u.........t
u.........s
.t.......s.
..t.....s..
...ttsss...
"""
# Her arms: the sleeve is wide and ivory, its edge gold. Each lies where `ARM_AT` says.
ARMS = {
    "palm": """
....hhg
..Thhg.
bbTig..
.bb....
""",
    "hold": """
..hhg
Thhg.
""",
    "lift": """
..hhg
Thhig
.Tgg.
""",
    "high": """
...bb
..Tb.
hhhT.
ihhg.
.gg..
""",
    "write": """
......hhg
..Thhhihg
bbThhiigg
.b..ggg..
""",
    "out": """
.....hhg
..Thhhig
bbThiig.
bb.gg...
""",
}
ARM_AT = {"palm": (-1, 16), "hold": (1, 16), "lift": (3, 14), "high": (9, 12), "write": (2, 13), "out": (-3, 14)}
QUILL = """
l...
lk..
lkk.
.lk.
...T
"""
# The loose end of the scarf in a gust: long, level and high.
GUST = [scarf([(6, 4, 0), (3, 7, 0), (1, 8, 0), (0, 6, 0), (0, 3, 1)]), scarf([(5, 3, 0), (3, 5, 0), (1, 9, 0), (0, 9, 0), (0, 4, 1)])]


def arm(kind: str, x: float = 0, y: float = 0) -> list[np.ndarray]:
    return [J.part(ARMS[kind], ARM_AT[kind][0] + x, ARM_AT[kind][1] + y, line=True)]


def rings(turn: float) -> np.ndarray:
    """The open orrery, 13x13: the outer ring stands, the inner one turns round the crystal."""
    img = pixel.new(13, 13)
    pixel.grid(img, 1, 1, WIDE_RING, INK)
    img = pixel.outline(img, palette.LINE_OF)
    for k in range(24):
        a = k * math.pi / 12
        x, y = steady.cos(a) * 3.3 * steady.cos(turn), steady.sin(a) * 3.3
        pixel.put(img, math.floor(6.5 + x + y * 0.4), math.floor(6.5 + y), INK["s" if k < 12 else "u"])
    gem = pixel.new(13, 13)
    pixel.grid(gem, 5, 5, CRYSTAL[int(turn * 2) % 2], INK)
    pixel.over(img, pixel.outline(gem, palette.LINE_OF))
    return img


def course(cx: float, cy: float, turn: float, long: int, front: bool) -> list[Spot]:
    """Two planets on their wide way round the staff, each with a tail of light. Half of it runs behind her."""
    out = []
    for start in (0, math.pi):
        for k in reversed(range(long)):
            a = turn + start - k * 0.16
            x, y = steady.cos(a) * 9, steady.sin(a) * 2.6
            if (y >= 0) == front:
                out.append((cx + 4 + x, cy + 8 + y + x * 0.2, "#ffffff" if k == 0 else LIGHT[3 if k < 4 else 2]))
    return out


def jen(face: str = OPEN, head: Point = (0, 0), body: Point = (0, 0), lift: float = 0, turn: float | None = None, step: int = 0, trail: str = TRAIL[0], trail_at: Point = (9, 12),
        book: tuple[str, float, float] | None = (BOOK, 0, 13), grip: Point | None = (2, 18), arms: list[np.ndarray] | None = None, far: list[np.ndarray] | None = None,
        under: list[Spot] | None = None, over: list[Spot] | None = None) -> np.ndarray:
    """Built like her map sprite. `lift` raises the staff, `turn` opens its rings. `far` is the arm on the book's side.
    `under` is drawn behind her and has no outline, like `over`."""
    dx, dy = body
    hx, hy = dx + head[0], dy + head[1]
    ring = pixel.new(24, 32)
    if turn is None:
        pixel.over(ring, orrery(step), 12, round(8 - lift))
    else:
        pixel.over(ring, rings(turn), 10, round(6 - lift))
    layers = [J.part(STAFF, 13, 6 - lift, line=True), J.foot(STAND, -1), J.part(trail, trail_at[0] + dx, trail_at[1] + dy), J.part(HAIR["left"], hx, 11 + hy, line=True),
              J.part(BODY["left"], dx, 11 + dy), J.part(face, hx, 1 + hy, line=True), *(far or [])]
    if book:
        layers.append(J.part(book[0], book[1], book[2], line=True))
    if grip:
        layers.append(J.part("bb", *grip))
    layers += arms if arms is not None else [J.part(SLEEVE, 9 + dx, 14 + dy, line=True)]
    out = J.stack(layers)
    pixel.over(out, ring)  # it has its outline already
    pixel.over(out, J.dots(over or []))
    if under:
        back = J.dots(under)
        pixel.over(back, out)
        return back
    return out


def sparks(*spots: tuple[float, float, int]) -> list[Spot]:
    return [(x + 4, y + 8, LIGHT[tone]) for x, y, tone in spots]


def sign(shown: int) -> list[Spot]:
    """Stars above the open pages, and the thin lines between them."""
    points = [(-2, 8), (0, 4), (-3, 1), (-1, -4)][:shown]
    out = []
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        out += sparks(*((ax + (bx - ax) * i / n, ay + (by - ay) * i / n, 2) for i in range(1, n)))
    for k, (x, y) in enumerate(points):
        if k % 2:
            out += sparks((x - 1, y, 3), (x + 1, y, 3), (x, y - 1, 3), (x, y + 1, 3))
        out.append((x + 4, y + 8, "#ffffff"))
    return out


def open_spellbook() -> list[np.ndarray]:
    """She holds it out, lets go, and it opens by itself in the air."""
    palm = arm("palm")
    return [
        jen(),
        jen(book=(BOOK, -2, 12), grip=(-1, 17), far=arm("hold"), step=1),
        jen(book=(AJAR, -4, 10), grip=None, far=palm, step=2, trail=TRAIL[1], over=sparks((-2, 7, 3), (0, 6, 2))),
        jen(READS, book=(SPREAD, -4, 10), grip=None, far=palm, step=3, trail=TRAIL[3], over=sign(1)),
        jen(READS, book=(SPREAD, -4, 9), grip=None, far=palm, step=4, trail=TRAIL[1], over=sign(3)),
        jen(READS, book=(SPREAD, -4, 10), grip=None, far=palm, step=5, over=sign(4)),
    ]


def spin_orrery() -> list[np.ndarray]:
    """The staff goes up, the rings open, and two small planets find their way round it."""
    def raised(lift: float, turn: float, long: int, face: str = OPEN, trail: str = TRAIL[0]) -> np.ndarray:
        spot = (12, 4 - lift)
        return jen(face, lift=lift, turn=turn, arms=arm("high"), trail=trail, under=course(*spot, turn * 2, long, False), over=course(*spot, turn * 2, long, True))

    return [
        jen(),
        jen(lift=2, step=1, arms=arm("high", 0, 1), trail=TRAIL[1]),
        raised(3, 0.5, 4, trail=TRAIL[2]),
        raised(3, 1.2, 9, trail=TRAIL[1]),
        raised(3, 2.0, 12, SMILE, TRAIL[3]),
        raised(3, 2.8, 12, SMILE, TRAIL[1]),
    ]


def hide_smile_behind_book() -> list[np.ndarray]:
    """Something was funny. Nobody is to know."""
    return [
        jen(),
        jen(SMILE, step=1),
        jen(SMILE, book=(BOOK, 0, 11), grip=(1, 16), far=arm("lift", 0, 1), step=2, trail=TRAIL[1]),
        jen(SMILE, book=(BOOK, 1, 10), grip=(2, 15), far=arm("lift"), step=3),
        jen(GLAD, book=(BOOK, 1, 10), grip=(2, 15), far=arm("lift"), step=4, trail=TRAIL[3]),
        jen(SMILE, book=(BOOK, 1, 10), grip=(2, 15), far=arm("lift"), step=5),
    ]


def write_note() -> list[np.ndarray]:
    """The book on one hand and a quill in the other. A gust passes. The full stop comes first."""
    def writing(x: int, y: int, face: str = READS, trail: str = TRAIL[0], at: Point = (9, 12), step: int = 0, over: list[Spot] | None = None) -> np.ndarray:
        """The tip of the quill is at x and y."""
        return jen(face, book=(LYING, -3, 15), grip=(0, 19), arms=[*arm("write", x - 1, y - 14), J.part(QUILL, x - 3, y - 4, line=True)], trail=trail, trail_at=at, step=step, over=over)

    dust = [(x + 4, y + 8, PAPER[tone]) for x, y, tone in ((17, 20, 2), (15, 22, 3), (18, 16, 1), (19, 22, 2))]
    more = [(x + 4, y + 8, PAPER[tone]) for x, y, tone in ((-3, 21, 2), (0, 22, 3), (16, 18, 1), (18, 21, 2))]
    return [
        writing(1, 15),
        writing(0, 16, step=1, trail=TRAIL[1]),
        writing(2, 15, step=2, trail=GUST[0], at=(10, 9), over=dust),
        writing(2, 16, step=3, trail=GUST[1], at=(10, 9), over=more),
        writing(1, 16, step=4, trail=TRAIL[3]),
        writing(2, 12, face=OPEN, step=5),
    ]


def hand_squeeze() -> list[np.ndarray]:
    """The book goes under her arm, and her hand finds the other one. It takes a moment. She has several."""
    def reach(x: int, y: int, face: str, step: int, trail: str, head: Point = (0, 0)) -> np.ndarray:
        return jen(face, head=head, book=(BOOK, 7, 15), grip=None, far=arm("out", x, y), step=step, trail=trail)

    return [
        jen(),
        jen(book=(BOOK, 3, 14), grip=(4, 19), step=1),
        reach(2, 1, OPEN, 2, TRAIL[1]),
        reach(0, 0, OPEN, 3, TRAIL[2]),
        reach(0, 1, GLAD, 4, TRAIL[3], (0, 1)),
        reach(0, 0, SMILE, 5, TRAIL[0]),
    ]


def main() -> None:
    save("jen", [("open_spellbook", open_spellbook()), ("spin_orrery", spin_orrery()), ("hide_smile_behind_book", hide_smile_behind_book()), ("write_note", write_note()), ("hand_squeeze", hand_squeeze())])


if __name__ == "__main__":
    main()
