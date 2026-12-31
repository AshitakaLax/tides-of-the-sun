extends TestCase
## The map texts of `tools/maps` against the design, and whether a player can get everywhere.

const MapText := preload("res://tools/maps/map_text.gd")
const Progress := preload("res://tests/content/test_progress.gd")

## What cannot be reached on a first visit, and the thing that opens it.
const LATER: Dictionary[String, String] = {"ch_vc_05": "sky_thruster_part", "ch_ch_05": "sky_thruster_part"}
const SO_FAR: Array[String] = ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08", "b09", "b10", "b11", "b12", "b13",
		"b14", "b15", "b16"]
## The story at some moments of a visit: beats that are over, and quest steps that are done.
const MOMENTS: Dictionary[String, Dictionary] = {
	"before anything": {"beats": [], "quests": {}},
	"after b02": {"beats": ["b01", "b02"], "quests": {}},
	"after b03": {"beats": ["b01", "b02", "b03"], "quests": {}},
	"bots in the cave": {"beats": ["b01", "b02", "b03"], "quests": {"sq_runaway_shell_bots": 3}},
	"after b04": {"beats": ["b01", "b02", "b03", "b04"], "quests": {}},
	"after b05 and all quests": {"beats": ["b01", "b02", "b03", "b04", "b05"],
			"quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5}},
	"after b06": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06"], "quests": {}, "used": ["tower_hatch"]},
	"after b07": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07"], "quests": {}, "used": ["tower_hatch"]},
	"notes on the loose": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07"],
			"quests": {"sq_clockwork_parrot_chorus": 1}},
	"the last race": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07"],
			"quests": {"sq_clockwork_parrot_chorus": 4}},
	"after b08": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08"], "quests": {}},
	"after b08 and all quests": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08"],
			"quests": {"sq_great_canopy_race": 4, "sq_clockwork_parrot_chorus": 5}, "used": ["tower_hatch"]},
	"after b09": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08", "b09"], "quests": {}},
	"after b10": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08", "b09", "b10"], "quests": {}},
	"raptors at the cables": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08", "b09", "b10"],
			"quests": {"sq_dino_sitting_duty": 1}},
	"raptors on the way home": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08", "b09", "b10"],
			"quests": {"sq_dino_sitting_duty": 3}},
	"after b10 and the raptors": {"beats": ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08", "b09", "b10"],
			"quests": {"sq_dino_sitting_duty": 5}},
	"after b11": {"until": "b11", "quests": {}, "used": ["vault_hatch"]},
	"the vault is open": {"until": "b11", "quests": {}, "used": VAULT_OPEN},
	"after b12": {"until": "b12", "quests": {}, "used": VAULT_OPEN},
	"the red lantern": {"until": "b12", "quests": {}, "used": VAULT_OPEN + ["red_lantern"]},
	"drones in the museum": {"until": "b12", "quests": {"sq_kings_lost_shanty": 1, "sq_rogue_blueprint": 1}, "used": VAULT_OPEN},
	"twelve cylinders": {"until": "b12", "quests": {"sq_kings_lost_shanty": 2, "sq_rogue_blueprint": 2}, "used": VAULT_OPEN},
	"after b13 and all quests": {"until": "b13", "items": ["sky_thruster_part"], "used": VAULT_OPEN + ["red_lantern"],
			"quests": {"sq_kings_lost_shanty": 5, "sq_rogue_blueprint": 5, "sq_tangled_aqueduct": 5}},
	"the Shoals are fading": {"until": "b14", "quests": {}, "used": VAULT_OPEN},
	"the Shoals by day": {"until": "b14", "quests": {}, "used": VAULT_OPEN, "dials": {"shoals_day": 1}},
	"the Pearl Core is awake": {"until": "b14", "flags": ["core_starlight_awake"], "quests": {}, "used": PRISM_OPEN},
	"the festival": {"until": "b15", "quests": {}, "used": PRISM_OPEN},
	"bottles and gulls": {"until": "b15", "quests": {"sq_messages_in_neon_bottles": 1, "sq_zip_line_showdown": 1}, "used": PRISM_OPEN},
	"after b16": {"until": "b16", "quests": {}, "used": PRISM_OPEN},
	"after b16 and all quests": {"until": "b16", "used": PRISM_OPEN,
			"quests": {"sq_messages_in_neon_bottles": 6, "sq_zip_line_showdown": 5}},
}
## What somebody has done in Prism Deep who stands before its core.
const PRISM_OPEN: Array[String] = ["bell_ready", "hall_gate", "empty_seat", "eye_chest"]
## What somebody has done in the Causeway Vault who stands before its core.
const VAULT_OPEN: Array[String] = ["vault_hatch", "lock_riddle", "lock_weight", "lock_ribbon", "core_door"]
const RING: String = "map_vault_ring"
## The two halves of the temple open each other, so they are explored together in a test of their own.
const HANDS: PackedStringArray = ["map_temple_left_hand", "map_temple_right_hand"]
## How often the player has to change teams at least: three exchanges, there and back.
const LEAST_CHANGES: int = 5
## Where nobody can be before a flag is set.
const OPENS: Dictionary[String, String] = {
	"map_undertow": "corin_joined", "map_gullrest": "core_port_brass_lent", "map_bellamy_yard": "core_port_brass_lent",
	"map_upside_down": "core_port_brass_lent", "map_windrunner_berth": "core_port_brass_lent",
	"map_windrunner_deck": "windrunner_gained", "map_windrunner_cabin": "windrunner_gained",
	"map_brass_quay": "port_brass_open", "map_port_brass": "port_brass_open",
	"map_mistwood": "windrunner_gained", "map_fernhollow": "windrunner_gained", "map_joss_house": "windrunner_gained",
	"map_seedhouse": "windrunner_gained", "map_canopy_inn": "windrunner_gained", "map_cloud_stair": "windrunner_gained",
	"map_temple_steps": "windrunner_gained", "map_temple_hall": "windrunner_gained", "map_temple_mural": "sun_key_legend",
	"map_temple_well": "sun_key_legend", "map_high_ceiba": "core_mistwood_awake", "map_keepers_hall": "core_mistwood_awake",
	"map_ceiba_aqueduct": "core_mistwood_awake", "map_mossy_valley": "core_mistwood_lent", "map_berry_grove": "core_mistwood_lent",
	"map_kingsreach": "core_mistwood_lent", "map_throne_room": "core_mistwood_lent", "map_anchor_inn": "core_mistwood_lent",
	"map_royal": "core_mistwood_lent", "map_crown_reef": "levi_joined", "map_causeway": "levi_joined",
	"map_glasswater": "levi_joined", "map_jens_study": "levi_joined", "map_beaker_inn": "levi_joined",
	"map_shoals": "starlight_open", "map_glass_grotto": "starlight_open", "map_prism": "starlight_open",
	"map_driftlight": "starlight_open", "map_lantern_house": "starlight_open", "map_raft_inn": "starlight_open",
	"map_tide_market": "starlight_open", "map_skein": "starlight_open", "map_riggers_loft": "starlight_open",
	"map_relay_top": "starlight_open", "map_cay": "ship_glider_sails",
	"map_test_vault": "core_crownhaven_lent", "map_empty_workshop": "relay_built", "map_vault": "crownhaven_reached",
}
## Where somebody can only be after the steps of a quest.
const OPENS_BY_QUEST: Dictionary[String, Array] = {
	"map_mossy_valley": ["sq_dino_sitting_duty", 3], "map_berry_grove": ["sq_dino_sitting_duty", 5],
	"map_test_vault": ["sq_rogue_blueprint", 2], "map_glass_grotto": ["sq_messages_in_neon_bottles", 1],
}


