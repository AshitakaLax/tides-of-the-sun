class_name Bag
extends RefCounted
## What the party carries: items, spare gear, key items and marks.

signal changed

const MOST: int = 99

var marks: int = 0
var items: Dictionary[String, int] = {}
var gear: Dictionary[String, int] = {}
var key_items: PackedStringArray = []


## Adds an item, a piece of gear or a key item. Returns how many fitted.
func add(id: String, count: int = 1) -> int:
	if Content.has("key_items", id):
		if key_items.has(id):
			return 0
		key_items.append(id)
		changed.emit()
		return 1
	var shelf := _shelf(id)
	var fits := clampi(count, 0, MOST - count_of(id))
	if fits > 0:
		shelf[id] = count_of(id) + fits
		changed.emit()
	return fits


## Takes things out. Does nothing and returns false when there are too few.
func remove(id: String, count: int = 1) -> bool:
	if count <= 0 or count_of(id) < count:
		return false
	if key_items.has(id):
		key_items.remove_at(key_items.find(id))
	else:
		var shelf := _shelf(id)
		shelf[id] -= count
		if shelf[id] == 0:
			shelf.erase(id)
	changed.emit()
	return true


func count_of(id: String) -> int:
	if key_items.has(id):
		return 1
	return items.get(id, 0) + gear.get(id, 0)


func pay(price: int) -> bool:
	if price < 0 or marks < price:
		return false
	marks -= price
	changed.emit()
	return true


func earn(amount: int) -> void:
	marks += maxi(0, amount)
	changed.emit()


## Puts a piece of gear from the bag on a member. What they wore goes back into the bag.
func equip(member: PartyMember, id: String) -> bool:
	if gear.get(id, 0) < 1 or not member.can_wear(Content.gear(id)):
		return false
	var slot := Content.gear(id).slot
	var old: String = member.gear.get(slot, "")
	if old != "" and count_of(old) >= MOST:
		return false
	remove(id)
	if old != "":
		add(old)
	member.gear[slot] = id
	_clamp(member)
	return true


func unequip(member: PartyMember, slot: String) -> bool:
	if not member.gear.has(slot) or add(member.gear[slot]) == 0:
		return false
	member.gear.erase(slot)
	_clamp(member)
	return true


## True when the item would do something for this member outside battle.
func is_useful(item: ItemDef, member: PartyMember) -> bool:
	if item.revive_percent > 0:
		return member.is_down()
	if member.is_down():
		return false
	var hurt := member.hp < member.stat("max_hp")
	var tired := member.mp < member.stat("max_mp")
	return (hurt and (item.heal_hp > 0 or item.full_restore)) or (tired and (item.heal_mp > 0 or item.full_restore))


## Uses one item outside battle. Nothing is spent when it would help nobody.
func use(id: String, targets: Array[PartyMember]) -> bool:
	if items.get(id, 0) < 1:
		return false
	var item := Content.item(id)
	var helped := targets.filter(func(member: PartyMember) -> bool: return is_useful(item, member))
	if helped.is_empty() or (item.target == "one_ally" and targets.size() != 1):
		return false
	for member: PartyMember in helped:
		if item.revive_percent > 0:
			member.revive(item.revive_percent)
		elif item.full_restore:
			member.restore()
		else:
			member.heal(item.heal_hp, item.heal_mp)
	remove(id)
	return true


## What a shop pays: half of the price. Nothing for things no shop ever sells.
static func worth(id: String) -> int:
	if Content.has("items", id):
		return Content.item(id).price / 2
	return Content.gear(id).price / 2 if Content.has("gear", id) else 0


func sell(id: String) -> bool:
	if worth(id) == 0 or not remove(id):
		return false
	earn(worth(id))
	return true


func to_save() -> Dictionary:
	return {"marks": marks, "items": items.duplicate(), "gear": gear.duplicate(), "key_items": Array(key_items)}


static func from_save(data: Dictionary) -> Bag:
	var bag := Bag.new()
	bag.marks = maxi(0, int(data.get("marks", 0)))
	for kind: String in ["items", "gear"]:
		var saved: Variant = data.get(kind)
		if not saved is Dictionary:
			return null
		var shelf: Dictionary[String, int] = bag.items if kind == "items" else bag.gear
		for id: Variant in saved:
			if not Content.has(kind, str(id)):
				return null
			shelf[str(id)] = clampi(int(saved[id]), 1, MOST)
	if not data.get("key_items") is Array:
		return null
	for id: Variant in data["key_items"]:
		if not Content.has("key_items", str(id)):
			return null
		bag.key_items.append(str(id))
	return bag


func _shelf(id: String) -> Dictionary[String, int]:
	assert(Content.has("items", id) or Content.has("gear", id), "Unknown thing " + id)
	return items if Content.has("items", id) else gear


func _clamp(member: PartyMember) -> void:
	member.hp = mini(member.hp, member.stat("max_hp"))
	member.mp = mini(member.mp, member.stat("max_mp"))
	changed.emit()
