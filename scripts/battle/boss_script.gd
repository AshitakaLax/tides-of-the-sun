class_name BossScript
extends RefCounted
## The part of a boss that numbers cannot say. Each boss extends this and names the document
## it follows.

## Whom the next blow will hit. The screen shows it from the moment it is decided.
var aimed_at: Fighter


static func of(boss: Fighter) -> BossScript:
	match boss.id:
		"boss_old_clamps":
			return OldClamps.new()
	return null


func start(_battle: Battle) -> void:
	pass


func choose(_battle: Battle, _who: Fighter) -> BattleCommand:
	return null


func act(_battle: Battle, _command: BattleCommand, _events: Array[BattleEvent]) -> void:
	pass


## Whether the blow it prepares is meant for one person, so that the screen can point at them.
func shows_aim() -> bool:
	return aimed_at != null


## Which of its looks the boss has now. 0 is the first.
func look() -> int:
	return 0


## Multiplies every blow the boss takes.
func damage_taken(_who: Fighter) -> float:
	return 1.0


func after_hit(_battle: Battle, _who: Fighter, _events: Array[BattleEvent]) -> void:
	pass


func after_status(_battle: Battle, _who: Fighter, _status: String, _events: Array[BattleEvent]) -> void:
	pass
