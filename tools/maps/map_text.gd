extends RefCounted
## Reads a map written as text in `tools/maps/<map_id>.txt`: a grid of ground and a list of what
## stands on it. Only the map builder and the tests use this. The game loads the built scenes.
##
##     family verbena_cay lantern_cove
##     music mus_verbena_cay
##     music_when mus_theme_dogs quest:sq_runaway_shell_bots=1
##     dark_when night
##     levels canal_water canal_low canal canal_high
##     traps from_steps !kate_joined
##     weather mist !mistwood_reached
##     footsteps purse_step red_night
##     air 60 !prism_hall_open
##     glow_steps starry
##
##     ground
##     ~~~---...
##     ~~---....
##
##     objects
##     spawn start 5 1 down
##     exit 8 0 1 2 map_lantern_cove from_reef
##     prop ladder 3 2 1 3 rope_ladder if=core_verbena_lent
##     person npc_old_siro 4 1 left if=static_seen,!core_verbena_lent
##
## Every object line is: kind, name, column, row, then what that kind needs, then conditions.
## `if=` lists what has to be true for the object to be there, in the words of `Conditions`.
##
## `dark_when` says when it is night on this map. `levels` names a dial of `GameSession` and the
## three looks of the ground `canal`, for the dial at 0, 1 and 2. At 0 people can walk on its bed.
## `traps` names the spawn to which a step on a `trap_tile` sends people back, and when it does.
## `weather` is mist, sun, showers, cloud or petals, always or while its conditions are met. A map may
## have several.
## `footsteps` is a sound that every step makes besides its own, always or while its conditions are met.
## `air` is for places under water: so many seconds of breath, always or while its conditions are met. Every
## `vent` gives it back, and so must the diving bell, with a vent beside it.
## `glow_steps` says when every step leaves a ring of light, except on a `dull` place.
## The track `-` in `music_when` is silence.
## An exit to `world_chart` goes back aboard the ship: the cays have no other way.