func test_maps_can_be_read() -> void:
	for id: String in _written():
		check(Content.has("maps", id), id + " is a map of the design")
		var map := MapText.read(id)
		equal(map.problems, PackedStringArray(), id)
		check(FileAccess.get_file_as_string("res://scenes/maps/%s.tscn" % id).contains("\nid = \"%s\"\n" % id), id + " holds itself")
		equal(map.size(), Vector2i(Content.map(id).width, Content.map(id).height), id + ": size")
		check(not map.families.is_empty() and map.music.begins_with("mus_"), id + " has a tile family and music")
		for condition: String in map.weather.values() + [map.traps_when]:
			equal(Conditions.problems(condition), PackedStringArray(), id + ": weather and traps")
		for condition: String in [map.air_when, map.glow_when]:
			equal(Conditions.problems(condition), PackedStringArray(), id + ": air and glowing steps")
		for condition: String in map.music_when:
			equal(Conditions.problems(condition), PackedStringArray(), id + ": music")
			check(map.music_when[condition] == "-" or ResourceLoader.exists("res://assets/music/%s.ogg" % map.music_when[condition]),
					id + " has the track")
		for sound: String in map.footsteps:
			equal(Conditions.problems(map.footsteps[sound]), PackedStringArray(), id + ": footsteps")
			check(ResourceLoader.exists("res://assets/sounds/%s.ogg" % sound), "%s has the sound %s" % [id, sound])
		for thing: Dictionary in map.objects:
			equal(Conditions.problems(thing["if"]), PackedStringArray(), "%s: %s" % [id, thing["name"]])


