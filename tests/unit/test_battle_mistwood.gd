extends BattleCase
## The rules that came with Mistwood Isle: Kate, the forest's creatures and the Rootbound Idol.


func test_a_golem_grows_back_unless_it_burns() -> void:
	for element: String in ["nature", "fire"]:
		var battle := _battle({"ellie": 12}, {"en_vine_golem": 1})
		var golem := battle.enemies[0]
		golem.hp = 100
		golem.withered = element == "fire"
		_ready_for(battle, "en_vine_golem", false)
		equal(golem.hp, 100 if element == "fire" else 125, "after " + element)
		check(not golem.withered, "the next turn counts again")
	var battle := _battle({"kate": 12}, {"en_vine_golem": 1})
	_use(battle, "kate", "ability", "amber_spark", [battle.enemies[0]])
	check(battle.enemies[0].withered, "Amber Spark is fire")


func test_a_beetle_bursts_when_a_hand_fells_it() -> void:
	for ability: String in ["attack", "amber_spark"]:
		var battle := _battle({"kate": 12, "sophie": 12}, {"en_static_beetle": 2})
		battle.enemies[0].hp = 1
		var events := _use(battle, "kate", "attack" if ability == "attack" else "ability", "" if ability == "attack" else ability,
				[battle.enemies[0]])
		var shocks := _of(events, "damage").filter(func(one: BattleEvent) -> bool: return one.who == battle.enemies[0])
		equal(shocks.size(), 2 if ability == "attack" else 0, "who gets the shock after " + ability)


func test_after_you() -> void:
	var battle := _battle({"kate": 12, "sophie": 12}, {"en_stone_attendant": 1})
	var statue := battle.enemies[0]
	battle.party[0].atb = 95.0
	battle.party[1].atb = 40.0
	statue.atb = 0.0
	battle._use_move(statue, EnemyMoves.TABLE[statue.id], [battle.party[0]], [])
	check(battle.party[0].atb <= battle.party[1].atb, "Kate waits for Sophie now")


func test_hi_there_surprises_one_enemy_now_and_then() -> void:
	var greeted := 0
	for run: int in 400:
		var battle := _battle({"kate": 11}, {"en_dart_frog": 3}, run)
		var here := battle.enemies.filter(func(one: Fighter) -> bool: return one.greeted).size()
		check(here <= 1, "one at most")
		greeted += here
	check(greeted > 20 and greeted < 65, "about every tenth battle, not %d of 400" % greeted)
	check(not _battle({"kate": 11}, {"boss_old_clamps": 1}).enemies[0].greeted, "bosses are not normal enemies")


func test_dino_calls() -> void:
	var battle := _battle({"kate": 14, "champ": 14}, {"en_vine_golem": 1})
	var kate := battle.party[0]
	_use(battle, "kate", "ability", "dino_call_raptor", [battle.enemies[0]])
	check(kate.has_status("haste") and not battle.party[1].has_status("haste"), "the raptor hurries Kate")
	_use(battle, "kate", "ability", "dino_call_triceratops", battle.party.duplicate())
	check(battle.party.all(func(one: Fighter) -> bool: return one.shield > 0), "the triceratops stands before everybody")
	battle = _battle({"kate": 16, "champ": 16}, {"en_vine_golem": 1}, 5, {"kate": "raptor_whistle"})
	_use(battle, "kate", "ability", "dino_call_triceratops", battle.party.duplicate())
	check(battle.party.all(func(one: Fighter) -> bool: return one.has_status("haste")), "the whistle hurries everybody")


func test_the_syncs_of_the_forest() -> void:
	var battle := _battle({"tessa": 14, "champ": 14}, {"en_vine_golem": 3})
	for one: Fighter in battle.enemies:
		one.hp = 9999
		one.stats["max_hp"] = 9999
	equal(_sync(battle, "champ", "zoomies").size(), 6, "six hits")
	battle = _battle({"kate": 16, "sophie": 16}, {"en_vine_golem": 3})
	for one: Fighter in battle.enemies:
		one.hp = 9999
		one.stats["max_hp"] = 9999
	equal(_sync(battle, "kate", "dino_stampede").size(), 6, "each of the two hits each of the three")


