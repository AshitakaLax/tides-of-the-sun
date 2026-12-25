class_name Weather
extends Control
## Mist, sunbeams, showers, low clouds and petals over a map. Which of them a place has, and when, stands in the
## `weather` lines of its map text. Every layer is one picture at one even strength, as on old consoles.

const FADE_SECONDS: float = 2.0
const STRENGTH: Dictionary[String, float] = {"mist": 0.32, "sun": 0.2, "showers": 0.55, "cloud": 0.75, "petals": 1.0}
## Warm rain comes and goes: seconds of it, and then as many without.
const SHOWER_SECONDS: float = 60.0
const MIST := preload("res://assets/effects/weather_mist.png")
const SUN := preload("res://assets/effects/weather_sun.png")
const RAIN := preload("res://assets/effects/weather_rain.png")
const SPLASH := preload("res://assets/effects/weather_splash.png")
const CLOUD := preload("res://assets/effects/weather_cloud.png")
const SPLASH_SIZE: int = 16
const SPLASHES: int = 14
const WISP := Vector2i(96, 16)
const WISPS_PER_SCREEN: int = 3
## Pixels in a second.
const DRIFT := Vector2(7.0, 2.0)
const FALL := Vector2(-80.0, 240.0)
const CLOUD_DRIFT: float = 5.0
## Petals on the wind: six pictures of a turning petal in a row, one row for each color.
const PETALS := "res://assets/effects/weather_petals.png"
const PETAL: int = 8
const PETAL_KINDS: int = 3
const PETALS_IN_AIR: int = 14
const WIND := Vector2(46.0, 13.0)

## Kind to how strongly it is seen now, from 0 to 1.
var _shown: Dictionary[String, float] = {}
var _time: float = 0.0
var _wisps: Array[Sprite2D] = []
var _rain := AudioStreamPlayer.new()
var _petals: Texture2D
var _corner := Vector2.ZERO
## The map without the dark around its rooms, in pixels.
var _places: Array[Rect2] = []


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_rain.bus = "Effects"
	add_child(_rain)


## Another map: its weather is there at once.
func look_up(world: WorldScreen) -> void:
	_wisps.clear()
	_shown.clear()
	material = world.map.material
	_places = _find_places(world.map)
	if world.map.weather.has("petals") and _petals == null:
		_petals = load(PETALS) as Texture2D
	for kind: String in world.map.weather:
		_shown[kind] = 1.0 if _is_on(world.map, kind) else 0.0
	if world.map.weather.has("cloud"):
		var area := world.map.cells.x * world.map.cells.y
		for i: int in maxi(2, area * WISPS_PER_SCREEN / 400):
			var wisp := Sprite2D.new()
			wisp.texture = CLOUD
			wisp.region_enabled = true
			wisp.region_rect = Rect2(Vector2(0, (i % 3) * WISP.y), WISP)
			# The same every time: spread evenly, never in rows.
			wisp.position = Vector2(fposmod(i * 137.0, world.map.cells.x * 16.0), fposmod(i * 83.0, world.map.cells.y * 16.0))
			world.map.stands.add_child(wisp)
			_wisps.append(wisp)


func blow(world: WorldScreen, delta: float) -> void:
	_time += delta
	_corner = -world.view.position
	for kind: String in _shown:
		_shown[kind] = move_toward(_shown[kind], 1.0 if _is_on(world.map, kind) else 0.0, delta / FADE_SECONDS)
	for wisp: Sprite2D in _wisps:
		wisp.position.x = fposmod(wisp.position.x + CLOUD_DRIFT * delta + WISP.x, world.map.cells.x * 16.0 + WISP.x * 2) - WISP.x
		wisp.offset.x = roundf(wisp.position.x) - wisp.position.x
		wisp.modulate.a = STRENGTH["cloud"] * _shown.get("cloud", 0.0)
	_sound(_shown.get("showers", 0.0) * (0.0 if world.overlay.get_child_count() > 0 else 1.0))
	visible = _shown.values().any(func(share: float) -> bool: return share > 0.0)
	queue_redraw()


## How strongly one kind is seen, for the tests.
func strength(kind: String) -> float:
	return _shown.get(kind, 0.0)


static func _is_on(map: GameMap, kind: String) -> bool:
	return Conditions.met(map.weather[kind]) and (kind != "showers" or fmod(GameSession.playtime, SHOWER_SECONDS * 2.0) < SHOWER_SECONDS)


