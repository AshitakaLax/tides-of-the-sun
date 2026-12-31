"""The music of the Starlight Shoals, milestone 5, as note data. Every tune here was written for this game.

One tune lets lanterns go, one in each bar. Driftlight plays it on a music box, with a steel pan and a cello.
In Prism Deep the same tune comes down through the water. On Lantern Night four cousins make a waltz of it, and
never get to the end: the missing last eight bars wait in motifs.py (LANTERN_END) for b30. Only Skein, high up
in the ropes, has a tune of its own, and Tessa's in the middle of it.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from motifs import (LANTERN_CHORDS, LANTERN_CHORDS_B, LANTERN_CHORDS_LAST, LANTERN_LAST, LANTERN_TUNE, LANTERN_TUNE_B,
                    STARLIGHT_CHORDS_B, STARLIGHT_MIRROR, STARLIGHT_TUNE, STARLIGHT_TUNE_B, TESSA_TUNE, VERBENA_CHORDS)
from score import Channel, Part, Song, bass, chords, drums, hold, pick, rest, tune

SEA = {"w": ("wash", 0.8), "b": ("bubbles", 0.8), "D": ("deep", 1.0), "d": ("deep", 0.55)}
FEET = {"F": ("foot", 1.0), "f": ("foot", 0.5), "t": ("tap", 0.6)}
ROPES = {"P": ("pulley", 1.0), "p": ("pulley", 0.55)}
BLOCKS = {"B": ("block", 1.0), "b": ("block", 0.55), "H": ("block_high", 0.9), "h": ("block_high", 0.5), "x": ("shake", 0.35)}


def bars(text: str, first: int, last: int) -> str:
    """The bars from `first` to `last` of a tune, counted from 1."""
    return " | ".join(text.split("|")[first - 1:last])


def mus_starlight() -> Song:
    """The last good evening of a holiday. A music box, a steel pan played softly, and a cello."""
    s = Song("mus_starlight", 72, -3, "A major", "intro 4, A 8 (music box), A' 8 (pan, the cello walks below), B 8 (the cello "
             "alone), C 8 (feet on the planks), A'' 8 (the lanterns and their picture in the water), link 4", {
                 "box": Channel("music_box", 0, 0.12, 0.45, True),
                 "pan": Channel("steel_pan", -1, -0.28, 0.4, True),
                 "cello": Channel("cello", -1, 0.25, 0.25, True),
                 "box_low": Channel("music_box", -9, -0.45, 0.35),
                 "pan_low": Channel("steel_pan", -11, 0.5, 0.35),
                 "bed": Channel("low_strings", -13, -0.1, 0.3),
                 "bass": Channel("plucked_bass", -7, 0.0, 0.1),
                 "water": Channel("drums", -16, 0.3, 0.3),
             }, echo_time=0.417, room=1.6)

    waves = "w" + "." * 29 + "w."

    def evening(text: str, turning: str = "0 2 4 2 3 2 4 2", low: str = "R . . . . 5 . .",
                soft: str = "x . 1 . . . 2 .") -> dict[str, Part]:
        h, size = chords(text), len(text.split("|"))
        return {"box_low": pick(h, turning, "E4").accents("x...x...", "1/2", 1.15, 0.85), "bass": bass(h, low, "C2"),
                "pan_low": pick(h, soft, "G4").short("1").vel(0.6), "bed": hold(h, 0, "B2"),
                "water": drums(waves, SEA, size)}

    # The first planks. Somebody winds up the music box
    start = "C | F/C | C | Gsus4 G"
    s.add(start, intro=True, **{**evening(start), "bed": rest(2) + hold(chords("C | Gsus4 G"), 0, "B2"),
                                "bass": tune("C2:4 | C2:4 | C2:4 | G2:4"), "pan_low": rest(4)},
          pan=tune("-:4 | -:4 | E5:2 G5:2 | D5:3 -:1").vel(0.7))

    # One lantern after another, high up
    a = VERBENA_CHORDS
    s.add(a, **evening(a), box=tune(STARLIGHT_TUNE).up(12))

    a2 = "C | F | C/E | G | Am7 | F | C/G G7 | C"
    sparks = """-:3 C6:.5 E6:.5 | -:3 C6:.5 F6:.5 | -:3 E6:.5 G6:.5 | -:1 D6:.5 G6:.5 D6:.5 B5:.5 D6:1 | -:3 E6:.5 A6:.5 |
        -:3 A5:.5 C6:.5 | -:3 B5:.5 D6:.5 | -:1 G5:.5 C6:.5 G5:.5 C6:.5 E6:1"""
    s.add(a2, **evening(a2, "0 1 2 3 4 3 2 1", "R . . 5 . . 8 ."), pan=tune(STARLIGHT_TUNE).vel(0.95),
          box=tune(sparks).up(12).vel(0.55), cello=tune(
              """C4:3 D4:1 | C4:2 F4:2 | E4:2 G4:2 | D4:2 G4:1 F4:1 | E4:2 A4:1 G4:1 | F4:2 C4:1 D4:1 | E4:2 D4:1 B3:1 |
              C4:2 G3:2""").vel(0.5))

    # The cello has the tune: the same evening, seen in the water. Every lantern goes down there
    b = STARLIGHT_CHORDS_B
    s.add(b, **evening(b, "0 . 2 . 1 . 0 .", "R . . . 5 . . .", "x . x x x . 2 ."), cello=tune(STARLIGHT_TUNE_B).vel(1.05),
          box=tune("-:4 | -:4 | -:4 | -:2 G5:.5 C6:.5 E6:1 | -:4 | -:4 | -:4 | -:1 D6:.5 G6:.5 D6:2").up(12).vel(0.5),
          pan=tune("-:4 | -:3 E5:1 | -:4 | -:4 | -:4 | -:3 E5:1 | D5:2 C5:2 | D5:3 -:1").vel(0.4))

    # Children run over the planks, and every step makes a ring of light
    c = "Am | Em | F | C | Am | Em | Dm7 | G7"
    s.add(c, **evening(c, "0 2 1 2 3 2 1 2", "R . . 5 R . 5 .", "x 1 . 2 x 1 . 2"), pan=tune(
        """A4:.5 C5:.5 E5:1 C5:.5 D5:.5 E5:1 | E5:.5 D5:.5 B4:1 G4:1 -:1 | F4:.5 A4:.5 C5:1 A4:.5 D5:.5 C5:1 |
        E5:.5 D5:.5 C5:1 G4:1 -:1 | A4:.5 C5:.5 E5:1 A5:.5 G5:.5 E5:1 | G5:1 E5:.5 D5:.5 B4:1 -:1 |
        A4:.5 C5:.5 D5:1 F5:.5 E5:.5 D5:1 | B4:1 D5:.5 F5:.5 G5:1 -:1""").vel(0.85),
          box=tune("""-:4 | -:2 -:.5 B5:.5 E6:.5 G6:.5 | -:4 | -:2 -:.5 G5:.5 C6:.5 E6:.5 | -:4 | -:2 -:.5 G5:.5 B5:.5 E6:.5 |
          -:4 | -:2 -:.5 B5:.5 D6:.5 F6:.5""").up(12).vel(0.6),
          cello=tune("""A3:3 -:1 | B3:3 -:1 | C4:3 -:1 | E4:3 -:1 | C4:3 -:1 | B3:3 -:1 | D4:2 A3:2 |
          F4:2 D4:1 B3:1""").vel(0.55))

    # The lanterns and the lanterns in the water, together
    s.add(a, **evening(a, "0 2 4 2 3 2 4 2", "R . . 5 . . 8 ."), box=tune(STARLIGHT_TUNE).up(12).vel(1.1),
          cello=tune(STARLIGHT_MIRROR), pan=tune(
              """C5:2 E5:1 D5:1 | C5:2 F5:2 | E5:2 G5:1 E5:1 | G4:1 D5:2 F5:1 | E5:2 E5:1 C5:1 | C5:4 |
              C5:2 D5:1 B4:1 | G4:3 -:1""").vel(0.55))

    # It could go on like this
    link = "F | C/E | Dm7 | Gsus4 G"
    s.add(link, **{**evening(link, "0 . 2 . 3 . 2 .", "R . . . . . . ."), "pan_low": rest(4)},
          pan=tune("A4:1 C5:.5 D5:.5 C5:2 | G4:1 C5:.5 D5:.5 E5:2 | F5:1 D5:.5 C5:.5 A4:2 | G4:2 D5:2").vel(0.55),
          cello=tune("F3:4 | E3:4 | D3:4 | G3:3 -:1").vel(0.5))
    return s


def mus_prism_deep() -> Song:
    """The same tune, far above, heard from under the water. The box plays on, and somebody breathes slowly."""
    s = Song("mus_prism_deep", 56, -3, "F sharp minor and A major", "intro 4, A 8 (the tune in minor), B 8 (its picture, on "
             "low strings), A' 8 (the tune in major, over one held bass), coda 4", {
                 "box": Channel("sunken_box", 0, 0.1, 0.75, True),
                 "box_low": Channel("sunken_box", -8, -0.5, 0.6),
                 "cello": Channel("cello", -2, 0.3, 0.45, True),
                 "breath": Channel("breath", -5, -0.35, 0.3),
                 "breath_2": Channel("breath", -7, 0.4, 0.3),
                 "deep_strings": Channel("low_strings", -8, 0.0, 0.15),
                 "pulse": Channel("drums", -5, 0.0, 0.15),
                 "bubbles": Channel("drums", -12, 0.55, 0.5),
             }, echo_time=0.804, room=3.0, sunken=True, seam=2)

    def under(text: str, turning: str = "0 . . 2 . . 3 .", heart: str = "D..d............") -> dict[str, Part]:
        h, size = chords(text), len(text.split("|"))
        return {"box_low": pick(h, turning, "E4").vel(0.8), "breath": hold(h, 1, "G3"), "breath_2": hold(h, 2, "C4"),
                "deep_strings": bass(h, "R . . . . . . .", "C2"), "pulse": drums(heart, SEA, size),
                "bubbles": drums("." * 40 + "b" + "." * 23, SEA, size)}

    down = "Am7 | F | Am7 | Em"
    s.add(down, intro=True, **under(down), box=tune("-:4 | -:4 | E5:1 B5:.5 A5:.5 G5:2 | -:4").vel(0.6))

    # The glow is patchy up there. Every lantern still rises, but the ground under it has turned to minor
    a = "Am7 | F | C/E | Em | F | Dm7 | Em G | Am7"
    s.add(a, **under(a), box=tune(STARLIGHT_TUNE))

    b = STARLIGHT_CHORDS_B.replace("Em", "Em/G")
    s.add(b, **{**under(b, "0 . 2 . 1 . 0 ."), "breath_2": hold(chords(b), 0, "C4")}, cello=tune(STARLIGHT_TUNE_B).up(-12).vel(1.2), box=tune(
        "-:4 | -:2 E5:.5 B5:.5 G5:1 | -:4 | -:2 C5:.5 G5:.5 E5:1 | -:4 | -:4 | -:4 | -:1 D5:.5 G5:.5 B5:2").vel(0.6))

    # Go down together, come up together: the first light. One bass note carries everything
    a2 = "C | F/C | C | G/C | Am7 | F | C/G G7 | C"
    s.add(a2, **under(a2, "0 2 3 2 4 2 3 2", "D..d....D..d...."), box=tune(STARLIGHT_TUNE).vel(1.1),
          cello=tune(STARLIGHT_MIRROR).up(-12).vel(0.7))

    away = "F | Am7 | F | Em"
    s.add(away, **under(away), box=tune("-:2 A5:.5 G5:.5 F5:1 | -:4 | -:2 C5:.5 E5:.5 A5:1 | -:4").vel(0.6),
          cello=tune("A2:4 | C3:4 | F2:4 | E2:3 -:1").vel(0.5))
    return s


# --- the waltz ----------------------------------------------------------------------------

# What the concertina plays below the fiddle, and the cello below both. They move where the tune stands still
WALTZ_SECOND = """C5:2 G5:.5 F5:.5 | E5:3 | C5:2 A5:.5 G5:.5 | F5:3 | E5:2 C6:.5 B5:.5 | A5:3 | G5:3 | F5:2 -:1 |
    E5:2 C6:.5 B5:.5 | A5:2 E5:1 | C5:2 B5:.5 A5:.5 | F5:3 | E5:2 G5:.5 F5:.5 | D5:2 B4:1 | C5:3 | -:3"""
WALTZ_LOW = """G3:3 | E3:1 G3:1 C4:1 | A3:3 | F3:1 A3:1 C4:1 | E4:3 | C4:1 D4:1 E4:1 | D4:1 B3:1 G3:1 | B3:1 G3:1 B3:1 |
    C4:3 | E4:1 D4:1 C4:1 | A3:3 | D4:1 C4:1 A3:1 | C4:3 | D4:1 G3:1 B3:1 | A3:3 | C4:1 E4:1 A4:1"""


def lilt(part: Part) -> Part:
    """In a village waltz the second step comes a little early."""
    early = Fraction(1, 12)
    return Part(tuple(replace(n, start=n.start - early, length=n.length + early) if n.start % 3 == 1 else n
                      for n in part.notes), part.length)


def mus_lantern_night() -> Song:
    """The Quartet of Driftlight: four cousins, three tempi, one waltz. It never comes to its end."""
    s = Song("mus_lantern_night", 150, 2, "D major", "count 4, first try 16 (three tempi), A 16 (together), B 16 (concertina), "
             "A' 16 (cello, the fiddle dances above), quarrel 8, A'' 16 (all four), once more 8, up to the last note but one", {
                 "fiddle": Channel("solo_fiddle", 0, 0.12, 0.3, True, 2, 3, 0.012),
                 "concertina": Channel("concertina", -3, -0.4, 0.25, True, -3, 2, 0.016),
                 "cello": Channel("cello", -3, 0.42, 0.25, True, -2, 3, 0.014),
                 "buttons": Channel("concertina", -10, -0.5, 0.15, loose=0.008),
                 "buttons_2": Channel("concertina", -10, -0.3, 0.15, loose=0.008),
                 "bass": Channel("plucked_bass", -3, 0.0, 0.08, loose=0.008),
                 "feet": Channel("drums", -12, 0.2, 0.15),
             }, beats=3, echo_time=0.2, room=1.1, seam=1)

    def dance(text: str, feet: str = "f...........", low: str = "R . x x x x 5 . x x x x") -> dict[str, Part]:
        h, size = chords(text, 3), len(text.split("|"))
        return {"bass": bass(h, low, "G2").short("3/2"), "buttons": lilt(pick(h, "x x 1 x 1 x", "C4").short("1/2")),
                "buttons_2": lilt(pick(h, "x x 2 x 2 x", "C4").short("1/2")), "feet": drums(feet, FEET, size, 12, 3)}

    # The concertina begins. The fiddle is still tuning
    start = "C | C | F/C | G7"
    s.add(start, intro=True, **dance(start), fiddle=tune("-:3 | G4:1.5 D5:1.5 | C5:1.5 A5:1.5 | -:3", 3).vel(0.45))

    # The first try. The fiddle runs ahead and has to wait on its long note. The concertina drags, and then
    # it wants to make up for that. The cello waits to see who wins. The bass has known them all their lives
    a = LANTERN_CHORDS
    first = dance(a)
    for hand in ("buttons", "buttons_2"):
        first[hand] = first[hand].drifts("0", "1/6", "1/3", "1/2", "1/4", "0", "-1/4", "-1/4", "0")
    s.add(a, intro=True, **first,
          fiddle=tune(LANTERN_TUNE, 3).drifts("0", "-1/3", "-2/3", "-2/3", "0", "1/4", "1/3", "1/6", "0").vel(0.85),
          cello=rest(8, 3) + tune(bars(WALTZ_LOW, 9, 16), 3).drifts("0", "1/3", "1/4", "1/6", "0").vel(0.7))

    # And there it is: all four on the first beat
    s.add(a, **dance(a, "F..........."), fiddle=tune(LANTERN_TUNE, 3), cello=tune(WALTZ_LOW, 3).vel(0.8),
          concertina=rest(6, 3) + tune("B4:1 D5:1 G5:1 | D5:1 F5:2", 3).vel(0.7) + rest(6, 3)
          + tune("C5:3 | A4:1 C5:1 E5:1", 3).vel(0.7))

    # The concertina sings of the lanterns in the water, and the fiddle answers with those in the air
    b = LANTERN_CHORDS_B
    s.add(b, **dance(b, "F.......t..."), concertina=tune(LANTERN_TUNE_B, 3).vel(1.5), fiddle=tune(
        """-:3 | F5:1 C6:1 A5:1 | -:3 | E5:1 B5:1 G5:1 | -:3 | D5:1 A5:1 F5:1 | -:3 | C5:1 G5:1 E5:1 |
        C6:3 | A5:2 F5:1 | G5:3 | C6:2 G5:1 | A5:3 | C6:3 | G5:3 | F5:2 G5:1""", 3).vel(0.45),
          cello=tune("""A3:3 | C4:3 | G3:3 | B3:3 | F3:3 | A3:3 | E3:3 | G3:3 | A3:3 | D4:3 | C4:3 | C4:3 | A3:3 | D4:3 | D4:3 |
          D4:2 B3:1""", 3).vel(0.6))

    # The cello has waited all evening for this. The fiddle dances around it
    a2 = "C | C/E | F | F | C | Am7 | G | G7 | Am | Am/G | F | Dm7 | C/G | G7 | Am7 | Dm7"
    s.add(a2, **dance(a2, "F...f...f..."), cello=tune(LANTERN_TUNE, 3).up(-24).vel(1.55), fiddle=tune(
        """G5:.5 E5:.5 G5:.5 C6:.5 B5:.5 C6:.5 | E6:1 D6:.5 C6:.5 G5:1 | A5:.5 F5:.5 A5:.5 C6:.5 B5:.5 C6:.5 |
        C6:1 D6:.5 C6:.5 F5:1 | G5:.5 C6:.5 E6:.5 D6:.5 C6:.5 B5:.5 | A5:1 B5:.5 C6:.5 E6:1 | D6:1.5 C6:.5 B5:.5 A5:.5 |
        B5:.5 A5:.5 G5:.5 F5:.5 D5:1 | C5:.5 E5:.5 A5:.5 B5:.5 C6:.5 D6:.5 | E6:2 C6:1 | A5:.5 C6:.5 F5:.5 A5:.5 C6:.5 D6:.5 |
        C6:1 A5:.5 F5:.5 D5:1 | E5:.5 G5:.5 C6:.5 E6:.5 C6:1 | D6:1 B5:1 G5:1 | A5:3 | F5:.5 A5:.5 C6:1 A5:1""", 3).vel(0.5))

    # A small quarrel. The fiddle wants to run, the concertina counts in two, the cello in one and a half. Then
    # nobody plays, and a foot says one, two, three
    d = "Dm7 | Dm7 | Em | Em | F | F | G7 | G7"
    stop = "%s:1! -:2 | -:3"
    s.add(d, bass=dance(bars(d, 1, 6))["bass"] + tune(stop % "G2", 3), buttons=rest(6, 3) + tune(stop % "B3", 3),
          buttons_2=rest(6, 3) + tune(stop % "F4", 3), feet=rest(6, 3) + drums("F........... F...F...F...", FEET, 2, 12, 3),
          fiddle=tune("""D5:.5 F5:.5 A5:.5 C6:.5 A5:.5 F5:.5 | D6:.5 C6:.5 A5:.5 F5:.5 A5:.5 F5:.5 |
          E5:.5 G5:.5 B5:.5 E6:.5 B5:.5 G5:.5 | E6:.5 D6:.5 B5:.5 G5:.5 B5:.5 G5:.5 | F5:.5 A5:.5 C6:.5 F6:.5 C6:.5 A5:.5 |
          F6:.5 E6:.5 C6:.5 A5:.5 C6:.5 F5:.5 | """ + stop % "B5", 3).grow(0.7, 1.1),
          concertina=tune("F4:2 A4:2 D5:2 | G4:2 B4:2 E5:2 | A4:2 C5:2 F5:2 | " + stop % "G5", 3),
          cello=tune("""D3:1.5 A3:1.5 | F3:1.5 D3:1.5 | E3:1.5 B3:1.5 | G3:1.5 E3:1.5 | F3:1.5 C4:1.5 | A3:1.5 F3:1.5 | """
                     + stop % "D3", 3))

    a3 = "C | C/E | F | F | C | Am7 | G | G7 | Am | Am/G | F | Dm7 | C/G | G7 | Am | Gsus4"
    s.add(a3, **dance(a3, "F...t...t..."), fiddle=tune(LANTERN_TUNE, 3).vel(1.15),
          concertina=tune(f"{bars(WALTZ_SECOND, 1, 15)} | D5:2 C5:1", 3),
          cello=tune(f"{bars(WALTZ_LOW, 1, 15)} | G3:1 C4:1 D4:1", 3).vel(1.1))

    # Once more, and this time to the end. They get as far as sol, la, ti. What comes next is LANTERN_END in
    # motifs.py: eight bars that nobody hears before b30 (`mus_lantern_waltz_finished`, milestone 8)
    last = dance(bars(LANTERN_CHORDS_LAST, 1, 7), "F...t...t...")
    s.add(LANTERN_CHORDS_LAST, bass=last["bass"] + tune("G2:1! -:2", 3), buttons=last["buttons"] + tune("B3:1! -:2", 3),
          buttons_2=last["buttons_2"] + tune("F4:1! -:2", 3), feet=last["feet"] + drums("F...........", FEET, 1, 12, 3),
          fiddle=tune(LANTERN_LAST, 3).grow(1.0, 1.25), concertina=tune(f"{bars(WALTZ_SECOND, 1, 7)} | F5:1! -:2", 3).grow(1.0, 1.25),
          cello=tune(f"{bars(WALTZ_LOW, 1, 7)} | G3:1! -:2", 3).grow(1.1, 1.3))
    return s


# --- Skein --------------------------------------------------------------------------------

def mus_skein() -> Song:
    """Everything here hangs on ropes: quick strings, wooden blocks, small wheels, and a whistle that goes up."""
    s = Song("mus_skein", 138, -5, "G major, with an F natural for the wind", "intro 4, A 8, A' 8, B 8 (Tessa was here), C 8 "
             "(the whistle climbs, platform by platform), A'' 8, tag 4", {
                 "tres": Channel("tres", 0, 0.2, 0.2, True),
                 "guitar": Channel("nylon_guitar", -7, -0.5, 0.15),
                 "harp": Channel("harp", -9, 0.55, 0.25),
                 "whistle": Channel("whistle", -2, -0.1, 0.4, True),
                 "marimba": Channel("marimba", -6, -0.3, 0.2, True),
                 "bass": Channel("plucked_bass", -4, 0.0, 0.06),
                 "blocks": Channel("drums", -10, 0.4, 0.15),
                 "ropes": Channel("drums", -10, -0.55, 0.3),
             }, echo_time=0.217)

    def lines(text: str, wood: str = "B.xhx.H.b.xHx.h.", rope: str = "............P... ................",
              quick: str = "0 2 1 3 2 1 3 2 0 2 1 3 2 4 3 1", fill: str = "") -> dict[str, Part]:
        h, size = chords(text), len(text.split("|"))
        return {"guitar": pick(h, quick, "E4", "1/4").accents("x..x..x...x.x...", "1/4", 1.25, 0.8),
                "harp": pick(h, "x 1 x 2 x 1 x 2", "E4").short("1/2"), "bass": bass(h, "R . x 5 R . 5 .", "G2").short("1"),
                "blocks": drums(wood, BLOCKS, size, fill=fill), "ropes": drums(rope, ROPES, size)}

    start = "C | C | Bb | F"
    begin = lines(start, fill="B.H.b.H.B.HhBhHH")
    for late in ("bass", "harp"):
        begin[late] = rest(2) + begin[late].after(8)
    s.add(start, intro=True, **begin, whistle=tune("-:4 | -:4 | -:4 | -:2 F5:.25 G5:.25 A5:.25 B5:.25 D6:1").vel(0.8))

    a = "C | C | Bb | F | C | Am | F | G"
    one = """G5:.5! E5:.5 C5:.5 G5:1! E5:.5 G5:.5 A5:.5 | C6:1! G5:.5 E5:1 D5:.5 C5:1 |
        F5:.5! D5:.5 Bb4:.5 F5:1! D5:.5 F5:.5 G5:.5 | A5:1! F5:.5 C5:1 -:1.5 |
        G5:.5! E5:.5 C5:.5 G5:1! E5:.5 G5:.5 A5:.5 | C6:1! B5:.5 A5:1 E5:.5 A5:1"""
    s.add(a, **lines(a), tres=tune(f"{one} | A5:.5! C6:.5 A5:.5 F5:1 G5:.5 A5:.5 C6:.5 | B5:1! D6:.5 G5:1 -:1.5"), whistle=tune(
        "-:4 | -:4 | -:4 | -:2 C5:.25 F5:.25 G5:.25 A5:.25 C6:1 | -:4 | -:4 | -:4 | -:2 D5:.25 G5:.25 A5:.25 B5:.25 D6:1"))

    a2 = "C | C | Bb | F | C | Am | Dm7 G7 | C"
    whole = tune(f"""{one} | D5:.5! F5:.5 A5:.5 C6:.5 B5:.5! G5:.5 D5:.5 F5:.5 | E5:.5 D5:.5 C5:1 G4:.5 C5:.5 -:1""")
    s.add(a2, **lines(a2, "B.HhxhH.b.HhxhHh", fill="B.H.B.H.........", rope="............P... ....p.......p..."), tres=whole,
          marimba=tune("""E5:.5 C5:.5 G4:.5 E5:1 C5:.5 E5:.5 F5:.5 | G5:1 E5:.5 C5:1 B4:.5 G4:1 |
          D5:.5 Bb4:.5 F4:.5 D5:1 Bb4:.5 D5:.5 E5:.5 | F5:1 C5:.5 A4:1 -:1.5 | E5:.5 C5:.5 G4:.5 E5:1 C5:.5 E5:.5 F5:.5 |
          E5:1 D5:.5 C5:1 A4:.5 E5:1 | A4:.5 D5:.5 F5:.5 A5:.5 G5:.5 D5:.5 B4:.5 D5:.5 | C5:.5 B4:.5 G4:1 E4:.5 G4:.5 -:1"""),
          whistle=tune("""-:4 | -:4 | -:4 | -:2 C5:.25 F5:.25 G5:.25 A5:.25 C6:1 | -:4 | -:4 | -:4 |
          -:2 G5:.25 C6:.25 D6:.25 E6:.25 G6:1"""))

    # A sixth up, again and again. She has found out that nobody here uses stairs
    b = "C | F | G | Am | F | C/E | Dm7 | G7"
    s.add(b, **lines(b, "B.xhB.xhB.xhB.HH", "....P.......p..."), tres=tune(f"""{bars(TESSA_TUNE, 1, 2)} |
        B4:.5 G5:1! F5:.5 D5:.5 G5:.5 B5:1 | E5:.5 C6:1! A5:.5 E5:1 -:1 | A4:.5 F5:1! E5:.5 C5:.5 F5:.5 A5:1 |
        G5:.5 E6:1! D6:.5 C6:.5 G5:.5 E5:1 | F5:.5 D6:1! C6:.5 A5:.5 F5:.5 D5:1 | B4:.5 D5:.5 F5:.5 G5:.5 B5:1! -:1"""),
          marimba=tune("-:4 | -:3 F5:.5 A5:.5 | -:4 | -:3 A4:.5 C5:.5 | -:4 | -:4 | -:4 | -:3 G4:.5 B4:.5"),
          whistle=tune("""-:4 | -:4 | -:4 | -:2 A5:.25 B5:.25 C6:.25 D6:.25 E6:1 | -:4 | -:4 | -:4 |
          -:2 D6:.25 E6:.25 F6:.25 A6:.25 G6:1""").vel(0.9))

    # The ropes let go. Each run of the whistle lands on a higher platform, and the sea is a long way down
    c = "F | C/E | Bb | F | Am | F | Dm7 | Gsus4 G"
    high = lines(c, "b...h...b...h.h.", "P............... ................", "0 x 2 x 3 x 2 x 4 x 3 x 2 x 3 x", "b.h.b.h.b.hhBHHH")
    high["bass"] = bass(chords(c), "R . . . . . 5 .", "G2")
    s.add(c, **high, whistle=tune(
        """C5:.25 F5:.25 G5:.25 A5:.25 C6:3 | G5:3 -:1 | D5:.25 F5:.25 G5:.25 Bb5:.25 D6:3 | A5:3 -:1 |
        E5:.25 A5:.25 B5:.25 C6:.25 E6:3 | C6:3 -:1 | F5:.25 A5:.25 C6:.25 D6:.25 F6:3 | G6:3 -:1""").vel(0.85), marimba=tune(
        """-:2 F4:.5 A4:.5 C5:1 | -:2 E5:.5 C5:.5 G4:1 | -:2 F4:.5 Bb4:.5 D5:1 | -:2 C5:.5 A4:.5 F4:1 |
        -:2 A4:.5 C5:.5 E5:1 | -:2 F5:.5 C5:.5 A4:1 | -:2 A4:.5 D5:.5 F5:1 | -:2 G5:.5 D5:.5 B4:1""").vel(0.8))

    s.add(a2, **lines(a2, "B.HhxhH.b.HhxhHh", "P.......p....... ....p.......p...", fill="B.H.B.H.b.HhBhHH"), tres=whole.vel(1.1),
          marimba=tune("""C5:1 E5:1 G5:1 E5:1 | E5:1 C5:1 E5:1 G5:1 | Bb4:1 D5:1 F5:1 D5:1 | C5:1 F5:1 A5:1 -:1 |
          C5:1 E5:1 G5:1 E5:1 | A4:1 C5:1 E5:1 C5:1 | D5:1 F5:1 D5:1 B4:1 | G4:1 C5:1 E5:1 -:1"""),
          whistle=tune("""-:4 | -:2 E5:.25 G5:.25 A5:.25 B5:.25 C6:1 | -:4 | -:2 C5:.25 F5:.25 G5:.25 A5:.25 C6:1 | -:4 |
          -:2 E5:.25 A5:.25 B5:.25 C6:.25 E6:1 | -:4 | -:2 G5:.25 C6:.25 D6:.25 E6:.25 G6:1"""))

    tag = "Bb | F | Bb | F G"
    s.add(tag, **lines(tag, fill="B.H.b.H.BhHhBhHH"), tres=tune("""F5:.5 D5:.5 Bb4:.5 F5:1 D5:.5 F5:.5 G5:.5 | A5:1 F5:.5 C5:1 -:1.5 |
        F5:.5 D5:.5 Bb4:.5 F5:1 D5:.5 F5:.5 G5:.5 | A5:.5 F5:.5 C5:.5 A4:.5 B4:.5 D5:.5 G5:1""").vel(0.9),
          whistle=tune("-:4 | -:2 C5:.25 F5:.25 G5:.25 A5:.25 C6:1 | -:4 | -:2 D5:.25 G5:.25 A5:.25 B5:.25 D6:1").vel(0.8))
    return s


SONGS = (mus_starlight, mus_prism_deep, mus_lantern_night, mus_skein)
