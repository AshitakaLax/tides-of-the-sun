extends TestCase
## Every id that docs/PROGRESS.md gives to a finished or partial milestone must be in the game: a
## player can go there, meet it, find it, learn it or hear it.

const Progress := preload("res://tests/content/test_progress.gd")
const Events := preload("res://tests/content/test_events.gd")
## Tracks that the code starts by itself, in scripts.
const CODE: PackedStringArray = ["res://scripts/core/main.gd", "res://scripts/world/world_screen.gd",
		"res://scripts/battle/battle_screen.gd", "res://scripts/voyage/voyage_screen.gd",
		"res://scripts/race/race_screen.gd", "res://scripts/ship/chart_screen.gd"]
## States that begin and end within one scene, and the dial that shows them on the map.
const MOMENTS: Dictionary[String, String] = {"driftlight/red night": "red_lanterns"}

## Kind of thing on a map and its id, for example "chest ch_vc_01".
var _placed: Dictionary[String, bool] = {}
## Map and music of every built map.
var _tracks: Dictionary[String, bool] = {}
## "beat b01", "shop shop_x", "music mus_x", "join caelen" and so on: what the events do.
var _done: Dictionary[String, bool] = {}
var _said_when := ""
var _code := ""
var _found: Dictionary[String, bool] = {}


func test_everything_of_a_closed_milestone_is_in_the_game() -> void:
	_read_maps()
	_read_events()
	_find_things()
	var states := Progress.statuses()
	var looked := 0
	for milestone: int in range(1, 9):
		if not ["partial", "done"].has(states[milestone]):
			continue
		for id: String in Progress.assigned(milestone):
			check(_is_in_the_game(id), "%s of milestone %d is not in the game" % [id, milestone])
			looked += 1
			if Content.has("quests", id):
				for step: int in Content.quest(id).steps.size():
					var goal := "goal.%s.%d" % [id, step]
					check(tr(goal) != goal, "the journal has no words for %s" % goal)
			elif Content.has("key_items", id):
				check(tr("key." + id) != "key." + id, "the bag has no words for " + id)
	check(looked > 0 or not states.values().has("done"), "ids were looked at")
	check(not _is_in_the_game("mus_obsidian_channel"), "something of a later milestone is not found")
	check(not _is_in_the_game("b17"), "nor is its beat")
	check(not _is_in_the_game("unbreakable_ward"), "nor a Sea-Sync that nothing has taught")
	check(not _is_in_the_game("boss_corin_catwalk"), "nor a fight with somebody whose picture is there already")
	check(not _is_in_the_game("driftlight/defiant"), "nor the next state of a village")
	check(not _is_in_the_game("tide_core_shard"), "nor a key item that nobody has given")


func _is_in_the_game(id: String) -> bool:
	if Content.has("beats", id):
		return _done.has("beat " + id)
	if Content.has("quests", id):
		return _done.has("quest %s %d" % [id, Content.quest(id).steps.size()])
	if Content.has("maps", id):
		return ResourceLoader.exists("res://scenes/maps/%s.tscn" % id)
	if Content.has("chests", id):
		return _placed.has("chest " + id)
	if Content.has("encounters", id):
		return _placed.has("fight " + id)
	if Content.has("npcs", id) or id == "gran_odile":
		return _placed.has("person " + id) and _done.has("talk " + id)
	if Content.has("islands", id):
		return Content.ids("maps").has("map_" + id) or _placed.has("island " + id)
	if Content.has("settlements", id):
		return _done.has("inn " + id) or _placed.has("settlement " + id)
	if Content.has("shops", id):
		return _done.has("shop " + id)
	if Content.has("characters", id):
		return Content.beat("b01").party.has(id) or _done.has("join " + id) \
				or (_done.has("place " + id) and _done.has("say " + id))
	if Content.has("enemies", id):
		return _found.has(id) and (_is_drawn("enemies/%s.png" % id) or _fights_as_a_character(id))
	if Content.has("items", id) or Content.has("gear", id):
		return _found.has(id) and _is_drawn("icons/%s/%s.png" % ["items" if Content.has("items", id) else "gear", id])
	if Content.has("key_items", id):
		return _found.has(id) and _is_drawn("icons/key_items/%s.png" % id)
	if Content.has("abilities", id):
		return _can_be_learned(Content.ability(id))
	if Content.has("sea_syncs", id):
		return _can_be_synced(Content.sea_sync(id))
	if id.begins_with("ship_"):
		return Array(Content.ids("beats")).any(func(beat: String) -> bool: return Content.beat(beat).sets.has(id) and _done.has("beat " + beat))
	if id.begins_with("mus_"):
		return _is_drawn("music/%s.ogg" % id) and (_tracks.has(id) or _done.has("music " + id) or _code.contains(id))
	if id.contains("/"):
		return _is_told(id.get_slice("/", 0), id.get_slice("/", 1).replace("_", " "))
	for who: String in Content.ids("characters"):
		for look: AppearanceDef in Content.character(who).appearances:
			if look.id == id:
				return _is_drawn("characters/%s/field_%s.png" % [who, id]) and _is_worn(who, id)
	return false


