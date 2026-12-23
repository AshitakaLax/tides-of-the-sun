class_name CharacterDef
extends Resource
## A main character as written in story/characters. Never changed at run time.

@export var id: String = ""
@export var display_name: String = ""
@export var role: String = ""
@export var kind: String = ""
@export var age: int = 0
@export var home: String = ""
@export var portrait: String = ""
@export var join_beat: String = ""
@export var join_level: int = 0
@export var leave_beat: String = ""
@export var return_beat: String = ""
@export var kindled_by: String = ""
@export var base_stats: StatBlock
@export var growth: StatBlock
@export var weak_to: PackedStringArray = []
@export var resists: PackedStringArray = []
@export var weapon_tag: String = ""
@export var armor_tag: String = ""
@export var starting_gear: PackedStringArray = []
@export var quest_gear: PackedStringArray = []
@export var abilities: PackedStringArray = []
@export var sea_syncs: PackedStringArray = []
@export var expressions: PackedStringArray = []
@export var special_animations: PackedStringArray = []
@export var appearances: Array[AppearanceDef] = []
@export var palette: Dictionary[String, Color] = {}
@export var music_theme: String = ""
@export var boss_fights: PackedStringArray = []
@export var source: String = ""
