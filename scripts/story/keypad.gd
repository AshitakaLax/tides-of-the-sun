class_name Keypad
extends PanelContainer
## The old-world lock of the test vault: eight keys, and on each of them half of a picture. Jen can read what it
## wants: press the two halves of the same picture, four times. After a wrong pair it sighs.
## story/islands/villages/glasswater.md, section 9.

signal over(right: bool)

const SHEET := "res://assets/ui/keypad.png"
const KEY: int = 24
const KEYS: int = 8
## Rows of the sheet: what the key looks like, and then one row for each sign.
const PLAIN: int = 0
const CHOSEN: int = 1
const MATCHED: int = 2
const FIRST_SIGN: int = 3

@onready var _hint: Label = $Lines/Hint
@onready var _grid: GridContainer = $Lines/Keys
@onready var _leave: Button = $Lines/Leave

## The sign on each key, from 0 to 7. Signs 0 and 1 belong together, 2 and 3, and so on.
var _signs: Array = range(KEYS)
var _looks: PackedInt32Array = []
var _chosen: int = -1


func _ready() -> void:
	_signs.shuffle()
	_looks.resize(KEYS)
	for i: int in KEYS:
		var key := Button.new()
		key.name = "Key%d" % i
		key.custom_minimum_size = Vector2(48, maxf(36, ScreenFit.current_touch_row()))
		key.pressed.connect(press.bind(i))
		key.draw.connect(_draw_key.bind(key, i))
		_grid.add_child(key)
	_leave.custom_minimum_size.y = ScreenFit.current_touch_row()
	_leave.pressed.connect(over.emit.bind(false))
	_hint.text = tr("keypad.hint")
	(_grid.get_child(0) as Button).grab_focus()


## True once all four pictures are whole.
func solve() -> bool:
	return await over


## The key with the other half.
func partner_of(i: int) -> int:
	return _signs.find((_signs[i] as int) ^ 1)


func press(i: int) -> void:
	if _looks[i] == MATCHED or _is_whole():
		return
	if _chosen == i:
		_look_like(i, PLAIN)
		_chosen = -1
		Sound.play("key_press")
	elif _chosen < 0:
		_look_like(i, CHOSEN)
		_chosen = i
		Sound.play("key_press")
	elif partner_of(i) == _chosen:
		_look_like(i, MATCHED)
		_look_like(_chosen, MATCHED)
		_chosen = -1
		_hint.text = tr("keypad.right")
		Sound.play("decode")
		if _is_whole():
			_leave.disabled = true
			await get_tree().create_timer(0.7).timeout
			over.emit(true)
	else:
		_look_like(_chosen, PLAIN)
		_chosen = -1
		_hint.text = tr("keypad.wrong")
		Sound.play("key_sigh")


func _is_whole() -> bool:
	return _looks.count(MATCHED) == KEYS


func _look_like(i: int, look: int) -> void:
	_looks[i] = look
	(_grid.get_child(i) as Button).queue_redraw()


func _draw_key(key: Button, i: int) -> void:
	var sheet := load(SHEET) as Texture2D
	var at := Rect2(((key.size - Vector2(KEY, KEY)) / 2.0).round(), Vector2(KEY, KEY))
	var lit := 0 if _looks[i] == PLAIN else 1
	key.draw_texture_rect_region(sheet, at, Rect2(0, _looks[i] * KEY, KEY, KEY))
	key.draw_texture_rect_region(sheet, at, Rect2(lit * KEY, (FIRST_SIGN + (_signs[i] as int)) * KEY, KEY, KEY))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		if not _is_whole():
			over.emit(false)
