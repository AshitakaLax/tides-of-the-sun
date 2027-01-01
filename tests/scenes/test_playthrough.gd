extends TestCase
## The milestone played from New Game to its end by the scripted player: once without any
## optional quest, once with every one of them.

## The level everybody has at least reached by the end of a beat.
const FIRST_LEVELS: Dictionary[String, int] = {"b05": 3, "b08": 6, "b10": 14, "b13": 19, "b16": 23}
## What makes friends of each enemy of Mistwood Isle, by a part of Kate's question.
const GREETINGS: Dictionary[String, int] = {"They're only grumpy": 0, "Hello, big garden": 1, "keep time for the whole": 0,
	"still a cable": 1, "hold the door for people": 0}


func test_the_story_without_quests() -> void:
	var player := await _new_run()
	await _to_the_landing(player)
	await _through_the_cave(player, false)
	await _home_and_away(player)
	_check_end(player, "b05", 10)
	# The same run goes on from its save.
	player = await _check_save(player)
	await _the_chase(player)
	await _through_the_undertow(player, false)
	await _to_the_ship(player)
	_check_end(player, "b08", 20)
	player = await _check_save(player)
	await _to_the_hall(player, false)
	await _two_teams(player, false)
	await _to_the_reef_keel(player, false)
	_check_end(player, "b10", 30)
	player = await _check_save(player)
	await CrownhavenRoute.new(self, player, false).play()
	_check_end(player, "b13", 40)
	player = await _check_save(player)
	await ShoalsRoute.new(self, player, false).play()
	_check_end(player, "b16", 50)
	await _check_save(player)


func test_the_story_with_every_quest() -> void:
	var player := await _new_run()
	player.shopping = ["it_mango", "it_aloe_salve"]
	await _to_the_landing(player)
	await _back_to_the_village(player)
	await _shell_bots(player)
	await _bone_cracker(player)
	await _old_corners(player)
	await player.enter("skiff")
	await _through_the_cave(player, true)
	await player.enter("skiff")
	_check_beat("b05")
	await _after_the_core(player)
	_check_end(player, "b05", 16)
	_check_everything_seen(player, "verbena_cay", ["ch_vc_05"])
	await player.enter("skiff")
	player.answers["Where to?"] = 1
	await player.enter("skiff")
	await _the_chase(player)
	await _around_the_city(player)
	await _through_the_undertow(player, true)
	await _parrot_chorus(player)
	await _canopy_race(player)
	await _city_corners(player)
	await _to_the_ship(player)
	await _aboard(player)
	_check_end(player, "b08", 35)
	_check_everything_seen(player, "port_brass", [])
	await player.enter("to_berth")
	await player.use("gangway")
	await _to_the_hall(player, true)
	await _two_teams(player, true)
	await _to_the_reef_keel(player, true)
	_check_end(player, "b10", 48)
	await CrownhavenRoute.new(self, player, true).play()
	_check_end(player, "b13", 67)
	_check_everything_seen(player, "verbena_cay", [])
	_check_everything_seen(player, "mistwood_isle", [])
	# The purse that Corin left lies there until b14.
	_check_everything_seen(player, "crownhaven_atoll", ["ch_gw_03"])
	await ShoalsRoute.new(self, player, true).play()
	_check_end(player, "b16", 88)
	for island: String in ["crownhaven_atoll", "starlight_shoals"]:
		_check_everything_seen(player, island, [])


