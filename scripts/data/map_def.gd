class_name MapDef
extends Resource
## What the documents say about a map. The scene itself is built from tools/maps.

@export var id: String = ""
@export var display_name: String = ""
@export var kind: String = ""
@export var width: int = 0
@export var height: int = 0
@export var island: String = ""
@export var settlement: String = ""
## Ship upgrade or key item needed to reach the map at all.
@export var needs: String = ""
## The map is closed until this quest has been accepted.
@export var opens_with_quest: String = ""
@export var links: Array[MapLink] = []
@export_multiline var description: String = ""
@export var source: String = ""
