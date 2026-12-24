extends TestCase
## The rules of the Great Canopy Race, without a screen.

const FRAME: float = 1.0 / 60.0


func test_a_good_runner_wins_and_helps() -> void:
	var run := RaceRun.new()
	var slips := _count(run, ["slip", "tear"])
	RacePlayer.new(run).finish()
	check(run.won(), "%.1f seconds, %d falls" % [run.seconds, slips[0]])
	equal(slips[0], 0, "falls")
	equal(run.caught, RaceRun.PARCELS, "parcels caught")
	check(run.seconds > RaceRun.TARGET_SECONDS - 16.0, "it stays exciting: %.1f seconds" % run.seconds)
	check(RaceRun.TARGET_SECONDS - run.seconds > RaceRun.CLIMB_SECONDS * 2.0, "two falls are forgiven: %.1f seconds" % run.seconds)


func test_nobody_loses_the_race_itself() -> void:
	var run := RaceRun.new()
	_play(run, func() -> bool: return false)
	check(run.finished, "who never jumps still arrives")
	check(not run.won(), "but late: %.1f seconds" % run.seconds)
	equal(run.caught, 0, "and without the parcels")


func test_pressing_all_the_time_is_no_way_to_win() -> void:
	var run := RaceRun.new()
	var frame := [0]
	_play(run, func() -> bool:
		frame[0] += 1
		return frame[0] % 8 < 4)
	check(run.finished, "it ends")
	check(not run.won(), "hopping along takes %.1f seconds" % run.seconds)


func test_a_short_press_is_a_short_jump() -> void:
	var widths := PackedFloat32Array()
	for held: float in [0.04, 1.0]:
		var run := RaceRun.new()
		var from := run.place.x
		var time := 0.0
		while time < 0.1 or not run.on_ground:
			run.run(FRAME, time < held)
			time += FRAME
		widths.append(run.place.x - from)
	check(widths[0] < widths[1] * 0.65, "short %.0f, long %.0f" % [widths[0], widths[1]])


func _play(run: RaceRun, hold: Callable) -> void:
	for i: int in 60 * 300:
		if run.finished:
			return
		run.run(FRAME, hold.call())


func _count(run: RaceRun, what: Array) -> Array[int]:
	var out: Array[int] = [0]
	run.happened.connect(func(name: String, at: Vector2) -> void:
		if what.has(name):
			out[0] += 1
			if OS.get_cmdline_user_args().has("--trace"):
				print("%s at tile %d, height %d, second %.1f" % [name, at.x / 16, at.y, run.seconds]))
	return out