func test_maps_hold_what_the_design_places_there() -> void:
	for id: String in _written():
		var map := MapText.read(id)
		var exits: Dictionary[String, bool] = {}
		for exit: Dictionary in map.of_kind("exit"):
			exits[exit["map"]] = true
		for link: MapLink in Content.map(id).links:
			check(exits.has(link.map), "%s has a way to %s" % [id, link.map])
		equal(exits.size(), Content.map(id).links.size(), id + ": number of neighbors")
		for chest: String in Content.ids("chests"):
			equal(_count(map, "chest", chest), 1 if Content.chest(chest).map == id else 0, "%s in %s" % [chest, id])
		for npc: String in Content.ids("npcs"):
			if Content.npc(npc).spots.any(func(spot: NpcSpot) -> bool: return spot.map == id):
				check(_count(map, "person", npc) >= 1, "%s stands in %s" % [npc, id])
		for fight: String in Content.ids("encounters"):
			var encounter := Content.encounter(fight)
			equal(_count(map, "fight", fight), encounter.times_placed if encounter.map == id else 0,
					"%s in %s" % [fight, id])


func test_exits_lead_to_a_real_place() -> void:
	for id: String in _written():
		for exit: Dictionary in MapText.read(id).of_kind("exit"):
			if exit["map"] == "world_chart":
				continue
			check(Content.has("maps", exit["map"]), "%s leads to unknown %s" % [id, exit["map"]])
			if _written().has(exit["map"]):
				equal(_count(MapText.read(exit["map"]), "spawn", exit["spawn"]), 1,
						"%s leads to %s at %s" % [id, exit["map"], exit["spawn"]])


