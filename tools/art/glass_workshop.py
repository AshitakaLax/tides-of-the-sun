"""What was left in the Empty Workshop, and the red light in it. `make_tiles_glasswater_interior.py` puts it on a page.

Nothing here is meant to frighten anybody. It is a place that somebody left in spring, and one should not stay.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from glass_furniture import BRASS, DUST, EMBER, INK, PANEL, PAPER, ROSE, TEAL, WALNUT, WOOD, cup, dashes, placer, scatter, window
from houses import RAMP, blend
from make_props_glasswater import beacon
from rooms import IRON, RED, Room
from tiles import Page

NIGHT = "#5a4c68"  # about what the floor becomes in the dark: light fades into it


def tool_shadows() -> np.ndarray:
    """Every tool had its outline painted behind it, so that one would see at once what was missing."""
    f, d = Room(4, 2), DUST
    board = f.paint((1, 4, 62, 22, d[1]), (1, 4, 62, 1, d[3]), (1, 25, 62, 1, d[0]), (62, 5, 1, 20, d[0]))
    img = pixel.new(f.w, f.h)
    hammer = ((5, 8, 10, 4), (9, 12, 3, 11))
    spanner = ((20, 11, 3, 9), (19, 8, 2, 4), (22, 8, 2, 4), (19, 19, 2, 4), (22, 19, 2, 4))
    driver = ((30, 8, 4, 7), (31, 15, 2, 8))
    pliers = ((40, 8, 3, 5), (44, 8, 3, 5), (42, 13, 3, 3), (40, 16, 2, 7), (45, 16, 2, 7))
    for x, y, w, h in hammer + spanner + driver + pliers:
        pixel.rect(img, x, y, w, h, d[4])
    pixel.paint(img, f.shape([(51, 8), (60, 8), (60, 14), (54, 23), (51, 23)]), d[4])
    pixel.rect(img, 54, 10, 4, 3, d[1])
    hooks = pixel.new(f.w, f.h)
    for x in (7, 12, 21, 31, 43, 53, 58):
        pixel.rect(hooks, x, 6, 1, 3, IRON[1])
        pixel.put(hooks, x + 1, 8, IRON[3])
    return f.end([board, f.layer(img, line=False), f.layer(hooks, line=False)])


def cold_stove() -> np.ndarray:
    """Its door stands open. The ash is flat and grey."""
    f, r = Room(2, 3), IRON
    pipe = f.paint((13, 0, 6, 25, r[2]), (13, 0, 1, 25, r[3]), (18, 0, 1, 25, r[1]), (12, 8, 8, 2, r[3]), (12, 9, 8, 1, r[1]), (12, 20, 8, 2, r[3]))
    body = f.paint((3, 24, 26, 19, r[2]), (2, 23, 28, 3, r[3]), (2, 25, 28, 1, r[1]), (3, 26, 1, 16, r[3]), (28, 26, 1, 17, r[1]), (3, 42, 26, 1, r[1]), (5, 43, 3, 3, r[1]), (24, 43, 3, 3, r[1]))
    mouth = f.paint((7, 29, 13, 10, r[0]), (8, 35, 11, 3, DUST[2]), (8, 35, 11, 1, DUST[3]))
    door = f.paint((21, 28, 5, 12, r[1]), (21, 28, 1, 12, r[3]), (24, 33, 2, 2, BRASS[1]))
    kettle = f.merge([f.fill((f.oval(8, 20, 5, 3.6) & (f.yy < 23), DUST[1]), (f.oval(7, 18.6, 3, 1.6), DUST[2])), f.paint((6, 14, 5, 1, r[1]), (5, 15, 1, 3, r[1]), (11, 15, 1, 3, r[1]), line=False)])
    web = f.fill((f.stroke((19, 11), (29, 23)) | f.stroke((19, 16), (25, 22)) | f.stroke((20, 21), (24, 16)) | f.stroke((23, 22), (27, 20)), DUST[3]), line=False)
    return f.end([pipe, body, mouth, door, kettle, web], (18, 45.6, 14, 1.4))


def bare_bench() -> np.ndarray:
    """A bench under the dust of half a year, except for one clean square, where something stood until lately."""
    f, d, w = Room(3, 2), DUST, WALNUT
    top = f.box(2, 13, 44, 7)
    dust = f.fill((top, d[2]), (top & (f.yy == 13), d[3]), (top & (scatter(f.xx, f.yy) < 7), d[3]), line=False)
    clean = f.paint((25, 14, 11, 5, w[3]), (25, 14, 11, 1, w[1]), line=False)
    prints = f.dots([(x, y, w[3]) for x, y in ((22, 15), (21, 17), (23, 17), (38, 15), (39, 17), (37, 18))])
    return f.end([f.bench(1, 12, 46, 9, "umber"), dust, clean, prints, cup(f, 5, 11, [*DUST])], (25, 30.4, 22, 1.4))


def spring_calendar() -> np.ndarray:
    """The days are crossed out as far as the ninth of a month in spring."""
    f = Room(1, 2)
    page = f.paint((2, 7, 12, 17, PAPER[1]), (2, 7, 12, 6, RAMP["leaf"][2]), (2, 7, 12, 2, "#9ccfd0"), (5, 9, 5, 3, ROSE[3]), (6, 10, 3, 1, ROSE[2]), (2, 23, 12, 1, PAPER[2]))
    days = f.dots([(4 + k % 5 * 2, 15 + k // 5 * 2, RED[1] if k < 9 else DUST[1]) for k in range(20)])
    return f.end([page, days, f.dots([(8, 6, IRON[3])])])


def dry_plant() -> np.ndarray:
    """It was watered by hand, and then there was no hand."""
    f = Room(1, 2)
    r, clay = RAMP["canvas"], RAMP["roof"]
    stems = [f.limb([(8, 21), (7, 13), (4, 9)], [1.4] * 3, "canvas", lit=0), f.limb([(8, 21), (9, 14), (12, 12), (13, 16)], [1.4] * 4, "canvas", lit=0)]
    leaves = f.fill((f.box(2, 10, 2, 3) | f.box(13, 16, 2, 3) | f.box(6, 12, 3, 2), r[1]), (f.box(2, 10, 1, 2) | f.box(13, 16, 1, 1), r[2]))
    pot = f.shape([(3, 21), (13, 21), (11.4, 30), (4.6, 30)])
    fallen = f.paint((1, 29, 2, 1, r[1]), (13, 30, 2, 1, r[1]), line=False)
    return f.end([*stems, leaves, f.fill((pot, clay[2]), (pot & (f.xx < 6), clay[3]), (pot & (f.xx > 9), clay[1])), f.paint((2, 20, 12, 3, clay[2]), (2, 20, 12, 1, clay[3]), (6, 25, 5, 3, PAPER[1])), fallen], (10, 30, 7, 1.4))


def sheeted_chair() -> np.ndarray:
    """A chair under a cloth, for whoever comes back."""
    f, p = Room(1, 2), PANEL
    back, seat = f.box(3, 8, 10, 12), f.shape([(2, 18), (14, 18), (15, 27), (1, 27)])
    cloth = back | seat
    return f.end([f.paint((3, 26, 2, 5, WALNUT[2]), (11, 26, 2, 5, WALNUT[1])),
                  f.fill((cloth, p[2]), (cloth & (f.xx < 5), p[3]), (back & (f.yy < 10), p[4]), (back & (f.yy > 16), p[1]), (seat & (f.yy < 21), p[3]), (seat & (f.xx > 12), p[1]), (seat & (f.yy > 21) & (f.xx % 4 == 1), p[1]))], (10, 30.4, 7, 1.4))


def straw_crate() -> np.ndarray:
    """As high as a table. The label says that it came from Vesper's shelf: an hourglass and the number four."""
    f, w = Room(2, 2), WOOD
    top = f.paint((1, 4, 30, 13, w[2]), (1, 4, 30, 1, w[4]), *[(1, y, 30, 1, w[1]) for y in (8, 12, 16)], (1, 5, 1, 11, w[3]))
    front = f.paint((1, 17, 30, 14, blend(w[2], w[1], 0.4)), (1, 17, 30, 1, WALNUT[1]), *[(1, y, 30, 1, w[1]) for y in (21, 26)], (1, 17, 3, 14, w[1]), (28, 17, 3, 14, w[1]), (1, 30, 30, 1, WALNUT[1]))
    label = f.merge([f.paint((10, 19, 12, 9, PAPER[1]), (10, 19, 12, 1, PAPER[0])), f.grid("www\n.w.\nw.w\nwww", {"w": TEAL[1]}, 12, 21, line=False), f.words("4", 17, 21, INK)])
    return f.end([front, top, label], (18, 31, 14, 1))


