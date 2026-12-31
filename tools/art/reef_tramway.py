"""The tram between the two cities: a slender viaduct of its own beside the Causeway, wires, cyan lights, the hovering
tram and its two stops, and the crystal lamps of the road. Used by make_tiles_crownhaven.py.

A lamp stands on a post of the balustrade, so its foot is 23 pixels above the lower edge of its picture.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from reef_ground import DEEP_SEA, LAGOON, STONE
from reef_wreck import BLUE, BRASS, DARK
from shipwright import GULL_SIT, Yard, ground_shadow, gull

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
CRYSTAL, GLASS, SLATE = RAMP["crystal"], RAMP["dome_glass"], RAMP["slate"]
PAINT = [mix(GLASS[0], DARK, 0.45), GLASS[0], mix(GLASS[0], GLASS[1], 0.55), GLASS[1]]  # the green of the tram
WARM = ["#8a5a2c", "#f0b553", "#ffe09a", "#fff6d2"]
WIRE = mix(SLATE[0], DEEP_SEA[1], 0.25)


# The line --------------------------------------------------------------------------------------------

def tram_line(lit: bool) -> np.ndarray:
    """Eight tiles of the line with a pylon in the middle: a thin beam on slender arches, a mast that carries the wires,
    and a light in the beam at every second step."""
    w, h = 128, 64
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    # Wires: the upper one sags between the masts, the lower one is straight, and short ones hold it.
    for x in range(w):
        reach = abs(x + 0.5 - 64) / 64
        sag = 1 + round(5 * (1 - (1 - reach) * (1 - reach)))
        pixel.put(img, x, sag, WIRE)
        pixel.put(img, x, 9, WIRE)
        if x % 16 == 8:
            for y in range(sag, 9):
                pixel.put(img, x, y, WIRE)
    # Slender arches under the beam.
    far = np.abs(xx + 0.5 - 64)
    slope = np.clip(1 - far / 62, 0, 1)
    line = 47 + 22 * slope * slope
    rib = (yy >= line) & (yy < line + 3) & (yy > 45)
    step = np.floor(far).astype(int) % 11
    posts = (yy > 45) & (yy < line) & (step < 2) & (far > 7)
    pixel.paint(img, posts, STONE[1])
    pixel.paint(img, posts & (step == np.where(xx > 64, 0, 1)), STONE[2])
    pixel.paint(img, rib, STONE[2])
    pixel.paint(img, rib & (yy < line + 1), STONE[4])
    pixel.paint(img, rib & (yy >= line + 2), STONE[0])
    # The far track, and the walk between the two.
    for y, shade in ((35, STONE[0]), (36, STONE[4]), (37, BRASS[2]), (38, STONE[1]), (39, STONE[3]), (40, STONE[3])):
        pixel.rect(img, 0, y, w, 1, shade)
    for x in range(0, w, 8):
        pixel.rect(img, x, 39, 1, 2, STONE[1])
    # The mast between the tracks.
    for x, shade in ((61, BRASS[0]), (62, BRASS[3]), (63, BRASS[2]), (64, BRASS[1]), (65, BRASS[0])):
        pixel.rect(img, x, 3, 1, 40, shade)
    for y in (16, 30):
        pixel.rect(img, 60, y, 7, 3, BRASS[1])
        pixel.rect(img, 60, y, 7, 1, BRASS[4])
        pixel.rect(img, 60, y + 3, 7, 1, BRASS[0])
    pixel.grid(img, 57, 0, "..kkkkkkkk..\nkyyyyyyyyyyk\n.kkk.yo.kkk.\nky..kyok..yk\n.kyk.kk.kyk.", {"k": BRASS[0], "y": BRASS[3], "o": BRASS[2]})
    # The pylon and the beam.
    for x in range(56, 72):
        shade = STONE[4] if x < 59 else STONE[3] if x < 62 else STONE[2] if x < 67 else STONE[1]
        pixel.rect(img, x, 48, 1, 16, shade)
    for x in (55, 72):
        pixel.rect(img, x, 48, 1, 16, STONE[0])
    pixel.rect(img, 62, 50, 4, 14, STONE[1])
    pixel.rect(img, 62, 50, 1, 14, STONE[0])
    for y, tall, shade in ((41, 1, STONE[0]), (42, 1, STONE[4]), (43, 1, BRASS[2]), (44, 2, STONE[2]), (46, 1, STONE[1]), (47, 1, STONE[0])):
        pixel.rect(img, 0, y, w, tall, shade)
    for x in range(8, w, 16):
        pixel.rect(img, x - 2, 43, 4, 3, BRASS[0])
        pixel.rect(img, x - 1, 44, 2, 1, CRYSTAL[2] if lit else CRYSTAL[0])
    pixel.rect(img, 53, 47, 22, 2, STONE[3])
    pixel.rect(img, 53, 49, 22, 1, STONE[0])
    return img


def line_light(frame: int) -> np.ndarray:
    """The lights of the beam. Every other one is brighter, and then the others are."""
    img = pixel.new(128, 64)
    for i, x in enumerate(range(8, 128, 16)):
        bright = (i + frame) % 2 == 0
        pixel.rect(img, x - 1, 44, 2, 1, CRYSTAL[4] if bright else CRYSTAL[2])
        if bright:
            for dx, dy in ((-3, 0), (2, 0), (-1, -1), (0, -1), (-1, 1), (0, 1)):
                pixel.put(img, x + dx, 44 + dy, CRYSTAL[2])
    return img


# The tram --------------------------------------------------------------------------------------------

LEFT, RIGHT = 5, 91  # the ends of the cabin


def _cabin(y: int, lit: bool) -> np.ndarray:
    """The cabin with its roof at the row `y`."""
    img = pixel.new(96, 48)
    # Roof: a long shallow curve with a row of little skylights.
    for i, (inset, shade) in enumerate(((14, PAINT[3]), (6, PAINT[3]), (3, PAINT[2]), (1, PAINT[2]), (0, PAINT[1]))):
        pixel.rect(img, LEFT + inset, y + i, RIGHT - LEFT - 2 * inset, 1, shade)
    for x in range(LEFT + 12, RIGHT - 14, 9):
        pixel.rect(img, x, y + 1, 5, 2, CRYSTAL[1] if lit else CRYSTAL[0])
        pixel.put(img, x, y + 1, CRYSTAL[3] if lit else CRYSTAL[1])
    pixel.rect(img, LEFT - 1, y + 5, RIGHT - LEFT + 2, 1, BRASS[3])
    pixel.rect(img, LEFT - 1, y + 6, RIGHT - LEFT + 2, 1, BRASS[1])
    body = pixel.new(96, 48)
    for at, tall, shade in ((7, 17, PAINT[1]), (18, 1, BRASS[3]), (19, 4, PAINT[2]), (23, 1, BRASS[2]), (24, 1, BRASS[0])):
        pixel.rect(body, LEFT, y + at, RIGHT - LEFT, tall, shade)
    pixel.rect(body, LEFT, y + 19, 40, 1, PAINT[3])
    for x, n in ((LEFT, 2), (LEFT + 1, 1), (RIGHT - 1, 2), (RIGHT - 2, 1)):  # round corners below
        for k in range(n):
            body[y + 24 - k, x] = 0
    pixel.over(img, body)
    # Windows with round heads. The middle one is the door.
    glass = (WARM[1], WARM[2], WARM[3]) if lit else (mix(SLATE[1], GLASS[0], 0.5), mix(SLATE[2], GLASS[1], 0.4), SLATE[3])
    for i in range(9):
        x = LEFT + 4 + i * 9
        if i == 4:
            pixel.rect(img, x - 1, y + 7, 9, 17, BRASS[1])
            pixel.rect(img, x, y + 8, 7, 16, PAINT[2])
            pixel.rect(img, x + 3, y + 8, 1, 16, BRASS[0])
            pixel.rect(img, x + 1, y + 9, 2, 7, glass[1])
            pixel.rect(img, x + 4, y + 9, 2, 7, glass[0])
            continue
        pixel.rect(img, x - 1, y + 8, 8, 9, BRASS[2])
        pixel.rect(img, x, y + 9, 6, 8, glass[0])
        pixel.rect(img, x, y + 9, 3, 6, glass[1])
        pixel.put(img, x + 1, y + 10, glass[2])
        for cx, shade, down in ((x - 1, PAINT[1], 8), (x + 6, PAINT[1], 8), (x, BRASS[2], 9), (x + 5, BRASS[2], 9)):
            pixel.put(img, cx, y + down, shade)
    if lit:  # people on their way
        for x, hair, coat in ((LEFT + 14, "#3a2430", BLUE[2]), (LEFT + 23, "#a5652f", "#d8486f"), (LEFT + 59, "#5b3a2c", GLASS[2]), (LEFT + 77, "#7d7f92", BLUE[3])):
            pixel.grid(img, x, y + 11, ".hh.\nhsss\n.ss.\ncccc\ncccc\ncccc", {"h": hair, "s": "#e0a57c", "c": coat})
    else:  # nobody on board, only a card in the window
        pixel.grid(img, LEFT + 59, y + 11, "wwwww\nwbbbw\nwwwww\nwbbww\nwwwww", {"w": "#f6e8c8", "b": "#8a5a2c"})
    # Lamps at both ends, and both signs on the side: it belongs to two cities.
    for x in (LEFT - 1, RIGHT - 1):
        pixel.rect(img, x, y + 18, 2, 3, BRASS[3])
        pixel.rect(img, x, y + 19, 2, 1, WARM[3] if lit else BRASS[1])
    pixel.grid(img, LEFT + 15, y + 19, "y.y.y\n.yyy.\ny.y.y\n.yyy.", {"y": BRASS[4]})
    pixel.grid(img, RIGHT - 20, y + 19, "yyyyy\n.y.y.\n.y.y.\nyyyyy", {"y": BRASS[4]})
    # What keeps it up: three brass shells under the floor.
    for x in (LEFT + 8, 43, RIGHT - 19):
        pixel.rect(img, x, y + 25, 11, 1, BRASS[2])
        pixel.rect(img, x + 1, y + 26, 9, 1, CRYSTAL[2] if lit else BRASS[0])
    return img


def _low(img: np.ndarray) -> np.ndarray:
    """The near track lies a row before the wires, so the picture goes on for a tile below the tram."""
    return np.vstack([img, pixel.new(img.shape[1], 16)])


def _far(img: np.ndarray) -> np.ndarray:
    """The same on the far track, six pixels farther up."""
    return np.vstack([img[6:], pixel.new(img.shape[1], 6)])


def tram(state: str, frame: int = 0) -> np.ndarray:
    """The tram of the Causeway, dark green and brass. It has no wheels. `stuck` it sits on its beam with dark windows and
    its bow folded down, and a gull has moved in."""
    runs = state == "run"
    out = pixel.outline(_cabin(12 if runs else 14, runs), LINE, PAINT[0])
    if runs:
        for a, b in (((40, 11), (47, 9)), ((56, 11), (49, 9))):
            for k in range(8):
                pixel.put(out, round(a[0] + (b[0] - a[0]) * k / 7), round(a[1] + (b[1] - a[1]) * k / 7), BRASS[2])
        pixel.rect(out, 42, 9, 13, 1, BRASS[3])
        for y in range(40, 43):
            for x in range(14, 84):
                if (x * 3 + y * 5 + frame * 4) % 9 < 4 - (y - 40):
                    pixel.put(out, x, y, CRYSTAL[2])
        return out
    pixel.rect(out, 38, 12, 24, 1, BRASS[2])
    pixel.rect(out, 60, 11, 5, 1, BRASS[3])
    pixel.over(out, gull(GULL_SIT[1]), 17, -2)
    return out


def tram_light(frame: int) -> np.ndarray:
    """Its windows, its lamps, and the cold light it rides on."""
    whole = tram("run", frame)
    img = pixel.new(96, 48)
    warm = {pixel.rgb(shade) for shade in WARM[1:]}
    for y in range(21, 30):
        for x in range(96):
            if whole[y, x, 3] and tuple(int(v) for v in whole[y, x, :3]) in warm:
                img[y, x] = whole[y, x]
    for left in (13, 43, 72):
        pixel.rect(img, left + 1, 38, 9, 1, CRYSTAL[4] if frame else CRYSTAL[3])
        for x in range(left - 4, left + 15):
            for y in (39, 40, 41):
                if (x + y + frame) % 2 == 0 and abs(x - left - 5) < 12 - (y - 38) * 2:
                    pixel.put(img, x, y, CRYSTAL[2])
    for x in (LEFT - 1, RIGHT - 1):
        pixel.rect(img, x, 31, 2, 1, WARM[3])
        for dx, dy in ((-2, 0), (3, 0), (0, -2), (1, 2)):
            pixel.put(img, x + dx, 31 + dy, WARM[1])
    return img


# Lamps -----------------------------------------------------------------------------------------------

SHARD = """
.....a.....
....aab....
....aWb....
...aaWbb...
...aWWbb...
.d.aWabbe..
.daaWabbee.
.ddaaabbee.
.ddaaabbee.
.ddaaabbee.
..daaabbe..
..daaabbe..
...aaabb...
...aaabb...
....abb....
"""
_ROWS = SHARD.strip("\n").split("\n")
TALL_SHARD = "\n".join(_ROWS[:7] + _ROWS[7:9] * 3 + _ROWS[9:11] * 2 + _ROWS[11:])


def _shard_ink(lit: bool) -> dict[str, str]:
    c = CRYSTAL
    if lit:
        return {"a": c[3], "b": c[2], "W": c[4], "d": c[2], "e": mix(c[1], c[2], 0.5)}
    return {"a": mix(c[1], SLATE[2], 0.45), "b": mix(c[0], SLATE[1], 0.35), "W": mix(c[2], SLATE[3], 0.5), "d": mix(c[1], SLATE[1], 0.5), "e": c[0]}


def _halo(img: np.ndarray, cx: int, cy: int, r: float, frame: int) -> None:
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    near, edge = r * (0.66 if frame else 0.72), r * (0.92 if frame else 1.0)
    spark = ((xx + yy) % 4 == 0) & ((xx - yy) % 4 == 0) & (img[..., 3] == 0)
    pixel.paint(img, spark & (far < near), CRYSTAL[2])
    pixel.paint(img, spark & (far >= near) & (far < edge) & ((xx + yy) % 8 == 0), CRYSTAL[2])


def crystal_lamp(lit: bool) -> np.ndarray:
    """A shard of crystal in a brass cup, on the post of a balustrade."""
    f = Yard(2, 4)
    foot = f.grid("....yyY....\n...yyyYo...\n.....y.....\n....yyo....\n...yyyoo...", {"y": BRASS[3], "Y": BRASS[4], "o": BRASS[1]}, 10, 37)
    cup = f.grid("y.........o\nyy.......oo\n.yyyYyyooo.\n..yyyyooo..\n....yyo....", {"y": BRASS[2], "Y": BRASS[4], "o": BRASS[1]}, 11, 32)
    return pixel.stack([foot, f.grid(SHARD, _shard_ink(lit), 11, 19), cup], LINE)


def crystal_lamp_light(frame: int) -> np.ndarray:
    img = pixel.new(32, 64)
    pixel.grid(img, 11, 19, SHARD, _shard_ink(True))
    img[32:] = 0
    _halo(img, 16, 26, 15, frame)
    return img


def beacon(lit: bool) -> np.ndarray:
    """A lamp as tall as two people: a shard in a crown of brass on a white pillar with old signs in it."""
    f = Yard(2, 5)
    pillar = pixel.new(32, 80)
    for x in range(9, 23):
        shade = STONE[4] if x < 11 else STONE[3] if x < 14 else STONE[2] if x < 19 else STONE[1]
        pixel.rect(pillar, x, 36, 1, 38, shade)
    pixel.rect(pillar, 13, 42, 6, 24, STONE[1])
    pixel.rect(pillar, 14, 43, 5, 23, STONE[2])
    signs = ("yy.\n.y.\n.yy", "y.y\n.y.\ny.y", ".y.\nyyy\n.y.", "yyy\ny..\nyy.")
    for i in range(4):
        pixel.grid(pillar, 15, 45 + i * 5, signs[i], {"y": mix(LAGOON[0], STONE[0], 0.4)})
    for x, y, w, h, shade in ((7, 72, 18, 5, STONE[2]), (7, 72, 18, 1, STONE[4]), (21, 73, 4, 4, STONE[1]), (7, 33, 18, 3, STONE[3]), (7, 33, 18, 1, STONE[4]), (20, 34, 5, 2, STONE[1])):
        pixel.rect(pillar, x, y, w, h, shade)
    cup = f.grid("y.....y.....o\nyy...yYy...oo\n.yy.yyYyy.oo.\n.yyyyyYyyooo.\n..yyyyyyoooo.\n...yyyyyooo..", {"y": BRASS[2], "Y": BRASS[4], "o": BRASS[1]}, 9, 27)
    shard = f.grid(TALL_SHARD, _shard_ink(lit), 10, 8)
    return ground_shadow(pixel.stack([f.layer(pillar), shard, cup], LINE), 18, 77, 13, 2.4)


def beacon_light(frame: int) -> np.ndarray:
    img = pixel.new(32, 80)
    pixel.grid(img, 10, 8, TALL_SHARD, _shard_ink(True))
    img[27:] = 0
    _halo(img, 16, 18, 16, frame)
    return img


# Stops -----------------------------------------------------------------------------------------------

def tram_stop(kings: bool) -> np.ndarray:
    """A stop sign on a brass post. The cities agree on the picture of the tram, not on the color of the sign."""
    f = Yard(2, 3)
    c = BLUE if kings else GLASS
    post = f.limb([(16, 45), (16, 6)], [2.6, 2.6], "crown_brass")
    foot = f.limb([(12.5, 45), (19.5, 45)], [3, 3], "crown_brass")
    face = pixel.new(32, 48)
    if kings:  # a shield
        for y, inset in enumerate((2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 4, 6)):
            pixel.rect(face, 7 + inset, 7 + y, 18 - 2 * inset, 1, c[2])
            pixel.put(face, 7 + inset, 7 + y, c[3])
            pixel.put(face, 24 - inset, 7 + y, c[1])
    else:  # a ring
        disc = pixel.disc(32, 48, 16, 14.5, 8.6)
        pixel.paint(face, disc, c[1])
        pixel.paint(face, disc & ~pixel.disc(32, 48, 16.8, 15.3, 8.0), c[3])
        pixel.paint(face, disc & ~pixel.disc(32, 48, 15.2, 13.7, 8.0), c[0])
    pixel.grid(face, 10, 9, "....w.......\n..wwwwwwww..\n.wkwkwwkwkw.\n.wkwkwwkwkw.\n.wwwwwwwwww.\n..y..yy..y..", {"w": "#fffaf0", "k": c[1] if kings else c[0], "y": CRYSTAL[2]})
    pixel.grid(face, 14, 16 if kings else 17, "y.y.\nyyy.\n.y.." if kings else "yyy\n.y.\nyyy", {"y": BRASS[3]})
    knob = f.limb([(16, 4)], [4], "crown_brass")
    return ground_shadow(pixel.stack([post, foot, knob, f.layer(face)], LINE), 18, 45.6, 7, 1.6)


def add_to(page) -> None:
    page.thing("tram_line", [[tram_line(False)], [tram_line(True)]], ["dark", "lit"])
    page.light("tram_line_light", [[line_light(f) for f in range(2)]])
    page.thing("tram", [[_low(tram("run", f)) for f in range(2)], [_low(tram("stuck"))] * 2], ["run", "stuck"])
    page.light("tram_light", [[_low(tram_light(f)) for f in range(2)]])
    page.thing("tram_far", [[_far(tram("run", f)) for f in range(2)]])
    page.light("tram_far_light", [[_far(tram_light(f)) for f in range(2)]])
    page.thing("crystal_lamp", [[crystal_lamp(False)], [crystal_lamp(True)]], ["dark", "lit"])
    page.light("crystal_lamp_light", [[crystal_lamp_light(f) for f in range(2)]])
    page.thing("beacon_lamp", [[beacon(False)], [beacon(True)]], ["dark", "lit"])
    page.light("beacon_lamp_light", [[beacon_light(f) for f in range(2)]])
    page.thing("tram_stop", tram_stop(True))
    page.thing("tram_stop_b", tram_stop(False))
