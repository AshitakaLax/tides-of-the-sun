class_name GameMap
extends Node2D
## A map while it is being played. The scenes in scenes/maps are made by tools/maps/build_maps.gd.

const TILE: int = 16
## A way goes this many cells around before it leads through an exit.
const DOOR_WEIGHT: float = 20.0
const SOLID: PackedStringArray = ["person", "chest", "prop", "save", "lever"]

@export var id: String = ""
@export var music: String = ""
## Conditions to the track that plays instead while they are met.
@export var music_when: Dictionary[String, String] = {}
## When it is night here, in the words of `Conditions`. Empty means never.
@export var dark_when: String = ""
## The dial that sets the water of the canal, if there is one.
@export var level_dial: String = ""
## The spawn to which a trap sends whoever steps on it, and when the traps are set.
@export var traps_to: String = ""
@export var traps_when: String = ""
## Kind of weather to the conditions under which it is seen.
@export var weather: Dictionary[String, String] = {}
## A sound that every step makes besides its own to the conditions under which it does.
@export var footsteps: Dictionary[String, String] = {}
## Seconds of breath under water, 0 where there is air, and when it counts.
@export var air: float = 0.0
@export var air_when: String = ""
## When steps leave rings of light, in the words of `Conditions`. Empty means never.
@export var glow_when: String = ""
@export var cells: Vector2i
## One byte for each cell, row by row: 1 where the ground alone can be walked on.
@export var open_ground: PackedByteArray
## One letter for each cell, for the sound of steps: sand, grass, wood, stone or water. An x is a trap.
@export var footing: String = ""
## What lies around a room that is smaller than the screen.
@export var surround := Color("#0F1B33")

@onready var stands: Node2D = $Stands

var things: Array[MapThing] = []
var gears: Array[GearWheel] = []

var _way := AStarGrid2D.new()


func _ready() -> void:
	for folder: Node in [$Flat, $Stands]:
		for child: Node in folder.get_children():
			if child is MapThing and (child as MapThing).kind != "":
				things.append(child as MapThing)
			elif child is GearWheel:
				gears.append(child as GearWheel)
	_way.region = Rect2i(Vector2i.ZERO, cells)
	_way.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	_way.update()
	refresh()


## Asks the story again who and what is here. Call it after a flag or anything `used` changed.
func refresh() -> void:
	for thing: MapThing in things:
		var gone: bool = thing.kind == "fight" and GameSession.used.has(fight_name(thing)) and not is_friend(thing)
		thing.set_present(Conditions.met(thing.condition) and not gone)
		if thing.kind == "chest" and not thing.states.is_empty():
			thing.set_state("open" if GameSession.used.has(thing.id) else "closed")
		elif thing.kind == "lever" and not thing.states.is_empty():
			thing.set_state(thing.states[mini(GameSession.dials.get(thing.words["dial"], 0), thing.states.size() - 1)])
	if level_dial != "":
		for i: int in 3:
			(get_node("Level%d" % i) as CanvasItem).visible = GameSession.dials.get(level_dial, 0) == i
	for y: int in cells.y:
		for x: int in cells.x:
			var cell := Vector2i(x, y)
			_way.set_point_solid(cell, not is_free(cell, true) or is_trap(cell))
			_way.set_point_weight_scale(cell, 1.0)
	for thing: MapThing in things:
		if thing.kind == "exit" and thing.present:
			for y: int in range(thing.area.position.y, thing.area.end.y):
				for x: int in range(thing.area.position.x, thing.area.end.x):
					if inside(Vector2i(x, y)):
						_way.set_point_weight_scale(Vector2i(x, y), DOOR_WEIGHT)


## The track of this place at this point of the story, or an empty text when it has its usual one. `-` is
## silence.
func special_music() -> String:
	for condition: String in music_when:
		if Conditions.met(condition):
			return music_when[condition]
	return ""


