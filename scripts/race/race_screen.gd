class_name RaceScreen
extends Control
## Shows the Great Canopy Race and passes the player's presses to `RaceRun`. The whole screen is the
## jump button.

signal over(seconds: float, parcels: int)

const TILES := "res://assets/tiles/canopy_race.png"
const TILE: int = RaceRun.TILE
const COLORS: PackedStringArray = ["coral", "cream", "mint"]
const CRITTERS: PackedStringArray = ["kitten", "bear", "star"]
## Where Tessa stays on the screen, as a share of its width.
const LOOK_AHEAD: float = 0.27
const READY_SECONDS: float = 2.4
const GIVEN_UP: float = 999.0
## Quillon stays just ahead until his bag tears. After that he runs at the pace that has to be beaten.
const LEAD: float = 118.0

@onready var _sky: TextureRect = $Sky
@onready var _course: Node2D = $Course
@onready var _actors: Node2D = $Course/Actors
@onready var _clock: Label = $Safe/Clock
@onready var _hint: Label = $Safe/Top/Panel/Hint
@onready var _leave: Button = $Safe/Leave
@onready var _bar: Control = $Safe/Bar

var run := RaceRun.new()
## The scripted player runs by itself and waits for nothing.
var hurry: bool = false

var _sheet: Texture2D = load(TILES)
var _objects: Dictionary = {}
var _tessa := Walker.new("tessa")
var _quillon := Walker.new("npc_quill_courier")
var _time: float = 0.0
var _held: bool = false
var _torn: bool = false
var _resting: float = 0.0
var _ended: bool = false


func _ready() -> void:
	_objects = (JSON.parse_string(FileAccess.get_file_as_string(TILES.get_basename() + ".json")) as Dictionary)["objects"]
	_tessa.set_sheet(CastArt.field("tessa"))
	_quillon.set_sheet(CastArt.field("npc_quill_courier"), 12)
	for walker: Walker in [_quillon, _tessa]:
		walker.look("right")
		_actors.add_child(walker)
	_quillon.position = run.place + Vector2(LEAD * 0.4, 0)
	# White numbers would be lost on a cloud.
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("#0F1B3A")
	plate.set_content_margin_all(2)
	plate.content_margin_left = 5
	_clock.add_theme_stylebox_override("normal", plate)
	_leave.custom_minimum_size = Vector2(52, ScreenFit.current_touch_row())
	_leave.pressed.connect(_end.bind(true))
	run.happened.connect(_on_happened)
	_course.draw.connect(_draw_course)
	_bar.draw.connect(_draw_bar)
	resized.connect(_lay_out)
	_lay_out()
	_say("race.how")
	_follow()


func _process(delta: float) -> void:
	_time += delta
	if _time > READY_SECONDS and not run.finished:
		if _hint.text == tr("race.how"):
			_say("")
		run.run(minf(delta, 0.05), _held)
		_run_quillon(delta)
	_show_tessa(delta)
	_follow()
	_clock.text = "%.1f / %d" % [run.seconds, RaceRun.TARGET_SECONDS]
	_clock.modulate = Color.WHITE if run.seconds <= RaceRun.TARGET_SECONDS else MenuPage.WORSE
	if run.finished:
		_end(false)


func _input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		get_viewport().set_input_as_handled()
		_end(true)
	elif event.is_action("confirm") or event.is_action("move_up"):
		get_viewport().set_input_as_handled()
		_held = event.is_pressed()


## A finger or the mouse, anywhere but on the button.
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		_held = event.is_pressed()


func _end(gave_up: bool) -> void:
	if _ended:
		return
	_ended = true
	set_process_input(false)
	if not gave_up and not hurry:
		_say("race.time")
		_hint.text = _hint.text.format({"time": "%.1f" % run.seconds})
		await get_tree().create_timer(1.6).timeout
	over.emit(GIVEN_UP if gave_up else run.seconds, run.caught)


func _say(id: String) -> void:
	_hint.text = tr(id) if id != "" else ""
	(_hint.get_parent() as Control).visible = id != ""


