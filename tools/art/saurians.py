"""Baby dinosaurs from parts: a head, a body, a tail and four steps of legs on a frame of 24x24.

Letters: a b c the coat in shade, base and light, d its stripes, e f the pale belly in light and shade,
g h the crest and the tip of the tail, k claws, y the iris, X the pupil, m the mouth, t a tooth.
Facing right is facing left, mirrored.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import walker

SIZE = 24
RAMP = palette.RAMPS
MOODS = ("normal", "quieted", "stilled")


def coat(ramp: str, stripe: str, crest: str, iris: str = "amber_glow") -> dict[str, str]:
    body, tip, belly = RAMP[ramp], RAMP[crest], RAMP["raptor_belly"]
    return dict(zip("Aabc", body)) | {"d": stripe, "g": tip[2], "h": tip[1], "e": belly[2], "f": belly[1], "k": RAMP["umber"][1],
                                      "y": RAMP[iris][3], "X": RAMP["eye"][0], "m": "#8f3346", "n": "#d96f73", "t": "#fffaf0", "w": "#fffaf0"}


RAPTORS = {"biscuit": coat("raptor_teal", "#22609a", "raptor_crest"), "crumb": coat("raptor_sand", "#a8743c", "hearth"),
           "toast": coat("raptor_toast", "#6a2d2a", "raptor_sand")}


def layer(rows: str, ink: dict[str, str], x: int = 0, y: int = 0, line: bool = False, foot: bool = False) -> np.ndarray:
    img = pixel.new(SIZE, SIZE)
    pixel.grid(img, x, SIZE - 1 - len(rows.strip("\n").split("\n")) if foot else y, rows, ink)
    return pixel.inner_line(img, palette.LINE_OF) if line else img


# Heads of the raptors, facing left, down and up ----------------------------------------------------

HEADS = {
    "biscuit": {"left": """
.....h.h.h..
....cccghgh.
...cccbbbbgg
.ccccyXwbbd.
ccccbyXXbbdg
abbbbbyybbda
eeeeebbbbba.
.ffeeeebba..
....eeebb...
""", "down": """
....g.hg.g....
....hgghgh....
...ccgghgba...
..cccbbbbbba..
.cbbbdbbdbbba.
.ywXbccbbwXya.
.yXXbccbbXXya.
.byybccbbyyba.
..bbccccbbba..
...cabbabba...
....eeeeef....
""", "up": """
....g.hg.g....
....hgghgh....
...ccgghgba...
..cccbghbbba..
.ccbbdghdbbba.
.cbbbbghbbbba.
.bbbbdghdbbaa.
..bbbbhhbbba..
..abbbbbbbaa..
...aabbbbaa...
....aaaaaa....
"""},
    "crumb": {"left": """
............
....cccc.h..
...cccbbbhg.
.ccccyXwbbg.
cccccyXXbbd.
abbbbbyybba.
.tmmmmmbbba.
..nnnmmbbba.
.eeeeeeebb..
""", "down": """
......hg......
.....hggh.....
....cbghbb....
..cccbbbbbba..
.ccbbbbbbbbba.
.ywXbccbbwXya.
.yXXbccbbXXya.
.byybccbbyyba.
..btmmmmmmta..
...emnnnnme...
....eeeeef....
""", "up": """
......hg......
.....hggh.....
....cbghbb....
..cccbbbbbba..
.ccbdbbbbdbba.
.cbbbdbbdbbba.
.bbbbbbbbbbaa.
..bbbdbbdbba..
..abbbbbbbaa..
...aabbbbaa...
....aaaaaa....
"""},
    "toast": {"left": """
