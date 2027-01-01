class_name ScriptedPlayer
extends Node
## Plays the game through its real screens: walks with Ellie, uses what is in front of her, reads
## every line, answers questions, fights, shops and saves. Nothing waits for the clock.
## With `--trace` after `--` it prints every step it takes.

## Pixels per step, and steps per frame.
const STEP: float = 8.0
const STEPS: int = 12
const PATIENCE: int = 3000
## Some things take a moment by the clock, and a fast machine has shown 3000 frames before it is over.
const PATIENCE_SECONDS: float = 10.0
const HERD_SECONDS: float = 300.0

var world: WorldScreen
## Part of a question to the number of the answer. Other questions get the first answer.
var answers: Dictionary[String, int] = {}
## What to buy when a shop opens, once each.
var shopping: PackedStringArray = []
var bought: PackedStringArray = []
## How much of something to have in the bag after a visit to a shop.
var larder: Dictionary[String, int] = {}
var problems: PackedStringArray = []
## The island to choose on the sea chart. Nothing means to close it.
var sail_to: String = ""
## The game hangs. Nothing more is tried, so that the test ends and tells where.
var stuck: bool = false
var fights: int = 0
## The groups beaten so far. They are back on the map after a night, but once is enough.
var _beaten: Dictionary[String, bool] = {}
var _battle: BattleScreen
var lines: int = 0
var visited: Dictionary[String, bool] = {}


func _trace(text: String) -> void:
	if OS.get_cmdline_user_args().has("--trace"):
		var health := GameSession.party.members.map(func(one: PartyMember) -> String:
			return "%s %d: %d/%d" % [one.id, one.level, one.hp, one.stat("max_hp")])
		printerr("%6d  %s %s: %s  (%s)" % [Engine.get_process_frames(), world.map.id, world.leader().cell(), text,
				", ".join(PackedStringArray(health))])


## Begins or continues the current run.
func begin() -> void:
	# Without a window every frame would sleep for 7 ms.
	OS.low_processor_usage_mode_sleep_usec = 1
	world = Main.WORLD.instantiate() as WorldScreen
	add_child(world)
	world.player.hurry = true
	world.dialogue.instant = true
	world.strategy = func(battle: Battle, who: Fighter) -> BattleCommand:
		return SimpleStrategy.choose(battle, who)
	world.left_for_title.connect(func() -> void:
		problems.append("%s %s: the party gave up in battle %d" % [world.map.id, world.leader().cell(), fights])
		_trace(problems[-1]))
	world.begin()
	await idle()


func _process(_delta: float) -> void:
	if world == null or world.map == null:
		return
	visited[world.map.id] = true
	if world.dialogue.is_asking():
		var question := world.dialogue.shown_text()
		var answer := 0
		for part: String in answers:
			if question.contains(part):
				answer = answers[part]
		world.dialogue.choose(answer)
	elif world.dialogue.visible:
		lines += 1
		world.dialogue.advance()
	for screen: Node in world.overlay.get_children():
		if screen is BattleScreen and screen != _battle:
			_battle = screen as BattleScreen
			fights += 1
			_trace("battle %d" % fights)
		elif screen is ShopScreen and not screen.is_queued_for_deletion():
			_shop(screen as ShopScreen)
		elif screen is SaveScreen and not screen.is_queued_for_deletion():
			(screen as SaveScreen).choose("slot_1")
		elif screen is ChartScreen and not screen.is_queued_for_deletion():
			# Since the relay is gone one core works at a time, and the ship needs the right one.
			for i: int in Relay.SHIP_PARTS.size():
				if sail_to != "" and ChartScreen.lacks(sail_to) != "":
					Relay.next_ship_part()
			(screen as ChartScreen).chosen.emit(sail_to)
		elif screen is RaceScreen and not (screen as RaceScreen).run.finished:
			RacePlayer.new((screen as RaceScreen).run).finish()
		elif screen is BellPad and not screen.is_queued_for_deletion():
			(screen as BellPad).over.emit(true)
		elif screen is Keypad and not screen.is_queued_for_deletion():
			for i: int in Keypad.KEYS:
				(screen as Keypad).press(i)
				(screen as Keypad).press((screen as Keypad).partner_of(i))
		elif screen is TeamScreen and not screen.is_queued_for_deletion():
			(screen as TeamScreen).chosen.emit((screen as TeamScreen).suggestion())


