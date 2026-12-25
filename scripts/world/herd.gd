class_name Herd
extends Node
## Three baby raptors who walk home with Kate, in `sq_dino_sitting_duty`. They follow while she walks, stop
## when she stops, and chase butterflies as soon as somebody runs. Whoever is far behind catches up in any case.

const NAMES: PackedStringArray = ["raptor_biscuit", "raptor_crumb", "raptor_toast"]
## They follow after the third step of the quest, on these two maps.
const QUEST: String = "sq_dino_sitting_duty"
const FED: int = 3
const MAPS: PackedStringArray = ["map_fernhollow", "map_mossy_valley"]
## This dial counts how many are close by. Scenes ask for it.
const DIAL: String = "herd"
const NEAR: float = 72.0
const SPEED: float = 64.0
const ASTRAY_SPEED: float = 84.0
const ASTRAY_SECONDS: float = 1.6
## So far behind the leader each of them keeps.
const GAPS: PackedFloat32Array = [22.0, 34.0, 46.0]

var raptors: Array[Walker] = []

var _astray: float = 0.0
var _goals: Array[Vector2i] = []
var _last := Vector2.ZERO


func arrive(world: WorldScreen) -> void:
	raptors.clear()
	_goals.clear()
	_astray = 0.0
	_last = world.leader().position


## Asks the story whether they are here, and lets them walk. True when the last one has just caught up.
func follow(world: WorldScreen, delta: float) -> bool:
	var wanted: bool = MAPS.has(world.map.id) and GameSession.quest_steps.get(QUEST, -1) == FED
	if not wanted:
		_send_away()
		return false
	if raptors.is_empty():
		_call(world)
	var moved := world.leader().position - _last
	_last = world.leader().position
	if moved.length() > Walker.WALK_SPEED * delta * 1.2 + 0.5:
		if _astray <= 0.0:
			_scatter(world)
		_astray = ASTRAY_SECONDS
	_astray = maxf(0.0, _astray - delta)
	var near := 0
	for i: int in raptors.size():
		var raptor := raptors[i]
		var away := raptor.position.distance_to(_last)
		if _astray > 0.0:
			_step(world, raptor, _goals[i], ASTRAY_SPEED * delta)
		elif away > NEAR or moved != Vector2.ZERO and away > GAPS[i]:
			_step(world, raptor, world.leader().cell(), SPEED * delta * (1.25 if away > NEAR else 1.0))
		else:
			raptor.stride(Vector2.ZERO)
		if raptor.position.distance_to(_last) <= NEAR:
			near += 1
	var before: int = GameSession.dials.get(DIAL, 0)
	GameSession.dials[DIAL] = near
	return near == raptors.size() and before < near


func _call(world: WorldScreen) -> void:
	for name: String in NAMES:
		var raptor := Walker.new(name)
		raptor.set_sheet(CastArt.field(name), 12)
		raptor.position = world.leader().position
		raptor.look("down")
		world.map.stands.add_child(raptor)
		raptors.append(raptor)
		_goals.append(world.leader().cell())
	_last = world.leader().position


func _send_away() -> void:
	for raptor: Walker in raptors:
		if is_instance_valid(raptor):
			raptor.queue_free()
	raptors.clear()
	GameSession.dials.erase(DIAL)


## Every one has seen something interesting, each somewhere else.
func _scatter(world: WorldScreen) -> void:
	Sound.play("raptor")
	for i: int in raptors.size():
		_goals[i] = raptors[i].cell()
		for attempt: int in 12:
			var cell := raptors[i].cell() + Vector2i(randi_range(-6, 6), randi_range(-5, 5))
			var way := world.map.path(raptors[i].cell(), cell)
			if not way.is_empty() and way.size() < 12:
				_goals[i] = cell
				break


func _step(world: WorldScreen, raptor: Walker, goal: Vector2i, length: float) -> void:
	var way := world.map.path(raptor.cell(), goal)
	var next := GameMap.point_of(way[0]) if not way.is_empty() else GameMap.point_of(raptor.cell())
	var before := raptor.position
	raptor.position = raptor.position.move_toward(next, length)
	raptor.stride(raptor.position - before)
