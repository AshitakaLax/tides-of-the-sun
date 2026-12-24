"""Draws the small pictures of the menus: elements and statuses at 12x12, items, gear and key items at 16x16.

Every picture is one or more text grids, two pixels smaller than the icon, and gets its outline
from the ramps. A second grid lies on top of the first with a line between them.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel

ICONS: dict[str, list[tuple[str, dict[str, str]]]] = {}


def icon(path: str, *layers: tuple[str, dict[str, str]]) -> None:
    ICONS[path] = list(layers)


def on(rows: str, **ramps: str) -> tuple[str, dict[str, str]]:
    """`on(grid, abcd="steel")`: the letters a to d are the shades of steel, from its line to its light."""
    return rows, palette.keys(**ramps)


# --- Elements ------------------------------------------------------------------------------

icon("elements/physical", on("""
........dd
.......dee
......deec
.....deec.
.z..deec..
.yzdeec...
..yzec....
..ryz.....
.sr.yy....
yy...x....
""", abcde="steel", vwxyz="brass", pqrs="leather"))

icon("elements/nature", on("""
......dddd
...dddddeb
..dddddebc
.dddddebcc
.ddddebccc
.dddebccc.
.ddebcccb.
.debcccb..
.ebccbb...
e.........
""", abcde="leaf"))

icon("elements/water", on("""
....d.....
....dd....
...ddd....
...dddd...
..ddddcc..
.dddddccc.
.deedddcc.
.deeddccc.
..ddcccc..
...cccc...
""", abcde="tide"))

icon("elements/wind", on("""
....eee...
...e...d..
.......d..
eeeeeedd..
..........
eddddddddd
.........c
dddd....cc
....c..cc.
...cc.....
""", abcde="moss"))

icon("elements/fire", on("""
....c.....
....cc....
...ccc..c.
.c.cdcc.c.
.cccddcccc
ccdddddccc
ccddeedddc
ccdeeeeddc
bccdeeedcb
.bbccccbb.
""", abcde="amber"))

icon("elements/light", on("""
....dd....
.d......d.
...eddd...
..eeeddd..
d.eeeddd.d
d.eedddc.d
..ddddcc..
...ddcc...
.d......d.
....dd....
""", abcde="amber"))

icon("elements/time", on("""
.yyyyyyyx.
..e....d..
..eccccd..
...eccd...
....cc....
....ec....
...e.cd...
..e.ccdd..
..eccccd..
.yyyyyyyx.
""", vwxyz="brass", abc="coral_gold", mnde="lantern_blue"))

icon("elements/static", on("""
.....ddds.
....ddds..
...ddds...
..dddcccs.
.ddddcccs.
....dds.r.
...dds....
r..ds.....
..ds......
..s...r...
""", abcd="static", pqrs="static_edge"))

# --- Statuses ------------------------------------------------------------------------------

icon("statuses/stun", on("""
.......e..
...d..eee.
...d...e..
..ddd.....
ddddddd...
.ddddd....
..dddc..e.
.dddcc.eee
.dc..c..e.
..........
""", abcde="brass"))

icon("statuses/slow", on("""
.......y.y
..ccc..y.y
.cdddc.yyy
cddbbdcyyx
cdbdbbcyyy
cdbddbcyy.
cddbbccyy.
.ccccccyy.
yyyyyyyyy.
.xxxxxxxx.
""", abcd="roof", vwxy="canvas"))

icon("statuses/haste", on("""
..........
dd...ee...
.dd...ee..
..dd...ee.
...dd...ee
...cc...dd
..cc...dd.
.cc...dd..
cc...dd...
..........
""", abcde="amber"))

icon("statuses/regen", on("""
........e.
.......eee
...dd...e.
...dd.....
...dd.....
dddddddd..
cccddccc..
...dc.....
...dc.....
...cc.....
""", abcde="moss"))

icon("statuses/shielded", on("""
dddddccccc
dppppcbbbc
dppppcbbbc
dppppcbbbc
dppppcbbbc
dppppcbbbc
.dpppcbbc.
.ddppcbcc.
..ddpcbc..
....dc....
""", abcd="lantern_blue", mnop="steel"))

icon("statuses/guard_break", on("""
ddddd.....
deeedrrccc
deedrrbbbc
dedrrbbbbc
deeedrrbbc
deeeedrrbc
.deedrrbc.
.dedrrbbc.
..drr.bc..
...r..c...
""", abcde="steel", pqr="red"))

icon("statuses/blind", on("""
........rr
.......rr.
..dddddr..
.ddyyrrdd.
dddyrrydcd
ddcrrxycdd
.drrxxccc.
..rccccc..
.rr.......
rr........
""", abcd="white", vwxy="blue", pqrs="red"))

icon("statuses/sleep", on("""
...eeeeee.
......ee..
.....ee...
....ee....
...eeeeee.
..........
dddd......
..d.......
.d........
dddd......
""", abcde="tide"))

icon("statuses/bound", on("""
...dddd...
..dd..cc..
..d....c..
..d....c..
.yyyyyyyx.
.yzzyyyxx.
.yzyvvyxx.
.yyyvvyxx.
.yyyvyyxx.
.xxxxxxxw.
""", abcd="steel", vwxyz="brass"))

icon("statuses/boost", on("""
....dd....
...dedd...
..dedddd..
.deddcddd.
dddccccddd
...cccc...
...cccc...
...cccb...
...ccbb...
...bbbb...
""", abcde="moss"))

icon("statuses/drop", on("""
...dddd...
...dccc...
...dccc...
...cccb...
...cccb...
cccccccccb
.cccccccb.
..ccccbb..
...ccbb...
....bb....
""", abcd="plum"))

# --- Items ---------------------------------------------------------------------------------

icon("items/it_mango", on("""
.........p.rs.
.....cdd.pprrs
...cdddddcp.q.
..ddeddddccc..
.ddeeddddcccj.
.dedddddccccj.
ddedddddccccjj
dddddddccccjjj
dddddddcccjjji
ddddddcccjjjii
cdddcccjjjjii.
cccccjjjjiii..
.cccjjjjii....
...jjii.......
""", abcde="amber", hij="red", _p="wood", oqrs="leaf"))

icon("items/it_golden_mango", on("""
.........p.rs.
.z...ddd.pprrs
zlz.dddddcp.q.
.z.eeddddccc..
..eeeddddcccc.
.eeedddddcccc.
.eeddddddccccb
ddddddddcccccb
ddddddddccccbb
dddddddcccccb.
cdddddccccbb..
cccccccccbb.z.
.ccccccbb..zlz
...cccb.....z.
""", abcde="brass", _p="wood", oqrs="leaf", hijzl="amber"))

icon("items/it_pumpkin_loaf", on("""
......dddddd..
....dddccccccb
...ddcsccsccbb
..ddccccsccscb
.cddcsccccccbb
cyyydcccsccsbb
yyzyyyccccccbb
yxyyzycccccbbb
yyyyyyccccbbb.
yzyxyyccccbb..
yyyyzyccbbb...
yyxyyycbbb....
.yyyyycbb.....
..............
""", abcd="roof", vwxy="coral_gold", ___z="cream", oqrs="leaf"))

icon("items/it_cove_stew", on("""
.....z........
....zz...z....
.....zz..zz...
......z...z...
..cccdddccccc.
.cddrrcdjjcccb
yccjjcdccrrcbx
yyycccccccbxxx
yyyyyyyyyxxxxx
.yyyyyyyxxxxw.
.ttttttttsss..
..yyyxxxxxxw..
...yyxxxxww...
....wwwwww....
""", abcd="coral_gold", opqr="leaf", _ij="red", vwxy="teal", ___z="white", _st="cream"))

icon("items/it_coconut_water", on("""
..........rr..
.........rq...
........rq....
...yyyyyrqyy..
.yyyddddrddyy.
yyddeedddjddyy
yyddddddjjjdyy
cyyyddddddyyyc
ccyyyyyyyyyybb
cgccccccccccbb
cggcccccccbbb.
.cgcccccccbbb.
..ccccccbbbb..
....bbbbbb....
""", abcg="wood", vwxy="white", mqr="coral_pink", kljde="cyan"))

icon("items/it_aloe_salve", on("""
.......s......
..s....ss.....
..sr...sr..s..
...sr.ssr.sr..
...ssrssrssr..
....ssrsrsrq..
..dddddddccc..
..dddddddccc..
...bbbbbbbb...
..ddddddcccb..
.ddddssrrcccb.
.dddssrrqcccb.
.dddsrrqccccb.
..cccccccccb..
""", oqrs="leaf", abcd="cream"))

icon("items/it_sun_pepper", on("""
...........s..
..........sr..
.......srrr...
.z....cdsrrr..
zez...cddccrc.
.z...cddcccbb.
.....cddcccbb.
....cdddccbb..
....cddccbbb..
...cdddcbbb...
..cdddcbbb.z..
.cddccbbb.zez.
cddccbb....z..
ccbb..........
""", abcd="red", mnoze="amber", pqrs="leaf"))

# --- Gear ----------------------------------------------------------------------------------

icon("gear/lantern_branch", on("""
..s..rr.s.....
s.rs.rrs..ss..
.rrrsryyyyrs..
..rryyxxxyyx..
.s.yyx....yx..
..ryx.....k...
...yx....kkk..
...yyx...dec..
....yx..ddedc.
....yx..ddddc.
....yx...jjj..
...yyx........
...yx.........
...yx.........
""", vwxyz="wood", pqrs="leaf", abcde="moss", hijk="brass"))

icon("gear/cove_tunic", on("""
.....d..d.....
..dddsddrdcc..
.dddssdrrrdcc.
ddcssrrrrrqdcc
ddcssryyrrqcdc
.c.ssryyrrq.c.
...ssrrrrqq...
...xyxyxyxx...
...sssrrrqq...
..sssyrryrqq..
..ssyrrrryqq..
.yyyyyyyyyyyx.
.dddddddccccc.
..dd.ddd.cc...
""", abcd="cream", pqrs="green", vwxy="brass"))

icon("gear/squires_sunguard", on("""
............dd
...........dee
..........deec
.........deec.
........deec..
.......deec...
......deec....
..............
.y............
.yy...........
..yy..........
..qyy.........
.q..yy........
yy...x........
""", abcde="steel", vwxyz="brass", pqrs="leather"), on("""
..............
..............
....yx........
yyyyzyyyyx....
yzddyyccbx....
yzddyyccbx....
yyyykkyyyx....
yyyykjyyyx....
yzddyyccbx....
.yddyyccx.....
.yddyycbx.....
..ydyycx......
...yyyx.......
....yx........
""", abcd="steel", vwxyz="brass", hijk="amber"))

icon("gear/sun_crest_cuirass", on("""
...dd....cc...
.eppdd..cccbb.
eeppoydccccccb
epppoydcccccbb
xyyyxccyyccbbb
..dcyccccycbb.
..dccyzzyccbb.
..dyyzzzzyycb.
..xyyyyyyyyyx.
..dccccccccbb.
...dcccccccb..
...dcccccccb..
..dccccccccbb.
..xyxyxyxyxyx.
""", abcd="leather", mnope="steel", vwxyz="brass"))

icon("gear/good_teeth", on("""
.jjjjjjjjjjjj.
jkkjjjjjjjjjji
jkjjjjjjjjjjji
jjjjjjjjjjjjii
.dd.cddddc.cc.
.dd.cddddc.cc.
.dc.cdpddc.cb.
....cdpddcb...
....cdddcb....
....cdddcb....
....cdddb.....
....cddb......
....cdb.......
....cb........
""", abcd="white", mnop="steel", hijk="coral_pink"))

icon("gear/better_teeth", on("""
.jjjjjjjj..z..
jkkjjjjjjj.z..
jkjjjjjjjjzzz.
jjjjjjjjzzzezz
.dd.cddddxzzz.
.dd.cdzddy.z..
.dc.cdzddyxz..
....cdzddyx...
....czddyyx...
....cdddyx....
....cddyyx....
....cddyx.....
....cdyx......
....cyx.......
""", abcd="white", vwxyz="brass", hijk="coral_pink", mno_e="amber"))

icon("gear/compass_rose_harness", on("""
....dcccccb...
..ddccbbbccb..
.dcb.......cb.
.dc........cb.
.xyb......xyx.
..dcb.yy.dcb..
...dccyyccb...
...dyyzyxxb...
..yyyzzyxxxx..
...dyyyxxxb...
..dcb.yx.ccb..
.dcb......ccb.
.dccb....bccb.
...dccccccb...
""", abcd="leather", vwxyz="brass"))

icon("gear/sunstone_harness", on("""
....bccccb....
...cb....bb...
..cb......bb..
.yyc......cyx.
yzycccyycccyxx
yyccccyyccccyx
.dccyyyyyxccb.
.dccyjkkjxccb.
.yyyykeejxyyx.
.yyyyjkjixyyx.
.dccyyjjxxccb.
..dccyyxxccb..
...ccccyxccb..
.....ccyxb....
""", abcd="leather", vwxyz="brass", hijke="amber"))

icon("gear/copper_band", on("""
..............
....dddddd....
..dddccccccc..
.ddc......ccb.
ddb........bcb
dbb........bbc
ddb........bcc
deddbbbbbbcccb
deeddddccccccb
cdedcddcdccccb
.cddddccccccb.
..ccdcccccbb..
....bbbbbb....
..............
""", abcd="roof", vwxye="brass"))

icon("gear/shell_charm", on("""
..y........x..
...y......x...
....yy..xx....
......yx......
....jddddc....
..ddjddddjcc..
.dddjddddjccc.
ddjddjddjddjcc
ddjddjddjddjcc
.ddjdjddjdjcb.
..ddjjddjjcb..
...ddjddjcb...
....ddjjcb....
...jjddccjj...
""", _bjc="coral_pink", vwxy="canvas", ___d="cream"))

icon("gear/ironwood_collar", on("""
..............
..............
....bbbbbb....
..bbbccccbbb..
.cb........bb.
cb..........bb
dyy........yxb
dyycd....dcyxb
dyycccyyccbyxb
cyybcbyxcbbyxb
.yycbcyxbcbyx.
..cccbyxbcbb..
....ccyxbb....
..............
""", abcd="leather", vwxy="brass"))

# --- Key items -----------------------------------------------------------------------------

icon("key_items/tide_compass", on("""
.....yyyy.....
...yyzzyyyx...
..yzddyddcyx..
.yzdddddrrcyx.
.ydddddrrrccx.
yzddddrrrddcxx
yyydddrkrdyyxx
yyyddgkgddyyxx
yydddgggdddcxx
.yydgggddddcx.
.yxdggdddccxx.
..yxccyccccx..
...xxxxxxww...
.....xwww.....
""", abcd="cream", vwxyz="brass", opr="red", hijk="slate", efg="blue"))

icon("key_items/sun_shield", on("""
.....yyyx.....
yyyyyzyyxyyyxx
yzddddyyccccbx
yzddddyyccccbx
yzddyjjjjxccbx
.ydyjjkkjixbx.
.yyjjkllkjiyx.
.yyjjkllkjiyx.
..yyjjkkjixx..
..yzyjjiixcx..
...yddyyccx...
....ydyycx....
.....yyyx.....
......yx......
""", abcd="steel", vwxyz="brass", hijkl="amber"))

icon("key_items/core_verbena", on("""
......cc......
.e...cddc...e.
....cddddc....
...cddeeddc...
...cdeeeedc...
..cddeeeeddc..
..cddeeeeddb..
y.cddddeeddb.x
yycdddddddcbxx
zyycddddddbyxx
.yyycccccbbyx.
..yzyyyyxxxx..
....yyxxx.....
..yyyyyxxxxx..
""", abcde="moss", vwxyz="brass"))


def draw(path: str) -> np.ndarray:
    size = 12 if path.startswith(("elements/", "statuses/")) else 16
    layers = []
    for rows, colors in ICONS[path]:
        lines = rows.strip("\n").split("\n")
        if [len(line) for line in lines] != [size - 2] * (size - 2):
            raise ValueError(f"{path}: {len(lines)} rows, widths {[len(line) for line in lines]}")
        img = pixel.new(size, size)
        pixel.grid(img, 1, 1, rows, colors)
        layers.append(pixel.inner_line(img, palette.LINE_OF) if layers else img)
    return pixel.stack(layers, palette.LINE_OF)


if __name__ == "__main__":
    for name in ICONS:
        pixel.save(draw(name), f"icons/{name}.png")
    print(f"menu icons: {len(ICONS)}")
