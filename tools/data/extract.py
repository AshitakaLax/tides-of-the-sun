"""Turns the design documents into tools/data/content.json.

    python3 tools/data/extract.py            write content.json
    python3 tools/data/extract.py --check    fail if content.json is out of date

Every cell is parsed strictly: a value this script does not understand stops it, so a
number is never guessed. Prose that no script should interpret (boss behavior, special
effects) is copied as text, and the milestone that builds it writes the resource by hand.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import design_docs as dd

OUT = Path(__file__).with_name("content.json")

ISLANDS = ["verbena_cay", "port_brass", "mistwood_isle", "crownhaven_atoll",
           "starlight_shoals", "obsidian_channel", "mount_ignis"]
SETTLEMENTS = ["lantern_cove", "windmill_rise", "brass_quay", "gullrest", "fernhollow",
               "high_ceiba", "kingsreach", "glasswater", "driftlight", "skein",
               "last_light_rock", "cinder_landing", "ashmere"]
CHARACTERS = ["ellie", "champ", "sophie", "caelen", "tessa", "corin", "kate", "levi", "jen", "varek"]
STATS = ["max_hp", "max_mp", "strength", "magic", "defense", "resistance", "speed"]
ELEMENTS = ["physical", "nature", "water", "wind", "fire", "light", "time", "static"]
STATUSES = ["stun", "slow", "haste", "regen", "shielded", "guard_break", "blind", "sleep", "bound"]

# "from beat" labels that progression.md section 3 does not list. Each is explained in
# docs/DECISIONS.md. The pair is (flag that starts the state, flag that ends it).
EXTRA_STATE_KEYS = {
    "b07": ("corin_joined", ""),
    "before b08": ("", "core_port_brass_lent"),
    "b10 start": ("kate_joined", ""),
    "b10": ("core_mistwood_lent", ""),
    "b12": ("core_crownhaven_lent", ""),
    "after b12": ("core_crownhaven_lent", ""),
    "b16": ("varek_met", "corin_left"),
    "b19 to b29": ("point_of_no_return", "world_awake"),
    "b23 to b25": ("ashmere_seen", "corin_turned_back"),
}

ID = r"[a-z][a-z0-9_]*"


class Bad(ValueError):
    pass


def need(pattern: str, text: str, where: str) -> re.Match:
    m = re.fullmatch(pattern, text)
    if not m:
        raise Bad(f"{where}: cannot read {text!r}")
    return m


def split_top(text: str) -> list[str]:
    """Splits on commas that are outside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return [p for p in parts + [cur.strip()] if p]


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower().replace("'", "")).strip("_")


def elements(cell: str, where: str) -> list[str]:
    if cell in ("none", "changes each phase"):
        return []
    out = [e.strip() for e in cell.split(",")]
    for e in out:
        if e not in ELEMENTS:
            raise Bad(f"{where}: unknown element {e!r}")
    return out


def stack(cell: str, where: str) -> dict:
    """`it_mango x3`, `copper_band`, `80 marks` or `nothing`."""
    if m := re.fullmatch(r"(\d+) marks?", cell):
        return {"item": "", "count": 0, "marks": int(m[1])}
    if cell == "nothing":
        return {"item": "", "count": 0, "marks": 0}
    m = need(rf"({ID})(?: x(\d+))?", cell, where)
    return {"item": m[1], "count": int(m[2] or 1), "marks": 0}


def gear_effect(text: str, where: str) -> dict:
    """Splits a gear bonus into numbers. What no rule below matches is kept as `special`."""
    out = {"bonus": {}, "resist": {}, "immune": [], "evasion": 0, "healing": 0,
           "mp_regen": 0, "teaches": "", "special": ""}
    for part in re.split(r"[,;]\s*", text):
        if m := re.fullmatch(rf"({'|'.join(STATS)}) \+(\d+)", part):
            out["bonus"][m[1]] = int(m[2])
        elif m := re.fullmatch(r"all stats \+(\d+)", part):
            out["bonus"] = {s: int(m[1]) for s in STATS}
        elif m := re.fullmatch(r"(\w+) damage(?: taken)? -(\d+)%", part):
            out["resist"][elements(m[1].lower(), where)[0]] = int(m[2])
        elif m := re.fullmatch(r"immune to (\w+)", part):
            out["immune"].append(m[1])
        elif m := re.fullmatch(r"evasion \+(\d+)%", part):
            out["evasion"] = int(m[1])
        elif m := re.fullmatch(r"healing \+(\d+)%", part):
            out["healing"] = int(m[1])
        elif m := re.fullmatch(r"Restores (\d+)% MP each turn", part):
            out["mp_regen"] = int(m[1])
        elif m := re.fullmatch(rf"teaches ({ID})", part):
            out["teaches"] = m[1]
        else:
            out["special"] = text
    return out


