extends TestCase
## docs/PROGRESS.md must give every id in the design to exactly one milestone.

const PROGRESS := "res://docs/PROGRESS.md"
const KINDS: PackedStringArray = ["beats", "quests", "maps", "chests", "encounters", "npcs", "islands", "settlements",
		"shops", "characters", "abilities", "sea_syncs", "enemies", "items", "gear", "key_items"]
## Tracks the documents describe but do not name.
const UNNAMED_TRACKS: PackedStringArray = ["mus_title", "mus_battle", "mus_boss", "mus_victory", "mus_defeat",
		"mus_final_battle", "mus_theme_dogs_slow", "mus_theme_corin_minor", "mus_lantern_waltz_finished",
		"mus_kings_shanty", "mus_kings_shanty_band"]


func test_every_id_has_one_milestone() -> void:
	var expected := _expected()
	check(expected.size() > 700, "the design's ids were collected")
	var seen: Dictionary[String, int] = {}
	for milestone: int in range(1, 9):
		for id: String in assigned(milestone):
			check(not seen.has(id), "%s is in milestones %d and %d" % [id, seen.get(id, 0), milestone])
			check(expected.has(id), "%s in milestone %d is not in the design" % [id, milestone])
			seen[id] = milestone
	for id: String in expected:
		check(seen.has(id), "%s has no milestone" % id)


func test_beats_come_in_story_order() -> void:
	var order := PackedStringArray()
	for milestone: int in range(1, 9):
		for id: String in assigned(milestone):
			if Content.has("beats", id):
				order.append(id)
	equal(order, Content.ids("beats"), "beats across the milestones")


## An ability belongs to the milestone in which a player can first learn it.
func test_abilities_come_when_they_are_learned() -> void:
	var when: Dictionary[String, int] = {}
	for milestone: int in range(1, 9):
		for id: String in assigned(milestone):
			when[id] = milestone
	var reached := PackedInt32Array()
	for row: Dictionary in DesignDoc.new("story/islands/progression.md").rows(["island", "enter at", "reached"]):
		reached.append(int(row["reached"]))
	equal(reached.size(), 7, "islands in the level table")
	for id: String in Content.ids("abilities"):
		var ability := Content.ability(id)
		if ability.learn_beat != "":
			equal(when[id], when[ability.learn_beat], "%s is learned in %s" % [id, ability.learn_beat])
		elif ability.learn_level > 0:
			var first := 1
			while first <= reached.size() and reached[first - 1] < ability.learn_level:
				first += 1
			equal(when[id], maxi(first, when[ability.owner]), "%s is learned at level %d" % [id, ability.learn_level])


## Nothing may ask for a map, an item or a person that comes in a later milestone.
func test_nothing_comes_too_late() -> void:
	var when: Dictionary[String, int] = {}
	for milestone: int in range(1, 9):
		for id: String in assigned(milestone):
			when[id] = milestone
	for id: String in Content.ids("beats"):
		for map: String in Content.beat(id).maps:
			check(when.get(map, 0) <= when[id], "%s needs %s" % [id, map])
	for id: String in Content.ids("quests"):
		for step: QuestStep in Content.quest(id).steps:
			check(when[step.map] <= when[id], "%s needs %s" % [id, step.map])
		for reward: String in Content.quest(id).reward_items:
			check(when[reward] <= when[id], "%s gives %s" % [id, reward])
	for id: String in Content.ids("chests"):
		var chest := Content.chest(id)
		var needed := chest.needs + chest.needs_party
		needed.append_array([chest.item, chest.from_quest, chest.from_flag.trim_suffix("_done")])
		for need: String in needed:
			check(when.get(need, 0) <= when[id], "%s needs %s" % [id, need])


func test_status_table() -> void:
	var states := statuses()
	equal(states.size(), 10, "milestones in the table")
	for milestone: int in states:
		check(["not started", "in progress", "partial", "done"].has(states[milestone]),
				"milestone %d has the unknown status '%s'" % [milestone, states[milestone]])
		if states[milestone] == "done":
			for line: String in _section(milestone):
				check(not line.begins_with("- [ ]"), "milestone %d is done but lists: %s" % [milestone, line])


## Milestone number to status, from the table at the top.
static func statuses() -> Dictionary[int, String]:
	var out: Dictionary[int, String] = {}
	for row: Dictionary in DesignDoc.new("docs/PROGRESS.md").rows(["#", "milestone", "status"]):
		out[int(row["#"])] = row["status"]
	return out


## Ids in backticks on the checklist lines of one milestone.
static func assigned(milestone: int) -> PackedStringArray:
	var out := PackedStringArray()
	var ticks := RegEx.create_from_string("`([^`]+)`")
	for line: String in _section(milestone):
		if line.begins_with("- ["):
			for found: RegExMatch in ticks.search_all(line):
				out.append(found.get_string(1))
	return out


static func _section(milestone: int) -> PackedStringArray:
	var text := FileAccess.get_file_as_string(PROGRESS)
	var start := text.find("## Milestone %d:" % milestone)
	var end := text.find("\n## ", start)
	return text.substr(start, end - start if end > 0 else -1).split("\n")


func _expected() -> Dictionary[String, bool]:
	var out: Dictionary[String, bool] = {}
	for kind: String in KINDS:
		for id: String in Content.ids(kind):
			out[id] = true
	for id: String in Content.ids("characters"):
		for look: AppearanceDef in Content.character(id).appearances:
			out[look.id] = true
	for id: String in Content.ids("settlements"):
		for state: PlaceState in Content.settlement(id).states:
			out["%s/%s" % [id, state.state.replace(" ", "_")]] = true
	for flag: String in Content.index().flags:
		if flag.begins_with("ship_"):
			out[flag] = true
	var track := RegEx.create_from_string("\\bmus_[a-z_]+")
	for dir: String in ["story/characters", "story/islands", "story/islands/villages"]:
		for file: String in DesignDoc.files(dir):
			for found: RegExMatch in track.search_all(FileAccess.get_file_as_string("res://" + file)):
				out[found.get_string()] = true
	for id: String in UNNAMED_TRACKS:
		out[id] = true
	return out