func _sound(loudness: float) -> void:
	if loudness <= 0.0:
		_rain.stop()
		return
	if not _rain.playing and ResourceLoader.exists("res://assets/sounds/rain.ogg"):
		var stream := load("res://assets/sounds/rain.ogg") as AudioStreamOggVorbis
		stream.loop = true
		_rain.stream = stream
		_rain.play()
	_rain.volume_db = linear_to_db(loudness)


func _draw() -> void:
	if _part("mist") > 0.0:
		var tint := Color(1, 1, 1, _part("mist"))
		_tile(MIST, _corner - DRIFT * _time, tint)
		_tile(MIST, _corner * 1.25 + Vector2(101, 57) + DRIFT * 0.6 * _time, tint * Color(1, 1, 1, 0.7))
	if _part("sun") > 0.0:
		# The beams hang between the trees and pass by a little slower than the ground.
		_tile(SUN, Vector2(_corner.x * 0.5, 0), Color(1, 1, 1, _part("sun") * (0.85 + 0.15 * sin(_time * 0.7))))
	if _part("showers") > 0.0:
		var tint := Color(1, 1, 1, _part("showers"))
		_tile(RAIN, _corner - FALL * _time, tint)
		var turn := int(_time / 0.08)
		for i: int in SPLASHES:
			# Each splash runs its four pictures and then falls somewhere else.
			var life := turn + i * 3
			var place := Vector2(_scatter(life / 4 * 31 + i, 640), _scatter(life / 4 * 17 + i * 7, 240))
			var on_screen := (place - _corner).posmodv(Vector2(640, 240)).floor()
			draw_texture_rect_region(SPLASH, Rect2(on_screen, Vector2(SPLASH_SIZE, SPLASH_SIZE)),
					Rect2((life % 4) * SPLASH_SIZE, 0, SPLASH_SIZE, SPLASH_SIZE), tint)


	if _part("petals") > 0.0:
		for i: int in PETALS_IN_AIR:
			# Each has a pace and a swing of its own, and comes in again on the other side.
			var pace := 0.7 + _scatter(i * 13, 60) / 100.0
			var place := Vector2(_scatter(i * 31, 704), _scatter(i * 17 + 5, 272)) + WIND * pace * _time
			place.y += sin(_time * 1.7 * pace + i) * 9.0
			var on_screen := (place - _corner).posmodv(size + Vector2(64, 32)) - Vector2(32, 16)
			var turn := int(_time * 7.0 * pace + i) % 6
			draw_texture_rect_region(_petals, Rect2(on_screen.floor(), Vector2(PETAL, PETAL)),
					Rect2(turn * PETAL, (i % PETAL_KINDS) * PETAL, PETAL, PETAL), Color(1, 1, 1, _part("petals")))


func _part(kind: String) -> float:
	return STRENGTH[kind] * _shown.get(kind, 0.0)


func _tile(picture: Texture2D, corner: Vector2, tint: Color) -> void:
	var from := corner.round().posmodv(picture.get_size())
	for place: Rect2 in _places:
		var seen := Rect2(place.position - _corner, place.size).intersection(Rect2(Vector2.ZERO, size))
		if seen.has_area():
			draw_texture_rect_region(picture, seen, Rect2(from + seen.position, seen.size), tint)


## Rows of cells. Rows of the same width become one place.
static func _find_places(map: GameMap) -> Array[Rect2]:
	var out: Array[Rect2] = []
	var open: Dictionary[Vector2i, Rect2] = {}
	for y: int in map.cells.y + 1:
		var row: Dictionary[Vector2i, Rect2] = {}
		var x := 0
		while x < map.cells.x and y < map.cells.y:
			var first := x
			while x < map.cells.x and map.footing_at(Vector2i(x, y)) != "#":
				x += 1
			if x > first:
				var span := Vector2i(first, x)
				row[span] = open[span].grow_side(SIDE_BOTTOM, GameMap.TILE) if open.has(span) \
						else Rect2(Vector2(first, y) * GameMap.TILE, Vector2(x - first, 1) * GameMap.TILE)
			else:
				x += 1
		for span: Vector2i in open:
			if not row.has(span):
				out.append(open[span])
		open = row
	return out


static func _scatter(seed_number: int, below: int) -> int:
	return absi(hash(seed_number)) % below
