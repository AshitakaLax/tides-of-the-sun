class_name SeaSyncs
extends RefCounted
## What a Sea-Sync does beyond its numbers in `data/sea_syncs`, and who may use it. The words come from
## the "Sea-Syncs" table of story/characters/01_ability_and_gear_registry.md.
##
## Every partner gives a full turn and a quarter of their MP. So each of them strikes with the whole
## power, and each of them adds their magic to a healing.

## Sea-Syncs are taught in b07, so nobody makes one before, whatever their level.
const TAUGHT: String = "corin_joined"

const TABLE: Dictionary[String, Dictionary] = {
	"old_faithfuls": {"status": "guard_break"},
	"dog_pile": {"status": "regen", "turns": 3},
	"harbor_rivals": {"elements": {"caelen": "light", "corin": "wind"}},
	"ribbon_tempest": {"elements": {"tessa": "wind", "ellie": "wind"}},
	# The partners take turns, one hit each, on somebody at random.
	"zoomies": {"hits": 6},
	"dino_stampede": {},
	"royal_anchor": {"elements": {"jen": "time"}},
	"sun_and_anchor": {"elements": {"caelen": "light"}},
	"deep_time": {"elements": {"kate": "nature", "jen": "time"}},
}


static func of(sync: String) -> Dictionary:
	return TABLE.get(sync, {})


static func is_learned(def: SeaSyncDef, partners: Array[Fighter], has_flag: Callable) -> bool:
	if not TABLE.has(def.id) or not has_flag.call(TAUGHT) or partners.size() != def.partners.size():
		return false
	if def.unlock_quest != "" and not has_flag.call(Content.quest(def.unlock_quest).done_flag):
		return false
	return partners.all(func(one: Fighter) -> bool: return one.level >= def.unlock_level)


static func cost(def: SeaSyncDef, partner: Fighter) -> int:
	return maxi(1, partner.stats["max_mp"] * def.mp_percent_each / 100)


static func element(sync: String, partner: Fighter) -> String:
	return (of(sync).get("elements", {}) as Dictionary).get(partner.id, "physical")
