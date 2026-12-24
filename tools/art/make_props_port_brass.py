"""Small moving things of Port Brass: the three lost notes of the Parrot Chorus, the crab of the docks who
wears a bandit's hat, and Tessa's critters.

Every state is one row of four frames. A `.json` beside each picture names the rows. Things face left and
the game mirrors them.
"""

from __future__ import annotations

import math

import numpy as np

import critters
import palette
import pixel
import steady
from make_effects_status import HEART
from make_props_verbena import oval, save
from rig import Rig

RAMP = palette.RAMPS
LINE = palette.LINE_OF

# The three notes -----------------------------------------------------------------------------------

# Each note is a bird of light. Besides its color it has one, two or three feathers on its head.
GOLD = RAMP["brass"]
NOTES = {"one": RAMP["cyan"], "two": RAMP["ribbon_pink"], "three": [GOLD[0], GOLD[2], GOLD[3], GOLD[4], "#ffffff"]}
CRESTS = {"one": ("..l", ".ll", ".l."), "two": ("l..l", ".l.l", ".ll."), "three": ("..l..", "l.l.l", ".lll.")}
BODY = """
..bbbb......
.lbbbbb.....
.lebbbbb....
olbbbbbbb...
.bggbbbbbb..
.bgggbbbbbbl
..gggbbbbbll
...ggbbbb.l.
"""
SINGING = """
o.bbbb......
.obbbbb.....
.lebbbbb....
o.bbbbbbb...
.bggbbbbbb..
.bgggbbbbbbl
..gggbbbbbll
...ggbbbb.l.
"""
WINGS = {"rest": ("""
.ss...
ssss..
.ssll.
..sl..
""", 5, 3), "lift": ("""
...ll.
..lls.
.llss.
.lss..
.ss...
""", 5, -1), "up": ("""
....ll
...lls
..llss
.llss.
.lss..
.ss...
""", 5, -3), "down": ("""
.ss...
.lss..
.llss.
..lls.
...ll.
""", 5, 4)}


def bird(img: np.ndarray, who: str, x: int, y: int, wing: str, sings: bool = False, feet: bool = True) -> None:
    """One note with the top left of its body at (x, y)."""
    ramp = NOTES[who]
    h, w = img.shape[:2]
    f = Rig(w, h)
    ink = {"b": ramp[2], "l": ramp[3], "g": ramp[4], "s": ramp[1], "e": RAMP["eye"][0], "o": RAMP["amber"][2]}
    crest = CRESTS[who]
    rows, dx, dy = WINGS[wing]
    layers = [f.grid("\n".join(crest), ink, x + (3 if who != "three" else 2), y - 3, line=False), f.grid(SINGING if sings else BODY, ink, x, y, line=False)]
    if feet:
        layers.insert(0, f.dots([(x + 4, y + 8, RAMP["amber"][1]), (x + 6, y + 8, RAMP["amber"][1])]))
    whole = pixel.new(w, h)
    for layer in layers:
        pixel.over(whole, layer)
    pixel.over(whole, pixel.inner_line(f.grid(rows, ink, x + dx, y + dy, line=False), {pixel.rgb(ramp[1]): ramp[1], pixel.rgb(ramp[3]): ramp[1]}))
    whole[whole[..., 3] == pixel.INNER, 3] = 255
    pixel.over(img, pixel.outline(whole, LINE))


def glow(img: np.ndarray, who: str, cx: float, cy: float, frame: int) -> None:
    """A few sparks that turn around it."""
    ramp = NOTES[who]
    for k in range(4):
        a = math.radians(k * 90 + frame * 22.5)
        x, y = round(cx + steady.cos(a) * 7.4), round(cy + steady.sin(a) * 7.4)
        if 0 <= x < img.shape[1] and 0 <= y < img.shape[0] and not img[y, x, 3]:
            pixel.put(img, x, y, ramp[3 if (k + frame) % 2 else 2])


def note_perched(who: str, frame: int) -> np.ndarray:
    img = pixel.new(16, 16)
    up = (0, 1, 1, 0)[frame]
    bird(img, who, 1, 6 - up, ("rest", "rest", "lift", "rest")[frame], frame in (1, 2))
    glow(img, who, 7, 8, frame)
    return img


