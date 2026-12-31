class_name BattleScreen
extends Control
## Shows a battle. The rules live in `Battle`: this gives it commands and plays its events.

signal ended(result: String)

## The fifth is for a friend who drops in while the battle goes on.
const PARTY_SPOTS: Array[Vector2] = [Vector2(196, 145), Vector2(228, 152), Vector2(261, 159), Vector2(295, 166),
		Vector2(186, 170)]
const DOG_PILE := "res://assets/characters/%s/special_join_dog_pile.png"
## Partners whom the picture of a Sea-Sync shows by itself, so nobody is seen twice.
const IN_THE_EFFECT: Dictionary = {"zoomies": ["tessa", "champ"], "dino_stampede": ["sophie"]}
## Whoever is called has a voice of their own.
const CRIES: Dictionary[String, String] = {"dino_call_raptor": "raptor", "dino_call_triceratops": "dino_roar", "dino_stampede": "dino_roar",
		"dino_call_trex": "dino_roar", "dino_call_pteranodon": "raptor", "deep_time": "dino_roar", "wild_call_manta": "water_splash"}
## Several blows on one enemy, each with the effect.
const BLOW_BY_BLOW: PackedStringArray = ["gauntlet_rush"]
## Frames of an effect that stay longer than the others: number of the frame to seconds.
const HELD: Dictionary = {"royal_anchor": {1: 0.25, 2: 0.25}}
## Seconds that one frame of an effect lasts when it fills the whole screen.
const WHOLE_SECONDS: float = 0.1
const CARGO := "res://assets/enemies/boss_crane_colossus_cargo.png"
const CARGO_FRAME := Vector2i(32, 32)
const ENEMY_SPOTS: Dictionary[int, Array] = {
	1: [Vector2(76, 158)],
	2: [Vector2(50, 146), Vector2(102, 164)],
	3: [Vector2(36, 146), Vector2(100, 148), Vector2(64, 167)],
	4: [Vector2(30, 145), Vector2(88, 146), Vector2(56, 167), Vector2(116, 167)],
	5: [Vector2(24, 145), Vector2(76, 146), Vector2(128, 147), Vector2(48, 167), Vector2(104, 167)],
}
const TRIES_IN_A_HURRY: int = 5
const HURT := Color("#FFF6E0")
const HEAL := Color("#8CF0A0")
const WEAK := Color("#FFC764")
const SPARED := Color("#A9B4C8")
## Status effects shown over a fighter while the battle tells about them.
const NOTES: Dictionary[String, String] = {"weak": "battle.weak", "resisted": "battle.resisted", "shielded": "battle.shielded",
		"high_up": "battle.high_up", "unmoved": "battle.unmoved"}
## What one hears when a boss changes.
const CHANGES: Dictionary[String, String] = {"palm_up": "idol_palm", "wraps": "vines", "arm_back": "vines", "arms_back": "vines",
		"turns_red": "shutter", "turns_blue": "shutter", "calls": "alarm", "phase_3": "", "light": "light_beam"}
## The room behind the fighters while a boss has put out the lights.
const LIGHTS_OUT := Color(0.2, 0.22, 0.34)
## Where the false ones of a mirage stand, seen from the real one.
const MIRAGES: Array[Vector2] = [Vector2(34, -10), Vector2(-26, 12), Vector2(30, 14), Vector2(-30, -8)]
const SHADOW := "res://assets/enemies/boss_gloam_ray_shadow.png"
## Seconds without any sound when Varek takes what the party has learned.
const SILENCE: float = 0.5

@onready var _field: Node2D = $Field
@onready var _picture: Sprite2D = $Field/Picture
@onready var _rows: VBoxContainer = $Safe/Status/Rows
@onready var _menu: BattleMenu = $Safe/Menu
@onready var _banner: PanelContainer = $Safe/Banner
@onready var _banner_text: Label = $Safe/Banner/Text
@onready var _aim: Sprite2D = $Field/Aim
@onready var _summary: BattleSummary = $Safe/Summary
@onready var _count: Label = $Field/Count
@onready var _sync: SyncGauge = $Safe/Sync

