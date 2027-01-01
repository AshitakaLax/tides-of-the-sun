class_name WorldScreen
extends Control
## The game outside of battle: a map, Ellie and whoever follows her, and the box people talk in.
## Battles, shops and menus open on top of it, so the map is still there afterward.

signal left_for_title

const BATTLE := preload("res://scenes/battle/battle_screen.tscn")
const MENU := preload("res://scenes/menu/menu_screen.tscn")
const SAVE := preload("res://scenes/menu/save_screen.tscn")
const SHOP := preload("res://scenes/menu/shop_screen.tscn")
const VOYAGE := preload("res://scenes/voyage/voyage_screen.tscn")
const CHART := preload("res://scenes/ship/chart_screen.tscn")
const SAILING := preload("res://scenes/ship/sailing_screen.tscn")
const RACE := preload("res://scenes/race/race_screen.tscn")
const BELLS := preload("res://scenes/ui/bell_pad.tscn")
const KEYPAD := preload("res://scenes/ui/keypad.tscn")
const PICTURES := "res://assets/story/%s.png"
const RUN_SPEED: float = 120.0
## Half of the box around the feet that has to fit between solid cells.
const FOOT := Vector2(5, 3)
const FOLLOW_STEPS: int = 9
const SMELL_CELLS: int = 9
## What a lever sounds like, by the first word of its dial.
const TURNS: Dictionary[String, String] = {"wheel": "water_wheel", "mirror": "mirror_turn", "ring": "vault_door"}
const TALKABLE: PackedStringArray = ["person", "chest", "prop", "look", "save", "lever", "vault", "zip"]
const TALK_THROUGH: PackedStringArray = ["counter"]
## Whoever stands behind a counter answers this many cells to each side, even when the counter itself has a text.
const KEEPER_REACH: int = 1
## Nobody has to stand exactly in front of a thing. This many pixels lie between Ellie's feet and what she can
## still reach: ahead of her and to her sides, and behind her back. One free cell in between is 24.
const REACH: float = 25.0
const REACH_BEHIND: float = 12.0
## What makes a thing seem farther away than it is, when several are near: it is not ahead, or only scenery.
const NOT_AHEAD: float = 8.0
const SCENERY: float = 8.5
## How much color the Static has taken, by map or by island: a condition and a share. The first that
## fits counts. The Undertow is dark enough by itself.
const STATIC: Dictionary[String, Array] = {
	"verbena_cay": [["static_seen,!core_verbena_awake", 0.6]],
	"brass_quay": [["!corin_joined", 0.12], ["!core_port_brass_awake", 0.4]],
	"map_brass_quay_terraces": [["!core_port_brass_awake", 0.55]],
	"map_odalys_shop": [["!core_port_brass_awake", 0.55]],
	"map_port_brass_spit": [["!core_port_brass_awake", 0.3]],
	"map_port_brass_hills": [["!core_port_brass_awake", 0.3]],
	# Mistwood hums on by itself. Only where the cables end, on the porches, has the color gone.
	"mistwood_isle": [["!core_mistwood_awake", 0.12]],
	"fernhollow": [["!core_mistwood_awake", 0.4]],
	"map_joss_house": [["!core_mistwood_awake", 0.1]],
	# Crownhaven goes dark district by district. The vault is dark enough by itself.
	"map_throne_room": [["!core_crownhaven_awake", 0.4]],
	"map_kingsreach": [["!core_crownhaven_awake", 0.36]],
	"map_vault_lift": [["", 0.0]], "map_vault_ring": [["", 0.0]], "map_vault_archive": [["", 0.0]], "map_vault_core": [["", 0.0]],
	"crownhaven_atoll": [["!core_crownhaven_awake", 0.15]],
}
const STATIC_DRAIN: float = 0.6
## From here on people are Quieted and the music is the slow one.
const QUIET_FROM: float = 0.35
## Every second visit to this town is a neon night, once its core is awake.
const NEON_TOWN: String = "brass_quay"
const NEON_FLAG: String = "core_port_brass_lent"
const QUIET_MUSIC: Dictionary[String, String] = {"mus_verbena_cay": "mus_verbena_quiet"}
const STEP_SOUNDS: Dictionary[String, String] = {
	"s": "step_sand", "g": "step_grass", "w": "step_wood", "t": "step_stone", "~": "step_water", "m": "step_metal",
}
## Scenes in these places may push the floor up, so that the dialogue box covers the dark below the
## room and not the people in it.
const INDOORS: PackedStringArray = ["interior", "dungeon", "boss room"]
const BOX_HEIGHT: float = 124.0
## What people look like at night. The map is darkened by its shader.
const NIGHT_TINT := Color(0.5, 0.55, 0.84)
const DUSK_TINT := Color(1.0, 0.82, 0.7)

@onready var view: Node2D = $View
@onready var dialogue: DialogueBox = $Dialogue
@onready var overlay: Control = $Overlay
@onready var _curtain: ColorRect = $Curtain
@onready var _touch: TouchControls = $Touch
@onready var _banner: Label = $Banner
@onready var _prompt: Sprite2D = $View/Prompt

var map: GameMap
var player := EventPlayer.new()
## Everyone on the map, the leader first: Ellie, or Kate while she leads a team of her own.
var party: Array[Walker] = []
## The enemies the party has just met, while a scene plays first.
var meeting: MapThing
## Where the camera looks, in map pixels, while a scene has it. Otherwise it follows the leader.
var camera: Variant = null
var shake: float = 0.0
## Music and drained color a scene asked for. Until it ends they win over what the map would have.
var scene_music: Variant = null
var scene_drain: Variant = null
## A scene wants the dialogue box at the upper edge.
var box_at_top: bool = false
## How much of the color is missing on the screen right now.
var drain_shown: float = 0.0
## How much of the light of an evening is on the screen right now.
var dusk_shown: float = 0.0
## The tint that the party has now.
var _night := Color.WHITE
## The scripted player's way of fighting. The game leaves it empty and asks the player.
var strategy: Callable

