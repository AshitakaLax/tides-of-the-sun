"""Melodies that more than one track uses, now or in a later milestone.

Written in C major, 4/4, in the notation of score.py. Import them. Do not copy them.
"""

from __future__ import annotations

# Ellie's four notes: mi, re, sol, la. They open the tune of Verbena Cay and `mus_theme_ellie`,
# and they return in b26 (`mus_every_voice`, milestone 8). They go up and do not settle, like
# somebody leaving by an open door.
HOME = "E5:1.5 D5:.5 G5:2 | A5:1.5"

# The same four notes backwards, la, sol, re, mi, and then the home note. The way back.
HOME_RETURN = "A5:1.5 G5:.5 D5:1.5 E5:.5 | C5:3"

# Caelen's four notes are Ellie's upside down: sol, la, mi, re. Played together, the two never
# clash. One line of `mus_theme_caelen` returns in b20 and must start with these.
SHIELD = "G4:1.5 A4:.5 E4:2 | D4"

# The first eight bars of Verbena Cay. In b26 the five island tunes sound one after another and
# then together, so the opening tune of every later island must also fit over these chords.
VERBENA_CHORDS = "C | F | C | G | Am | F | C G7 | C"
VERBENA_TUNE = f"""{HOME} C6:.5 A5:1 G5:1 | E5:1.5 G5:1.5 E5:1 | D5:2.5 B4:.5 D5:.5 G5:.5 |
    C6:1.5 B5:.5 E5:2 | A5:1.5 G5:.5 F5:1 A5:1 | G5:1 E5:1 F5:.5 E5:.5 D5:1 | C5:3 -:1"""

# One tune for both dogs: quick for Champ, slow for Sophie. Phrases end in a double bark.
DOG_CHORDS_A = "C6 | C | F6 | C | Am | F | G7 | C"
DOG_TUNE_A = """C4:.5 G4:.5 E4:.5 A4:1 G4:.5 E4:1 | G4:.5 E4:.5 C4:1 -:.5 C4:.5! C4:1! |
    F4:.5 C5:.5 A4:.5 D5:1 C5:.5 A4:1 | G4:.5 A4:.5 E4:1 -:.5 C4:.5! C4:1! |
    A4:.5 E5:.5 C5:.5 A4:1 G4:.5 E4:1 | F4:.5 A4:.5 C5:1 -:.5 A4:.5! C5:1! |
    B4:.5 D5:.5 G4:.5 F4:1 D4:.5 B3:1 | E4:.5 D4:.5 C4:1 -:.5 C4:.5! C4:1!"""
DOG_CHORDS_B = "F | C | G | C | F | C/E | Dm7 | G"
DOG_TUNE_B = """A4:1.5 C5:1.5 A4:1 | G4:1.5 E4:1.5 C4:1 | D4:.5 G4:.5 B4:.5 D5:1 B4:.5 G4:1 |
    C5:1 G4:1 E4:1 -:1 | A4:1.5 C5:1.5 D5:1 | C5:1.5 G4:1.5 E4:1 |
    F4:.5 A4:.5 D5:.5 C5:1 A4:.5 F4:1 | G4:1 B4:1 D5:1 -:1"""

# The tune of Brass Quay. In every other bar its notes fall on the five strokes of the clave, and
# the first bar ends with a jump of a sixth, C to A. It fits over VERBENA_CHORDS and beside
# VERBENA_TUNE, as b26 needs. `mus_gullrest` plays it slowly.
PORT_BRASS_TUNE = """E5:.75 G5:.75 E5:1 C5:.5 A5:1 | C6:1 A5:.5 F5:1 G5:.5 A5:1 |
    E5:.75 G5:.75 E5:1 C5:.5 C6:1 | B5:1 A5:.5 G5:1 B5:.5 D6:1 | E6:.75 C6:.75 A5:1 C6:.5 B5:1 |
    C6:1 D6:.5 C6:1 A5:.5 F5:1 | E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:.5 F5:.5 | E5:.75 D5:.75 C5:1.5 -:1"""

# Its second part, for the tres in the city and the accordion in Gullrest.
PORT_BRASS_CHORDS_B = "Am | E7 | Am | G | F | C/E | Dm7 | G7"
PORT_BRASS_TUNE_B = """A4:.75 C5:.75 E5:1 D5:.5 C5:1 | B4:.75 D5:.75 E5:1 D5:.5 B4:1 |
    C5:.75 E5:.75 A5:1 G5:.5 E5:1 | D5:1 E5:.5 D5:1 -:1.5 | F5:.75 A5:.75 C6:1 A5:.5 F5:1 |
    E5:.75 G5:.75 C6:1 G5:.5 E5:1 | D5:1 F5:.5 A5:1 G5:.5 F5:1 | D5:.5 F5:.5 B4:1 -:2"""

