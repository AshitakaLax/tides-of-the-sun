class_name Ambush
extends RefCounted
## In some wild places something jumps out at the party after a while, besides the groups that can be seen
## on the map. A map marks such a place with `ambush`, and names the encounters that live there.
##
## The clock runs while Ellie is in such a place and the player could walk. It stands still in menus, in talks,
## in scenes and everywhere else. Going away and coming back does not wind it up again.

const SOONEST: float = 40.0
const LATEST: float = 100.0
## Seconds of peace at least after any battle.
const BREATH: float = 20.0

var _left: float = randf_range(SOONEST, LATEST)


## Lets time go by. Returns the encounter that jumps out now, or nothing.
func wait(map: GameMap, cell: Vector2i, seconds: float) -> String:
	var here := lurking(map, cell)
	# The groups are weighed for a whole party, not for half of one or for somebody who walks alone.
	if here.is_empty() or not GameSession.away.is_empty():
		return ""
	_left -= seconds
	if _left > 0.0:
		return ""
	_left = randf_range(SOONEST, LATEST)
	return Array(here).pick_random()


## The encounters that wait at a cell. Groups that Kate made friends with keep their friends away as well.
static func lurking(map: GameMap, cell: Vector2i) -> PackedStringArray:
	var out := PackedStringArray()
	for thing: MapThing in map.things:
		if thing.kind == "ambush" and thing.present and thing.area.has_point(cell):
			for encounter: String in thing.words["encounters"].split(","):
				if not map.things.any(func(one: MapThing) -> bool: return one.id == encounter and GameMap.is_friend(one)):
					out.append(encounter)
	return out


func rest() -> void:
	_left = maxf(_left, BREATH)
