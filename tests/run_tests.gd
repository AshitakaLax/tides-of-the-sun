extends SceneTree
## Runs every test and exits nonzero when one fails.
##
##     godot --headless --path . --script res://tests/run_tests.gd
##     godot --headless --path . --script res://tests/run_tests.gd -- --only=balance
##
## A test is a method called test_* on a class in tests/unit, tests/content or tests/scenes that
## extends TestCase. It also fails when it checks nothing, or when Godot reports any error while it
## runs, so a crashed test can never look like a passing one.
##
## `-- --dir=self_check` runs tests that are broken on purpose. That command must fail.

const DIRS: PackedStringArray = ["unit", "content", "scenes"]

var _only: String = ""
var _dirs: PackedStringArray = DIRS


func _initialize() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--only="):
			_only = arg.trim_prefix("--only=")
		elif arg.begins_with("--dir="):
			_dirs = [arg.trim_prefix("--dir=")]
	_run.call_deferred()


func _run() -> void:
	# Never look at, or touch, the saves of whoever runs the tests.
	root.get_node("GameSession").set("save_dir", "user://test_saves")
	var errors := ErrorCatcher.new()
	OS.add_logger(errors)
	var passed := 0
	var failures := PackedStringArray()
	var started := Time.get_ticks_msec()
	for dir: String in _dirs:
		for file: String in DirAccess.get_files_at("res://tests/" + dir):
			if not file.begins_with("test_") or not file.ends_with(".gd"):
				continue
			var suite := file.trim_prefix("test_").trim_suffix(".gd")
			if _only != "" and not suite.contains(_only):
				continue
			errors.take()
			var script := load("res://tests/%s/%s" % [dir, file]) as GDScript
			if script == null or not script.can_instantiate():
				failures.append("%s: the script does not load\n%s" % [suite, "\n".join(errors.take())])
				continue
			for method: Dictionary in script.get_script_method_list():
				var name: String = method["name"]
				if not name.begins_with("test_"):
					continue
				_forget_saves()
				var test := script.new() as TestCase
				test.tree = self
				await test.call(name)
				test.clean_up()
				var problems := test.problems.duplicate()
				problems.append_array(errors.take())
				if problems.is_empty() and test.checks == 0:
					problems.append("nothing was checked")
				if problems.is_empty():
					passed += 1
				else:
					failures.append("%s.%s\n    %s" % [suite, name, "\n    ".join(problems)])
	OS.remove_logger(errors)
	for failure: String in failures:
		print("FAIL ", failure)
	print("%d passed, %d failed in %d ms" % [passed, failures.size(), Time.get_ticks_msec() - started])
	if passed == 0 and failures.is_empty():
		print("No tests were found.")
	quit(0 if failures.is_empty() and passed > 0 else 1)


## No test may see what another one saved.
func _forget_saves() -> void:
	DirAccess.make_dir_recursive_absolute("user://test_saves")
	for file: String in DirAccess.get_files_at("user://test_saves"):
		DirAccess.remove_absolute("user://test_saves/" + file)
