class_name EncounterDef
extends Resource
## A battle that stands on a map in plain sight, `times_placed` times.

@export var id: String = ""
@export var map: String = ""
@export var times_placed: int = 1
@export var groups: Array[EnemyGroup] = []
@export var optional: bool = false
@export var note: String = ""
@export var source: String = ""
