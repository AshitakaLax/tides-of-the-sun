extends TestCase
## Every id that one resource uses must exist somewhere.

const ELEMENTS: PackedStringArray = [
	"physical", "nature", "water", "wind", "fire", "light", "time", "static",
]
const TARGETS: PackedStringArray = [
	"one_enemy", "all_enemies", "random_enemies", "one_ally", "all_allies", "self", "field",
]
const KINDS: PackedStringArray = ["physical", "magic", "heal", "support", "passive", "field", "story"]
## Places in the canon that are neither a settlement nor a dungeon.
const OTHER_PLACES: PackedStringArray = ["windrunner", "epilogue", "mount_ignis", "obsidian_channel"]


func test_every_resource_loads_with_its_own_id() -> void:
	for kind: String in Content.index().ids:
		check(not Content.ids(kind).is_empty(), kind + " has entries")
		for id: String in Content.ids(kind):
			var res := load("res://data/%s/%s.tres" % [kind, id])
			check(res != null and res.get("id") == id, "%s/%s has the wrong id" % [kind, id])


func test_no_id_is_used_for_two_things() -> void:
	var seen: Dictionary[String, String] = {}
	for kind: String in Content.index().ids:
		# A Tide-Core is also a key item, under the same id on purpose.
		if kind == "cores":
			continue
		for id: String in Content.ids(kind):
			check(not seen.has(id), "%s is in %s and %s" % [id, kind, seen.get(id, "")])
			seen[id] = kind


func test_characters() -> void:
	for id: String in Content.ids("characters"):
		var who := Content.character(id)
		_all("abilities", who.abilities, id)
		_all("sea_syncs", who.sea_syncs, id)
		_all("gear", who.starting_gear, id)
		_all("enemies", who.boss_fights, id)
		_elements(who.weak_to, id)
		_elements(who.resists, id)
		check(who.appearances.size() >= 1, id + " has an appearance")
		check(who.expressions.has("neutral") or who.expressions.size() >= 5, id + " has expressions")
		check(FileAccess.file_exists("res://portraits/" + who.portrait), id + " has a portrait")
		for reward: String in who.quest_gear:
			check(_is_thing(reward), "%s: unknown reward %s" % [id, reward])
		for piece: String in who.starting_gear:
			check(Content.gear(piece).wearers.has(id), "%s starts with someone else's %s" % [id, piece])


func test_abilities_and_syncs() -> void:
	for id: String in Content.ids("abilities"):
		var ability := Content.ability(id)
		_one("characters", ability.owner, id)
		check(ELEMENTS.has(ability.element), "%s: element %s" % [id, ability.element])
		check(TARGETS.has(ability.target), "%s: target %s" % [id, ability.target])
		check(KINDS.has(ability.kind), "%s: kind %s" % [id, ability.kind])
		if ability.learn_type == "quest":
			_one("quests", ability.learn_quest, id)
		check((ability.learn_type == "level") == (ability.learn_level > 0), id + ": learn level")
	for id: String in Content.ids("sea_syncs"):
		var sync := Content.sea_sync(id)
		for partner: String in sync.partners:
			check(Content.character(partner).sea_syncs.has(id), "%s is missing from %s" % [id, partner])
		check(sync.unlock_level > 0 or Content.has("quests", sync.unlock_quest), id + ": unlock")


func test_enemies_and_encounters() -> void:
	for id: String in Content.ids("enemies"):
		var enemy := Content.enemy(id)
		if enemy.drop_item != "":
			_one("items", enemy.drop_item, id)
		_all("abilities", enemy.abilities, id)
		_all("characters", enemy.locked_party, id)
		_flag(enemy.friendly_after, id)
		_elements(enemy.weak_to, id)
		_elements(enemy.resists, id)
		for phase: BossPhase in enemy.phases:
			_all("abilities", phase.abilities, id)
	for id: String in Content.ids("encounters"):
		var encounter := Content.encounter(id)
		_one("maps", encounter.map, id)
		_groups(encounter.groups, id)


func test_treasure_and_shops() -> void:
	for id: String in Content.ids("chests"):
		var chest := Content.chest(id)
		_one("maps", chest.map, id)
		if chest.item != "":
			check(_is_thing(chest.item), "%s: unknown item %s" % [id, chest.item])
		_flag(chest.from_flag, id)
		_all("characters", chest.needs_party, id)
		if chest.from_quest != "":
			_one("quests", chest.from_quest, id)
			check(chest.from_step in range(1, Content.quest(chest.from_quest).steps.size() + 1), id + ": quest step")
		for need: String in chest.needs:
			check(Content.has("abilities", need) or Content.has("key_items", need) or need.begins_with("ship_"),
					"%s: unknown requirement %s" % [id, need])
	for id: String in Content.ids("shops"):
		var shop := Content.shop(id)
		_one("settlements", shop.settlement, id)
		for entry: ShopEntry in shop.stock:
			_flag(entry.from_flag, id)
			_flag(entry.until_flag, id)
			var listed := -1
			if Content.has("items", entry.item):
				listed = Content.item(entry.item).price
			elif Content.has("gear", entry.item):
				listed = Content.gear(entry.item).price
			equal(entry.price, listed, "%s: price of %s" % [id, entry.item])


