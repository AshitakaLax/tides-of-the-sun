class_name DialogueText
extends RefCounted
## Turns a line of the script into what the dialogue box shows: pages of three rows, and color for
## `*narration*` and `*emphasis*`.

const ROWS: int = 3
## Room for text beside a face, and without one.
const WIDTH_WITH_FACE: int = 212
const WIDTH: int = 286
const NARRATION := "#A9D0F5"
const EMPHASIS := "#FFDD92"
const FONT := preload("res://assets/fonts/tide.fnt")
const FONT_SIZE: int = 16


## Breaks a line at the ends of sentences, so that no page has more than three rows.
static func pages(text: String, width: int) -> PackedStringArray:
	var out := PackedStringArray()
	var page := ""
	for sentence: String in _sentences(text):
		var longer := sentence if page == "" else page + " " + sentence
		if page != "" and rows(longer, width) > ROWS:
			out.append(page)
			page = sentence
		else:
			page = longer
	out.append(page)
	# A mark that is open at the end of a page opens again on the next one.
	var is_open := false
	for i: int in out.size():
		var part := ("*" if is_open else "") + out[i]
		is_open = part.count("*") % 2 == 1
		out[i] = part + ("*" if is_open else "")
	return out


static func rows(text: String, width: int) -> int:
	var paragraph := TextParagraph.new()
	paragraph.width = width
	paragraph.add_string(text.replace("*", ""), FONT, FONT_SIZE)
	return paragraph.get_line_count()


static func to_bbcode(page: String) -> String:
	var color := NARRATION if page.begins_with("*") and page.ends_with("*") else EMPHASIS
	var out := ""
	var parts := page.replace("[", "[lb]").split("*")
	for i: int in parts.size():
		out += "[color=%s]%s[/color]" % [color, parts[i]] if i % 2 == 1 and parts[i] != "" else parts[i]
	return out


static func _sentences(text: String) -> PackedStringArray:
	var out := PackedStringArray()
	var from := 0
	for i: int in range(1, text.length()):
		if text[i] != " ":
			continue
		var last := i - 1
		while last > from and "*\"')".contains(text[last]):
			last -= 1
		if ".!?".contains(text[last]):
			out.append(text.substr(from, i - from))
			from = i + 1
	out.append(text.substr(from))
	return out