var battle: Battle
## Test runs: nothing is animated, and `strategy` gives the commands.
var hurry: bool = false
var strategy: Callable

var _views: Dictionary[Fighter, FighterView] = {}
var _groups: Array[EnemyGroup] = []
var _how: Dictionary = {}
var _showing: bool = false
var _asked: Fighter
## An ability whose blows land here and there: its effect is shown with each of them.
var _each_blow: String = ""
var _tries: int = 0
## What the Gloam Ray throws on whoever it will strike.
var _shadow := Sprite2D.new()


func _ready() -> void:
	resized.connect(_lay_out)
	_menu.chosen.connect(_give)
	_banner.hide()
	_summary.hide()
	_aim.hide()
	if ResourceLoader.exists(SHADOW):
		_shadow.texture = load(SHADOW) as Texture2D
	_shadow.hide()
	_field.add_child(_shadow)
	_field.move_child(_shadow, _picture.get_index() + 1)
	set_process(false)


## `how` may have `safe` (cannot be lost), `background` and `boss`.
func start(groups: Array[EnemyGroup], how: Dictionary) -> void:
	_groups = groups
	_how = how
	_tries += 1
	battle = Battle.create(GameSession.party.active(), groups, GameSession.bag, GameSession.has_flag, randi())
	battle.led_by(Relay.leading())
	battle.wait = Settings.wait_mode
	battle.safe = how.get("safe", false)
	_picture.texture = load("res://assets/backgrounds/%s.png" % how["background"]) as Texture2D
	for view: FighterView in _views.values():
		view.queue_free()
	_views.clear()
	for row: Node in _rows.get_children():
		row.queue_free()
	_picture.modulate = Color.WHITE
	var foes := battle.enemies.filter(func(one: Fighter) -> bool: return not one.is_part)
	var spots: Array = ENEMY_SPOTS[mini(foes.size(), 5)]
	for i: int in foes.size():
		_add_view(foes[i], battle.boss_spot() if battle.boss_spot() != Vector2.ZERO else spots[i])
	# The first places are the ones at the back. Whoever is tall stands there and hides nobody.
	if battle.boss_spot() == Vector2.ZERO:
		var row := range(foes.size())
		row.sort_custom(func(a: int, b: int) -> bool:
			var taller := _views[foes[a]].frame_size().y - _views[foes[b]].frame_size().y
			return taller > 0 or taller == 0 and a < b)
		for i: int in row.size():
			_views[foes[row[i]]].home = spots[i]
			_views[foes[row[i]]].position = spots[i]
			_field.move_child(_views[foes[row[i]]], -1)
	for one: Fighter in battle.enemies:
		if one.is_part:
			_add_view(one, battle.boss_spot(one))
			if battle.parts_behind():
				_field.move_child(_views[one], _picture.get_index() + 1)
	for i: int in battle.party.size():
		_add_view(battle.party[i], PARTY_SPOTS[i])
		_rows.add_child(PartyRow.new(battle.party[i]))
	_fit_rows()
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
	_sync.show_waiting(battle)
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


## Five rows are a little closer together than four.
func _fit_rows() -> void:
	for row: Node in _rows.get_children():
		if row is PartyRow and not row.is_queued_for_deletion():
			(row as PartyRow).custom_minimum_size.y = 14 if battle.party.size() <= 4 else 12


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
	var actors: Array[FighterView] = []
	for i: int in events.size():
		var event := events[i]
		if event.kind == "act":
			actors = [_views[event.who]]
			_each_blow = ""
			if event.note == "sync":
				for partner: Fighter in battle.partners(event.id):
					if partner != event.who:
						actors.append(_views[partner])
			await _show_act(event, actors)
		else:
			# Blows that land on several people at once are shown at once.
			var next := events[i + 1] if i + 1 < events.size() else null
			var at_once := (next != null and ["damage", "heal"].has(event.kind) and next.kind == event.kind
					and next.target != event.target and not NOTES.has(event.note))
			await _show_event(event, at_once)
	for actor: FighterView in actors:
		if not actor.fighter.is_down() and actor.fighter.held_by == null:
			await actor.step_to(actor.home, 0.12)
	for view: FighterView in _views.values():
		if view.visible:
			view.show_rest()
	_banner.hide()
	_showing = false


