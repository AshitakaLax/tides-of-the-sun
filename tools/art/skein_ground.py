"""The ground of Skein: decks of driftwood at four heights, rope nets, and the lagoon a long way down.

All decks are the same planks. The lower one hangs, the more air lies over it. The rim is a round log lashed with tarred
rope, with a dot of pearl shell every few hands.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import ground
import palette
import pixel
import tiles
from ground import stamp
from skein_kit import CORAL, DEEP, LAGOON, PEARL, PLANK, POLE, SAND, SEA, SHALLOW, TAR, mix, sunk
from tiles import PAD, T, Bank, wide

YY, XX = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
REEF = Bank(3.8, [-v for v in ground.SMOOTH], 6)
SEAM = mix(PLANK[1], PLANK[2], 0.12)
GAP = mix(PLANK[1], PLANK[0], 0.4)
RIM = mix(TAR[0], TAR[1], 0.35)

# The sea, a long way down --------------------------------------------------------------------------

LIT, DIM = mix(SEA, LAGOON[3], 0.45), mix(SEA, LAGOON[0], 0.42)
SPECK = {"l": LIT, "L": mix(SEA, LAGOON[4], 0.6), "d": DIM, "s": mix(SEA, SAND[1], 0.42), "S": mix(SEA, SAND[2], 0.6),
         "c": mix(SEA, CORAL[1], 0.55), "C": mix(SEA, CORAL[2], 0.6), "g": mix(SEA, DEEP[2], 0.5)}
FAR = [
    [(3, 4, "ll"), (11, 11, "ll")],
    [(4, 10, ".s.\nsCs\n.cd"), (12, 3, "ll"), (9, 6, "d")],
    [(9, 3, "ss.\nsSs\n.ss"), (2, 12, "ll"), (13, 12, "d")],
    [(6, 7, "cd"), (8, 8, "Cd"), (5, 9, "s"), (13, 2, "ll"), (2, 2, "d")],
]


def far_sea(look: int, frame: int) -> np.ndarray:
    """Clear water over coral heads that look no bigger than crumbs. The waves are hairlines and hardly move."""
    img = ground.flat(SEA)
    for x, y, rows in FAR[look]:
        moves = "l" in rows
        stamp(img, x + ((0, 1, 1, 0)[frame] if moves else 0), y, rows, SPECK)
    if frame == look:
        x, y = ((7, 13), (1, 5), (14, 8), (10, 13))[look]
        pixel.put(img, x, y, SPECK["L"])
    return img


def lagoon(frame: int) -> np.ndarray:
    return ground.water("star_lagoon", frame, [(6, 3, 7, 1), (0, 11, 5, 3)], [(9, 3, 3), (2, 11, 1)])


def shoal(frame: int) -> np.ndarray:
    return ground.water("star_shallow", frame, [(1, 4, 6, 0), (8, 12, 6, 2)], [(12, 8, 2)])


def shoal_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the warm shallows drop away."""
    d = REEF.distance(mask)
    img = wide(lagoon(frame))
    pixel.paint(img, d > -2.4, mix(LAGOON[2], SHALLOW[1], 0.5))
    pixel.paint(img, (d > -2.4) & (d < -1.4) & ((XX + YY * 2 + frame) % 5 < 2), LAGOON[2])
    pixel.paint(img, d > -0.4, SHALLOW[1])
    pixel.over(img, np.where((d > 1.2)[..., None], wide(shoal(frame)), 0).astype(np.uint8))
    pixel.paint(img, (d > 1.2) & (d < 2.2) & ((XX * 3 + YY + frame * 2) % 8 < 3), SHALLOW[3])
    return img


# Decks ---------------------------------------------------------------------------------------------

