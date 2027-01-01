"""Writes docs/ASSETS.csv: every picture, track and sound the design calls for.

    python tools/assets/make_manifest.py           write the manifest
    python tools/assets/make_manifest.py --check   exit 1 if the manifest is not up to date

The rows come from tools/data/content.json and section 5 and 6 of BUILD_PROMPT.md. An asset's
milestone is the one its owner has in docs/PROGRESS.md. The `state` and `notes` columns belong to
the person or tool that made the asset, so they are kept when the file is written again:

    todo   not made yet
    draft  made, but not looked at closely, or known to need work
    final  opened, compared with its description, and good enough to ship

A sound becomes final when a person has listened to it, because no script can.
"""

from __future__ import annotations

import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "docs/ASSETS.csv"
COLUMNS = ["asset_id", "kind", "file", "size", "milestone", "state", "what", "notes"]

FIELD = "4 directions, idle and 4-frame walk"
BATTLE = "idle, ready, attack, cast, hurt, defend, low health, fallen, victory"
VILLAGER = "4 directions, idle and walk; normal, Quieted and Stilled looks"
TALL = {"varek": ("24x32", "48x64"), "levi": ("20x28", "40x52")}
DOGS = {"champ", "sophie"}
# Two people who are always together share a picture, and a goat is wider than a miller.
WIDE_PEOPLE = {"npc_ines_and_cal": "32x24", "npc_pip_and_dot": "32x24", "npc_duchess": "24x24",
               "npc_salt_and_lime": "32x24", "npc_twig_and_bean": "32x24",
               "raptor_biscuit": "24x24", "raptor_crumb": "24x24", "raptor_toast": "24x24", "dino_professor": "24x24"}

ELEMENTS = "physical nature water wind fire light time static".split()
STATUSES = "stun slow haste regen shielded guard_break blind sleep bound".split()

# People of the cast file who appear in a scene but stand on no map of their own.
SCENE_PEOPLE = {"dario": (5, "Corin's brother, in the telling of b14"), "remy": (7, "Tessa's father, found in b24"),
                "ironbound_sailor": (5, "Varek's crew"), "lantern_man": (2, "The man with a covered lantern, b08"),
                "villager_a": (1, "Unnamed villagers, first set"), "villager_b": (1, "Unnamed villagers, second set"),
                "villager_c": (2, "Hawker with a tray"), "villager_d": (2, "Dock hand with a coil of rope"),
                "villager_e": (2, "Dyer with yarn on a pole"), "villager_f": (2, "Runner of nine with a huge parcel"),
                "villager_g": (2, "Salvager of Gullrest in oilskins"), "villager_h": (2, "Old lady with a parasol"),
                "villager_i": (3, "Botanist of Fernhollow with a label on the hat"),
                "villager_j": (3, "Child of Fernhollow under a leaf, waiting for a story"),
                "villager_k": (3, "Cable climber of Fernhollow with a coil"),
                "villager_l": (3, "Keeper of High Ceiba with a broom"),
                "villager_m": (3, "Gardener of High Ceiba with a basket"),
                "villager_n": (4, "Guard of the palace in royal blue, with a very tall plume"),
                "villager_o": (4, "Dock hand of the Royal Harbor with a boat hook"),
                "villager_p": (4, "Bandsman of the palace garden with a tuba"),
                "villager_q": (4, "Resident of Kingsreach who counts the steps, with a shopping basket of flowers"),
                "villager_r": (4, "Researcher of Glasswater with goggles and smoking hair"),
                "villager_s": (4, "Student of Glasswater, asleep on her feet with a cup of cold coffee"),
                "villager_t": (5, "Raft dweller of Driftlight with a towel over the shoulder and a hot drink"),
                "villager_u": (5, "Child of Driftlight with a paper lantern on a stick"),
                "villager_v": (5, "Rigger of Skein with a pulley and a coil on the belt"),
                "villager_w": (5, "Keeper of the Tide Market under a wide hat of woven reed"),
                "raptor_biscuit": (3, "Kate's baby raptor, teal"), "raptor_crumb": (3, "Baby raptor, sandy"),
                "raptor_toast": (3, "Baby raptor, reddish brown"),
                "dino_professor": (3, "Kate's baby triceratops, blue-grey"),
                "stilled_ferryman": (7, "Ferrymen at the citadel docks, Stilled, with cargo"),
                "kates_parents": (8, "Home for harvest in b30")}
