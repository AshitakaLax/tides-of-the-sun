extends RefCounted
## Reads events written as text in `tools/events/<island>/*.txt`:
##
##     event b01_open
##     on enter map_verbena_shallows
##     if !static_seen
##     once
##       look ellie left
##       say ellie bright_smile Good morning, reef.
##       with walk champ 12 14
##       walk sophie 13 14
##
## `once` and `if` may be left out. Lines that begin with `//` are notes.

const STARTS: PackedStringArray = ["enter", "talk", "look", "step", "leave", "use", "after", "call", "meet", "greet", "trap", "breath"]

## Each has id, on, if, once, steps (Array of PackedStringArray, text still in English).
var events: Array[Dictionary] = []
var problems: PackedStringArray = []


func read_folder(folder: String) -> void:
	for file: String in DirAccess.get_files_at(folder):
		if file.ends_with(".txt"):
			_read(folder + "/" + file, file)


func _read(path: String, file: String) -> void:
	var number := 0
	var current: Dictionary = {}
	for line: String in FileAccess.get_file_as_string(path).split("\n"):
		number += 1
		var where := "%s:%d" % [file, number]
		if line.strip_edges() == "" or line.strip_edges().begins_with("//"):
			continue
		if line.begins_with("event "):
			current = {"id": line.trim_prefix("event ").strip_edges(), "on": "call", "if": "", "once": false,
					"steps": [] as Array[PackedStringArray], "where": where}
			if events.any(func(other: Dictionary) -> bool: return other["id"] == current["id"]):
				problems.append("%s: a second event '%s'" % [where, current["id"]])
			events.append(current)
		elif current.is_empty():
			problems.append(where + ": a line before the first event")
		elif line.begins_with("  "):
			_add_step(current, line.strip_edges(), where)
		elif line.begins_with("on "):
			current["on"] = line.trim_prefix("on ").strip_edges()
			if not STARTS.has((current["on"] as String).get_slice(" ", 0)):
				problems.append("%s: nothing starts with '%s'" % [where, current["on"]])
		elif line.begins_with("if "):
			current["if"] = line.trim_prefix("if ").strip_edges()
		elif line.strip_edges() == "once":
			current["once"] = true
		else:
			problems.append("%s: cannot read '%s'" % [where, line])


func _add_step(event: Dictionary, line: String, where: String) -> void:
	var step := PackedStringArray()
	if line.begins_with("with "):
		step.append("with")
		line = line.trim_prefix("with ")
	elif line.begins_with("here "):
		step.append("here")
		line = line.trim_prefix("here ")
	var name := line.get_slice(" ", 0)
	line = line.substr(name.length()).strip_edges()
	if not Steps.KNOWN.has(name) or (step.has("with") and not Steps.BESIDE.has(name)):
		problems.append("%s: no step '%s'" % [where, name])
		return
	step.append(name)
	for word: String in Steps.KNOWN[name]:
		if word == "text":
			if line == "":
				problems.append(where + ": there is no text")
			step.append(line)
			line = ""
		elif line != "":
			var value := line.get_slice(" ", 0)
			step.append(value)
			line = line.substr(value.length()).strip_edges()
		elif not word.ends_with("?"):
			problems.append("%s: %s needs %s" % [where, name, word])
	if line != "":
		problems.append("%s: too many words: '%s'" % [where, line])
	event["steps"].append(step)