func _show_act(event: BattleEvent, actors: Array[FighterView]) -> void:
	var actor := actors[0]
	var title := _title_of(event)
	if title != "" and not hurry:
		_banner_text.text = title
		_banner.show()
	var forward := Vector2(14 if event.who.is_enemy else -14, 0)
	if event.note == "defend":
		actor.show_rest()
		await _pause(0.25)
		return
	if event.who.is_part and actor.has_pose("attack") and event.target != null:
		await actor.play("attack", 0.3)
		await _show_effect(actor.fighter.id.get_slice("_left_", 0).get_slice("_right_", 0), event.target, "one_enemy", event.who.attack_element)
		return
	if event.who.is_part or event.note == "flee":
		await _pause(0.2)
		return
	if event.note == "sync":
		await _show_sync(event, actors)
		return
	await actor.step_to(actor.home + forward, 0.12)
	var casts := event.note == "item" or (event.note == "ability" and Content.ability(event.id).kind != "physical")
	await actor.play("cast" if casts and not event.who.is_enemy else "attack", 0.3)
	if event.id == "cargo":
		await _drop_cargo()
	if event.id == "waits":
		return
	if event.who.id.contains("varek") and Content.has("abilities", event.id):
		await _show_varek(event)
		return
	if event.target != null and event.note == "ability":
		if Content.ability(event.id).target == "random_enemies" or BLOW_BY_BLOW.has(event.id):
			_each_blow = event.id
		else:
			await _show_effect(event.id, event.target, Content.ability(event.id).target, Content.ability(event.id).element)
	elif event.target != null and ["move", "repeat", "boss"].has(event.note):
		var everybody: bool = (EnemyMoves.TABLE.get(event.id, {}) as Dictionary).get("all", false) or event.id == "sweep"
		await _show_effect(event.who.id, event.target, "all_enemies" if everybody else "one_enemy", event.who.attack_element)


## All partners move at once, and then one big effect.
func _show_sync(event: BattleEvent, actors: Array[FighterView]) -> void:
	Sound.play("sea_sync")
	for actor: FighterView in actors:
		actor.flash(Color(1.6, 1.6, 2.0))
	await _pause(0.35)
	if event.id == "dog_pile":
		for actor: FighterView in actors:
			actor.play_sheet(DOG_PILE % actor.fighter.id)
		await _pause(0.7)
	else:
		for actor: FighterView in actors:
			actor.step_to(actor.home + Vector2(-34, 0), 0.16)
		await _pause(0.18)
		for actor: FighterView in actors:
			actor.pose("attack", true)
		await _pause(0.25)
	# Some of them can be seen in the effect itself.
	for actor: FighterView in actors:
		if (IN_THE_EFFECT.get(event.id, []) as Array).has(actor.fighter.id):
			actor.modulate.a = 0.0
	if event.target != null:
		await _show_effect(event.id, event.target, Content.sea_sync(event.id).target, "")
	for actor: FighterView in actors:
		actor.modulate.a = 1.0


## Rings of runes close over the party, and then there is no sound at all for a moment. Or his harpoon.
func _show_varek(event: BattleEvent) -> void:
	if event.id == "null_decree":
		_say("battle.null_decree")
		Sound.play("varek_null")
		await _pause(0.4)
		Sound.hush(true)
		await _show_effect(event.id, battle.standing(battle.party)[0], "all_enemies", "")
		await _pause(SILENCE)
		Sound.hush(false)
	else:
		await _show_effect(event.id, event.target, "one_enemy", "physical")


