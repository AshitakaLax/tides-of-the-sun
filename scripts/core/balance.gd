class_name Balance
extends RefCounted
## Every formula and tuning constant. Sources: story/characters/00_character_standard.md
## sections 3 and 5, story/islands/progression.md section 2, story/story_canon.md 3.2.

const LEVEL_CAP: int = 50
const BASIC_ATTACK_POWER: int = 100
## How fast ATB bars fill. At this value a speed of 10 fills a bar in 4 seconds.
const ATB_RATE: float = 2.5
const ATB_FULL: float = 100.0
const HOPE_MAX: int = 100
const HOPE_PER_FIRST_VOICE: int = 10


## stat(level) = base + floor(growth * (level - 1))
static func stat_at_level(base: float, growth: float, level: int) -> int:
	return int(base) + floori(growth * (level - 1) + 0.0001)


static func character_stat(who: CharacterDef, stat: String, level: int) -> int:
	return stat_at_level(who.base_stats.value(stat), who.growth.value(stat), level)


## damage = attack_stat * power / 100 * 100 / (100 + guard_stat)
static func damage(attack_stat: int, power: int, guard_stat: int) -> int:
	return maxi(1, roundi(attack_stat * power / 100.0 * 100.0 / (100.0 + guard_stat)))


## healing = magic * power / 100 * 2
static func healing(magic: int, power: int) -> int:
	return roundi(magic * power / 100.0 * 2.0)


## XP needed to go from `level` to the next one.
static func xp_to_next(level: int) -> int:
	return 6 * level * level + 14 * level


## A side quest gives half of the XP needed at its recommended level.
static func quest_xp(recommended_level: int) -> int:
	return floori(xp_to_next(recommended_level) / 2.0)


## A main story beat gives a quarter of the XP needed at the current level.
static func beat_xp(level: int) -> int:
	return floori(xp_to_next(level) / 4.0)


## Adds XP to a member and returns [new level, XP left over].
static func gain_xp(level: int, xp: int, gained: int) -> PackedInt32Array:
	xp += gained
	while level < LEVEL_CAP and xp >= xp_to_next(level):
		xp -= xp_to_next(level)
		level += 1
	if level >= LEVEL_CAP:
		xp = 0
	return PackedInt32Array([level, xp])


## Percent of the bar gained in `delta` seconds.
static func atb_gain(speed: float, delta: float) -> float:
	return speed * ATB_RATE * delta


## The Set meter in b28 starts at 50 - (hope - 50) / 2 percent.
static func set_meter_start(hope: int) -> float:
	return 50.0 - (hope - 50) / 2.0


static func ending(hope: int, echoes_done: bool) -> String:
	if hope >= 90 or echoes_done:
		return "ending_brightest_tide"
	if hope >= 70:
		return "ending_bright_tide"
	return "ending_open_tide"
