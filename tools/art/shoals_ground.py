"""The ground of the Starlight Shoals outdoors: water like a mirror over white sand, the blue channels between, the sea
far below the relay towers, driftwood decks, old coral rock, and the glass-smooth floor and walls of the grotto.
Used by make_tiles_shoals.py.
"""

from __future__ import annotations

import numpy as np

import ground
import palette
import pixel
import tiles
from shipwright import chance
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
MIRROR, LAGOON, DEEP, SAND, WOOD, IRON = (RAMP[n] for n in (
    "star_shallow", "star_lagoon", "star_deep", "star_sand", "star_driftwood", "relay_iron"))
ROCK, GLASS, TOP, FLOOR, POOL = (RAMP[n] for n in ("flats_rock", "glass_coral", "grotto_top", "grotto_floor", "grotto_pool"))
SEA = mix(LAGOON[0], DEEP[3], 0.5)  # the channels, and what lies far below a tower
SEA_LOW, SEA_LIT = mix(SEA, DEEP[2], 0.5), mix(SEA, LAGOON[1], 0.55)
FOUR = range(4)


# Water ---------------------------------------------------------------------------------------------
# The mirror of the Star Flats is so still that one sees the ripples of the sand through it. Only a few long lines of
# light move, and they move slowly. A ripple is x, y and which shape, a glint is x, y, length and phase.

BENDS = ((0, 0, 1, 1, 1, 0, 0), (1, 0, 0, 0, 1), (0, 1, 1, 2, 2, 1, 1, 0), (0, 0, 0, 1, 1))
RIPPLES = (((1, 3, 0), (9, 6, 1), (4, 10, 2), (13, 13, 3)), ((6, 2, 2), (0, 7, 1), (10, 11, 0)),
           ((11, 3, 0), (3, 6, 3), (7, 9, 1), (0, 13, 2)), ((2, 5, 2), (12, 8, 1), (5, 13, 0)))
GLINTS = (((3, 6, 7, 0),), ((9, 4, 6, 1), (2, 13, 5, 3)), (), ((8, 11, 8, 2),))


