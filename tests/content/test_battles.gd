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

## Encounter, who is there, their level.
const FIGHTS: Array[Array] = [
	["enc_vc_01", THREE, 1],
	["enc_vc_02", THREE, 1],
	["enc_vc_03", THREE, 2],
	["enc_vc_03", FOUR, 3],
	["enc_vc_04", FOUR, 2],
	["enc_vc_05", FOUR, 3],
	["enc_vc_06", FOUR, 3],
]
## Quest, step, level.
const QUEST_FIGHTS: Array[Array] = [
	["sq_runaway_shell_bots", 4, 4],
	["sq_missing_bone_cracker", 4, 4],
]
## Boss, who is there, their level without any quest, and with the quests open by then.
const BOSSES: Array[Array] = [
	["boss_old_clamps", FOUR, 3, 4],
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


## The levels above are not wishes: this adds up the XP of the story and its unavoidable battles.
func test_levels_at_old_clamps() -> void:
	for with_quests: bool in [false, true]:
		var party := Party.new()
		for id: String in THREE:
			party.join(id)
		_fight(party, "enc_vc_01")
		party.gain_beat_xp()
		party.gain_beat_xp()
		party.join("caelen")
		party.gain_beat_xp()
		if with_quests:
			for fight: Array in QUEST_FIGHTS:
				party.gain_xp(Balance.quest_xp(Content.quest(fight[0]).recommended_level))
		for id: String in ["enc_vc_04", "enc_vc_05", "enc_vc_06"]:
			_fight(party, id)
		equal(party.member("ellie").level, BOSSES[0][3 if with_quests else 2],
				"Ellie at the boss %s the quests" % ("with" if with_quests else "without"))


func _fight(party: Party, id: String) -> void:
	for i: int in Content.encounter(id).times_placed:
		for group: EnemyGroup in Content.encounter(id).groups:
			party.gain_xp(Content.enemy(group.enemy).xp * group.count)


func _wins(groups: Array[EnemyGroup], who: PackedStringArray, level: int, title: String, mangoes: int = CARRIED,
		heeds: bool = false) -> int:
	var wins := 0
	var seconds := 0.0
	var hp := 0.0
	for run: int in RUNS:
		var members: Array[PartyMember] = []
		for id: String in who:
			members.append(PartyMember.create(id, level))
		var bag := Bag.new()
		bag.add("it_mango", mangoes)
		var battle := Battle.create(members, groups, bag, func(_f: String) -> bool: return false, run + 1)
		seconds += SimpleStrategy.play(battle, heeds)
		if battle.result == "won":
			wins += 1
			for one: Fighter in battle.party:
				hp += one.hp_percent() / who.size()
	if OS.get_cmdline_user_args().has("--report"):
		print("%-26s level %2d, %d members: won %3d%%, %5.1f s, %3.0f%% HP left" % [title, level, who.size(),
				wins * 100 / RUNS, seconds / RUNS, hp / maxi(1, wins)])
	return wins