## Walks through every map at several moments of the story, clearing what can be cleared on the
## way: a log is out of the way only once somebody has stood in front of it.
func test_everything_can_be_reached_on_foot() -> void:
	var known: Dictionary[String, bool] = {}
	for moment: String in MOMENTS:
		_live(MOMENTS[moment])
		for id: String in _written():
			if not _is_open_yet(id) or HANDS.has(id):
				continue
			var map := _read_once(id)
			# Most maps are the same at most moments.
			var looks := id + _what_counts(map, MOMENTS[moment].get("used", []))
			if known.has(looks):
				continue
			known[looks] = true
			# The first spawn is the way in. Whoever comes from elsewhere has been through here.
			GameSession.used.clear()
			for name: String in MOMENTS[moment].get("used", []):
				GameSession.used[name] = true
			for spawn: Dictionary in map.of_kind("spawn"):
				if _way_in_is_closed(id, spawn["name"]):
					continue
				var where := "%s, %s, from %s" % [moment, id, spawn["name"]]
				check(map.can_walk(spawn["area"].position, _there), where + ": a free place to stand")
				var reached := _explore(map, spawn["area"].position)
				for thing: Dictionary in map.objects:
					if _there(thing) and not ["flat", "stand", "glide", "spawn"].has(thing["kind"]) and thing.get("art", "") != "-":
						equal(_touches(reached, thing["area"]), _is_open(thing["name"]), "%s: %s" % [where, thing["name"]])
	GameSession.new_game()


## A diver finds a vent soon from everywhere, and never needs more than 25 seconds from one to the next: that is
## what the document of Prism Deep promises.
func test_nobody_is_far_from_air() -> void:
	for id: String in _written():
		var map := MapText.read(id)
		if map.air == 0.0:
			continue
		var there := func(_thing: Dictionary) -> bool: return true
		var pace := Walker.WALK_SPEED / GameMap.TILE
		var vents: Array[Dictionary] = map.of_kind("vent")
		check(not vents.is_empty(), id + " has a vent")
		for vent: Dictionary in vents:
			var far := _steps_from(map, vent, there)
			var others: Array[Dictionary] = vents.filter(func(one: Dictionary) -> bool: return one != vent)
			var nearest := INF
			for other: Dictionary in others:
				nearest = minf(nearest, far.get((other["area"] as Rect2i).position, INF))
			check(others.is_empty() or nearest / pace <= 25.0, "%s: %s is more than 25 seconds from the next vent" % [id, vent["name"]])
		var starts: Array[Vector2i] = []
		for spawn: Dictionary in map.of_kind("spawn"):
			starts.append((spawn["area"] as Rect2i).position)
		var near: Dictionary[Vector2i, float] = {}
		for vent: Dictionary in vents:
			var far := _steps_from(map, vent, there)
			for cell: Vector2i in far:
				near[cell] = minf(near.get(cell, INF), far[cell])
		for cell: Vector2i in map.reach(starts, there):
			check(near.get(cell, INF) / pace <= map.air / 2.0, "%s: nobody gets to %s and back with one breath" % [id, cell])


## Steps on foot from a thing to every cell.
func _steps_from(map: RefCounted, thing: Dictionary, there: Callable) -> Dictionary[Vector2i, float]:
	var out: Dictionary[Vector2i, float] = {}
	var queue: Array[Vector2i] = [(thing["area"] as Rect2i).position]
	out[queue[0]] = 0.0
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_front()
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if not out.has(cell + step) and map.can_walk(cell + step, there):
				out[cell + step] = out[cell] + 1.0
				queue.append(cell + step)
	return out


## Zip-lines run one way. Wherever one ends, there is a way out again.
func test_no_line_leaves_anybody_behind() -> void:
	for id: String in _written():
		var map := MapText.read(id)
		for thing: Dictionary in map.of_kind("zip"):
			var start: Array[Vector2i] = [Vector2i(int(thing["to_col"]), int(thing["to_row"]))]
			var there := func(one: Dictionary) -> bool: return one["kind"] != "zip" or one["if"] == ""
			check(map.can_walk(start[0], there), "%s: %s ends on solid ground" % [id, thing["name"]])
			var found: Dictionary[Vector2i, bool] = map.reach(start, there)
			check(map.of_kind("exit").any(func(exit: Dictionary) -> bool: return found.has((exit["area"] as Rect2i).position)),
					"%s: there is a way out from the end of %s" % [id, thing["name"]])


