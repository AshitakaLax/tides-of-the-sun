"""Draws the interface parts beyond the plain window: pointer, touch controls, emotes, gauges,
the talking window, save slots and the shadows of battle. Same brass and navy as `make_ui.py`.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from make_ui import BRASS, BRASS_D, BRASS_L, DEEP, FILL, FILL_L, LINE

R = palette.RAMPS
CLEAR = "0"  # a letter of a text grid that erases


def keys(**ramps: str) -> dict[str, str]:
    return palette.keys(**ramps)


def stamp(img: np.ndarray, x: int, y: int, rows: str, colors: dict[str, str]) -> None:
    """A text grid with its own outline, laid on the picture."""
    lines = rows.strip("\n").split("\n")
    part = pixel.new(max(map(len, lines)) + 2, len(lines) + 2)
    pixel.grid(part, 1, 1, rows, colors)
    pixel.over(img, pixel.outline(part, palette.LINE_OF, LINE), x - 1, y - 1)


# --- Pointer -------------------------------------------------------------------------------

def cursor() -> None:
    """A brass arrow with a lit gem at its end. The point touches the right edge at row 8."""
    img = pixel.new(16, 16)
    stamp(img, 1, 2, """
.....zz.......
.....yzzz.....
.....yyyzzz...
.....yyyyyzz..
kkkvzzyyyyyyz.
kekvyyyyyyyyyz
kjjvxxxxxxxxxx
jjivwxxxxxxxx.
.....xxxxxxx..
.....xxxxxw...
.....xxxw.....
.....xw.......
""", keys(vwxyz="brass", hijke="amber"))
    pixel.save(img, "ui/cursor.png")


# --- Touch controls ------------------------------------------------------------------------

def ring(img: np.ndarray, cx: float, cy: float, r: float, shades: tuple[str, str, str], width: int) -> None:
    """A round rim, lit from the top left, between two dark lines."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    toward = -(xx + 0.5 - cx) - (yy + 0.5 - cy)
    pixel.paint(img, pixel.disc(w, h, cx, cy, r), LINE)
    band = pixel.disc(w, h, cx, cy, r - 1)
    pixel.paint(img, band, shades[1])
    pixel.paint(img, band & (toward > r * 0.6), shades[2])
    pixel.paint(img, band & (toward < -r * 0.6), shades[0])
    pixel.paint(img, pixel.disc(w, h, cx, cy, r - 1 - width), LINE)


def touch_stick() -> None:
    brass = (BRASS_D, BRASS, BRASS_L)
    base = pixel.new(64, 64)
    ring(base, 32, 32, 31, brass, 2)
    base[pixel.disc(64, 64, 32, 32, 27)] = 0
    point = pixel.new(10, 6)
    pixel.grid(point, 1, 1, "...zz...\n..zzzz..\n.zzzzzz.\nzzzzzzzz", {"z": BRASS_L})
    point = pixel.outline(point, {}, LINE)
    for turn, (x, y) in enumerate(((27, 6), (6, 27), (27, 52), (52, 27))):
        pixel.over(base, np.rot90(point, turn), x, y)
    thumb = pixel.new(64, 64)
    ring(thumb, 32, 32, 16, brass, 2)
    pixel.paint(thumb, pixel.disc(64, 64, 32, 32, 12), "#2c5590")
    pixel.paint(thumb, pixel.disc(64, 64, 32, 32, 12) & ~pixel.disc(64, 64, 31, 31, 12), "#1f3f74")
    pixel.paint(thumb, pixel.disc(64, 64, 32, 32, 12) & ~pixel.disc(64, 64, 33, 33, 12), "#4c73b0")
    stamp(thumb, 27, 27, """
....zz....
....zy....
...zyyx...
..zyyyyx..
zzyyyyyyxx
zyyyyyyxxx
..yyyyxx..
...yyxx...
....yx....
....xx....
""", {"z": BRASS_L, "y": BRASS, "x": BRASS_D})
    pixel.save(np.hstack([base, thumb]), "ui/touch_stick.png")


CHECK = """
............zz
...........zzy
..........zzyy
.........zzyy.
zz......zzyy..
zzy....zzyy...
yzzy..zzyy....
.yzzyzzyy.....
..yzzzyy......
...yzyy.......
....yy........
"""
CROSS = """
.zz......zz.
zzzy....zzzy
yzzzy..zzzyx
.yzzzyzzzyx.
..yzzzzzyx..
...zzzzyx...
...zzzzyx...
..zzzyzzzy..
.zzzyxyzzzy.
zzzyx..yzzzy
zzyx....yzzx
.xx......xx.
"""
BARS = """
zz.zzzzzzzzz
zy.zyyyyyyyy
............
............
zz.zzzzzzzzz
zy.zyyyyyyyy
............
............
zz.zzzzzzzzz
zy.zyyyyyyyy
"""


