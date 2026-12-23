class_name ErrorCatcher
extends Logger
## Collects every error and warning Godot reports while a test runs.

var _mutex := Mutex.new()
var _seen: PackedStringArray = []


func _log_error(function: String, file: String, line: int, code: String, rationale: String,
		_editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
	_mutex.lock()
	var kind := "warning" if error_type == ERROR_TYPE_WARNING else "error"
	_seen.append("%s: %s (%s:%d in %s)" % [kind, rationale if rationale != "" else code, file, line, function])
	_mutex.unlock()


## Returns what was collected since the last call and starts again.
func take() -> PackedStringArray:
	_mutex.lock()
	var out := _seen
	_seen = []
	_mutex.unlock()
	return out
