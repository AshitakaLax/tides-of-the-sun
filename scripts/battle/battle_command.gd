class_name BattleCommand
extends RefCounted
## One decision: who does what to whom.

## attack, ability, item or defend. Enemies also use move, for their own abilities.
var kind: String
var who: Fighter
## The ability, item or enemy move.
var id: String
var targets: Array[Fighter] = []
## Seconds until it happens.
var delay: float = 0.0
var power: int = Balance.BASIC_ATTACK_POWER


static func make(what: String, by: Fighter, on: Array[Fighter] = [], which: String = "") -> BattleCommand:
	var command := BattleCommand.new()
	command.kind = what
	command.who = by
	command.targets = on
	command.id = which
	return command
