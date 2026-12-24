class_name MemberTabs
extends HFlowContainer
## The faces of the party in a row. Choosing one shows that member's page.


static func make(shown: PartyMember, chosen: Callable) -> MemberTabs:
	var row := MemberTabs.new()
	row.add_theme_constant_override("h_separation", 2)
	row.add_theme_constant_override("v_separation", 0)
	for member: PartyMember in GameSession.party.members:
		var button := Button.new()
		button.icon = MenuPage.face(member.id)
		button.custom_minimum_size = Vector2(40, ScreenFit.current_touch_row())
		button.tooltip_text = CastArt.name_of(member.id)
		button.modulate = Color.WHITE if member == shown else Color(0.6, 0.6, 0.7)
		button.pressed.connect(chosen.bind(member))
		button.focus_entered.connect(func() -> void:
			if member != shown:
				chosen.call_deferred(member))
		row.add_child(button)
	var name := Label.new()
	name.text = "  %s  %s" % [CastArt.name_of(shown.id), row.tr("menu.level").format({"level": shown.level})]
	name.add_theme_color_override("font_color", MenuPage.GOLD)
	row.add_child(name)
	return row


## Puts the focus back on a member after the page was built again.
static func focus_in(page: MenuPage, member: PartyMember) -> void:
	var row := page.get_child(0) as MemberTabs
	# A list of the page may have opened in the meantime.
	if row == null:
		return
	(row.get_child(GameSession.party.members.find(member)) as Button).grab_focus()
