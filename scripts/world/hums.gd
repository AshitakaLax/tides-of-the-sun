class_name Hums
extends Node
## Sounds that come from a place on the map and grow louder as Ellie gets closer.

const GAP: float = 1.1
const QUIETEST: float = -26.0

var _player := AudioStreamPlayer.new()
var _next: float = 0.0
## How close the nearest one is, from 0 (out of reach) to 1. The notes glow by it.
var closeness: float = 0.0


func _ready() -> void:
	_player.bus = "Effects"
	add_child(_player)


func _process(delta: float) -> void:
	_next -= delta


func listen(world: WorldScreen) -> void:
	var here := world.leader().position
	closeness = 0.0
	var nearest: MapThing = null
	for thing: MapThing in world.map.things:
		if thing.kind == "hum" and thing.present:
			var away := thing.position.distance_to(here) / GameMap.TILE / thing.numbers["reach"]
			if 1.0 - away > closeness:
				closeness = 1.0 - away
				nearest = thing
	if nearest == null or _next > 0.0 or world.overlay.get_child_count() > 0:
		return
	_next = GAP
	_player.stream = load("res://assets/sounds/%s.ogg" % nearest.words["sound"]) as AudioStream
	_player.volume_db = lerpf(QUIETEST, 0.0, sqrt(closeness))
	_player.play()
