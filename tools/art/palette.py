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


def _outline(ramps: dict[str, list[str]]) -> None:
    for ramp in ramps.values():
        for shade in ramp:
            LINE_OF.setdefault(rgb(shade), ramp[0])


def _add(ramps: dict[str, list[str]], with_line: bool = True) -> None:
    """More ramps, for some of the pictures. A name can be given only once."""
    twice = RAMPS.keys() & ramps.keys()
    assert not twice, f"two ramps have the same name: {twice}"
    RAMPS.update(ramps)
    if with_line:
        _outline(ramps)


_outline(RAMPS)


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
_add(CAVES)


# The people of Port Brass: dark brown skin, copper, and oilskins in signal yellow.
HARBOR_PEOPLE = {
    "skin_deep": ["#2a1520", "#5e352e", "#8c5440", "#b67d5a"],
    "copper": ["#53241f", "#a04a2b", "#d97b45", "#ffb884", "#ffe9cc"],
    "oilskin": ["#5b371f", "#b57a26", "#f3c13a", "#ffe58a"],  # anchor: base, signal yellow of Gullrest
}
_add(HARBOR_PEOPLE)


# Corin: his hair, sailor's coat and its embroidery, vest and trousers. No crimson before b16.
CORIN = {
    "hair_ink": ["#13111c", "#252331", "#383649", "#5a5873", "#8f90b0"],
    "harbor_coat": ["#111a28", "#1f2f3d", "#304656", "#4c6a7a"],
    "harbor_teal": ["#122f3a", "#255662", "#377c84", "#7fc8bd"],
    "harbor_vest": ["#231e2b", "#46424f", "#65606d", "#8d8893"],
    "harbor_slops": ["#241d28", "#3e343c", "#574a50", "#776a6c"],
}
_add(CORIN)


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
_add(RIBBONS)


# Tessa: her hair, vest, bows, lapels and the ribbon that runs from pink to lilac.
TESSA = {
    "hair_caramel": ["#4d2623", "#8f5630", "#c28547", "#e6b36a", "#f9dc9f"],
    "raspberry": ["#571a3a", "#a93560", "#dc5c7f", "#f799a6", "#ffcfd0"],
    "bow": ["#7a2f54", "#d56f93", "#f6a3b4", "#ffd9dc", "#fff4f2"],
    "ribbon": ["#54357c", "#a56bc4", "#dc9fe0", "#fbd3f0", "#fff3fb"],
    "lapel": ["#1f3f5c", "#3a7a9c", "#62b0c6", "#a9e2e4"],
}
_add(TESSA)


# The enemies of Port Brass: tin and enamel of the Magpie, faded toy paint, neon tubes, timber of the crane.
BRASS_ENEMIES = {
    "magpie_ink": ["#12142c", "#23284a", "#38416a", "#5d6d9c", "#a9bfe4"],
    "magpie_sheen": ["#0e2a44", "#155a72", "#1f8b98", "#4fc7b8", "#c0f5dc"],
    "enamel": ["#4d4a6c", "#a3a6c0", "#dcdfe6", "#fbfaf2", "#ffffff"],
    "toy_red": ["#4a1a2e", "#93374a", "#c65a55", "#e88f74", "#ffd2ae"],
    "toy_green": ["#1c3b3f", "#3a7261", "#68a57c", "#a4cf98", "#e2f3c4"],
    "toy_blue": ["#23305c", "#43639c", "#6d97c4", "#a5cbe0", "#e4f6f6"],
    "tube_pink": ["#6b1f5c", "#c22f85", "#ff5fa2", "#ffa6cb", "#fff0f6"],  # anchor: base
    "tube_cyan": ["#134f78", "#1b9cc4", "#4de8ff", "#aef6ff", "#f2ffff"],  # anchor: base
    "crane_timber": ["#2e1a26", "#5a3530", "#8a5638", "#b98150", "#e0b27c"],
    "timber_far": ["#2e1a26", "#452a2c", "#653f32", "#85583c"],
    "dark_brass": ["#38202a", "#6f4426", "#a8722f", "#d6a349", "#f8dd8c"],
}
_add(BRASS_ENEMIES)


# Port Brass outside the city, Gullrest and the Windrunner.
COAST = {
    "harbor_deep": ["#143c5e", "#1f6087", "#2c7da0", "#519fbd", "#a9d8df"],  # anchor: base
    "harbor_shallow": ["#2a7a92", "#3f9bab", "#5cb6b9", "#97d6ca", "#e8f8ea"],
    "gold_sand": ["#7d5548", "#c08f68", "#dcb786", "#ebcf9e", "#f9e9c6"],
    "gold_wet": ["#6a4b45", "#9b7458", "#b8946c", "#cdac84"],
    "dry_grass": ["#4a5236", "#878d4a", "#a6a75a", "#c4c173", "#e6de9e"],
    "red_earth": ["#6a3536", "#a45b40", "#c17e58", "#d99e76"],
    "copper_rock": ["#4d2b38", "#935541", "#c17d55", "#dfa473", "#f5d2a4"],
    "macchia": ["#26392f", "#3f5f3a", "#66843f", "#97a94f", "#d0cc77"],
    "olive_leaf": ["#2d3b35", "#566b4a", "#83965f", "#b2bd88", "#dce0b6"],
    "orange_leaf": ["#17382f", "#2b6239", "#478a40", "#80b24c", "#bfdb6e"],
    "cypress": ["#17302e", "#234a3a", "#356347", "#568350"],
    "bleached": ["#4f4651", "#8b8079", "#b9ae9c", "#d8cfbb", "#efe8d6"],  # anchor: base
    "tar": ["#1f1a23", "#2c262a", "#3a3330", "#5b514b", "#8a7d74"],  # anchor: base
    "rusty": ["#42211f", "#793a27", "#a6522e", "#cc7e49", "#e9af7b"],  # anchor: base
    "signal": ["#6e3d1d", "#c48823", "#f3c13a", "#fbe17c", "#fff6c9"],  # anchor: base
    "straw": ["#6f5b36", "#9f8646", "#c6ab5d", "#e1cd84", "#f5eab8"],
    "sailcloth": ["#5a4f57", "#a89d94", "#d3c9b5", "#efe7d2", "#fffaf0"],
}
_add(COAST)


