class_name ShoalsRoute
extends RefCounted
## The way of the scripted player through the Starlight Shoals, b14 to b16, from breakfast at the Warm
## Beaker to the morning after Lantern Night.

var test: TestCase
var player: ScriptedPlayer
## With both quests of the Shoals, the two cays, every return visit and every chest.
var everything: bool


func _init(for_test: TestCase, with_player: ScriptedPlayer, all: bool) -> void:
	test = for_test
	player = with_player
	everything = all


func play() -> void:
	await five_days_at_sea()
	await to_the_lantern_house()
	await down_the_shelf()
	await through_the_wall()
	await to_the_tide_well()
	if everything:
		await zip_line_showdown()
		await bottles()
	await lantern_night()
	if everything:
		await deliveries()
		await the_cays()


## b14: supper, a question at the rail, and a charm on the bow.
func five_days_at_sea() -> void:
	await player.enter("out")
	await player.enter("to_causeway")
	await player.enter("to_kingsreach")
	await player.enter("to_harbor")
	await player.use("gangway")
	player.sail_to = "starlight_shoals"
	await player.use("helm")
	test.equal(GameSession.dials.get("b14", 0), 1, "the first day at sea")
	if everything:
		# Whoever walks with Ellie does not stand about on deck.
		for who: String in ["corin", "tessa", "caelen", "sophie", "champ", "kate"]:
			var person := player.world.map.thing(who)
			if person != null and person.present:
				await player.use(who)
	await player.use("brazier")
	test.equal(GameSession.dials.get("b14", 0), 2, "the night at the rail")
	test.equal(player.world.leader().id, "jen", "Jen is awake")
	await player.use("corin")
	test.equal(GameSession.dials.get("b14", 0), 3, "the night on the bow")
	test.equal(player.world.leader().id, "ellie", "Ellie is awake")
	await player.use("caelen")
	_check_beat("b14")
	test.equal(GameSession.bag.count_of("pier_charm"), 1, "the charm of the pier")
	test.check(not GameSession.party.is_split(), "all nine are on deck")


## b15: a village on rafts, and a woman who wants a lantern lit.
func to_the_lantern_house() -> void:
	await player.use("ashore")
	test.equal(player.world.map.id, "map_driftlight_long_dock", "the Long Dock")
	player.larder["it_golden_mango"] = 20
	player.larder["it_reef_tonic"] = 8
	player.larder["it_sun_pepper"] = 4
	await player.enter("to_village")
	if everything:
		await player.enter("to_inn")
		await player.enter("out")
		player.shopping.append_array(["prismscale_harness", "pearlweave", "lagoon_plate"])
	await player.enter("to_market")
	await player.use("npc_coraline_day")
	await player.use("villager_w")
	await player.enter("out")
	await player.enter("to_lantern_house")
	if everything:
		await player.use("ch_dl_01")
	await player.use("isaura")
	test.check(GameSession.used.has("first_lantern"), "the first lantern burns")
	test.equal(player.world.map.id, "map_driftlight", "at the edge of the Eye")
	await player.use("npc_fitch")
	test.check(GameSession.used.has("bell_ready"), "Fitch's bell is ready")


func down_the_shelf() -> void:
	await player.enter("to_shelf")
	test.equal(player.world.map.id, "map_prism_shelf", "the bell has gone down")
	await player.fight_all()
	if everything:
		await player.use("ch_ss_02")
		await player.enter("to_driftlight")
		await player.use("ch_dl_02")
		await player.enter("to_shelf")
	await player.enter("to_wall")


## Amber once, green twice, blue once: white.
func through_the_wall() -> void:
	await player.use("prism_amber")
	await player.fight_all()
	if everything:
		await player.use("ledge")
		await player.use("ch_ss_03")
		await player.use("ledge_back")
	await player.use("prism_green")
	await player.use("prism_green")
	test.check(not GameSession.used.has("hall_gate"), "two colors are not enough")
	await player.use("prism_blue")
	test.check(GameSession.used.has("hall_gate"), "one color is an opinion")
	await player.enter("to_hall")


func to_the_tide_well() -> void:
	await player.fight_all()
	if everything:
		await player.use("empty_seat")
		await player.use("ch_ss_04")
	await player.enter("to_well")
	player.feast()
	await player.enter("boss_line")
	_check_beat("b15")
	test.equal(GameSession.bag.count_of("core_starlight"), 1, "the fifth core")
	test.equal(player.world.map.id, "map_driftlight", "the village is awake")
	test.check(GameSession.party.has("corin"), "Corin is still one of them")


## Three wires, a nest, and a path in the sky.
func zip_line_showdown() -> void:
	await player.enter("to_flats")
	await player.fight_all()
	await player.use("ch_ss_01")
	await player.enter("to_towers")
	await over_the_towers()
	await player.enter("to_skein")
	await to_the_loft()
	await player.use("npc_juno_marl")
	test.equal(GameSession.quest_steps.get("sq_zip_line_showdown", -1), 1, "three wires are down")
	await player.enter("out")
	await back_to_the_start()
	for wire: String in ["line_to_second", "wire_1", "line_to_third", "line_to_fourth", "wire_2", "line_to_fifth", "wire_3"]:
		await player.use(wire)
	test.equal(GameSession.quest_steps.get("sq_zip_line_showdown", -1), 2, "three wires hang again")
	await back_to_the_start()
	await over_the_towers()
	await player.enter("to_skein")
	await player.enter("to_relay")
	await player.use("corin")
	await player.use("nest")
	test.equal(GameSession.quest_steps.get("sq_zip_line_showdown", -1), 4, "the relay runs, and it holds")
	await player.enter("to_skein")
	await back_to_the_start()
	await player.enter("to_flats")
	await player.use("sky_stage")
	test.check(GameSession.has_flag("sq_zip_line_showdown_done"), "The Zip-Line Showdown is finished")
	await player.enter("to_towers")
	await over_the_towers()
	await player.enter("to_skein")
	await player.use("zip_3")
	await player.use("ch_sk_01")
	await player.use("zip_3_back")
	await player.enter("to_relay")
	await player.use("ch_sk_02")
	await player.enter("to_skein")
	await back_to_the_start()
	await player.enter("to_flats")
	await player.enter("to_driftlight")


