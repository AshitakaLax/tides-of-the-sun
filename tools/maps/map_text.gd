extends RefCounted
## Reads a map written as text in `tools/maps/<map_id>.txt`: a grid of ground and a list of what
## stands on it. Only the map builder and the tests use this. The game loads the built scenes.
##
##     family verbena_cay lantern_cove
##     music mus_verbena_cay
##     music_when mus_theme_dogs quest:sq_runaway_shell_bots=1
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

## Ground character to [name, can be walked on].
const GROUND: Dictionary[String, Array] = {
	"~": ["deep", false], "-": ["shallow", true], ".": ["sand", true], ",": ["grass", true],
	":": ["road", true], "=": ["pier", true], "#": ["cliff", false], "^": ["cliff_top", true],
	"H": ["stairs", true], "T": ["thicket", false],
	"_": ["floor", true], "r": ["rug", true], "W": ["wall", false], "L": ["ladder", true],
	"o": ["cave_floor", true], "w": ["cave_wall", false], "p": ["pool", false],
	" ": ["nothing", false],
}
## Characters for small things that stand on the ground around them: [art, can be walked on].
const SCATTER: Dictionary[String, Array] = {
	"P": ["palm", false], "R": ["rock", false], "C": ["coral", false], "c": ["grey_coral", false],
	"f": ["flowers", true], ";": ["tall_grass", true], "F": ["fence", false],
	"S": ["stalagmite", false], "*": ["crystal", false],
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
	## Makes ground walkable that is not.
	"bridge": ["w", "h", "art"],
	## Not drawn: a place to look at, such as a window in a wall.
	"look": ["w", "h"],
	## Plays the scene with its name when somebody steps on it.
	"trigger": ["w", "h"],
	"save": ["w", "h", "art"],
	## Champ smells it from a few steps away.
	"scent": [],
}
const SOLID: PackedStringArray = ["person", "chest", "prop", "save"]

var id: String
## Tile families, the ground's first.
var families: PackedStringArray = []
var music: String
## Conditions to the track that plays instead while they are met.
var music_when: Dictionary[String, String] = {}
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


## Whether a player can stand on a cell. `there` says which objects are present.
func can_walk(cell: Vector2i, there: Callable) -> bool:
	var free := ground_is_free(cell)
	for thing: Dictionary in objects:
		if not (thing["area"] as Rect2i).has_point(cell) or not there.call(thing):
			continue
		if thing["kind"] == "bridge" or thing["kind"] == "exit":
			free = true
		elif SOLID.has(thing["kind"]):
			return false
	return free


## Every cell that can be reached on foot from `start`.
func reach(start: Vector2i, there: Callable) -> Dictionary[Vector2i, bool]:
	var walkable: Dictionary[Vector2i, bool] = {}
	for y: int in size().y:
		for x: int in size().x:
			if can_walk(Vector2i(x, y), there):
				walkable[Vector2i(x, y)] = true
	var seen: Dictionary[Vector2i, bool] = {start: true}
	var queue: Array[Vector2i] = [start]
	while not queue.is_empty():
		var cell: Vector2i = queue.pop_back()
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
	objects.append(thing)


func _check_grid() -> void:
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