# Brass Quay: painted plaster, wet cobbles, harbor water, terrace stone, neon.
CITY = {
    "wall_coral": ["#6c2b3c", "#c2665c", "#e9967a", "#f9bf9d"],  # anchor: base
    "wall_cream": ["#6d4a48", "#d0ab84", "#f5e3c0", "#fff5de"],  # anchor: base
    "wall_mint": ["#1f4650", "#4f9488", "#7cc4a4", "#b2e6c6"],  # anchor: base
    "wall_rose": ["#5b2146", "#b1507e", "#dd7fa0", "#f8b4c4"],
    "wall_white": ["#5c5474", "#b7b2c4", "#e9e4e2", "#fffcf4"],
    "cobble": ["#443c4a", "#6f6665", "#8e8578", "#a9a08e", "#c6d2cf"],  # anchor: base
    "paving": ["#6a5559", "#a8917d", "#c9b598", "#dfcfb0", "#f1e6cc"],
    "terrace": ["#4b3c4a", "#8f7a70", "#b8a184", "#d6c39d", "#efe2be"],
    "timber": ["#40293a", "#77544a", "#a27c61", "#c6a07b", "#e2c59d"],
    "harbor": ["#133f5e", "#1f6285", "#2c7da0", "#4d9fb8", "#a9e2e2"],  # anchor: base
    "neon_pink": ["#6a1f4e", "#c23a7c", "#ff5fa2", "#ff9fca", "#fff0f6"],  # anchor: base
    "neon_cyan": ["#12506a", "#1f9dbd", "#4de8ff", "#a9f6ff", "#f2ffff"],  # anchor: base
    "bougain": ["#4f1b46", "#a23478", "#d9559a", "#f893c2"],
}
_add(CITY)


# The rooms of Port Brass and the Windrunner. `rooms.py` gives their shades an outline, so
# that no picture depends on the order in which ramps are added here.
ROOMS = {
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
    "room_neon_pink": ["#7a1f55", "#d93c86", "#ff62a4", "#ffb3d2", "#fff0f7"],
    "room_neon_cyan": ["#155070", "#22a3c8", "#4fe6fb", "#b6f8ff", "#f4ffff"],
}
_add(ROOMS, with_line=False)


# The Undertow of Port Brass: iron floors, old wet brick, the depth under the wheels, the canal, copper pipes.
UNDERTOW = {
    "grate": ["#17242d", "#364650", "#4b5d67", "#667c86", "#9ab2b6"],
    "old_brick": ["#2b1f2b", "#54373e", "#7a4f49", "#a06d5a", "#cda07f"],
    "under_top": ["#101a22", "#1d2a33", "#273841", "#3a525a", "#5e7f80"],
    "pit": ["#08111a", "#0d1922", "#13242e", "#1b333e", "#294853"],
    "canal": ["#0d2f40", "#154a5c", "#1f6878", "#3f949b", "#b0e4d8"],
    "silt": ["#263033", "#424d49", "#5a655a", "#75806c", "#a9b296"],
    "quay_stone": ["#22313a", "#46595f", "#6b8083", "#93a8a3", "#c6d6c8"],
    "old_copper": ["#43202a", "#85422f", "#bd683d", "#e69b61", "#ffd8a8"],
    "bellmetal": ["#5c3312", "#b87620", "#f0b23c", "#ffe07a", "#fffbe0"],
}
_add(UNDERTOW)


# Mistwood Isle, shared by the forest, both villages, the temple and the rooms.
MISTWOOD = {
    "jungle": ["#12302b", "#1a4633", "#1f5b3a", "#34804a", "#63a857"],  # anchor: base
    "fern": ["#1d4a37", "#3a7d43", "#5fae4e", "#8fcf63", "#cdea8c"],  # anchor: base
    "mossy": ["#33502e", "#6b8a3c", "#9bbf4a", "#c4dc72", "#ecf4b0"],  # anchor: base
    "wet_stone": ["#32393c", "#5a625f", "#7a7f73", "#a0a591", "#d3d8c4"],  # anchor: base
    "temple_stone": ["#3a3a40", "#6b6a63", "#928f7e", "#b9b49b", "#e2dcc0"],
    "mist": ["#8fa8a8", "#b5cac7", "#d8e8e2", "#ecf5f0", "#ffffff"],  # anchor: base
    "amber_glow": ["#7a3b17", "#cf7a1f", "#ffb03b", "#ffd57c", "#fff4d0"],  # anchor: base
    "cable_cyan": ["#13505c", "#259fab", "#56e0e0", "#a8f6ee", "#f1ffff"],  # anchor: base
    "orchid": ["#4d2057", "#8f3f94", "#c86bc9", "#e8a5e2", "#fbe2f7"],  # anchor: base
    "hearth": ["#5f2720", "#aa4a2a", "#e8783a", "#f8ab66", "#ffe0ac"],  # anchor: base
    "dawn_pink": ["#6b3a48", "#c67f79", "#f4b6a6", "#fcd8c8", "#fff3ea"],  # anchor: base
    "black_sand": ["#23232e", "#383844", "#4e4d57", "#6a6a70", "#a6abac"],
    "jungle_earth": ["#3a2828", "#64483a", "#86654a", "#a98862", "#d2b98a"],
    "jungle_bark": ["#2b2226", "#4a3a34", "#6e5846", "#93795d", "#bfa680"],
    "jungle_water": ["#10424a", "#1c6a6e", "#2f918c", "#63bcae", "#cdf0de"],
    "woven": ["#59402f", "#957046", "#c39c62", "#dfc188", "#f6e6b8"],
    "thatch": ["#3f3a2a", "#6f6a3c", "#9a9450", "#c0ba70", "#e6e0a2"],
}
_add(MISTWOOD)


