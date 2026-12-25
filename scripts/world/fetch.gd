class_name Fetch
extends Node2D
## A throw of the stick: a mark swings to and fro over the green, and one press lets the stick fly there.
## The raptor runs after it. A good throw lands away from the cables.

signal over(good: bool)

## Pixels from the foot of a mast within which something can be chewed.
const TOO_CLOSE: float = 44.0
const SWING_SECONDS: float = 2.6
const MARK := preload("res://assets/ui/throw_mark.png")
const STICK := "res://assets/props/stick.png"

var _world: WorldScreen
var _raptor: Walker
var _from: Vector2
var _middle: Vector2
var _reach: float
var _time: float = 0.0
var _thrown: bool = false
var _mark := Sprite2D.new()


## `reach` is how many pixels the mark swings to each side of `middle`.
func throw_from(world: WorldScreen, from: Vector2, raptor: Walker, middle: Vector2, reach: float) -> bool:
	_world = world
	_raptor = raptor
	_from = from
	_middle = middle
	_reach = reach
	_mark.texture = MARK
	_mark.hframes = 2
	_mark.position = middle
	add_child(_mark)
	z_index = 4
	if world.player.hurry:
		_let_fly.call_deferred(_best())
	return await over


func _process(delta: float) -> void:
	if _thrown:
		return
	_time += delta
	_mark.position = (_middle + Vector2(sin(_time * TAU / SWING_SECONDS) * _reach, 0)).round()
	_mark.frame = int(_time * 5.0) % 2
	_mark.modulate = Color.WHITE if is_good(_mark.position) else Color("#FF8A6B")


func _unhandled_input(event: InputEvent) -> void:
	var tapped := event is InputEventScreenTouch and (event as InputEventScreenTouch).pressed
	if not _thrown and (tapped or event.is_action_pressed("confirm")):
		get_viewport().set_input_as_handled()
		_let_fly(_mark.position)


func is_good(point: Vector2) -> bool:
	for thing: MapThing in _world.map.things:
		if thing.id.begins_with("mast") and thing.present and thing.position.distance_to(point) < TOO_CLOSE:
			return false
	return true


func _best() -> Vector2:
	for step: int in range(-8, 9):
		var point := _middle + Vector2(_reach * step / 8.0, 0)
		if is_good(point):
			return point
	return _middle


func _let_fly(goal: Vector2) -> void:
	_thrown = true
	_mark.visible = false
	Sound.play("throw")
	var stick := Walker.new("stick")
	stick.set_prop(STICK)
	stick.set_state("fly")
	add_child(stick)
	if _world.player.hurry:
		_raptor.position = goal
		over.emit(is_good(goal))
		return
	var tween := create_tween()
	tween.tween_method(func(share: float) -> void:
		stick.position = _from.lerp(goal, share) - Vector2(0, sin(share * PI) * 40.0), 0.0, 1.0, 0.7)
	await tween.finished
	stick.set_state("lie")
	await _raptor.walk_to(goal, 120.0)
	Sound.play("raptor")
	stick.visible = false
	await get_tree().create_timer(0.3).timeout
	over.emit(is_good(goal))
