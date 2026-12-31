"""The *Iron Vow*, Varek's flagship, seen from the side with her bow to the left.

Nothing on her is curved, nothing hangs loose, and nobody on her deck says a word. She only ever comes at night, so she
is drawn in the colors of the night, and her `.json` says `glow`: the game must not darken her a second time, or
her red lamps would go out with her.

Rows: `far` is a black shape with one red lamp, `near` has all her lamps, `dark` has none.
"""

from __future__ import annotations

import json

import numpy as np

import palette
import pixel
import steady
from rig import Rig

W, H = 224, 144
RAMP = palette.RAMPS
LINE = dict(palette.LINE_OF)
IRON, SAIL, RED = RAMP["vow_iron"], RAMP["vow_sail"], RAMP["varek_red"]
F = Rig(W, H)
YY, XX = np.mgrid[0:H, 0:W]

DECK, WATER = 92, 135
SAILS = ((48, 17, 28), (100, 21, 13), (150, 16, 31))  # middle, half the width, and top of each
FOOT = 75  # where all sails end
STERN_LAMPS = ((183, 58), (199, 44), (214, 44))
BOW_LAMP = (13, 78)
PORTS = range(20, 214, 9)
BREATH = (0, 1, 2, 1)

LANTERN = """
.....k.....
.....k.....
....kmk....
k...kkk...k
.k.kmmmk.k.
..kRRRRRk..
...kRrRk...
...krrrk...
...kRrRk...
...kRRRk...
..kkmmmkk..
....kkk....
.....k.....
"""


def plates(mask: np.ndarray, left: int, top: int, wide: int = 18, high: int = 9) -> np.ndarray:
    """Riveted plates, every one like every other."""
    img = pixel.new(W, H)
    pixel.paint(img, mask, IRON[2])
    seam_x, seam_y = (XX - left) % wide, (YY - top) % high
    pixel.paint(img, mask & (seam_y == 1), palette.mix(IRON[2], IRON[3], 0.5))
    pixel.paint(img, mask & (seam_x == 1), palette.mix(IRON[2], IRON[3], 0.5))
    pixel.paint(img, mask & ((seam_y == 0) | (seam_x == 0)), IRON[1])
    pixel.paint(img, mask & (seam_x % 5 == 3) & (seam_y == 3), IRON[1])
    pixel.paint(img, mask & (seam_x % 5 == 3) & (seam_y == 2), IRON[3])
    return img


def hull() -> np.ndarray:
    """A wall with a straight stem and a spur below it. The after part goes up in two steps."""
    side = pixel.poly(W, H, [(10, DECK), (10, 122), (2, 129), (10, WATER), (220, WATER), (220, DECK)])
    after = pixel.poly(W, H, [(170, 74), (220, 74), (220, DECK), (170, DECK)]) | pixel.poly(W, H, [(190, 60), (220, 60), (220, 74), (190, 74)])
    img = plates(side, 10, DECK)
    pixel.over(img, plates(after, 170, 74, 10, 9))
    for low, shade in ((116, 0.35), (125, 0.7)):  # darker toward the water
        for tone in (IRON[2], IRON[3], palette.mix(IRON[2], IRON[3], 0.5)):
            here = side & (YY >= low) & (img[..., :3] == pixel.rgb(tone)).all(axis=2)
            pixel.paint(img, here, palette.mix(tone, IRON[1], shade))
    for x0, x1, y in ((10, 170, DECK), (170, 190, 74), (190, 220, 60)):  # rails: one lit edge from end to end
        pixel.rect(img, x0, y, x1 - x0, 1, IRON[4])
        pixel.rect(img, x0, y + 1, x1 - x0, 2, IRON[3])
        pixel.rect(img, x0, y + 3, x1 - x0, 1, IRON[0])
    pixel.rect(img, 10, DECK, 1, 30, IRON[4])
    pixel.rect(img, 170, 74, 1, DECK - 74, IRON[3])
    pixel.rect(img, 190, 60, 1, 14, IRON[3])
    img = pixel.outline(img, {}, IRON[0])
    for x0, x1, y in ((12, 170, DECK), (172, 190, 74), (192, 220, 60)):  # spikes, eight pixels apart
        for x in range(x0, x1, 8):
            pixel.rect(img, x, y - 4, 1, 4, IRON[2])
            pixel.put(img, x, y - 5, IRON[4])
    return img


