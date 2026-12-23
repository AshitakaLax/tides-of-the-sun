---
doc_type: guide
id: islands_readme
---
# Islands and villages: how these documents work

Seven island documents and thirteen settlement documents, all built to one structure so that a script or an AI agent can read them one after another and build the game from them.

## Files

| file | what it holds |
|---|---|
| location_registry.md | the fixed list of island, settlement and side quest ids |
| progression.md | level curve, story flags, ship upgrades, Hope Gauge, item and gear catalogue |
| 01_verbena_cay.md to 07_mount_ignis.md | one document per island, numbered in play order |
| villages/<settlement_id>.md | one document per settlement |
| island_data.json | every table from these documents, extracted by script; if it disagrees with a document, the document is right |

## Which document wins

1. `/story/story_canon.md` decides plot.
2. `/story/characters/` decides anything about a main character.
3. These documents decide places, local people, enemies, shops, quests and rewards.
4. The original design is the source for all of the above and is never edited.

## Where each fact lives

Each fact is written in full once, and other documents point to it by id.

| fact | defined in |
|---|---|
| maps outside a settlement, dungeons, enemies, bosses, main story beats | the island document |
| maps inside a settlement, local people, shops, side quest steps | the settlement document |
| items, gear, prices, flags, ship upgrades, Hope Gauge points | progression.md |

## Id rules

All ids are snake_case and never change once used. Display names can change freely.

| prefix | thing | example |
|---|---|---|
| none | island, settlement, story site, main or canon character | verbena_cay, lantern_cove, gran_odile |
| map_ | a map scene | map_lantern_cove |
| npc_ | a local person who is not in the canon | npc_brill |
| en_ / miniboss_ / boss_ | enemy / mini-boss / boss | en_tide_slime |
| it_ | consumable | it_mango |
| none | equipment and key items | brass_fangs, sky_thruster_part |
| sq_ | side quest | sq_great_canopy_race |
| b01 to b30 | main story beat, as numbered in the canon | b07 |
| none | main story flag, always the canon's own name | voice_verbena |
| sq_..._done | side quest finished | sq_great_canopy_race_done |
| enc_ / ch_ | placed encounter / treasure chest | enc_vc_01, ch_vc_01 |
| mus_ | music track | mus_verbena_cay |

## Fixed structure of an island document

1. Overview
2. What it builds on and what it hands forward
3. Geography and maps
4. Look and sound
5. History and culture
6. The Static Tide here
7. Main story beats
8. Side quests
9. Dungeon
10. Enemies and boss
11. Treasure
12. Travel and the Windrunner
13. Return visits and epilogue
14. Invented for this document

## Fixed structure of a settlement document

1. Overview
2. Layout and maps
3. Look and sound
4. Daily life and culture
5. People
6. Services
7. How it changes with the story
8. Story beats here
9. Side quests here
10. Secrets and treasure
11. Sample dialogue
12. Ties to other places
13. Invented for this document

## Presentation limits taken from the architecture overview

- The screen shows 320x240 logical pixels, which is 20 by 15 tiles of 16 pixels. Map sizes are given in tiles.
- Four party members are active in a battle. The rest wait aboard ship or in camp.
- Battles start from visible, placed encounters, not random ones.
- Colors are given as hex values, up to eight per place, as the anchor of a 16-bit palette.