## Saves that milestone 1 wrote, in the middle of Verbena Cay and after its end, with and without
## the quests. Each goes on from where it was, and the two finished ones go on to Port Brass.
func test_saves_from_milestone_1_go_on() -> void:
	for slot: String in ["slot_1", "slot_2", "slot_3"]:
		var old := SaveFile.read("res://tests/saves/milestone_1", slot)
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_1"
		check(GameSession.load_save(slot), slot + " loads")
		GameSession.save_dir = was
		equal(GameSession.map, old["map"], slot + " is where it was")
		equal(GameSession.bag.marks, int(old["bag"]["marks"]), slot + " has its marks")
		equal(GameSession.flags.size(), (old["flags"] as Array).size(), slot + " has its flags")
		equal(GameSession.party.members.size(), 4, slot + " has everybody")
		for i: int in 4:
			equal(GameSession.party.members[i].level, int(old["party"][i]["level"]), slot + " has their levels")
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		if slot == "slot_1":
			await player.enter("skiff")
			equal(player.world.map.id, "map_cave_landing", "the story goes on")
		else:
			if player.world.map.id != "map_lantern_cove":
				await player.enter("skiff")
			player.answers["Where to?"] = 1
			await player.enter("skiff")
			await _the_chase(player)
			check(GameSession.party.has("tessa"), slot + " has met Tessa")
		equal(player.problems, PackedStringArray(), slot)
		player.queue_free()
		await tree.process_frame


## Saves that milestone 2 wrote: after the Magpie, and at the end without and with every quest.
func test_saves_from_milestone_2_go_on() -> void:
	for slot: String in ["slot_1", "slot_2", "slot_3"]:
		var old := SaveFile.read("res://tests/saves/milestone_2", slot)
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_2"
		check(GameSession.load_save(slot), slot + " loads")
		GameSession.save_dir = was
		equal(GameSession.map, old["map"], slot + " is where it was")
		equal(GameSession.bag.marks, int(old["bag"]["marks"]), slot + " has its marks")
		equal(GameSession.flags.size(), (old["flags"] as Array).size(), slot + " has its flags")
		equal(GameSession.party.members.size(), 6, slot + " has everybody")
		for i: int in 6:
			equal(GameSession.party.members[i].level, int(old["party"][i]["level"]), slot + " has their levels")
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		equal(player.world.map.id, old["map"], slot + " goes on where it was")
		if slot == "slot_1":
			await _through_the_undertow(player, false)
		elif slot == "slot_2":
			player.sail_to = "mistwood_isle"
			await player.use("helm")
			equal(player.world.map.id, "map_mistwood_landing", "the story goes on")
		else:
			await player.enter("to_berth")
			equal(player.world.map.id, "map_windrunner_berth", slot + " walks on")
		equal(player.problems, PackedStringArray(), slot)
		player.queue_free()
		await tree.process_frame


## Saves that milestone 3 wrote: with two teams in the middle of the temple, and at the end without and
## with every quest.
func test_saves_from_milestone_3_go_on() -> void:
	for slot: String in ["slot_1", "slot_2", "slot_3"]:
		var old := SaveFile.read("res://tests/saves/milestone_3", slot)
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_3"
		check(GameSession.load_save(slot), slot + " loads")
		GameSession.save_dir = was
		equal(GameSession.map, old["map"], slot + " is where it was")
		equal(GameSession.bag.marks, int(old["bag"]["marks"]), slot + " has its marks")
		equal(GameSession.flags.size(), (old["flags"] as Array).size(), slot + " has its flags")
		equal(GameSession.party.members.size(), 7, slot + " has everybody")
		for i: int in 7:
			equal(GameSession.party.members[i].level, int(old["party"][i]["level"]), slot + " has their levels")
		equal(GameSession.party.is_split(), slot == "slot_1", slot + " has its teams")
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		equal(player.world.map.id, old["map"], slot + " goes on where it was")
		if slot == "slot_1":
			await _to_the_mural(player, false)
			await _to_the_reef_keel(player, false)
		else:
			await player.enter("hatch")
			equal(player.world.map.id, "map_windrunner_cabin", slot + " walks on")
			await player.enter("up")
			await CrownhavenRoute.new(self, player, false).to_the_throne()
		equal(player.problems, PackedStringArray(), slot)
		player.queue_free()
		await tree.process_frame


