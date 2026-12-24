class_name TeamScreen
extends Control
## Two doors, two teams. Every friend goes through one of them; pressing a name sends them to the other.
## Ellie and Kate lead, so they stay on their own side.

## The ids of Ellie's team, or nobody when the player wants to think about it.
signal chosen(first: PackedStringArray)

## Who the screen suggests for Kate's side.
const WITH_KATE: PackedStringArray = ["caelen", "tessa"]
const MOST: int = Party.ACTIVE
const LEAST: int = 3
const WIDEST: float = 400.0

var _left: PackedStringArray = []
var _right: PackedStringArray = []
var _safe := Control.new()
var _lines := VBoxContainer.new()
var _hint: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dark := ColorRect.new()
	dark.color = Color(0.05882353, 0.105882354, 0.2, 0.92)
	dark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dark)
	_safe.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_safe)
	_safe.add_child(_lines)
	_lines.add_theme_constant_override("separation", 3)
	resized.connect(_lay_out)
	for member: PartyMember in GameSession.party.members:
		if member.id == "kate" or WITH_KATE.has(member.id) and _right.size() < MOST:
			_right.append(member.id)
		else:
			_left.append(member.id)
	while _left.size() > MOST:
		_right.append(_left[-1])
		_left.remove_at(_left.size() - 1)
	_build("")
	_lay_out()


## Ellie's team as it stands now.
func suggestion() -> PackedStringArray:
	return _left


func _lay_out() -> void:
	ScreenFit.fit(_safe)
	var half := floorf(minf(_safe.size.x - 8.0, WIDEST) / 2.0)
	_lines.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_lines.offset_left = -half
	_lines.offset_right = half
	_lines.offset_top = 6.0


func _build(focus: String, problem: String = "") -> void:
	for child: Node in _lines.get_children():
		_lines.remove_child(child)
		child.queue_free()
	_hint = Label.new()
	_hint.text = tr(problem if problem != "" else "teams.hint")
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.add_theme_color_override("font_color", MenuPage.WORSE if problem != "" else MenuPage.DIM)
	_lines.add_child(_hint)
	var sides := HBoxContainer.new()
	sides.add_theme_constant_override("separation", 8)
	_lines.add_child(sides)
	for team: PackedStringArray in [_left, _right]:
		var side := VBoxContainer.new()
		side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		side.add_theme_constant_override("separation", 1)
		sides.add_child(side)
		var title := Label.new()
		title.text = tr("teams.left" if team == _left else "teams.right")
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		title.add_theme_color_override("font_color", MenuPage.GOLD)
		side.add_child(title)
		for i: int in MOST:
			side.add_child(_row(team[i]) if i < team.size() else _gap())
	var go := Button.new()
	go.name = "go"
	go.text = tr("teams.go")
	go.custom_minimum_size.y = ScreenFit.current_touch_row()
	go.pressed.connect(_go)
	_lines.add_child(go)
	var wanted := _lines.find_child(focus, true, false) as Button if focus != "" else null
	(wanted if wanted != null else go).grab_focus()


func _row(id: String) -> ListButton:
	var member := GameSession.party.member(id)
	var row := ListButton.make(CastArt.name_of(id), tr("menu.level").format({"level": member.level}), MenuPage.face(id), true)
	row.name = id
	row.pressed.connect(send_over.bind(id))
	return row


func _gap() -> Control:
	var gap := Control.new()
	gap.custom_minimum_size.y = ScreenFit.current_touch_row()
	return gap


## Somebody goes through the other door instead.
func send_over(id: String) -> void:
	var from := _left if _left.has(id) else _right
	var to := _right if _left.has(id) else _left
	if Party.LEADERS.has(id):
		Sound.play("menu_error")
		_build(id, "teams.leader")
	elif to.size() >= MOST:
		Sound.play("menu_error")
		_build(id, "teams.full")
	else:
		Sound.play("menu_confirm")
		from.remove_at(from.find(id))
		to.append(id)
		_build(id)


func _go() -> void:
	if mini(_left.size(), _right.size()) < mini(LEAST, GameSession.party.members.size() / 2):
		Sound.play("menu_error")
		_build("go", "teams.few")
		return
	Sound.play("menu_confirm")
	chosen.emit(_left)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel") or event.is_action_pressed("menu"):
		accept_event()
		Sound.play("menu_cancel")
		chosen.emit(PackedStringArray())