def dust_patch(kind: str) -> np.ndarray:
    """What lies on the floor of a room in which nobody walks. `path` is where somebody did: once in, once out."""
    if kind == "path":
        f = Room(1, 2)
        mask = np.zeros((f.h, f.w), bool)
        for x, y in ((3, 2), (3, 18)):  # going in
            mask |= f.box(x, y, 2, 4) | f.box(x, y + 5, 2, 1) | f.box(x + 4, y + 8, 2, 4) | f.box(x + 4, y + 13, 2, 1)
        return f.raw([f.fill((mask, blend(WOOD[1], WOOD[0], 0.25)), line=False)])
    f = Room(3, 2) if kind == "wide" else Room(2, 1)
    cx, cy = f.w / 2, f.h / 2
    d = ((f.xx + 0.5 - cx) / (cx - 1)) ** 2 + ((f.yy + 0.5 - cy) / (cy - 1)) ** 2 + 0.12 * steady.sin(f.xx * 0.7) + 0.12 * steady.sin(f.yy * 1.1 + 2)
    pale = blend(WOOD[2], DUST[3], 0.55)
    return f.raw([f.fill(((d < 0.95) & ((f.xx + f.yy) % 2 == 0), pale), (d < 0.62, pale), ((d < 0.7) & (scatter(f.xx, f.yy) < 6), DUST[4]), line=False)])