# Ilse and Mara have no row: supporting_cast.md says they are never shown.

# Animals, machines and vehicles that are neither enemies nor people.
PROPS = [("stranded_seabird", 1, "The bird of b01, caught in the grey water, then flying"),
         ("sea_turtle", 1, "Lifts Caelen clear in b03 and waits in Spring Cave"),
         ("shell_bots", 1, "Bastian's shell-bots, running loose and at work"),
         ("skiff", 1, "Ellie's skiff on the water, 4 directions"),
         ("note_birds", 2, "The three glowing notes of the Parrot Chorus"),
         ("windrunner", 2, "The Windrunner from outside, plain and with the four cosmetic sails"),
         ("windrunner_lights", 2, "The windows and lanterns of the Windrunner, laid over her at night"),
         ("gear_wheel", 2, "A wheel of the Gear Hall that is also a floor, 16 steps of a full turn"),
         ("pub_crab", 2, "The grumpy crab in a bandit's hat, with note one on his back"),
         ("critters", 2, "Tessa's kitten, teacup bear and star, for scenes and the race"),
         ("tram", 2, "The trams of Brass Quay and Crownhaven, moving and stuck"),
         ("raptor_family", 3, "The three baby raptors at mischief: chewing, sitting, three moods of tail, eating"),
         ("raptor_mother", 3, "The mother of the baby raptors, large and real"),
         ("stick", 3, "The stick of the game of fetch, flying and lying"),
         ("basket_lift", 3, "The basket between Fernhollow and the Cloud Stair"),
         ("levis_rowboat", 4, "Levi's rowboat, b11"),
         ("hover_cart", 4, "Pim's hover-cart"),
         ("throne_pillar", 4, "The pillar of the throne room: whole, cracked, falling, caught and set down"),
         ("windrunner_prow", 4, "The storm prow, laid over the Windrunner in her berth"),
         ("post_box", 4, "The post box of a port, for Kate's letters home"),
         ("marmalade", 4, "Captain Isolde's cat, who is not her favorite"),
         ("core_relay", 4, "The Tide-Core Relay: its parts, half built, and running"),
         ("beacon", 4, "One of Varek's beacons: dark, burning red, and going out"),
         ("phonograph", 4, "The King's phonograph, still and playing"),
         ("purse", 4, "Corin's purse: thrown, and lying on the floor"),
         ("diving_bell", 5, "Brass diving bell: hanging open, closed with its lamp lit, and standing on the sea floor"),
         ("diving_bell_lights", 5, "What shines on the diving bell, laid over it: open, closed and deep"),
         ("zip_hook", 5, "The hook at the end of a zip-line: far, nearer and near"),
         ("bell_winch", 5, "The winch of the diving bell on its raft, still and turning"),
         ("iron_vow", 5, "Varek's flagship"),
         ("neon_bottle", 5, "A bottle with a message: under sand, and glowing in the colors of marigold, cocoa and tar"),
         ("sky_lantern", 5, "A paper lantern in the air: five festival colors, the blank one, and red"),
         ("gull", 5, "A gull in the way of a zip-line, far, nearer and near"),
         ("zip_rider", 5, "Tessa on a pulley, seen from behind: straight, leaning, grabbing the hook, bumped"),
         ("guide_birds", 5, "Seabirds that lead the lanterns, seen from below"),
         ("magma_gecko", 7, "Hiding, and asleep on a boot"),
         ("golden_memories", 7, "Three golden shapes, and the scenes they show"),
         ("magma_gate", 7, "A gate of the citadel, shut, cracked and broken")]

# Looks that are only seen in scenes without a battle.
NO_BATTLE = {"ellie_hollow", "champ_searching", "sophie_guard", "tessa_still", "jen_spent", "kate_quiet",
             "caelen_spirit", "corin_home", "levi_suitcases"}