## Ground character to [name, can be walked on].
const GROUND: Dictionary[String, Array] = {
	"~": ["deep", false], "-": ["shallow", true], ".": ["sand", true], ",": ["grass", true],
	":": ["road", true], "=": ["pier", true], "#": ["cliff", false], "^": ["cliff_top", true],
	"H": ["stairs", true], "T": ["thicket", false],
	"_": ["floor", true], "r": ["rug", true], "W": ["wall", false], "L": ["ladder", true],
	"o": ["cave_floor", true], "w": ["cave_wall", false], "p": ["pool", false],
	# Brass Quay: streets, the market square, and the walls that hold up one street above another.
	"k": ["cobble", true], "K": ["paving", true], "B": ["terrace", false],
	# The Undertow: iron floor, brick wall, the water of the canal with its rim, and the depth under the gears.
	"g": ["grating", true], "G": ["brick_wall", false], "u": ["canal", false], "U": ["canal_rim", false],
	"v": ["pit", false],
	# The Temple of Two Hands: a floor plate that puffs dust while the map's traps are set.
	"x": ["trap_tile", true],
	# The Windrunner.
	"d": ["deck", true], "O": ["hull", false],
	" ": ["nothing", false],
}
## Characters for small things that stand on the ground around them: [art, can be walked on].
const SCATTER: Dictionary[String, Array] = {
	"P": ["palm", false], "R": ["rock", false], "C": ["coral", false], "c": ["grey_coral", false],
	"f": ["flowers", true], ";": ["tall_grass", true], "F": ["fence", false],
	"S": ["stalagmite", false], "*": ["crystal", false],
	"Y": ["tree", false], "y": ["fern", true], "b": ["bush", false], "i": ["orchid", true],
}
## Kind to the words after its column and row. `w` and `h` are its size on the ground.
const KINDS: Dictionary[String, Array] = {
	"spawn": ["dir"],
	"exit": ["w", "h", "map", "spawn"],
	"person": ["dir"],
	"chest": [],
	"fight": [],
	## Something solid to walk around, or to look at when a scene has its name. The art `-` is
	## invisible.
	"prop": ["w", "h", "art"],
	## Stands there like a prop, but people walk through below it: an arch.
	"stand": ["w", "h", "art"],
	## The same, but flat: people walk over it.
	"flat": ["w", "h", "art"],
	## Travels from its place to another one in so many seconds, stays away for `pause` seconds, and comes
	## again. Nobody bumps into it: a tram on its line, a boat, a fish behind glass.
	"glide": ["w", "h", "art", "to_col", "to_row", "seconds", "pause"],
	## Makes ground walkable that is not.
	"bridge": ["w", "h", "art"],
	## Not drawn: a place to look at, such as a window in a wall.
	"look": ["w", "h"],
	## Plays the scene with its name when somebody steps on it.
	"trigger": ["w", "h"],
	"save": ["w", "h", "art"],
	## Champ smells it from a few steps away.
	"scent": [],
	## A wheel of 7x7 that is also a floor. Its arm swings between the side `home` and the side
	## `first`, or `second` while the dial is at 1. Sides are down, left, up and right.
	"gear": ["w", "h", "dial", "home", "first", "second"],
	## Turns a dial between 0 and `top` each time it is used. `way` is up, down, or next, which
	## begins again at 0. The states of its art are the values of the dial.
	"lever": ["w", "h", "art", "dial", "top", "way"],
	## Tessa crosses from here to another cell. `who` is all when the party follows her, or
	## tessa when she only uses what is beside that cell and comes back. With `ship` the Windrunner hops
	## there with everybody, once she has the sky-thruster.
	"vault": ["w", "h", "to_col", "to_row", "who"],
	## A sound that is louder the closer Ellie is, heard from `reach` cells away.
	"hum": ["sound", "reach"],
	## A wild place: whoever is in it for a while is attacked by one of these encounters, with a comma
	## between them. See `scripts/world/ambush.gd`.
	"ambush": ["w", "h", "encounters"],
	## A line with a pulley, from one platform down to another cell. It runs one way; the way back is a line of
	## its own. The rope is drawn by the game, 30 pixels above the ground, so a post belongs at both ends.
	"zip": ["w", "h", "to_col", "to_row"],
	## Bubbles out of the ground: whoever walks through them breathes.
	"vent": ["w", "h", "art"],
	## Not drawn: here no step glows.
	"dull": ["w", "h"],
}
const WEATHER: PackedStringArray = ["mist", "sun", "showers", "cloud", "petals"]
const SOLID: PackedStringArray = ["person", "chest", "prop", "save", "lever"]
const SIDES: PackedStringArray = ["down", "left", "up", "right"]

var id: String
## Tile families, the ground's first.
var families: PackedStringArray = []
var music: String
## Conditions to the track that plays instead while they are met.
var music_when: Dictionary[String, String] = {}
var dark_when: String = ""
## The dial of the water and the three looks of the canal, or empty.
var levels: PackedStringArray = []
## Where the traps send people, and when they are set.
var traps_to: String = ""
var traps_when: String = ""
## Kind of weather to its conditions.
var weather: Dictionary[String, String] = {}
## A sound that steps make to its conditions.
var footsteps: Dictionary[String, String] = {}
## Seconds of breath under water, 0 where there is air, and when it counts.
var air: float = 0.0
var air_when: String = ""
## When steps leave light, or empty for never.
var glow_when: String = ""
var rows: PackedStringArray = []
## Each has kind, name, area (Rect2i), if (String) and the words of its kind.
var objects: Array[Dictionary] = []
var problems: PackedStringArray = []


