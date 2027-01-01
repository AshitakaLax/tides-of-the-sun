class_name EventPlayer
extends Node
## Plays the steps of story events on the world screen. `Steps` lists every step.

const PLACE_CARD := preload("res://scenes/ui/place_card.tscn")
## How many go on while somebody holds a door.
const HOLD_TEAM: int = 3
const RESTS: Dictionary[String, float] = {"emote": 0.9, "act": 1.0, "fade": 0.5}

var world: WorldScreen
## The scripted player sets this: nothing waits for the clock.
var hurry: bool = false
## Ids of the events played so far, for the tests.
var played: PackedStringArray = []

## People and props an event put on the map itself.
var _guests: Dictionary[String, Walker] = {}
var _depth: int = 0
## Something worth keeping happened in the scene that is playing.
var _changed: bool = false
var _moved: bool = false
## The player left for the title in the middle of a scene.
var _over: bool = false


func play(event: StoryEvent) -> void:
	world.lock()
	_depth += 1
	played.append(event.id)
	if event.once:
		GameSession.used[event.id] = true
	var at := 0
	while at >= 0 and at < event.steps.size():
		var step := event.steps[at]
		at += 1
		if step[0] == "here":
			step = step.slice(1)
			if not GameSession.party.has(step[1]):
				continue
		if step[0] == "with":
			_take(step.slice(1), event)
			continue
		match step[0]:
			"end":
				break
			"jump":
				at = _label(event, step[1])
			"if":
				if Conditions.met(step[1]):
					at = _label(event, step[2])
			"still":
				if not await _hold_still(step[1].to_float()):
					at = _label(event, step[2])
			"ask":
				var answers := PackedStringArray()
				var labels := PackedStringArray()
				while at < event.steps.size() and event.steps[at][0] == "option":
					labels.append(event.steps[at][1])
					answers.append(tr(event.steps[at][2]))
					at += 1
				at = _label(event, labels[await world.dialogue.ask(_speaker(step[1]), step[2], tr(step[3]), answers)])
			"chart":
				if not await world.open_chart():
					at = _label(event, step[1])
			"notes":
				if not await world.play_bells(step[1]):
					at = _label(event, step[2])
			"ride":
				if not await world.ride_the_line(step[1].to_int()):
					at = _label(event, step[2])
			"keypad":
				if not await world.open_keypad():
					at = _label(event, step[1])
			"split":
				var first := await world.choose_teams()
				if first.is_empty():
					at = _label(event, step[3])
				else:
					GameSession.party.split(first)
					GameSession.away = {"map": step[1], "spawn": step[2]}
					_changed = true
			"fetch":
				if not await _fetch(step):
					at = _label(event, step[6])
			"label":
				pass
			_:
				await _take(step, event)
		if _over or not is_inside_tree():
			return
	_depth -= 1
	if _depth == 0:
		await _end_scene()
	world.unlock()
	if _depth == 0 and _moved:
		_moved = false
		await world.play_event("enter " + world.map.id)
	if _depth == 0 and _changed:
		_changed = false
		GameSession.save("auto")


## Gives the map back to the player.
func _end_scene() -> void:
	_clear_guests()
	_send_home()
	world.camera = null
	world.scene_music = null
	world.box_at_top = false
	world.scene_drain = null
	world.show_picture("")
	GameSession.scene_night = null
	world.set_dusk(0.0)
	world.refresh()
	if not world.walks_as_it_should():
		world.gather(world.leader().position, world.leader().facing)
	await world.curtain(0.0, RESTS["fade"])


func guests() -> Array[Walker]:
	return _guests.values()


## Somebody an event can talk about: a member of the party, a guest or a person of the map.
func find(who: String) -> Walker:
	if _guests.has(who):
		return _guests[who]
	for walker: Walker in world.party:
		if walker.id == who:
			return walker
	var thing := world.map.thing(who)
	return thing.walker if thing != null else null


func earn(marks: int) -> void:
	GameSession.bag.earn(marks)
	Sound.play("item_get")
	await _tell(tr("got.marks").format({"count": marks}))


## Gives an item, a piece of gear or a key item, and says so.
func give(id: String, count: int) -> void:
	GameSession.bag.add(id, count)
	Sound.play("item_get")
	var text := tr("got.several") if count > 1 else tr("got.one")
	await _tell(text.format({"count": count, "item": name_of_item(id)}))


