class_name RootboundIdol
extends BossScript
## story/islands/03_mistwood_isle.md section 10. A gardener of stone, driven by its own roots.
##
## Phase 1: two root arms shield the body. A fallen arm is grown back by the other one within three
## turns, so both must fall together. Then the body lies open for a while. Phase 2, from 55%: vines heal it
## until fire or wind strips them. Every fourth turn it raises an open palm. Whoever strikes it then is
## struck back; when everybody waits, it bows, lowers its guard and lets the vines go. So a party without
## fire, wind or magic power can win too.

const ARM_HP: int = 155
const ARM_ARMOR: int = 16
const ARM_PACE: float = 0.65
const ARMS: Dictionary[String, Vector2] = {"left_arm": Vector2(146, 164), "right_arm": Vector2(38, 140)}
const SPOT := Vector2(92, 156)
## What still reaches the body while an arm shields it.
const SHIELDED: float = 0.3
const GROWS_BACK_IN: int = 3
## Turns of the body for which it lies open.
const OPEN_FOR: int = 3
const PACE: float = 0.5
const SLAM_POWER: int = 68
const ROOTS_POWER: int = 51
const FIST_POWER: int = 122
const HEAL_PERCENT: int = 5
const VINES_AGAIN_AFTER: int = 3
const PALM_EVERY: int = 4
const COUNTER_POWER: int = 150
## While it holds up its palm, and while it bows, everybody has time to do something.
const PATIENT_PACE: float = 0.26
const BOWED: float = 1.8
## Some of its looks, for whoever has to know what it is doing.
const VINES: int = 1
const PALM: int = 3
const BOW: int = 4

var phase: int = 1
var left: Fighter
var right: Fighter
## Turns until the fallen arm is back, or until the body closes when both are down.
var turns_left: int = 0
var wrapped: bool = false
var bare_for: int = 0
var palm: bool = false
var bowed: bool = false
## Its turns in phase 2 since the last palm.
var _since_palm: int = 0


func start(battle: Battle) -> void:
	var idol := battle.enemies[0]
	idol.pace = PACE
	left = _arm(battle, idol, "left_arm")
	right = _arm(battle, idol, "right_arm")


func _arm(battle: Battle, idol: Fighter, name: String) -> Fighter:
	var arm := Fighter.make_part(idol, name, ARM_HP, ARM_ARMOR)
	arm.weak_to = idol.weak_to
	arm.pace = ARM_PACE
	battle.enemies.append(arm)
	return arm


func own_spot() -> Vector2:
	return SPOT


func spot_of(part: Fighter) -> Vector2:
	return ARMS["left_arm" if part == left else "right_arm"]


func count() -> int:
	return turns_left


func look() -> int:
	return 0 if phase == 1 else BOW if bowed else PALM if palm else VINES if wrapped else 2


func damage_taken(_who: Fighter) -> float:
	if bowed:
		return BOWED
	return SHIELDED if phase == 1 and not (left.is_down() and right.is_down()) else 1.0


func shrug() -> String:
	return "shielded"


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	var target := battle.pick(battle.standing(battle.party))
	if who.is_part:
		var other := right if who == left else left
		return BattleCommand.make("boss", who, [target], "grow" if other.is_down() and turns_left <= 1 else "slam")
	if phase == 1:
		return BattleCommand.make("boss", who, [target], "close" if left.is_down() and right.is_down() and turns_left <= 1 else "roots")
	if palm:
		return BattleCommand.make("boss", who, [], "bow")
	if bowed:
		return BattleCommand.make("boss", who, [], "rise")
	if _since_palm >= PALM_EVERY - 1:
		return BattleCommand.make("boss", who, [], "palm")
	return BattleCommand.make("boss", who, [target], "fist" if who.turns_taken % 2 == 0 else "roots")


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	var who := command.who
	if who.is_part:
		_act_arm(battle, command, events)
		return
	match command.id:
		"fist":
			battle.strike_for_boss(who, command.targets, FIST_POWER, "one_enemy", events)
		"roots":
			battle.strike_for_boss(who, command.targets, ROOTS_POWER, "all_enemies", events, "magic")
		"close":
			for arm: Fighter in [left, right]:
				_stand_up(arm, events)
			turns_left = 0
			events.append(BattleEvent.make("phase", who, null, 0, "arms_back"))
			return
		"palm":
			palm = true
			_since_palm = -1
			who.pace = PATIENT_PACE
			events.append(BattleEvent.make("phase", who, null, 0, "palm_up"))
		"bow":
			palm = false
			bowed = true
			wrapped = false
			bare_for = 0
			events.append(BattleEvent.make("phase", who, null, 0, "bows"))
		"rise":
			bowed = false
			who.pace = PACE
	if phase == 1:
		turns_left = maxi(0, turns_left - 1) if left.is_down() and right.is_down() else turns_left
		return
	_since_palm += 1
	if wrapped:
		battle.heal_boss(who, who.stats["max_hp"] * HEAL_PERCENT / 100, events)
	elif not palm and not bowed:
		bare_for += 1
		if bare_for >= VINES_AGAIN_AFTER:
			_wrap(who, events)


func _act_arm(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	var other := right if command.who == left else left
	if command.id == "grow" and other.is_down():
		turns_left = 0
		_stand_up(other, events)
		events.append(BattleEvent.make("phase", battle.enemies[0], null, 0, "arm_back"))
		return
	battle.strike_for_boss(command.who, command.targets, SLAM_POWER, "one_enemy", events)
	if other.is_down():
		turns_left = maxi(0, turns_left - 1)
		if turns_left == 1:
			other.look = "growing"
			events.append(BattleEvent.make("part", other, other))


func after_hit(battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	var idol := battle.enemies[0]
	if who.is_part:
		if who.is_down() and phase == 1:
			who.look = "fallen"
			battle.drop_turn(who, events)
			events.append(BattleEvent.make("part", who, who))
			var both := left.is_down() and right.is_down()
			turns_left = OPEN_FOR if both else GROWS_BACK_IN
			events.append(BattleEvent.make("phase", idol, null, 0, "open" if both else "arm_down"))
		return
	if phase == 1 and who.hp_percent() <= 55.0:
		phase = 2
		turns_left = 0
		for arm: Fighter in [left, right]:
			arm.gone = true
			battle.drop_turn(arm, events)
			events.append(BattleEvent.make("part", arm, arm))
		events.append(BattleEvent.make("phase", idol, null, 0, "phase_2"))
		_wrap(idol, events, false)


## Fire and wind take the vines off. A blow at the open palm is answered.
func after_blow(battle: Battle, by: Fighter, who: Fighter, element: String, events: Array[BattleEvent]) -> void:
	if who.is_part or phase == 1:
		return
	if wrapped and ["fire", "wind"].has(element):
		wrapped = false
		bare_for = 0
		events.append(BattleEvent.make("phase", who, null, 0, "stripped"))
	if palm:
		palm = false
		who.pace = PACE
		who.atb = 0.0
		events.append(BattleEvent.make("phase", who, null, 0, "answers"))
		battle.strike_for_boss(who, [by], COUNTER_POWER, "one_enemy", events)


func _wrap(idol: Fighter, events: Array[BattleEvent], say: bool = true) -> void:
	wrapped = true
	bare_for = 0
	if say:
		events.append(BattleEvent.make("phase", idol, null, 0, "wraps"))


func _stand_up(arm: Fighter, events: Array[BattleEvent]) -> void:
	arm.hp = ARM_HP
	arm.atb = 0.0
	arm.look = "idle"
	events.append(BattleEvent.make("part", arm, arm))
