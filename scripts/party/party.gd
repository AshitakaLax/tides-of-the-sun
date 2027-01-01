class_name Party
extends RefCounted
## Everyone traveling with Ellie. The first four are active, the rest are on the bench.
##
## In the Temple of Two Hands the party splits into two teams, each with a leader. Then the first
## `team` members are the ones the player leads, and the others wait on another map.

const ACTIVE: int = 4
## Who walks in front, if they are there.
const LEADERS: PackedStringArray = ["ellie", "kate"]

var members: Array[PartyMember] = []
## How many are in the team the player leads now, or 0 while everybody is together.
var team: int = 0
## The order of everybody before the party split.
var _before: PackedStringArray = []


func active() -> Array[PartyMember]:
	return members.slice(0, team if is_split() else ACTIVE)


## Ellie leads on the map, whoever fights: she first, then the others of the active four.
func walkers() -> Array[PartyMember]:
	var out: Array[PartyMember] = active()
	for id: String in LEADERS:
		if is_here(id):
			out.erase(member(id))
			out.push_front(member(id))
			break
	return out.slice(0, active().size())


func bench() -> Array[PartyMember]:
	return members.slice(members.size() if is_split() else ACTIVE)


func is_split() -> bool:
	return team > 0


## The team that waits elsewhere.
func others() -> Array[PartyMember]:
	return members.slice(team if is_split() else members.size())


## Whether somebody is with the party, or in the team the player leads.
func is_here(id: String) -> bool:
	return has(id) and not others().has(member(id))


## Parts the party in two. The player leads those in `first`.
func split(first: PackedStringArray) -> void:
	_before = PackedStringArray(members.map(func(one: PartyMember) -> String: return one.id))
	var go := members.filter(func(one: PartyMember) -> bool: return first.has(one.id))
	var stay := members.filter(func(one: PartyMember) -> bool: return not first.has(one.id))
	assert(not go.is_empty() and not stay.is_empty(), "Two teams need somebody in each")
	members.assign(go + stay)
	team = go.size()


## The other team is led now.
func change_team() -> void:
	if is_split():
		var other := members.size() - team
		members.assign(members.slice(team) + members.slice(0, team))
		team = other


## Everybody is together again, in the order they had.
func unite() -> void:
	if is_split():
		team = 0
		members.sort_custom(func(a: PartyMember, b: PartyMember) -> bool:
			return _before.find(a.id) < _before.find(b.id))


func member(id: String) -> PartyMember:
	for one: PartyMember in members:
		if one.id == id:
			return one
	return null


func has(id: String) -> bool:
	return member(id) != null


## Someone joins at the party's average level, and never below their own joining level.
func join(id: String) -> PartyMember:
	if has(id):
		return member(id)
	var one := PartyMember.create(id, maxi(average_level(), Content.character(id).join_level))
	members.append(one)
	return one


func leave(id: String) -> PartyMember:
	var one := member(id)
	members.erase(one)
	return one


func average_level() -> int:
	if members.is_empty():
		return 1
	var total := 0
	for one: PartyMember in members:
		total += one.level
	return total / members.size()


## Brings somebody from the bench to the front for a battle the story gives them. The last of the
## active four who is not in `keep` makes room.
func call_up(id: String, keep: PackedStringArray = []) -> void:
	var from := members.find(member(id))
	if from < ACTIVE or is_split():
		return
	for i: int in range(ACTIVE - 1, -1, -1):
		if not keep.has(members[i].id):
			swap(i, from)
			return


## Somebody of the active four lets the first one on the bench take their place.
func step_back(id: String) -> void:
	var from := members.find(member(id))
	if from >= 0 and from < ACTIVE and members.size() > ACTIVE and not is_split():
		swap(from, ACTIVE)


func swap(a: int, b: int) -> void:
	var one := members[a]
	members[a] = members[b]
	members[b] = one


## Everyone gets the full amount, on the bench or not. Returns the ids of those who leveled up.
func gain_xp(amount: int) -> PackedStringArray:
	var up := PackedStringArray()
	for one: PartyMember in members:
		if one.gain_xp(amount) > 0:
			up.append(one.id)
	return up


## A story beat gives each member a quarter of what their own level needs.
func gain_beat_xp() -> PackedStringArray:
	var up := PackedStringArray()
	for one: PartyMember in members:
		if one.gain_xp(Balance.beat_xp(one.level)) > 0:
			up.append(one.id)
	return up


func restore(percent: int = 100) -> void:
	for one: PartyMember in members:
		one.restore(percent)


## What `to_save` leaves out: how the party is split. Empty while it is together.
func split_to_save() -> Dictionary:
	return {"team": team, "before": Array(_before)} if is_split() else {}


## False when the numbers cannot be right.
func split_from_save(data: Dictionary) -> bool:
	var size := int(data.get("team", 0))
	if size <= 0 or size >= members.size() or not data.get("before") is Array:
		return false
	team = size
	_before = PackedStringArray(data["before"] as Array)
	return true


func to_save() -> Array:
	return members.map(func(one: PartyMember) -> Dictionary: return one.to_save())


static func from_save(data: Array) -> Party:
	var party := Party.new()
	for row: Variant in data:
		var one := PartyMember.from_save(row) if row is Dictionary else null
		if one == null or party.has(one.id):
			return null
		party.members.append(one)
	return party if not party.members.is_empty() else null
