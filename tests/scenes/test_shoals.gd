extends ScreenTest
## What the Starlight Shoals bring: breath under water, lines between towers, and steps that glow.


func test_air_runs_out_and_comes_back() -> void:
	var world := await _somewhere()
	world.map.air = 60.0
	world._breath.arrive(world)
	check(not world._breath.hold(world, 30.0), "half a breath is left")
	equal(roundi(world._breath.left), 30, "thirty seconds of it")
	var vent := MapThing.new()
	vent.kind = "vent"
	vent.area = Rect2i(world.leader().cell(), Vector2i.ONE)
	world.map.things.append(vent)
	check(not world._breath.hold(world, 1.0), "everybody breathes")
	equal(world._breath.left, 60.0, "with full lungs")
	var here := world.leader().position
	world.map.things.erase(vent)
	check(not world._breath.hold(world, 59.0), "a long way")
	check(world._breath.hold(world, 2.0), "and nothing is left")
	check(world._breath.last_place(world.map).distance_to(here) < 20.0, "they wake at the vent")
	vent.free()


func test_no_air_is_needed_on_land() -> void:
	var world := await _somewhere()
	check(not world._breath.hold(world, 1000.0), "nobody counts breaths in a village")
	check(not world._breath.visible, "and no gauge is seen")


func test_a_line_carries_everybody() -> void:
	var world := await _somewhere()
	var goal := world.leader().cell() + Vector2i(0, 3)
	var line := MapThing.new()
	line.kind = "zip"
	line.id = "test_line"
	line.area = Rect2i(world.leader().cell(), Vector2i.ONE)
	line.numbers = {"to_col": goal.x, "to_row": goal.y}
	world.map.things.append(line)
	await world._ride_line(line)
	equal(world.leader().cell(), goal, "Ellie is at the other end")
	for walker: Walker in world.party:
		check(walker.position.distance_to(GameMap.point_of(goal)) < 40.0, walker.id + " as well")
	check(not world.is_busy(), "and can walk on")
	world.map.things.erase(line)
	line.free()


func test_steps_glow_at_night() -> void:
	var world := await _somewhere()
	world.map.glow_when = "starry"
	world._glow.arrive()
	for i: int in 8:
		world.party[0].position.x += 8.0
		world._glow.follow(world, 0.05)
	check(world._glow._rings.size() >= 2, "every step leaves a ring")
	GameSession.dials["shoals_day"] = 1
	for i: int in 40:
		world.party[0].position.x += 8.0
		world._glow.follow(world, 0.05)
	equal(world._glow._rings.size(), 0, "but not by day")


func _somewhere() -> WorldScreen:
	return await _world()


## On a phone the stick is the only way to steer, so it has to lie above the picture.
func test_steering_by_touch() -> void:
	var world := await _world("map_lantern_cove", "start")
	var before := world._touch.get_index()
	world._touch.show()
	var screen := Control.new()
	screen.set_anchors_preset(Control.PRESET_FULL_RECT)
	await world._open_steered(screen)
	var finger := InputEventScreenTouch.new()
	finger.position = Vector2(80, 160)
	finger.pressed = true
	Input.parse_input_event(finger)
	Input.flush_buffered_events()
	await tree.process_frame
	var drag := InputEventScreenDrag.new()
	drag.position = Vector2(50, 160)
	Input.parse_input_event(drag)
	Input.flush_buffered_events()
	await tree.process_frame
	check(Input.get_axis("move_left", "move_right") < -0.5, "the thumb leans left")
	finger = finger.duplicate() as InputEventScreenTouch
	finger.pressed = false
	Input.parse_input_event(finger)
	Input.flush_buffered_events()
	await tree.process_frame
	equal(Input.get_axis("move_left", "move_right"), 0.0, "and lets go")
	await world._close_steered(screen)
	equal(world._touch.get_index(), before, "afterwards the stick is where it was")
