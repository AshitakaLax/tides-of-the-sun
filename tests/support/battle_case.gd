class_name BattleCase
extends TestCase
## What the tests of the battle rules share: a battle, somebody's turn, and what came of it.

var bag := Bag.new()


func _battle(who: Dictionary, foes: Dictionary, rng_seed: int = 5, wears: Dictionary = {}) -> Battle:
	var members: Array[PartyMember] = []
	for id: String in who:
		members.append(PartyMember.create(id, who[id]))
		if wears.has(id):
			members[-1].gear["accessory"] = wears[id]
	var groups: Array[EnemyGroup] = []
	for id: String in foes:
		var group := EnemyGroup.new()
		group.enemy = id
		group.count = foes[id]
		groups.append(group)
	return Battle.create(members, groups, bag, func(flag: String) -> bool: return flag == SeaSyncs.TAUGHT, rng_seed)


## Makes it somebody's turn at once.
## An enemy takes it at once, so `chooses` is false for them.
func _ready_for(battle: Battle, id: String, chooses: bool = true) -> void:
	for i: int in 200:
		for one: Fighter in battle.everyone():
			if one.id == id:
				one.atb = 99.9
			elif one.atb > 60.0:
				one.atb = 0.0
		battle.tick(0.02)
		if battle.chooser() != null and battle.chooser().id == id:
			return
		if not chooses and battle.everyone().filter(func(one: Fighter) -> bool: return one.id == id)[0].turns_taken > 0:
			return
		if battle.chooser() != null:
			battle.give(BattleCommand.make("defend", battle.chooser()))


func _use(battle: Battle, id: String, kind: String, what: String = "", on: Array[Fighter] = []) -> Array[BattleEvent]:
	_ready_for(battle, id)
	var command := BattleCommand.make(kind, battle.chooser(), on, what)
	equal(battle.problem_with(command), "", "%s can use %s" % [id, what if what != "" else kind])
	battle.give(command)
	for i: int in 200:
		var events := battle.tick(0.02)
		if events.any(func(one: BattleEvent) -> bool: return one.kind == "act" and one.who == command.who):
			return events
	return []


func _of(events: Array[BattleEvent], kind: String) -> Array[BattleEvent]:
	return events.filter(func(one: BattleEvent) -> bool: return one.kind == kind)