def touch_buttons() -> None:
    """Confirm, cancel, menu: 32x32 each. The rim repeats the color of the sign."""
    out = []
    for sign, ramp, x, y in ((CHECK, "amber", 9, 11), (CROSS, "red", 10, 10), (BARS, "cream", 10, 11)):
        img = pixel.new(32, 32)
        shades = R[ramp]
        ring(img, 16, 16, 16, (shades[1], shades[2], shades[3]), 2)
        dish = pixel.disc(32, 32, 16, 16, 12)
        pixel.paint(img, dish, "#1d3463")
        pixel.paint(img, dish & ~pixel.disc(32, 32, 16, 17, 12), "#14234a")
        pixel.paint(img, dish & ~pixel.disc(32, 32, 16, 14.5, 12.5), "#2c4a80")
        stamp(img, x, y, sign, {"z": shades[3], "y": shades[2], "x": shades[1]})
        out.append(img)
    pixel.save(np.hstack(out), "ui/touch_buttons.png")


# --- Signs over heads ----------------------------------------------------------------------

BUBBLE = """
..LLLLLLLLLLLL..
.LwwwwwwwwwwwwL.
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
LwwwwwwwwwwwwwsL
.LsssswwwwssssL.
..LLLLswwsLLLL..
......LwsL......
.......LL.......
................
"""

SIGNS: dict[str, tuple[str, dict[str, str]]] = {
    "surprise": ("""
..ccc..
..ccc..
..ccc..
..ccc..
...cb..
...cb..
.......
..ccc..
..cbb..
""", keys(abcd="red")),
    "question": ("""
..cccc..
.ccbbcc.
.bb..cc.
....ccb.
...ccb..
...bb...
........
...cc...
...bb...
""", keys(abcd="blue")),
    "dots": ("""
..........
..........
..........
.cc.cc.cc.
.cb.cb.cb.
..........
..........
""", keys(abcd="slate")),
    "heart": ("""
.dcc..ccc.
dddcccccccb
ddccccccccb
dccccccccbb
.ccccccccb.
..ccccccb..
...ccccb...
....ccb....
.....b.....
""", keys(abcd="coral_pink")),
    "sweat": ("""
....d....
....dc...
...ddc...
..dddcc..
.dddcccc.
.deddccb.
.deddccb.
..dcccb..
...bbb...
""", keys(abcde="tide")),
    "note": ("""
....cccccc.
....cccccb.
....cb..cb.
....cb..cb.
....cb..cb.
..cccb..cb.
.cccccccb..
.cccb.cccb.
..bb..ccb..
""", keys(abcd="teal")),
    "anger": ("""
...cc..cc..
...cb..cb..
...cb..cb..
.cccb..cccc
.bbb....bbb
...........
.ccc....ccc
.bbcb..cbbb
...cb..cb..
...cb..cb..
""", keys(abcd="red")),
    "sleep": ("""
.....ccccc
........cb
.......cb.
......cb..
ccc..ccccc
..c..bbbbb
.c........
ccc.......
bbb.......
""", keys(abcd="blue")),
}


