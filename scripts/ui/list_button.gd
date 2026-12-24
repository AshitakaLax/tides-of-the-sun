class_name ListButton
extends Button
## A row of a list: picture, name, and a number at the right end.

var _number: Label


static func make(title: String, number: String, picture: Texture2D, usable: bool) -> ListButton:
	var button := ListButton.new()
	button.text = title
	button.icon = picture
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.custom_minimum_size = Vector2(0, ScreenFit.current_touch_row())
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button._number = Label.new()
	button._number.text = number
	button._number.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	button._number.offset_right = -8
	button._number.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	button._number.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	button.add_child(button._number)
	button.set_usable(usable)
	return button


## An effect the way the documents write it, "cures blind and guard_break", as a sentence for players.
static func sentence(effect: String) -> String:
	if effect == "":
		return ""
	for found: RegExMatch in RegEx.create_from_string("[a-z]+(_[a-z]+)+").search_all(effect):
		var id := found.get_string()
		var name: String
		if Content.has("abilities", id):
			name = Content.ability(id).display_name
		elif StatBlock.NAMES.has(id):
			name = TranslationServer.translate("stat." + id)
		else:
			name = String(TranslationServer.translate("status." + id)).to_lower()
		effect = effect.replace(id, name)
	return effect[0].to_upper() + effect.substr(1) + ("" if effect[-1] in [".", "!", "?"] else ".")


## Rows that cannot be used stay in the list, but dim, so the player can read what they do.
func set_usable(usable: bool) -> void:
	modulate = Color.WHITE if usable else Color(1, 1, 1, 0.5)


func set_number(number: String) -> void:
	_number.text = number
