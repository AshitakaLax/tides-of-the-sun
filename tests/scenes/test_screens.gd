extends ScreenTest
## Uses the menu, the shop, the save slots and a battle with keys, the way a player does, and checks
## that everything fits the screen and a thumb.

const THEME := preload("res://assets/ui/game_theme.tres")
const MENU := preload("res://scenes/menu/menu_screen.tscn")
const SHOP := preload("res://scenes/menu/shop_screen.tscn")
const SAVES := preload("res://scenes/menu/save_screen.tscn")
const BATTLE := preload("res://scenes/battle/battle_screen.tscn")
## 48dp in game pixels on common phones: 1080x2400 at 420 dpi, at 480 dpi, and 720x1600 at 320 dpi.
const ROWS: PackedInt32Array = [32, 36]
const WIDTHS: PackedInt32Array = [320, 426, 533]


func test_menu_by_keys() -> void:
	var world := await _world()
	GameSession.bag.add("it_mango", 2)
	GameSession.party.member("ellie").hp = 5
	await _press("menu")
	var menu := world.overlay.get_child(0) as MenuScreen
	check(menu != null and world.is_busy(), "the menu key opens the menu")
	await _press("confirm")
	await _press("confirm")
	await _press("confirm")
	equal(GameSession.party.member("ellie").hp, mini(65, GameSession.party.member("ellie").stat("max_hp")), "a mango for Ellie")
	equal(GameSession.bag.count_of("it_mango"), 1, "one is left")
	await _press("cancel")
	await _press("cancel")
	await _press("move_down")
	equal(menu._open.name, &"gear", "down shows the next page")
	await _press("cancel")
	await tree.process_frame
	check(not world.is_busy() and world.overlay.get_child_count() == 0, "cancel closes the menu")


func test_gear_by_keys() -> void:
	var world := await _world()
	GameSession.bag.add("copper_band")
	await _press("menu")
	(world.overlay.get_child(0) as MenuScreen).show_page("gear")
	await _press("confirm")
	for i: int in 3:
		await _press("move_down")
	await _press("confirm")
	await _press("confirm")
	equal(GameSession.party.member("ellie").gear.get("accessory", ""), "copper_band", "Ellie wears the band")
	equal(GameSession.bag.count_of("copper_band"), 0, "and it left the bag")


func test_every_page_has_what_the_player_needs() -> void:
	var world := await _world()
	GameSession.quest_steps["sq_runaway_shell_bots"] = 2
	world.open_menu()
	await tree.process_frame
	var menu := world.overlay.get_child(0) as MenuScreen
	for page: String in MenuScreen.PAGES:
		menu.show_page(page)
		await tree.process_frame
		var words := " ".join(_texts(menu))
		check(not words.contains("menu.") and not words.contains("journal."), "%s has no missing text: %s" % [page, words])
		if page == "journal":
			check(words.contains(Content.quest("sq_runaway_shell_bots").display_name), "the journal names the quest: " + words)
		if page == "status":
			check(words.contains("Ellie"), "the status page names Ellie: " + words)


func test_shop_by_keys() -> void:
	var world := await _world()
	GameSession.bag.earn(30)
	world.open_shop("shop_lantern_cove_net_and_needle")
	await tree.process_frame
	var item := (world.overlay.get_child(0) as ShopScreen).on_sale()[0]
	await _press("confirm")
	equal(GameSession.bag.count_of(item.item), 1, "bought one " + item.item)
	equal(GameSession.bag.marks, 30 - item.price, "paid for it")
	await _press("confirm")
	equal(GameSession.bag.count_of(item.item), 1, "there is no money for a second one")
	await _press("cancel")
	await tree.process_frame
	await tree.process_frame
	equal(world.overlay.get_child_count(), 0, "cancel leaves the shop")


func test_save_and_load_by_keys() -> void:
	var world := await _world()
	GameSession.bag.earn(77)
	world.open_save()
	await tree.process_frame
	await _press("confirm")
	check(not SaveFile.read(GameSession.save_dir, "slot_1").is_empty(), "the first slot is written")
	GameSession.new_game()
	check(GameSession.load_save("slot_1"), "it loads")
	equal(GameSession.bag.marks, 77, "with the marks")
	equal(GameSession.map, "map_odile_cottage", "in Gran's cottage")
	var screen := SAVES.instantiate() as SaveScreen
	show(screen)
	var picked := [""]
	var pick := func() -> void: picked[0] = await screen.pick(false)
	pick.call()
	await tree.process_frame
	check(" ".join(_texts(screen)).contains(Content.map("map_odile_cottage").display_name), "the slot says where")
	await _press("confirm")
	equal(picked[0], "slot_1", "and can be chosen")


