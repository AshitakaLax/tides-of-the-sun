extends SceneTree
## Writes data/**/*.tres from tools/data/content.json.
##
##     godot --headless --path . --script res://tools/data/build_resources.gd
##
## Running it twice gives identical files: Godot's random resource ids are replaced by
## numbers, and files that no longer have a source are removed.

const SOURCE := "res://tools/data/content.json"
const OUT := "res://data"

## Folder under data/ to the script of its resources. The JSON uses the same names.
var kinds: Dictionary[String, GDScript] = {
	"beats": BeatDef, "quests": QuestDef, "characters": CharacterDef, "abilities": AbilityDef,
	"sea_syncs": SeaSyncDef, "gear": GearDef, "key_items": KeyItemDef, "items": ItemDef,
	"islands": IslandDef, "settlements": SettlementDef, "maps": MapDef, "chests": ChestDef,
	"npcs": NpcDef, "shops": ShopDef, "cores": CoreDef, "enemies": EnemyDef,
	"encounters": EncounterDef,
}

var _written: Dictionary[String, bool] = {}
var _failed: bool = false


func _initialize() -> void:
	var content: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SOURCE))
	var index := ContentIndex.new()
	index.canon_version = content["canon_version"]
	for flag: Dictionary in content["flags"]:
		index.flags[flag["id"]] = flag["set_by"]
	for kind: String in kinds:
		var ids := PackedStringArray()
		for row: Dictionary in content[kind]:
			ids.append(row["id"])
			_save(_make(kinds[kind], row, "%s/%s" % [kind, row["id"]]), "%s/%s/%s.tres" % [OUT, kind, row["id"]])
		index.ids[kind] = ids
	_save(index, OUT + "/index.tres")
	_remove_leftovers(OUT)
	print("%d resources written to %s" % [_written.size(), OUT])
	quit(1 if _failed else 0)


## Builds one resource and fills every property the JSON row names. A name the script does
## not have is an error, so the two can never drift apart quietly.
func _make(script: GDScript, row: Dictionary, where: String) -> Resource:
	var res: Resource = script.new()
	var props: Dictionary[String, Dictionary] = {}
	for p: Dictionary in res.get_property_list():
		if p["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE:
			props[p["name"]] = p
	for key: String in row:
		if not props.has(key):
			_fail("%s: %s has no property '%s'" % [where, script.get_global_name(), key])
			continue
		_assign(res, props[key], row[key], where + "." + key)
	return res


func _assign(res: Resource, prop: Dictionary, value: Variant, where: String) -> void:
	var name: String = prop["name"]
	var current: Variant = res.get(name)
	match prop["type"]:
		TYPE_PACKED_STRING_ARRAY:
			res.set(name, PackedStringArray(value as Array))
		TYPE_INT:
			if value != floorf(value as float):
				_fail("%s: %s is not a whole number" % [where, value])
			res.set(name, int(value))
		TYPE_ARRAY:
			var list: Array = current
			var script: GDScript = list.get_typed_script()
			for i: int in (value as Array).size():
				list.append(_make(script, value[i], "%s[%d]" % [where, i]))
			res.set(name, list)
		TYPE_DICTIONARY:
			var dict: Dictionary = current
			for key: String in value:
				match dict.get_typed_value_builtin():
					TYPE_COLOR: dict[key] = Color(value[key] as String)
					TYPE_INT: dict[key] = int(value[key])
					_: dict[key] = value[key]
			res.set(name, dict)
		TYPE_OBJECT:
			res.set(name, _make(StatBlock, value, where))
		_:
			if typeof(value) != prop["type"] and not (value is float and prop["type"] == TYPE_FLOAT):
				_fail("%s: wrong type for %s" % [where, value])
			res.set(name, value)


func _save(res: Resource, path: String) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var temp := "user://build_resource.tres"
	var err := ResourceSaver.save(res, temp)
	if err != OK:
		_fail("%s: %s" % [path, error_string(err)])
		return
	var text := _stable(FileAccess.get_file_as_string(temp))
	_written[path] = true
	if FileAccess.file_exists(path) and FileAccess.get_file_as_string(path) == text:
		return
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()


## Replaces the random parts of Godot's text format with numbers in order of appearance.
func _stable(text: String) -> String:
	var uid := RegEx.create_from_string(" uid=\"uid://[a-z0-9]+\"")
	text = uid.sub(text, "", true)
	var ids := RegEx.create_from_string("\\[(?:ext|sub)_resource [^\\]]*?\\bid=\"([^\"]+)\"\\]")
	var n := 0
	for found: RegExMatch in ids.search_all(text):
		n += 1
		text = text.replace("\"%s\"" % found.get_string(1), "\"%d\"" % n)
	return text


func _remove_leftovers(dir: String) -> void:
	for sub: String in DirAccess.get_directories_at(dir):
		_remove_leftovers(dir + "/" + sub)
	for file: String in DirAccess.get_files_at(dir):
		var path := dir + "/" + file
		if file.ends_with(".tres") and not _written.has(path):
			print("removing ", path)
			DirAccess.remove_absolute(path)


func _fail(message: String) -> void:
	_failed = true
	printerr(message)
