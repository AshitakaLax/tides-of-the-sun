class_name PartyPage
extends MenuPage
## Who fights and who rests. Choosing one member and then another lets the two change places.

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
		for i: int in range(start, mini(start + Party.ACTIVE, members.size())):
			grid.add_child(_row(i))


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
