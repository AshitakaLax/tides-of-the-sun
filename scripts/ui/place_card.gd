class_name PlaceCard
extends Control
## Shows an island's name and the title of the story beat that begins there.

signal finished

@onready var _place: Label = $Center/Lines/Place
@onready var _beat: Label = $Center/Lines/Beat
@onready var _hold: Timer = $Hold

var _done: bool = false


## Keys do nothing until show_beat, which comes after the fade.
func _ready() -> void:
	set_process_unhandled_input(false)
	_hold.timeout.connect(_finish)


func show_beat(beat_id: String) -> void:
	for island_id: String in Content.ids("islands"):
		var island := Content.island(island_id)
		if island.beats.has(beat_id):
			_place.text = island.display_name
	_beat.text = Content.beat(beat_id).title
	_hold.start()
	set_process_unhandled_input(true)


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
