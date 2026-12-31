"""What stands and hangs in the Lantern House, and what every room of the Shoals shares: lanterns, windows, doors.

`make_tiles_shoals_interior.py` puts it on a page. Everything was a boat once. The Lantern House is the largest hull
of all, turned over: its back wall is five tiles high, arched like the hull, and full of names.
Things that hang sway by one pixel, four frames to a swing, because every room here floats.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from rooms import IRON, Room
from tiles import Page

DARK, BOARD, DECK, PAINT, PAPER, TAR, ROSE = (RAMP[n] for n in ("raft_dark", "raft_board", "raft_deck", "raft_paint", "raft_paper", "loft_tar", "shell_rose"))
WOOD, PINK, SAIL, GOLD, VIOLET, PEARL = (RAMP[n] for n in ("star_driftwood", "star_sail_pink", "star_sail_yellow", "star_lantern", "star_violet", "pearl_shell"))
BLUE, MINT, ROPE, MANGO, BRASS, BAMBOO = (RAMP[n] for n in ("paper_blue", "paper_mint", "hemp", "mango", "brass", "straw"))
DEEP, SKY, LAGOON, SHALLOW, GLOW = (RAMP[n] for n in ("star_deep", "high_sky", "star_lagoon", "star_shallow", "star_glow"))
INK = "#4d4868"
SWING = (0, 1, 0, -1)
# Paper of a lantern by its color. A lit one is warmed by its flame.
PAPERS = {"gold": SAIL, "pink": PINK, "blue": BLUE, "mint": MINT, "violet": VIOLET}
COLORS = list(PAPERS)


def warm(ramp: list[str]) -> list[str]:
    part = 0.4 if ramp in (SAIL, PINK) else 0.06  # gold in blue paper only makes it gray
    return [ramp[0], blend(ramp[1], GOLD[1], part), blend(ramp[2], GOLD[2], part), blend(ramp[3], GOLD[3], part + 0.05), GOLD[4]]


# Paper and names -------------------------------------------------------------------------------------

def names(img: np.ndarray, area: np.ndarray, top: int, low: int, seed: int) -> None:
    """Name labels on strings, row under row. Each is somebody whom somebody would like to see come home."""
    dice = np.random.default_rng(seed)
    h, w = area.shape
    papers = [PAPER[2], PAPER[3], blend(PAPER[2], PAPER[1], 0.35), PAPER[3], blend(PAPER[3], PAPER[2], 0.5), PINK[3], SAIL[3], BLUE[3], MINT[3], VIOLET[3]]
    string = blend(DECK[1], ROPE[2], 0.45)
    for y in range(top, low - 4, 6):
        for x in range(w):
            if area[y, x]:
                pixel.put(img, x, y, string)
        x = int(dice.integers(0, 3)) if w > 16 else 0
        while x < w:
            wide = 4 if w <= 16 else int(dice.integers(3, 6))
            pick = int(dice.integers(0, 16))
            drop = int(dice.integers(0, 5) == 0)
            blank = int(dice.integers(0, 40)) == 0 and w > 16
            if not blank and (x + wide > w or not area[y:min(y + 6, h), x:x + wide].all()):
                x += 1
                continue
            if not blank:
                paper = papers[pick % 5] if pick < 11 else papers[pick - 6]
                pixel.rect(img, x, y + drop, wide, 5, paper)
                pixel.rect(img, x, y + 4 + drop, wide, 1, blend(paper, DECK[1], 0.45))
                line = blend(paper, INK, 0.5)
                pixel.rect(img, x + 1, y + 1 + drop, wide - 2, 1, line)
                pixel.rect(img, x + 1, y + 3 + drop, max(1, wide - 3), 1, line)
            x += wide + 1


def lantern(f: Room, cx: float, top: int, color: str, shape: str = "round", lit: bool = False) -> np.ndarray:
    """A paper lantern over bamboo hoops, between two caps of wood."""
    r = warm(PAPERS[color]) if lit else PAPERS[color]
    if shape == "flat":  # folded, as it lies in a drawer
        body = f.oval(cx, top + 2.5, 6, 1.7)
        return f.merge([f.fill((body, r[2]), (body & (f.yy < top + 2), r[3])), f.paint((int(cx) - 2, top, 4, 1, WOOD[1]))])
    rx, ry = (6.0, 5.4) if shape == "round" else (4.6, 6.4)
    tall = round(ry * 2)
    body = f.oval(cx, top + 1 + ry, rx, ry) & (f.yy >= top + 1) & (f.yy < top + 1 + tall)
    left = f.oval(cx - 1.6, top + ry, rx - 2.4, ry - 1.8)
    parts = [(body, r[2]), (body & (f.xx > cx + rx * 0.45), r[1] if not lit else r[2]), (left & body, r[3])]
    if lit:
        parts += [(f.oval(cx, top + ry + 1.4, rx - 1.8, ry - 1.8), r[3]), (f.oval(cx, top + ry + 2, rx - 3.2, ry - 2.8), r[4])]
    parts.append((body & ((f.yy - top) % 3 == 0), blend(r[2], r[1], 0.55)))
    caps = f.paint((int(cx) - 2, top, 4, 1, WOOD[2]), (int(cx) - 2, top + 1 + tall, 4, 1, WOOD[1]))
    return f.merge([f.fill(*parts), caps])


def lantern_light(f: Room, cx: float, top: int, color: str, shape: str, frame: int) -> np.ndarray:
    """The same with its flame, for the layer that night does not dim. It breathes."""
    r = warm(PAPERS[color])
    rx, ry = (6.0, 5.4) if shape == "round" else (4.6, 6.4)
    grow = (0.0, 0.4, 0.7, 0.3)[frame]
    body = f.oval(cx, top + 1 + ry, rx, ry)
    parts = [(body, r[2]), (f.oval(cx, top + ry + 1.2, rx - 1.6 + grow, ry - 1.6 + grow), r[3]), (f.oval(cx, top + ry + 1.8, rx - 3.2 + grow, ry - 2.8 + grow), r[4]),
             (body & ((f.yy - top) % 3 == 0), blend(r[2], r[3], 0.3))]
    return f.fill(*parts, line=False)


def skeleton(f: Room, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """Hoops of split bamboo that have no paper yet."""
    ring = f.oval(cx, cy, rx, ry) & ~f.oval(cx, cy, rx - 1, ry - 1)
    inner = f.oval(cx, cy, rx * 0.45, ry) & ~f.oval(cx, cy, max(0.6, rx * 0.45 - 1), ry - 1)
    bands = (f.yy == round(cy - ry / 3)) | (f.yy == round(cy + ry / 3))
    return f.fill((inner, BAMBOO[1]), (f.oval(cx, cy, rx, ry) & bands, BAMBOO[2]), (ring, BAMBOO[3]), line=False)


def sway(img: np.ndarray, frame: int, knee: int = 0) -> np.ndarray:
    """What hangs below row `knee` moves by a pixel. Its rope stays where it is tied."""
    out = pixel.move(img, SWING[frame], 0)
    out[:knee] = img[:knee]
    return out


# The Lantern House -----------------------------------------------------------------------------------

GABLE = (352, 80)
WINDOW = (128, 16, 96, 48)  # where the stern window stands in the gable


def hull(w: int, h: int, back: int = 0) -> np.ndarray:
    """The inside of the turned-over hull, `back` pixels in from its planks."""
    xx = np.arange(w) + 0.5
    half = w / 2 - back
    u = np.clip(np.abs(xx - w / 2) / half, 0, 1)
    top = h - (h - 3 - back) * steady.power(1 - steady.power(u, 2.6), 0.5)
    yy = np.arange(h)[:, None]
    return (yy >= top[None, :]) & (np.abs(xx - w / 2) < half)[None, :]


def gable() -> np.ndarray:
    """The end of the hull. One old label hangs at the left edge, straighter than all the others."""
    w, h = GABLE
    img = pixel.new(w, h)
    pixel.rect(img, 0, 0, w, h, DARK[1])
    yy, xx = np.mgrid[0:h, 0:w]
    outer, inner = hull(w, h), hull(w, h, 8)
    for back, color in ((0, WOOD[0]), (1, WOOD[1]), (2, WOOD[3]), (3, WOOD[2]), (6, WOOD[1]), (7, WOOD[0])):
        pixel.paint(img, hull(w, h, back), color)
    band = hull(w, h, 3) & ~hull(w, h, 6)
    for x in range(8, w, 19):  # pegs, and the seams where two timbers of the rib meet
        pixel.paint(img, band & (xx == x), WOOD[1])
        pixel.paint(img, band & (xx == x + 1), WOOD[4])
    pixel.paint(img, inner, blend(DECK[1], DECK[0], 0.35))
    for back in range(16, 60, 8):
        pixel.paint(img, hull(w, h, back) & ~hull(w, h, back + 1), blend(DECK[1], DECK[0], 0.7))
    x, y, ww, wh = WINDOW
    old = (xx >= 13) & (xx < 28) & (yy >= 58)
    free = inner & ~((xx >= x + 2) & (xx < x + ww - 2) & (yy >= y) & (yy < y + wh + 1)) & ~old & (yy < 75)
    names(img, free, 11, 76, 7)
    # The keel, and the sill under everything.
    pixel.rect(img, w // 2 - 12, 2, 24, 7, WOOD[1])
    pixel.rect(img, w // 2 - 11, 3, 22, 1, WOOD[3])
    pixel.rect(img, w // 2 - 11, 4, 22, 3, WOOD[2])
    for k, color in enumerate((WOOD[4], WOOD[2], WOOD[1], WOOD[0])):
        pixel.paint(img, inner & (yy == 76 + k), color)
    # The old label: yellowed, on a nail of its own, in a careful and upright hand.
    for sx in range(13, 28):
        pixel.put(img, sx, 58, blend(DECK[1], ROPE[2], 0.45))
    pixel.rect(img, 15, 60, 13, 10, DECK[0])
    old_paper = blend(PAPER[2], SAIL[2], 0.45)
    pixel.rect(img, 14, 60, 13, 9, old_paper)
    pixel.rect(img, 14, 60, 13, 1, PAPER[3])
    pixel.rect(img, 14, 68, 13, 1, blend(PAPER[1], DECK[1], 0.3))
    pixel.grid(img, 15, 62, "o.o......o.\no.o.o.o..o.\n...........\no.o.o......\nooo.o.oo.o.", {"o": blend(INK, old_paper, 0.12)})
    pixel.put(img, 20, 59, BRASS[3])
    return img


def stern_window(look: str, frame: int) -> np.ndarray:
    """The stern window of some great ship. Behind it lie the Eye, the other rafts, and the end of the sea."""
    f = Room(6, 3)
    arch = f.oval(48, 27, 45, 25) & (f.yy < 27) | f.box(3, 27, 90, 19)
    glass = f.oval(48, 27, 41, 21.4) & (f.yy < 27) | f.box(7, 27, 82, 15)
    if look == "day":
        parts = [(glass, SKY[2]), (glass & (f.yy > 19), SKY[3]), (glass & (f.oval(28, 18, 10, 2.6) | f.oval(34, 16, 6, 2.6) | f.oval(68, 14, 9, 2)), SKY[4]),
                 (glass & (f.yy >= 29), LAGOON[2]), (glass & (f.yy >= 35), SHALLOW[2]), (glass & (f.yy == 29), LAGOON[1])]
    else:
        parts = [(glass, DEEP[1]), (glass & (f.yy > 15), DEEP[2]), (glass & (f.yy == 15) & (f.xx % 2 == 0), DEEP[2]), (glass & (f.yy > 24), blend(DEEP[2], VIOLET[1], 0.5)),
                 (glass & (f.yy == 24) & (f.xx % 2 == 0), blend(DEEP[2], VIOLET[1], 0.5)), (glass & (f.yy >= 29), DEEP[1]), (glass & (f.yy >= 34), DEEP[2])]
    view = [f.fill(*parts, line=False)]
    dice = np.random.default_rng(11)
    spots = pixel.new(f.w, f.h)
    if look != "day":
        for k in range(26):
            x, y = int(dice.integers(8, 88)), int(dice.integers(7, 26))
            pixel.put(spots, x, y, (PEARL[4], VIOLET[3], VIOLET[2])[k % 3] if (k + frame) % 7 else VIOLET[1])
    # Three neighbors, with a roof of sail each.
    for x, y, wide, r in ((14, 29, 12, PINK), (34, 30, 9, SAIL), (66, 29, 14, SAIL)):
        dark = look != "day"
        pixel.rect(spots, x, y, wide, 2, blend(WOOD[1], DEEP[0], 0.6) if dark else WOOD[2])
        for k in range(4):
            pixel.rect(spots, x + 1 + k, y - 1 - k, wide - 2 - 2 * k, 1, blend(r[1], DEEP[1], 0.65) if dark else r[2])
        lights = {"festival": 3, "fading": 1}.get(look, 0)
        for k in range(lights):
            lx = x + 2 + k * 4
            pixel.put(spots, lx, y, GOLD[3])
            for d in range(3, 3 + 2 * lights, 2):
                pixel.rect(spots, lx - (d // 2 + frame) % 2, y + d, 2, 1, blend(GOLD[2], DEEP[2], 0.35))
    if look == "festival":  # lanterns on their way up
        for k, (x, y) in enumerate(((22, 21), (29, 14), (40, 23), (45, 10), (54, 17), (61, 22), (73, 13), (80, 21), (52, 26), (35, 18))):
            pixel.rect(spots, x, y - (frame + k) % 2, 2, 2, (GOLD[2], PINK[3], GOLD[3], BLUE[3], MINT[3])[k % 5])
    for k, (x, y, n) in enumerate(((11, 38, 5), (28, 40, 7), (47, 36, 6), (58, 39, 5), (78, 37, 6), (50, 33, 4))):
        pixel.rect(spots, x + (frame + k) % 2, y, n, 1, SHALLOW[4] if look == "day" else (GLOW[1] if look != "dark" else DEEP[3]))
    spots[~glass] = 0
    view.append(f.layer(spots, line=False))
    frame_wood = arch & ~glass
    bars = glass & ((f.xx == 27) | (f.xx == 28) | (f.xx == 47) | (f.xx == 48) | (f.xx == 67) | (f.xx == 68) | (f.yy == 27))
    wood = f.fill((frame_wood, WOOD[2]), (frame_wood & ~pixel.shift(arch, 1, 1), WOOD[4]), (frame_wood & ~pixel.shift(arch, -1, 0) & (f.yy > 20), WOOD[1]), (bars, WOOD[2]), (bars & ((f.xx == 27) | (f.xx == 47) | (f.xx == 67)), WOOD[3]))
    sill = f.paint((1, 43, 94, 4, WOOD[3]), (1, 43, 94, 1, WOOD[4]), (1, 46, 94, 1, WOOD[1]))
    carved = f.paint((45, 2, 6, 5, BRASS[2]), (45, 2, 5, 1, BRASS[4]), (47, 3, 2, 3, BRASS[1]), line=True)
    return f.end([*view, wood, sill, carved])


STRING = ((46, "gold", "round", 5), (62, "pink", "tall", 9), (78, "blue", "round", 4), (94, "gold", "tall", 8), (110, "violet", "round", 5))
HULL_END = 36  # where the rope is tied to the rib


def rope_at(x: float, left: bool) -> int:
    """Height of the rope over the hall: low at the hull, high at the window, with a belly between."""
    t = ((x if left else 128 - x) - HULL_END) / (128 - HULL_END)
    return round(31 - 23 * t + 26 * t * (1 - t))


def festoon(side: str, look: str, frame: int) -> np.ndarray:
    """A rope from the hull to the window. The lanterns on it wait for their evening."""
    f = Room(8, 5)
    left = side == "left"
    layers = []
    rope = pixel.new(f.w, f.h)
    for x in range(HULL_END if left else 0, 128 if left else 128 - HULL_END):
        y = rope_at(x, left)
        pixel.put(rope, x, y, ROPE[3] if x % 3 else ROPE[1])
        pixel.put(rope, x, y + 1, DECK[0])
    for k, (x, color, shape, drop) in enumerate(STRING):
        x = x if left else 128 - x
        y = rope_at(x, left)
        push = (0, 1, 0, -1)[(frame * 2 + k) % 4]
        if look == "empty":
            layers.append(f.paint((x, y + 1, 1, 3, IRON[2]), (x - 1, y + 4, 1, 1, IRON[2]), line=False))
            continue
        kind = "flat" if look == "waiting" and k % 3 == 1 else shape
        pixel.rect(rope, x, y + 1, 1, drop, ROPE[2])
        layers.append(lantern(f, x + 0.5 + push, y + drop + 1, color, kind, look == "lit"))
        tail = y + drop + (4 if kind == "flat" else 14 if kind == "round" else 16)
        layers.append(f.paint((x + push, tail, 1, 3, PINK[2] if color != "pink" else SAIL[2]), line=False))
        if kind != "flat" and k % 2 == 0:  # the label with the name
            layers.append(f.paint((x + 3 + push, tail - 1, 3, 4, PAPER[3]), (x + 4 + push, tail, 1, 2, blend(PAPER[3], INK, 0.5)), line=False))
    return f.raw([f.layer(rope, line=False), f.end(layers)])


def festoon_light(side: str, frame: int) -> np.ndarray:
    f = Room(8, 5)
    left = side == "left"
    layers = []
    for k, (x, color, shape, drop) in enumerate(STRING):
        x = x if left else 128 - x
        push = (0, 1, 0, -1)[(frame * 2 + k) % 4]
        layers.append(lantern_light(f, x + 0.5 + push, rope_at(x, left) + drop + 1, color, shape, (frame * 2 + k) % 4))
    return f.raw(layers)


def hanging(color: str, frame: int, lit: bool = False) -> np.ndarray:
    """One lantern on a long string from the roof."""
    f = Room(1, 4)
    shape = "round" if COLORS.index(color) % 2 == 0 else "tall"
    if lit:
        return f.raw([lantern_light(f, 8 + SWING[frame], 18, color, shape, frame)])
    string = f.paint((7, 0, 1, 18, ROPE[1]), line=False)
    tail = 31 if shape == "round" else 33
    return sway(f.raw([string, f.end([lantern(f, 8, 18, color, shape), f.paint((7, tail, 1, 4, PINK[2] if color != "pink" else SAIL[2]), (8, tail + 1, 1, 3, PINK[1] if color != "pink" else SAIL[1]), line=False)])]), frame, 12)


def blank_one(lit: bool, frame: int = 0) -> np.ndarray:
    """The lantern without a name, on a stand of three old oars. It is the first to be lit, every year."""
    f = Room(2, 3)
    if lit:
        grow = (0.0, 0.4, 0.8, 0.4)[frame]
        body = f.oval(16, 14, 8, 8)
        return f.raw([f.rays(16, 14, 11, frame, GOLD[3]), f.fill((body, "#fff1cf"), (f.oval(16, 15, 6 + grow, 6 + grow), "#fff9e6"), (f.oval(16, 16, 3.4 + grow, 3.6 + grow), "#ffffff"), (body & ((f.yy - 6) % 4 == 0), GOLD[3]), line=False)])
    w = WOOD
    legs = f.fill((f.stroke((15, 25), (6, 45)) | f.stroke((14, 25), (5, 45)) | f.stroke((16, 25), (25, 45)) | f.stroke((17, 25), (26, 45)), w[2]), (f.stroke((14, 25), (5, 45)) | f.stroke((16, 25), (25, 45)), w[3]))
    mid = f.paint((15, 24, 3, 22, w[2]), (15, 24, 1, 22, w[4]), (4, 43, 3, 4, w[3]), (25, 43, 3, 4, w[2]), (14, 44, 5, 3, w[2]))
    lash = f.paint((13, 27, 7, 3, ROPE[3]), (13, 28, 7, 1, ROPE[1]))
    tray = f.paint((9, 23, 14, 3, w[3]), (9, 23, 14, 1, w[4]), (9, 25, 14, 1, w[1]))
    body = f.oval(16, 14, 8, 8)
    paper = f.fill((body, "#eee9e2"), (body & (f.xx > 20), "#d3cbc9"), (f.oval(13.4, 12, 4.6, 5), "#fffdf6"), (body & ((f.yy - 6) % 4 == 0), "#cfc5bd"))
    caps = f.paint((13, 5, 6, 2, w[2]), (13, 5, 6, 1, w[3]), (13, 21, 6, 2, w[1]), (15, 2, 2, 3, ROPE[2]))
    return f.end([legs, mid, lash, tray, paper, caps], (17, 46, 13, 1.6))


def kept_lantern() -> np.ndarray:
    """All the others are folded away. This one is not, and there is a cloth under it, so that it does not stand hard."""
    f = Room(1, 2)
    r = RAMP["harbor_teal"]
    w = WOOD
    stool = f.paint((2, 21, 12, 3, w[3]), (2, 21, 12, 1, w[4]), (3, 24, 2, 7, w[2]), (11, 24, 2, 7, w[1]), (5, 27, 6, 1, w[1]))
    cloth = f.paint((3, 19, 10, 3, SAIL[3]), (3, 21, 10, 1, SAIL[2]), (4, 22, 2, 1, SAIL[2]), (9, 22, 3, 1, SAIL[2]))
    body = f.oval(8, 12.5, 6, 6)
    paper = f.fill((body, r[2]), (body & (f.xx > 10), r[1]), (f.oval(6.4, 11, 3, 3.6), r[3]), (body & ((f.yy - 6) % 3 == 0), r[1]))
    return f.end([stool, cloth, paper, f.paint((6, 5, 4, 2, w[2]), (6, 18, 4, 1, w[1]), (7, 2, 1, 3, ROPE[3])), f.paint((10, 15, 4, 5, PAPER[3]), (11, 17, 2, 1, PAPER[2]))], (9, 30, 6, 1.4))


def jar(f: Room, x: int, y: int, ramp: list[str], brushes: tuple[tuple[int, int, str], ...]) -> list[np.ndarray]:
    sticks = [f.fill((f.stroke((x + 3, y + 2), (x + 3 + dx, y - tall)), BAMBOO[2]), (f.box(x + 3 + dx, y - tall - 2, 1, 3), tip)) for dx, tall, tip in brushes]
    return [*sticks, f.paint((x, y, 6, 7, ramp[2]), (x, y, 2, 7, ramp[3]), (x + 5, y, 1, 7, ramp[1]), (x, y, 6, 1, ramp[0]), (x, y + 4, 6, 1, ramp[1]))]


def work_table() -> np.ndarray:
    """Forty years of lanterns have been made on this rowing boat. It still has its name on it, under the glue."""
    f = Room(6, 2)
    p = PAINT
    body = f.shape([(2, 18), (94, 18), (90, 26), (82, 30), (14, 30), (6, 27)])
    boat = f.fill((body, p[2]), (body & (f.yy < 21), p[3]), (body & (f.yy == 23), p[1]), (body & (f.yy > 26), p[1]), (body & (f.yy == 27), PINK[2]),
                  (body & f.box(34, 24, 4, 2), WOOD[3]), (body & f.box(61, 22, 5, 1), WOOD[3]))
    letters = f.words("PATIENCE", 40, 21, blend(p[2], p[0], 0.75))
    top = f.paint((0, 9, 96, 9, WOOD[3]), (0, 9, 96, 1, WOOD[4]), (0, 13, 96, 1, WOOD[2]), (0, 17, 96, 2, WOOD[1]), (22, 11, 9, 1, WOOD[2]), (66, 15, 12, 1, WOOD[2]))
    feet = f.paint((12, 28, 6, 3, WOOD[1]), (78, 28, 6, 3, WOOD[1]))
    papers = [f.paint((4 + k, 10 - k, 13, 6, r[3]), (4 + k, 15 - k, 13, 1, r[1]), (16 + k, 10 - k, 1, 6, r[2])) for k, r in enumerate((BLUE, PINK, SAIL))]
    glue = [f.paint((26, 8, 7, 6, IRON[2]), (26, 8, 2, 6, IRON[3]), (32, 8, 1, 6, IRON[1]), (27, 8, 5, 1, PAPER[3]), (25, 9, 1, 3, IRON[1])), f.fill((f.stroke((30, 8), (34, 1)), BAMBOO[3]), (f.stroke((31, 6), (31, 7)), PAPER[3]))]
    half = f.oval(45, 7, 7, 7)
    # Half of this one has its paper, the other half waits.
    piece = [skeleton(f, 45, 7, 7, 7), f.fill((half & (f.xx < 45), PINK[2]), (half & (f.xx < 42), PINK[3]), (half & (f.xx < 45) & (f.yy % 4 == 0), PINK[1])), f.paint((43, 14, 5, 1, WOOD[1]), line=False)]
    knife = f.merge([f.paint((56, 13, 7, 2, RAMP["steel"][3]), (56, 14, 7, 1, RAMP["steel"][1])), f.paint((63, 13, 4, 2, PINK[1]), (55, 11, 1, 1, PAPER[4]), (57, 10, 2, 1, PAPER[4]), (60, 11, 1, 1, PAPER[4]))])
    strips = f.fill(*[(f.stroke((68, 10 + k), (81, 9 + k)), BAMBOO[4 - k % 3]) for k in range(4)])
    pot = jar(f, 85, 6, MINT, ((-1, 4, PINK[2]), (1, 6, DARK[2]), (3, 3, PAPER[4])))
    return f.end([feet, boat, letters, top, *papers, *glue, *piece, knife, strips, *pot], (49, 30, 46, 1.6))


def name_table(look: str) -> np.ndarray:
    """An old hatch cover on four short legs. Ink, a brush, and strips of paper as wide as one name."""
    f = Room(4, 2)
    w = WOOD
    legs = f.paint((3, 20, 4, 11, w[2]), (3, 20, 1, 11, w[3]), (57, 20, 4, 11, w[1]), (57, 20, 1, 11, w[2]))
    top = f.paint((1, 8, 62, 12, w[2]), (1, 8, 62, 1, w[4]), (1, 8, 1, 12, w[4]), (1, 19, 62, 3, w[1]), (1, 20, 62, 1, w[2]))
    img = pixel.new(f.w, f.h)
    for y in range(10, 18, 3):
        for x in range(4, 60, 4):
            pixel.rect(img, x, y, 2, 1, w[0])
            pixel.rect(img, x, y + 1, 2, 1, w[1])
    cloth = f.paint((14, 8, 36, 12, SAIL[3]), (14, 8, 36, 1, SAIL[4]), (14, 20, 36, 5, SAIL[2]), (14, 24, 36, 1, SAIL[1]), (14, 21, 36, 1, PINK[2]), (14, 23, 36, 1, PINK[2]), (49, 8, 1, 17, SAIL[2]))
    fringe = f.dots([(x, 25, SAIL[1]) for x in range(15, 50, 2)])
    pile = f.merge([f.paint((17 + k % 2, 14 - k, 9, 3, PAPER[3]), (17 + k % 2, 16 - k, 9, 1, PAPER[1])) for k in range(4)])
    stone = f.fill((f.oval(43, 14, 5, 3), DARK[2]), (f.oval(43, 13.6, 3.6, 1.8), "#171326"), (f.box(41, 12, 2, 1), VIOLET[2]))
    brush = f.fill((f.stroke((33, 11), (40, 8)), BAMBOO[2]), (f.stroke((36, 9), (40, 8)), BAMBOO[4]), (f.stroke((30, 12), (32, 11)), "#2a2540"))
    rest = f.paint((36, 11, 3, 2, ROSE[3]), (36, 12, 3, 1, ROSE[1]))
    layers = [legs, top, f.layer(img, line=False), cloth, fringe, pile, stone, rest, brush, lantern(f, 56, 3, "gold"), f.paint((57, 16, 4, 5, PAPER[3]), (57, 20, 4, 1, PAPER[1]))]
    layers += jar(f, 4, 9, BLUE, ((0, 5, DARK[2]), (2, 3, PAPER[4])))
    if look == "written":
        layers.append(f.merge([f.paint((27, 14, 13, 4, PAPER[4]), (27, 17, 13, 1, PAPER[1])), f.fill((f.stroke((29, 15), (31, 16)) | f.stroke((33, 15), (34, 16)) | f.stroke((36, 15), (38, 15)) | f.stroke((36, 16), (37, 16)), INK), line=False)]))
    return f.end(layers, (33, 30, 30, 1.6))


def paper_rack(color: str, frame: int) -> np.ndarray:
    """Wet paper on a line between two spars. One can hardly see past it."""
    f = Room(3, 3)
    w = WOOD
    gap = color == "gap"  # one sheet is folded up, and one can see through
    color = "blue" if gap else color
    r = PAPERS[color]
    posts = f.paint((1, 3, 3, 43, w[2]), (1, 3, 1, 43, w[4]), (44, 3, 3, 43, w[1]), (44, 3, 1, 43, w[2]), (0, 45, 6, 2, w[1]), (42, 45, 6, 2, w[1]), (1, 40, 46, 2, w[2]), (1, 40, 46, 1, w[3]), (0, 5, 48, 2, w[3]), (0, 5, 48, 1, w[4]))
    sheets = []
    others = [n for n in ("pink", "gold", "blue", "mint") if n != color]
    for k in range(3):
        x, tone = 5 + k * 13, r if k != 1 else PAPERS[others[COLORS.index(color) % 3]]
        lean = SWING[(frame + k) % 4]
        long = (32, 29, 33)[k] if not gap or k != 1 else 11
        img = pixel.new(f.w, f.h)
        for y in range(7, 7 + long):
            dx = lean if y > 7 + long * 0.55 else 0
            pixel.rect(img, x + dx, y, 12, 1, tone[2] if y % 11 != 6 else blend(tone[2], tone[1], 0.35))
            pixel.rect(img, x + dx, y, 3, 1, tone[3])
            pixel.rect(img, x + dx + 11, y, 1, 1, blend(tone[2], tone[1], 0.6))
        dx = lean
        for i in range(0, 12, 3):  # an edge that was torn, not cut
            pixel.rect(img, x + dx + i, 7 + long, 2, 1, tone[2])
        for px, py in () if long < 20 else (((4, 13), (8, 22)), ((6, 9), (3, 19)), ((7, 16), (4, 26)))[k]:  # petals in the pulp
            pixel.put(img, x + px, 7 + py, tone[1])
            pixel.put(img, x + px + 1, 7 + py, tone[4])
        sheets.append(f.layer(img))
        sheets.append(f.paint((x + 1, 4, 2, 5, w[3]), (x + 9, 4, 2, 5, w[3]), (x + 1, 8, 2, 1, w[1]), (x + 9, 8, 2, 1, w[1])))
    return f.end([posts, *sheets], (25, 46, 23, 1.4))


def paper_rolls() -> np.ndarray:
    """A tall crab pot full of rolled paper."""
    f = Room(1, 3)
    layers = []
    for x, top, color in ((2, 9, "blue"), (10, 6, "mint"), (6, 3, "pink"), (3, 15, "gold"), (9, 13, "violet")):
        r = PAPERS[color]
        layers.append(f.merge([f.paint((x, top, 4, 34, r[2]), (x, top, 1, 34, r[3]), (x + 3, top, 1, 34, r[1])), f.paint((x, top, 4, 2, r[4]), (x + 1, top, 2, 1, r[1]))]))
    pot = f.box(1, 27, 14, 19)
    mesh = pot & (((f.xx + f.yy) % 5 == 0) | ((f.xx - f.yy) % 5 == 0))
    basket = f.fill((mesh, WOOD[1]), (f.box(1, 27, 14, 2) | f.box(1, 36, 14, 1) | f.box(1, 44, 14, 2), WOOD[3]), (f.box(1, 28, 14, 1) | f.box(1, 45, 14, 1), WOOD[1]))
    return f.end([*layers, f.fill((pot, blend(DECK[1], DECK[0], 0.4))), basket], (9, 46, 7, 1.4))


def folded_stack(size: int) -> np.ndarray:
    """Lanterns, folded flat and tied up in tens. It is astonishing how little room they need."""
    f = Room(size, 2)
    piles = ((8, 9),) if size == 1 else ((8, 8), (24, 6), (16, 9))
    layers = []
    for n, (cx, count) in enumerate(piles):
        low = 27 if size == 2 and n < 2 else 29
        discs = []
        for k in range(count):
            r = PAPERS[COLORS[(k * 2 + n) % 5]]
            y = low - k * 2.4
            disc = f.oval(cx, y, 6.6, 2.2)
            discs.append(f.fill((disc, r[2]), (disc & (f.xx < cx - 2), r[3]), (disc & (f.yy > y), blend(r[2], r[1], 0.6)), (disc & (f.xx > cx + 4), r[1])))
        top = int(low - count * 2.4)
        discs.append(f.fill((f.box(int(cx) - 1, top + 1, 2, int(low) - top + 1), ROPE[3]), (f.box(int(cx), top + 1, 1, int(low) - top + 1), ROPE[1]), line=False))
        discs.append(f.paint((int(cx) - 3, top + 1, 2, 1, ROPE[4]), (int(cx) + 2, top + 1, 2, 1, ROPE[4])))
        layers.append(f.merge(discs))
    return f.end(layers, (f.w / 2 + 1, 30, f.w / 2 - 1, 1.5))


DUCK = """
.....bbbb.......
.....bBBb.......
...bbbbbbbb.....
....yyyyyy......
...yYYykyyy.....
...YYyyyyyoo....
...yYyyyyyooo...
....yyyyyy......
.y..yYYyyyy.....
yyyYYYYyyyyyy...
yYyYyyyyyyyyyy..
qyyyyyqqqyyyyq..
.qyyyqyyyqyyyq..
..qqyyyyyyyqq...
....qqqqqqq.....
"""
WHALE = """
...............s..s.
................ss..
.................s..
b...b....bbbbbbbb...
bb.bb..bbBBBBBbbbb..
.bbb.bbbBBbbbbbkbbb.
..bbbbbbbbbbbbbbbbb.
...bbbbbbbbbbbbbmmm.
....dbbbwwwwwwwwww..
......ddwdwdwdww....
"""
FACE = """
......gG....
.....gg.....
...mmmmmm...
..mMMMmmmm..
.mMMmmmmmmm.
.mMkkmmkkmm.
.mMkkmmkkmm.
.mMmmmmmmmo.
.mmmkmmkmmo.
.ommmkkmmoo.
..ommmmmoo..
...oooooo...
"""


def silly_shelf() -> np.ndarray:
    """She is calm and exact on every evening but one. On that one she makes a duck in a hat."""
    f = Room(3, 3)
    w = WOOD
    back = f.paint((2, 3, 44, 42, blend(w[1], w[0], 0.35)), (2, 3, 2, 43, w[3]), (44, 3, 2, 43, w[1]), (1, 1, 46, 3, w[3]), (1, 1, 46, 1, w[4]), (2, 24, 44, 3, w[3]), (2, 24, 44, 1, w[4]), (2, 26, 44, 1, w[1]), (2, 43, 44, 3, w[2]), (2, 43, 44, 1, w[3]))
    duck = f.grid(DUCK, {"y": GOLD[2], "Y": GOLD[3], "q": GOLD[1], "o": MANGO[1], "b": BLUE[1], "B": BLUE[2], "k": INK}, 4, 9)
    whale = f.grid(WHALE, {"b": BLUE[2], "B": BLUE[3], "d": BLUE[1], "w": PAPER[3], "k": INK, "m": INK, "s": SHALLOW[2]}, 22, 14)
    face = f.grid(FACE, {"m": MANGO[2], "M": MANGO[3], "o": MANGO[1], "k": MANGO[0], "g": MINT[1], "G": MINT[2]}, 5, 31)
    fish = f.grid("""
