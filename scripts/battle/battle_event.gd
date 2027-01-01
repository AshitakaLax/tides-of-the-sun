class_name BattleEvent
extends RefCounted
## Something that happened, for the battle screen to show. The rules never wait for it.

## act, damage, miss, heal, mp, shield, status, boost, cured, fall, revive, cover, skip, steal, fled,
## flee_failed, aim, phase, part, hop, grab, release, join, sync_wait, sync_off, no_effect, escaped,
## counter, scan, guard, drain, read, mirage, mirage_gone, refracts, refracted, shield_gone, vow, drag, over, won or lost.
var kind: String
var who: Fighter
var target: Fighter
var amount: int = 0
## The ability, item, status or phase it is about.
var id: String = ""
## weak, resisted, shielded or high_up, for damage.
var note: String = ""


static func make(what: String, by: Fighter, on: Fighter = null, how_much: int = 0, which: String = "") -> BattleEvent:
	var event := BattleEvent.new()
	event.kind = what
	event.who = by
	event.target = on
	event.amount = how_much
	event.id = which
	return event
