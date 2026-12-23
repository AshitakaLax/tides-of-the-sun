extends RefCounted
## Builds events/<island>.tres and text/events.po from the texts in tools/events. Run it with
## tools/build.gd. Running it twice gives identical files.

const EventText := preload("res://tools/events/event_text.gd")
const StableText := preload("res://tools/shared/stable_text.gd")
const HEADER := """# What people say. Made by tools/events/build_events.gd from the texts beside it.
msgid ""
msgstr ""
"Project-Id-Version: Tides of the Sun-Key\\n"
"Language: en\\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=UTF-8\\n"
"Content-Transfer-Encoding: 8bit\\n"
"""


## Returns false when something is wrong with a text.
func build_all() -> bool:
	var failed := false
	var po := HEADER
	var count := 0
	for island: String in DirAccess.get_directories_at("res://tools/events"):
		var text := EventText.new()
		text.read_folder("res://tools/events/" + island)
		for problem: String in text.problems:
			printerr(problem)
			failed = true
		var book := EventBook.new()
		for from: Dictionary in text.events:
			var event := StoryEvent.new()
			event.id = from["id"]
			event.on = from["on"]
			event.condition = from["if"]
			event.once = from["once"]
			var line := 0
			for step: PackedStringArray in from["steps"]:
				var name := step[1] if step[0] == "with" else step[0]
				if Steps.KNOWN[name].has("text"):
					line += 1
					var key := "%s.%d" % [event.id, line]
					po += "\nmsgid \"%s\"\nmsgstr \"%s\"\n" % [key, step[-1].c_escape().replace("\\'", "'")]
					step[-1] = key
				event.steps.append(step)
			book.events.append(event)
			count += 1
		var err: Error = StableText.save(book, "res://events/%s.tres" % island)
		if err != OK:
			printerr("%s: %s" % [island, error_string(err)])
			failed = true
	var file := FileAccess.open("res://text/events.po", FileAccess.WRITE)
	file.store_string(po)
	file.close()
	print("%d events written" % count)
	return not failed
