class_name PartyPage
extends MenuPage
## Who fights and who rests. Choosing one member and then another lets the two change places. With Jen's
## relay the last row says which core leads.

var _chosen: int = -1


func build() -> void:
	var hint := label(tr("party.pick") if _chosen < 0 else tr("party.with_whom").format(
			{"name": CastArt.name_of(GameSession.party.members[_chosen].id)}), DIM, true)
	add_child(hint)
	var rows := scroller()
	var members := GameSession.party.members
	for start: int in [0, Party.ACTIVE]:
		if start >= members.size():
			break
		rows.add_child(label(tr("party.active" if start == 0 else "party.bench"), GOLD))
		var grid := GridContainer.new()
		grid.columns = 2
		grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rows.add_child(grid)
		for i: int in range(start, Party.ACTIVE if start == 0 else members.size()):
			if i < members.size():
				grid.add_child(_row(i))
	if Relay.is_here():
		add_child(_core_row(hint))


func go_back() -> bool:
	if _chosen < 0:
		return false
	_choose(_chosen)
	return true


func _row(i: int) -> ListButton:
	var member := GameSession.party.members[i]
	var row := ListButton.make(CastArt.name_of(member.id), tr("menu.level").format({"level": member.level}), face(member.id), true)
	if i == _chosen:
		row.modulate = GOLD
	row.name = member.id
	row.tooltip_text = gauges(member)
	row.pressed.connect(_choose.bind(i))
	return row


func _core_row(hint: Label) -> ListButton:
	var core := Relay.leading()
	var row := ListButton.make(tr("relay.leads").format({"core": Content.key_item(core).display_name}), tr("relay.change"),
			load("res://assets/icons/key_items/%s.png" % core) as Texture2D, true)
	row.name = Relay.ID
	row.focus_entered.connect(func() -> void: hint.text = tr("relay." + core))
	row.pressed.connect(func() -> void:
		Relay.lead_next()
		Sound.play("menu_confirm")
		rebuild()
		(find_child(Relay.ID, true, false) as Button).grab_focus())
	return row


func _choose(i: int) -> void:
	if _chosen < 0:
		_chosen = i
		Sound.play("menu_confirm")
	elif _chosen == i:
		_chosen = -1
	else:
		GameSession.party.swap(_chosen, i)
		_chosen = -1
		Sound.play("menu_confirm")
	rebuild()
	(find_child(GameSession.party.members[i].id, true, false) as Button).grab_focus()