## Saves that milestone 4 wrote: Corin alone in the night of b13, and the morning after it without and
## with every quest.
func test_saves_from_milestone_4_go_on() -> void:
	for slot: String in ["slot_1", "slot_2", "slot_3"]:
		var old := SaveFile.read("res://tests/saves/milestone_4", slot)
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_4"
		check(GameSession.load_save(slot), slot + " loads")
		GameSession.save_dir = was
		equal(GameSession.map, old["map"], slot + " is where it was")
		equal(GameSession.bag.marks, int(old["bag"]["marks"]), slot + " has its marks")
		equal(GameSession.flags.size(), (old["flags"] as Array).size(), slot + " has its flags")
		equal(GameSession.party.members.size(), 9, slot + " has everybody")
		equal(GameSession.party.is_split(), slot == "slot_1", slot + " knows who is there")
		check(Relay.is_here() and Relay.cores().size() == 4, slot + " has the relay and four cores")
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		equal(player.world.map.id, old["map"], slot + " goes on where it was")
		if slot == "slot_1":
			await CrownhavenRoute.new(self, player, false).through_the_night()
		else:
			await ShoalsRoute.new(self, player, slot == "slot_3").play()
		equal(player.problems, PackedStringArray(), slot)
		player.queue_free()
		await tree.process_frame


## Saves that milestone 5 wrote: the evening before Lantern Night, and the night after it without and with
## every quest.
func test_saves_from_milestone_5_go_on() -> void:
	for slot: String in ["slot_1", "slot_2", "slot_3"]:
		var old := SaveFile.read("res://tests/saves/milestone_5", slot)
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_5"
		check(GameSession.load_save(slot), slot + " loads")
		GameSession.save_dir = was
		equal(GameSession.map, old["map"], slot + " is where it was")
		equal(GameSession.bag.marks, int(old["bag"]["marks"]), slot + " has its marks")
		equal(GameSession.flags.size(), (old["flags"] as Array).size(), slot + " has its flags")
		equal(GameSession.party.has("corin"), slot == "slot_1", slot + " knows whether Corin is there")
		equal(Relay.is_one_at_a_time(), slot != "slot_1", slot + " knows how many cores work together")
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		equal(player.world.map.id, old["map"], slot + " goes on where it was")
		if slot == "slot_1":
			await ShoalsRoute.new(self, player, false).lantern_night()
		elif slot == "slot_2":
			await ShoalsRoute.new(self, player, true).the_cays()
		else:
			player.sail_to = "crownhaven_atoll"
			await player.use("helm")
			equal(player.world.map.id, "map_kingsreach_harbor", "the ship can still go everywhere")
		equal(player.problems, PackedStringArray(), slot)
		player.queue_free()
		await tree.process_frame


func _check_everything_seen(player: ScriptedPlayer, island: String, later: Array[String]) -> void:
	for id: String in Content.ids("chests"):
		if Content.map(Content.chest(id).map).island == island and not later.has(id):
			check(GameSession.used.has(id), id + " was opened")
	for id: String in Content.ids("maps"):
		if Content.map(id).island == island:
			check(player.visited.has(id), id + " was visited")


## `--seed=3` tries another run of luck. With the same one a failure can be looked at again.
func _new_run() -> ScriptedPlayer:
	var luck := 1
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--seed="):
			luck = arg.trim_prefix("--seed=").to_int()
	seed(luck)
	GameSession.new_game()
	var player := show(ScriptedPlayer.new()) as ScriptedPlayer
	await player.begin()
	return player


func _to_the_landing(player: ScriptedPlayer) -> void:
	await player.enter("to_cove")
	await player.use("npc_old_siro")
	await player.enter("to_reef")
	for spot: String in ["brush_north", "brush_south", "brush_middle"]:
		await player.use(spot)
	_check_beat("b01")
	await player.enter("to_cove")
	await player.use("npc_old_siro")
	await player.enter("shop_door")
	await player.use("npc_wren")
	await player.enter("to_cove")
	await player.enter("cottage_door")
	_check_beat("b02")
	await player.enter("to_cove")
	await player.enter("skiff")
	_check_beat("b03")


func _back_to_the_village(player: ScriptedPlayer) -> void:
	await player.enter("skiff")
	await player.enter("inn_door")
	player.answers["ten marks"] = 0
	await player.use("npc_benno")
	await player.enter("to_cove")
	await player.enter("lighthouse_door")
	await player.use("ch_lc_01")
	await player.enter("to_cove")
	await player.enter("cottage_door")
	await player.use("ch_lc_02")
	await player.enter("to_cove")
	await player.enter("shed_smell")
	await player.use("buried_spot")
	await player.enter("to_road")
	await player.enter("to_rise")


