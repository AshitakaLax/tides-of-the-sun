class_name BattleMenu
extends Control
## Commands, the lists behind them, and the choice of a target. Keys, gamepad and touch all work.

signal chosen(command: BattleCommand)

const COMMANDS: PackedStringArray = ["attack", "ability", "item", "defend"]
## A tap this close to the middle of a fighter means that fighter.
const TAP_REACH: float = 34.0

@onready var _commands: GridContainer = $Commands
@onready var _list: PanelContainer = $List
@onready var _entries: VBoxContainer = $List/Lines/Scroll/Entries
@onready var _about: Label = $List/Lines/About
@onready var _catcher: Control = $Catcher
@onready var _hint: Label = $Hint

var _screen: BattleScreen
var _who: Fighter
var _last: Dictionary[String, int] = {}
## The command being aimed, and what it may hit.
var _aiming: BattleCommand
var _possible: Array[Fighter] = []
var _all: bool = false
var _index: int = 0
var _pointers: Array[Sprite2D] = []


func _ready() -> void:
	for command: String in COMMANDS:
		var button := Button.new()
		button.name = command
		button.text = tr("battle." + command)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.size_flags_vertical = Control.SIZE_EXPAND_FILL
		button.pressed.connect(_on_command.bind(command))
		_commands.add_child(button)
	# Two rows of 36 fit under the fighters. Only a very dense display needs more.
	_commands.offset_top = _commands.offset_bottom - maxf(73.0, ScreenFit.current_touch_row() * 2.0 + 1.0)
	_catcher.gui_input.connect(_on_tap)
	close()


func open(screen: BattleScreen, who: Fighter) -> void:
	_screen = screen
	_who = who
	_stop_aiming()
	_list.hide()
	_commands.show()
	(_commands.get_child(_last.get(who.id, 0)) as Button).grab_focus()


func close() -> void:
	_stop_aiming()
	_commands.hide()
	_list.hide()
	_who = null


func _unhandled_input(event: InputEvent) -> void:
	if _who == null:
		return
	if event.is_action_pressed("cancel"):
		accept_event()
		_go_back()
	elif _aiming != null:
		if event.is_action_pressed("confirm"):
			accept_event()
			_fire()
		else:
			for move: String in ["move_left", "move_up", "move_right", "move_down"]:
				if event.is_action_pressed(move):
					accept_event()
					_point(_index + (1 if ["move_right", "move_down"].has(move) else -1))


func _on_command(command: String) -> void:
	Sound.play("menu_confirm")
	_last[_who.id] = COMMANDS.find(command)
	match command:
		"attack":
			_aim(BattleCommand.make("attack", _who), "one_enemy")
		"defend":
			chosen.emit(BattleCommand.make("defend", _who))
		"ability":
			_open_list(_ability_ids(), "ability", _screen.battle.syncs_of(_who))
		"item":
			_open_list(_item_ids(), "item")


func _ability_ids() -> PackedStringArray:
	var out := PackedStringArray()
	for id: String in _who.abilities:
		if not ["passive", "field"].has(Content.ability(id).learn_type):
			out.append(id)
	return out


func _item_ids() -> PackedStringArray:
	var out := PackedStringArray()
	for id: String in Content.ids("items"):
		if _screen.battle.items.get(id, 0) > 0:
			out.append(id)
	return out


## Sea-Syncs stand above the member's own abilities.
func _open_list(ids: PackedStringArray, kind: String, syncs: PackedStringArray = []) -> void:
	for old: Node in _entries.get_children():
		_entries.remove_child(old)
		old.queue_free()
	for id: String in syncs:
		_add_sync(id)
	for id: String in ids:
		var ability := Content.ability(id) if kind == "ability" else null
		var name := ability.display_name if ability != null else Content.item(id).display_name
		var number := str(_who.cost(ability)) if ability != null else "×%d" % _screen.battle.items[id]
		var icon := "res://assets/icons/elements/%s.png" % ability.element if ability != null else \
				"res://assets/icons/items/%s.png" % id
		var usable := ability == null or (_who.mp >= _who.cost(ability) and not _who.has_status("bound"))
		var entry := ListButton.make(name, number, load(icon) as Texture2D, usable)
		entry.focus_entered.connect(func() -> void:
			_about.text = ListButton.sentence(ability.effect_text if ability != null else Content.item(id).effect_text))
		entry.pressed.connect(_on_entry.bind(kind, id, usable))
		_entries.add_child(entry)
	if ids.is_empty() and syncs.is_empty():
		_about.text = tr("battle.nothing")
		var back := ListButton.make(tr("menu.back"), "", null, true)
		back.pressed.connect(_go_back)
		_entries.add_child(back)
	_list.show()
	(_entries.get_child(0) as Button).grab_focus()


