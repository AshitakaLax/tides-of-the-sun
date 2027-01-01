class_name Conditions
extends RefCounted
## Answers short lists of conditions, as maps and scenes write them:
##
##     static_seen,!core_verbena_lent      a flag is set, another is not
##     used:mouth_log                      something on a map was used
##     quest:sq_runaway_shell_bots=2       exactly two steps are done; `>=` means at least
##     party:champ   item:it_mango         somebody is with us, something is in the bag. While there are
##                                         two teams, only the one the player leads counts
##     split                               the party is in two teams
##     bench:tessa                         somebody is with us, but does not walk with Ellie
##     marks:10   map:map_old_mill         at least that much money, standing on that map
##     dial:canal_water=1                  a lever or valve stands there; `>=` means at least
##     night                               a neon night in Brass Quay, or a scene that plays at night
##     red_night                           the night of b13 in Glasswater, from bed until Jen has seen Corin
##     starry                              night over the Starlight Shoals: always, except after a sleep there
##                                         (the dial `shoals_day`). Between the festival and the dark it stays night
##     by_scene                            never: a scene brings it into play itself


## The islands where a neon evening of Brass Quay is an evening as well. The Windrunner belongs to none.
## Everywhere else it is day, unless a scene says otherwise.
const NIGHTS: PackedStringArray = ["port_brass", ""]
const ABOARD: PackedStringArray = ["map_windrunner_deck", "map_windrunner_cabin"]
## The dial `ship_at` at the Shoals and at the two cays beside them.
const STARRY: PackedInt32Array = [5, 8, 9]


static func met(list: String) -> bool:
	for word: String in list.split(",", false):
		var wanted := not word.begins_with("!")
		if _is_true(word.trim_prefix("!")) != wanted:
			return false
	return true


## The words of a list that mean nothing, for the content checks.
static func problems(list: String) -> PackedStringArray:
	var out := PackedStringArray()
	for word: String in list.split(",", false):
		word = word.trim_prefix("!")
		var name := word.get_slice(":", 1)
		var known := false
		match word.get_slice(":", 0) if word.contains(":") else "":
			"":
				known = ["by_scene", "night", "red_night", "starry", "split"].has(word) or Content.index().flags.has(word)
			"dial":
				known = name.contains("=") and name.get_slice("=", 1).is_valid_int()
			"used":
				known = name != ""
			"quest":
				known = Content.has("quests", name.replace(">=", "=").get_slice("=", 0)) and name.contains("=")
			"marks":
				known = name.is_valid_int()
			"map":
				known = Content.has("maps", name)
			"party", "bench":
				known = Content.has("characters", name)
			"item":
				known = Content.has("items", name) or Content.has("key_items", name) or Content.has("gear", name)
		if not known:
			out.append(word)
	return out


static func _is_true(word: String) -> bool:
	if word == "by_scene":
		return false
	if word == "split":
		return GameSession.party.is_split()
	if word == "red_night":
		return GameSession.used.has("red_lantern") and not GameSession.has_flag("jen_saw_corin")
	if word == "starry":
		var festive := GameSession.has_flag("core_starlight_lent") and not GameSession.has_flag("corin_left")
		return festive or GameSession.dials.get("shoals_day", 0) == 0
	if word == "night":
		if GameSession.scene_night != null:
			return GameSession.scene_night > 0.5
		if GameSession.dials.get("night", 0) == 1 and NIGHTS.has(Content.map(GameSession.map).island):
			return true
		# A ship that lies in the Shoals lies under their stars.
		return ABOARD.has(GameSession.map) and STARRY.has(GameSession.dials.get("ship_at", 0)) and GameSession.has_flag("starlight_open") \
				and _is_true("starry")
	if not word.contains(":"):
		return GameSession.has_flag(word)
	var name := word.get_slice(":", 1)
	match word.get_slice(":", 0):
		"used":
			return GameSession.used.has(name)
		"quest", "dial":
			var counted := name.replace(">=", "=").get_slice("=", 0)
			var count: int = GameSession.dials.get(counted, 0) if word.begins_with("dial") else GameSession.quest_steps.get(counted, -1)
			var wanted := name.get_slice("=", 1).to_int()
			return count >= wanted if name.contains(">=") else count == wanted
		"marks":
			return GameSession.bag.marks >= name.to_int()
		"map":
			return GameSession.map == name
		"party":
			return GameSession.party.is_here(name)
		"bench":
			return GameSession.party.is_here(name) and not GameSession.party.walkers().has(GameSession.party.member(name))
		"item":
			return GameSession.bag.count_of(name) > 0
	push_error("Unknown condition " + word)
	return false
