extends RefCounted
## Builds scenes/maps/<id>.tscn from tools/maps/<id>.txt and the tile sheets in assets/tiles.
## Run it with tools/build.gd. Running it twice gives identical files.

const MapText := preload("res://tools/maps/map_text.gd")
const StableText := preload("res://tools/shared/stable_text.gd")
const OUT := "res://scenes/maps"
const TILES := "res://assets/tiles"
const TILE := Vector2i(16, 16)
const FRAME_SECONDS: float = 0.25

## Neighbors in the order of the bits of an edge tile, clockwise from north.
const AROUND: Array[Vector2i] = [Vector2i(0, -1), Vector2i(1, -1), Vector2i(1, 0), Vector2i(1, 1),
		Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(-1, -1)]
## Grounds seen from the side: their lowest rows are a face, the rest is the top of a wall.
const WALLS: PackedStringArray = ["wall", "cave_wall", "cliff", "terrace", "brick_wall"]
## What the tops of a family's walls look like, so a small room goes on in the dark around it.
const SURROUND: Dictionary[String, Color] = {
	"verbena_cay_interior": Color("#2A2139"), "verbena_sea_cave": Color("#273C56"),
	"port_brass_interior": Color("#2A2139"), "undertow_clockworks": Color("#1D2A33"), "windrunner": Color("#1A5A88"),
	# Gullrest's small maps lie in the harbor.
	"port_brass": Color("#2C7DA0"),
	"mistwood_isle_interior": Color("#1B2A24"), "temple_of_two_hands": Color("#16241F"),
	"mistwood_isle": Color("#163A2A"),
	"fernhollow": Color("#163A2A"),
	"crownhaven_atoll": Color("#17587F"), "kingsreach": Color("#17587F"), "glasswater": Color("#17587F"),
	"causeway_vault": Color("#101828"), "crownhaven_atoll_interior": Color("#2A2036"),
	"glasswater_interior": Color("#14283A"),
	"starlight_shoals": Color("#143B6B"), "driftlight": Color("#143B6B"), "skein": Color("#143B6B"),
	"prism_deep": Color("#0A1A3D"), "starlight_shoals_interior": Color("#2B2238"), "treasure_cays": Color("#17597C"),
}
## Under the open sky the ground goes on past the edge of a map that is narrower than the widest
## display, so nobody sees where it ends. It is only drawn: nobody can go there.
const OUTDOORS: PackedStringArray = ["verbena_cay", "port_brass", "mistwood_isle", "starlight_shoals", "driftlight",
		"skein", "treasure_cays"]
const WIDEST: int = 40
const FOOTING: Dictionary[String, String] = {
	"sand": "s", "grass": "g", "road": "g", "cliff_top": "g", "pier": "w", "floor": "w", "rug": "w",
	"ladder": "w", "stairs": "t", "cave_floor": "t", "shallow": "~", "cobble": "t", "paving": "t", "deck": "w",
	"grating": "m", "canal": "~", "trap_tile": "x",
}
const WHEEL := "res://assets/props/gear_wheel.png"
## Art that no family has may be a sheet of its own with a .json beside it, such as the Windrunner.
const PROP := "res://assets/props/%s.png"
## An enemy may stand on a map as a thing to look at, by its id.
const ENEMY := "res://assets/enemies/field_%s.png"

var _sheets: Dictionary[String, Dictionary] = {}
var _tile_sets: Dictionary[String, TileSet] = {}
var _masks: Array[int] = []
var _failed: bool = false
## Which look of the canal is being drawn, or empty while the rest of the ground is.
var _level: String = ""
## Columns that are drawn beyond each side of the map.
var _apron: int = 0


## Returns false when something is wrong with a map or a sheet.
func build_all() -> bool:
	_masks = _possible_masks()
	var count := 0
	var written := PackedStringArray()
	for file: String in DirAccess.get_files_at("res://tools/maps"):
		if file.begins_with("map_") and file.ends_with(".txt"):
			_build(file.get_basename())
			written.append(file.get_basename() + ".tscn")
			count += 1
	for file: String in DirAccess.get_files_at(OUT):
		if file.ends_with(".tscn") and not written.has(file):
			DirAccess.remove_absolute(OUT + "/" + file)
	print("%d maps written to %s" % [count, OUT])
	return not _failed


