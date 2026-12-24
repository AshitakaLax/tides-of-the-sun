class_name BattleScreen
extends Control
## Shows a battle. The rules live in `Battle`: this gives it commands and plays its events.

signal ended(result: String)

const PARTY_SPOTS: Array[Vector2] = [Vector2(192, 130), Vector2(226, 142), Vector2(260, 153), Vector2(296, 164)]
const ENEMY_SPOTS: Dictionary[int, Array] = {
	1: [Vector2(76, 152)],
	2: [Vector2(56, 138), Vector2(104, 162)],
	3: [Vector2(40, 134), Vector2(104, 142), Vector2(60, 166)],
	4: [Vector2(38, 134), Vector2(100, 136), Vector2(48, 164), Vector2(112, 166)],
	5: [Vector2(32, 132), Vector2(82, 134), Vector2(132, 136), Vector2(52, 166), Vector2(108, 168)],
}
const TRIES_IN_A_HURRY: int = 5
const HURT := Color("#FFF6E0")
const HEAL := Color("#8CF0A0")
const WEAK := Color("#FFC764")
const SPARED := Color("#A9B4C8")
## Status effects shown over a fighter while the battle tells about them.
const NOTES: Dictionary[String, String] = {"weak": "battle.weak", "resisted": "battle.resisted", "shielded": "battle.shielded"}

@onready var _field: Node2D = $Field
@onready var _picture: Sprite2D = $Field/Picture
@onready var _rows: VBoxContainer = $Safe/Status/Rows
@onready var _menu: BattleMenu = $Safe/Menu
@onready var _banner: PanelContainer = $Safe/Banner
@onready var _banner_text: Label = $Safe/Banner/Text
@onready var _aim: Sprite2D = $Field/Aim
@onready var _summary: BattleSummary = $Safe/Summary

var battle: Battle
## Test runs: nothing is animated, and `strategy` gives the commands.
var hurry: bool = false
var strategy: Callable

var _views: Dictionary[Fighter, FighterView] = {}
var _groups: Array[EnemyGroup] = []
var _how: Dictionary = {}
var _showing: bool = false
var _asked: Fighter
var _tries: int = 0


func _ready() -> void:
	resized.connect(_lay_out)
	_menu.chosen.connect(_give)
	_banner.hide()
	_summary.hide()
	_aim.hide()
	set_process(false)


## `how` may have `safe` (cannot be lost), `background` and `boss`.
func start(groups: Array[EnemyGroup], how: Dictionary) -> void:
	_groups = groups
	_how = how
	_tries += 1
	battle = Battle.create(GameSession.party.active(), groups, GameSession.bag, GameSession.has_flag, randi())
	battle.wait = Settings.wait_mode
	battle.safe = how.get("safe", false)
	_picture.texture = load("res://assets/backgrounds/%s.png" % how["background"]) as Texture2D
	for view: FighterView in _views.values():
		view.queue_free()
	_views.clear()
	for row: Node in _rows.get_children():
		row.queue_free()
	var spots: Array = ENEMY_SPOTS[mini(battle.enemies.size(), 5)]
	for i: int in battle.enemies.size():
		_add_view(battle.enemies[i], spots[i])
	for i: int in battle.party.size():
		_add_view(battle.party[i], PARTY_SPOTS[i])
		_rows.add_child(PartyRow.new(battle.party[i]))
	_menu.close()
	_summary.hide()
	_asked = null
	_showing = false
	_lay_out()
	Sound.music("mus_boss" if battle.enemies.any(func(one: Fighter) -> bool: return one.is_boss) else "mus_battle")
	set_process(true)


func view_of(who: Fighter) -> FighterView:
	return _views[who]