## Waits until the player could walk again.
func idle() -> void:
	var quiet := 0
	var frames := 0
	var since := Time.get_ticks_msec()
	while frames < PATIENCE or Time.get_ticks_msec() - since < PATIENCE_SECONDS * 1000.0:
		frames += 1
		await get_tree().process_frame
		quiet = quiet + 1 if not world.is_busy() and world.overlay.get_child_count() == 0 else 0
		if quiet >= 3:
			return
	stuck = true
	problems.append("%s: the game never came back (last scenes: %s; open: %s; dialogue: %s)" % [world.map.id,
			world.player.played.slice(-3), world.overlay.get_children(), world.dialogue.visible])
	_trace(problems[-1])


## Walks to a cell. Fights and scenes on the way are played.
func go(cell: Vector2i) -> void:
	var here := world.map
	for i: int in PATIENCE:
		if stuck or world.map != here or world.leader().cell() == cell:
			break
		if world.is_busy():
			await idle()
			eat()
			continue
		var way := world.map.path(world.leader().cell(), cell)
		if way.is_empty():
			problems.append("%s: no way from %s to %s" % [here.id, world.leader().cell(), cell])
			return
		for step: int in STEPS:
			# In a hurry the curtain takes no time, so one step can already end on the next map.
			if world.is_busy() or world.map != here or way.is_empty():
				break
			var goal := GameMap.point_of(way[0])
			world.move((goal - world.leader().position).limit_length(STEP))
			if world.leader().position.distance_to(goal) < 0.5:
				way.pop_front()
		if world.is_busy() and world._on_exit and way.size() <= 1:
			# Either the way leads on, or the story said no and sends everybody a step back. Once is enough.
			break
		await get_tree().process_frame
	if not stuck:
		await idle()


## Walks up to something, faces it and presses confirm.
func use(id: String) -> void:
	if stuck:
		return
	_trace("use " + id)
	var thing := world.map.thing(id)
	if thing == null or not thing.present:
		problems.append("%s: there is no %s here now" % [world.map.id, id])
		return
	var stand := _beside(thing)
	if stand.x < 0:
		problems.append("%s: nobody can reach %s" % [world.map.id, id])
		return
	await go(stand)
	if stuck or world.map.thing(id) != thing or not thing.present:
		return
	var cell := world.leader().cell()
	world.leader().position = GameMap.point_of(cell)
	for way: String in Walker.DIRECTIONS:
		world.leader().look(way)
		if world.in_front() != null and world.in_front().id == id:
			world.interact()
			await idle()
			return
	problems.append("%s: %s does nothing" % [world.map.id, id])


## Fights everybody on this map who can be reached from here. With a limit it is careful as well, and
## stops as soon as somebody at the front is badly hurt and there is nothing left to eat, and it leaves
## alone whom it has beaten before.
func fight_all(most: int = 0) -> void:
	var here := world.map
	var first := fights
	for thing: MapThing in here.things:
		if thing.kind != "fight" or not thing.present or stuck or world.map != here:
			continue
		if most > 0:
			if _beaten.has(here.id + GameMap.fight_name(thing)):
				continue
			eat()
			if fights - first >= most or GameSession.party.active().any(func(one: PartyMember) -> bool: return one.hp * 2 < one.stat("max_hp")):
				return
		var cell := GameMap.cell_of(thing.position)
		if not here.path(world.leader().cell(), cell).is_empty():
			_trace("fight " + thing.id)
			eat()
			var name := GameMap.fight_name(thing)
			await go(cell)
			if GameSession.used.has(name):
				_beaten[here.id + name] = true


## How many groups on this map have never been beaten.
func groups_left() -> int:
	return world.map.things.filter(func(thing: MapThing) -> bool:
		return thing.kind == "fight" and thing.present and not _beaten.has(world.map.id + GameMap.fight_name(thing))).size()


## Whoever is badly hurt eats a mango before the next fight.
func eat() -> void:
	for member: PartyMember in GameSession.party.members:
		for fruit: String in ["it_golden_mango", "it_mango"]:
			while member.hp * 2 < member.stat("max_hp") and GameSession.bag.use(fruit, [member]):
				pass


## Before a big fight everybody is made well again, as far as the bag allows.
func feast() -> void:
	for member: PartyMember in GameSession.party.active():
		while member.hp * 5 < member.stat("max_hp") * 4 and GameSession.bag.use("it_golden_mango", [member]):
			pass
		while member.mp * 2 < member.stat("max_mp") and GameSession.bag.use("it_reef_tonic", [member]):
			pass