## Whoever jumps out at the party lives on that map, where a player also sees such a group and the simulator has
## weighed it. Nobody is attacked in a room with a light to rest at.
func test_surprises_stay_in_their_places() -> void:
	var places := 0
	for id: String in _written():
		var map := MapText.read(id)
		var groups: Array = map.of_kind("fight").map(func(thing: Dictionary) -> String: return thing["name"])
		for thing: Dictionary in map.of_kind("ambush"):
			var where := "%s, %s" % [id, thing["name"]]
			places += 1
			for encounter: String in (thing["encounters"] as String).split(","):
				check(groups.has(encounter), "%s: no group of %s is seen on this map" % [where, encounter])
			var area := thing["area"] as Rect2i
			var free := 0
			for i: int in area.get_area():
				if map.ground_is_free(area.position + Vector2i(i % area.size.x, i / area.size.x)):
					free += 1
			check(free >= 50, "%s: only %d cells to walk on" % [where, free])
			for quiet: Dictionary in map.of_kind("save"):
				check(not area.has_point((quiet["area"] as Rect2i).position), "%s: %s lies in it" % [where, quiet["name"]])
	check(places > 10, "there are wild places")


## The Left Hand and the Right Hand, played with every wheel and mirror either team can reach.
func test_the_two_hands_open_each_other() -> void:
	equal(_written().has(HANDS[0]), _written().has(HANDS[1]), "one hand needs the other")
	if not _written().has(HANDS[0]):
		return
	_live(MOMENTS["after b09"])
	GameSession.party.split(PackedStringArray(["ellie", "sophie", "corin", "champ"]))
	var maps: Array[MapText] = [MapText.read(HANDS[0]), MapText.read(HANDS[1])]
	var starts: Array[Vector2i] = []
	for map: MapText in maps:
		starts.append(_spawn(map, "from_hall"))
	var states := _both_teams(maps, starts)
	var at_the_door: Array[String] = []
	var seen: Array[Dictionary] = [{} as Dictionary[Vector2i, bool], {} as Dictionary[Vector2i, bool]]
	for key: String in states:
		for side: int in 2:
			seen[side].merge(states[key]["reach"][side])
		if range(2).all(func(side: int) -> bool: return states[key]["reach"][side].has(_door(maps[side]))):
			at_the_door.append(key)
	check(not at_the_door.is_empty(), "both teams can stand at the door of the Mural Room")
	for side: int in 2:
		for thing: Dictionary in maps[side].objects:
			if not ["flat", "stand", "glide", "spawn"].has(thing["kind"]) and thing.get("art", "") != "-":
				check(_touches(seen[side], thing["area"]), "%s: %s" % [HANDS[side], thing["name"]])
	# Whatever somebody turned, there is a way on.
	var good: Dictionary[String, bool] = {}
	for key: String in at_the_door:
		good[key] = true
	var grew := true
	while grew:
		grew = false
		for key: String in states:
			if not good.has(key) and (states[key]["next"] as Array).any(func(next: Array) -> bool: return good.has(next[0])):
				good[key] = true
				grew = true
	for key: String in states:
		check(good.has(key), "nobody is stuck with " + key)
	check(_fewest_changes(states, at_the_door) >= LEAST_CHANGES, "each team has to wait for the other three times: %d"
			% _fewest_changes(states, at_the_door))
	GameSession.new_game()


