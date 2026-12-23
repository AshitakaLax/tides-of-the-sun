class_name BeatDef
extends Resource
## A main story beat. It can begin when every flag in `needs` is set, and it sets `sets`.

@export var id: String = ""
@export var title: String = ""
@export var act: int = 1
@export var place: String = ""
## Where it plays, from the island document. `windrunner` is the ship.
@export var maps: PackedStringArray = []
@export var party: PackedStringArray = []
@export var must_be_active: PackedStringArray = []
@export var needs: PackedStringArray = []
@export var sets: PackedStringArray = []
@export var items_gained: PackedStringArray = []
@export var items_lost: PackedStringArray = []
@export var boss: String = ""
@export var optional_encounter: String = ""
@export var teaches: String = ""
@export var playable: String = ""
@export_multiline var objective: String = ""
@export_multiline var staging: String = ""
@export_multiline var learns: String = ""
@export var source: String = ""
