extends BattleCase
## The rules that came with Crownhaven Atoll: Levi, Jen, what the others learn there, the machines of
## the vault and Warden Prime.


func test_over_here_draws_whoever_means_one_person() -> void:
	var battle := _battle({"ellie": 20, "caelen": 20}, {"en_brass_sentry": 1})
	_use(battle, "caelen", "ability", "over_here", [])
	var caelen := battle.party[1]
	check(caelen.draws(), "Caelen is loud")
	var command := BattleCommand.make("attack", battle.enemies[0], [battle.party[0]])
	var events: Array[BattleEvent] = []
	battle._resolve(command, events)
	equal(events[0].target, caelen, "the sentry goes for him")
	battle = _battle({"ellie": 20, "caelen": 20}, {"en_glass_wisp": 1})
	_use(battle, "caelen", "ability", "over_here", [])
	events = []
	battle._use_move(battle.enemies[0], EnemyMoves.TABLE["en_glass_wisp"], [battle.party[0]], events)
	equal(_of(events, "damage").size(), 2, "Glare still reaches everybody")


func test_drawing_lasts_two_turns() -> void:
	for ability: String in ["over_here", "show_off"]:
		var id := "caelen" if ability == "over_here" else "levi"
		var battle := _battle({id: 20}, {"en_reef_stalker": 1})
		var who := battle.party[0]
		var before := who.force("strength")
		_use(battle, id, "ability", ability, [])
		check(who.force("strength") >= before, "no weaker")
		for turn: int in 2:
			check(who.draws(), "%s in turn %d" % [ability, turn])
			_use(battle, id, "defend")
		check(not who.draws(), "%s is over" % ability)


func test_a_blur_strikes_back() -> void:
	var battle := _battle({"champ": 23}, {"en_reef_stalker": 1})
	var champ := battle.party[0]
	_use(battle, "champ", "ability", "brindle_blur", [])
	champ.evasion = 100
	var events: Array[BattleEvent] = []
	battle._strike(battle.enemies[0], champ, "strength", 100, "physical", events)
	equal(events.map(func(one: BattleEvent) -> String: return one.kind).slice(0, 2), ["miss", "counter"], "missed, and answered")
	check(battle.enemies[0].hp < battle.enemies[0].stats["max_hp"], "with a bite")


## A parrot can repeat the blur. When both dodge everything, one answer is still enough.
func test_an_answer_is_not_answered() -> void:
	var battle := _battle({"champ": 12}, {"en_rogue_parrot": 1})
	var champ := battle.party[0]
	var parrot := battle.enemies[0]
	for one: Fighter in [champ, parrot] as Array[Fighter]:
		one.boosts["brindle_blur"] = 3
		one.evasion = 200
	var events: Array[BattleEvent] = []
	battle._strike(parrot, champ, "strength", 100, "physical", events)
	equal(events.map(func(one: BattleEvent) -> String: return one.kind), ["miss", "counter", "miss"], "a miss, the answer, and no more")


func test_iron_hide() -> void:
	var battle := _battle({"sophie": 22}, {"en_reef_stalker": 1})
	var before := battle.party[0].guard("defense")
	_use(battle, "sophie", "ability", "iron_hide", [])
	equal(battle.party[0].guard("defense"), roundi(before * 1.6), "60 percent more")
	equal(battle.party[0].guard("resistance"), battle.party[0].stats["resistance"], "but only defense")


func test_the_drop_from_the_rigging_cannot_miss() -> void:
	var battle := _battle({"corin": 21}, {"en_reef_stalker": 1})
	battle.enemies[0].evasion = 100
	equal(_of(_use(battle, "corin", "ability", "rigging_drop", [battle.enemies[0]]), "damage").size(), 1, "it lands")
	equal(_of(_use(battle, "corin", "attack", "", [battle.enemies[0]]), "damage").size(), 0, "a plain blow does not")


