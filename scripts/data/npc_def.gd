class_name NpcDef
extends Resource
## A named person who is not a main character.

@export var id: String = ""
@export var display_name: String = ""
@export var spots: Array[NpcSpot] = []
@export var personality: String = ""
@export var want: String = ""
@export var pose: String = ""
@export var source: String = ""