# Animations and faces that belong to a scene later than the one their owner first appears in.
LATER = {"ellie": {"clutch_charm": 5, "run_and_hug": 8, "hollow": 7}, "champ": {"join_dog_pile": 2},
         "sophie": {"join_dog_pile": 2},
         "caelen": {"fade_to_gold": 6, "one_knee_landing": 8, "unafraid_smile": 6, "dazed": 8},
         "corin": {"take_vareks_hand": 5, "shadow_step": 6, "lower_blades": 7, "tear_out_relay": 8},
         "varek": {"hand_over_switch": 8, "drop_to_knees": 8, "fury": 8, "shaken": 8, "empty": 8}}

TITLE_ART = {"back": ("640x240", "Dawn over Verbena Cay"), "glints": ("640x424", "Sun on the water, 4 frames"),
             "skiff": ("72x66", "Ellie's skiff with Ellie and the dogs"),
             "windmill_sails": ("116x29", "Turning windmill sails, 4 frames")}

# Parts of a boss that act or are aimed at by themselves.
BOSS_PARTS = [("miniboss_magpie_awning", 2, "An awning the Magpie lands on: whole, about to be landed on, torn"),
              ("boss_crane_colossus_hook", 2, "The crane's hook: hanging, reaching, holding somebody, hurt"),
              ("boss_rootbound_idol_left_arm", 3, "The Idol's root arm nearer to the player: ready, striking, fallen, growing"),
              ("boss_rootbound_idol_right_arm", 3, "The Idol's root arm farther away, the same states"),
              ("boss_gloam_ray_shadow", 5, "The shadow of the Gloam Ray on whoever it will strike"),
              ("boss_crane_colossus_cargo", 2, "What the winch drops: crate, barrel and anchor, falling and broken")]

PICTURES = [("port_brass_in_sight", 1, "Port Brass from the sea, where the fog opens at the end of b05"),
            ("ship_deck", 2, "The Windrunner's deck, for camp scenes and voyages"),
            ("canopy_race", 2, "Roofs, harbor and sky behind the Great Canopy Race, repeats sideways"),
            ("sun_key_mural", 3, "The mural of the two hands and the two halves of the sun, from close by"),
            ("ignis_smudge", 3, "Mount Ignis as a smudge on the horizon, from the top step of the temple"),
            ("crownhaven_in_sight", 4, "Both cities and the Causeway from the sea, on arrival in b11"),
            ("open_water_night", 4, "The Night of Open Water, as the King tells it"),
            ("shoals_in_sight", 5, "The Starlight Shoals at dusk from the bow, on the fifth evening of b14"),
            ("marigold_pier", 5, "A boy alone on the pier of Brass Quay before dawn, as Corin tells it in b14"),
            ("lantern_night", 5, "Driftlight on Lantern Night, before and after the red light"),
            ("lantern_night_red", 5, "The same picture after the red light"),
            ("zip_ride", 5, "Towers, sea and sky far below a zip-line"),
            ("sky_path", 5, "The night sky over the Shoals into which Ellie draws a path"),
            ("pillar_of_light", 6, "Caelen holds the Tide-Lock open"),
            ("caldera", 8, "The Heart of the Caldera and the Tide-Engine"),
            ("ending_open_tide", 8, "Ending, hope 50 to 69"), ("ending_bright_tide", 8, "Ending, hope 70 to 89"),
            ("ending_brightest_tide", 8, "Ending, hope 90 or Echoes of the Tide-Lock done"),
            ("credits", 8, "Background for the credits")]