func inside(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < cells.x and cell.y < cells.y


## Whether somebody can stand on a cell now. With `soon`, a wheel's floor counts wherever its arm
## swings to.
func is_free(cell: Vector2i, soon: bool = false) -> bool:
	if not inside(cell):
		return false
	var open := open_ground[cell.y * cells.x + cell.x] == 1
	if level_dial != "" and GameSession.dials.get(level_dial, 0) == 0:
		open = open or (get_node("Level0") as TileMapLayer).get_cell_source_id(cell) >= 0
	var wheel := gear_at(cell)
	if wheel != null:
		open = wheel.will_be_floor(cell) if soon else wheel.is_floor(cell)
	var solid := false
	for thing: MapThing in things:
		if thing.present and thing.area.has_point(cell):
			if thing.kind == "exit":
				# A door is part of a house, and the house is solid.
				return true
			if thing.kind == "bridge":
				open = true
			solid = solid or SOLID.has(thing.kind)
	return open and not solid


func gear_at(cell: Vector2i) -> GearWheel:
	for wheel: GearWheel in gears:
		if wheel.area.has_point(cell):
			return wheel
	return null


## Whether somebody who steps on this cell sets off a puff of dust.
func is_trap(cell: Vector2i) -> bool:
	return traps_to != "" and footing_at(cell) == "x" and Conditions.met(traps_when)


func has_no_air() -> bool:
	return air > 0.0 and Conditions.met(air_when)


func glows_underfoot() -> bool:
	return glow_when != "" and Conditions.met(glow_when)


func is_dark() -> bool:
	return dark_when != "" and Conditions.met(dark_when)


## Everything that is there now on a cell. A solid prop often shares its place with a `look`.
func things_at(cell: Vector2i, kinds: PackedStringArray) -> Array[MapThing]:
	var found: Array[MapThing] = []
	for thing: MapThing in things:
		if thing.present and kinds.has(thing.kind) and thing.area.has_point(cell):
			found.append(thing)
	return found


## The first thing of these kinds on a cell, or null.
func thing_at(cell: Vector2i, kinds: PackedStringArray) -> MapThing:
	for thing: MapThing in things:
		if thing.present and kinds.has(thing.kind) and thing.area.has_point(cell):
			return thing
	return null


## A thing by its name, there or not. People are found even while the story has them elsewhere.
func thing(wanted: String) -> MapThing:
	var found: MapThing = null
	for one: MapThing in things:
		if one.id == wanted and (found == null or one.present):
			found = one
	return found


func spawn_point(spawn: String) -> MapThing:
	for one: MapThing in things:
		if one.kind == "spawn" and one.id == spawn:
			return one
	push_error("%s has no spawn called '%s'" % [id, spawn])
	return things.filter(func(one: MapThing) -> bool: return one.kind == "spawn")[0]


## The cells from one place to another, without the first, around the traps, and past the doors of others.
## Empty when there is no way.
func path(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	if not inside(from) or not inside(to):
		return []
	var was_solid := _way.is_point_solid(from)
	_way.set_point_solid(from, false)
	var way := _way.get_id_path(from, to)
	_way.set_point_solid(from, was_solid)
	return way.slice(1)


func footing_at(cell: Vector2i) -> String:
	return footing[cell.y * cells.x + cell.x] if inside(cell) else " "


static func cell_of(point: Vector2) -> Vector2i:
	return Vector2i((point / TILE).floor())


## The middle of a cell.
static func point_of(cell: Vector2i) -> Vector2:
	return Vector2(cell * TILE) + Vector2(TILE, TILE) / 2.0


## Three fights of the same kind on one map are three different ones.
static func fight_name(thing: MapThing) -> String:
	return "%s@%d,%d" % [thing.id, thing.area.position.x, thing.area.position.y]


## Kate made friends with this group. They stay, and nobody has to fight them again.
static func is_friend(thing: MapThing) -> bool:
	return thing.kind == "fight" and GameSession.used.has("friend_" + fight_name(thing))
