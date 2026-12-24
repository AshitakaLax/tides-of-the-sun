class_name GearPage
extends MenuPage
## What everyone wears. Choosing a slot shows what else fits, and how it changes the numbers.

const SLOTS: PackedStringArray = ["weapon", "armor", "accessory"]

var _member: PartyMember
var _slot: String = ""


func build() -> void:
	if _member == null:
		_member = GameSession.party.members[0]
	if _slot != "":
		_build_choices()
		return
	add_child(MemberTabs.make(_member, func(member: PartyMember) -> void:
		if _slot != "":
			return
		_member = member
		rebuild()
		MemberTabs.focus_in(self, member)))
	var about := label("", DIM, true)
	about.custom_minimum_size.y = 26
	for slot: String in SLOTS:
		var id: String = _member.gear.get(slot, "")
		var row := ListButton.make(EventPlayer.name_of_item(id) if id != "" else tr("menu.nothing_worn"), tr("menu." + slot),
				_icon(id), true)
		row.focus_entered.connect(func() -> void: about.text = ListButton.sentence(Content.gear(id).effect_text) if id != "" else "")
		row.pressed.connect(_open_slot.bind(slot))
		add_child(row)
	add_child(about)


func go_back() -> bool:
	if _slot == "":
		return false
	_open_slot("")
	return true


func _open_slot(slot: String) -> void:
	Sound.play("menu_confirm")
	var before := SLOTS.find(_slot)
	_slot = slot
	rebuild()
	if slot != "":
		take_focus()
	else:
		(get_child(1 + before) as Button).grab_focus()


func _build_choices() -> void:
	add_child(label("%s: %s" % [CastArt.name_of(_member.id), tr("menu." + _slot)], GOLD))
	var change := HFlowContainer.new()
	change.custom_minimum_size.y = 26
	var about := label("", DIM, true)
	about.custom_minimum_size.y = 26
	var rows := scroller()
	for id: String in GameSession.bag.gear:
		if Content.gear(id).slot == _slot and _member.can_wear(Content.gear(id)):
			var row := ListButton.make(Content.gear(id).display_name, "×%d" % GameSession.bag.count_of(id), _icon(id), true)
			row.focus_entered.connect(func() -> void:
				about.text = ListButton.sentence(Content.gear(id).effect_text)
				_show_change(change, id))
			row.pressed.connect(func() -> void:
				GameSession.bag.equip(_member, id)
				_open_slot(""))
			rows.add_child(row)
	if _slot == "accessory" and _member.gear.has(_slot):
		var off := ListButton.make(tr("menu.take_off"), "", null, true)
		off.focus_entered.connect(func() -> void:
			about.text = ""
			_show_change(change, ""))
		off.pressed.connect(func() -> void:
			GameSession.bag.unequip(_member, _slot)
			_open_slot(""))
		rows.add_child(off)
	if rows.get_child_count() == 0:
		var back := ListButton.make(tr("menu.nothing_fits"), "", null, true)
		back.pressed.connect(_open_slot.bind(""))
		rows.add_child(back)
	add_child(change)
	add_child(about)


## Tries the piece on a copy, so the numbers are the ones the battle will use.
func _show_change(under: HFlowContainer, id: String) -> void:
	for old: Node in under.get_children():
		old.queue_free()
	var trial := PartyMember.from_save(_member.to_save())
	if id != "":
		trial.gear[_slot] = id
	else:
		trial.gear.erase(_slot)
	for stat: String in StatBlock.NAMES:
		var by := trial.stat(stat) - _member.stat(stat)
		if by != 0:
			under.add_child(label("%s %+d  " % [tr("stat." + stat), by], BETTER if by > 0 else WORSE))


func _icon(id: String) -> Texture2D:
	return load("res://assets/icons/gear/%s.png" % id) as Texture2D if id != "" else null
