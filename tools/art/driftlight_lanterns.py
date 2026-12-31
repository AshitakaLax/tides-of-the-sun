"""The paper lanterns of Driftlight: on strings, on poles, on the dock, on the water.

A lantern is drawn four ways. `paper` is what one sees by day, and under the light. `flat` is folded and waits.
`lit` is the light alone, bright in the middle, with the rim of its paper glowing. `bare` is only the hook, after
the lanterns were taken in. The light breathes: each lantern has its own beat of four frames.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from houses import blend
from shipwright import RAMP, Yard, ground_shadow
from tiles import T

mix = palette.mix
HEMP, WOOD, DRIFT, GOLD, RED, DEEP = (RAMP[n] for n in ("canvas", "raft_brown", "star_driftwood", "star_lantern", "varek_red", "eye_blue"))
PASTELS = ("gold", "pink", "blue", "violet", "green")
PAPER = {name: RAMP["paper_" + name] for name in PASTELS} | {"red": RED}
# The light of a color: its rim, body, middle and heart.
LIT = {"gold": (GOLD[1], GOLD[2], GOLD[3], GOLD[4]), "red": (RED[1], RED[2], RED[3], RED[4]),
       "weak": ("#5a4638", "#8c6a3e", "#b48a4a", "#d2a85c")}
LIT |= {name: (RAMP["lit_" + name][1], RAMP["lit_" + name][2], RAMP["lit_" + name][3], RAMP["lit_" + name][4]) for name in PASTELS[1:]}
# Lanterns take the light of their night: which colors hang on a string, one after the other.
STRINGS = {"gold": ("gold",), "pastel": ("pink", "gold", "blue", "gold", "violet", "gold", "green", "gold"), "red": ("red",), "weak": ("weak",)}

# r is the rim, b the body, m the middle, h the heart, k the wood of cap and foot.
SHAPES = {
    "round": "...kk...\n..rbbr..\n.rbmmbr.\nrbmhhmbr\nbbmhhmbb\nbbmhhmbb\nrbmhhmbr\n.rbmmbr.\n..rbbr..\n...kk...",
    "tall": "..kk..\nrbmmbr\nbbhhbb\nbmhhmb\nbmhhmb\nbmhhmb\nbbhhbb\nrbmmbr\n..kk..",
    "small": ".kk.\nrbbr\nbhhb\nbhhb\nrbbr\n.kk.",
    "big": "...kkkk...\n..rbmmbr..\n.rbmmmmbr.\nrbmmhhmmbr\nbbmhhhhmbb\nbmmhhhhmmb\nbmmhhhhmmb\nbbmhhhhmbb\nrbmmhhmmbr\n.rbmmmmbr.\n..rbmmbr..\n...kkkk...",
}
FOLDED = {"round": "..kkkk..\nrbbbbbbr\n.rbbbbr.\n..kkkk..", "tall": ".kkkk.\nrbbbbr\n.kkkk.", "small": ".kk.\nrbbr\n.kk.", "big": "..kkkkkk..\nrbbbbbbbbr\n.rbbbbbbr.\n..kkkkkk.."}


def lantern(img: np.ndarray, x: int, y: int, shape: str, color: str, look: str, beat: int = 0) -> None:
    """Hangs a lantern with the middle of its cap at x, and the cap at y. `beat` 0 to 3 is how bright it is now."""
    rows = SHAPES[shape].split("\n")
    left = x - len(rows[0]) // 2
    if look == "bare":
        pixel.put(img, x, y, WOOD[1])
        pixel.put(img, x, y + 1, WOOD[3])
        pixel.put(img, x - 1, y + 2, WOOD[1])
        return
    if look == "flat":
        p = PAPER[color]
        pixel.grid(img, left, y, FOLDED[shape], {"k": WOOD[1], "r": p[1], "b": p[2]})
        return
    if look == "paper":
        p = PAPER[color]
        ink = {"k": WOOD[1], "r": p[1], "b": p[2], "m": mix(p[2], p[3], 0.5), "h": p[3]}
        pixel.grid(img, left, y, SHAPES[shape], ink)
        for i, row in enumerate(rows):  # the ribs, and the side in the shade
            if i % 2 == 0 and 0 < i < len(rows) - 1:
                for j, ch in enumerate(row):
                    if ch in "bmh":
                        pixel.put(img, left + j, y + i, mix(p[1], p[2], 0.55))
            last = max((j for j, ch in enumerate(row) if ch in "rb"), default=None)
            if last is not None and 0 < i < len(rows) - 1:
                pixel.put(img, left + last, y + i, p[1])
        return
    rim, body, middle, heart = LIT[color]
    if beat == 0:
        ink = {"k": mix(rim, WOOD[0], 0.6), "r": rim, "b": body, "m": middle, "h": heart}
    elif beat == 2:
        ink = {"k": mix(rim, WOOD[0], 0.6), "r": rim, "b": body, "m": mix(body, middle, 0.45), "h": middle}
    else:
        ink = {"k": mix(rim, WOOD[0], 0.6), "r": rim, "b": body, "m": mix(body, middle, 0.75), "h": mix(middle, heart, 0.5)}
    pixel.grid(img, left, y, SHAPES[shape], ink)


def _look(state: str) -> tuple[str, tuple[str, ...]]:
    """The state of an object to how its lanterns are drawn and in which colors."""
    if state == "taken_in":
        return "bare", ("gold",)
    if state == "flat":
        return "flat", STRINGS["pastel"]
    return "paper", STRINGS[state]


# Strings -------------------------------------------------------------------------------------------

def _sag(w: int, low: float) -> np.ndarray:
    x = np.arange(w)
    return np.round(3 + 4 * low * (x / (w - 1)) * (1 - x / (w - 1))).astype(int)


def string(columns: int, state: str, beat: int | None = None) -> np.ndarray:
    """A string of lanterns between two places. With a beat it is only their light."""
    w = columns * T
    img = pixel.new(w, 2 * T)
    line = _sag(w, min(3 + columns * 0.9, 10))
    colors = STRINGS[state] if beat is not None else _look(state)[1]
    look = "lit" if beat is not None else _look(state)[0]
    if beat is None:
        for x in range(w):
            pixel.put(img, x, int(line[x]), HEMP[2] if x % 3 else HEMP[1])
            if x and abs(int(line[x]) - int(line[x - 1])) > 1:
                pixel.put(img, x, int(line[x]) - 1, HEMP[1])
    count = columns * 16 // 14
    for i in range(count):
        x = round((i + 0.5) * w / count)
        shape = ("round", "tall", "round", "small")[(i * 3) % 4]
        lantern(img, x, int(line[x]) + 1, shape, colors[i % len(colors)], look, 0 if beat is None else (beat + i) % 4)
    return img


# Poles ---------------------------------------------------------------------------------------------

def _pole(f: Yard, x: int, top: int, thick: float = 3.4) -> np.ndarray:
    return f.limb([(x, f.h - 3), (x + 0.4, f.h // 2), (x, top)], [thick + 1, thick, thick - 0.6], "star_driftwood", dark=1)


def pole(state: str, beat: int | None = None) -> np.ndarray:
    """A post with one large lantern on an arm."""
    f = Yard(2, 4)
    if beat is None:
        post = [_pole(f, 11, 6), f.limb([(11, 9), (24, 6)], [2.6, 2], "star_driftwood"), f.limb([(11, 17), (20, 8)], [1.8, 1.8], "star_driftwood"),
                f.limb([(8.6, 40), (14, 40)], [2.2, 2.2], "canvas"), f.limb([(8.6, 43), (14, 43)], [2.2, 2.2], "canvas")]
        img = ground_shadow(f.done(post), 14, 61.5, 7, 1.8)
        pixel.rect(img, 23, 7, 1, 2, HEMP[2])
        look, colors = _look(state)
        lantern(img, 23, 9, "big", colors[0] if state != "pastel" else "pink", look)
        return img
    img = pixel.new(f.w, f.h)
    lantern(img, 23, 9, "big", "pink" if state == "pastel" else state, "lit", beat)
    return img


def mast() -> np.ndarray:
    """A bare post for the ends of strings. It has a cleat, and a rag that shows the wind."""
    f = Yard(1, 4)
    return ground_shadow(f.done([_pole(f, 8, 4), f.limb([(5.6, 40), (11, 40)], [2.2, 2.2], "canvas"), f.limb([(5.6, 43), (11, 43)], [2.2, 2.2], "canvas"), f.limb([(5, 7), (11, 7)], [2.4, 2.4], "canvas"),
                                 f.cloth([(9, 2), (15, 4), (9, 6)], "star_sail_yellow")]), 11, 61.5, 5, 1.6)


def tree(state: str, beat: int | None = None) -> np.ndarray:
    """A mast with a yard on it: five lanterns, each at its own height. It stands where people meet."""
    f = Yard(4, 5)
    spots = ((9, 21, "round", 1), (20, 24, "big", 0), (38, 29, "round", 3), (47, 22, "tall", 4), (57, 19, "small", 2))
    img = pixel.new(f.w, f.h)
    if beat is None:
        parts = [_pole(f, 32, 4, 4.2), f.limb([(5, 15), (32, 10), (59, 14)], [2.2, 3, 2.2], "star_driftwood"), f.limb([(28.4, 52), (36, 52)], [2.4, 2.4], "canvas"), f.limb([(28.4, 55), (36, 55)], [2.4, 2.4], "canvas"),
                 f.cloth([(33, 2), (44, 4), (33, 7)], "star_sail_pink")]
        img = ground_shadow(f.done(parts), 36, 77.5, 9, 1.8)
    for i, (x, y, shape, color) in enumerate(spots):
        if beat is None:
            for k in range(13 - abs(x - 32) // 9, y):
                pixel.put(img, x, k, HEMP[2] if k % 3 else HEMP[1])
            look = _look(state)[0]
        name = {"gold": "gold", "pastel": PASTELS[color], "flat": PASTELS[color], "taken_in": "gold", "red": "red", "weak": "weak"}[state]
        lantern(img, x, y, shape, name, "lit" if beat is not None else look, 0 if beat is None else (beat + i) % 4)
    return img


def dock_lamp(right: bool, state: str, beat: int | None = None) -> np.ndarray:
    """A lamp of the long dock. It stands in the water on a pile of its own and leans over the boards."""
    f = Yard(2, 5)
    img = pixel.new(f.w, f.h)
    if beat is None:
        post = [f.limb([(9, 76), (9.4, 40), (9, 10)], [6, 4.6, 3.4], "star_driftwood", dark=2), f.limb([(9, 13), (24, 8)], [3, 2.2], "star_driftwood"),
                f.limb([(9, 23), (19, 11)], [2, 2], "star_driftwood"), f.limb([(6, 52), (13, 52)], [2.4, 2.4], "canvas"), f.limb([(6, 55), (13, 55)], [2.4, 2.4], "canvas"),
                f.limb([(6, 58), (13, 58)], [2.4, 2.4], "canvas")]
        img = f.done(post)
        weed = blend(RAMP["leaf"][1], DRIFT[0], 0.4)
        for x in range(5, 14):
            for y in range(70 - x % 3, 76):
                if img[y, x, 3]:
                    pixel.put(img, x, y, weed if (x + y) % 3 else DRIFT[1])
        for x in range(3, 17):
            pixel.put(img, x, 77, DEEP[3] if x % 4 else DEEP[4])
        pixel.rect(img, 23, 9, 1, 2, HEMP[2])
        look, colors = _look(state)
        lantern(img, 23, 11, "big", colors[0], look)
    else:
        lantern(img, 23, 11, "big", state, "lit", beat)
    return pixel.flip(img) if right else img


def blank(lit: bool, frame: int = 0) -> np.ndarray:
    """The blank lantern: a white one that is larger than any other, without a name, on a float of its own. It is
    for people nobody knows to miss, and it never goes out."""
    f = Yard(2, 4)
    white = RAMP["pearl_shell"]
    img = pixel.new(f.w, f.h)
    if not lit:
        parts = [f.limb([(5, 58), (27, 58)], [5, 5], "star_driftwood"), f.limb([(7, 61), (25, 61)], [4, 4], "canvas"),
                 f.limb([(16, 57), (16, 46)], [4, 3.4], "star_driftwood"), f.limb([(9, 46), (23, 46)], [3, 3], "star_driftwood")]
        img = f.done(parts)
        for x in range(3, 30):
            pixel.put(img, x, 63, DEEP[3] if (x * 3) % 7 < 4 else DEEP[4])
    body = ((f.xx + 0.5 - 16) / 9.5) ** 2 + ((f.yy + 0.5 - 32) / 12.5) ** 2 <= 1
    body &= (f.yy > 20) & (f.yy < 44)
    far = ((f.xx + 0.5 - 16) / 9.5) ** 2 + ((f.yy + 0.5 - 33) / 12.5) ** 2
    if lit:
        breath = (0.0, 0.05, 0.1, 0.05)[frame]
        for reach, shade in ((9.0, GOLD[1]), (0.86, mix(GOLD[2], white[2], 0.35)), (0.62 - breath, GOLD[3]), (0.36 - breath, GOLD[4]), (0.12, white[4])):
            pixel.paint(img, body & (far < reach), shade)
        ribs = body & ((f.yy - 21) % 4 == 0) & (far > 0.3)
        pixel.paint(img, ribs, mix(GOLD[2], GOLD[1], 0.35))
        cap = f.box(11, 19, 10, 2) | f.box(11, 44, 10, 2)
        pixel.paint(img, cap, GOLD[0])
        return img
    pixel.paint(img, body, white[2])
    pixel.paint(img, body & (f.xx < 12), white[3])
    pixel.paint(img, body & (f.xx > 20), white[1])
    pixel.paint(img, body & ((f.yy - 21) % 4 == 0), white[1])
    pixel.paint(img, (body & ~pixel.shift(body, 1, 0)) | (body & ~pixel.shift(body, -1, 0)), white[0])
    pixel.rect(img, 11, 19, 10, 2, WOOD[1])
    pixel.rect(img, 11, 44, 10, 2, WOOD[1])
    pixel.rect(img, 12, 19, 8, 1, WOOD[3])
    return img


# On the water --------------------------------------------------------------------------------------

def afloat(state: str, frame: int) -> np.ndarray:
    """Three lanterns on the water, each with its light standing on its head below it."""
    img = pixel.new(4 * T, 2 * T)
    colors = {"gold": ("gold", "gold", "gold"), "pastel": ("pink", "gold", "violet"), "cool": ("blue", "green", "gold"), "red": ("red",) * 3, "weak": ("weak",) * 3}[state]
    for i, (x, y, shape) in enumerate(((11, 5, "round"), (33, 1, "tall"), (52, 9, "round"))):
        dy = (0, 0, 1, 1)[(frame + i * 2) % 4]
        rim, body, middle, _ = LIT[colors[i]]
        lantern(img, x, y + dy, shape, colors[i], "lit", (frame + i) % 4)
        foot = y + dy + 9
        pixel.rect(img, x - 4, foot, 8, 1, mix(rim, DEEP[0], 0.45))
        for k, (w, shade) in enumerate(((5, body), (4, mix(body, rim, 0.6)), (4, rim), (3, mix(rim, DEEP[1], 0.4)), (2, mix(rim, DEEP[1], 0.6)))):
            pixel.rect(img, x - w // 2 + (0, 1, 0, -1)[(frame + k) % 4], foot + 2 + k * 2 - k // 2, w, 1, shade)
    return img


# The order in which the pixels of a 4x4 square light up, so that light can fade without a blur.
ORDER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
ON_BOARDS = {"gold": ("#5f5058", "#7d6558", "#a08060"), "weak": ("#4a4450", "#544a52", "#605252"), "red": ("#5a2c44", "#762c42", "#983446")}


def _fall(img: np.ndarray, strong: np.ndarray, state: str) -> None:
    """Light on boards. `strong` is 1 under the lamp and 0 where it ends; it fades by fewer and fewer pixels."""
    h, w = strong.shape
    yy, xx = np.mgrid[0:h, 0:w]
    rank = (ORDER[yy % 4, xx % 4] + 0.5) / 16
    dim, mid, near = ON_BOARDS[state]
    pixel.paint(img, strong * 1.9 > rank, dim)
    pixel.paint(img, (strong - 0.36) * 1.5 > rank, mid)
    pixel.paint(img, (strong - 0.72) * 1.6 > rank, near)


def pool_of_light(state: str, columns: int = 5, rows: int = 3) -> np.ndarray:
    """What a lantern, a door or a stall throws on the boards."""
    img = pixel.new(columns * T, rows * T)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    far = np.sqrt(((xx + 0.5 - w / 2) / (w / 2)) ** 2 + ((yy + 0.5 - h / 2) / (h / 2)) ** 2)
    _fall(img, (1 - far).clip(0), state)
    return img


def dock_light(state: str) -> np.ndarray:
    """The light of a pair of lamps on the long dock: it covers the boards from rim to rim, and one can see where
    it ends."""
    w, h = 5 * T, 5 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    lamp = [np.sqrt(((xx + 0.5 - x) / 46) ** 2 + ((yy + 0.5 - h / 2) / (h / 2)) ** 2) for x in (6, w - 6)]
    _fall(img, (1 - np.minimum(*lamp)).clip(0) * 0.92, state)
    return img


def shine_on_water(state: str, frame: int) -> np.ndarray:
    """A lamp's light on the sea beside it, broken by the ripples."""
    img = pixel.new(2 * T, 2 * T)
    rim, body, _, _ = LIT[state]
    for i, (y, wide_, shade) in enumerate(((2, 9, body), (6, 7, mix(body, rim, 0.5)), (10, 8, rim), (15, 5, rim), (20, 6, mix(rim, DEEP[1], 0.4)), (26, 3, mix(rim, DEEP[1], 0.6)))):
        x = 16 - wide_ // 2 + (0, 1, 0, -1)[(frame + i) % 4]
        pixel.rect(img, x, y, wide_ - (frame + i) % 2, 1, shade)
        if i < 3:
            pixel.rect(img, x + 2, y + 1, max(1, wide_ - 5), 1, mix(shade, DEEP[1], 0.35))
    return img