func _process(delta: float) -> void:
	if _showing or battle.result != "":
		return
	var events := battle.tick(delta * Settings.battle_speed)
	if hurry:
		while events.is_empty() and battle.chooser() == null and battle.result == "":
			events = battle.tick(0.1)
	_show_aim()
	if not events.is_empty():
		await _show_events(events)
	if battle.result != "":
		_finish()
		return
	var who := battle.chooser()
	if who != _asked:
		_ask(who)


func _add_view(who: Fighter, spot: Vector2) -> void:
	var view := FighterView.new(who)
	view.hurry = hurry
	view.home = spot
	view.position = spot
	_field.add_child(view)
	_views[who] = view


## Opens the menu for whoever is ready now, and closes it when nobody is.
func _ask(who: Fighter) -> void:
	if _asked != null and not _asked.is_down():
		_views[_asked].show_rest()
	_asked = who
	for row: PartyRow in _rows.get_children():
		row.active = row.fighter == who
	if who == null:
		_menu.close()
		return
	if strategy.is_valid():
		_give(strategy.call(battle, who) as BattleCommand)
		return
	Sound.play("menu_move")
	_views[who].pose("ready")
	_menu.open(self, who)


func _give(command: BattleCommand) -> void:
	if battle.give(command):
		_menu.close()
		_views[command.who].show_rest()
		_asked = null


# --- Showing what happened -----------------------------------------------------------------


func _show_events(events: Array[BattleEvent]) -> void:
	_showing = true
	var actor: FighterView = null
	for event: BattleEvent in events:
		if event.kind == "act":
			actor = _views[event.who]
			await _show_act(event, actor)
		else:
			await _show_event(event)
	if actor != null:
		if not actor.fighter.is_down():
			await actor.step_to(actor.home, 0.12)
	for view: FighterView in _views.values():
		if view.visible:
			view.show_rest()
	_banner.hide()
	_showing = false


func _show_act(event: BattleEvent, actor: FighterView) -> void:
	var title := _title_of(event)
	if title != "" and not hurry:
		_banner_text.text = title
		_banner.show()
	var forward := Vector2(14 if event.who.is_enemy else -14, 0)
	if event.note == "defend":
		actor.show_rest()
		await _pause(0.25)
		return
	await actor.step_to(actor.home + forward, 0.12)
	var casts := event.note == "item" or (event.note == "ability" and Content.ability(event.id).kind != "physical")
	await actor.play("cast" if casts and not event.who.is_enemy else "attack", 0.3)
	if event.note == "ability" and event.target != null:
		await _show_effect(event.id, event.target)


func _show_event(event: BattleEvent) -> void:
	var view: FighterView = _views[event.target] if event.target != null else null
	match event.kind:
		"damage":
			var strong := event.amount * 5 >= event.target.stats["max_hp"]
			Sound.play("hit_critical" if event.note == "weak" else "hit_heavy" if strong else "hit_light")
			view.pose("hurt", true)
			view.flash(Color(2.0, 1.6, 1.4))
			view.show_text(str(event.amount), WEAK if event.note == "weak" else SPARED if NOTES.has(event.note) else HURT)
			await _pause(0.32)
			if NOTES.has(event.note):
				view.show_text(tr(NOTES[event.note]), WEAK if event.note == "weak" else SPARED)
				await _pause(0.2)
		"miss":
			Sound.play("miss")
			view.show_text(tr("battle.miss"), SPARED)
			await _pause(0.3)
		"heal":
			Sound.play("heal")
			view.show_text(str(event.amount), HEAL)
			await _pause(0.3)
		"mp":
			Sound.play("heal")
			view.show_text(tr("battle.mp").format({"count": event.amount}), Color("#8FC8FF"))
			await _pause(0.3)
		"revive":
			Sound.play("revive")
			view.show_rest()
			await _pause(0.4)
		"status":
			Sound.play("status_" + event.id)
			view.show_rest()
			view.show_text(tr("status." + event.id), SPARED if event.target.is_enemy else WEAK)
			await _pause(0.35)
		"shield":
			Sound.play("status_shielded")
			view.show_rest()
			await _pause(0.25)
		"cured":
			view.show_rest()
		"cover":
			# Caelen steps in front of whoever would have been hit.
			var guard := _views[event.who]
			guard.pose("defend")
			await guard.step_to(view.home + Vector2(-16, 1), 0.1)
			guard.show_text(tr("battle.cover"), WEAK)
		"steal":
			view.show_text(tr("battle.steal").format({"count": event.amount}), SPARED)
			await _pause(0.4)
		"skip":
			view.show_text(tr("status." + event.id), SPARED)
			await _pause(0.4)
		"phase":
			_banner_text.text = tr("battle.%s.%s" % [event.who.id, event.id])
			_banner.visible = not hurry
			await _pause(1.0)
		"fall":
			if event.target.is_enemy:
				Sound.play("defeat_enemy")
				view.pose("defeat", true)
				await _pause(0.25)
				await view.vanish()
			else:
				view.show_rest()
				await _pause(0.3)
		"no_effect":
			_views[event.who].show_text(tr("battle.no_effect"), SPARED)
			await _pause(0.3)
		"escaped":
			Sound.play("flee")
			await _pause(0.4)
	for one: Fighter in battle.enemies:
		if one.is_boss and not one.is_down():
			_views[one].phase = battle.boss_look()


