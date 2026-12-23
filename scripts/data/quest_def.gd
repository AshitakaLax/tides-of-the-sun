class_name QuestDef
extends Resource
## A side quest. It can be started while `opens_flag` is set and `closes_flag` is not.

@export var id: String = ""
@export var display_name: String = ""
@export var island: String = ""
@export var settlement: String = ""
@export var giver: String = ""
@export var opens_flag: String = ""
@export var closes_flag: String = ""
@export var done_flag: String = ""
@export var needs_party: PackedStringArray = []
@export var hope: int = 0
@export var recommended_level: int = 1
@export var reward_items: PackedStringArray = []
@export var reward_marks: int = 0
@export var reward_notes: PackedStringArray = []
@export var steps: Array[QuestStep] = []
@export var source: String = ""