# Tessa jumps: every other bar starts with that sixth, C to A, D to B, F to D. She always lands on
# the home note, and then stamps the receipt with two short notes.
TESSA_CHORDS = "C | F | G7 | C | C | F | Dm7 G7 | C"
TESSA_TUNE = """C5:.5 A5:1! G5:.5 E5:.5 G5:.5 C6:1 | A5:.5 C6:1! A5:.5 F5:1 -:1 |
    D5:.5 B5:1! A5:.5 G5:.5 F5:.5 D5:1 | E5:.5 G5:.5 E5:.5 C5:.5 G4:1 -:1 |
    C5:.5 A5:1! G5:.5 E5:.5 G5:.5 C6:1 | F5:.5 D6:1! C6:.5 A5:.5 C6:.5 F5:1 |
    F5:.5 A5:.5 D5:1 B4:.5 D5:.5 G5:1 | E5:.5 D5:.5 C5:1 G5:.5! C6:.5! -:1"""

# Corin's jig, in six-eight, counted in eighths. The hook opens the tune and closes it. The first
# time it is followed by the same jump of a sixth. At the very end he only steps to D and stays
# there, while everybody else is already home. After b16 (`mus_theme_corin_minor`, milestone 6)
# the tune returns in minor WITHOUT that last note: play CORIN_TUNE_B without CORIN_LEAN.
CORIN_HOOK = "E5:2 G5:1 E5:1 D5:1 C5:1"
CORIN_LEAN = "D5:6"
CORIN_CHORDS_A = "C | F | C | G | C | F | C G7 | C"
CORIN_TUNE_A = f"""{CORIN_HOOK} | A5:2 F5:1 C6:2 A5:1 | G5:2 E5:1 C5:1 E5:1 G5:1 | D5:2 B4:1 G4:1 B4:1 D5:1 |
    {CORIN_HOOK} | A5:2 F5:1 C6:1 B5:1 A5:1 | G5:1 E5:1 C5:1 D5:1 F5:1 B4:1 | C5:3 -:3"""
CORIN_CHORDS_B = "Am | Em | F | C | Dm7 | G | C | Cadd9"
CORIN_TUNE_B = f"""C6:2 A5:1 E5:1 A5:1 C6:1 | B5:2 G5:1 E5:3 | A5:2 F5:1 C5:1 F5:1 A5:1 | G5:2 E5:1 C5:3 |
    F5:1 E5:1 D5:1 A5:2 F5:1 | G5:1 F5:1 D5:1 B5:2 G5:1 | {CORIN_HOOK} | {CORIN_LEAN}"""

# The tune of Mistwood goes up like the stone stairs there. Every bar takes three steps, waits, and
# jumps a fourth, and each stair begins higher than the last. It ends on the high C and does not come
# down again. It fits over VERBENA_CHORDS and beside the tunes of the other islands, as b26 needs.
# `mus_fernhollow` hums it.
MISTWOOD_TUNE = """G4:.5 C5:.5 E5:1.5 D5:.5 G5:1 | A4:.5 C5:.5 F5:1.5 E5:.5 A5:1 | G5:2.5 E5:.5 C5:1 | D5:3 -:1 |
    C5:.5 E5:.5 A5:1.5 G5:.5 E6:1 | C6:1.5 A5:.5 F5:1 A5:1 | G5:1 C6:1 D6:1.5 B5:.5 | C6:3 -:1"""

# Kate jumps over the note she wants and lands one step too high, on D, before she comes back to C.
# "Hi! I'm Kate!" are the first three notes, and the kazoo plays them. The tune after them has a rest
# only where somebody else has to breathe, and there the kazoo goes on talking.
KATE_HOOK = "E5:.5! G5:.5! D6:1! C6:1"
KATE_CHORDS = "C | C | Dm7 | G7 | F | C/E | Dm7 G7 | C"
KATE_TUNE = f"""{KATE_HOOK} G5:1 | G5:.5 E5:.5 A5:.5 G5:.5 C5:1 -:1 | F5:.5! A5:.5! E6:1! D6:1 A5:1 |
    B5:.5 A5:.5 G5:.5 F5:.5 D5:1 -:1 | A5:.5 B5:.5 C6:.5 A5:.5 F5:1 A5:1 | G5:.5 A5:.5 G5:.5 E5:.5 C5:1 E5:1 |
    D5:.5 F5:.5 A5:.5 C6:.5 B5:1 D6:1 | C6:1! G5:.5! G5:.5! C5:1! -:1"""

