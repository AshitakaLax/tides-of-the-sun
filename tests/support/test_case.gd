class_name TestCase
extends RefCounted
## Base class of every test. A fresh instance runs each test_* method.

## More than this many problems from one test would hide the useful ones.
const MAX_PROBLEMS: int = 25

var tree: SceneTree
var checks: int = 0
var problems: PackedStringArray = []

var _nodes: Array[Node] = []


func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		_problem(message)


func equal(actual: Variant, expected: Variant, message: String) -> void:
	checks += 1
	if actual != expected:
		_problem("%s: expected %s, got %s" % [message, expected, actual])


func near(actual: float, expected: float, message: String) -> void:
	checks += 1
	if absf(actual - expected) > 0.001:
		_problem("%s: expected %f, got %f" % [message, expected, actual])


## Adds a node to the running tree until the test ends.
func show(node: Node) -> Node:
	tree.root.add_child(node)
	_nodes.append(node)
	return node


func clean_up() -> void:
	clean_up_nodes()


## Takes away what is on the screen, for a test that looks at several.
func clean_up_nodes() -> void:
	for node: Node in _nodes:
		if is_instance_valid(node):
			node.free()
	_nodes.clear()


func _problem(message: String) -> void:
	if problems.size() < MAX_PROBLEMS:
		problems.append(message)
	elif problems.size() == MAX_PROBLEMS:
		problems.append("... and more")
