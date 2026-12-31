class_name VarekOnTheDock
extends BossScript
## The first meeting, story/islands/05_starlight_shoals.md section 10 and story/characters/varek.md section 9. Three rounds that
## nobody can win or lose. Round one: he waits. Round two: Null Decree. Round three: the harpoon, and Caelen
## steps in front of whoever it was meant for. Then he lowers his weapon, because he would rather talk.

## He has no numbers of his own for this meeting. They are those of the Admiral at the Engine.
const LATER := "boss_varek_tide_engine"
const NAMES: PackedStringArray = ["strength", "magic", "defense", "resistance", "speed"]
## He leaves everybody time for one turn in each round.
const PACE: float = 0.33
## What gets through to him.
const FELT: float = 0.2
const SPOT := Vector2(82, 160)


func start(battle: Battle) -> void:
	var who := battle.enemies[0]
	var numbers := Content.enemy(LATER)
	for stat_name: String in NAMES:
		who.stats[stat_name] = numbers.get(stat_name)
	who.stats["max_hp"] = numbers.phases[0].max_hp
	who.hp = who.stats["max_hp"]
	who.pace = PACE


func own_spot() -> Vector2:
	return SPOT


func damage_taken(who: Fighter) -> float:
	# Whatever they do, he stays on his feet.
	return FELT if who.hp_percent() > 40.0 else 0.01


func shrug() -> String:
	return "unmoved"


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	match who.turns_taken:
		0:
			return BattleCommand.make("boss", who, [], "waits")
		1:
			return BattleCommand.make("boss", who, battle.standing(battle.party), "null_decree")
	var others := battle.standing(battle.party).filter(func(one: Fighter) -> bool: return one.id != "caelen")
	aimed_at = battle.pick(others)
	for one: Fighter in others:
		if one.id == "ellie":
			aimed_at = one
	return BattleCommand.make("boss", who, [aimed_at], "harpoon_drag")


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	var who := command.who
	match command.id:
		"waits":
			events.append(BattleEvent.make("phase", who, null, 0, "watch"))
		"null_decree":
			battle.silence(who, events)
		"harpoon_drag":
			var target := aimed_at
			aimed_at = null
			for one: Fighter in battle.standing(battle.party):
				if one.id == "caelen":
					events.append(BattleEvent.make("cover", one, target))
					target = one
			battle.strike_for_boss(who, [target], Content.ability("harpoon_drag").power, "one_enemy", events)
			target.boosts["harpoon_drag"] = AbilityEffects.of("harpoon_drag")["turns"]
			events.append(BattleEvent.make("drag", who, target))
			events.append(BattleEvent.make("phase", who, null, 0, "enough"))
			battle.stop(events)


## Nobody aims at anybody before he does.
func shows_aim() -> bool:
	return false