## Each terminal of the Ring holds one door open and shuts another. Whatever somebody has set, there is a way
## back to the lift and a way on.
func test_the_ring_shuts_nobody_in() -> void:
	check(Content.has("maps", RING), "the design has a Ring")
	if not _written().has(RING):
		return
	_live(MOMENTS["the vault is open"])
	var map := MapText.read(RING)
	check(map.of_kind("lever").size() >= 3, "the Ring has its terminals")
	var states: Dictionary[String, Dictionary] = {}
	var open: Array[Array] = [[_spawn(map, "from_lift"), {} as Dictionary[String, int], ""]]
	while not open.is_empty():
		var now: Array = open.pop_front()
		GameSession.dials = now[1]
		var reach: Dictionary[Vector2i, bool] = map.reach([now[0]] as Array[Vector2i], _there, GameSession.dials)
		check(not reach.is_empty(), "no door shuts on somebody's foot with %s" % now[1])
		if reach.is_empty():
			break
		var key := "%s %s" % [GameSession.dials, reach.keys().min()]
		if now[2] != "":
			states[now[2]]["next"].append(key)
		if states.has(key):
			continue
		states[key] = {"reach": reach, "next": []}
		for lever: Dictionary in map.of_kind("lever"):
			var turned: Dictionary[String, int] = GameSession.dials.duplicate()
			turned[lever["dial"]] = WorldScreen.next_value(turned.get(lever["dial"], 0), int(lever["top"]), lever["way"])
			for cell: Vector2i in reach:
				if _touches({cell: true} as Dictionary[Vector2i, bool], lever["area"]):
					open.append([cell, turned, key])
					break
	GameSession.dials.clear()
	check(states.size() >= 4, "the terminals change something")
	for exit: Dictionary in map.of_kind("exit"):
		var good: Dictionary[String, bool] = {}
		var grew := true
		while grew:
			grew = false
			for key: String in states:
				if not good.has(key) and (_touches(states[key]["reach"], exit["area"])
						or (states[key]["next"] as Array).any(func(next: String) -> bool: return good.has(next))):
					good[key] = true
					grew = true
		for key: String in states:
			check(good.has(key), "%s can be reached with %s" % [exit["name"], key])
	GameSession.new_game()


## Every situation the two teams can bring about together: {"reach": [cells, cells], "next": [[key, side]]}.
func _both_teams(maps: Array[MapText], starts: Array[Vector2i]) -> Dictionary[String, Dictionary]:
	var states: Dictionary[String, Dictionary] = {}
	var open: Array[Array] = [[starts, GameSession.dials.duplicate(), "", 0]]
	while not open.is_empty():
		var now: Array = open.pop_front()
		GameSession.dials = now[1]
		var reach: Array[Dictionary] = []
		var key := str(GameSession.dials)
		for side: int in 2:
			var team_here := GameSession.party.is_here("ellie") == (side == 0)
			if not team_here:
				GameSession.party.change_team()
			reach.append(maps[side].reach([now[0][side]] as Array[Vector2i], _there, GameSession.dials))
			check(not reach[side].is_empty(), "%s: nobody is left standing in the water with %s" % [HANDS[side], now[1]])
			if reach[side].is_empty():
				return states
			key += " %s" % reach[side].keys().min()
		if now[2] != "":
			states[now[2]]["next"].append([key, now[3]])
		if states.has(key):
			continue
		states[key] = {"reach": reach, "next": []}
		if now[2] == "":
			states[key]["first"] = true
		for side: int in 2:
			if GameSession.party.is_here("ellie") != (side == 0):
				GameSession.party.change_team()
			for lever: Dictionary in maps[side].of_kind("lever"):
				if not _there(lever):
					continue
				var turned: Dictionary[String, int] = GameSession.dials.duplicate()
				turned[lever["dial"]] = WorldScreen.next_value(turned.get(lever["dial"], 0), int(lever["top"]), lever["way"])
				if turned == GameSession.dials:
					continue
				for cell: Vector2i in reach[side]:
					if _touches({cell: true} as Dictionary[Vector2i, bool], lever["area"]):
						var stand: Array[Vector2i] = [now[0][0], now[0][1]]
						stand[side] = cell
						open.append([stand, turned, key, side])
						break
	GameSession.dials.clear()
	return states


