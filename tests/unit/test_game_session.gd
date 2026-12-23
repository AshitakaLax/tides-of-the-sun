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
