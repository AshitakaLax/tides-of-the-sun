class_name ScreenFit
extends RefCounted
## Turns facts about the real display into game pixels. The game always shows 240 rows,
## scaled by a whole number, so the same menu covers more or less glass on each phone.

const MIN_TOUCH_DP: float = 48.0
## Smallest and largest row, in game pixels, whatever the display claims about itself.
const MIN_ROW: int = 24
const MAX_ROW: int = 48

## Tests and screenshots set this to see the screens with the rows of a real phone.
static var forced_row: int = 0


## Whole number of screen pixels per game pixel, as Godot's integer stretch picks it.
static func scale_for(window: Vector2i, base_height: int = 240) -> int:
	return maxi(1, floori(window.y / float(base_height)))


## Height in game pixels of a target that is at least 48dp tall.
static func touch_row(dpi: int, scale: int) -> int:
	return clampi(ceili(MIN_TOUCH_DP * dpi / 160.0 / scale), MIN_ROW, MAX_ROW)


## Space in game pixels that a camera hole or rounded corner takes from each edge.
## `safe` and `window` are in screen pixels; `shown` is the size of the game's own view.
static func insets(safe: Rect2i, window: Vector2i, shown: Vector2i, scale: int) -> Dictionary[Side, int]:
	var border := (window - shown * scale) / 2
	return {
		SIDE_LEFT: _inset(safe.position.x - border.x, scale),
		SIDE_TOP: _inset(safe.position.y - border.y, scale),
		SIDE_RIGHT: _inset(window.x - safe.end.x - border.x, scale),
		SIDE_BOTTOM: _inset(window.y - safe.end.y - border.y, scale),
	}


## Keeps a full-screen control inside the safe area of the current display.
static func fit(control: Control) -> void:
	if not OS.has_feature("mobile"):
		return
	var window := DisplayServer.window_get_size()
	var shown := Vector2i(control.get_viewport_rect().size)
	var edges := insets(DisplayServer.get_display_safe_area(), window, shown, scale_for(window))
	control.offset_left = edges[SIDE_LEFT]
	control.offset_top = edges[SIDE_TOP]
	control.offset_right = -edges[SIDE_RIGHT]
	control.offset_bottom = -edges[SIDE_BOTTOM]


static func current_touch_row() -> int:
	if forced_row > 0:
		return forced_row
	return touch_row(DisplayServer.screen_get_dpi(), scale_for(DisplayServer.window_get_size()))


static func _inset(pixels: int, scale: int) -> int:
	return maxi(0, ceili(pixels / float(scale)))
