class_name Fighter
extends RefCounted
## One side's member during a battle. It copies what it needs, so a battle can be thrown away
## and started again.

var id: String
var display_name: String
var is_enemy: bool = false
var is_boss: bool = false
var level: int = 1
var hp: int = 0
var mp: int = 0
var stats: Dictionary[String, int] = {}
var weak_to: PackedStringArray = []
var resists: PackedStringArray = []
var immune: PackedStringArray = []
## Element to percent of damage removed by gear.
var wards: Dictionary[String, int] = {}
var evasion: int = 0
var healing_bonus: int = 0
var mp_regen: int = 0
var attack_element: String = "physical"
var abilities: PackedStringArray = []

var atb: float = 0.0
## Status to the number of the bearer's own turns it still lasts.
var statuses: Dictionary[String, int] = {}
## Damage that will be soaked up before HP is lost.
var shield: int = 0
var defending: bool = false
## Percent of physical damage the party is spared until this fighter's next turn.
var bracing: int = 0
var covered_this_round: bool = false
## Marks taken from the party. They come back when the thief is beaten.
var stolen: int = 0
var turns_taken: int = 0

var member: PartyMember
var enemy: EnemyDef


static func from_member(who: PartyMember, has_flag: Callable) -> Fighter:
	var one := Fighter.new()
	one.member = who
	one.id = who.id
	one.display_name = who.def().display_name
	one.level = who.level
	one.hp = who.hp
	one.mp = who.mp
	for stat_name: String in StatBlock.NAMES:
		one.stats[stat_name] = who.stat(stat_name)
	one.weak_to = who.def().weak_to
	one.resists = who.def().resists
	one.abilities = who.abilities(has_flag)
	for piece: GearDef in who.worn():
		one.immune.append_array(piece.immune)
		one.evasion += piece.evasion
		one.healing_bonus += piece.healing
		one.mp_regen += piece.mp_regen
		for element: String in piece.resist:
			one.wards[element] = one.wards.get(element, 0) + piece.resist[element]
	for ability: String in one.abilities:
		one.evasion += AbilityEffects.of(ability).get("evasion", 0) as int
	return one


## `at_level` above 0 scales an enemy that a quest places at another level than its own.
static func from_enemy(def: EnemyDef, at_level: int = 0) -> Fighter:
	var one := Fighter.new()
	one.enemy = def
	one.is_enemy = true
	one.is_boss = def.role == "boss"
	one.id = def.id
	one.display_name = def.display_name
	one.level = at_level if at_level > 0 else def.level
	var scale := Balance.enemy_scale(def.level, one.level)
	for stat_name: String in StatBlock.NAMES:
		if stat_name != "max_mp":
			one.stats[stat_name] = roundi(int(def.get(stat_name)) * (scale if stat_name != "speed" else 1.0))
	one.stats["max_mp"] = 0
	one.hp = one.stats["max_hp"]
	one.weak_to = def.weak_to
	one.resists = def.resists
	one.attack_element = def.attack_element
	return one


func is_down() -> bool:
	return hp <= 0


func has_status(status: String) -> bool:
	return statuses.has(status)


func hp_percent() -> float:
	return 100.0 * hp / stats["max_hp"]


func speed() -> float:
	var value := float(stats["speed"])
	if has_status("slow"):
		value *= Balance.SLOW
	if has_status("haste"):
		value *= Balance.HASTE
	if is_boss:
		value *= Balance.BOSS_PACE
	return value


func guard(stat_name: String) -> int:
	var value := stats[stat_name]
	return roundi(value * Balance.GUARD_BREAK) if stat_name == "defense" and has_status("guard_break") else value
