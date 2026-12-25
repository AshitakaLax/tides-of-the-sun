class_name ScentTrail
extends Node2D
## The dotted trail that Champ follows. It leads from Ellie to whatever he smells close by.

const DOT := Color("#FFC764")
const DARK := Color("#7A4A2A")

var _dots: PackedVector2Array = []
var _from := Vector2i(-1, -1)
var _to: MapThing


func _process(_delta: float) -> void:
	if visible and not _dots.is_empty():
		queue_redraw()


func _draw() -> void:
	var beat := int(Time.get_ticks_msec() / 160)
	for i: int in _dots.size():
		if (i + beat) % 4 != 0:
			draw_rect(Rect2(_dots[i] - Vector2(1, 0), Vector2(3, 3)), DARK)
			draw_rect(Rect2(_dots[i] - Vector2(1, 1), Vector2(2, 2)), DOT)


## Looks for the closest scent that can be walked to. Champ has to be in the party.
func follow(world: WorldScreen, reach: int) -> void:
	visible = not world.is_busy() and GameSession.party.is_here("champ")
	if not visible:
		return
	var here := world.leader().cell()
	var best := reach + 1
	var found: MapThing = null
	for thing: MapThing in world.map.things:
		if thing.kind == "scent" and thing.present:
			var away := maxi(absi(thing.area.position.x - here.x), absi(thing.area.position.y - here.y))
			if away < best:
				best = away
				found = thing
	if found == _to and here == _from:
		return
	if found != null and _to != found:
		Sound.play("champ_sniff")
	_to = found
	_from = here
	_dots.clear()
	if found != null:
		var way := world.map.path(here, found.area.position)
		if way.is_empty():
			# What he smells may be under something solid: lead to the cell beside it.
			for step: Vector2i in Walker.DIRECTIONS.values():
				var other := world.map.path(here, found.area.position + step)
				if not other.is_empty() and (way.is_empty() or other.size() < way.size()):
					way = other
		for cell: Vector2i in way:
			_dots.append(GameMap.point_of(cell))
	queue_redraw()
