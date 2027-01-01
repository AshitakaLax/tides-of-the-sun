class_name GlowSteps
extends Node2D
## At night the plankton of the Shoals shines wherever somebody steps: a ring of light that grows and is gone.
## A map says when with `glow_steps`. On a `dull` place nothing shines, and that can be a hint.

const SECONDS: float = 0.9
const EVERY: float = 13.0
const COLORS: PackedColorArray = [Color("#E9FFF6"), Color("#8FE6DC"), Color("#38B2C4")]

## Middle and age of every ring.
var _rings: Array[Vector3] = []
var _last: Dictionary[Walker, Vector2] = {}


func arrive() -> void:
	_rings.clear()
	_last.clear()
	queue_redraw()


func follow(world: WorldScreen, delta: float) -> void:
	if _rings.is_empty() and world.map.glow_when == "":
		return
	for i: int in range(_rings.size() - 1, -1, -1):
		_rings[i].z += delta
		if _rings[i].z >= SECONDS:
			_rings.remove_at(i)
	if world.map.glows_underfoot():
		for walker: Walker in world.party:
			if walker.visible and walker.position.distance_to(_last.get(walker, Vector2.INF)) >= EVERY:
				if _last.has(walker) and world.map.thing_at(walker.cell(), ["dull"]) == null:
					_rings.append(Vector3(roundf(walker.position.x), roundf(walker.position.y), 0.0))
				_last[walker] = walker.position
	queue_redraw()


func _draw() -> void:
	for ring: Vector3 in _rings:
		var share := ring.z / SECONDS
		var wide := roundi(lerpf(2.0, 11.0, sqrt(share)))
		var color := COLORS[mini(int(share * COLORS.size()), COLORS.size() - 1)]
		# Flat rings of single pixels. The later, the more of them are missing.
		var dots := maxi(8, wide * 4)
		for i: int in dots:
			if share > 0.55 and i % 2 == 1:
				continue
			var turn := TAU * i / dots
			draw_rect(Rect2(Vector2(ring.x + roundf(cos(turn) * wide), ring.y + roundf(sin(turn) * wide * 0.5)), Vector2.ONE), color)