static func name_of_item(id: String) -> String:
	if Content.has("items", id):
		return Content.item(id).display_name
	return Content.gear(id).display_name if Content.has("gear", id) else Content.key_item(id).display_name


func _take(step: PackedStringArray, event: StoryEvent) -> void:
	match step[0]:
		"say":
			await world.dialogue.say(_speaker(step[1]), step[2], tr(step[3]))
		"tell":
			await _tell(tr(step[1]))
		"wait":
			await _wait(step[1].to_float())
		"place":
			_place(step[1], Vector2i(step[2].to_int(), step[3].to_int()), step[4])
		"hide":
			var gone := find(step[1])
			if gone != null:
				gone.visible = false
		"walk":
			await _walk(step)
		"look":
			_look(step[1], step[2])
		"emote":
			await emote(step[1], step[2])
		"act":
			await _act(step[1], step[2], step[3].to_float() if step.size() > 3 else RESTS["act"])
		"gather":
			world.gather(world.leader().position, world.leader().facing)
		"camera":
			await _camera(GameMap.point_of(Vector2i(step[1].to_int(), step[2].to_int())), step[3].to_float())
		"box":
			world.box_at_top = step[1] == "top"
		"camera_home":
			await _camera(world.leader().position - Vector2(0, 8), step[1].to_float())
			world.camera = null
		"fade":
			await world.curtain(1.0 if step[1] == "out" else 0.0, step[2].to_float() if step.size() > 2 else RESTS["fade"])
		"shake":
			world.shake = 2.0
			await _wait(step[1].to_float())
			world.shake = 0.0
		"drain":
			await _drain(step[1].to_float(), step[2].to_float())
			world.scene_drain = step[1].to_float()
			world.show_moods()
		"night":
			await _night(step[1].to_float(), step[2].to_float())
		"dusk":
			var before := world.dusk_shown
			await _animate(func(share: float) -> void: world.set_dusk(lerpf(before, step[1].to_float(), share)), step[2].to_float())
		"vault":
			for walker: Walker in _on_stage(step[1]):
				await walker.vault_to(GameMap.point_of(Vector2i(step[2].to_int(), step[3].to_int())), hurry)
		"heal_land":
			await _heal_land(GameMap.point_of(Vector2i(step[1].to_int(), step[2].to_int())), step[3].to_float())
		"effect":
			await _effect(step[1], GameMap.point_of(Vector2i(step[2].to_int(), step[3].to_int())))
		"title":
			await _title(step[1])
		"picture":
			await _picture("" if step[1] == "-" else step[1])
		"sound":
			Sound.play(step[1])
		"music":
			world.scene_music = "" if step[1] == "-" else step[1]
			Sound.music(world.scene_music as String)
		"cut_music":
			var bar := step[3].to_float()
			await _wait(bar - fmod(Sound.position(), bar))
			Sound.seek(step[1].to_float())
			await _wait(step[2].to_float() - step[1].to_float())
			world.scene_music = ""
			Sound.music("")
		"flag":
			GameSession.set_flag(step[1])
			world.refresh()
		"beat":
			await _finish_beat(step[1])
		"use":
			GameSession.used[step[1]] = true
			world.refresh()
		"join":
			GameSession.party.join(step[1])
			Sound.play("level_up")
		"leave":
			GameSession.party_loses(step[1])
			world.gather(world.leader().position, world.leader().facing)
		"hush":
			Sound.hush(true)
			await _wait(step[1].to_float())
			Sound.hush(false)
		"sky":
			await world.draw_in_the_sky()
		"front":
			for who: String in step[1].split(","):
				GameSession.party.call_up(who, step[1].split(","))
			world.gather(world.leader().position, world.leader().facing)
		"bench":
			GameSession.party.step_back(step[1])
		"turn":
			await world.turn(step[1], step[2].to_int())
		"give":
			await give(step[1], step[2].to_int() if step.size() > 2 else 1)
		"take":
			GameSession.bag.remove(step[1], step[2].to_int() if step.size() > 2 else 1)
		"earn":
			await earn(step[1].to_int())
		"pay":
			GameSession.bag.pay(step[1].to_int())
		"open":
			await world.open_chest(step[1])
		"quest":
			await _quest(step[1], step[2].to_int())
		"battle":
			await _battle(step[1], step[2] if step.size() > 2 else "")
		"goto":
			_clear_guests()
			world.scene_drain = null
			GameSession.scene_night = null
			world.set_dusk(0.0)
			world.box_at_top = false
			await world.enter(step[1], step[2], step.size() > 3 and step[3] == "dark")
			_moved = true
			_changed = true
		"alone":
			_go_on(step[1].split(","), step[2], step[3])
		"hold":
			var others := GameSession.party.members.filter(func(one: PartyMember) -> bool: return one.id != step[1])
			_go_on(PackedStringArray(others.slice(0, HOLD_TEAM).map(func(one: PartyMember) -> String: return one.id)), step[2], step[3])
		"unite":
			GameSession.party.unite()
			GameSession.away.clear()
			GameSession.spot.clear()
			_changed = true
		"befriend":
			await _befriend()
		"sail":
			await world.sail()
		"race":
			await world.run_race()
		"rest":
			GameSession.party.restore(step[1].to_int() if step.size() > 1 else 100)
			Sound.play("heal")
		"tea":
			for member: PartyMember in GameSession.party.members:
				member.heal(step[1].to_int())
			Sound.play("heal")
		"respawn":
			for name: String in GameSession.used.keys():
				if name.begins_with("enc_"):
					GameSession.used.erase(name)
		"shop":
			await world.open_shop(step[1])
		"inn":
			await _inn(step[1])
		"save":
			await world.open_save()
		"call":
			await play(world.event(step[1]))
		_:
			push_error("%s: no step '%s'" % [event.id, step[0]])


