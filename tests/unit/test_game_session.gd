extends TestCase

const Session := preload("res://scripts/core/game_session.gd")


func test_flags_are_set_once() -> void:
	var session := show(Session.new()) as Session
	var seen := PackedStringArray()
	session.flag_set.connect(func(flag: String) -> void: seen.append(flag))
	check(not session.has_flag("static_seen"), "a new run has no flags")
	session.set_flag("static_seen")
	session.set_flag("static_seen")
	check(session.has_flag("static_seen"), "the flag is set")
	equal(seen, PackedStringArray(["static_seen"]), "the signal comes once")
	session.new_game()
	check(not session.has_flag("static_seen"), "a new game clears the flags")


func test_beats_open_in_order() -> void:
	var session := show(Session.new()) as Session
	for id: String in Content.ids("beats"):
		var beat := Content.beat(id)
		check(session.can_start(beat), id + " can start when every earlier beat is done")
		for flag: String in beat.sets:
			session.set_flag(flag)
		check(not session.can_start(beat), id + " does not start twice")


func test_only_finished_saves_count() -> void:
	var session := show(Session.new()) as Session
	session.save_dir = "user://test_saves/session"
	DirAccess.make_dir_recursive_absolute(session.save_dir)
	check(not session.has_save(), "an empty folder")
	for name: String in ["slot_1.json.tmp", "slot_1.json"]:
		var file := session.save_dir + "/" + name
		FileAccess.open(file, FileAccess.WRITE).store_string("{}")
		equal(session.has_save(), name.ends_with(".json"), name)
		DirAccess.remove_absolute(file)


func test_hope_gauge_runs_from_50_to_100() -> void:
	var session := show(Session.new()) as Session
	equal(session.hope(), 0, "a new run")
	for id: String in Content.ids("beats"):
		for flag: String in Content.beat(id).sets:
			session.set_flag(flag)
	equal(session.hope(), 50, "the five First Voices")
	for id: String in Content.ids("quests"):
		session.set_flag(Content.quest(id).done_flag)
	equal(session.hope(), 100, "with every side quest")


func test_a_save_brings_everything_back() -> void:
	var session := show(Session.new()) as Session
	session.save_dir = "user://test_saves/round_trip"
	session.new_game()
	session.set_flag("game_started")
	session.party.join("caelen")
	session.party.member("ellie").gain_xp(25)
	session.party.member("champ").hp = 7
	session.bag.add("it_mango", 3)
	session.bag.add("copper_band")
	session.bag.equip(session.party.member("sophie"), "copper_band")
	session.bag.add("tide_compass")
	session.bag.earn(123)
	session.quest_steps["sq_missing_bone_cracker"] = 2
	session.used["ch_vc_01"] = true
	session.map = "map_lantern_cove"
	session.spawn = "bell"
	session.playtime = 61.5
	equal(session.save("slot_2"), OK, "saving")
	check(not FileAccess.file_exists("user://test_saves/round_trip/slot_2.json.tmp"), "no temporary file is left")

	var other := show(Session.new()) as Session
	other.save_dir = session.save_dir
	other.new_game()
	check(other.load_save("slot_2"), "loading")
	equal(other.party.to_save(), session.party.to_save(), "the party")
	equal(other.bag.to_save(), session.bag.to_save(), "the bag")
	equal(other.flags, session.flags, "the flags")
	equal(other.quest_steps, session.quest_steps, "the quests")
	equal(other.used, session.used, "opened chests")
	equal([other.map, other.spawn, other.playtime], ["map_lantern_cove", "bell", 61.5], "the place and time")
	DirAccess.remove_absolute(session.save_dir + "/slot_2.json")


func test_damaged_saves_are_refused() -> void:
	var session := show(Session.new()) as Session
	session.save_dir = "user://test_saves/damaged"
	session.new_game()
	session.bag.earn(9)
	check(not session.load_save("slot_1"), "a missing file")
	session.save("slot_1")
	var file := session.save_dir + "/slot_1.json"
	var good := FileAccess.get_file_as_string(file)
	var bad: Dictionary[String, String] = {
		"half a file": good.left(good.length() / 2),
		"not JSON": "hello",
		"a list": "[1, 2]",
		"an unknown person": good.replace("\"champ\"", "\"chimp\""),
		"unknown gear": good.replace("lantern_branch", "lantern_twig"),
		"an unknown map": good.replace("map_verbena_shallows", "map_nowhere"),
		"a save from a later version": good.replace("\"version\": 1", "\"version\": 99"),
	}
	for what: String in bad:
		check(bad[what] != good, what + " differs from the good save")
		FileAccess.open(file, FileAccess.WRITE).store_string(bad[what])
		check(not session.load_save("slot_1"), what)
		equal(session.bag.marks, 9, "the run goes on after " + what)
	FileAccess.open(file, FileAccess.WRITE).store_string(good)
	check(session.load_save("slot_1"), "the good save still loads")
	DirAccess.remove_absolute(file)
