class_name RaceRun
extends RefCounted
## The Great Canopy Race as plain rules: Tessa runs to the right by herself, and the player says when
## she jumps. A short press is a short jump. Striped awnings bounce, patched ones tear. Whoever falls
## climbs up again and loses time, but nobody ever loses the race itself.
##
## All lengths are pixels, y grows downward and 0 is the top of the screen.

signal happened(what: String, at: Vector2)

const TILE: int = 16
const SPEED: float = 128.0
const GRAVITY: float = 900.0
const JUMP: float = 300.0
## What is left of a jump when the player lets go early.
const SHORT: float = 130.0
const BOUNCE: float = 390.0
## Climbing back up, or getting out of a torn awning.
const CLIMB_SECONDS: float = 2.6
## Calling a kitten, a bear or a star for one parcel. All three cost four seconds.
const HELP_SECONDS: float = 4.0 / 3.0
const TARGET_SECONDS: float = 75.0
const PARCELS: int = 3
## How long a parcel can still be caught.
const FALL_SECONDS: float = 1.25
## The course, piece by piece: kind, width in tiles, and how high its top is, counted from below.
## `gap` is air. `parcels` is a roof on which Quillon's bag tears.
const COURSE: Array[Array] = [
	["roof", 16, 5], ["gap", 2, 0], ["roof", 10, 5], ["gap", 3, 0], ["roof", 9, 6], ["gap", 3, 0], ["roof", 10, 4],
	# The first awning lies where nobody can miss it.
	["gap", 1, 0], ["good", 4, 3], ["gap", 2, 0], ["roof", 10, 6], ["gap", 4, 0], ["roof", 9, 5],
	["gap", 1, 0], ["good", 4, 3], ["gap", 3, 0], ["roof", 12, 6],
	# The first patched one: jump over it.
	["bad", 4, 5], ["roof", 10, 5], ["gap", 3, 0], ["roof", 7, 6], ["gap", 3, 0], ["roof", 7, 7], ["gap", 2, 0], ["roof", 9, 5],
	# Patched first, striped behind it: a long jump.
	["bad", 4, 4], ["good", 4, 4], ["gap", 3, 0], ["roof", 10, 6], ["gap", 4, 0], ["roof", 8, 6],
	# Striped first, patched behind it: a short one.
	["gap", 1, 0], ["good", 4, 4], ["bad", 4, 4], ["roof", 11, 5], ["gap", 2, 0], ["roof", 5, 6], ["gap", 2, 0], ["roof", 5, 7],
	["gap", 2, 0], ["roof", 5, 6], ["gap", 4, 0], ["roof", 9, 5],
	["parcels", 36, 5],
	["gap", 3, 0], ["roof", 8, 5], ["good", 4, 4], ["gap", 2, 0], ["good", 4, 5], ["gap", 2, 0], ["roof", 9, 7],
	["gap", 4, 0], ["roof", 8, 5], ["bad", 4, 5], ["roof", 6, 5], ["bad", 4, 5], ["roof", 8, 5], ["gap", 3, 0], ["roof", 6, 6],
	["bad", 4, 5], ["good", 4, 5], ["bad", 4, 5], ["roof", 10, 6], ["gap", 4, 0], ["roof", 6, 5], ["gap", 4, 0], ["roof", 6, 5],
	["gap", 1, 0], ["good", 4, 3], ["gap", 2, 0], ["good", 4, 4], ["gap", 2, 0], ["good", 4, 5], ["gap", 2, 0], ["roof", 12, 6],
	["gap", 1, 0], ["good", 4, 5], ["bad", 4, 5], ["roof", 7, 6], ["gap", 3, 0], ["roof", 5, 7], ["gap", 4, 0], ["roof", 8, 5],
	["bad", 4, 4], ["good", 4, 4], ["gap", 3, 0], ["roof", 8, 6],
	["gap", 3, 0], ["roof", 8, 4], ["bad", 4, 4], ["roof", 6, 4], ["gap", 2, 0], ["roof", 24, 3],
]


## One stretch of the course.
class Piece:
	var kind: String
	var left: float
	var right: float
	var top: float
	## A torn awning, or one that is swinging: seconds since Tessa touched it.
	var touched: float = -1.0


var pieces: Array[Piece] = []
var length: float = 0.0
var place := Vector2.ZERO
var fall: float = 0.0
var seconds: float = 0.0
var on_ground: bool = true
## Seconds until she is back on a roof.
var climbing: float = 0.0
var caught: int = 0
## Which parcel is falling, or -1. All of them are done at `PARCELS`.
var parcel: int = -1
var parcel_seconds: float = 0.0
## Seconds until the critter has the parcel and she runs on.
var helping: float = 0.0
var finished: bool = false

