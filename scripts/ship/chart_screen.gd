class_name ChartScreen
extends Control
## The sea chart at the helm of the Windrunner. Islands come out of the clouds as the story reaches
## them, and the player picks where to sail.

signal chosen(island: String)

const FRAME := Vector2i(64, 48)
const PICTURE := Vector2(640, 240)
const UNKNOWN: int = 0
const KNOWN: int = 1
const PICKED: int = 2
## Every island in the order of the story: the middle of its picture on the chart, when it comes out
## of the clouds, and where a landing party goes ashore. No landing means that it is not built yet.
const ISLANDS: Dictionary[String, Array] = {
	"verbena_cay": [Vector2(198, 158), "", "map_lantern_cove", "skiff"],
	"port_brass": [Vector2(264, 108), "", "map_windrunner_berth", "from_ship"],
	"mistwood_isle": [Vector2(336, 150), "windrunner_gained", "map_mistwood_landing", "from_ship"],
	"crownhaven_atoll": [Vector2(320, 58), "core_mistwood_lent", "map_kingsreach_harbor", "from_ship"],
	"starlight_shoals": [Vector2(402, 102), "core_crownhaven_lent", "", ""],
	"obsidian_channel": [Vector2(408, 158), "ch_never_open", "", ""],
	"mount_ignis": [Vector2(446, 52), "ch_never_open", "", ""],
}

@onready var _sea: TextureRect = $Sea
@onready var _name: Label = $Safe/Note/Lines/Name
@onready var _about: Label = $Safe/Note/Lines/About
@onready var _back: Button = $Safe/Back

var _here: String = ""
var _picked: String = ""
var _buttons: Dictionary[String, Button] = {}


func _ready() -> void:
	resized.connect(_lay_out)
	_lay_out()
	_back.custom_minimum_size = Vector2(56, ScreenFit.current_touch_row())
	_back.pressed.connect(func() -> void: chosen.emit(""))
	_sea.draw.connect(_draw_route)


## Lets the player pick an island. An empty answer means that the ship stays.
func pick(here: String) -> String:
	_here = here
	for id: String in ISLANDS:
		var button := Button.new()
		button.name = id
		button.flat = true
		button.custom_minimum_size = FRAME
		button.size = FRAME
		button.position = ISLANDS[id][0] - Vector2(FRAME) / 2.0
		button.icon = _look(id, KNOWN if is_known(id) else UNKNOWN)
		for style: String in ["normal", "hover", "pressed", "focus", "disabled"]:
			button.add_theme_stylebox_override(style, StyleBoxEmpty.new())
		button.disabled = not is_known(id)
		button.focus_mode = Control.FOCUS_ALL if is_known(id) else Control.FOCUS_NONE
		button.focus_entered.connect(_show.bind(id))
		button.mouse_entered.connect(button.grab_focus)
		button.pressed.connect(_sail_to.bind(id))
		_sea.add_child(button)
		_buttons[id] = button
	_buttons[here].grab_focus()
	return await chosen


static func is_known(id: String) -> bool:
	return Conditions.met(ISLANDS[id][1] as String) if ISLANDS[id][1] != "ch_never_open" else false


## Milestones that are not built yet have no landing.
static func has_landing(id: String) -> bool:
	return ISLANDS[id][2] != ""


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		Sound.play("menu_cancel")
		chosen.emit("")


func _sail_to(id: String) -> void:
	if id == _here or not has_landing(id):
		Sound.play("menu_error")
		_show(id)
		return
	Sound.play("menu_confirm")
	chosen.emit(id)


func _show(id: String) -> void:
	if _picked != "":
		_buttons[_picked].icon = _look(_picked, KNOWN)
	_picked = id
	_buttons[id].icon = _look(id, PICKED)
	_name.text = Content.island(id).display_name
	_about.text = tr("chart.here" if id == _here else "chart.sail" if has_landing(id) else "chart.later")
	_sea.queue_redraw()


func _look(id: String, column: int) -> AtlasTexture:
	var picture := AtlasTexture.new()
	picture.atlas = load("res://assets/ui/sea_chart_islands.png") as Texture2D
	picture.region = Rect2(Vector2(column, ISLANDS.keys().find(id)) * Vector2(FRAME), FRAME)
	return picture


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	_sea.position = ((size - PICTURE) / 2.0).round()


## A dotted course from the ship to the island the player looks at, and a red pennant at the ship.
func _draw_route() -> void:
	if _picked == "":
		return
	var from: Vector2 = ISLANDS[_here][0] + Vector2(0, 18)
	var to: Vector2 = ISLANDS[_picked][0] + Vector2(0, 18)
	var steps := int(from.distance_to(to) / 7.0)
	for i: int in range(1, steps):
		var at := (from.lerp(to, i / float(steps)) - Vector2(0, sin(PI * i / steps) * -8.0)).round()
		_sea.draw_rect(Rect2(at - Vector2(1, 1), Vector2(4, 4)), Color("#F5E3C0"))
		_sea.draw_rect(Rect2(at, Vector2(2, 2)), Color("#8A2A2A"))
	_sea.draw_rect(Rect2(from - Vector2(1, 11), Vector2(4, 13)), Color("#F5E3C0"))
	_sea.draw_rect(Rect2(from - Vector2(0, 10), Vector2(1, 11)), Color("#3A2A2A"))
	_sea.draw_rect(Rect2(from + Vector2(1, -10), Vector2(6, 4)), Color("#C2362E"))
