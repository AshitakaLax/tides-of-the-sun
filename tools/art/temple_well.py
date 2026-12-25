"""The Tide-Well of the temple: two stone hands hold the Amber Core over the water, and the third siphon bites into it."""

from __future__ import annotations

import math

import numpy as np

import cave_things as cave
import pixel
import steady
from rig import Rig
from temple_puzzle import AMBER, BARK, FERN, LINE, MOSS, SLAB, ellipse
from temple_things import moss
from tiles import facing

DULL = [BARK[0], BARK[1], BARK[2], BARK[3], SLAB[2]]
SIZE = 96  # the cradle and the siphon share one frame, so they are placed on the same spot
CX = 48.0


def core(ramp: list[str]) -> np.ndarray:
    """A drop of resin as tall as Kate, with a young leaf in it that has waited to unroll."""
    img = pixel.new(SIZE, SIZE)
    drop = pixel.poly(SIZE, SIZE, [(48, 8), (52, 15), (57, 24), (63, 34), (66, 45), (65, 56), (60, 65), (53, 70), (43, 70), (36, 65), (31, 56), (30, 45), (33, 34), (39, 24), (44, 15)])
    pixel.paint(img, drop, ramp[2])
    pixel.paint(img, drop & ~pixel.shift(drop, -6, -4), ramp[1])
    pixel.paint(img, drop & ellipse(img, 45, 47, 12, 17), ramp[3])
    pixel.paint(img, drop & (facing(drop, -1, 0) | facing(drop, 0, -1)), ramp[4])
    f = Rig(SIZE, SIZE)
    for points in ([(37, 38), (35, 45), (36, 52)], [(45, 15), (41, 25)]):
        pixel.paint(img, f.limb_mask(points, [2] * len(points)) & drop, ramp[4])
    # The leaf, still half rolled up.
    green = FERN if ramp is AMBER else MOSS
    leaf = pixel.poly(SIZE, SIZE, [(49, 28), (55, 35), (55, 43), (50, 49), (46, 44), (45, 35)])
    pixel.paint(img, leaf, green[1])
    pixel.paint(img, facing(leaf, -1, 0), green[2])
    pixel.paint(img, pixel.poly(SIZE, SIZE, [(47, 54), (41, 53), (38, 48), (43, 48)]), green[1])
    pixel.paint(img, f.limb_mask([(48, 62), (47, 54), (50, 46), (49, 38)], [1.6, 1.6, 1.4, 1.2]), green[0])
    return img


def hands(f: Rig, front: bool) -> list[np.ndarray]:
    """The palms stand behind the core, the fingers close in front of it."""
    out = []
    for way in (-1, 1):
        def at(x: float, y: float) -> tuple[float, float]:
            return CX + way * x, y

        if front:
            for x, y, tip in ((31, 57, 19), (29, 64, 14), (25, 71, 9)):
                out.append(f.limb([at(x, y), at((x + tip) / 2 + 1, y + 1.6), at(tip, y - 1.4)], [6.4, 5.8, 4.4], "carved"))
        else:
            out.append(f.limb([at(9, 86), at(20, 78), at(28, 66), at(31, 52)], [15, 16, 15, 11], "carved"))
            out.append(f.limb([at(31, 54), at(33, 42), at(31, 31)], [8, 6.4, 4.4], "carved"))
    return out


def cradle(state: str) -> np.ndarray:
    """`empty`, `asleep` or `awake`."""
    f = Rig(SIZE, SIZE)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    awake = state == "awake"
    pier = pixel.new(SIZE, SIZE)
    drum = np.zeros((SIZE, SIZE), bool)
    for y in range(80, 89):
        drum |= ellipse(pier, CX, y, 26, 6)
    side = (xx + 0.5 - CX) / 26
    pixel.paint(pier, drum, SLAB[2])
    pixel.paint(pier, drum & (side > 0.4), SLAB[1])
    pixel.paint(pier, drum & (side > 0.75), SLAB[1])
    top = ellipse(pier, CX, 80, 26, 6)
    pixel.paint(pier, pixel.shift(top, 0, 2) & ~top, SLAB[1])
    pixel.paint(pier, top, SLAB[3])
    pixel.paint(pier, top & ~ellipse(pier, CX + 0.4, 81, 25.6, 5.6), SLAB[4])
    for x in range(26, 68, 8):  # leaves around the pier
        y = 86 + round(5 * math.sqrt(max(0.0, 1 - ((x + 3 - CX) / 26) ** 2))) - 3
        pixel.grid(pier, x, y, "..bbb\n.bb.b\nbb.bb\nb.bb.", {"b": AMBER[2] if awake else SLAB[0]})
        pixel.put(pier, x + 1, y + 4, AMBER[3] if awake else SLAB[4])
    layers = [f.layer(pier)] + hands(f, False)
    if state != "empty":
        ramp = AMBER if awake else DULL
        layers.append(pixel.inner_line(core(ramp), LINE | {pixel.rgb(c): ramp[0] for c in ramp}))
    layers += hands(f, True)
    out = pixel.stack(layers, LINE)
    moss(out, 24, 80, "cddc.\nbccbd\n.bcb.\n..b..")
    moss(out, 60, 82, "ddcdc\nbccbb\n.b.bc\n....b")
    if awake:  # it blooms where the light falls
        for x, y in ((20, 60), (74, 56), (28, 77), (66, 78)):
            moss(out, x, y, ".P.\nPyP\n.P.\n.F.")
    return out


SPARKS = (((40, 34), (57, 50), (43, 60)), ((52, 22), (38, 52), (59, 40)), ((46, 28), (60, 57), (37, 44)), ((55, 32), (41, 47), (52, 64)))


def cradle_light(frame: int) -> np.ndarray:
    """The light of the core that is awake: rays that turn, and sparks in the amber."""
    img = pixel.new(SIZE, SIZE)
    for i in range(24):
        t = math.radians(i * 15 + frame * 3.75)
        for k in range(38 if i % 2 else 41, 45 if i % 2 else 56, 2):
            x, y = int(CX + steady.cos(t) * k * 0.86), int(42 + steady.sin(t) * k)
            if y < 78:
                pixel.put(img, x, y, AMBER[4] if k < 45 else AMBER[3])
    for x, y in SPARKS[frame]:
        pixel.grid(img, x - 1, y - 1, ".w.\nwww\n.w.", {"w": "#ffffff"})
    return img


def siphon(state: str, frame: int) -> np.ndarray:
    """The third siphon, the same make as the others. `broken`: its collar lies on the rim, the lights are out."""
    if state == "running":
        return pixel.stack(cave.siphon(Rig(SIZE, SIZE), frame), LINE)
    img = pixel.new(SIZE, SIZE)
    pixel.over(img, cave.siphon_cracked(), 62, 78)
    return img


def water_light(frame: int) -> np.ndarray:
    """The light of the core on the pool around it."""
    img = pixel.new(128, 48)
    yy, xx = np.mgrid[0:48, 0:128]
    far = steady.hypot((xx + 0.5 - 64) / 62, (yy + 0.5 - 24) / 23)
    ring = (far * 12 + frame * 0.75) % 3 < 1
    pixel.paint(img, (far < 1) & (far > 0.42) & ring & ((xx + yy * 3 + frame) % 5 < 2), AMBER[3])
    pixel.paint(img, (far < 0.8) & (far > 0.42) & ring & ((xx * 3 + yy * 5 + frame) % 17 < 2), AMBER[4])
    return img
