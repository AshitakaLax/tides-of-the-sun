extends TestCase
## The rules that came with Port Brass: several blows, boosts, thieves, parrots, parts and Sea-Syncs.

var _bag := Bag.new()


func test_monkeys_throw_four_times_at_random() -> void:
	var battle := _battle({"ellie": 13}, {"en_tide_slime": 3})
	for one: Fighter in battle.enemies:
		one.hp = 9999
		one.stats["max_hp"] = 9999
	var events := _use(battle, "ellie", "ability", "wild_call_monkeys", battle.enemies.duplicate())
	equal(_of(events, "damage").size(), 4, "four hits, not one for each enemy")


func test_flicks_stop_when_the_target_has_fallen() -> void:
	var battle := _battle({"tessa": 6}, {"en_bandit_bruiser": 1, "en_tide_slime": 1})
	var bruiser := battle.enemies[0]
	equal(_of(_use(battle, "tessa", "ability", "quick_flick", [bruiser]), "damage").size(), 2, "two quick flicks")
	var slime := battle.enemies[1]
	slime.hp = 1
	equal(_of(_use(battle, "tessa", "ability", "quick_flick", [slime]), "damage").size(), 1, "the second has no target")


func test_boosts_help_and_end() -> void:
	var battle := _battle({"tessa": 9, "champ": 9}, {"en_bandit_bruiser": 1})
	var champ := battle.party[1]
	var before := champ.force("strength")
	_use(battle, "tessa", "ability", "ribbon_call_teacup_bear", [champ])
	equal(champ.force("strength"), roundi(before * 1.25), "a quarter stronger")
	for i: int in 3:
		_use(battle, "champ", "defend")
	equal(champ.force("strength"), before, "for three turns")


func test_harbor_step_makes_one_blow_stronger() -> void:
	var battle := _battle({"corin": 8}, {"en_bandit_bruiser": 1})
	var corin := battle.party[0]
	_use(battle, "corin", "ability", "harbor_step", [corin])
	equal(corin.dodges(), 30, "evasion")
	equal(corin.next_blow, 50, "the next blow")
	_use(battle, "corin", "ability", "twin_hook_flurry", [battle.enemies[0]])
	equal(corin.next_blow, 0, "is spent by the first hit")


func test_sophie_takes_what_was_meant_for_her_friend() -> void:
	var battle := _battle({"sophie": 9, "ellie": 9}, {"en_bandit_bruiser": 1})
	_use(battle, "sophie", "ability", "big_lean", [battle.party[1]])
	var before := battle.party[1].hp
	battle.strike_for_boss(battle.enemies[0], [battle.party[1]], 100, "one_enemy", [])
	equal(battle.party[1].hp, before, "Ellie")
	check(battle.party[0].hp < battle.party[0].stats["max_hp"], "Sophie took it")


func test_a_thief_runs_with_the_marks() -> void:
	_bag.marks = 100
	var got_away := 0
	for run: int in 40:
		var battle := _battle({"sophie": 6}, {"en_dock_bandit": 1}, run)
		battle.party[0].stats["max_hp"] = 9999
		battle.party[0].hp = 9999
		var ended := false
		for i: int in 4000:
			battle.tick(0.1)
			if battle.chooser() != null:
				battle.give(BattleCommand.make("defend", battle.chooser()))
			if battle.result != "":
				ended = true
				break
		check(ended, "it flees sooner or later")
		if battle.enemies[0].gone:
			got_away += 1
			equal(battle.marks, 100 - battle.enemies[0].stolen, "the marks are gone with it")
			var party := Party.new()
			party.join("sophie")
			equal(battle.finish(party)["xp"], 0, "nothing is learned from a thief who got away")
			_bag.marks = 100
	equal(got_away, 40, "nobody stopped it")


func test_a_parrot_repeats_what_it_heard() -> void:
	var battle := _battle({"ellie": 6}, {"en_rogue_parrot": 1})
	var parrot := battle.enemies[0]
	parrot.turns_taken = 2
	equal(EnemyMoves.choose(battle, parrot).kind, "attack", "nobody has said anything yet")
	_use(battle, "ellie", "ability", "wild_call_seabird", [parrot])
	parrot.turns_taken = 2
	var command := EnemyMoves.choose(battle, parrot)
	equal([command.kind, command.id], ["repeat", "wild_call_seabird"], "then it repeats Ellie")


func test_old_faithfuls_waits_for_both_dogs() -> void:
	var battle := _battle({"champ": 3, "sophie": 3, "ellie": 3}, {"en_bandit_bruiser": 1})
	_ready_for(battle, "champ")
	var champ := battle.chooser()
	equal(battle.syncs_of(champ), PackedStringArray(["old_faithfuls"]), "what Champ knows")
	var mp := champ.mp
	check(battle.give(BattleCommand.make("sync", champ, [battle.enemies[0]], "old_faithfuls")), "he may begin")
	check(not battle.waiting_sync().is_empty() and battle.waiting_sync()["share"] < 1.0, "Sophie is slower")
	var events: Array[BattleEvent] = []
	for i: int in 400:
		events.append_array(battle.tick(0.1))
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
		if not _of(events, "act").filter(func(one: BattleEvent) -> bool: return one.note == "sync").is_empty():
			break
	var blows := _of(events, "damage").filter(func(one: BattleEvent) -> bool: return one.target == battle.enemies[0])
	equal(blows.size(), 2, "one blow from each")
	check(battle.enemies[0].is_down() or battle.enemies[0].has_status("guard_break"), "guard_break")
	equal(champ.mp, mp - 2, "a quarter of his 10 MP")
	equal(champ.atb, 0.0, "his turn is spent")


