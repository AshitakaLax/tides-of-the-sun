class_name PartyPage
extends MenuPage
## Who fights and who rests. Choosing one member and then another lets the two change places. With Jen's
## relay the last row says which core leads.

## As many cards beside each other, so that nine people need no scrolling.
const COLUMNS: int = 5
const CARD: Vector2 = Vector2(42, 58)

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
		grid.columns = COLUMNS
		grid.add_theme_constant_override("h_separation", 2)
		grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rows.add_child(grid)
		for i: int in range(start, Party.ACTIVE if start == 0 else members.size()):
			if i < members.size():
				grid.add_child(_card(i))
			else:
				break
		# Four cards are as wide as five.
		while grid.get_child_count() < COLUMNS:
			var gap := Control.new()
			gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			gap.custom_minimum_size = CARD
			grid.add_child(gap)
	if Relay.is_here():
		add_child(_core_row(hint))


func go_back() -> bool:
	if _chosen < 0:
		return false
	_choose(_chosen)
	return true


## The person, the name and the level below each other.
func _card(i: int) -> Button:
	var member := GameSession.party.members[i]
	var card := Button.new()
	card.name = member.id
	card.custom_minimum_size = CARD
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.tooltip_text = gauges(member)
	card.pressed.connect(_choose.bind(i))
	if i == _chosen:
		card.modulate = GOLD
	var lines := VBoxContainer.new()
	lines.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 1)
	lines.alignment = BoxContainer.ALIGNMENT_END
	lines.add_theme_constant_override("separation", 0)
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(lines)
	var picture := TextureRect.new()
	picture.texture = face(member.id)
	picture.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lines.add_child(picture)
	for text: String in [CastArt.name_of(member.id), tr("menu.level").format({"level": member.level})]:
		var line := label(text, Color.TRANSPARENT if lines.get_child_count() == 1 else DIM)
		line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lines.add_child(line)
	return card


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