func test_the_arms_shield_the_idol() -> void:
	var battle := _battle({"ellie": 14, "sophie": 14, "caelen": 14, "kate": 14}, {"boss_rootbound_idol": 1})
	var idol := battle.enemies[0]
	var arms := battle.enemies.slice(1)
	equal(arms.size(), 2, "two arms")
	battle.strike_for_boss(battle.party[2], [idol], 100, "one_enemy", [])
	var shielded: int = idol.stats["max_hp"] - idol.hp
	arms[0].hp = 1
	battle.strike_for_boss(battle.party[2], [arms[0]], 100, "one_enemy", [])
	equal([arms[0].look, battle.boss_count()], ["fallen", 3], "three turns until it is back")
	arms[1].hp = 1
	battle.strike_for_boss(battle.party[2], [arms[1]], 100, "one_enemy", [])
	var before := idol.hp
	battle.strike_for_boss(battle.party[2], [idol], 100, "one_enemy", [])
	check(before - idol.hp > shielded * 2, "nothing covers it now")


func test_one_arm_grows_the_other_back() -> void:
	var battle := _battle({"ellie": 14, "sophie": 14, "caelen": 14, "kate": 14}, {"boss_rootbound_idol": 1})
	var arms := battle.enemies.slice(1)
	arms[0].hp = 1
	battle.strike_for_boss(battle.party[2], [arms[0]], 100, "one_enemy", [])
	var turns: int = arms[1].turns_taken
	for i: int in 2000:
		battle.tick(0.1)
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
		if not arms[0].is_down():
			break
	equal([arms[0].is_down(), arms[1].turns_taken - turns], [false, 3], "back after three turns")


func test_the_open_palm() -> void:
	var battle := _in_phase_two()
	var idol := battle.enemies[0]
	equal(battle.boss_look(), RootboundIdol.VINES, "wrapped in vines")
	_wait_for(battle, RootboundIdol.PALM)
	var before := battle.party[1].hp
	battle.strike_for_boss(battle.party[1], [idol], 50, "one_enemy", [])
	check(battle.party[1].hp < before, "whoever strikes an open hand is struck back")
	check(battle.boss_look() != RootboundIdol.PALM, "and it closes")
	battle = _in_phase_two()
	idol = battle.enemies[0]
	_wait_for(battle, RootboundIdol.PALM)
	_wait_for(battle, RootboundIdol.BOW)
	equal(battle._boss.damage_taken(idol), RootboundIdol.BOWED, "whoever waits finds it with its guard down")


func test_vines_heal_until_wind_or_fire() -> void:
	var battle := _in_phase_two()
	var idol := battle.enemies[0]
	battle.strike_for_boss(battle.party[1], [idol], 50, "one_enemy", [])
	equal(battle.boss_look(), RootboundIdol.VINES, "a paw does not strip them")
	_use(battle, "ellie", "ability", "wild_call_seabird", [idol])
	check(battle.boss_look() != RootboundIdol.VINES, "wind does")


func _in_phase_two() -> Battle:
	var battle := _battle({"ellie": 16, "sophie": 16, "caelen": 16, "kate": 16}, {"boss_rootbound_idol": 1})
	for one: Fighter in battle.party:
		one.stats["max_hp"] = 9999
		one.hp = 9999
	battle.enemies[0].hp = roundi(battle.enemies[0].stats["max_hp"] * 0.55) + 1
	battle.strike_for_boss(battle.party[1], [battle.enemies[0]], 100, "one_enemy", [])
	check(battle.enemies.slice(1).all(func(one: Fighter) -> bool: return one.gone), "the arms are gone")
	return battle


func _wait_for(battle: Battle, look: int) -> void:
	for i: int in 3000:
		if battle.boss_look() == look:
			return
		battle.tick(0.1)
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
	check(false, "never looked like %d" % look)


## Everybody's bar is full: the partners strike at once.
func _sync(battle: Battle, id: String, sync: String) -> Array[BattleEvent]:
	_ready_for(battle, id)
	check(battle.give(BattleCommand.make("sync", battle.chooser(), battle.enemies.duplicate(), sync)), sync)
	var blows: Array[BattleEvent] = []
	for i: int in 400:
		var events := battle.tick(0.1)
		if events.any(func(one: BattleEvent) -> bool: return one.kind == "act" and one.note == "sync"):
			return _of(events, "damage").filter(func(one: BattleEvent) -> bool: return one.target.is_enemy)
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
	return blows