var _busy: int = 0
var _trail: Array[Vector2] = []
var _book: EventBook
var _on_exit: bool = false
var _step: float = 0.0
var _scent := ScentTrail.new()
var _hums := Hums.new()
var _weather := Weather.new()
var _herd := Herd.new()
var _ambush := Ambush.new()
var _breath := Breath.new()
var _glow := GlowSteps.new()
var _ropes := ZipLine.new()
var _picture := TextureRect.new()
## The wheel that is carrying Ellie, and where everybody stood when it began to turn.
var _ride: GearWheel
var _ride_from: PackedVector2Array = []


func _ready() -> void:
	dialogue.visibility_changed.connect(_place_dialogue)
	resized.connect(_place_camera)
	player.world = self
	add_child(player)
	view.add_child(_glow)
	view.add_child(_ropes)
	view.add_child(_scent)
	add_child(_hums)
	add_child(_weather)
	move_child(_weather, view.get_index() + 1)
	add_child(_herd)
	_breath.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_breath)
	move_child(_breath, _weather.get_index() + 1)
	_picture.set_anchors_preset(Control.PRESET_FULL_RECT)
	_picture.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	_picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_picture.visible = false
	add_child(_picture)
	move_child(_picture, overlay.get_index())
	# What hangs over the map still lies under the boxes, the curtain and the thumb stick.
	$Dark.z_index = -11
	view.z_index = -10
	_prompt.z_index = 5
	_scent.z_index = 4
	_ropes.z_index = 3
	_touch.visible = DisplayServer.is_touchscreen_available()


func _process(delta: float) -> void:
	GameSession.playtime += delta
	if map == null:
		return
	if not is_busy():
		_run_gears(delta)
		if _ride == null:
			_walk(delta)
		# Whoever stands still and waits for the last raptor need not take another step.
		if _herd.follow(self, delta) and not is_busy():
			_touch_trigger(leader().cell())
		if not player.hurry:
			_lurk(delta)
			_dive(delta)
	_glow.follow(self, delta)
	_hums.listen(self)
	_place_camera()
	_weather.blow(self, delta)
	_show_prompt()


func _unhandled_input(event: InputEvent) -> void:
	if is_busy():
		return
	if event.is_action_pressed("confirm"):
		accept_event()
		interact()
	elif event.is_action_pressed("menu") or event.is_action_pressed("pause"):
		accept_event()
		open_menu()


# --- Coming and going ----------------------------------------------------------------------


## Starts where the current run stands: after New Game, or after loading.
func begin() -> void:
	_curtain.color.a = 1.0
	await enter(GameSession.map, GameSession.spawn, false, GameSession.spot.duplicate())


## Changes the map behind a dark curtain, and plays what happens on arrival. A scene may leave the
## curtain closed and open it itself. With a `spot` the party stands there and not at the spawn.
func enter(map_id: String, spawn: String, dark: bool = false, spot: Dictionary = {}) -> void:
	lock()
	await curtain(1.0, 0.25)
	set_map(map_id, spawn)
	_stand_at(spot)
	if not dark:
		await curtain(0.0, 0.25)
		_show_banner()
	unlock()
	if _busy == 0:
		await play_event("enter " + map_id)
		GameSession.save("auto")


## Puts a map on the screen at once, with the party at one of its spawns.
func set_map(map_id: String, spawn: String) -> void:
	if map != null:
		view.remove_child(map)
		map.queue_free()
	map = (load("res://scenes/maps/%s.tscn" % map_id) as PackedScene).instantiate() as GameMap
	_book = load("res://events/%s.tres" % book_of(map_id)) as EventBook
	_ride = null
	view.add_child(map)
	view.move_child(map, 0)
	var dark := $Dark as ColorRect
	dark.color = map.surround
	dark.material = map.material
	_stand_people()
	_count_evening(GameSession.map, map_id)
	GameSession.map = map_id
	GameSession.spawn = spawn
	if Content.map(map_id).kind == "field":
		_forget_visit()
	var start := map.spawn_point(spawn)
	gather(GameMap.point_of(start.area.position), start.facing)
	_herd.arrive(self)
	_breath.arrive(self)
	_glow.arrive()
	_weather.look_up(self)
	camera = null
	_on_exit = map.thing_at(leader().cell(), ["exit"]) != null
	refresh()
	_place_camera()


## The file with the events of a map. The ship and the treasure cays belong to no island.
static func book_of(map_id: String) -> String:
	var place := Content.map(map_id)
	return place.island if place.island != "" else "windrunner" if place.kind == "ship" else "treasure_cays"


## Asks the story again who is here, what the land looks like and what music it has.
func refresh() -> void:
	map.refresh()
	_ropes.string_up(map)
	for walker: Walker in party:
		if CastArt.is_cast(walker.id):
			walker.set_sheet(CastArt.field(walker.id))
	show_moods()
	set_drain(drain_here())
	set_night(GameSession.scene_night if GameSession.scene_night != null else 1.0 if map.is_dark() else 0.0)
	var music := map.special_music()
	if music == "":
		music = QUIET_MUSIC.get(map.music, map.music) if is_drained() else map.music
	if music == "-":
		music = ""
	Sound.music(scene_music if scene_music != null else music)


## Whoever is Quieted looks so.
func show_moods() -> void:
	for thing: MapThing in map.things:
		if thing.walker != null and thing.kind == "person":
			thing.walker.first_row = 4 if is_quieted(thing.id) else 0
			thing.walker.look(thing.walker.facing)