# Colors that belong to one group of Mistwood's pictures only.
KATE: dict[str, list[str]] = {
    "hair_gold": ["#6a4024", "#b3823c", "#dcb565", "#f5dc8e", "#fef4c8"],  # anchor: base
    "coat": ["#4a1a22", "#8f3527", "#c4512c", "#e98549"],  # anchor: base
    "tan_cuff": ["#523629", "#956c45", "#c79a62", "#e8c891"],  # anchor: base
    "sweater": ["#6b5a56", "#c3b195", "#efe6d2", "#fffbee"],  # anchor: base
    "cargo": ["#2a2f25", "#484b2f", "#66683c", "#8f915a"],  # anchor: base
    "hiking_boot": ["#22171d", "#46322a", "#654a3b", "#916f55"],  # anchor: shade
    "backpack": ["#2c1a20", "#4f3227", "#764a30", "#a9754a"],
    "raptor": ["#153f42", "#297167", "#3f9f8a", "#7fd0ae", "#d2f4d8"],  # anchor: base
}
_add(KATE)
MISTWOOD_PEOPLE: dict[str, list[str]] = {
    "hair_dark": ["#1f1620", "#36272f", "#4f3b41", "#785c5c"],
    "hair_silver": ["#3c3a4c", "#74758b", "#a3a5b5", "#d2d4da"],
    # The dinosaurs of the Mossy Valley.
    "raptor_teal": ["#123a42", "#1f7a76", "#36ab98", "#82dfb8"],
    "raptor_crest": ["#1a2c5a", "#22609a", "#3f8fd0", "#8fc8ea"],
    "raptor_sand": ["#5f4028", "#b98a4e", "#e3bf78", "#f9e6ac"],
    "raptor_toast": ["#3f1d1e", "#8a3f2e", "#c06942", "#e8a26c"],
    "raptor_dam": ["#1e2d33", "#3d5c5a", "#628c7c", "#a0c4a6"],
    "raptor_dam_far": ["#1e2d33", "#2f4749", "#476a64", "#5b8276"],
    "raptor_belly": ["#6a5a56", "#cbbf9c", "#f3ebce", "#fffbea"],
    "trike_blue": ["#26324f", "#4f6a94", "#7b9ac0", "#b6cde2"],
    "trike_frill": ["#33345a", "#6a6fa3", "#94a3cc", "#c3cfe8"],
}
_add(MISTWOOD_PEOPLE)
MISTWOOD_ENEMIES: dict[str, list[str]] = {
    "root_bark": ["#2c1c26", "#5a3a36", "#875d44", "#b5895e", "#dcbb88"],
    "root_ill": ["#2d2442", "#5b5180", "#9086b4", "#c3bbdc", "#f0ecfa"],  # the Static in the tips of roots
    "root_grey": ["#2c1c26", "#58504e", "#827a72", "#aaa296", "#cfc8ba"],
    "root_far": ["#251a28", "#49323a", "#6c4b42", "#8f6c52", "#b08f6c"],
    "root_ill_far": ["#2a2240", "#4c446c", "#756b98", "#a097bc", "#cdc6e0"],
    "vine_thick": ["#143a30", "#2a7a3e", "#4aa84a", "#8ad65c", "#d6f59a"],
    "sunhat": ["#2b4a2c", "#5d8a35", "#93b83f", "#c9da62", "#f1f3a6"],
    "beetle": ["#1a1846", "#2c3c94", "#4668d6", "#7fb4f4", "#e4f6ff"],
    "beetle_sheen": ["#3a184f", "#7d3096", "#b956bf", "#ea9bdc", "#ffe6fb"],
    "frog_gold": ["#5e2a14", "#c56a1c", "#f7a82c", "#ffd75c", "#fff6c0"],
    "frog_blue": ["#17255c", "#2a4bb0", "#4179e0", "#83b8f8", "#e0f2ff"],
    "sheath": ["#1b2034", "#38425c", "#586884", "#8a9cb4", "#cfdbe4"],
}
_add(MISTWOOD_ENEMIES)
MISTWOOD_EFFECTS: dict[str, list[str]] = {
    "monkey": ["#3a2222", "#714630", "#a06b42", "#cb975c"],
}
_add(MISTWOOD_EFFECTS)
FOREST: dict[str, list[str]] = {
    "jungle_floor": ["#1d4234", "#3d7640", "#528c46", "#6ea64f", "#a3c765"],
    "moss_top": ["#2c4f31", "#5f8c42", "#7ca74a", "#98c052", "#c4dc72"],
    "treetops": ["#0f2a24", "#173f2d", "#1f5b3a", "#337a45", "#62a553"],
    "basalt": ["#20272d", "#38434a", "#535e60", "#7a867f", "#b4c4b8"],
    "mist_sea": ["#12475a", "#1a5a70", "#216c80", "#3f93a0", "#b8e6e0"],
    "mist_shallow": ["#1d6a72", "#2b8a8a", "#3fa79e", "#7accba", "#e0f8ea"],
    "mist_deep": ["#44676a", "#638a87", "#83a8a1", "#a9c6bf", "#d8e8e2"],
    "ceiba_leaf": ["#17392c", "#2a6a3f", "#42904a", "#72b556", "#b4dc72"],
    "fig_leaf": ["#112f2a", "#1c5138", "#2d7143", "#529a51", "#93c866"],
    "fern_leaf": ["#17402f", "#2f7340", "#4b9a49", "#7fc45c", "#cdea8c"],
    "cloud_leaf": ["#1c3b3a", "#2f6355", "#4d8a69", "#86b88a", "#cbe4b8"],
    "vine": ["#173a2c", "#2d6a3a", "#4c9440", "#82bb55", "#c4dc72"],
    "ceiba_bark": ["#363a3a", "#696b5f", "#92927c", "#bab99a", "#dedcbd"],
}
_add(FOREST)
FERNHOLLOW: dict[str, list[str]] = {}
_add(FERNHOLLOW)
HIGH_CEIBA: dict[str, list[str]] = {
    "great_bark": ["#4a3440", "#84695f", "#b29a82", "#d3bf9f", "#efe2c2"],
    "great_leaf": ["#17382f", "#266140", "#418d49", "#78b852", "#c3e07a"],
    "village_cobble": ["#474d49", "#858c79", "#aaae95", "#c3c5aa", "#e0e1c8"],
    "village_slab": ["#55504a", "#9b947c", "#c4bda1", "#dad3b7", "#f1ebcf"],
    "village_wood": ["#3c2530", "#76503d", "#a67850", "#cc9f6c", "#e9ca94"],
    "village_shingle": ["#3f313c", "#705f63", "#97847d", "#b9a799", "#dccdb9"],
    "cloud_sea": ["#7f9bb0", "#a3bcc8", "#c2d5da", "#e2ecea", "#fff6ee"],
    "dry_bed": ["#4a4440", "#8b7f68", "#b0a382", "#c9bd9a", "#e5dcbc"],
}
_add(HIGH_CEIBA)
TEMPLE: dict[str, list[str]] = {
    "slab": ["#514a41", "#867c67", "#afa68b", "#c9c1a1", "#ebe4c8"],
    "carved": ["#35363a", "#5f6057", "#85826f", "#a9a48a", "#d3ceb0"],
    "temple_top": ["#0e1916", "#16241f", "#1f3329", "#2d4a38", "#4c7048"],
    "temple_pit": ["#0a1718", "#112425", "#193332", "#254a43", "#3c6b5c"],
    "clear_water": ["#12484f", "#1f6d70", "#2d8a86", "#55b0a1", "#c9f0df"],
    "clear_shallow": ["#1f6d70", "#3b9c93", "#62bfac", "#96dcc6", "#e6fbee"],
    "well_amber": ["#6e3418", "#a45a1c", "#c67a26", "#eda136", "#ffcb69"],
}
_add(TEMPLE)
MISTWOOD_ROOMS: dict[str, list[str]] = {
    "room_shade": ["#0f1a18", "#1b2a24", "#2c4035", "#47604d"],  # the tops of the walls, darker than any room
    "bamboo": ["#47492a", "#8c8f47", "#bdb95f", "#e0d98c", "#f8f4c8"],
    "split_bamboo": ["#6a5535", "#b19763", "#cfb87d", "#dfcd97", "#f0e4b8"],
    "worn_stone": ["#4a514b", "#878c79", "#a5a992", "#bcbfa7", "#d9dbc6"],
    "tree_wall": ["#4a2923", "#874f36", "#b3734a", "#d4975f", "#efc48c"],
    "tree_floor": ["#6d4630", "#ba8d5e", "#d6b07c", "#e5c797", "#f4dfb8"],
    "canopy_light": ["#2a6650", "#63b06f", "#a5da88", "#d9f2b0", "#f8fddb"],
}
_add(MISTWOOD_ROOMS)
MISTWOOD_SCENERY: dict[str, list[str]] = {}
_add(MISTWOOD_SCENERY)


