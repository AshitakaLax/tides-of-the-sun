"""The music of Crownhaven Atoll, milestone 4, as note data. Every tune here was written for this game.

Two cities share one melody. Kingsreach plays it on brass, a little flat and not quite together, and
Glasswater on singing glass and clockwork. The two versions have the same key, the same speed and the
same bars, so they can be played on top of each other. On the Causeway between them they take turns,
argue, and find each other.
"""

from __future__ import annotations

from motifs import (CALL_CHORDS, CROWNHAVEN_BASS, CROWNHAVEN_BASS_B, CROWNHAVEN_BASS_C, CROWNHAVEN_BOW,
                    CROWNHAVEN_CHORDS_B, CROWNHAVEN_CHORDS_C, CROWNHAVEN_COUNTER, CROWNHAVEN_COUNTER_B, CROWNHAVEN_COUNTER_C,
                    CROWNHAVEN_TUNE, CROWNHAVEN_TUNE_B, CROWNHAVEN_TUNE_C, JEN_ANSWER, JEN_CHORDS, JEN_TUNE, KINGS_CHORDS,
                    KINGS_CHORDS_VERSE, KINGS_REFRAIN, KINGS_VERSE, LEVI_CALL, LEVI_CHORDS, LEVI_PLAIN, LEVI_PLAIN_CHORDS,
                    LEVI_TUNE, VAREK_BASS, VAREK_BASS_2, VAREK_CHORDS, VAREK_CHORDS_2, VERBENA_CHORDS)
from score import Channel, Part, Song, bass, chords, drums, hold, pick, rest, tune

FIELD = {"S": ("snare", 0.85), "s": ("snare", 0.4), "r": ("snare", 0.22)}
BIG = {"B": ("boom", 1.0), "b": ("boom", 0.6), "C": ("crash", 0.8)}
GEARS = {"g": ("gear", 0.5), "G": ("gear", 0.9), "t": ("gear_low", 0.6), "T": ("gear_low", 1.0)}
WHEELS = {"K": ("cog_small", 0.9), "k": ("cog_small", 0.55), "r": ("ratchet", 0.7), "!": ("spring", 0.7), "o": ("ping", 0.7)}

# The one speed and the one key of both cities
SPEED, KEY, KEY_NAME = 92, -9, "E flat major"
A, B, C = VERBENA_CHORDS, CROWNHAVEN_CHORDS_B, CROWNHAVEN_CHORDS_C

# A third voice under the tune. It makes the same bow, a third or a sixth lower.
HARMONY = """E5:1 G4:1.5 C5:.5 G4:1 | C5:1 F5:2 C5:1 | E5:1 C5:1.5 E5:.5 E5:1 | G5:1 D5:2 -:1 |
    C6:1 E5:1.5 A5:.5 E5:1 | A5:1 C5:1.5 F5:.5 C5:1 | C5:1 E5:.5 C5:.5 B4:1.5 G4:.5 | G4:3 -:1"""

# What the glass city puts into the gaps of the tune, because it cannot sit still
CHATTER = """-:1.5 G5:.25 E5:.25 C5:.5 E5:.5 G5:1 | -:.5 C5:.25 F5:.25 A5:.5 C6:.5 A5:.5 F5:.5 C5:1 |
    -:1.5 E5:.25 G5:.25 C6:.5 G5:.5 E5:1 | D5:.5 G5:.5 B5:.5 D6:.5 -:.5 B5:.25 D6:.25 G5:1 |
    -:1.5 C6:.25 B5:.25 A5:.5 C6:.5 E6:1 | -:.5 F5:.25 A5:.25 C6:.5 D6:.5 C6:.5 A5:.5 F5:1 |
    G5:.5 C6:.5 E6:.5 C6:.5 D6:.5 B5:.5 G5:.5 F5:.5 | E5:.5 G5:.5 C6:.5 E6:.5 G6:.5! E6:.25 G6:.25 E6:.5 C6:.5"""


def bars(text: str, first: int, last: int) -> str:
    """The bars from `first` to `last` of a tune, counted from 1."""
    return " | ".join(text.split("|")[first - 1:last])


