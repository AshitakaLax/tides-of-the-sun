class_name EnemyMoves
extends RefCounted
## What enemies do on their turn. Normal enemies attack, and every third turn use the ability
## from their row in section 10 of the island document. Bosses have a script of their own.

const EVERY: int = 3

const TABLE: Dictionary[String, Dictionary] = {
	"en_tide_slime": {"power": 100, "status": "slow", "chance": 20},
	"en_stray_crab_bot": {"power": 120},
	"en_wind_imp": {"power": 0, "steal": 5},
	"en_grey_gull": {"power": 100, "status": "blind", "chance": 25},
}


static func choose(battle: Battle, who: Fighter) -> BattleCommand:
	var target := battle.pick(battle.standing(battle.party))
	if who.enemy.ability_name != "" and TABLE.has(who.id) and (who.turns_taken + 1) % EVERY == 0:
		return BattleCommand.make("move", who, [target], who.id)
	return BattleCommand.make("attack", who, [target])
