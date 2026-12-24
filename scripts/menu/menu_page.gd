class_name MenuPage
extends VBoxContainer
## One page of the menu. It is built from the state of the game when it opens.

const DIM := Color("#A9B4C8")
const GOLD := Color("#FFC764")
const BETTER := Color("#8CF0A0")
const WORSE := Color("#FF8A6B")


func _ready() -> void:
	add_theme_constant_override("separation", 4)
	build()


## Fills the page. Called again whenever something on it changed.
func build() -> void:
	pass


func rebuild() -> void:
	for child: Node in get_children():
		remove_child(child)
		child.queue_free()
	build()


## Moves the focus into the page. Pages without anything to press keep it on the tabs.
func take_focus() -> void:
	var first := first_button(self)
	if first != null:
		first.grab_focus()


## Closes a list inside the page. Returns false when there is nothing to close.
func go_back() -> bool:
	return false


static func first_button(under: Node) -> Button:
	for child: Node in under.get_children():
		if child is Button and (child as Button).focus_mode != Control.FOCUS_NONE:
			return child as Button
		var inside := first_button(child)
		if inside != null:
			return inside
	return null


func label(text: String, color: Color = Color.TRANSPARENT, wrap: bool = false) -> Label:
	var one := Label.new()
	one.text = text
	if color != Color.TRANSPARENT:
		one.add_theme_color_override("font_color", color)
	if wrap:
		one.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		one.custom_minimum_size.x = 60
		one.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return one


## A list that scrolls when it is longer than the page.
func scroller() -> VBoxContainer:
	var scroll := ScrollContainer.new()
	scroll.follow_focus = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(scroll)
	var rows := VBoxContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rows.add_theme_constant_override("separation", 1)
	scroll.add_child(rows)
	return rows


static func gauges(member: PartyMember) -> String:
	return "%d/%d HP  %d/%d MP" % [member.hp, member.stat("max_hp"), member.mp, member.stat("max_mp")]


static func face(id: String) -> AtlasTexture:
	var picture := AtlasTexture.new()
	picture.atlas = CastArt.field(id)
	picture.region = Rect2(0, 0, picture.atlas.get_width() / 5, picture.atlas.get_height() / 4)
	return picture