def mirror(look: int, frame: int) -> np.ndarray:
    """Ankle-deep and clear: people walk here, and at night they walk on the sky."""
    img = ground.flat(MIRROR[2])
    soft, low = mix(MIRROR[2], MIRROR[3], 0.42), mix(MIRROR[2], MIRROR[1], 0.16)
    for x, y, which in RIPPLES[look]:
        for i, dy in enumerate(BENDS[which]):
            pixel.put(img, (x + i) % T, (y + dy) % T, soft)
            if 0 < i < len(BENDS[which]) - 1:
                pixel.put(img, (x + i) % T, (y + dy + 1) % T, low)
    for x, y, long, phase in GLINTS[look]:
        step = (frame + phase) % 4
        n, at = long - (0, 2, 4, 2)[step], x + (0, 1, 2, 1)[step]
        for i in range(n):
            pixel.put(img, (at + i) % T, y, MIRROR[3])
        if step == 0:
            pixel.put(img, (at + n // 2) % T, y, MIRROR[4])
    return img


def channel(look: int, frame: int) -> np.ndarray:
    """Deep water between the shallows. A long, lazy swell goes over it."""
    img = ground.flat(SEA)
    for x, y, n in (((2, 4, 9), (11, 12, 5)), ((7, 8, 7),), ((0, 13, 6), (9, 3, 6)), ((4, 10, 10),))[look]:
        for i in range(n):
            pixel.put(img, (x + i + frame // 2) % T, y, SEA_LOW)
    for x, y, n, phase in (((9, 7, 5, 0),), ((2, 2, 6, 2), (12, 13, 4, 1)), ((5, 9, 5, 3),), ((11, 5, 4, 1), (1, 14, 5, 2)))[look]:
        step = (frame + phase) % 4
        for i in range(n - (0, 1, 2, 1)[step]):
            pixel.put(img, (x + i + (0, 1, 1, 0)[step]) % T, y, SEA_LIT)
    return img


FAR_WAVES = (((1, 2), (6, 5), (12, 3), (3, 9), (9, 11), (14, 14), (5, 14)), ((3, 1), (10, 4), (1, 7), (7, 9), (13, 9), (4, 13), (11, 14)),
             ((7, 2), (13, 6), (2, 4), (5, 8), (11, 11), (0, 12), (8, 14)), ((0, 1), (5, 3), (11, 2), (8, 7), (2, 9), (14, 11), (6, 12)))


def far_below(look: int, frame: int) -> np.ndarray:
    """The same sea from the height of a tower: its waves are small and many."""
    img = ground.flat(SEA)
    for i, (x, y) in enumerate(FAR_WAVES[look]):
        step = (frame + i + look) % 4
        if step == 3:
            continue
        for k in range((2, 3, 2)[step]):
            pixel.put(img, (x + k) % T, y, SEA_LIT if i % 2 else mix(SEA_LIT, SEA, 0.45))
            pixel.put(img, (x + k + 1) % T, (y + 1) % T, SEA_LOW)
    return img


def still(look: int, frame: int) -> np.ndarray:
    """A pool in the grotto: dark water in which colored light swims."""
    img = ground.flat(POOL[2])
    low, lit = mix(POOL[2], POOL[1], 0.55), mix(POOL[2], POOL[3], 0.6)
    for x, y, n in (((2, 5, 8), (9, 12, 6)), ((6, 9, 9),), ((0, 2, 7), (8, 13, 7)), ((3, 7, 8),))[look]:
        for i in range(n):
            pixel.put(img, (x + i) % T, (y + BENDS[2][i % 8] // 2) % T, low)
    colors = (RAMP["bottle_green"][2], RAMP["bottle_amber"][3], RAMP["bottle_rose"][2], RAMP["bottle_blue"][3])
    for x, y, n, phase in (((10, 3, 5, 0), (1, 10, 4, 2)), ((3, 4, 5, 1),), ((11, 7, 4, 3), (4, 10, 5, 1)), ((9, 13, 5, 2), (0, 2, 4, 0)))[look]:
        step = (frame + phase) % 4
        for i in range(n - (0, 1, 2, 1)[step]):
            pixel.put(img, (x + i + (0, 1, 1, 0)[step]) % T, y, lit)
        if step == look and look != 1:
            pixel.put(img, (x + 2) % T, y, colors[look])
            pixel.put(img, (x + 3) % T, y, colors[look])
    return img


SHALLOW, CHANNEL, BELOW, STILL = ([[draw(look, f) for f in FOUR] for look in FOUR] for draw in (mirror, channel, far_below, still))
# What lies under an edge has almost no marks: edges repeat side by side.
CALM_SHALLOW = [ground.flat(MIRROR[2]) for _ in FOUR]
CALM_SEA = [ground.flat(SEA) for _ in FOUR]
CALM_POOL = [ground.flat(POOL[2]) for _ in FOUR]
for _f in FOUR:
    for _i, _d in enumerate(BENDS[1]):
        pixel.put(CALM_SHALLOW[_f], 5 + _i, 8 + _d, mix(MIRROR[2], MIRROR[3], 0.42))
WATER = {"shallow": CALM_SHALLOW, "deep": CALM_SEA, "pool": CALM_POOL}


# Sand and floor --------------------------------------------------------------------------------------

DAMP, WET = mix(SAND[2], SAND[1], 0.42), mix(SAND[1], MIRROR[2], 0.3)


def _sand(marks: list[tuple[int, int, str]], extra: dict[str, str] | None = None) -> np.ndarray:
    ink = {"s": mix(SAND[2], SAND[1], 0.34), "d": mix(SAND[2], SAND[1], 0.7), "l": SAND[4]}
    return ground.marked("star_sand", 2, marks, ink | (extra or {}))


COMB = "..ssss..\nss....ss\n...lll.."
SANDS = [
    _sand([(2, 4, COMB), (11, 11, "s"), (4, 13, "ll")]),
    _sand([(6, 9, COMB), (3, 3, "s"), (12, 4, "ss")]),
    _sand([(9, 2, "s"), (3, 7, "ll"), (11, 12, COMB)]),
    _sand([(5, 6, ".w.\nwpw\n.ds"), (12, 12, "s"), (2, 12, "ss")], {"w": SAND[4], "p": RAMP["star_coral"][3]}),
    _sand([(9, 5, "v.\n.d"), (3, 11, "t\nd"), (13, 12, "ll"), (4, 3, "s")], {"v": RAMP["star_violet"][2], "t": RAMP["star_coral"][3]}),
]
CALM_SAND = _sand([(3, 5, "s"), (11, 11, "l")])


def _floor(marks: list[tuple[int, int, str]], extra: dict[str, str] | None = None) -> np.ndarray:
    ink = {"s": mix(FLOOR[2], FLOOR[1], 0.35), "d": mix(FLOOR[2], FLOOR[1], 0.75), "l": mix(FLOOR[2], FLOOR[3], 0.55), "w": FLOOR[4]}
    return ground.marked("grotto_floor", 2, marks, ink | (extra or {}))


# The tide has polished it for so long that it shines: long soft reflections, and grains of ground glass.
SHINE = "..lllll.\nllwl....\n.lll...."
FLOORS = [
    _floor([(3, 4, SHINE), (11, 12, "ss")]),
    _floor([(9, 9, "sss..\n...ss"), (4, 13, "g"), (12, 3, "l")], {"g": RAMP["bottle_green"][2]}),
    _floor([(6, 10, SHINE), (3, 3, "s")]),
    _floor([(2, 6, "ss"), (9, 3, "b.\n.d"), (12, 12, "ll")], {"b": RAMP["bottle_blue"][3]}),
    _floor([(5, 5, "..ss\nss.."), (11, 10, "a"), (2, 12, "l")], {"a": RAMP["bottle_amber"][3]}),
    _floor([(8, 2, SHINE), (4, 11, "r.\n.d"), (13, 13, "s")], {"r": RAMP["bottle_rose"][3]}),
    _floor([(3, 9, "s"), (11, 6, "ss\n.s")]),
]
CALM_FLOOR = _floor([(4, 5, "s"), (11, 11, "l")])


# Driftwood -------------------------------------------------------------------------------------------

def planks(look: int) -> np.ndarray:
    """Boards from every wreck there ever was: no two have the same color, and all have gone silver."""
    img = ground.flat(WOOD[2])
    for row in range(4):
        y = row * 4
        tone = (mix(WOOD[2], WOOD[3], 0.45), WOOD[3], WOOD[2], mix(WOOD[2], WOOD[3], 0.75))[(row * 3 + look * 2) % 4]
        if (row + look * 3) % 9 == 4:  # once it was a painted boat
            tone = mix(tone, RAMP["star_sail_pink" if look % 2 else "star_lagoon"][2], 0.32)
        pixel.rect(img, 0, y, T, 3, tone)
        pixel.rect(img, 0, y, T, 1, mix(tone, WOOD[4], 0.55))
        pixel.rect(img, 0, y + 3, T, 1, WOOD[0])
        grain = int(chance(row, look, 5)) % 11
        pixel.rect(img, grain, y + 1, 5, 1, mix(tone, WOOD[1], 0.35))
        pixel.rect(img, (grain + 8) % 13, y + 2, 3, 1, mix(tone, WOOD[1], 0.35))
        for x in (3, 12):
            pixel.put(img, x, y + 1, WOOD[1])
        if (row + look) % 3 == 0:
            pixel.rect(img, (grain + 5) % 10 + 3, y, 1, 3, WOOD[1])
    return img


def steps(look: int) -> np.ndarray:
    """Broad driftwood steps with sand on them."""
    img = ground.flat(WOOD[3])
    for y in (0, 8):
        pixel.rect(img, 0, y, T, 5, WOOD[3])
        pixel.rect(img, 0, y, T, 1, WOOD[4])
        pixel.rect(img, (3 + y + look * 5) % 9, y + 2, 6, 1, mix(WOOD[2], WOOD[3], 0.4))
        pixel.rect(img, 0, y + 5, T, 2, WOOD[1])
        pixel.rect(img, 0, y + 7, T, 1, WOOD[0])
        for x in (2, 13):
            pixel.put(img, x, y + 6, WOOD[0])
    return img


def rungs() -> np.ndarray:
    """A ladder of driftwood rungs between iron stiles, with nothing behind it but the sea."""
    img = ground.flat(SEA)
    for y in (2, 6, 10, 14):
        pixel.rect(img, 3, y - 1, 10, 1, WOOD[4])
        pixel.rect(img, 3, y, 10, 1, WOOD[2])
        pixel.rect(img, 3, y + 1, 10, 1, DEEP[1])
    for x in (2, 12):
        for dx, shade in ((-1, 0), (0, 3), (1, 1), (2, 0)):
            pixel.rect(img, x + dx, 0, 1, T, IRON[shade])
    return img


# Rock and walls ----------------------------------------------------------------------------------------
# Coral that the tide has smoothed: folds like a curtain, each lit on its left side. `FOLDS` are the left borders of the
# folds; they are the same in every look, so that pieces of any width fit together.

FOLDS = (0, 5, 9, 14)
SWAY = (0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, -1, -1, 0, 0, 0)


def curtain(look: int, ramp: list[str], upper: bool) -> np.ndarray:
    img = ground.flat(ramp[2])
    for y in range(T):
        for k, start in enumerate(FOLDS):
            end = FOLDS[(k + 1) % 4] + (T if k == 3 else 0)
            bend = SWAY[(y + look * 4 + k * 3) % T] if k else 0
            for x in range(start + bend, end + 1):
                left, broad = x - start - bend, end - start
                shade = (ramp[3] if left < 1 else mix(ramp[2], ramp[3], 0.5) if left < broad * 0.45 else
                         ramp[2] if left < broad * 0.75 else mix(ramp[1], ramp[2], 0.45))
                pixel.put(img, x % T, y, ramp[1] if left >= broad - 1 else shade)
    # Where the light slides over a fold.
    for i in range(2):
        a = int(chance(i, look, 31 if upper else 33))
        x, y = FOLDS[a % 3] + 1 + (a // 8) % 2, 3 + (a // 3) % 7
        pixel.rect(img, x, y, 1, 4, ramp[4])
        pixel.put(img, x + 1, y + 1, ramp[4])
    return img


def rock_top(look: int) -> np.ndarray:
    soft, pale = mix(ROCK[2], ROCK[3], 0.4), mix(ROCK[3], ROCK[4], 0.6)
    marks = (((3, 4, ".aa.\na..a\n.aa."), (11, 11, "aa")), ((9, 3, "aaa\n.a."), (4, 11, "pp\np.")),
             ((10, 9, "a.a\n.a."), (3, 3, "ppp")), ((5, 7, ".aa\naa."), (12, 3, "p")))[look]
    img = ground.flat(ROCK[3])
    for x, y, rows in marks:
        ground.stamp(img, x, y, rows, {"a": soft, "p": pale})
    return img


TOPS = [rock_top(look) for look in FOUR]
FACES = [curtain(look, ROCK, True) for look in FOUR]
DARK = [ground.marked("grotto_top", 2, marks) for marks in (
    [(3, 4, "3.\n.3"), (11, 11, "11")], [(8, 3, "1"), (4, 11, "33\n..3")], [(11, 7, "3\n1"), (2, 13, "11")], [(6, 6, "11"), (13, 2, "3")])]


def cave_face(look: int, upper: bool) -> np.ndarray:
    """The wall of the grotto, two tiles high. Bottle light has colored some of its folds."""
    img = curtain(look, GLASS, upper)
    if look < 5:
        color = RAMP[("bottle_green", "bottle_amber", "bottle_rose", "bottle_blue", "bottle_violet")[look]][2]
        for y in range(2 if upper else 0, T if upper else 11):
            for x in range(T):
                at = (x + look * 3) % T
                if 4 <= at < 10 and ((x + y) % 2 == 0 or at in (6, 7)):
                    pixel.put(img, x, y, mix("#%02x%02x%02x" % tuple(int(v) for v in img[y, x, :3]), color, 0.42))
    if upper:
        pixel.rect(img, 0, 0, T, 1, GLASS[4])
        pixel.rect(img, 0, 1, T, 1, GLASS[3])
        pixel.rect(img, 0, 2, T, 1, GLASS[1])
        for x in ((3, 4, 11), (7, 13, 14), (2, 9), (5, 6, 12))[look % 4]:
            pixel.put(img, x, 0, GLASS[3])
    else:
        for x in range(T):
            foot = 12 + (0, 1, 1, 0, 0, 1, 2, 1, 0, 0, 1, 1, 2, 1, 1, 0)[(x + look * 5) % T]
            pixel.rect(img, x, foot, 1, T - foot, mix(GLASS[1], GLASS[0], 0.45))
        pixel.rect(img, 0, T - 1, T, 1, GLASS[0])
    return img


# Edges -----------------------------------------------------------------------------------------------

BEACH = Bank(4.6, [-v * 1.1 for v in ground.SMOOTH], 7)
SHELF = Bank(5.4, [0.1, 0.4, 0.7, 0.8, 0.8, 0.6, 0.3, 0.0, -0.3, -0.5, -0.7, -0.7, -0.6, -0.4, -0.2, 0.0], 8)
BASIN = Bank(3.2, [0.3, 0.9, 1.2, 1.1, 0.6, 0.0, -0.5, -0.8, -0.8, -0.4, 0.2, 0.7, 0.8, 0.4, 0.0, -0.1], 6)
RIM = Bank(2.4, [0.8, 1.2, 1.0, 0.3, -0.5, -0.9, -0.6, 0.1, 0.7, 0.9, 0.4, -0.3, -0.8, -0.8, -0.2, 0.4], 5)
FACE = Bank(1.6, [0.4, 0.6, 0.2, -0.3, -0.4, 0.0, 0.5, 0.3, -0.2, -0.5, -0.3, 0.2, 0.6, 0.4, -0.1, -0.2], 4)
EVEN = Bank(3.4, [0.0, 0.5, 0.9, 0.7, 0.1, -0.5, -0.8, -0.5, 0.0, 0.6, 0.8, 0.5, -0.1, -0.6, -0.7, -0.3], 5)


def _field(shape: tuple[int, ...]) -> np.ndarray:
    return np.mgrid[0:shape[0], 0:shape[1]]


def _lay(img: np.ndarray, where: np.ndarray, texture: np.ndarray) -> None:
    pixel.over(img, np.where(where[..., None], texture, 0).astype(np.uint8))


def _under(name: str, frame: int) -> np.ndarray:
    return wide(CALM_SAND if name == "sand" else WATER[name][frame])


def sand_by_water(water: str):
    """White sand that slips under the mirror so gently that only a thin line of light shows where."""
    lit = POOL if water == "pool" else MIRROR
    base = {"shallow": MIRROR[2], "deep": SEA, "pool": POOL[2]}[water]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = BEACH.distance(mask)
        yy, xx = _field(d.shape)
        line = (0.0, 0.7, 1.2, 0.6)[frame]
        img = wide(CALM_SAND)
        pixel.paint(img, (d < 4.4) & ((xx + yy) % 2 == 0), DAMP)
        pixel.paint(img, d < 3.4, DAMP)
        pixel.paint(img, d < line + 0.9, WET)
        sea = d < line
        _lay(img, sea, wide(WATER[water][frame]))
        for at, shade in ((-4.4, mix(base, lit[3], 0.35)), (-2.6, mix(base, lit[3], 0.8))):
            pixel.paint(img, sea & (d > at), shade)
            pixel.paint(img, sea & (d <= at) & (d > at - 1.0) & ((xx + yy * 2 + frame) % 4 < 2), shade)
        pixel.paint(img, sea & (d > line - 1.0), lit[4])
        pixel.paint(img, sea & (d > line - 1.0) & ((xx * 5 + yy * 3) % 11 == frame), lit[3])
        return img
    return paint


def shelf(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the white floor ends: turquoise, then blue, then nothing to stand on."""
    d = SHELF.distance(mask)
    yy, xx = _field(d.shape)
    img = wide(CALM_SEA[frame])
    bands = ((-4.4, mix(LAGOON[0], SEA, 0.4)), (-2.8, LAGOON[1]), (-0.8, mix(LAGOON[1], LAGOON[2], 0.8)), (0.8, mix(LAGOON[2], MIRROR[2], 0.55)))
    for i, (at, shade) in enumerate(bands):
        pixel.paint(img, d > at, shade)
        pixel.paint(img, (d > at - 1.0) & (d <= at) & ((xx + yy * 2 + i) % 4 < 2), shade)
    _lay(img, d > 2.0, wide(CALM_SHALLOW[frame]))
    pixel.paint(img, (d > 1.0) & (d <= 2.0) & ((xx + yy * 2) % 4 < 2), MIRROR[2])
    glint = (xx * 3 + yy * 5 + frame * 2) % 17
    pixel.paint(img, (d > 1.8) & (d < 2.8) & (glint < 5), MIRROR[3])
    return img


def deck_side(under: str):
    """A deck on posts in the water: board ends that nobody has sawn even, a front beam tied with rope, and what the
    still water makes of it."""
    shade = {"shallow": mix(MIRROR[2], MIRROR[0], 0.55), "deep": mix(SEA, DEEP[2], 0.8), "sand": mix(SAND[1], SAND[0], 0.35)}[under]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = _under(under, frame)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        ragged = np.array([0, 0, 0, 0, 2, 2, 2, 2, 1, 1, 1, 1, 2, 2, 2, 2])[yy % T]
        wood = np.ones(xx.shape, bool)
        if not mask & tiles.WEST:
            wood &= xx >= 1 + ragged
        if not mask & tiles.E:
            wood &= xx < 15 - (2 - ragged)
        if not mask & tiles.N:
            wood &= yy >= 1
        south = not mask & tiles.S
        if south:
            wood &= yy < 12
        pixel.paint(img, (pixel.shift(wood, 1, 1) | pixel.shift(wood, 2, 1) | pixel.shift(wood, 0, 2)) & ~wood, shade)
        if south and under != "sand":  # its image in the water
            pixel.paint(img, (yy >= 12) & ((xx * 3 + yy * 5 + frame) % 7 < np.where(yy < 14, 6, 3)), shade)
        _lay(img, wood, wide(planks(number % 4)))
        pixel.paint(img, facing(wood, -1, 0), WOOD[4])
        pixel.paint(img, facing(wood, 1, 0), WOOD[1])
        pixel.paint(img, facing(wood, 0, -1), WOOD[4])
        if south:
            pixel.paint(img, wood & (yy >= 8), WOOD[1])
            pixel.paint(img, wood & (yy == 8), WOOD[4])
            pixel.paint(img, wood & (yy >= 11), WOOD[0])
            for x in (3, 11):
                post = (xx >= x) & (xx < x + 3) & (yy >= 8) & (yy < 15)
                pixel.paint(img, post, WOOD[2])
                pixel.paint(img, post & (xx == x), WOOD[3])
                pixel.paint(img, post & (xx == x + 2), WOOD[0])
                pixel.paint(img, post & ((yy == 9) | (yy == 11)), RAMP["tarred_rope"][4])
        return img
    return paint


def deck_over_the_drop(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of a tower's platform: an iron frame around the boards, a deep girder in front, and far below the sea."""
    img = wide(planks(number % 4))
    p, far = PAD, T + 2 * PAD
    top = 0 if mask & tiles.N else p + 1
    if not mask & tiles.N:
        pixel.rect(img, 0, 0, far, p + 1, SEA)
        for y, shade in ((1, IRON[0]), (2, IRON[4]), (3, IRON[2])):
            pixel.rect(img, 0, p + y, far, 1, shade)
    if not mask & tiles.WEST:
        pixel.rect(img, 0, 0, p + 1, far, SEA)
        for x, shade in ((1, IRON[0]), (2, IRON[4]), (3, IRON[2])):
            pixel.rect(img, p + x, top, 1, far - top, shade)
    if not mask & tiles.E:
        pixel.rect(img, p + 15, 0, p + 1, far, SEA)
        for x, shade in ((14, IRON[0]), (13, IRON[1]), (12, IRON[2])):
            pixel.rect(img, p + x, top, 1, far - top, shade)
    if not mask & tiles.S:
        a = 0 if mask & tiles.WEST else p + 1
        b = far if mask & tiles.E else p + 15
        for y, shade in ((5, WOOD[4]), (6, WOOD[1]), (7, IRON[0]), (8, IRON[4]), (9, IRON[2]), (10, IRON[2]), (11, IRON[1]), (12, IRON[1]),
                         (13, IRON[0]), (14, SEA_LOW), (15, SEA_LOW)):
            pixel.rect(img, a, p + y, b - a, 1, shade)
        for x in (3, 11):
            pixel.rect(img, p + x, p + 9, 2, 2, IRON[3])
            pixel.put(img, p + x + 1, p + 10, IRON[0])
        pixel.rect(img, p + 7, p + 9, 1, 4, RAMP["mast_rust"][2])
        pixel.rect(img, p + 6, p + 11, 1, 2, RAMP["mast_rust"][1])
    return img


def rock_rim(under: str):
    """The top of old coral rock. Its lip is drawn with the face below: rocks here are never more than one tile high."""
    low = {"sand": SAND[1], "deep": SEA_LOW}.get(under, MIRROR[1])

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        rest = mask | tiles.S
        for corner, side in ((tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
            rest = rest | corner if rest & side else rest & ~corner
        d = RIM.distance(rest)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        img = _under(under, frame)
        top = d > 0
        pixel.paint(img, (pixel.shift(top, 1, 1) | pixel.shift(top, 0, -1) | pixel.shift(top, -1, 0)) & ~top, low)
        if under != "sand":
            pixel.paint(img, ~top & (d > -2.4 - (frame % 2) * 0.6) & ((xx * 3 + yy * 5 + frame) % 7 < 3), MIRROR[4])
        _lay(img, top, wide(TOPS[(0, 2)[number % 2]]))
        pixel.paint(img, top & (d < 1.8), ROCK[2])
        pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), ROCK[4])
        pixel.paint(img, facing(top, 1, 0), ROCK[1])
        return img
    return paint


def rock_foot(under: str):
    """The foot of the rock, hollowed by the tide."""
    shade = {"sand": SAND[1], "deep": SEA_LOW}.get(under, mix(MIRROR[1], MIRROR[2], 0.25))

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        full = mask | tiles.N | tiles.S
        for corner, side in ((tiles.NE, tiles.E), (tiles.NW, tiles.WEST), (tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
            full = full | corner if full & side else full & ~corner
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        stone = FACE.distance(full) > 0
        ends = not mask & tiles.S
        bend = np.array([0, 1, 1, 0, 0, -1, 0, 0, 1, 1, 1, 0, -1, -1, 0, 0])[xx % T]
        if ends:
            stone &= yy < 11 + bend
        img = _under(under, frame)
        pixel.paint(img, (pixel.shift(stone, 1, 1) | pixel.shift(stone, 0, 2) | pixel.shift(stone, 1, 0)) & ~stone, shade)
        _lay(img, stone, wide(FACES[number % 4]))
        lip = np.array([3, 3, 4, 4, 3, 3, 2, 3, 3, 4, 4, 3, 3, 3, 2, 2])[xx % T]
        pixel.paint(img, stone & (yy < lip), ROCK[3])
        pixel.paint(img, stone & (yy == lip), ROCK[4])
        pixel.paint(img, stone & (yy == lip + 1), ROCK[1])
        pixel.paint(img, facing(stone, -1, 0), ROCK[4])
        pixel.paint(img, facing(stone, 1, 0), ROCK[0])
        if ends:
            pixel.paint(img, stone & (yy > 6 + bend) & ((xx + yy) % 4 > 0), mix(ROCK[1], ROCK[2], 0.3))
            pixel.paint(img, stone & (yy > 8 + bend), ROCK[1])
            pixel.paint(img, stone & (yy > 9 + bend), ROCK[0])
            if under != "sand":
                reach = 12 + (0, 1, 1, 0)[frame]
                pixel.paint(img, ~stone & (yy == reach + bend) & ((xx * 3 + frame) % 7 < 5), MIRROR[4])
                pixel.paint(img, ~stone & (yy == reach + 2 + bend) & ((xx * 5 + frame) % 7 < 3), MIRROR[3])
        return img
    return paint


def polished(water: str):
    """The floor of the grotto by its water: a wet rim that shines."""
    lit, base = (MIRROR, MIRROR[2]) if water == "shallow" else (POOL, POOL[2])

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = BASIN.distance(mask)
        yy, xx = _field(d.shape)
        img = wide(WATER[water][frame])
        pixel.paint(img, d > -3.0, mix(base, lit[1], 0.5))
        pixel.paint(img, (d > -4.0) & (d <= -3.0) & ((xx + yy) % 2 == 0), mix(base, lit[1], 0.5))
        pixel.paint(img, d > -1.4, lit[1])
        pixel.paint(img, (d > -1.0) & ((xx * 3 + yy * 5 + frame * 2) % 9 < 4), lit[3])
        stone = d > 0
        _lay(img, stone, wide(CALM_FLOOR))
        pixel.paint(img, stone & (d < 2.6), mix(FLOOR[2], FLOOR[1], 0.55))
        pixel.paint(img, stone & (d < 2.6) & (d >= 1.6) & ((xx + yy) % 3 == 0), FLOOR[2])
        pixel.paint(img, facing(stone, -1, 0) | facing(stone, 0, -1), FLOOR[4])
        pixel.paint(img, facing(stone, 1, 0) | facing(stone, 0, 1), FLOOR[1])
        return img
    return paint


def drifted(mask: int, frame: int, number: int) -> np.ndarray:
    """Sand that the tide has carried into the grotto."""
    d = EVEN.distance(mask)
    yy, xx = _field(d.shape)
    img = wide(CALM_FLOOR)
    grains = (xx * 5 + yy * 7) % 11
    sand = (d > 0.6) | ((d > -1.4) & (grains < 4))
    pixel.paint(img, pixel.shift(d > 0.6, 0, 1) & ~sand, mix(FLOOR[1], FLOOR[2], 0.3))
    _lay(img, sand, wide(CALM_SAND))
    pixel.paint(img, sand & (d < 2.2), DAMP)
    pixel.paint(img, facing(d > 0.6, 0, -1) & sand, SAND[4])
    return img


def wall_top(mask: int, frame: int, number: int) -> np.ndarray:
    """The dark over the walls, with a rim of light where a room begins."""
    d = RIM.distance(mask)
    img = wide(DARK[number % 2])
    pixel.paint(img, d < 3.4, mix(TOP[2], TOP[1], 0.5))
    pixel.paint(img, d < 1.4, TOP[4])
    pixel.paint(img, d < 0.2, GLASS[2])
    pixel.paint(img, d < -0.9, GLASS[1])
    return img


def add_to(page) -> None:
    page.waves("shallow", SHALLOW)
    page.waves("deep", CHANNEL)
    page.waves("pit", BELOW)
    page.waves("pool", STILL)
    page.ground("sand", SANDS)
    page.ground("pier", [planks(v) for v in FOUR])
    page.ground("stairs", [steps(v) for v in range(2)])
    page.ground("ladder", [rungs()])
    page.new_row()
    page.ground("cliff_top", TOPS)
    page.ground("cliff", FACES)
    page.ground("cave_floor", FLOORS)
    page.new_row()
    page.ground("cave_wall", DARK)
    page.ground("cave_wall_face", [cave_face(v, True) for v in range(8)])
    page.new_row()
    page.ground("cave_wall_foot", [cave_face(v, False) for v in range(8)])
    page.edge("sand/shallow", sand_by_water("shallow"), 4)
    page.edge("sand/deep", sand_by_water("deep"), 4)
    page.edge("shallow/deep", shelf, 4)
    page.same_edge("shallow/pit", "shallow/deep")
    page.edge("pier/shallow", deck_side("shallow"), 4)
    page.edge("pier/deep", deck_side("deep"))
    page.edge("pier/sand", deck_side("sand"))
    page.edge("pier/pit", deck_over_the_drop)
    page.edge("cliff_top/shallow", rock_rim("shallow"), 4)
    page.edge("cliff_top/sand", rock_rim("sand"))
    page.same_edge("cliff_top/cliff", "cliff_top/shallow")
    page.edge("cliff/shallow", rock_foot("shallow"), 4)
    page.edge("cliff/sand", rock_foot("sand"))
    page.edge("cave_floor/pool", polished("pool"), 4)
    page.edge("cave_floor/shallow", polished("shallow"), 4)
    page.edge("sand/pool", sand_by_water("pool"), 4)
    page.edge("sand/cave_floor", drifted)
    page.edge("cave_wall/cave_floor", wall_top)
    for other in ("shallow", "pool", "sand"):
        page.same_edge("cave_wall/" + other, "cave_wall/cave_floor")
