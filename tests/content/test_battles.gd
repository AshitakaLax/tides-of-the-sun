extends TestCase
## The battle simulator: every battle of the finished milestones, many times, with fixed seeds,
## played by a simple strategy at the level a player has there. Run it with a table of results:
##
##     godot --headless --path . --script res://tests/run_tests.gd -- --only=battles --report

const RUNS: int = 100
const NORMAL_WINS: int = 97
## For a party that did only what the story asks. One that did the quests too should be safe.
const BOSS_WINS: Vector2i = Vector2i(70, 95)
const BOSS_WINS_PREPARED: int = 97
## Mangoes in the bag. The scripted player who never shops reaches the boss with one, or none.
const CARRIED: int = 1
const CARRIED_PREPARED: int = 3
const THREE: PackedStringArray = ["ellie", "champ", "sophie"]
const FOUR: PackedStringArray = ["ellie", "champ", "sophie", "caelen"]
const WITH_KATE: PackedStringArray = ["ellie", "sophie", "caelen", "kate"]
const CHILDREN: PackedStringArray = ["ellie", "caelen", "tessa", "corin"]
## Whoever has just joined wants to be seen.
const NEW: PackedStringArray = ["ellie", "caelen", "levi", "jen"]
const MIXED: PackedStringArray = ["ellie", "kate", "levi", "jen"]

## Encounter, who is there, their level.
const FIGHTS: Array[Array] = [
	["enc_vc_01", THREE, 1],
	["enc_vc_02", THREE, 1],
	["enc_vc_03", THREE, 2],
	["enc_vc_03", FOUR, 3],
	["enc_vc_04", FOUR, 2],
	["enc_vc_05", FOUR, 3],
	["enc_vc_06", FOUR, 3],
	["enc_pb_01", FOUR, 6],
	["enc_pb_01", CHILDREN, 6],
	["enc_pb_02", CHILDREN, 6],
	["enc_pb_03", FOUR, 6],
	["enc_pb_03", CHILDREN, 6],
	["enc_pb_04", FOUR, 7],
	["enc_pb_04", CHILDREN, 7],
	["enc_pb_05", FOUR, 8],
	["enc_pb_05", CHILDREN, 8],
	["enc_pb_06", FOUR, 8],
	["enc_pb_06", CHILDREN, 8],
	["enc_mw_01", FOUR, 10],
	["enc_mw_01", CHILDREN, 10],
	["enc_mw_02", FOUR, 10],
	["enc_mw_02", CHILDREN, 10],
	["enc_mw_03", FOUR, 12],
	["enc_mw_03", WITH_KATE, 12],
	# Each hand of the temple has to be won by three.
	["enc_mw_04", ["ellie", "champ", "tessa"], 12],
	["enc_mw_04", ["ellie", "sophie", "corin", "champ"], 12],
	["enc_mw_05", ["kate", "caelen", "corin"], 12],
	["enc_mw_05", ["kate", "champ", "tessa"], 12],
	["enc_mw_06", WITH_KATE, 13],
	["enc_mw_06", FOUR, 13],
	["enc_ch_01", FOUR, 15],
	["enc_ch_01", NEW, 15],
	["enc_ch_02", FOUR, 15],
	["enc_ch_02", NEW, 15],
	["enc_ch_03", FOUR, 18],
	["enc_ch_03", NEW, 18],
	["enc_ch_04", FOUR, 18],
	["enc_ch_04", MIXED, 18],
	["enc_ch_05", FOUR, 18],
	["enc_ch_05", MIXED, 18],
	["enc_ch_06", FOUR, 18],
	["enc_ch_06", NEW, 18],
	["enc_ss_01", FOUR, 21],
	["enc_ss_01", MIXED, 21],
	["enc_ss_02", FOUR, 21],
	["enc_ss_02", MIXED, 21],
	["enc_ss_03", FOUR, 27],
	["enc_ss_04", FOUR, 22],
	["enc_ss_04", MIXED, 22],
	["enc_ss_05", FOUR, 22],
	["enc_ss_05", MIXED, 22],
	["enc_ss_06", FOUR, 23],
	["enc_ss_06", MIXED, 23],
]
## Quest, step, level.
const QUEST_FIGHTS: Array[Array] = [
	["sq_runaway_shell_bots", 4, 4],
	["sq_missing_bone_cracker", 4, 4],
	["sq_tangled_aqueduct", 3, 20],
	["sq_rogue_blueprint", 4, 20],
	["sq_zip_line_showdown", 3, 27],
]
## Boss, who is there, their level without any quest, and with the quests open by then.
const BOSSES: Array[Array] = [
	["boss_old_clamps", FOUR, 3, 4],
	# Tessa drops in at her own level.
	["miniboss_magpie", FOUR, 5, 6],
	# Level 9 needs every enemy of the Undertow, and they can be walked around. The scripted player
	# misses two and comes at level 8.
	["boss_crane_colossus", FOUR, 8, 9],
	["boss_rootbound_idol", FOUR, 13, 14],
	["boss_rootbound_idol", WITH_KATE, 13, 14],
	["boss_warden_prime", MIXED, 19, 21],
	["boss_warden_prime", NEW, 18, 20],
	["boss_gloam_ray", FOUR, 24, 26],
	# With Jen's light it is quickly over, so she comes as early as somebody who walks around half of the fights.
	["boss_gloam_ray", MIXED, 23, 26],
]