def item_effect(text: str, where: str) -> dict:
    out = {"target": "one_ally", "heal_hp": 0, "heal_mp": 0, "full_restore": False,
           "revive_percent": 0, "cures": [], "ward_element": "", "ward_percent": 0, "escape": False}
    if m := re.fullmatch(r"heals (one ally|all allies) (\d+) HP", text):
        out["target"] = m[1].replace(" ", "_")
        out["heal_hp"] = int(m[2])
    elif m := re.fullmatch(r"restores (\d+) MP to one ally", text):
        out["heal_mp"] = int(m[1])
    elif text == "restores one ally's HP and MP completely":
        out["full_restore"] = True
    elif m := re.fullmatch(r"cures ([\w, ]+)", text):
        out["cures"] = re.split(r", | and ", m[1])
        for s in out["cures"]:
            if s not in STATUSES:
                raise Bad(f"{where}: unknown status {s!r}")
    elif m := re.fullmatch(r"revives one fallen ally at (\d+)% HP", text):
        out["revive_percent"] = int(m[1])
    elif m := re.fullmatch(r"one ally takes (\d+)% less (\w+) damage for one battle", text):
        out["ward_percent"], out["ward_element"] = int(m[1]), elements(m[2], where)[0]
    elif text == "escape any battle that is not a boss":
        out["target"], out["escape"] = "party", True
    else:
        raise Bad(f"{where}: cannot read item effect {text!r}")
    return out


def enemy_groups(text: str, where: str) -> list[dict]:
    out = []
    for part in split_top(text):
        m = need(r"((?:en|miniboss|boss)_\w+) x(\d+)", part, where)
        out.append({"enemy": m[1], "count": int(m[2])})
    return out


WORDS = {"a": 1, "the": 1, "one": 1, "two": 2, "three": 3, "four": 4}


def step_battles(text: str, where: str) -> list[dict]:
    """The battles in a quest step. The documents write them in these ways:

    `Battle: en_a x2, en_b x2, all scaled to level 21.`   one battle
    `Two en_a and one en_b were nesting behind it.`       one battle
    `the en_a entry at level 23 ..., and two en_b`        one battle, en_a at another level
    `Three battles: en_a x2, en_b x1.`                    the same battle three times
    `Two battles: en_a x2 and en_b x2.`                   one battle for each enemy
    """
    groups = []
    for m in re.finditer(r"(?:(\w+) )?(en_\w+)(?: x(\d+))?(?: entry at level (\d+))?", text):
        count = int(m[3]) if m[3] else WORDS.get((m[1] or "").lower(), 0)
        if not count:
            raise Bad(f"{where}: how many {m[2]} are in this battle?")
        groups.append({"enemy": m[2], "count": count, "level": int(m[4] or 0)})
    if not groups:
        return []
    if m := re.search(r"all scaled to level (\d+)", text):
        for g in groups:
            g["level"] = int(m[1])
    times = re.search(r"(\w+) battles: ([^.]+)", text)
    if not times:
        return [{"groups": groups}]
    n = WORDS[times[1].lower()]
    if " and " in times[2]:
        if n != len(groups):
            raise Bad(f"{where}: {n} battles, but {len(groups)} enemies")
        return [{"groups": [g]} for g in groups]
    return [{"groups": groups} for _ in range(n)]


def helpers(how: str) -> list[str]:
    """Party members a chest cannot be opened without, by the ways the documents say so."""
    names = "|".join(c.capitalize() for c in CHARACTERS if c != "varek")
    acts = "smells|clears|asks|decodes|finds his own|has to be lifted"
    found = re.findall(rf"\b({names}) (?:{acts})|(?:, |by )({names})(?: only)?$|"
                       rf"\b({names})'s lost ship.* asks to carry it", how)
    return list(dict.fromkeys("".join(names).lower() for names in found))


