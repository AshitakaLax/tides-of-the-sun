class_name BattleSummary
extends PanelContainer
## What a won battle brought, or the question after a lost one.

signal _answered(answer: int)

@onready var _title: Label = $Lines/Title
@onready var _text: Label = $Lines/Text
@onready var _yes: Button = $Lines/Buttons/Yes
@onready var _no: Button = $Lines/Buttons/No


func _ready() -> void:
	_yes.pressed.connect(func() -> void: _answered.emit(0))
	_no.pressed.connect(func() -> void: _answered.emit(1))


func show_reward(reward: Dictionary) -> void:
	var lines := PackedStringArray([tr("battle.reward").format({"xp": reward["xp"], "marks": reward["marks"]})])
	for id: String in reward["drops"]:
		lines.append(tr("got.several" if reward["drops"][id] > 1 else "got.one").format(
				{"count": reward["drops"][id], "item": EventPlayer.name_of_item(id)}))
	for id: String in reward["leveled"]:
		var member := GameSession.party.member(id)
		lines.append(tr("level.up").format({"name": CastArt.name_of(id), "level": member.level}))
		for ability: String in member.abilities(GameSession.has_flag):
			if Content.ability(ability).learn_level == member.level:
				lines.append(tr("level.learned").format({"name": CastArt.name_of(id), "ability": Content.ability(ability).display_name}))
	if not reward["leveled"].is_empty():
		Sound.play("level_up")
	await _open(tr("battle.won"), "\n".join(lines), tr("menu.go_on"), "")


## Returns 0 to try again and 1 to give up.
func ask_again() -> int:
	return await _open(tr("battle.lost"), tr("battle.lost_text"), tr("battle.retry"), tr("battle.give_up"))


func _open(title: String, text: String, yes: String, no: String) -> int:
	_title.text = title
	_text.text = text
	_yes.text = yes
	_no.text = no
	_no.visible = no != ""
	for button: Button in [_yes, _no]:
		button.custom_minimum_size.y = ScreenFit.current_touch_row()
	show()
	_yes.grab_focus()
	var answer: int = await _answered
	Sound.play("menu_confirm")
	hide()
	return answer
