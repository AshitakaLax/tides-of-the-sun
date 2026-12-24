class_name VoyageScreen
extends Control
## The skiff crosses the fog. The core in the basket lights a lane, and the player steers along it.
## Nothing can go wrong here: whoever leaves the lane is turned back toward the light.

const LENGTH: float = 1300.0
const SPEED: float = 74.0
## How far from the middle of the lane the light still reaches.
const LANE: float = 44.0
const LIGHT: float = 78.0
const TILE: int = 16
const GLINT := Color("#7CF2B4")
const GLINT_DARK := Color("#17504F")

@onready var _sea: Node2D = $Sea
@onready var _fog: ColorRect = $Fog
@onready var _arrival: TextureRect = $Arrival

var hurry: bool = false

var _skiff := Walker.new("skiff")
var _water: Texture2D
var _water_at := Vector2i.ZERO
var _water_frames: int = 1
var _time: float = 0.0
var _steering: bool = false
var _light: float = LIGHT


func _ready() -> void:
	var sheet: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/tiles/verbena_cay.json"))
	_water = load("res://assets/tiles/verbena_cay.png") as Texture2D
	var deep: Dictionary = sheet["tiles"]["deep"]
	_water_at = Vector2i(int(deep["at"][0]), int(deep["at"][1]))
	_water_frames = int(deep.get("frames", 1))
	_skiff.set_prop("res://assets/props/skiff.png")
	_skiff.look("right")
	_skiff.position = Vector2(90, lane(90))
	_sea.add_child(_skiff)
	_sea.draw.connect(_draw_sea)
	_arrival.hide()
	_place_camera()


## The middle of the lane: a long, lazy curve.
static func lane(x: float) -> float:
	return 120.0 + sin(x / 150.0) * 46.0 + sin(x / 61.0) * 12.0


func sail(world: WorldScreen) -> void:
	world.scene_music = "mus_theme_ellie"
	Sound.music("mus_theme_ellie")
	await world.player.play(world.event("voyage_out"))
	_steering = true
	await _reach(LENGTH * 0.5)
	await world.player.play(world.event("voyage_fog"))
	_steering = true
	await _reach(LENGTH)
	await _open_the_fog()
	await world.player.play(world.event("voyage_arrival"))


## Waits until the skiff has come that far.
func _reach(goal: float) -> void:
	if hurry:
		_skiff.position = Vector2(goal, lane(goal))
	while _skiff.position.x < goal:
		await get_tree().process_frame
	_steering = false


func _process(delta: float) -> void:
	_time += delta
	if _steering:
		_steer(delta)
	_place_camera()
	_sea.queue_redraw()


func _steer(delta: float) -> void:
	var way := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	# The current always carries her on a little, so that nobody can be stuck.
	var by := Vector2(maxf(way.x, 0.15) * SPEED, way.y * SPEED) * delta
	_skiff.position += by
	var off := _skiff.position.y - lane(_skiff.position.x)
	if absf(off) > LANE:
		_skiff.position.y = move_toward(_skiff.position.y, lane(_skiff.position.x) + signf(off) * LANE, SPEED * 1.6 * delta)
	_light = move_toward(_light, LIGHT - 26.0 * clampf(absf(off) / LANE, 0.0, 1.0), 60.0 * delta)
	_skiff.look("right" if absf(by.y) < absf(by.x) * 1.4 else ("down" if by.y > 0.0 else "up"))


func _open_the_fog() -> void:
	Sound.play("core_wake")
	_arrival.modulate.a = 0.0
	_arrival.show()
	if hurry:
		_arrival.modulate.a = 1.0
		return
	var tween := create_tween()
	tween.tween_property(self, "_light", 700.0, 1.6)
	tween.tween_property(_arrival, "modulate:a", 1.0, 0.8)
	await tween.finished


func _place_camera() -> void:
	# A little above the middle, so that the dialogue box does not cover the glints.
	_sea.position = Vector2(size.x * 0.38 - _skiff.position.x, size.y / 2.0 - 150.0).round()
	var fog := _fog.material as ShaderMaterial
	fog.set_shader_parameter("light_at", _sea.position + _skiff.position - Vector2(0, 10))
	fog.set_shader_parameter("radius", _light)
	fog.set_shader_parameter("drift", -_sea.position.x + _time * 9.0)
	_arrival.position = Vector2((size.x - 640.0) / 2.0, (size.y - 240.0) / 2.0).round()


func _draw_sea() -> void:
	var first := int(floorf(-_sea.position.x / TILE)) - 1
	var frame := int(_time / 0.25) % _water_frames
	var region := Rect2(Vector2(_water_at + Vector2i(frame, 0)) * TILE, Vector2(TILE, TILE))
	for col: int in range(first, first + int(size.x) / TILE + 3):
		for row: int in range(-4, 20):
			_sea.draw_texture_rect_region(_water, Rect2(col * TILE, row * TILE, TILE, TILE), region)
	# Glints of the core's light on the water show the way.
	for i: int in 12:
		var x := floorf(_skiff.position.x / 22.0) * 22.0 + 40.0 + i * 22.0
		if (i + int(_time / 0.2)) % 5 != 0:
			var at := Vector2(x, lane(x)).round()
			_sea.draw_rect(Rect2(at - Vector2(2, 0), Vector2(5, 2)), GLINT_DARK)
			_sea.draw_rect(Rect2(at - Vector2(1, 1), Vector2(3, 2)), GLINT)