static func read(map_id: String) -> RefCounted:
	var map := new()
	map.id = map_id
	var path := "res://tools/maps/%s.txt" % map_id
	if not FileAccess.file_exists(path):
		map.problems.append("no file " + path)
		return map
	var part := ""
	for line: String in FileAccess.get_file_as_string(path).split("\n"):
		if line.begins_with("//"):
			continue
		if line == "ground" or line == "objects":
			part = line
		elif part == "ground":
			if line != "":
				map.rows.append(line)
		elif line.strip_edges() != "":
			var words := line.split(" ", false)
			if part == "objects":
				map._add_object(words)
			elif words[0] == "family":
				map.families = words.slice(1)
			elif words[0] == "music":
				map.music = words[1]
			elif words[0] == "music_when" and words.size() == 3:
				map.music_when[words[2]] = words[1]
			elif words[0] == "dark_when" and words.size() == 2:
				map.dark_when = words[1]
			elif words[0] == "levels" and words.size() == 5:
				map.levels = words.slice(1)
			elif words[0] == "traps" and [2, 3].has(words.size()):
				map.traps_to = words[1]
				map.traps_when = words[2] if words.size() == 3 else ""
			elif words[0] == "weather" and [2, 3].has(words.size()) and WEATHER.has(words[1]):
				map.weather[words[1]] = words[2] if words.size() == 3 else ""
			elif words[0] == "footsteps" and [2, 3].has(words.size()):
				map.footsteps[words[1]] = words[2] if words.size() == 3 else ""
			elif words[0] == "air" and [2, 3].has(words.size()) and words[1].to_float() > 0.0:
				map.air = words[1].to_float()
				map.air_when = words[2] if words.size() == 3 else ""
			elif words[0] == "glow_steps" and words.size() == 2:
				map.glow_when = words[1]
			else:
				map.problems.append("unknown line: " + line)
	map._check_grid()
	return map


func size() -> Vector2i:
	return Vector2i(rows[0].length() if not rows.is_empty() else 0, rows.size())


func inside(cell: Vector2i) -> bool:
	return Rect2i(Vector2i.ZERO, size()).has_point(cell)


func of_kind(kind: String) -> Array[Dictionary]:
	return objects.filter(func(thing: Dictionary) -> bool: return thing["kind"] == kind)


## The ground of a cell. Under a palm or a rock it is the ground most of its neighbors have.
func ground(cell: Vector2i) -> String:
	var mark := rows[cell.y][cell.x]
	if GROUND.has(mark):
		return GROUND[mark][0]
	var votes: Dictionary[String, int] = {}
	var best := ""
	for reach: int in range(1, 4):
		for y: int in range(-reach, reach + 1):
			for x: int in range(-reach, reach + 1):
				var other := cell + Vector2i(x, y)
				if inside(other) and GROUND.has(rows[other.y][other.x]):
					var name: String = GROUND[rows[other.y][other.x]][0]
					votes[name] = votes.get(name, 0) + 1
					if best == "" or votes[name] > votes[best]:
						best = name
		if best != "":
			break
	return best


## Whether the ground alone can be walked on.
func ground_is_free(cell: Vector2i) -> bool:
	if not inside(cell):
		return false
	var mark := rows[cell.y][cell.x]
	return (GROUND[mark] if GROUND.has(mark) else SCATTER[mark])[1]


## Whether a player can stand on a cell. `there` says which objects are present, and `dials` what
## the levers are set to. Nobody stays on a trap that is set.
func can_walk(cell: Vector2i, there: Callable, dials: Dictionary[String, int] = {}) -> bool:
	var free := ground_is_free(cell)
	if not levels.is_empty() and ground(cell) == "canal":
		free = dials.get(levels[0], 0) == 0
	if traps_to != "" and ground(cell) == "trap_tile":
		free = not there.call({"if": traps_when})
	for thing: Dictionary in objects:
		if not (thing["area"] as Rect2i).has_point(cell) or not there.call(thing):
			continue
		if thing["kind"] == "bridge" or thing["kind"] == "exit":
			free = true
		elif thing["kind"] == "gear":
			var swings: String = thing["second"] if dials.get(thing["dial"], 0) == 1 else thing["first"]
			free = GearWheel.has_floor(cell - (thing["area"] as Rect2i).position, thing["home"]) \
					or GearWheel.has_floor(cell - (thing["area"] as Rect2i).position, swings)
		elif SOLID.has(thing["kind"]):
			return false
	return free


