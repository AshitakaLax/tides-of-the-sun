class_name ChartScreen
extends Control
## The sea chart at the helm of the Windrunner. Islands come out of the clouds as the story reaches
## them, and the player picks where to sail.

signal chosen(island: String)

const FRAME := Vector2i(64, 48)
const CAY_FRAME := Vector2i(24, 24)
## A cay is small, a finger is not.
const CAY_BUTTON := Vector2(38, 36)
const PICTURE := Vector2(640, 240)
const UNKNOWN: int = 0
const KNOWN: int = 1
const PICKED: int = 2
## Every island in the order of the story: the middle of its picture on the chart, when it comes out
## of the clouds, where a landing party goes ashore, and the part of the ship that she needs to get there.
## No landing means that it is not built yet. New places go at the end: saves count them.
const ISLANDS: Dictionary[String, Array] = {
	"verbena_cay": [Vector2(198, 158), "", "map_lantern_cove", "skiff", ""],
	"port_brass": [Vector2(264, 108), "", "map_windrunner_berth", "from_ship", ""],
	"mistwood_isle": [Vector2(336, 150), "windrunner_gained", "map_mistwood_landing", "from_ship", "ship_paddle_engine"],
	"crownhaven_atoll": [Vector2(320, 58), "core_mistwood_lent", "map_kingsreach_harbor", "from_ship", "ship_reef_keel"],
	"starlight_shoals": [Vector2(402, 102), "jen_saw_corin", "map_driftlight_long_dock", "from_ship", "ship_storm_prow"],
	"obsidian_channel": [Vector2(408, 158), "varek_plan_known", "", "", "ship_storm_prow"],
	"mount_ignis": [Vector2(446, 52), "ch_never_open", "", "", ""],
	"cay_teakettle": [Vector2(366, 92), "ship_glider_sails", "map_cay_teakettle", "from_ship", "ship_glider_sails"],
	"cay_long_nap": [Vector2(384, 60), "ship_glider_sails", "map_cay_long_nap", "from_ship", "ship_glider_sails"],
}
const CAYS: PackedStringArray = ["cay_teakettle", "cay_long_nap", "cay_marigold", "cay_first_step"]

@onready var _sea: TextureRect = $Sea
@onready var _name: Label = $Safe/Note/Lines/Name
@onready var _about: Label = $Safe/Note/Lines/About
@onready var _back: Button = $Safe/Back
@onready var _core: Button = $Safe/Core

var _here: String = ""
var _picked: String = ""
var _buttons: Dictionary[String, Button] = {}


func _ready() -> void:
	resized.connect(_lay_out)
	_lay_out()
	_back.custom_minimum_size = Vector2(56, ScreenFit.current_touch_row())
	_back.pressed.connect(func() -> void: chosen.emit(""))
	_sea.draw.connect(_draw_route)
	_core.visible = Relay.is_one_at_a_time()
	_core.custom_minimum_size = _back.custom_minimum_size
	_core.pressed.connect(_change_core)
	_show_core()


## Lets the player pick an island. An empty answer means that the ship stays.
func pick(here: String) -> String:
	_here = here
	for id: String in ISLANDS:
		var button := Button.new()
		button.name = id
		button.flat = true
		var size_there := CAY_BUTTON if CAYS.has(id) else Vector2(FRAME)
		button.custom_minimum_size = size_there
		button.size = size_there
		button.position = ISLANDS[id][0] - size_there / 2.0
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		# Before the ship can glide, nobody knows that there is anything.
		button.visible = is_known(id) or not CAYS.has(id)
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
	_dim()
	_buttons[here].grab_focus()
	return await chosen


static func is_known(id: String) -> bool:
	return Conditions.met(ISLANDS[id][1] as String) if ISLANDS[id][1] != "ch_never_open" else false


## Milestones that are not built yet have no landing.
static func has_landing(id: String) -> bool:
	return ISLANDS[id][2] != ""


## The part of the ship that would have to work, and does not, because another core does.
static func lacks(id: String) -> String:
	var part: String = ISLANDS[id][4]
	return part if part != "" and Relay.is_one_at_a_time() and Relay.ship_part() != part else ""


static func name_of(id: String) -> String:
	return Content.map(ISLANDS[id][2] as String).display_name if CAYS.has(id) else Content.island(id).display_name


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		Sound.play("menu_cancel")
		chosen.emit("")


func _sail_to(id: String) -> void:
	if id == _here or not has_landing(id) or lacks(id) != "":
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
	_name.text = name_of(id)
	if id != _here and has_landing(id) and lacks(id) != "":
		_about.text = tr("chart.lacks").format({"part": tr("chart." + lacks(id))})
	else:
		_about.text = tr("chart.here" if id == _here else "chart.sail" if has_landing(id) else "chart.later")
	_sea.queue_redraw()


## Since the relay is gone, one core at a time drives the ship, and one part of her works.
func _change_core() -> void:
	Relay.next_ship_part()
	Sound.play("menu_confirm")
	_show_core()
	_dim()
	_show(_picked)


func _show_core() -> void:
	if _core.visible:
		_core.text = tr("chart." + Relay.ship_part())
		_core.icon = load("res://assets/icons/key_items/%s.png" % Relay.SHIP_PARTS[Relay.ship_part()]) as Texture2D


func _dim() -> void:
	for id: String in _buttons:
		_buttons[id].modulate = Color(1, 1, 1, 0.45) if lacks(id) != "" and id != _here else Color.WHITE


func _look(id: String, column: int) -> AtlasTexture:
	var picture := AtlasTexture.new()
	if CAYS.has(id):
		picture.atlas = load("res://assets/ui/sea_chart_cays.png") as Texture2D
		picture.region = Rect2(Vector2(maxi(column - 1, 0), CAYS.find(id)) * Vector2(CAY_FRAME), CAY_FRAME)
		return picture
	picture.atlas = load("res://assets/ui/sea_chart_islands.png") as Texture2D
	picture.region = Rect2(Vector2(column, ISLANDS.keys().find(id)) * Vector2(FRAME), FRAME)
	return picture


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	_sea.position = ((size - PICTURE) / 2.0).round()
	# Below the compass rose, where the chart is empty.
	_core.position.x = maxf(6.0, roundf(size.x / 2.0) - 212.0 - ($Safe as Control).position.x)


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
