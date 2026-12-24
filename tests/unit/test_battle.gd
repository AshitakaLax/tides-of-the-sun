extends TestCase
## The rules of battle, one at a time.

var _bag := Bag.new()


func test_speed_decides_who_is_ready_first() -> void:
	var battle := _battle(["ellie", "champ"], {"en_stray_crab_bot": 1})
	_until(battle, func() -> bool: return battle.chooser() != null)
	equal(battle.chooser().id, "champ", "Champ has the most speed")


func test_time_stands_still_while_choosing() -> void:
	var battle := _battle(["ellie", "champ"], {"en_stray_crab_bot": 1})
	_until(battle, func() -> bool: return battle.chooser() != null)
	var before := battle.party[0].atb
	for i: int in 50:
		equal(battle.tick(0.1).size(), 0, "nothing happens")
	near(battle.party[0].atb, before, "Ellie's bar in wait mode")
	battle.wait = false
	battle.tick(0.1)
	check(battle.party[0].atb > before, "without wait mode time goes on")


func test_an_attack_follows_the_formula() -> void:
	var battle := _battle(["sophie"], {"en_wind_imp": 1})
	var damage := _hit(battle, _ready_for(battle, "sophie"), "attack")
	# Strength 18 against defense 4, and Wind-Imps are weak to physical blows.
	var middle := 18.0 * 100.0 / 104.0 * Balance.WEAK
	check(absf(damage.amount - middle) <= middle * Balance.SPREAD + 1.0, "about %d, got %d" % [middle, damage.amount])
	equal(damage.note, "weak", "the screen can say so")


func test_the_same_seed_gives_the_same_battle() -> void:
	var results: Array = []
	for i: int in 2:
		var battle := _battle(["ellie", "champ", "sophie"], {"en_tide_slime": 2, "en_stray_crab_bot": 1}, 3, 77)
		var seconds := SimpleStrategy.play(battle)
		results.append([battle.result, seconds, battle.party.map(func(one: Fighter) -> int: return one.hp)])
	equal(results[0], results[1], "two battles with seed 77")


func test_defending_halves_damage() -> void:
	var plain := _average_blow(false)
	var defended := _average_blow(true)
	check(absf(defended / plain - 0.5) < 0.08, "%.1f against %.1f" % [defended, plain])


func test_commands_are_checked() -> void:
	_bag.add("it_mango")
	var battle := _battle(["ellie", "champ"], {"en_tide_slime": 1})
	var ellie := battle.party[0]
	var slime := battle.enemies[0]
	equal(battle.problem_with(BattleCommand.make("attack", ellie, [slime])), "not_ready", "before her turn")
	_ready_for(battle, "ellie")
	var wrong: Dictionary[String, BattleCommand] = {
		"bad_target": BattleCommand.make("attack", ellie, [battle.party[1]]),
		"unknown": BattleCommand.make("ability", ellie, [slime], "sun_blade"),
		"no_item": BattleCommand.make("item", ellie, [ellie], "it_golden_mango"),
	}
	for problem: String in wrong:
		equal(battle.problem_with(wrong[problem]), problem, problem)
		check(not battle.give(wrong[problem]), problem + " is refused")
	ellie.mp = 3
	equal(battle.problem_with(BattleCommand.make("ability", ellie, [slime], "wild_call_seabird")), "no_mp", "3 MP")
	ellie.mp = 20
	ellie.statuses["bound"] = 2
	equal(battle.problem_with(BattleCommand.make("ability", ellie, [slime], "wild_call_seabird")), "bound", "bound")
	equal(battle.problem_with(BattleCommand.make("item", ellie, [ellie], "it_mango")), "", "items still work")
	equal(battle.problem_with(BattleCommand.make("attack", ellie, [slime])), "", "and so do attacks")


func test_abilities_cost_mp_and_heal() -> void:
	var battle := _battle(["ellie", "champ"], {"en_stray_crab_bot": 1}, 2)
	var ellie := _ready_for(battle, "ellie")
	battle.party[1].hp = 5
	var mp := ellie.mp
	battle.give(BattleCommand.make("ability", ellie, [battle.party[1]], "tide_mend"))
	var events := _act(battle, ellie)
	equal(mp - ellie.mp, 4, "MP spent")
	# Magic 15 and the staff's 4, x 1.2 x 2.
	equal(_first(events, "heal").amount, Balance.healing(19, 120), "HP restored")


func test_brindle_dash_goes_first() -> void:
	var battle := _battle(["champ"], {"en_tide_slime": 1})
	var champ := battle.party[0]
	var slime := battle.enemies[0]
	slime.atb = 99.9
	champ.atb = 99.0
	_until(battle, func() -> bool: return battle.chooser() == champ)
	check(battle._queue.size() == 1 and battle._queue[0].who == slime, "the slime is about to strike")
	battle.give(BattleCommand.make("ability", champ, [slime], "brindle_dash"))
	var events := _until(battle, func() -> bool: return false, 1.5)
	equal(_first(events, "act").who, champ, "Champ still goes first")


