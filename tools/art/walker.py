"""People on the map: 16x24 frames built from small text grids.

A figure is a head, a body and a pair of legs for each facing, plus anything carried. The parts are
stacked for each step of the walk, moved by a pixel for the bob, and outlined at the end.

Letters mean the same thing in every grid. Each group is shade, base, light; the capital is the line.
    abc skin   def hair (* glint)   ghi main cloth   jkl second cloth   mno third cloth
    pqr leather   stu metal   vwx wood, straw or trousers   yzZ glow   X eye   M mouth   R flower or badge
"""

from __future__ import annotations

import numpy as np

import palette
import pixel

W, H = 16, 24
FACINGS = ("down", "left", "right", "up")
GROUPS = {"skin": "Aabc", "hair": "Ddef*", "main": "Gghi", "second": "Jjkl", "third": "Nmno",
          "leather": "Ppqr", "metal": "Sstu", "wood": "Vvwx", "glow": "YyzZ"}


def colors(**ramps: str) -> dict[str, str]:
    """The color of every letter. Name a ramp for each group; common ones have a default."""
    chosen = {"skin": "skin", "hair": "hair_honey", "main": "green", "second": "cream", "third": "umber",
              "leather": "leather", "metal": "brass", "wood": "wood", "glow": "moss"} | ramps
    out = {"X": palette.RAMPS["eye"][0], "M": "#b0584c", "W": "#fffaf0", "R": "#f5716a", "B": "#fbf2d8"}
    for group, letters in GROUPS.items():
        out |= dict(zip(letters, palette.RAMPS[chosen[group]]))
    if chosen["glow"] in ("moss", "cyan", "amber"):
        out |= dict(zip("yzZ", palette.RAMPS[chosen["glow"]][2:]))
    return out


def part(rows: str, ink: dict[str, str], dx: int = 0, dy: int = 0, line: bool = False, foot: bool = False) -> np.ndarray:
    """One grid on an empty frame. `line` gives it its own outline, against what is behind it.
    `foot` puts its last row just above the frame's bottom row, where the outline of the soles goes."""
    img = pixel.new(W, H)
    if foot:
        dy += H - 1 - len(rows.strip("\n").split("\n"))
    pixel.grid(img, dx, dy, rows, ink)
    return pixel.inner_line(img, palette.LINE_OF) if line else img


def stack(layers: list[np.ndarray]) -> np.ndarray:
    return pixel.stack(layers, palette.LINE_OF)


def steps(front: tuple[str, str, str, str], side: tuple[str, str, str, str]) -> dict[str, list[str]]:
    """Legs for idle and the four steps. `front` is standing, left foot down, right foot down and
    passing; `side`, facing left, is standing, near foot ahead, passing and far foot ahead.
    Passing legs are a row taller, because the body rises there."""
    stand, left, right, high = front
    s_stand, s_near, s_pass, s_far = side
    return {"front": [stand, left, high, right, high], "side": [s_stand, s_near, s_pass, s_far, s_pass]}


# How far the upper body drops in each frame (idle, then the four steps).
BOB = (0, 0, -1, 0, -1)