## The false ones step out of the real one, and all of them change places, so that nobody knows which is which.
func _show_mirage(who: Fighter) -> void:
	var own := _views[who]
	var spots: Array[Vector2] = [own.home]
	var bodies: Array[FighterView] = [own]
	for copy: Fighter in battle.enemies:
		if copy.copy_of == who and not copy.is_down() and not _views.has(copy):
			_add_view(copy, own.home)
			bodies.append(_views[copy])
	for spot: Vector2 in MIRAGES:
		var there := own.home + spot
		if spots.size() < bodies.size() and there.x > 20.0 and there.x < 150.0:
			spots.append(there)
	while spots.size() < bodies.size():
		spots.append(own.home + Vector2(18 * spots.size(), 0))
	spots.shuffle()
	Sound.play("light_beam")
	await _show_effect(who.id, who, "one_enemy", "")
	for i: int in bodies.size():
		bodies[i].home = spots[i]
		bodies[i].step_to(spots[i], 0.3)
		bodies[i].show_rest()
	await _pause(0.35)


## Crates, a barrel and an anchor, one for each who stands there.
func _drop_cargo() -> void:
	if hurry:
		return
	Sound.play("winch")
	var kind := 0
	var falling: Array[Sprite2D] = []
	for one: Fighter in battle.standing(battle.party):
		var thing := Sprite2D.new()
		thing.texture = load(CARGO) as Texture2D
		thing.region_enabled = true
		thing.region_rect = Rect2(0, kind % 3 * CARGO_FRAME.y, CARGO_FRAME.x, CARGO_FRAME.y)
		thing.position = _views[one].position + Vector2(0, -190 - kind * 14)
		thing.z_index = 12
		_field.add_child(thing)
		falling.append(thing)
		create_tween().tween_property(thing, "position", _views[one].position - Vector2(0, 28), 0.42 + kind * 0.05).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		kind += 1
	await _pause(0.62)
	Sound.play("cargo")
	for thing: Sprite2D in falling:
		thing.region_rect.position.y = 3 * CARGO_FRAME.y
		var tween := create_tween()
		tween.tween_property(thing, "modulate:a", 0.0, 0.5)
		tween.tween_callback(thing.queue_free)


