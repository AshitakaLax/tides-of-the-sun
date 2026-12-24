class_name PartyRow
extends Control
## Name, HP, MP and the filling ATB bar of one party member in battle.

const BAR := Vector2(48, 5)
const SHEET := preload("res://assets/ui/battle_gauges.png")
## Rows of the sheet, from the top.
enum Fill {EMPTY, HP, HP_LOW, MP, ATB, ATB_FULL}

var fighter: Fighter
## Highlighted while this member chooses.
var active: bool = false

var _atb: float = 0.0


func _init(who: Fighter = null) -> void:
	fighter = who
	custom_minimum_size = Vector2(178, 14)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_delta: float) -> void:
	_atb = fighter.atb / Balance.ATB_FULL
	queue_redraw()


func _draw() -> void:
	var font := get_theme_default_font()
	var text := get_theme_color("font_color", "Label")
	if fighter.is_down():
		text = Color("#7B8CAD")
	elif active:
		text = Color("#FFC764")
	draw_string(font, Vector2(0, 10), fighter.display_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, text)
	var share := float(fighter.hp) / fighter.stats["max_hp"]
	draw_string(font, Vector2(44, 10), str(fighter.hp), HORIZONTAL_ALIGNMENT_RIGHT, 22, 11,
			Color("#FF8A6B") if share < 0.25 else text)
	draw_string(font, Vector2(98, 10), str(fighter.mp), HORIZONTAL_ALIGNMENT_RIGHT, 16, 11, text)
	_bar(Vector2(70, 5), 26.0, share, Fill.HP_LOW if share < 0.25 else Fill.HP)
	_bar(Vector2(118, 5), 10.0, float(fighter.mp) / maxi(1, fighter.stats["max_mp"]), Fill.MP)
	_bar(Vector2(132, 5), 46.0, _atb, Fill.ATB_FULL if _atb >= 1.0 else Fill.ATB)


func _bar(at: Vector2, width: float, share: float, fill: Fill) -> void:
	draw_texture_rect_region(SHEET, Rect2(at, Vector2(width - 1, BAR.y)), Rect2(0, 0, width - 1, BAR.y))
	draw_texture_rect_region(SHEET, Rect2(at + Vector2(width - 1, 0), Vector2(1, BAR.y)), Rect2(BAR.x - 1, 0, 1, BAR.y))
	var filled := roundf((width - 2.0) * clampf(share, 0.0, 1.0))
	if filled > 0.0:
		draw_texture_rect_region(SHEET, Rect2(at + Vector2(1, 0), Vector2(filled, BAR.y)),
				Rect2(1, fill * BAR.y, filled, BAR.y))
