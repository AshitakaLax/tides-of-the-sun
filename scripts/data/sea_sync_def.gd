class_name SeaSyncDef
extends Resource
## A combination technique. Every partner pays `mp_percent_each` of their maximum MP.

@export var id: String = ""
@export var display_name: String = ""
@export var partners: PackedStringArray = []
@export var unlock_level: int = 0
@export var unlock_quest: String = ""
@export var usable_from_beat: String = ""
@export var gone_after_beat: String = ""
@export var target: String = ""
@export var power: int = 0
@export var mp_percent_each: int = 0
@export_multiline var effect_text: String = ""
@export var source: String = ""