# A plain grown-up in a shirt and trousers. Villagers share it and bring their own head and colors.
SHIRT = {
    "down": """
.....jkbbkj.....
....ghijjihg....
....ghhjjhhg....
....ghhjkhgg....
....ghhhhhgg....
....pqqrqqpp....
""",
    "left": """
......hkkjg.....
.....iihhhgg....
.....iihhhgg....
.....iihhhgg....
.....hhhhggg....
......rqqpp.....
""",
    "up": """
.....ghihgg.....
....ghiihhgg....
....ghihhhgg....
....ghhhhhgg....
....ghhhhggg....
....pqqqqqpp....
""",
}
SHIRT["right"] = "\n".join(row[::-1] for row in SHIRT["left"].strip("\n").split("\n"))
ARM = """
h
g
k
b
b
"""
SIDE_ARM = """
ih
ih
kj
bb
.b
"""
TROUSERS = steps(
    ("""
.....no..nm.....
.....nn..nm.....
.....nm..nm.....
.....rq..qp.....
""", """
.....no..nm.....
.....nn..mm.....
.....nm..pp.....
.....rq.........
""", """
.....no..nm.....
.....mm..nm.....
.....pp..nm.....
.........rq.....
""", """
.....no..nm.....
.....nn..nm.....
.....nn..nm.....
.....nm..nm.....
.....rq..qp.....
"""),
    ("""
......onn.......
......onm.......
......onm.......
.....rqqp.......
""", """
......onnm......
.....onnmmm.....
....onn..mm.....
...rqq....pp....
""", """
......onn.......
......onm.......
......onmmm.....
......onmpp.....
.....rqqp.......
""", """
......nmnn......
.....mmmonn.....
....mm...onn....
...ppp....qq....
"""))


def villager(head: dict[str, str], ink: dict[str, str], mood: str = "normal") -> list[list[np.ndarray]]:
    """The four facings of a person in shirt and trousers. `head` grids are eleven rows tall.

    Quieted people keep their eyes half shut, their heads low and their arms still. Stilled people
    have closed eyes and one frame, because they never walk."""
    rows = []
    for facing in FACINGS:
        row = []
        for i, bob in enumerate(BOB if mood == "normal" else (0, 0, 0, 0, 0) if mood == "quieted" else (0,)):
            swing = (0, 1, 0, -1, 0)[i] if mood == "normal" else 0
            legs = part(TROUSERS["front" if facing in ("down", "up") else "side"][i], ink, foot=True)
            if facing == "right":
                legs = pixel.flip(legs)
            body = part(SHIRT[facing], ink, 0, 13 + bob)
            face = part(eyes(head[facing], mood), ink, 0, 2 + bob + (mood == "quieted"), line=True)
            if facing in ("down", "up"):
                arms = [part(ARM, ink, 3, 14 + bob - max(swing, 0)), part(ARM, ink, 12, 14 + bob - max(-swing, 0))]
                row.append(stack([legs, *arms, body, face]))
            else:
                out = 1 if facing == "left" else -1
                near = part(SIDE_ARM, ink, 7 + swing * 2 * out, 14 + bob, line=True)
                far = [part(ARM, ink, 7 - swing * 4 * out, 14 + bob)] if swing else []
                row.append(stack([legs, *far, body, near, face]))
        rows.append([faded(f, mood) for f in row])
    return rows


def eyes(rows: str, mood: str) -> str:
    """Two-pixel eyes, open, half shut or closed."""
    top, low = {"normal": ("X", "X"), "quieted": ("a", "X"), "stilled": ("b", "A")}[mood]
    seen = False
    out = []
    for row in rows.strip("\n").split("\n"):
        out.append(row.replace("X", low if seen else top))
        seen = seen or "X" in row
    return "\n".join(out)


def faded(img: np.ndarray, mood: str) -> np.ndarray:
    """Quieted people are washed out; Stilled people are the grey of the Static."""
    if mood == "normal":
        return img
    out = img.copy()
    for color in {tuple(int(v) for v in c) for c in img[img[..., 3] > 0][:, :3]}:
        light = (color[0] * 3 + color[1] * 6 + color[2]) // 10
        old = "#%02x%02x%02x" % color
        grey = "#%02x%02x%02x" % (light, min(light + 3, 255), min(light + 12, 255))
        new = palette.mix(old, grey, 0.66) if mood == "quieted" else palette.mix(grey, palette.RAMPS["static"][2], 0.38)
        out[(img[..., :3] == color).all(axis=2) & (img[..., 3] > 0), :3] = pixel.rgb(palette.mix(new, "#c4c8cf", 0.14 if mood == "quieted" else 0))
    return out