## The story parts the party. The others cannot be led until it brings them together again.
func _go_on(first: PackedStringArray, map: String, spawn: String) -> void:
	GameSession.party.split(first)
	GameSession.away = {"map": map, "spawn": spawn, "locked": true}
	_changed = true


func _speaker(who: String) -> String:
	return "" if who == "-" else who


func _tell(text: String) -> void:
	await world.dialogue.say("", "", text)


func _wait(seconds: float) -> void:
	if not hurry:
		await get_tree().create_timer(seconds).timeout


func _label(event: StoryEvent, label: String) -> int:
	for i: int in event.steps.size():
		if event.steps[i][0] == "label" and event.steps[i][1] == label:
			return i
	push_error("%s: no label '%s'" % [event.id, label])
	return -1


# --- People --------------------------------------------------------------------------------


func _place(who: String, cell: Vector2i, dir: String) -> void:
	var walker := find(who)
	if walker == null:
		walker = Walker.new(who)
		var name := CastArt.kind_of(who)
		if CastArt.is_cast(name) or ResourceLoader.exists("res://assets/people/%s.png" % name):
			walker.set_sheet(CastArt.field(name), 4 if CastArt.is_cast(name) else 12)
		elif ResourceLoader.exists("res://assets/props/%s.png" % name):
			walker.set_prop("res://assets/props/%s.png" % name)
		else:
			walker.set_prop("res://assets/enemies/field_%s.png" % name)
		_guests[who] = walker
		walker.modulate = world.leader().modulate
		world.map.stands.add_child(walker)
	walker.visible = true
	walker.position = GameMap.point_of(cell)
	walker.look(dir)


## Whoever a step is about. Somebody on the bench may speak, but is not seen: their steps do nothing.
func _on_stage(who: String) -> Array[Walker]:
	if who == "party":
		return world.party
	var walker := find(who)
	if walker != null:
		return [walker]
	if not GameSession.party.is_here(who):
		push_error("Nobody called '%s' is here" % who)
	return []


func _walk(step: PackedStringArray) -> void:
	var walker := find(step[1])
	var goal := GameMap.point_of(Vector2i(step[2].to_int(), step[3].to_int()))
	if _on_stage(step[1]).is_empty():
		return
	if hurry:
		walker.position = goal
	else:
		await walker.walk_to(goal, step[4].to_float() if step.size() > 4 else Walker.WALK_SPEED)


