extends ScreenTest
## Nobody has to stand exactly in front of somebody to talk to them.


func test_people_can_be_reached_from_all_around() -> void:
	var world := await _on("map_lantern_cove", "bell")
	var siro := world.map.thing("npc_old_siro")
	var middle := GameMap.point_of(siro.area.position)
	var tried := 0
	for x: int in range(-20, 21, 4):
		for y: int in range(-20, 21, 4):
			var spot := middle + Vector2(x, y)
			if not world._fits(spot) or Vector2(x, y).length() > 26.0:
				continue
			tried += 1
			world.leader().position = spot
			world.leader().look_at_point(middle)
			check(world.in_front() == siro, "Ellie sees Siro from %d, %d" % [x, y])
			world.leader().look(["right", "left"][int(x > 0)] if absi(x) < absi(y) else ["down", "up"][int(y > 0)])
			var found := world.in_front()
			check(found == siro or found != null and world._edge_of(found).distance_to(spot) < world._edge_of(siro).distance_to(spot),
					"and with him at her side, unless something else is closer, from %d, %d" % [x, y])
	check(tried > 20, "there is room around him: %d" % tried)
	world.leader().position = middle + Vector2(0, 16)
	world.leader().look("down")
	check(world.in_front() == siro, "a touch away he is found even behind her back")
	world.leader().position = middle + Vector2(0, 30)
	check(world.in_front() != siro, "but not from farther off")


func test_ellie_turns_to_whom_she_talks_to() -> void:
	var world := await _on("map_lantern_cove", "bell")
	var wren := world.map.thing("npc_wren")
	world.leader().position = GameMap.point_of(wren.area.position) + Vector2(0, 20)
	world.leader().look("left")
	world.interact()
	equal(world.leader().facing, "up", "she looks at her friend")
	check(world.is_busy(), "who has something to say")


func test_what_is_straight_ahead_comes_first() -> void:
	var world := await _on("map_lantern_cove", "bell")
	for thing: MapThing in world.map.things:
		if not thing.present or thing.kind not in ["person", "chest", "save"]:
			continue
		for way: String in Walker.DIRECTIONS:
			var cell: Vector2i = thing.area.position - Walker.DIRECTIONS[way]
			if world.map.is_free(cell):
				world.leader().position = GameMap.point_of(cell)
				world.leader().look(way)
				check(world.in_front() == thing, "%s, looking %s: %s" % [thing.id, way, world.in_front().id if world.in_front() != null else "nothing"])


## A counter may have a text of its own. Whoever comes for a bed or a mango still gets the keeper first.
func test_the_keeper_answers_across_the_counter() -> void:
	var keepers: Dictionary[String, String] = {
		"map_anchor_inn": "npc_dame_orla",
		"map_beaker_inn": "npc_osei",
		"map_royal_outfitters": "villager_q-2",
		"map_royal_museum": "npc_curator_pell",
		"map_salt_cellar_inn": "npc_salt_and_lime",
	}
	for id: String in keepers:
		var world := await _on(id, "door")
		var keeper := world.map.thing(keepers[id])
		for aside: int in [-1, 0, 1]:
			var cell := keeper.area.position + Vector2i(aside, 2)
			if world._is_counter(cell + Vector2i.UP) and world.map.is_free(cell):
				world.leader().position = GameMap.point_of(cell)
				world.leader().look("up")
				check(world.in_front() == keeper, "%s answers at %s" % [keepers[id], cell])
	var inn := await _on("map_anchor_inn", "door")
	inn.leader().position = GameMap.point_of(Vector2i(2, 7))
	inn.leader().look("up")
	equal(inn.in_front().id, "counter", "farther along there is only the counter")


## A solid cell in between is a wall, a cliff or a hedge. Only a shop counter lets words through.
func test_nobody_reaches_through_a_wall() -> void:
	var walls := 0
	var doors: Dictionary[String, String] = {
		"map_lantern_cove": "from_reef",
		"map_brass_quay_plaza": "from_docks",
		"map_odalys_shop": "door",
		"map_joss_house": "door",
		"map_high_ceiba": "from_cloud_stair",
	}
	for id: String in doors:
		var world := await _on(id, doors[id])
		for thing: MapThing in world.map.things:
			if not thing.present or not WorldScreen.TALKABLE.has(thing.kind):
				continue
			for way: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
				var between := thing.area.position + way
				var cell := between + way
				if (not world.map.is_free(cell) or world.map.is_free(between) or thing.area.has_point(between) or thing.area.has_point(cell)
						or world._is_counter(between)):
					continue
				walls += 1
				world.leader().position = GameMap.point_of(cell) - Vector2(way) * 2.0
				check(not world._is_open_way(world.leader().position, thing), "%s: %s behind a wall" % [id, thing.id])
		clean_up_nodes()
	check(walls > 5, "some things do stand behind walls: %d" % walls)


func _on(map: String, spawn: String) -> WorldScreen:
	var world := await _world()
	GameSession.set_flag("core_verbena_lent")
	world.set_map(map, spawn)
	return world
