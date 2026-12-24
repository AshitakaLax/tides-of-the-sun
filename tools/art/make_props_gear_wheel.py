"""The wheel of the Gear Hall that is also a floor: 16 steps of a full turn, each drawn from its shapes.

Rows are the side the arm points to: down, left, up, right. Columns are that side and one, two and three
quarters of the way to the next side, clockwise. The hub is tiles (2,2) to (4,4) and the arm is three
tiles wide, so at rest the bright rim runs exactly around what people can walk on.
"""

from __future__ import annotations

import json
import math

import numpy as np

import palette
import pixel
from tiles import T, facing

RAMP, mix = palette.RAMPS, palette.mix
IRON, PIT, BRASS, COPPER = RAMP["grate"], RAMP["pit"], RAMP["brass"], RAMP["copper"]
SIZE, MID = 112, 56.0
HALF, REACH = 1.5 * T, 57.0  # half the width of the floor, and how far the arm goes from the middle
TEETH = 20
STATES = ["down", "left", "up", "right"]

YY, XX = np.mgrid[0:SIZE, 0:SIZE]
DX, DY = XX + 0.5 - MID, YY + 0.5 - MID
FAR = np.hypot(DX, DY)
PLATE = [IRON[1], IRON[2], mix(IRON[2], IRON[3], 0.62), mix(IRON[3], IRON[4], 0.3)]
WHEEL = [PIT[0], mix(PIT[2], IRON[1], 0.35), mix(PIT[3], IRON[1], 0.75), mix(IRON[1], IRON[2], 0.7)]


def lit(nx: float, ny: float) -> int:
    """The brass shade of an edge that faces (nx, ny), with the light in the top left."""
    dot = -0.7 * nx - 0.72 * ny
    return 3 if dot > 0.5 else 2 if dot > -0.2 else 1