func test_an_anchor_is_slow_to_lift_again() -> void:
	var battle := _battle({"levi": 18}, {"en_reef_stalker": 1})
	var levi := battle.party[0]
	var usual := levi.speed()
	_use(battle, "levi", "ability", "anchor_drop", [battle.enemies[0]])
	near(levi.speed(), usual / 2.0, "half as fast until his next turn")
	_use(battle, "levi", "defend")
	near(levi.speed(), usual, "and as fast as ever afterward")


func test_the_royal_frame() -> void:
	var levi := _battle({"levi": 18}, {"en_reef_stalker": 1}).party[0]
	var usual := levi.force("strength")
	levi.hp = levi.stats["max_hp"] / 5
	equal(levi.force("strength"), roundi(usual * 1.3), "now he means it")


func test_the_first_spell_is_free() -> void:
	var battle := _battle({"jen": 20}, {"en_reef_stalker": 1})
	var jen := battle.party[0]
	jen.mp = 9
	_use(battle, "jen", "ability", "slow_hour", [battle.enemies[0]])
	equal(jen.mp, 9, "Second Reading")
	_use(battle, "jen", "ability", "light_lance", [battle.enemies[0]])
	equal(jen.mp, 1, "the next one costs what it costs")


func test_quicken_and_read_weakness() -> void:
	var battle := _battle({"jen": 22, "levi": 22}, {"en_reef_stalker": 1})
	_use(battle, "jen", "ability", "quicken", [battle.party[1]])
	equal(battle.party[1].statuses.get("haste", 0), 4, "four turns")
	var stalker := battle.enemies[0]
	var events := _use(battle, "jen", "ability", "read_weakness", [stalker])
	check(stalker.known and stalker.boosted("taken") == 20 and not _of(events, "read").is_empty(), "read, and 20 percent more")
	check(AbilityEffects.lowers("read_weakness") and not AbilityEffects.lowers("over_here"), "one of them is meant to hurt")


func test_a_scan_makes_sure() -> void:
	var battle := _battle({"champ": 20}, {"en_security_drone": 1})
	var champ := battle.party[0]
	champ.evasion = 100
	var events: Array[BattleEvent] = []
	battle._use_move(battle.enemies[0], EnemyMoves.TABLE["en_security_drone"], [champ], events)
	check(champ.scanned and _of(events, "damage").is_empty(), "it only looks")
	battle._strike(battle.enemies[0], champ, "strength", 100, "light", events)
	battle._strike(battle.enemies[0], champ, "strength", 100, "light", events)
	equal([_of(events, "damage").size(), _of(events, "miss").size()], [1, 1], "the next blow lands, and only that")


func test_a_stalker_steps_in_front_of_its_friend() -> void:
	var battle := _battle({"levi": 18}, {"en_reef_stalker": 1, "en_glass_wisp": 1})
	var stalker := battle.enemies[0]
	var wisp := battle.enemies[1]
	stalker.turns_taken = EnemyMoves.EVERY - 1
	var command := EnemyMoves.choose(battle, stalker)
	equal([command.kind, command.targets[0]], ["move", wisp], "every third turn")
	battle._resolve(command, [])
	var events := _use(battle, "levi", "attack", "", [wisp])
	equal(_of(events, "damage")[0].target, stalker, "it takes the hit")
	equal(_of(_use(battle, "levi", "attack", "", [wisp]), "cover").size(), 0, "but only one")
	battle = _battle({"levi": 18}, {"en_reef_stalker": 1})
	battle.enemies[0].turns_taken = EnemyMoves.EVERY - 1
	equal(EnemyMoves.choose(battle, battle.enemies[0]).kind, "attack", "alone it just pinches")


func test_a_tick_sips() -> void:
	var battle := _battle({"jen": 18}, {"en_siphon_tick": 1})
	var before := battle.party[0].mp
	battle._use_move(battle.enemies[0], EnemyMoves.TABLE["en_siphon_tick"], [battle.party[0]], [])
	equal(battle.party[0].mp, before - 15, "15 MP are gone")