func _build(id: String) -> void:
	var text := MapText.read(id)
	for problem: String in text.problems:
		_fail("%s: %s" % [id, problem])
	if not text.problems.is_empty():
		return
	var map := GameMap.new()
	map.name = id.trim_prefix("map_").to_pascal_case()
	map.id = id
	map.music = text.music
	map.music_when = text.music_when
	map.dark_when = text.dark_when
	map.traps_to = text.traps_to
	map.traps_when = text.traps_when
	map.weather = text.weather
	map.footsteps = text.footsteps
	map.air = text.air
	map.air_when = text.air_when
	map.glow_when = text.glow_when
	map.surround = SURROUND.get(text.families[0], map.surround)
	map.cells = text.size()
	map.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/static_tide.gdshader")
	material.set_shader_parameter("drain", 0.0)
	material.set_shader_parameter("heart", Vector2.ZERO)
	material.set_shader_parameter("healthy_radius", 0.0)
	material.set_shader_parameter("night", 0.0)
	material.set_shader_parameter("dusk", 0.0)
	map.material = material
	for y: int in text.size().y:
		for x: int in text.size().x:
			map.open_ground.append(1 if text.ground_is_free(Vector2i(x, y)) else 0)
			map.footing += "#" if _is_roof(text, Vector2i(x, y)) else FOOTING.get(text.ground(Vector2i(x, y)), " ")
	_add(map, map, _draw_ground(text))
	if not text.levels.is_empty():
		map.level_dial = text.levels[0]
		for i: int in range(1, text.levels.size()):
			_level = text.levels[i]
			var water := _draw_ground(text)
			water.name = "Level%d" % (i - 1)
			water.visible = i == 1
			_add(map, map, water)
		_level = ""
	var flat := Node2D.new()
	flat.name = "Flat"
	_add(map, map, flat)
	var stands := Node2D.new()
	stands.name = "Stands"
	stands.y_sort_enabled = true
	_add(map, map, stands)
	for thing: Dictionary in text.objects:
		if thing["kind"] == "gear":
			_add(map, flat, _make_gear(thing))
			continue
		_add(map, flat if ["flat", "bridge", "vent"].has(thing["kind"]) else stands, _make_thing(text, thing))
	for y: int in text.size().y:
		for x: int in text.size().x:
			if MapText.SCATTER.has(text.rows[y][x]):
				_add(map, stands, _make_scatter(text, Vector2i(x, y)))
	var scene := PackedScene.new()
	scene.pack(map)
	var err: Error = StableText.save(scene, "%s/%s.tscn" % [OUT, id])
	if err != OK:
		_fail("%s: %s" % [id, error_string(err)])
	map.free()


func _add(map: Node, parent: Node, child: Node) -> void:
	if child is CanvasItem:
		(child as CanvasItem).use_parent_material = not (child is MapThing and (child as MapThing).glows)
	parent.add_child(child, true)
	child.owner = map


# --- Ground --------------------------------------------------------------------------------


func _draw_ground(text: RefCounted) -> TileMapLayer:
	var family: String = text.families[0]
	var sheet := _sheet(family)
	var layer := TileMapLayer.new()
	layer.name = "Ground"
	layer.tile_set = _tile_set(family)
	_apron = maxi(0, ceili((WIDEST - text.size().x) / 2.0)) if OUTDOORS.has(family) else 0
	for y: int in text.size().y:
		for x: int in range(-_apron, text.size().x + _apron):
			var cell := Vector2i(x, y)
			if (_ground(text, cell) == "canal" and not text.levels.is_empty()) != (_level != ""):
				continue
			var at := _tile_for(text, sheet, cell)
			if at.x >= 0:
				layer.set_cell(cell, 0, at)
	return layer


func _inside(text: RefCounted, cell: Vector2i) -> bool:
	return text.inside(Vector2i(_column(text, cell.x), cell.y)) and cell.x >= -_apron and cell.x < text.size().x + _apron


func _ground(text: RefCounted, cell: Vector2i) -> String:
	return text.ground(Vector2i(_column(text, cell.x), cell.y))


func _column(text: RefCounted, x: int) -> int:
	return clampi(x, 0, text.size().x - 1)


func _tile_for(text: RefCounted, sheet: Dictionary, cell: Vector2i) -> Vector2i:
	var ground: String = _ground(text, cell)
	if ground == "nothing":
		return Vector2i(-1, -1)
	if _level != "":
		return _plain_tile(sheet, _level, cell, text.id)
	if WALLS.has(ground):
		var face := _face_of(text, sheet, cell, ground)
		if face != "":
			return _plain_tile(sheet, face, cell, text.id)
	# The neighbor that this ground lies on: the one with an edge that touches it most.
	var beside: Dictionary[String, int] = {}
	for step: Vector2i in AROUND:
		if _inside(text, cell + step):
			var other: String = _ground(text, cell + step)
			if sheet["edges"].has("%s/%s" % [ground, other]):
				beside[other] = beside.get(other, 0) + 1
	if beside.is_empty():
		return _plain_tile(sheet, ground, cell, text.id)
	var under: String = beside.keys().reduce(func(a: String, b: String) -> String:
		return b if beside[b] > beside[a] else a)
	var mask := 0
	for i: int in AROUND.size():
		var there: String = _ground(text, cell + AROUND[i]) if _inside(text, cell + AROUND[i]) else ground
		# A wall has a rim toward everything it borders on, not only toward what it touches most.
		if there != under and not (WALLS.has(ground) and beside.has(there)):
			mask |= 1 << i
	for corner: int in [1, 3, 5, 7]:
		if not (mask >> (corner - 1) & 1 and mask >> ((corner + 1) % 8) & 1):
			mask &= ~(1 << corner)
	var index := _masks.find(mask)
	return _vector(sheet["edges"]["%s/%s" % [ground, under]]["at"]) + Vector2i(index % 16, index / 16)


