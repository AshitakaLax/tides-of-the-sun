class_name BellPad
extends PanelContainer
## Three bells to play a tune back to a bird. The bird sings it first, and again after a mistake.
## Every note is also a color and a hop, so nobody has to hear it.

signal over(right: bool)

const BIRDS := "res://assets/props/note_birds.png"
const NOTE_SECONDS: float = 0.55
const BELLS: int = 3

@onready var _hint: Label = $Lines/Hint
@onready var _bells: HBoxContainer = $Lines/Bells
@onready var _leave: Button = $Lines/Leave

var _order: PackedInt32Array = []
var _at: int = 0
var _singing: bool = false


func _ready() -> void:
	for i: int in BELLS:
		var bell := Button.new()
		bell.name = "Bell%d" % (i + 1)
		bell.icon = _bird(i, false)
		bell.expand_icon = true
		bell.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		bell.custom_minimum_size = Vector2(64, 52)
		bell.pressed.connect(press.bind(i + 1))
		_bells.add_child(bell)
	_leave.custom_minimum_size.y = ScreenFit.current_touch_row()
	_leave.pressed.connect(over.emit.bind(false))


## Notes are 1 to 3. True once the player has played them all in order.
func play(order: PackedInt32Array) -> bool:
	_order = order
	_sing()
	return await over


func press(note: int) -> void:
	if _singing:
		return
	Sound.play("note_%d" % note)
	_hop(note)
	if _order[_at] != note:
		_at = 0
		Sound.play("menu_error")
		_hint.text = tr("bells.wrong")
		await get_tree().create_timer(0.7).timeout
		_sing()
		return
	_at += 1
	if _at == _order.size():
		_singing = true
		await get_tree().create_timer(0.4).timeout
		over.emit(true)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		over.emit(false)


func _sing() -> void:
	_singing = true
	_at = 0
	_hint.text = tr("bells.listen")
	for note: int in _order:
		await get_tree().create_timer(NOTE_SECONDS).timeout
		Sound.play("note_%d" % note)
		_hop(note)
	await get_tree().create_timer(NOTE_SECONDS).timeout
	_hint.text = tr("bells.repeat")
	_singing = false
	(_bells.get_child(0) as Button).grab_focus()


func _hop(note: int) -> void:
	var bell := _bells.get_child(note - 1) as Button
	bell.icon = _bird(note - 1, true)
	bell.modulate = Color(1.4, 1.4, 1.2)
	await get_tree().create_timer(NOTE_SECONDS * 0.7).timeout
	bell.icon = _bird(note - 1, false)
	bell.modulate = Color.WHITE


func _bird(i: int, flying: bool) -> AtlasTexture:
	var picture := AtlasTexture.new()
	picture.atlas = load(BIRDS) as Texture2D
	picture.region = Rect2(0, (i + (BELLS if flying else 0)) * 16, 16, 16)
	return picture