## Every cell that can be reached on foot, or with Tessa's help, from any of the cells in `starts`.
func reach(starts: Array[Vector2i], there: Callable, dials: Dictionary[String, int] = {}) -> Dictionary[Vector2i, bool]:
	var walkable: Dictionary[Vector2i, bool] = {}
	for y: int in size().y:
		for x: int in size().x:
			if can_walk(Vector2i(x, y), there, dials):
				walkable[Vector2i(x, y)] = true
	var vaults := (of_kind("vault") + of_kind("zip")).filter(there)
	var seen: Dictionary[Vector2i, bool] = {}
	var queue: Array[Vector2i] = []
	for start: Vector2i in starts:
		if walkable.has(start):
			seen[start] = true
			queue.append(start)
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_back()
		for vault: Dictionary in vaults:
			var landing := Vector2i(int(vault["to_col"]), int(vault["to_row"]))
			if (vault["area"] as Rect2i).grow(1).has_point(cell) and walkable.has(landing) and not seen.has(landing):
				seen[landing] = true
				if vault.get("who", "all") != "tessa":
					queue.append(landing)
		for step: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if walkable.has(cell + step) and not seen.has(cell + step):
				seen[cell + step] = true
				queue.append(cell + step)
	return seen


func _add_object(words: PackedStringArray) -> void:
	var thing := {"kind": words[0], "if": ""}
	while words[-1].begins_with("if="):
		thing["if"] = words[-1].trim_prefix("if=")
		words = words.slice(0, -1)
	if not KINDS.has(words[0]) or words.size() != 4 + KINDS[words[0]].size():
		problems.append("cannot read the object: " + " ".join(words))
		return
	thing["name"] = words[1]
	for i: int in KINDS[words[0]].size():
		thing[KINDS[words[0]][i]] = words[4 + i]
	thing["area"] = Rect2i(int(words[2]), int(words[3]), int(thing.get("w", 1)), int(thing.get("h", 1)))
	if words[0] == "vault":
		var needs := "item:sky_thruster_part" if thing["who"] == "ship" else "party:tessa"
		thing["if"] = needs + ("," + thing["if"] if thing["if"] != "" else "")
	objects.append(thing)


func _check_grid() -> void:
	if traps_to != "" and of_kind("spawn").all(func(thing: Dictionary) -> bool: return thing["name"] != traps_to):
		problems.append("the traps lead to '%s', which is no spawn" % traps_to)
	for y: int in rows.size():
		if rows[y].length() != rows[0].length():
			problems.append("row %d has %d columns, not %d" % [y, rows[y].length(), rows[0].length()])
			return
		for x: int in rows[y].length():
			if not GROUND.has(rows[y][x]) and not SCATTER.has(rows[y][x]):
				problems.append("unknown ground '%s' at %d, %d" % [rows[y][x], x, y])
	for thing: Dictionary in objects:
		if not Rect2i(Vector2i.ZERO, size()).encloses(thing["area"]):
			problems.append("%s %s is outside the map" % [thing["kind"], thing["name"]])
		if thing["kind"] == "gear":
			if (thing["area"] as Rect2i).size != Vector2i(GearWheel.CELLS, GearWheel.CELLS):
				problems.append("%s is not %d cells wide and high" % [thing["name"], GearWheel.CELLS])
			for side: String in [thing["home"], thing["first"], thing["second"]]:
				if not SIDES.has(side):
					problems.append("%s: no side '%s'" % [thing["name"], side])
		elif thing["kind"] == "vault":
			if not inside(Vector2i(int(thing["to_col"]), int(thing["to_row"]))) or not ["all", "tessa", "ship"].has(thing["who"]):
				problems.append("%s: where to, and who?" % thing["name"])
		elif thing["kind"] == "zip" and not inside(Vector2i(int(thing["to_col"]), int(thing["to_row"]))):
			problems.append("%s: the line ends outside the map" % thing["name"])
		elif thing["kind"] == "lever" and not ["up", "down", "next"].has(thing["way"]):
			problems.append("%s: no way '%s'" % [thing["name"], thing["way"]])
