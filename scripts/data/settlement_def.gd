class_name SettlementDef
extends Resource

@export var id: String = ""
@export var display_name: String = ""
@export var island: String = ""
@export var kind: String = ""
@export var beats: PackedStringArray = []
@export var services: PackedStringArray = []
@export var side_quests: PackedStringArray = []
@export var first_visit_level: int = 1
@export var music: String = ""
@export var palette: Dictionary[String, Color] = {}
@export var inn_name: String = ""
@export var inn_price: int = 0
## The inn is free once both of these flags are set.
@export var inn_free_after: String = ""
@export var inn_free_from: String = ""
@export var service_notes: Dictionary[String, String] = {}
@export var states: Array[PlaceState] = []
@export var source: String = ""
