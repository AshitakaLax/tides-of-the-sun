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
##     hits                    blows on the same target, or each on somebody at random
##     boost, turns            percent added to strength, magic, defense or evasion; immune to statuses
##     next_blow               percent that the user's next blow is stronger
##     lean                    turns for which the user takes every blow meant for the target
##     cures                   statuses it ends
##     self_status             a status for the user, whatever the ability does to others
##     greets                  percent of battles in which one normal enemy skips its first turn
##     draws, taken            also in `boost`: enemies who mean one person go for the target; percent more damage it takes
##     hurts                   a boost that is meant to hurt
##     counter                 while the boost lasts, whoever misses the target is struck back
##     sure                    cannot miss
##     next_bar                how fast the user's bar fills afterward, compared with usual
##     reads                   shows the target's HP and what it is weak to
##     below, adds             passive: percent added to a stat below this percent of HP
##     free_first              passive: the first spell of a battle costs nothing
##     breaks_shield           takes a shield away before the blow
##     gives_back              HP go back to what they were that many of the target's turns ago, if that was more
##     vow                     in `boost`: nobody who has it falls; they stay at 1 HP

const HOBBLES: Array[String] = ["stun", "slow"]
const EVERY_STATUS: Array[String] = ["stun", "slow", "guard_break", "blind", "sleep", "bound"]
const ALL_BUT_BOUND: Array[String] = ["stun", "slow", "guard_break", "blind", "sleep"]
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
	"wild_call_monkeys": {"hits": 4},
	"come_on_howl": {"status": "haste", "turns": 3},
	"double_dash": {"hits": 2},
	"big_lean": {"lean": 2},
	"ground_shaker": {"status": "stun", "chance": 30, "turns": 1},
	"ward_of_light": {"shield": 1.4},
	"steady_ground": {"boost": {"immune": HOBBLES}, "turns": 3},
	"canopy_step": {"evasion": 20},
	"quick_flick": {"hits": 2},
	"ribbon_call_teacup_bear": {"boost": {"strength": 25, "magic": 25}, "turns": 3},
	"ribbon_snare": {"status": "slow", "chance": 80},
	"ribbon_call_star_sprite": {"cures": EVERY_STATUS},
	"hook_feint": {"boost": {"evasion": -30}, "turns": 2},
	"harbor_step": {"boost": {"evasion": 30}, "turns": 2, "next_blow": 50},
	"twin_hook_flurry": {"hits": 3},
	"undertow": {"status": "slow", "chance": 50},
	"keep_up": {"status": "haste", "turns": 2, "turns_on": {"caelen": 3}},
	"living_current": {"status": "slow", "chance": 25},
	"hi_there": {"greets": 10},
	"dino_call_raptor": {"self_status": {"status": "haste", "turns": 1}},
	"dino_call_triceratops": {"shield": 1.0},
	"brindle_blur": {"boost": {"evasion": 40}, "turns": 3, "counter": true},
	"iron_hide": {"boost": {"defense": 60}, "turns": 3},
	"over_here": {"boost": {"draws": 1}, "turns": 2},
	"cartwheel_combo": {"hits": 5},
	"rigging_drop": {"sure": true},
	"dino_call_trex": {"status": "stun", "chance": 50, "turns": 1},
	"royal_frame": {"below": 25, "adds": {"strength": 30}},
	"anchor_drop": {"next_bar": 0.5},
	"gauntlet_rush": {"hits": 3},
	"show_off": {"boost": {"draws": 1, "strength": 25}, "turns": 2},
	"second_reading": {"free_first": true},
	"slow_hour": {"status": "slow", "chance": 60},
	"quicken": {"status": "haste", "turns": 4},
	"read_weakness": {"reads": true, "boost": {"taken": 20}, "turns": 3, "hurts": true},
	"cleansing_rain": {"cures": ALL_BUT_BOUND},
	"avalanche_slam": {"breaks_shield": true},
	"dawn_ward": {"shield": 1.1, "status": "regen", "turns": 3},
	"ribbon_parade": {"status": "haste", "turns": 2},
	"princes_vow": {"boost": {"vow": 1}, "turns": 3},
	"borrowed_minute": {"gives_back": 2},
	"null_decree": {"status": "bound", "turns": 2},
	"harpoon_drag": {"boost": {"taken": 25}, "turns": 1, "hurts": true},
}


## What the Raptor Whistle adds to every Dino Call: haste for the whole party.
const WHISTLE: String = "raptor_whistle"
const WHISTLE_STATUS: Dictionary = {"status": "haste", "turns": 1}


static func of(ability: String) -> Dictionary:
	return TABLE.get(ability, {})


## Whether what it changes is meant to hurt.
static func lowers(ability: String) -> bool:
	return of(ability).get("hurts", false) or (of(ability).get("boost", {}) as Dictionary).values().any(func(by: Variant) -> bool: return by is int and by < 0)
