extends RefCounted
## Saves a resource as text that is the same every time. Godot puts random ids into its files,
## and lists the files it needs in an order that depends on what it saved before. Here they are
## sorted by path, and the ids become numbers in order of appearance.

static func save(res: Resource, path: String) -> Error:
	# Every checkout of this repo shares one user folder, so two builds at once need two names.
	var temp := "user://stable_text_%d.%s" % [OS.get_process_id(), path.get_extension()]
	var err := ResourceSaver.save(res, temp)
	if err != OK:
		return err
	var text := _numbered(FileAccess.get_file_as_string(temp))
	DirAccess.remove_absolute(temp)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if FileAccess.file_exists(path) and FileAccess.get_file_as_string(path) == text:
		return OK
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(text)
	return OK


static func _numbered(text: String) -> String:
	text = RegEx.create_from_string(" uid=\"uid://[a-z0-9]+\"").sub(text, "", true)
	text = RegEx.create_from_string(" unique_id=\\d+").sub(text, "", true)
	text = _sorted(text)
	var ids := RegEx.create_from_string("\\[(?:ext|sub)_resource [^\\]]*?\\bid=\"([^\"]+)\"\\]")
	var n := 0
	for found: RegExMatch in ids.search_all(text):
		n += 1
		text = text.replace("\"%s\"" % found.get_string(1), "\"%d\"" % n)
	return text


static func _sorted(text: String) -> String:
	var lines := text.split("\n")
	var needed: Array[String] = []
	var first := -1
	for i: int in lines.size():
		if lines[i].begins_with("[ext_resource "):
			first = i if first < 0 else first
			needed.append(lines[i])
	needed.sort_custom(func(a: String, b: String) -> bool: return a.get_slice(" path=", 1) < b.get_slice(" path=", 1))
	for i: int in needed.size():
		lines[first + i] = needed[i]
	return "\n".join(lines)
