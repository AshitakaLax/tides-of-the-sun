extends TestCase


func test_scale_is_a_whole_number() -> void:
	equal(ScreenFit.scale_for(Vector2i(1280, 720)), 3, "720p")
	equal(ScreenFit.scale_for(Vector2i(2400, 1080)), 4, "1080p phone")
	equal(ScreenFit.scale_for(Vector2i(3200, 1440)), 6, "1440p phone")
	equal(ScreenFit.scale_for(Vector2i(300, 200)), 1, "a tiny window")


func test_touch_rows_are_at_least_48dp() -> void:
	for phone: Array in [[Vector2i(1280, 720), 320], [Vector2i(2400, 1080), 420], [Vector2i(3200, 1440), 560],
			[Vector2i(2400, 1080), 640]]:
		var scale := ScreenFit.scale_for(phone[0])
		var dpi: int = phone[1]
		var row := ScreenFit.touch_row(dpi, scale)
		check(row * scale * 160.0 / dpi >= 48.0, "%s at %d dpi gives rows of %d" % [phone[0], dpi, row])
	equal(ScreenFit.touch_row(1, 4), ScreenFit.MIN_ROW, "a display that reports nonsense")
	equal(ScreenFit.touch_row(5000, 1), ScreenFit.MAX_ROW, "and one that reports too much")


func test_insets_keep_clear_of_a_camera_hole() -> void:
	# 2400x1080 shows 533x240 at scale 4: a border of 134 pixels left and right, 60 above.
	var shown := Vector2i(533, 240)
	var window := Vector2i(2400, 1080)
	var small := ScreenFit.insets(Rect2i(120, 0, 2280, 1080), window, shown, 4)
	equal(small[SIDE_LEFT], 0, "the border already hides a small cutout")
	var large := ScreenFit.insets(Rect2i(180, 0, 2220, 1080), window, shown, 4)
	equal(large[SIDE_LEFT], 12, "a large one moves the menu in")
	equal([large[SIDE_TOP], large[SIDE_RIGHT], large[SIDE_BOTTOM]], [0, 0, 0], "the other edges stay")
