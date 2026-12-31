class_name Breath
extends Control
## The air of a party that walks under water. A map with an `air` line gives them so many seconds. At a bubble
## vent, and beside the diving bell, they breathe again. Whoever runs out wakes at the last vent, and that is all.

## A full breath takes this long.
const BREATHE_SECONDS: float = 0.8
## From here on the gauge blinks and a bubble is heard.
const LOW: float = 15.0
## Two rows of this size: empty and full.
const GAUGE := "res://assets/ui/air_gauge.png"
const SIZE := Vector2(96, 16)

var left: float = 0.0
var _of: float = 0.0
var _vent: MapThing
var _picture: Texture2D
var _warned: int = 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


## Another map: everybody comes with full lungs, and goes back to where they came in until they pass a vent.
func arrive(world: WorldScreen) -> void:
	_of = world.map.air
	left = _of
	_vent = null
	_warned = 0
	visible = false
	if _of > 0.0:
		ScreenFit.fit(self)
	if _of > 0.0 and _picture == null and ResourceLoader.exists(GAUGE):
		_picture = load(GAUGE) as Texture2D


## Lets time go by. Returns true when the air is gone.
func hold(world: WorldScreen, seconds: float) -> bool:
	visible = world.map.has_no_air()
	if not visible:
		left = _of
		return false
	var cell := world.leader().cell()
	for thing: MapThing in world.map.things:
		if thing.kind == "vent" and thing.present and thing.area.grow(1).has_point(cell):
			if _vent != thing or left < _of * 0.8:
				Sound.play("vent_breath")
			_vent = thing
			left = minf(_of, left + _of * seconds / BREATHE_SECONDS)
			_warned = 0
			queue_redraw()
			return false
	left -= seconds
	var tick := ceili(LOW - left)
	if left <= LOW and tick > _warned and tick % 3 == 1:
		_warned = tick
		Sound.play("air_low")
	queue_redraw()
	return left <= 0.0


## Where the party wakes: beside the last vent, or where it came in.
func last_place(map: GameMap) -> Vector2:
	if _vent == null:
		return GameMap.point_of(map.spawn_point(GameSession.spawn).area.position)
	for step: Vector2i in [Vector2i.ZERO, Vector2i.DOWN, Vector2i.UP, Vector2i.LEFT, Vector2i.RIGHT]:
		if map.is_free(_vent.area.position + step):
			return GameMap.point_of(_vent.area.position + step)
	return GameMap.point_of(_vent.area.position)


func fill() -> void:
	left = _of
	_warned = 0


func _draw() -> void:
	if _picture == null or _of <= 0.0:
		return
	var corner := Vector2(roundf((size.x - SIZE.x) / 2.0), 6.0)
	draw_texture_rect_region(_picture, Rect2(corner, SIZE), Rect2(Vector2.ZERO, SIZE))
	if left <= LOW and int(Time.get_ticks_msec() / 250) % 2 == 0:
		return
	var share := roundf(SIZE.x * clampf(left / _of, 0.0, 1.0))
	draw_texture_rect_region(_picture, Rect2(corner, Vector2(share, SIZE.y)), Rect2(Vector2(0, SIZE.y), Vector2(share, SIZE.y)))
