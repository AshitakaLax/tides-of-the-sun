class_name Magpie
extends BossScript
## story/islands/02_port_brass.md section 10. It dives from awning to awning, and everyone can see
## which one it means to land on. Tear that one down and it falls. Tessa joins in the second round.
##
## The document gives no numbers for the awnings. Up there blows hardly reach the Magpie, so it
## pays to bring it down. A torn awning stays down, so that the Magpie cannot be kept on the ground
## for ever: when it has nowhere left to land it swoops over everybody, until the stallholders have pulled their
## awnings up again.

const SPOTS: Array[Vector2] = [Vector2(20, 146), Vector2(84, 136), Vector2(148, 146)]
## How far above the foot of an awning the Magpie sits.
const PERCH: float = 34.0
const GROUND := Vector2(84, 166)
const AWNING_HP: int = 24
const AWNING_ARMOR: int = 4
const HIGH_UP: float = 0.35
const DIVE_POWER: int = 300
const PECK_POWER: int = 140
const SWOOP_POWER: int = 160
const SWOOPS: int = 2
const PACE: float = 1.3

var awnings: Array[Fighter] = []
## The awning it sits on, or null while it is on the ground or in the air.
var seat: Fighter
## The one it will land on.
var goal: Fighter
var fallen: bool = false
var swoops: int = 0


func start(battle: Battle) -> void:
	var bird := battle.enemies[0]
	bird.pace = PACE
	for i: int in SPOTS.size():
		var awning := Fighter.make_part(bird, "awning", AWNING_HP, AWNING_ARMOR)
		awning.look = "whole"
		awning.acts = false
		awnings.append(awning)
		battle.enemies.append(awning)
	seat = awnings[0]
	_choose_goal(battle)


func parts_behind() -> bool:
	return true


func damage_taken(_who: Fighter) -> float:
	return 1.0 if fallen else HIGH_UP


func shrug() -> String:
	return "high_up"


func own_spot() -> Vector2:
	return spot_of(seat) - Vector2(0, PERCH) if seat != null else GROUND


func spot_of(part: Fighter) -> Vector2:
	return SPOTS[awnings.find(part)]


func choose(battle: Battle, who: Fighter) -> BattleCommand:
	var target := battle.pick(battle.standing(battle.party))
	return BattleCommand.make("boss", who, [target], "peck" if fallen else "dive" if goal != null else "swoop")


func act(battle: Battle, command: BattleCommand, events: Array[BattleEvent]) -> void:
	var bird := command.who
	battle.strike_for_boss(bird, command.targets, {"peck": PECK_POWER, "dive": DIVE_POWER, "swoop": SWOOP_POWER}[command.id],
			"all_enemies" if command.id == "swoop" else "one_enemy", events)
	if command.id == "dive":
		seat = goal
	elif command.id == "swoop":
		seat = null
		swoops += 1
	if swoops >= SWOOPS:
		swoops = 0
		events.append(BattleEvent.make("phase", bird, null, 0, "awnings_up"))
		for awning: Fighter in awnings:
			awning.hp = AWNING_HP
			awning.look = "whole"
			events.append(BattleEvent.make("part", awning, awning))
	var was_fallen := fallen
	fallen = false
	_choose_goal(battle)
	if was_fallen or seat == null:
		seat = goal
		_choose_goal(battle)
	events.append(BattleEvent.make("hop", bird, seat))
	if goal != null:
		events.append(BattleEvent.make("part", goal, goal))
	if not battle.party.any(func(one: Fighter) -> bool: return one.id == "tessa"):
		var level := 0
		for one: Fighter in battle.party:
			level += one.level
		battle.join(PartyMember.create("tessa", maxi(level / battle.party.size(), Content.character("tessa").join_level)), events)


func after_hit(battle: Battle, who: Fighter, events: Array[BattleEvent]) -> void:
	if not who.is_part or not who.is_down():
		return
	who.look = "torn"
	events.append(BattleEvent.make("part", who, who))
	if who == goal or who == seat:
		var bird := battle.enemies[0]
		seat = null
		goal = null
		fallen = true
		battle.drop_turn(bird, events)
		events.append(BattleEvent.make("hop", bird, null))
		events.append(BattleEvent.make("phase", bird, null, 0, "fall"))


## The next awning is one that still hangs, and not the one it sits on.
func _choose_goal(battle: Battle) -> void:
	for awning: Fighter in awnings:
		if awning.look == "marked":
			awning.look = "whole"
	var free := awnings.filter(func(one: Fighter) -> bool: return not one.is_down() and one != seat)
	goal = battle.pick(free) if not free.is_empty() else null
	if goal != null:
		goal.look = "marked"