func _shell_bots(player: ScriptedPlayer) -> void:
	await player.enter("shed_door")
	await player.use("bastian")
	await player.enter("to_rise")
	await player.use("npc_marrow")
	equal(GameSession.quest_steps.get("sq_runaway_shell_bots", -1), 1, "both were spoken to")
	for bot: String in ["bot_1", "bot_2", "bot_3"]:
		await player.use(bot)
	await player.enter("to_spring")
	await player.enter("turtle_near")
	equal(GameSession.quest_steps.get("sq_runaway_shell_bots", -1), 3, "the turtle moved")
	await player.use("ch_wr_02")
	await player.use("beacon")
	await player.enter("to_rise")
	await player.use("bastian")
	await player.use("npc_marrow")
	check(GameSession.has_flag("sq_runaway_shell_bots_done"), "The Runaway Shell-Bots is finished")


func _bone_cracker(player: ScriptedPlayer) -> void:
	await player.enter("mill_door")
	await player.use("npc_tilde")
	await player.use("ch_wr_01")
	await player.enter("to_rise")
	await player.enter("to_road")
	await player.use("log_middle")
	check(not GameSession.used.has("log_middle"), "the middle log rolls back first")
	for log_id: String in ["log_west", "log_east", "log_middle", "log_jam"]:
		await player.use(log_id)
	await player.enter("to_rise")
	await player.enter("mill_door")
	await player.use("npc_tilde")
	check(GameSession.has_flag("sq_missing_bone_cracker_done"), "Sophie's Missing Bone-Cracker is finished")
	await player.enter("to_rise")
	await player.enter("to_road")
	await player.enter("to_cove")


## The path to the north point, and what is hidden along it.
func _old_corners(player: ScriptedPlayer) -> void:
	await player.enter("to_north")
	await player.use("grape_gap")
	await player.use("ch_vc_01")
	await player.enter("to_cove")
	await player.use("harbor_bell")
	check(SaveFile.read(GameSession.save_dir, "slot_1").size() > 0, "the bell saved into slot 1")


func _through_the_cave(player: ScriptedPlayer, everything: bool) -> void:
	await player.enter("to_cave")
	if everything:
		await player.use("mouth_log")
		await player.use("ch_vc_02")
	await player.enter("to_gallery")
	await player.use("moss_1")
	if everything:
		await player.use("side_gap")
		await player.use("moss_4")
		await player.use("ch_vc_03")
	await player.use("moss_2")
	await player.use("moss_3")
	await player.use("ch_vc_04")
	await player.use("healing_pool")
	await player.use("shell_lantern")
	await player.enter("to_well")
	await player.enter("guardian")
	_check_beat("b04")
	equal(player.world.map.id, "map_cave_landing", "the party runs out to the landing")


func _home_and_away(player: ScriptedPlayer) -> void:
	await player.enter("skiff")
	_check_beat("b05")
	player.answers["Where to?"] = 1
	await player.enter("skiff")
	check(GameSession.used.has("first_sailing"), "the skiff crossed the fog")


func _after_the_core(player: ScriptedPlayer) -> void:
	await player.enter("shop_door")
	await player.use("npc_philippa")
	check(player.bought.has("it_mango"), "a mango was bought")
	await player.enter("to_cove")
	await player.enter("inn_door")
	await player.use("npc_benno")
	await player.enter("to_cove")
	await player.enter("to_north")
	await player.enter("to_landing")
	equal(player.world.map.id, "map_cave_landing", "the rope ladder leads down to the landing")


# ----- Port Brass --------------------------------------------------------------------------


## b06: after the Magpie, over three screens.
func _the_chase(player: ScriptedPlayer) -> void:
	equal(player.world.map.id, "map_brass_quay_docks", "the skiff has reached Port Brass")
	await player.enter("chase_docks")
	if player.world.map.id == "map_brass_quay_docks":
		await player.enter("to_plaza")
	await player.enter("chase_plaza")
	if player.world.map.id == "map_brass_quay_plaza":
		await player.enter("to_terraces")
	await player.enter("chase_terraces")
	_check_beat("b06")


