class_name ContentIndex
extends Resource
## Every id the game knows, by kind, plus the tables that have no resource of their own.

## Kind (the folder under data/) to its ids, in design order.
@export var ids: Dictionary[String, PackedStringArray] = {}
## Story flag to the beat or quest that sets it.
@export var flags: Dictionary[String, String] = {}
@export var canon_version: String = ""
