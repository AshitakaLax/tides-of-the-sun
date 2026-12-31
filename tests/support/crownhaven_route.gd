class_name CrownhavenRoute
extends RefCounted
## The way of the scripted player through Crownhaven Atoll, b11 to b13, from the deck of the Windrunner
## to breakfast at the Warm Beaker.

var test: TestCase
var player: ScriptedPlayer
## With both quests of the atoll, the return to Mistwood Isle, and every chest.
var everything: bool


func _init(for_test: TestCase, with_player: ScriptedPlayer, all: bool) -> void:
	test = for_test
	player = with_player
	everything = all


func play() -> void:
	await to_the_throne()
	await to_the_study()
	await down_the_vault()
	await to_the_tide_well()
	if everything:
		await lost_shanty()
		await rogue_blueprint()
		await old_friends()
		await tangled_aqueduct()
	await the_red_lantern()


## b11: over the sea to the harbor, up the grand stair, and one pillar.
func to_the_throne() -> void:
	player.answers["Suggestions?"] = 1
	player.answers["What do we tell it?"] = 2
	await player.use("brazier")
	player.sail_to = "crownhaven_atoll"
	await player.use("helm")
	test.equal(player.world.map.id, "map_kingsreach_harbor", "the ship lies in the harbor of Kingsreach")
	await player.enter("to_city")
	player.larder["it_golden_mango"] = 8
	await player.use("npc_hugh_the_florist")
	if everything:
		await player.use("roof_way")
		test.check(GameSession.used.has("ch_kr_01"), "Tessa opened the chest on the roof")
		player.shopping.append_array(["causeway_sunguard", "palace_cuirass", "glassthread_coat"])
		await player.enter("to_outfitters")
		await player.use("villager_q-2")
		await player.enter("out")
	await player.enter("to_inn")
	await player.use("npc_dame_orla")
	await player.enter("out")
	await player.enter("to_throne")
	test.check(GameSession.party.has("levi") and GameSession.party.has("jen"), "Levi and Jen have joined")


## The reef for whoever wants it, the fallen pillar of the Causeway, and the straightest doormat in Glasswater.
func to_the_study() -> void:
	if everything:
		await player.enter("to_rooms")
		await player.enter("out")
	await player.enter("out")
	if everything:
		await player.enter("to_harbor")
		await player.enter("berth_smell")
		await player.use("ch_kr_03")
		await player.enter("to_reef")
		await player.fight_all()
		await player.use("ch_ch_01")
		await player.enter("to_harbor")
		await player.enter("to_city")
	await player.enter("to_causeway")
	await player.use("causeway_pillar")
	test.check(GameSession.used.has("causeway_pillar"), "Levi has lifted the pillar")
	await player.fight_all()
	if everything:
		await player.use("ledge_jump")
	await player.use("vault_hatch")
	test.check(not GameSession.used.has("vault_hatch"), "Jen wants her notes first")
	await player.enter("to_glasswater")
	if everything:
		await player.use("ch_gw_01")
	await player.enter("to_study")
	_check_beat("b11")
	await player.enter("out")


## b12: three locks that want company, and four terminals.
func down_the_vault() -> void:
	await player.enter("to_inn")
	await player.use("npc_osei")
	await player.enter("out")
	await player.enter("to_causeway")
	await player.use("vault_hatch")
	await player.enter("to_vault")
	for lock: String in ["lock_riddle", "lock_weight", "lock_ribbon"]:
		await player.use(lock)
	await player.fight_all()
	await player.enter("to_ring")
	test.equal(player.world.map.id, "map_vault_ring", "the lift has gone down")
	await player.use("tea_for_the_watch")
	await player.fight_all()
	await player.use("terminal_a")
	await player.fight_all()
	await player.use("terminal_b")
	await player.fight_all()
	await player.enter("to_archive")
	await player.fight_all()
	await player.use("fleet_records")
	await player.use("petition")
	await player.use("code_terminal")
	if everything:
		await player.use("decode_drawer")
		await player.use("ch_ch_04")
	await player.use("archive_lamp")
	await player.enter("to_ring")
	await player.use("terminal_d")
	await player.use("terminal_c")
	if everything:
		await player.use("terminal_d")
		await player.use("ch_ch_03")
		await player.use("terminal_d")
	await player.use("terminal_b")
	await player.fight_all()
	await player.use("terminal_c")
	player.eat()


## Warden Prime, and everything that the King had never said.
func to_the_tide_well() -> void:
	await player.use("core_door")
	test.check(GameSession.used.has("core_door"), "Nobody's. We asked.")
	await player.enter("to_core")
	await player.enter("boss_line")
	_check_beat("b12")
	test.equal(player.world.map.id, "map_kingsreach_harbor", "the prow is on the ship")
	test.equal(GameSession.bag.count_of("core_relay"), 1, "the Tide-Core Relay")


func lost_shanty() -> void:
	await player.enter("to_city")
	await player.enter("to_throne")
	await player.use("king_alaric")
	test.equal(GameSession.quest_steps.get("sq_kings_lost_shanty", -1), 1, "the King has whispered")
	await player.enter("out")
	await player.enter("out")
	await player.enter("to_museum")
	await player.use("npc_curator_pell")
	await player.use("largest_display")
	await player.use("ch_kr_02")
	for part: String in ["1", "2", "3"]:
		await player.use("case_%sa" % part)
		await player.use("case_%sb" % part)
		await player.use("drones_" + part)
	await player.enter("archive_step")
	await player.use("cylinder_4")
	await player.use("cylinder_9")
	test.equal(GameSession.quest_steps.get("sq_kings_lost_shanty", -1), 3, "the ninth cylinder sings")
	await player.enter("out")
	await player.use("garden_bench")
	await player.enter("to_throne")
	await player.use("king_alaric")
	test.check(GameSession.has_flag("sq_kings_lost_shanty_done"), "The King's Lost Shanty is finished")
	await player.enter("out")
	await player.enter("out")


