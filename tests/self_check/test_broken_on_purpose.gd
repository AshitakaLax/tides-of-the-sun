extends TestCase
## Run only with `-- --dir=self_check`. All four must be reported as failures.


func test_wrong_answer() -> void:
	equal(1 + 1, 3, "this comparison is wrong on purpose")


func test_checks_nothing() -> void:
	pass


func test_reports_an_error() -> void:
	check(true, "never shown")
	push_error("reported on purpose")


func test_crashes() -> void:
	check(true, "never shown")
	var nothing: Node = null
	nothing.queue_free()
