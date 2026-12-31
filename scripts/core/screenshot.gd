class_name Screenshot
extends RefCounted
## Debug builds only: opens one screen, saves what the display really shows, and quits.
##
##     tools/shot.sh title 2400x1080 /tmp/title.png
##
## That script runs `godot --resolution <w>x<h> -- --shot=<screen> --out=<file>`.

var _main: Main


func _init(main: Main) -> void:
	_main = main


static func wanted() -> bool:
	return _option("shot") != ""


func take() -> void:
	# Never touch the saves of whoever plays here.
	GameSession.save_dir = "user://screenshot_saves"
	# The rows of a phone: 32 on most, 36 with a dense display.
	ScreenFit.forced_row = _option("row").to_int()
	await _open(_option("shot"))
	await _main.get_tree().create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	var image := DisplayServer.screen_get_image(DisplayServer.window_get_current_screen())
	var err := image.save_png(_option("out")) if image != null else ERR_UNAVAILABLE
	print("%s: %s" % [_option("out"), error_string(err)])
	_main.get_tree().quit(0 if err == OK else 1)


func _open(screen: String) -> void:
	match screen:
		"title":
			await _main.show_title()
		"card":
			var card := Main.PLACE_CARD.instantiate() as PlaceCard
			await _main.change_to(card)
			card.show_beat(_option("beat") if _option("beat") != "" else "b01")
		"race":
			await _open_race()
		"menu", "shop", "save", "chart", "bells", "keypad", "sailing", "ride", "sky":
			await _open_map()
			await _open_overlay(screen)
		"battle":
			await _open_battle()
		"map":
			await _open_map()
		"scene":
			await _open_map()
			await _open_scene()
		_:
			push_error("No screen called '%s'" % screen)


## `--beats=b01,b02 --quests=sq_x=2 --used=name --dials=night=1 --front=corin,tessa`: the story up to
## here, and who is to be among the four. `--alone=corin`: only they are there, and the others wait.
func _live_beats() -> void:
	GameSession.new_game()
	for beat: String in _option("beats").split(",", false):
		for who: String in Content.beat(beat).party:
			GameSession.party.join(who)
		for flag: String in Content.beat(beat).sets:
			GameSession.set_flag(flag)
	for quest: String in _option("quests").split(",", false):
		GameSession.quest_steps[quest.get_slice("=", 0)] = quest.get_slice("=", 1).to_int()
		if quest.get_slice("=", 1).to_int() == Content.quest(quest.get_slice("=", 0)).steps.size():
			GameSession.set_flag(Content.quest(quest.get_slice("=", 0)).done_flag)
	for name: String in _option("used").split(",", false):
		GameSession.used[name] = true
	for dial: String in _option("dials").split(",", false):
		GameSession.dials[dial.get_slice("=", 0)] = dial.get_slice("=", 1).to_int()
	for who: String in _option("front").split(",", false):
		GameSession.party.call_up(who, _option("front").split(","))
	if _option("alone") != "":
		GameSession.party.split(_option("alone").split(","))