....g..h....
..h.ghgg.h..
...gcchggh..
.ccccbbbbhg.
ccccbXbbXbd.
abbbbbXXbba.
eeeeebbbbba.
.ffeeeebba..
....eeebb...
""", "down": """
...g..h..g....
..h.ghggh.h...
...ghgghghg...
..cchbgbhbga..
.cbbbbbbbbbba.
.bbbbccbbbbba.
.bXbbXbXbbXba.
.bbXXbccbXXba.
..bbccccbbba..
...cabbabba...
....eeeeef....
""", "up": """
...g..h..g....
..h.ghggh.h...
...ghgghghg...
..cchbghbhga..
.ccbghbbghbba.
.cbbbdbbdbbba.
.bbbbbbbbbbaa.
..bbbdbbdbba..
..abbbbbbbaa..
...aabbbbaa...
....aaaaaa....
"""},
}

# What the eye does, from the side: three rows from column 5, where every raptor has it.
EYES = {"open": ("yXwb", "yXXb", "byyb"), "shut": ("bbbb", "XbbX", "bXXb"), "glad": ("bXXb", "XbbX", "bbbb")}
JAWS = {"shut": ("eeeee", ".ffeee", "....ee"), "open": (".tmmmm", "..nnnm", ".eeeee")}


def face(name: str, eye: str, jaw: str) -> str:
    """The head from the side with another look."""
    lines = HEADS[name]["left"].strip("\n").split("\n")
    for n, part in enumerate(EYES[eye]):
        lines[3 + n] = lines[3 + n][:5] + part + lines[3 + n][9:]
    for n, part in enumerate(JAWS[jaw]):
        lines[6 + n] = part + lines[6 + n][len(part):].replace("m", "b").replace("t", "b")
    return "\n".join(lines)


# Bodies without a tail: neck, back, arms with their first feathers.
BODY = {"left": """
.....cbbb.......
....eebbbbbb....
...eeebbdbbdbb..
...eebbbbdbbdbb.
.kbbeebbbbdbbba.
.k.ccbbeebbbbaa.
...hgcbbbbbbaa..
.....feeebaaa...
......ffeaa.....
""", "down": """
....bbeeba....
..bbbeeeebba..
.bbabeeeebaba.
.k.abeeeeba.k.
...bbeeeebba..
...abbeefbaa..
....abffaa....
""", "up": """
....cbbbba....
..cbbbddbbba..
.cbbbbbbbbbba.
.k.bbbddbba.k.
...bbbbbbbba..
...abbbbbbaa..
....abbbaa....
"""}
FAT = {"left": """
.....cbbb.......
....eebbbbbb....
...eeebbdbbdbb..
..eeeebbbdbbdbb.
kbbeeeebbbdbbba.
k.cceebeebbbbaa.
..hgeeebbbbbbaa.
...eeeeeebbbaa..
.....fffffaa....
""", "down": """
....bbeeba....
..bbeeeeeebb..
.bbbeeeeeebab.
.k.beeeeeeba.k
..bbeeeeeebba.
..abeeeeeebaa.
...aaffffaaa..
""", "up": """
....cbbbba....
..cbbbddbbbb..
.cbbbbbbbbbbb.
.k.bbbddbbba.k
..bbbbbbbbbba.
..abbbddbbbaa.
...aabbbbaaa..
"""}

# The tail from the side, by what it says. `twitch` is two pictures that take turns.
TAILS = {
    "level": """
........hg.
.....dbbghg
..bdbbbbgh.
bbbbbbaaa..
bbbaaa.....
""",
    "low": """
