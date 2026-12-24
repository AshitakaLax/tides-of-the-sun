class_name CraneColossus
extends BossScript
## story/islands/02_port_brass.md section 10. Hook, winch and lamp act by themselves.
##
## Phase 1: the hook takes somebody, and holds them until 150 damage is dealt to it. Phase 2, from 60%:
## the winch drops cargo on everyone every third turn and counts down to it. Phase 3, below 25%: it
## swings faster with half its defense, and Caelen and Corin may use Harbor Rivals.

const HOOK_HP: int = 150
const HOOK_ARMOR: int = 10
const HOOK_SPOT := Vector2(150, 118)
## Its own turns for which a beaten hook hangs still.
const HOOK_REST: int = 2
const HOOK_PACE: float = 1.0
const SWING_POWER: int = 53
const GLARE_POWER: int = 25
const GLARE_BLIND: int = 25
const CARGO_POWER: int = 60
const CARGO_EVERY: int = 3
const HURRY: float = 1.3
const LAST_SWING_POWER: int = 65

var phase: int = 1
var hook: Fighter
var held: Fighter
var rest: int = 0
var left: int = CARGO_EVERY


func start(battle: Battle) -> void:
	hook = Fighter.make_part(battle.enemies[0], "hook", HOOK_HP, HOOK_ARMOR)
	hook.pace = HOOK_PACE
	battle.enemies.append(hook)


func spot_of(_part: Fighter) -> Vector2:
	return HOOK_SPOT


## Phase 2 shows how many turns are left until the cargo comes down.
func count() -> int:
	return left if phase == 2 else 0


func look() -> int:
	return phase - 1


func shows_aim() -> bool:
	return aimed_at != null and held == null


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	if who == hook:
		var ready := aimed_at != null and not aimed_at.is_down()
		return BattleCommand.make("boss", who, [], "rest" if rest > 0 else "hold" if held != null else "grab" if ready else "reach")
	var target := battle.pick(battle.standing(battle.party))
	if phase == 2 and left == 1:
		return BattleCommand.make("boss", who, battle.standing(battle.party), "cargo")
	# Lamp and arm take turns.
	return BattleCommand.make("boss", who, [target], "glare" if phase < 3 and who.turns_taken % 2 == 1 else "swing")


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	match command.id:
		"reach":
			_reach(battle, events)
		"grab":
			_grab(battle, events)
		"rest":
			rest -= 1
			if rest == 0:
				hook.look = "idle"
				events.append(BattleEvent.make("part", hook, hook))
		"swing":
			battle.strike_for_boss(command.who, command.targets, LAST_SWING_POWER if phase == 3 else SWING_POWER, "one_enemy", events)
		"glare":
			battle.strike_for_boss(command.who, command.targets, GLARE_POWER, "all_enemies", events, "magic", "light",
					{"status": "blind", "chance": GLARE_BLIND, "turns": 2})
		"cargo":
			battle.strike_for_boss(command.who, command.targets, CARGO_POWER, "all_enemies", events)
	if phase == 2 and command.who != hook:
		left = left - 1 if left > 1 else CARGO_EVERY
	# Nobody is left to free whoever hangs there.
	if held != null and battle.standing(battle.party).size() <= 1:
		_let_go(events)


func after_hit(battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	if who == hook:
		if who.is_down():
			_let_go(events)
			aimed_at = null
			# It hangs still for a while, but it is not gone.
			hook.hp = HOOK_HP
			rest = HOOK_REST
			hook.look = "broken"
			battle.drop_turn(hook, events)
			events.append(BattleEvent.make("part", hook, hook))
			events.append(BattleEvent.make("phase", battle.enemies[0], null, 0, "hook_down"))
		return
	if phase == 1 and who.hp_percent() <= 60.0:
		phase = 2
		left = CARGO_EVERY
		_let_go(events)
		aimed_at = null
		hook.gone = true
		battle.drop_turn(hook, events)
		events.append(BattleEvent.make("part", hook, hook))
		events.append(BattleEvent.make("phase", who, null, 2, "phase_2"))
	if phase == 2 and who.hp_percent() < 25.0:
		phase = 3
		who.pace = HURRY
		who.stats["defense"] = who.stats["defense"] / 2
		events.append(BattleEvent.make("phase", who, null, 3, "phase_3"))
		_offer(battle, events)


func _reach(battle: Battle, events: Array[BattleEvent]) -> void:
	var standing := battle.standing(battle.party)
	if standing.size() < 2:
		return
	aimed_at = battle.pick(standing)
	hook.look = "reach"
	events.append(BattleEvent.make("part", hook, hook))
	events.append(BattleEvent.make("aim", hook, aimed_at))


func _grab(battle: Battle, events: Array[BattleEvent]) -> void:
	if aimed_at.is_down() or battle.standing(battle.party).size() < 2:
		aimed_at = null
		return
	held = aimed_at
	held.held_by = hook
	hook.hp = HOOK_HP
	hook.look = "hold"
	battle.drop_turn(held, events)
	events.append(BattleEvent.make("grab", hook, held))


func _let_go(events: Array[BattleEvent]) -> void:
	if held != null:
		held.held_by = null
		events.append(BattleEvent.make("release", hook, held))
	held = null
	aimed_at = null
	hook.look = "idle"


## Caelen and Corin look at each other, and for once they agree.
func _offer(battle: Battle, events: Array[BattleEvent]) -> void:
	battle.offered.append("harbor_rivals")
	var both := battle.partners("harbor_rivals")
	if both.size() < 2 or both.any(func(one: Fighter) -> bool: return one.is_down()):
		return
	for one: Fighter in both:
		one.mp = maxi(one.mp, SeaSyncs.cost(Content.sea_sync("harbor_rivals"), one))
	events.append(BattleEvent.make("phase", battle.enemies[0], null, 0, "rivals"))