func test_guard_break_doubles_bone_cracker() -> void:
	var power := Content.ability("bone_cracker").power
	var plain := Balance.damage(100, power, 40)
	var broken := Balance.damage(100, power * 2, 20)
	check(broken > plain * 2, "half the defense and twice the power")
	var battle := _battle(["sophie"], {"en_stray_crab_bot": 1}, 5)
	battle.enemies[0].statuses["guard_break"] = 3
	equal(battle.enemies[0].guard("defense"), 4, "defense 7, halved")
	equal(battle.enemies[0].guard("resistance"), 4, "resistance is not touched")


func test_caelen_covers_a_hurt_friend_once_a_round() -> void:
	var battle := _battle(["ellie", "caelen"], {"en_stray_crab_bot": 1}, 2)
	var ellie := battle.party[0]
	ellie.hp = 10
	var events: Array[BattleEvent] = []
	battle._strike(battle.enemies[0], ellie, "strength", 100, "physical", events)
	equal(events[0].kind, "cover", "Caelen steps in")
	equal(ellie.hp, 10, "Ellie is safe")
	battle._strike(battle.enemies[0], ellie, "strength", 100, "physical", events)
	check(ellie.hp < 10, "the second blow gets through")
	ellie.hp = ellie.stats["max_hp"]
	battle.party[1].covered_this_round = false
	events.clear()
	battle._strike(battle.enemies[0], ellie, "strength", 100, "physical", events)
	equal(events[0].kind, "damage", "a healthy friend is not covered")


func test_statuses_run_out() -> void:
	var battle := _battle(["champ"], {"en_stray_crab_bot": 1})
	var crab := battle.enemies[0]
	crab.statuses["slow"] = 2
	near(crab.speed(), 7 * Balance.SLOW, "slowed")
	var events: Array[BattleEvent] = []
	battle._end_turn(crab, events)
	check(crab.has_status("slow"), "after one turn")
	battle._end_turn(crab, events)
	check(not crab.has_status("slow"), "after two")
	crab.statuses["stun"] = 1
	crab.atb = 99.9
	events = _until(battle, func() -> bool: return not crab.has_status("stun"))
	equal(_first(events, "skip").who, crab, "a stunned enemy loses its turn")


func test_the_imp_gives_the_marks_back() -> void:
	_bag.earn(12)
	var battle := _battle(["champ"], {"en_wind_imp": 1})
	var imp := battle.enemies[0]
	var events: Array[BattleEvent] = []
	battle._use_move(imp, EnemyMoves.TABLE["en_wind_imp"], [battle.party[0]], events)
	battle._use_move(imp, EnemyMoves.TABLE["en_wind_imp"], [battle.party[0]], events)
	battle._use_move(imp, EnemyMoves.TABLE["en_wind_imp"], [battle.party[0]], events)
	equal([battle.marks, imp.stolen], [0, 12], "it takes no more than there is")
	battle._hurt(battle.party[0], imp, 999, "", events)
	battle._check_end(events)
	equal([battle.result, battle.marks], ["won", 12], "beaten")


func test_nothing_changes_before_the_end() -> void:
	_bag.add("it_mango", 2)
	var member := PartyMember.create("champ", 1)
	var party := Party.new()
	party.members.append(member)
	var battle := Battle.create(party.active(), _groups({"en_tide_slime": 1}), _bag, _no_flag, 5)
	var champ := _ready_for(battle, "champ")
	champ.hp = 10
	battle.give(BattleCommand.make("item", champ, [champ], "it_mango"))
	_act(battle, champ)
	equal(battle.items["it_mango"], 1, "one mango eaten in the battle")
	equal([_bag.count_of("it_mango"), member.hp], [2, 62], "the bag and Champ outside it are as before")
	SimpleStrategy.play(battle)
	equal(battle.result, "won", "Champ beats one slime")
	var reward := battle.finish(party)
	check(_bag.count_of("it_mango") <= 1 + reward["drops"].get("it_mango", 0), "now the mango is gone")
	equal([member.xp, _bag.marks], [1, 4], "XP and marks of one slime")


func test_a_safe_battle_cannot_be_lost() -> void:
	var battle := _battle(["ellie"], {"en_stray_crab_bot": 3})
	battle.safe = true
	for i: int in 3000:
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
		battle.tick(0.1)
	equal([battle.result, battle.party[0].hp], ["", 1], "Ellie holds on")


