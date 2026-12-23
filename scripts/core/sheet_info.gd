class_name SheetInfo
extends RefCounted
## The note beside a picture that says how large its frames are and what its rows show.


## Returns {"frame": Vector2i, "states": PackedStringArray}, or `usual` as the frame without a note.
static func of(picture: String, usual: Vector2i) -> Dictionary:
	var path := picture.get_basename() + ".json"
	if not FileAccess.file_exists(path):
		return {"frame": usual, "states": PackedStringArray()}
	var note: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not note is Dictionary or not note.has("frame"):
		push_error("%s does not say how large a frame is" % path)
		return {"frame": usual, "states": PackedStringArray()}
	return {"frame": Vector2i(int(note["frame"][0]), int(note["frame"][1])),
			"states": PackedStringArray(note.get("states", []) as Array)}
