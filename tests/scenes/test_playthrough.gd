extends TestCase
## The milestone played from New Game to its end by the scripted player: once without any
## optional quest, once with every one of them.

const FIRST_LEVELS: Dictionary[String, int] = {"b05": 3}


func test_verbena_cay_without_quests() -> void:
	var player := await _new_run()
	await _to_the_landing(player)
	await _through_the_cave(player, false)
	await _home_and_away(player)
	_check_end(player, false)
	# The same run goes on from its save.
	await _check_save(player)


func test_verbena_cay_with_every_quest() -> void:
	var player := await _new_run()
	player.shopping = ["it_mango", "it_aloe_salve"]
	await _to_the_landing(player)
	await _back_to_the_village(player)
	await _shell_bots(player)
	await _bone_cracker(player)
	await _old_corners(player)
	await player.enter("skiff")
	await _through_the_cave(player, true)
	await _home_and_away(player)
	await _after_the_core(player)
	_check_end(player, true)
	for id: String in Content.ids("chests"):
		var chest := Content.chest(id)
		if Content.map(chest.map).island == "verbena_cay" and id != "ch_vc_05":
			check(GameSession.used.has(id), id + " was opened")
	for id: String in Content.ids("maps"):
		if Content.map(id).island == "verbena_cay":
			check(player.visited.has(id), id + " was visited")


func _new_run() -> ScriptedPlayer:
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


func _check_beat(id: String) -> void:
	for flag: String in Content.beat(id).sets:
		check(GameSession.has_flag(flag), "%s sets %s" % [id, flag])


func _check_end(player: ScriptedPlayer, quests: bool) -> void:
	for problem: String in player.problems:
		check(false, problem)
	for who: String in ["ellie", "champ", "sophie", "caelen"]:
		check(GameSession.party.has(who), who + " is in the party")
		if not GameSession.party.has(who):
			continue
		check(GameSession.party.member(who).level >= FIRST_LEVELS["b05"], "%s is at level %d" % [who, GameSession.party.member(who).level])
	check(GameSession.bag.count_of("core_verbena") == 1, "the core is lent")
	equal(GameSession.hope(), 10 + (6 if quests else 0), "the Hope Gauge")
	check(player.lines > 150, "many lines were read: %d" % player.lines)


func _check_save(player: ScriptedPlayer) -> void:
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