# The tune of Crownhaven bows before it speaks: down a fifth, up a third, one step back. The bow comes
# three times. It fits over VERBENA_CHORDS and beside the tunes of the other islands, as b26 needs. The
# stone city and the glass city share everything written here, so that their two versions can be played
# on top of each other.
CROWNHAVEN_BOW = "G5:1 C5:1.5 E5:.5 D5:1"
CROWNHAVEN_TUNE = f"""{CROWNHAVEN_BOW} | F5:1 A5:1.5 G5:.5 F5:1 | C6:1 E5:1.5 G5:.5 A5:1 | B5:1 G5:2 -:1 |
    E6:1 A5:1.5 C6:.5 B5:1 | C6:1 F5:1.5 A5:.5 G5:1 | E5:1 G5:.5 E5:.5 D5:1.5 B4:.5 | C5:3 -:1"""
# The second voice moves where the tune stands still, and answers in its two rests.
CROWNHAVEN_COUNTER = """E4:2 C4:1 G4:1 | A4:2 C5:2 | G4:2 C5:1 E5:1 | D5:1 B4:.5 A4:.5 B4:1 G4:.5 B4:.5 |
    C5:2 A4:1 G4:1 | A4:2 C5:1 D5:1 | G4:1 C5:1 F4:1.5 D4:.5 | E4:1 G4:.5 A4:.5 G4:2"""
CROWNHAVEN_BASS = """C3:2 G3:1 E3:1 | F3:2 C3:1 D3:1 | C3:2 E3:1 C3:1 | G2:2 B2:1 D3:1 |
    A2:2 E3:1 C3:1 | F3:2 A2:1 D3:1 | C3:1 E3:1 G2:2 | C3:1 G2:1 C3:1 -:1"""

# The second part is the Causeway: one arch after another, and the last one ends in the open.
CROWNHAVEN_CHORDS_B = "Am | Em | F | C | Dm7 | C/E | D7 | Gsus4 G"
CROWNHAVEN_TUNE_B = """C5:1 E5:1 A5:1.5 B5:.5 | G5:1 E5:1 B4:2 | A4:1 C5:1 F5:1.5 G5:.5 | E5:1 C5:1 G4:2 |
    F5:1 A5:1 C6:1.5 D6:.5 | E6:1.5 D6:.5 C6:1 G5:1 | A5:1 F#5:1 D5:1 A5:1 | G5:2 B5:1 D6:1"""
CROWNHAVEN_COUNTER_B = """A4:2 C5:1 D5:1 | B4:2 G4:1 E4:1 | F4:2 A4:2 | G4:2 C5:1 E5:1 |
    D5:2 A4:2 | G4:2 C5:1 E5:1 | F#4:2 A4:1 C5:1 | C5:2 B4:1 G4:1"""
CROWNHAVEN_BASS_B = """A2:2 E3:1 A2:1 | E3:2 G3:1 G3:1 | F3:2 C3:1 F3:1 | C3:2 E3:1 C3:1 |
    D3:2 C3:1 A2:1 | E3:2 G3:1 E3:1 | D3:2 F#3:1 D3:1 | G2:2 G2:1 B2:1"""

# The third part is soft. Grown-ups who are frightened sit up late, and somebody hums to them.
CROWNHAVEN_CHORDS_C = "F | C/E | Dm7 | C | F | Fm | C/G G7 | C"
CROWNHAVEN_TUNE_C = """A5:2 F5:1 G5:1 | E5:2 C5:1 D5:1 | F5:1.5 E5:.5 D5:1 A5:1 | G5:3 -:1 |
    A5:2 C6:1 A5:1 | Ab5:2.5 G5:.5 F5:1 | G5:1 E5:1 D5:1 F5:1 | E5:3 -:1"""
CROWNHAVEN_COUNTER_C = """C5:2 A4:1 C5:1 | G4:3 G4:1 | A4:2 F4:1 C5:1 | E5:1 C5:1 G4:1 C5:1 |
    C5:2 F5:1 C5:1 | C5:4 | G4:1 C5:1 B4:1 G4:1 | G4:1.5 A4:.5 G4:1 -:1"""
CROWNHAVEN_BASS_C = "F3:4 | E3:4 | D3:3 G2:1 | C3:3 E3:1 | F3:4 | F3:3 Ab2:1 | G2:2 G2:1 B2:1 | C3:3 -:1"

