"""The shared palette. Every ramp runs from its dark outline to its brightest shade:
[line, shade, base, light, glint]. The glint is only for wet, metal and glowing things.

Anchors from the island documents are marked with `# anchor` and the place they hold in the ramp.
"""

from __future__ import annotations

from pixel import rgb

RAMPS: dict[str, list[str]] = {
    # People
    "skin": ["#6e2f35", "#cf8760", "#f3bd90", "#ffe0ba"],
    "skin_tan": ["#5a2a30", "#a8653f", "#d2935f", "#efbd87"],
    "skin_brown": ["#41202a", "#7a4632", "#a86a47", "#cf9466"],
    "hair_honey": ["#5c3424", "#a1692f", "#cf9844", "#f0c868", "#fbe7a0"],
    "hair_brown": ["#3f2322", "#734726", "#a5703a", "#cf9d58", "#ecc985"],
    "hair_white": ["#565069", "#9c98ab", "#d3d2d8", "#f6f4ee"],
    "eye": ["#2f1b2e", "#2f1b2e", "#2f1b2e", "#2f1b2e"],
    # Cloth
    "green": ["#17342f", "#256043", "#3f8f4c", "#74b85a"],
    "cream": ["#64505a", "#b59c86", "#e4d2ad", "#fbf2d8"],
    "blue": ["#171e46", "#273b80", "#3b5fb2", "#6c97dc"],
    "teal": ["#123c4a", "#1b7079", "#30a59f", "#7bdcc4"],
    "red": ["#4d1630", "#9a2637", "#d8413f", "#f58561"],
    "slate": ["#262b45", "#46506f", "#6c7a99", "#9dadc2"],
    "umber": ["#2d1c27", "#4c3334", "#6e4f45", "#94735d"],
    "canvas": ["#4c3733", "#927149", "#c2a066", "#e6cd92"],
    # Hard things
    "leather": ["#38202a", "#69402d", "#97613a", "#c98f52"],
    "wood": ["#3b2438", "#6b4238", "#9c6a48", "#cf9c68", "#ecc792"],
    "driftwood": ["#4a3a48", "#83706a", "#b5a08c", "#dccbae"],
    "brass": ["#57301c", "#a56a28", "#dba33c", "#f8d970", "#fff6c4"],
    "steel": ["#333650", "#6b738d", "#a7b1c2", "#e4ecf0", "#ffffff"],
    "iron": ["#2b2a40", "#4b4c66", "#73778f", "#a5abba"],
    "iron_far": ["#2b2a40", "#393a54", "#4b4c66", "#5f617b"],
    "rock": ["#4a4056", "#857a86", "#b9ac9f", "#e2d6b8", "#f8f0d6"],
    "roof": ["#5a2430", "#96392f", "#c8603a", "#ec9258"],  # anchor: base
    # Dogs
    "brindle": ["#2c191f", "#4f2d24", "#96602f", "#c48a48"],
    "redbrown": ["#451b20", "#843a28", "#b95f36", "#df9152"],
    "white": ["#6a5e78", "#b4a9b4", "#ece5da", "#fffaf0"],
    # Land and water
    "sand": ["#8a6656", "#c99f74", "#e6c78f", "#f2dda8", "#fdf1ce"],  # anchor: light
    "wet_sand": ["#74574f", "#a98463", "#c4a077", "#d6b98a"],
    "shallow": ["#1b7f96", "#2ea6b0", "#3fc1c0", "#86dfd1", "#e2faec"],  # anchor: base
    "deep": ["#123f69", "#1a5a88", "#1f6f9e", "#3a8fb6", "#8accd6"],  # anchor: base
    "tide": ["#143a63", "#2169a0", "#3591c9", "#79d3e6", "#eafcff"],
    "leaf": ["#17353a", "#2a6643", "#4f9a4a", "#8cc454", "#cfe37c"],  # anchor: base
    "grass": ["#2a6643", "#418a48", "#5fac4e", "#86c456", "#b9dc6e"],
    "road": ["#6f5048", "#a57d5c", "#c39c70", "#dbb988"],
    "coral_pink": ["#6b2545", "#b8405f", "#ea6f77", "#ffae98"],
    "coral_gold": ["#6b3a2a", "#c27331", "#f0a848", "#ffdf8a"],
    # Light and magic
    "amber": ["#7a2f1c", "#c2541f", "#f08c2a", "#ffc764", "#fff6d2"],  # anchor: light
    "moss": ["#17504f", "#1f7f6a", "#3fc78f", "#7cf2b4", "#e0ffec"],  # anchor: light
    "cyan": ["#14485f", "#1f8fae", "#4fd6e2", "#b8fbf4", "#ffffff"],
    "lantern_blue": ["#26397a", "#3f72c4", "#6fb7ff", "#c8e8ff"],  # anchor: base
    "static": ["#454757", "#686c79", "#8a8f98", "#b6babf"],  # anchor: base
    "static_edge": ["#4d1630", "#7f2a40", "#b63a4b", "#e27a7c"],  # anchor: base
    # Villagers of Verbena Cay, and the old iron of Old Clamps
    "hair_black": ["#1d1a2e", "#332f4a", "#4f4b69", "#7e7b98"],
    "plum": ["#371d42", "#653568", "#955390", "#c78abb"],
    "rose": ["#54233f", "#924562", "#c76f7f", "#eda9a0"],
    "dusk": ["#2a2b56", "#4a5290", "#7683bd", "#a9b7de"],
    "rust": ["#3d1c22", "#6d2f28", "#a04b30", "#cc7a45", "#eba868"],
    "verdigris": ["#173f45", "#2b6d68", "#519a86", "#8ccbaa", "#d3f0d2"],
    "olive": ["#29382f", "#566c3c", "#86a052", "#bfcc7c"],
    "olive_far": ["#29382f", "#40543a", "#556b3d", "#6d8549"],
    "imp": ["#35215c", "#6549a0", "#977fd4", "#c9b8f1", "#f3edff"],
    "dredge": ["#45272a", "#8c5a30", "#c79244", "#e9c26c", "#f9e6ab"],
    "ironwood": ["#2f1820", "#43251f", "#5a3424", "#a8744a"],
    "dream": ["#33264f", "#5a4687", "#8b74bd", "#c0b0e4", "#f1eafc"],  # sleep, slowness and blindness
}

