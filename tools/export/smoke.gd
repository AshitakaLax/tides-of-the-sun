extends SceneTree
## Plays the start of an exported game, because an export can lose what the project has.
##
##     godot --headless --path . --export-pack Android build/game.pck
##     cd <an empty folder> && godot --headless --main-pack <repo>/build/game.pck --script <repo>/tools/export/smoke.gd
##
## It compares the design data with the project, starts a new game with the confirm key, walks,
## saves, opens the menu, begins a battle, and opens every map and the screens of the ship. It exits with 1 when anything is wrong or Godot
## reports an error.

const PATIENCE: int = 60000

var _faults: PackedStringArray = []


class Catcher extends Logger:
	var found: PackedStringArray = []

	func _log_error(function: String, file: String, line: int, code: String, rationale: String,
			_editor: bool, type: int, _traces: Array[ScriptBacktrace]) -> void:
		if type != ErrorType.ERROR_TYPE_WARNING:
			found.append("%s (%s:%d in %s)" % [rationale if rationale != "" else code, file, line, function])


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var catcher := Catcher.new()
	OS.add_logger(catcher)
	OS.low_processor_usage_mode_sleep_usec = 1
	var session := root.get_node("GameSession")
	session.set("save_dir", "user://smoke_saves")
	DirAccess.make_dir_recursive_absolute("user://smoke_saves")
	# With a save from an earlier run the title would begin on Continue.
	for file: String in DirAccess.get_files_at("user://smoke_saves"):
		DirAccess.remove_absolute("user://smoke_saves/" + file)
	var project := (get_script() as Script).resource_path.get_base_dir().get_base_dir().get_base_dir()
	_check(ProjectSettings.globalize_path("res://").trim_suffix("/") != project, "run this from outside the project")
	for folder: String in ["data", "events"]:
		_compare(project, folder)
	await _play(session)
	OS.remove_logger(catcher)
	_faults.append_array(catcher.found)
	for fault: String in _faults:
		print("FAULT ", fault)
	print("The exported game %s." % ("starts, plays and saves" if _faults.is_empty() else "is broken"))
	quit(0 if _faults.is_empty() else 1)


## Every data file must have arrived as it is in the project.
func _compare(project: String, folder: String) -> void:
	var count := 0
	for file: String in _files(project + "/" + folder):
		var path := "res://" + file.trim_prefix(project + "/")
		_check(FileAccess.get_file_as_string(path) == FileAccess.get_file_as_string(file), path + " differs from the project")
		count += 1
	_check(count > 0, folder + " has files")
	print("%s: %d files compared" % [folder, count])


func _files(folder: String) -> PackedStringArray:
	var out := PackedStringArray()
	for file: String in DirAccess.get_files_at(folder):
		if file.ends_with(".tres"):
			out.append(folder + "/" + file)
	for inside: String in DirAccess.get_directories_at(folder):
		out.append_array(_files(folder + "/" + inside))
	return out


func _play(session: Node) -> void:
	var main := (load("res://scenes/main/main.tscn") as PackedScene).instantiate()
	root.add_child(main)
	var screen := main.get_node("Screen")
	if not await _until(func() -> bool: return screen.get_child_count() == 1 and not main.call("is_changing"), "the title"):
		return
	await _confirm()
	if not await _until(func() -> bool: return screen.get_child(0).has_method("set_map") and not main.call("is_changing"), "the first map"):
		return
	var world := screen.get_child(0)
	var party: Array = session.get("party").get("members")
	_check(party.size() == 3, "Ellie and the dogs are there, not %d" % party.size())
	_check(session.get("map") == "map_verbena_shallows", "the story begins on the reef")
	await _until(func() -> bool: return world.call("is_busy"), "the first scene")
	if not await _until(func() -> bool:
			_confirm()
			return not world.call("is_busy"), "the end of the first scene"):
		return
	var before: Vector2 = world.call("leader").position
	Input.action_press("move_right")
	await create_timer(0.6).timeout
	Input.action_release("move_right")
	await create_timer(0.3).timeout
	_check(world.call("leader").position.x > before.x, "Ellie walks")
	_check(session.call("save", "slot_1") == OK, "the game saves")
	session.call("new_game")
	_check(session.call("load_save", "slot_1"), "and loads")
	world.call("open_menu")
	await create_timer(0.3).timeout
	var overlay := world.get("overlay") as Node
	_check(overlay.get_child_count() == 1, "the menu opens")
	for page: String in ["items", "party", "gear", "status", "journal", "options"]:
		overlay.get_child(0).call("show_page", page)
		await process_frame
	for place: PackedStringArray in [["enc_vc_01", "verbena_shallows"], ["enc_mw_02", "mistwood_trail"], ["enc_ch_04", "vault_ring"]] as Array[PackedStringArray]:
		var battle := (load("res://scenes/battle/battle_screen.tscn") as PackedScene).instantiate()
		root.add_child(battle)
		battle.call("start", load("res://data/encounters/%s.tres" % place[0]).get("groups"), {"background": place[1]})
		await create_timer(2.0).timeout
		_check((battle.get("battle").get("enemies") as Array).size() > 0, "a battle has enemies")
		battle.free()
	overlay.get_child(0).free()
	await _tour(session, world)
	main.free()


## Every map that is built, and the screens that read files of their own.
func _tour(session: Node, world: Node) -> void:
	var count := 0
	for file: String in ResourceLoader.list_directory("res://scenes/maps"):
		var map := (load("res://scenes/maps/" + file) as PackedScene).instantiate()
		var spawn := ""
		for thing: Node in map.get_node("Stands").get_children():
			if spawn == "" and thing.get("kind") == "spawn":
				spawn = thing.get("id")
		map.free()
		world.call("set_map", file.get_basename(), spawn)
		await process_frame
		_check(session.get("map") == file.get_basename(), file + " opens")
		count += 1
	_check(count > 70, "only %d maps are in the export" % count)
	print("maps: %d opened" % count)
	for scene: String in ["race/race_screen", "ship/chart_screen", "ship/sailing_screen", "ui/bell_pad", "ui/keypad"]:
		var screen := (load("res://scenes/%s.tscn" % scene) as PackedScene).instantiate()
		root.add_child(screen)
		if screen.has_method("pick"):
			screen.call("pick", "port_brass")
		elif screen.has_method("play"):
			screen.call("play", PackedInt32Array([1, 2, 3]))
		elif screen.has_method("sail"):
			screen.call("sail", false)
		await create_timer(1.2).timeout
		screen.free()


## The Enter key works on buttons as well as in the game.
func _confirm() -> void:
	for pressed: bool in [true, false]:
		var key := InputEventKey.new()
		key.physical_keycode = KEY_ENTER
		key.keycode = KEY_ENTER
		key.pressed = pressed
		Input.parse_input_event(key)
		Input.flush_buffered_events()
		await process_frame


func _until(done: Callable, what: String) -> bool:
	var limit := Time.get_ticks_msec() + PATIENCE
	while not done.call():
		if Time.get_ticks_msec() > limit:
			_check(false, "waited too long for " + what)
			return false
		await process_frame
	return true


func _check(fine: bool, what: String) -> void:
	if not fine:
		_faults.append(what)
