extends BattleCase
## The rules that came with the Starlight Shoals: what everybody learns there, its enemies, the Gloam Ray and
## the first meeting with Varek.


func test_warm_rain_and_what_it_cannot_wash_off() -> void:
	var battle := _battle({"ellie": 30, "levi": 30}, {"en_coral_golem": 1})
	battle.party[1].statuses = {"slow": 3, "blind": 3, "bound": 3}
	_use(battle, "ellie", "ability", "cleansing_rain", [])
	equal(battle.party[1].statuses.keys(), ["bound"], "only bound is left")


func test_an_avalanche_goes_through_shields() -> void:
	var battle := _battle({"sophie": 30}, {"en_coral_golem": 1})
	battle.enemies[0].shield = 9999
	var events := _use(battle, "sophie", "ability", "avalanche_slam", [battle.enemies[0]])
	equal(_of(events, "shield_gone").size(), 1, "the shield is gone first")
	check(battle.enemies[0].hp < battle.enemies[0].stats["max_hp"], "and then she lands")


func test_a_dawn_for_everybody() -> void:
	var battle := _battle({"caelen": 30, "tessa": 30, "ellie": 30}, {"en_coral_golem": 1})
	_use(battle, "caelen", "ability", "dawn_ward", [])
	for one: Fighter in battle.party:
		check(one.shield > 0 and one.has_status("regen"), one.id + " is shielded and mends")
		one.hp = 10
	_use(battle, "tessa", "ability", "ribbon_parade", [])
	for one: Fighter in battle.party:
		check(one.hp > 10 and one.has_status("haste"), one.id + " is better and in a hurry")


func test_a_vow_is_kept() -> void:
	var battle := _battle({"levi": 30, "ellie": 30}, {"en_coral_golem": 1})
	var ellie := battle.party[1]
	_use(battle, "levi", "ability", "princes_vow", [ellie])
	var events: Array[BattleEvent] = []
	battle._hurt(battle.enemies[0], ellie, 9999, "", events)
	equal([ellie.hp, _of(events, "vow").size()], [1, 1], "she stays")
	for turn: int in 3:
		_use(battle, "ellie", "defend")
	battle._hurt(battle.enemies[0], ellie, 9999, "", events)
	check(ellie.is_down(), "after three turns the vow is over")


func test_a_borrowed_minute_gives_back_what_was() -> void:
	var battle := _battle({"jen": 30, "levi": 30}, {"en_coral_golem": 1})
	var levi := battle.party[1]
	var full := levi.hp
	_use(battle, "levi", "defend")
	levi.hp = 40
	_use(battle, "jen", "ability", "borrowed_minute", [levi])
	equal(levi.hp, full, "as before the blow")
	levi.hp = full
	var events := _use(battle, "jen", "ability", "borrowed_minute", [levi])
	equal(_of(events, "no_effect").size(), 1, "nobody gets less than they have")


func test_a_mirage_wastes_a_blow() -> void:
	var battle := _battle({"ellie": 28, "caelen": 28}, {"en_mirage_jelly": 1})
	var jelly := battle.enemies[0]
	var events: Array[BattleEvent] = []
	battle._use_move(jelly, EnemyMoves.TABLE["en_mirage_jelly"], [], events)
	equal([battle.enemies.size(), _of(events, "mirage")[0].amount], [3, 2], "two false ones")
	var copy := battle.enemies[1]
	_use(battle, "ellie", "attack", "", [copy])
	check(copy.is_down() and jelly.hp == jelly.stats["max_hp"], "a blow at nothing")
	equal(battle.result, "", "nobody has won yet")
	events = []
	battle._hurt(battle.party[0], jelly, 9999, "", events)
	battle._check_end(events)
	equal(battle.result, "won", "without its owner the other one is gone as well")
	equal(battle.finish(Party.new())["xp"], Content.enemy("en_mirage_jelly").xp, "and only one leaves something")


func test_a_blow_for_everybody_clears_the_mirages() -> void:
	var battle := _battle({"kate": 28}, {"en_mirage_jelly": 1})
	battle._use_move(battle.enemies[0], EnemyMoves.TABLE["en_mirage_jelly"], [], [])
	_use(battle, "kate", "ability", "dino_call_pteranodon", [])
	equal(battle.standing(battle.enemies).size(), 1, "only the real one is left")
	check(battle.enemies[0].hp < battle.enemies[0].stats["max_hp"], "and it felt the wind")


func test_refracted_light_comes_back() -> void:
	var battle := _battle({"jen": 28, "caelen": 28}, {"en_prism_shark": 1})
	var shark := battle.enemies[0]
	shark.refracts = true
	_use(battle, "jen", "ability", "light_lance", [shark])
	var jen := battle.party[0]
	check(jen.hp < jen.stats["max_hp"] and shark.hp == shark.stats["max_hp"], "the lance turned round")
	check(not shark.refracts, "once")
	_use(battle, "jen", "ability", "light_lance", [shark])
	check(shark.hp < shark.stats["max_hp"], "the next one arrives")