INTERFACE = [("logo", 0, "260x63", "Title lettering with the sun emblem", "assets/ui/logo.png"),
             ("font_tide", 0, "", "Pixel font drawn for this game", "assets/fonts/tide.png"),
             ("window", 0, "24x24", "Window frame, nine-patch", "assets/ui/window.png"),
             ("button", 0, "16x16", "Button, nine-patch", "assets/ui/button.png"),
             ("button_focus", 0, "16x16", "Focused button", "assets/ui/button_focus.png"),
             ("button_pressed", 0, "16x16", "Pressed button", "assets/ui/button_pressed.png"),
             ("divider", 0, "121x9", "Brass rule for title cards", "assets/ui/divider.png"),
             ("cursor", 1, "16x16", "Pointer for lists and battle targets", ""),
             ("dialogue_window", 1, "72x24", "Dialogue box, name tab and bust frame, three nine-patches", ""),
             ("touch_stick", 1, "128x64", "Floating stick, base and thumb", ""),
             ("touch_buttons", 1, "96x32", "Confirm, cancel and menu buttons for touch", ""),
             ("battle_gauges", 1, "48x30", "HP, MP and ATB gauges", ""),
             ("battle_shadow", 1, "96x24", "Shadows under fighters, three sizes", ""),
             ("emotes", 1, "144x16", "Speech bubbles for surprise, love and seven other moods", ""),
             ("save_slot", 1, "48x24", "Save slot, plain and chosen, two nine-patches", ""),
             ("hope_gauge", 1, "128x24", "Hope Gauge", ""),
             ("throw_mark", 3, "24x16", "Where the stick will land", ""),
             ("keypad", 4, "", "Keys and old-world symbols of the keypad in Glasswater", ""),
             ("air_gauge", 5, "", "Air left outside the diving bell", ""),
             ("sync_gauge", 2, "", "Sea-Sync prompt and gauge", ""),
             ("sea_chart", 2, "640x240", "Sea chart of the seven islands, revealed island by island", ""),
             ("sea_chart_islands", 2, "64x48", "Islands of the sea chart: hidden, known and chosen", ""),
             ("sea_chart_cays", 5, "", "The four treasure cays of the sea chart: known and chosen", ""),
             ("held_button", 6, "", "The held button of b20", ""),
             ("set_meter", 8, "", "Set meter of the final battle", "")]

WEATHER = {"weather_mist": (3, "Banks of mist, repeating both ways"), "weather_rain": (3, "Rain, repeating both ways"),
           "weather_splash": (3, "A drop on the ground"), "weather_sun": (3, "Shafts of sun through leaves"),
           "weather_cloud": (3, "Wisps of cloud at ankle height, three of them"),
           "dust_puff": (3, "A rude puff of dust from a floor plate"),
           "weather_petals": (4, "Petals of bougainvillea on the wind")}

SOUNDS = [(1, "menu_move menu_confirm menu_cancel menu_error text_tick save_bell door chest_open item_get "
              "level_up step_sand step_grass step_stone step_wood step_water hit_light hit_heavy hit_critical "
              "miss heal revive defeat_enemy flee champ_bark champ_sniff champ_whine sophie_bark sophie_growl "
              "sophie_huff dogs_snore water_splash water_drip surf wind windmill bell_harbor static_hum "
              "core_wake"),
          (2, "step_metal gears winch neon_buzz coin sea_sync sails bells tram ship_horn lever valve water_level "
              "kitten parrot note_1 note_2 note_3 awning_bounce awning_tear parcel stamp crane_hook cargo cheer "
              "race_tick fountain vault"),
          (3, "rain frogs kids_cheer dino_roar vines dust_puff water_wheel mirror_turn light_beam pod_open "
              "basket_lift raptor munch throw idol_palm kazoo crickets"),
          (4, "glass_hum shutter vault_door beacon_hum pillar_fall stone_lift decode key_press key_sigh old_lift "
              "purse_step purse_fall speech shanty_far lapping applause meow alarm thruster"),
          (5, "diving_bell lantern_rise varek_null relay vent_breath air_low air_gone zip_ride zip_hook gull beam_out "
              "kettle wind_chimes static_wall candle ray_song red_lantern"),
          (6, "thunder lock_groan catwalk hold_breath"),
          (7, "ash_wind lava anvil magma_gate"),
          (8, "engine voices key_release watch_ticking")]


def milestones() -> dict[str, int]:
    """Id to milestone, from the checklists of docs/PROGRESS.md."""
    out: dict[str, int] = {}
    current = 0
    for line in (ROOT / "docs/PROGRESS.md").read_text(encoding="utf-8").splitlines():
        if found := re.match(r"## Milestone (\d+)", line):
            current = int(found.group(1))
        elif current and line.startswith("- ["):
            for name in re.findall(r"`([^`]+)`", line):
                out[name] = current
    return out