# Crownhaven Atoll: a city of honey stone, a city of green glass, and a vault under the sea.
CROWNHAVEN = {
    "palace_stone": ["#6b4c4c", "#b8946f", "#e6cfa5", "#f6e8c8", "#fffaea"],  # anchor: base
    "palace_roof": ["#4f1f2a", "#87382f", "#b9543a", "#dd8457", "#f7bb8c"],  # anchor: base
    "bougainvillea": ["#5a1a45", "#9b2a63", "#d6417b", "#f283a6", "#ffd0dc"],  # anchor: base
    "royal_blue": ["#141c44", "#1d3369", "#274c8e", "#4f7fc0", "#a4c8ea"],  # anchor: base
    "lagoon": ["#0f5a74", "#1f8aa0", "#35b8c6", "#7fdcda", "#e4fbf4"],  # anchor: base
    "lagoon_deep": ["#0f3f63", "#17587f", "#1f779b", "#4aa3b8", "#a6dde0"],
    "dome_glass": ["#1b5354", "#3a9384", "#6cc7b0", "#a9e6cf", "#effff4"],  # anchor: base
    "crown_brass": ["#4a2c20", "#8a6128", "#bf9440", "#e5c56e", "#fff0b8"],  # anchor: base
    "crystal": ["#14546e", "#2fa6c8", "#7debff", "#c4f8ff", "#ffffff"],  # anchor: base
    "atoll_sand": ["#8f7660", "#cdb088", "#eed9ac", "#faebca", "#fffbe8"],
    "bridge_stone": ["#5c5a70", "#a3a1ad", "#d3d0cd", "#efece2", "#ffffff"],  # the old white arches
    "white_walk": ["#56657c", "#9fb0ba", "#d5dfde", "#f1f7f1", "#ffffff"],  # the walks of Glasswater
    "palace_garden": ["#1c3b34", "#2f6a43", "#4c9450", "#85bd5e", "#cbe387"],
    "vault_iron": ["#161d30", "#2a3a50", "#44596c", "#6f8794", "#aac0c4"],
    "vault_floor": ["#2c3648", "#4d5f70", "#6b8090", "#8ea4ae", "#c5d6d8"],
    "lit_floor": ["#0d2a44", "#13506a", "#1f8a96", "#5fd6cb", "#d8fff0"],  # Glasswater's floors at night
    "far_storm": ["#3a3f5c", "#565d7d", "#767e9b", "#9ba3b8", "#c6ccd6"],  # on the southern horizon
    "beacon_red": ["#4a1026", "#94202f", "#e0403a", "#ff8a5c", "#ffe2b8"],
}
_add(CROWNHAVEN)