func _look(who: String, where: String) -> void:
	for walker: Walker in _on_stage(who):
		if Walker.DIRECTIONS.has(where):
			walker.look(where)
		elif find(where) != null and find(where) != walker:
			walker.look_at_point(find(where).position)


func emote(who: String, what: String) -> void:
	var picture := AtlasTexture.new()
	picture.atlas = load("res://assets/ui/emotes.png") as Texture2D
	picture.region = Rect2(Steps.EMOTES.find(what) * 16, 0, 16, 16)
	for walker: Walker in _on_stage(who):
		walker.show_emote(picture, 0.01 if hurry else RESTS["emote"])
	await _wait(RESTS["emote"])


## A special animation of the cast, or a state of a prop, whether the event or the map put it there.
func _act(who: String, animation: String, seconds: float) -> void:
	var thing := world.map.thing(who)
	if thing != null and thing.walker == null and not _guests.has(who):
		thing.set_state(animation)
		await _wait(seconds)
		return
	if _on_stage(who).is_empty():
		return
	var walker := find(who)
	if walker.is_prop():
		walker.set_state(animation)
		await _wait(seconds)
		return
	var name := CastArt.kind_of(who)
	var row := CastArt.special_row(name, animation)
	var sheet := CastArt.special(name, animation)
	var frame := CastArt.special_frame(name, animation)
	var count := CastArt.special_frames(name, row, animation)
	if hurry:
		walker.strike(sheet, frame, row, count - 1)
		return
	await walker.play(sheet, frame, row, count, seconds)


## People of the map go back to where they belong after a scene moved them.
func _send_home() -> void:
	for thing: MapThing in world.map.things:
		if thing.kind == "person" and thing.walker != null:
			thing.walker.position = thing.position - Vector2(0, 2)
			thing.walker.look(thing.facing)


func _clear_guests() -> void:
	for walker: Walker in _guests.values():
		walker.queue_free()
	_guests.clear()


# --- The picture ---------------------------------------------------------------------------


func _camera(point: Vector2, seconds: float) -> void:
	var from: Vector2 = world.camera if world.camera != null else world.leader().position - Vector2(0, 8)
	world.camera = from
	if hurry:
		world.camera = point
		return
	var tween := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(world, "camera", point, seconds)
	await tween.finished


func _drain(amount: float, seconds: float) -> void:
	var before := world.drain_shown
	await _animate(func(share: float) -> void: world.set_drain(lerpf(before, amount, share)), seconds)


func _night(amount: float, seconds: float) -> void:
	var before: float = GameSession.scene_night if GameSession.scene_night != null else 1.0 if world.map.is_dark() else 0.0
	await _animate(func(share: float) -> void: world.set_night(lerpf(before, amount, share)), seconds)
	GameSession.scene_night = amount
	# Lamps go on and off.
	world.map.refresh()


## Color runs outward from one place until the whole map has it back.
func _heal_land(heart: Vector2, seconds: float) -> void:
	var far := Vector2(world.map.cells * GameMap.TILE).length()
	await _animate(func(share: float) -> void:
		world.set_drain(WorldScreen.STATIC_DRAIN, heart, far * share * share), seconds)
	world.scene_drain = null
	world.set_drain(0.0)


## True after `seconds` in which nobody pressed or touched anything.
func _hold_still(seconds: float) -> bool:
	if hurry:
		return true
	var quiet := 0.0
	while quiet < seconds:
		await get_tree().process_frame
		if Input.is_anything_pressed() and quiet > 0.4:
			return false
		quiet += 0.0 if Input.is_anything_pressed() else get_process_delta_time()
	return true


func _effect(id: String, point: Vector2) -> void:
	if hurry:
		return
	var sprite := EffectSprite.new()
	sprite.position = point
	world.map.add_child(sprite)
	await sprite.play(id)


## The curtain closes for the change, so that a picture never jumps in.
func _picture(name: String) -> void:
	await world.curtain(1.0, RESTS["fade"])
	world.show_picture(name)
	await world.curtain(0.0, RESTS["fade"])


func _fetch(step: PackedStringArray) -> bool:
	var game := Fetch.new()
	world.map.add_child(game)
	var good := await game.throw_from(world, find(step[1]).position, find(step[2]),
			GameMap.point_of(Vector2i(step[3].to_int(), step[4].to_int())), step[5].to_float() * GameMap.TILE)
	game.queue_free()
	return good


