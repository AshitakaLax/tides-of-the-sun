class_name StatusPage
extends MenuPage
## Everything about one member: picture, numbers and what they have learned.

var _member: PartyMember


func build() -> void:
	if _member == null:
		_member = GameSession.party.members[0]
	add_child(MemberTabs.make(_member, func(member: PartyMember) -> void:
		_member = member
		rebuild()
		MemberTabs.focus_in(self, member)))
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 8)
	columns.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(columns)
	var picture := TextureRect.new()
	picture.texture = CastArt.status(_member.id)
	picture.stretch_mode = TextureRect.STRETCH_KEEP
	columns.add_child(picture)
	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.focus_mode = Control.FOCUS_ALL
	columns.add_child(scroll)
	var facts := VBoxContainer.new()
	facts.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(facts)
	facts.add_child(label(gauges(_member)))
	facts.add_child(label(tr("menu.next_level").format({"xp": Balance.xp_to_next(_member.level) - _member.xp}), DIM))
	var numbers := HFlowContainer.new()
	numbers.add_theme_constant_override("h_separation", 8)
	numbers.add_theme_constant_override("v_separation", 1)
	for stat: String in StatBlock.NAMES:
		if not stat.begins_with("max_"):
			var number := label("%s %d" % [tr("stat." + stat), _member.stat(stat)])
			number.custom_minimum_size.x = 84
			numbers.add_child(number)
	facts.add_child(numbers)
	facts.add_child(label(tr("menu.abilities"), GOLD))
	for id: String in _member.abilities(GameSession.has_flag):
		var ability := Content.ability(id)
		var cost := "  %d MP" % ability.mp if ability.mp > 0 else ""
		facts.add_child(label(ability.display_name + cost))
		facts.add_child(label(ListButton.sentence(ability.effect_text), DIM, true))
