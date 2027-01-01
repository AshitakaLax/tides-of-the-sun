class_name ZipLine
extends Node2D
## The ropes of the zip-lines of a map, from post to post, over everybody's heads.

const ROPE := Color("#5B4A3A")
const SHINE := Color("#A88F74")
## How high above the ground a rope hangs, and how far it gives in the middle.
const HEIGHT: float = 30.0
const SAG: float = 7.0
const SPEED: float = 190.0

var _lines: Array[PackedVector2Array] = []


func string_up(map: GameMap) -> void:
	_lines.clear()
	for thing: MapThing in map.things:
		if thing.kind == "zip" and thing.present:
			_lines.append(PackedVector2Array([start_of(thing), goal_of(thing)]))
	queue_redraw()


static func start_of(thing: MapThing) -> Vector2:
	return Vector2(thing.area.position * GameMap.TILE) + Vector2(thing.area.size * GameMap.TILE) / 2.0


static func goal_of(thing: MapThing) -> Vector2:
	return GameMap.point_of(Vector2i(thing.numbers["to_col"], thing.numbers["to_row"]))


## A point of the way, from 0 to 1, where somebody hangs on the rope.
static func hang(from: Vector2, to: Vector2, share: float) -> Vector2:
	return (from.lerp(to, share) + Vector2(0, sin(share * PI) * SAG)).round()


func _draw() -> void:
	for line: PackedVector2Array in _lines:
		var steps := maxi(2, int(line[0].distance_to(line[1]) / 4.0))
		for i: int in steps:
			var from := hang(line[0], line[1], float(i) / steps) - Vector2(0, HEIGHT)
			var to := hang(line[0], line[1], float(i + 1) / steps) - Vector2(0, HEIGHT)
			draw_line(from + Vector2(0.5, 1.5), to + Vector2(0.5, 1.5), ROPE, 1.0)
			draw_line(from + Vector2(0.5, 0.5), to + Vector2(0.5, 0.5), SHINE, 1.0)