def shutters(cx: int, half: int, top: int) -> np.ndarray:
    """A sail of iron slats in a frame, shut."""
    img = pixel.new(W, H)
    pixel.rect(img, cx - 1, top - 8, 3, DECK - top + 8, IRON[2])  # the mast
    pixel.rect(img, cx - 1, top - 8, 1, DECK - top + 8, IRON[3])
    pixel.rect(img, cx, top - 12, 1, 4, IRON[4])
    area = (np.abs(XX - cx) <= half) & (YY >= top) & (YY < FOOT)
    slat = (YY - top) % 6
    for k, shade in enumerate((SAIL[3], SAIL[2], SAIL[2], SAIL[1], SAIL[1], SAIL[0])):
        pixel.paint(img, area & (slat == k), shade)
    pixel.paint(img, area & (slat == 0) & (XX > cx + half // 3), SAIL[2])
    pixel.paint(img, area & (slat < 3) & (slat > 0) & (XX > cx + half // 3), palette.mix(SAIL[2], SAIL[1], 0.5))
    for x in (cx - half, cx + half - 1):  # the rails they run in
        pixel.rect(img, x, top - 1, 2, FOOT - top + 2, IRON[2])
        pixel.rect(img, x, top - 1, 1, FOOT - top + 2, IRON[4] if x < cx else IRON[3])
    for y in (top - 2, FOOT):
        pixel.rect(img, cx - half - 3, y, half * 2 + 7, 3, IRON[2])
        pixel.rect(img, cx - half - 3, y, half * 2 + 7, 1, IRON[4])
        for x in (cx - half - 5, cx + half + 4):
            pixel.rect(img, x, y + 1, 2, 1, IRON[4])
    return pixel.outline(img, {}, IRON[0])


def maker_mark(cx: int, cy: int) -> np.ndarray:
    """A ship's wheel with an eye in it, struck out. Paint, not light."""
    img = pixel.new(W, H)
    x, y = XX - cx, YY - cy
    far = steady.hypot(x, y)
    wheel = (np.abs(far - 11) < 1.1) | ((far > 11) & (far < 15.2) & ((np.abs(x) < 1) | (np.abs(y) < 1) | (np.abs(np.abs(x) - np.abs(y)) < 1)))
    knob = (np.abs(far - 14.4) < 1.0) & ((np.abs(x) < 2) | (np.abs(y) < 2) | (np.abs(np.abs(x) - np.abs(y)) < 2))
    lid = (np.abs(np.abs(y) - (4.6 - x * x / 13.0)) < 0.8) & (np.abs(x) < 8.4)
    paint, dim = palette.mix(RED[2], RED[1], 0.55), RED[1]
    pixel.paint(img, wheel | knob, dim)
    pixel.paint(img, (wheel | knob) & (x + y < 0), paint)
    pixel.paint(img, lid | (far < 2.3), paint)
    strike = (np.abs(x + y) < 1.6) & (far < 17)
    pixel.paint(img, pixel.grow(strike) & ~strike & (img[..., 3] > 0), SAIL[0])
    pixel.paint(img, strike, paint)
    pixel.paint(img, strike & (x + y > 0), dim)
    return img


def crew() -> np.ndarray:
    """Sailors behind the rail, all at the same distance, all looking the same way."""
    img = pixel.new(W, H)
    coat = RAMP["boat_cloak"]
    for x in [n for n in range(16, 166, 8) if min(abs(n + 1 - cx) for cx, _, _ in SAILS) > 2]:
        pixel.grid(img, x, DECK - 6, "ccc\n.s.\nCCc\nCcc\nCcc\nCcc", {"c": coat[1], "C": coat[3], "s": RAMP["skin_tan"][1]})
    return img


def rigging() -> np.ndarray:
    img = pixel.new(W, H)
    tops = [(cx, top - 8) for cx, _, top in SAILS]
    for a, b in (((12, DECK), tops[0]), (tops[0], tops[1]), (tops[1], tops[2]), (tops[2], (190, 60)), (tops[2], (214, 60))):
        pixel.paint(img, F.stroke(a, b), IRON[1])
    return img


def lantern(x: int, y: int, level: int | None) -> np.ndarray:
    """An iron cage full of spikes. `level` is how bright it is; without one it is out."""
    glass = {"R": IRON[1], "r": IRON[2]} if level is None else {"R": RED[2 + (level > 1)], "r": RED[3 + (level > 0)]}
    img = pixel.new(W, H)
    pixel.grid(img, x - 5, y - 7, LANTERN, glass | {"k": IRON[2], "m": IRON[4]})
    return pixel.outline(img, {}, IRON[0]) if y > 8 else img


def reddened(img: np.ndarray, iron: np.ndarray, x: int, y: int, reach: float) -> None:
    """The light of a lamp on the iron below it, in two flat steps."""
    far = steady.hypot(XX - x, (YY - y) * 1.15)
    for step, share in ((1.0, 0.16), (0.6, 0.2)):
        here = iron & (far < reach * step)
        red = np.array(pixel.rgb(RED[2]), float)
        mixed = img[..., :3].astype(float) * (1 - share) + red * share
        img[..., :3][here] = np.floor(mixed[here] + 0.5).astype(np.uint8)


def water(i: int, lit: bool) -> np.ndarray:
    """What the sea shows of her: broken lines, and under each lamp a few red ones."""
    img = pixel.new(W, H)
    for y in range(WATER + 1, H):
        k = y - WATER
        for x in range(4 + k, 220 - k):
            if (x // 3 * 7 + y * 5 + i * 3) % (7 + k) < 6 - k // 2:
                pixel.put(img, x, y, IRON[0] if k > 2 else IRON[1])
    if lit:
        for x, _ in (*STERN_LAMPS, BOW_LAMP):
            for y in range(WATER + 1, H):
                half = (3, 1, 2, 3, 0, 2, 1, 1)[(y + i) % 8]
                pixel.rect(img, x - half + (y + i) % 3 - 1, y, half * 2 + 1, 1, RED[2] if y < WATER + 5 else RED[1])
    foam = RAMP["star_deep"]
    for x in range(1, 222):
        if (x * 5 + i * 4) % 13 < 8:
            pixel.put(img, x, WATER + 1, foam[4] if x < 16 else foam[3])
    return img


def ship(level: int | None) -> np.ndarray:
    img = pixel.new(W, H)
    pixel.over(img, rigging())
    for sail in SAILS:
        pixel.over(img, shutters(*sail))
    pixel.over(img, maker_mark(100, 44))
    pixel.over(img, crew())
    for x, y in (*STERN_LAMPS, BOW_LAMP):  # posts of the lamps
        base = DECK if x < 170 else 74 if x < 190 else 60
        pixel.rect(img, x, y + 5, 1, base - y - 5, IRON[3])
        pixel.rect(img, x + 1, y + 5, 1, base - y - 5, IRON[1])
    wall = hull()
    pixel.over(img, wall)
    # Ports: shut, with a line of light below each lid.
    for x, y in [(x, y) for y in (103, 112) for x in PORTS]:
        pixel.grid(img, x, y, "HHHH\nhmmk\nhmmk\nllll", {"H": IRON[4], "h": IRON[3], "m": IRON[2], "k": IRON[0], "l": IRON[0] if level is None else RED[1 + (level > 0)]})
    for y in (66, 82):  # slits in the after part
        for x in range(196 if y == 66 else 176, 217, 5):
            pixel.rect(img, x, y, 2, 2, IRON[0] if level is None else RED[2 if level else 1])
    if level is not None:
        for x, y in (*STERN_LAMPS, BOW_LAMP):
            reddened(img, wall[..., 3] > 0, x, y, 19 + level * 2)
    for x, y in (*STERN_LAMPS, BOW_LAMP):
        pixel.over(img, lantern(x, y, level))
    return img


def picture(state: str, i: int) -> np.ndarray:
    level = BREATH[i]
    if state != "far":
        out = water(i, state == "near")
        pixel.over(out, ship(level if state == "near" else None))
        return out
    shape = ship(None)[..., 3] > 0
    out = pixel.new(W, H)
    pixel.paint(out, water(i, False)[..., 3] > 0, IRON[0])
    pixel.paint(out, shape, IRON[0])
    pixel.paint(out, shape & ~pixel.shift(shape, 0, 1) & (YY > 50), IRON[1])
    x, y = STERN_LAMPS[1]
    glass = lantern(x, y, level)
    red = np.zeros((H, W), bool)
    for shade in RED[2:]:
        red |= (glass[..., :3] == pixel.rgb(shade)).all(axis=2) & (glass[..., 3] > 0)
    out[red] = glass[red]
    for k in range(WATER + 2, H, 2):  # and one red line on the water
        half = (1, 2, 1, 0)[(k // 2 + i) % 4]
        pixel.rect(out, x - half, k, half * 2 + 1, 1, RED[1])
    return out


def main() -> None:
    states = ("far", "near", "dark")
    pixel.save(pixel.sheet([[picture(state, i) for i in range(4)] for state in states], 4), "props/iron_vow.png")
    (pixel.ASSETS / "props/iron_vow.json").write_text(json.dumps({"frame": [W, H], "states": list(states), "glow": True}) + "\n")


if __name__ == "__main__":
    main()
