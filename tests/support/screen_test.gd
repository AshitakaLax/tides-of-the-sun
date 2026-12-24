class_name ScreenTest
extends TestCase
## Base of the tests that use a screen the way a player does.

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
