class_name GloamRay
extends BossScript
## story/islands/05_starlight_shoals.md section 10. A storm in the shape of a great ray, dark except for its edges.
##
## Phase 1: it circles outside the glass. Its shadow falls on whoever it will strike two turns later, so there is time
## for a shield. Phase 2, from 60%: it puts out the lights, and four of ten blows miss until somebody uses light. Phase 3, from
## 25%: it breaks in. Its gust hits everybody every turn, but it lies on the floor and every blow bites deeper.

const OUTSIDE: int = 0
const DARK: int = 1
const INSIDE: int = 2
const BLINDS: int = 40
const PACE: Dictionary[int, float] = {1: 1.0, 2: 0.95, 3: 0.8}
const STRIKE_POWER: int = 210
const WING_POWER: int = 110
const WASH_POWER: int = 45
const GUST_POWER: int = 75
const DEEPER: float = 1.25
## Its turns until it puts the lights out again.
const LIGHTS_LAST: int = 3
const SPOT := Vector2(92, 160)

var phase: int = 1
var dark: bool = false
## Its turns until the shadow becomes a blow.
var _falls_in: int = 0
var _light_for: int = 0


func start(battle: Battle) -> void:
	battle.enemies[0].pace = PACE[1]


func own_spot() -> Vector2:
	return SPOT


func look() -> int:
	return INSIDE if phase == 3 else DARK if dark else OUTSIDE


func count() -> int:
	return _falls_in if aimed_at != null else 0


func blinds() -> int:
	return BLINDS if dark else 0


func damage_taken(_who: Fighter) -> float:
	return DEEPER if phase == 3 else 1.0


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	if aimed_at != null and aimed_at.is_down():
		aimed_at = null
	if phase == 3:
		return BattleCommand.make("boss", who, battle.standing(battle.party), "gust")
	if phase == 2 and not dark and _light_for <= 0:
		return BattleCommand.make("boss", who, [], "lights_out")
	if aimed_at == null:
		return BattleCommand.make("boss", who, [], "shadow")
	if _falls_in <= 1:
		return BattleCommand.make("boss", who, [aimed_at], "strike")
	return BattleCommand.make("boss", who, [battle.pick(battle.standing(battle.party))], "wing" if phase == 2 else "wash")


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	var who := command.who
	_light_for -= 1
	match command.id:
		"shadow":
			aimed_at = battle.pick(battle.standing(battle.party))
			_falls_in = 2
			events.append(BattleEvent.make("phase", who, aimed_at, 0, "shadow_falls"))
			return
		"lights_out":
			_put_out(who, events, "dark")
			return
		"strike":
			battle.strike_for_boss(who, command.targets, STRIKE_POWER, "one_enemy", events, "magic")
			aimed_at = null
		"wing":
			battle.strike_for_boss(who, command.targets, WING_POWER, "one_enemy", events, "magic")
		"wash":
			battle.strike_for_boss(who, command.targets, WASH_POWER, "all_enemies", events, "magic")
		"gust":
			battle.strike_for_boss(who, command.targets, GUST_POWER, "all_enemies", events, "magic", "wind")
	_falls_in = maxi(0, _falls_in - 1)


func after_light(battle: Battle, events: Array[BattleEvent]) -> void:
	if dark:
		dark = false
		_light_for = LIGHTS_LAST
		events.append(BattleEvent.make("phase", battle.enemies[0], null, 0, "light"))


func after_hit(_battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	if phase == 1 and who.hp_percent() <= 60.0:
		phase = 2
		who.pace = PACE[2]
		_put_out(who, events, "phase_2")
	if phase == 2 and who.hp_percent() <= 25.0:
		phase = 3
		who.pace = PACE[3]
		dark = false
		aimed_at = null
		events.append(BattleEvent.make("phase", who, null, 0, "phase_3"))


func _put_out(who: Fighter, events: Array[BattleEvent], says: String) -> void:
	dark = true
	events.append(BattleEvent.make("phase", who, null, 0, says))
