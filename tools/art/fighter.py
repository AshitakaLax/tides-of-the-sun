"""People in battle: 32x48 frames, facing left. The feet stay on the bottom row, in the middle.

A pose names the joints; `Fighter` holds the parts every person shares. Heads are text grids of
16 columns with the eyes at columns 2 and 7 of rows 9 to 11 and the mouth in row 13, so that one
grid can wear every expression.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

import palette
import pixel
from rig import Point, Rig, add, between

W, H = 32, 48
GROUND = 46

# Three rows for the far and the near eye, then the mouth.
FACES = {
    "open": ("XX XW YW", "XX XW YW", "MM"),
    "fierce": ("bX XX YW", "XX XW YW", "MM"),
    "call": ("XX XW YW", "XX XW YW", "MK"),
    "half": ("bb XX YW", "bb XX YW", "MM"),
    "hurt": ("Xb bX Xb", "bX Xb bX", "KK"),
    "shut": ("bb bb XX", "bb bb XX", "MM"),
    "glad": ("bb XX Xb", "bb XX bX", "KK"),
    "wink": ("XX XW YW", "bb XX bX", "KK"),
}


@dataclass
class Pose:
    """Joints in frame pixels. `head` is where the top left of the head grid goes."""

    head: Point
    chest: Point
    hip: Point
    far_foot: Point = (12.5, GROUND)
    near_foot: Point = (19.5, GROUND)
    far_hand: Point = (8, 30)
    near_hand: Point = (14, 33)
    face: str = "open"
    sway: float = 0  # how far hair and cloth trail to the right
    bend: tuple[float, float, float, float] = (-1, -1, 2, 2)  # far knee, near knee, far elbow, near elbow
    tool: tuple[Point, Point] = ((8, 46), (8, 8))  # the two ends of the staff or sword
    extra: dict = field(default_factory=dict)


def head(rows: str, face: str) -> str:
    far, near, mouth = FACES[face]
    lines = [list(row) for row in rows.strip("\n").split("\n")]
    for i, (a, b) in enumerate(zip(far.split(), near.split())):
        lines[9 + i][2:4], lines[9 + i][7:9] = a, b
    lines[13][5:7] = mouth
    return "\n".join("".join(row) for row in lines)


class Fighter(Rig):
    def __init__(self, ink: dict[str, str]) -> None:
        super().__init__(W, H)
        self.ink = ink

    def leg(self, hip: Point, foot: Point, bend: float, upper: str, boot: str, thick: float = 4.4, low: float = 0.25) -> list[np.ndarray]:
        """Thigh, boot with a turned-down cuff, and a foot that points left. `low` is how far down
        the shin the boot starts."""
        fx, fy = foot
        ankle = (fx + 0.6, fy - 2.2)
        knee = between(hip, ankle, bend)
        top = (knee[0] * (1 - low) + ankle[0] * low, knee[1] * (1 - low) + ankle[1] * low)
        shoe = pixel.poly(W, H, [(fx - 3.2, fy + 1), (fx - 2.8, fy - 1.0), (fx - 1, fy - 2.6), (fx + 2.6, fy - 2.6), (fx + 2.8, fy + 1)])
        boot_mask = shoe | self.limb_mask([top, ankle], [thick, thick - 0.6])
        img = self.tone(boot_mask, palette.RAMPS[boot])
        cuff = self.limb_mask([add(top, -1.6, 0), add(top, 1.6, 0)], [1.6, 1.6])
        pixel.paint(img, cuff, palette.RAMPS[boot][3])
        return [self.limb([hip, knee, top], [thick + 0.6, thick, thick - 0.4], upper), self.layer(img)]

    def arm(self, shoulder: Point, hand: Point, bend: float, sleeve: str, cuff: str, glove: str = "skin", thick: float = 4.2) -> list[np.ndarray]:
        """Sleeve to the elbow and forearm, a band at the wrist, and a fist."""
        elbow = between(shoulder, hand, bend)
        wrist = (elbow[0] * 0.25 + hand[0] * 0.75, elbow[1] * 0.25 + hand[1] * 0.75)
        return [
            self.limb([shoulder, elbow, wrist], [thick, thick, thick - 0.2], sleeve),
            self.limb([wrist, wrist], [3.0, 3.0], cuff, line=False, lit=0, dark=0),
            self.limb([hand, hand], [3.4, 3.4], glove),
        ]