def emotes() -> None:
    """Eight speech bubbles and the sign over things that can be used."""
    out = []
    for rows, colors in SIGNS.values():
        img = pixel.new(16, 16)
        pixel.grid(img, 0, 0, BUBBLE, {"L": R["umber"][0], "w": R["white"][3], "s": R["cream"][2]})
        lines = rows.strip("\n").split("\n")
        art = pixel.new(max(map(len, lines)), len(lines))
        pixel.grid(art, 0, 0, rows, colors)
        used = np.argwhere(art[..., 3] > 0)
        (y0, x0), (y1, x1) = used.min(axis=0), used.max(axis=0) + 1
        pixel.over(img, art[y0:y1, x0:x1], (16 - (x1 - x0)) // 2, 1 + (11 - (y1 - y0)) // 2)
        out.append(img)
    prompt = pixel.new(16, 16)
    stamp(prompt, 5, 11, """
xxxxxx
.xxxx.
..xx..
""", {"x": R["amber"][1]})
    ring(prompt, 8, 6, 6.4, tuple(R["amber"][1:4]), 1)
    pixel.paint(prompt, pixel.disc(16, 16, 8, 6, 4.4), "#1d3463")
    pixel.grid(prompt, 4, 3, """
.......e
......ed
ed...ed.
.ed.ed..
..eed...
...d....
""", {"e": R["amber"][4], "d": R["amber"][3]})
    out.append(prompt)
    pixel.save(np.hstack(out), "ui/emotes.png")


# --- Gauges --------------------------------------------------------------------------------

def battle_gauges() -> None:
    """Six bars of 48x5. Shading runs from top to bottom only, because the game cuts any width."""
    fills = (("#0f1b3a", DEEP, "#1d3463"),
             (R["grass"][4], R["grass"][3], R["grass"][1]),
             (R["red"][3], palette.mix(R["red"][2], R["amber"][2], 0.35), R["red"][1]),
             (R["lantern_blue"][3], R["lantern_blue"][2], R["lantern_blue"][1]),
             (BRASS, palette.mix(BRASS, BRASS_D, 0.5), BRASS_D),
             (R["brass"][4], R["brass"][3], R["brass"][2]))
    img = pixel.new(48, 30)
    for i, shades in enumerate(fills):
        pixel.rect(img, 0, i * 5, 48, 5, LINE)
        for k, shade in enumerate(shades):
            pixel.rect(img, 0, i * 5 + 1 + k, 48, 1, shade)
    pixel.rect(img, 0, 1, 1, 3, LINE)
    pixel.rect(img, 47, 1, 1, 3, LINE)
    pixel.save(img, "ui/battle_gauges.png")


def hope_gauge() -> None:
    """The empty gauge above the full one. Both have the same frame, so any cut between them fits."""
    out = []
    for full in (False, True):
        img = pixel.new(128, 12)
        pixel.rect(img, 1, 2, 126, 10, LINE)
        pixel.rect(img, 0, 3, 128, 8, LINE)
        pixel.rect(img, 1, 3, 126, 8, BRASS)
        pixel.rect(img, 1, 3, 126, 1, BRASS_L)
        pixel.rect(img, 1, 3, 1, 8, BRASS_L)
        pixel.rect(img, 1, 10, 126, 1, BRASS_D)
        pixel.rect(img, 126, 4, 1, 7, BRASS_D)
        pixel.rect(img, 2, 4, 124, 6, LINE)
        pixel.rect(img, 2, 5, 124, 4, DEEP)
        pixel.rect(img, 2, 5, 124, 1, "#0f1b3a")
        if full:
            # Warmth grows from ember to daylight, in bands that meet in broken pixels.
            amber = R["amber"]
            bands = [amber[1], amber[2], amber[3], amber[4]]
            for x in range(2, 126):
                for y in range(4):
                    step = (x - 2) / 124 * 3 + (0.5 if y == 0 else -0.5 if y == 3 else 0)
                    low = int(np.floor(step))
                    part = step - low
                    up = part > 0.62 or (part > 0.38 and (x + y) % 2 == 0)
                    pixel.put(img, x, 5 + y, bands[min(max(low + up, 0), 3)])
        for x in (32, 95):
            pixel.grid(img, x - 1, 2, ".L.\nLhL\n.L.", {"L": LINE, "h": BRASS_L})
        sun = """
.....LLLLL.....
..LLLhhggbLLL..
.LhLhggaaabLbL.
LhhLggaaaacLbbL
"""
        pixel.grid(img, 56, 0, sun, {"L": LINE, "h": BRASS_L, "b": BRASS, "g": R["amber"][4],
                                    "a": R["amber"][3], "c": R["amber"][2]})
        out.append(img)
    pixel.save(np.vstack(out), "ui/hope_gauge.png")


# --- Windows -------------------------------------------------------------------------------

def panel(rim: tuple[str, str, str], fills: tuple[str, str, str], inner: str | None = None) -> np.ndarray:
    """24x24 with 8 px borders: a metal rim, a dark line, and a flat center."""
    dark, mid, light = rim
    low, fill, high = fills
    img = pixel.new(24, 24)
    pixel.rect(img, 1, 0, 22, 24, LINE)
    pixel.rect(img, 0, 1, 24, 22, LINE)
    pixel.rect(img, 1, 1, 22, 22, mid)
    pixel.rect(img, 1, 1, 22, 1, light)
    pixel.rect(img, 1, 1, 1, 22, light)
    pixel.rect(img, 1, 22, 22, 1, dark)
    pixel.rect(img, 22, 1, 1, 22, dark)
    pixel.rect(img, 3, 3, 18, 18, LINE)
    pixel.rect(img, 4, 4, 16, 16, fill)
    pixel.rect(img, 4, 4, 16, 1, high)
    pixel.rect(img, 4, 19, 16, 1, low)
    if inner:
        pixel.rect(img, 5, 5, 14, 14, inner)
        pixel.rect(img, 6, 6, 12, 12, fill)
    return img


def corners(img: np.ndarray, rows: str, colors: dict[str, str]) -> None:
    """The same ornament in all four corners, turned in shape and not in light."""
    lines = rows.strip("\n").split("\n")
    n = len(lines)
    art = np.array([list(line) for line in lines])
    lit = {"1": BRASS_L, "2": BRASS, "3": BRASS_D}
    for right in (False, True):
        for low in (False, True):
            part = art[::-1] if low else art
            part = part[:, ::-1] if right else part
            for y in range(n):
                for x in range(n):
                    ch = part[y, x]
                    px, py = x + (24 - n if right else 0), y + (24 - n if low else 0)
                    if ch == CLEAR:
                        img[py, px] = 0
                    elif ch == "b":  # brass takes its shade from where it lies in the ornament
                        pixel.put(img, px, py, lit["1" if x + y < n - 2 else "3" if x + y > n else "2"])
                    elif ch != ".":
                        pixel.put(img, px, py, colors[ch])


def dialogue_window() -> None:
    brass = (BRASS_D, BRASS, BRASS_L)
    amber = R["amber"]
    warm = palette.mix(FILL, "#4d1630", 0.2)
    text = panel(brass, (palette.mix(DEEP, "#4d1630", 0.2), warm, palette.mix(FILL_L, "#7a4f24", 0.25)),
                 palette.mix(warm, BRASS, 0.3))
    corners(text, """
0LLLLL..
LbbbbbL.
LbLLLbL.
LbLggLbL
LbLgaLbL
LbbLLbLL
.LbbbLm.
...LLL.m
""", {"L": LINE, "g": amber[3], "a": amber[2], "m": palette.mix(warm, BRASS, 0.3)})
    tab = panel(brass, ("#2a1730", "#3b2140", "#55335a"))
    corners(tab, """
00LL
0LbL
LbbL
LLLL
""", {"L": LINE})
    face = panel(brass, ("#3c5f94", "#46699c", "#33548a"))
    corners(face, """
0LLLL.
LbbbbL
LbLLbL
LbLbbL
LbbbLL
.LLLL.
""", {"L": LINE})
    pixel.save(np.hstack([text, tab, face]), "ui/dialogue_window.png")


def save_slot() -> None:
    """A slot and the chosen slot, like two pages of a logbook with corner fittings."""
    rest = panel(("#22396b", "#33528c", "#4c73b0"), (DEEP, "#1d3463", "#27417a"))
    chosen = panel((BRASS_D, BRASS, BRASS_L), ("#1f3f74", "#2c5590", "#4c73b0"))
    fitting = """
0LLLLLL.
LbbbbbL.
LbbbbLL.
LbbbLL..
LbbLL...
LbLL....
LLL.....
........
"""
    corners(chosen, fitting, {"L": LINE})
    for y in range(24):
        for x in range(24):
            near = min(x, 23 - x) + min(y, 23 - y)
            if min(x, 23 - x) in (1, 2) and min(y, 23 - y) in (1, 2) and near < 5:
                pixel.put(rest, x, y, "#4c73b0" if x + y < 24 else "#33528c")
    for img in (rest, chosen):
        for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)):
            img[y, x] = 0
    pixel.save(np.hstack([rest, chosen]), "ui/save_slot.png")


# --- Battle shadows ------------------------------------------------------------------------

def battle_shadow() -> None:
    """Checkerboards for under the feet: 24, 40 and 96 pixels wide, each in a row of 8."""
    img = pixel.new(96, 24)
    yy, xx = np.mgrid[0:24, 0:96]
    for row, (width, height) in enumerate(((24, 6), (40, 8), (96, 8))):
        cy = row * 8 + 4
        inside = ((xx + 0.5 - 48) / (width / 2)) ** 2 + ((yy + 0.5 - cy) / (height / 2)) ** 2 <= 1
        pixel.paint(img, inside & (yy // 8 == row) & ((xx + yy) % 2 == 0), "#2f4a4c")
    pixel.save(img, "ui/battle_shadow.png")


if __name__ == "__main__":
    cursor()
    touch_stick()
    touch_buttons()
    emotes()
    battle_gauges()
    hope_gauge()
    dialogue_window()
    save_slot()
    battle_shadow()
    print("ui parts written")