func _title(beat: String) -> void:
	if hurry:
		return
	var card := PLACE_CARD.instantiate() as PlaceCard
	world.overlay.add_child(card)
	card.show_beat(beat)
	await card.finished
	card.queue_free()


func _animate(change: Callable, seconds: float) -> void:
	if hurry or seconds <= 0.0:
		change.call(1.0)
		return
	var tween := create_tween()
	tween.tween_method(change, 0.0, 1.0, seconds)
	await tween.finished


# --- The game ------------------------------------------------------------------------------


## Sets the flags that are still missing, hands out what the beat gives, and its XP.
func _finish_beat(id: String) -> void:
	var beat := Content.beat(id)
	_changed = true
	for flag: String in beat.sets:
		GameSession.set_flag(flag)
	for item: String in beat.items_gained:
		if GameSession.bag.count_of(item) == 0:
			await give(item, 1)
	await _say_level_ups(GameSession.party.gain_beat_xp())
	world.refresh()


## Marks steps of a quest as done. The last one hands out the reward and its Hope.
func _quest(id: String, steps: int) -> void:
	var quest := Content.quest(id)
	if GameSession.quest_steps.get(id, -1) >= steps:
		return
	GameSession.quest_steps[id] = steps
	_changed = true
	if steps == 0:
		await _tell(tr("quest.new").format({"quest": quest.display_name}))
	elif steps == quest.steps.size():
		GameSession.set_flag(quest.done_flag)
		Sound.play("level_up")
		await _tell(tr("quest.done").format({"quest": quest.display_name}))
		for item: String in quest.reward_items:
			await give(item, 1)
		if quest.reward_marks > 0:
			await earn(quest.reward_marks)
		await _tell(tr("quest.hope").format({"points": quest.hope}))
		await _say_level_ups(GameSession.party.gain_xp(Balance.quest_xp(quest.recommended_level)))
	world.refresh()


func _say_level_ups(who: PackedStringArray) -> void:
	for id: String in who:
		Sound.play("level_up")
		await _tell(tr("level.up").format({"name": CastArt.name_of(id), "level": GameSession.party.member(id).level}))


## What the party would have learned from the fight, it learns from making friends.
func _befriend() -> void:
	var thing := world.meeting
	if thing == null:
		push_error("befriend: nobody has been met")
		return
	GameSession.used["friend_" + GameMap.fight_name(thing)] = true
	_changed = true
	Sound.play("level_up")
	var picture := AtlasTexture.new()
	picture.atlas = load("res://assets/ui/emotes.png") as Texture2D
	picture.region = Rect2(Steps.EMOTES.find("heart") * 16, 0, 16, 16)
	thing.walker.show_emote(picture, 0.01 if hurry else 1.4)
	await _effect("friend_to_everyone", thing.walker.position - Vector2(0, 12))
	var encounter := Content.encounter(thing.id)
	var xp := 0
	for group: EnemyGroup in encounter.groups:
		xp += Content.enemy(group.enemy).xp * group.count
	await _tell(tr("befriend.done").format({"name": CastArt.name_of("kate"), "xp": xp}))
	await _say_level_ups(GameSession.party.gain_xp(xp))


## `enc_vc_01`, `boss_old_clamps` or `quest:sq_runaway_shell_bots=4`.
func _battle(fight: String, how: String) -> void:
	var groups: Array[EnemyGroup] = []
	if Content.has("encounters", fight):
		groups = Content.encounter(fight).groups
	elif fight.begins_with("quest:"):
		var parts := fight.trim_prefix("quest:").split("=")
		groups = Content.quest(parts[0]).steps[parts[1].to_int() - 1].battles[0].groups
	else:
		var group := EnemyGroup.new()
		group.enemy = fight
		groups.append(group)
	_over = await world.fight(groups, {"safe": how == "safe"}) == "gave_up"


func _inn(id: String) -> void:
	var place := Content.settlement(id)
	await world.curtain(1.0, 0.6)
	GameSession.party.restore()
	Sound.play("dogs_snore")
	await _wait(1.6)
	await _take(PackedStringArray(["respawn"]), null)
	world.refresh()
	await world.curtain(0.0, 0.6)
	assert(place != null)
