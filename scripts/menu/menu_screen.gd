class_name MenuScreen
extends Control
## The pause menu: tabs on the left, one page on the right. Cancel goes back one step at a time.

signal closed
signal title_chosen
## Only while the party is in two teams: the player wants to lead the other one.
signal switch_chosen

## Six of them fill the screen.
const TALLEST_TAB: int = 36
const WIDEST: float = 400.0
const PAGES: PackedStringArray = ["items", "gear", "party", "status", "journal", "options"]
## In the temple the menu button is the way to the other team, so that comes first. Nobody can change
## places with somebody on another map.
const PAGES_APART: PackedStringArray = ["teams", "items", "gear", "status", "journal", "options"]

## Somebody walks alone, and nobody else can be led.
const PAGES_ALONE: PackedStringArray = ["items", "gear", "status", "journal", "options"]

@onready var _tabs: VBoxContainer = $Safe/Columns/Tabs
@onready var _page: PanelContainer = $Safe/Columns/Page

var _open: MenuPage


func _ready() -> void:
	resized.connect(_lay_out)
	_lay_out()
	var pages := PAGES
	if GameSession.party.is_split():
		pages = PAGES_ALONE if GameSession.away.get("locked", false) else PAGES_APART
	for i: int in pages.size():
		var tab := Button.new()
		tab.name = pages[i]
		tab.text = tr("menu." + pages[i])
		tab.custom_minimum_size = Vector2(76, mini(ScreenFit.current_touch_row(), TALLEST_TAB))
		tab.focus_entered.connect(show_page.bind(pages[i]))
		tab.pressed.connect(switch_chosen.emit if pages[i] == "teams" else _enter_page)
		_tabs.add_child(tab)
		_tabs.move_child(tab, i)
	Sound.play("menu_confirm")
	(_tabs.get_child(0) as Button).grab_focus()


func _lay_out() -> void:
	var safe := $Safe as Control
	ScreenFit.fit(safe)
	var half := floorf(minf(safe.size.x - 8.0, WIDEST) / 2.0)
	var columns := $Safe/Columns as Control
	columns.offset_left = -half
	columns.offset_right = half


func show_page(name: String) -> void:
	if _open != null and _open.name == name:
		return
	if _open != null:
		_page.remove_child(_open)
		_open.queue_free()
	match name:
		"items": _open = ItemsPage.new()
		"gear": _open = GearPage.new()
		"party": _open = PartyPage.new()
		"teams": _open = TeamsPage.new()
		"status": _open = StatusPage.new()
		"journal": _open = JournalPage.new()
		"options": _open = OptionsPage.new()
	_open.name = name
	_page.add_child(_open)
	if _open is OptionsPage:
		(_open as OptionsPage).title_chosen.connect(title_chosen.emit)


func _enter_page() -> void:
	Sound.play("menu_confirm")
	_open.take_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel") or event.is_action_pressed("menu"):
		accept_event()
		Sound.play("menu_cancel")
		if event.is_action_pressed("menu") or _tabs.is_ancestor_of(get_viewport().gui_get_focus_owner()):
			closed.emit()
		elif not _open.go_back():
			(_tabs.get_node(NodePath(_open.name)) as Button).grab_focus()
