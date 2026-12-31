"""The Glass Grotto: what the sea has carried here for a hundred years, and what the light makes of it. Bottles in every
color stand and lie in heaps, throw their colors on the walls and on the floor, and shine up through the sand.
Used by make_tiles_shoals.py.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import reef_coral as reef
import steady
from rig import Rig
from shipwright import chance
from shoals_ground import GLASS
from shoals_things import FOUR, pastel, rippled, shaded, smooth_rock
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
SAND, WOOD, ROPE, PEARL, POOL, FLOOR = (RAMP[n] for n in ("star_sand", "star_driftwood", "tarred_rope", "pearl_shell", "grotto_pool", "grotto_floor"))
COLORS = ("bottle_green", "bottle_amber", "bottle_blue", "bottle_rose", "bottle_violet", "bottle_clear")
SAND_SHADE = mix(SAND[1], SAND[0], 0.35)

TALL = """
..kk...
.okko..
.obco..
.obco..
.obco..
oabcbo.
oabccbo
oabdcbo
oabdcbo
oabdcbo
oabccbo
oabccbo
oabcbbo
oabbbao
oaaaaao
.ooooo.
"""
FLASK = """
...kk....
..okko...
..obco...
..obco...
.oabcbo..
oabcccbo.
oabcddcbo
oabcdccbo
oabbccbbo
.oabbbao.
..ooooo..
"""
JAR = """
.kkkkk.
okkkkko
.obbco.
oabccbo
oabdcbo
oabdcbo
oabccbo
oaabbao
.ooooo.
"""
LYING = """
....oooooooo.
..oobbccccbbo
kkobcddddccbo
kkobbccccbbbo
..ooaabbbbaao
....oooooooo.
"""
SHARD = """
..o..
.ocoo
obcbo
oabbo
.ooo.
"""
KINDS = {"tall": TALL, "flask": FLASK, "jar": JAR, "lying": LYING, "shard": SHARD}


def glass(kind: str, color: str, flip: bool = False, bright: bool = False) -> np.ndarray:
    """One bottle. `bright` is the moment when the light goes through it."""
    rows = [line for line in KINDS[kind].strip("\n").split("\n")]
    c = RAMP[color]
    up = 1 if bright else 0
    ink = {"o": c[0], "a": c[min(1 + up, 4)], "b": c[2 + up] if up else mix(c[1], c[2], 0.6), "c": c[min(3 + up, 4)] if up else mix(c[2], c[3], 0.5), "d": c[4], "k": WOOD[2]}
    img = pixel.new(max(len(r) for r in rows), len(rows))
    pixel.grid(img, 0, 0, "\n".join(rows), ink)
    return img[:, ::-1] if flip else img


def pile(w: int, h: int, count: int, seed: int) -> list[tuple[int, int, str, str, bool]]:
    """Where the bottles of a heap are, from the back to the front: x, foot, kind, color, mirrored."""
    out = []
    levels = max(2, (h - 14) // 7)
    for level in range(levels):
        t = level / max(levels - 1, 1)  # 0 at the back and top, 1 at the front
        foot = 17 + round(t * (h - 21))
        wide = (w - 6) * (0.42 + 0.58 * t)
        n = max(2, round(count * (0.5 + 0.7 * t) / levels))
        for i in range(n):
            a = int(chance(i, level, seed))
            kind = ("tall", "flask", "lying", "jar", "tall", "lying", "flask", "tall")[(a + i) % 8]
            if t == 1 and kind == "tall" and a % 2:
                kind = "lying"
            across = (i + 0.5) / n
            x = round(w / 2 - wide / 2 + across * wide) + a % 5 - 2
            out.append((x, foot + a // 9 % 4 - 2 - round(3 * (1 - abs(2 * across - 1))), kind, COLORS[(a // 7 + i * 2 + level) % 6], a % 3 == 0))
    return out


def heap(cols: int, rows: int, count: int, seed: int, shine: int | None = None) -> np.ndarray:
    """A heap of bottles in a bank of sand. With `shine` only the bottles that light goes through in that frame."""
    w, h = cols * T, rows * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    if shine is None:  # the bottles behind the bottles, which one only sees as dark glass
        t = np.clip((yy - 9) / (h - 14), 0, 1)
        mound = (np.abs(xx + 0.5 - w / 2) < (w / 2 - 5) * (0.3 + 0.7 * steady.power(t, 0.8)) + 1.5 * steady.sin(yy * 0.9)) & (yy > 9) & (yy < h - 3)
        pick = chance(xx // 4, yy // 6, seed + 3) % 6
        for k, color in enumerate(COLORS):
            pixel.paint(img, mound & (pick == k), mix(RAMP[color][0], RAMP[color][1], 0.25))
            pixel.paint(img, mound & (pick == k) & (xx % 4 == 1) & (yy % 6 < 4), mix(RAMP[color][0], RAMP[color][1], 0.7))
        pixel.paint(img, mound & (yy % 6 == 5), RAMP["bottle_blue"][0])
    for i, (x, foot, kind, color, flip) in enumerate(pile(w, h, count, seed)):
        lit = shine is not None and (i * 5 + shine) % 4 == 0 and i % 3 != 2
        one = glass(kind, color, flip, lit)
        at = max(0, min(w - one.shape[1], x - one.shape[1] // 2)), max(0, foot - one.shape[0])
        if shine is None or lit:
            pixel.over(img, one, *at)
        else:  # what stands in front hides what shines behind it
            part = img[at[1]:at[1] + one.shape[0], at[0]:at[0] + one.shape[1]]
            part[one[:part.shape[0], :part.shape[1], 3] > 0] = 0
    line = h - 5 - np.round(2.2 * steady.sin(xx * 0.21 + seed) + 1.4 * steady.sin(xx * 0.09 + seed * 2))
    bank = (yy >= line) & (yy < h - 1) & (xx > 1 + (h - yy) // 3) & (xx < w - 2 - (h - yy) // 3)
    if shine is None:
        pixel.paint(img, bank, SAND[2])
        pixel.paint(img, bank & (yy == line), SAND[4])
        pixel.paint(img, bank & (yy >= h - 2), SAND_SHADE)
        pixel.paint(img, bank & (chance(xx // 3, yy, seed) < 34) & (yy > line), SAND[1])
    else:
        img[bank] = 0
    return img


def glint(kind: str, color: str, frame: int | None = None) -> np.ndarray:
    """A single bottle, half in the sand."""
    img = pixel.new(T, T)
    one = glass(kind, color, False, frame == 1)
    pixel.over(img, one[:12], (T - one.shape[1]) // 2, 14 - min(12, one.shape[0]))
    for x in range(2, 14):
        n = 1 + (x * 5 % 7 < 4)
        pixel.rect(img, x, 14 - n, 1, n, SAND[3] if n > 1 else SAND[2])
    pixel.rect(img, 3, 14, 10, 1, SAND_SHADE)
    return img


def afloat(color: str, frame: int) -> np.ndarray:
    """One that has only just arrived. It nods."""
    img = pixel.new(T, T)
    one = glass("lying", color)
    dip = (0, 1, 1, 0)[frame]
    pixel.over(img, one[:5], 1, 4 + dip)
    for x in range(0, 16):
        if (x + frame) % 4 < 3:
            pixel.put(img, x, 9 + dip, POOL[4])
        if 2 < x < 13 and (x * 3 + frame) % 5 < 2:
            pixel.put(img, x, 11 + dip, RAMP[color][2])
    return img


# Light ---------------------------------------------------------------------------------------------------

def net(xx: np.ndarray, yy: np.ndarray, frame: int, seed: int) -> np.ndarray:
    """The pattern that moving water throws on a wall: bright threads around dark meshes. Two waves, one in each direction."""
    turn = frame * 1.5707963
    a = steady.sin(xx * 0.42 + steady.sin(yy * 0.31 + seed) * 1.7 + steady.sin(turn) * 0.7)
    b = steady.sin(yy * 0.55 + steady.sin(xx * 0.27 + seed * 2) * 1.9 + steady.cos(turn) * 0.7)
    return np.abs(a + b)


def wall_light(cols: int, colors: tuple[str, ...], frame: int, seed: int) -> np.ndarray:
    """Bottle light on a wall two tiles high: bands of color that lean, with the net of the water in them."""
    w, h = cols * T, 2 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    lean = xx + (h - yy) * 0.45 - 6
    band = np.floor(lean / (w / len(colors))).astype(int)
    side = np.abs((lean / (w / len(colors))) % 1 - 0.5)
    lines = net(xx, yy, frame, seed)
    for i, color in enumerate(colors):
        c = RAMP[color]
        here = (band == i) & (side < 0.44) & (yy > 2) & (yy < h - 3)
        pixel.paint(img, here & ((xx + yy) % 2 == 0) & (lines < 1.0), mix(GLASS[2], c[2], 0.75))
        pixel.paint(img, here & (lines < 0.3), mix(GLASS[3], c[2], 0.7))
        pixel.paint(img, here & (lines < 0.12), c[3])
    return img


def floor_light(cols: int, rows: int, color: str, frame: int, seed: int) -> np.ndarray:
    """A pool of color on the ground. The grains of the floor show through."""
    w, h = cols * T, rows * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    c = RAMP[color]
    wob = 0.07 * steady.sin(xx * 0.3 + yy * 0.5 + seed)
    far = steady.hypot((xx + 0.5 - w / 2) / (w / 2 - 1), (yy + 0.5 - h / 2) / (h / 2 - 1)) + wob
    lines = net(xx, yy * 1.4, frame, seed)
    pixel.paint(img, (far < 0.98) & ((xx + yy * 2) % 4 == 0), mix(FLOOR[3], c[2], 0.6))
    pixel.paint(img, (far < 0.8) & ((xx + yy) % 2 == 0), mix(FLOOR[3], c[2], 0.7))
    pixel.paint(img, (far < 0.62) & (lines < 0.5), mix(FLOOR[4], c[2], 0.7))
    pixel.paint(img, (far < 0.7) & (lines < 0.16), c[3])
    return img


def shaft(frame: int) -> np.ndarray:
    """Day or night, a hole in the roof lets something in. Dust and drops drift through it."""
    w, h = 4 * T, 7 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    mid = 38 - yy * 0.13
    half = 6 + yy * 0.13
    inside = np.abs(xx - mid) < half
    core = np.abs(xx - mid + 2) < half * 0.5
    end = yy < h - 10 + 7 * (1 - ((xx - mid) / half) ** 2)
    pale, bright = mix(GLASS[3], RAMP["bottle_clear"][3], 0.5), RAMP["bottle_clear"][4]
    pixel.paint(img, inside & end & ((xx + yy * 2) % 5 == 0), pale)
    pixel.paint(img, inside & core & end & ((xx + yy * 2) % 5 < 2) & (yy % 2 == 0), pale)
    for i in range(9):
        a = int(chance(i, 1, 77))
        y = (a * 3 + frame * (3 + i % 3) * 4 + i * 13) % (h - 16) + 6
        x = round(38 - y * 0.13) + a % 13 - 6
        pixel.put(img, x, y, bright)
        if i % 3 == 0:
            pixel.put(img, x + 1, y, pale)
    return img


def under_the_sand(cols: int, rows: int, colors: tuple[str, ...], frame: int, seed: int) -> np.ndarray:
    """Something shines below: whoever digs finds another hundred years of bottles."""
    w, h = cols * T, rows * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    for i, color in enumerate(colors):
        a = int(chance(i, 2, seed))
        cx, cy = (i + 0.5) * w / len(colors) + a % 5 - 2, h / 2 + a // 5 % 7 - 3
        r = (6.4, 7.4, 8.0, 7.4)[(frame + i) % 4]
        far = steady.hypot(xx + 0.5 - cx, (yy + 0.5 - cy) * 1.45) / r
        c = RAMP[color]
        pixel.paint(img, (far < 1) & ((xx + yy * 2) % 4 == 0), mix(SAND[3], c[2], 0.55))
        pixel.paint(img, (far < 0.72) & ((xx + yy) % 2 == 0), mix(SAND[3], c[2], 0.75))
        pixel.paint(img, far < 0.34, c[3])
        pixel.paint(img, far < 0.16, c[4])
    return img


# Rock and water ------------------------------------------------------------------------------------------

def column(look: int) -> np.ndarray:
    """A stone that has grown up from the floor, polished like the inside of a shell."""
    cols, rows = ((2, 3), (1, 1), (2, 2))[look]
    w, h = cols * T, rows * T
    top = ([(0, 47), (4, 28), (10, 9), (15, 2), (19, 8), (25, 26), (31, 47)], [(0, 15), (4, 8), (7, 1), (10, 7), (15, 15)], [(0, 31), (5, 17), (11, 7), (16, 15), (21, 11), (27, 21), (31, 31)])[look]
    rock = smooth_rock(w, h, top, h - 2, GLASS, 3 + look)
    img = pixel.outline(rock, LINE, GLASS[0])
    colors = COLORS[look * 2 % 5:look * 2 % 5 + 2]
    yy, xx = np.mgrid[0:h, 0:w]
    solid = rock[..., 3] > 0
    for i, color in enumerate(colors):
        band = solid & (np.abs((yy + xx * 0.5) - h * (0.5 + i * 0.32)) < 4) & ((xx + yy) % 2 == 0)
        pixel.paint(img, band, mix(GLASS[2], RAMP[color][2], 0.6))
    return shaded(img, w / 2 + 1, h - 2, w / 2 - 1, 2.4, FLOOR[1])


def sea_window(frame: int) -> np.ndarray:
    """Here the wall is so thin that the lagoon shines through it. A fish as long as an arm swims by on the other side."""
    w, h = 4 * T, 2 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    far = np.abs((xx + 0.5 - 32) / 30) ** 2 * np.abs((xx + 0.5 - 32) / 30) + ((yy + 0.5 - 15.5) / 13.5) ** 2 + 0.05 * steady.sin(xx * 0.5)
    pane = far < 1
    lagoon = RAMP["star_lagoon"]
    pixel.paint(img, far < 1.16, GLASS[4])
    pixel.paint(img, pane, mix(lagoon[2], lagoon[1], 0.4))
    pixel.paint(img, pane & (yy < 19), lagoon[2])
    pixel.paint(img, pane & (yy < 11), mix(lagoon[2], lagoon[3], 0.6))
    lines = net(xx, yy * 1.3, frame, 4)
    pixel.paint(img, pane & (lines < 0.2) & (yy < 24), lagoon[3])
    pixel.paint(img, pane & (lines < 0.1) & (yy < 14), lagoon[4])
    x = 9 + frame * 11
    fish = pixel.new(w, h)
    pixel.grid(fish, x, 12, "....aaaaa....\nb..aaaaaaaa..\nbbaaaaaaaaaa.\nb..aaaaaaaa..\n....aaaaa....", {"a": mix(lagoon[1], lagoon[0], 0.5), "b": lagoon[1]})
    fish[~pane] = 0
    pixel.over(img, fish)
    for k in range(-1, 3):  # shine on the pane
        a = pane & (np.abs(xx + yy - 26 - k * 21) < (1, 2, 1, 1)[k]) & (yy > 4) & (yy < 27)
        pixel.paint(img, a & ((xx + yy * 3) % 4 > 0), mix(lagoon[3], "#ffffff", 0.4))
    return img


# Things to look at ---------------------------------------------------------------------------------------

def giant_bottle(frame: int) -> np.ndarray:
    """As high as Ellie. A crab has furnished it."""
    w, h = 3 * T, 3 * T
    c = RAMP["bottle_green"]
    yy, xx = np.mgrid[0:h, 0:w]
    body = steady.hypot((xx + 0.5 - 23) / 17.5, (yy + 0.5 - 30) / 14.5) < 1
    neck = (np.abs(xx + 0.5 - 23) < 4.6) & (yy > 5) & (yy < 20)
    rim = (np.abs(xx + 0.5 - 23) < 6) & (yy > 3) & (yy < 7)
    img = pixel.new(w, h)
    all_ = body | neck | rim
    pixel.paint(img, all_, c[2])
    inner = steady.hypot((xx + 0.5 - 23) / 14.5, (yy + 0.5 - 30) / 11.5) < 1
    pixel.paint(img, body & ~inner, c[1])
    pixel.paint(img, inner, mix(c[2], c[3], 0.35))
    pixel.paint(img, inner & (yy > 34), SAND[2])  # its beach
    pixel.paint(img, inner & (yy == 35), SAND[4])
    pixel.grid(img, 18, 27, (".t....t.\nt......t\n.rrrrrr.\nrwkrrwkr\nrrrrrrrr\n.t.tt.t." if frame < 2 else "t......t\n.t....t.\n.rrrrrr.\nrwkrrwkr\nrrrrrrrr\nt.t..t.t"),
               {"r": RAMP["star_coral"][2], "t": RAMP["star_coral"][1], "w": "#ffffff", "k": "#2a2440"})
    pixel.rect(img, 28, 30, 4, 5, RAMP["star_sail_yellow"][2])  # a thimble is its stove
    pixel.rect(img, 28, 30, 4, 1, RAMP["star_sail_yellow"][4])
    pixel.paint(img, (steady.hypot((xx + 0.5 - 23) / 15.5, (yy + 0.5 - 30) / 12.5) < 1) & ~(steady.hypot((xx + 0.5 - 24.5) / 15.5, (yy + 0.5 - 31.5) / 12.5) < 1) & (xx < 24), c[4])
    pixel.rect(img, 20, 8, 1, 10, c[4])
    pixel.rect(img, 26, 8, 1, 12, c[1])
    pixel.rect(img, 17, 4, 12, 1, c[3])
    img = pixel.outline(img, LINE, c[0])
    return shaded(img, 26, 44, 19, 3, FLOOR[1])


def letter_line(frame: int) -> np.ndarray:
    """Old letters on a line, held by shells. Somebody was here before and dried them, and read them, and left them."""
    w, h = 4 * T, 3 * T
    f = Rig(w, h)
    img = pixel.new(w, h)
    for x in (4, 57):
        pixel.rect(img, x, 8, 3, 37, WOOD[2])
        pixel.rect(img, x, 8, 1, 37, WOOD[4])
        pixel.rect(img, x + 2, 8, 1, 37, WOOD[0])
    img = pixel.outline(img, LINE, WOOD[0])
    line = {x: 12 + round(4 * ((x - 7) / 50) * (1 - (x - 7) / 50) * 5) for x in range(7, 58)}
    for x, y in line.items():
        pixel.put(img, x, y, ROPE[4] if x % 3 else ROPE[2])
    for i, (x, long, tone) in enumerate(((11, 13, 3), (23, 10, 2), (34, 15, 4), (46, 11, 3))):
        sway = (0, 1, 0, -1)[(frame + i) % 4]
        page = pixel.new(w, h)
        for y in range(long):
            dx = sway if y > long // 2 else 0
            pixel.rect(page, x + dx, line[x] + 1 + y, 9, 1, (PEARL if i % 2 else SAND)[tone])
            if y % 3 == 2 and y < long - 2:
                pixel.rect(page, x + 1 + dx, line[x] + 1 + y, 4 + (y * 5 + i) % 4, 1, RAMP["bottle_violet"][2] if i != 2 else RAMP["bottle_blue"][2])
        if i == 2:  # a drawing, not a letter
            pixel.rect(page, x + 2 + sway, line[x] + 10, 5, 3, RAMP["bottle_rose"][2])
            pixel.put(page, x + 4 + sway, line[x] + 9, RAMP["bottle_rose"][2])
        pixel.over(img, pixel.outline(page, LINE, WOOD[1]))
        for at in (x + 1, x + 7):
            pixel.rect(img, at, line[x], 2, 2, RAMP["star_coral"][3])
    for a in (5, 58):
        shaded(img, a + 1, 45, 5, 1.8, FLOOR[1])
    return img


def bottle_organ(frame: int) -> np.ndarray:
    """Eleven bottles stuck in a crack by the sea, sorted by nobody. When the tide breathes in, they play."""
    w, h = 4 * T, 2 * T
    img = pixel.new(w, h)
    rock = smooth_rock(w, h, [(0, 28), (5, 20), (20, 17), (40, 18), (58, 20), (63, 28)], h - 2, GLASS, 6)
    for i in range(8):
        a = int(chance(i, 4, 19))
        one = glass("tall" if i % 3 else "flask", COLORS[(i * 5 + 1) % 6], False, (i + frame) % 4 == 0)
        pixel.over(img, one, 3 + i * 7 - (i % 3 == 0), 7 - i % 4 - a % 2 + (4 if i % 3 == 0 else 0))
        if (i + frame) % 4 == 0:  # a breath over its mouth
            y = max(0, 3 - i % 4)
            pixel.put(img, 7 + i * 7, y, PEARL[4])
            pixel.put(img, 9 + i * 7, max(0, y - 1), PEARL[3])
    pixel.over(img, pixel.outline(rock, LINE, GLASS[0]))
    return shaded(img, w / 2 + 1, h - 2, w / 2 - 1, 2.4, FLOOR[1])


def ship_bottle(frame: int) -> np.ndarray:
    """A ship in a bottle. On its deck somebody the size of a grain of rice is asleep."""
    w, h = 3 * T, 2 * T
    c = RAMP["bottle_clear"]
    yy, xx = np.mgrid[0:h, 0:w]
    body = steady.hypot((xx + 0.5 - 20) / 17.5, (yy + 0.5 - 16) / 11.5) < 1
    neck = (np.abs(yy + 0.5 - 16) < 3.6) & (xx > 32) & (xx < 43)
    img = pixel.new(w, h)
    pixel.paint(img, body | neck, mix(c[2], c[3], 0.4))
    inner = steady.hypot((xx + 0.5 - 20) / 15.5, (yy + 0.5 - 16) / 9.5) < 1
    pixel.paint(img, inner, mix(RAMP["high_sky"][3], c[3], 0.4))
    pixel.paint(img, inner & (yy > 19), RAMP["star_lagoon"][2])
    pixel.paint(img, inner & (yy == 20) & ((xx + frame) % 4 < 2), RAMP["star_lagoon"][4])
    dip = (0, 0, 1, 1)[frame]
    pixel.grid(img, 11, 8 + dip, ".....n....n.....\n...ppn..yyn.....\n..pppn.yyyn.....\n.ppppnyyyyn.....\n.....n....n..n..\nnn...n....n.nn..\n.nnnnnnnnnnnnn..\n..mmmmmmmmmm....",
               {"n": WOOD[1], "m": WOOD[2], "p": RAMP["star_sail_pink"][3], "y": RAMP["star_sail_yellow"][3]})
    pixel.rect(img, 43, 13, 3, 6, WOOD[3])
    pixel.rect(img, 43, 18, 3, 1, WOOD[1])
    pixel.paint(img, body & ~inner & (xx < 18) & (yy < 14), "#ffffff")
    pixel.rect(img, 34, 13, 7, 1, "#ffffff")
    img = pixel.outline(img, LINE, c[0])
    return shaded(img, 24, 27, 21, 3, SAND_SHADE)


def add_to(page) -> None:
    for name, cols, rows, count, seed in (("bottle_heap", 4, 3, 24, 5), ("bottle_heap_b", 3, 2, 13, 9), ("bottle_heap_c", 5, 3, 30, 14), ("bottle_heap_d", 2, 2, 7, 21)):
        page.thing(name, heap(cols, rows, count, seed))
        page.light(name + "_light", [[heap(cols, rows, count, seed, f) for f in FOUR][:16 // cols]])
    for i, (kind, color) in enumerate((("tall", "bottle_green"), ("flask", "bottle_amber"), ("jar", "bottle_blue"), ("tall", "bottle_rose"), ("flask", "bottle_violet"))):
        page.thing("bottle" + ("_" + "abcde"[i] if i else ""), glint(kind, color))
    for i, color in enumerate(("bottle_green", "bottle_amber", "bottle_rose")):
        page.thing("bottle_afloat" + ("_" + "abc"[i] if i else ""), [[afloat(color, f) for f in FOUR]])
    for i, colors in enumerate((("bottle_green", "bottle_amber", "bottle_rose"), ("bottle_blue", "bottle_violet", "bottle_green"), ("bottle_amber", "bottle_rose", "bottle_violet"))):
        page.light("wall_light" + ("_" + "abc"[i] if i else ""), [[wall_light(4, colors, f, i + 1) for f in FOUR]])
    for i, color in enumerate(("bottle_green", "bottle_amber", "bottle_rose", "bottle_blue", "bottle_violet")):
        page.light("floor_light_" + color[7:], [[floor_light(3, 2, color, f, i) for f in FOUR]])
    page.light("light_shaft", [[shaft(f) for f in FOUR]])
    page.light("sand_glow", [[under_the_sand(4, 2, ("bottle_amber", "bottle_rose", "bottle_green"), f, 3) for f in FOUR]])
    page.light("sand_glow_b", [[under_the_sand(2, 2, ("bottle_violet",), f, 4) for f in FOUR]])
    page.thing("glass_column", column(0))
    page.thing("stalagmite", column(1))
    page.thing("glass_column_b", column(2))
    page.light("sea_window", [[sea_window(f) for f in FOUR]])
    with pastel():
        page.thing("giant_bottle", [[giant_bottle(f) for f in FOUR]])
    page.thing("letter_line", [[letter_line(f) for f in FOUR]])
    page.thing("bottle_organ", [[bottle_organ(f) for f in FOUR]])
    page.thing("ship_bottle", [[ship_bottle(f) for f in FOUR]])
