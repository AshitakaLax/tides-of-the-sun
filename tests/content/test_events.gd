extends TestCase
## Reads every built story event and checks that everything it names exists, that nobody is
## without something to say, and that every line fits into the dialogue box.

const MapText := preload("res://tools/maps/map_text.gd")
const HOME: Array = ["b01", "b02", "b03", "b04", "b05"]
const SAILING: Array = ["b01", "b02", "b03", "b04", "b05", "b06", "b07", "b08"]
const TOWER: Array = SAILING + ["b09", "b10"]
const ACT_ONE: Array = TOWER + ["b11", "b12", "b13"]
const VAULT: Array = ["supper", "jen_is_packing", "jen_packed", "siphon_crownhaven"]
## The states of the story as finished beats, quest steps and used things.
const MOMENTS: Array[Dictionary] = [
	{"name": "before the Static", "beats": []},
	{"name": "after b01", "beats": ["b01"]},
	{"name": "after b02", "beats": ["b01", "b02"]},
	{"name": "after b03", "beats": ["b01", "b02", "b03"]},
	{"name": "quests begun", "beats": ["b01", "b02", "b03"],
			"quests": {"sq_runaway_shell_bots": 0, "sq_missing_bone_cracker": 1}},
	{"name": "quests half done", "beats": ["b01", "b02", "b03"],
			"quests": {"sq_runaway_shell_bots": 2, "sq_missing_bone_cracker": 2}},
	{"name": "quests almost done", "beats": ["b01", "b02", "b03"],
			"quests": {"sq_runaway_shell_bots": 4, "sq_missing_bone_cracker": 4}},
	{"name": "quests done early", "beats": ["b01", "b02", "b03"],
			"quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5}},
	{"name": "after b05", "beats": ["b01", "b02", "b03", "b04", "b05"]},
	{"name": "after b05, all quests", "beats": ["b01", "b02", "b03", "b04", "b05"],
			"quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5}},
	{"name": "after b06", "beats": HOME + ["b06"], "used": ["tower_hatch"]},
	{"name": "after b07", "beats": HOME + ["b06", "b07"]},
	{"name": "race signed, notes lost", "beats": HOME + ["b06", "b07"],
			"quests": {"sq_great_canopy_race": 1, "sq_clockwork_parrot_chorus": 1}},
	{"name": "one note home", "beats": HOME + ["b06", "b07"], "quests": {"sq_clockwork_parrot_chorus": 2}},
	{"name": "two notes home", "beats": HOME + ["b06", "b07"], "quests": {"sq_clockwork_parrot_chorus": 3}},
	{"name": "three notes home", "beats": HOME + ["b06", "b07"], "quests": {"sq_clockwork_parrot_chorus": 4}},
	{"name": "after b07, all quests", "beats": HOME + ["b06", "b07"],
			"quests": {"sq_great_canopy_race": 4, "sq_clockwork_parrot_chorus": 5}},
	{"name": "after b08", "beats": HOME + ["b06", "b07", "b08"]},
	{"name": "at anchor in Lantern Cove", "beats": HOME + ["b06", "b07", "b08"], "dials": {"ship_at": 1}},
	{"name": "after b08, all quests", "beats": HOME + ["b06", "b07", "b08"], "used": ["lanterns_proud"],
			"quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5, "sq_great_canopy_race": 4,
			"sq_clockwork_parrot_chorus": 5}},
	{"name": "after b09", "beats": SAILING + ["b09"], "used": ["cable_mended"], "dials": {"ship_at": 3}},
	{"name": "before the farewell supper", "beats": SAILING + ["b09", "b10"], "dials": {"ship_at": 3}},
	{"name": "after b10", "beats": SAILING + ["b09", "b10"], "used": ["supper"], "dials": {"ship_at": 3}},
	{"name": "walking the raptors home", "beats": SAILING + ["b09", "b10"], "used": ["supper"],
			"quests": {"sq_dino_sitting_duty": 3}},
	{"name": "after b10, all quests", "beats": SAILING + ["b09", "b10"], "used": ["supper"],
			"quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5, "sq_great_canopy_race": 4,
			"sq_clockwork_parrot_chorus": 5, "sq_dino_sitting_duty": 5}},
	{"name": "in the harbor of Kingsreach", "beats": TOWER, "used": ["supper"], "dials": {"ship_at": 4}},
	{"name": "Levi and Jen have joined", "beats": TOWER, "flags": ["crownhaven_reached", "levi_joined", "jen_joined"],
			"used": ["supper"], "dials": {"ship_at": 4}},
	{"name": "after b11", "beats": TOWER + ["b11"], "used": ["supper", "jen_is_packing", "jen_packed"], "dials": {"ship_at": 4}},
	{"name": "after b12", "beats": TOWER + ["b11", "b12"], "used": VAULT, "dials": {"ship_at": 4}},
	{"name": "the King has whispered", "beats": TOWER + ["b11", "b12"], "used": VAULT, "dials": {"ship_at": 4},
			"quests": {"sq_kings_lost_shanty": 1, "sq_rogue_blueprint": 1}},
	{"name": "the archive is open", "beats": TOWER + ["b11", "b12"], "used": VAULT, "dials": {"ship_at": 4},
			"quests": {"sq_kings_lost_shanty": 2, "sq_rogue_blueprint": 3}},
	{"name": "water again in High Ceiba", "beats": TOWER + ["b11", "b12"], "used": VAULT, "dials": {"ship_at": 3},
			"quests": {"sq_kings_lost_shanty": 5, "sq_rogue_blueprint": 5, "sq_tangled_aqueduct": 4}},
	{"name": "the night of the red lantern", "beats": TOWER + ["b11", "b12"], "used": VAULT + ["red_lantern"],
			"dials": {"ship_at": 4}},
	{"name": "after b13", "beats": TOWER + ["b11", "b12", "b13"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 4}},
	{"name": "after b13, all quests", "beats": TOWER + ["b11", "b12", "b13"], "used": VAULT + ["red_lantern"],
			"dials": {"ship_at": 4}, "quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5,
			"sq_great_canopy_race": 4, "sq_clockwork_parrot_chorus": 5, "sq_dino_sitting_duty": 5,
			"sq_kings_lost_shanty": 5, "sq_rogue_blueprint": 5, "sq_tangled_aqueduct": 5}},
	{"name": "the first day of the voyage", "beats": ACT_ONE, "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5, "b14": 1}},
	{"name": "Jen cannot sleep", "beats": ACT_ONE, "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5, "b14": 2, "night": 1}},
	{"name": "the night on the bow", "beats": ACT_ONE, "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5, "b14": 3, "night": 1}},
	{"name": "after b14", "beats": ACT_ONE + ["b14"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5}},
	{"name": "the bell is ready", "beats": ACT_ONE + ["b14"], "used": VAULT + ["red_lantern", "bell_ready"], "dials": {"ship_at": 5}},
	{"name": "the Shoals by day", "beats": ACT_ONE + ["b14"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5, "shoals_day": 1}},
	{"name": "Lantern Night", "beats": ACT_ONE + ["b14", "b15"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5}},
	{"name": "Lantern Night, bottles and lines", "beats": ACT_ONE + ["b14", "b15"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5},
			"quests": {"sq_messages_in_neon_bottles": 1, "sq_zip_line_showdown": 2}},
	{"name": "after b16", "beats": ACT_ONE + ["b14", "b15", "b16"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5}},
	{"name": "after b16, by day at home", "beats": ACT_ONE + ["b14", "b15", "b16"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 1, "shoals_day": 1}},
	{"name": "after b16, bottles and lines", "beats": ACT_ONE + ["b14", "b15", "b16"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 3},
			"quests": {"sq_messages_in_neon_bottles": 3, "sq_zip_line_showdown": 4}},
	{"name": "after b16, all quests", "beats": ACT_ONE + ["b14", "b15", "b16"], "used": VAULT + ["red_lantern"], "dials": {"ship_at": 5},
			"quests": {"sq_runaway_shell_bots": 5, "sq_missing_bone_cracker": 5,
			"sq_great_canopy_race": 4, "sq_clockwork_parrot_chorus": 5, "sq_dino_sitting_duty": 5,
			"sq_kings_lost_shanty": 5, "sq_rogue_blueprint": 5, "sq_tangled_aqueduct": 5,
			"sq_messages_in_neon_bottles": 6, "sq_zip_line_showdown": 5}},
]
## Words of a condition that a player can have or not have at any time.
const OPEN_WORDS: PackedStringArray = ["used:", "dial:", "quest:", "marks:", "bench:", "party:", "item:", "map:"]

var _known: Dictionary[String, Array] = {}
## The books stay open: a file that nobody holds would be read again for every person.
var _open: Dictionary[String, EventBook] = {}


func test_everything_named_exists() -> void:
	for event: StoryEvent in _events():
		var at := "%s: " % event.id
		check(Conditions.problems(event.condition).is_empty(), at + "condition " + event.condition)
		_check_start(event, at)
		var labels := PackedStringArray()
		for step: PackedStringArray in event.steps:
			if step[0] == "label":
				labels.append(step[1])
		for step: PackedStringArray in event.steps:
			_check_step(Steps.bare(step), labels, at)


func _check_start(event: StoryEvent, at: String) -> void:
	var words := event.on.split(" ")
	match words[0]:
		"enter":
			check(Content.has("maps", words[1]), at + event.on)
		"look", "step", "leave":
			check(Content.has("maps", words[1]), at + event.on)
			check(_thing_names(words[1]).has(words[2]), at + "nothing is called so: " + event.on)
		"meet":
			var fights := PackedStringArray()
			for thing: Dictionary in _things(words[1]):
				if thing["kind"] == "fight":
					fights.append("%s@%d,%d" % [thing["name"], thing["area"].position.x, thing["area"].position.y])
			check(fights.has(words[2]), at + "no fight is there: " + event.on)
		"talk":
			check(Content.has("npcs", words[1]) or CastArt.is_cast(words[1]) or CastArt.name_of(words[1]) != "speaker." + words[1],
					at + event.on)
		"greet":
			check(Content.has("enemies", words[1]), at + event.on)
			check(event.steps.any(func(step: PackedStringArray) -> bool: return step[0] == "befriend"), at + "nobody makes friends")
		"trap":
			check(Content.has("maps", words[1]), at + event.on)


## Gestures on somebody's sheet that a scene needs and their document does not list.
func _extra_states(who: String) -> Array:
	var sheet := load("res://assets/characters/%s/special.json" % who) as JSON
	return sheet.data["states"] if sheet != null else []


func _check_step(step: PackedStringArray, labels: PackedStringArray, at: String) -> void:
	var word := step[1] if step.size() > 1 else ""
	match step[0]:
		"say", "ask":
			if CastArt.is_cast(word):
				check(Content.character(word).expressions.has(step[2]), "%s%s has no mood '%s'" % [at, word, step[2]])
			else:
				check(step[2] == "-", "%s%s has no moods" % [at, word])
				check(word == "-" or CastArt.name_of(word) != "speaker." + CastArt.kind_of(word), at + word + " has no name")
		"if":
			check(Conditions.problems(word).is_empty(), at + "condition " + word)
			check(labels.has(step[2]), at + "label " + step[2])
		"jump", "option":
			check(labels.has(word), at + "label " + word)
		"still":
			check(labels.has(step[2]), at + "label " + step[2])
		"act":
			if CastArt.is_cast(word):
				check(Content.character(word).special_animations.has(step[2]) or _extra_states(word).has(step[2]), at + word + " cannot " + step[2])
		"box":
			check(word in ["top", "bottom"], at + "the box stands at the top or the bottom, not " + word)
		"place":
			var name := CastArt.kind_of(word)
			var pictures := ["people/%s.png", "props/%s.png", "enemies/field_%s.png"]
			check(CastArt.is_cast(name) or pictures.any(func(path: String) -> bool: return ResourceLoader.exists("res://assets/" + path % name)),
				at + "there is no picture of " + word)
		"emote":
			check(Steps.EMOTES.has(step[2]), at + "emote " + step[2])
		"effect":
			check(ResourceLoader.exists("res://assets/effects/%s.png" % word), at + "effect " + word)
		"sound":
			check(ResourceLoader.exists("res://assets/sounds/%s.ogg" % word), at + "sound " + word)
		"music":
			check(word == "-" or ResourceLoader.exists("res://assets/music/%s.ogg" % word), at + "music " + word)
		"flag":
			check(Content.index().flags.has(word), at + "flag " + word)
		"title", "beat":
			check(Content.has("beats", word), at + "beat " + word)
		"join":
			check(Content.has("characters", word), at + word)
		"front":
			for who: String in word.split(","):
				check(Content.has("characters", who), at + who)
		"chart":
			check(labels.has(word), at + "label " + word)
		"split":
			check(labels.has(step[3]), at + "label " + step[3])
			check(_thing_names(word).has(step[2]), at + "spawn " + step[2])
		"alone", "hold":
			for who: String in word.split(","):
				check(Content.has("characters", who), at + who)
			check(_thing_names(step[2]).has(step[3]), at + "spawn " + step[3])
		"keypad":
			check(labels.has(word), at + "label " + word)
		"fetch":
			check(labels.has(step[6]), at + "label " + step[6])
		"picture":
			check(word == "-" or ResourceLoader.exists("res://assets/story/%s.png" % word), at + "picture " + word)
		"notes":
			check(labels.has(step[2]), at + "label " + step[2])
			for note: String in word:
				check(note in ["1", "2", "3"], at + "there is no note " + note)
		"give", "take":
			check(Content.has("items", word) or Content.has("key_items", word) or Content.has("gear", word), at + word)
		"open":
			check(Content.has("chests", word), at + word)
		"quest":
			check(Content.has("quests", word) and step[2].to_int() <= Content.quest(word).steps.size(), at + word)
		"shop":
			check(Content.has("shops", word), at + word)
		"goto":
			check(_thing_names(word).has(step[2]), at + "spawn " + step[2])
		"call":
			check(_books().any(func(book: EventBook) -> bool: return book.event(word) != null), at + "event " + word)


## Whoever stands on a map in any state of the story answers when spoken to.
func test_everybody_has_something_to_say() -> void:
	for moment: Dictionary in MOMENTS:
		_live(moment)
		for id: String in Content.ids("maps"):
			if not _is_built(id):
				continue
			GameSession.map = id
			for thing: Dictionary in _things(id):
				if thing["kind"] == "person" and Conditions.met(thing["if"]):
					check(_book(id).find("talk " + CastArt.kind_of(thing["name"])) != null, "%s, %s: %s is silent" % [moment["name"], id, thing["name"]])


## After b16 Corin is gone, wherever the ship goes. What somebody else says about him is another matter.
func test_nobody_speaks_who_has_left() -> void:
	_live({"beats": ACT_ONE + ["b14", "b15", "b16"]})
	for event: StoryEvent in _events():
		if event.on.begins_with("talk corin") or event.on.begins_with("call") or not _may_be(event.condition):
			continue
		for step: PackedStringArray in _may_happen(event, PackedStringArray()):
			var words := Steps.bare(step)
			if words.size() > 1 and step[0] != "here" and words[0] != "hide":
				check(CastArt.kind_of(words[1]) != "corin", "%s: Corin has left, and still: %s" % [event.id, " ".join(words)])


## Whether a condition could be met now. Nobody knows what the player has used, turned or counted.
func _may_be(condition: String) -> bool:
	for word: String in condition.split(",", false):
		if word.contains(":corin"):
			if not Conditions.met(word):
				return false
			continue
		if not Array(OPEN_WORDS).any(func(start: String) -> bool: return word.trim_prefix("!").begins_with(start)) and not Conditions.met(word):
			return false
	return true


## Every step that could be taken now, in this event and in those it calls.
func _may_happen(event: StoryEvent, seen: PackedStringArray) -> Array[PackedStringArray]:
	var out: Array[PackedStringArray] = []
	if seen.has(event.id):
		return out
	seen = seen + PackedStringArray([event.id])
	var labels: Dictionary[String, int] = {}
	for i: int in event.steps.size():
		if event.steps[i][0] == "label":
			labels[event.steps[i][1]] = i
	var open: Array[int] = [0]
	var been: Dictionary[int, bool] = {}
	while not open.is_empty():
		var at: int = open.pop_back()
		if at >= event.steps.size() or been.has(at):
			continue
		been[at] = true
		var step := event.steps[at]
		out.append(step)
		match step[0]:
			"end":
				continue
			"jump":
				open.append(labels[step[1]])
				continue
			"if":
				if not _may_be(step[1]):
					pass
				elif OPEN_WORDS.has(step[1].trim_prefix("!").get_slice(":", 0) + ":") or step[1].contains(":"):
					open.append(labels[step[2]])
				else:
					open.append(labels[step[2]])
					continue
			"option":
				open.append(labels[step[1]])
				if at + 1 < event.steps.size() and event.steps[at + 1][0] != "option":
					continue
			"call":
				for book: EventBook in _books():
					if book.event(step[1]) != null:
						out.append_array(_may_happen(book.event(step[1]), seen))
						break
			_:
				# Every step with a way out: its label is the last word.
				if ["still", "chart", "split", "notes", "keypad", "fetch", "ride"].has(step[0]) and labels.has(step[-1]):
					open.append(labels[step[-1]])
		open.append(at + 1)
	return out


## Nobody is in two places at once.
func test_people_are_in_one_place() -> void:
	for moment: Dictionary in MOMENTS:
		_live(moment)
		var seen: Dictionary[String, String] = {}
		for id: String in Content.ids("maps"):
			if not _is_built(id):
				continue
			GameSession.map = id
			for thing: Dictionary in _things(id):
				if thing["kind"] == "person" and Conditions.met(thing["if"]) and not thing["name"].begins_with("villager_"):
					check(not seen.has(thing["name"]), "%s: %s is on %s and on %s" % [moment["name"], thing["name"], seen.get(thing["name"], ""), id])
					seen[thing["name"]] = id


## Looks and triggers that no event answers would be dead spots on the map.
func test_every_look_and_trigger_has_an_event() -> void:
	var starts := PackedStringArray()
	for event: StoryEvent in _events():
		starts.append(event.on)
	for id: String in Content.ids("maps"):
		if _is_built(id):
			for thing: Dictionary in _things(id):
				if thing["kind"] == "look":
					check(starts.has("look %s %s" % [id, thing["name"]]), "%s: nothing happens at %s" % [id, thing["name"]])
				elif thing["kind"] == "trigger":
					check(starts.has("step %s %s" % [id, thing["name"]]), "%s: nothing happens at %s" % [id, thing["name"]])


## Of two things on one cell the first that does something answers, and would hide the other for good.
func test_nothing_to_look_at_is_hidden() -> void:
	var starts := PackedStringArray()
	for event: StoryEvent in _events():
		starts.append(event.on)
	for id: String in Content.ids("maps"):
		if not _is_built(id):
			continue
		var before: Array[Dictionary] = []
		for thing: Dictionary in _things(id):
			var answers: bool = starts.has("look %s %s" % [id, thing["name"]]) if ["look", "prop"].has(thing["kind"]) \
					else WorldScreen.TALKABLE.has(thing["kind"])
			if not answers:
				continue
			var area := thing["area"] as Rect2i
			if thing["kind"] == "look":
				var hidden := 0
				for i: int in area.get_area():
					var cell := area.position + Vector2i(i % area.size.x, i / area.size.x)
					if before.any(func(other: Dictionary) -> bool: return other["name"] != thing["name"] \
							and (other["if"] == "" or other["if"] == thing["if"]) and (other["area"] as Rect2i).has_point(cell)):
						hidden += 1
				check(hidden < area.get_area(), "%s: %s is hidden behind something else" % [id, thing["name"]])
			before.append(thing)


func test_every_line_fits_the_box() -> void:
	for event: StoryEvent in _events():
		for full: PackedStringArray in event.steps:
			var step := Steps.bare(full)
			if not ["say", "tell", "ask", "option"].has(step[0]):
				continue
			var text := tr(step[-1])
			check(text != step[-1], step[-1] + " has no text")
			check(text.count("*") % 2 == 0, "%s: a * is missing in: %s" % [step[-1], text])
			var has_face := step[0] != "tell" and CastArt.is_cast(step[1])
			var width := DialogueText.WIDTH_WITH_FACE if has_face else DialogueText.WIDTH
			for page: String in DialogueText.pages(text, width):
				check(DialogueText.rows(page, width) <= DialogueText.ROWS, "%s: a sentence is too long: %s" % [step[-1], page])


func _live(moment: Dictionary) -> void:
	GameSession.new_game()
	for beat: String in moment["beats"]:
		for who: String in Content.beat(beat).party:
			GameSession.party.join(who)
		for flag: String in Content.beat(beat).sets:
			GameSession.set_flag(flag)
	if GameSession.has_flag("corin_left"):
		GameSession.party_loses("corin")
	for flag: String in moment.get("flags", []):
		GameSession.set_flag(flag)
	for name: String in moment.get("used", []):
		GameSession.used[name] = true
	for dial: String in moment.get("dials", {}):
		GameSession.dials[dial] = moment["dials"][dial]
	var quests: Dictionary = moment.get("quests", {})
	for quest: String in quests:
		GameSession.quest_steps[quest] = quests[quest]
		if quests[quest] == Content.quest(quest).steps.size():
			GameSession.set_flag(Content.quest(quest).done_flag)


## The events that a map can play.
func _book(map: String) -> EventBook:
	var file := "res://events/%s.tres" % WorldScreen.book_of(map)
	if not _open.has(file):
		_open[file] = load(file) as EventBook
	return _open[file]


func _books() -> Array[EventBook]:
	var out: Array[EventBook] = []
	for file: String in DirAccess.get_files_at("res://events"):
		out.append(load("res://events/" + file.trim_suffix(".remap")) as EventBook)
	return out


func _events() -> Array[StoryEvent]:
	var out: Array[StoryEvent] = []
	for book: EventBook in _books():
		out.append_array(book.events)
	return out


func _is_built(map: String) -> bool:
	return ResourceLoader.exists("res://scenes/maps/%s.tscn" % map)


func _things(map: String) -> Array[Dictionary]:
	if not _known.has(map):
		_known[map] = MapText.read(map).objects
	return _known[map]


func _thing_names(map: String) -> PackedStringArray:
	var out := PackedStringArray()
	for thing: Dictionary in _things(map):
		out.append(thing["name"])
	return out
