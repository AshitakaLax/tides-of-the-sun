class_name SimpleStrategy
extends RefCounted
## Plays a battle the way a sensible beginner would, following the "AI default" line of each
## character document. Used by the simulator and the scripted player.

const STEP: float = 0.1
const MOST_SECONDS: float = 900.0


## Plays to the end and returns the seconds it took. The result is in `battle.result`.
## With `heeds`, whoever a boss points at defends.
static func play(battle: Battle, heeds: bool = false) -> float:
	var seconds := 0.0
	while battle.result == "" and seconds < MOST_SECONDS:
		var who := battle.chooser()
		if who != null:
			var command := choose(battle, who)
			if heeds and battle.boss_aim() == who and command.id != "tide_mend":
				command = BattleCommand.make("defend", who)
			assert(battle.problem_with(command) == "", "%s: %s" % [who.id, battle.problem_with(command)])
			battle.give(command)
		battle.tick(STEP)
		seconds += STEP
	return seconds


static func choose(battle: Battle, who: Fighter) -> BattleCommand:
	var friends := battle.standing(battle.party)
	var weakest := _lowest(friends)
	var foes := battle.standing(battle.enemies)
	var down := battle.party.filter(func(one: Fighter) -> bool: return one.is_down())
	if not down.is_empty() and battle.items.get("it_sun_pepper", 0) > 0:
		return BattleCommand.make("item", who, [down[0]], "it_sun_pepper")
	if weakest.hp_percent() < 50.0:
		if _can(battle, who, "tide_mend"):
			return BattleCommand.make("ability", who, [weakest], "tide_mend")
		if weakest.hp_percent() < 35.0 and not _healer_is_ready(battle, who):
			for item: String in ["it_mango", "it_pumpkin_loaf", "it_golden_mango"]:
				if battle.items.get(item, 0) > 0:
					return BattleCommand.make("item", who, [weakest], item)
	var target := _lowest(foes)
	match who.id:
		"ellie":
			if _can(battle, who, "wild_call_seabird") and who.mp >= 8 and not target.resists.has("wind"):
				return BattleCommand.make("ability", who, [target], "wild_call_seabird")
		"champ":
			var fastest := foes.reduce(func(a: Fighter, b: Fighter) -> Fighter: return b if b.speed() > a.speed() else a) as Fighter
			if _can(battle, who, "ankle_nip") and not fastest.has_status("slow"):
				return BattleCommand.make("ability", who, [fastest], "ankle_nip")
		"sophie":
			var toughest := foes.reduce(func(a: Fighter, b: Fighter) -> Fighter: return b if b.hp > a.hp else a) as Fighter
			if _can(battle, who, "bone_cracker") and toughest.has_status("guard_break"):
				return BattleCommand.make("ability", who, [toughest], "bone_cracker")
			if _can(battle, who, "power_slam") and not toughest.has_status("guard_break"):
				return BattleCommand.make("ability", who, [toughest], "power_slam")
		"caelen":
			if _can(battle, who, "brace") and who.bracing == 0 and weakest.hp_percent() < 60.0:
				return BattleCommand.make("ability", who, [], "brace")
	return BattleCommand.make("attack", who, [target])


static func _can(battle: Battle, who: Fighter, ability: String) -> bool:
	return (who.abilities.has(ability) and who.mp >= Content.ability(ability).mp and not who.has_status("bound")
			and battle.result == "")


static func _healer_is_ready(battle: Battle, who: Fighter) -> bool:
	return battle.party.any(func(one: Fighter) -> bool:
		return one != who and not one.is_down() and one.atb > 60.0 and _can(battle, one, "tide_mend"))


static func _lowest(from: Array[Fighter]) -> Fighter:
	return from.reduce(func(a: Fighter, b: Fighter) -> Fighter: return b if b.hp_percent() < a.hp_percent() else a)
