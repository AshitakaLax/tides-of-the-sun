extends TestCase


func test_members_do_not_share_state() -> void:
	var a := PartyMember.create("ellie", 1)
	var b := PartyMember.create("ellie", 1)
	a.hp = 5
	a.gear.erase("armor")
	equal(b.hp, 52, "the other Ellie's HP")
	check(b.gear.has("armor"), "the other Ellie's tunic")


func test_gear_changes_stats() -> void:
	var ellie := PartyMember.create("ellie", 1)
	equal(ellie.stat("magic"), 17, "13 and the Lantern Branch's 4")
	equal(ellie.stat("defense"), 10, "7 and the Cove Tunic's 3")
	var bag := Bag.new()
	bag.add("shell_charm")
	bag.add("copper_band")
	bag.add("ironwood_collar")
	check(not bag.equip(ellie, "ironwood_collar"), "the collar is Sophie's alone")
	check(bag.equip(ellie, "shell_charm"), "an accessory")
	equal(ellie.stat("magic"), 19, "with the Shell-Charm")
	check(bag.equip(ellie, "copper_band"), "another accessory")
	equal(ellie.stat("magic"), 17, "without the charm")
	equal(bag.count_of("shell_charm"), 1, "the charm went back into the bag")
	equal(bag.count_of("copper_band"), 0, "the band left it")


func test_gear_that_does_not_fit_is_refused() -> void:
	var ellie := PartyMember.create("ellie", 1)
	var bag := Bag.new()
	bag.add("brass_fangs")
	bag.add("riveted_mail")
	for id: String in ["brass_fangs", "riveted_mail", "coral_crook"]:
		check(not bag.equip(ellie, id), id)
	equal(ellie.gear["weapon"], "lantern_branch", "Ellie keeps her staff")
	equal(bag.count_of("brass_fangs"), 1, "nothing was lost")


## Everyone who starts with a piece must be allowed to wear it.
func test_starting_gear_fits_its_owner() -> void:
	for id: String in Content.ids("characters"):
		if Content.character(id).kind == "party" or not Content.character(id).starting_gear.is_empty():
			var member := PartyMember.create(id, 1)
			for piece: GearDef in member.worn():
				check(member.can_wear(piece), "%s wears %s" % [id, piece.id])


func test_taking_off_health_gear_lowers_hp() -> void:
	var champ := PartyMember.create("champ", 1)
	var bag := Bag.new()
	bag.add("copper_band")
	bag.equip(champ, "copper_band")
	equal(champ.hp, 62, "wearing it does not heal")
	champ.restore()
	equal(champ.hp, 87, "62 and 25")
	bag.unequip(champ, "accessory")
	equal(champ.hp, 62, "HP is never above the maximum")


func test_a_hammock_is_worth_less_than_a_bed() -> void:
	var party := Party.new()
	party.join("ellie")
	party.join("champ")
	var ellie := party.member("ellie")
	var champ := party.member("champ")
	ellie.hp = 1
	ellie.mp = 0
	var full := champ.hp
	party.restore(80)
	equal(ellie.hp, ceili(ellie.stat("max_hp") * 0.8), "HP after the hammock")
	equal(ellie.mp, ceili(ellie.stat("max_mp") * 0.8), "MP after the hammock")
	equal(champ.hp, full, "whoever feels well keeps feeling well")


func test_bag_counts() -> void:
	var bag := Bag.new()
	equal(bag.add("it_mango", 98), 98, "98 mangoes")
	equal(bag.add("it_mango", 5), 1, "one more fits")
	check(not bag.remove("it_mango", 100), "there are not 100")
	check(bag.remove("it_mango", 99), "all of them")
	equal(bag.items.has("it_mango"), false, "an empty shelf is gone")
	equal(bag.add("tide_compass"), 1, "a key item")
	equal(bag.add("tide_compass"), 0, "only once")
	bag.earn(50)
	check(not bag.pay(51), "too expensive")
	check(bag.pay(50), "exactly enough")
	equal(bag.marks, 0, "marks left")


