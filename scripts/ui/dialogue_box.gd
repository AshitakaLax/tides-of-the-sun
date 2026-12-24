class_name DialogueBox
extends Control
## The box people talk in: a face, a name, three rows of text and sometimes a choice.

signal _advanced

const LETTERS_A_SECOND: float = 55.0

## The scripted player sets this: text appears at once.
var instant: bool = false

@onready var _panel: PanelContainer = $Safe/Panel
@onready var _bust: TextureRect = $Safe/Panel/Row/Frame/Bust
@onready var _frame: PanelContainer = $Safe/Panel/Row/Frame
## Keeps text away from the border when there is no face.
@onready var _edge: Control = $Safe/Panel/Row/Edge
@onready var _text: RichTextLabel = $Safe/Panel/Row/Text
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
	for page: String in _pages(who, mood, text):
		_open(who, mood, page)
		await _advanced
	hide()


## Shows a question with answers below it, and returns the number of the chosen one. The back
## button chooses the last, which is always the way out.
func ask(who: String, mood: String, text: String, answers: PackedStringArray) -> int:
	var pages := _pages(who, mood, text)
	for i: int in pages.size() - 1:
		_open(who, mood, pages[i])
		await _advanced
	_open(who, mood, pages[-1])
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


## The words on the screen, without their colors.
func shown_text() -> String:
	return _text.get_parsed_text()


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
	_text.text = DialogueText.to_bbcode(text)
	_text.visible_characters = 0
	_shown = 0.0
	_ticks = 0
	_more.hide()
	_tab.visible = who != ""
	if who != "":
		_name.text = CastArt.name_of(who)
	var face := CastArt.bust(who, mood) if who != "" else null
	_bust.texture = face
	_frame.visible = face != null
	_edge.visible = face == null
	show()
	if instant:
		_finish_text()


func _pages(who: String, mood: String, text: String) -> PackedStringArray:
	var has_face := who != "" and CastArt.bust(who, mood) != null
	return DialogueText.pages(text, DialogueText.WIDTH_WITH_FACE if has_face else DialogueText.WIDTH)


func _is_complete() -> bool:
	return _text.visible_characters < 0 or _text.visible_characters >= _text.get_total_character_count()


func _finish_text() -> void:
	_text.visible_characters = -1
	_more.show()


## The box stands at the bottom, or at the top when it would hide who speaks.
func stand_at_top(top: bool) -> void:
	for part: Control in [_panel, _tab, _choices]:
		part.anchor_top = 0.0 if top else 1.0
		part.anchor_bottom = part.anchor_top
	_panel.offset_top = 20.0 if top else -84.0
	_panel.offset_bottom = _panel.offset_top + 80.0
	_tab.offset_top = _panel.offset_top - 20.0
	_tab.offset_bottom = _tab.offset_top + 26.0
	_choices.grow_vertical = Control.GROW_DIRECTION_END if top else Control.GROW_DIRECTION_BEGIN
	_choices.offset_top = _panel.offset_bottom + 4.0 if top else _panel.offset_top - 4.0
	_choices.offset_bottom = _choices.offset_top


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