def mus_crownhaven_stone() -> Song:
    """A real brass band in the palace garden. They are proud, they are a little flat, and one of them is late."""
    s = Song("mus_crownhaven_stone", SPEED, KEY, KEY_NAME, "intro 2, A 8 (one cornet), A' 8 (everybody), B 8 (the euphonium "
             "sings), C 8 (soft, no drums), A'' 8", {
                 "cornet": Channel("cornet", 0, 0.12, 0.3, True, -5, 3, 0.012),
                 "cornet_2": Channel("cornet", -6, -0.35, 0.3, True, -13, 5, 0.03),
                 "euphonium": Channel("euphonium", -3, 0.38, 0.28, True, -9, 4, 0.022),
                 "horn": Channel("horn", -9, -0.5, 0.3, False, -11, 4, 0.025),
                 "trombone": Channel("trombone", -10, 0.55, 0.25, False, -4, 5, 0.03),
                 "tuba": Channel("tuba", -5, 0.0, 0.1, False, -7, 3, 0.028),
                 "field_drum": Channel("drums", -10, -0.15, 0.3, loose=0.008),
                 "big_drum": Channel("drums", -9, 0.2, 0.2, loose=0.012),
             }, echo_time=0.17, room=0.9)

    walk, march = "S...s.ssS...s.s.", "S..ss.s.S.s.s.ss"

    def band(text: str, low: str, field: str, big: str = "B.......b.......", fill: str = "") -> dict[str, Part]:
        h = chords(text)
        return {"tuba": tune(low).short("7/4"), "horn": pick(h, "x . 1 x x . 2 x", "E4").short("3/4"),
                "field_drum": drums(field, FIELD, 8, fill=fill), "big_drum": drums(big, BIG, 8)}

    s.add("C | G7", intro=True, field_drum=drums("S..ss.s.rrrrssSS", FIELD, 2), big_drum=drums("B.......B...B...", BIG, 2),
          tuba=tune("C3:2 G2:1 C3:1 | G2:2 G2:1 B2:1").short("3/2"), horn=pick(chords("C | G7"), "x . 1 x x . 2 x", "E4").short("3/4"),
          cornet=tune("G4:.5! G4:.25 G4:.25 C5:1! E5:1 G5:1 | F5:1.5! E5:.5 D5:1 -:1"),
          cornet_2=tune("E4:.5! E4:.25 E4:.25 G4:1! C5:1 E5:1 | D5:1.5! C5:.5 B4:1 -:1"),
          euphonium=tune("G3:1 C4:1 G4:2 | B4:1.5 G4:.5 G4:1 -:1"))

    s.add(A, **band(A, CROWNHAVEN_BASS, walk), cornet=tune(CROWNHAVEN_TUNE).vel(0.9),
          euphonium=rest(3) + tune(bars(CROWNHAVEN_COUNTER, 4, 4)) + rest(3) + tune(bars(CROWNHAVEN_COUNTER, 8, 8)))

    s.add(A, **band(A, CROWNHAVEN_BASS, march, "C.......B.......B.......b.......", "S..ss.s.S.s.SsSs"),
          cornet=tune(CROWNHAVEN_TUNE), cornet_2=tune(HARMONY), euphonium=tune(CROWNHAVEN_COUNTER),
          trombone=hold(chords(A), 0, "G3").vel(0.8))

    # The Causeway, arch after arch. The tenor of the band has waited all day for this
    s.add(B, **band(B, CROWNHAVEN_BASS_B, "s...s...s...s.s.", "b...............", "s.s.s.ssrrrrrrrr"),
          euphonium=tune(CROWNHAVEN_TUNE_B).up(-12).vel(1.15), cornet_2=tune(CROWNHAVEN_COUNTER_B).vel(0.75),
          trombone=hold(chords(B), 0, "E3").vel(0.7))

    soft = chords(C)
    s.add(C, cornet=tune(CROWNHAVEN_TUNE_C).vel(0.6), euphonium=tune(CROWNHAVEN_COUNTER_C).vel(0.6),
          horn=hold(soft, 1, "G3").vel(1.1), trombone=hold(soft, 0, "E3").vel(0.55), tuba=tune(CROWNHAVEN_BASS_C).vel(0.6),
          field_drum=rest(7) + drums("........rrrrssSS", FIELD, 1), big_drum=rest(7) + drums("........b...B...", BIG, 1))

    s.add(A, **{**band(A, CROWNHAVEN_BASS, march, "C.......B...b...B.......B...b...", "S.s.S.s.S.ssSSSS"),
                "horn": pick(chords(A), "x 1 x 1 x 2 x 2", "E4").short("1/2")},
          cornet=tune(CROWNHAVEN_TUNE).vel(1.12), cornet_2=tune(HARMONY).vel(1.1), euphonium=tune(CROWNHAVEN_COUNTER).vel(1.1),
          trombone=pick(chords(A), "0 . 2 . 1 . 2 1", "G3").short("3/4"))
    return s


def mus_crownhaven_glass() -> Song:
    """The same melody at four in the morning, after the fifth cup of coffee: singing glass and very small gears."""
    s = Song("mus_crownhaven_glass", SPEED, KEY, KEY_NAME, "intro 2, A 8 (one glass), A' 8 (everybody talks), B 8 (struck glass), "
             "C 8 (the gears almost stop), A'' 8", {
                 "glass": Channel("glass_harmonica", 0, -0.1, 0.45, True),
                 "glass_2": Channel("glass_harmonica", -5.5, 0.45, 0.5, True),
                 "bells": Channel("glass_bell", -5, 0.3, 0.45, True),
                 "box": Channel("music_box", -11, -0.55, 0.3),
                 "harp": Channel("harp", -7, -0.3, 0.25),
                 "bass": Channel("plucked_bass", -6, 0.0, 0.1),
                 "gears": Channel("drums", -12, 0.6, 0.25),
                 "wheels": Channel("drums", -11, -0.2, 0.3),
             }, echo_time=0.256)

    # A wheel with seven teeth in a bar of sixteen: it only stands as it stood after seven bars
    seven = "GgtgTgg" * 16

    def clockwork(text: str, low: str, wheels: str, busy: bool = True, fill: str = "") -> dict[str, Part]:
        h = chords(text)
        spin = pick(h, "0 2 1 3 2 1 3 2 0 2 1 3 2 4 3 1" if busy else "0 x 2 x 1 x 2 x 0 x 2 x 1 x 3 x", "C5", "1/4")
        return {"box": spin.short("1/2").accents("x..x..x...x.x...", "1/4", 1.2, 0.8),
                "harp": pick(h, "0 2 3 2 1 2 3 2", "C4").short("3/2"), "bass": tune(low),
                "gears": drums(seven, GEARS, 8), "wheels": drums(wheels, WHEELS, 8, fill=fill)}

    s.add("C | G7", intro=True, gears=drums("T...t...G.t.T.g.", GEARS, 1) + drums(seven[:16], GEARS, 1),
          wheels=drums("K.....k.....k...", WHEELS, 1) + drums("K.....k...r...o.", WHEELS, 1),
          box=rest(1) + pick(chords("G7"), "0 2 1 3 2 1 3 2 0 2 1 3 2 4 3 1", "C5", "1/4").short("1/2"),
          harp=rest(1) + pick(chords("G7"), "0 2 3 2 1 2 3 2", "C4").short("3/2"),
          glass_2=tune("G4:4 | B4:3 -:1").up(12).grow(0.6, 1.0))

    s.add(A, **clockwork(A, CROWNHAVEN_BASS, "K.....k.....k...", False, "K.....k...r...o."), glass=tune(CROWNHAVEN_TUNE).up(12),
          bells=(rest(3) + tune(bars(CHATTER, 4, 4)) + rest(3) + tune(bars(CHATTER, 8, 8))).up(12))

    s.add(A, **clockwork(A, CROWNHAVEN_BASS, "K.....k.....k... K.....k...k.r...", True, "K.k.k.k.r...!..."),
          glass=tune(CROWNHAVEN_TUNE).up(12), glass_2=tune(CROWNHAVEN_COUNTER).up(12), bells=tune(CHATTER).up(12).vel(0.8))

    # Somebody stops stroking the glasses and plays them with two pencils
    b = clockwork(B, CROWNHAVEN_BASS_B, "K...k...K...k... K...k...K...k.o.", True, "K...k...r.r.!...")
    b["harp"] = pick(chords(B), "0 1 2 3 4 3 2 1", "C4").short("3/2")
    s.add(B, **b, bells=tune(CROWNHAVEN_TUNE_B).up(12).vel(1.7), glass_2=tune(CROWNHAVEN_COUNTER_B).up(12))

    # Late. One wheel still turns, one tooth to the beat
    s.add(C, glass=tune(CROWNHAVEN_TUNE_C).up(12).vel(0.75), glass_2=tune(CROWNHAVEN_COUNTER_C).up(12).vel(0.7),
          harp=pick(chords(C), "0 . 2 . 3 . 2 .", "C4").vel(0.75), bass=tune(CROWNHAVEN_BASS_C).vel(0.7),
          gears=drums("T...t...T...t...", GEARS, 7).vel(0.8) + drums("T.t.T.t.GgtgTggg", GEARS, 1),
          bells=tune("-:4 | -:3 G5:1 | -:4 | -:3 E5:1 | -:4 | -:3 Ab5:1 | -:4 | -:2 C6:.5 E6:.5 G6:1").up(12).vel(0.5),
          wheels=rest(7) + drums("........k..r..o.", WHEELS, 1))

    s.add(A, **clockwork(A, CROWNHAVEN_BASS, "K..k..k.K..k..k. K..k..k.K..k.r..", True, "K.k.k.k.r..r..!."),
          glass=tune(CROWNHAVEN_TUNE).up(12).vel(1.1), glass_2=tune(HARMONY).up(12), bells=tune(CHATTER).up(12))
    return s


