class_name PartyMember
extends RefCounted
## One person or dog of the party as they are now. The design data they come from is shared
## and never changed.

const SLOTS: PackedStringArray = ["weapon", "armor", "accessory"]

var id: String
var level: int = 1
var xp: int = 0
var hp: int = 0
var mp: int = 0
## Slot to gear id. A slot without a piece is missing.
var gear: Dictionary[String, String] = {}


static func create(who: String, at_level: int) -> PartyMember:
	var member := PartyMember.new()
	member.id = who
	member.level = clampi(at_level, 1, Balance.LEVEL_CAP)
	for piece: String in Content.character(who).starting_gear:
		member.gear[Content.gear(piece).slot] = piece
	member.restore()
	return member


func def() -> CharacterDef:
	return Content.character(id)


func stat(stat_name: String) -> int:
	var total := Balance.character_stat(def(), stat_name, level)
	for piece: GearDef in worn():
		total += int(piece.bonus.value(stat_name))
	return total


func worn() -> Array[GearDef]:
	var out: Array[GearDef] = []
	for slot: String in SLOTS:
		if gear.has(slot):
			out.append(Content.gear(gear[slot]))
	return out


func is_down() -> bool:
	return hp <= 0


## A good rest. One that is worth less than a bed (`percent`) takes nothing away from somebody who feels better already.
func restore(percent: int = 100) -> void:
	hp = maxi(hp, ceili(stat("max_hp") * percent / 100.0))
	mp = maxi(mp, ceili(stat("max_mp") * percent / 100.0))


## Someone who has fallen is not healed by this; only a revival brings them back.
func heal(hp_gained: int, mp_gained: int = 0) -> void:
	if not is_down():
		hp = mini(hp + hp_gained, stat("max_hp"))
		mp = mini(mp + mp_gained, stat("max_mp"))


func revive(percent: int) -> void:
	if is_down():
		hp = maxi(1, stat("max_hp") * percent / 100)


## Returns how many levels were gained. HP and MP rise with their maximums.
func gain_xp(amount: int) -> int:
	var old_level := level
	var old_hp := stat("max_hp")
	var old_mp := stat("max_mp")
	var result := Balance.gain_xp(level, xp, amount)
	level = result[0]
	xp = result[1]
	if not is_down():
		hp += stat("max_hp") - old_hp
	mp += stat("max_mp") - old_mp
	return level - old_level


func can_wear(piece: GearDef) -> bool:
	if not piece.wearers.is_empty() and not piece.wearers.has(id):
		return false
	if piece.not_for.has(id):
		return false
	match piece.slot:
		"weapon":
			return piece.tag == def().weapon_tag
		"armor":
			return piece.tag == def().armor_tag
	return true


## What this member can do, in the order it is learned. `has_flag` tells which quests and
## beats are done.
func abilities(has_flag: Callable) -> PackedStringArray:
	var out := PackedStringArray()
	for ability_id: String in def().abilities:
		var ability := Content.ability(ability_id)
		var known := false
		match ability.learn_type:
			"level":
				known = level >= ability.learn_level
			"passive", "field":
				known = true
			"quest":
				known = has_flag.call(Content.quest(ability.learn_quest).done_flag) if ability.learn_quest != "" else false
			"story":
				known = ability.learn_beat != "" and has_flag.call(Content.beat(ability.learn_beat).sets[0])
		if not known:
			known = worn().any(func(piece: GearDef) -> bool: return piece.teaches == ability_id)
		if known:
			out.append(ability_id)
	return out


func to_save() -> Dictionary:
	return {"id": id, "level": level, "xp": xp, "hp": hp, "mp": mp, "gear": gear.duplicate()}


## Returns null when the data does not describe a real member.
static func from_save(data: Dictionary) -> PartyMember:
	var who := str(data.get("id", ""))
	if not Content.has("characters", who) or not data.get("gear") is Dictionary:
		return null
	var member := PartyMember.new()
	member.id = who
	member.level = clampi(int(data.get("level", 1)), 1, Balance.LEVEL_CAP)
	member.xp = maxi(0, int(data.get("xp", 0)))
	var pieces: Dictionary = data["gear"]
	for slot: Variant in pieces:
		var piece := str(pieces[slot])
		if not Content.has("gear", piece) or Content.gear(piece).slot != str(slot):
			return null
		member.gear[str(slot)] = piece
	member.hp = clampi(int(data.get("hp", 0)), 0, member.stat("max_hp"))
	member.mp = clampi(int(data.get("mp", 0)), 0, member.stat("max_mp"))
	return member
