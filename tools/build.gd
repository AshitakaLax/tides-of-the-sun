extends SceneTree
## Builds the scenes of all maps and the events of all islands from their texts:
##
##     godot --headless --path . --script res://tools/build.gd
##     godot --headless --path . --script res://tools/build.gd -- --only=maps
##
## The builders are loaded late because the game's scripts need the autoload to exist.

const BUILDERS: Dictionary[String, String] = {
	"maps": "res://tools/maps/map_builder.gd",
	"events": "res://tools/events/event_builder.gd",
}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var good := true
	for name: String in BUILDERS:
		if OS.get_cmdline_user_args().is_empty() or OS.get_cmdline_user_args().has("--only=" + name):
			var script := load(BUILDERS[name]) as GDScript
			var builder: Object = script.new() if script != null and script.can_instantiate() else null
			good = builder != null and builder.call("build_all") == true and good
	quit(0 if good else 1)