func _add_sync(id: String) -> void:
	var def := Content.sea_sync(id)
	var problem := _screen.battle.sync_problem(_who, id)
	var entry := ListButton.make(def.display_name, str(SeaSyncs.cost(def, _who)),
			load("res://assets/icons/elements/water.png") as Texture2D, problem == "")
	entry.add_theme_color_override("font_color", Color("#7FE3F5"))
	var names := PackedStringArray()
	for partner: Fighter in _screen.battle.partners(id):
		if partner != _who:
			names.append(partner.display_name)
	entry.focus_entered.connect(func() -> void:
		_about.text = tr("battle.sync_with").format({"names": " + ".join(names)}) + " " + (
				ListButton.sentence(def.effect_text) if problem == "" else tr("battle.sync_" + problem)))
	entry.pressed.connect(_on_entry.bind("sync", id, problem == ""))
	_entries.add_child(entry)


func _on_entry(kind: String, id: String, usable: bool) -> void:
	if not usable:
		Sound.play("menu_error")
		return
	Sound.play("menu_confirm")
	if kind == "sync":
		_aim(BattleCommand.make("sync", _who, [], id), Content.sea_sync(id).target)
	elif kind == "ability":
		_aim(BattleCommand.make("ability", _who, [], id), Content.ability(id).target)
	else:
		var item := Content.item(id)
		if item.escape:
			var command := BattleCommand.make("item", _who, [], id)
			if _screen.battle.problem_with(command) == "":
				chosen.emit(command)
			else:
				Sound.play("menu_error")
				_about.text = tr("battle.no_escape")
			return
		_aim(BattleCommand.make("item", _who, [], id), item.target, item.revive_percent > 0)


func _aim(command: BattleCommand, target_kind: String, revives: bool = false) -> void:
	_possible = _screen.battle.choices(_who, target_kind, revives)
	if target_kind == "random_enemies":
		_possible = _screen.battle.whole(_possible)
	if _possible.is_empty():
		Sound.play("menu_error")
		return
	_aiming = command
	_all = not target_kind.begins_with("one_")
	_list.hide()
	_commands.hide()
	_catcher.show()
	get_viewport().gui_release_focus()
	var start := 0
	if command.kind == "item" or target_kind == "one_ally":
		start = maxi(0, _possible.find(_who))
	_point(start)


func _point(index: int) -> void:
	_index = posmod(index, _possible.size())
	for pointer: Sprite2D in _pointers:
		pointer.queue_free()
	_pointers.clear()
	for one: Fighter in (_possible if _all else [_possible[_index]] as Array[Fighter]):
		var view := _screen.view_of(one)
		var pointer := Sprite2D.new()
		pointer.texture = load("res://assets/ui/cursor.png") as Texture2D
		pointer.position = view.middle() - Vector2(view.frame_size().x / 2.0 + 10, 0)
		pointer.z_index = 15
		view.get_parent().add_child(pointer)
		_pointers.append(pointer)
	_hint.text = tr("battle.everyone") if _all and _possible.size() > 1 else _possible[_index].display_name
	_screen.point_out(null if _all else _possible[_index])
	_hint.show()
	Sound.play("menu_move")


func _fire() -> void:
	var command := _aiming
	if _all:
		command.targets = _possible.duplicate()
	else:
		command.targets = [_possible[_index]]
	Sound.play("menu_confirm")
	_stop_aiming()
	chosen.emit(command)


func _on_tap(event: InputEvent) -> void:
	if _aiming == null or not (event is InputEventMouseButton and event.is_pressed()):
		return
	_catcher.accept_event()
	var tap := _catcher.get_global_transform() * (event as InputEventMouseButton).position
	var best := -1
	var closest := TAP_REACH
	for i: int in _possible.size():
		var view := _screen.view_of(_possible[i])
		var away := view.get_global_transform().origin - Vector2(0, view.frame_size().y / 2.0)
		if away.distance_to(tap) < maxf(closest, view.frame_size().x / 2.0):
			closest = away.distance_to(tap)
			best = i
	if best >= 0:
		_point(best)
		_fire()
	else:
		_go_back()


func _go_back() -> void:
	if _aiming == null and not _list.visible:
		return
	Sound.play("menu_cancel")
	open(_screen, _who)


func _stop_aiming() -> void:
	_aiming = null
	for pointer: Sprite2D in _pointers:
		pointer.queue_free()
	_pointers.clear()
	if is_node_ready():
		_catcher.hide()
		_hint.hide()
	if _screen != null:
		_screen.point_out(null)