## The inns, the shops and the ways between the three levels, on the evening before the Undertow.
func _around_the_city(player: ScriptedPlayer) -> void:
	await player.enter("ribbon_door")
	await player.use("odalys")
	await player.enter("to_street")
	await player.enter("to_hills")
	await player.use("ch_pb_02")
	await player.enter("to_city")
	await player.enter("to_plaza")
	player.shopping = ["it_mango", "it_aloe_salve", "it_wake_up_bell"]
	player.bought.clear()
	await player.use("market_west")
	check(player.bought.has("it_mango"), "a mango was bought at the market")
	await player.enter("inn_door")
	player.answers["orty marks"] = 0
	await player.use("npc_salt_and_lime")
	await player.enter("to_plaza")
	await player.enter("armory_door")
	player.shopping = ["quilted_vest"]
	await player.use("npc_brill")
	await player.use("npc_nettie_brill")
	await player.enter("to_plaza")
	await player.enter("to_terraces")


## b07, from the Terraces down to the Tide Well and back to the ribbon shop.
func _through_the_undertow(player: ScriptedPlayer, everything: bool) -> void:
	await player.enter("to_plaza")
	player.larder = {"it_mango": 12 if everything else 20}
	await player.use("market_east")
	await player.enter("tower_door")
	await player.use("hatch")
	await player.enter("cellar")
	await player.fight_all()
	await player.enter("to_gears")
	await player.fight_all()
	await player.ride(["wheel_1", "wheel_2", "wheel_3", "wheel_4"], Vector2i(41, 23))
	await player.use("lever_1")
	await player.ride(["wheel_5"], Vector2i(40, 9))
	if everything:
		await player.ride(["wheel_6"], Vector2i(32, 6))
		await player.use("vault_chest")
		await player.ride(["wheel_6"], Vector2i(40, 9))
	await player.fight_all()
	await player.use("vault_lever")
	equal(GameSession.dials.get("gear_2", 0), 1, "Tessa pulled the lever that nobody else can reach")
	await player.ride(["wheel_6", "wheel_7"], Vector2i(20, 5))
	await player.fight_all()
	await player.use("lever_3")
	await player.enter("to_canal")
	await player.fight_all()
	if everything:
		await player.use("ch_pb_04")
		await player.use("valve_up")
		await player.use("valve_up")
		await player.use("ch_pb_05")
		await player.use("valve_down")
	else:
		await player.use("valve_up")
		player.answers["very red under the hat"] = 1
	await player.fight_all()
	await player.use("canal_bell")
	await player.enter("to_well")
	# `test_battles.gd` tries the Crane Colossus at these levels.
	equal(GameSession.party.member("ellie").level, 9 if everything else 8, "Ellie's level at the Crane Colossus")
	await player.enter("boss_line")
	_check_beat("b07")
	equal(player.world.map.id, "map_odalys_shop", "there is supper at Odalys's")


func _parrot_chorus(player: ScriptedPlayer) -> void:
	await player.enter("to_street")
	await player.enter("to_plaza")
	await player.use("market_west")
	await player.enter("tower_door")
	await player.use("npc_professor_chime")
	await player.enter("to_plaza")
	await player.enter("to_docks")
	await player.use("pub_crab")
	check(GameSession.used.has("crab_fed"), "the crab got its mango")
	player.answers["The tram hisses"] = 1
	await player.use("tram")
	await player.use("washing")
	await player.enter("to_plaza")
	await player.enter("guild_door")
	await player.use("note_three")
	await player.use("back_door")
	await player.use("ch_bq_02")
	await player.enter("to_plaza")
	await player.enter("tower_door")
	await player.use("npc_professor_chime")
	await player.enter("race_start")
	await player.enter("race_top")
	check(GameSession.has_flag("sq_clockwork_parrot_chorus_done"), "The Clockwork Parrot Chorus is finished")
	await player.use("ch_bq_03")
	await player.enter("to_plaza")