def rows() -> list[dict[str, object]]:
    data = json.loads((ROOT / "tools/data/content.json").read_text(encoding="utf-8"))
    when = milestones()
    out: list[dict[str, object]] = []

    def add(asset: str, kind: str, file: str, size: str, milestone: int, what: str) -> None:
        out.append({"asset_id": asset, "kind": kind, "file": file, "size": size, "milestone": milestone, "what": what})

    # Icons for the launcher, then interface art and the story pictures.
    add("app_icon", "app_icon", "assets/icons/icon_192.png", "192x192", 0, "Launcher icon")
    for layer in ("foreground", "background", "monochrome"):
        add(f"app_icon_{layer}", "app_icon", f"assets/icons/adaptive_{layer}.png", "432x432", 0,
            f"Adaptive launcher icon, {layer}")
    for name, milestone, size, what, file in INTERFACE:
        add(f"ui_{name}", "interface", file or f"assets/ui/{name}.png", size, milestone, what)
    for name, (size, what) in TITLE_ART.items():
        add(f"pic_title_{name}", "picture", f"assets/story/title/{name}.png", size, 0, what)
    for name, milestone, what in PICTURES:
        add(f"pic_{name}", "picture", f"assets/story/{name}.png", "640x240", milestone, what)
    for name in ELEMENTS:
        add(f"icon_element_{name}", "icon", f"assets/icons/elements/{name}.png", "12x12", 1, f"Element: {name}")
    for name in STATUSES:
        add(f"icon_status_{name}", "icon", f"assets/icons/statuses/{name}.png", "12x12", 1, f"Status: {name}")
    for name, what in (("boost", "Something is stronger for a while"), ("drop", "Something is weaker for a while")):
        add(f"icon_status_{name}", "icon", f"assets/icons/statuses/{name}.png", "12x12", 2, what)
    for kind in ("items", "gear", "key_items"):
        for thing in data[kind]:
            add(f"icon_{thing['id']}", "icon", f"assets/icons/{kind}/{thing['id']}.png", "16x16", when[thing["id"]],
                thing["display_name"])

    # The cast.
    for who in data["characters"]:
        name, folder = who["id"], f"assets/characters/{who['id']}"
        field, battle = TALL.get(name, ("24x24", "32x32") if name in DOGS else ("16x24", "32x48"))
        # Kneeling and jumping need 8 pixels more than standing.
        special = "x".join(str(int(side) + 8) for side in field.split("x"))
        for look in who["appearances"]:
            what = f"{who['display_name']}, {look['used']}".replace("`", "").replace("**", "")
            add(f"field_{look['id']}", "field_sprite", f"{folder}/field_{look['id']}.png", field, when[look["id"]],
                f"{what}: {FIELD}")
            if look["id"] not in NO_BATTLE:
                add(f"battle_{look['id']}", "battle_sprite", f"{folder}/battle_{look['id']}.png", battle,
                    when[look["id"]], f"{what}: {BATTLE}")
        later = LATER.get(name, {})
        if unknown := set(later) - set(who["special_animations"]) - set(who["expressions"]):
            sys.exit(f"{name} has no animation or face called {', '.join(sorted(unknown))}")
        add(f"anim_{name}", "battle_sprite", f"{folder}/special.png", special, when[name],
            "Special animations: " + ", ".join(x for x in who["special_animations"] if x not in later))
        for move in who["special_animations"]:
            if move in later:
                add(f"anim_{name}_{move}", "battle_sprite", f"{folder}/special_{move}.png", special, later[move],
                    f"Special animation: {move}")
        # The portrait shows Corin after the betrayal, so his faces are drawn twice.
        looks = [("", when[name], f"from portraits/{who['portrait']}")]
        if name == "corin":
            looks = [("", when[name], "from portraits/Corin.jpeg with the changes of corin_harbor"),
                     ("bound_arc_", when["corin_bound_arc"], "from portraits/Corin.jpeg as drawn")]
        for prefix, milestone, source in looks:
            for face in who["expressions"]:
                add(f"bust_{name}_{prefix}{face}", "bust", f"{folder}/bust_{prefix}{face}.png", "64x64",
                    later.get(face, milestone), f"{who['display_name']}, {face.replace('_', ' ')}, {source}")
            add(f"status_{name}_{prefix}".rstrip("_"), "status_art", f"{folder}/status_{prefix}".rstrip("_") + ".png",
                "96x128", milestone, f"Status screen picture {source}")
    for person in data["npcs"]:
        add(f"npc_sprite_{person['id'].removeprefix('npc_')}", "villager", f"assets/people/{person['id']}.png",
            WIDE_PEOPLE.get(person["id"], "16x24"), when[person["id"]], f"{person['display_name']}, {person['spots'][0]['role']}: {VILLAGER}")
    for name, (milestone, what) in SCENE_PEOPLE.items():
        add(f"npc_sprite_{name}", "villager", f"assets/people/{name}.png", WIDE_PEOPLE.get(name, "16x24"), milestone, what)

    for name, milestone, what in PROPS:
        add(f"prop_{name}", "field_sprite", f"assets/props/{name}.png", "", milestone, what)

    # Enemies, and one effect for each one's own ability.
    for enemy in data["enemies"]:
        name, boss = enemy["id"], enemy["role"] == "boss"
        if name.startswith("boss_corin") or name.startswith("scripted_varek"):
            continue  # They fight in their own battle sprites.
        what = f"{enemy['display_name']}: idle, attack, hurt, defeat"
        if enemy["phases"]:
            what += f", and each of its {len(enemy['phases'])} phases"
        add(f"battle_{name}", "boss_sprite" if boss else "enemy_sprite", f"assets/enemies/{name}.png",
            "96 to 160 wide" if boss else "32x32 to 90x71", when[name], what)
        add(f"field_{name}", "enemy_sprite", f"assets/enemies/field_{name}.png",
            "48x48" if boss else "24x24", when[name],
            f"{enemy['display_name']} standing on the map")
        if enemy["ability_name"]:
            add(f"fx_{name}", "effect", f"assets/effects/{name}.png", "", when[name],
                f"{enemy['display_name']}: {enemy['ability_name']}")
        elif boss:
            add(f"fx_{name}", "effect", f"assets/effects/{name}.png", "", when[name],
                f"{enemy['display_name']}: the attacks its document describes")

    for name, milestone, what in BOSS_PARTS:
        add(f"battle_{name}", "enemy_sprite", f"assets/enemies/{name}.png", "", milestone, what)

    # Places.
    for island in data["islands"]:
        name = island["id"]
        add(f"tiles_{name}", "tileset", f"assets/tiles/{name}.png", "16x16", when[name],
            f"{island['display_name']} outdoors, animated water and lights; normal, drained and cured")
        add(f"tiles_{name}_interior", "tileset", f"assets/tiles/{name}_interior.png", "16x16", when[name],
            f"Rooms on {island['display_name']}; normal, drained and cured")
    for town in data["settlements"]:
        add(f"tiles_{town['id']}", "tileset", f"assets/tiles/{town['id']}.png", "16x16", when[town["id"]],
            f"Buildings, signs and props of {town['display_name']}, for each of its story states")
    for site in data["sites"]:
        milestone = 8 if site["id"] == "caldera_heart" else next(i for i, v in enumerate(data["islands"], 1)
                                                                 if v["id"] == site["island"])
        add(f"tiles_{site['id']}", "tileset", f"assets/tiles/{site['id']}.png", "16x16", milestone,
            f"{site['display_name']}; drained and cured")
    add("tiles_driftlight_lanterns", "tileset", "assets/tiles/driftlight_lanterns.png", "16x16", 5,
        "The lanterns of Driftlight and their light: weak, festive, red and taken in")
    add("tiles_windrunner", "tileset", "assets/tiles/windrunner.png", "16x16", 2, "The Windrunner, deck and cabin")
    add("tiles_crownhaven_causeway", "tileset", "assets/tiles/crownhaven_causeway.png", "16x16", 4,
        "The Causeway between the two cities: road, trams, pillar and hatch, for each of its story states")
    add("tiles_glasswater_interior", "tileset", "assets/tiles/glasswater_interior.png", "16x16", 4,
        "Rooms of Glasswater: study, inn, test vault and empty workshop")
    add("tiles_canopy_race", "tileset", "assets/tiles/canopy_race.png", "16x16", 2,
        "Roofs, awnings and parcels of the Great Canopy Race, seen from the side")
    add("tiles_treasure_cays", "tileset", "assets/tiles/treasure_cays.png", "16x16", 5, "The four treasure cays")

    # Battle backgrounds: every map where a battle can start.
    maps = {place["id"]: place for place in data["maps"]}
    fights = {encounter["map"] for encounter in data["encounters"]}
    fights |= {step["map"] for quest in data["quests"] for step in quest["steps"] if step["battles"]}
    fights |= {name for name, place in maps.items() if place["kind"] == "boss room"}
    fights |= {"map_brass_quay_terraces", "map_driftlight_long_dock", "map_citadel_bridges"}  # Magpie, Varek, wyrm.
    for name, place in maps.items():
        if name in fights:
            add(f"bg_{name.removeprefix('map_')}", "battle_background", f"assets/backgrounds/{name.removeprefix('map_')}.png",
                "640x240", when[name],
                f"Battle background: {place['display_name']}" + (", from the ship's deck" if place["kind"] == "sea" else ""))

    # Effects.
    for ability in data["abilities"]:
        if ability["kind"] != "passive":
            add(f"fx_{ability['id']}", "effect", f"assets/effects/{ability['id']}.png", "", when[ability["id"]],
                f"{ability['display_name']} ({ability['element']} {ability['kind']})")
    for sync in data["sea_syncs"]:
        add(f"fx_{sync['id']}", "effect", f"assets/effects/{sync['id']}.png", "", when[sync["id"]],
            f"Sea-Sync: {sync['display_name']}")
    for name in STATUSES:
        add(f"fx_status_{name}", "effect", f"assets/effects/status_{name}.png", "", 1, f"Status shown on a fighter: {name}")
    for name, (milestone, what) in WEATHER.items():
        add(f"fx_{name}", "effect", f"assets/effects/{name}.png", "", milestone, what)
    add("fx_static_tide", "effect", "assets/effects/static_tide.png", "", 1, "The Static Tide creeping over land and sea")
    add("fx_static_wall", "effect", "assets/effects/static_wall.png", "", 5, "The wall of Static behind which Varek and Corin are gone")
    for core in data["cores"]:
        add(f"fx_{core['id']}", "effect", f"assets/effects/{core['id']}.png", "", when[core["id"]],
            f"The core of {core['place'].replace('_', ' ')} wakes")
    add("fx_sun_key", "effect", "assets/effects/sun_key.png", "", 8, "The Sun-Key is made whole and let go")

    # Music and sound.
    for name, milestone in when.items():
        if name.startswith("mus_"):
            add(name, "music", f"assets/music/{name}.ogg", "", milestone,
                f"Theme of {name.removeprefix('mus_theme_')}" if "_theme_" in name else name.removeprefix("mus_").replace("_", " "))
    for milestone, names in SOUNDS:
        for name in names.split():
            add(f"sfx_{name}", "sound", f"assets/sounds/{name}.ogg", "", milestone, name.replace("_", " "))
    for group, names in (("element", ELEMENTS), ("status", STATUSES)):
        for name in names:
            add(f"sfx_{group}_{name}", "sound", f"assets/sounds/{group}_{name}.ogg", "", 1, f"{group.capitalize()}: {name}")
    return out