# Colors that belong to one group of Crownhaven's pictures only.
LEVI: dict[str, list[str]] = {
    "skin_sun": ["#5f2a2c", "#b06b45", "#dd9d6c", "#f8cb9a"],  # a year at sea; anchor: base
    "hair_sandy": ["#40291f", "#75522f", "#a97e47", "#d6ae6c", "#f5dfab"],
    "beard": ["#43271d", "#74482a", "#9f6b36", "#c69250"],
    "anchor_iron": ["#1f1b26", "#3c3a45", "#5e5d66", "#8f9094", "#d0d3cf"],
    "prince_slops": ["#131731", "#22294b", "#343f69", "#54659a"],
    "sea_boot": ["#24181c", "#46312a", "#674a39", "#93704f"],
}
_add(LEVI)
JEN: dict[str, list[str]] = {
    "sage_hair": ["#21151f", "#382626", "#4e362c", "#734f39", "#a98158"],  # anchor: between shade and base
    "sage_robe": ["#625468", "#b9aba9", "#ebe3d3", "#fffaef"],  # anchor: base
    "sage_teal": ["#10303c", "#1a525c", "#267a80", "#4fb0a8"],  # anchor: between shade and base
    "sage_violet": ["#241b40", "#453768", "#66538f", "#927fbc"],  # anchor: between shade and base
    "sage_scarf": ["#34706d", "#72b3a4", "#a6dcc6", "#def8e8"],  # anchor: base
    "sage_slops": ["#1f1730", "#352a49", "#4c3e61", "#6a5a80"],
}
_add(JEN)
CROWNHAVEN_PEOPLE: dict[str, list[str]] = {
    "court_honey": ["#5f3322", "#b06f30", "#dda04a", "#f6cd7e"],  # Kingsreach: honey, linen and royal blue
    "court_linen": ["#6b5357", "#c4a88f", "#ecdcbd", "#fff7e6"],
    "court_blue": ["#151d49", "#24407c", "#3563b0", "#6b9bdc"],
    "bay_green": ["#12352f", "#256353", "#41937a", "#86cbaa"],  # Glasswater: white, green and brass
    "bay_white": ["#4f5b74", "#a9b6c4", "#e2e9e8", "#ffffff"],
    "night_coat": ["#14162a", "#262b47", "#3a4264", "#5f6b92"],
    "hair_court": ["#51474f", "#978a83", "#cabfae", "#ebe3d0", "#fbf7ea"],
    "hair_ginger": ["#4b2019", "#94412a", "#cf6d38", "#f3a660", "#ffd492"],
    "marmalade": ["#5c2618", "#bd5a20", "#ee8f37", "#ffc070", "#fff1d8"],
    "smoke": ["#4a4554", "#827c8a", "#b3aeb8", "#dcd9de"],
}
_add(CROWNHAVEN_PEOPLE)
CROWNHAVEN_ENEMIES: dict[str, list[str]] = {
    "warden_iron": ["#131733", "#27335e", "#3d4f80", "#6079ab", "#a9c1e4"],  # Warden Prime
    "warden_far": ["#131733", "#1f284c", "#2f3d66", "#46598a", "#6c82b2"],
    "shutter_blue": ["#11245c", "#1d56b4", "#2f88e6", "#82c8fb", "#e6f8ff"],
    "shutter_red": ["#4c0f22", "#a3242c", "#e5483a", "#ff8f5e", "#ffe4c0"],
    "stalker": ["#1f1c4c", "#3d4191", "#6170c4", "#9fb0ea", "#e2ecff"],  # the Reef-Stalker and what it carries
    "stalker_rock": ["#3a3350", "#6a6078", "#958a96", "#bdb2b0", "#e2d8cc"],
}
_add(CROWNHAVEN_ENEMIES)
CROWNHAVEN_EFFECTS: dict[str, list[str]] = {
    "star_chart": ["#5a3a28", "#b8843a", "#f5d98c", "#fff5d2", "#ffffff"],  # Jen's thin lines of white gold
    "hour_glow": ["#2d2563", "#5c4fb0", "#988ce6", "#d6cfff", "#ffffff"],  # time that runs slowly
    "emerald_bloom": ["#0d3b35", "#12714f", "#1fb673", "#7ff0a4", "#e8ffe6"],
    "hammer_iron": ["#22233a", "#454960", "#6a7087", "#99a1b3", "#d9e0e8"],
    "cast_iron": ["#23253a", "#474c62", "#717891", "#a9b1c1", "#eef3f7"],  # Sophie, for a moment
    "coat_blue": ["#141c44", "#1f3a78", "#2f5fae", "#6a9be0"],
}
_add(CROWNHAVEN_EFFECTS)
REEF: dict[str, list[str]] = {  # living coral and what lives in it
    "polyp_pink": ["#6b2048", "#c23f74", "#f2708f", "#ffb0ad", "#fff0e6"],
    "polyp_violet": ["#43265f", "#7d4aa3", "#ad74cf", "#d9aaee", "#f8e6ff"],
    "polyp_teal": ["#12505a", "#1f8f8a", "#46c9ad", "#a2f0cf", "#ecfff4"],
    "polyp_lime": ["#3a4a24", "#6f8a35", "#a6bd4c", "#dce27f", "#fbf9c8"],
    "polyp_orange": ["#6e2c1f", "#c1562b", "#f08b45", "#ffc37f", "#fff0cf"],
    "polyp_gold": ["#64391f", "#b87d2d", "#eab545", "#ffe28a", "#fffad6"],
    "polyp_cream": ["#6b5566", "#b79b9c", "#e6cfbf", "#fbecd9", "#ffffff"],
}
_add(REEF)
KINGSREACH: dict[str, list[str]] = {
    "honey_cobble": ["#5d4a4e", "#a0866a", "#c5ab86", "#d9c09a", "#f1e3c2"],  # the streets
    "honey_flag": ["#6f5c5c", "#b39c82", "#d6c4a4", "#e8dabc", "#fbf4e0"],  # landings and the forecourt
    "honey_wall": ["#5a4046", "#a08064", "#ccb08a", "#e3cda6", "#f7ecd0"],  # what holds up a terrace
    "garden_path": ["#7a5f56", "#c09f80", "#dcc09c", "#ecd8b6", "#faeed2"],
    "clipped": ["#17352f", "#28583c", "#3b7a45", "#5f9f4d", "#94c65f"],  # hedges
    "bloom_leaf": ["#1d3a32", "#2f5f3f", "#46854a", "#73ad55", "#a9cf6a"],
    "royal_cloth": ["#141c44", "#1d3369", "#274c8e", "#3f69ae", "#7f9fd4"],
    "sun_plaster": ["#6d4440", "#cf9f72", "#edc894", "#f9e0b6", "#fff3d8"],  # some houses are not stone
    "shell_plaster": ["#6a424a", "#cf9a8c", "#ecc2ac", "#f9ddc8", "#fff1e4"],
    "sea_shutter": ["#153a4c", "#256a80", "#3d93a2", "#74bfc0", "#bfe6da"],
    "quay_plank": ["#40303a", "#7d6353", "#a68a6c", "#c4a985", "#e0caa4"],
    "trim_stone": ["#6f5a58", "#c8b091", "#f2e3c4", "#fff9ea"],  # frames, cornices, columns
    "sunburn": ["#6a2430", "#b95b48", "#e58a68", "#f7b48c"],  # Levi after eleven miles at the oars
}
_add(KINGSREACH)
GLASSWATER: dict[str, list[str]] = {
    "glass_lagoon": ["#0f4a68", "#1c7696", "#2790ab", "#52b7c2", "#d2f6ee"],  # the calm water between the domes
    "glass_asleep": ["#1c4450", "#3b7078", "#5a9390", "#8dbcb0", "#d3eadf"],  # panes with no light behind them
    "wash_stone": ["#54566a", "#8f949e", "#b8bab6", "#d6d5c9", "#f0eee2"],  # the old workshop at the edge
    "chalk_blue": ["#1c2f6b", "#33539e", "#5077c4", "#8fb0e4", "#d9e8fb"],  # chalk that shows on white walks
    "board_green": ["#152b2f", "#23454a", "#2f5a5c", "#4a7b78", "#8fb3aa"],  # blackboards
}
_add(GLASSWATER)
VAULT: dict[str, list[str]] = {
    "vault_top": ["#080d1a", "#101828", "#1a2538", "#2a3a50", "#44596c"],  # the tops of the walls, and the dark around a room
    "vault_shaft": ["#070c18", "#0c1424", "#131f36", "#1d3250", "#2f6480"],  # the old well shaft that nobody sees the bottom of
    "vault_sea": ["#0f3f63", "#175a80", "#1f7396", "#3493ad", "#8fd8dc"],  # the lagoon outside the glass
    "vault_plate": ["#3b4a5c", "#6d8290", "#8fa4ae", "#a9bcc2", "#d8e6e4"],
    "well_cyan": ["#12486a", "#1f86b0", "#3fbfdc", "#8fecf6", "#ffffff"],
    # The four signs of the terminals. Cyan is left for the core, and red for warnings.
    "sign_sun": ["#5c3312", "#b8701c", "#f4b436", "#ffe27a", "#fff8d8"],
    "sign_fish": ["#1d4a2a", "#3f8c3a", "#8ed64a", "#c9f27e", "#f6ffd8"],
    "sign_star": ["#5a1a3c", "#b03a68", "#f47a9c", "#ffb4c4", "#fff0f0"],
    "sign_moon": ["#2c2460", "#5f4fb8", "#a48cf4", "#d0c0ff", "#f8f4ff"],
    "archive_wood": ["#2c2030", "#54403c", "#7a5c4a", "#9c7a5e", "#c4a482"],
    "archive_rug": ["#141c3c", "#20305c", "#2e4680", "#5570a8", "#a8bce0"],
}
_add(VAULT)
PALACE_ROOMS: dict[str, list[str]] = {
    "palace_dark": ["#1d1630", "#2a2036", "#46334c", "#66505c"],  # the tops of the walls, darker than any room
    "hall_marble": ["#6d6474", "#bdb4b0", "#dcd6cc", "#ebe6db", "#fbf8ee"],
    "marble_dot": ["#4c5474", "#7484a6", "#93a2be", "#b4c0d2"],
    "royal_oak": ["#553637", "#8f6247", "#b58459", "#c99c6e", "#e2bd8e"],  # the parquet
    "inn_flags": ["#4d4453", "#85776f", "#a59787", "#b9ac99", "#d4cab4"],
    "papered": ["#4d6064", "#a3bba9", "#c5d6c0", "#d9e6cf"],  # the walls people live between
    "panelling": ["#70596a", "#c5b19c", "#ece0c8", "#fbf5e4"],
    "whitewash": ["#645a72", "#bdb3b0", "#e4ddd0", "#f7f3e8"],
    "ship_rib": ["#2f2029", "#5b3e38", "#80594a", "#a67c5f", "#c9a283"],
    "case_glass": ["#467c8c", "#94c8d0", "#bfe3e4", "#e8faf6"],
    "velvet": ["#4c1430", "#86234a", "#b83c5c", "#df7382"],
}
_add(PALACE_ROOMS)
GLASS_ROOMS: dict[str, list[str]] = {
    "glassroom_top": ["#0b1725", "#14283a", "#1f4354", "#3a7482", "#7fc0b8"],  # the dark round the rooms; shade is the map builder's color
    "glassroom_wood": ["#6b5248", "#b39674", "#d9c29b", "#e9d8b6", "#f8eed6"],
    "glassroom_tile": ["#566a78", "#a9bcc0", "#d3e0dd", "#e8f1ec", "#ffffff"],
    "glassroom_panel": ["#53606e", "#b3bfc2", "#dce3de", "#eef3ec", "#ffffff"],
    "glassroom_violet": ["#251c48", "#43367c", "#6553a4", "#9a87d2", "#dcd1f5"],  # the long panel of Jen's robe
    "glassroom_pad": ["#5e463e", "#b08d68", "#d8b98c", "#eed8b0", "#fcf0d4"],
    "glassroom_dust": ["#4c4a4e", "#807d7a", "#a6a29a", "#c4c0b4", "#dedbcf"],
    "glassroom_water": ["#07121f", "#0d2031", "#143046", "#24506a", "#6fa6b4"],  # the lagoon at night, seen from inside
}
_add(GLASS_ROOMS)
CROWNHAVEN_SCENERY: dict[str, list[str]] = {}
_add(CROWNHAVEN_SCENERY)


