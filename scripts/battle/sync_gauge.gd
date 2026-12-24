class_name SyncGauge
extends Control
## The name of a Sea-Sync that waits for a partner, and a gauge that fills while they get ready.

const SHEET := "res://assets/ui/sync_gauge.png"
const BAR := Vector2(96, 16)
## The part of the picture that fills, between the two knots.
const WATER := Vector2(16, 80)

var _name: String = ""
var _share: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = BAR
	hide()


func show_waiting(battle: Battle) -> void:
	var waiting := battle.waiting_sync()
	visible = not waiting.is_empty()
	if visible:
		_name = Content.sea_sync(waiting["id"]).display_name
		_share = waiting["share"]
		queue_redraw()


func _draw() -> void:
	var sheet := load(SHEET) as Texture2D
	var at := Vector2(roundf((size.x - BAR.x) / 2.0), 12)
	draw_string(get_theme_default_font(), Vector2(0, 9), _name, HORIZONTAL_ALIGNMENT_CENTER, size.x, 11, Color("#FFC764"))
	draw_texture_rect_region(sheet, Rect2(at, BAR), Rect2(Vector2.ZERO, BAR))
	var row := 2 if _share > 0.9 and Time.get_ticks_msec() % 300 < 150 else 1
	var filled := BAR.x if _share >= 1.0 else roundf(lerpf(WATER.x, WATER.y, _share))
	draw_texture_rect_region(sheet, Rect2(at, Vector2(filled, BAR.y)), Rect2(0, row * BAR.y, filled, BAR.y))
