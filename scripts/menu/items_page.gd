class_name ItemsPage
extends MenuPage
## What is in the bag. Items that help outside battle can be used from here.

var _using: String = ""


func build() -> void:
	if _using != "":
		_build_targets()
		return
	var about := label(tr("menu.items_about"), DIM, true)
	var marks := label(tr("menu.marks").format({"count": GameSession.bag.marks}), GOLD)
	marks.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(marks)
	var rows := scroller()
	for id: String in Content.ids("items"):
		if GameSession.bag.count_of(id) > 0:
			_add(rows, id, "items", Content.item(id).effect_text, about)
	for id: String in GameSession.bag.key_items:
		_add(rows, id, "key_items", Content.key_item(id).effect_text, about)
	if rows.get_child_count() == 0:
		rows.add_child(label(tr("menu.empty"), DIM))
	about.custom_minimum_size.y = 26
	add_child(about)


func go_back() -> bool:
	if _using == "":
		return false
	_using = ""
	rebuild()
	take_focus()
	return true


func _add(rows: VBoxContainer, id: String, kind: String, text: String, about: Label) -> void:
	var usable := kind == "items" and _helps_somebody(id)
	var count := "×%d" % GameSession.bag.count_of(id) if kind == "items" else ""
	var row := ListButton.make(EventPlayer.name_of_item(id), count, load("res://assets/icons/%s/%s.png" % [kind, id]) as Texture2D, usable or kind != "items")
	row.focus_entered.connect(func() -> void: about.text = ListButton.sentence(text))
	row.pressed.connect(_on_item.bind(id, usable))
	rows.add_child(row)


func _helps_somebody(id: String) -> bool:
	return GameSession.party.members.any(func(member: PartyMember) -> bool:
		return GameSession.bag.is_useful(Content.item(id), member))


func _on_item(id: String, usable: bool) -> void:
	if not usable:
		Sound.play("menu_error")
	elif Content.item(id).target == "one_ally":
		Sound.play("menu_confirm")
		_using = id
		rebuild()
		take_focus()
	else:
		_use(id, GameSession.party.members)


func _build_targets() -> void:
	add_child(label(tr("menu.use_on").format({"item": Content.item(_using).display_name, "count": GameSession.bag.count_of(_using)}), GOLD))
	var rows := scroller()
	for member: PartyMember in GameSession.party.members:
		var row := ListButton.make(CastArt.name_of(member.id), gauges(member), null, GameSession.bag.is_useful(Content.item(_using), member))
		row.pressed.connect(_use.bind(_using, [member] as Array[PartyMember]))
		rows.add_child(row)


func _use(id: String, on: Array[PartyMember]) -> void:
	var focus := get_viewport().gui_get_focus_owner().get_index()
	if not GameSession.bag.use(id, on):
		Sound.play("menu_error")
		return
	Sound.play("heal")
	if GameSession.bag.count_of(id) == 0:
		_using = ""
	rebuild()
	take_focus()
	if _using != "":
		(first_button(self).get_parent().get_child(focus) as Button).grab_focus()
