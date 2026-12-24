extends TestCase
## Pages and colors of the dialogue box.


func test_a_short_line_is_one_page() -> void:
	equal(DialogueText.pages("Good morning, reef.", 212), PackedStringArray(["Good morning, reef."]), "one page")


func test_a_long_line_breaks_between_sentences() -> void:
	var text := "One sentence that is quite long by itself, really. And a second one that is just as long, or longer. And a third one that nobody asked for. And the fourth!"
	var pages := DialogueText.pages(text, 212)
	check(pages.size() > 1, "more than one page")
	equal(" ".join(pages), text, "nothing is lost")
	for page: String in pages:
		check(".!".contains(page[-1]), "a page ends with a sentence: " + page)
		check(DialogueText.rows(page, 212) <= DialogueText.ROWS, "three rows at most")


func test_narration_stays_narration_on_every_page() -> void:
	var text := "*The great turtle came up through the pool and looked at them for a long time. Then she sighed, and it sounded like the sea. Then she slept, and nobody dared to move a foot.*"
	var pages := DialogueText.pages(text, 212)
	check(pages.size() > 1, "more than one page")
	for page: String in pages:
		check(page.begins_with("*") and page.ends_with("*"), "marked as narration: " + page)
		check(DialogueText.to_bbcode(page).contains(DialogueText.NARRATION), "in its color")


func test_emphasis_gets_a_color_and_no_star_is_shown() -> void:
	var shown := DialogueText.to_bbcode("What's *wrong* with you?")
	check(not shown.contains("*"), "no star")
	check(shown.contains("[color=%s]wrong[/color]" % DialogueText.EMPHASIS), "colored")
