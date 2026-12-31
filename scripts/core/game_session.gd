extends Node
## The current run: what has happened and where the player is. The only autoload.

signal flag_set(flag: String)

## Flags are set once and never unset.
var flags: Dictionary[String, bool] = {}
var party := Party.new()
var bag := Bag.new()
## Quest id to the number of its steps that are done. A quest not in here was never accepted.
var quest_steps: Dictionary[String, int] = {}
## Chests, logs, moss and other things that stay as the player left them.
var used: Dictionary[String, bool] = {}
## Levers, valves and other things that can be set one way and back again: name to value. A dial
## that nobody has touched is at 0.
var dials: Dictionary[String, int] = {}
## Where the other team waits while the party is split: map, spawn, col, row and facing, and `locked` when the story
## does not let the player lead it. Empty otherwise.
var away: Dictionary = {}
## Where the leader stands while the party is split: col, row and facing. A door between the two teams may
## have closed since, so a spawn would not do.
var spot: Dictionary = {}
## How dark a scene wants it, from 0 to 1. Null while no scene cares. Never saved.
var scene_night: Variant = null
var map: String = ""
var spawn: String = ""
var playtime: float = 0.0
## Tests point this at a folder of their own.
var save_dir: String = "user://saves"


func new_game() -> void:
	flags.clear()
	quest_steps.clear()
	used.clear()
	dials.clear()
	away.clear()
	spot.clear()
	scene_night = null
	bag = Bag.new()
	party = Party.new()
	for id: String in Content.beat("b01").party:
		party.join(id)
	map = Content.beat("b01").maps[0]
	spawn = "start"
	playtime = 0.0


func has_flag(flag: String) -> bool:
	assert(Content.index().flags.has(flag), "Unknown flag " + flag)
	return flags.has(flag)


func set_flag(flag: String) -> void:
	assert(Content.index().flags.has(flag), "Unknown flag " + flag)
	if not flags.has(flag):
		flags[flag] = true
		flag_set.emit(flag)


## True when every flag the beat needs is set and the beat has not run yet.
func can_start(beat: BeatDef) -> bool:
	for flag: String in beat.needs:
		if not has_flag(flag):
			return false
	return not has_flag(beat.sets[0])


## Somebody walks out of the party. What they wore stays with the others, except what they came with.
func party_loses(id: String) -> void:
	var one := party.leave(id)
	if one == null:
		return
	for slot: String in one.gear:
		if not one.def().starting_gear.has(one.gear[slot]):
			bag.add(one.gear[slot])


## Points on the Hope Gauge: ten for each First Voice, and each finished quest's own.
func hope() -> int:
	var total := 0
	for flag: String in flags:
		if flag.begins_with("voice_"):
			total += Balance.HOPE_PER_FIRST_VOICE
	for id: String in Content.ids("quests"):
		var quest := Content.quest(id)
		if has_flag(quest.done_flag):
			total += quest.hope
	return mini(total, Balance.HOPE_MAX)


func has_save() -> bool:
	if not DirAccess.dir_exists_absolute(save_dir):
		return false
	for file: String in DirAccess.get_files_at(save_dir):
		if file.get_extension() == "json":
			return true
	return false


func save(slot: String) -> Error:
	return SaveFile.write(save_dir, slot, {
		"party": party.to_save(), "bag": bag.to_save(), "flags": flags.keys(), "quest_steps": quest_steps.duplicate(),
		"used": used.keys(), "dials": dials.duplicate(), "map": map, "spawn": spawn, "playtime": playtime,
		"saved_at": Time.get_datetime_string_from_system(false, true),
		"split": party.split_to_save(), "away": away.duplicate(), "spot": spot.duplicate(),
	})


## Loads a save. When it is missing or damaged the current run stays as it is, and this
## returns false.
func load_save(slot: String) -> bool:
	var data := SaveFile.read(save_dir, slot)
	if not (data.get("party") is Array and data.get("bag") is Dictionary and data.get("flags") is Array
			and data.get("quest_steps") is Dictionary and data.get("used") is Array):
		return false
	var new_party := Party.from_save(data["party"])
	var new_bag := Bag.from_save(data["bag"])
	if new_party == null or new_bag == null or not Content.has("maps", str(data.get("map", ""))):
		return false
	for flag: Variant in data["flags"]:
		if not Content.index().flags.has(str(flag)):
			return false
	for quest: Variant in data["quest_steps"]:
		if not Content.has("quests", str(quest)):
			return false
	# Only saves from inside the temple have two teams, and older ones do not know about them.
	var split: Variant = data.get("split", {})
	var waits: Variant = data.get("away", {})
	if split is Dictionary and not (split as Dictionary).is_empty():
		if not (new_party.split_from_save(split as Dictionary) and waits is Dictionary
				and Content.has("maps", str((waits as Dictionary).get("map", "")))):
			return false
	party = new_party
	bag = new_bag
	away.clear()
	spot.clear()
	if party.is_split():
		away = _place_from(waits)
		away["map"] = str(waits["map"])
		away["spawn"] = str(waits.get("spawn", ""))
		away["locked"] = bool(waits.get("locked", false))
		spot = _place_from(data.get("spot"))
	flags.clear()
	for flag: Variant in data["flags"]:
		flags[str(flag)] = true
	quest_steps.clear()
	for quest: Variant in data["quest_steps"]:
		quest_steps[str(quest)] = int(data["quest_steps"][quest])
	used.clear()
	for thing: Variant in data["used"]:
		used[str(thing)] = true
	dials.clear()
	# Saves of milestone 1 have no dials.
	var set_to: Variant = data.get("dials")
	if set_to is Dictionary:
		for dial: Variant in set_to:
			dials[str(dial)] = int(set_to[dial])
	map = str(data["map"])
	spawn = str(data.get("spawn", ""))
	playtime = float(data.get("playtime", 0.0))
	return true


static func _place_from(data: Variant) -> Dictionary:
	var place: Dictionary = data if data is Dictionary else {}
	return {"col": int(place.get("col", -1)), "row": int(place.get("row", -1)), "facing": str(place.get("facing", "down"))}