## Every second visit to Brass Quay is a neon night. Coming up from the Undertow is no visit.
func _count_evening(from: String, to: String) -> void:
	var before := Content.map(from)
	if (Content.map(to).settlement == NEON_TOWN and before.settlement != NEON_TOWN and before.kind != "dungeon"
			and before.kind != "boss room" and GameSession.has_flag(NEON_FLAG)):
		GameSession.dials["night"] = 1 - (GameSession.dials.get("night", 0) as int)


## What may happen once per visit to a settlement may happen again after leaving it.
func _forget_visit() -> void:
	for name: String in GameSession.used.keys():
		if name.begins_with("visit_"):
			GameSession.used.erase(name)


## How much of the color is gone here: what a scene says, or else what the story says.
func drain_here() -> float:
	if scene_drain != null:
		return scene_drain
	var place := Content.map(map.id)
	for where: String in [map.id, place.settlement, place.island]:
		for row: Array in STATIC.get(where, []):
			if Conditions.met(row[0] as String):
				return row[1]
		if STATIC.has(where):
			return 0.0
	return 0.0


func is_drained() -> bool:
	return drain_here() >= QUIET_FROM


## Whether the Static has taken somebody's will. Who that is stands in the settlement documents.
func is_quieted(id: String) -> bool:
	return is_drained() and QuietPeople.has(map.id, id)


## Two teams, two maps. The other team is led now, from where it stood.
func switch_team() -> void:
	var here := {"map": map.id, "spawn": GameSession.spawn, "col": leader().cell().x, "row": leader().cell().y,
			"facing": leader().facing}
	var there := GameSession.away
	GameSession.away = here
	GameSession.party.change_team()
	await enter(there["map"] as String, there["spawn"] as String, false, there)


func _stand_at(spot: Dictionary) -> void:
	var cell := Vector2i(spot.get("col", -1) as int, spot.get("row", -1) as int)
	if map.is_free(cell):
		gather(GameMap.point_of(cell), spot["facing"] as String)
		_on_exit = map.thing_at(cell, ["exit"]) != null
		_remember_spot()
		_place_camera()


func _remember_spot() -> void:
	if GameSession.party.is_split():
		GameSession.spot = {"col": leader().cell().x, "row": leader().cell().y, "facing": leader().facing}


func set_drain(amount: float, heart: Vector2 = Vector2.ZERO, radius: float = 0.0) -> void:
	drain_shown = amount
	var material := map.material as ShaderMaterial
	material.set_shader_parameter("drain", amount)
	material.set_shader_parameter("heart", heart)
	material.set_shader_parameter("healthy_radius", radius)


func set_night(amount: float) -> void:
	# A little lighter for the party, so that one finds it at once.
	_night = Color.WHITE.lerp(NIGHT_TINT, amount * 0.6)
	(map.material as ShaderMaterial).set_shader_parameter("night", amount)
	_tint_people(_night, Color.WHITE.lerp(NIGHT_TINT, amount))


func set_dusk(amount: float) -> void:
	dusk_shown = amount
	(map.material as ShaderMaterial).set_shader_parameter("dusk", amount)
	_night = Color.WHITE.lerp(DUSK_TINT, amount)
	_tint_people(_night, _night)


func _tint_people(ours: Color, others: Color) -> void:
	for walker: Walker in party + player.guests():
		walker.modulate = ours
	for thing: MapThing in map.things:
		if thing.walker != null:
			thing.walker.modulate = others


# --- Walking -------------------------------------------------------------------------------


func leader() -> Walker:
	return party[0]


func lock() -> void:
	_busy += 1
	for walker: Walker in party:
		walker.stride(Vector2.ZERO)


func unlock() -> void:
	_busy = maxi(0, _busy - 1)


func is_busy() -> bool:
	return _busy > 0


## False after somebody joined, left or changed places with the bench.
func walks_as_it_should() -> bool:
	var ids := party.map(func(walker: Walker) -> String: return walker.id)
	return ids == GameSession.party.walkers().map(func(member: PartyMember) -> String: return member.id)


## Puts the whole party on one spot, Ellie in front.
func gather(point: Vector2, facing: String) -> void:
	for walker: Walker in party:
		walker.queue_free()
	party.clear()
	for member: PartyMember in GameSession.party.walkers():
		var walker := Walker.new(member.id)
		walker.set_sheet(CastArt.field(member.id))
		walker.modulate = _night
		walker.position = point
		party.append(walker)
	# Later nodes are drawn above earlier ones on the same spot, and Ellie belongs on top.
	for i: int in range(party.size() - 1, -1, -1):
		map.stands.add_child(party[i])
	_trail.clear()
	var back := -Vector2(Walker.DIRECTIONS.get(facing, Vector2i.DOWN))
	for i: int in FOLLOW_STEPS * party.size() + 1:
		_trail.append(point)
	for walker: Walker in party:
		walker.look(facing if facing != "" else "down")
	_let_followers_step_back(point, back)


## Everyone who follows starts a little behind, if there is room.
func _let_followers_step_back(point: Vector2, back: Vector2) -> void:
	var spot := point
	for i: int in _trail.size():
		if _fits(spot + back * 2.0):
			spot += back * 2.0
		_trail[i] = spot
	_trail[0] = point
	_place_followers(false)


func _walk(delta: float) -> void:
	var way := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if way == Vector2.ZERO:
		for walker: Walker in party:
			walker.stride(Vector2.ZERO)
		return
	var running := Input.is_action_pressed("cancel") or (_touch.visible and way.length() > 0.95)
	move(way.normalized() * (RUN_SPEED if running else Walker.WALK_SPEED) * delta)


