extends TestCase


func test_stats_grow_by_the_standard_formula() -> void:
	var ellie := Content.character("ellie")
	equal(Balance.character_stat(ellie, "max_hp", 1), 52, "Ellie's HP at level 1")
	equal(Balance.character_stat(ellie, "max_hp", 2), 61, "Ellie's HP at level 2, 9.5 rounded down")
	equal(Balance.character_stat(ellie, "max_hp", 3), 71, "Ellie's HP at level 3")
	equal(Balance.character_stat(ellie, "magic", 11), 36, "Ellie's magic at level 11")


func test_damage_and_healing() -> void:
	equal(Balance.damage(13, 100, 0), 13, "a basic attack against no defense")
	equal(Balance.damage(20, 150, 100), 15, "defense 100 halves damage")
	equal(Balance.damage(1, 50, 500), 1, "damage is never below 1")
	equal(Balance.healing(13, 120), 31, "Tide Mend at magic 13")


func test_experience() -> void:
	equal(Balance.xp_to_next(1), 20, "level 1 to 2")
	equal(Balance.xp_to_next(10), 740, "level 10 to 11")
	equal(Balance.gain_xp(1, 0, 19), PackedInt32Array([1, 19]), "one point short")
	equal(Balance.gain_xp(1, 0, 20), PackedInt32Array([2, 0]), "exactly enough")
	equal(Balance.gain_xp(1, 0, 20 + 52 + 5), PackedInt32Array([3, 5]), "two levels at once")
	equal(Balance.gain_xp(49, 0, 1_000_000), PackedInt32Array([50, 0]), "the cap")
	equal(Balance.quest_xp(4), 76, "half of level 4's need")
	equal(Balance.beat_xp(4), 38, "a quarter of level 4's need")


func test_atb_fills_in_step_with_speed() -> void:
	near(Balance.atb_gain(10.0, 4.0), Balance.ATB_FULL, "speed 10 fills a bar in 4 seconds")
	near(Balance.atb_gain(20.0, 1.0), 2.0 * Balance.atb_gain(10.0, 1.0), "double speed")


func test_set_meter_and_endings() -> void:
	near(Balance.set_meter_start(50), 50.0, "no side quests")
	near(Balance.set_meter_start(100), 25.0, "every side quest")
	equal(Balance.ending(50, false), "ending_open_tide", "hope 50")
	equal(Balance.ending(69, false), "ending_open_tide", "hope 69")
	equal(Balance.ending(70, false), "ending_bright_tide", "hope 70")
	equal(Balance.ending(90, false), "ending_brightest_tide", "hope 90")
	equal(Balance.ending(56, true), "ending_brightest_tide", "Echoes at a low score")
