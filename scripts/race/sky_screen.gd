class_name SkyScreen
extends Control
## Ellie calls the seabirds, and the player draws a path into the night with them. The lanterns of both villages
## rise and follow it, whatever it looks like. Nothing can go wrong here.

signal over

const PICTURE := Vector2(640, 240)
const SPEED: float = 84.0
const LANTERNS: int = 26
## Pixels of path from one lantern to the next.
const APART: float = 25.0
const RISE_SECONDS: float = 1.5
const LOOK_SECONDS: float = 3.4
const COLORS: PackedStringArray = ["gold", "pink", "gold", "blue", "gold", "violet", "gold", "green"]
const BIRDS: Array[Vector2] = [Vector2(0, 0), Vector2(-20, -10), Vector2(-22, 11), Vector2(-42, -19), Vector2(-44, 21)]

@onready var _view: Node2D = $View
@onready var _hint: Label = $Safe/Top/Panel/Hint

var hurry: bool = false
## Where the lanterns hang, in the order in which they came.
var places := PackedVector2Array()

var _birds := Vector2.ZERO
var _way := Vector2.RIGHT
var _path: float = 0.0
var _time: float = 0.0
var _born := PackedFloat32Array()
var _done: float = -1.0
var _lantern: Texture2D = load("res://assets/props/sky_lantern.png")
var _bird: Texture2D = load("res://assets/props/guide_birds.png")
var _rows: PackedStringArray


func _ready() -> void:
	_rows = SheetInfo.of("res://assets/props/sky_lantern.png", Vector2i(16, 24))["states"]
	_view.draw.connect(_draw_view)
	resized.connect(_lay_out)
	_lay_out()
	_birds = Vector2(size.x * 0.2, 150.0)
	_hint.text = tr("sky.how")
	Sound.play("lantern_rise")


func _process(delta: float) -> void:
	_time += delta
	if _done < 0.0:
		_fly(delta if not hurry else 1.0)
		if places.size() >= LANTERNS:
			_done = _time
			(_hint.get_parent() as Control).hide()
			Sound.play("lantern_rise")
	else:
		# The birds have done their work and go home.
		_birds += Vector2(SPEED * 1.6, -SPEED * 0.8) * delta
		if hurry or _time - _done > LOOK_SECONDS:
			set_process(false)
			over.emit()
	_view.queue_redraw()


func _fly(delta: float) -> void:
	var wanted := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if wanted != Vector2.ZERO:
		_way = _way.slerp(wanted.normalized(), minf(1.0, delta * 7.0)) if _way.dot(wanted) > -0.95 * wanted.length() else _way.rotated(delta * 5.0)
	var room := Rect2(24, 22, size.x - 48, 160)
	for side: int in 2:
		# At the edge of the sky they turn around by themselves.
		if _birds[side] < room.position[side]:
			_way[side] = absf(_way[side]) + 0.05
		elif _birds[side] > room.end[side]:
			_way[side] = -absf(_way[side]) - 0.05
	_way = _way.normalized()
	var by := _way * SPEED * delta
	_birds += by
	_path += by.length()
	while _path >= APART and places.size() < LANTERNS:
		_path -= APART
		places.append(_birds - _way * _path)
		_born.append(_time)


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	($Picture as Control).position = Vector2(roundf((size.x - PICTURE.x) / 2.0), size.y - PICTURE.y)


func _draw_view() -> void:
	for i: int in places.size():
		# Each one comes up from the water to its place, and rocks there.
		var share := smoothstep(0.0, 1.0, minf(1.0, (_time - _born[i]) / RISE_SECONDS))
		var from := Vector2(places[i].x + sin(i * 2.4) * 30.0, size.y + 20.0)
		var at := from.lerp(places[i] + Vector2(0, sin(_time * 1.3 + i) * 1.5), share)
		var row := maxi(0, _rows.find(COLORS[i % COLORS.size()]))
		_view.draw_texture_rect_region(_lantern, Rect2((at - Vector2(8, 12)).round(), Vector2(16, 24)),
				Rect2(Vector2(int(_time / 0.2 + i) % 4 * 16, row * 24), Vector2(16, 24)))
	for i: int in BIRDS.size():
		var at := _birds + BIRDS[i].rotated(_way.angle())
		_view.draw_texture_rect_region(_bird, Rect2((at - Vector2(12, 8)).round() if _way.x >= 0.0 else (at + Vector2(12, -8)).round(),
				Vector2(24 if _way.x >= 0.0 else -24, 16)), Rect2(int(_time / 0.12 + i) % 4 * 24, 0, 24, 16))