func _canopy_race(player: ScriptedPlayer) -> void:
	await player.use("npc_quill_courier")
	check(GameSession.has_flag("sq_great_canopy_race_done"), "The Great Canopy Race is won")
	equal(player.world.map.id, "map_brass_quay_docks", "the jar is at the ferry")


## Over the roofs to the tip jar, and back.
func _city_corners(player: ScriptedPlayer) -> void:
	await player.use("tram")
	for jump: String in ["roof_up", "roof_1", "roof_2", "roof_3", "roof_4", "roof_5"]:
		await player.use(jump)
	await player.use("ch_bq_01")
	await player.use("roof_down_far")
	await player.enter("ribbon_door")


## b08: along the Spit to the Last Berth.
func _to_the_ship(player: ScriptedPlayer) -> void:
	await player.enter("to_street")
	await player.enter("to_plaza")
	await player.enter("to_docks")
	await player.enter("to_spit")
	var everything := GameSession.has_flag("sq_great_canopy_race_done")
	if everything:
		await player.enter("wreck_smell")
		await player.use("wreck_dig")
	await player.enter("to_gullrest")
	if everything:
		await player.use("roost_vault")
		await player.use("npc_lettie")
		await player.enter("upside_down_door")
		player.answers["What'll it be?"] = 1
		await player.use("npc_dogwatch")
		player.answers.erase("What'll it be?")
		await player.enter("to_boardwalk")
	await player.enter("to_yard")
	if everything:
		await player.use("ch_gr_01")
	await player.enter("to_berth")
	_check_beat("b08")
	equal(player.world.map.id, "map_windrunner_deck", "everybody is aboard the Windrunner")


## A night at the brazier, a visit to Lantern Cove, and new sails.
func _aboard(player: ScriptedPlayer) -> void:
	for talk: int in 7:
		await player.use("brazier")
	check(GameSession.used.has("camp_dogs"), "every talk at the brazier was heard")
	await player.enter("hatch")
	await player.use("bunk_corin")
	await player.enter("up")
	player.sail_to = "verbena_cay"
	await player.use("helm")
	equal(player.world.map.id, "map_lantern_cove", "the party rows in to Lantern Cove")
	check(GameSession.used.has("lanterns_proud"), "Gran Odile lit a lantern for each of them")
	await player.enter("inn_door")
	await player.use("npc_benno")
	await player.enter("to_cove")
	player.answers["Where to?"] = 0
	await player.enter("skiff")
	equal(player.world.map.id, "map_windrunner_deck", "the skiff leads back to the ship")
	player.sail_to = "port_brass"
	await player.use("helm")
	equal(player.world.map.id, "map_windrunner_berth", "the ship is back at the Last Berth")
	GameSession.bag.marks += 300
	await player.enter("to_yard")
	await player.use("mags_bellamy")
	equal(GameSession.dials.get("sails", 0), 1, "the Windrunner has orange sails")


