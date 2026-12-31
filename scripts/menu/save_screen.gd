class_name SaveScreen
extends Control
## The slots, for saving at a bell or a lantern and for loading from the title.

signal _picked(slot: String)

const SLOTS: PackedStringArray = ["slot_1", "slot_2", "slot_3"]
const OTHERS: PackedStringArray = ["auto", "before_the_lock"]
## Room for one person, when there is enough of it.
const APART: float = 24.0

@onready var _title: Label = $Safe/Window/Lines/Title
@onready var _rows: VBoxContainer = $Safe/Window/Lines/Scroll/Rows


func _ready() -> void:
	resized.connect(func() -> void: ScreenFit.fit($Safe as Control))
	ScreenFit.fit($Safe as Control)


## Returns the chosen slot, or an empty text when the player went back.
func pick(saving: bool) -> String:
	if _title.text == "":
		_title.text = tr("save.title" if saving else "load.title")
	var first: Button = null
	for slot: String in SLOTS + (PackedStringArray() if saving else OTHERS):
		var data := SaveFile.read(GameSession.save_dir, slot)
		if data.is_empty() and OTHERS.has(slot):
			continue
		var row := _make_row(slot, data)
		if data.is_empty() and not saving:
			row.modulate.a = 0.5
			row.pressed.connect(Sound.play.bind("menu_error"))
		else:
			row.pressed.connect(func() -> void: _picked.emit(slot))
			first = row if first == null else first
		_rows.add_child(row)
	var back := Button.new()
	back.text = tr("menu.back")
	back.custom_minimum_size.y = ScreenFit.current_touch_row()
	back.pressed.connect(func() -> void: _picked.emit(""))
	_rows.add_child(back)
	(first if first != null else back).grab_focus()
	return await _picked


func choose(slot: String) -> void:
	_picked.emit(slot)


func show_damaged(slot: String) -> void:
	Sound.play("menu_error")
	_title.text = tr("load.damaged").format({"slot": tr("save." + slot)})


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		Sound.play("menu_cancel")
		_picked.emit("")


func _make_row(slot: String, data: Dictionary) -> Button:
	var row := Button.new()
	row.theme_type_variation = "SaveSlot"
	row.custom_minimum_size = Vector2(290, 40)
	var line := HBoxContainer.new()
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 10)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(line)
	var words := VBoxContainer.new()
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(words)
	var name := Label.new()
	name.text = tr("save." + slot)
	name.add_theme_color_override("font_color", MenuPage.GOLD)
	words.add_child(name)
	var about := Label.new()
	words.add_child(about)
	if data.is_empty():
		about.text = tr("save.empty")
		return row
	var minutes := int(float(data.get("playtime", 0.0)) / 60.0)
	name.text += "  %d:%02d" % [minutes / 60, minutes % 60]
	about.text = Content.map(str(data["map"])).display_name if Content.has("maps", str(data.get("map", ""))) else ""
	var faces: Array[TextureRect] = []
	var members: Variant = data.get("party")
	if members is Array:
		for member: Variant in members:
			if member is Dictionary and CastArt.is_cast(str(member.get("id", ""))):
				var face := TextureRect.new()
				face.texture = MenuPage.face(str(member["id"]))
				face.mouse_filter = Control.MOUSE_FILTER_IGNORE
				faces.append(face)
	line.add_child(_group(faces))
	return row


## Everybody beside each other at the right end, closer together the more there are.
static func _group(faces: Array[TextureRect]) -> Control:
	var group := Control.new()
	group.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	group.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for face: TextureRect in faces:
		group.add_child(face)
	group.resized.connect(func() -> void:
		var step := minf(APART, floorf((group.size.x - APART) / maxf(1.0, faces.size() - 1.0)))
		for i: int in faces.size():
			var middle := group.size.x - APART / 2.0 - step * (faces.size() - 1 - i)
			var picture := faces[i].texture.get_size()
			faces[i].position = Vector2(middle - picture.x / 2.0, (group.size.y + APART) / 2.0 - picture.y).floor())
	return group
