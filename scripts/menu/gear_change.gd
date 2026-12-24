class_name GearChange
extends RefCounted
## What a piece of gear would change for somebody, tried on a copy, so the numbers are the ones the
## battle will use.


## The numbers of a member that change, by name. An empty `id` takes the slot's piece off.
static func of(member: PartyMember, slot: String, id: String) -> Dictionary[String, int]:
	var trial := PartyMember.from_save(member.to_save())
	if id != "":
		trial.gear[slot] = id
	else:
		trial.gear.erase(slot)
	var out: Dictionary[String, int] = {}
	for stat: String in StatBlock.NAMES:
		if trial.stat(stat) != member.stat(stat):
			out[stat] = trial.stat(stat) - member.stat(stat)
	return out


## Everybody who could wear the piece and does not, with what it would do for them.
static func for_party(id: String) -> Array[String]:
	var out: Array[String] = []
	var piece := Content.gear(id)
	for member: PartyMember in GameSession.party.members:
		if not member.can_wear(piece):
			continue
		if member.gear.get(piece.slot, "") == id:
			out.append(TranslationServer.translate("shop.worn_by").format({"name": CastArt.name_of(member.id)}))
			continue
		var words := PackedStringArray()
		var change := of(member, piece.slot, id)
		for stat: String in change:
			words.append("%s %+d" % [TranslationServer.translate("stat." + stat), change[stat]])
		out.append("%s: %s" % [CastArt.name_of(member.id), ", ".join(words) if not words.is_empty()
				else TranslationServer.translate("shop.no_change")])
	return out
