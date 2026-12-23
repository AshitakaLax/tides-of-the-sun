class_name DialogueBox
extends Control
## The box people talk in: a face, a name, three rows of text and sometimes a choice.

signal _advanced

const LETTERS_A_SECOND: float = 55.0
const ROWS: int = 3

## The scripted player sets this: text appears at once.
var instant: bool = false

@onready var _panel: PanelContainer = $Safe/Panel
@onready var _bust: TextureRect = $Safe/Panel/Row/Bust
@onready var _text: Label = $Safe/Panel/Row/Text
@onready var _tab: PanelContainer = $Safe/Tab
@onready var _name: Label = $Safe/Tab/Name
@onready var _more: Label = $Safe/Panel/More
@onready var _choices: VBoxContainer = $Safe/Choices

var _shown: float = 0.0
var _ticks: int = 0


func _ready() -> void:
	hide()
	resized.connect(_lay_out)
	_lay_out()


func _process(delta: float) -> void:
	if not visible or _is_complete():
		return
	_shown += delta * LETTERS_A_SECOND
	_text.visible_characters = int(_shown)
	if int(_shown) / 3 > _ticks:
		_ticks = int(_shown) / 3
		Sound.play("text_tick")
	_more.visible = _is_complete()


## Shows one line and waits until the player has read it. No `who` means nobody speaks.
func say(who: String, mood: String, text: String) -> void:
	_open(who, mood, text)
	await _advanced
	hide()


## Shows a question with answers below it, and returns the number of the chosen one. The back
## button chooses the last, which is always the way out.
func ask(who: String, mood: String, text: String, answers: PackedStringArray) -> int:
	_open(who, mood, text)
	_finish_text()
	_more.hide()
	var chosen: Array[int] = []
	for i: int in answers.size():
		var button := Button.new()
		button.text = answers[i]
		button.custom_minimum_size = Vector2(120, ScreenFit.current_touch_row())
		button.pressed.connect(func() -> void: chosen.append(i))
		_choices.add_child(button)
	_choices.show()
	_choices.get_child(0).grab_focus()
	while chosen.is_empty():
		await get_tree().process_frame
	Sound.play("menu_confirm")
	for button: Node in _choices.get_children():
		button.queue_free()
	_choices.hide()
	hide()
	return chosen[0]


func is_asking() -> bool:
	return visible and _choices.visible


## What the confirm key and a tap do: first the whole text, then the next line.
func advance() -> void:
	if not visible or is_asking():
		return
	if _is_complete():
		_advanced.emit()
	else:
		_finish_text()


func choose(answer: int) -> void:
	(_choices.get_child(answer) as Button).pressed.emit()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if is_asking():
		if event.is_action_pressed("cancel"):
			accept_event()
			choose(_choices.get_child_count() - 1)
	elif event.is_action_pressed("confirm") or event.is_action_pressed("cancel"):
		accept_event()
		advance()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.is_pressed():
		accept_event()
		advance()


func _open(who: String, mood: String, text: String) -> void:
	_text.text = text
	_text.visible_characters = 0
	_shown = 0.0
	_ticks = 0
	_more.hide()
	_tab.visible = who != ""
	if who != "":
		_name.text = CastArt.name_of(who)
	var face := CastArt.bust(who, mood) if who != "" else null
	_bust.texture = face
	_bust.visible = face != null
	show()
	if instant:
		_finish_text()


func _is_complete() -> bool:
	return _text.visible_characters < 0 or _text.visible_characters >= _text.text.length()


func _finish_text() -> void:
	_text.visible_characters = -1
	_more.show()


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
