class_name ChestDef
extends Resource
## A treasure. It holds an item, a piece of gear, marks, or (once) nothing.

@export var id: String = ""
@export var map: String = ""
@export var item: String = ""
@export var count: int = 0
@export var marks: int = 0
@export var needs: PackedStringArray = []
## Party members who have to be there to reach or open it.
@export var needs_party: PackedStringArray = []
@export var from_flag: String = ""
## Set when the chest opens in the middle of a quest: after this step of it.
@export var from_quest: String = ""
@export var from_step: int = 0
@export_multiline var how: String = ""
@export var source: String = ""
