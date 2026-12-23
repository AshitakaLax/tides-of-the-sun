class_name TouchControls
extends Control
## A stick that appears under the left thumb, and three buttons under the right one. They press
## the same actions as the keyboard, so nothing else in the game knows about them.

const REACH: float = 26.0
const DEAD: float = 6.0
const MOVES: PackedStringArray = ["move_left", "move_right", "move_up", "move_down"]

@onready var _base: Sprite2D = $Base
@onready var _thumb: Sprite2D = $Thumb
@onready var _buttons: Control = $Safe/Buttons

var _finger: int = -1
var _center := Vector2.ZERO


func _ready() -> void:
	resized.connect(_lay_out)
	visibility_changed.connect(_let_go)
	for button: Control in _buttons.get_children():
		button.gui_input.connect(_on_button.bind(button.name.to_lower() as String))
	_lay_out()
	_draw_stick()


func _exit_tree() -> void:
	_let_go()


func _unhandled_input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed and _finger < 0 and touch.position.x < size.x * 0.5:
			_finger = touch.index
			_center = touch.position
			_draw_stick()
			accept_event()
		elif not touch.pressed and touch.index == _finger:
			_let_go()
			accept_event()
	elif event is InputEventScreenDrag and (event as InputEventScreenDrag).index == _finger:
		_push((event as InputEventScreenDrag).position - _center)
		accept_event()


func _push(way: Vector2) -> void:
	var reach := way.limit_length(REACH)
	_thumb.position = (_center + reach).round()
	var strength := reach / REACH if reach.length() > DEAD else Vector2.ZERO
	for i: int in MOVES.size():
		var amount: float = [-strength.x, strength.x, -strength.y, strength.y][i]
		if amount > 0.0:
			Input.action_press(MOVES[i], amount)
		else:
			Input.action_release(MOVES[i])


func _let_go() -> void:
	_finger = -1
	for move: String in MOVES:
		Input.action_release(move)
	if is_node_ready():
		_draw_stick()


func _on_button(event: InputEvent, action: String) -> void:
	if event is InputEventScreenTouch:
		var press := InputEventAction.new()
		press.action = action
		press.pressed = (event as InputEventScreenTouch).pressed
		Input.parse_input_event(press)
		accept_event()


func _draw_stick() -> void:
	_base.visible = _finger >= 0
	_thumb.visible = _finger >= 0
	_base.position = _center.round()
	_thumb.position = _center.round()


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	var row := float(ScreenFit.current_touch_row())
	var side := maxf(row, 32.0)
	var right := _buttons.size.x
	var bottom := _buttons.size.y
	($Safe/Buttons/Confirm as Control).position = Vector2(right - side - 6, bottom - side * 1.6 - 6)
	($Safe/Buttons/Cancel as Control).position = Vector2(right - side * 2.0 - 12, bottom - side - 6)
	($Safe/Buttons/Menu as Control).position = Vector2(right - side - 6, 6)
	for button: Control in _buttons.get_children():
		button.size = Vector2(side, side)
