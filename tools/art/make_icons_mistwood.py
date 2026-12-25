"""Draws the 16x16 menu pictures of Mistwood Isle, and the mark on the ground where a thrown stick will land.

The pictures are text grids like the ones in `make_menu_icons.py`, which also draws them.
"""

from __future__ import annotations

import json

import numpy as np

import make_menu_icons as menu
import palette
import pixel
import steady
from make_menu_icons import on

BEFORE = set(menu.ICONS)
icon = menu.icon

# --- Items ---------------------------------------------------------------------------------

# One drop that has lain in a leaf long enough to become a pearl.
icon("items/it_pearl_dew", on("""
......e.......
......ed......
.....eed......
.....eddc.....
....eedddc....
...eeedddcc...
..eeeedpdccc..
..eeeedppdcc..
..deeddppdcb..
i.ddddppdccb.h
iiidddddccbhhh
.iijjccccghhh.
..iiijjhhhgg..
....iihhgg....
""", _bcde="violet", ___p="ribbon_pink", _ghij="fern"))

# --- Gear ----------------------------------------------------------------------------------

# A young fern that is still rolled up, with a red seed for a heart.
icon("gear/fernheart_staff", on("""
.....hiiii....
....hih..hii..
....hi....hi..
....hi.rs.hih.
.....h.qr.gih.
......hhh.gi..
..ii.....hih..
...hi...hxg...
....h..yxg....
.....hyxg.ih..
....yxwhih....
...yxw........
..yxw.........
.yxw..........
""", _ghij="fern", _qrs="coral_pink", _wxy="wood"))

# Blocks from a temple wall, with a line of old light in them.
icon("gear/ruin_crushers", on("""
.jjjjjjjjjjjj.
jkkjjjjjjjjjji
jkjjjjjjjjjjji
jjjjjjjjjjjjii
edddcc..edddcc
edtttc..edtttc
edtctb..edtctb
edtccb..edtccb
edttcb..edttcb
eddccb..eddccb
eddccb..eddccb
.dccb....dccb.
.dccb....dccb.
..cb......cb..
""", _bcde="temple_stone", hijk="coral_pink", __t_="cyan"))

# The round lump that she found in a stream bed. Something in it looks back.
icon("gear/lucky_amber", on("""
.....rsr......
....r...q.....
....r...q.....
.....r.q......
.....rqq......
....ddccc.....
...deedccc....
..deedddccc...
..deddggdccb..
..dddgwggccb..
..dddggggccb..
..ccddgdgdcb..
...bccccccb...
....bbbbbb....
""", _bcde="amber", _qrs="leather", g___="leaf", ___w="moss"))

icon("gear/explorers_coat", on("""
....dwwwwc....
..dddwvvwccc..
.dddddwwccccb.
ddddedwwbccccb
dddcddvwbccbcc
ddc.dddwbcc.cb
ddc.dyydbcc.cb
ssr.dyydbxx.sr
sr..ddddbxx.rr
...deeedbdddb.
...dcccdbcccb.
..ddddddbccccb
..dddddd.ccccb
..cccccc.bbbbb
""", _bcde="rust", __vw="cream", _qrs="canvas", _x__="teal", ___y="brass"))

# Two broad blades from the yard at Gullrest, white like a gull's wing.
icon("gear/gullrest_cutters", on("""
.........eed..
........eeedd.
.......ee.eddc
.......e...edc
...........edc
..........eddc
........eeeddc
.........eddc.
.........yyzyx
..........ttu.
..........tsu.
..........ttu.
..........tsu.
..........yx..
""", _bcde="steel", __xyz="brass", _ust="harbor_teal"), on("""
..eed.........
.eeedd........
ee.eddc.......
e...edc.......
....edc.......
...eddc.......
.eeeddc.......
..eddc........
..yyzyx.......
...ttu........
...tsu........
...ttu........
...tsu........
...yx.........
""", _bcde="steel", __xyz="brass", _ust="harbor_teal"))

icon("gear/fernweave_robe", on("""
....iiihhh....
...iigffghh...
..iiigffghhh..
.iiiisffshhhh.
iiiijisshhihhh
iihiijsshihghh
ihh.ijsshi.ggh
sss.yyyxxx.srr
.s.iiisshhh.r.
..iijisshihh..
..iiijsshhih..
.iijiisshihhh.
.iiijisshhihg.
.ssssssrrrrrr.
""", fghij="fern", __rs="woven", _xy_="red"))

