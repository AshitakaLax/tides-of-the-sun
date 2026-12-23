class_name TitleScreen
extends Control
## The title picture, which moves a little, and the main menu.

signal new_game_chosen
signal continue_chosen
signal exit_chosen

const PICTURE_WIDTH: float = 640.0

@onready var _picture: Node2D = $Picture
@onready var _skiff: Sprite2D = $Picture/Skiff
@onready var _menu: VBoxContainer = $Safe/Menu
@onready var _new_game: Button = $Safe/Menu/NewGame
@onready var _continue: Button = $Safe/Menu/Continue
@onready var _exit: Button = $Safe/Menu/Exit
@onready var _skiff_y: float = _skiff.position.y

var _time: float = 0.0


func _ready() -> void:
	resized.connect(_lay_out)
	# Turning a phone end for end moves the camera hole but keeps the window's size.
	DisplayServer.orientation_changed.connect(_lay_out.unbind(1), CONNECT_DEFERRED)
	_lay_out()
	_continue.disabled = not GameSession.has_save()
	_continue.focus_mode = Control.FOCUS_NONE if _continue.disabled else Control.FOCUS_ALL
	_new_game.pressed.connect(new_game_chosen.emit)
	_continue.pressed.connect(continue_chosen.emit)
	_exit.pressed.connect(exit_chosen.emit)
	take_focus()


func take_focus() -> void:
	(_new_game if _continue.disabled else _continue).grab_focus()


func _process(delta: float) -> void:
	_time += delta
	_skiff.position.y = _skiff_y + roundf(sin(_time * 1.5) * 1.4)


## Cancel, or Android's back button, first moves to Exit and leaves only when pressed again.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		if _exit.has_focus():
			exit_chosen.emit()
		else:
			_exit.grab_focus()


func _lay_out() -> void:
	_picture.position.x = floorf((size.x - PICTURE_WIDTH) / 2.0)
	ScreenFit.fit($Safe as Control)
	var row := ScreenFit.current_touch_row()
	for button: Button in _menu.get_children():
		button.custom_minimum_size.y = row
