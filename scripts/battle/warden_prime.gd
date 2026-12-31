class_name WardenPrime
extends BossScript
## story/islands/04_crownhaven_atoll.md section 10. It protects the vault from everyone, including the
## people it was built for.
##
## Phase 1: blue shutters, folded like a wall. Blows bite, light and time slide off. Phase 2, from 65%: red
## shutters, open around a hot lamp. Light bites, blows slide off, and it marks somebody, who takes double damage
## until a friend covers them. Phase 3, from 30%: it changes its shutters every two turns and calls two siphon ticks.

const BLUE: int = 0
const RED: int = 1
const WEAK: Dictionary[int, PackedStringArray] = {BLUE: ["physical"], RED: ["light"]}
const RESISTS: Dictionary[int, PackedStringArray] = {BLUE: ["light", "time"], RED: ["physical"]}
const PACE: float = 0.9
const LAMP_POWER: int = 100
const SWEEP_POWER: int = 60
const BEAM_POWER: int = 90
const MARKED: float = 2.0
const CHANGES_EVERY: int = 2
const HELPER := "en_siphon_tick"
const HELPERS: int = 2
## It calls again when nobody has come to help it for this many turns, but not for ever.
const CALLS_AGAIN_AFTER: int = 4
const MOST_CALLS: int = 2
const SPOT := Vector2(84, 160)
const HELPER_SPOTS: Array[Vector2] = [Vector2(24, 170), Vector2(152, 172)]

var phase: int = 1
var shutters: int = BLUE
var calls: int = 0
## Its turns since the shutters last changed, and since the last call.
var _same: int = 0
var _alone: int = 0


func start(battle: Battle) -> void:
	battle.enemies[0].pace = PACE
	_fold(battle.enemies[0], BLUE)


func own_spot() -> Vector2:
	return SPOT


## The two that come stand left and right of it.
func spot_of(helper: Fighter) -> Vector2:
	return HELPER_SPOTS[helper.called - 1]


func look() -> int:
	return shutters


func damage_dealt(to: Fighter) -> float:
	return MARKED if to == aimed_at else 1.0


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	if aimed_at != null and aimed_at.is_down():
		aimed_at = null
	var target := battle.pick(battle.standing(battle.party))
	if phase == 3 and calls < MOST_CALLS and _alone >= CALLS_AGAIN_AFTER:
		return BattleCommand.make("boss", who, [], "call")
	if shutters == BLUE:
		return BattleCommand.make("boss", who, [target], "sweep" if who.turns_taken % 2 == 1 else "lamp")
	if aimed_at == null:
		return BattleCommand.make("boss", who, [], "mark")
	return BattleCommand.make("boss", who, [aimed_at], "beam")


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	var who := command.who
	match command.id:
		"lamp":
			battle.strike_for_boss(who, command.targets, LAMP_POWER, "one_enemy", events, "magic")
		"sweep":
			battle.strike_for_boss(who, command.targets, SWEEP_POWER, "all_enemies", events, "magic")
		"mark":
			aimed_at = battle.pick(battle.standing(battle.party))
			events.append(BattleEvent.make("phase", who, aimed_at, 0, "marks"))
			battle.strike_for_boss(who, [], SWEEP_POWER / 2, "all_enemies", events, "magic")
		"beam":
			battle.strike_for_boss(who, command.targets, BEAM_POWER, "one_enemy", events, "strength")
		"call":
			_call(battle, who, events)
	if phase < 3:
		return
	_alone = 0 if battle.enemies.any(func(one: Fighter) -> bool: return one.called > 0 and not one.is_down()) else _alone + 1
	_same += 1
	if _same >= CHANGES_EVERY:
		_change(who, RED if shutters == BLUE else BLUE, events)


func after_cover(battle: Battle, friend: Fighter, events: Array[BattleEvent]) -> void:
	if friend == aimed_at:
		aimed_at = null
		events.append(BattleEvent.make("phase", battle.enemies[0], friend, 0, "loses_sight"))


func after_hit(battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	if phase == 1 and who.hp_percent() <= 65.0:
		phase = 2
		_change(who, RED, events, "phase_2")
	if phase == 2 and who.hp_percent() <= 30.0:
		phase = 3
		_change(who, BLUE, events, "phase_3")
		_call(battle, who, events)


func _call(battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	calls += 1
	_alone = 0
	events.append(BattleEvent.make("phase", who, null, 0, "calls"))
	for i: int in HELPERS:
		battle.call_in(HELPER, i + 1, events)


func _change(who: Fighter, to: int, events: Array[BattleEvent], says: String = "") -> void:
	_fold(who, to)
	aimed_at = null
	events.append(BattleEvent.make("phase", who, null, 0, says if says != "" else "turns_red" if to == RED else "turns_blue"))


func _fold(who: Fighter, to: int) -> void:
	shutters = to
	_same = 0
	who.weak_to = WEAK[to]
	who.resists = RESISTS[to]
