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
		"map":
			await _open_map()
		_:
			push_error("No screen called '%s'" % screen)


## `--shot=map --map=map_lantern_cove --at=30,20 --beats=b01,b02 --quests=sq_x=2`: a place as it
## is after those beats, without the scenes that would start there.
func _open_map() -> void:
	GameSession.new_game()
	for beat: String in _option("beats").split(",", false):
		for who: String in Content.beat(beat).party:
			GameSession.party.join(who)
		for flag: String in Content.beat(beat).sets:
			GameSession.set_flag(flag)
	for quest: String in _option("quests").split(",", false):
		GameSession.quest_steps[quest.get_slice("=", 0)] = quest.get_slice("=", 1).to_int()
		if quest.get_slice("=", 1).to_int() == Content.quest(quest.get_slice("=", 0)).steps.size():
			GameSession.set_flag(Content.quest(quest.get_slice("=", 0)).done_flag)
	for name: String in _option("used").split(",", false):
		GameSession.used[name] = true
	var world := Main.WORLD.instantiate() as WorldScreen
	await _main.change_to(world)
	var first := (load("res://scenes/maps/%s.tscn" % _option("map")) as PackedScene).instantiate() as GameMap
	var spawns := first.get_node("Stands").get_children().filter(func(one: Node) -> bool: return one.get("kind") == "spawn")
	world.set_map(_option("map"), (spawns[0] as MapThing).id)
	first.free()
	if _option("at") != "":
		var at := _option("at").split(",")
		world.gather(GameMap.point_of(Vector2i(at[0].to_int(), at[1].to_int())), _option("facing") if _option("facing") != "" else "down")


static func _option(name: String) -> String:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--%s=" % name):
			return arg.get_slice("=", 1)
	return ""
