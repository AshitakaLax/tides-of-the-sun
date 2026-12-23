class_name AbilityEffects
extends RefCounted
## What an ability does beyond its numbers in `data/abilities`. The words come from the "Effect"
## column of story/characters/01_ability_and_gear_registry.md. Each milestone adds its own rows.
##
##     status, chance, turns   given to each target that is hit or helped
##     shield                  soaks up magic x this much damage
##     evasion, damage_taken   passives
##     brace                   percent of physical damage the party is spared
##     first                   goes before every action that is already waiting
##     double_on               double damage to a target with this status

const TABLE: Dictionary[String, Dictionary] = {
	"moss_glow": {"status": "regen", "turns": 3},
	"wild_call_sea_turtle": {"shield": 0.8},
	"sidestep": {"evasion": 15},
	"brindle_dash": {"first": true},
	"ankle_nip": {"status": "slow", "chance": 60},
	"stand_fast": {"damage_taken": 0.9},
	"power_slam": {"status": "guard_break", "chance": 70},
	"bone_cracker": {"double_on": "guard_break"},
	"shield_bash": {"status": "stun", "chance": 40, "turns": 1},
	"brace": {"brace": 25},
}


static func of(ability: String) -> Dictionary:
	return TABLE.get(ability, {})