## Walks somewhere with the baby raptors: a few steps, a rest until all three are close, and on.
func herd_to(id: String) -> void:
	if stuck:
		return
	_trace("herd to " + id)
	var here := world.map
	var goal := here.thing(id).area
	Engine.time_scale = 8.0
	# They walk by the clock, so a fast machine needs more frames for it than a slow one.
	var patience := HERD_SECONDS
	while true:
		if stuck or world.map != here:
			break
		if goal.has_point(world.leader().cell()) and not world.is_busy() and GameSession.dials.get("herd", 3) == 3:
			break
		patience -= get_process_delta_time()
		if patience < 0.0:
			problems.append("%s: the raptors never came to %s" % [here.id, id])
			break
		if world.is_busy():
			await idle()
			continue
		if GameSession.dials.get("herd", 3) == 3:
			var way := here.path(world.leader().cell(), goal.position)
			if way.is_empty():
				problems.append("%s: no way with the raptors to %s" % [here.id, id])
				break
			var next := GameMap.point_of(way[0])
			world.move((next - world.leader().position).limit_length(Walker.WALK_SPEED * get_process_delta_time()))
		await get_tree().process_frame
	Engine.time_scale = 1.0
	await idle()


## Leads the other of two teams from here on.
func change_team() -> void:
	if stuck:
		return
	_trace("change team")
	await world.switch_team()
	await idle()


## Whether there is a way on foot to an exit from here.
func can_reach(id: String) -> bool:
	var thing := world.map.thing(id)
	return thing != null and thing.present and world.map.is_free(thing.area.position) \
			and not world.map.path(world.leader().cell(), thing.area.position).is_empty()


## Goes through an exit, or onto a trigger.
func enter(id: String) -> void:
	if stuck:
		return
	_trace("enter " + id)
	var thing := world.map.thing(id)
	if thing == null or not thing.present:
		problems.append("%s: there is no way %s now" % [world.map.id, id])
		return
	var before := world.map
	for y: int in thing.area.size.y:
		for x: int in thing.area.size.x:
			var cell := thing.area.position + Vector2i(x, y)
			if world.map == before and world.map.is_free(cell) and not world.map.path(world.leader().cell(), cell).is_empty():
				await go(cell)
				return
	problems.append("%s: no way to %s" % [before.id, id])


## Crosses the Gear Hall: steps onto each wheel while it rests, is carried along, and gets off where
## the way to the cell is open. Time runs faster meanwhile, because the wheels keep their own.
func ride(wheels: PackedStringArray, cell: Vector2i) -> void:
	if stuck:
		return
	var here := world.map
	Engine.time_scale = 8.0
	for id: String in wheels:
		_trace("ride " + id)
		var wheel: GearWheel = here.gears.filter(func(one: GearWheel) -> bool: return one.id == id)[0]
		await _walk_when_open(GameMap.cell_of(wheel.middle()))
	await _walk_when_open(cell)
	Engine.time_scale = 1.0


## Waits for the way to a cell, and goes there before the wheels turn again.
func _walk_when_open(cell: Vector2i) -> void:
	var here := world.map
	for i: int in PATIENCE * 4:
		if stuck or world.map != here or world.leader().cell() == cell:
			return
		if world.is_busy():
			await idle()
			continue
		var way := world.map.path(world.leader().cell(), cell)
		if not way.is_empty() and not world.is_riding():
			for next: Vector2i in way:
				var goal := GameMap.point_of(next)
				for step: int in STEPS:
					if not world.is_busy() and world.map == here and world.leader().position.distance_to(goal) > 0.5:
						world.move((goal - world.leader().position).limit_length(STEP))
		await get_tree().process_frame
	problems.append("%s: the wheels never led from %s to %s" % [here.id, world.leader().cell(), cell])


## A counter may stand between Ellie and somebody.
func _beside(thing: MapThing) -> Vector2i:
	var best := Vector2i(-1, -1)
	var shortest := 100000
	var area := thing.area
	for y: int in range(area.position.y, area.end.y):
		for x: int in range(area.position.x, area.end.x):
			for way: Vector2i in Walker.DIRECTIONS.values():
				var cell := Vector2i(x, y) + way
				var between := world.map.thing_at(cell, ["prop"])
				if between != null and WorldScreen.TALK_THROUGH.has(between.id):
					cell += way
				if area.has_point(cell) or not world.map.is_free(cell):
					continue
				var length := world.map.path(world.leader().cell(), cell).size()
				if cell == world.leader().cell():
					length = 0
				elif length == 0:
					continue
				if length < shortest:
					shortest = length
					best = cell
	if best.x < 0 and world.map.is_free(area.position) and not world.map.path(world.leader().cell(), area.position).is_empty():
		return area.position
	return best


func _shop(screen: ShopScreen) -> void:
	for entry: ShopEntry in screen.on_sale():
		if shopping.has(entry.item) and not bought.has(entry.item) and screen.buy(entry):
			bought.append(entry.item)
		while GameSession.bag.count_of(entry.item) < larder.get(entry.item, 0) and screen.buy(entry):
			pass
	screen.closed.emit()
