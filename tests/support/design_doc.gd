class_name DesignDoc
extends RefCounted
## Reads tables straight from the markdown design documents, without the Python converter,
## so that tests can compare data/ with its source.

var path: String
var _rows: Array[Dictionary] = []


func _init(document: String) -> void:
	path = document
	var lines := FileAccess.get_file_as_string("res://" + document).split("\n")
	var head := PackedStringArray()
	for i: int in lines.size():
		var line := lines[i]
		if not line.begins_with("|"):
			head = []
		elif head.is_empty():
			head = _cells(line)
		elif not line.begins_with("|---"):
			var row: Dictionary[String, String] = {}
			var cells := _cells(line)
			for c: int in head.size():
				row[head[c]] = cells[c]
			_rows.append(row)


## Every row of every table that has all of `columns`.
func rows(columns: PackedStringArray) -> Array[Dictionary]:
	return _rows.filter(func(row: Dictionary) -> bool: return row.has_all(columns))


static func _cells(line: String) -> PackedStringArray:
	var out := PackedStringArray()
	for cell: String in line.strip_edges().trim_prefix("|").trim_suffix("|").split("|"):
		out.append(cell.strip_edges().trim_prefix("`").trim_suffix("`"))
	return out


static func files(dir: String) -> PackedStringArray:
	var out := PackedStringArray()
	for file: String in DirAccess.get_files_at("res://" + dir):
		if file.ends_with(".md") and file != "README.md":
			out.append(dir + "/" + file)
	return out
