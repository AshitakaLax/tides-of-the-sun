# Character Document Standard

Shared rules for the ten documents in this folder. `story_canon.md` wins over every file here. The original design wins wherever canon is silent.

## 1. Ids

| Character | id | File | Portrait |
|---|---|---|---|
| Ellie | `ellie` | `ellie.md` | `Ellie.jpeg` |
| Caelen | `caelen` | `caelen.md` | `Caelen.jpeg` |
| Champ | `champ` | `champ.md` | `Champ.jpeg` |
| Sophie | `sophie` | `sophie.md` | `Sophie.jpeg` |
| Tessa | `tessa` | `tessa.md` | `Tessa.jpeg` |
| Kate | `kate` | `kate.md` | `Kate.jpeg` |
| Levi | `levi` | `levi.md` | `Levi.jpeg` |
| Jen | `jen` | `jen.md` | `Jen.jpeg` |
| Admiral Varek | `varek` | `varek.md` | `Admiral_Varek.jpeg` |
| Corin | `corin` | `corin.md` | `Corin.jpeg` |

All ids are snake_case and never change once written. Display names can change freely.

## 2. The same twelve sections in every document

1. Snapshot
2. Appearance
3. Personality
4. Voice (rules and sample lines)
5. Backstory
6. Motives (want, need, fear, false belief)
7. Relationships
8. Arc, beat by beat
9. Combat role and ability growth
10. Quests, gear and Hope Gauge
11. Continuity rules (what must never be contradicted)
12. Game data (one YAML block, same keys in the same order)

Prose explains intent. **The YAML block in section 12 is what a build script should read.** If the two ever differ, the YAML wins for numbers and ids, and the prose wins for meaning.

`characters_data.yaml` holds all ten YAML blocks plus the Sea-Syncs and quest rewards in one file, for scripts. `supporting_cast.md` covers family and mentors.

Sample lines in section 4 set the voice. Where canon gives a scene its own line, use canon's.

Anything invented here rather than taken from a portrait, the original design or canon is marked **[new]**.

## 3. Stats

| Key | Meaning |
|---|---|
| `max_hp`, `max_mp` | Pools |
| `strength` | Physical attack |
| `magic` | Magical attack and healing |
| `defense` | Reduces physical damage |
| `resistance` | Reduces magical damage |
| `speed` | ATB fill rate |

`stat(level) = base + floor(growth * (level - 1))`. Level cap is 50. A character joins at the party's average level, and never below their `join_level`.

Starting formula, for tuning later:
`damage = attack_stat * power / 100 * 100 / (100 + guard_stat)`, and `healing = magic * power / 100 * 2`.
A basic attack has power 100.

## 4. Equipment

Three slots: `weapon`, `armor`, `accessory`. Each character has one weapon tag. The dogs use the `dog_fang` weapon tag and the `dog_harness` armor tag.

## 5. Elements and statuses

Elements: `physical`, `nature`, `water`, `wind`, `fire`, `light`, `time`, `static`.

Statuses: `stun` (lose next turn), `slow`, `haste`, `regen`, `shielded` (absorbs damage), `guard_break` (defense down), `blind`, `sleep`, `bound` (abilities locked; Attack, Item and Defend still work).

## 6. Party rules

- Four active members, everyone else on the bench. Members can be swapped outside battle at any time, except where canon lists `must_be_active`.
- Only the final battle (b28) swaps members during a fight. The architecture overview has no in-battle swap yet, so that is a later feature for the game repo.
- Champ and Sophie are full party members with their own slots, so Ellie, Champ, Sophie and Caelen are the first full party of four.
- Level targets when leaving each place: Verbena Cay 5, Port Brass 11, Mistwood Isle 17, Crownhaven Atoll 24, Starlight Shoals 31, Obsidian Channel 35, Mount Ignis 42.
- Combo techniques are called Sea-Syncs. Both partners must be active and ready. Each Sea-Sync has one id, listed in both partners' documents.

## 7. Tone

PG. Injuries are shown by effect, not gore. Ellie and Caelen's affection stays innocent: shared talks, a carved charm, a hug. Levi and Jen are adults, and their flirting is banter.
