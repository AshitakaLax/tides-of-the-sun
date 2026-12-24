class_name Main
extends Control
## The entry scene. It shows one screen at a time and fades between them.

const TITLE := preload("res://scenes/title/title_screen.tscn")
const WORLD := preload("res://scenes/world/world_screen.tscn")
const SAVES := preload("res://scenes/menu/save_screen.tscn")
const PLACE_CARD := preload("res://scenes/ui/place_card.tscn")
const FADE_SECONDS: float = 0.35

@onready var _screen: Control = $Screen
@onready var _fade: ColorRect = $Fade

var _changing: bool = false
## True while the game is paused only because the player left the app.
var _away: bool = false


func _ready() -> void:
	Settings.load_all()
	if OS.is_debug_build() and Screenshot.wanted():
		await Screenshot.new(self).take()
		return
	show_title()


## Android's back button does what the cancel key does.
func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_GO_BACK_REQUEST:
			for pressed: bool in [true, false]:
				var event := InputEventAction.new()
				event.action = "cancel"
				event.pressed = pressed
				Input.parse_input_event(event)
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			if not get_tree().paused:
				_away = true
				get_tree().paused = true
		NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN:
			if _away:
				_away = false
				get_tree().paused = false


func show_title() -> void:
	var title := TITLE.instantiate() as TitleScreen
	title.new_game_chosen.connect(_start_new_game)
	title.continue_chosen.connect(_continue_game)
	title.exit_chosen.connect(get_tree().quit)
	Sound.music("mus_title")
	await change_to(title)


func change_to(screen: Control) -> void:
	_changing = true
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP
	await _fade_to(1.0)
	for old: Node in _screen.get_children():
		_screen.remove_child(old)
		old.queue_free()
	_screen.add_child(screen)
	await _fade_to(0.0)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_changing = false


func is_changing() -> bool:
	return _changing


## Shows the map where the current run stands.
func show_world() -> void:
	var world := WORLD.instantiate() as WorldScreen
	world.left_for_title.connect(show_title)
	await change_to(world)
	world.begin()


func _start_new_game() -> void:
	if _changing:
		return
	GameSession.new_game()
	await show_world()


func _continue_game() -> void:
	if _changing:
		return
	var screen := SAVES.instantiate() as SaveScreen
	_screen.add_child(screen)
	while true:
		var slot := await screen.pick(false)
		screen.queue_free()
		if slot == "":
			(_screen.get_child(0) as TitleScreen).take_focus()
			return
		if GameSession.load_save(slot):
			await show_world()
			return
		screen = SAVES.instantiate() as SaveScreen
		_screen.add_child(screen)
		screen.show_damaged(slot)


func _fade_to(alpha: float) -> void:
	var tween := create_tween()
	tween.tween_property(_fade, "color:a", alpha, FADE_SECONDS)
	await tween.finished