# In a shanty one man calls and the crew answers. Levi's motif is the call: it climbs like somebody who
# lifts a thing that does not need lifting, holds it up, and stops there on A, waiting. Jen's motif is the
# answer. It begins exactly where his ends, walks through the chord in even steps and finds the home note.
# Alone, each of them is half a sentence. Played together they are one phrase of four bars.
CALL_CHORDS = "C | F | Dm7 G7 | C"
LEVI_CALL = "G4:.5! C5:1! D5:.5 E5:1 G5:1 | A5:2! -:2 | -:4 | -:4"
JEN_ANSWER = "-:4 | -:2 C6:.5 A5:.5 F5:.5 A5:.5 | D5:.5 F5:.5 A5:.5 C6:.5 B5:1 G5:1 | C6:2 -:2"

LEVI_CHORDS = "C | F | C | G | C | F | C/G G7 | C"
LEVI_TUNE = """G4:.5! C5:1! D5:.5 E5:1 G5:1 | A5:2! -:2 | G5:.5 E5:1 D5:.5 C5:1 E5:1 | D5:2! -:2 |
    G4:.5! C5:1! D5:.5 E5:1 G5:1 | A5:.5 C6:1! A5:.5 A5:.5 G5:.5 F5:1 | E5:.5 G5:1 E5:.5 D5:1 B4:1 | C5:1! G4:.5! G4:.5! C5:1! -:1"""
# Without an audience: the same call in notes twice as long. The sentences get short and plain.
LEVI_PLAIN_CHORDS = "Am7 | C/E | F | Fm | C/E | Am7 | Dm7 | Gsus4 G"
LEVI_PLAIN = """G4:1 C5:2 D5:1 | E5:2 G5:2 | A5:3 G5:1 | Ab5:2 F5:2 | E5:2 C5:2 | C5:1 D5:1 E5:2 | F5:1.5 E5:.5 D5:2 |
    C5:2 B4:1 -:1"""

# Jen comes in on the second half of the bar, in the middle of a sentence, and finishes it. In the seventh
# bar, where the rule wants a D, there is an A flat. She does not explain it.
JEN_CHORDS = "F | Dm7 G7 | C | Em | F | Dm7 | Ab G7 | C"
JEN_TUNE = """-:2 C6:.5 A5:.5 F5:.5 A5:.5 | D5:.5 F5:.5 A5:.5 C6:.5 B5:1 G5:1 | C6:2 -:2 | -:2 B5:.5 G5:.5 E5:.5 G5:.5 |
    C5:.5 F5:.5 A5:.5 C6:.5 A5:1 F5:1 | D5:1 F5:1 A5:1 C6:1 | C6:1 Ab5:1 G5:1 B5:1 | C6:3 -:1"""

# What King Alaric used to sing to the Queen, in three-four time. The refrain climbs over the six notes of
# LEVI_CALL, G C D E G A: his son has it from him and does not know it.
KINGS_CHORDS = "C | Am | F | C/E | F | C/G | G7 | C"
KINGS_REFRAIN = """G4:1 C5:1.5 D5:.5 | E5:2 G5:1 | A5:2 F5:1 | G5:2 E5:1 | C5:1 F5:1.5 D5:.5 | E5:2 C5:1 | D5:2 B4:1 | C5:2 -:1"""
KINGS_CHORDS_VERSE = "C | C | F | C | Am | F | Dm7 | G7"
KINGS_VERSE = """E4:1 G4:1.5 A4:.5 | G4:2 E4:1 | F4:1 A4:1.5 C5:.5 | G4:2 -:1 | E4:1 A4:1.5 B4:.5 | C5:2 A4:1 | F4:1 A4:1.5 C5:.5 |
    B4:2 -:1"""

# Varek. Only his bass line exists so far. It walks down, tries to climb, is let down again, and never gets
# home by itself. The last beat of a bar stays empty, where a watch would tick. The documents give the whole
# theme "low brass, chain hits, a clock that does not tick", but no notes: they are written with b16.
VAREK_CHORDS = "Am | Am7/G | F | C/E | Dm | Am/C | E7/B | E7"
VAREK_BASS = """A2:3 -:1 | G2:3 -:1 | F2:2 G2:1 A2:1 | E2:3 -:1 | D3:3 -:1 | C3:3 -:1 | B2:2 C3:1 A2:1 | G#2:3 -:1"""
VAREK_CHORDS_2 = "Am | Em/G | F | C/E | Dm7 | F | E7 | E7"
VAREK_BASS_2 = """A2:3 -:1 | G2:3 -:1 | F2:2 A2:1 C3:1 | E3:3 -:1 | D3:2 C3:1 B2:1 | A2:2 F2:1 -:1 | E2:4 | E2:3 -:1"""