def mus_crownhaven() -> Song:
    """Both cities at once, on the bridge between them. They take turns, they argue, and they find each other."""
    s = Song("mus_crownhaven", SPEED, KEY, KEY_NAME, "intro 4, A 8 (brass asks, glass answers), A' 8 (the other way round), B 8 "
             "(brass sings, glass runs), argument 8, C 12 (quiet), A'' 8 (together)", {
                 "cornet": Channel("cornet", 0, 0.35, 0.3, True, -5, 3, 0.012),
                 "euphonium": Channel("euphonium", -3.5, 0.55, 0.28, True, -8, 4, 0.02),
                 "tuba": Channel("tuba", -6, 0.1, 0.1, False, -6, 3, 0.02),
                 "field_drum": Channel("drums", -12, 0.3, 0.3, loose=0.006),
                 "glass": Channel("glass_harmonica", 0, -0.35, 0.45, True),
                 "bells": Channel("glass_bell", -6, -0.55, 0.45, True),
                 "box": Channel("music_box", -11, -0.65, 0.3),
                 "gears": Channel("drums", -13, -0.45, 0.25),
             }, echo_time=0.256)

    march, wheel = "S...s.ssS...s.s.", "GgtgTggGgtTggtgT"

    def spin(text: str, pattern: str = "0 x 2 1 x 3 x 2 0 x 2 x 1 3 x 2") -> Part:
        return pick(chords(text), pattern, "C5", "1/4").short("1/2").accents("x..x..x...x.x...", "1/4", 1.2, 0.8)

    # From here one sees both: a drum at one end of the bridge, a wheel at the other
    s.add("C | F/C | C | G7", intro=True, gears=drums("T...t...T...t...", GEARS, 2) + drums(wheel, GEARS, 2),
          field_drum=rest(1) + drums("........S...s.ss", FIELD, 1).vel(0.6) + drums(march, FIELD, 2).vel(0.8),
          glass=tune("G4:4 | A4:4 | G4:2 -:2 | -:2 D5:1 B4:1").up(12).vel(0.6),
          cornet=rest(2) + tune(f"{CROWNHAVEN_BOW} | -:4").vel(0.6),
          tuba=rest(2) + tune("C3:3 -:1 | G2:2 G2:1 B2:1").vel(0.8), box=rest(3) + spin("G7"))

    def by_turns(first: Part, second: Part, silent: Part) -> Part:
        return first + silent + second + silent

    # Two bars of brass, two bars of glass. Each brings its own drummer
    s.add(A, cornet=by_turns(tune(bars(CROWNHAVEN_TUNE, 1, 2)), tune(bars(CROWNHAVEN_TUNE, 5, 6)), rest(2)),
          glass=rest(2) + tune(bars(CROWNHAVEN_TUNE, 3, 4)).up(12) + rest(2) + tune(bars(CROWNHAVEN_TUNE, 7, 8)).up(12),
          euphonium=rest(2) + tune(bars(CROWNHAVEN_COUNTER, 3, 4)) + rest(2) + tune(bars(CROWNHAVEN_COUNTER, 7, 8)),
          bells=by_turns(tune(bars(CHATTER, 1, 2)), tune(bars(CHATTER, 5, 6)), rest(2)).up(12).vel(0.6),
          tuba=tune(CROWNHAVEN_BASS).short("7/4"), box=spin(A),
          field_drum=(drums(march, FIELD, 2) + rest(2)) * 2, gears=(drums("T...t...T...t...", GEARS, 2) + drums(wheel, GEARS, 2)) * 2)

    s.add(A, glass=by_turns(tune(bars(CROWNHAVEN_TUNE, 1, 2)), tune(bars(CROWNHAVEN_TUNE, 5, 6)), rest(2)).up(12),
          cornet=rest(2) + tune(bars(CROWNHAVEN_TUNE, 3, 4)) + rest(2) + tune(bars(CROWNHAVEN_TUNE, 7, 8)),
          euphonium=tune(CROWNHAVEN_COUNTER).vel(0.9),
          bells=(rest(3) + tune(bars(CHATTER, 4, 4)) + rest(3) + tune(bars(CHATTER, 8, 8))).up(12),
          tuba=tune(CROWNHAVEN_BASS).short("7/4"), box=spin(A), gears=drums(wheel, GEARS, 8),
          field_drum=rest(2) + drums(march, FIELD, 2) + rest(2) + drums(march, FIELD, 2, fill="S..ss.s.S.s.SsSs"))

    # The bridge itself, arch after arch
    s.add(B, euphonium=tune(CROWNHAVEN_TUNE_B).up(-12).vel(1.6), glass=tune(CROWNHAVEN_COUNTER_B).up(12).vel(0.5),
          cornet=rest(6) + tune("F#4:1 A4:1 F#4:1 C5:1 | D5:2 B4:1 D5:1").vel(0.7),
          bells=tune("-:4 | -:2 G5:.5 B5:.5 E6:1 | -:4 | -:2 E5:.5 G5:.5 C6:1 | -:4 | -:2 G5:.5 C6:.5 E6:1 | -:4 | "
                     "-:2 D6:.5 B5:.5 G5:1").up(12), tuba=tune(CROWNHAVEN_BASS_B).short("7/4"),
          box=spin(B, "0 1 2 3 4 3 2 1 0 1 2 3 4 3 2 1"), gears=drums("T..gt..gT..gt.gg", GEARS, 8),
          field_drum=drums("s...s...s...s.s.", FIELD, 8, fill="S..ss.s.S.ssSSSS"))

    # "It goes like this." "It goes exactly like this." One bar each, then half a bar, then both at once
    d = "C | C | F | F | Dm7 G7 | Em Am | D7 | G7"
    s.add(d, cornet=tune("""G5:1! C5:1.5! E5:.5! D5:1! | -:4 | C6:1! F5:1.5! A5:.5! G5:1! | -:4 | D5:.5! F5:.5! A5:1! -:2 |
          G5:.5! E5:.5! B4:1! -:2 | A5:1! D5:1! F#5:1! A5:1! | B5:1! -:3"""),
          glass=tune("""-:4 | G5:.5! E5:.5 C5:.5 D5:.5 E5:.5 D5:.5 G5:1 | -:4 | C6:.5! A5:.5 F5:.5 G5:.5 A5:.5 G5:.5 C6:1 |
          -:2 B4:.5! D5:.5! F5:1! | -:2 E5:.5! C5:.5! A4:1! | F#5:1! C5:1! A4:1! D5:1! | F5:1! -:3""").up(12),
          bells=tune("""-:4 | G5:.5! E5:.5 C5:.5 D5:.5 E5:.5 D5:.5 G5:1 | -:4 | C6:.5! A5:.5 F5:.5 G5:.5 A5:.5 G5:.5 C6:1 |
          -:2 B5:.5! D6:.5! F6:1! | -:2 E6:.5! C6:.5! A5:1! | D6:.5 C6:.5 A5:.5 F#5:.5 C6:.5 A5:.5 F#5:.5 D5:.5 | G5:1! -:3""").up(12),
          euphonium=tune("""E4:2! G4:2 | -:4 | A4:2! C5:2 | -:4 | F4:2! -:2 | G4:2! -:2 | A4:1! A4:1! D5:1! C5:1! | D5:1! -:3"""),
          tuba=tune("""C3:2 G2:2 | C3:1 -:3 | F3:2 C3:2 | F3:1 -:3 | D3:2 G2:2 | E3:2 A2:2 | D3:1 F#3:1 A2:1 D3:1 | G2:1 -:3"""),
          field_drum=(drums("S..ss.s.S..ss.ss", FIELD, 1) + rest(1)) * 2
          + drums("S.ssS...........S.ssS...........S...S...S...S.ssS...............", FIELD, 4),
          gears=(rest(1) + drums("GgtgTggGgtTggtgT", GEARS, 1)) * 2 + drums("........GgtgTggG", GEARS, 2)
          + drums("G.g.G.g.G.g.GgGg", GEARS, 1) + drums("T.......t.......", GEARS, 1),
          box=rest(1) + spin("C", "0 2 1 3 2 1 3 2 0 2 1 3 2 4 3 1") + rest(1) + spin("F", "0 2 1 3 2 1 3 2 0 2 1 3 2 4 3 1") + rest(4))

    # Nobody won. The lagoon is quite still, and one of them begins to hum
    e = C + " | F | C/E | Dm7 | G7"
    s.add(e, glass=tune(CROWNHAVEN_TUNE_C).up(12).vel(0.6) + rest(3) + tune("-:2 G4:.5 B4:.5 D5:1").up(12).vel(0.7),
          euphonium=tune(CROWNHAVEN_COUNTER_C).vel(0.65) + tune("A4:3 -:1 | G4:3 -:1 | F4:3 -:1 | B3:2 D4:1 G4:1").vel(0.6),
          tuba=tune(CROWNHAVEN_BASS_C).vel(0.55) + tune("F3:4 | E3:4 | D3:4 | G2:3 B2:1").vel(0.65),
          cornet=rest(8) + tune("C6:1 F5:1.5 A5:.5 G5:1 | G5:1 C5:1.5 E5:.5 D5:1 | A5:1 D5:1.5 F5:.5 E5:1 | D5:3 -:1").vel(0.55),
          bells=tune("-:4 | -:3 G5:1 | -:4 | -:3 E5:1 | -:4 | -:3 Ab5:1 | -:4 | -:3 C6:1 | -:3 F5:1 | -:3 G5:1 | -:3 A5:1 | -:4")
          .up(12).vel(0.5), gears=drums("T.......t.......", GEARS, 10).vel(0.7) + drums("T...t...T...t...", GEARS, 1).vel(0.8)
          + drums("T.t.T.t.GgtgTggg", GEARS, 1), box=rest(8) + spin("F | C/E | Dm7 | G7", "0 x x x 2 x x x 1 x x x 3 x x x").vel(0.8),
          field_drum=rest(11) + drums("........rrrrssSS", FIELD, 1))

    # At first glass only answers. In the second half it comes over to the tune, an octave higher
    s.add(A, cornet=tune(CROWNHAVEN_TUNE).vel(1.1), euphonium=tune(CROWNHAVEN_COUNTER).vel(1.1),
          glass=tune(bars(HARMONY, 1, 4)).up(12).vel(0.9) + tune(bars(CROWNHAVEN_TUNE, 5, 8)).up(12).vel(1.1),
          bells=tune(CHATTER).up(12), tuba=tune(CROWNHAVEN_BASS).short("7/4"),
          box=spin(A, "0 2 1 3 2 1 3 2 0 2 1 3 2 4 3 1"), gears=drums(wheel, GEARS, 8),
          field_drum=drums("S..ss.s.S.s.s.ss", FIELD, 8, fill="S.s.S.s.S.ssSSSS"))
    return s


