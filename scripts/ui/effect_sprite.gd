class_name EffectSprite
extends Sprite2D
## Plays one sheet of assets/effects once and then disappears. Frames are 64x64, or 640x240 when an
## effect fills the whole screen.

const FRAME := Vector2i(64, 64)
const WHOLE_SCREEN := Vector2i(640, 240)
const FRAME_SECONDS: float = 0.07


## `held` gives single frames a time of their own.
func play(id: String, seconds_each: float = FRAME_SECONDS, held: Dictionary = {}) -> void:
	texture = load("res://assets/effects/%s.png" % id) as Texture2D
	var frame := frame_of(texture)
	region_enabled = true
	z_index = 10
	for i: int in texture.get_width() / frame.x:
		region_rect = Rect2(Vector2(i * frame.x, 0), frame)
		await get_tree().create_timer(held.get(i, seconds_each) as float).timeout
	queue_free()


static func frame_of(sheet: Texture2D) -> Vector2i:
	return WHOLE_SCREEN if sheet.get_height() == WHOLE_SCREEN.y else FRAME
