class_name OldClamps
extends BossScript
## story/islands/01_verbena_cay.md section 10. Phase 1: the raised claw shows whom it will hit.
## Phase 2, from half health: he hides in his shell for two turns, then opens with a slam that
## shakes the whole party. A guard_break pulls him out early, and then there is no slam.

const TUCKED: float = 0.25
const TUCK_TURNS: int = 2
const SLAM_POWER: int = 160
## The document gives no power for the claw. Raising it takes him a turn of its own, so there is time
## to defend, and what comes down is worth defending against.
const CLAW_POWER: int = 220
## Claws between two tucks, so that the player has time to hit back.
const OPEN_TURNS: int = 1

var phase: int = 1
var tucked: int = 0
var open_turns: int = 0
## The claw is up, over the head of `aimed_at`.
var raised: bool = true


func start(battle: Battle) -> void:
	aimed_at = battle.pick(battle.party)


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	if aimed_at.is_down():
		aimed_at = battle.pick(battle.standing(battle.party))
	var command := BattleCommand.make("boss", who, [aimed_at], "claw" if raised else "raise")
	if phase == 2:
		if tucked > 0:
			tucked -= 1
			command.id = "hide" if tucked > 0 else "slam"
		elif open_turns >= OPEN_TURNS:
			command.id = "tuck"
	return command


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	match command.id:
		"tuck":
			# The turn he hides in is the first of the two.
			tucked = TUCK_TURNS
			open_turns = 0
			events.append(BattleEvent.make("phase", command.who, null, 0, "tuck"))
			return
		"hide":
			return
		"raise":
			# He alternates claws, so he turns to somebody else when he can.
			var standing := battle.standing(battle.party)
			var others := standing.filter(func(one: Fighter) -> bool: return one != aimed_at)
			aimed_at = battle.pick(others if not others.is_empty() else standing)
			raised = true
			events.append(BattleEvent.make("aim", command.who, aimed_at))
			return
	if command.id == "slam":
		battle.strike_for_boss(command.who, battle.standing(battle.party), SLAM_POWER, "all_enemies", events)
	else:
		open_turns += 1
		battle.strike_for_boss(command.who, command.targets, CLAW_POWER, "one_enemy", events)
	raised = false


func shows_aim() -> bool:
	return raised and tucked == 0


## The second look is the closed shell.
func look() -> int:
	return 1 if tucked > 0 else 0


func damage_taken(_who: Fighter) -> float:
	return TUCKED if tucked > 0 else 1.0


func after_hit(_battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	if phase == 1 and who.hp_percent() <= 50.0:
		phase = 2
		open_turns = OPEN_TURNS
		events.append(BattleEvent.make("phase", who, null, 2, "phase_2"))


func after_status(_battle: Battle, who: Fighter, status: String, events: Array[BattleEvent]) -> void:
	if status == "guard_break" and tucked > 0:
		tucked = 0
		open_turns = 0
		events.append(BattleEvent.make("phase", who, null, 0, "pulled_out"))