def floor_mark() -> np.ndarray:
    """Where a second table stood for many years: the boards kept their color, and four feet left their dents."""
    f = Room(3, 2)
    deep = blend(WOOD[2], WOOD[1], 0.5)
    shape = f.box(3, 5, 42, 23)
    feet = f.box(5, 7, 3, 3) | f.box(40, 7, 3, 3) | f.box(5, 23, 3, 3) | f.box(40, 23, 3, 3)
    return f.raw([f.fill((shape & (scatter(f.xx // 2, f.yy) < 92), deep), (feet, WOOD[1]), (shape & (f.yy % 8 == 7), WOOD[1]), line=False)])


def cobweb() -> np.ndarray:
    f = Room(1, 1)
    lines = np.zeros((f.h, f.w), bool)
    for a, b in (((0, 0), (12, 12)), ((0, 0), (14, 5)), ((0, 0), (5, 14)), ((4, 10), (8, 8)), ((8, 8), (10, 4)), ((2, 5), (4, 4)), ((4, 4), (5, 2))):
        lines |= f.stroke(a, b)
    return f.raw([f.fill((lines, DUST[2]), line=False)])


def beacon_light(state: str, frame: int) -> np.ndarray:
    """What the beacon throws on the wall behind it: `red` it breathes, `dying` it goes out, once."""
    f, r = Room(3, 3), EMBER
    reach = {"red": (18, 20, 22, 20), "dying": (18, 13, 8, 0), "dark": (0, 0, 0, 0)}[state][frame]
    if not reach:
        return pixel.new(f.w, f.h)
    img = dashes(f, 0.3 + 0.7 * steady.hypot(f.xx + 0.5 - 24, f.yy + 0.5 - 31) / reach, (r[2], r[2], blend(r[2], NIGHT, 0.35), blend(r[1], NIGHT, 0.5)))
    img[24:48, 16:32] = 0
    img[24:48, 16:32] = beacon(state, frame, only_light=True)
    return img


def red_floor(state: str, frame: int) -> np.ndarray:
    """Red light on the boards, in short dashes that lie closest together before the crate."""
    f, r = Room(4, 3), EMBER
    reach = {"red": (1.0, 1.05, 1.1, 1.05), "dying": (0.95, 0.62, 0.34, 0.0), "dark": (0.0,) * 4}[state][frame]
    if not reach:
        return pixel.new(f.w, f.h)
    return dashes(f, steady.hypot((f.xx + 0.5 - 32) / 31.0, (f.yy + 0.5 - 4) / 42.0) / reach, (r[3], r[2], blend(r[2], NIGHT, 0.35), blend(r[1], NIGHT, 0.5)))


def furnish_workshop(page: Page) -> None:
    put = placer(page)
    put("tool_shadows", tool_shadows())
    put("cold_stove", cold_stove())
    put("bare_bench", bare_bench())
    put("spring_calendar", spring_calendar())
    put("dry_plant", dry_plant())
    put("sheeted_chair", sheeted_chair())
    page.new_row()
    put("workshop_window", window(False, True))
    put("workshop_window_night", window(True, True), glow=True)
    put("straw_crate", straw_crate())
    put("dust_wide", dust_patch("wide"))
    put("dust_small", dust_patch("small"))
    put("dust_path", dust_patch("path"))
    put("cobweb", cobweb())
    put("floor_mark", floor_mark())
    page.new_row()
    states = ["red", "dying", "dark"]
    put("beacon_light", *[beacon_light(s, k) for s in states for k in range(4)], states=states, frames=4, glow=True)
    page.new_row()
    put("red_floor", *[red_floor(s, k) for s in states for k in range(4)], states=states, frames=4, glow=True)
    page.new_row()