def mus_theme_levi() -> Song:
    """A shanty for one fiddle and a crew of low brass. He calls and they answer. Once he forgets to show off."""
    s = Song("mus_theme_levi", 120, 2, "D major", "intro 2 (boots), A 8 (call and answer), A' 8 (the crew has the tune), B 8 "
             "(showing off), C 8 (plain), A'' 8", {
                 "fiddle": Channel("solo_fiddle", 0, 0.1, 0.25, True),
                 "trombone": Channel("trombone", -3, -0.4, 0.2, True, loose=0.012),
                 "euphonium": Channel("euphonium", -5, 0.4, 0.25, True, loose=0.015),
                 "horn": Channel("horn", -11, -0.2, 0.25, loose=0.01),
                 "tuba": Channel("tuba", -5, 0.0, 0.08, loose=0.01),
                 "boots": Channel("drums", -8, -0.1, 0.2),
                 "barrel": Channel("drums", -11, 0.25, 0.15),
             }, swing=0.14, echo_time=0.188)

    boots = {"F": ("foot", 1.0), "f": ("foot", 0.6), "P": ("claps", 0.9), "p": ("claps", 0.5)}
    barrel = {"L": ("low", 0.9), "l": ("low", 0.5), "H": ("open", 0.8), "h": ("tap", 0.5)}

    def deck(text: str, step: str = "F...P...F.f.P...", fill: str = "F...P.P.F.P.P...") -> dict[str, Part]:
        h, size = chords(text), len(text.split("|"))
        return {"tuba": bass(h, "R . x 5 R . 5 .", "G2").short("1"), "horn": pick(h, "x 1 x 2 x 1 x 2", "E3").short("1/2"),
                "boots": drums(step, boots, size, fill=fill), "barrel": drums("L..hh.H.L.hhH.h.", barrel, size)}

    # Boots on a deck, and somebody clears a very large throat
    s.add("C | G7", intro=True, boots=drums("F...F...F.F.F... F...P...F.P.P...", boots, 2),
          tuba=rest(1) + bass(chords("G7"), "R . x 5 R . 5 .", "G2").short("1"), barrel=rest(1) + drums("L..hh.H.L.hhH.h.", barrel, 1),
          trombone=tune("-:4 | B3:1! D4:1! -:2"), euphonium=tune("-:4 | G3:1! B3:1! -:2"),
          fiddle=rest(1) + tune("-:2 D5:.25 E5:.25 F5:.25 G5:.25 A5:.5 B5:.5"))

    a = LEVI_CHORDS
    heave = tune("""-:4 | -:2 C4:1! F4:1! | -:4 | -:2 B3:1! D4:1! | -:4 |
        -:2 C4:1! A3:1! | -:2 F4:1 D4:1 | E4:1! G3:.5! G3:.5! E4:1! -:1""")
    haul = tune("""-:4 | -:2 A3:1! C4:1! | -:4 | -:2 G3:1! B3:1! | -:4 |
        -:2 A3:1! F3:1! | -:2 D4:1 F3:1 | G3:1! E3:.5! E3:.5! G3:1! -:1""")
    s.add(a, **deck(a), fiddle=tune(LEVI_TUNE), trombone=heave, euphonium=haul)

    # Now all of them have the tune, and he has to find something better
    s.add(a, **deck(a, "F...P...F.f.P.p."), trombone=tune(LEVI_TUNE).up(-12).vel(1.15), euphonium=tune(
        """E3:.5 G3:1 A3:.5 C4:1 E4:1 | F4:2 -:2 | E4:.5 C4:1 A3:.5 G3:1 C4:1 | B3:2 -:2 | E3:.5 G3:1 A3:.5 C4:1 E4:1 |
        F4:.5 A4:1 F4:.5 F4:.5 E4:.5 C4:1 | C4:.5 E4:1 C4:.5 B3:1 G3:1 | E3:1! G3:.5! G3:.5! E3:1! -:1"""),
        fiddle=tune("""C6:.5! G5:.5 E5:.5 G5:.5 C6:.5 D6:.5 E6:1! | F6:1! C6:.5 A5:.5 F5:.5 A5:.5 C6:1 |
        E6:.5! C6:.5 G5:.5 E5:.5 G5:.5 C6:.5 G5:1 | B5:.5 D6:.5 G5:.5 B5:.5 D6:1! -:1 |
        C6:.5! G5:.5 E5:.5 G5:.5 C6:.5 D6:.5 E6:1! | F6:1! E6:.5 D6:.5 C6:.5 A5:.5 F5:1 |
        G5:.5 C6:.5 E6:.5 C6:.5 B5:.5 D6:.5 F6:1! | E6:1! C6:.5! C6:.5! C6:1! -:1""").vel(0.9))

    # Watch this. No, watch this. He holds the last note until he is the only one who still plays
    b = "F | C | G | C | F | C | D7 | G7"
    show = deck(b, "F...P...F...P...", "F...............")
    show["tuba"] = bass(chords(bars(b, 1, 7)), "R . . . 5 . . .", "G2").short("1") + tune("G2:1 -:3")
    show["horn"] = pick(chords(bars(b, 1, 7)), "x 1 x 2 x 1 x 2", "E3").short("1/2") + rest(1)
    show["barrel"] = drums("l..hh.h.l.hhh.h.", barrel, 7) + drums("L...............", barrel, 1)
    s.add(b, **show, fiddle=tune(
        """F5:.5 G5:.5 A5:.5 B5:.5 C6:1! A5:1 | G5:.5 A5:.5 G5:.5 E5:.5 C5:1 E5:1 | D5:.5 E5:.5 F5:.5 A5:.5 G5:1! B5:1 |
        C6:1! G5:.5 E5:.5 C5:1 -:1 | C6:.5 A5:.5 F5:.5 A5:.5 C6:.5 D6:.5 C6:.5 A5:.5 | E6:1.5! D6:.5 C6:1 G5:1 |
        F#5:.5 A5:.5 C6:.5 A5:.5 D6:.5 C6:.5 A5:.5 F#5:.5 | B5:.5 D6:.5 F6:3!"""),
        trombone=tune("""-:4 | -:2 G3:.5! C4:.5! E4:1! | -:4 | -:2 G3:.5! C4:.5! E4:1! | -:4 | -:2 C4:.5! E4:.5! G4:1! | -:4 |
        B3:1! -:3"""),
        euphonium=tune("""-:4 | -:2 E3:.5! G3:.5! C4:1! | -:4 | -:2 E3:.5! G3:.5! C4:1! | -:4 | -:2 G3:.5! C4:.5! E4:1! | -:4 |
        F3:1! -:3"""))

    # Nobody is watching. The same call, half as fast, and it does not want anything
    c = LEVI_PLAIN_CHORDS
    s.add(c, fiddle=tune(LEVI_PLAIN).vel(0.75), euphonium=tune(
        """C4:2 E4:2 | G4:2 E4:2 | F4:2 C4:2 | C4:4 | G4:2 E4:1 G4:1 | E4:2 G4:2 | A4:2 F4:2 | G4:2 D4:1 -:1""").vel(0.55),
        trombone=hold(chords(c), 0, "G3").vel(0.4), horn=hold(chords(c), 1, "G3").vel(1.1),
        tuba=bass(chords(c), "R . . . . . . x", "E2").vel(0.5),
        boots=rest(7) + drums("............F.F.", boots, 1))

    s.add(a, **deck(a, "F.p.P...F.f.P.p."), fiddle=tune(LEVI_TUNE).vel(1.1), trombone=heave.vel(1.1), euphonium=haul.vel(1.1))
    return s