func _is_drawn(file: String) -> bool:
	return ResourceLoader.exists("res://assets/" + file)


## Varek is an enemy with the battle picture of a character.
func _fights_as_a_character(enemy: String) -> bool:
	return enemy.contains("varek") and CastArt.battle("varek") != null


func _is_worn(who: String, look: String) -> bool:
	return (CastArt.LOOKS.get(who, []) as Array).any(func(one: Array) -> bool: return one[0] == look)


## Level, story and quest abilities are given by the rules; field skills are used on the maps.
func _can_be_learned(ability: AbilityDef) -> bool:
	match ability.learn_type:
		"quest":
			return _done.has("quest %s %d" % [ability.learn_quest, Content.quest(ability.learn_quest).steps.size()])
		"story", "field":
			return ability.learn_beat == "" or _done.has("beat " + ability.learn_beat)
	return Content.character(ability.owner).abilities.has(ability.id)


## All partners can be in the party, whatever teaches it has happened, and it has its own picture.
func _can_be_synced(def: SeaSyncDef) -> bool:
	for partner: String in def.partners:
		if not (Content.beat("b01").party.has(partner) or _done.has("join " + partner)):
			return false
	if def.unlock_quest != "" and not _done.has("quest %s %d" % [def.unlock_quest, Content.quest(def.unlock_quest).steps.size()]):
		return false
	if def.usable_from_beat != "" and not _done.has("beat " + def.usable_from_beat):
		return false
	return _is_drawn("effects/%s.png" % def.id)


## A state of a village: people there are placed or speak by the flag that begins it. The first
## state begins with the game, so it is known by the flag that ends it. What begins with a finished quest may
## ask for its last step instead, and what is only seen in the middle of a scene has a dial.
func _is_told(place: String, state: String) -> bool:
	var states := Content.settlement(place).states
	for i: int in states.size():
		if states[i].state == state:
			var moment: String = MOMENTS.get("%s/%s" % [place, state], "")
			if moment != "":
				return _said_when.contains("dial:" + moment) and _done.has("turn " + moment)
			var quest := states[i].from_flag.trim_suffix("_done")
			if Content.has("quests", quest) and _said_when.contains("quest:%s>=%d" % [quest, Content.quest(quest).steps.size()]):
				return true
			if not ["", "game_started"].has(states[i].from_flag):
				return _said_when.contains(states[i].from_flag)
			return _said_when.contains("!" + states[i + 1].from_flag)
	return false


func _read_maps() -> void:
	for file: String in DirAccess.get_files_at("res://scenes/maps"):
		var map := (load("res://scenes/maps/" + file) as PackedScene).instantiate() as GameMap
		_tracks[map.music] = true
		for track: String in map.music_when.values():
			_tracks[track] = true
		_placed["island " + Content.map(map.id).island] = true
		_placed["settlement " + Content.map(map.id).settlement] = true
		for folder: String in ["Flat", "Stands"]:
			for one: Node in map.get_node(folder).get_children():
				if one is MapThing:
					_placed["%s %s" % [(one as MapThing).kind, (one as MapThing).id]] = true
					_said_when += (one as MapThing).condition + " "
		map.free()


func _read_events() -> void:
	for path: String in CODE:
		_code += FileAccess.get_file_as_string(path)
	for event: StoryEvent in (Events.new() as Events)._events():
		_done[event.on] = true
		_said_when += event.condition + " "
		for step: PackedStringArray in event.steps:
			var words := Steps.bare(step)
			_done[" ".join(words.slice(0, 3))] = true
			_done[" ".join(words.slice(0, 2))] = true


## Everything a player can come to own or fight.
func _find_things() -> void:
	for id: String in Content.ids("shops"):
		if _done.has("shop " + id):
			for entry: ShopEntry in Content.shop(id).stock:
				_found[entry.item] = true
	for id: String in Content.ids("chests"):
		if _placed.has("chest " + id):
			_found[Content.chest(id).item] = true
	for id: String in Content.ids("quests"):
		if _is_in_the_game(id):
			for item: String in Content.quest(id).reward_items:
				_found[item] = true
	for id: String in Content.ids("beats"):
		if _is_in_the_game(id):
			for item: String in Content.beat(id).items_gained:
				_found[item] = true
	for id: String in Content.ids("characters"):
		if _is_in_the_game(id):
			for item: String in Content.character(id).starting_gear + Content.character(id).quest_gear:
				_found[item] = true
	for id: String in Content.ids("key_items"):
		if _done.has("give " + id):
			_found[id] = true
	for id: String in Content.ids("encounters"):
		if _placed.has("fight " + id):
			for group: EnemyGroup in Content.encounter(id).groups:
				_found[group.enemy] = true
	for id: String in Content.ids("enemies"):
		if _done.has("battle " + id):
			_found[id] = true
		if _found.has(id):
			_found[Content.enemy(id).drop_item] = true