var _held: bool = false


func _init() -> void:
	var at := 0.0
	for row: Array in COURSE:
		var width: float = int(row[1]) * TILE
		if row[0] != "gap":
			var piece := Piece.new()
			piece.kind = row[0]
			piece.left = at
			piece.right = at + width
			piece.top = 240.0 - int(row[2]) * TILE
			pieces.append(piece)
		at += width
	length = at
	place = Vector2(40, pieces[0].top)


## Moves everything on. `held` is whether the jump button is down.
func run(delta: float, held: bool) -> void:
	if finished:
		return
	seconds += delta
	for piece: Piece in pieces:
		if piece.touched >= 0.0:
			piece.touched += delta
	var pressed := held and not _held
	var let_go := _held and not held
	_held = held
	if is_catching():
		pressed = _catch(delta, pressed)
		if helping > 0.0:
			return
	if climbing > 0.0:
		climbing -= delta
		if climbing <= 0.0:
			_climb_up()
		return
	if on_ground and pressed:
		on_ground = false
		fall = -JUMP
		happened.emit("jump", place)
	# This holds for a bounce too: press and let go in the air to come down sooner.
	if not on_ground and let_go:
		fall = maxf(fall, -SHORT)
	_move(delta)


## Where she stands or what is below her at this x.
func piece_at(x: float) -> Piece:
	for piece: Piece in pieces:
		if x >= piece.left and x < piece.right:
			return piece
	return null


func is_catching() -> bool:
	return parcel >= 0 and parcel < PARCELS


func won() -> bool:
	return finished and seconds <= TARGET_SECONDS


func _move(delta: float) -> void:
	place.x += SPEED * delta
	if place.x >= length - TILE * 6:
		finished = true
		happened.emit("goal", place)
		return
	var below := piece_at(place.x)
	if below != null and below.kind == "parcels" and parcel < 0 and on_ground and place.x > below.left + TILE * 3:
		parcel = 0
		happened.emit("parcels", place)
	if on_ground:
		# A little forgiveness: the last step may be half in the air.
		if below == null:
			below = piece_at(place.x - 6.0)
		if below != null and is_equal_approx(below.top, place.y) and below.kind in ["roof", "parcels"]:
			return
		on_ground = false
		fall = 0.0
	var before := place.y
	fall += GRAVITY * delta
	place.y += fall * delta
	below = piece_at(place.x)
	if below != null and fall > 0.0 and before <= below.top + 6.0 and place.y >= below.top and below.touched <= 0.0:
		_land(below)
	elif below != null and before > below.top + 6.0 and below.kind in ["roof", "parcels"] or place.y > 250.0:
		_slip()


func _land(piece: Piece) -> void:
	place.y = piece.top
	match piece.kind:
		"good":
			piece.touched = 0.0
			fall = -BOUNCE
			happened.emit("bounce", place)
		"bad":
			piece.touched = 0.0
			happened.emit("tear", place)
			climbing = CLIMB_SECONDS
		_:
			on_ground = true
			fall = 0.0
			happened.emit("land", place)


func _slip() -> void:
	happened.emit("slip", place)
	climbing = CLIMB_SECONDS


## She comes up at the next roof.
func _climb_up() -> void:
	climbing = 0.0
	place = way_up()
	on_ground = true
	fall = 0.0
	happened.emit("up", place)


## Where whoever fell gets back on a roof.
func way_up() -> Vector2:
	for piece: Piece in pieces:
		if piece.kind in ["roof", "parcels"] and piece.right > place.x + TILE * 2:
			return Vector2(maxf(piece.left + 8.0, place.x), piece.top)
	return place


## One parcel after another falls out of the bag while she runs. A press stops her for a moment and
## sends a kitten, a bear or a star after it. Returns false: nobody jumps here.
func _catch(delta: float, pressed: bool) -> bool:
	if helping > 0.0:
		helping -= delta
		if helping > 0.0:
			return false
		_next_parcel()
		return false
	parcel_seconds += delta
	if parcel_seconds > 0.15 and pressed:
		caught += 1
		helping = HELP_SECONDS
		happened.emit("caught", place)
	elif parcel_seconds >= FALL_SECONDS:
		happened.emit("lost", place)
		_next_parcel()
	return false


func _next_parcel() -> void:
	helping = 0.0
	parcel += 1
	parcel_seconds = 0.0
	if parcel == PARCELS:
		happened.emit("bag_empty", place)
