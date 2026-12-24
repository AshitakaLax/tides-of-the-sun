"""Dog Pile, the Sea-Sync of Ellie and her dogs: one row of six 32x32 frames for each dog, facing left, gear lit.

They run in, leap, land against Ellie's side and shake light out of their coats. Ellie stands to the left: Champ
rears up with both front paws on her, Sophie leans on her with all of it. Nobody gets hurt.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np

import palette
import pixel
import steady
from make_battle_dogs import CHAMP, GROUND, SOPHIE, Dog, draw, moved, wag
from make_dogs import ink
from posing import lean
from rig import add

R = palette.RAMPS
LOOKS = {"champ": ("brindle", "teal", "canvas", "cyan"), "sophie": ("redbrown", "red", "iron", "amber")}
HEAL = (R["moss"][3], R["moss"][4], R["leaf"][4])
Spots = list[tuple[float, float, str]]


def puffs(*spots: tuple[float, float, int]) -> Spots:
    """Dust under running paws: left end, lowest row, and how old it is."""
    rock = dict(zip("uvw", R["rock"][1:]))
    rows = (".wv.\nwwvv", "w..v\n.wv.", "w.\n.v")
    return [(x + c, y - 1 + r, rock[v]) for x, y, age in spots for r, row in enumerate(rows[age].split("\n")) for c, v in enumerate(row) if v != "."]


def plus(x: float, y: float) -> Spots:
    """A healing mote: a bright middle and four arms."""
    return [(x, y, HEAL[1]), (x - 1, y, HEAL[0]), (x + 1, y, HEAL[0]), (x, y - 1, HEAL[0]), (x, y + 1, HEAL[0])]


def flying(glow: str, step: int) -> Spots:
    """What they shake out: drops of their own light, thrown up and out in short curves, and motes of Ellie's green."""
    light, cream = R[glow], R["cream"][3]
    out = []
    for k in range(7):
        a = np.radians(-40 + k * 24)
        far = 11 + 3.4 * ((k + step) % 3)
        x, y = 19 + steady.sin(a) * far, 18 - steady.cos(a) * far * 0.95
        out += [(x, y, light[4]), (x - steady.sin(a), y + steady.cos(a), light[3]), (x - steady.sin(a) * 2, y + steady.cos(a) * 2, light[2])]
    for x, y, way in ((18, 5, -1), (30, 19, 1)) if step else ((20, 3, 1), (29, 23, 1)):  # the swing of the coat
        out += [(x, y, cream), (x + way, y + 1, cream), (x + way, y + 2, cream), (x, y + 3, cream)]
    return out + (plus(28, 5) + plus(24, 14) if step else plus(24, 3) + plus(29, 12))


def shaken(img: np.ndarray, way: float) -> np.ndarray:
    """The coat swings while the paws stay."""
    return lean(img, way, GROUND)


def dog_pile(who: str) -> list[np.ndarray]:
    colors = ink(*LOOKS[who], True) | {"Y": "#e08a2e", "W": "#fffaf0"}
    champ = who == "champ"
    base = CHAMP if champ else SOPHIE
    glad = dict(eyes="shut", mouth="pant" if champ else "grin")
    happy = dict(eyes="open", mouth="pant" if champ else "grin")

    def frame(p: Dog, way: float = 0, over: Spots | None = None, under: Spots | None = None) -> np.ndarray:
        img = draw(p, who, colors)
        if way:
            img = shaken(img, way)
        out = pixel.new(32, 32)
        for x, y, color in under or []:
            pixel.put(out, round(x), round(y), color)
        pixel.over(out, img)
        for x, y, color in over or []:
            if x > 17 or out[min(max(round(y), 0), 31), min(max(round(x), 0), 31), 3] == 0:  # never on their faces
                pixel.put(out, round(x), round(y), color)
        return out

    if champ:
        bunched = moved(base, 0, 0.6, (0, 0.6), **happy, paws=((15.5, 29), (12, GROUND), (19.5, GROUND), (16.5, 28.6)), rump=(21.5, 16), tail=((24.6, 14), (27.6, 12.6), (30, 10.6), (30.6, 8)), fur={"scarf": 2})
        stretch = moved(base, -0.5, -1.6, (0, 0.4), **happy, paws=((6.5, 24.6), (3.8, 22.6), (28.6, 25), (26.6, 23)), tail=((25.6, 12.6), (28, 10.6), (30, 9.6), (30.8, 9.4)), fur={"scarf": 4})
        leap = replace(base, **happy, head=(2, 0), chest=(12.4, 14.6), rump=(21.4, 20.4), paws=((5.6, 18.6), (3.8, 15.6), (27.4, 27.6), (24, 28.4)), tail=((24.4, 19.4), (27.4, 18), (29.6, 15), (30.4, 11.4)), fur={"scarf": 4, "low": 1})
        hug = replace(base, **glad, head=(1, 1), chest=(12.4, 15.8), rump=(20.4, 21.6), paws=((6, 21), (3.8, 18), (23, GROUND), (18.4, GROUND)), tail=((24, 21), (27.6, 19), (29.6, 15.4), (28.6, 11.4)), fur={"scarf": 1, "low": 1})
        swings = (((24, 21), (26.4, 17.6), (26.6, 13.6), (24.4, 10)), ((24, 21), (28, 20), (30.4, 17.4), (30.8, 13.6)))
    else:
        bunched = moved(base, 0, 0.8, (0, 0.8), **happy, paws=((16, 29), (11, GROUND), (21, GROUND), (17.5, 28.8)), fur={"scarf": 2})
        stretch = moved(base, -0.4, -1.4, (0, 0.8), **happy, paws=((8.4, 25), (4.8, 23.4), (28, 26), (25, 24)), tail=((26.6, 14.4), (29, 14.4), (30.2, 13.4)), fur={"scarf": 4})
        leap = replace(base, **happy, head=(1, 1), chest=(12.4, 16.4), rump=(21.6, 20.6), paws=((7.4, 23), (4.8, 20.4), (27, 28.4), (23, 29)), tail=((26.6, 18.6), (29.2, 17.4), (30.4, 14.8)), fur={"scarf": 4})
        hug = replace(base, **glad, head=(1, 4), chest=(11.6, 20.6), rump=(21, 20), paws=((14, GROUND), (5.6, GROUND), (25.6, GROUND), (20.4, GROUND)), tail=((26, 17.6), (29, 17), (30.4, 14.4)), fur={"scarf": 1})
        swings = (((26, 17.6), (28.4, 15.4), (28.6, 12.4)), ((26, 17.6), (29.4, 18.4), (30.6, 21)))
    glow = LOOKS[who][3]
    return [
        frame(bunched, under=puffs((27, 29, 1))),
        frame(stretch, under=puffs((24, 30, 0), (28, 29, 2))),
        frame(leap, under=puffs((26, 30, 1))),
        frame(hug, over=plus(3 if champ else 28, 27 if champ else 6) + plus(28, 4)[:1]),
        frame(replace(hug, tail=swings[0], head=add(hug.head, 0, 0), fur=hug.fur | {"scarf": 4}), 0.17, over=flying(glow, 0)),
        frame(replace(hug, tail=swings[1], head=add(hug.head, 0, 0), fur=hug.fur | {"scarf": -2}), -0.07, over=flying(glow, 1)),
    ]


def main() -> None:
    for who in LOOKS:
        pixel.save(pixel.sheet([dog_pile(who)], 6), f"characters/{who}/special_join_dog_pile.png")


if __name__ == "__main__":
    main()