......ppp.......
....pppppp...p..
..ppPPppppp.pp..
.pggpPggpppppp..
pgcgggcgPppppq..
mpggpPggpppppq..
.ppppppppqq.qq..
..qpppppqq...q..
....qqqq........
""", {"p": PINK[2], "P": PINK[3], "q": PINK[1], "g": BRASS[2], "c": "#e6f6f4", "m": PINK[0]}, 24, 33)
    return f.end([back, duck, whale, face, fish], (25, 46, 23, 1.2))


def kettle_stove(frame: int) -> np.ndarray:
    """A small stove, a kettle that is never off it, and dry towels: for whoever comes in dripping."""
    f = Room(3, 3)
    i, w = IRON, WOOD
    stove = f.merge([f.paint((3, 27, 16, 17, i[1]), (3, 27, 16, 2, i[3]), (3, 27, 2, 17, i[2]), (17, 29, 2, 15, i[0]), (4, 44, 2, 3, i[0]), (16, 44, 2, 3, i[0])), f.paint((6, 32, 10, 7, i[0]), (7, 33, 8, 5, MANGO[1]), (8, 35, 6, 3, MANGO[2]), (9, 36, 4, 2, MANGO[3]), (10, 33, 1, 5, i[0]), (13, 33, 1, 5, i[0]))])
    pot = f.fill((f.oval(11, 21, 6, 5) & (f.yy < 26), MINT[1]), (f.oval(9.6, 19.6, 3.4, 2.8), MINT[2]), (f.stroke((16, 21), (20, 17)) | f.stroke((16, 22), (20, 18)), MINT[1]), (f.box(9, 15, 4, 1), MINT[0]), (f.box(10, 13, 2, 2), BRASS[3]))
    handle = f.fill((f.stroke((6, 17), (8, 11)) | f.stroke((8, 11), (14, 11)) | f.stroke((14, 11), (16, 17)), w[1]), line=False)
    steam = f.dots([(20 + dx, y, "#f4f1ea") for dx, y in (((1, 14), (2, 13), (1, 9), (2, 8)), ((1, 13), (2, 12), (3, 12), (2, 7)), ((2, 11), (3, 10), (1, 6), (2, 14)), ((3, 10), (2, 9), (2, 5), (1, 15)))[frame]])
    rail = f.paint((25, 14, 2, 32, w[2]), (25, 14, 1, 32, w[4]), (44, 14, 2, 32, w[1]), (24, 16, 23, 2, w[3]), (24, 16, 23, 1, w[4]), (25, 38, 21, 2, w[1]))
    towels = [f.merge([f.paint((x, 15, 7, tall, r[2]), (x, 15, 2, tall, r[3]), (x, 13 + tall, 7, 2, r[1]), (x, 9 + tall, 7, 1, PAPER[4]), (x, 11 + tall, 7, 1, PAPER[4]))]) for x, tall, r in ((27, 20, PINK), (36, 17, BLUE))]
    cups = [f.paint((x, 24, 4, 3, r[2]), (x, 24, 4, 1, r[4]), (x + 4, 25, 1, 1, r[2])) for x, r in ((3, SAIL),)]
    return f.raw([f.end([stove, pot, handle, *cups, rail, *towels], (25, 46, 22, 1.4)), steam])


def tern_nest(frame: int) -> np.ndarray:
    """A lantern that was never finished, because a tern moved in."""
    f = Room(1, 1)
    puff = 1 if frame == 2 else 0
    nest = f.fill((f.oval(8, 12, 6.4, 3), BAMBOO[2]), (f.oval(8, 11, 5, 1.8), BAMBOO[1]), (f.oval(8, 12, 6.4, 3) & ((f.xx + f.yy) % 3 == 0), BAMBOO[3]))
    bird = f.grid("...kkk..\n..kkkkk.\nookwwkw.\n..wwwwww\n.wwggggw\n.wwwggww\n..wwwww.", {"k": DARK[2], "w": "#fffdf6", "g": "#cfd3dc", "o": MANGO[1]}, 4, 5 - puff)
    return f.end([skeleton(f, 8, 8, 7.4, 7.4), bird, nest], (9, 15, 6, 1))


def bamboo_barrel() -> np.ndarray:
    f = Room(1, 2)
    canes = [f.paint((x, top, 2, 19 - top, BAMBOO[2 + k % 2]), (x, top, 1, 19 - top, BAMBOO[4 - k % 2]), (x, top + 5, 2, 1, BAMBOO[1])) for k, (x, top) in enumerate(((3, 5), (6, 1), (9, 3), (12, 6), (5, 8), (8, 9), (11, 10)))]
    return f.end([f.drum(8, 18, 6.4, 2.4, 11, "star_driftwood", DECK[1], (3, 9), "hemp"), *canes], (9, 30, 7, 1.4))


def frame_pile() -> np.ndarray:
    """Bones of tomorrow's lanterns."""
    f = Room(2, 2)
    return f.end([f.paint((3, 27, 26, 3, WOOD[2]), (3, 27, 26, 1, WOOD[3])), skeleton(f, 9, 20, 7, 7), skeleton(f, 23, 20, 7, 7), skeleton(f, 16, 9, 6.4, 6.4), f.paint((3, 28, 26, 2, WOOD[1]), line=False)], (17, 30, 14, 1.4))