# --- Actors --------------------------------------------------------------------------------


func _on_happened(what: String, at: Vector2) -> void:
	if hurry:
		return
	match what:
		"jump":
			Sound.play("vault")
		"bounce":
			Sound.play("awning_bounce")
		"tear":
			Sound.play("awning_tear")
		"slip":
			Sound.play("water_splash" if at.y > 230.0 else "hit_light")
		"parcels":
			_torn = true
			_say("race.catch")
			Sound.play("parcel")
		"caught":
			_send_critter()
		"lost":
			Sound.play("water_splash")
		"bag_empty":
			_say("")
		"goal":
			Sound.play("cheer")


func _show_tessa(delta: float) -> void:
	_tessa.position = run.place.round()
	if run.climbing > 0.0:
		# She drops out of sight and comes up a ladder at the next roof.
		var up := run.way_up()
		var share := clampf(1.0 - run.climbing / RaceRun.CLIMB_SECONDS, 0.0, 1.0)
		if share < 0.4:
			_tessa.position = Vector2(run.place.x, run.place.y + share * 300.0).round()
		else:
			_tessa.position = Vector2(up.x, lerpf(262.0, up.y, (share - 0.4) / 0.6)).round()
			_tessa.look("up")
	elif run.helping > 0.0 or run.finished or _time < READY_SECONDS:
		_tessa.stride(Vector2.ZERO)
		_tessa.look("right")
	else:
		_tessa.stride(Vector2(RaceRun.SPEED * delta, 0))


func _run_quillon(delta: float) -> void:
	var goal := run.place.x + LEAD
	if _torn and not run.is_catching():
		# He looks into the empty bag, and then for whoever saved his parcels.
		_resting += delta
		if _resting < 1.2:
			_quillon.stride(Vector2.ZERO)
			_quillon.look("left")
			return
		var left := maxf(0.1, RaceRun.TARGET_SECONDS - run.seconds)
		goal = _quillon.position.x + (run.length - TILE * 5 - _quillon.position.x) / left * delta
	var before := _quillon.position.x
	_quillon.position.x = maxf(before, minf(goal, run.length - TILE * 5))
	_quillon.position.y = _path_height(_quillon.position.x)
	_quillon.stride(Vector2(_quillon.position.x - before, 0))


## Quillon never misses: over gaps and awnings he flies in an arc from roof to roof.
func _path_height(x: float) -> float:
	var from: RaceRun.Piece = null
	for piece: RaceRun.Piece in run.pieces:
		if not piece.kind in ["roof", "parcels"]:
			continue
		if x < piece.left and from != null:
			var share := (x - from.right) / (piece.left - from.right)
			return roundf(lerpf(from.top, piece.top, share) - sin(share * PI) * minf(48.0, (piece.left - from.right) * 0.6))
		from = piece
		if x < piece.right:
			return piece.top
	return from.top


## A kitten, a bear or a star hops to the parcel and brings it down safely.
func _send_critter() -> void:
	Sound.play(["kitten", "kitten", "item_get"][run.parcel])
	var critter := Walker.new("critter")
	critter.set_prop("res://assets/props/critters.png")
	critter.set_state(CRITTERS[run.parcel])
	critter.position = run.place
	_actors.add_child(critter)
	var goal := _parcel_place()
	var tween := create_tween()
	tween.tween_property(critter, "position", goal, 0.35)
	tween.tween_property(critter, "position:y", run.place.y, 0.3)
	tween.tween_interval(0.8)
	tween.tween_callback(critter.queue_free)


func _parcel_place() -> Vector2:
	return _quillon.position + Vector2(-22.0 - run.parcel * 6.0, -52.0 + run.parcel_seconds / RaceRun.FALL_SECONDS * 44.0)


# --- The picture ---------------------------------------------------------------------------


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)


func _follow() -> void:
	_course.position = Vector2(roundf(size.x * LOOK_AHEAD - run.place.x), size.y - 240.0)
	# The harbor is far away and moves slowly. The picture repeats.
	_sky.position.x = -fposmod(roundf(run.place.x * 0.12), 640.0)
	_sky.size.x = size.x + 640.0
	_course.queue_redraw()
	_bar.queue_redraw()