func test_normal_battles_are_almost_always_won() -> void:
	for fight: Array in FIGHTS:
		var wins := _wins(Content.encounter(fight[0]).groups, fight[1], fight[2], fight[0])
		check(wins >= NORMAL_WINS, "%s at level %d: won %d of %d" % [fight[0], fight[2], wins, RUNS])


func test_quest_battles_are_almost_always_won() -> void:
	for fight: Array in QUEST_FIGHTS:
		for battle: QuestBattle in Content.quest(fight[0]).steps[fight[1] - 1].battles:
			var wins := _wins(battle.groups, FOUR, fight[2], fight[0])
			check(wins >= NORMAL_WINS, "%s at level %d: won %d of %d" % [fight[0], fight[2], wins, RUNS])


func test_bosses_are_usually_but_not_always_won() -> void:
	for fight: Array in BOSSES:
		var group := EnemyGroup.new()
		group.enemy = fight[0]
		var wins := _wins([group], fight[1], fight[2], fight[0])
		check(wins >= BOSS_WINS.x and wins <= BOSS_WINS.y,
				"%s at level %d: won %d of %d" % [fight[0], fight[2], wins, RUNS])
		wins = _wins([group], fight[1], fight[2], fight[0] + " (defends)", CARRIED, true)
		check(wins >= BOSS_WINS.x, "%s at level %d, defending when the hint says so: won %d of %d" % [fight[0], fight[2], wins, RUNS])
		wins = _wins([group], fight[1], fight[3], fight[0], CARRIED_PREPARED)
		check(wins >= BOSS_WINS_PREPARED, "%s at level %d: won %d of %d" % [fight[0], fight[3], wins, RUNS])


## Whoever brings Caelen and Corin, as Corin suggests before the battle, has it easier.
func test_the_rivals_beat_the_crane() -> void:
	var group := EnemyGroup.new()
	group.enemy = "boss_crane_colossus"
	var wins := _wins([group], ["ellie", "caelen", "sophie", "corin"], 9, "boss_crane_colossus")
	check(wins >= BOSS_WINS.y, "with Harbor Rivals: won %d of %d" % [wins, RUNS])