def note_flying(who: str, frame: int) -> np.ndarray:
    img = pixel.new(16, 16)
    bird(img, who, 1, (5, 4, 3, 4)[frame], ("up", "lift", "down", "lift")[frame], False, False)
    glow(img, who, 7, 8, frame)
    return img


# The crab ------------------------------------------------------------------------------------------

HAT = """
.....uuuuuu......
....uuttttuu..R..
...uuttttttuu.RR.
...uttttttttu.Rr.
..utttttttttttRr.
..rrrrrrrrrrrrrr.
.rRRrrrrrrryyrrr.
uuuuuuuuuuuyzuuuu
.ttttttttttttttt.
"""


def hat(f: Rig, x: float, y: float, tilt: int = 0) -> np.ndarray:
    """A bandit's hat, a size too large and proud of it. `tilt` slants it by steps."""
    umber, red = RAMP["umber"], RAMP["red"]
    ink = {"u": umber[3], "t": umber[2], "r": red[1], "R": red[2], "y": RAMP["brass"][2], "z": RAMP["brass"][3]}
    img = pixel.new(f.w, f.h)
    for k, row in enumerate(HAT.strip("\n").split("\n")):
        pixel.grid(img, round(x) + (tilt * (7 - k)) // 4, round(y) + k, row, ink)
    return f.layer(img)


def claw(f: Rig, x: float, y: float, side: int, wide: float) -> list[np.ndarray]:
    """A claw with its opening upward. `side` -1 is on the left, `wide` is how far it is open."""
    palm = f.limb([(x, y + 2.4), (x, y)], [4.6, 5.6], "roof")
    outer = f.limb([(x + side * 1.6, y), (x + side * (2.2 + wide), y - 3.4), (x + side * (0.6 + wide * 0.6), y - 6)], [3.4, 2.8, 1.4], "roof")
    inner = f.limb([(x - side * 1.6, y), (x - side * (1.8 + wide * 0.5), y - 3), (x - side * (0.2 + wide * 0.3), y - 5)], [2.8, 2.2, 1.2], "roof")
    return [outer, inner, palm]


def crab(frame: int, mood: str) -> np.ndarray:
    """Grumpy while there is a bird on his back that will not stop singing. A mango would help."""
    f = Rig(32, 24)
    shell, eye = RAMP["roof"], RAMP["eye"][0]
    bob = {"idle": (0, 0, 1, 1), "snap": (0, -1, 0, -1), "fed": (0, -1, 0, -1)}[mood][frame]
    x, y = 14, 16.6 + bob
    layers: list[np.ndarray] = []
    step = (0, 1, 0, -1)[frame] if mood != "idle" else 0
    for side in (-1, 1):
        for k in range(3):
            foot = (x + side * (8.4 + k * 2.6) + step * (0.6 if k % 2 else -0.6), 22.6)
            layers.append(f.limb([(x + side * (5 + k), y + 2), (x + side * (8.6 + k * 1.8), y + 1.4 - (2 - k) * 0.5), foot], [2, 1.8, 1.2], "roof"))
    # Arms and claws
    left, right = {"idle": ((2.8, 14.6 + bob, 0.4 + frame % 2 * 0.5), (25.6, 14.6 + bob, 0.4 + (frame + 1) % 2 * 0.5)),
                   "snap": ((3, 9.6 + bob, 2.4 if frame % 2 == 0 else 0), (25.4, 9.6 + bob, 0 if frame % 2 == 0 else 2.4)),
                   "fed": ((3, 13 + bob, 0.8), (25.4, 11 + bob, 0.6))}[mood]
    for side, (cx, cy, wide) in ((-1, left), (1, right)):
        layers.append(f.limb([(x + side * 7, y), (cx, cy + 2)], [2.6, 2.2], "roof"))
        layers += claw(f, cx, cy, side, wide)
    # Body
    body = oval(f, x, y, 8.6, 5.2)
    img = f.tone(body, shell, lit=1, dark=1)
    pixel.paint(img, oval(f, x - 2, y - 2.2, 5, 1.8) & body, shell[3])
    pixel.paint(img, oval(f, x, y + 3.4, 5.4, 2.4) & body, RAMP["canvas"][2])
    pixel.paint(img, body & ~pixel.shift(body, 0, -1), shell[1])
    for dx, dy in ((-6, -1), (5, -2), (6, 0), (-4, -3)):
        pixel.put(img, round(x + dx), round(y + dy), shell[1])
    m = round(y) + 1
    if mood == "fed":  # a wide smile with mango in it
        pixel.grid(img, 10, m - 1, "k.......k\nkmmmmmmmk\n.kkkkkkk.", {"k": eye, "m": RAMP["amber"][3]})
    else:
        pixel.grid(img, 11, m, ".kkkkk.\nk.....k", {"k": eye})
    layers.append(f.layer(img))
    # Eyes on their stalks
    top = round(y) - 9
    if mood == "fed":
        for ex in (9, 16):
            layers.append(f.limb([(ex + 1.5, y - 4), (ex + 1.5, top + 3)], [2, 2], "roof"))
            layers.append(f.grid("www\nwww\nwww", {"w": shell[3]}, ex, top + 1))
            layers.append(f.dots([(ex, top + 3, eye), (ex + 1, top + 2, eye), (ex + 2, top + 3, eye)]))
        layers.append(f.dots([(8, m, RAMP["coral_pink"][2]), (20, m, RAMP["coral_pink"][2])]))
    else:
        for ex in (9, 16):
            layers.append(f.limb([(ex + 1.5, y - 4), (ex + 1.5, top + 3)], [2, 2], "roof"))
            slant = "kk.\nwkk\nwkw" if ex == 9 else ".kk\nkkw\nwkw"
            layers.append(f.grid(slant, {"k": eye, "w": RAMP["white"][3]}, ex, top + 1))
        layers.append(hat(f, 5, top - 7 + (mood == "snap" and frame % 2)))
    return pixel.stack(layers, LINE)


def crab_frame(frame: int, mood: str) -> np.ndarray:
    out = crab(frame, mood)
    if mood == "fed":
        lifted = pixel.stack([hat(Rig(32, 24), 15 + (0, 1, 1, 0)[frame], (0, 1, 0, 1)[frame], 0)], LINE)
        base = lifted.copy()
        pixel.over(base, out)
        out = base
        spot = ((2, 5), (1, 3), (2, 1), (1, 0))[frame]
        heart = pixel.new(9, 8)
        pixel.grid(heart, 1, 1, HEART, dict(zip("sblg", (RAMP["coral_pink"][1], RAMP["coral_pink"][2], RAMP["coral_pink"][3], RAMP["cream"][3]))))
        if frame < 3:
            pixel.over(out, pixel.outline(heart, LINE), spot[0], spot[1])
        return out
    back = pixel.new(32, 24)
    hop = (0, 1, 1, 0)[frame] if mood == "idle" else (1, 0, 2, 0)[frame]
    bird(back, "one", 19, 5 - hop, ("rest", "rest", "lift", "rest")[frame] if mood == "idle" else ("up", "lift", "up", "lift")[frame], frame in (1, 2))
    # The bird stands behind the claw and in front of the hat's brim.
    pixel.over(out, back)
    return out


# The critters --------------------------------------------------------------------------------------


def hops(who: str) -> list[np.ndarray]:
    out = []
    if who == "star":  # it never quite touches the ground
        for pose, lift in (("up", 2), ("down", 4), ("up", 5), ("down", 3)):
            img = pixel.new(24, 24)
            critters.draw(img, who, pose, 12, 23 - lift)
            out.append(img)
        return out
    for pose, lift in (("sit", 0), ("crouch", 0), ("jump", 4), ("jump", 2)):
        img = pixel.new(24, 24)
        critters.draw(img, who, pose, 12, 23 - lift)
        out.append(img)
    return out


def main() -> None:
    save("note_birds", {who: [note_perched(who, i) for i in range(4)] for who in NOTES} | {f"flying_{who}": [note_flying(who, i) for i in range(4)] for who in NOTES})
    save("pub_crab", {mood: [crab_frame(i, mood) for i in range(4)] for mood in ("idle", "snap", "fed")})
    save("critters", {who: hops(who) for who in ("kitten", "bear", "star")})


if __name__ == "__main__":
    main()