## The least number of times one has to change teams on the way to one of the goals.
func _fewest_changes(states: Dictionary[String, Dictionary], goals: Array[String]) -> int:
	var best: Dictionary[String, int] = {}
	var open: Array[Array] = []
	for key: String in states:
		if states[key].has("first"):
			open = [[key, 0, 0], [key, 1, 0]]
	while not open.is_empty():
		open.sort_custom(func(a: Array, b: Array) -> bool: return a[2] < b[2])
		var now: Array = open.pop_front()
		if goals.has(now[0]):
			return now[2]
		var here := "%s/%d" % [now[0], now[1]]
		if best.has(here):
			continue
		best[here] = now[2]
		for next: Array in states[now[0]]["next"]:
			open.append([next[0], next[1], now[2] + (0 if next[1] == now[1] else 1)])
	return 99


func _spawn(map: MapText, name: String) -> Vector2i:
	for spawn: Dictionary in map.of_kind("spawn"):
		if spawn["name"] == name:
			return (spawn["area"] as Rect2i).position
	check(false, "%s has the spawn %s" % [map.id, name])
	return Vector2i.ZERO


## Where the way to the Mural Room begins.
func _door(map: MapText) -> Vector2i:
	for exit: Dictionary in map.of_kind("exit"):
		if exit["map"] == "map_temple_mural":
			return (exit["area"] as Rect2i).position
	check(false, map.id + " leads to the Mural Room")
	return Vector2i.ZERO


## Milestones that are done need every one of their maps.
func test_finished_milestones_have_all_maps() -> void:
	var states := Progress.statuses()
	var written := _written()
	check(not written.is_empty(), "there are maps")
	for milestone: int in range(1, 9):
		if states[milestone] == "done":
			for id: String in Progress.assigned(milestone):
				if Content.has("maps", id):
					check(written.has(id), "%s is drawn" % id)


func _written() -> PackedStringArray:
	var out := PackedStringArray()
	for file: String in DirAccess.get_files_at("res://tools/maps"):
		if file.begins_with("map_") and file.ends_with(".txt"):
			out.append(file.get_basename())
	return out


var _texts: Dictionary[String, MapText] = {}


func _read_once(id: String) -> MapText:
	if not _texts.has(id):
		_texts[id] = MapText.read(id)
	return _texts[id]


## Everything a map asks the story, with the answers.
func _what_counts(map: MapText, used: Array) -> String:
	GameSession.used.clear()
	for name: String in used:
		GameSession.used[name] = true
	var out := ""
	for thing: Dictionary in map.objects + [{"if": map.traps_when, "name": "", "kind": ""}]:
		for word: String in (thing["if"] as String).split(",", false):
			out += "1" if Conditions.met(word) else "0"
		if thing["kind"] == "chest":
			out += "1" if _is_open(thing["name"]) else "0"
		elif thing["kind"] == "spawn":
			out += "1" if _way_in_is_closed(map.id, thing["name"]) else "0"
	return out


func _count(map: MapText, kind: String, name: String) -> int:
	return map.objects.filter(func(thing: Dictionary) -> bool:
		return thing["kind"] == kind and thing["name"] == name).size()


func _there(thing: Dictionary) -> bool:
	return Conditions.met(thing["if"])


## Whether the design lets a player get to a thing by now.
func _is_open(name: String) -> bool:
	if Content.has("chests", name) and Content.chest(name).from_quest != "":
		return GameSession.quest_steps.get(Content.chest(name).from_quest, 0) >= Content.chest(name).from_step
	return not LATER.has(name) or GameSession.bag.count_of(LATER[name]) > 0


