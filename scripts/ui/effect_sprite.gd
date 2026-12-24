class_name EffectSprite
extends Sprite2D
## Plays one sheet of assets/effects once and then disappears.

const FRAME := Vector2i(64, 64)
const FRAME_SECONDS: float = 0.07


func play(id: String, seconds_each: float = FRAME_SECONDS) -> void:
	texture = load("res://assets/effects/%s.png" % id) as Texture2D
	region_enabled = true
	z_index = 10
	for i: int in texture.get_width() / FRAME.x:
		region_rect = Rect2(Vector2(i * FRAME.x, 0), FRAME)
		await get_tree().create_timer(seconds_each).timeout
	queue_free()