# The Starlight Shoals: every outdoor family, the grotto and Prism Deep use these.
STARLIGHT: dict[str, list[str]] = {
    "star_shallow": ["#2f94a6", "#5cc3c9", "#8fe6dc", "#c3f5e9", "#f4fffb"],  # anchor: base
    "star_lagoon": ["#17597c", "#2587a0", "#38b2c4", "#74d3d3", "#c9f4ea"],  # anchor: base
    "star_deep": ["#0a1a3d", "#0f2a54", "#143b6b", "#255d92", "#5a95bd"],  # anchor: base
    "star_sand": ["#a88f8a", "#dcc4a6", "#fbf1d9", "#fffaee", "#ffffff"],  # anchor: base
    "star_driftwood": ["#4d3c3c", "#7b6455", "#a88f74", "#ccb797", "#ebdfc4"],  # anchor: base
    "star_sail_pink": ["#7a4a5e", "#bd7f8a", "#e3abaa", "#f5d0c6", "#fff0e6"],  # sun-faded sailcloth
    "star_sail_yellow": ["#7d5f3a", "#c29c55", "#e8cb80", "#f7e6af", "#fffbe0"],
    "star_lantern": ["#8a4a24", "#d98c3c", "#ffd37a", "#ffeab4", "#fffbe8"],  # anchor: base
    "star_violet": ["#332f6b", "#6a62b8", "#a9a2f0", "#cfcafb", "#f3f1ff"],  # anchor: base
    "star_glow": ["#1a6f84", "#38b2c4", "#8fe6dc", "#d2fff0", "#ffffff"],  # plankton under a step
    "varek_red": ["#3d0b1c", "#841a2a", "#d42a3c", "#ff6a6a", "#ffc4b4"],  # anchor: base
    "tarred_rope": ["#241c1a", "#3e312a", "#5b4a3a", "#84705a", "#b09b7e"],  # anchor: base
    "pulley_red": ["#5a1a1e", "#a03330", "#e0523f", "#f58a68", "#ffc9a4"],  # anchor: base
    "pearl_shell": ["#8a8296", "#c2b9c2", "#f3ede6", "#fbf8f4", "#ffffff"],  # anchor: base
    "high_sky": ["#2f6d9e", "#54a0cc", "#7cc8f2", "#b4e2fb", "#e8f8ff"],  # anchor: base
    "relay_iron": ["#1c2436", "#384760", "#5d6f86", "#8d9eae", "#c6d1d6"],  # the masts of the old world
    "star_coral": ["#5e2744", "#a8486a", "#e07a8c", "#f7b0a8", "#ffe2d2"],
    "south_light": ["#3a2c4e", "#6d4560", "#b06a6c", "#e8a67c", "#ffe0aa"],  # heat lightning on the southern horizon
}
_add(STARLIGHT)