## The dark around a room. Where there is weather, none of it is seen there.
func _is_roof(text: RefCounted, cell: Vector2i) -> bool:
	return not text.weather.is_empty() and text.ground(cell) == "wall" \
			and _face_of(text, _sheet(text.families[0]), cell, "wall") == ""


## The lowest cell of a wall is its foot and the one above it the face, if the sheet has them.
func _face_of(text: RefCounted, sheet: Dictionary, cell: Vector2i, ground: String) -> String:
	for depth: int in 2:
		var below := cell + Vector2i(0, depth + 1)
		if _inside(text, below) and _ground(text, below) != ground and _ground(text, below) != "nothing":
			var name: String = ground + ["_foot", "_face"][depth]
			return name if sheet["tiles"].has(name) else ""
	return ""


func _plain_tile(sheet: Dictionary, name: String, cell: Vector2i, where: String) -> Vector2i:
	if not sheet["tiles"].has(name):
		_fail("%s needs the tile '%s'" % [where, name])
		return Vector2i(-1, -1)
	var tile: Dictionary = sheet["tiles"][name]
	# Scattered, but always the same for the same cell.
	var pick := absi(hash(cell * 7919)) % (int(tile.get("count", 1)))
	return _vector(tile["at"]) + Vector2i(pick * int(tile.get("frames", 1)), 0)


func _tile_set(family: String) -> TileSet:
	if _tile_sets.has(family):
		return _tile_sets[family]
	var sheet := _sheet(family)
	var source := TileSetAtlasSource.new()
	source.texture = load("%s/%s.png" % [TILES, family])
	source.texture_region_size = TILE
	for name: String in sheet["tiles"]:
		var tile: Dictionary = sheet["tiles"][name]
		var frames := int(tile.get("frames", 1))
		for i: int in int(tile.get("count", 1)):
			_create_tile(source, _vector(tile["at"]) + Vector2i(i * frames, 0), frames, 0, Vector2i.ZERO)
	for name: String in sheet["edges"]:
		var edge: Dictionary = sheet["edges"][name]
		for i: int in _masks.size():
			_create_tile(source, _vector(edge["at"]) + Vector2i(i % 16, i / 16), int(edge.get("frames", 1)), 1, Vector2i(0, 2))
	var tiles := TileSet.new()
	tiles.tile_size = TILE
	tiles.add_source(source, 0)
	var path := "%s/%s.tres" % [TILES, family]
	var err: Error = StableText.save(tiles, path)
	if err != OK:
		_fail("%s: %s" % [path, error_string(err)])
	tiles.take_over_path(path)
	_tile_sets[family] = tiles
	return tiles


## Two edges may use the same tiles.
func _create_tile(source: TileSetAtlasSource, at: Vector2i, frames: int, columns: int, gap: Vector2i) -> void:
	if source.has_tile(at):
		return
	source.create_tile(at)
	if frames > 1:
		source.set_tile_animation_columns(at, columns)
		source.set_tile_animation_separation(at, gap)
		source.set_tile_animation_frames_count(at, frames)
		for i: int in frames:
			source.set_tile_animation_frame_duration(at, i, FRAME_SECONDS)


# --- Things --------------------------------------------------------------------------------


func _make_thing(text: RefCounted, from: Dictionary) -> MapThing:
	var thing := MapThing.new()
	thing.name = from["name"]
	thing.id = from["name"]
	thing.kind = from["kind"]
	thing.area = from["area"]
	thing.condition = from["if"]
	thing.facing = from.get("dir", "")
	thing.to_map = from.get("map", "")
	thing.to_spawn = from.get("spawn", "")
	for word: String in ["dial", "way", "who", "sound"]:
		thing.words[word] = from.get(word, "")
	for word: String in ["top", "to_col", "to_row", "reach"]:
		thing.numbers[word] = int(from.get(word, 0))
	if from["kind"] == "ambush":
		thing.words["encounters"] = from["encounters"]
	if from["kind"] == "glide":
		for word: String in ["seconds", "pause"]:
			thing.numbers[word] = int(from[word])
	_set_foot(thing)
	var art: String = "chest:closed" if from["kind"] == "chest" else from.get("art", "-")
	if art != "-":
		_set_art(text, thing, art)
	return thing


