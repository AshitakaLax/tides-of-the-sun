"""Things that move on the maps of Verbena Cay: the bird of b01, the turtle, Bastian's robots, the skiff.

Every state is one row of four frames, because the game steps through all columns of a sheet. A
`.json` beside each picture names the rows. Things face left and the game mirrors them, except the
skiff, which has a row for each way it points.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np

import palette
import pixel
from rig import Point, Rig

RAMP = palette.RAMPS
WHITE, WATER, STATIC = RAMP["white"], RAMP["shallow"], RAMP["static"]
PEARL = palette.mix(WHITE[1], WHITE[2], 0.55)  # between shade and base, for feathers
palette.LINE_OF.setdefault(pixel.rgb(PEARL), WHITE[0])
LINE = palette.LINE_OF


def save(name: str, states: dict[str, list[np.ndarray]]) -> None:
    rows = list(states.values())
    h, w = rows[0][0].shape[:2]
    assert all(len(row) == 4 for row in rows), name
    pixel.save(pixel.sheet(rows, 4), f"props/{name}.png")
    (pixel.ASSETS / f"props/{name}.json").write_text(json.dumps({"frame": [w, h], "states": list(states)}) + "\n")


def oval(f: Rig, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return pixel.shape(f.w, f.h, lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255))


# The seabird ---------------------------------------------------------------------------------------

BIRD_BODY = """
...wwww.........
..wwwwww........
..wXwwwwv.......
oowXwwwwv.......
.Owwwwwvv....kk.
...wwwwwwwvvkkK.
...wwwwwwwwvvu..
...wwwwwwwvvvu..
....wwwwvvvvu...
.....vvvvuuu....
"""
BIRD_CRY = BIRD_BODY.replace("oowXwwwwv", "oowXwwwwv").replace(".Owwwwwvv", "..wwwwwvv").replace("...wwwwwwwvvkkK", ".OOwwwwwwvvkkK.", 1)
WING = {"up": """
.....kkK
...wwkkK
..wwvvkK
.wwwvvu.
.wwvvu..
.wwvvu..
.wvvu...
..uu....
""", "mid": """
........kkK.
.....wwvkkkK
..wwwwvvvkK.
.wwwvvvvuu..
.vvvvuuu....
""", "down": """
.wwvv....
.wwwvvu..
..wwvvu..
..wvvvkK.
...vvkkK.
....kkK..
.....K...
"""}
WING_AT = {"up": (6, -2), "mid": (6, 3), "down": (6, 5)}
FLYER = """
...www..............
..wwwww.............
..wXwwwwwwww........
oowwwwwwwwwwwwvv....
..Owwwwwwwwwwvvvwwkk
....vwwwwwwvvvvvvkkK
......uvvvvvuu......
.........oo.........
"""
FLY_WING = {"up": ("""
.........kkK
.......wwkkK
.....wwwvkK.
....wwwvvu..
...wwwvvu...
..wwwvvu....
.wwwvvu.....
.vvvvu......
""", 9, 1), "mid": ("""
......wwkkkkK
..wwwwwvvkkK.
.wwwvvvvuu...
.vvvvuu......
""", 8, 7), "down": ("""
.vwwvv......
..wwwvvu....
...wwvvvu...
....wvvvkK..
.....vvkkK..
......kkK...
.......K....
""", 9, 11)}


def bird_ink(far: bool = False) -> dict[str, str]:
    slate, amber = RAMP["slate"], RAMP["amber"]
    ink = {"u": WHITE[1], "v": PEARL, "w": WHITE[3], "k": slate[2], "K": slate[1], "X": RAMP["eye"][0], "o": amber[2], "O": amber[1]}
    return ink | {"w": ink["v"], "v": ink["u"], "k": slate[1]} if far else ink


def grey_water(f: Rig, frame: int) -> np.ndarray:
    """A flat patch of the Static on the water, with a red edge that flickers."""
    img = pixel.new(f.w, f.h)
    pool = oval(f, 12, 20, 11.6, 3.6)
    pixel.paint(img, pool, STATIC[2])
    pixel.paint(img, pool & ~pixel.shift(pool, 0, -1), STATIC[1])
    pixel.paint(img, pool & ~pixel.shift(pool, 0, 1), STATIC[3])
    for i, (x, y, n) in enumerate(((3, 20, 4), (15, 21, 5), (9, 22, 4), (17, 18, 3))):
        pixel.rect(img, x + (frame + i) % 3, y, n, 1, STATIC[3 if i % 2 else 1])
    for i, (x, y) in enumerate(((2, 21), (20, 19), (7, 23), (16, 23), (22, 20))):
        if (frame + i) % 3 and pool[min(y, 23), x]:
            pixel.put(img, x, y, RAMP["static_edge"][2])
    return img


def stranded(frame: int) -> np.ndarray:
    """It beats one wing, then the other, and the grey water does not let go."""
    f = Rig(24, 24)
    pose, lift, cry = (("mid", 0, False), ("up", 1, True), ("mid", 1, True), ("down", 0, False))[frame]
    x, y = 3, 8 - lift
    wx, wy = WING_AT[pose]
    far = {"up": "down", "mid": "mid", "down": "up"}[pose]
    fx, fy = WING_AT[far]
    layers = [f.grid(WING[far], bird_ink(True), x + fx + 3, y + fy - 1), f.grid(BIRD_CRY if cry else BIRD_BODY, bird_ink(), x, y), f.grid(WING[pose], bird_ink(), x + wx, y + wy)]
    bird = pixel.stack(layers, LINE)
    pool = grey_water(f, frame)
    out = pool.copy()
    bird[20:] = 0  # the rest of it is under water
    pixel.over(out, bird)
    # The water closes around it.
    for dx in range(5, 18):
        if (dx + frame) % 5:
            pixel.put(out, dx, 20, STATIC[3 if (dx + frame) % 3 else 1])
    drops = ((), ((4, 14), (19, 9)), ((2, 11), (21, 12), (17, 5)), ((21, 15), (3, 16)))[frame]
    for dx, dy in drops:
        pixel.put(out, dx, dy, STATIC[3])
        pixel.put(out, dx, dy + 1, STATIC[2])
    return out


def flying(frame: int) -> np.ndarray:
    f = Rig(24, 24)
    pose, y = (("up", 9), ("mid", 8), ("down", 7), ("mid", 8))[frame]
    wing, wx, wy = FLY_WING[pose]
    layers = [f.grid(wing, bird_ink(True), wx + {"up": -4, "mid": 1, "down": 2}[pose], wy + y - 9 + (1 if pose == "up" else -1)), f.grid(FLYER, bird_ink(), 2, y), f.grid(wing, bird_ink(), wx, wy + y - 9)]
    return pixel.stack(layers, LINE)


# The sea turtle ------------------------------------------------------------------------------------

HEAD = """
...3332....
.33333222..
3333222222.
33kk2222222
33wX1222222
12222222221
.122222211.
.ccbb1111..
...........
"""
LIDS = {"open": ("33wX2222222", "33wX1222222"), "half": ("33kk2222222", "33wX1222222"), "shut": ("33222222222", "33kk1222222")}


@dataclass
class Turtle:
    head: Point = (1, 9)
    lids: str = "half"
    rise: float = 0
    near: Point = (7, 28.6)  # tip of the near front flipper
    far: Point = (12, 26)
    hind: Point = (42, 28)
    swim: int = -1  # frame of the foam, or -1 on dry land


def turtle(p: Turtle) -> np.ndarray:
    """Large, old and patient. Its shell has carried moss and barnacles for longer than anybody has kept count."""
    f = Rig(48, 32)
    shell, skin = RAMP["wood"], RAMP["olive"]
    top = p.rise
    far_skin = "olive_far"
    layers = [f.cloth([(18, 20 + top), (22, 24 + top), p.far, (p.far[0] - 1, p.far[1] - 2.4)], far_skin, lit=0),
              f.cloth([(33, 21 + top), (38, 23 + top), (p.hind[0] - 4, p.hind[1] - 0.6), (p.hind[0] - 6.4, p.hind[1] - 1)], far_skin, lit=0),
              f.limb([(41, 22 + top), (46, 24.4 + top)], [3.4, 1.6], "olive")]
    hx, hy = p.head[0], p.head[1] + top
    layers.append(f.limb([(16, 20 + top), (hx + 7.4, hy + 5)], [9, 7.4], "olive"))
    folds = f.stroke((hx + 11, hy + 3), (hx + 10.4, hy + 7)) | f.stroke((hx + 13.4, hy + 4), (hx + 12.6, hy + 8.6))
    wrinkles = pixel.new(48, 32)
    pixel.paint(wrinkles, folds, skin[1])
    layers.append(wrinkles)
    layers.append(f.cloth([(15, 23 + top), (39, 23 + top), (36, 26 + top), (18, 26 + top)], "cream", lit=0))
    # The dome and its rim.
    dome = oval(f, 28, 17 + top, 15.4, 14.6) & (np.arange(32)[:, None] < 20 + top)
    img = pixel.new(48, 32)
    pixel.paint(img, dome, shell[2])
    pixel.paint(img, dome & ~oval(f, 26, 15 + top, 14.4, 14), shell[1])
    pixel.paint(img, dome & oval(f, 24, 11.6 + top, 9.6, 7.4), shell[3])
    seams = np.zeros_like(dome)
    joints = [((20, 2), (18.4, 8.6)), ((28, 2), (28, 8.4)), ((36, 3.6), (37.4, 9)), ((14, 9.6), (18.4, 8.6)), ((18.4, 8.6), (23, 10.6)), ((23, 10.6), (28, 8.4)), ((28, 8.4), (32.6, 10.6)),
              ((32.6, 10.6), (37.4, 9)), ((37.4, 9), (42, 11)), ((23, 10.6), (22.4, 19)), ((32.6, 10.6), (33.4, 19)), ((15.4, 13), (15, 19)), ((40.6, 12), (41, 19))]
    for a, b in joints:
        seams |= f.stroke((a[0], a[1] + top), (b[0], b[1] + top))
    pixel.paint(img, dome & pixel.shift(seams, 1, 1) & ~seams & oval(f, 25, 13 + top, 12.6, 9.4), shell[4])
    pixel.paint(img, dome & seams, shell[1])
    pixel.paint(img, dome & seams & ~oval(f, 25, 14 + top, 12, 12), shell[0])
    layers.append(f.layer(img))
    rim = f.limb_mask([(13.6, 20.6 + top), (20, 22.4 + top), (28, 23 + top), (36, 22.4 + top), (42.6, 20.6 + top)], [3.4, 4, 4, 4, 3.4])
    band = f.tone(rim, shell)
    for x in range(16, 43, 5):
        pixel.paint(band, rim & f.stroke((x, 19 + top), (x + 1, 25 + top)), shell[1])
    layers.append(f.layer(band))
    # What has grown on it.
    leaf = RAMP["leaf"]
    layers.append(f.grid("..44...\n.4343..\n3333323\n.32.232\n...2..2", {"4": leaf[3], "3": leaf[2], "2": leaf[1]}, 30, 3 + top))
    barnacle = {"w": WHITE[3], "v": WHITE[1], "o": WHITE[0]}
    layers += [f.grid(".wv\nwov\nvvv", barnacle, 38, 13 + top), f.grid("wv\nvo", barnacle, 18, 16 + top), f.grid("w", barnacle, 21, 14 + top)]
    layers.append(f.cloth([(17, 21 + top), (23.4, 23.4 + top), (p.near[0] + 6, p.near[1] + 0.4), p.near, (p.near[0] + 1.6, p.near[1] - 3)], "olive"))
    layers.append(f.cloth([(35, 23 + top), (40.4, 21.6 + top), p.hind, (p.hind[0] - 4, p.hind[1] + 1)], "olive"))
    rows = HEAD.strip("\n").split("\n")
    rows[3:5] = LIDS[p.lids]
    layers.append(f.grid("\n".join(rows), {"1": skin[1], "2": skin[2], "3": skin[3], "k": skin[0], "X": RAMP["eye"][0], "w": WHITE[3], "c": RAMP["cream"][3], "b": RAMP["cream"][2]}, hx, hy))
    out = pixel.stack(layers, LINE)
    for x, y in ((p.near[0] + 5, p.near[1] - 2), (p.near[0] + 8, p.near[1] - 3.4), (38, 25 + top)):  # scales
        if tuple(out[round(y), round(x), :3]) == pixel.rgb(skin[2]):
            pixel.put(out, round(x), round(y), skin[1])
    if p.swim >= 0:
        waterline(out, p.swim, 28)
        foam(out, p.swim, [(0, 29, 6), (10, 30, 7), (24, 30, 9), (39, 29, 6)])
    return out


def waterline(img: np.ndarray, frame: int, y: int) -> None:
    """Cuts off what is under water and lets foam break along the cut."""
    wet = img[y, :, 3] > 0
    img[y + 1:] = 0
    for x in np.nonzero(wet)[0]:
        pixel.put(img, int(x), y, WATER[4 if (int(x) + frame * 2) % 7 < 5 else 3])
        if (int(x) + frame) % 5 < 3:
            pixel.put(img, int(x), y + 1, WATER[3])


def foam(img: np.ndarray, frame: int, spans: list[tuple[int, int, int]]) -> None:
    """Short dashes that drift by a pixel or two."""
    for i, (x, y, n) in enumerate(spans):
        shift = (0, 1, 2, 1)[(frame + i) % 4]
        pixel.rect(img, x + shift, y, n, 1, WATER[4])
        pixel.rect(img, x + 2 - shift, y + 1, max(n - 2, 1), 1, WATER[3])


def turtle_states() -> dict[str, list[np.ndarray]]:
    idle = [Turtle(), Turtle(head=(1, 9.6)), Turtle(head=(1, 10), lids="shut"), Turtle(head=(1, 9.6))]
    swim = [Turtle(head=(0, 8), lids="open", rise=2, near=(4, 27.6), far=(15, 29), hind=(45, 28), swim=0), Turtle(head=(0, 7), lids="open", rise=3, near=(7, 31), far=(12, 28), hind=(45, 31), swim=1),
            Turtle(head=(0, 7), lids="open", rise=3, near=(14, 33), far=(7, 27), hind=(42, 33), swim=2), Turtle(head=(0, 8), lids="open", rise=2, near=(8, 30), far=(10, 27), hind=(44, 30), swim=3)]
    return {"idle": [turtle(p) for p in idle], "swim": [turtle(p) for p in swim]}


# Bastian's shell-bots ------------------------------------------------------------------------------

BOT = """
..........PPpPPpPP......
.........pppppppp.......
........PPpPPpPP........
.............i..........
..........gGgghh........
........gGgGgghghh......
.......gGgGGgghghhh.....
.......gGgGGggghghh.....
......gGgGGggggghghh....
......gGgGGggggghghh....
......tTttTTtttsstss....
.......ssssssssssss.....
"""
BOT_HEAD = """
..tts..
.tTTss.
.tlEls.
.tEElsi
.tlEls.
..sss..
"""
BOT_LEGS = ("""
........it...it.it......
........it...it.it......
........it...it.it......
.......ii...ii.ii.......
""", """
........it...it.it......
.......it....it..it.....
......it.....it...it....
......ii......i...ii....
""", """
........it...it.it......
.........it.it..it......
.........it.it..it......
........ii.ii..ii.......
""", """
........it...it.it......
.........it..it.it......
.........it.it...it.....
........ii.ii....ii.....
""")


def bot(dy: int, tilt: int, legs: int, head: Point, eye: str) -> np.ndarray:
    f = Rig(24, 24)
    shell, brass, iron, blue, glow = RAMP["verdigris"], RAMP["brass"], RAMP["iron"], RAMP["blue"], RAMP["cyan"]
    ink = {"G": shell[4], "g": shell[3], "h": shell[2], "T": brass[4], "t": brass[2], "s": brass[1], "i": iron[1], "p": blue[1], "P": blue[3]}
    ink |= {"E": glow[4], "l": glow[2]} if eye == "on" else {"E": brass[1], "l": brass[1]}
    body = BOT.strip("\n").split("\n")
    lid, dome = "\n".join(body[:4]), "\n".join(body[4:])
    layers = [f.grid(BOT_LEGS[legs], ink, 0, 19), f.grid(lid, ink, tilt, 8 + dy, line=False), f.grid(dome, ink, 0, 12 + dy), f.grid(BOT_HEAD, ink, head[0], head[1] + dy)]
    return pixel.stack(layers, LINE)


def bot_states() -> dict[str, list[np.ndarray]]:
    run = []
    for i, (dy, legs) in enumerate(((0, 1), (-1, 2), (0, 3), (-1, 2))):
        img = bot(dy, 1, legs, (1, 13), "on")
        for x, y in (((21, 22), (22, 20)), ((20, 21), (23, 22)), ((22, 20), (21, 22)), ((23, 21), (21, 22)))[i]:
            pixel.put(img, x, y, RAMP["sand"][3])
        run.append(img)
    # At work it lowers its head and waters a seedling, which stands up a little.
    work = []
    leaf = RAMP["leaf"]
    for i, (dy, hy, grown) in enumerate(((0, 12, 0), (0, 13, 0), (1, 12, 1), (0, 13, 1))):
        img = bot(dy, 0, 0, (3, hy), "on" if i != 3 else "shut")
        sprout = ".2.\n321\n.2." if grown else "...\n32.\n.2."
        pixel.grid(img, 0, 20, sprout, {"1": leaf[1], "2": leaf[2], "3": leaf[4]})
        for x, y in ((), ((2, 17),), ((1, 18), (2, 16)), ((0, 18), (2, 18)))[i]:
            pixel.put(img, x, y, WATER[4])
            pixel.put(img, x, y - 1, RAMP["tide"][3])
        work.append(img)
    return {"run": run, "work": work}


# The skiff -----------------------------------------------------------------------------------------

def skiff_side(right: bool, frame: int) -> np.ndarray:
    """Under sail, seen from the side. The bow is the high end. Light stays at the top left either way."""
    f = Rig(48, 32)
    dy, belly = ((0, 0), (0, 0.8), (1, 1.2), (1, 0.4))[frame]
    wood, teal = RAMP["wood"], RAMP["teal"]
    at = lambda points: [(48 - x if right else x, y + dy) for x, y in points]
    layers = [f.limb(at([(23, 21), (23, 1.6)]), [2.2, 1.8], "wood"),
              f.cloth(at([(25, 2.4), (27.4 + belly, 6), (33 + belly, 12), (40.6, 17.4), (25, 17.4)]), "cream", folds=[(at([(25, 8)])[0], at([(31, 8)])[0]), (at([(25, 13)])[0], at([(38, 13)])[0])]),
              f.cloth(at([(21, 4), (18.4 - belly, 9), (14 - belly, 14), (8.6, 18), (21, 17)]), "cream", folds=[(at([(12, 13)])[0], at([(21, 13)])[0])]),
              f.limb(at([(23, 18.4), (41, 18.4)]), [1.6, 1.6], "leather"),
              f.cloth(at([(28, 10.6), (31.6, 10.2), (32, 13.4), (28.6, 14)]), "coral_gold", lit=0)]
    hull = pixel.poly(48, 32, at([(2.6, 17.4), (5.4, 18.4), (9, 20.6), (38, 20.6), (44.6, 19), (43.4, 25), (39.4, 29.6), (12, 29.6), (7, 26.4)]))
    img = pixel.new(48, 32)
    yy = np.arange(32)[:, None] - dy
    pixel.paint(img, hull, wood[2])
    pixel.paint(img, hull & (yy < 22), wood[3])
    pixel.paint(img, hull & ~pixel.shift(hull, 0, 1), wood[4])
    pixel.paint(img, hull & (yy == 23), teal[2])
    pixel.paint(img, hull & (yy == 24), teal[1])
    pixel.paint(img, hull & (yy == 26), wood[1])
    pixel.paint(img, hull & (yy > 27), wood[1])
    layers.append(f.layer(img))
    out = pixel.stack(layers, LINE)
    waterline(out, frame, 29)
    foam(out, frame, [(1, 28, 6), (13, 30, 9), (26, 30, 8), (39, 28, 6)])
    return out


def skiff_end(up: bool, frame: int) -> np.ndarray:
    """From behind and a little above, or from in front: the open boat with two thwarts, nobody in it."""
    f = Rig(48, 32)
    dy, belly = ((0, 0), (0, 0.6), (1, 1), (1, 0.4))[frame]
    wood, teal = RAMP["wood"], RAMP["teal"]
    at = lambda points: [(x, y + dy) for x, y in points]
    img = pixel.new(48, 32)
    yy = np.arange(32)[:, None] - dy
    if up:
        rim = pixel.poly(48, 32, at([(24, 9), (28.6, 12), (32.4, 17), (33.6, 23.4), (14.4, 23.4), (15.6, 17), (19.4, 12)]))
        side = pixel.poly(48, 32, at([(14.4, 23), (33.6, 23), (31.6, 29.4), (16.4, 29.4)]))
        well = pixel.poly(48, 32, at([(24, 12), (27.6, 14.6), (30.4, 18.6), (31, 22), (17, 22), (17.6, 18.6), (20.4, 14.6)]))
        thwarts = [(19, 15), (17, 19)]
    else:
        rim = pixel.poly(48, 32, at([(16, 11), (32, 11), (33.8, 16), (32.4, 21), (28.6, 24.4), (24, 26), (19.4, 24.4), (15.6, 21), (14.2, 16)]))
        side = pixel.poly(48, 32, at([(14.2, 16), (33.8, 16), (32.6, 22), (28.4, 27.6), (24, 30.4), (19.6, 27.6), (15.4, 22)]))
        well = pixel.poly(48, 32, at([(17.6, 12.4), (30.4, 12.4), (31.6, 16), (30, 20), (27, 22.4), (24, 23.6), (21, 22.4), (18, 20), (16.4, 16)]))
        thwarts = [(17, 15), (19, 19)]
    pixel.paint(img, side, wood[2])
    if up:
        pixel.paint(img, side & (yy == 25), teal[2])
        pixel.paint(img, side & (yy == 26), teal[1])
        pixel.paint(img, side & (yy > 27), wood[1])
        pixel.paint(img, side & (yy < 24) & ~rim, wood[3])
    else:
        # The stripe follows the bow.
        low = pixel.shift(rim, 0, 2)
        pixel.paint(img, side & low & ~pixel.shift(rim, 0, 1), teal[2])
        pixel.paint(img, side & pixel.shift(rim, 0, 3) & ~low, teal[1])
        pixel.paint(img, side & ~pixel.shift(rim, 0, 4) & (yy > 20), wood[1])
        pixel.paint(img, side & (np.arange(48)[None, :] == 23) & (yy > 26), wood[3])
    pixel.paint(img, rim, wood[4])
    pixel.paint(img, rim & ~pixel.shift(rim, 1, 0) & ~well, wood[4])
    pixel.paint(img, rim & ~well & (np.arange(48)[None, :] > 24), wood[3])
    pixel.paint(img, well, wood[1])
    pixel.paint(img, well & ~pixel.shift(well, 0, 1), wood[0])
    for x, y in thwarts:
        pixel.paint(img, well & (yy == y), wood[3])
        pixel.paint(img, well & (yy == y + 1), wood[2])
    layers = [f.layer(img)]
    mast_y = 17 if up else 15
    sail = [(25, 1.6), (28 + belly, 5), (32 + belly, 10), (35.4 + belly, 14.4), (25, 14.4)] if up else [(23, 1.6), (20 - belly, 5), (16 - belly, 9), (12.6 - belly, 12.4), (23, 12.4)]
    boom = [(24, 15.4), (36, 15.4)] if up else [(24, 13.4), (12, 13.4)]
    layers += [f.limb(at([(24, mast_y), (24, 1.4)]), [2.2, 1.8], "wood"), f.cloth(at(sail), "cream", folds=[(at([(sail[1][0], 8)])[0], at([(24, 8)])[0])]),
               f.limb(at(boom), [1.6, 1.4], "leather")]
    patch = [(27, 9), (30, 9), (30.4, 12), (27.4, 12.4)] if up else [(18, 8), (21, 8), (21, 11), (18.4, 11)]
    layers.append(f.cloth(at(patch), "coral_gold", lit=0))
    out = pixel.stack(layers, LINE)
    if up:
        waterline(out, frame, 29)
    foam(out, frame, [(9, 27, 5), (17, 30, 6), (26, 30, 5), (32, 27, 5)] if up else [(8, 23, 5), (12, 26, 5), (30, 26, 5), (34, 23, 5), (20, 30, 7)])
    return out


def main() -> None:
    save("stranded_seabird", {"stranded": [stranded(i) for i in range(4)], "flying": [flying(i) for i in range(4)]})
    save("sea_turtle", turtle_states())
    save("shell_bots", bot_states())
    save("skiff", {"left": [skiff_side(False, i) for i in range(4)], "right": [skiff_side(True, i) for i in range(4)],
                   "up": [skiff_end(True, i) for i in range(4)], "down": [skiff_end(False, i) for i in range(4)]})


if __name__ == "__main__":
    main()