## A real battle: the menu opens when somebody is ready, and Attack hits what the pointer shows.
func test_battle_by_keys() -> void:
	var battle := await _battle("enc_vc_01", 426)
	Engine.time_scale = 6.0
	var menu := battle.find_children("*", "BattleMenu", true, false)[0] as BattleMenu
	await _until(func() -> bool: return menu.find_child("Commands", true, false).visible)
	await _press("confirm")
	var target := battle.battle.enemies[0]
	var before := target.hp
	await _press("confirm")
	await _until(func() -> bool: return battle.battle.enemies.any(func(one: Fighter) -> bool: return one.hp < one.stats["max_hp"]))
	check(target.hp < before or battle.battle.enemies[1].hp < battle.battle.enemies[1].stats["max_hp"], "an enemy was hit")
	await _until(func() -> bool: return menu.find_child("Commands", true, false).visible)
	await _press("move_right")
	await _press("confirm")
	check((menu.find_child("List", true, false) as Control).visible, "Ability opens a list")
	await _press("cancel")
	check((menu.find_child("Commands", true, false) as Control).visible, "cancel goes back")


## Everything that can be pressed lies on the screen and is at least 48dp high and wide.
func test_everything_fits_the_screen_and_a_thumb() -> void:
	for row: int in ROWS:
		for width: int in WIDTHS:
			ScreenFit.forced_row = row
			_resize(Vector2i(width, 240))
			var where := "%d wide, rows of %d" % [width, row]
			_story()
			for id: String in ["it_mango", "it_coconut_water", "it_aloe_salve", "copper_band", "ironwood_collar"]:
				GameSession.bag.add(id)
			var menu := MENU.instantiate() as MenuScreen
			_with_theme(menu)
			await tree.process_frame
			for page: String in MenuScreen.PAGES:
				menu.show_page(page)
				await tree.process_frame
				await tree.process_frame
				_check_fit(menu, "%s page, %s" % [page, where], row, width)
			clean_up_nodes()
			var shop := SHOP.instantiate() as ShopScreen
			_with_theme(shop)
			shop.open("shop_lantern_cove_net_and_needle")
			await tree.process_frame
			await tree.process_frame
			_check_fit(shop, "shop, " + where, row, width)
			clean_up_nodes()
			var saves := SAVES.instantiate() as SaveScreen
			_with_theme(saves)
			saves.pick(true)
			await tree.process_frame
			await tree.process_frame
			_check_fit(saves, "save slots, " + where, row, width)
			clean_up_nodes()
			var battle := await _battle("enc_vc_05", width)
			var fight_menu := battle.find_children("*", "BattleMenu", true, false)[0] as BattleMenu
			fight_menu.open(battle, battle.battle.party[0])
			await tree.process_frame
			_check_fit(battle, "battle, " + where, row, width)
			fight_menu._on_command("ability")
			await tree.process_frame
			await tree.process_frame
			_check_fit(battle, "ability list, " + where, row, width)
			clean_up_nodes()


func test_touch_controls_are_large_enough() -> void:
	for row: int in ROWS:
		ScreenFit.forced_row = row
		_resize(Vector2i(426, 240))
		var world := await _world()
		var buttons := world.find_child("Buttons", true, false) as Control
		var seen: Array[Rect2] = []
		for button: Control in buttons.get_children():
			var area := button.get_global_rect()
			check(area.size.x >= row and area.size.y >= row, "%s is large enough: %s" % [button.name, area])
			check(Rect2(0, 0, 426, 240).encloses(area), "%s is on the screen: %s" % [button.name, area])
			for other: Rect2 in seen:
				check(not other.intersects(area), "%s does not lie on another button" % button.name)
			seen.append(area)
		equal(seen.size(), 3, "confirm, cancel and menu")
		clean_up_nodes()


