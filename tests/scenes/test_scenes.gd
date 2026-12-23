extends TestCase
## Loads every scene, and drives the title screen the way a player does.

const Assets := preload("res://tests/content/test_assets.gd")
const MAIN := preload("res://scenes/main/main.tscn")
const TITLE := preload("res://scenes/title/title_screen.tscn")
const CARD := preload("res://scenes/ui/place_card.tscn")
const THEME := preload("res://assets/ui/game_theme.tres")

var _root_size: Vector2i


## The runner reports any error Godot logs here, such as a missing resource.
func test_every_scene_loads() -> void:
	for path: String in Assets.find_files("res://scenes", ["tscn"]):
		for used: String in ResourceLoader.get_dependencies(path):
			var file := used.get_slice("::", used.get_slice_count("::") - 1)
			check(ResourceLoader.exists(file), "%s needs %s" % [path, file])
		var scene := load(path) as PackedScene
		check(scene != null and scene.can_instantiate(), path + " loads")
		scene.instantiate().free()


func test_every_script_compiles() -> void:
	for path: String in Assets.find_files("res://scripts", ["gd"]):
		check((load(path) as GDScript).can_instantiate(), path + " compiles")


func test_title_starts_on_new_game() -> void:
	var title := await _title(Vector2i(426, 240))
	equal(title.get_viewport().gui_get_focus_owner(), title.get_node("Safe/Menu/NewGame"), "focus")
	check((title.get_node("Safe/Menu/Continue") as Button).disabled, "Continue is off without a save")
	await _press("move_down")
	equal(title.get_viewport().gui_get_focus_owner(), title.get_node("Safe/Menu/Exit"), "down skips Continue")


func test_title_starts_on_continue_when_there_is_a_save() -> void:
	DirAccess.make_dir_recursive_absolute(GameSession.save_dir)
	var file: String = GameSession.save_dir + "/slot_1.json"
	FileAccess.open(file, FileAccess.WRITE).store_string("{}")
	var title := await _title(Vector2i(426, 240))
	equal(title.get_viewport().gui_get_focus_owner(), title.get_node("Safe/Menu/Continue"), "focus")
	DirAccess.remove_absolute(file)


func test_title_by_keyboard_gamepad_and_touch() -> void:
	var title := await _title(Vector2i(426, 240))
	var chosen := PackedStringArray()
	title.new_game_chosen.connect(func() -> void: chosen.append("new"))
	title.exit_chosen.connect(func() -> void: chosen.append("exit"))
	var key := InputEventKey.new()
	key.physical_keycode = KEY_ENTER
	key.keycode = KEY_ENTER
	await _send(key)
	equal(chosen, PackedStringArray(["new"]), "Enter chooses New Game")
	var pad := InputEventJoypadButton.new()
	pad.button_index = JOY_BUTTON_A
	await _send(pad)
	equal(chosen, PackedStringArray(["new", "new"]), "the south button chooses New Game")
	var touch := InputEventScreenTouch.new()
	touch.position = (title.get_node("Safe/Menu/Exit") as Button).get_global_rect().get_center()
	await _send(touch)
	equal(chosen, PackedStringArray(["new", "new", "exit"]), "a tap chooses Exit")


## Cancel is also what Android's back button sends. One press must not close the game.
func test_back_asks_twice() -> void:
	var title := await _title(Vector2i(426, 240))
	var left := [0]
	title.exit_chosen.connect(func() -> void: left[0] += 1)
	await _press("cancel")
	equal(left[0], 0, "the first press moves to Exit")
	equal(title.get_viewport().gui_get_focus_owner(), title.get_node("Safe/Menu/Exit"), "focus")
	await _press("cancel")
	equal(left[0], 1, "the second press leaves")


func test_title_fits_every_width() -> void:
	for width: int in [320, 426, 533, 640]:
		var title := await _title(Vector2i(width, 240))
		var view := Rect2(0, 0, width, 240)
		var logo := (title.get_node("Safe/Logo") as Control).get_global_rect()
		check(view.encloses(logo), "the logo fits at %d" % width)
		var above := logo
		for button: Button in title.get_node("Safe/Menu").get_children():
			var area := button.get_global_rect()
			check(view.encloses(area), "%s fits at %d: %s" % [button.name, width, area])
			check(not area.intersects(above), "%s overlaps what is above it at %d" % [button.name, width])
			check(area.size.y >= ScreenFit.current_touch_row(), "%s is tall enough to tap" % button.name)
			above = area
		var picture := title.get_node("Picture/Back") as Sprite2D
		var area := picture.get_global_transform() * picture.get_rect()
		check(area.encloses(view), "the picture covers %d: %s" % [width, area])
		equal(area.position, area.position.round(), "the picture sits on whole pixels at %d" % width)
		clean_up()


## The tallest row the game ever uses must still leave room for the logo.
func test_menu_fits_with_the_largest_rows() -> void:
	var title := await _title(Vector2i(426, 240))
	for button: Button in title.get_node("Safe/Menu").get_children():
		button.custom_minimum_size.y = ScreenFit.MAX_ROW
	await tree.process_frame
	var menu := (title.get_node("Safe/Menu") as Control).get_global_rect()
	check(menu.end.y <= 240.0, "the menu ends on screen: %s" % menu)
	check(not menu.intersects((title.get_node("Safe/Logo") as Control).get_global_rect()), "the menu stays below the logo")