## `--page=gear` shows that page of the menu, `--press=5` presses its sixth button, and `--shop=<id>`
## shows a shop. `--bag=core_relay,core_verbena` puts more into the bag.
func _open_overlay(screen: String) -> void:
	var world := _main.find_child("WorldScreen", true, false) as WorldScreen
	GameSession.bag.earn(240)
	for id: String in ["it_mango", "it_mango", "it_coconut_water", "it_aloe_salve", "copper_band"]:
		GameSession.bag.add(id)
	for id: String in _option("bag").split(",", false):
		GameSession.bag.add(id)
	for one: PartyMember in GameSession.party.members:
		one.level = maxi(one.level, _option("level").to_int())
		one.hp = one.stat("max_hp")
	GameSession.party.members[0].hp = 21
	match screen:
		"menu":
			world.open_menu()
			await _main.get_tree().process_frame
			var menu := world.overlay.get_child(0) as MenuScreen
			menu.show_page(_option("page"))
			await _main.get_tree().process_frame
			menu._enter_page()
			if _option("press") != "":
				for i: int in _option("press").to_int():
					menu.get_viewport().gui_get_focus_owner().find_next_valid_focus().grab_focus()
				(menu.get_viewport().gui_get_focus_owner() as Button).pressed.emit()
				await _main.get_tree().process_frame
		"shop":
			world.open_shop(_option("shop"))
			await _main.get_tree().process_frame
			var shop := world.overlay.get_child(0) as ShopScreen
			if _option("page") == "sell":
				shop._switch(true)
			shop._focus(_option("press").to_int())
		"chart":
			world.open_chart()
			await _main.get_tree().process_frame
			if _option("press") != "":
				(world.overlay.get_child(0) as ChartScreen)._show(_option("press"))
		"bells":
			world.play_bells("213")
		"keypad":
			world.open_keypad()
			var pad := world.overlay.get_child(0) as Keypad
			pad.press(5)
			pad.press(pad.partner_of(5))
			pad.press(0 if pad.partner_of(5) != 0 else 1)
		"sailing":
			var sailing := WorldScreen.SAILING.instantiate() as SailingScreen
			world.overlay.add_child(sailing)
			sailing.sail(world.map.is_dark())
		# `--shot=ride --press=2 --wait=5`: that line after so many seconds of leaning left. `--shot=sky --wait=6`.
		"ride", "sky":
			if screen == "ride":
				world.ride_the_line(maxi(1, _option("press").to_int()))
			else:
				world.draw_in_the_sky()
			await _main.get_tree().create_timer(0.8).timeout
			Input.action_press("move_left" if screen == "ride" else "move_up", 1.0)
			await _main.get_tree().create_timer(_option("wait").to_float()).timeout
		"save":
			for slot: String in ["slot_1", "slot_3"]:
				GameSession.save(slot)
			world.open_save()


## `--shot=battle --fight=enc_vc_05 --background=sea_cave_mouth --party=ellie,champ --wait=6`
## `--show=` opens the `ability` or `item` list, or the window after a `won` or `lost` battle.
## `--level=9` raises everybody, and `--sync=dog_pile` lets them play that Sea-Sync again and again, as
## `--use=anchor_drop` does with an ability; `--wait` then counts from its picture. `--worn=45` leaves the
## enemies so many percent of their HP.
func _open_battle() -> void:
	_live_beats()
	for one: PartyMember in GameSession.party.members:
		one.level = maxi(one.level, _option("level").to_int())
		one.hp = one.stat("max_hp")
		one.mp = one.stat("max_mp")
	var battle := WorldScreen.BATTLE.instantiate() as BattleScreen
	await _main.change_to(battle)
	if _option("sync") != "":
		battle.strategy = func(rules: Battle, who: Fighter) -> BattleCommand:
			if rules.sync_problem(who, _option("sync")) == "":
				var all := Content.sea_sync(_option("sync")).target == "all_allies"
				return BattleCommand.make("sync", who, [rules.standing(rules.party if all else rules.enemies)[0]], _option("sync"))
			return BattleCommand.make("defend", who)
	if _option("use") != "":
		battle.strategy = func(rules: Battle, who: Fighter) -> BattleCommand:
			if not who.abilities.has(_option("use")):
				return BattleCommand.make("defend", who)
			var ours := ["all_allies", "one_ally", "self"].has(Content.ability(_option("use")).target)
			return BattleCommand.make("ability", who, [who if ours else rules.standing(rules.enemies)[0]] as Array[Fighter], _option("use"))
	var groups: Array[EnemyGroup] = []
	if Content.has("encounters", _option("fight")):
		groups = Content.encounter(_option("fight")).groups
	else:
		var group := EnemyGroup.new()
		group.enemy = _option("fight")
		groups.append(group)
	battle.start(groups, {"background": _option("background")})
	if _option("worn") != "":
		for one: Fighter in battle.battle.enemies:
			one.hp = roundi(one.stats["max_hp"] * _option("worn").to_float() / 100.0)
	match _option("show"):
		"won":
			battle._summary.show_reward({"xp": 46, "marks": 24, "drops": {"it_mango": 1}, "leveled": PackedStringArray(["champ", "caelen"])})
		"lost":
			battle._summary.ask_again()
	var played := "res://assets/effects/%s.png" % (_option("use") + _option("sync"))
	while _option("use") + _option("sync") != "" and not battle.find_children("*", "EffectSprite", true, false).any(
			func(one: Node) -> bool: return (one as EffectSprite).texture != null and (one as EffectSprite).texture.resource_path == played):
		await _main.get_tree().process_frame
	await _main.get_tree().create_timer(_option("wait").to_float()).timeout
	if ["ability", "item"].has(_option("show")):
		battle._menu._on_command(_option("show"))
		await _main.get_tree().process_frame


