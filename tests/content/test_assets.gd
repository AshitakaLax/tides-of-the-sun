extends TestCase
## docs/ASSETS.csv must list what the game uses, and finished milestones may use nothing unfinished.

const Progress := preload("res://tests/content/test_progress.gd")
const MANIFEST := "res://docs/ASSETS.csv"
const STATES: PackedStringArray = ["todo", "draft", "final"]
## Files under assets/ that belong to a listed asset or hold no art of their own.
const COMPANIONS: PackedStringArray = ["res://assets/fonts/tide.fnt", "res://assets/ui/game_theme.tres",
		"res://assets/music/loops.json", "res://assets/sounds/loops.json"]


func test_rows_are_valid() -> void:
	var ids: Dictionary[String, bool] = {}
	var files: Dictionary[String, bool] = {}
	var rows := _rows()
	check(rows.size() > 500, "the manifest was read")
	for row: Dictionary in rows:
		var id: String = row["asset_id"]
		check(not ids.has(id), id + " is listed twice")
		check(not files.has(row["file"]), row["file"] + " belongs to two assets")
		check(STATES.has(row["state"]), "%s has the unknown state '%s'" % [id, row["state"]])
		check(int(row["milestone"]) in range(0, 10), id + " has no milestone")
		ids[id] = true
		files[row["file"]] = true
		if row["state"] != "todo":
			check(FileAccess.file_exists("res://" + row["file"]), "%s is %s but has no file" % [id, row["state"]])


func test_closed_milestones_have_only_final_assets() -> void:
	var states := Progress.statuses()
	var rows := _rows()
	for row: Dictionary in rows:
		var milestone := int(row["milestone"])
		if states[milestone] == "done":
			equal(row["state"], "final", "%s of closed milestone %d" % [row["asset_id"], milestone])
		elif states[milestone] == "partial":
			check(row["state"] != "todo", "%s of milestone %d is made" % [row["asset_id"], milestone])
	check(not rows.is_empty(), "the manifest was read")


## Everything a shipped scene or script loads must exist, be listed, and be more than a plan.
func test_used_assets_are_listed() -> void:
	var state: Dictionary[String, String] = {}
	for row: Dictionary in _rows():
		state["res://" + row["file"]] = row["state"]
	var used := _used_assets()
	check(used.size() > 10, "the scenes use assets")
	for path: String in used:
		if path.contains("%s"):
			var shape := RegEx.create_from_string("^" + path.replace(".", "\\.").replace("%s", "[a-z0-9_]+") + "$")
			check(state.keys().any(func(file: String) -> bool: return state[file] != "todo" and shape.search(file) != null),
					"%s uses %s, but the manifest has no such file that is made" % [used[path], path])
			continue
		check(FileAccess.file_exists(path), "%s uses %s, which does not exist" % [used[path], path])
		if not _is_companion(path, state):
			check(state.get(path, "todo") != "todo", "%s uses %s, which is not made in the manifest" % [used[path], path])


func test_every_asset_file_is_listed() -> void:
	var listed: Dictionary[String, String] = {}
	for row: Dictionary in _rows():
		listed["res://" + row["file"]] = row["state"]
	for path: String in find_files("res://assets", ["import", "uid"], true):
		check(listed.has(path) or _is_companion(path, listed), path + " is not in docs/ASSETS.csv")


## The code names sounds and tracks by their id alone.
func test_sounds_in_the_code_exist() -> void:
	var call_of := RegEx.create_from_string("Sound\\.(play|music)(?:\\.bind)?\\(\"([a-z0-9_]+)\"(?! \\+)")
	var seen := 0
	for path: String in find_files("res://scripts", ["gd"]):
		for found: RegExMatch in call_of.search_all(FileAccess.get_file_as_string(path)):
			var folder := "sounds" if found.get_string(1) == "play" else "music"
			var file := "res://assets/%s/%s.ogg" % [folder, found.get_string(2)]
			check(FileAccess.file_exists(file), "%s plays %s, which does not exist" % [path, file])
			seen += 1
	check(seen > 20, "the code plays sounds")


## A .json or .tres of the same name beside a listed picture tells its frames or its tiles.
static func _is_companion(path: String, listed: Dictionary[String, String]) -> bool:
	return COMPANIONS.has(path) or (path.get_extension() in ["json", "tres"] and listed.has(path.get_basename() + ".png"))


## Files under `dir` whose extension is in `extensions`, or is not, when `except` is true.
static func find_files(dir: String, extensions: PackedStringArray, except: bool = false) -> PackedStringArray:
	var out := PackedStringArray()
	for file: String in DirAccess.get_files_at(dir):
		if extensions.has(file.get_extension()) != except:
			out.append(dir + "/" + file)
	for child: String in DirAccess.get_directories_at(dir):
		out.append_array(find_files(dir + "/" + child, extensions, except))
	return out


## Asset path to the first shipped file that mentions it. Scripts fill in the %s of some.
func _used_assets() -> Dictionary[String, String]:
	var out: Dictionary[String, String] = {}
	var path := RegEx.create_from_string("res://assets/[A-Za-z0-9_/.%]+")
	var files := find_files("res://scenes", ["tscn", "tres"])
	files.append_array(find_files("res://scripts", ["gd"]))
	files.append_array(find_files("res://assets", ["tres"]))
	files.append_array(["res://project.godot", "res://export_presets.cfg"])
	for file: String in files:
		for found: RegExMatch in path.search_all(FileAccess.get_file_as_string(file)):
			out.get_or_add(found.get_string(), file)
	return out


func _rows() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var file := FileAccess.open(MANIFEST, FileAccess.READ)
	var head := file.get_csv_line()
	while file.get_position() < file.get_length():
		var cells := file.get_csv_line()
		var row: Dictionary[String, String] = {}
		for i: int in head.size():
			row[head[i]] = cells[i]
		out.append(row)
	return out


## Sines and angles differ in the last digit from one processor to the next. `tools/art/steady.py`
## leaves that digit out, so that every computer draws the same pictures.
func test_art_tools_calculate_the_same_everywhere() -> void:
	var loose := RegEx.create_from_string("\\b(np|math)\\.(sin|cos|tan|arcsin|arccos|arctan2?|asin|acos|atan2?|exp|power|pow)\\(")
	var seen := 0
	for file: String in DirAccess.get_files_at("res://tools/art"):
		if not file.ends_with(".py") or file == "steady.py":
			continue
		seen += 1
		var found := loose.search(FileAccess.get_file_as_string("res://tools/art/" + file))
		check(found == null, "%s uses %s instead of steady" % [file, found.get_string() if found != null else ""])
	check(seen > 50, "the art tools were read")