## Moves Ellie as far as solid things let her, and everybody else after her.
func move(by: Vector2) -> void:
	var walker := leader()
	var before := walker.position
	# Never more than a few pixels at once, so a slow frame cannot jump over a wall.
	while by != Vector2.ZERO:
		var part := by.limit_length(3.0)
		by -= part
		_slide(walker, Vector2(part.x, 0), part.y == 0.0)
		_slide(walker, Vector2(0, part.y), part.x == 0.0)
		if walker.position.distance_to(_trail[0]) >= 2.0:
			_trail.push_front(walker.position)
			_trail.resize(FOLLOW_STEPS * party.size() + 1)
	var moved := walker.position - before
	walker.stride(moved)
	if moved == Vector2.ZERO:
		return
	_place_followers(true)
	_step += moved.length()
	if _step > 22.0:
		_step = 0.0
		Sound.play(STEP_SOUNDS.get(map.footing_at(walker.cell()), "step_stone"))
		for sound: String in map.footsteps:
			if Conditions.met(map.footsteps[sound]):
				Sound.play(sound)
	_arrive(walker.cell())
	# For whoever is in a hurry no time goes by, so the way counts as the time that it would take.
	if player.hurry:
		_lurk(moved.length() / Walker.WALK_SPEED)
		_dive(moved.length() / Walker.WALK_SPEED)


## One axis at a time. Walking straight at a corner slips around it.
func _slide(walker: Walker, by: Vector2, straight: bool) -> void:
	if by == Vector2.ZERO:
		return
	if _fits(walker.position + by):
		walker.position += by
	elif straight:
		var aside := Vector2(by.y, by.x).abs()
		for reach: int in range(1, 8):
			for side: float in [-1.0, 1.0]:
				if _fits(walker.position + by + aside.normalized() * reach * side):
					var nudge := aside.normalized() * side * minf(by.length(), reach)
					if _fits(walker.position + nudge):
						walker.position += nudge
					return


func _fits(point: Vector2) -> bool:
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		if not map.is_free(GameMap.cell_of(point + corner * FOOT)):
			return false
	return true


func _place_followers(walking: bool) -> void:
	for i: int in range(1, party.size()):
		var spot := _trail[mini(FOLLOW_STEPS * i, _trail.size() - 1)]
		var moved := spot - party[i].position
		party[i].position = spot
		party[i].stride(moved if walking else Vector2.ZERO)


## What happens on the cell the leader just stepped on.
func _arrive(cell: Vector2i) -> void:
	_remember_spot()
	if map.is_trap(cell):
		_send_back(cell)
		return
	var exit := map.thing_at(cell, ["exit"])
	if exit == null:
		_on_exit = false
	elif not _on_exit:
		_on_exit = true
		_leave(exit)
		return
	if _touch_trigger(cell):
		return
	for thing: MapThing in map.things:
		if thing.kind == "fight" and thing.present and thing.area.grow(1).has_point(cell):
			if not GameMap.is_friend(thing):
				_meet(thing)
				return


## Plays the scene that waits on this cell, if there is one.
func _touch_trigger(cell: Vector2i) -> bool:
	var trigger := map.thing_at(cell, ["trigger"])
	if trigger == null or not has_event("step %s %s" % [map.id, trigger.id]):
		return false
	play_event("step %s %s" % [map.id, trigger.id])
	return true


## A tile sinks, a puff of dust, and everybody stands at the door again, sneezing.
func _send_back(cell: Vector2i) -> void:
	lock()
	Sound.play("dust_puff")
	var goal := map.spawn_point(map.traps_to)
	if not player.hurry:
		var puff := EffectSprite.new()
		puff.position = GameMap.point_of(cell)
		map.add_child(puff)
		await puff.play("dust_puff")
		await curtain(1.0, 0.15)
	gather(GameMap.point_of(goal.area.position), goal.facing)
	_place_camera()
	await curtain(0.0, 0.2)
	unlock()
	await play_event("trap " + map.id)


## The way back to a ship that lies beside a small island.
const ABOARD: PackedStringArray = ["map_windrunner_deck", "from_berth"]

## The way out, unless the story has something to say first. Such an event ends the trip.
func _leave(exit: MapThing) -> void:
	if has_event("leave %s %s" % [map.id, exit.id]):
		var here := map
		lock()
		await play_event("leave %s %s" % [map.id, exit.id])
		if map != here or not is_inside_tree():
			unlock()
			return
		# One step back, so that Ellie does not stand in the doorway.
		var back := -Vector2(Walker.DIRECTIONS[leader().facing]) * GameMap.TILE
		if _fits(leader().position + back):
			if player.hurry:
				leader().position += back
			else:
				await leader().walk_to(leader().position + back)
			gather(leader().position, leader().facing)
			_on_exit = false
		unlock()
		return
	if exit.to_map == "world_chart":
		enter(ABOARD[0], ABOARD[1])
		return
	if Content.map(exit.to_map).kind == "interior" or Content.map(map.id).kind == "interior":
		Sound.play("door")
	enter(exit.to_map, exit.to_spawn)


# --- Clockwork -----------------------------------------------------------------------------


## The wheels of the Gear Hall turn while nobody talks. Whoever stands on one goes with it.
func _run_gears(delta: float) -> void:
	for wheel: GearWheel in map.gears:
		var was_turning := wheel.is_turning()
		var changed := wheel.run(delta)
		if changed and not was_turning and wheel.area.has_point(leader().cell()):
			_ride = wheel
			_ride_from.clear()
			for walker: Walker in party:
				_ride_from.append(walker.position)
				walker.stride(Vector2.ZERO)
		if _ride == wheel:
			_carry(wheel, wheel.angle())
			if not wheel.is_turning():
				_ride = null
		if changed and not was_turning:
			var away := wheel.middle().distance_to(leader().position) / GameMap.TILE
			if away < 14.0:
				Sound.play("gears")