## b09: over the sea chart to the black beach, up the Fern Trail, to Fernhollow and into the Hall of Traps.
func _to_the_hall(player: ScriptedPlayer, everything: bool) -> void:
	for greeting: String in GREETINGS:
		player.answers[greeting] = GREETINGS[greeting] if everything else 2
	# Nobody sets out for a new island without a night's sleep.
	await player.use("brazier")
	player.sail_to = "mistwood_isle"
	await player.use("helm")
	equal(player.world.map.id, "map_mistwood_landing", "the ship lies at the Black Sand Landing")
	if everything:
		await player.use("tide_pool")
	await player.enter("to_trail")
	if everything:
		# The groups on the trail and what jumps out between them are too much for one day.
		await player.fight_all(6)
		await player.use("ledge_jump")
	await player.enter("to_fernhollow")
	if not everything:
		# Whoever is in a hurry goes to the village first, for a bed and some mangoes, and comes back
		# whenever the forest has been too much.
		player.larder["it_mango"] = 10
		await player.enter("to_seedhouse")
		await player.use("npc_sorrel")
		await player.enter("out")
		var enough := player.fights + 4
		for night: int in 5:
			await player.enter("to_inn")
			await player.use("npc_oriel")
			await player.enter("out")
			if player.fights >= enough:
				break
			await player.enter("to_trail")
			await player.fight_all(enough - player.fights)
			await player.enter("to_fernhollow")
		check(player.fights >= enough, "four fights on the trail")
	else:
		player.shopping.append_array(["fernheart_staff", "ruin_crushers", "lucky_amber"])
		await player.enter("to_joss")
		await player.use("papa_joss")
		await player.enter("out")
		await player.enter("to_seedhouse")
		await player.use("npc_sorrel")
		await player.enter("out")
		await player.enter("to_inn")
		await player.use("npc_oriel")
		await player.enter("out")
		# Something may jump out at a tired party as well, so it goes back to bed as often as it has to.
		var left := 1
		for night: int in 5:
			await player.enter("to_trail")
			await player.fight_all(6)
			left = player.groups_left()
			await player.enter("to_fernhollow")
			await player.enter("to_inn")
			await player.use("npc_oriel")
			await player.enter("out")
			if left == 0:
				break
		equal(left, 0, "every group on the trail was beaten once")
		await player.use("tree_gap")
		await player.use("ch_fh_02")
		await player.use("tree_gap_back")
	await player.use("npc_mattie_plum")
	await player.use("npc_twig_and_bean")
	await player.use("npc_bram")
	check(GameSession.used.has("cable_mended"), "Bram has mended the cable")
	await player.use("story_stump")
	await player.enter("to_trail")
	await player.enter("to_temple")
	await player.fight_all()
	if everything:
		await player.use("polite_statue")
		await player.use("ch_mw_02")
		await player.use("ch_mw_06")
	await player.use("fallen_stone")
	await player.enter("to_hall")
	await player.enter("meet_kate")
	_check_beat("b09")
	equal(player.world.map.id, "map_joss_house", "Kate has asked Papa Joss")
	if everything:
		await player.use("drawing_212")
		await player.use("ch_fh_01")
	await player.enter("out")


## b10: what one team turns opens the way for the other.
func _two_teams(player: ScriptedPlayer, everything: bool) -> void:
	await player.use("story_stump")
	await player.enter("to_trail")
	await player.enter("to_temple")
	await player.enter("to_hall")
	await player.enter("to_left")
	check(GameSession.party.is_split(), "there are two teams")
	equal(player.world.map.id, "map_temple_left_hand", "Ellie's team is in the Left Hand")
	await player.fight_all()
	await player.use("wheel_1")
	await player.change_team()
	equal(player.world.map.id, "map_temple_right_hand", "Kate's team is in the Right Hand")
	await player.fight_all()
	await _turn(player, "mirror_1", 2)
	await player.change_team()
	await player.use("pads_right")
	await player.use("pads_left")
	await player.use("wheel_2")
	await player.change_team()
	await _to_the_mural(player, everything)


## The second half of the temple, from Kate's team in the Right Hand on.
func _to_the_mural(player: ScriptedPlayer, everything: bool) -> void:
	await _turn(player, "mirror_2", 2)
	if everything:
		await player.use("ch_mw_04")
	await _turn(player, "mirror_3", 2)
	await player.fight_all()
	await player.change_team()
	await player.fight_all()
	await player.use("wheel_3")
	if everything:
		await player.use("heavy_wheel")
		await player.use("ch_mw_03")
	await player.change_team()
	await _turn(player, "mirror_1", 1)
	await _turn(player, "mirror_2", 1)
	await _turn(player, "mirror_4", 2)
	await player.fight_all()
	await player.enter("to_mural")
	check(GameSession.party.is_split(), "the door waits for the other team")
	await player.change_team()
	await player.enter("to_mural")
	check(not GameSession.party.is_split(), "everybody is together again")
	equal(player.world.map.id, "map_temple_mural", "both teams stand before the mural")


## Turns a mirror until it points the right way.
func _turn(player: ScriptedPlayer, mirror: String, way: int) -> void:
	for i: int in 3:
		if GameSession.dials.get(mirror, 0) != way:
			await player.use(mirror)
	equal(GameSession.dials.get(mirror, 0), way, mirror + " points the right way")