func test_old_clamps_shows_his_target_and_hides() -> void:
	var battle := _battle(["ellie", "champ", "sophie", "caelen"], {"boss_old_clamps": 1}, 4)
	var boss := battle.enemies[0]
	for one: Fighter in battle.party:
		one.stats["max_hp"] = 9999
		one.hp = 9999
	var seen := PackedStringArray()
	for i: int in 4:
		var aim := battle.boss_aim()
		check(aim != null, "the raised claw points at someone")
		boss.atb = 100.0
		var hit := _first(_enemy_turn(battle), "damage")
		if hit != null:
			equal(hit.target, aim, "and that is who gets hit")
		seen.append(aim.id)
		check(battle.boss_aim() == null, "the claw is down again")
		check(_first(_enemy_turn(battle), "damage") == null, "raising it takes a turn, so there is time to defend")
	for i: int in 3:
		check(seen[i] != seen[i + 1], "he alternates")
	var events: Array[BattleEvent] = []
	battle._hurt(battle.party[0], boss, 240, "", events)
	equal(_first(events, "phase").id, "phase_2", "below half")
	_enemy_turn(battle)
	near(battle._boss.damage_taken(boss), 0.25, "in his shell")
	check(_first(_enemy_turn(battle), "damage") == null, "he does not strike from in there")
	near(battle._boss.damage_taken(boss), 0.25, "still in his shell")
	var slam := _enemy_turn(battle).filter(func(event: BattleEvent) -> bool: return event.kind == "damage")
	equal(slam.size(), 4, "then he opens with a slam that everybody feels")
	near(battle._boss.damage_taken(boss), 1.0, "and can be hurt again")


func test_guard_break_pulls_old_clamps_out() -> void:
	var battle := _battle(["sophie"], {"boss_old_clamps": 1}, 4)
	var boss := battle.enemies[0]
	battle.party[0].stats["max_hp"] = 9999
	battle.party[0].hp = 9999
	var events: Array[BattleEvent] = []
	battle._hurt(battle.party[0], boss, 240, "", events)
	_enemy_turn(battle)
	near(battle._boss.damage_taken(boss), 0.25, "in his shell")
	battle._give_status(battle.party[0], boss, {"status": "guard_break", "chance": 100}, events)
	near(battle._boss.damage_taken(boss), 1.0, "pulled out")


# --- Helpers -------------------------------------------------------------------------------


func _no_flag(_flag: String) -> bool:
	return false


func _groups(enemies: Dictionary) -> Array[EnemyGroup]:
	var out: Array[EnemyGroup] = []
	for id: String in enemies:
		var group := EnemyGroup.new()
		group.enemy = id
		group.count = enemies[id]
		out.append(group)
	return out


func _battle(who: Array, enemies: Dictionary, level: int = 1, rng_seed: int = 1) -> Battle:
	var members: Array[PartyMember] = []
	for id: String in who:
		members.append(PartyMember.create(id, level))
	var battle := Battle.create(members, _groups(enemies), _bag, _no_flag, rng_seed)
	for one: Fighter in battle.everyone():
		one.atb = 0.0
	return battle


func _until(battle: Battle, done: Callable, seconds: float = 60.0) -> Array[BattleEvent]:
	var events: Array[BattleEvent] = []
	while seconds > 0.0 and not done.call():
		events.append_array(battle.tick(0.05))
		seconds -= 0.05
	return events


## Gives one member the next turn, with everybody else's bar empty.
func _ready_for(battle: Battle, id: String) -> Fighter:
	for one: Fighter in battle.everyone():
		one.atb = 99.9 if one.id == id else 0.0
	_until(battle, func() -> bool: return battle.chooser() != null)
	equal(battle.chooser().id, id, "whose turn it is")
	return battle.chooser()


func _act(battle: Battle, who: Fighter) -> Array[BattleEvent]:
	var turns := who.turns_taken
	return _until(battle, func() -> bool: return who.turns_taken > turns or battle.result != "")


func _hit(battle: Battle, who: Fighter, kind: String) -> BattleEvent:
	battle.give(BattleCommand.make(kind, who, [battle.enemies[0]]))
	return _first(_act(battle, who), "damage")


## One turn of the first enemy, while the party's bars stay empty.
func _enemy_turn(battle: Battle) -> Array[BattleEvent]:
	var enemy := battle.enemies[0]
	var turns := enemy.turns_taken
	var events: Array[BattleEvent] = []
	enemy.atb = 99.9
	while enemy.turns_taken == turns:
		for one: Fighter in battle.party:
			one.atb = 0.0
		events.append_array(battle.tick(0.05))
	return events


func _average_blow(defending: bool) -> float:
	var battle := _battle(["sophie"], {"en_stray_crab_bot": 1})
	battle.party[0].hp = 100_000
	battle.party[0].defending = defending
	var events: Array[BattleEvent] = []
	for i: int in 300:
		battle._strike(battle.enemies[0], battle.party[0], "strength", 1000, "physical", events)
	var total := 0.0
	for event: BattleEvent in events:
		total += event.amount
	return total / events.size()


func _first(events: Array[BattleEvent], kind: String) -> BattleEvent:
	for event: BattleEvent in events:
		if event.kind == kind:
			return event
	return null