def stars_on_water(kind: int, frame: int) -> np.ndarray:
    """The sky lies in the lagoon. Some of it are stars, and some small things that shine when the water moves."""
    img = pixel.new(4 * T, 3 * T)
    glow, violet = RAMP["star_glow"], RAMP["star_violet"]
    spots = (((9, 7, 0), (30, 19, 2), (52, 11, 1), (20, 38, 3), (45, 33, 0), (58, 42, 2)), ((14, 15, 1), (38, 6, 3), (55, 26, 0), (6, 34, 2), (33, 40, 1), (47, 17, 2)),
             ((22, 9, 2), (48, 14, 0), (10, 25, 3), (37, 29, 1), (57, 37, 3), (28, 44, 0)))[kind]
    for i, (x, y, phase) in enumerate(spots):
        step = (frame + phase) % 4
        ramp = violet if i % 3 == 1 else glow
        pixel.put(img, x, y, ramp[3] if step else ramp[4])
        if step in (0, 1):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pixel.put(img, x + dx, y + dy, ramp[2] if step == 0 else ramp[1])
        if step == 0 and i % 2 == 0:
            pixel.put(img, x + 2, y, ramp[1])
            pixel.put(img, x - 2, y, ramp[1])
    return img


def plankton(frame: int) -> np.ndarray:
    """The glow of the lagoon when the core is awake: rings that open wherever a fish turns."""
    img = pixel.new(4 * T, 2 * T)
    g = RAMP["star_glow"]
    yy, xx = np.mgrid[0:2 * T, 0:4 * T]
    for i, (cx, cy) in enumerate(((17, 13), (45, 18))):
        r = 3 + ((frame + i * 2) % 4) * 2.6
        far = ((xx + 0.5 - cx) / r) ** 2 + ((yy + 0.5 - cy) / (r * 0.5)) ** 2
        ring = (far <= 1) & ~((((xx + 0.5 - cx) / (r - 1)) ** 2 + ((yy + 0.5 - cy) / max(0.6, r * 0.5 - 1)) ** 2) <= 1)
        late = (frame + i * 2) % 4
        pixel.paint(img, ring & ((xx + yy) % (2 + late // 2) == 0), (g[3], g[2], g[1], g[0])[late])
    return img


# In the houses -------------------------------------------------------------------------------------

def eaves(rows: int, state: str, beat: int | None = None) -> np.ndarray:
    """Lanterns under the eave of a house or a stall. The picture reaches down to the ground, because a thing is
    drawn in front of a house only when both stand on the same row."""
    one = string(3, state, beat)
    return np.vstack([one, pixel.new(one.shape[1], (rows - 2) * T)])
