"""Corin takes Varek's hand: 24x32, facing left, six frames. Nobody pulls him.

The gauntlet comes in from the left edge. When Varek stands on the next tile to the left and holds out his hand, it lies
exactly on his arm. Corin has the relay under his other arm and still wears his compass chain. Coordinates are those of
`make_specials_corin.py`.
"""

from __future__ import annotations

import json

import numpy as np

import palette
import pixel
from make_specials_corin import BRASS, C, OPEN, Point, arm, corin
from make_varek import RED

R = palette.RAMPS
PLATE, GOLD = R["varek_plate"], R["varek_gold"]
SHUT = OPEN.replace("...bbebbabeedd..", "...bbbbbabeedd..").replace("...bXbbbabeeed..", "...XXbbbabeeed..").replace("...bGbbbbadd.d..", "...bbbbbbadd.d..")
LOW = OPEN.replace("...bbebbabeedd..", "...bbbbbabeedd..").replace("...bXbbbabeeed..", "...XXbbbabeeed..")  # looking down: only the gold below the lid
# The relay, small: a brass case, the cyan heart, and a colored pin for each core.
RELAY = """
..344..
.3o34c.
34CCD32
3aCDE21
34CCC21
.3g3y1.
..211..
"""
RELAY_INK = dict(zip("1234", BRASS[:4])) | dict(zip("CDE", R["cyan"][2:])) | {"o": "#4b3f63", "c": R["cyan"][3], "a": R["amber"][2], "g": R["moss"][2], "y": R["brass"][4]}


def relay(x: float, y: float) -> np.ndarray:
    img = pixel.new(24, 32)
    pixel.grid(img, round(x + 4), round(y + 8), RELAY, RELAY_INK)
    return C.layer(img)


# Varek's hand, open, palm up; and closed over a smaller one. b is Corin's skin, the last column of the open hand is his fingertips.
OPEN_HAND = """
...u...
opuu..u
qpttttt
qptttts
oprrrs.
"""
CLOSED_HAND = """
..uuu..
opuutsb
qptttsb
qptuusb
opsttt.
"""
HAND_INK = dict(zip("stu", PLATE[1:4])) | dict(zip("opq", GOLD[1:4])) | {"r": RED[1], "b": R["skin"][2]}
CHAIN = [(10, 20, BRASS[3]), (9, 24, BRASS[4]), (10, 24, BRASS[3]), (9, 25, BRASS[2])]  # his compass, above and below the raised arm
LEVEL = 19  # the row of the frame where his hand begins; it is as high in `hold_out_hand`


def gauntlet(rows: str, x: int) -> np.ndarray:
    img = pixel.new(24, 32)
    pixel.grid(img, x, LEVEL, rows, HAND_INK)
    return C.layer(img)


def pose(face: str, hand: tuple[Point, ...] | None, his: tuple[str, int] | None = None, head: Point = (0, 0), taken: bool = False) -> np.ndarray:
    """`hand` are the joints of his right arm; None lets it hang behind him. `his` is Varek's hand and where it is."""
    own = arm(*hand) if hand else arm((6, 13), (6.4, 16), (5.4, 19), far=True)
    other = [gauntlet(*his)] if his else []
    sleeve, cuff, fingers = arm((9, 13), (13, 16), (11.4, 20.4))
    front = [sleeve, cuff, relay(7.4, 13.6), fingers]
    if hand:
        front = (own + other if taken else other + own) + front
    else:
        front = other + front
    return corin(face, head=head, far=None if hand else own, arms=front + [C.dots(CHAIN)] if hand else front)


def take_vareks_hand() -> list[np.ndarray]:
    return [
        pose(OPEN, None),
        pose(LOW, None, (OPEN_HAND, -2), head=(0, 1)),
        pose(LOW, ((6, 13), (6, 17), (3.6, 17.4)), (OPEN_HAND, 0), head=(0, 1)),
        pose(LOW, ((6, 13), (4, 15), (-0.4, 10)), (OPEN_HAND, 0), head=(0, 1)),
        pose(SHUT, ((6, 13), (4.4, 14.6), (0.6, 12.2)), (OPEN_HAND, 0), head=(0, 1)),
        pose(OPEN, ((6, 13), (4.4, 14.6), (0.6, 13)), (CLOSED_HAND, 0), taken=True),
    ]


def main() -> None:
    pixel.save(pixel.sheet([take_vareks_hand()], 6), "characters/corin/special_take_vareks_hand.png")
    (pixel.ASSETS / "characters/corin/special_take_vareks_hand.json").write_text(json.dumps({"frame": [24, 32], "states": ["take_vareks_hand"]}) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