func rogue_blueprint() -> void:
	await player.enter("to_causeway")
	await player.enter("to_glasswater")
	player.shopping.append("static_ground_pin")
	await player.use("npc_pim_hartley")
	await player.use("keypad")
	test.equal(player.world.map.id, "map_test_vault", "three go in, and Caelen holds the door")
	test.equal(GameSession.party.active().size(), 3, "three go in")
	await player.enter("cart_hall")
	test.equal(GameSession.quest_steps.get("sq_rogue_blueprint", -1), 4, "the bot sits down")
	await player.use("held_door")
	test.check(GameSession.has_flag("sq_rogue_blueprint_done"), "The Rogue Blueprint is finished")
	test.check(not GameSession.party.is_split(), "everybody is together again")
	await player.enter("to_test_vault")
	await player.use("heavy_crate")
	await player.use("ch_gw_02")
	await player.enter("out")
	await player.enter("to_causeway")
	await player.enter("to_kingsreach")
	await player.enter("to_harbor")
	await player.enter("to_reef")
	await player.use("sandbar_hop")
	await player.use("ch_ch_05")
	await player.use("sandbar_hop_back")
	await player.enter("to_harbor")


## Kate's letters to Papa Joss, one from every post box, and what Dogwatch knows about the name.
func old_friends() -> void:
	await player.use("post_box")
	await player.use("gangway")
	for talk: int in 5:
		await player.use("brazier")
	test.check(GameSession.used.has("camp_choice"), "they have talked about it at the brazier")
	player.sail_to = "verbena_cay"
	await player.use("helm")
	await player.use("post_box")
	await player.enter("to_reef")
	await player.use("reef_hop")
	await player.use("ch_vc_05")
	await player.use("reef_hop_back")
	await player.enter("to_cove")
	player.answers["Where to?"] = 0
	await player.enter("skiff")
	player.sail_to = "port_brass"
	await player.use("helm")
	await player.enter("to_yard")
	await player.enter("to_gullrest")
	await player.use("post_box")
	await player.enter("upside_down_door")
	await player.use("npc_dogwatch")
	test.check(GameSession.used.has("dogwatch_told"), "Dogwatch has told them about the man with the voice like a harbor")
	await player.enter("to_boardwalk")
	await player.enter("to_spit")
	await player.enter("to_city")
	await player.use("post_box")
	await player.enter("to_spit")
	await player.enter("to_gullrest")
	await player.enter("to_yard")
	await player.enter("to_berth")
	await player.use("gangway")


## Back to High Ceiba with somebody who reads currents.
func tangled_aqueduct() -> void:
	player.sail_to = "mistwood_isle"
	await player.use("helm")
	await player.enter("to_trail")
	await player.enter("to_fernhollow")
	await player.enter("to_joss")
	for letter: int in 4:
		await player.use("papa_joss")
	test.equal(GameSession.dials.get("letters", 0), 4, "four letters hang on the rack of Papa Joss")
	await player.enter("out")
	await player.enter("lift")
	await player.enter("to_high_ceiba")
	await player.use("npc_ilan")
	await player.enter("to_waterworks")
	for junction: String in ["junction_3", "junction_1", "junction_4", "junction_2"]:
		await player.use(junction)
	await player.use("sluice_gate")
	await player.use("ch_hc_02")
	await player.enter("to_high_ceiba")
	await player.use("npc_ilan")
	test.check(GameSession.has_flag("sq_tangled_aqueduct_done"), "The Tangled Aqueduct is finished")
	await player.enter("to_cloud_stair")
	await player.enter("lift")
	await player.enter("to_trail")
	await player.enter("to_landing")
	await player.use("gangway")
	player.sail_to = "crownhaven_atoll"
	await player.use("helm")


## b13: Corin alone, and then Jen.
func the_red_lantern() -> void:
	await to_bed()
	await through_the_night()


func to_bed() -> void:
	await player.enter("to_city")
	await player.enter("to_causeway")
	await player.enter("to_glasswater")
	await player.enter("to_inn")
	await player.use("npc_osei")
	test.equal(GameSession.party.active().size(), 1, "Corin is alone")
	test.equal(player.world.map.id, "map_glasswater", "it is night in Glasswater")


func through_the_night() -> void:
	if everything:
		for who: String in ["npc_osei-2", "npc_unit_nine-2", "npc_vesper_lin-2", "npc_dean_abernathy-2", "npc_pim_hartley-2", "villager_s-2"]:
			await player.use(who)
	await player.enter("to_causeway")
	test.equal(player.world.map.id, "map_glasswater", "it would only be heavier tomorrow")
	await player.enter("to_workshop")
	await player.enter("out")
	test.equal(player.world.map.id, "map_empty_workshop", "he has the door handle in his hand already")
	await player.use("beacon")
	test.equal(GameSession.party.active()[0].id, "jen", "Jen has seen him")
	await player.enter("to_workshop")
	_check_beat("b13")
	test.equal(player.world.map.id, "map_beaker_inn", "there is porridge")
	test.check(not GameSession.party.is_split(), "nine at breakfast")


func _check_beat(id: String) -> void:
	for flag: String in Content.beat(id).sets:
		test.check(GameSession.has_flag(flag), "%s sets %s" % [id, flag])