# Colors that belong to one group of the Shoals' pictures only.
VAREK: dict[str, list[str]] = {
    "varek_hair": ["#26242e", "#4b484f", "#78757a", "#a6a6ac", "#d9dbdf"],  # anchor: between shade and base
    "varek_skin": ["#43201f", "#99624d", "#c9977a", "#e8c2a2"],  # anchor: base
    "varek_coat": ["#0e0b13", "#1f1a20", "#332d35", "#544c57", "#7b7280"],  # anchor: shade. It hangs in the light of a night
    "varek_lining": ["#2a0c16", "#4e141f", "#7c2229", "#a83a3a"],  # anchor: between shade and base
    "varek_gold": ["#33211b", "#6f5029", "#a5813f", "#d8b968", "#f8e9ae"],  # anchor: base
    "varek_plate": ["#1f181c", "#453c3b", "#6d625c", "#a09385", "#d8cbb4"],  # anchor: between shade and base
    "varek_patch": ["#1f110f", "#36201a", "#543524", "#835b3e"],  # anchor: between shade and base
    "varek_blade": ["#211f29", "#55525d", "#8c8b95", "#c8c9cf", "#ffffff"],
    "varek_static": ["#5a0f26", "#b81f3e", "#ff4a5e", "#ffa0a4", "#fff0ea"],  # anchor: base
}
_add(VAREK)
SHOALS_PEOPLE: dict[str, list[str]] = {
    "diving_suit": ["#2f3a40", "#5c6b66", "#84958a", "#adbdae"],  # canvas and rubber, gone soft with salt
    "scale_shell": ["#6e6684", "#b0a4b8", "#efe7e4", "#ffffff"],  # Coraline's scales of pearl shell
    "abalone": ["#1c3a4a", "#2f6a70", "#4f9c94", "#93d3bd"],  # the inside of the shell, as a dress
    "boat_cloak": ["#0d0f1d", "#1a1d32", "#282d48", "#434c6c"],  # the coats of the Ironbound
    "vow_iron": ["#04050c", "#0c0f1b", "#171c2c", "#2a3247", "#4a566f"],  # the flagship, as she looks at night
    "vow_sail": ["#05060c", "#0d0e18", "#181925", "#2b2c3c"],
    "lantern_pink": ["#8c3f63", "#d97a9c", "#ffafc0", "#ffdade", "#fff6f2"],  # paper lanterns beside the gold and violet ones
    "lantern_sky": ["#2a4a92", "#4f8ad2", "#86c6fb", "#c9ebff", "#f8feff"],
    "lantern_green": ["#1f6150", "#4fb07e", "#96e2a6", "#d4f8c8", "#fafff0"],
    "lantern_blank": ["#8c7868", "#d9c5a6", "#f8edd4", "#fffaec", "#ffffff"],
    "bottle_marigold": ["#7c4410", "#d98a1c", "#ffbe2e", "#ffe27c", "#fffbdc"],
    "bottle_cocoa": ["#5c2c28", "#a85c44", "#e09468", "#ffc8a0", "#fff0de"],
    "bottle_tar": ["#1c1c4c", "#3f3f96", "#6f74dc", "#aab4ff", "#eef2ff"],
    "bottle_sand": ["#1f6070", "#4fb0a0", "#a2eabc", "#dcffd8", "#ffffff"],
}
_add(SHOALS_PEOPLE)
SHOALS_ENEMIES: dict[str, list[str]] = {
    "gloam": ["#544ca4", "#0b0f2c", "#141a42", "#20295e", "#33407f"],  # night with a lit rim: its line is lighter than itself
    "gloam_rim": ["#544ca4", "#7d74d2", "#a9a2f0", "#d6d1ff", "#ffffff"],
    "silver_ray": ["#4b4488", "#918bc9", "#c4c0ea", "#e8e6fb", "#ffffff"],
    "jelly_frill": ["#5a4a9c", "#9c86dc", "#c9b4f4", "#eadcff", "#ffffff"],
    "prism_glass": ["#2b4a86", "#6a9ad6", "#a6d2f2", "#d9f2fb", "#ffffff"],
    "storm_cloud": ["#2f2c60", "#54519a", "#7f7dc4", "#b3b5e6", "#e8e9fc"],
}
_add(SHOALS_ENEMIES)
SHOALS_EFFECTS: dict[str, list[str]] = {  # what cut glass makes of white light
    "prism_rose": ["#a84f7c", "#e06a9a", "#ff9fc4", "#ffd3e2", "#ffffff"],
    "prism_gold": ["#94682e", "#e0ac4c", "#ffe08a", "#fff2c4", "#ffffff"],
    "prism_mint": ["#2a7f7c", "#4cc4ae", "#8ff0d8", "#d2fff0", "#ffffff"],
    "prism_violet": ["#4b4488", "#7d74d2", "#b3a8f6", "#e0dbff", "#ffffff"],
    "manta_back": ["#0b1738", "#17325f", "#26548c", "#4386b8", "#9fd0e2"],  # a night sea with wings
    "manta_belly": ["#4c5f8a", "#9db6cc", "#d6e6ec", "#f8fcf8", "#ffffff"],
    "dawn_rose": ["#8c4060", "#dc7d88", "#f7b096", "#ffd8ac", "#fff6dc"],  # the sky just before the sun
    "royal_vow": ["#141f52", "#2a4494", "#4b74cc", "#93b8f0", "#eaf4ff"],  # Levi's blue, when he means it
    "kind_rain": ["#2b5c92", "#5aa2d2", "#a6dcee", "#e6faf6", "#ffffff"],
    "shadow_water": ["#0a1322", "#14293e", "#1f455c", "#34708a", "#74b4c0"],  # Corin's side of the sea
    "pearl_glow": ["#5d4f96", "#a898dc", "#e4d8f6", "#fbf4ff", "#ffffff"],
}
_add(SHOALS_EFFECTS)
FLATS: dict[str, list[str]] = {
    "flats_rock": ["#5c4f6b", "#9a8a9c", "#cbbcbd", "#e9dccf", "#fdf6ea"],  # old coral, worn smooth by the tide
    "mast_rust": ["#3a2024", "#74433a", "#a86a4c", "#d39a6c", "#f0cfa0"],  # on the iron of the relay towers
    "glass_coral": ["#1a2350", "#304680", "#4d6fa2", "#84aeca", "#d6f2ee"],  # the walls of the Glass Grotto
    "grotto_top": ["#0b1430", "#131d3c", "#1b294c", "#283b68", "#40588e"],
    "grotto_floor": ["#262a56", "#3d4474", "#575f90", "#737bab", "#aeb0d2"],
    "grotto_pool": ["#0c2a4c", "#14476c", "#1f6a8c", "#45a3b0", "#c0f4e6"],
    "bottle_green": ["#123c34", "#2a7a56", "#57b886", "#a8ecbe", "#f0fff2"],
    "bottle_amber": ["#5a2d14", "#a9601f", "#e39a3c", "#ffd084", "#fff4d2"],
    "bottle_blue": ["#16265f", "#2b50b0", "#5589e6", "#a6cdfc", "#f0f8ff"],
    "bottle_rose": ["#5e2550", "#b05490", "#e68cbc", "#ffc6de", "#fff2f8"],
    "bottle_violet": ["#35265e", "#6b4fb0", "#9f85e0", "#d2c2fa", "#f8f4ff"],
    "bottle_clear": ["#4a6a78", "#86aeb8", "#bcdcdc", "#e2f6f0", "#ffffff"],
}
_add(FLATS)
DRIFTLIGHT: dict[str, list[str]] = {
    "eye_blue": ["#0f2a54", "#143b6b", "#1b4a7c", "#2f70a0", "#a9dbe0"],  # the Eye, and the deep water at the end of the dock
    "raft_pale": ["#4d3c3c", "#8a715e", "#bfa88a", "#d6c3a3", "#ece1c8"],  # the swept rafts of the ring
    "raft_brown": ["#43332f", "#6f5747", "#987c61", "#b89c7e", "#dcc6a4"],  # rafts of plain boards
    "raft_silver": ["#3e393c", "#6d675f", "#968f80", "#b6af9e", "#dad4c2"],  # the oldest rafts, of round logs
    "paper_gold": ["#8a5a3c", "#d9a860", "#f3d596", "#fbebc4", "#fffaea"],  # lanterns by day, and in the dark before they are lit
    "paper_pink": ["#84506a", "#cf8d98", "#efbdb8", "#fbdcd2", "#fff4ee"],
    "paper_blue": ["#3f5a86", "#7ea6c8", "#b0d3e4", "#d8edf2", "#f6fdff"],
    "paper_violet": ["#4f4684", "#9189c8", "#bdb5ea", "#dcd8f8", "#f8f6ff"],
    "paper_green": ["#3c6a5c", "#7db49a", "#aedbbc", "#d6f0d8", "#f6fff4"],
    "lit_pink": ["#8a3a62", "#d86c92", "#ff9fb4", "#ffd0d0", "#fff4ee"],
    "lit_blue": ["#2f5a9a", "#4f94d8", "#86c8f6", "#c0eaff", "#f6fdff"],
    "lit_violet": ["#4a3f9a", "#8274dc", "#b4a6ff", "#dcd4ff", "#faf8ff"],
    "lit_green": ["#2a7a62", "#4cb88a", "#8ae8b0", "#c6fad2", "#f8fff4"],
}
_add(DRIFTLIGHT)
SKEIN: dict[str, list[str]] = {}
_add(SKEIN)
PRISM: dict[str, list[str]] = {
    "prism_sand": ["#2a4a7c", "#5380a8", "#84b2c8", "#b2d8d8", "#e6f8ea"],  # pale sand under a lot of blue
    "prism_reef": ["#1f2a60", "#364a8a", "#5673ae", "#7f9fca", "#b8d4e6"],  # the floor of the coral terraces
    "prism_rock": ["#0c1842", "#182f62", "#274a82", "#3f6f9e", "#74a8c2"],  # the wall of the shaft
    "prism_top": ["#060f2a", "#0a1a3d", "#12264f", "#1d3a6a", "#37629a"],  # rock from above, like the dark around a map
    "prism_abyss": ["#071230", "#0b1c48", "#10285a", "#19407a", "#3f7cb0"],  # the open shaft
    "prism_sea": ["#0f2a5c", "#153a72", "#1c4c8a", "#2c6ca6", "#6cb0cc"],  # nearer the light, and behind glass
    "prism_stone": ["#20305c", "#40587e", "#6a86a2", "#98b4c0", "#d8ece4"],  # what the Tidewrights built
    "prism_brass": ["#2e2844", "#705844", "#b28e4c", "#e4c46e", "#fff4ba"],
    "deep_rose": ["#3e2052", "#90407e", "#da6a9e", "#ffa6b8", "#ffe8de"],
    "deep_violet": ["#2c2a66", "#5a50b0", "#9282e2", "#c6b6fa", "#f4ecff"],
    "deep_teal": ["#0e3f5a", "#17798c", "#33bab0", "#88eccc", "#e4fff2"],
    "deep_gold": ["#4c3248", "#aa7240", "#ecb250", "#ffde88", "#fffcd6"],
    "deep_orange": ["#502648", "#b85842", "#f28c5c", "#ffc090", "#fff0d6"],
    "deep_cream": ["#4a4c74", "#9c9aae", "#dcd2ca", "#f8eeda", "#ffffff"],
    "kelp": ["#0c3048", "#1c5c56", "#36895e", "#76b866", "#caea8e"],
    "bubble": ["#4a86b4", "#8cc4dc", "#c8eef0", "#f0ffff", "#ffffff"],
    "beam_amber": ["#7c3a30", "#d8662e", "#ff9c4c", "#ffd29a", "#fff6e4"],  # red-orange, far from Varek's crimson
    "beam_green": ["#1c5c50", "#2fae72", "#6cf0a0", "#bcffd4", "#f4fff8"],
    "beam_blue": ["#1e429c", "#3c7eea", "#7cb8ff", "#c4e4ff", "#f6fcff"],
    "prism_well": ["#372f78", "#5546a6", "#7a6ad0", "#a997f0", "#e4d6ff"],  # the water of the Tide-Well
    "pearl_light": ["#4a4290", "#7e6cd0", "#b8a4f8", "#e4d6ff", "#fffaff"],  # the Tide-Well and its core
}
_add(PRISM)
SHOALS_ROOMS: dict[str, list[str]] = {
    "raft_dark": ["#1d162a", "#2b2238", "#45344f", "#63506a"],  # the tops of the walls; shade is the map builder's color
    "raft_board": ["#553f3c", "#8b7060", "#b4987b", "#c8ae8e", "#e2cda9"],  # floors, by lamplight
    "raft_deck": ["#46322f", "#7a5d49", "#9c7b5f", "#b69775", "#d4b893"],
    "raft_paint": ["#35606a", "#74aaa8", "#a3d0c4", "#c8e7d8", "#effaf0"],  # boat paint that the sun has had for sixty years
    "raft_paper": ["#7b6158", "#cbb08d", "#ecdbb6", "#faf1d8", "#ffffff"],
    "kite_blue": ["#34507a", "#7ea6cc", "#b2d1ea", "#dbecf8", "#ffffff"],  # lantern paper; pink and yellow are sailcloth
    "paper_mint": ["#2f685f", "#7cbca2", "#b2e0c6", "#dcf5e5", "#ffffff"],
    "loft_tar": ["#1f1922", "#392d30", "#544240", "#725c50", "#98806b"],
    "shell_rose": ["#8b5f6b", "#cd9c9e", "#ecc9c1", "#f9e6de", "#ffffff"],
    "hemp": ["#5a4532", "#957850", "#c4a673", "#e1ca98", "#f6e9c6"],  # new rope, beside the tarred
    "mango": ["#7c3a1c", "#d87a2a", "#f6a93b", "#ffd368", "#fff2b4"],
    "cay_rock": ["#3b3647", "#756c79", "#a2979a", "#c9bfb6", "#eee6d6"],  # the treasure cays
    "cay_sea": ["#0f2a54", "#17597c", "#1f7799", "#38a0b9", "#74d3d3"],
    "cay_wet_sand": ["#a88f8a", "#cdb59d", "#e6d4b4", "#f3e6cb"],
    "cay_grass": ["#33564a", "#5f9160", "#8dbb6c", "#bcdc8b", "#e6f4b6"],
    "cay_palm": ["#17393d", "#2b6b4c", "#4f9c54", "#8ec860", "#d6eb8e"],
}
_add(SHOALS_ROOMS)
SHOALS_SCENERY: dict[str, list[str]] = {
    "shoals_night": ["#0a0e2a", "#101742", "#18225a", "#233173", "#34438c", "#4b57a3"],  # the sky, from above down
    "shoals_haze": ["#4a4a98", "#6a62b8", "#8d7cc6", "#b79bd0", "#e6c3cd", "#fbe0c4"],  # and at the horizon
    "shoals_star": ["#4f59a4", "#8088d2", "#cfcafb", "#f7f5ff", "#ffeab4"],
    "shoals_mirror": ["#0c1a42", "#13295a", "#1c3d73", "#2c5c8f", "#4f8fb4", "#9ad4dc"],  # still water at night
    "shoals_bar": ["#2f3f72", "#48608f", "#6684a8", "#8dabbf", "#bcd3d4", "#e6f1e6"],  # sand under a hand of water
    "night_timber": ["#17152e", "#2f2a48", "#4b4260", "#6d5f76", "#96868f", "#c4b3ab"],
    "night_mast": ["#0b1026", "#1a2342", "#2e3d60", "#4a5d80", "#7389a5", "#b3c5d2"],
    "night_cloth_pink": ["#33244f", "#5f436f", "#8d6488", "#b98a9f", "#e3b8b9"],
    "night_cloth_gold": ["#332c4c", "#625463", "#93806f", "#c2ab83", "#ecd7a4"],
    "night_paper_gold": ["#8a4a24", "#d98c3c", "#ffd37a", "#ffeab4", "#fffbe8"],
    "night_paper_pink": ["#7c3560", "#cf6f98", "#ffb0c6", "#ffd8de", "#fff5f0"],
    "night_paper_blue": ["#2b4f94", "#5a97da", "#a2d3ff", "#d2edff", "#f8fdff"],
    "night_paper_violet": ["#4f3f9c", "#9180de", "#c9baff", "#e6dcff", "#fbf8ff"],
    "night_paper_green": ["#27706a", "#58ba9d", "#aeeec6", "#dafbe0", "#f8fff6"],
    "night_paper_red": ["#4a0c1c", "#8f1b2b", "#d42a3c", "#ff6a5e", "#ffc9a8"],
    "shoals_dusk": ["#2c2a63", "#4a3d83", "#75559f", "#ab74ac", "#dd97a4", "#f7bd92", "#ffe0a0"],
    "pier_dawn": ["#29334a", "#3c4960", "#56657b", "#77879a", "#9fa9af", "#c9c6b8", "#efe0bd"],
    "red_dark": ["#0c0818", "#170d22", "#26142e", "#3b1c38", "#5a2742", "#8a3a48"],  # the same night under red lamps
    "deep_blue": ["#07152f", "#0b2144", "#10315c", "#174777", "#246895", "#4597b6", "#8fd0d4"],  # Prism Deep, down to up
    "deep_stone": ["#101f3c", "#1f3a5e", "#345a7e", "#527f9c", "#82adb9", "#bfdbd6"],
    "deep_sand": ["#28507a", "#417394", "#6397ac", "#8fbcc0", "#c0dccf", "#e9f3dc"],
}
_add(SHOALS_SCENERY)