## The card is on screen before the fade ends. Keys must wait, or two fades would run at once.
func test_card_ignores_keys_until_the_fade_ends() -> void:
	_resize(Vector2i(426, 240))
	var main := show(MAIN.instantiate()) as Main
	await _until(func() -> bool: return not main.is_changing())
	await _press("confirm")
	await _until(func() -> bool: return main.get_node("Screen").get_child(0) is PlaceCard)
	check(main.is_changing(), "the card is still fading in")
	await _press("confirm")
	await _press("cancel")
	await _until(func() -> bool: return not main.is_changing())
	equal((main.get_node("Fade") as ColorRect).color.a, 0.0, "the fade ran to its end")
	check(main.get_node("Screen").get_child(0) is PlaceCard, "the card is still there")


func test_card_waits_while_the_game_is_paused() -> void:
	var card := show(CARD.instantiate()) as PlaceCard
	card.show_beat("b01")
	var timer := card.get_node("Hold") as Timer
	tree.paused = true
	var left := timer.time_left
	await tree.create_timer(0.2).timeout
	near(timer.time_left, left, "time left after a pause")
	tree.paused = false


func test_leaving_the_app_pauses_and_returning_resumes() -> void:
	var main := show(MAIN.instantiate()) as Main
	for pair: Array in [[Node.NOTIFICATION_APPLICATION_FOCUS_OUT, Node.NOTIFICATION_APPLICATION_FOCUS_IN],
			[Node.NOTIFICATION_APPLICATION_PAUSED, Node.NOTIFICATION_APPLICATION_RESUMED]]:
		main.notification(pair[0])
		check(tree.paused, "paused while away")
		main.notification(pair[1])
		check(not tree.paused, "running again")
	tree.paused = true
	main.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	main.notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	check(tree.paused, "a pause the player asked for stays")
	tree.paused = false


func test_android_back_reaches_the_title() -> void:
	_resize(Vector2i(426, 240))
	var main := show(MAIN.instantiate()) as Main
	await _until(func() -> bool: return not main.is_changing())
	main.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	Input.flush_buffered_events()
	await tree.process_frame
	equal(tree.root.gui_get_focus_owner(), main.get_node("Screen").get_child(0).get_node("Safe/Menu/Exit"), "focus")


func test_text_fits_and_has_glyphs() -> void:
	var font := THEME.default_font
	var translation := load("res://text/ui.po") as Translation
	for key: String in translation.get_message_list():
		var text := String(translation.get_message(key))
		check(text != "" and text != key, key + " has text")
		for i: int in text.length():
			check(font.has_char(text.unicode_at(i)), "the font has '%s' for %s" % [text[i], key])
	for id: String in Content.ids("beats"):
		var width := font.get_string_size(Content.beat(id).title, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		check(width <= 300.0, "the title of %s fits a 320 wide screen" % id)


func test_place_card_names_the_place() -> void:
	_resize(Vector2i(426, 240))
	var card := CARD.instantiate() as PlaceCard
	show(card)
	var ended := [0]
	card.finished.connect(func() -> void: ended[0] += 1)
	card.show_beat("b01")
	equal((card.get_node("Center/Lines/Place") as Label).text, "Verbena Cay", "place")
	equal((card.get_node("Center/Lines/Beat") as Label).text, "The Reef and the Bird", "beat")
	await _press("confirm")
	await _press("confirm")
	equal(ended[0], 1, "confirm ends the card once")


## From the entry scene: New Game shows the first beat's card and comes back to the title.
func test_new_game_from_the_entry_scene() -> void:
	_resize(Vector2i(426, 240))
	var main := show(MAIN.instantiate()) as Main
	await _until(func() -> bool: return main.get_node("Screen").get_child_count() == 1 and not main.is_changing())
	check(main.get_node("Screen").get_child(0) is TitleScreen, "the game opens on the title")
	await _press("confirm")
	await _until(func() -> bool: return main.get_node("Screen").get_child(0) is PlaceCard and not main.is_changing())
	await _press("confirm")
	await _until(func() -> bool: return main.get_node("Screen").get_child(0) is TitleScreen and not main.is_changing())
	check(main.get_node("Screen").get_child(0) is TitleScreen, "the card returns to the title")


func clean_up() -> void:
	super()
	if _root_size != Vector2i.ZERO:
		tree.root.size = _root_size


func _title(size: Vector2i) -> TitleScreen:
	_resize(size)
	var title := TITLE.instantiate() as TitleScreen
	title.theme = THEME
	show(title)
	await tree.process_frame
	await tree.process_frame
	return title


func _resize(size: Vector2i) -> void:
	if _root_size == Vector2i.ZERO:
		_root_size = tree.root.size
	tree.root.size = size


## Presses the first key of an action. Mapped events stand for every device; real ones have one.
func _press(action: String) -> void:
	for event: InputEvent in InputMap.action_get_events(action):
		if event is InputEventKey:
			var key := event.duplicate() as InputEventKey
			key.device = 0
			key.keycode = key.physical_keycode
			await _send(key)
			return


## Sends an event as pressed, then as released, through the same path as real input.
func _send(event: InputEvent) -> void:
	for pressed: bool in [true, false]:
		var step := event.duplicate() as InputEvent
		step.set("pressed", pressed)
		Input.parse_input_event(step)
		Input.flush_buffered_events()
		await tree.process_frame


func _until(done: Callable) -> void:
	var limit := Time.get_ticks_msec() + 10000
	while not done.call():
		if Time.get_ticks_msec() > limit:
			check(false, "waited too long")
			return
		await tree.process_frame