func _make_gear(from: Dictionary) -> GearWheel:
	var wheel := GearWheel.new()
	wheel.name = from["name"]
	wheel.id = from["name"]
	wheel.area = from["area"]
	wheel.dial = from["dial"]
	wheel.home = from["home"]
	wheel.first = from["first"]
	wheel.second = from["second"]
	wheel.centered = false
	wheel.position = Vector2(wheel.area.position * TILE)
	if ResourceLoader.exists(WHEEL):
		wheel.texture = load(WHEEL)
	else:
		_fail("there is no " + WHEEL)
	return wheel


func _make_scatter(text: RefCounted, cell: Vector2i) -> MapThing:
	var thing := MapThing.new()
	var art: String = MapText.SCATTER[text.rows[cell.y][cell.x]][0]
	thing.name = "%s_%d_%d" % [art, cell.x, cell.y]
	thing.area = Rect2i(cell, Vector2i.ONE)
	_set_foot(thing)
	var others: Array = _sheet(text.families[0])["objects"].keys().filter(func(name: String) -> bool:
		return name == art or (name.begins_with(art + "_") and name.length() == art.length() + 2))
	others.sort()
	_set_art(text, thing, others[absi(hash(cell * 104729)) % others.size()] if not others.is_empty() else art)
	return thing


func _set_foot(thing: MapThing) -> void:
	thing.position = Vector2(thing.area.position.x + thing.area.size.x / 2.0, thing.area.end.y) * Vector2(TILE)


func _set_art(text: RefCounted, thing: MapThing, art: String) -> void:
	var name := art.get_slice(":", 0)
	for family: String in text.families:
		var objects: Dictionary = _sheet(family)["objects"]
		if not objects.has(name):
			continue
		var object: Dictionary = objects[name]
		var size := _vector(object["size"]) * TILE
		thing.corner = _vector(object["at"]) * TILE
		thing.texture = load("%s/%s.png" % [TILES, family])
		thing.centered = false
		thing.offset = Vector2(-size.x / 2.0, -size.y)
		thing.region_enabled = true
		thing.region_rect = Rect2(thing.corner, size)
		thing.frames = int(object.get("frames", 1))
		thing.glows = object.get("glow", false)
		thing.states = PackedStringArray(object.get("states", []) as Array)
		if art.contains(":"):
			if not thing.states.has(art.get_slice(":", 1)):
				_fail("%s: %s has no state like '%s'" % [text.id, name, art])
			thing.set_state(art.get_slice(":", 1))
		return
	for path: String in [PROP % name, ENEMY % name]:
		if ResourceLoader.exists(path):
			_set_prop(text, thing, art, path)
			return
	_fail("%s needs the object '%s'" % [text.id, name])


func _set_prop(text: RefCounted, thing: MapThing, art: String, path: String) -> void:
	var about := SheetInfo.of(path, Vector2i(24, 24))
	var size := Vector2(about["frame"])
	thing.texture = load(path)
	thing.centered = false
	thing.offset = Vector2(-size.x / 2.0, -size.y)
	thing.region_enabled = true
	thing.region_rect = Rect2(Vector2.ZERO, size)
	thing.frames = maxi(1, int(thing.texture.get_width() / size.x))
	var about_path := path.get_basename() + ".json"
	var note: Variant = JSON.parse_string(FileAccess.get_file_as_string(about_path)) if FileAccess.file_exists(about_path) else null
	thing.glows = note is Dictionary and (note as Dictionary).get("glow", false)
	thing.states = about["states"]
	if art.contains(":"):
		if not thing.states.has(art.get_slice(":", 1)):
			_fail("%s: there is no state like '%s'" % [text.id, art])
		thing.set_state(art.get_slice(":", 1))


# --- Sheets --------------------------------------------------------------------------------


func _sheet(family: String) -> Dictionary:
	if not _sheets.has(family):
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string("%s/%s.json" % [TILES, family]))
		if not data is Dictionary:
			_fail("cannot read the sheet of " + family)
			data = {}
		for part: String in ["tiles", "edges", "objects"]:
			if not data.has(part):
				data[part] = {}
		_sheets[family] = data
	return _sheets[family]


static func _possible_masks() -> Array[int]:
	var out: Array[int] = []
	for mask: int in 256:
		var fits := true
		for corner: int in [1, 3, 5, 7]:
			if mask >> corner & 1 and not (mask >> (corner - 1) & 1 and mask >> ((corner + 1) % 8) & 1):
				fits = false
		if fits:
			out.append(mask)
	return out


static func _vector(pair: Array) -> Vector2i:
	return Vector2i(int(pair[0]), int(pair[1]))


func _fail(message: String) -> void:
	_failed = true
	printerr(message)