def planks(look: int) -> np.ndarray:
    """Boards from the back to the front, three to a tile. They are tied down, not nailed: every few boards there is a
    stitch of tarred rope."""
    img = pixel.new(T, T)
    for i, (x, w) in enumerate(((0, 5), (5, 6), (11, 5))):
        tone = (i * 3 + look * 2) % 7
        base = PLANK[2] if tone < 4 else mix(PLANK[2], PLANK[3], 0.45) if tone < 6 else mix(PLANK[2], PLANK[1], 0.2)
        pixel.rect(img, x, 0, w, T, base)
        pixel.rect(img, x, 0, 1, T, mix(base, PLANK[3], 0.6))
        pixel.rect(img, x + w - 1, 0, 1, T, SEAM)
        y = (i * 5 + look * 7) % 12
        pixel.rect(img, x + 2, y, 1, 4, mix(base, PLANK[1], 0.3))
        if (i + look * 3) % 5 == 1:  # the end of a board
            end = (y + 9) % 14
            pixel.rect(img, x, end, w - 1, 1, SEAM)
            pixel.rect(img, x, end + 1, w - 1, 1, PLANK[3])
    if look == 1:
        for x in (2, 7):
            pixel.rect(img, x, 7, 2, 1, TAR[3])
            pixel.rect(img, x, 8, 2, 1, TAR[1])
    if look == 3:
        pixel.rect(img, 13, 11, 2, 1, TAR[3])
        pixel.rect(img, 13, 12, 2, 1, TAR[1])
    return img


PLANKS = [planks(v) for v in range(4)]
# The ground names of the map texts, from the highest deck to the lowest.
DECKS = {"pier": "high", "deck": "mid", "floor": "low", "rug": "deep"}


def deck(height: str) -> list[np.ndarray]:
    return [sunk(one, height) for one in PLANKS]


def _knot(img: np.ndarray, x: int, y: int, h: int) -> None:
    """Where two logs meet they are lashed together."""
    pixel.rect(img, x, y, 4, h, TAR[2])
    for k in range(h):
        pixel.rect(img, x, y + k, 4, 1, (TAR[3], TAR[2], TAR[1])[k % 3])
    pixel.rect(img, x, y, 1, h, TAR[3])
    pixel.rect(img, x + 3, y, 1, h, TAR[0])