# Shared by all four rooms ----------------------------------------------------------------------------

def ship_lamp(frame: int, lit: bool = False) -> np.ndarray:
    """An oil lamp in a cage, on a chain, as it hung in a cabin. It alone knows what is upright."""
    f = Room(1, 4)
    dx = SWING[frame]
    if lit:
        grow = (0.0, 0.5, 0.0, -0.4)[frame]
        flame = f.oval(8 + dx, 27, 2.6 + grow, 3.6 + grow)
        return f.raw([f.rays(8 + dx, 27, 6.4, frame, GOLD[2]), f.fill((flame, GOLD[3]), (f.oval(8 + dx, 27.6, 1.4 + grow / 2, 2.2 + grow / 2), GOLD[4]), line=False)])
    chain = f.dots([(8, y, BRASS[3 if y % 3 else 1]) for y in range(0, 19)])
    cage = f.fill((f.oval(8, 27, 5.4, 6), "#d9b878"), (f.oval(6.6, 25.4, 2.6, 3.4), GOLD[3]), (f.oval(8, 27, 5.4, 6) & ((f.xx == 4) | (f.xx == 11) | (f.yy == 27)), BRASS[1]))
    return sway(f.end([chain, cage, f.paint((4, 20, 8, 2, BRASS[3]), (4, 21, 8, 1, BRASS[1]), (6, 18, 4, 2, BRASS[2]), (4, 32, 8, 3, BRASS[2]), (4, 32, 8, 1, BRASS[4]), (6, 35, 4, 1, BRASS[1]))]), frame, 12)