func _show_event(event: BattleEvent, at_once: bool = false) -> void:
	# Somebody who joins only now has no view yet.
	var view: FighterView = _views.get(event.target) if event.target != null else null
	match event.kind:
		"damage":
			if _each_blow != "":
				await _show_effect(_each_blow, event.target, "one_enemy", "")
			var strong := event.amount * 5 >= event.target.stats["max_hp"]
			Sound.play("hit_critical" if event.note == "weak" else "hit_heavy" if strong else "hit_light")
			view.pose("hurt", true)
			view.flash(Color(2.0, 1.6, 1.4))
			view.show_text(str(event.amount), WEAK if event.note == "weak" else SPARED if NOTES.has(event.note) else HURT)
			await _pause(0.05 if at_once else 0.32)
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
			await _pause(0.05 if at_once else 0.3)
		"mirage":
			await _show_mirage(event.who)
		"mirage_gone":
			view.show_text(tr("battle.mirage_gone"), SPARED)
			await _pause(0.2)
			await view.vanish()
		"refracts", "shield_gone", "vow", "drag":
			Sound.play({"refracts": "light_beam", "shield_gone": "hit_critical", "vow": "status_shielded", "drag": "crane_hook"}[event.kind] as String)
			view.show_rest()
			view.show_text(tr("battle." + event.kind), WEAK if event.target.is_enemy == (event.kind == "shield_gone") else SPARED)
			await _pause(0.4)
		"refracted":
			_views[event.who].pose("attack", true)
			_views[event.who].show_text(tr("battle.refracted"), WEAK)
			if not hurry:
				await _show_effect(event.who.id, event.who, "one_enemy", "light")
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
		"boost":
			Sound.play("status_blind" if AbilityEffects.lowers(event.id) else "status_haste")
			view.show_rest()
			view.show_text(tr("battle.boost." + event.id), WEAK)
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
			guard.pose("idle" if event.who.is_enemy else "defend")
			await guard.step_to(view.home + Vector2(20 if event.who.is_enemy else -16, 1), 0.1)
			guard.show_text(tr("battle.cover"), WEAK)
		"steal":
			view.show_text(tr("battle.steal").format({"count": event.amount}), SPARED)
			await _pause(0.4)
		"fled":
			Sound.play("flee")
			view.show_text(tr("battle.fled"), WEAK)
			await view.step_to(view.home + Vector2(-140, 0), 0.5)
			view.hide()
		"flee_failed":
			view.show_text(tr("battle.flee_failed"), SPARED)
			await _pause(0.4)
		"part":
			if event.who.look == "torn":
				Sound.play("awning_tear")
			view.show_rest()
			await _pause(0.15)
		"hop":
			await _show_hop(_views[event.who], event.target == null)
		"grab":
			await _show_grab(_views[event.who], view)
		"release":
			Sound.play("cargo")
			await view.step_to(view.home, 0.3)
			view.show_rest()
		"counter":
			_views[event.who].pose("attack", true)
			_views[event.who].show_text(tr("battle.counter"), WEAK)
			await _pause(0.3)
		"scan":
			Sound.play("status_blind")
			view.show_text(tr("battle.scanned"), WEAK)
			await _pause(0.4)
		"guard":
			view.show_text(tr("battle.guarded"), SPARED)
			await _pause(0.4)
		"drain":
			Sound.play("status_slow")
			view.show_text(tr("battle.drain").format({"count": event.amount}), WEAK)
			await _pause(0.4)
		"read":
			_say_known(event.target)
			await _pause(1.6)
		"join" when event.who.is_enemy:
			_add_view(event.who, battle.boss_spot(event.who))
			var helper := _views[event.who]
			helper.position = helper.home + Vector2(-120, 0)
			Sound.play("vault")
			await helper.step_to(helper.home, 0.35)
			helper.show_rest()
		"join":
			_add_view(event.who, PARTY_SPOTS[mini(battle.party.size(), PARTY_SPOTS.size()) - 1])
			_rows.add_child(PartyRow.new(event.who))
			_fit_rows()
			var friend := _views[event.who]
			friend.position = friend.home + Vector2(150, -90)
			_say("battle.joins." + event.who.id)
			Sound.play("vault")
			friend.pose("attack", true)
			await friend.step_to(friend.home, 0.45)
			friend.show_rest()
			await _pause(0.7)
		"sync_wait":
			_say("battle.sync_wait", {"name": Content.sea_sync(event.id).display_name})
			await _pause(0.5)
		"sync_off":
			_say("battle.sync_off", {"name": Content.sea_sync(event.id).display_name})
			await _pause(0.6)
		"shove":
			view.show_text(tr("battle.shove"), SPARED)
			await _pause(0.4)
		"burst":
			_say("battle.burst", {"name": Content.enemy(event.who.id).ability_name})
			if not battle.standing(battle.party).is_empty():
				await _show_effect(event.who.id, battle.standing(battle.party)[0], "all_enemies", event.who.attack_element)
		"skip":
			view.show_text(tr("status." + event.id), SPARED)
			await _pause(0.4)
		"phase":
			if CHANGES.get(event.id, "") != "":
				Sound.play(CHANGES[event.id])
			_picture.create_tween().tween_property(_picture, "modulate", LIGHTS_OUT if battle.lights_are_out() else Color.WHITE, 0.01 if hurry else 0.5)
			_say("battle.%s.%s" % [event.who.id, event.id], {"name": event.target.display_name if event.target != null else ""})
			await _views[event.who].turn_to(battle.boss_look())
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
			if not _views[one].can_turn():
				_views[one].phase = battle.boss_look()
			_count.text = str(battle.boss_count())
			_count.visible = battle.boss_count() > 0
			_count.position = _views[one].home + Vector2(-_count.size.x / 2.0, _views[one].top() - 4)


func _say(key: String, words: Dictionary = {}) -> void:
	_banner_text.text = tr(key).format(words)
	_banner.visible = not hurry


## While the player aims at somebody whom Jen has read, HP and weakness are shown.
func point_out(who: Fighter) -> void:
	_banner.visible = who != null and who.known
	if _banner.visible:
		_say_known(who)


func _say_known(who: Fighter) -> void:
	var weak := PackedStringArray()
	for element: String in who.weak_to:
		weak.append(tr("element." + element))
	_say("battle.known" if not weak.is_empty() else "battle.known_no_weakness",
			{"name": who.display_name, "hp": who.hp, "weak": ", ".join(weak)})