func over_the_towers() -> void:
	for line: String in ["line_to_second", "line_to_third", "long_line", "line_to_sixth"]:
		await player.use(line)
	if not GameSession.used.has("ch_ss_05"):
		await player.use("ch_ss_05")
	await player.use("line_down")


func to_the_loft() -> void:
	player.shopping.append("prism_fangs")
	await player.use("zip_1")
	await player.enter("to_loft")


func back_to_the_start() -> void:
	if player.world.map.id == "map_skein":
		if not player.can_reach("to_towers"):
			await player.use("zip_13")
		await player.enter("to_towers")
	await player.use("line_back_to_middle")
	await player.use("line_back_to_start")


func bottles() -> void:
	await player.use("npc_nan_pelican")
	test.equal(GameSession.quest_steps.get("sq_messages_in_neon_bottles", -1), 1, "lights under the sand")
	await player.enter("to_flats")
	await player.enter("to_grotto")
	await player.fight_all()
	for bottle: String in ["bottle_marigold", "bottle_cocoa", "bottle_tar"]:
		await player.use(bottle)
	test.equal(GameSession.quest_steps.get("sq_messages_in_neon_bottles", -1), 2, "three letters")
	await player.enter("to_flats")
	await player.enter("to_driftlight")
	await player.enter("to_dock")
	await player.use("post_box")
	await player.enter("to_village")


## b16: nine names, and eleven steps.
func lantern_night() -> void:
	var worn: Dictionary = GameSession.party.member("corin").gear.duplicate()
	await player.enter("to_lantern_house")
	await player.use("name_table")
	_check_beat("b16")
	test.check(not GameSession.party.has("corin"), "Corin is gone")
	test.equal(GameSession.party.members.size(), 8, "eight are left")
	test.equal(GameSession.bag.count_of("core_relay"), 0, "and the relay with him")
	for slot: String in worn:
		test.check(GameSession.bag.count_of(worn[slot]) > 0 or Content.gear(worn[slot]).price == 0, "%s is in the bag" % worn[slot])
	test.equal(player.world.map.id, "map_windrunner_deck", "on the deck of the Windrunner")
	test.check(Relay.is_one_at_a_time(), "one core at a time")


## The three letters, the last one of Kate, and the purse. The ship needs another core for almost every way.
func deliveries() -> void:
	player.sail_to = "port_brass"
	await player.use("helm")
	await player.enter("to_yard")
	await player.enter("to_gullrest")
	await player.enter("to_spit")
	await player.enter("to_city")
	await player.use("npc_widow_teague")
	test.equal(GameSession.quest_steps.get("sq_messages_in_neon_bottles", -1), 3, "the one that smells of marigold")
	await player.enter("to_spit")
	await player.enter("to_gullrest")
	await player.enter("to_yard")
	await player.enter("to_berth")
	await player.use("gangway")
	player.sail_to = "mistwood_isle"
	await player.use("helm")
	await player.enter("to_trail")
	await player.enter("to_fernhollow")
	await player.use("npc_mattie_plum")
	test.equal(GameSession.quest_steps.get("sq_messages_in_neon_bottles", -1), 4, "the one that smells of cocoa")
	await player.enter("to_joss")
	await player.use("papa_joss")
	test.equal(GameSession.dials.get("letters", 0), 5, "five letters hang on the rack")
	await player.enter("out")
	await player.enter("to_trail")
	await player.enter("to_landing")
	await player.use("gangway")
	player.sail_to = "crownhaven_atoll"
	await player.use("helm")
	await player.enter("to_city")
	await player.enter("to_inn")
	await player.use("npc_dame_orla")
	test.equal(GameSession.quest_steps.get("sq_messages_in_neon_bottles", -1), 5, "the one that smells of tar")
	await player.enter("out")
	await player.enter("to_causeway")
	await player.enter("to_glasswater")
	await player.use("npc_vesper_lin")
	await player.enter("to_workshop_again")
	await player.use("ch_gw_03")
	await player.enter("out")
	await player.enter("to_causeway")
	await player.enter("to_kingsreach")
	await player.enter("to_harbor")
	await player.use("gangway")
	player.sail_to = "starlight_shoals"
	await player.use("helm")
	await player.enter("to_village")
	await player.use("npc_nan_pelican")
	test.check(GameSession.has_flag("sq_messages_in_neon_bottles_done"), "Messages in Neon Bottles is finished")
	await player.enter("to_dock")
	await player.use("gangway")


func the_cays() -> void:
	for cay: String in ["cay_teakettle", "cay_long_nap"]:
		player.sail_to = cay
		await player.use("helm")
		await player.use("ch_" + cay)
		await player.enter("to_ship")
		test.equal(player.world.map.id, "map_windrunner_deck", "back on deck")


func _check_beat(id: String) -> void:
	for flag: String in Content.beat(id).sets:
		test.check(GameSession.has_flag(flag), "%s sets %s" % [id, flag])
