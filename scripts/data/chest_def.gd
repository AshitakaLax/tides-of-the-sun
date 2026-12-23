class_name ChestDef
extends Resource
## A treasure. It holds an item, a piece of gear, marks, or (once) nothing.

@export var id: String = ""
@export var map: String = ""
@export var item: String = ""
@export var count: int = 0
@export var marks: int = 0
@export var needs: PackedStringArray = []
@export var from_flag: String = ""
@export_multiline var how: String = ""
@export var source: String = ""