## The Idol, the council of the keepers, the basket down, supper, and the keel.
func _to_the_reef_keel(player: ScriptedPlayer, everything: bool) -> void:
	await player.use("mural_font")
	for member: PartyMember in GameSession.party.members:
		equal(member.hp, member.stat("max_hp"), "everybody is rested before the Idol")
	await player.enter("to_well")
	await player.enter("boss_line")
	equal(player.world.map.id, "map_keepers_hall", "the keepers have lent the core")
	check(GameSession.has_flag("core_mistwood_lent"), "the core is lent")
	await player.enter("out")
	if everything:
		await _around_high_ceiba(player)
	await player.enter("to_cloud_stair")
	if everything:
		await player.fight_all()
	await player.enter("lift")
	check(GameSession.used.has("supper"), "there was a farewell supper")
	if everything:
		await _dino_sitting(player)
	await player.enter("to_trail")
	await player.enter("hollow_tree_scene")
	check(GameSession.used.has("hollow_empty"), "Corin has torn up his note")
	await player.enter("to_landing")
	await player.use("gangway")
	_check_beat("b10")
	equal(player.world.map.id, "map_windrunner_deck", "the ship has her reef keel")


func _around_high_ceiba(player: ScriptedPlayer) -> void:
	for who: String in ["npc_ilan", "npc_old_tomasa"]:
		await player.use(who)
	await player.use("ceiba_root")
	await player.use("to_high_branch")
	await player.enter("to_waterworks")
	await player.enter("to_high_ceiba")
	await player.enter("to_hall")
	await player.use("npc_little_sefa")
	await player.enter("out")


## Three throws, three mangoes, and a walk home.
func _dino_sitting(player: ScriptedPlayer) -> void:
	player.answers["Biscuit first"] = 1
	player.answers["Now Crumb"] = 0
	player.answers["And Toast"] = 2
	await player.use("npc_bram")
	equal(GameSession.quest_steps.get("sq_dino_sitting_duty", -1), 3, "three throws and three mangoes")
	await player.herd_to("to_valley")
	await player.herd_to("mother_scene")
	check(GameSession.has_flag("sq_dino_sitting_duty_done"), "the little ones are home")
	check(GameSession.bag.count_of("raptor_whistle") == 1, "Kate has the whistle")
	await player.enter("to_grove")
	await player.use("ch_mw_05")
	await player.enter("to_valley")
	await player.enter("to_fernhollow")


func _check_beat(id: String) -> void:
	for flag: String in Content.beat(id).sets:
		check(GameSession.has_flag(flag), "%s sets %s" % [id, flag])


func _check_end(player: ScriptedPlayer, beat: String, hope: int) -> void:
	for problem: String in player.problems:
		check(false, problem)
	for who: String in Content.beat(beat).party:
		if who == "corin" and GameSession.has_flag("corin_left"):
			check(not GameSession.party.has(who), "corin has gone")
			continue
		check(GameSession.party.has(who), who + " is in the party")
		if not GameSession.party.has(who):
			continue
		check(GameSession.party.member(who).level >= FIRST_LEVELS[beat], "%s is at level %d" % [who, GameSession.party.member(who).level])
	check(GameSession.bag.count_of("core_verbena") == 1, "the core is lent")
	equal(GameSession.hope(), hope, "the Hope Gauge")
	check(player.lines > 150, "many lines were read: %d" % player.lines)


func _check_save(player: ScriptedPlayer) -> ScriptedPlayer:
	var flags := GameSession.flags.keys()
	var marks := GameSession.bag.marks
	check(GameSession.load_save("auto"), "the autosave loads")
	equal(GameSession.flags.keys(), flags, "flags")
	equal(GameSession.bag.marks, marks, "marks")
	player.queue_free()
	await tree.process_frame
	var again := show(ScriptedPlayer.new()) as ScriptedPlayer
	await again.begin()
	equal(again.world.map.id, GameSession.map, "the run goes on where it was")
	equal(again.problems, PackedStringArray(), "after loading")
	return again
