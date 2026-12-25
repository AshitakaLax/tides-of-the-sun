class_name ScreenTest
extends TestCase
## Base of the tests that use a screen the way a player does.

const THEME := preload("res://assets/ui/game_theme.tres")
const CREW: PackedStringArray = ["ellie", "champ", "sophie", "caelen", "tessa", "corin"]
## 48dp in game pixels on common phones: 1080x2400 at 420 dpi, at 480 dpi, and 720x1600 at 320 dpi.
const ROWS: PackedInt32Array = [32, 36]
const WIDTHS: PackedInt32Array = [320, 426, 533]

var _root_size: Vector2i


func clean_up() -> void:
	super()
	if _root_size != Vector2i.ZERO:
		tree.root.size = _root_size
	ScreenFit.forced_row = 0
	Engine.time_scale = 1.0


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


## Holds a key down for some time.
func _hold(key: InputEventKey, seconds: float) -> void:
	for pressed: bool in [true, false]:
		var step := key.duplicate() as InputEventKey
		step.device = 0
		step.keycode = step.physical_keycode
		step.pressed = pressed
		Input.parse_input_event(step)
		Input.flush_buffered_events()
		await tree.create_timer(seconds if pressed else 0.05).timeout


func _until(done: Callable) -> void:
	var limit := Time.get_ticks_msec() + 10000
	while not done.call():
		if Time.get_ticks_msec() > limit:
			check(false, "waited too long")
			return
		await tree.process_frame


func _story() -> void:
	GameSession.new_game()
	GameSession.party.join("caelen")
	for flag: String in ["static_seen", "caelen_joined", "core_verbena_awake", "gran_cured"]:
		GameSession.set_flag(flag)


func _crew() -> void:
	for id: String in CREW:
		if not GameSession.party.has(id):
			GameSession.party.join(id)


func _ship() -> void:
	for beat: String in ["b05", "b06", "b07", "b08"]:
		for flag: String in Content.beat(beat).sets:
			GameSession.set_flag(flag)


func _ids(members: Array) -> PackedStringArray:
	var out := PackedStringArray()
	for member: PartyMember in members:
		out.append(member.id)
	return out


func _world() -> WorldScreen:
	_story()
	var world := Main.WORLD.instantiate() as WorldScreen
	_with_theme(world)
	world.set_map("map_odile_cottage", "door")
	await _until(func() -> bool: return not world.is_busy())
	return world


func _with_theme(screen: Control) -> void:
	screen.theme = THEME
	show(screen)
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _check_fit(screen: Control, where: String, row: int, width: int) -> void:
	var view := Rect2(0, 0, width, 240)
	var found := 0
	for button: Button in screen.find_children("*", "Button", true, false):
		if not button.is_visible_in_tree():
			continue
		found += 1
		var area := button.get_global_rect()
		check(area.size.x >= row and area.size.y >= row, "%s: '%s' is %s" % [where, button.text, area.size])
		var scroll := _scroll_above(button)
		var frame := scroll.get_global_rect() if scroll != null else area
		check(view.encloses(frame), "%s: '%s' lies outside: %s" % [where, button.text, frame])
		check(scroll == null or frame.size.y >= row, "%s: the list shows a whole row: %s" % [where, frame])
	check(found > 0 or where.begins_with("journal"), where + " has something to press")
	for text: Label in screen.find_children("*", "Label", true, false):
		if text.is_visible_in_tree() and _scroll_above(text) == null and text.text != "":
			check(view.grow(1).encloses(text.get_global_rect()), "%s: the text '%s' lies outside: %s" % [where, text.text, text.get_global_rect()])


func _scroll_above(node: Node) -> ScrollContainer:
	var up := node.get_parent()
	while up != null:
		if up is ScrollContainer:
			return up as ScrollContainer
		up = up.get_parent()
	return null


func _texts(under: Node) -> PackedStringArray:
	var out := PackedStringArray()
	for node: Node in under.find_children("*", "Control", true, false):
		if node is Label:
			out.append((node as Label).text)
		elif node is Button:
			out.append((node as Button).text)
	return out
