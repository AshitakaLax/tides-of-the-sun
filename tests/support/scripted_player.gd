class_name ScriptedPlayer
extends Node
## Plays the game through its real screens: walks with Ellie, uses what is in front of her, reads
## every line, answers questions, fights, shops and saves. Nothing waits for the clock.
## With `--trace` after `--` it prints every step it takes.

## Pixels per step, and steps per frame.
const STEP: float = 8.0
const STEPS: int = 12
const PATIENCE: int = 3000

var world: WorldScreen
## Part of a question to the number of the answer. Other questions get the first answer.
var answers: Dictionary[String, int] = {}
## What to buy when a shop opens, once each.
var shopping: PackedStringArray = []
var bought: PackedStringArray = []
var problems: PackedStringArray = []
## The island to choose on the sea chart. Nothing means to close it.
var sail_to: String = ""
## The game hangs. Nothing more is tried, so that the test ends and tells where.
var stuck: bool = false
var fights: int = 0
var lines: int = 0
var visited: Dictionary[String, bool] = {}


func _trace(text: String) -> void:
	if OS.get_cmdline_user_args().has("--trace"):
		printerr("%6d  %s %s: %s" % [Engine.get_process_frames(), world.map.id, world.ellie().cell(), text])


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
	world.left_for_title.connect(func() -> void: problems.append("the party gave up"))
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
		if screen is ShopScreen and not screen.is_queued_for_deletion():
			_shop(screen as ShopScreen)
		elif screen is SaveScreen and not screen.is_queued_for_deletion():
			(screen as SaveScreen).choose("slot_1")
		elif screen is ChartScreen and not screen.is_queued_for_deletion():
			(screen as ChartScreen).chosen.emit(sail_to)
		elif screen is RaceScreen and not (screen as RaceScreen).run.finished:
			RacePlayer.new((screen as RaceScreen).run).finish()
		elif screen is BellPad and not screen.is_queued_for_deletion():
			(screen as BellPad).over.emit(true)


## Waits until the player could walk again.
func idle() -> void:
	var quiet := 0
	for i: int in PATIENCE:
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
		if stuck or world.map != here or world.ellie().cell() == cell:
			break
		if world.is_busy():
			await idle()
			continue
		var way := world.map.path(world.ellie().cell(), cell)
		if way.is_empty():
			problems.append("%s: no way from %s to %s" % [here.id, world.ellie().cell(), cell])
			return
		for step: int in STEPS:
			if world.is_busy() or way.is_empty():
				break
			var goal := GameMap.point_of(way[0])
			world.move((goal - world.ellie().position).limit_length(STEP))
			if world.ellie().position.distance_to(goal) < 0.5:
				way.pop_front()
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
	var cell := world.ellie().cell()
	world.ellie().position = GameMap.point_of(cell)
	for way: String in Walker.DIRECTIONS:
		world.ellie().look(way)
		if world.in_front() == thing:
			world.interact()
			await idle()
			return
	problems.append("%s: %s does nothing" % [world.map.id, id])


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
			if world.map == before and world.map.is_free(cell) and not world.map.path(world.ellie().cell(), cell).is_empty():
				await go(cell)
				return
	problems.append("%s: no way to %s" % [before.id, id])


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
				var length := world.map.path(world.ellie().cell(), cell).size()
				if cell == world.ellie().cell():
					length = 0
				elif length == 0:
					continue
				if length < shortest:
					shortest = length
					best = cell
	if best.x < 0 and world.map.is_free(area.position) and not world.map.path(world.ellie().cell(), area.position).is_empty():
		return area.position
	return best


func _shop(screen: ShopScreen) -> void:
	for entry: ShopEntry in screen.on_sale():
		if shopping.has(entry.item) and not bought.has(entry.item) and screen.buy(entry):
			bought.append(entry.item)
	screen.closed.emit()