func is_riding() -> bool:
	return _ride != null


func _carry(wheel: GearWheel, angle: float) -> void:
	for i: int in party.size():
		if wheel.area.has_point(GameMap.cell_of(_ride_from[i])):
			party[i].position = wheel.middle() + (_ride_from[i] - wheel.middle()).rotated(angle)
	if not wheel.is_turning():
		# What was the end of an arm may now be its side, so Ellie steps in from the edge.
		for step: int in GameMap.TILE * 2:
			if not _fits(leader().position):
				leader().position = leader().position.move_toward(wheel.middle(), 1.0)
		# Whoever was still on the ledge joins her.
		_trail.fill(leader().position)
		_place_followers(false)


## What a lever shows after it is used once.
static func next_value(value: int, top: int, way: String) -> int:
	match way:
		"up":
			return mini(value + 1, top)
		"down":
			return maxi(value - 1, 0)
	return (value + 1) % (top + 1)


## A lever may have a scene of its own, which plays first and may turn the dial itself (`on look`), and
## another one for what has changed (`on use`).
func _use_lever(thing: MapThing) -> void:
	lock()
	var before: int = GameSession.dials.get(thing.words["dial"], 0)
	await play_event("look %s %s" % [map.id, thing.id])
	if GameSession.dials.get(thing.words["dial"], 0) == before:
		await turn(thing.words["dial"], next_value(before, thing.numbers["top"], thing.words["way"]))
	await play_event("use %s %s" % [map.id, thing.id])
	unlock()


## How many seed pods the light has woken here.
func _open_pods() -> int:
	return map.things.filter(func(thing: MapThing) -> bool:
		return thing.present and thing.id.begins_with("pod_") and thing.is_in_state("open")).size()


## Sets a dial, and lets the map answer: wheels swing the other way, water rises or falls.
func turn(dial: String, value: int) -> void:
	var before: int = GameSession.dials.get(dial, 0)
	if dial == map.level_dial:
		Sound.play("valve")
	elif map.things.any(func(thing: MapThing) -> bool: return thing.kind == "lever" and thing.words["dial"] == dial):
		Sound.play(TURNS.get(dial.get_slice("_", 0), "lever") as String)
	var open := _open_pods()
	GameSession.dials[dial] = value
	if dial == map.level_dial and value != before and not player.hurry:
		Sound.play("water_level")
		shake = 1.0
		await get_tree().create_timer(0.7).timeout
		shake = 0.0
	refresh()
	if _open_pods() > open:
		Sound.play("pod_open")
	if dial == map.level_dial and party.any(func(walker: Walker) -> bool: return not _fits(walker.position)):
		gather(leader().position, leader().facing)


## Tessa jumps to the other side. The party follows on her ribbon, or she looks around there alone
## and comes back.
func _vault(thing: MapThing) -> void:
	lock()
	var goal := GameMap.point_of(Vector2i(thing.numbers["to_col"], thing.numbers["to_row"]))
	await play_event("look %s %s" % [map.id, thing.id])
	if thing.words["who"] == "ship":
		await _hop(goal)
		unlock()
		return
	var tessa := player.find("tessa")
	var on_bench := tessa == null
	if on_bench:
		tessa = Walker.new("tessa")
		tessa.set_sheet(CastArt.field("tessa"))
		tessa.position = leader().position
		tessa.modulate = leader().modulate
		map.stands.add_child(tessa)
	var start := tessa.position
	await tessa.vault_to(goal, player.hurry)
	if thing.words["who"] == "all":
		for walker: Walker in party:
			if walker != tessa:
				await walker.vault_to(goal, player.hurry)
		gather(goal, leader().facing)
	else:
		await _tessa_alone(GameMap.cell_of(goal))
		await tessa.vault_to(start, player.hurry)
	if on_bench:
		tessa.queue_free()
	unlock()


## Down a line with a pulley: first Ellie, and one after the other whoever follows her.
func _ride_line(thing: MapThing) -> void:
	lock()
	await play_event("look %s %s" % [map.id, thing.id])
	var goal := ZipLine.goal_of(thing)
	if not player.hurry:
		for i: int in party.size():
			if i < party.size() - 1:
				party[i].slide_to(ZipLine.start_of(thing), goal)
				await get_tree().create_timer(0.35).timeout
			else:
				await party[i].slide_to(ZipLine.start_of(thing), goal)
	gather(goal, leader().facing)
	unlock()


## Under water every second counts. Whoever runs out of air wakes at the last vent.
func _dive(seconds: float) -> void:
	if is_busy() or not _breath.hold(self, seconds):
		return
	lock()
	Sound.play("air_gone")
	await curtain(1.0, 0.0 if player.hurry else 0.5)
	gather(_breath.last_place(map), "down")
	_breath.fill()
	_place_camera()
	await curtain(0.0, 0.0 if player.hurry else 0.5)
	unlock()
	await play_event("breath " + map.id)


## Over dry sand with the sky-thruster: the ship jumps, and so do all the plates in the galley.
func _hop(goal: Vector2) -> void:
	Sound.play("thruster")
	if not player.hurry:
		shake = 2.0
		await get_tree().create_timer(0.6).timeout
		shake = 0.0
	await curtain(1.0, 0.3)
	gather(goal, leader().facing)
	_place_camera()
	await curtain(0.0, 0.4)


