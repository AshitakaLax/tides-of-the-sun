class_name Walker
extends Node2D
## Somebody on a map: Ellie, a dog, a villager, a slime. Its position is between its feet.

const DIRECTIONS: Dictionary[String, Vector2i] = {
	"down": Vector2i.DOWN, "left": Vector2i.LEFT, "right": Vector2i.RIGHT, "up": Vector2i.UP,
}
const COLUMNS: int = 5
const STEP_SECONDS: float = 0.13
const WALK_SPEED: float = 72.0

var id: String = ""
var facing: String = "down"
## Row of the sheet where this look begins: villagers have four rows for each of their moods.
var first_row: int = 0

var _sprite := Sprite2D.new()
var _emote := Sprite2D.new()
## The picture for standing and walking, to come back to after a special animation.
var _sheet: Texture2D
var _frame := Vector2i(16, 24)
var _walked: float = 0.0
var _prop_frames: int = 0
var _states: PackedStringArray = []
var _state: int = 0
var _idle: float = 0.0


func _init(who: String = "") -> void:
	id = who
	_sprite.centered = false
	_sprite.region_enabled = true
	add_child(_sprite)
	_emote.visible = false
	_emote.z_index = 1
	add_child(_emote)


## Every picture has five columns, so the width of a frame follows from the file.
func set_sheet(sheet: Texture2D, rows: int = 4) -> void:
	_sheet = sheet
	_frame = Vector2i(sheet.get_width() / COLUMNS, sheet.get_height() / rows)
	_show(0)


## Anything that is not a person: a turtle, a skiff, a slime. The rows are its states, and the
## file beside the picture tells its size and their names. It moves by itself. A state named like
## a direction is what it looks like when it faces there; other pictures face left.
func set_prop(path: String) -> void:
	_sprite.texture = load(path) as Texture2D
	var about := SheetInfo.of(path, Vector2i(24, 24))
	_frame = about["frame"]
	_states = about["states"]
	_prop_frames = maxi(1, _sprite.texture.get_width() / _frame.x)
	_state = 0


func set_state(state: String) -> void:
	_state = maxi(0, _states.find(state))


func is_prop() -> bool:
	return _prop_frames > 0


func _process(delta: float) -> void:
	if is_prop():
		_idle += delta
		_sprite.region_rect = Rect2(Vector2(int(_idle / 0.25) % _prop_frames, _state) * Vector2(_frame), _frame)
		_sprite.position = Vector2(-_frame.x / 2.0, -_frame.y)


func look(direction: String) -> void:
	facing = direction
	_show(0)


func look_at_point(point: Vector2) -> void:
	look(direction_to(point - position))


static func direction_to(way: Vector2) -> String:
	if absf(way.x) > absf(way.y):
		return "right" if way.x > 0.0 else "left"
	return "down" if way.y >= 0.0 else "up"


## Moves the legs as far as the body moved.
func stride(moved: Vector2) -> void:
	if moved == Vector2.ZERO:
		_walked = 0.0
		_show(0)
		return
	_walked += moved.length()
	# A diagonal keeps the side it already faces, so the sprite does not flicker.
	var way := Vector2(DIRECTIONS[facing])
	if moved.normalized().dot(way) < 0.7:
		facing = direction_to(moved)
	_show(1 + int(_walked / (WALK_SPEED * STEP_SECONDS)) % (COLUMNS - 1))


## Walks a straight line. Wait for it with `await`.
func walk_to(point: Vector2, speed: float = WALK_SPEED) -> void:
	while position != point and is_inside_tree():
		var before := position
		position = position.move_toward(point, speed * get_process_delta_time())
		stride(position - before)
		await get_tree().process_frame
	stride(Vector2.ZERO)


## Jumps in a high arc over whatever lies between.
func vault_to(point: Vector2, at_once: bool = false) -> void:
	look(direction_to(point - position))
	if at_once:
		position = point
		return
	Sound.play("vault")
	var from := position
	var tween := create_tween()
	tween.tween_method(func(share: float) -> void:
		position = from.lerp(point, share)
		_sprite.position.y = -_frame.y - sin(share * PI) * 26.0, 0.0, 1.0, 0.3 + from.distance_to(point) / 400.0)
	await tween.finished
	look(facing)


## Hangs on a zip-line from one end to the other.
func slide_to(from: Vector2, to: Vector2) -> void:
	look(direction_to(to - from))
	var tween := create_tween()
	tween.tween_property(self, "position", from, 0.12)
	tween.tween_callback(Sound.play.bind("zip_ride"))
	tween.tween_method(func(share: float) -> void:
		position = ZipLine.hang(from, to, share)
		_sprite.position.y = -_frame.y - 4.0 * minf(1.0, minf(share, 1.0 - share) * 8.0), 0.0, 1.0,
			0.25 + from.distance_to(to) / ZipLine.SPEED)
	await tween.finished
	look(facing)


## Shows one row of a sheet of special animations, such as Champ sniffing. The last frame stays
## until the next step or look.
func play(sheet: Texture2D, frame: Vector2i, row: int, count: int, seconds: float) -> void:
	for i: int in count:
		strike(sheet, frame, row, i)
		await get_tree().create_timer(seconds / count).timeout


## One single frame of a special animation.
func strike(sheet: Texture2D, frame: Vector2i, row: int, column: int) -> void:
	_sprite.texture = sheet
	_sprite.region_rect = Rect2(Vector2(column, row) * Vector2(frame), frame)
	_sprite.position = Vector2(-frame.x / 2.0, -frame.y)


func show_emote(picture: Texture2D, seconds: float) -> void:
	_emote.texture = picture
	_emote.position = Vector2(0, -_frame.y - 6)
	_emote.visible = true
	await get_tree().create_timer(seconds).timeout
	_emote.visible = false


func cell() -> Vector2i:
	return GameMap.cell_of(position)


func _show(column: int) -> void:
	if is_prop():
		if _states.has(facing):
			set_state(facing)
		_sprite.flip_h = facing == "right" and not _states.has(facing)
		return
	_sprite.texture = _sheet
	var row := first_row + DIRECTIONS.keys().find(facing)
	_sprite.region_rect = Rect2(Vector2(column, row) * Vector2(_frame), _frame)
	_sprite.position = Vector2(-_frame.x / 2.0, -_frame.y)
