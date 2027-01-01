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
## Got away with what it took. It counts as beaten, but leaves neither XP nor marks.
var gone: bool = false
## What an ability changed for a while: its id to the number of the bearer's own turns left.
var boosts: Dictionary[String, int] = {}
## Percent that the next blow is stronger.
var next_blow: int = 0
## Whose blows this fighter takes, and for how many of their own turns.
var leans_for: Fighter
var lean_turns: int = 0
## A boss part that holds this fighter. Nobody can act in its grip.
var held_by: Fighter
## Something that belongs to a boss and can be aimed at, but need not be beaten.
var is_part: bool = false
## Whether a part has turns of its own.
var acts: bool = true
## Which row of its picture a part shows.
var look: String = "idle"
## Kate said hello, so it forgets its first turn.
var greeted: bool = false
## Fire or wind has hit it since its last turn: nothing grows back.
var withered: bool = false
## Ids of what it wears.
var worn: PackedStringArray = []
## Multiplies the speed: a boss in a hurry.
var pace: float = 1.0
## How fast the bar fills until the next turn, and after the action that is going on now.
var bar: float = 1.0
var next_bar: float = 1.0
## The next spell costs nothing.
var free_spell: bool = false
## Jen has read it: the player sees its HP and what it is weak to.
var known: bool = false
## A drone has scanned it: the next blow cannot miss.
var scanned: bool = false
## Who takes the next hit in its place.
var guarded_by: Fighter
## A boss has called it, to this place, counted from 1. It leaves when the boss falls.
var called: int = 0
## A mirage of this one. Whoever strikes it strikes nothing.
var copy_of: Fighter
## The next light spell goes back to whoever cast it.
var refracts: bool = false
## HP at the start of the battle and of each of its turns, the latest last.
var hp_log: PackedInt32Array = []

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
		one.worn.append(piece.id)
		one.immune.append_array(piece.immune)
		one.evasion += piece.evasion
		one.healing_bonus += piece.healing
		one.mp_regen += piece.mp_regen
		for element: String in piece.resist:
			one.wards[element] = one.wards.get(element, 0) + piece.resist[element]
	for ability: String in one.abilities:
		one.evasion += AbilityEffects.of(ability).get("evasion", 0) as int
		one.free_spell = one.free_spell or AbilityEffects.of(ability).has("free_first")
	one.hp_log.append(one.hp)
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
	one.evasion = Balance.ROLE_EVASION.get(def.role, 0)
	return one


## A part of a boss: a hook, an awning.
static func make_part(of: Fighter, name: String, most_hp: int, armor: int) -> Fighter:
	var one := Fighter.new()
	one.id = of.id + "_" + name
	one.display_name = TranslationServer.translate("battle.%s.%s" % [of.id, name])
	one.is_enemy = true
	one.is_part = true
	one.level = of.level
	one.stats = of.stats.duplicate()
	one.stats["max_hp"] = most_hp
	one.stats["defense"] = armor
	one.stats["resistance"] = armor
	one.hp = most_hp
	one.attack_element = of.attack_element
	return one


static func make_copy(of: Fighter) -> Fighter:
	var one := Fighter.new()
	for what: String in ["enemy", "id", "display_name", "is_enemy", "level", "hp", "stats", "weak_to", "resists", "attack_element"]:
		one.set(what, of.get(what))
	one.copy_of = of
	one.acts = false
	return one


func is_down() -> bool:
	return hp <= 0 or gone


func has_status(status: String) -> bool:
	return statuses.has(status)


## Percent added to a stat, or to evasion, by what others did for this fighter.
func boosted(what: String) -> int:
	var total := 0
	for ability: String in boosts:
		total += (AbilityEffects.of(ability)["boost"] as Dictionary).get(what, 0) as int
	return total


func is_immune(status: String) -> bool:
	return is_part or immune.has(status) or boosts.keys().any(func(ability: String) -> bool:
		return ((AbilityEffects.of(ability)["boost"] as Dictionary).get("immune", []) as Array).has(status))


## Percent of blows that miss.
func dodges() -> int:
	return evasion + boosted("evasion")


## Attack strength or magic as it is now.
func force(stat_name: String) -> int:
	var more := boosted(stat_name)
	for ability: String in abilities:
		var effect := AbilityEffects.of(ability)
		if effect.has("adds") and hp_percent() < effect["below"]:
			more += (effect["adds"] as Dictionary).get(stat_name, 0) as int
	return roundi(stats[stat_name] * (100 + more) / 100.0)


## The MP that an ability takes from this fighter now.
func cost(ability: AbilityDef) -> int:
	return 0 if free_spell else ability.mp


## Whether enemies who mean one person go for this one.
func draws() -> bool:
	return boosted("draws") > 0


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
	return value * pace * bar


func guard(stat_name: String) -> int:
	var value := stats[stat_name] * (100 + boosted(stat_name)) / 100.0
	return roundi(value * Balance.GUARD_BREAK if stat_name == "defense" and has_status("guard_break") else value)