func _tessa_alone(cell: Vector2i) -> void:
	for step: Vector2i in Walker.DIRECTIONS.values():
		var thing := map.thing_at(cell + step, ["lever", "chest", "look"])
		if thing != null and thing.kind == "lever":
			await _use_lever(thing)
		elif thing != null and thing.kind == "chest" and not GameSession.used.has(thing.id):
			await open_chest(thing.id)
		elif thing != null and thing.kind == "look":
			await play_event("look %s %s" % [map.id, thing.id])


# --- People and things ---------------------------------------------------------------------


## The confirm key: whatever is in front of Ellie, under her feet, or close enough.
func interact() -> void:
	var thing := in_front()
	if thing == null:
		return
	if _edge_of(thing) != leader().position:
		leader().look_at_point(_edge_of(thing))
	if thing.kind == "chest":
		await play_event("look %s %s" % [map.id, thing.id])
		await open_chest(thing.id)
	elif thing.kind == "person":
		var before := thing.walker.facing
		if not is_quieted(thing.id):
			thing.walker.look_at_point(leader().position)
		await play_event("talk " + CastArt.kind_of(thing.id))
		if is_instance_valid(thing) and thing.walker != null and thing.present:
			thing.walker.look(before)
	elif thing.kind == "lever":
		await _use_lever(thing)
	elif thing.kind == "vault":
		await _vault(thing)
	elif thing.kind == "zip":
		await _ride_line(thing)
	elif thing.kind == "save" and not has_event("look %s %s" % [map.id, thing.id]):
		await open_save()
	else:
		await play_event("look %s %s" % [map.id, thing.id])


## What the confirm key would use now, or null: what is right in front of Ellie, or else under her feet, or else
## the nearest thing around her.
func in_front() -> MapThing:
	var way := Vector2(Walker.DIRECTIONS[leader().facing])
	var cell := GameMap.cell_of(leader().position + way * 13.0)
	for step: int in 2:
		var useful := map.things_at(cell, TALKABLE).filter(_does_something)
		var keeper := _keeper_behind(cell, way) if _is_counter(cell) else null
		if keeper != null and (useful.is_empty() or _aside(keeper, way) <= KEEPER_REACH):
			return keeper
		if not useful.is_empty():
			return useful[0]
		if not _is_counter(cell):
			break
		cell += Walker.DIRECTIONS[leader().facing]
	var under := map.things_at(leader().cell(), ["look", "vault"]).filter(_does_something)
	return under[0] if not under.is_empty() else _nearest(way)


## Whoever stands behind the counter at this cell, seen from Ellie, or null.
func _keeper_behind(cell: Vector2i, way: Vector2) -> MapThing:
	var counter: MapThing = map.things_at(cell, TALKABLE).filter(func(thing: MapThing) -> bool: return TALK_THROUGH.has(thing.id))[0]
	var beyond := Rect2i(counter.area.position + Vector2i(way), counter.area.size)
	var best: MapThing = null
	for thing: MapThing in map.things:
		if thing.kind == "person" and thing.present and beyond.intersects(thing.area) and not counter.area.intersects(thing.area) and _does_something(thing):
			if best == null or _aside(thing, way) < _aside(best, way):
				best = thing
	return best


## How many cells somebody stands to the left or right of where Ellie is looking.
func _aside(thing: MapThing, way: Vector2) -> int:
	var to := Vector2(thing.area.position - leader().cell())
	return absi(roundi(to.dot(way.orthogonal())))


func _nearest(way: Vector2) -> MapThing:
	var feet := leader().position
	var best: MapThing = null
	var least := INF
	for thing: MapThing in map.things:
		if not thing.present or not TALKABLE.has(thing.kind):
			continue
		var to := _edge_of(thing) - feet
		var ahead := to.dot(way)
		if to.length() > (REACH if ahead >= -1.0 else REACH_BEHIND):
			continue
		var far := to.length() + (0.0 if ahead > to.length() * 0.7 else NOT_AHEAD) + (SCENERY if ["look", "prop"].has(thing.kind) else 0.0)
		if far < least and _does_something(thing) and _is_open_way(feet, thing):
			least = far
			best = thing
	return best


## The point of a thing that is closest to Ellie's feet.
func _edge_of(thing: MapThing) -> Vector2:
	var area := Rect2(thing.area.position * GameMap.TILE, thing.area.size * GameMap.TILE)
	return leader().position.clamp(area.position, area.end)


## Nobody talks through a wall or over a cliff, only over a counter.
func _is_open_way(from: Vector2, thing: MapThing) -> bool:
	var to := _edge_of(thing)
	for i: int in range(1, 8):
		var cell := GameMap.cell_of(from.lerp(to, i / 8.0))
		if not thing.area.has_point(cell) and not map.is_free(cell) and not _is_counter(cell):
			return false
	return true


func _is_counter(cell: Vector2i) -> bool:
	return map.things_at(cell, TALKABLE).any(func(thing: MapThing) -> bool: return TALK_THROUGH.has(thing.id))


func has_event(on: String) -> bool:
	return _book != null and _book.has_any(on)


## Plays the first event that fits, if there is one.
func play_event(on: String) -> void:
	var event := _book.find(on) if _book != null else null
	if event != null:
		await player.play(event)


func event(id: String) -> StoryEvent:
	return _book.event(id)


func _does_something(thing: MapThing) -> bool:
	match thing.kind:
		"chest":
			return not GameSession.used.has(thing.id)
		"save", "vault", "lever", "zip":
			return true
		"person":
			return has_event("talk " + CastArt.kind_of(thing.id))
	return has_event("look %s %s" % [map.id, thing.id])


func open_chest(id: String) -> void:
	lock()
	var chest := Content.chest(id)
	GameSession.used[id] = true
	Sound.play("chest_open")
	map.refresh()
	if chest.marks > 0:
		await player.earn(chest.marks)
	else:
		await player.give(chest.item, chest.count)
	unlock()


