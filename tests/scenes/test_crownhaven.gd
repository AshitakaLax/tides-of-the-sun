extends ScreenTest
## The relay, the keypad, nine people in one menu, and a night in which somebody walks alone, the way a player
## meets them.

const MENU := preload("res://scenes/menu/menu_screen.tscn")
const SAVES := preload("res://scenes/menu/save_screen.tscn")
const KEYPAD := preload("res://scenes/ui/keypad.tscn")
const NINE: PackedStringArray = ["ellie", "champ", "sophie", "caelen", "tessa", "corin", "kate", "levi", "jen"]


func test_the_keypad_opens_by_keys() -> void:
	seed(3)
	var pad := KEYPAD.instantiate() as Keypad
	_with_theme(pad)
	await tree.process_frame
	var answers: Array[bool] = []
	pad.over.connect(func(right: bool) -> void: answers.append(right))
	var first := pad._grid.get_child(0) as Button
	check(first.has_focus(), "the first key can be pressed at once")
	await _press("confirm")
	var wrong := range(1, Keypad.KEYS).filter(func(i: int) -> bool: return i != pad.partner_of(0))[0] as int
	(pad._grid.get_child(wrong) as Button).grab_focus()
	await _press("confirm")
	equal(pad._looks.count(Keypad.PLAIN), Keypad.KEYS, "after a wrong pair it begins again")
	for i: int in Keypad.KEYS:
		if pad._looks[i] == Keypad.MATCHED:
			continue
		for key: int in [i, pad.partner_of(i)]:
			(pad._grid.get_child(key) as Button).grab_focus()
			await _press("confirm")
	equal(pad._looks.count(Keypad.MATCHED), Keypad.KEYS, "four whole pictures")
	await _press("cancel")
	await _until(func() -> bool: return not answers.is_empty())
	equal(answers, [true] as Array[bool], "it opens, and going back does not shut it again")


func test_the_keypad_can_be_left_alone() -> void:
	var pad := KEYPAD.instantiate() as Keypad
	_with_theme(pad)
	await tree.process_frame
	var answers: Array[bool] = []
	pad.over.connect(func(right: bool) -> void: answers.append(right))
	await _press("cancel")
	equal(answers, [false] as Array[bool], "Jen puts her notes away")


## Four cores in one ring: the last row of the page says which of them leads.
func test_another_core_leads() -> void:
	_nine()
	var menu := MENU.instantiate() as MenuScreen
	_with_theme(menu)
	await tree.process_frame
	menu.show_page("party")
	await tree.process_frame
	var row := menu.find_child(Relay.ID, true, false) as Button
	check(row != null, "the relay has a row of its own")
	var seen: Array[String] = []
	for i: int in 4:
		seen.append(Relay.leading())
		(menu.find_child(Relay.ID, true, false) as Button).grab_focus()
		await _press("confirm")
	equal(seen.size(), 4, "each press lets the next one lead")
	for i: int in 4:
		equal(seen.count(seen[i]), 1, seen[i] + " has its turn once")
	equal(Relay.leading(), seen[0], "and then the first again")


func test_nine_people_fit_the_screen() -> void:
	for row: int in ROWS:
		for width: int in WIDTHS:
			ScreenFit.forced_row = row
			_resize(Vector2i(width, 240))
			var where := "%d wide, rows of %d" % [width, row]
			_nine()
			var menu := MENU.instantiate() as MenuScreen
			_with_theme(menu)
			await tree.process_frame
			for page: String in MenuScreen.PAGES:
				menu.show_page(page)
				await tree.process_frame
				await tree.process_frame
				_check_fit(menu, "%s page of nine, %s" % [page, where], row, width)
			clean_up_nodes()
			GameSession.save_dir = "user://test_nine"
			equal(GameSession.save("slot_1"), OK, "saved")
			var saves := SAVES.instantiate() as SaveScreen
			_with_theme(saves)
			saves.pick(true)
			await tree.process_frame
			await tree.process_frame
			_check_fit(saves, "a slot of nine, " + where, row, width)
			clean_up_nodes()
			var pad := KEYPAD.instantiate() as Keypad
			_with_theme(pad)
			await tree.process_frame
			await tree.process_frame
			_check_fit(pad, "keypad, " + where, row, width)
			clean_up_nodes()


## b13: Corin alone in Glasswater. Nobody can be called out of bed, and a save remembers it.
func test_one_person_walks_alone_through_the_night() -> void:
	var world := await _by_night()
	equal(world.party.size(), 1, "nobody walks behind him")
	await _press("menu")
	var menu := world.overlay.get_child(0) as MenuScreen
	check(menu.find_child("teams", true, false) == null, "the menu does not lead to the others")
	await _press("cancel")
	await _until(func() -> bool: return not world.is_busy())
	check(not Conditions.met("night") or Conditions.met("red_night"), "it is the night of the red lantern")
	equal(GameSession.save("slot_1"), OK, "saved")
	clean_up_nodes()
	GameSession.new_game()
	check(GameSession.load_save("slot_1"), "loaded")
	var again := Main.WORLD.instantiate() as WorldScreen
	_with_theme(again)
	await again.begin()
	equal([again.map.id, again.leader().id, again.party.size()], ["map_glasswater", "corin", 1], "still alone")
	check(GameSession.away["locked"], "and the others still sleep")
	check(again.map.thing("to_workshop").present, "the last door on the pier is open")
	check(not again.map.thing("to_study").present, "and Jen's is not")


func _nine() -> void:
	_story()
	for id: String in NINE:
		if not GameSession.party.has(id):
			GameSession.party.join(id)
	for i: int in range(5, 13):
		for flag: String in Content.beat("b%02d" % i).sets:
			GameSession.set_flag(flag)
	GameSession.bag.add(Relay.ID)
	for id: String in ["core_verbena", "core_port_brass", "core_mistwood", "core_crownhaven"]:
		GameSession.bag.add(id)


func _by_night() -> WorldScreen:
	_nine()
	GameSession.save_dir = "user://test_night"
	for name: String in ["jen_is_packing", "jen_packed", "red_lantern"]:
		GameSession.used[name] = true
	GameSession.party.split(["corin"])
	GameSession.away = {"map": "map_beaker_inn", "spawn": "door", "locked": true}
	var world := Main.WORLD.instantiate() as WorldScreen
	_with_theme(world)
	world.set_map("map_glasswater", "from_inn")
	await _until(func() -> bool: return not world.is_busy())
	return world
