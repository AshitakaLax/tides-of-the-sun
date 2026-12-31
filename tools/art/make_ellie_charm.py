"""Ellie from b14 on: as always, with the wooden charm that Caelen carved on a cord at her neck. The map sheet, and the
gesture `clutch_charm`: her hand closes around it. She faces left, as in her other special animations.
"""

from __future__ import annotations

import json

import numpy as np

import make_ellie as ellie
import palette
import pixel
import walker
from make_specials_ellie import CROUCH, E, STAND
from make_ellie import BODY, HEAD, INK, LEGS, SLEEVE, STAFF, TAIL
from posing import look

WOOD, CORD = palette.RAMPS["wood"], palette.RAMPS["leather"][1]
CLOTH = [pixel.rgb(shade) for shade in palette.RAMPS["cream"][1:]]
# Cord and charm on her shawl, in the frame that stands still. From behind one sees neither.
SPOTS = {"down": [(5, 13, CORD), (7, 13, CORD), (6, 14, WOOD[3]), (6, 15, WOOD[1])],
         "left": [(7, 13, CORD), (6, 14, WOOD[3]), (6, 15, WOOD[1])],
         "right": [(8, 13, CORD), (9, 14, WOOD[3]), (9, 15, WOOD[1])]}
# Her near arm: the sleeve, and the hand on its way to her neck. The charm is a little larger here than on the map sheet.
ARM = """
.bb..
abbkk
aabkk
..kkj
"""
ARM_LOW = """
..kkk
.bkkj
bbkj.
"""
HANGING = [(10, 21, CORD), (11, 21, CORD), (9, 22, WOOD[3]), (10, 22, WOOD[2]), (9, 23, WOOD[2]), (10, 23, WOOD[1])]
IN_HER_HAND = [(10, 22, CORD), (9, 26, WOOD[3]), (10, 26, WOOD[1])]  # the cord above her fist, the tip of the charm below it


def with_charm(frame: np.ndarray, facing: str, bob: int) -> np.ndarray:
    for x, y, color in SPOTS.get(facing, []):
        if tuple(int(v) for v in frame[y + bob, x, :3]) in CLOTH:  # an arm may swing across it
            pixel.put(frame, x, y + bob, color)
    return frame


def clutching(head: float, arm: str, at: tuple[float, float], eyes: str, held: bool = False) -> np.ndarray:
    layers = [E.part(STAFF, 1, 1), E.foot(STAND), E.part(BODY["left"], 0, 13), E.part(TAIL["left"], 0, 12 + head, line=True), E.part(look(HEAD["left"], eyes), 0, 4 + head, line=True)]
    if not held:
        layers.append(E.dots(HANGING))
    layers += [E.part(arm, *at, line=True), E.part("bb\nab", 2, 15)]
    if held:
        layers.append(E.dots(IN_HER_HAND))
    return E.stack(layers)


def clutch_charm() -> list[np.ndarray]:
    """Her hand goes to her neck and closes. The last frame stays: eyes shut, chin on her fist."""
    return [
        clutching(0, SLEEVE, (8, 15), "open"),
        clutching(0, ARM_LOW, (7, 16), "open"),
        clutching(0, ARM, (5, 14), "soft", held=True),
        clutching(1, ARM, (5, 14), "shut", held=True),
    ]


def main() -> None:
    rows = [[with_charm(frame, facing, bob) for frame, bob in zip(ellie.frames(facing), walker.BOB)] for facing in walker.FACINGS]
    pixel.save(pixel.sheet(rows, 5), "characters/ellie/field_ellie_charm.png")
    pixel.save(pixel.sheet([clutch_charm()], 4), "characters/ellie/special_clutch_charm.png")
    (pixel.ASSETS / "characters/ellie/special_clutch_charm.json").write_text(json.dumps({"frame": [24, 32], "states": ["clutch_charm"]}) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
