class_name ZipScreen
extends Control
## Shows a ride along a lantern line, seen from behind Tessa, and passes the player's leaning to `ZipRun`.

signal over(done: bool, bumps: int)

const PICTURE := Vector2(640, 240)
## Where the line ends in the picture, far away.
const FAR := Vector2(320, 96)
## Tessa's pulley on the line, seen from the far end.
const PULLEY := Vector2(0, -34)
const SWAY: float = 62.0
const READY_SECONDS: float = 1.8
const WIRE := Color("#0F1B3A")
const WIRE_LIGHT := Color("#7FA8C9")
const PROPS := "res://assets/props/%s.png"

@onready var _view: Node2D = $View
@onready var _hint: Label = $Safe/Top/Panel/Hint
@onready var _leave: Button = $Safe/Leave

var run := ZipRun.on_line(1)
## The scripted player is there at once.
var hurry: bool = false

var _time: float = 0.0
var _grab: bool = false
var _ended: bool = false
var _sheets: Dictionary[String, Texture2D] = {}
var _notes: Dictionary[String, Dictionary] = {}


func _ready() -> void:
	for name: String in ["zip_rider", "gull", "zip_hook"]:
		_sheets[name] = load(PROPS % name) as Texture2D
		_notes[name] = SheetInfo.of(PROPS % name, Vector2i(32, 32))
	_leave.custom_minimum_size = Vector2(52, ScreenFit.current_touch_row())
	_leave.pressed.connect(_end.bind(false))
	_view.draw.connect(_draw_view)
	resized.connect(_lay_out)
	_lay_out()
	_say("ride.how")


func ride(line: int) -> void:
	run = ZipRun.on_line(line)
	run.happened.connect(_on_happened)
	if hurry:
		_end.call_deferred(true)


func _process(delta: float) -> void:
	_time += delta
	if _time > READY_SECONDS and not run.finished:
		run.run(minf(delta, 0.05), Input.get_axis("move_left", "move_right"), _grab)
		_say("ride.grab" if run.time > run.hook_at - ZipRun.SIGHT else "")
	_grab = false
	_view.queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("confirm"):
		get_viewport().set_input_as_handled()
		_grab = true
	elif event.is_action_pressed("cancel"):
		get_viewport().set_input_as_handled()
		_end(false)


func _on_happened(what: String) -> void:
	match what:
		"bump":
			Sound.play("gull")
		"past":
			Sound.play("zip_ride")
		"missed":
			Sound.play("menu_error")
		"hook":
			Sound.play("zip_hook")
			_say("ride.done")
			await get_tree().create_timer(1.1).timeout
			_end(true)


func _end(done: bool) -> void:
	if not _ended:
		_ended = true
		over.emit(done, run.bumps)


func _say(id: String) -> void:
	_hint.text = tr(id) if id != "" else ""
	(_hint.get_parent() as Control).visible = id != ""


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	var left := roundf((size.x - PICTURE.x) / 2.0)
	($Picture as Control).position = Vector2(left, size.y - PICTURE.y)
	_view.position = Vector2(left, size.y - PICTURE.y)


# --- The picture ---------------------------------------------------------------------------


func _draw_view() -> void:
	var lean := run.lean
	var pulley := (FAR + PULLEY + Vector2(lean * 6.0, sin(_time * 7.0) * 1.5)).round()
	# Behind her the line comes down from over the player's head.
	for at: Array in [[FAR, pulley], [pulley, Vector2(FAR.x + lean * 10.0, -8.0)]]:
		_view.draw_line(at[0], at[1], WIRE, 4.0)
		_view.draw_line(at[0], at[1], WIRE_LIGHT, 1.0)
	for gull: ZipRun.Gull in run.gulls:
		var near := run.nearness(gull.at)
		if near > 0.0 and not gull.passed:
			_put_near("gull", near, gull.side * SWAY, 26.0, 4)
	var hook := run.nearness(run.hook_at)
	if hook > 0.0 and not run.finished:
		_put_near("zip_hook", hook, 0.0, -30.0, 2)
	var row := "straight"
	if run.finished:
		row = "grab"
	elif run.dizzy > 0.0:
		row = "bump"
	elif absf(lean) > 0.35:
		row = "left" if lean < 0.0 else "right"
	_put("zip_rider", row, int(_time / 0.14), Vector2(pulley.x + lean * SWAY * 0.6, pulley.y - 4.0) - Vector2(24, 0))


## Things come out of the distance slowly at first, and are drawn larger the nearer they are.
func _put_near(prop: String, near: float, aside: float, down: float, frames: int) -> void:
	var share := near * near
	var at := FAR + Vector2(aside, down) * share
	var frame := Vector2(_notes[prop]["frame"] as Vector2i)
	_put(prop, "far" if near < 0.45 else "nearer" if near < 0.78 else "near", int(_time / 0.12) % frames, at - frame / 2.0)


func _put(prop: String, state: String, frame: int, at: Vector2) -> void:
	var cell := Vector2(_notes[prop]["frame"] as Vector2i)
	var row := maxi(0, (_notes[prop]["states"] as PackedStringArray).find(state))
	var columns := maxi(1, int(_sheets[prop].get_width() / cell.x))
	_view.draw_texture_rect_region(_sheets[prop], Rect2(at.round(), cell), Rect2(Vector2(frame % columns, row) * cell, cell))
