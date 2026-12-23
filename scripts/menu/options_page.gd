class_name OptionsPage
extends MenuPage
## Sound, how battles run, and the way back to the title.

signal title_chosen

const SPEEDS: Array[float] = [0.75, 1.0, 1.5]

var _asking: bool = false


func build() -> void:
	if _asking:
		_build_question()
		return
	var rows := scroller()
	for bus: String in Settings.volumes:
		var row := _add(rows, tr("options." + bus), _volume_text(bus))
		row.pressed.connect(func() -> void:
			Settings.volumes[bus] = (Settings.volumes[bus] + 2) % 12 if Settings.volumes[bus] < 10 else 0
			_changed(row, _volume_text(bus)))
	var mode := _add(rows, tr("options.battle_time"), _mode_text())
	mode.pressed.connect(func() -> void:
		Settings.wait_mode = not Settings.wait_mode
		_changed(mode, _mode_text()))
	var speed := _add(rows, tr("options.battle_speed"), _speed_text())
	speed.pressed.connect(func() -> void:
		Settings.battle_speed = SPEEDS[(SPEEDS.find(Settings.battle_speed) + 1) % SPEEDS.size()]
		_changed(speed, _speed_text()))
	var leave := _add(rows, tr("options.title"), "")
	leave.pressed.connect(func() -> void:
		_asking = true
		rebuild()
		take_focus())
	add_child(label(tr("options.about"), DIM, true))


func go_back() -> bool:
	if not _asking:
		return false
	_asking = false
	rebuild()
	take_focus()
	return true


func _build_question() -> void:
	add_child(label(tr("options.title_question"), Color.TRANSPARENT, true))
	var no := ListButton.make(tr("menu.back"), "", null, true)
	no.pressed.connect(go_back)
	add_child(no)
	var yes := ListButton.make(tr("options.title"), "", null, true)
	yes.pressed.connect(title_chosen.emit)
	add_child(yes)


func _add(rows: VBoxContainer, title: String, value: String) -> ListButton:
	var row := ListButton.make(title, value, null, true)
	rows.add_child(row)
	return row


func _changed(row: ListButton, value: String) -> void:
	Settings.save_all()
	row.set_number(value)
	Sound.play("menu_move")


func _volume_text(bus: String) -> String:
	return str(Settings.volumes[bus]) if Settings.volumes[bus] > 0 else tr("options.off")


func _mode_text() -> String:
	return tr("options.wait" if Settings.wait_mode else "options.active")


func _speed_text() -> String:
	return tr(["options.slow", "options.normal", "options.fast"][maxi(0, SPEEDS.find(Settings.battle_speed))])
