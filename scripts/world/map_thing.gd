class_name MapThing
extends Sprite2D
## One object of a map: a house, a chest, a way out, a person's place. The map builder makes
## these from the object list of the map's text. Its position is where its feet touch the ground.

const FRAME_SECONDS: float = 0.25

@export var id: String = ""
@export var kind: String = ""
@export var area: Rect2i
## In the words of `Conditions`. The thing is there while all of it is true.
@export var condition: String = ""
@export var to_map: String = ""
@export var to_spawn: String = ""
@export var facing: String = ""
## A lever's dial and way, a vault's `who`, a sound to hear.
@export var words: Dictionary[String, String] = {}
## A lever's highest value, a vault's goal, how far a sound reaches, how long a glide takes and pauses.
@export var numbers: Dictionary[String, int] = {}
## Neither night nor the Static dims it: lamps and neon.
@export var glows: bool = false
@export var frames: int = 1
@export var states: PackedStringArray = []
## Where the first frame of the first state is on the sheet.
@export var corner: Vector2

## Whether the story has it on the map right now. `GameMap.refresh` keeps this up to date.
var present: bool = true
## The person or enemy that stands here.
var walker: Walker

var _time: float = 0.0
## Where a glide begins.
var _home: Vector2


func _ready() -> void:
	_home = position
	set_process(frames > 1 or kind == "glide")


func _process(delta: float) -> void:
	_time += delta
	region_rect.position.x = corner.x + region_rect.size.x * (int(_time / FRAME_SECONDS) % frames)
	if kind == "glide":
		var way := Vector2(Vector2i(numbers["to_col"], numbers["to_row"]) - area.position) * GameMap.TILE
		var share := fmod(_time, float(numbers["seconds"] + numbers["pause"])) / maxf(1.0, numbers["seconds"])
		visible = present and share <= 1.0
		position = (_home + way * minf(share, 1.0)).round()


func set_present(value: bool) -> void:
	present = value
	visible = value
	if walker != null:
		walker.visible = value


func set_state(state: String) -> void:
	region_rect.position.y = corner.y + region_rect.size.y * states.find(state)


func is_in_state(state: String) -> bool:
	return states.has(state) and region_rect.position.y == corner.y + region_rect.size.y * states.find(state)
