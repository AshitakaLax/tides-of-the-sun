class_name SaveFile
extends RefCounted
## Reads and writes one save as JSON. A save is written beside the old one, read back, and
## only then put in its place, so a crash or a flat battery cannot damage both.

const VERSION: int = 1
## Three slots for the player, the autosave, and the one offered before the point of no return.
const SLOTS: PackedStringArray = ["slot_1", "slot_2", "slot_3", "auto", "before_the_lock"]


static func path(dir: String, slot: String) -> String:
	return "%s/%s.json" % [dir, slot]


static func write(dir: String, slot: String, data: Dictionary) -> Error:
	assert(SLOTS.has(slot), "Unknown save slot " + slot)
	var err := DirAccess.make_dir_recursive_absolute(dir)
	if err != OK:
		return err
	var target := path(dir, slot)
	var temporary := target + ".tmp"
	data["version"] = VERSION
	var text := JSON.stringify(data, "\t")
	var file := FileAccess.open(temporary, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(text)
	file.flush()
	err = file.get_error()
	file.close()
	if err == OK and FileAccess.get_file_as_string(temporary) != text:
		err = ERR_FILE_CORRUPT
	if err != OK:
		DirAccess.remove_absolute(temporary)
		return err
	return DirAccess.rename_absolute(temporary, target)


## The saved data, or an empty dictionary when there is none that this version can read.
static func read(dir: String, slot: String) -> Dictionary:
	var file := path(dir, slot)
	if not FileAccess.file_exists(file):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(file)) != OK or not json.data is Dictionary:
		return {}
	var data: Dictionary = json.data
	var version := int(data.get("version", 0))
	if version < 1 or version > VERSION:
		return {}
	return data
