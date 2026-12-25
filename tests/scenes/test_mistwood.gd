extends ScreenTest
## The two teams of the temple, its traps, the weather, Kate's friends and her three raptors, the way a
## player meets them.

const SEVEN: PackedStringArray = ["ellie", "champ", "sophie", "caelen", "tessa", "corin", "kate"]


func test_the_player_makes_two_teams_by_keys() -> void:
	var world := await _with_seven()
	var got: Array[PackedStringArray] = []
	var ask := func() -> void: got.append(await world.choose_teams())
	ask.call()
	await tree.process_frame
	var screen := world.overlay.get_child(0) as TeamScreen
	equal([screen._left.size(), screen._right.size()], [4, 3], "a suggestion that would do")
	screen.send_over("ellie")
	check(screen._left.has("ellie"), "Ellie leads her own team")
	screen.send_over("caelen")
	equal(screen._left.size(), 4, "a fifth does not fit")
	screen.send_over("corin")
	screen.send_over("caelen")
	check(screen._right.has("corin") and screen._left.has("caelen"), "two change places")
	screen.send_over("sophie")
	equal([screen._left.size(), screen._right.size()], [3, 4], "or one goes over")
	(screen.find_child("go", true, false) as Button).grab_focus()
	await _press("confirm")
	await tree.process_frame
	equal(got.size(), 1, "the screen answers")
	equal(got[0].size(), 3, "with Ellie's team")


func test_the_menu_button_leads_the_other_team() -> void:
	var world := await _with_seven()
	GameSession.party.split(["ellie", "champ", "sophie", "corin"])
	GameSession.away = {"map": "map_net_and_needle", "spawn": "door"}
	world.gather(world.leader().position, "up")
	var cell := world.leader().cell()
	await _press("menu")
	var menu := world.overlay.get_child(0) as MenuScreen
	check(" ".join(_texts(menu)).contains(Content.map("map_net_and_needle").display_name), "the page says where they wait")
	await _press("confirm")
	await _until(func() -> bool: return not world.is_busy())
	equal([world.map.id, world.leader().id, world.party.size()], ["map_net_and_needle", "kate", 3], "Kate leads now")
	equal(GameSession.away["map"], "map_cove_lighthouse", "Ellie waits")
	await _press("menu")
	await _press("confirm")
	await _until(func() -> bool: return not world.is_busy())
	equal([world.map.id, world.leader().id, world.leader().cell()], ["map_cove_lighthouse", "ellie", cell], "back where they stood")


func test_two_teams_survive_a_save() -> void:
	var world := await _with_seven()
	GameSession.party.split(["ellie", "champ", "sophie", "corin"])
	GameSession.away = {"map": "map_net_and_needle", "spawn": "door"}
	world.gather(world.leader().position, "up")
	for i: int in 12:
		world.move(Vector2(0, -4))
	var cell := world.leader().cell()
	equal(GameSession.save("slot_1"), OK, "saved")
	clean_up_nodes()
	GameSession.new_game()
	check(GameSession.load_save("slot_1"), "loaded")
	var again := Main.WORLD.instantiate() as WorldScreen
	_with_theme(again)
	await again.begin()
	equal([again.leader().cell(), GameSession.away["map"], GameSession.party.others().size()], [cell, "map_net_and_needle", 3], "as it was")


func test_a_trap_sends_everybody_back_to_the_door() -> void:
	var world := await _with_seven()
	var cell := world.leader().cell() + Vector2i.UP * 2
	world.map.traps_to = "door"
	world.map.footing[cell.y * world.map.cells.x + cell.x] = "x"
	world.map.refresh()
	check(world.map.is_free(cell) and not world.map.path(world.leader().cell(), cell + Vector2i.UP).has(cell), "whoever knows walks around it")
	var home := world.leader().cell()
	for i: int in 12:
		if world.is_busy():
			break
		world.move(Vector2(0, -4))
	check(world.is_busy(), "dust!")
	await _until(func() -> bool: return not world.is_busy())
	equal(world.leader().cell(), home, "back at the door")


func test_the_team_screen_fits() -> void:
	for row: int in ROWS:
		for width: int in WIDTHS:
			ScreenFit.forced_row = row
			_resize(Vector2i(width, 240))
			_story()
			_join_seven()
			var where := "%d wide, rows of %d" % [width, row]
			var screen := TeamScreen.new()
			_with_theme(screen)
			await tree.process_frame
			await tree.process_frame
			_check_fit(screen, "teams, " + where, row, width)
			clean_up_nodes()
			GameSession.party.split(["ellie", "champ", "sophie", "corin"])
			GameSession.away = {"map": "map_net_and_needle", "spawn": "door"}
			var menu := WorldScreen.MENU.instantiate() as MenuScreen
			_with_theme(menu)
			await tree.process_frame
			for page: String in MenuScreen.PAGES_APART:
				menu.show_page(page)
				await tree.process_frame
				await tree.process_frame
				if page != "journal":
					_check_fit(menu, "%s page apart, %s" % [page, where], row, width)
			clean_up_nodes()


func test_showers_come_and_go() -> void:
	var world := await _with_seven()
	world.map.weather = {"mist": "", "showers": "core_mistwood_awake"}
	world._weather.look_up(world)
	equal([world._weather.strength("mist"), world._weather.strength("showers")], [1.0, 0.0], "mist while the core sleeps")
	GameSession.set_flag("core_mistwood_awake")
	GameSession.playtime = 10.0
	world._weather.look_up(world)
	equal(world._weather.strength("showers"), 1.0, "then warm showers")
	GameSession.playtime = Weather.SHOWER_SECONDS + 10.0
	for i: int in 30:
		world._weather.blow(world, 0.1)
	equal(world._weather.strength("showers"), 0.0, "and pauses between them")
	# The hall is smaller than the widest screen, and what lies around it is no place for light.
	world.set_map("map_temple_hall", "from_steps")
	check(world._weather._places.all(func(place: Rect2) -> bool: return not place.has_point(Vector2(8, 8))), "no light in the dark around a room")
	check(world._weather._places.any(func(place: Rect2) -> bool: return place.has_point(world.leader().position)), "light where Ellie stands")


func _with_seven() -> WorldScreen:
	var world := await _world()
	_join_seven()
	world.set_map("map_cove_lighthouse", "door")
	return world


func _join_seven() -> void:
	for id: String in SEVEN:
		if not GameSession.party.has(id):
			GameSession.party.join(id)