# The dark outline that belongs to every shade.
LINE_OF: dict[tuple[int, int, int], str] = {}
for _ramp in RAMPS.values():
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


def mix(a: str, b: str, part: float) -> str:
    """`part` of the way from a to b, as a whole color."""
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * part + 0.5) for x, y in zip(rgb(a), rgb(b)))


# Soaked hair and cloth: the same ramp a step darker.
for _name in ("hair_brown", "blue", "cream"):
    _dry = RAMPS[_name]
    RAMPS[_name + "_wet"] = [_dry[0]] + [mix(_shade, _dry[0], 0.24) for _shade in _dry[1:]]
    LINE_OF.update({rgb(_shade): _dry[0] for _shade in RAMPS[_name + "_wet"]})


def keys(**ramps: str) -> dict[str, str]:
    """Letters for `pixel.grid`. `keys(abcd="skin")` gives the ramp's shades to a, b, c and d."""
    return {letter: shade for letters, name in ramps.items() for letter, shade in zip(letters, RAMPS[name])}


# Houses and rooms: sun-bleached paint, whitewash, warm plaster and the boards of a floor.
for _name, _ramp in {
    "paint_teal": ["#1d3f4c", "#3a7c80", "#5fa9a0", "#9dd3bd"],
    "paint_coral": ["#6a2c3c", "#b5605a", "#db8a76", "#f4b898"],
    "limewash": ["#5f5670", "#b3a9ae", "#ddd5c8", "#f6f1e4"],  # anchor: light, the mills
    "plaster": ["#6b4438", "#cba06e", "#e8c68e", "#f7e2b2"],
    "boards": ["#7d5846", "#ab7d58", "#c39568", "#d5ab7c"],
    "indoor_dark": ["#1d1a30", "#2a2139", "#3d2d42", "#57404a"],
}.items():
    RAMPS[_name] = _ramp
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


# The caves of Verbena Cay: limestone in their light, the dark top of the rock, the floor, still water.
CAVES = {
    "cave": ["#2b3355", "#576a8a", "#839ba9", "#b1cabe", "#ecf2d4"],
    "cave_top": ["#17243b", "#1f3049", "#273c56", "#33506a", "#4a7083"],
    "cave_floor": ["#5e5a68", "#988f85", "#b9b198", "#d0c8aa", "#eee6c6"],
    "cave_pool": ["#0e3d52", "#156076", "#1c8493", "#45b9b4", "#c6f8e4"],
    "violet": ["#3b2a63", "#6a55a8", "#9d8bdc", "#d8ceff", "#ffffff"],
    "turtle": ["#2c4a4a", "#5f8f7c", "#93bf9c", "#cfe6bd"],
    "turtle_shell": ["#44302e", "#7a5a35", "#a98446", "#d3b566", "#ece0a8"],
    "moss_dark": ["#26343f", "#3b4d53", "#566964", "#788a7c"],
}
RAMPS |= CAVES
for _ramp in CAVES.values():
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