bbbd.......
.abbbdb....
...aabbbghg
.....aaahgh
.........h.
""",
}
TAIL_BEHIND = """
.gh.....
hgbd....
gbbbbb..
.aabbbbb
....aabb
"""  # seen past the hip from the front
TAIL_NEAR = """
..cbb..
..cbb..
..dba..
..bba..
..dba..
.hgbgh.
.ghggh.
..hgh..
"""  # hangs toward us from behind

LEGS = {"left": ["""
...bbbb..aa...
...bbbba.aa...
....bba..aa...
.....bb..aa...
.....b..aa....
...kbb.kaa....
""", """
...bbbb..aa...
..bbbba..aaa..
..bbb.....aaa.
..bb.......aa.
..b.......aa..
kbb.......kk..
""", """
...bbbbaa.....
...bbbbaa.....
....bbbaaaa...
.....bb..aaa..
.....bb..ka...
.....b........
...kbb........
""", """
....aabbbb....
...aaa.bbbb...
..aaa....bbb..
..aa......bb..
..a......bb...
kaa......kk...
"""], "front": ["""
...bbb..bba...
...bba..bba...
....b....b....
....b....b....
..kbk...kbk...
""", """
...bbb..bba...
...bba..bba...
....b...kbk...
....b.........
..kbk.........
""", """
...bbb..bba...
...bba..bba...
....b....b....
....b....b....
....b....b....
..kbk...kbk...
""", """
...bbb..bba...
...bba..bba...
..kbk....b....
.........b....
........kbk...
"""]}

BOUNCE = (0, 1, -2, 1, -2)  # how far the body moves in each frame


def raptor(name: str, facing: str, i: int, mood: str = "normal") -> np.ndarray:
    """One frame of a raptor walking."""
    ink = RAPTORS[name]
    side = "left" if facing == "right" else facing
    lively = mood == "normal"
    bob = BOUNCE[i] if lively else 0
    nod = {"crumb": (0, 1, 1, 0, 1), "toast": (1, 2, 1, 2, 1)}.get(name, (0, 0, 0, 0, 0))[i] if lively else 1
    body = (FAT if name == "crumb" else BODY)[side]
    head = walker.eyes(HEADS[name][side], mood)
    legs = LEGS["left" if side == "left" else "front"][(0, 1, 2, 3, 2)[i]]
    lift = (0, 0, 1, 0, 1)[i] if lively else 0  # both feet leave the ground for a moment
    if side == "left":
        step = layer(legs, ink, 6, 0, foot=True)
        tail = layer(TAILS["level" if lively and name != "toast" else "low"], ink, 13, (9 if lively and name != "toast" else 13) + bob + (i in (2, 4) and lively), line=False)
        lurch = (0, -1, 0, 1, 0)[i] if lively and name == "toast" else 0
        layers = [tail, pixel.move(step, 0, -lift), layer(body, ink, 4 + lurch, 10 + bob), layer(head, ink, 1 + lurch, 4 + bob + nod, line=True)]
    else:
        step = pixel.move(layer(legs, ink, 5, 0, foot=True), 0, -lift)
        sway = (0, 1, 0, -1, 0)[i] if lively else 0
        front = [layer(body, ink, 5, 13 + bob), layer(head, ink, 5, 4 + bob + nod, line=True)]
        layers = [layer(TAIL_BEHIND, ink, 1, 14 + bob - (sway > 0) + (sway < 0)), step, *front] if side == "down" else [step, *front, layer(TAIL_NEAR, ink, 8 + sway, 15 + bob, line=True)]
    out = walker.faded(pixel.stack(layers, palette.LINE_OF), mood)
    return pixel.flip(out) if facing == "right" else out


def raptor_rows(name: str) -> list[list[np.ndarray]]:
    return [[raptor(name, facing, i, mood) for i in range(1 if mood == "stilled" else 5)] for mood in MOODS for facing in walker.FACINGS]


# Professor -----------------------------------------------------------------------------------------
# A triceratops as heavy as a full bucket: a frill with a scalloped edge, three horns he is proud of,
# and pale rings around the eyes, which are only how he is colored.

TRIKE = dict(zip("Aabc", RAMP["trike_blue"])) | {
    "d": RAMP["trike_frill"][1], "g": RAMP["trike_frill"][2], "e": RAMP["raptor_belly"][2], "f": RAMP["raptor_belly"][1], "h": RAMP["cream"][3], "i": RAMP["cream"][1],
    "k": RAMP["umber"][2], "y": RAMP["trike_blue"][3], "X": RAMP["eye"][0], "w": "#fffaf0"}
TRIKE_HEAD = {"left": """
..........h.h....
........hhggghh..
.....h.hggbggbgh.
.....hhgbgggggga.
......hhbbggbggdh
...h..bbbbbggdga.
...h.byyybbbgggdh
..hhcbywXbbbgdga.
.cccbbyXXbbbbdah.
kcbbbbbyybbbada..
kkbbbbbbbbbaaa...
.kfeebbbbbaa.....
...ffeeeaa.......
""", "down": """
.....h.hh.h.....
...hhgghhgghh...
..hggggggggggh..
.hgghdggggdhggh.
.gghhdgggddhhga.
hgghhdbbbbdhhgdh
.gghhdccbbdhhga.
.ggbyyyccyyybga.
hggbyXwbbyXwbgdh
.dgbyXXhhyXXbda.
..dbbyyhhbyyba..
...abbchhbbaa...
....abkkkkaa....
.....eekkff.....
""", "up": """
.....h.hh.h.....
...hhgghhgghh...
..hggbggggbggh..
.hgggggbbgggggh.
.ggbggbggbggbga.
hgggbggggggbggdh
.gbggggbbggggba.
.gggbgbggbgbgga.
hggbgggggggbgddh
.ggggbgggbgggda.
..dgggbgggbgda..
...ddddgdddda...
.....aaaaaa.....
"""}
TRIKE_BODY = {"left": """
....cccbbb......
..ccbbbbbbb.....
.cbbbabbbbbb....
cbbbbbbbabbbb...
bbabbbbbbbbbab.b
bbbbbbabbbbbbbbb
bbbbbbbbbbbbbbb.
.eebbbbbbbbbaa..
..ffeeeebbbaa...
""", "down": """
..bbbeeeebbb..
.bbbeeeeeebba.
.bbbeeeeeebba.
.abbbeeeebbaa.
..aabbffbbaa..
""", "up": """
..cbbbbbbbba..
.cbbabbbabbba.
.bbbbbbbbbbba.
.bbbbababbbaa.
.abbbbbbbbbaa.
..abbbbbbaaa..
"""}
TRIKE_TAIL = "bbb.\nbbba\n.bba\n.ba.\n.a.."
TRIKE_LEGS = {"left": ["""
.bbb.aa.bbb.aa..
.bbb.aa.bbb.aa..
.bba.aa.bba.aa..
.ccb.ka.ccb.ka..
""", """
.bbb..aabbb..aa.
bbb...aabbb..aa.
bba....abba...a.
ccb....kccb...k.
""", """
..bbbaa..bbbaa..
..bbbaa..bbbaa..
..bbbaa..bbbaa..
..bba....bba....
..ccb....ccb....
""", """
aa..bbb.aa.bbb..
aa...bbbaa..bbb.
aa...bbaaa..bba.
ka...ccbka..ccb.
"""], "front": ["""
..bbb...bbb..
..bbb...bbb..
..bba...bba..
..ccc...ccc..
""", """
..bbb...bbb..
..bbb...bba..
..bba...ccc..
..ccc........
""", """
..bbb...bbb..
..bbb...bbb..
..bbb...bbb..
..bba...bba..
..ccc...ccc..
""", """
..bbb...bbb..
..bba...bbb..
..ccc...bba..
........ccc..
"""]}


def professor(facing: str, i: int, mood: str = "normal") -> np.ndarray:
    side = "left" if facing == "right" else facing
    lively = mood == "normal"
    bob = (0, 1, -1, 1, -1)[i] if lively else 0
    nod = (0, 0, 1, 0, 1)[i] if lively else 1
    head = walker.eyes(TRIKE_HEAD[side], mood)
    legs = TRIKE_LEGS["left" if side == "left" else "front"][(0, 1, 2, 3, 2)[i]]
    if side == "left":
        layers = [layer(legs, TRIKE, 7, 0, foot=True), layer(TRIKE_BODY["left"], TRIKE, 7, 11 + bob), layer(head, TRIKE, 0, 5 + bob + nod, line=True)]
    elif side == "down":
        layers = [layer(legs, TRIKE, 6, 0, foot=True), layer(TRIKE_BODY["down"], TRIKE, 5, 15 + bob), layer(head, TRIKE, 4, 4 + bob + nod, line=True)]
    else:
        layers = [layer(legs, TRIKE, 6, 0, foot=True), layer(head, TRIKE, 4, 3 + bob + nod), layer(TRIKE_BODY["up"], TRIKE, 5, 14 + bob, line=True),
                  layer(TRIKE_TAIL, TRIKE, 10 + (0, 1, 0, -1, 0)[i] * lively, 16 + bob, line=True)]
    out = walker.faded(pixel.stack(layers, palette.LINE_OF), mood)
    return pixel.flip(out) if facing == "right" else out


def professor_rows() -> list[list[np.ndarray]]:
    return [[professor(facing, i, mood) for i in range(1 if mood == "stilled" else 5)] for mood in MOODS for facing in walker.FACINGS]