func _draw_course() -> void:
	var first := -_course.position.x - 128.0
	var last := first + size.x + 256.0
	for i: int in run.pieces.size():
		var piece := run.pieces[i]
		if piece.right < first or piece.left > last:
			continue
		if piece.kind in ["roof", "parcels"]:
			_draw_house(piece, i)
		else:
			_draw_awning(piece)
	if run.climbing > 0.0:
		var up := run.way_up()
		_put("ladder_end", Vector2(up.x - 16, up.y - 10))
		_put("ladder", Vector2(up.x - 16, up.y + 54))
	_put("ferry_goal", Vector2(run.length - TILE * 9, run.pieces[-1].top - 68), int(_time / 0.25) % 2)
	if run.is_catching() and run.helping <= 0.0:
		_put("parcel", _parcel_place() - Vector2(8, 8), int(_time / 0.1) % 4)
	if _torn:
		_put("quillon_bag_open", _quillon.position + Vector2(-20, -14))
	else:
		_put("jar", _tessa.position + Vector2(-18, -26), int(_time / 0.2) % 4)


func _draw_house(piece: RaceRun.Piece, i: int) -> void:
	var color := COLORS[i % COLORS.size()]
	var wide := int((piece.right - piece.left) / TILE)
	for x: int in wide:
		var part := "left" if x == 0 else "right" if x == wide - 1 else ["mid", "mid_b", "mid", "mid_c"][(x + i) % 4] as String
		var at := Vector2(piece.left + x * TILE, piece.top - 2)
		_put("roof_%s_%s" % [part, color], at)
		var down := at.y + TILE * 3
		while down < 240.0:
			_put("wall_%s_%s" % [part, color], Vector2(at.x, down))
			down += TILE * 2
	if wide > 7 and piece.kind == "roof":
		_put("chimney" if i % 2 == 0 else "chimney_b", Vector2(piece.left + (wide - 3) * TILE, piece.top - 26), int(_time / 0.2) % 4)


func _draw_awning(piece: RaceRun.Piece) -> void:
	var good := piece.kind == "good"
	var at := Vector2(piece.left, piece.top - (8 if good else 9))
	var frame := int(_time / 0.25) % 4
	var state := 0
	if piece.touched >= 0.0 and (not good or piece.touched < 0.4):
		state = 1
		frame = mini(3, int(piece.touched / 0.1))
	var down := at.y + TILE * 2
	while down < 240.0:
		_put("awning_good_posts" if good else "awning_bad_posts", Vector2(at.x, down))
		down += TILE * 2
	_put("awning_good" if good else "awning_bad", at, frame, state)


func _put(object: String, at: Vector2, frame: int = 0, state: int = 0) -> void:
	var about: Dictionary = _objects[object]
	var cells := Vector2(about["size"][0], about["size"][1])
	var from := Vector2(about["at"][0], about["at"][1]) + Vector2(frame * cells.x, state * cells.y)
	_course.draw_texture_rect_region(_sheet, Rect2(at.round(), cells * TILE), Rect2(from * TILE, cells * TILE))


## How far everybody is: Tessa in pink, Quillon in plum, the ferry at the end.
func _draw_bar() -> void:
	var wide := _bar.size.x
	_bar.draw_rect(Rect2(0, 3, wide, 4), Color("#17223B"))
	_bar.draw_rect(Rect2(1, 4, wide - 2, 2), Color("#F5E3C0"))
	for runner: Array in [[_quillon.position.x, Color("#8C4A86")], [run.place.x, Color("#FF5FA2")]]:
		var at := roundf(clampf(runner[0] / run.length, 0.0, 1.0) * (wide - 6))
		_bar.draw_rect(Rect2(at - 1, 0, 8, 10), Color("#17223B"))
		_bar.draw_rect(Rect2(at, 1, 6, 8), runner[1])
