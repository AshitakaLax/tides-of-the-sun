class_name RacePlayer
extends RefCounted
## Runs the Great Canopy Race for the tests: before every edge it tries on a copy what a jump would
## lead to, and takes the first that ends on a roof.

const FRAME: float = 1.0 / 60.0
## Frames the button is held.
const HOLDS: PackedInt32Array = [0, 3, 6, 10, 60]

var run: RaceRun
var _ghost := RaceRun.new()
var _hold: int = 0


func _init(real: RaceRun) -> void:
	run = real


func finish() -> void:
	for i: int in 60 * 300:
		if run.finished:
			return
		run.run(FRAME, holds())


func holds() -> bool:
	if run.is_catching():
		return run.helping <= 0.0 and run.parcel_seconds > 0.3
	if not run.on_ground:
		_hold -= 1
		return _hold > 0
	if _hold > 0:
		# Landed: let go before the next jump.
		_hold = 0
		return false
	var here := run.piece_at(run.place.x)
	if here == null or here.right - run.place.x > 40.0:
		return false
	for hold: int in HOLDS:
		if _ends_well(hold):
			_hold = hold
			return hold > 0
	return false


## Runs the copy until it stands on another roof, or falls.
func _ends_well(hold: int) -> bool:
	_ghost.place = run.place
	_ghost.fall = 0.0
	_ghost.on_ground = true
	_ghost.climbing = 0.0
	_ghost.finished = false
	_ghost.parcel = RaceRun.PARCELS
	_ghost.run(0.0, false)
	for piece: RaceRun.Piece in _ghost.pieces:
		piece.touched = -1.0
	var from := _ghost.piece_at(run.place.x)
	for frame: int in 360:
		_ghost.run(FRAME, frame < hold)
		if _ghost.climbing > 0.0:
			return false
		var here := _ghost.piece_at(_ghost.place.x)
		if _ghost.finished or (_ghost.on_ground and here != null and here != from):
			return true
	return false
