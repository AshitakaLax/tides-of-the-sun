class_name EnemyMoves
extends RefCounted
## What enemies do on their turn. Normal enemies attack, and every third turn use the ability
## from their row in section 10 of the island document. Bosses have a script of their own.

const EVERY: int = 3

## What a row may have: `power`, `status` with `chance` and `turns`, `steal`, `flees`, `repeats`, `shove` (the
## target is last in line now), `regrows` (percent healed each turn unless fire or wind has hit it) and
## `discharge` (power of a shock for everybody when a blow with the hand fells it), `all` (hits everybody),
## `scans` (the next blow at the target cannot miss), `guards` (takes the next hit for a friend), `drains` (MP) and
## `shield` (strength x this much damage, for itself), `copies` (false ones of itself, which waste a blow) and
## `refracts` (the next light spell cast at it goes back to whoever cast it).
const TABLE: Dictionary[String, Dictionary] = {
	"en_tide_slime": {"power": 100, "status": "slow", "chance": 20},
	"en_stray_crab_bot": {"power": 120},
	"en_wind_imp": {"power": 0, "steal": 5},
	"en_grey_gull": {"power": 100, "status": "blind", "chance": 25},
	"en_rogue_parrot": {"repeats": true},
	"en_dock_bandit": {"power": 0, "steal": 30, "flees": true},
	"en_bandit_bruiser": {"power": 130, "status": "stun", "chance": 20, "turns": 1},
	"en_neon_moth": {"power": 100, "status": "blind", "chance": 25},
	"en_gear_mite": {"power": 100, "status": "slow", "chance": 30},
	"en_vine_golem": {"regrows": 10},
	"en_static_beetle": {"discharge": 60},
	"en_dart_frog": {"power": 100, "status": "sleep", "chance": 30, "turns": 2},
	"en_cable_snake": {"power": 100, "status": "stun", "chance": 25, "turns": 1},
	"en_stone_attendant": {"power": 100, "shove": true},
	"en_security_drone": {"power": 0, "scans": true},
	"en_reef_stalker": {"power": 0, "guards": true},
	"en_brass_sentry": {"power": 100, "status": "stun", "chance": 25, "turns": 1},
	"en_glass_wisp": {"power": 50, "status": "blind", "chance": 30, "all": true},
	"en_siphon_tick": {"power": 60, "drains": 15},
	"shield_bot": {"power": 0, "shield": 1.6},
	"en_mirage_jelly": {"power": 0, "copies": 2},
	"en_prism_shark": {"power": 0, "refracts": true},
	"en_storm_elemental": {"power": 50, "status": "stun", "chance": 30, "turns": 1, "all": true},
	"en_coral_golem": {"power": 110, "status": "slow", "chance": 40},
	"en_gloam_fry": {"power": 90, "status": "blind", "chance": 25},
}
## The shield-bot of story/islands/villages/glasswater.md section 9 is a Brass Sentry of this level.
const SHIELD_BOT_LEVEL: int = 23


static func move_of(who: Fighter) -> String:
	return "shield_bot" if who.id == "en_brass_sentry" and who.level == SHIELD_BOT_LEVEL else who.id


static func choose(battle: Battle, who: Fighter) -> BattleCommand:
	var target := battle.pick(battle.standing(battle.party))
	var row: Dictionary = TABLE.get(move_of(who), {})
	if row.has("flees") and who.stolen > 0:
		return BattleCommand.make("flee", who)
	if (row.has("power") or row.has("repeats")) and (who.turns_taken + 1) % EVERY == 0:
		if row.has("guards"):
			var friends := battle.standing(battle.enemies).filter(func(one: Fighter) -> bool:
				return one != who and one.guarded_by == null)
			if friends.is_empty():
				return BattleCommand.make("attack", who, [target])
			target = battle.pick(friends)
		if row.has("copies") and battle.enemies.any(func(one: Fighter) -> bool: return one.copy_of == who and not one.is_down()):
			return BattleCommand.make("attack", who, [target])
		if row.has("shield") or row.has("copies") or row.has("refracts"):
			return BattleCommand.make("move", who, [], move_of(who))
		if not row.has("repeats"):
			return BattleCommand.make("move", who, [target], move_of(who))
		if battle.last_move != "":
			return BattleCommand.make("repeat", who, [target], battle.last_move)
	return BattleCommand.make("attack", who, [target])