def mus_theme_jen() -> Song:
    """Harp and glass bells in steady time. Everything is where it should be, except one chord and one tune."""
    s = Song("mus_theme_jen", 108, -5, "G major", "intro 4, A 8, B 8 (the hands mirror each other), C 8 (she hums somebody's "
             "shanty), A' 8", {
                 "bells": Channel("glass_bell", 0, 0.15, 0.4, True),
                 "harp": Channel("harp", -5, -0.3, 0.25),
                 "harp_left": Channel("harp", -3, -0.1, 0.3, True),
                 "harp_low": Channel("harp", -6, 0.05, 0.15),
                 "glass": Channel("glass_harmonica", -11, 0.5, 0.5, True),
                 "orrery": Channel("drums", -16, 0.45, 0.25),
             }, echo_time=0.278)

    rings = {"T": ("clock_tick", 0.8), "t": ("clock_tick", 0.4)}

    def room(text: str, steps: str = "0 1 2 3 4 3 2 1") -> dict[str, Part]:
        h, size = chords(text), len(text.split("|"))
        return {"harp": pick(h, steps, "G4").accents("x...x...", "1/2", 1.15, 0.9), "harp_low": bass(h, "R . 5 . 8 . 5 .", "G2"),
                "orrery": drums("T...t...t...t...", rings, size)}

    # The place where somebody else would speak first is left open, and counted
    start = "F | Dm7 G7 | C | C"
    s.add(start, intro=True, **room(start), glass=rest(2) + tune("C5:4 | -:4").up(12).vel(0.6))

    a = JEN_CHORDS
    answer = tune(JEN_TUNE).up(12)
    s.add(a, **room(a), bells=answer, glass=rest(4) + hold(chords(a), 1, "G4").up(12).vel(0.8).after(16), harp_left=rest(4) + tune(
        "A4:2 F4:1 A4:1 | F4:1 A4:1 C5:1 A4:1 | Eb4:1 C5:1 D5:1 F4:1 | E4:1 G4:1 E4:1 -:1"))

    # What the right hand goes down, the left hand goes up
    b = "Am | Em | F | C | Dm7 | Am | D7 | G7"
    s.add(b, **room(b, "0 2 1 3 2 4 3 2"), bells=tune(
        """E6:1 C6:1 A5:1 C6:1 | B5:1 G5:1 E5:1 G5:1 | A5:1 C6:1 F6:1 C6:1 | G5:1 C6:1 E6:1 C6:1 | D6:1 A5:1 F5:1 A5:1 |
        C6:1 A5:1 E5:1 A5:1 | F#5:1 A5:1 D6:1 A5:1 | B5:1 D6:1 F6:2""").up(12), harp_left=tune(
        """A3:1 C4:1 E4:1 C4:1 | E4:1 G4:1 B4:1 G4:1 | F4:1 C4:1 A3:1 C4:1 | E4:1 C4:1 G3:1 C4:1 | D4:1 F4:1 A4:1 F4:1 |
        A3:1 C4:1 E4:1 C4:1 | D4:1 A3:1 F#3:1 A3:1 | D4:1 B3:1 D4:2"""), glass=hold(chords(b), 0, "G4").up(12).vel(0.7))

    # The clock has stopped, or she has stopped listening to it. Her left hand hums, and she knows the answer
    c = CALL_CHORDS + " | C | F | Dm7 G7 | Ab"
    s.add(c, bells=(tune(JEN_ANSWER) + tune(JEN_ANSWER)).up(12).vel(0.8), harp_left=(tune(LEVI_CALL) * 2).vel(0.95),
          harp=pick(chords(c), "0 . 2 . 3 . 2 .", "G4").vel(0.5), harp_low=bass(chords(c), "R . . . 5 . . .", "G2").vel(0.7),
          glass=rest(4) + tune(LEVI_CALL).up(12).vel(0.8))

    s.add(a, **room(a), bells=answer.vel(1.05), harp_left=tune(
        """A4:1 F4:1 -:2 | F4:1 D4:1 G4:1 F4:1 | E4:.5 G4:.5 C5:.5 E5:.5 C5:1 G4:1 | B4:1 G4:1 -:2 | A4:2 F4:1 A4:1 |
        F4:1 A4:1 C5:1 A4:1 | Eb4:1 C5:1 D5:1 F4:1 | E4:.5 G4:.5 C5:.5 E5:.5 C5:1 -:1"""),
        glass=tune("""A5:2 -:2 | -:4 | E5:2 G5:2 | G5:2 -:2 | -:4 | A5:2 F5:2 | Ab5:2 G5:2 | E5:3 -:1""").up(12))
    return s


