class_name PlaceCard
extends Control
## Shows an island's name and the title of the story beat that begins there.

signal finished

const HOLD_SECONDS: float = 3.0

@onready var _place: Label = $Center/Lines/Place
@onready var _beat: Label = $Center/Lines/Beat

var _done: bool = false


func show_beat(beat_id: String) -> void:
	for island_id: String in Content.ids("islands"):
		var island := Content.island(island_id)
		if island.beats.has(beat_id):
			_place.text = island.display_name
	_beat.text = Content.beat(beat_id).title
	await get_tree().create_timer(HOLD_SECONDS).timeout
	_finish()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.is_pressed():
		accept_event()
		_finish()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("confirm") or event.is_action_pressed("cancel"):
		accept_event()
		_finish()


func _finish() -> void:
	if not _done:
		_done = true
		finished.emit()
