class_name IslandDef
extends Resource

@export var id: String = ""
@export var display_name: String = ""
@export var order: int = 0
@export var act: int = 1
@export var beats: PackedStringArray = []
@export var level_in: int = 1
@export var level_out: int = 1
@export var settlements: PackedStringArray = []
@export var dungeons: PackedStringArray = []
@export var boss: String = ""
@export var core: String = ""
@export var side_quests: PackedStringArray = []
@export var music: String = ""
@export var palette: Dictionary[String, Color] = {}
@export var source: String = ""