def mus_theme_varek() -> Song:
    """Only his bass line: low strings, and low brass that joins them. It is slow, it waits, and it is sad."""
    s = Song("mus_theme_varek", 50, 3, "C minor", "the line 8, the line again 8, with brass; it never closes", {
        "cellos": Channel("low_strings", 0, 0.12, 0.25),
        "basses": Channel("low_strings", -4, -0.2, 0.2),
        "tuba": Channel("tuba", -7, 0.3, 0.3),
    }, echo_time=0.4, room=2.2)
    low, low_2 = tune(VAREK_BASS), tune(VAREK_BASS_2)
    s.add(VAREK_CHORDS, cellos=low.vel(0.85), basses=low.up(-12).vel(0.85))
    s.add(VAREK_CHORDS_2, cellos=low_2, basses=low_2.up(-12), tuba=low_2.vel(0.6))
    return s


def mus_kings_shanty() -> Song:
    """An old wax cylinder. A young king hums for one person only, with a concertina on his knee."""
    s = Song("mus_kings_shanty", 80, -3, "A major", "intro 2, refrain 8, verse 8, refrain 8 (the concertina sings above him), "
             "verse 8 (the concertina alone)", {
                 "king": Channel("hum", 0, 0.0, 0.15, True),
                 "concertina": Channel("concertina", -7, 0.0, 0.15, True),
                 "left_hand": Channel("concertina", -10, 0.0, 0.1),
                 "right_hand": Channel("concertina", -11, 0.0, 0.1),
             }, beats=3, echo_time=0.19, cylinder=True)

    def squeeze(text: str) -> dict[str, Part]:
        h = chords(text, 3)
        return {"left_hand": bass(h, "R . x x x x", "C3").short("1"), "right_hand": pick(h, "x x 1 x 1 x", "E4").short("1/2")}

    r, v = KINGS_CHORDS, KINGS_CHORDS_VERSE
    s.add("C | G7", intro=True, **squeeze("C | G7"), concertina=tune("E5:1 G5:1 E5:1 | D5:2 -:1", 3).vel(0.45))
    s.add(r, **squeeze(r), king=tune(KINGS_REFRAIN, 3).up(-12))
    s.add(v, **squeeze(v), king=tune(KINGS_VERSE, 3).up(-12).vel(1.1),
          concertina=tune("-:3 | -:3 | -:3 | C5:1 E5:1 G5:1 | -:3 | -:3 | -:3 | D5:1 F5:1 -:1", 3).vel(0.45))
    s.add(r, **squeeze(r), king=tune(KINGS_REFRAIN, 3).up(-12), concertina=tune(
        """E5:2 G5:1 | A5:1 G5:1 E5:1 | F5:2 A5:1 | G5:1 E5:1 C5:1 | A5:2 F5:1 | G5:2 E5:1 | F5:1 D5:1 F5:1 | E5:2 -:1""", 3).vel(0.45))
    s.add(v, **squeeze(v), concertina=tune(KINGS_VERSE, 3).up(12).vel(0.5),
          king=rest(6, 3) + tune("F3:1 A3:1 D4:1 | B3:2 -:1", 3).vel(0.7))
    return s


