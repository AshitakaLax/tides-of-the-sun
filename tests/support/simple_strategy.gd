class_name SimpleStrategy
extends RefCounted
## Plays a battle the way a sensible beginner would, following the "AI default" line of each
## character document. Used by the simulator and the scripted player.

const STEP: float = 0.1
const MOST_SECONDS: float = 900.0
## MP that whoever can strip the Idol's vines keeps for them.
const VINES_AND_A_CURE: int = 24


## Plays to the end and returns the seconds it took. The result is in `battle.result`.
## With `heeds`, whoever a boss points at defends, and somebody tears down the awning the Magpie means.
static func play(battle: Battle, heeds: bool = false) -> float:
	var seconds := 0.0
	while battle.result == "" and seconds < MOST_SECONDS:
		var who := battle.chooser()
		if who != null:
			var command := choose(battle, who)
			if heeds and battle.boss_look() == RootboundIdol.PALM and command.targets.any(func(one: Fighter) -> bool: return one.id == "boss_rootbound_idol"):
				command = BattleCommand.make("defend", who)
			if heeds and battle.boss_aim() == who and command.id != "tide_mend":
				command = BattleCommand.make("defend", who)
			var marked := battle.standing(battle.enemies).filter(func(one: Fighter) -> bool: return one.look == "marked")
			if heeds and not marked.is_empty() and ["attack", "sync"].has(command.kind):
				command = BattleCommand.make("attack", who, [marked[0]])
			assert(battle.problem_with(command) == "", "%s: %s" % [who.id, battle.problem_with(command)])
			battle.give(command)
		battle.tick(STEP)
		seconds += STEP
	return seconds


static func choose(battle: Battle, who: Fighter) -> BattleCommand:
	var friends := battle.standing(battle.party)
	var weakest := _lowest(friends)
	var everything := battle.standing(battle.enemies)
	var foes := battle.whole(everything)
	var hurt := friends.filter(func(one: Fighter) -> bool: return one.hp_percent() < 60.0)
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
	var arms := everything.filter(func(one: Fighter) -> bool: return one.id.ends_with("_arm"))
	if not arms.is_empty():
		# The stronger one first, so that both fall together.
		foes = [arms.reduce(func(a: Fighter, b: Fighter) -> Fighter: return b if b.hp > a.hp else a)]
	if friends.any(func(one: Fighter) -> bool: return one.held_by != null):
		foes = [friends.filter(func(one: Fighter) -> bool: return one.held_by != null)[0].held_by]
	var target := _lowest(foes)
	if target.id == "boss_rootbound_idol" and battle.boss_look() == RootboundIdol.VINES:
		for strips: String in ["amber_spark", "wild_call_seabird"]:
			if _can(battle, who, strips):
				return BattleCommand.make("ability", who, [target], strips)
	var sync := _best_sync(battle, who, target)
	if sync != "":
		return BattleCommand.make("sync", who, [target], sync)
	if target.id == "boss_rootbound_idol" and ["kate", "ellie"].has(who.id) and who.mp < VINES_AND_A_CURE:
		return BattleCommand.make("attack", who, [target])
	match who.id:
		"kate":
			if _can(battle, who, "dino_call_triceratops") and friends.all(func(one: Fighter) -> bool: return one.shield == 0):
				return BattleCommand.make("ability", who, friends, "dino_call_triceratops")
			if _can(battle, who, "amber_spark") and (target.weak_to.has("fire") or not _can(battle, who, "dino_call_raptor")):
				return BattleCommand.make("ability", who, [target], "amber_spark")
			if _can(battle, who, "dino_call_raptor"):
				return BattleCommand.make("ability", who, [target], "dino_call_raptor")
		"ellie":
			if _can(battle, who, "trade_wind") and foes.size() >= 3:
				return BattleCommand.make("ability", who, foes, "trade_wind")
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
			if battle.boss_aim() != null and target.id == "boss_warden_prime" and _can(battle, who, "over_here") and not who.draws():
				return BattleCommand.make("ability", who, [], "over_here")
			if _can(battle, who, "sun_blade"):
				return BattleCommand.make("ability", who, [target], "sun_blade")
			if _can(battle, who, "ward_of_light") and weakest.hp_percent() < 60.0 and weakest.shield == 0:
				return BattleCommand.make("ability", who, [weakest], "ward_of_light")
			if _can(battle, who, "brace") and who.bracing == 0 and weakest.hp_percent() < 60.0:
				return BattleCommand.make("ability", who, [], "brace")
		"tessa":
			if _can(battle, who, "ribbon_call_kittens") and hurt.size() >= 2:
				return BattleCommand.make("ability", who, friends, "ribbon_call_kittens")
			if _can(battle, who, "quick_flick") and who.mp >= 9 and not target.resists.has("physical"):
				return BattleCommand.make("ability", who, [target], "quick_flick")
		"corin":
			if _can(battle, who, "twin_hook_flurry"):
				return BattleCommand.make("ability", who, [target], "twin_hook_flurry")
		"levi":
			if _can(battle, who, "gauntlet_rush"):
				return BattleCommand.make("ability", who, [target], "gauntlet_rush")
		"jen":
			if _can(battle, who, "slow_hour") and foes.filter(func(one: Fighter) -> bool: return not one.has_status("slow")).size() >= 3:
				return BattleCommand.make("ability", who, foes, "slow_hour")
			if _can(battle, who, "light_lance") and not target.resists.has("light"):
				return BattleCommand.make("ability", who, [target], "light_lance")
	return BattleCommand.make("attack", who, [target])


## A Sea-Sync for a foe that will still be there when both are ready.
static func _best_sync(battle: Battle, who: Fighter, target: Fighter) -> String:
	if not target.is_boss:
		return ""
	for id: String in ["harbor_rivals", "old_faithfuls"]:
		if battle.sync_problem(who, id) == "" and not (id == "old_faithfuls" and target.has_status("guard_break")):
			return id
	return ""


static func _can(battle: Battle, who: Fighter, ability: String) -> bool:
	return (who.abilities.has(ability) and who.mp >= who.cost(Content.ability(ability)) and not who.has_status("bound")
			and battle.result == "")


static func _healer_is_ready(battle: Battle, who: Fighter) -> bool:
	return battle.party.any(func(one: Fighter) -> bool:
		return one != who and not one.is_down() and one.atb > 60.0 and _can(battle, one, "tide_mend"))


static func _lowest(from: Array[Fighter]) -> Fighter:
	return from.reduce(func(a: Fighter, b: Fighter) -> Fighter: return b if b.hp_percent() < a.hp_percent() else a)
