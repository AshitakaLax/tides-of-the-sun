class_name AbilityDef
extends Resource
## One ability. `effect_text` is the document's wording; the milestone that first uses the
## ability adds the hand-written part that the numbers here do not cover.

@export var id: String = ""
@export var display_name: String = ""
@export var owner: String = ""
@export_enum("level", "passive", "field", "quest", "story", "boss") var learn_type: String = "level"
@export var learn_level: int = 0
@export var learn_quest: String = ""
@export var learn_beat: String = ""
@export var mp: int = 0
@export var target: String = ""
@export var element: String = ""
@export var kind: String = ""
@export var power: int = 0
@export_multiline var effect_text: String = ""
@export var source: String = ""