## An enemy group on the map. Beaten ones stay away until the party rests at an inn. A scene may play
## first, and may send the group away. Kate may make friends with them instead.
func _meet(thing: MapThing) -> void:
	lock()
	var encounter := Content.encounter(thing.id)
	meeting = thing
	await play_event("meet %s %s" % [map.id, GameMap.fight_name(thing)])
	if is_instance_valid(thing) and thing.present and not GameMap.is_friend(thing):
		await play_event("greet " + encounter.groups[0].enemy)
	meeting = null
	if not is_instance_valid(thing) or not thing.present or GameMap.is_friend(thing):
		unlock()
		return
	if await fight(encounter.groups, {}) == "won":
		GameSession.used[GameMap.fight_name(thing)] = true
		map.refresh()
	unlock()


## Time goes by in a wild place, and perhaps somebody has waited for it.
func _lurk(seconds: float) -> void:
	if is_busy() or is_riding() or _on_exit:
		return
	var encounter := _ambush.wait(map, leader().cell(), seconds)
	if encounter != "":
		_jump_out(encounter)


## An attack without a warning, or nearly: Champ hears it first.
func _jump_out(encounter: String) -> void:
	lock()
	if GameSession.party.active().any(func(one: PartyMember) -> bool: return one.id == "champ"):
		Sound.play("champ_bark")
	await player.emote(leader().id, "surprise")
	await fight(Content.encounter(encounter).groups, {})
	unlock()


## Opens a battle on top of the map and returns how it ended.
func fight(groups: Array[EnemyGroup], how: Dictionary) -> String:
	var screen := BATTLE.instantiate() as BattleScreen
	screen.hurry = player.hurry
	screen.strategy = strategy
	how["background"] = battle_background()
	Sound.play("static_hum")
	await curtain(1.0, 0.3)
	overlay.add_child(screen)
	screen.start(groups, how)
	await curtain(0.0, 0.2)
	var result: String = await screen.ended
	_ambush.rest()
	await curtain(1.0, 0.3)
	screen.queue_free()
	refresh()
	await curtain(0.0, 0.3)
	if result == "gave_up":
		left_for_title.emit()
	return result


## Maps of a settlement share the picture of the nearest wild place.
func battle_background() -> String:
	var name := map.id.trim_prefix("map_")
	return name if ResourceLoader.exists("res://assets/backgrounds/%s.png" % name) else "verbena_hill_road"


## Lets the player send everybody to one of the two doors. Empty when nobody goes yet.
func choose_teams() -> PackedStringArray:
	var screen := TeamScreen.new()
	overlay.add_child(screen)
	var first: PackedStringArray = await screen.chosen
	screen.queue_free()
	return first


## A picture over the map, below the dialogue box, until a scene takes it away or ends.
func show_picture(name: String) -> void:
	_picture.visible = name != ""
	if name != "":
		_picture.texture = load(PICTURES % name) as Texture2D


func open_menu() -> void:
	lock()
	var menu := MENU.instantiate() as MenuScreen
	overlay.add_child(menu)
	var leaving := [false]
	menu.title_chosen.connect(func() -> void:
		leaving[0] = true
		menu.closed.emit())
	var switching := [false]
	menu.switch_chosen.connect(func() -> void:
		switching[0] = true
		menu.closed.emit())
	await menu.closed
	menu.queue_free()
	if switching[0]:
		unlock()
		await switch_team()
		return
	if leaving[0]:
		left_for_title.emit()
		return
	if not walks_as_it_should():
		gather(leader().position, leader().facing)
	unlock()


## A bell, a lantern or a trough: the party rests its legs and the run is written down.
func open_save() -> void:
	lock()
	Sound.play("save_bell")
	var screen := SAVE.instantiate() as SaveScreen
	overlay.add_child(screen)
	var slot := await screen.pick(true)
	screen.queue_free()
	if slot != "":
		GameSession.spawn = _spawn_near_save()
		var err := GameSession.save(slot)
		await dialogue.say("", "", tr("save.done" if err == OK else "save.failed"))
	unlock()


## A loaded run starts at the spawn that is closest to where it was saved.
func _spawn_near_save() -> String:
	var best := ""
	var closest := INF
	for thing: MapThing in map.things:
		if thing.kind == "spawn":
			var away := GameMap.point_of(thing.area.position).distance_to(leader().position)
			if away < closest:
				closest = away
				best = thing.id
	return best


func open_shop(shop: String) -> void:
	var screen := SHOP.instantiate() as ShopScreen
	overlay.add_child(screen)
	screen.open(shop)
	await screen.closed
	screen.queue_free()


## Out through the fog in the skiff. Afterward the party is back on the map it left.
func sail() -> void:
	var voyage := VOYAGE.instantiate() as VoyageScreen
	voyage.hurry = player.hurry
	await _open_steered(voyage)
	await voyage.sail(self)
	await curtain(1.0, 0.8)
	voyage.queue_free()
	move_child(_touch, _picture.get_index())


## Where the Windrunner lies: the dial `ship_at` counts the islands of the chart, and 0 is Port Brass,
## where she was found.
static func ship_island() -> String:
	var at: int = GameSession.dials.get("ship_at", 0)
	return ChartScreen.ISLANDS.keys()[at - 1] if at > 0 else "port_brass"


## Lets the player pick an island and sails there. False when the ship stays.
func open_chart() -> bool:
	var chart := CHART.instantiate() as ChartScreen
	overlay.add_child(chart)
	var island := await chart.pick(ship_island())
	chart.queue_free()
	if island == "":
		return false
	await curtain(1.0, 0.4)
	var sailing := SAILING.instantiate() as SailingScreen
	sailing.hurry = player.hurry
	overlay.add_child(sailing)
	await curtain(0.0, 0.4)
	await sailing.sail(map.is_dark())
	await curtain(1.0, 0.4)
	sailing.queue_free()
	GameSession.dials["ship_at"] = ChartScreen.ISLANDS.keys().find(island) + 1
	await curtain(0.0, 0.4)
	return true


