class_name SailingScreen
extends Control
## A few seconds at sea between two islands: the deck of the Windrunner from the side, with everybody
## on it. Any key goes on.

const SECONDS: float = 5.0
const PICTURE := Vector2(640, 240)
## Where feet stand in the picture, and where everybody likes to be. Corin has the wheel.
const DECK: float = 176.0
const PLACES: Dictionary[String, float] = {
	"corin": 436.0, "ellie": 238.0, "champ": 214.0, "sophie": 316.0, "caelen": 282.0, "tessa": 372.0,
}

@onready var _picture: Node2D = $Picture

var hurry: bool = false

var _time: float = 0.0
var _over: bool = false


func _ready() -> void:
	resized.connect(_lay_out)
	_lay_out()
	for id: String in PLACES:
		if GameSession.party.has(id):
			var walker := Walker.new(id)
			walker.set_sheet(CastArt.field(id))
			walker.position = Vector2(PLACES[id], DECK)
			walker.look("left" if id == "corin" else "right" if id == "sophie" else "down")
			_picture.add_child(walker)


func sail(at_night: bool = false) -> void:
	if at_night:
		_picture.modulate = WorldScreen.NIGHT_TINT
	Sound.play("sails")
	while not _over and not hurry and _time < SECONDS:
		await get_tree().process_frame


func _process(delta: float) -> void:
	_time += delta
	_lay_out()


func _unhandled_input(event: InputEvent) -> void:
	if _time > 0.6 and (event.is_action_pressed("confirm") or event.is_action_pressed("cancel")):
		accept_event()
		_over = true


func _gui_input(event: InputEvent) -> void:
	if _time > 0.6 and event is InputEventMouseButton and event.is_pressed():
		accept_event()
		_over = true


## The ship rocks by a pixel or two.
func _lay_out() -> void:
	_picture.position = ((size - PICTURE) / 2.0 + Vector2(0, sin(_time * 1.7) * 1.6)).round()