func test_the_shield_bot() -> void:
	var battle := _battle({"levi": 18}, {"en_brass_sentry": 1})
	equal(EnemyMoves.move_of(battle.enemies[0]), "en_brass_sentry", "the ones on the Causeway say halt")
	battle.enemies[0] = Fighter.from_enemy(Content.enemy("en_brass_sentry"), EnemyMoves.SHIELD_BOT_LEVEL)
	battle.enemies[0].turns_taken = EnemyMoves.EVERY - 1
	battle._resolve(EnemyMoves.choose(battle, battle.enemies[0]), [])
	check(battle.enemies[0].shield > 0, "the one in the test vault hides behind its shield")


func test_the_royal_anchor() -> void:
	var battle := _battle({"levi": 22, "jen": 22}, {"boss_warden_prime": 1})
	equal(battle.syncs_of(battle.party[0]), PackedStringArray(["royal_anchor"]), "learned at level 22")
	equal(_of(_sync(battle, "levi", "royal_anchor"), "damage").size(), 2, "both of them strike")


func test_the_shutters_of_the_warden() -> void:
	var battle := _warden()
	var warden := battle.enemies[0]
	check(warden.weak_to.has("physical") and warden.resists.has("light"), "blue: a wall")
	_hurt_to(battle, 64)
	equal(battle.boss_look(), WardenPrime.RED, "red from 65 percent")
	check(warden.weak_to.has("light") and warden.resists.has("physical"), "a lamp behind open shutters")
	_hurt_to(battle, 29)
	equal(battle.standing(battle.enemies).size(), 3, "two ticks have come")
	var looks: Array[int] = []
	var turn := warden.turns_taken
	for i: int in 4000:
		_pass(battle)
		if warden.turns_taken > turn:
			turn = warden.turns_taken
			looks.append(battle.boss_look())
			if looks.size() == 6:
				break
	equal(looks, [0, 1, 1, 0, 0, 1] as Array[int], "it changes every two turns")


func test_whoever_is_marked_needs_a_friend() -> void:
	var battle := _warden()
	_hurt_to(battle, 64)
	while battle.boss_aim() == null:
		_pass(battle)
	var marked := battle.boss_aim()
	equal([battle._boss.damage_dealt(marked), battle._boss.damage_dealt(battle.party.filter(func(one: Fighter) -> bool: return one != marked)[0])],
			[2.0, 1.0], "twice the damage")
	_use(battle, "caelen", "ability", "over_here", [])
	var spared := marked if marked.id != "caelen" else null
	for i: int in 400:
		_pass(battle)
		if battle.boss_aim() != marked:
			break
	check(battle.boss_aim() != marked or spared == null, "Caelen has taken the blow, and the mark is gone")


func test_the_ticks_leave_when_the_warden_falls() -> void:
	var battle := _warden()
	_hurt_to(battle, 29)
	var events: Array[BattleEvent] = []
	battle._hurt(battle.party[0], battle.enemies[0], 9999, "", events)
	battle._check_end(events)
	equal([battle.result, _of(events, "fled").size()], ["won", 2], "nobody is left to guard")
	equal(battle.finish(Party.new())["xp"], Content.enemy("boss_warden_prime").xp, "and they leave nothing")


func _warden() -> Battle:
	var battle := _battle({"ellie": 20, "caelen": 20, "levi": 20, "jen": 20}, {"boss_warden_prime": 1})
	for one: Fighter in battle.party:
		one.stats["max_hp"] = 9999
		one.hp = 9999
	return battle


func _hurt_to(battle: Battle, percent: int) -> void:
	var warden := battle.enemies[0]
	battle._hurt(battle.party[0], warden, warden.hp - warden.stats["max_hp"] * percent / 100, "", [])


func _pass(battle: Battle) -> void:
	battle.tick(0.1)
	if battle.chooser() != null:
		battle.give(BattleCommand.make("defend", battle.chooser()))


func _sync(battle: Battle, id: String, sync: String) -> Array[BattleEvent]:
	_ready_for(battle, id)
	check(battle.give(BattleCommand.make("sync", battle.chooser(), battle.enemies.slice(0, 1), sync)), sync)
	for i: int in 400:
		var events := battle.tick(0.1)
		if events.any(func(one: BattleEvent) -> bool: return one.kind == "act" and one.note == "sync"):
			return events
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
	return []
