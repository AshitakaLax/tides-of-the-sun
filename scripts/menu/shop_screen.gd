class_name ShopScreen
extends Control
## Buying things. What is on the shelf depends on the story.

signal closed

@onready var _title: Label = $Safe/Window/Lines/Head/Title
@onready var _marks: Label = $Safe/Window/Lines/Head/Marks
@onready var _rows: VBoxContainer = $Safe/Window/Lines/Scroll/Rows
@onready var _about: Label = $Safe/Window/Lines/About

var _prices: Dictionary[ListButton, int] = {}
var _shop: ShopDef


func _ready() -> void:
	resized.connect(func() -> void: ScreenFit.fit($Safe as Control))
	ScreenFit.fit($Safe as Control)


## What a shop sells at this point of the story.
static func stock(shop: ShopDef) -> Array[ShopEntry]:
	return shop.stock.filter(func(entry: ShopEntry) -> bool:
		return ((entry.from_flag == "" or GameSession.has_flag(entry.from_flag))
				and (entry.until_flag == "" or not GameSession.has_flag(entry.until_flag))))


func on_sale() -> Array[ShopEntry]:
	return stock(_shop)


static func buy(entry: ShopEntry) -> bool:
	if GameSession.bag.count_of(entry.item) >= Bag.MOST or not GameSession.bag.pay(entry.price):
		return false
	GameSession.bag.add(entry.item)
	return true


func open(id: String) -> void:
	var shop := Content.shop(id)
	_shop = shop
	_title.text = shop.display_name
	for entry: ShopEntry in stock(shop):
		var kind := "items" if Content.has("items", entry.item) else "gear"
		var text := Content.item(entry.item).effect_text if kind == "items" else Content.gear(entry.item).effect_text
		var row := ListButton.make(EventPlayer.name_of_item(entry.item), tr("menu.marks").format({"count": entry.price}),
				load("res://assets/icons/%s/%s.png" % [kind, entry.item]) as Texture2D, true)
		row.focus_entered.connect(func() -> void: _show_about(text, entry.item))
		row.pressed.connect(func() -> void:
			Sound.play("item_get" if buy(entry) else "menu_error")
			_show_about(text, entry.item)
			_refresh())
		_prices[row] = entry.price
		_rows.add_child(row)
	var leave := Button.new()
	leave.text = tr("shop.leave")
	leave.custom_minimum_size.y = ScreenFit.current_touch_row()
	leave.pressed.connect(closed.emit)
	_rows.add_child(leave)
	_refresh()
	(_rows.get_child(0) as Button).grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		Sound.play("menu_cancel")
		closed.emit()


func _show_about(text: String, item: String) -> void:
	_about.text = "%s %s" % [ListButton.sentence(text), tr("shop.have").format({"count": GameSession.bag.count_of(item)})]


func _refresh() -> void:
	_marks.text = tr("menu.marks").format({"count": GameSession.bag.marks})
	for row: ListButton in _prices:
		row.set_usable(GameSession.bag.marks >= _prices[row])