## `--shot=race --wait=20`: the race after that many seconds, run by nobody. `--tile=60` starts there.
func _open_race() -> void:
	_live_beats()
	var race := WorldScreen.RACE.instantiate() as RaceScreen
	if _option("tile") != "":
		for piece: RaceRun.Piece in race.run.pieces:
			if piece.right > _option("tile").to_int() * RaceRun.TILE:
				race.run.place = Vector2(maxf(piece.left + 8.0, _option("tile").to_float() * RaceRun.TILE), piece.top)
				break
		race.run.seconds = race.run.place.x / RaceRun.SPEED
	await _main.change_to(race)
	await _main.get_tree().create_timer(_option("wait").to_float()).timeout


## `--shot=map --map=map_lantern_cove --at=30,20 --beats=b01,b02 --quests=sq_x=2`: a place as it
## is after those beats, without the scenes that would start there. `--ambush=0.4`: so many seconds after
## something jumped out at the party.
func _open_map() -> void:
	_live_beats()
	var world := Main.WORLD.instantiate() as WorldScreen
	await _main.change_to(world)
	var first := (load("res://scenes/maps/%s.tscn" % _option("map")) as PackedScene).instantiate() as GameMap
	var spawns := first.get_node("Stands").get_children().filter(func(one: Node) -> bool: return one.get("kind") == "spawn")
	world.set_map(_option("map"), (spawns[0] as MapThing).id)
	first.free()
	if _option("at") != "":
		var at := _option("at").split(",")
		world.gather(GameMap.point_of(Vector2i(at[0].to_int(), at[1].to_int())), _option("facing") if _option("facing") != "" else "down")
	if _option("ambush") != "":
		world._ambush._left = 0.0
		await _main.get_tree().create_timer(_option("ambush").to_float()).timeout


## `--shot=scene --event=b03_pier --lines=9 --map=map_cave_landing --beats=b01,b02`: plays a scene as
## far as its ninth line. The event `sail` is the first voyage. `--answers=1,0,2`: which options to
## choose, one after the other; without it always the first.
func _open_scene() -> void:
	var world := _main.find_child("WorldScreen", true, false) as WorldScreen
	for one: PartyMember in GameSession.party.members:
		one.level = 20
		one.hp = 999
	# With `--aim=1.4` the scene stops so many seconds after somebody begins to aim at something.
	world.player.hurry = _option("aim") == ""
	world.dialogue.instant = true
	world.strategy = func(battle: Battle, who: Fighter) -> BattleCommand:
		return BattleCommand.make("attack", who, [battle.standing(battle.enemies)[0]])
	if _option("event") == "sail":
		world.sail()
	else:
		world.player.play(world.event(_option("event")))
	var left := _option("lines").to_int()
	var answers := Array(_option("answers").split(",", false))
	for frame: int in 5000:
		# Nobody plays: the race is won in time, and the bird is content.
		for screen: Node in world.overlay.get_children():
			if screen is RaceScreen:
				(screen as RaceScreen).run.seconds = 71.4
				(screen as RaceScreen).run.caught = RaceRun.PARCELS
				(screen as RaceScreen).run.finished = true
			elif screen is BellPad and not screen.is_queued_for_deletion():
				(screen as BellPad).over.emit(true)
		if _option("aim") != "" and _main.find_children("*", "Node2D", true, false).any(func(one: Node) -> bool: return one is Fetch):
			await _main.get_tree().create_timer(_option("aim").to_float()).timeout
			return
		if world.dialogue.visible:
			left -= 1
			if left <= 0:
				return
			if world.dialogue.is_asking():
				world.dialogue.choose((answers.pop_front() as String).to_int() if not answers.is_empty() else 0)
			else:
				world.dialogue.advance()
		await _main.get_tree().process_frame
	push_error("The scene %s has fewer lines" % _option("event"))


static func _option(name: String) -> String:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--%s=" % name):
			return arg.trim_prefix("--%s=" % name)
	return ""