## The Magpie changes its perch, or falls from it.
func _show_hop(bird: FighterView, falls: bool) -> void:
	bird.home = battle.boss_spot()
	if falls:
		Sound.play("hit_critical")
		bird.pose("hurt", true)
	if hurry or bird.position == bird.home:
		bird.position = bird.home
		return
	var from := bird.position
	var tween := create_tween()
	tween.tween_method(func(share: float) -> void:
		bird.position = from.lerp(bird.home, share) - Vector2(0, 0.0 if falls else sin(share * PI) * 30.0), 0.0, 1.0, 0.35)
	await tween.finished
	if falls:
		await _pause(0.3)


## The hook swings over and lifts somebody off their feet.
func _show_grab(hook: FighterView, who: FighterView) -> void:
	Sound.play("crane_hook")
	await hook.step_to(Vector2(who.home.x, who.home.y - 26), 0.35)
	hook.show_rest()
	who.pose("hurt", true)
	hook.step_to(hook.home, 0.5)
	await who.step_to(hook.home + Vector2(0, 10), 0.5)


func _title_of(event: BattleEvent) -> String:
	match event.note:
		"ability":
			return Content.ability(event.id).display_name
		"item":
			return Content.item(event.id).display_name
		"move":
			return Content.enemy(event.id).ability_name if Content.has("enemies", event.id) else tr("battle.move." + event.id)
		"sync":
			return Content.sea_sync(event.id).display_name
		"repeat":
			var heard := Content.ability(event.id).display_name if Content.has("abilities", event.id) else \
					Content.enemy(event.id).ability_name
			return "%s: %s" % [Content.enemy(event.who.id).ability_name, heard]
		"boss":
			var key := "battle.%s.%s" % [event.who.id, event.id]
			return tr(key) if tr(key) != key else ""
	return ""


func _show_effect(id: String, target: Fighter, target_kind: String, element: String) -> void:
	var path := "res://assets/effects/%s.png" % id
	if hurry or not ResourceLoader.exists(path):
		return
	if CRIES.has(id):
		Sound.play(CRIES[id])
	elif element != "":
		Sound.play("element_" + element)
	if EffectSprite.frame_of(load(path) as Texture2D) == EffectSprite.WHOLE_SCREEN:
		var whole := EffectSprite.new()
		whole.position = Vector2(160, 120)
		_field.add_child(whole)
		await whole.play(id, WHOLE_SECONDS, HELD.get(id, {}) as Dictionary)
		return
	var targets: Array[Fighter] = [target]
	if not target_kind.begins_with("one_") and target_kind != "self":
		targets = battle.whole(battle.standing(battle.side_of(target)))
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
	_shadow.visible = _aim.visible and battle.enemies.any(func(one: Fighter) -> bool: return one.id == "boss_gloam_ray")
	if _shadow.visible:
		_shadow.position = _views[aimed].position + Vector2(0, 2)
	if _aim.visible:
		var bob := 1.0 if Time.get_ticks_msec() % 600 < 300 else 0.0
		_aim.position = _views[aimed].position + Vector2(0, _views[aimed].top() - 8 - bob)


func _pause(seconds: float) -> void:
	if not hurry:
		await get_tree().create_timer(seconds).timeout


# --- The end -------------------------------------------------------------------------------


func _finish() -> void:
	set_process(false)
	_menu.close()
	_aim.hide()
	_shadow.hide()
	_count.hide()
	_sync.hide()
	match battle.result:
		"won":
			await _win()
			ended.emit("won")
		"escaped":
			battle.finish(GameSession.party)
			ended.emit("escaped")
		"over":
			battle.finish(GameSession.party)
			ended.emit("over")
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
		if not one.is_part:
			GameSession.used["beat:" + one.id] = true
	if not hurry:
		await _summary.show_reward(reward)


func _lay_out() -> void:
	ScreenFit.fit($Safe as Control)
	_field.position = Vector2(floorf((size.x - 320.0) / 2.0), 0)