def mus_kings_shanty_band() -> Song:
    """The palace band has learned it. They are so happy about it that nobody has the heart to stop them."""
    s = Song("mus_kings_shanty_band", 138, -2, "B flat major", "intro 4, refrain 8, verse 8, refrain 8, refrain 8 (once more!), "
             "verse 8 (the trombone wants it too), refrain 8 (everybody)", {
                 "cornet": Channel("cornet", 0, 0.1, 0.2, True, -5, 3, 0.01),
                 "cornet_2": Channel("cornet", -5, -0.35, 0.2, True, -13, 5, 0.022),
                 "trombone": Channel("trombone", -3, 0.5, 0.2, True, -8, 6, 0.028),
                 "horn": Channel("horn", -9, -0.55, 0.2, False, -11, 4, 0.02),
                 "horn_low": Channel("horn", -10, -0.4, 0.2, False, -6, 4, 0.026),
                 "tuba": Channel("tuba", -4, 0.0, 0.08, False, -7, 3, 0.02),
                 "kit": Channel("drums", -6, 0.15, 0.15, loose=0.008),
                 "bells": Channel("hand_bell", -11, 0.6, 0.3, True),
             }, beats=3, echo_time=0.217)

    kit = {"B": ("boom", 1.0), "S": ("snare", 0.8), "s": ("snare", 0.45), "C": ("crash", 1.0)}
    r, v = KINGS_CHORDS, KINGS_CHORDS_VERSE
    refrain, verse = tune(KINGS_REFRAIN, 3), tune(KINGS_VERSE, 3)

    def band(text: str, beat: str = "B...S...S... B...S...S.s.", fill: str = "B.s.S.s.SsSs") -> dict[str, Part]:
        h, size = chords(text, 3), len(text.split("|"))
        return {"tuba": bass(h, "R . x x x x", "G2").short("1"), "horn": pick(h, "x x 2 x 2 x", "E4").short("1/2").vel(1.1),
                "horn_low": pick(h, "x x 1 x 1 x", "E4").short("1/2").vel(1.1), "kit": drums(beat, kit, size, 12, 3, fill)}

    thirds = tune("""E4:1 G4:1.5 G4:.5 | C5:2 E5:1 | F5:2 C5:1 | E5:2 C5:1 | A4:1 C5:1.5 A4:.5 | C5:2 G4:1 | B4:2 G4:1 | G4:2 -:1""", 3)
    slides = tune("""C4:3! | A3:2 E4:1 | F4:1! C4:1 A3:1 | G3:2 C4:1 | A3:2 C4:1 | G3:1! C4:1! E4:1! | F4:2 D4:1 |
        E4:1! G3:1! C4:1!""", 3)
    s.add("C | C | G7 | G7", intro=True, kit=drums("S...S...S.s. S.s.S.s.SsSs C...S...S... B.s.S.s.SsSs", kit, 4, 12, 3),
          tuba=rest(2, 3) + tune("G2:1 -:2 | G2:1! A2:1! B2:1!", 3), cornet=rest(2, 3) + tune("G4:1! B4:1! D5:1! | F5:2! -:1", 3),
          cornet_2=rest(2, 3) + tune("G4:1! G4:1! B4:1! | D5:2! -:1", 3), trombone=rest(3, 3) + tune("G3:1! A3:1! B3:1!", 3))
    s.add(r, **band(r), cornet=refrain, cornet_2=thirds)
    s.add(v, **band(v), cornet=verse, cornet_2=tune(
        """C4:1 E4:1.5 F4:.5 | E4:2 C4:1 | C4:1 F4:1.5 A4:.5 | E4:2 -:1 | C4:1 E4:1.5 G4:.5 | A4:2 F4:1 | D4:1 F4:1.5 A4:.5 |
        G4:2 -:1""", 3),
        trombone=tune("""-:3 | -:3 | -:3 | G3:1! C4:1! E4:1! | -:3 | -:3 | -:3 | G3:1! B3:1! D4:1!""", 3))
    s.add(r, **band(r, "C...S...S... B...S...S.s."), cornet=refrain.vel(1.05), cornet_2=thirds, trombone=slides, bells=refrain.up(12))
    # Once more! The old lady in the first row has asked for it. She has not
    s.add(r, **band(r, "C...S...S.s. B.s.S...S.s.", "C.s.S.s.SsSs"), cornet=refrain.vel(1.1), trombone=slides.vel(1.1), cornet_2=tune(
        """C5:1! E5:1.5! E5:.5 | A5:2! E5:1 | C5:2 A5:1! | C5:2 G5:1 | F5:1! A5:1.5! F5:.5 | G5:2! E5:1 | F5:2 D5:1 |
        E5:1! E5:1! -:1""", 3),
        bells=refrain.up(12))
    s.add(v, **band(v), trombone=verse.vel(1.25), cornet=tune(
        """-:3 | -:1 C5:.5 E5:.5 G5:1 | -:3 | -:1 E5:.5 C5:.5 G4:1 | -:3 | -:1 F5:.5 A5:.5 C6:1 | -:3 | -:1 D5:.5 F5:.5 G5:1""", 3),
        cornet_2=tune("""-:3 | -:1 G4:.5 C5:.5 E5:1 | -:3 | -:1 C5:.5 G4:.5 E4:1 | -:3 | -:1 C5:.5 F5:.5 A5:1 | -:3 |
        -:1 B4:.5 D5:.5 D5:1""", 3))
    s.add(r, **band(r, "C...S...S.s. C.s.S...S.s.", "C...C...C..."), cornet=refrain.vel(1.2), cornet_2=thirds.vel(1.15),
          trombone=slides.vel(1.2), bells=refrain.up(12).vel(1.2))
    return s


SONGS = (mus_crownhaven_stone, mus_crownhaven_glass, mus_crownhaven, mus_theme_levi, mus_theme_jen, mus_theme_varek,
         mus_kings_shanty, mus_kings_shanty_band)
