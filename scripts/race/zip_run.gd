class_name ZipRun
extends RefCounted
## Tessa's rides along the lantern lines of Tower Row as plain rules: she flies on by herself, the player leans
## her left or right past the gulls, and grabs the hook at the end. A gull costs a moment and some feathers. Whoever
## misses the hook swings back and tries again, so nobody ever loses.

signal happened(what: String)

## How far she can lean: -1 is left, 1 is right. She swings back to the middle by herself.
const LEAN_SPEED: float = 4.5
## A gull this near to where she hangs is in the way.
const WIDE: float = 0.55
## Seconds before it arrives in which a gull, or the hook, can be seen.
const SIGHT: float = 1.9
const BUMP_SECONDS: float = 0.8
## The last part of the hook's way in which she can reach it.
const REACH: float = 0.7
const SWING_BACK: float = 1.3
## Every line: when each gull arrives, and on which side it flies. The second line has pairs, the third is fast.
const LINES: Array[Array] = [
	[[2.4, 0], [4.0, -1], [5.4, 1], [6.9, 0], [8.3, 0], [9.8, 1]],
	[[2.2, 1], [3.4, 0], [4.7, -1], [4.7, 0], [6.2, 0], [6.2, 1], [7.6, -1], [7.6, 1], [9.1, 0], [10.3, -1]],
	[[2.0, 0], [3.0, -1], [3.0, 0], [4.1, 1], [4.1, 0], [5.3, -1], [5.3, 1], [6.4, 0], [7.3, 0], [8.3, -1], [8.3, 0],
			[9.3, 1], [9.3, 0], [10.4, -1], [10.4, 1], [11.6, 0]],
]
## Seconds from the last gull to the hook.
const TO_HOOK: float = 2.3


class Gull:
	var at: float
	var side: int
	## Whether it has flown by, and whether it had to.
	var passed: bool = false
	var bumped: bool = false


var gulls: Array[Gull] = []
var time: float = 0.0
var lean: float = 0.0
var bumps: int = 0
## Seconds that she still spins after a bump.
var dizzy: float = 0.0
var hook_at: float = 0.0
var finished: bool = false


## `line` counts from 1.
static func on_line(line: int) -> ZipRun:
	var run := ZipRun.new()
	for entry: Array in LINES[line - 1]:
		var gull := Gull.new()
		gull.at = entry[0]
		gull.side = entry[1]
		run.gulls.append(gull)
	run.hook_at = run.gulls[-1].at + TO_HOOK
	return run


## `way` is where the player leans, from -1 to 1. `grab` is true in the moment of the press.
func run(delta: float, way: float, grab: bool = false) -> void:
	if finished:
		return
	lean = move_toward(lean, clampf(way, -1.0, 1.0), LEAN_SPEED * delta)
	if dizzy > 0.0:
		dizzy -= delta
		return
	time += delta
	for gull: Gull in gulls:
		if not gull.passed and time >= gull.at:
			gull.passed = true
			if absf(lean - gull.side) < WIDE:
				gull.bumped = true
				bumps += 1
				dizzy = BUMP_SECONDS
				happened.emit("bump")
			else:
				happened.emit("past")
	if grab and time > hook_at - REACH:
		finished = true
		happened.emit("hook")
	elif time > hook_at:
		time = hook_at - SIGHT - SWING_BACK
		happened.emit("missed")


## From 0, just in sight, to 1, here.
func nearness(at: float) -> float:
	return clampf(1.0 - (at - time) / SIGHT, 0.0, 1.0)


func hook_is_near() -> bool:
	return time > hook_at - REACH
