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
		"miniboss_magpie":
			return Magpie.new()
		"boss_crane_colossus":
			return CraneColossus.new()
		"boss_rootbound_idol":
			return RootboundIdol.new()
		"boss_warden_prime":
			return WardenPrime.new()
		"boss_gloam_ray":
			return GloamRay.new()
		"scripted_varek_first_meeting":
			return VarekOnTheDock.new()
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


## A number the boss counts down for everyone to see, or 0.
func count() -> int:
	return 0


## Where a part stands on the battle screen, between its feet.
func spot_of(_part: Fighter) -> Vector2:
	return Vector2.ZERO


## Whether the parts are drawn behind the boss.
func parts_behind() -> bool:
	return false


## Where the boss itself stands, or zero for the usual place.
func own_spot() -> Vector2:
	return Vector2.ZERO


## Which of its looks the boss has now. 0 is the first.
func look() -> int:
	return 0


## Multiplies every blow the boss takes.
func damage_taken(_who: Fighter) -> float:
	return 1.0


## Multiplies every blow that somebody of the party takes.
func damage_dealt(_to: Fighter) -> float:
	return 1.0


## Percent of the party's blows and spells that miss because of it. What cannot miss still hits, and so does light.
func blinds() -> int:
	return 0


## Somebody of the party has used light.
func after_light(_battle: Battle, _events: Array[BattleEvent]) -> void:
	pass


## What the screen says to a blow that the boss takes lightly.
func shrug() -> String:
	return ""


## Somebody has just hit the boss or a part of it, which still stands.
func after_blow(_battle: Battle, _by: Fighter, _who: Fighter, _element: String, _events: Array[BattleEvent]) -> void:
	pass


## Somebody has taken a blow that was meant for a friend.
func after_cover(_battle: Battle, _friend: Fighter, _events: Array[BattleEvent]) -> void:
	pass


func after_hit(_battle: Battle, _who: Fighter, _events: Array[BattleEvent]) -> void:
	pass


func after_status(_battle: Battle, _who: Fighter, _status: String, _events: Array[BattleEvent]) -> void:
	pass
