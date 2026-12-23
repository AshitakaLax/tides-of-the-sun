class_name GearDef
extends Resource
## A weapon, armor or accessory. An empty `wearers` list means anyone with the right tag.

@export var id: String = ""
@export var display_name: String = ""
@export_enum("weapon", "armor", "accessory") var slot: String = "weapon"
@export var tag: String = ""
@export var wearers: PackedStringArray = []
@export var not_for: PackedStringArray = []
## 0 means the piece is never sold.
@export var price: int = 0
@export var found: String = ""
@export var bonus: StatBlock
## Element id to percent of damage removed.
@export var resist: Dictionary[String, int] = {}
@export var immune: PackedStringArray = []
@export var evasion: int = 0
@export var healing: int = 0
@export var mp_regen: int = 0
@export var teaches: String = ""
## Set only when the effect needs its own code.
@export var special: String = ""
@export var effect_text: String = ""
@export var source: String = ""