func _live(moment: Dictionary) -> void:
	GameSession.new_game()
	for id: String in moment.get("items", []):
		GameSession.bag.add(id)
	for id: String in moment["beats"] if moment.has("beats") else SO_FAR.slice(0, SO_FAR.find(moment["until"]) + 1):
		for flag: String in Content.beat(id).sets:
			GameSession.set_flag(flag)
		for who: String in Content.beat(id).party:
			GameSession.party.join(who)
	for flag: String in moment.get("flags", []):
		GameSession.set_flag(flag)
	for dial: String in moment.get("dials", {}):
		GameSession.dials[dial] = moment["dials"][dial]
	if GameSession.has_flag("corin_left"):
		GameSession.party.leave("corin")
	for quest: String in moment["quests"]:
		GameSession.quest_steps[quest] = moment["quests"][quest]
		if moment["quests"][quest] == Content.quest(quest).steps.size():
			GameSession.set_flag(Content.quest(quest).done_flag)


func _is_open_yet(id: String) -> bool:
	for place: String in OPENS:
		if id.begins_with(place) and not GameSession.has_flag(OPENS[place]):
			return false
	var quest: Array = OPENS_BY_QUEST.get(id, [])
	return quest.is_empty() or GameSession.quest_steps.get(quest[0], -1) >= quest[1]


## An exit elsewhere that leads to this spawn may not be open yet.
func _way_in_is_closed(id: String, spawn: String) -> bool:
	for other: String in _written():
		for exit: Dictionary in _read_once(other).of_kind("exit"):
			if exit["map"] == id and exit["spawn"] == spawn:
				return not _there(exit)
	return false


## Everything that can be reached with every lever and valve that can be reached.
func _explore(map: MapText, start: Vector2i) -> Dictionary[Vector2i, bool]:
	var reached: Dictionary[Vector2i, bool] = {}
	while true:
		reached = _with_every_dial(map, start)
		var before := GameSession.used.size()
		for thing: Dictionary in map.objects:
			if _there(thing) and _touches(reached, thing["area"]):
				GameSession.used[thing["name"]] = true
		if GameSession.used.size() == before:
			return reached
	return {}


## Tries every setting of the levers that somebody on foot could bring about. A setting is only
## worth something together with the place it was made from: the water may have closed the way back.
func _with_every_dial(map: MapText, start: Vector2i) -> Dictionary[Vector2i, bool]:
	var out: Dictionary[Vector2i, bool] = {}
	var known: Dictionary[String, Dictionary] = {}
	var open: Array[Array] = [[start, GameSession.dials.duplicate()]]
	while not open.is_empty():
		var now: Array = open.pop_back()
		GameSession.dials = now[1]
		var here := map.reach([now[0]] as Array[Vector2i], _there, GameSession.dials)
		var seen: Dictionary = known.get_or_add(str(GameSession.dials), {})
		if seen.has(now[0]):
			continue
		seen.merge(here)
		out.merge(here)
		for lever: Dictionary in map.of_kind("lever"):
			if not _there(lever):
				continue
			var turned := GameSession.dials.duplicate()
			turned[lever["dial"]] = WorldScreen.next_value(turned.get(lever["dial"], 0), int(lever["top"]), lever["way"])
			if turned == GameSession.dials:
				continue
			for cell: Vector2i in here:
				if _touches({cell: true} as Dictionary[Vector2i, bool], lever["area"]):
					open.append([_after_the_vault(map, cell), turned])
					break
	GameSession.dials.clear()
	return out


## Tessa pulls some levers alone, and comes back to where the others wait.
func _after_the_vault(map: MapText, cell: Vector2i) -> Vector2i:
	for vault: Dictionary in map.of_kind("vault"):
		if vault["who"] == "tessa" and Vector2i(int(vault["to_col"]), int(vault["to_row"])) == cell:
			return (vault["area"] as Rect2i).position
	return cell


## A person or chest is reached from the cell beside it, an exit by standing on it.
func _touches(reached: Dictionary[Vector2i, bool], area: Rect2i) -> bool:
	for y: int in range(area.position.y, area.end.y):
		for x: int in range(area.position.x, area.end.x):
			for step: Vector2i in [Vector2i.ZERO, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				if reached.has(Vector2i(x, y) + step):
					return true
	return false
