extends TestCase
## Conditions the documents write in prose. Tables of numbers are easy to compare; these are
## the facts that could be lost without any number being wrong.

const ISLANDS := "story/islands"
const VILLAGES := "story/islands/villages"


## Every enemy a quest step names must be in one of that step's battles.
func test_quest_battles_have_every_enemy() -> void:
	var named := 0
	for file: String in DesignDoc.files(VILLAGES):
		var text := FileAccess.get_file_as_string("res://" + file)
		for id: String in Content.ids("quests"):
			var start := text.find("### %s:" % id)
			if start < 0:
				continue
			var steps := Content.quest(id).steps
			for found: RegExMatch in _all("(?m)^\\| (\\d+) \\| map_.*$", _until_heading(text, start)):
				var step := steps[int(found.get_string(1)) - 1]
				for enemy: RegExMatch in _all("en_\\w+", found.get_string()):
					named += 1
					var there := step.battles.any(func(battle: QuestBattle) -> bool:
						return battle.groups.any(func(group: EnemyGroup) -> bool:
							return group.enemy == enemy.get_string()))
					check(there, "%s step %s fights %s" % [id, found.get_string(1), enemy.get_string()])
	equal(named, 16, "enemies named in quest steps")


func test_quest_battles_that_differ_from_the_usual() -> void:
	equal(_battles("sq_kings_lost_shanty", 2), "en_security_drone x2, en_glass_wisp x1; en_security_drone x2, "
			+ "en_glass_wisp x1; en_security_drone x2, en_glass_wisp x1", "three battles in the museum")
	equal(_battles("sq_sunken_lighthouse", 3), "en_static_wraith x2; en_whirl_eel x2", "two battles")
	equal(_battles("sq_rogue_blueprint", 4), "en_brass_sentry x1 at 23, en_security_drone x2", "the shield-bot")
	equal(_battles("sq_tangled_aqueduct", 3), "en_vine_golem x2 at 21, en_cable_snake x2 at 21", "scaled")


## "at 90 marks" in a sentence is as binding as a row of a shop's table.
func test_everything_with_a_price_in_prose_is_sold() -> void:
	var count := 0
	for file: String in DesignDoc.files(VILLAGES):
		var town := file.get_file().trim_suffix(".md")
		for found: RegExMatch in _all("`?(it_\\w+)`? at (\\d+) marks", FileAccess.get_file_as_string("res://" + file)):
			count += 1
			var sold := false
			for id: String in Content.ids("shops"):
				if Content.shop(id).settlement == town:
					sold = sold or Content.shop(id).stock.any(func(entry: ShopEntry) -> bool:
						return entry.item == found.get_string(1) and entry.price == int(found.get_string(2)))
			check(sold, "%s sells %s" % [town, found.get_string()])
	equal(count, 2, "prices in prose")


func test_chests_that_open_later_say_when() -> void:
	for id: String in Content.ids("chests"):
		var chest := Content.chest(id)
		if chest.how.contains("after ") or chest.how.contains("from b"):
			check(chest.from_flag != "" or chest.from_quest != "", "%s opens later: %s" % [id, chest.how])


## A chest that names a party member needs them there, except where the words say otherwise.
func test_chests_that_name_someone_need_them() -> void:
	# Corin only comments on ch_mw_06. The hammock of ch_cay_long_nap is Sophie's, the chest is not.
	# ch_lc_02 and ch_cl_02 are Ellie's own things, and she is always there.
	const ONLY_MENTIONED: PackedStringArray = ["ch_mw_06", "ch_cay_long_nap", "ch_lc_02", "ch_cl_02", "ch_gw_03"]
	for id: String in Content.ids("chests"):
		var chest := Content.chest(id)
		for who: String in Content.ids("characters"):
			var named := RegEx.create_from_string("\\b%s\\b" % Content.character(who).display_name).search(chest.how)
			if named and chest.needs.is_empty() and not ONLY_MENTIONED.has(id):
				check(chest.needs_party.has(who), "%s needs %s: %s" % [id, who, chest.how])


## A cliff or a locked door stops people from both sides.
func test_gates_shut_both_ways() -> void:
	var gates := 0
	for id: String in Content.ids("maps"):
		for link: MapLink in Content.map(id).links:
			if link.map == "world_chart":
				continue
			for back: MapLink in Content.map(link.map).links:
				if back.map == id:
					equal(link.from_flag, back.from_flag, "gate between %s and %s" % [id, link.map])
					gates += 1 if link.from_flag != "" else 0
	equal(gates, 6, "gated ways, counted from both sides")


func test_maps_that_stay_closed() -> void:
	var count := 0
	for file: String in DesignDoc.files(ISLANDS):
		for row: Dictionary in DesignDoc.new(file).rows(["map_id", "what is there"]):
			var found := RegEx.create_from_string("closed until (sq_\\w+)").search(row["what is there"])
			if found:
				count += 1
				equal(Content.map(row["map_id"]).opens_with_quest, found.get_string(1), row["map_id"])
	equal(count, 1, "closed maps")


## Every sentence under a boss's heading is kept with that boss.
func test_boss_prose_is_kept() -> void:
	var kept := PackedStringArray()
	for id: String in Content.ids("enemies"):
		kept.append(Content.enemy(id).fight_text)
	var all := "\n".join(kept)
	var count := 0
	for file: String in DesignDoc.files(ISLANDS):
		var text := FileAccess.get_file_as_string("res://" + file)
		for head: RegExMatch in _all("(?mi)^### [^\\n]*(?:boss|battle): .*$", text):
			for line: String in _until_heading(text, head.get_start()).split("\n").slice(1):
				if line != "" and not line.begins_with("|"):
					count += 1
					check(all.contains(line), "%s: %s" % [head.get_string(), line])
	check(count >= 10, "boss prose was read")
	equal(Content.enemy("miniboss_magma_wyrm").ends_at_hp_percent, 25, "the wyrm leaves alive")
	equal(Content.enemy("miniboss_magma_wyrm").friendly_after, "sq_lava_lizard_friend_done", "or never fights")


func test_the_free_inn_waits_for_the_cure() -> void:
	var cove := Content.settlement("lantern_cove")
	equal([cove.inn_free_after, cove.inn_free_from], ["sq_missing_bone_cracker_done", "core_verbena_lent"], "flags")


func _battles(quest: String, step: int) -> String:
	var out := PackedStringArray()
	for battle: QuestBattle in Content.quest(quest).steps[step - 1].battles:
		var groups := PackedStringArray()
		for group: EnemyGroup in battle.groups:
			groups.append("%s x%d%s" % [group.enemy, group.count, " at %d" % group.level if group.level else ""])
		out.append(", ".join(groups))
	return "; ".join(out)


func _until_heading(text: String, start: int) -> String:
	var end := text.find("\n##", start + 4)
	return text.substr(start, end - start if end > 0 else -1)


func _all(pattern: String, text: String) -> Array[RegExMatch]:
	return RegEx.create_from_string(pattern).search_all(text)
