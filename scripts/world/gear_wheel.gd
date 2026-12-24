class_name GearWheel
extends Sprite2D
## A wheel of the Gear Hall that is also a floor: a hub in the middle and one arm. It swings between
## two ledges like the escapement of a clock, and a lever sends it to the other side. Whoever stands
## on it is carried along.

const CELLS: int = 7
const FRAME := Vector2i(112, 112)
## The sheet has a row for each side the arm can start from, and four steps of a quarter turn in it.
const STEPS: int = 4
const SIDES: PackedStringArray = ["down", "left", "up", "right"]
const REST_SECONDS: float = 1.7
const TURN_SECONDS: float = 0.7

@export var id: String = ""
@export var area: Rect2i
@export var dial: String = ""
@export var home: String = "down"
@export var first: String = "left"
@export var second: String = "right"

## The side the arm points to, or came from while it turns.
var side: String = ""
var goal: String = ""
## How much of the turn is done, from 0 to 1.
var turned: float = 0.0
## The whole turn in radians, clockwise when positive.
var arc: float = 0.0
var _rest: float = 0.0


## Whether a cell, counted from the wheel's corner, is floor while the arm points to a side.
static func has_floor(cell: Vector2i, toward: String) -> bool:
	var hub := Rect2i(2, 2, 3, 3)
	var arm: Rect2i = {"down": Rect2i(2, 5, 3, 2), "left": Rect2i(0, 2, 2, 3), "up": Rect2i(2, 0, 3, 2),
			"right": Rect2i(5, 2, 2, 3)}[toward]
	return hub.has_point(cell) or arm.has_point(cell)


func _ready() -> void:
	side = home
	region_enabled = true
	_show()


## The ledge it swings to when it is not at home.
func away() -> String:
	return second if GameSession.dials.get(dial, 0) == 1 else first


func is_turning() -> bool:
	return goal != ""


## Lets the clockwork run. Returns true in the moment in which the floor changes.
func run(delta: float) -> bool:
	if not is_turning():
		_rest += delta
		if _rest < REST_SECONDS:
			return false
		_rest = 0.0
		turned = 0.0
		goal = home if side != home else away()
		arc = _way() * _quarters() * PI / 2.0
		return true
	turned = minf(1.0, turned + delta / TURN_SECONDS)
	var ended := turned >= 1.0
	if ended:
		side = goal
		goal = ""
	_show()
	return ended


## How far everything on it has been carried by the last turn, in radians.
func angle() -> float:
	return arc * turned


func middle() -> Vector2:
	return Vector2(area.position * GameMap.TILE) + Vector2(FRAME) / 2.0


func is_floor(cell: Vector2i) -> bool:
	return not is_turning() and has_floor(cell - area.position, side)


## Whether it will be floor at some point of its swing, for finding the way.
func will_be_floor(cell: Vector2i) -> bool:
	return has_floor(cell - area.position, home) or has_floor(cell - area.position, away())


## 1 is clockwise. A half turn goes that way too.
func _way() -> int:
	return -1 if posmod(SIDES.find(goal) - SIDES.find(side), 4) == 3 else 1


func _quarters() -> int:
	return posmod((SIDES.find(goal) - SIDES.find(side)) * _way(), 4)


func _show() -> void:
	var row := SIDES.find(side)
	var step := 0
	if is_turning():
		var at := posmod(row * STEPS + _way() * int(turned * _quarters() * STEPS), SIDES.size() * STEPS)
		row = at / STEPS
		step = at % STEPS
	region_rect = Rect2(Vector2(step, row) * Vector2(FRAME), FRAME)
