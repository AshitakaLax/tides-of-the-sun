extends TestCase
## The rides along the lines of Tower Row.

const FRAME: float = 1.0 / 60.0


func test_every_line_can_be_flown_without_a_scratch() -> void:
	for line: int in range(1, ZipRun.LINES.size() + 1):
		var run := ZipRun.on_line(line)
		_fly(run, func() -> float: return _free_side(run))
		check(run.finished, "line %d ends" % line)
		equal(run.bumps, 0, "no gull on line %d" % line)


func test_nobody_who_hangs_still_gets_through() -> void:
	for line: int in range(1, ZipRun.LINES.size() + 1):
		var run := ZipRun.on_line(line)
		_fly(run, func() -> float: return 0.0)
		check(run.bumps >= 2, "line %d is no nap: %d bumps" % [line, run.bumps])
		check(run.finished, "and still she gets there")


func test_lines_get_harder() -> void:
	var gaps := PackedFloat32Array()
	for line: Array in ZipRun.LINES:
		gaps.append((line[-1][0] - line[0][0]) / line.size())
	check(gaps[0] > gaps[1] and gaps[1] > gaps[2], "more gulls in less time: %s" % gaps)


func test_a_missed_hook_comes_again() -> void:
	var run := ZipRun.on_line(1)
	var said: Array[String] = []
	run.happened.connect(func(what: String) -> void: said.append(what))
	run.time = run.hook_at - ZipRun.REACH - 0.3
	for gull: ZipRun.Gull in run.gulls:
		gull.passed = true
	run.run(FRAME, 0.0, true)
	check(not run.finished, "too early")
	for i: int in 90:
		run.run(FRAME, 0.0)
	equal(said, ["missed"] as Array[String], "she swings back")
	check(run.nearness(run.hook_at) < 0.1, "and the hook is far away again")
	for i: int in 600:
		run.run(FRAME, 0.0, run.hook_is_near())
	equal(said[-1], "hook", "the second time she has it")


func _fly(run: ZipRun, way: Callable) -> void:
	for i: int in 60 * 60:
		if run.finished:
			return
		run.run(FRAME, way.call() as float, run.hook_is_near())


## The side that is free when the next gulls arrive.
func _free_side(run: ZipRun) -> float:
	var taken: Array[int] = []
	var next := INF
	for gull: ZipRun.Gull in run.gulls:
		if not gull.passed and gull.at <= next:
			next = gull.at
			taken.append(gull.side)
	for side: int in [0, -1, 1]:
		if not taken.has(side):
			return side
	return 0.0