func test_quests_and_beats() -> void:
	for id: String in Content.ids("quests"):
		var quest := Content.quest(id)
		_one("islands", quest.island, id)
		_one("settlements", quest.settlement, id)
		_all("characters", quest.needs_party, id)
		check(Content.has("npcs", quest.giver) or Content.has("characters", quest.giver), id + ": giver")
		for flag: String in [quest.opens_flag, quest.closes_flag, quest.done_flag]:
			check(flag != "", id + " has its flags")
			_flag(flag, id)
		for reward: String in quest.reward_items:
			check(_is_thing(reward), "%s: unknown reward %s" % [id, reward])
		for step: QuestStep in quest.steps:
			_one("maps", step.map, id)
			for battle: QuestBattle in step.battles:
				check(not battle.groups.is_empty(), id + ": a battle has enemies")
				_groups(battle.groups, id)
	for id: String in Content.ids("beats"):
		var beat := Content.beat(id)
		_all("characters", beat.party, id)
		_all("key_items", beat.items_gained, id)
		_all("key_items", beat.items_lost, id)
		check(not beat.maps.is_empty() or id == "b30", id + " has a place to happen")
		for map: String in beat.maps:
			check(map == "windrunner" or Content.has("maps", map), "%s: unknown map %s" % [id, map])
		if beat.boss != "":
			_one("enemies", beat.boss, id)
		if beat.optional_encounter != "":
			_one("enemies", beat.optional_encounter, id)
		for who: String in beat.must_be_active:
			check(beat.party.has(who), "%s: %s must be active but is not there" % [id, who])
		check(Content.has("settlements", beat.place) or OTHER_PLACES.has(beat.place) or _is_dungeon(beat.place),
				"%s: unknown place %s" % [id, beat.place])


func test_people_and_places() -> void:
	for id: String in Content.ids("npcs"):
		for spot: NpcSpot in Content.npc(id).spots:
			_one("maps", spot.map, id)
			_one("settlements", spot.settlement, id)
			equal(Content.map(spot.map).settlement, spot.settlement, id + " stands in the right settlement")
	for id: String in Content.ids("cores"):
		var core := Content.core(id)
		_one("npcs", core.lent_by, id)
		_one("enemies", core.boss, id)
		_one("key_items", id, id)
		check(_is_dungeon(core.place), "%s: unknown place %s" % [id, core.place])
	for id: String in Content.ids("islands"):
		var island := Content.island(id)
		_all("settlements", island.settlements, id)
		_all("quests", island.side_quests, id)
		_all("beats", island.beats, id)
		_one("enemies", island.boss, id)
		equal(island.palette.size(), 8, id + " palette")
	for id: String in Content.ids("settlements"):
		var place := Content.settlement(id)
		_one("islands", place.island, id)
		_flag(place.inn_free_after, id)
		for state: PlaceState in place.states:
			check(state.from_flag != "" or state.until_flag != "", "%s: state %s has no flag" % [id, state.label])
			_flag(state.from_flag, id)
			_flag(state.until_flag, id)


func _is_thing(id: String) -> bool:
	return Content.has("items", id) or Content.has("gear", id) or Content.has("key_items", id)


func _is_dungeon(id: String) -> bool:
	for island: String in Content.ids("islands"):
		if Content.island(island).dungeons.has(id):
			return true
	return false


func _one(kind: String, id: String, where: String) -> void:
	check(Content.has(kind, id), "%s: no %s called '%s'" % [where, kind, id])


func _all(kind: String, list: PackedStringArray, where: String) -> void:
	for id: String in list:
		_one(kind, id, where)


func _flag(flag: String, where: String) -> void:
	check(flag == "" or Content.index().flags.has(flag), "%s: unknown flag '%s'" % [where, flag])


func _elements(list: PackedStringArray, where: String) -> void:
	for element: String in list:
		check(ELEMENTS.has(element), "%s: unknown element %s" % [where, element])


func _groups(groups: Array[EnemyGroup], where: String) -> void:
	for group: EnemyGroup in groups:
		_one("enemies", group.enemy, where)
		check(group.count > 0, where + ": empty group")