def wheel(turn: float) -> np.ndarray:
    """`turn` is the angle of the arm in degrees, clockwise from below."""
    a = math.radians(turn)
    out, side = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    u, v = DX * out[0] + DY * out[1], DX * side[0] + DY * side[1]
    img = pixel.new(SIZE, SIZE)

    def spot(pu: float, pv: float) -> tuple[int, int]:
        return round(MID + pu * out[0] + pv * side[0] - 1), round(MID + pu * out[1] + pv * side[1] - 1)

    # The open iron: a toothed ring on eight spokes.
    angle = (np.degrees(np.arctan2(v, u)) / 360.0 * TEETH) % 1
    ring = (FAR < 50.4) | (FAR < 55.6) & (np.abs(angle - 0.5) < 0.29 - (FAR - 50.4) * 0.018)
    ring &= FAR > 41
    spokes = (np.minimum(np.abs(u), np.abs(v)) < 4.2) | (np.minimum(np.abs(u - v), np.abs(u + v)) / math.sqrt(2) < 2.6)
    iron = ring | spokes & (FAR <= 42)
    pixel.paint(img, iron, WHEEL[2])
    pixel.paint(img, facing(iron, 1, 0) | facing(iron, 0, 1), WHEEL[1])
    pixel.paint(img, facing(iron, -1, 0) | facing(iron, 0, -1), WHEEL[3])
    pixel.paint(img, ring & (np.abs(FAR - 45.6) < 0.8), WHEEL[1])
    for k in range(TEETH // 2):
        t = 2 * math.pi * (k + 0.25) / (TEETH // 2)
        x, y = spot(45.8 * math.cos(t), 45.8 * math.sin(t))
        pixel.rect(img, x, y, 2, 2, WHEEL[3])
        pixel.put(img, x + 1, y + 1, WHEEL[0])
    # The floor that lies on it, two pixels thick, and its shadow on the iron.
    floor = (np.abs(v) < HALF) & (u > -HALF) & (FAR < REACH) | (np.abs(v) < HALF) & (np.abs(u) < HALF)
    shade = (pixel.shift(floor, 0, 3) | pixel.shift(floor, 1, 4) | pixel.shift(floor, 1, 2)) & ~floor
    pixel.paint(img, shade & (img[..., 3] > 0), PIT[0])
    edge = (pixel.shift(floor, 0, 1) | pixel.shift(floor, 0, 2)) & ~floor
    pixel.paint(img, edge, PLATE[0])
    pixel.paint(img, facing(edge | floor, 0, 1), PIT[0])
    pixel.paint(img, floor, PLATE[2])
    # Plates: a joint every tile, and worn paths where people have walked for three hundred years.
    pixel.paint(img, floor & (np.abs(np.abs(v) - 8) < 0.62) & (np.abs(u) < HALF + 34), PLATE[1])
    for at in (-8, 8, 24, 40):
        pixel.paint(img, floor & (np.abs(u - at) < 0.62), PLATE[1])
    worn = floor & (((v + 2) / 6) ** 2 + ((u - 32) / 5) ** 2 < 1)
    pixel.paint(img, worn, mix(PLATE[2], PLATE[3], 0.45))
    for pu in (-20, -12, -4, 4, 12, 20, 28, 36, 44):
        for pv in (-18.6, 18.6):
            x, y = spot(pu, pv)
            pixel.put(img, x + 1, y + 1, PLATE[0])
            pixel.put(img, x, y, PLATE[3])
    # An arrow of brass in the arm: this way it goes.
    for tip in (37, 45):
        chevron = (np.abs(u - (tip - np.abs(v) * 0.75)) < 1.5) & (np.abs(v) < 9.4)
        pixel.paint(img, pixel.shift(chevron, 1, 1) & floor, PLATE[0])
        pixel.paint(img, chevron & floor, BRASS[2])
        pixel.paint(img, chevron & floor & (DX * 0.7 + DY * 0.7 < (tip - 5) * (out[0] + out[1]) * 0.7), BRASS[3])
    # The bright rim. Its shade follows the light, not the wheel.
    rim = floor & ~((np.abs(v) < HALF - 2) & (u > -HALF + 2) & ((FAR < REACH - 2.6) | (u < HALF)))
    sides = ((v >= HALF - 2, side), (v <= -HALF + 2, (-side[0], -side[1])), (u <= -HALF + 2, (-out[0], -out[1])), (u > HALF, out))
    for where, normal in reversed(sides):
        pixel.paint(img, rim & where, BRASS[lit(*normal)])
    inner = floor & ~rim & (pixel.shift(rim, 1, 1) | pixel.shift(rim, 0, 1) | pixel.shift(rim, 1, 0))
    pixel.paint(img, inner, PLATE[1])
    # The cap of the axle: a flat brass sun that everyone steps on.
    pixel.paint(img, FAR < 10.6, PLATE[0])
    pixel.paint(img, FAR < 9.6, BRASS[1])
    pixel.paint(img, (FAR < 9.6) & (DX + DY < 0), BRASS[2])
    ray = (np.degrees(np.arctan2(v, u)) % 45 < 22.5) & (FAR > 4.6) & (FAR < 8.8)
    pixel.paint(img, ray, BRASS[3])
    pixel.paint(img, FAR < 3.6, COPPER[1])
    pixel.paint(img, (FAR < 3.2) & (DX + DY < 1), COPPER[2])
    pixel.put(img, 54, 54, COPPER[4])
    return img


def main() -> None:
    rows = [[wheel(90 * row + 22.5 * step) for step in range(4)] for row in range(4)]
    pixel.save(pixel.sheet(rows, 4), "props/gear_wheel.png")
    (pixel.ASSETS / "props/gear_wheel.json").write_text(json.dumps({"frame": [SIZE, SIZE], "states": STATES}) + "\n")
    print("gear_wheel:", len(np.unique(pixel.load("props/gear_wheel.png").reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