## The box leaves Ellie in sight wherever she stands, with its question and its answers on the screen.
func test_dialogue_does_not_cover_ellie() -> void:
	_resize(Vector2i(426, 240))
	var world := await _world()
	world.set_map("map_sea_cave_well", "from_gallery")
	for cell: Vector2i in [Vector2i(11, 17), Vector2i(11, 12)]:
		world.gather(GameMap.point_of(cell), "up")
		await tree.process_frame
		world.dialogue.ask("ellie", "neutral", "Shall we?", PackedStringArray(["Yes", "No", "Later"]))
		await tree.process_frame
		await tree.process_frame
		var feet := world.ellie().get_global_transform_with_canvas().origin
		var box := (world.dialogue.get_node("Safe/Panel") as Control).get_global_rect()
		check(not box.grow(-4).intersects(Rect2(feet - Vector2(8, 24), Vector2(16, 24))), "Ellie at %s, box %s" % [feet, box])
		for part: String in ["Safe/Panel", "Safe/Tab", "Safe/Choices"]:
			var area := (world.dialogue.get_node(part) as Control).get_global_rect()
			check(Rect2(0, 0, 426, 240).encloses(area), "%s is on the screen: %s" % [part, area])
		world.dialogue.choose(2)
		await tree.process_frame
		await tree.process_frame
	# Ellie is near the edge again, but a scene shows something else.
	world.gather(GameMap.point_of(Vector2i(11, 17)), "up")
	world.camera = GameMap.point_of(Vector2i(11, 9))
	world.dialogue.ask("ellie", "neutral", "Look!", PackedStringArray(["Oh."]))
	await tree.process_frame
	check((world.dialogue.get_node("Safe/Panel") as Control).get_global_rect().position.y > 120.0, "a scene has the box at the bottom")
	world.dialogue.choose(0)
	await tree.process_frame
	await tree.process_frame


func test_a_quest_changes_the_music_of_a_place() -> void:
	var world := await _world()
	world.set_map("map_windmill_rise", "from_road")
	equal(world.map.special_music(), "", "the usual track")
	GameSession.quest_steps["sq_runaway_shell_bots"] = 1
	equal(world.map.special_music(), "mus_theme_dogs", "while Champ follows the smell")
	GameSession.quest_steps["sq_runaway_shell_bots"] = 2
	equal(world.map.special_music(), "", "and not after it")


## Item, gear and ability texts of the finished milestones read like sentences.
func test_effects_read_like_sentences() -> void:
	var texts: Dictionary[String, String] = {}
	for id: String in Content.ids("items"):
		texts[id] = Content.item(id).effect_text
	for id: String in Content.ids("gear"):
		texts[id] = Content.gear(id).effect_text
	for id: String in Content.ids("abilities"):
		texts[id] = Content.ability(id).effect_text
	for id: String in texts:
		var text := ListButton.sentence(texts[id])
		check(not text.contains("_") and not text.contains("status."), "%s: %s" % [id, text])
		check(text == "" or text[0] == text[0].to_upper(), "%s starts with a capital: %s" % [id, text])


# --- Helpers -------------------------------------------------------------------------------


func _story() -> void:
	GameSession.new_game()
	GameSession.party.join("caelen")
	for flag: String in ["static_seen", "caelen_joined", "core_verbena_awake", "gran_cured"]:
		GameSession.set_flag(flag)


func _world() -> WorldScreen:
	_story()
	var world := Main.WORLD.instantiate() as WorldScreen
	_with_theme(world)
	world.set_map("map_odile_cottage", "door")
	await _until(func() -> bool: return not world.is_busy())
	return world


func _battle(encounter: String, width: int) -> BattleScreen:
	_story()
	_resize(Vector2i(width, 240))
	var battle := BATTLE.instantiate() as BattleScreen
	_with_theme(battle)
	battle.start(Content.encounter(encounter).groups, {"background": "verbena_shallows"})
	await tree.process_frame
	return battle


func _with_theme(screen: Control) -> void:
	screen.theme = THEME
	show(screen)
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _check_fit(screen: Control, where: String, row: int, width: int) -> void:
	var view := Rect2(0, 0, width, 240)
	var found := 0
	for button: Button in screen.find_children("*", "Button", true, false):
		if not button.is_visible_in_tree():
			continue
		found += 1
		var area := button.get_global_rect()
		check(area.size.x >= row and area.size.y >= row, "%s: '%s' is %s" % [where, button.text, area.size])
		var scroll := _scroll_above(button)
		var frame := scroll.get_global_rect() if scroll != null else area
		check(view.encloses(frame), "%s: '%s' lies outside: %s" % [where, button.text, frame])
		check(scroll == null or frame.size.y >= row, "%s: the list shows a whole row: %s" % [where, frame])
	check(found > 0 or where.begins_with("journal"), where + " has something to press")
	for text: Label in screen.find_children("*", "Label", true, false):
		if text.is_visible_in_tree() and _scroll_above(text) == null and text.text != "":
			check(view.grow(1).encloses(text.get_global_rect()), "%s: the text '%s' lies outside: %s" % [where, text.text, text.get_global_rect()])


func _scroll_above(node: Node) -> ScrollContainer:
	var up := node.get_parent()
	while up != null:
		if up is ScrollContainer:
			return up as ScrollContainer
		up = up.get_parent()
	return null


func _texts(under: Node) -> PackedStringArray:
	var out := PackedStringArray()
	for node: Node in under.find_children("*", "Control", true, false):
		if node is Label:
			out.append((node as Label).text)
		elif node is Button:
			out.append((node as Button).text)
	return out