func test_items_outside_battle() -> void:
	var bag := Bag.new()
	var ellie := PartyMember.create("ellie", 1)
	bag.add("it_mango", 2)
	bag.add("it_sun_pepper")
	check(not bag.use("it_mango", [ellie]), "Ellie is not hurt")
	equal(bag.count_of("it_mango"), 2, "so nothing is spent")
	ellie.hp = 1
	check(bag.use("it_mango", [ellie]), "now it helps")
	equal(ellie.hp, 52, "healing stops at the maximum")
	check(not bag.use("it_sun_pepper", [ellie]), "nobody has fallen")
	ellie.hp = 0
	check(not bag.use("it_mango", [ellie]), "a mango revives nobody")
	check(bag.use("it_sun_pepper", [ellie]), "a pepper does")
	equal(ellie.hp, 15, "30% of 52")


func test_levels() -> void:
	var ellie := PartyMember.create("ellie", 1)
	ellie.hp = 10
	equal(ellie.gain_xp(20 + 52), 2, "two levels")
	equal([ellie.level, ellie.xp, ellie.hp], [3, 0, 29], "HP rises by 71 - 52")
	var never := func(_flag: String) -> bool: return false
	equal(ellie.abilities(never), PackedStringArray(["wild_call_seabird", "tide_mend"]), "abilities at level 3")
	ellie.hp = 0
	ellie.gain_xp(200)
	check(ellie.is_down(), "a level does not revive")


func test_abilities_from_quests_and_beats() -> void:
	var kate := PartyMember.create("kate", 12)
	check(not kate.abilities(func(_f: String) -> bool: return false).has("bring_him_home"), "before b23")
	check(kate.abilities(func(_f: String) -> bool: return true).has("bring_him_home"), "after b23")
	var bag := Bag.new()
	bag.add("caldera_heartstone")
	bag.equip(kate, "caldera_heartstone")
	check(kate.abilities(func(_f: String) -> bool: return false).has("caldera_shockwave"), "taught by the stone")


func test_joining() -> void:
	var party := Party.new()
	for id: String in ["ellie", "champ", "sophie"]:
		party.join(id)
	equal(party.join("caelen").level, 2, "Caelen never joins below level 2")
	for one: PartyMember in party.members:
		one.level = 9
	equal(party.join("tessa").level, 9, "Tessa joins at the average")
	equal(party.active().size(), 4, "four are active")
	equal(party.bench().size(), 1, "one waits")
	party.gain_xp(Balance.xp_to_next(9))
	equal(party.member("tessa").level, 10, "the bench gets full XP")


func test_two_teams() -> void:
	var party := _seven()
	party.swap(0, 5)
	var order := _names(party.members)
	party.split(PackedStringArray(["ellie", "sophie", "corin", "champ"]))
	equal(_names(party.walkers()), PackedStringArray(["ellie", "corin", "champ", "sophie"]), "Ellie leads her team")
	equal(_names(party.others()), PackedStringArray(["caelen", "tessa", "kate"]), "the others wait")
	check(party.bench().is_empty(), "nobody rests while there are two teams")
	check(party.is_here("corin") and not party.is_here("kate"), "Kate is elsewhere")
	party.call_up("kate")
	check(not party.is_here("kate"), "nobody can call somebody over from the other team")
	party.change_team()
	equal(_names(party.walkers()), PackedStringArray(["kate", "caelen", "tessa"]), "Kate leads the other one")
	equal(party.active().size(), 3, "three fight")
	party.gain_xp(Balance.xp_to_next(party.member("ellie").level))
	check(party.member("ellie").level > 12, "both teams learn from a battle")
	party.unite()
	equal(_names(party.members), order, "everybody stands where they stood before")
	equal(party.active().size(), 4, "four fight again")


func test_two_teams_in_a_save() -> void:
	var party := _seven()
	party.split(PackedStringArray(["ellie", "champ", "sophie"]))
	party.change_team()
	var again := Party.from_save(party.to_save())
	check(again.split_from_save(party.split_to_save()), "the split can be read")
	equal(_names(again.active()), _names(party.active()), "the same team is led")
	again.unite()
	party.unite()
	equal(_names(again.members), _names(party.members), "and the old order is known")
	equal(party.split_to_save(), {}, "nothing to save while everybody is together")
	for broken: Dictionary in [{"team": 0, "before": []}, {"team": 7, "before": []}, {"team": 3}]:
		check(not again.split_from_save(broken), "refused: %s" % broken)


func _seven() -> Party:
	var party := Party.new()
	for id: String in ["ellie", "champ", "sophie", "caelen", "tessa", "corin", "kate"]:
		party.join(id)
		party.member(id).level = 12
	return party


func _names(who: Array[PartyMember]) -> PackedStringArray:
	return PackedStringArray(who.map(func(one: PartyMember) -> String: return one.id))