# The people of Port Brass: dark brown skin, copper, and oilskins in signal yellow.
HARBOR_PEOPLE = {
    "skin_deep": ["#2a1520", "#5e352e", "#8c5440", "#b67d5a"],
    "copper": ["#53241f", "#a04a2b", "#d97b45", "#ffb884", "#ffe9cc"],
    "oilskin": ["#5b371f", "#b57a26", "#f3c13a", "#ffe58a"],  # anchor: base, signal yellow of Gullrest
}
RAMPS |= HARBOR_PEOPLE
for _ramp in HARBOR_PEOPLE.values():
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


# Corin: his hair, sailor's coat and its embroidery, vest and trousers. No crimson before b16.
CORIN = {
    "hair_ink": ["#13111c", "#252331", "#383649", "#5a5873", "#8f90b0"],
    "harbor_coat": ["#111a28", "#1f2f3d", "#304656", "#4c6a7a"],
    "harbor_teal": ["#122f3a", "#255662", "#377c84", "#7fc8bd"],
    "harbor_vest": ["#231e2b", "#46424f", "#65606d", "#8d8893"],
    "harbor_slops": ["#241d28", "#3e343c", "#574a50", "#776a6c"],
}
RAMPS |= CORIN
for _ramp in CORIN.values():
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


# Tessa's ribbon runs from pink to lilac, her teacup bear is honey brown, and the
# walls of Port Brass are coral, cream and mint.
RIBBONS = {
    "ribbon_pink": ["#6b2f5c", "#c05a92", "#ee93b8", "#ffc9d8", "#fff4f6"],
    "ribbon_lilac": ["#47397a", "#8566bd", "#bd98e2", "#e0cbf8", "#fbf5ff"],
    "honey_bear": ["#56301f", "#9a6234", "#c98d4e", "#e9b978", "#f8e0b0"],
    "quay_coral": ["#6f2f38", "#c06a57", "#e9967a", "#f9bfa0"],  # anchor: base
    "quay_cream": ["#6d5550", "#cdb28c", "#f5e3c0", "#fff7e2"],  # anchor: base
    "quay_mint": ["#24545a", "#549780", "#7cc4a4", "#b4e6ca"],  # anchor: base
}
RAMPS |= RIBBONS
for _ramp in RIBBONS.values():
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


# Lane tessa: her hair, vest, bows, lapels and the ribbon that runs from pink to lilac.
TESSA = {
    "hair_caramel": ["#4d2623", "#8f5630", "#c28547", "#e6b36a", "#f9dc9f"],
    "raspberry": ["#571a3a", "#a93560", "#dc5c7f", "#f799a6", "#ffcfd0"],
    "bow": ["#7a2f54", "#d56f93", "#f6a3b4", "#ffd9dc", "#fff4f2"],
    "ribbon": ["#54357c", "#a56bc4", "#dc9fe0", "#fbd3f0", "#fff3fb"],
    "lapel": ["#1f3f5c", "#3a7a9c", "#62b0c6", "#a9e2e4"],
}
RAMPS |= TESSA
for _ramp in TESSA.values():
    for _shade in _ramp:
        LINE_OF.setdefault(rgb(_shade), _ramp[0])


# Lane rooms: the rooms of Port Brass and the Windrunner. `rooms.py` gives their shades an outline, so
# that no picture depends on the order in which ramps are added here.
RAMPS |= {
    "room_coral": ["#6a2d3b", "#c56f5d", "#ea977b", "#f8bfa2"],
    "room_cream": ["#7b5f57", "#cfb48f", "#f4e2be", "#fff5dc"],
    "room_mint": ["#24504c", "#569b81", "#7dc5a3", "#b5e5c9"],
    "room_lime": ["#4a5c2c", "#8fae4e", "#bcd678", "#dcefa6"],
    "room_brick": ["#565063", "#b1a7a6", "#ded6c6", "#f3eddd"],
    "parquet": ["#5a3436", "#93624a", "#b27b5a", "#c78f69"],
    "cement_tile": ["#77655f", "#cdb795", "#e5d2ae", "#f0e1c3"],
    "flagstone": ["#4e4a5c", "#8d8689", "#aca49c", "#c3bbac"],
    "old_deck": ["#4b444c", "#948a7f", "#b7ab99", "#cac0ad"],
    "old_hull": ["#2e2730", "#5a5051", "#80746c", "#a4978a"],
    "ship_deck": ["#5e3d38", "#a9754f", "#c79465", "#ddb07c"],
    "ship_hull": ["#2d1a28", "#55302f", "#7c4736", "#a76847", "#cd9060"],
    "room_raspberry": ["#4b1a38", "#96355c", "#cf5f7c", "#f09aa4"],
    "neon_pink": ["#7a1f55", "#d93c86", "#ff62a4", "#ffb3d2", "#fff0f7"],
    "neon_cyan": ["#155070", "#22a3c8", "#4fe6fb", "#b6f8ff", "#f4ffff"],
}