func test_a_sync_is_called_off_when_a_partner_falls() -> void:
	var battle := _battle({"champ": 3, "sophie": 3}, {"en_bandit_bruiser": 1})
	_ready_for(battle, "champ")
	battle.give(BattleCommand.make("sync", battle.chooser(), [battle.enemies[0]], "old_faithfuls"))
	battle.party[1].hp = 1
	battle.strike_for_boss(battle.enemies[0], [battle.party[1]], 300, "one_enemy", [])
	check(battle.waiting_sync().is_empty(), "nobody waits any more")
	equal(battle.chooser(), battle.party[0], "Champ chooses again")


func test_the_magpie_falls_with_its_awning() -> void:
	var battle := _battle({"champ": 5, "sophie": 5, "ellie": 5, "caelen": 5}, {"miniboss_magpie": 1})
	equal(battle.enemies.size(), 4, "a bird and three awnings")
	var marked := battle.enemies.filter(func(one: Fighter) -> bool: return one.look == "marked")
	equal(marked.size(), 1, "it shows where it will land")
	marked[0].hp = 1
	battle.enemies[0].atb = 90.0
	var events := _use(battle, "champ", "attack", "", [marked[0]])
	equal(marked[0].look, "torn", "the awning")
	equal(battle.enemies[0].atb, 0.0, "it loses its turn")
	equal(_of(events, "hop").size(), 1, "and falls")


func test_tessa_joins_in_the_second_round() -> void:
	var battle := _battle({"champ": 5, "sophie": 5, "ellie": 5, "caelen": 5}, {"miniboss_magpie": 1})
	for i: int in 600:
		battle.tick(0.1)
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
		if battle.enemies[0].turns_taken == 1:
			break
	equal(battle.party[-1].id, "tessa", "she is here after its first turn")
	equal(battle.party.size(), 5, "beside the four")


func test_the_hook_holds_until_150_damage() -> void:
	var battle := _battle({"ellie": 9, "sophie": 9, "caelen": 9, "corin": 9}, {"boss_crane_colossus": 1})
	var hook := battle.enemies[1]
	for i: int in 3000:
		battle.tick(0.1)
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))
		if hook.look == "hold":
			break
	var held := battle.party.filter(func(one: Fighter) -> bool: return one.held_by == hook)
	equal(held.size(), 1, "somebody hangs there")
	equal(hook.hp, 150, "what it takes to free them")
	hook.hp = 1
	var other := battle.party.filter(func(one: Fighter) -> bool: return one.held_by == null and not one.is_down())
	_use(battle, other[0].id, "attack", "", [hook])
	check(battle.party.all(func(one: Fighter) -> bool: return one.held_by == null), "free again")


func test_cargo_counts_down_and_the_rivals_get_their_chance() -> void:
	var battle := _battle({"ellie": 9, "sophie": 9, "caelen": 9, "corin": 9}, {"boss_crane_colossus": 1})
	var crane := battle.enemies[0]
	crane.hp = roundi(crane.stats["max_hp"] * 0.6) + 1
	equal(battle.boss_count(), 0, "nothing to count in phase 1")
	battle.strike_for_boss(battle.party[1], [crane], 100, "one_enemy", [])
	equal([battle.boss_count(), battle.boss_look()], [3, 1], "phase 2")
	check(battle.enemies[1].is_down(), "the hook is out of the way")
	check(not battle.syncs_of(battle.party[2]).has("harbor_rivals"), "at level 9 they do not know it yet")
	var armor: int = crane.stats["defense"]
	crane.hp = roundi(crane.stats["max_hp"] * 0.25) + 1
	battle.strike_for_boss(battle.party[1], [crane], 100, "one_enemy", [])
	equal(battle.boss_look(), 2, "phase 3")
	equal(crane.stats["defense"], armor / 2, "half of its defense")
	check(battle.syncs_of(battle.party[2]).has("harbor_rivals"), "Caelen and Corin")


func _battle(who: Dictionary, foes: Dictionary, rng_seed: int = 5) -> Battle:
	var members: Array[PartyMember] = []
	for id: String in who:
		members.append(PartyMember.create(id, who[id]))
	var groups: Array[EnemyGroup] = []
	for id: String in foes:
		var group := EnemyGroup.new()
		group.enemy = id
		group.count = foes[id]
		groups.append(group)
	return Battle.create(members, groups, _bag, func(flag: String) -> bool: return flag == SeaSyncs.TAUGHT, rng_seed)


## Makes it somebody's turn at once.
func _ready_for(battle: Battle, id: String) -> void:
	for i: int in 200:
		for one: Fighter in battle.everyone():
			if one.id == id:
				one.atb = 99.9
			elif one.atb > 60.0:
				one.atb = 0.0
		battle.tick(0.02)
		if battle.chooser() != null and battle.chooser().id == id:
			return
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))


func _use(battle: Battle, id: String, kind: String, what: String = "", on: Array[Fighter] = []) -> Array[BattleEvent]:
	_ready_for(battle, id)
	var command := BattleCommand.make(kind, battle.chooser(), on, what)
	equal(battle.problem_with(command), "", "%s can use %s" % [id, what if what != "" else kind])
	battle.give(command)
	for i: int in 200:
		var events := battle.tick(0.02)
		if events.any(func(one: BattleEvent) -> bool: return one.kind == "act" and one.who == command.who):
			return events
	return []


func _of(events: Array[BattleEvent], kind: String) -> Array[BattleEvent]:
	return events.filter(func(one: BattleEvent) -> bool: return one.kind == kind)