func run_race() -> void:
	await curtain(1.0, 0.4)
	var race := RACE.instantiate() as RaceScreen
	race.hurry = player.hurry
	overlay.add_child(race)
	await curtain(0.0, 0.4)
	var result: Array = await race.over
	await curtain(1.0, 0.4)
	race.queue_free()
	GameSession.dials["race_seconds"] = ceili(result[0])
	GameSession.dials["race_parcels"] = result[1]
	await curtain(0.0, 0.4)


## Tessa rides line 1, 2 or 3 of Tower Row. True when she has the hook. The dial `zip_bumps` counts the gulls.
func ride_the_line(line: int) -> bool:
	var ride := (load("res://scenes/race/zip_screen.tscn") as PackedScene).instantiate() as ZipScreen
	ride.hurry = player.hurry
	await _open_steered(ride)
	ride.ride(line)
	var result: Array = await ride.over
	GameSession.dials["zip_bumps"] = GameSession.dials.get("zip_bumps", 0) + result[1]
	await _close_steered(ride)
	return result[0]


## Ellie's birds draw a path, and the lanterns follow.
func draw_in_the_sky() -> void:
	var sky := (load("res://scenes/race/sky_screen.tscn") as PackedScene).instantiate() as SkyScreen
	sky.hurry = player.hurry
	await _open_steered(sky)
	await sky.over
	await _close_steered(sky)


## A screen in which the player steers: the stick and the buttons lie on top of it.
func _open_steered(screen: Control) -> void:
	await curtain(1.0, 0.4)
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.add_child(screen)
	move_child(_touch, overlay.get_index())
	await curtain(0.0, 0.4)


func _close_steered(screen: Control) -> void:
	await curtain(1.0, 0.4)
	screen.queue_free()
	move_child(_touch, _picture.get_index())
	await curtain(0.0, 0.4)


## True when the player played the tune back.
func play_bells(tune: String) -> bool:
	var pad := BELLS.instantiate() as BellPad
	overlay.add_child(pad)
	var notes := PackedInt32Array()
	for note: String in tune:
		notes.append(note.to_int())
	var right: bool = await pad.play(notes)
	pad.queue_free()
	return right


## True when the player put all four pictures together.
func open_keypad() -> bool:
	var pad := KEYPAD.instantiate() as Keypad
	overlay.add_child(pad)
	var right: bool = await pad.solve()
	pad.queue_free()
	return right


## Gives every person and enemy of the map a body.
func _stand_people() -> void:
	for thing: MapThing in map.things:
		if thing.kind == "person":
			thing.walker = Walker.new(thing.id)
			thing.walker.set_sheet(CastArt.field(thing.id), 4 if CastArt.is_cast(thing.id) else 12)
			thing.walker.position = thing.position - Vector2(0, 2)
			thing.walker.look(thing.facing)
			map.stands.add_child(thing.walker)
		elif thing.kind == "fight":
			thing.walker = Walker.new(thing.id)
			thing.walker.set_prop("res://assets/enemies/field_%s.png" % Content.encounter(thing.id).groups[0].enemy)
			thing.walker.position = thing.position - Vector2(0, 2)
			map.stands.add_child(thing.walker)


# --- What the player sees ------------------------------------------------------------------


func curtain(alpha: float, seconds: float) -> void:
	if player.hurry or is_equal_approx(_curtain.color.a, alpha):
		_curtain.color.a = alpha
		return
	var tween := create_tween()
	tween.tween_property(_curtain, "color:a", alpha, seconds)
	await tween.finished


func _place_camera() -> void:
	if map == null or party.is_empty():
		return
	var shown := size
	var whole := Vector2(map.cells * GameMap.TILE)
	var center: Vector2 = camera if camera != null else leader().position - Vector2(0, 8)
	var corner := Vector2.ZERO
	for axis: int in 2:
		var least := minf(0.0, (whole[axis] - shown[axis]) / 2.0)
		var most := maxf(least, whole[axis] - shown[axis])
		if axis == 1 and camera != null and INDOORS.has(Content.map(map.id).kind):
			most = maxf(most, whole.y - shown.y + BOX_HEIGHT)
		corner[axis] = clampf(center[axis] - shown[axis] / 2.0, least, most)
	if shake > 0.0:
		corner += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake
	view.position = -corner.round()


## Near the lower edge of a map the box would cover Ellie. A scene that moves the camera, and the
## voyage, are made for a box at the bottom.
func _place_dialogue() -> void:
	if dialogue.visible and map != null and not party.is_empty():
		var follows := camera == null and overlay.get_child_count() == 0
		dialogue.stand_at_top(box_at_top or follows and leader().position.y + view.position.y > size.y - 72.0)


func _show_prompt() -> void:
	var thing := in_front() if not is_busy() else null
	_prompt.visible = thing != null
	if thing != null:
		var bob := 1 if fmod(GameSession.playtime, 0.8) < 0.4 else 0
		_prompt.position = (leader().position - Vector2(0, 32 + bob)).round()
	_scent.follow(self, SMELL_CELLS)


func _show_banner() -> void:
	_banner.text = Content.map(map.id).display_name
	var tween := create_tween()
	tween.tween_property(_banner, "modulate:a", 1.0, 0.3)
	tween.tween_interval(1.6)
	tween.tween_property(_banner, "modulate:a", 0.0, 0.5)
