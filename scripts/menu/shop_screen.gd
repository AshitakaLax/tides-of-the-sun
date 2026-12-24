class_name ShopScreen
extends Control
## Buying and selling. What is on the shelf depends on the story. For gear, the lines at the bottom
## say what it would change for everybody who can wear it.

signal closed

## The winner of the Great Canopy Race pays less everywhere in Port Brass.
const DISCOUNT_FLAG: String = "sq_great_canopy_race_done"
const DISCOUNT_ISLAND: String = "port_brass"

@onready var _title: Label = $Safe/Window/Lines/Head/Title
@onready var _marks: Label = $Safe/Window/Lines/Head/Marks
@onready var _rows: VBoxContainer = $Safe/Window/Lines/Scroll/Rows
@onready var _about: Label = $Safe/Window/Lines/About
@onready var _wearers: Label = $Safe/Window/Lines/Wearers
@onready var _buy: Button = $Safe/Window/Lines/Foot/Buy
@onready var _sell: Button = $Safe/Window/Lines/Foot/Sell
@onready var _leave: Button = $Safe/Window/Lines/Foot/Leave

var _shop: ShopDef
var _selling: bool = false


func _ready() -> void:
	resized.connect(func() -> void: ScreenFit.fit($Safe as Control))
	ScreenFit.fit($Safe as Control)
	for button: Button in [_buy, _sell, _leave]:
		button.custom_minimum_size.y = ScreenFit.current_touch_row()
	_buy.pressed.connect(_switch.bind(false))
	_sell.pressed.connect(_switch.bind(true))
	_leave.pressed.connect(closed.emit)


## What a shop sells at this point of the story.
static func stock(shop: ShopDef) -> Array[ShopEntry]:
	return shop.stock.filter(func(entry: ShopEntry) -> bool:
		return ((entry.from_flag == "" or GameSession.has_flag(entry.from_flag))
				and (entry.until_flag == "" or not GameSession.has_flag(entry.until_flag))))


func on_sale() -> Array[ShopEntry]:
	return stock(_shop)


static func is_cheaper(shop: ShopDef) -> bool:
	return GameSession.has_flag(DISCOUNT_FLAG) and Content.settlement(shop.settlement).island == DISCOUNT_ISLAND


func price_of(entry: ShopEntry) -> int:
	return Balance.discounted(entry.price) if is_cheaper(_shop) else entry.price


func buy(entry: ShopEntry) -> bool:
	if GameSession.bag.count_of(entry.item) >= Bag.MOST or not GameSession.bag.pay(price_of(entry)):
		return false
	GameSession.bag.add(entry.item)
	return true


## Everything in the bag that has a price.
static func for_sale() -> PackedStringArray:
	var out := PackedStringArray()
	for kind: String in ["items", "gear"]:
		for id: String in Content.ids(kind):
			if GameSession.bag.count_of(id) > 0 and Bag.worth(id) > 0:
				out.append(id)
	return out


func open(id: String) -> void:
	_shop = Content.shop(id)
	_title.text = _shop.display_name
	_fill()
	_focus(0)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("cancel"):
		accept_event()
		Sound.play("menu_cancel")
		if _selling:
			_switch(false)
		else:
			closed.emit()


func _switch(selling: bool) -> void:
	Sound.play("menu_confirm")
	_selling = selling
	_fill()
	_focus(0)


func _fill() -> void:
	for old: Node in _rows.get_children():
		_rows.remove_child(old)
		old.queue_free()
	_about.text = ""
	_wearers.text = ""
	_buy.modulate = MenuPage.GOLD if not _selling else Color.WHITE
	_sell.modulate = MenuPage.GOLD if _selling else Color.WHITE
	if _selling:
		for id: String in for_sale():
			_add(id, Bag.worth(id), func() -> bool: return GameSession.bag.sell(id))
	else:
		for entry: ShopEntry in stock(_shop):
			_add(entry.item, price_of(entry), buy.bind(entry))
	if _rows.get_child_count() == 0:
		_about.text = tr("shop.nothing_to_sell")
	_refresh()


func _add(id: String, price: int, deal: Callable) -> void:
	var kind := "items" if Content.has("items", id) else "gear"
	var row := ListButton.make(EventPlayer.name_of_item(id), str(price),
			load("res://assets/icons/%s/%s.png" % [kind, id]) as Texture2D, true)
	row.set_meta("price", price)
	row.focus_entered.connect(_show_about.bind(id))
	row.pressed.connect(func() -> void:
		if not deal.call():
			Sound.play("menu_error")
			return
		Sound.play("coin")
		var at := row.get_index()
		if _selling and GameSession.bag.count_of(id) == 0:
			_fill()
			_focus(at)
		else:
			_show_about(id)
			_refresh())
	_rows.add_child(row)


func _focus(at: int) -> void:
	if _rows.get_child_count() == 0:
		(_sell if _selling else _leave).grab_focus()
	else:
		(_rows.get_child(mini(at, _rows.get_child_count() - 1)) as Button).grab_focus()


func _show_about(id: String) -> void:
	var is_gear := Content.has("gear", id)
	var text := Content.gear(id).effect_text if is_gear else Content.item(id).effect_text
	_about.text = "%s %s" % [ListButton.sentence(text), tr("shop.have").format({"count": GameSession.bag.count_of(id)})]
	_wearers.text = "\n".join(_two_rows(GearChange.for_party(id))) if is_gear else ""


## Charms fit everybody, so their list is written side by side.
func _two_rows(wearers: Array[String]) -> PackedStringArray:
	if wearers.size() <= 2:
		return PackedStringArray(wearers)
	var half := ceili(wearers.size() / 2.0)
	return PackedStringArray(["  ".join(PackedStringArray(wearers.slice(0, half))),
			"  ".join(PackedStringArray(wearers.slice(half)))])


func _refresh() -> void:
	var text := "shop.discount" if not _selling and is_cheaper(_shop) else "menu.marks"
	_marks.text = tr(text).format({"count": GameSession.bag.marks})
	for row: ListButton in _rows.get_children():
		row.set_usable(_selling or GameSession.bag.marks >= int(row.get_meta("price")))