def render() -> str:
    kept: dict[str, dict[str, str]] = {}
    if MANIFEST.exists():
        with MANIFEST.open(encoding="utf-8", newline="") as file:
            kept = {row["asset_id"]: row for row in csv.DictReader(file)}
    made = rows()
    ids = [str(row["asset_id"]) for row in made]
    if len(set(ids)) != len(ids):
        sys.exit("Listed twice: " + ", ".join(sorted({name for name in ids if ids.count(name) > 1})))
    if lost := [name for name in kept if name not in set(ids) and kept[name]["state"] != "todo"]:
        sys.exit("Already made, but no longer in the design: " + ", ".join(lost))
    for row in made:
        old = kept.get(str(row["asset_id"]), {})
        row["state"] = old.get("state", "todo")
        row["notes"] = old.get("notes", "")
    made.sort(key=lambda row: int(str(row["milestone"])))
    text = io.StringIO()
    writer = csv.DictWriter(text, COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(made)
    return text.getvalue()


if __name__ == "__main__":
    new = render()
    if "--check" in sys.argv:
        if not MANIFEST.exists() or MANIFEST.read_text(encoding="utf-8") != new:
            sys.exit("docs/ASSETS.csv is out of date. Run tools/assets/make_manifest.py.")
        print("docs/ASSETS.csv is up to date")
    else:
        MANIFEST.write_text(new, encoding="utf-8")
        print(f"{new.count(chr(10)) - 1} assets listed")
