extends TestCase
## The order of the story: flags, party and quest windows.


func test_thirty_beats_in_order() -> void:
	var ids := Content.ids("beats")
	equal(ids.size(), 30, "number of beats")
	for i: int in ids.size():
		equal(ids[i], "b%02d" % (i + 1), "beat order")


func test_needs_are_set_by_an_earlier_beat() -> void:
	var set_so_far: Dictionary[String, String] = {}
	for id: String in Content.ids("beats"):
		var beat := Content.beat(id)
		for flag: String in beat.needs:
			check(set_so_far.has(flag), "%s needs %s, which no earlier beat sets" % [id, flag])
		for flag: String in beat.sets:
			check(not set_so_far.has(flag), "%s and %s both set %s" % [id, set_so_far.get(flag, ""), flag])
			set_so_far[flag] = id


func test_party_follows_who_joins_and_leaves() -> void:
	for who: String in Content.ids("characters"):
		var character := Content.character(who)
		if character.kind == "boss":
			continue
		for id: String in Content.ids("beats"):
			var here := id >= character.join_beat
			if character.leave_beat != "" and id > character.leave_beat:
				here = character.return_beat != "" and id >= character.return_beat
			# Caelen holds the brace alone in b20, so the canon leaves him out of that party.
			if who == "caelen" and id == "b20":
				here = false
			equal(Content.beat(id).party.has(who), here, "%s in the party of %s" % [who, id])


func test_quests_open_before_they_close() -> void:
	equal(Content.ids("quests").size(), 13, "number of side quests")
	var hope := 0
	for id: String in Content.ids("quests"):
		var quest := Content.quest(id)
		var opens := Content.index().flags[quest.opens_flag]
		var closes := Content.index().flags[quest.closes_flag]
		check(opens < closes, "%s opens in %s and closes in %s" % [id, opens, closes])
		for who: String in quest.needs_party:
			check(Content.character(who).join_beat <= opens, "%s: %s has joined by %s" % [id, who, opens])
		check(quest.steps.size() >= 3, id + " has its steps")
		hope += quest.hope
	equal(hope, 50, "Hope Gauge points from side quests")


func test_caelen_is_absent_from_b21_to_b26() -> void:
	for i: int in range(21, 27):
		check(not Content.beat("b%02d" % i).party.has("caelen"), "Caelen in b%02d" % i)
