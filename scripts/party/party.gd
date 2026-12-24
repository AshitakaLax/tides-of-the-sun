class_name Party
extends RefCounted
## Everyone traveling with Ellie. The first four are active, the rest are on the bench.

const ACTIVE: int = 4

var members: Array[PartyMember] = []


func active() -> Array[PartyMember]:
	return members.slice(0, ACTIVE)


## Ellie leads on the map, whoever fights: she first, then the others of the active four.
func walkers() -> Array[PartyMember]:
	var out: Array[PartyMember] = active()
	var leader := member("ellie")
	if leader != null and out[0] != leader:
		out.erase(leader)
		out.push_front(leader)
	return out.slice(0, ACTIVE)


func bench() -> Array[PartyMember]:
	return members.slice(ACTIVE)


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
	if from < ACTIVE:
		return
	for i: int in range(ACTIVE - 1, -1, -1):
		if not keep.has(members[i].id):
			swap(i, from)
			return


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


func restore() -> void:
	for one: PartyMember in members:
		one.restore()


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