# Wood of the ceiba, thorns and all.
icon("gear/ceiba_plate", on("""
.jj........ii.
jjjid....ciihh
jiidddccccciih
.iddwdcccwcch.
.dddddcbcccbb.
..dwdcjjcwcb..
..dddjjjjccb..
..dedcjjccbb..
..ddwdcbcwcb..
..bbbbbbbbbb..
..deddccbccb..
..dddwccwccb..
...ddddcccb...
....bbbbbb....
""", _bcde="wood", _ghij="fern", ___w="cream"))

icon("gear/barkhide_harness", on("""
....qrrrrq....
...qr....rq...
..qr......rq..
.ddd......ccc.
ddedd.ii.ccdcb
dddddiijhccccb
mbbbdijjhcbbbm
dedddihhhccdcb
.dddddihccccb.
.mbbbbdcbbbbm.
..deddccdccb..
..ddddccccbb..
...mbbbbbbm...
....ddcccb....
""", _bcde="jungle_bark", _qr_="leather", __hij="fern", __m_="mossy"))

# Blow into the snout.
icon("gear/raptor_whistle", on("""
..............
.......kk.....
......kjjkk...
.....dddjjkk.k
...dddddddjkk.
.eeddddwoddcj.
eeoddddoodccc.
edddddddddcbcc
wdwdwdwddccbcb
.......cddcbcb
.cccccccddccbb
..bbbbbbcccbbs
.........bbb.s
............ss
""", _bcde="amber_glow", __jk="teal", ___w="white", o___="umber", __s_="red"))

# --- Key items -----------------------------------------------------------------------------

# The pointed one that she holds up when she calls.
icon("key_items/amber_focus", on("""
............e.
..e.......eec.
.........eecc.
........eeccb.
.......eedccb.
......eeddcb..
.....eeddccb..
....eedddcb...
....rdddccb...
..srqqrdcb....
..rsrqqrr..e..
.sr.srqqq.....
.s...srr......
.ssssr........
""", _bcde="amber", _qrs="leather"))

# The core of the Temple of Two Hands, in two hands. What is in it is still green.
icon("key_items/core_mistwood", on("""
......dd......
....ddeecc....
...deeddccc...
..deedddcccc..
..dehhddhhcc..
..dhjhhhhjhc..
s.dhhjhhjhhb.s
ts.cdhhhhcb.rr
tss.cchhcb.rrr
stss.chhc.srrq
.tsssrrrrsrrq.
..ssssrrsrrr..
...ssmmrrmq...
....mmqqmm....
""", _bcde="amber", _h_j="leaf", _qrst="temple_stone", __m_="mossy"))


# --- The mark on the ground ----------------------------------------------------------------


def throw_mark(rx: float, ry: float) -> np.ndarray:
    """A ring that lies on the ground, in four pieces, around a cross. It closes in on the cross."""
    img = pixel.new(24, 16)
    yy, xx = np.mgrid[0:16, 0:24]
    x, y = xx + 0.5 - 12, yy + 0.5 - 7.5
    ring = (steady.hypot(x / rx, y / ry) <= 1) & (steady.hypot(x / (rx - 2), y / (ry - 1.4)) > 1) & (abs(x) > 2.4) & (abs(y) > 1.4)
    pixel.paint(img, ring, palette.RAMPS["signal"][4])
    pixel.paint(img, ring & (y > 0), palette.RAMPS["signal"][3])
    pixel.grid(img, 8, 5, "rr...rr\n.rr.rr.\n..rrr..\n.qq.qq.\nqq...qq\n", palette.keys(_qr_="coral_pink"))
    solid = img[..., 3] > 0
    under = np.roll(solid, 1, axis=0)  # a dark edge below, so that it shows on grass, on sand and on stone
    under[0] = False
    pixel.paint(img, under & ~solid, palette.RAMPS["umber"][0])
    return img


def main() -> None:
    new = [name for name in menu.ICONS if name not in BEFORE]
    for name in new:
        pixel.save(menu.draw(name), f"icons/{name}.png")
    pixel.save(np.concatenate([throw_mark(11.5, 7), throw_mark(9.5, 5.6)], axis=1), "ui/throw_mark.png")
    (pixel.ASSETS / "ui/throw_mark.json").write_text(json.dumps({"frame": [24, 16]}) + "\n")
    print(f"menu icons of Mistwood Isle: {len(new)}, and the throw mark")


if __name__ == "__main__":
    main()