## The levels above are not wishes: this adds up the XP of the story and its unavoidable battles.
func test_levels_on_the_way() -> void:
	for with_quests: bool in [false, true]:
		var how := " with the quests" if with_quests else " without the quests"
		var party := Party.new()
		for id: String in THREE:
			party.join(id)
		_fight(party, "enc_vc_01")
		party.gain_beat_xp()
		party.gain_beat_xp()
		party.join("caelen")
		party.gain_beat_xp()
		if with_quests:
			for id: String in ["sq_runaway_shell_bots", "sq_missing_bone_cracker"]:
				party.gain_xp(Balance.quest_xp(Content.quest(id).recommended_level))
		for id: String in ["enc_vc_04", "enc_vc_05", "enc_vc_06"]:
			_fight(party, id)
		equal(party.member("ellie").level, 4 if with_quests else 3, "Ellie at Old Clamps" + how)
		_beat(party, "boss_old_clamps")
		party.gain_beat_xp()
		equal(party.member("ellie").level, 5, "Ellie in Port Brass" + how)
		_beat(party, "miniboss_magpie")
		party.join("tessa")
		party.join("corin")
		equal(party.member("tessa").level, party.member("ellie").level, "Tessa keeps up" + how)
		if with_quests:
			_fight(party, "enc_pb_02")
			_fight(party, "enc_pb_01")
		for id: String in ["enc_pb_03", "enc_pb_04", "enc_pb_05", "enc_pb_06"]:
			_fight(party, id)
		equal(party.member("ellie").level, 10 if with_quests else 9, "Ellie at the Crane Colossus" + how)
		_beat(party, "boss_crane_colossus")
		if with_quests:
			for id: String in ["sq_great_canopy_race", "sq_clockwork_parrot_chorus"]:
				party.gain_xp(Balance.quest_xp(Content.quest(id).recommended_level))
		else:
			_fight(party, "enc_pb_01")
		party.gain_beat_xp()
		check(party.member("ellie").level in [11, 12], "Ellie sets sail at level 11 or 12, not %d" % party.member("ellie").level)
		# Each fight of the trail and the temple once. Whoever fights them all has two levels more.
		for id: String in ["enc_mw_01", "enc_mw_02", "enc_mw_03"]:
			_fight(party, id)
		party.gain_beat_xp()
		party.join("kate")
		check(party.member("ellie").level - party.member("kate").level <= 1, "Kate keeps up" + how)
		for id: String in ["enc_mw_04", "enc_mw_05"]:
			_fight(party, id)
		check(party.member("ellie").level in [13, 14], "Ellie meets the Idol at level 13 or 14, not %d" % party.member("ellie").level)
		_beat(party, "boss_rootbound_idol")
		if with_quests:
			party.gain_xp(Balance.quest_xp(Content.quest("sq_dino_sitting_duty").recommended_level))
		party.gain_beat_xp()
		party.join("levi")
		party.join("jen")
		# The first battles of Crownhaven are weighed above at the lowest of these.
		check(party.member("ellie").level in [15, 16, 17], "Ellie meets Levi at level 15 to 17, not %d" % party.member("ellie").level)
		for id: String in ["enc_ch_02", "enc_ch_03", "enc_ch_04", "enc_ch_05", "enc_ch_06"]:
			_fight(party, id)
		# Whoever walks around half of them comes a level earlier.
		check(party.member("ellie").level in [19, 20], "Ellie meets Warden Prime at level 19 or 20, not %d" % party.member("ellie").level)
		_beat(party, "boss_warden_prime")
		if with_quests:
			for id: String in ["sq_tangled_aqueduct", "sq_kings_lost_shanty", "sq_rogue_blueprint"]:
				party.gain_xp(Balance.quest_xp(Content.quest(id).recommended_level))
		party.gain_beat_xp()
		party.gain_beat_xp()
		check(party.member("ellie").level in [21, 22, 23], "Ellie comes to the Shoals at level 21 to 23, not %d" % party.member("ellie").level)
		for id: String in ["enc_ss_01", "enc_ss_04", "enc_ss_05", "enc_ss_06"]:
			_fight(party, id)
		check(party.member("ellie").level in [24, 25, 26], "Ellie meets the Gloam Ray at level 24 to 26, not %d" % party.member("ellie").level)


## A boss and the story beat it ends.
func _beat(party: Party, boss: String) -> void:
	party.gain_xp(Content.enemy(boss).xp)
	party.gain_beat_xp()


func _fight(party: Party, id: String) -> void:
	for i: int in Content.encounter(id).times_placed:
		for group: EnemyGroup in Content.encounter(id).groups:
			party.gain_xp(Content.enemy(group.enemy).xp * group.count)


func _wins(groups: Array[EnemyGroup], who: PackedStringArray, level: int, title: String, mangoes: int = CARRIED,
		heeds: bool = false) -> int:
	var wins := 0
	var seconds := 0.0
	var hp := 0.0
	# Sea-Syncs are known from b07 on. Whoever is at level 6 has beaten the Magpie.
	var has_flag := func(flag: String) -> bool: return flag == SeaSyncs.TAUGHT and level >= 6
	for run: int in RUNS:
		var members: Array[PartyMember] = []
		for id: String in who:
			members.append(PartyMember.create(id, level))
		var bag := Bag.new()
		bag.add("it_mango", mangoes)
		var battle := Battle.create(members, groups, bag, has_flag, run + 1)
		seconds += SimpleStrategy.play(battle, heeds)
		if battle.result == "won":
			wins += 1
			for one: Fighter in battle.party:
				hp += one.hp_percent() / who.size()
	if OS.get_cmdline_user_args().has("--report"):
		print("%-26s level %2d, %d members: won %3d%%, %5.1f s, %3.0f%% HP left" % [title, level, who.size(),
				wins * 100 / RUNS, seconds / RUNS, hp / maxi(1, wins)])
	return wins