def deck_rim(height: str) -> Callable[[int, int, int], np.ndarray]:
    """A deck ends in a log. Its front faces us, and beyond it there is only air."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(PLANKS[number % 4])
        p, long_ = PAD, T + 2 * PAD
        if not mask & tiles.N:
            for y, shade in ((0, RIM), (1, POLE[4]), (2, POLE[2]), (3, GAP)):
                pixel.rect(img, 0, p + y, long_, 1, shade)
            for x in (3, 11):
                pixel.rect(img, p + x, p + 1, 2, 1, TAR[3])
                pixel.rect(img, p + x, p + 2, 2, 1, TAR[1])
        for bit, xs in ((tiles.WEST, (0, 1, 2, 3)), (tiles.E, (15, 14, 13, 12))):
            if mask & bit:
                continue
            left = bit == tiles.WEST
            for x, shade in zip(xs, (RIM, POLE[4] if left else POLE[1], POLE[2] if left else POLE[3], GAP)):
                pixel.rect(img, p + x, 0, 1, long_, shade)
            at = p + min(xs[1], xs[2])
            for y in (2, 12):
                pixel.rect(img, at, p + y, 2, 1, TAR[3])
                pixel.rect(img, at, p + y + 1, 2, 1, TAR[2])
                pixel.rect(img, at, p + y + 2, 2, 1, TAR[1])
            pixel.rect(img, at, p + 7, 2, 2, PEARL[2])
            pixel.put(img, at, p + 7, PEARL[4])
            pixel.put(img, at + 1, p + 8, PEARL[1])
        if not mask & tiles.S:
            for y, shade in ((8, GAP), (9, RIM), (10, POLE[4]), (11, POLE[3]), (12, POLE[2]), (13, POLE[2]), (14, POLE[1]), (15, RIM)):
                pixel.rect(img, 0, p + y, long_, 1, shade)
            for x in (1, 12):
                for k, shade in enumerate((TAR[3], TAR[2], TAR[1])):
                    pixel.rect(img, p + x + k, p + 10, 1, 5, shade)
                    pixel.put(img, p + x + k, p + 10, mix(shade, TAR[4], 0.5))
            pixel.grid(img, p + 7, p + 11, "43\n31", {"4": PEARL[4], "3": PEARL[2], "1": PEARL[1]})
        # Corners: round outside, lashed inside.
        for side, bit, x, near in ((tiles.WEST, tiles.SW, 0, XX), (tiles.E, tiles.SE, 12, T - 1 - XX)):
            if not mask & side and not mask & tiles.S:
                _knot(img, p + x, p + 9, 6)
                pixel.paint(img, (near + (T - 1 - YY) < 3) & (near < 4), SEA)
                pixel.paint(img, (near + (T - 1 - YY) == 3) & (near < 4), RIM)
            elif mask & side and mask & tiles.S and not mask & bit:
                _knot(img, p + x, p + 9, 7)
        for side, bit, x, near in ((tiles.WEST, tiles.NW, 0, XX), (tiles.E, tiles.NE, 12, T - 1 - XX)):
            if not mask & side and not mask & tiles.N:
                pixel.paint(img, near + YY < 3, SEA)
                pixel.paint(img, near + YY == 3, RIM)
            elif mask & side and mask & tiles.N and not mask & bit:
                _knot(img, p + x, p, 4)
        sea = (img[..., :3] == np.array(palette.rgb(SEA))).all(axis=2)
        out = sunk(img, height)
        pixel.paint(out, sea, SEA)
        return out

    return paint


# Nets ----------------------------------------------------------------------------------------------

def net(look: int, frame: int = 0) -> np.ndarray:
    """A rope net one can walk on, for those who do not look down."""
    img = ground.flat(SEA)
    for x, y, rows in FAR[look]:
        stamp(img, x, y, rows, SPECK)
    up, down = (XX[PAD:-PAD, PAD:-PAD] + YY[PAD:-PAD, PAD:-PAD]) % 8, (XX[PAD:-PAD, PAD:-PAD] - YY[PAD:-PAD, PAD:-PAD]) % 8
    for lines in (up, down):
        pixel.paint(img, lines == 1, TAR[1])
    for lines in (up, down):
        pixel.paint(img, lines == 0, TAR[3])
    pixel.paint(img, (up == 0) & (down % 3 == 0), TAR[4])
    knots = (up == 0) & (down == 0)
    pixel.paint(img, knots | pixel.shift(knots, 1, 0), TAR[4])
    pixel.paint(img, pixel.shift(knots, 0, 1) | pixel.shift(knots, 1, 1), TAR[2])
    return img


def net_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """The thick rope around a net."""
    img = wide(net(number % 2))
    p, long_ = PAD, T + 2 * PAD
    twist = (XX + YY) % 4
    for bit, near in ((tiles.WEST, XX), (tiles.E, T - 1 - XX), (tiles.N, YY), (tiles.S, T - 1 - YY)):
        if mask & bit:
            continue
        band = (near >= 0) & (near < 4)
        pixel.paint(img, band, TAR[2])
        pixel.paint(img, band & (near == 0), TAR[0])
        pixel.paint(img, band & (near == 3), TAR[0])
        body = (near == 1) | (near == 2)
        pixel.paint(img, body & (twist == 0), TAR[4])
        pixel.paint(img, body & (twist == 1), TAR[3])
        pixel.paint(img, body & (twist == 3), TAR[1])
    return sunk(img, 0.12)


def net_seam() -> np.ndarray:
    """Two tiles that hide the border between a net and the deck it is tied to."""
    img = pixel.new(3 * T, T)
    for x in range(3 * T):
        pixel.put(img, x, 6, TAR[0])
        pixel.put(img, x, 7, TAR[4] if x % 4 == 0 else TAR[3])
        pixel.put(img, x, 8, TAR[2] if x % 4 else TAR[3])
        pixel.put(img, x, 9, TAR[0])
    for x in range(2, 3 * T, 7):
        for y in range(3, 13):
            pixel.put(img, x, y, TAR[3])
            pixel.put(img, x + 1, y, TAR[1])
    return img


def rungs() -> np.ndarray:
    """A rope ladder with wooden rungs. The mast behind it is an object of its own."""
    img = far_sea(0, 0)
    for y in (1, 5, 9, 13):
        pixel.rect(img, 2, y, 12, 1, PLANK[4])
        pixel.rect(img, 2, y + 1, 12, 1, PLANK[1])
        pixel.rect(img, 3, y + 2, 11, 1, RIM)
    for x in (2, 12):
        pixel.rect(img, x - 1, 0, 1, T, TAR[0])
        for y in range(T):
            pixel.put(img, x, y, TAR[4] if y % 3 == 0 else TAR[3])
            pixel.put(img, x + 1, y, TAR[2] if y % 3 else TAR[1])
        pixel.rect(img, x + 2, 0, 1, T, TAR[0])
    return img