func _title_of(event: BattleEvent) -> String:
	match event.note:
		"ability":
			return Content.ability(event.id).display_name
		"item":
			return Content.item(event.id).display_name
		"move":
			return Content.enemy(event.who.id).ability_name
		"boss":
			return tr("battle.%s.%s" % [event.who.id, event.id]) if event.id != "" else ""
	return ""


func _show_effect(id: String, target: Fighter) -> void:
	if hurry or not ResourceLoader.exists("res://assets/effects/%s.png" % id):
		return
	Sound.play("element_" + Content.ability(id).element)
	var targets: Array[Fighter] = [target]
	if Content.ability(id).target.begins_with("all_"):
		targets = battle.standing(battle.side_of(target))
	var last: EffectSprite
	for one: Fighter in targets:
		last = EffectSprite.new()
		last.position = _views[one].middle()
		_field.add_child(last)
		if one != targets[-1]:
			last.play(id)
	await last.play(id)


## A boss that has chosen its target shows whom it means.
func _show_aim() -> void:
	var aimed := battle.boss_aim()
	_aim.visible = aimed != null and not aimed.is_down()
	if _aim.visible:
		var bob := 1.0 if Time.get_ticks_msec() % 600 < 300 else 0.0
		_aim.position = _views[aimed].position - Vector2(0, _views[aimed].frame_size().y + 8 + bob)


func _pause(seconds: float) -> void:
	if not hurry:
		await get_tree().create_timer(seconds).timeout


# --- The end -------------------------------------------------------------------------------


func _finish() -> void:
	set_process(false)
	_menu.close()
	_aim.hide()
	match battle.result:
		"won":
			await _win()
			ended.emit("won")
		"escaped":
			battle.finish(GameSession.party)
			ended.emit("escaped")
		"lost":
			Sound.music("mus_defeat")
			if hurry:
				if _tries < TRIES_IN_A_HURRY:
					start(_groups, _how)
				else:
					ended.emit("gave_up")
			elif await _summary.ask_again() == 0:
				start(_groups, _how)
			else:
				ended.emit("gave_up")


func _win() -> void:
	Sound.music("mus_victory")
	for one: Fighter in battle.standing(battle.party):
		_views[one].pose("victory")
	var once := func(id: String) -> bool: return GameSession.used.has("beat:" + id)
	var reward := battle.finish(GameSession.party, once)
	for one: Fighter in battle.enemies:
		GameSession.used["beat:" + one.id] = true
	if not hurry:
		await _summary.show_reward(reward)


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	_field.position = Vector2(floorf((size.x - 320.0) / 2.0), 0)