def door_posts(columns: int) -> np.ndarray:
    """Two oars, their blades in the air somewhere above, and a plank between them."""
    f = Room(columns + 2, 1)
    layers = [f.paint((16, 13, columns * 16, 3, WOOD[1]), (16, 13, columns * 16, 1, WOOD[3]))]
    for x, r in ((10, PINK), (f.w - 15, SAIL)):
        layers.append(f.paint((x, 0, 5, 16, WOOD[2]), (x, 0, 2, 16, WOOD[4]), (x + 4, 0, 1, 16, WOOD[1]), (x, 2, 5, 3, r[2]), (x, 2, 2, 3, r[3]), (x, 7, 5, 1, r[2])))
        layers.append(f.paint((x - 1, 10, 7, 3, ROPE[3]), (x - 1, 11, 7, 1, ROPE[1])))
    return f.end(layers)


def doormat(columns: int) -> np.ndarray:
    """Plaited from the ends of ropes. It is always wet."""
    f = Room(columns, 1)
    mat = f.box(1, 3, f.w - 2, 10)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, mat, ROPE[2])
    pixel.paint(img, mat & ((f.xx + f.yy) % 3 == 0), ROPE[1])
    pixel.paint(img, mat & ((f.yy == 3) | (f.yy == 12) | (f.xx == 1) | (f.xx == f.w - 2)), ROPE[3])
    shell = f.grid("..o.o..\n.ooooo.\noo.o.oo\n.ooooo.\n..ooo..", {"o": PAINT[3]}, f.w // 2 - 4, 5, line=False)
    return f.end([f.layer(img), shell])


def door_light(columns: int) -> np.ndarray:
    """Daylight that comes in at the door."""
    f = Room(columns + 2, 2)
    img = pixel.new(f.w, f.h)
    wide = columns * 16
    pixel.paint(img, f.shape([(16, 32), (16 + wide, 32), (22 + wide, 15), (10, 15)]) & ((f.xx + f.yy) % 2 == 0), BOARD[4])
    return img


def furnish(page: Page) -> None:
    """Puts everything on the page."""
    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        """One picture, frames of one state, or states with `frames` pictures each."""
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)
        if glow:
            page.info["objects"][name]["glow"] = True

    whole = gable()
    put("gable_left", whole[:, :176])
    page.new_row()
    put("gable_right", whole[:, 176:])
    page.new_row()
    looks = ["fading", "festival", "dark", "day"]
    put("stern_window", *[stern_window(look, k) for look in looks for k in range(2)], states=looks, frames=2)
    put("hang_lantern", *[hanging(c, k) for c in COLORS for k in range(4)], states=COLORS, frames=4)
    page.new_row()
    put("hang_lantern_light", *[hanging(c, k, True) for c in COLORS for k in range(4)], states=COLORS, frames=4, glow=True)
    put("paper_rack", *[paper_rack(c, k) for c in ("pink", "gold", "gap", "mint") for k in range(4)], states=["pink", "gold", "gap", "mint"], frames=4)
    page.new_row()
    for side in ("left", "right"):
        put("festoon_" + side, *[festoon(side, look, k) for look in ("waiting", "lit", "empty") for k in range(2)], states=["waiting", "lit", "empty"], frames=2)
        put(f"festoon_{side}_light", *[festoon_light(side, k) for k in range(2)], frames=2, glow=True)
    put("blank_one", blank_one(False))
    put("blank_one_light", *[blank_one(True, k) for k in range(4)], frames=4, glow=True)
    put("paper_rolls", paper_rolls())
    put("silly_shelf", silly_shelf())
    page.new_row()
    put("kettle_stove", *[kettle_stove(k) for k in range(4)], frames=4)
    put("bamboo_barrel", bamboo_barrel())
    put("kept_lantern", kept_lantern())
    page.new_row()
    put("work_table", work_table())
    put("name_table", name_table("ready"), name_table("written"), states=["ready", "written"])
    put("folded_stack", folded_stack(2))
    put("folded_stack_small", folded_stack(1))
    put("frame_pile", frame_pile())
    page.new_row()
    put("ship_lamp", *[ship_lamp(k) for k in range(4)], frames=4)
    put("ship_lamp_light", *[ship_lamp(k, True) for k in range(4)], frames=4, glow=True)
    put("tern_nest", *[tern_nest(k) for k in range(4)], frames=4)
    page.new_row()
    put("door_posts", door_posts(1))
    put("door_posts_wide", door_posts(2))
    put("doormat", doormat(1))
    put("doormat_wide", doormat(2))
    page.new_row()
    put("door_light", door_light(1))
    put("door_light_wide", door_light(2))
