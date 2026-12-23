class_name QuestStep
extends Resource

@export var map: String = ""
@export_multiline var text: String = ""
@export var done_when: String = ""
@export var battles: Array[QuestBattle] = []
