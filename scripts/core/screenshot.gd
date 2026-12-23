class_name Screenshot
extends RefCounted
## Debug builds only: opens one screen, saves what the display really shows, and quits.
##
##     tools/shot.sh title 2400x1080 /tmp/title.png
##
## That script runs `godot --resolution <w>x<h> -- --shot=<screen> --out=<file>`.

var _main: Main


func _init(main: Main) -> void:
	_main = main


static func wanted() -> bool:
	return _option("shot") != ""


func take() -> void:
	await _open(_option("shot"))
	await _main.get_tree().create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	var image := DisplayServer.screen_get_image(DisplayServer.window_get_current_screen())
	var err := image.save_png(_option("out")) if image != null else ERR_UNAVAILABLE
	print("%s: %s" % [_option("out"), error_string(err)])
	_main.get_tree().quit(0 if err == OK else 1)


func _open(screen: String) -> void:
	match screen:
		"title":
			await _main.show_title()
		"card":
			var card := Main.PLACE_CARD.instantiate() as PlaceCard
			await _main.change_to(card)
			card.show_beat(_option("beat") if _option("beat") != "" else "b01")
		_:
			push_error("No screen called '%s'" % screen)


static func _option(name: String) -> String:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--%s=" % name):
			return arg.get_slice("=", 1)
	return ""
