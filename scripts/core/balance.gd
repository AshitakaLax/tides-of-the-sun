class_name Balance
extends RefCounted
## Every formula and tuning constant. Sources: story/characters/00_character_standard.md
## sections 3 and 5, story/islands/progression.md section 2, story/story_canon.md 3.2.

const LEVEL_CAP: int = 50
const BASIC_ATTACK_POWER: int = 100
## How fast ATB bars fill. At this value a speed of 10 fills a bar in 4 seconds.
const ATB_RATE: float = 2.5
const ATB_FULL: float = 100.0
## The documents name the statuses but give no strengths. These are first values for tuning.
const WEAK: float = 1.5
const RESISTED: float = 0.5
const SPREAD: float = 0.1
const DEFENDING: float = 0.5
const SLOW: float = 0.6
const HASTE: float = 1.5
const GUARD_BREAK: float = 0.5
const REGEN_PERCENT: int = 8
const BLIND_MISS_PERCENT: int = 50
const STATUS_TURNS: int = 3
## Bosses shrug off half of the statuses that would cost them a turn.
const BOSS_STATUS_CHANCE: float = 0.5
## A boss stands alone against four, so its bar fills faster than its speed says.
const BOSS_PACE: float = 1.4
## Percent of blows that a kind of enemy dodges. The documents call some enemies swift and give Corin a
## feint that lowers evasion, but they write no evasion down.
const ROLE_EVASION: Dictionary[String, int] = {"swift": 10}
## What the winner of the Great Canopy Race saves in every shop of Port Brass.
const DISCOUNT_PERCENT: int = 15
## How often a thief gets away with what it took.
const FLEE_PERCENT: int = 60
## Seconds between an enemy deciding and striking. Brindle Dash can slip in before the blow.
const ENEMY_WINDUP: float = 0.5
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


## How much stronger an enemy is when a quest places it at another level than its own.
static func enemy_scale(own_level: int, new_level: int) -> float:
	return (new_level + 4.0) / (own_level + 4.0)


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


## 15% off, rounded down in the buyer's favor.
static func discounted(price: int) -> int:
	return price * (100 - DISCOUNT_PERCENT) / 100
