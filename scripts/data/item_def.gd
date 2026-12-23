class_name ItemDef
extends Resource
## A consumable.

@export var id: String = ""
@export var display_name: String = ""
## 0 means the item is never sold.
@export var price: int = 0
@export_enum("one_ally", "all_allies", "party") var target: String = "one_ally"
@export var heal_hp: int = 0
@export var heal_mp: int = 0
@export var full_restore: bool = false
@export var revive_percent: int = 0
@export var cures: PackedStringArray = []
@export var ward_element: String = ""
@export var ward_percent: int = 0
@export var escape: bool = false
@export var effect_text: String = ""
@export var source: String = ""