class Extractor:
    def __init__(self) -> None:
        self.docs = dd.load_all()
        self.canon = self.docs["canon"]
        self.prog = self.docs["progression"]
        self.registry = self.docs["character:01_ability_and_gear_registry"]
        self.state_flags: dict[str, tuple[str, str]] = {}
        self.out: dict = {}

    # ---- story ----------------------------------------------------------------

    def beats(self) -> list[dict]:
        titles = dict(re.findall(r"^### (b\d\d)\. (.+)$", self.canon.text, re.M))
        acts, act = {}, 0
        for line in self.canon.text.split("\n"):
            if line.startswith("## Act "):
                act += 1
            elif m := re.match(r"### (b\d\d)\.", line):
                acts[m[1]] = act
        out = []
        for _, b in self.canon.yaml_blocks:
            if "side_quests" in b:
                continue
            boss = b.get("boss", "none")
            out.append({
                "id": b["id"], "title": titles[b["id"]], "act": acts[b["id"]], "place": b["place"],
                "party": b["party"], "must_be_active": b.get("must_be_active", []),
                "needs": b["needs"], "sets": b["sets"],
                "items_gained": b["items_gained"], "items_lost": b.get("items_lost", []),
                "boss": "" if boss == "none" else boss,
                "optional_encounter": b.get("optional_encounter", ""),
                "teaches": b.get("teaches", ""), "playable": b.get("playable", ""),
                "objective": b["objective"], "source": self.canon.rel,
            })
        return out

    def state_key(self, label: str, where: str) -> tuple[str, str]:
        if m := re.fullmatch(r"after (sq_\w+)", label):
            return m[1] + "_done", ""
        if label in self.state_flags:
            return self.state_flags[label]
        raise Bad(f"{where}: no flag for state {label!r}")

    def quests(self) -> list[dict]:
        canon = next(b["side_quests"] for _, b in self.canon.yaml_blocks if "side_quests" in b)
        canon = {q["id"]: q for q in canon}
        registry = {r["id"]: r for r in self.docs["location_registry"].table("Side quests", "id").rows}
        table = {r["quest_id"]: r for r in self.prog.table("8.", "quest_id").rows}
        out = []
        for qid, c in canon.items():
            reg, row = registry[qid], table[qid]
            doc = self.docs[reg["settlement_id"]]
            where = f"{doc.rel} {qid}"
            fields = {r["field"]: r["value"] for r in doc.table("9.", "field", qid).rows}
            opens, closes = (p.strip() for p in fields["opens / closes"].split(" / "))
            party = [] if fields["needs in party"] == "none" else \
                [p.split()[0] for p in re.split(r", |; ", fields["needs in party"])]
            hope = int(need(r"(\d+) points", fields["Hope Gauge"], where)[1])
            # The same facts are written in up to four places. They have to agree.
            if hope != c["hope"] or hope != int(row["hope"]):
                raise Bad(f"{where}: Hope Gauge points differ between documents")
            if c["closes_at"] != closes or row["closes"] != closes:
                raise Bad(f"{where}: closing beat differs between documents")
            if [p for p in party if p != "corin"] != c["needs_party"]:
                raise Bad(f"{where}: party differs from the canon")
            if row["reward"] != fields["reward"] or row["island"] != reg["island_id"]:
                raise Bad(f"{where}: progression.md differs from the settlement document")
            # The Starlight quests say "b15". The canon says `opens_after: b15`, and
            # progression.md section 3 puts the side quests at "b15 end".
            open_flag = self.state_key("b15 end" if opens == "b15" else opens, where)[0]
            rewards = []
            marks = 0
            notes = []
            for part in re.split(r"[,;] ", fields["reward"]):
                if m := re.fullmatch(r"(\d+) marks", part):
                    marks = int(m[1])
                elif re.fullmatch(r"[a-z]+(_[a-z]+)+", part):
                    rewards.append(part)
                else:
                    notes.append(part)
            steps = []
            for s in doc.table("9.", "step", qid).rows:
                steps.append({"map": s["map_id"], "text": s["what the player does"],
                              "done_when": s["done when"],
                              "battles": step_battles(s["what the player does"], f"{where} step {s['step']}")})
            giver = need(rf"({ID})(?:, .+)?", fields["giver"], where)[1]
            out.append({
                "id": qid, "display_name": reg["name"], "island": reg["island_id"],
                "settlement": reg["settlement_id"], "giver": giver,
                "opens_flag": open_flag, "closes_flag": self.state_key(closes + (" end" if closes == "b18" else ""), where)[0],
                "needs_party": c["needs_party"], "hope": hope,
                "recommended_level": int(fields["recommended level"]),
                "reward_items": rewards, "reward_marks": marks, "reward_notes": notes,
                "steps": steps, "done_flag": qid + "_done", "source": doc.rel,
            })
        return out

    def flags(self, beats: list[dict], quests: list[dict]) -> list[dict]:
        out = [{"id": f, "set_by": b["id"]} for b in beats for f in b["sets"]]
        out += [{"id": q["done_flag"], "set_by": q["id"]} for q in quests]
        return out

    # ---- characters -----------------------------------------------------------

    def characters(self) -> tuple[list[dict], list[dict]]:
        people, abilities = [], []
        for cid in CHARACTERS:
            doc = self.docs["character:" + cid]
            y = next(b for s, b in doc.yaml_blocks if s.startswith("12."))
            looks = [{"id": r["Version"], "used": r["Used"], "change": r["Change"]}
                     for t in doc.tables_with("2.", "Version") for r in t.rows]
            base = y["base_stats"] or {s: 0 for s in STATS}
            growth = y["growth_per_level"] or {s: 0 for s in STATS}
            people.append({
                "id": cid, "display_name": y["display_name"], "role": y["role"], "kind": y["kind"],
                "age": y["age"], "home": y["home"] or "", "portrait": y["portrait"],
                "join_beat": y["join_beat"] or "", "join_level": y["join_level"] or 0,
                "leave_beat": y["leave_beat"] or "", "return_beat": y["return_beat"] or "",
                "kindled_by": y["kindled_by"] or "",
                "base_stats": {s: base[s] for s in STATS},
                "growth": {s: float(growth[s]) for s in STATS},
                "weak_to": y["weak_to"], "resists": y["resists"],
                "weapon_tag": y["weapon_tag"] or "", "armor_tag": y["armor_tag"] or "",
                "starting_gear": y["starting_gear"], "quest_gear": y["quest_gear"],
                "abilities": [a["id"] for a in y["abilities"]], "sea_syncs": y["sea_syncs"],
                "expressions": y["expressions"], "special_animations": y["special_animations"],
                "appearances": looks, "palette": y["palette"],
                "music_theme": y["music_theme"]["id"], "boss_fights": [f["id"] for f in y["boss_fights"]],
                "source": doc.rel,
            })
            reg = {r["id"]: r for r in self.registry.table(f"`{cid}`", "id").rows}
            for a in y["abilities"]:
                learn = {"level": f"level {a['learn_value']}", "quest": f"quest {a['learn_value']}"}.get(
                    a["learn_type"], a["learn_type"])
                row = reg.pop(a["id"])
                if [row["Name"], row["Learn"], row["MP"], row["Target"], row["Element"], row["Kind"], row["Power"], row["Effect"]] \
                        != [a["name"], learn, str(a["mp"]), a["target"], a["element"], a["kind"], str(a["power"]), a["effect"]]:
                    raise Bad(f"{doc.rel}: ability {a['id']} differs from the registry")
                elements(a["element"], a["id"])
                abilities.append({
                    "id": a["id"], "display_name": a["name"], "owner": cid, "learn_type": a["learn_type"],
                    "learn_level": a["learn_value"] if a["learn_type"] == "level" else 0,
                    "learn_quest": a["learn_value"] if a["learn_type"] == "quest" else "",
                    "learn_beat": next(iter(re.findall(r"^Learned in (b\d\d)\.", a["effect"])), ""),
                    "mp": a["mp"], "target": a["target"], "element": a["element"], "kind": a["kind"],
                    "power": a["power"], "effect_text": a["effect"], "source": doc.rel,
                })
            if reg:
                raise Bad(f"{self.registry.rel}: {sorted(reg)} missing from {doc.rel}")
        return people, abilities

    def sea_syncs(self) -> list[dict]:
        out = []
        for r in self.registry.table("Sea-Syncs", "Partners").rows:
            where = f"{self.registry.rel} {r['id']}"
            m = need(rf"(?:level (\d+)|quest ({ID}))(?:; (.+))?", r["Unlock"], where)
            note = m[3] or ""
            beat = re.search(r"b\d\d", note)
            out.append({
                "id": r["id"], "display_name": r["Name"], "partners": split_top(r["Partners"]),
                "unlock_level": int(m[1] or 0), "unlock_quest": m[2] or "",
                "usable_from_beat": beat[0] if beat and "usable from" in note else "",
                "gone_after_beat": beat[0] if beat and "gone" in note else "",
                "target": r["Target"], "power": int(r["Power"]), "mp_percent_each": 25,
                "effect_text": r["Effect"], "source": self.registry.rel,
            })
        if "25% of their maximum MP" not in self.registry.text:
            raise Bad("Sea-Sync cost changed in the registry")
        return out

    # ---- things ---------------------------------------------------------------

    def gear(self) -> tuple[list[dict], list[dict]]:
        gear, keys = [], []
        for r in self.registry.table("Personal gear", "Bonus").rows:
            gear.append({"id": r["id"], "display_name": r["Name"], "slot": r["Slot"], "tag": r["Tag"],
                         "wearers": [r["Character"]], "not_for": [], "price": 0, "found": r["Found"],
                         **gear_effect(r["Bonus"], r["id"]), "effect_text": r["Bonus"],
                         "source": self.registry.rel})
        for r in self.prog.table("7.", "gear_id").rows:
            price = 0 if r["price"] == "not sold" else int(r["price"])
            gear.append({"id": r["gear_id"], "display_name": r["name"], "slot": r["slot"], "tag": r["tag"],
                         "wearers": [], "not_for": [], "price": price, "found": r["first found"],
                         **gear_effect(r["bonus"], r["gear_id"]), "effect_text": r["bonus"],
                         "source": self.prog.rel})
        for r in self.registry.table("Quest rewards", "Effect").rows:
            if r["Slot"] == "key_item":
                keys.append({"id": r["id"], "display_name": r["Name"], "description": r["Effect"],
                             "source": self.registry.rel})
                continue
            wearers, not_for = [r["For"]], []
            if r["For"].startswith("anyone"):
                wearers = []
                not_for = ["champ", "sophie"] if r["For"] == "anyone but the dogs" else []
            gear.append({"id": r["id"], "display_name": r["Name"], "slot": r["Slot"], "tag": "any",
                         "wearers": wearers, "not_for": not_for, "price": 0, "found": r["Quest"],
                         **gear_effect(r["Effect"], r["id"]), "effect_text": r["Effect"],
                         "source": self.registry.rel})
        return gear, keys

    def key_items(self, from_quests: list[dict]) -> list[dict]:
        out = []
        for r in self.canon.table("1.8", "item").rows:
            out.append({"id": r["id"], "display_name": r["item"], "description": r["facts"], "source": self.canon.rel})
        for r in self.canon.table("1.7", "core id").rows:
            out.append({"id": r["core id"], "display_name": re.sub(r" \(.*\)", "", r["name"]),
                        "description": "", "source": self.canon.rel})
        out += from_quests
        m = re.search(r"The (Tide-Core Shard) from `sq_sunken_lighthouse` is (.+?)\n", self.canon.text)
        out.append({"id": "tide_core_shard", "display_name": m[1], "description": m[2], "source": self.canon.rel})
        return out

    def items(self) -> list[dict]:
        out = []
        for r in self.prog.table("6.", "item_id").rows:
            price = 0 if r["price"] == "not sold" else int(r["price"])
            out.append({"id": r["item_id"], "display_name": r["name"], "price": price,
                        **item_effect(r["effect"], r["item_id"]), "effect_text": r["effect"],
                        "source": self.prog.rel})
        return out

    # ---- places ---------------------------------------------------------------

    def cores(self) -> list[dict]:
        out = []
        for r in self.canon.table("1.7", "core id").rows:
            out.append({"id": r["core id"], "lent_by": r["lent by (First Voice)"],
                        "boss": re.search(r"boss_\w+", r["guardian boss id"])[0],
                        "place": re.search(ID, r["where"].replace("`", ""))[0]})
        return out

    def islands(self) -> list[dict]:
        out = []
        for iid in ISLANDS:
            doc = self.docs[iid]
            m = doc.meta
            out.append({
                "id": iid, "display_name": m["name"], "order": m["order"], "act": m["act"],
                "beats": m["beats"], "level_in": m["level_in"], "level_out": m["level_out"],
                "settlements": m["settlements"], "dungeons": [d.strip() for d in m["dungeon"].split(",")],
                "boss": m["boss"], "core": "" if m["core"] == "none" else m["core"],
                "side_quests": m["side_quests"], "music": m["music"],
                "palette": {slug(r["use"]): r["hex"] for r in doc.table("4.", "hex").rows},
                "source": doc.rel,
            })
        return out

    def settlements(self) -> list[dict]:
        out = []
        for sid in SETTLEMENTS:
            doc = self.docs[sid]
            m = doc.meta
            look = [t for t in doc.tables_with("3.", "hex")]
            states = []
            for r in doc.table("7.", "from beat").rows:
                start, end = self.state_key(r["from beat"], doc.rel)
                states.append({"label": r["from beat"], "state": r["state"], "from_flag": start,
                               "until_flag": end, "visible_change": r["visible change"]})
            inn = {"inn_name": "", "inn_price": 0, "inn_free_after": "", "inn_free_from": ""}
            notes = {}
            for r in doc.table("6.", "service").rows:
                notes[r["service"]] = r["detail"]
                if r["service"] == "inn":
                    if im := re.match(r"(.+?), (\d+) marks", r["detail"]):
                        inn["inn_name"], inn["inn_price"] = im[1], int(im[2])
                    elif not re.search(r"\bfree\b", r["detail"]):
                        raise Bad(f"{doc.rel}: cannot read the inn price")
                    if im := re.search(r"Free for good after (sq_\w+)", r["detail"]):
                        inn["inn_free_after"] = im[1] + "_done"
                        # The reward itself says from when: "free inn at ... for good (from b05)".
                        reward = next(r["reward"] for r in self.prog.table("8.", "quest_id").rows
                                      if r["quest_id"] == im[1])
                        im = need(r".*free inn at (.+) for good \(from (b\d\d)\)", reward, doc.rel)
                        if im[1] != m["name"]:
                            raise Bad(f"{doc.rel}: the free inn is somewhere else")
                        inn["inn_free_from"] = self.state_key(im[2], doc.rel)[0]
            out.append({
                "id": sid, "display_name": m["name"], "island": m["island"], "kind": m["kind"],
                "beats": m["beats"], "services": m["services"], "side_quests": m["side_quests"],
                "first_visit_level": m["first_visit_level"], "music": m["music"],
                "palette": {slug(r["use"]): r["hex"] for t in look for r in t.rows},
                **inn, "service_notes": notes, "states": states, "source": doc.rel,
            })
        return out

    def maps(self) -> list[dict]:
        out = []

        def add(r: dict, island: str, settlement: str, source: str) -> None:
            where = f"{source} {r['map_id']}"
            w, h = need(r"(\d+)x(\d+)", r["size in tiles"], where).groups()
            links = []
            for part in split_top(r["connects to"]):
                if part == "world chart":
                    links.append({"map": "world_chart", "note": "", "from_flag": ""})
                    continue
                m = need(r"(map_\w+)(?: \((.+)\))?", part, where)
                beat = re.search(r"from (b\d\d)", m[2] or "")
                flag = self.state_key(beat[1] if beat[1] in self.state_flags else beat[1], where)[0] if beat else ""
                links.append({"map": m[1], "note": m[2] or "", "from_flag": flag})
            out.append({"id": r["map_id"], "display_name": r["name"], "kind": r["kind"],
                        "width": int(w), "height": int(h), "island": island, "settlement": settlement,
                        "links": links, "opens_with_quest": "", "description": r["what is there"], "source": source})
            if m := re.search(r"closed until (\w+)", r["what is there"]):
                out[-1]["opens_with_quest"] = need(r"sq_\w+", m[1], where)[0]

        for iid in ISLANDS:
            for r in self.docs[iid].table("3.", "map_id").rows:
                add(r, iid, "", self.docs[iid].rel)
        for sid in SETTLEMENTS:
            doc = self.docs[sid]
            for r in doc.table("2.", "map_id").rows:
                add(r, doc.meta["island"], sid, doc.rel)
        # One-screen islands (progression.md section 5): the smallest map that fills 320x240.
        for r in self.prog.table("5.", "cay_id").rows:
            out.append({"id": r["map_id"], "display_name": r["name"], "kind": "cay", "width": 20, "height": 15,
                        "island": "", "settlement": "", "needs": r["needs"], "description": r["what is there"],
                        "links": [{"map": "world_chart", "note": "by ship", "from_flag": ""}],
                        "source": self.prog.rel})
        # The *Windrunner* is a place in b08, b14 and b17, but the documents give her no map id.
        ship = {"island": "", "settlement": "", "needs": "windrunner_gained", "kind": "ship",
                "source": "story/islands/villages/gullrest.md"}
        out.append({"id": "map_windrunner_deck", "display_name": "The Windrunner", "width": 40, "height": 18,
                    "description": "wheel, mast with height marks, paddle engine, brazier", **ship,
                    "links": [{"map": "map_windrunner_cabin", "note": "", "from_flag": ""}]})
        out.append({"id": "map_windrunner_cabin", "display_name": "Below Deck", "width": 20, "height": 12,
                    "description": "bunks, galley table, chart", **ship,
                    "links": [{"map": "map_windrunner_deck", "note": "", "from_flag": ""}]})
        # A way that is shut from one side is shut from the other. The documents write the
        # condition on one of the two rows only.
        links = {(m["id"], link["map"]): link for m in out for link in m["links"]}
        for (here, there), link in links.items():
            back = links.get((there, here))
            if back and back["from_flag"] and not link["from_flag"]:
                link["from_flag"] = back["from_flag"]
        for m in out:
            m.setdefault("needs", "")
            m.setdefault("opens_with_quest", "")
        return out

    def chest_after(self, text: str, place: str, quests: list[dict], where: str) -> tuple[str, str, int]:
        """What "after ..." means for a chest: a finished quest, or a step inside one."""
        if m := re.fullmatch(r"(?:quest )?(sq_\w+)", text):
            return m[1] + "_done", "", 0
        here = [q for q in quests if any(s["map"] == place for s in q["steps"])]
        if m := re.fullmatch(r"the (?:(\w+) )?quest", text):
            found = [q for q in here if not m[1] or m[1] in q["id"]]
            if len(found) == 1:
                return found[0]["done_flag"], "", 0
        for q in here:
            for number, s in enumerate(q["steps"], 1):
                if text in (f"step {number}", "the " + s["done_when"]):
                    return "", q["id"], number
        raise Bad(f"{where}: after what is {text!r}?")

    def chests(self, quests: list[dict]) -> list[dict]:
        out = []
        for did in ISLANDS + SETTLEMENTS:
            doc = self.docs[did]
            for t in doc.tables_with("", "chest_id"):
                for r in t.rows:
                    how = r["how to reach it"]
                    flag, quest, step = "", "", 0
                    if m := re.search(r"from (b\d\d)", how):
                        flag = self.state_key(m[1], doc.rel)[0]
                    elif m := re.search(r"\bafter (.+?)(?:,|$)", how):
                        flag, quest, step = self.chest_after(m[1], r["map_id"], quests, f"{doc.rel} {r['chest_id']}")
                    needs = re.findall(r"`(\w+)`", how)
                    out.append({"id": r["chest_id"], "map": r["map_id"], **stack(r["contents"], r["chest_id"]),
                                "needs": needs, "needs_party": helpers(how), "from_flag": flag,
                                "from_quest": quest, "from_step": step, "how": how, "source": doc.rel})
        for r in self.prog.table("5.", "cay_id").rows:
            cid = "ch_" + r["cay_id"]
            out.append({"id": cid, "map": r["map_id"], **stack(r["contents"], cid), "needs": [r["needs"]],
                        "needs_party": [], "from_flag": "", "from_quest": "", "from_step": 0,
                        "how": r["what is there"], "source": self.prog.rel})
        return out

    def npcs(self) -> list[dict]:
        people: dict[str, dict] = {}
        for sid in SETTLEMENTS:
            doc = self.docs[sid]
            for r in doc.table("5.", "role").rows:
                spot = {"map": r["map_id"], "settlement": sid, "role": r["role"]}
                if r["id"] in people:
                    known = people[r["id"]]
                    known["spots"].append(spot)
                    if known["personality"] not in r["personality"]:
                        raise Bad(f"{doc.rel} {r['id']}: described differently in two villages")
                    known["personality"] = r["personality"]
                    continue
                people[r["id"]] = {
                    "id": r["id"], "display_name": r["name"], "spots": [spot],
                    "personality": r.get("personality", ""), "want": r.get("want", ""),
                    "pose": r.get("pose", ""), "source": doc.rel,
                }
                if "Stilled" in r["role"] and "pose" not in r:
                    # Cinder Landing has no pose column and writes the pose under "want".
                    people[r["id"]].update(pose=r["want"], want="")
        return list(people.values())

    def shops(self) -> list[dict]:
        shops: dict[str, dict] = {}

        def shop(doc: dd.Doc, name: str) -> dict:
            sid = f"shop_{doc.meta['id']}_{slug(name)}"
            title = " ".join(w if w in ("and", "of") else w[0].upper() + w[1:] for w in name.split())
            return shops.setdefault(sid, {"id": sid, "display_name": title, "settlement": doc.meta["id"],
                                          "stock": [], "source": doc.rel})

        for sid in SETTLEMENTS:
            doc = self.docs[sid]
            services = {r["service"]: r["detail"] for r in doc.table("6.", "service").rows}
            for t in doc.tables_with("6.", "item_id"):
                for r in t.rows:
                    name = r["shop"] if "shop" in r else services["shop"].split(";")[0]
                    m = need(r"(b\d\d)(?:, removed after (b\d\d))?", r["from"], f"{doc.rel} {r['item_id']}")
                    start = self.shop_flag(m[1], sid)
                    until = self.state_key("after " + m[2], doc.rel)[0] if m[2] else ""
                    shop(doc, name)["stock"].append(
                        {"item": r["item_id"], "price": int(r["price"]), "from_flag": start, "until_flag": until})
            if m := re.search(r"(\w+) sells (it_\w+) at (\d+) marks after (sq_\w+)", services.get("shop", "")):
                shop(doc, m[1])["stock"].append(
                    {"item": m[2], "price": int(m[3]), "from_flag": m[4] + "_done", "until_flag": ""})
            # Stock that a quest adds is written with the quest, not in the shop's table.
            for m in re.finditer(r"`(sq_\w+)` [^\n]*? adds `(it_\w+)` at (\d+) marks", doc.text):
                shop(doc, services["shop"].split(";")[0])["stock"].append(
                    {"item": m[2], "price": int(m[3]), "from_flag": m[1] + "_done", "until_flag": ""})
        return list(shops.values())

    def shop_flag(self, beat: str, settlement: str) -> str:
        """Stock sold "from bNN". Where the beat has its own "end" row for this settlement's
        shop (b22: "shop opens" at the end), that flag is used, as progression.md section 3 says."""
        if beat == "b22":
            return self.state_flags["b22 end"][0]
        if beat == "b12":
            return "crownhaven_reached"  # Already set when b12 starts. "b12 end" has its own key.
        return self.state_key(beat, settlement)[0]

    # ---- battle ---------------------------------------------------------------

    def fight_texts(self) -> dict[str, str]:
        """What section 10 says about each boss outside its phase table, by the id in the
        heading, or by the heading's own words when it names no id."""
        out = {}
        for iid in ISLANDS:
            section = re.search(r"^## 10\. .*?(?=^## )", self.docs[iid].text, re.M | re.S)[0]
            for part in re.split(r"^### ", section, flags=re.M)[1:]:
                title, _, body = part.partition("\n")
                if title == "Encounters":
                    continue
                named = re.search(r"`(\w+)`", title)
                lines, parsed = [], False
                for line in body.split("\n"):
                    if line.startswith("| phase |"):
                        parsed = "| HP |" in line  # Those rows become BossPhase resources.
                    if line and not line.startswith("|---") and not (parsed and line.startswith("|")):
                        lines.append(line)
                out[named[1] if named else slug(title.partition(": ")[2])] = "\n".join(lines)
        return out

    def enemies(self) -> list[dict]:
        out = []
        texts = self.fight_texts()
        all_phases: dict[str, list[dict]] = {}
        for iid in ISLANDS:
            doc = self.docs[iid]
            phases = {}
            for t in doc.tables_with("10.", "HP"):
                named = re.search(r"`(\w+)`", t.sub)
                key = named[1] if named else t.sub.split(":")[-1].strip().lower()
                rows = []
                for r in t.rows:
                    if m := re.fullmatch(r"(\d+)% to (\d+)%", r["HP"]):
                        hi, lo = int(m[1]), int(m[2])
                    else:
                        hi, lo = int(need(r"below (\d+)%", r["HP"], doc.rel)[1]), 0
                    rows.append({"phase": int(r["phase"]), "display_name": "", "hp_from": hi, "hp_to": lo,
                                 "max_hp": 0, "abilities": [], "behavior": r["behavior"],
                                 "lesson": r["the lesson"], "event": "", "event_at_hp_percent": 0})
                phases[key] = rows
                all_phases[key] = rows
            for r in doc.table("10.", "attack element").rows:
                where = f"{doc.rel} {r['id']}"
                m = need(rf"({ID})(?: x(\d+))?(?:,)? (\d+)%( once)?", r["drops"], where)
                name, _, text = r["ability"].partition(": ")
                own = [] if text else phases.get(r["name"].lower(), [])
                out.append({
                    "id": r["id"], "display_name": r["name"], "island": iid, "level": int(r["level"]),
                    "role": r["role"], **{s: int(r[s]) for s in STATS if s != "max_mp"},
                    "attack_element": elements(r["attack element"], where)[0],
                    "weak_to": elements(r["weak to"], where), "resists": elements(r["resists"], where),
                    "affinity_changes": r["weak to"] == "changes each phase",
                    "ability_name": name if text else "", "ability_text": text,
                    "drop_item": m[1], "drop_count": int(m[2] or 1), "drop_percent": int(m[3]),
                    "drop_once": bool(m[4]), "xp": int(r["xp"]), "marks": int(r["marks"]),
                    "phases": own, "source": doc.rel,
                })
        # The character bosses are defined in section 12 of their own documents.
        for cid in ("corin", "varek"):
            doc = self.docs["character:" + cid]
            y = next(b for s, b in doc.yaml_blocks if s.startswith("12."))
            for f in y["boss_fights"]:
                phases = all_phases.get(f["id"], [])
                for p in f.get("phases", []):
                    note = "; ".join(p[k] for k in ("event_effect", "rule") if k in p)
                    phases.append({"phase": p["phase"], "display_name": p["name"], "hp_from": 100, "hp_to": 0,
                                   "max_hp": p["max_hp"], "abilities": p["abilities"], "behavior": note,
                                   "lesson": "", "event": p.get("event", ""),
                                   "event_at_hp_percent": p.get("event_at_hp_percent", 0)})
                out.append({
                    "id": f["id"], "display_name": y["display_name"], "island": "", "level": f["level"],
                    "role": "boss", "max_hp": f.get("max_hp") or sum(p["max_hp"] for p in phases),
                    **{s: f.get(s, 0) for s in STATS if s not in ("max_hp", "max_mp")},
                    "attack_element": "physical",
                    "weak_to": f.get("weak_to", y["weak_to"]), "resists": f.get("resists", y["resists"]),
                    "affinity_changes": False, "ability_name": "", "ability_text": "",
                    "drop_item": "", "drop_count": 0, "drop_percent": 0, "drop_once": False, "xp": 0, "marks": 0,
                    "phases": phases, "abilities": f.get("abilities", []),
                    "ends_at_hp_percent": f.get("ends_at_hp_percent", 0), "locked_party": f.get("locked_party", []),
                    "unwinnable": f.get("unwinnable", False), "ends_after_rounds": f.get("ends_after_rounds", 0),
                    "can_game_over": f.get("can_game_over", True), "source": doc.rel,
                })
        for e in out:
            keys = [k for k in texts if k == e["id"] or e["id"].split("_", 1)[1] in k]
            text = texts.pop(keys[0]) if keys else ""
            e["fight_text"] = text
            if m := re.search(r"fights until (\d+)% HP and leaves alive", text):
                e["ends_at_hp_percent"] = int(m[1])
            m = re.search(r"If `(sq_\w+_done)` is set there is no battle", text)
            e["friendly_after"] = m[1] if m else ""
            for key, default in (("abilities", []), ("ends_at_hp_percent", 0), ("locked_party", []),
                                 ("unwinnable", False), ("ends_after_rounds", 0), ("can_game_over", True)):
                e.setdefault(key, default)
        if texts:
            raise Bad(f"boss headings that match no enemy: {sorted(texts)}")
        return out

    def beat_maps(self, beats: list[dict], maps: list[dict]) -> None:
        """Section 7 of each island document: where a beat happens and what it teaches."""
        for iid in ISLANDS:
            order = [m["id"] for m in maps if m["island"] == iid and not m["settlement"]]
            for r in self.docs[iid].table("7.", "what happens in the place").rows:
                beat = next(b for b in beats if b["id"] == r["beat"])
                places = []
                for part in split_top(r["map_id"]):
                    if m := re.fullmatch(r"(map_\w+) to (map_\w+)", part):
                        places += order[order.index(m[1]):order.index(m[2]) + 1]
                    elif m := re.fullmatch(r"all (\w+) maps", part):
                        found = [x["id"] for x in maps if x["id"].startswith(f"map_{m[1].lower()}_")]
                        if not found:
                            raise Bad(f"{iid} {r['beat']}: no maps called {m[1]}")
                        places += found
                    elif re.fullmatch(r"map_\w+", part):
                        places.append(part)
                    elif part == "the *Windrunner*":
                        places.append("windrunner")
                    elif part != "any island":
                        raise Bad(f"{iid} {r['beat']}: cannot read the place {part!r}")
                beat.update(maps=places, staging=r["what happens in the place"],
                            learns=r["what the player learns to do"])
        for b in beats:
            for key, empty in (("maps", []), ("staging", ""), ("learns", "")):
                b.setdefault(key, empty)

    def encounters(self) -> list[dict]:
        out = []
        for iid in ISLANDS:
            doc = self.docs[iid]
            lower = re.search(r"enemies there are set (\w+) levels lower", doc.text)
            levels = {r["id"]: int(r["level"]) for r in doc.table("10.", "attack element").rows}
            for r in doc.table("10.", "enc_id").rows:
                groups = enemy_groups(r["enemies"], r["enc_id"])
                if r["note"].startswith("team "):
                    for group in groups:
                        group["level"] = levels[group["enemy"]] - WORDS[lower[1]]
                out.append({"id": r["enc_id"], "map": r["map_id"], "times_placed": int(r["times placed"]),
                            "groups": groups,
                            "optional": r["note"].startswith("optional") or r["note"] == "side quest only",
                            "note": r["note"], "source": doc.rel})
        return out

    # ---- everything -----------------------------------------------------------

    def run(self) -> dict:
        for r in self.prog.table("3.", "canon flag").rows:
            self.state_flags[r["state key"]] = (r["canon flag"], "")
        for key, pair in EXTRA_STATE_KEYS.items():
            if key in self.state_flags:
                raise Bad(f"progression.md now defines {key!r}; remove it from EXTRA_STATE_KEYS")
            self.state_flags[key] = pair
        beats, quests = self.beats(), self.quests()
        characters, abilities = self.characters()
        gear, quest_keys = self.gear()
        # Personal weapons have no price in the registry; the shop that sells them sets it.
        shops = self.shops()
        for entry in (e for s in shops for e in s["stock"]):
            for g in gear:
                if g["id"] == entry["item"] and g["wearers"]:
                    g["price"] = entry["price"]
        levels = [{"island": r["island"], "enter": int(r["enter at"]), "leave": int(r["leave at (target)"]),
                   "battles": int(r["battles placed"]), "reached": int(r["reached"])}
                  for r in self.prog.table("2.", "battles placed").rows]
        marks = [{"island": r["island"], "earned": int(r["marks from battles, bosses and chests"]),
                  "gear_cost": int(r["cost of one of every piece of gear sold there"])}
                 for r in self.prog.table("9.", "island").rows]
        maps = self.maps()
        self.beat_maps(beats, maps)
        self.out = {
            "canon_version": str(self.canon.meta["version"]),
            "beats": beats, "flags": self.flags(beats, quests), "quests": quests,
            "characters": characters, "abilities": abilities, "sea_syncs": self.sea_syncs(),
            "gear": gear, "key_items": self.key_items(quest_keys), "items": self.items(),
            "islands": self.islands(), "settlements": self.settlements(), "maps": maps,
            "chests": self.chests(quests), "npcs": self.npcs(), "shops": shops, "cores": self.cores(),
            "enemies": self.enemies(), "encounters": self.encounters(),
            "ship_upgrades": [{"id": r["ship upgrade"], "from": r["from"], "opens": r["opens"]}
                              for r in self.prog.table("4.", "ship upgrade").rows],
            "level_curve": levels, "marks_table": marks,
            "sites": [{"id": r["id"], "display_name": r["name"], "island": r["island_id"]}
                      for r in self.docs["location_registry"].table("Story sites", "id").rows],
        }
        return self.out


def main() -> int:
    text = json.dumps(Extractor().run(), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("content.json is out of date: run python3 tools/data/extract.py")
            return 1
        print("content.json matches the design documents")
        return 0
    OUT.write_text(text, encoding="utf-8")
    data = json.loads(text)
    print(", ".join(f"{len(v)} {k}" for k, v in data.items() if isinstance(v, list)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
