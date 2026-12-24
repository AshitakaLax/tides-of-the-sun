extends TestCase
## The wheels of the Gear Hall: where their floor is, and how they carry somebody.


func test_the_arm_is_the_only_way_onto_the_hub() -> void:
	for side: String in GearWheel.SIDES:
		var floor_cells := 0
		for y: int in GearWheel.CELLS:
			for x: int in GearWheel.CELLS:
				floor_cells += 1 if GearWheel.has_floor(Vector2i(x, y), side) else 0
		equal(floor_cells, 15, "hub and arm toward " + side)
	check(GearWheel.has_floor(Vector2i(3, 6), "down"), "the arm reaches the ledge below")
	check(not GearWheel.has_floor(Vector2i(3, 6), "left"), "and leaves it")


func test_it_swings_between_two_sides_and_a_lever_changes_one() -> void:
	GameSession.new_game()
	var wheel := _wheel()
	equal(_sides(wheel, 3), PackedStringArray(["left", "down", "left"]), "before the lever")
	GameSession.dials["gear_a"] = 1
	equal(_sides(wheel, 3), PackedStringArray(["down", "right", "down"]), "after the lever")


func test_a_quarter_turn_carries_a_cell_onto_a_cell() -> void:
	GameSession.new_game()
	var wheel := _wheel()
	wheel.area = Rect2i(10, 10, 7, 7)
	while not wheel.is_turning():
		wheel.run(0.05)
	var from := GameMap.point_of(Vector2i(13, 16)) - wheel.middle()
	while wheel.is_turning():
		wheel.run(0.05)
	equal(wheel.side, "left", "the arm")
	equal(GameMap.cell_of(wheel.middle() + from.rotated(wheel.angle())), Vector2i(10, 13), "from the lower ledge to the left one")


func test_levers_and_valves() -> void:
	equal(WorldScreen.next_value(1, 2, "up"), 2, "a valve that opens")
	equal(WorldScreen.next_value(2, 2, "up"), 2, "is open at some point")
	equal(WorldScreen.next_value(0, 2, "down"), 0, "and closed at some point")
	equal(WorldScreen.next_value(1, 1, "next"), 0, "a lever goes back")


func _wheel() -> GearWheel:
	var wheel := show(GearWheel.new()) as GearWheel
	wheel.dial = "gear_a"
	return wheel


## The next sides the arm comes to rest at.
func _sides(wheel: GearWheel, count: int) -> PackedStringArray:
	var out := PackedStringArray()
	while out.size() < count:
		if wheel.run(0.1) and not wheel.is_turning():
			out.append(wheel.side)
	return out