func test_the_shadow_comes_before_the_blow() -> void:
	var battle := _ray()
	var ray := battle.enemies[0]
	var said := {}
	var marked_at := 0
	for i: int in 3000:
		for event: BattleEvent in _pass(battle):
			if event.kind == "phase" and event.id == "shadow_falls" and marked_at == 0:
				marked_at = ray.turns_taken
				said["on"] = event.target
			elif event.kind == "act" and event.id == "strike" and not said.has("struck"):
				said["struck"] = event.target
				said["later"] = ray.turns_taken - marked_at
		if said.has("struck"):
			break
	equal(said.get("struck"), said.get("on"), "whoever stood in the shadow")
	equal(said.get("later"), 2, "two turns later")


func test_light_brings_the_light_back() -> void:
	var battle := _ray()
	_hurt_to(battle, 55)
	var script := battle._boss as GloamRay
	check(script.dark, "the lights are out")
	equal(battle.boss_look(), GloamRay.DARK, "only its edges are seen")
	var missed := 0
	for i: int in 200:
		var events: Array[BattleEvent] = []
		battle._strike(battle.party[0], battle.enemies[0], "strength", 1, "physical", events)
		missed += _of(events, "miss").size()
	check(missed > 50 and missed < 110, "four of ten blows miss: %d of 200" % missed)
	_use(battle, "caelen", "ability", "ward_of_light", [battle.party[0]])
	check(not script.dark, "any light will do")
	for i: int in 3000:
		_pass(battle)
		if script.dark:
			break
	check(script.dark, "it puts them out again")


func test_inside_it_cannot_move_any_more() -> void:
	var battle := _ray()
	_hurt_to(battle, 24)
	equal([battle.boss_look(), battle.boss_aim()], [GloamRay.INSIDE, null], "it has broken in")
	var gusts := 0
	for i: int in 600:
		for event: BattleEvent in _pass(battle):
			if event.kind == "act" and event.who.is_boss:
				equal(event.id, "gust", "nothing but wind")
				gusts += 1
	check(gusts >= 3, "every turn")


func test_varek_stops_after_three_rounds() -> void:
	bag.add("it_mango", 3)
	var battle := _battle({"ellie": 29, "caelen": 29, "levi": 29, "jen": 29}, {"scripted_varek_first_meeting": 1})
	battle.safe = true
	var done := PackedStringArray()
	var bound := false
	var dragged: Fighter
	for i: int in 5000:
		for event: BattleEvent in battle.tick(0.05):
			if event.kind == "act" and event.who.is_enemy:
				done.append(event.id)
				if event.id == "null_decree":
					bound = battle.party.all(func(one: Fighter) -> bool: return one.has_status("bound") and one.atb == 0.0)
			elif event.kind == "drag":
				dragged = event.target
		var who := battle.chooser()
		if who != null:
			battle.give(BattleCommand.make("item", who, [who], "it_mango") if battle.items["it_mango"] > 0 and who.id == "levi" else BattleCommand.make("attack", who, [battle.enemies[0]]))
		if battle.result != "":
			break
	equal(done, PackedStringArray(["waits", "null_decree", "harpoon_drag"]), "three rounds")
	check(bound, "nobody can use what they have learned, and every bar is empty")
	equal(dragged.id, "caelen", "Caelen has stepped in front")
	equal(battle.result, "over", "nobody has won, nobody has lost")
	check(battle.enemies[0].hp > 0 and battle.party.all(func(one: Fighter) -> bool: return one.hp > 0), "everybody stands")
	equal(battle.finish(Party.new())["xp"], 0, "it brings nothing")
	equal(bag.count_of("it_mango"), 3, "and costs nothing")


func test_everybody_gets_turns_before_he_stops() -> void:
	var battle := _battle({"ellie": 29, "caelen": 29, "levi": 29, "jen": 29}, {"scripted_varek_first_meeting": 1})
	battle.safe = true
	for i: int in 5000:
		_pass(battle)
		if battle.result != "":
			break
	for one: Fighter in battle.party:
		check(one.turns_taken >= 2, "%s had %d turns" % [one.id, one.turns_taken])


func _ray() -> Battle:
	var battle := _battle({"ellie": 30, "caelen": 30, "levi": 30, "jen": 30}, {"boss_gloam_ray": 1})
	for one: Fighter in battle.party:
		one.stats["max_hp"] = 99999
		one.hp = 99999
	return battle


func _hurt_to(battle: Battle, percent: int) -> void:
	var boss := battle.enemies[0]
	battle._hurt(battle.party[0], boss, boss.hp - boss.stats["max_hp"] * percent / 100, "", [])


func _pass(battle: Battle) -> Array[BattleEvent]:
	var events := battle.tick(0.1)
	if battle.chooser() != null:
		battle.give(BattleCommand.make("defend", battle.chooser()))
	return events
