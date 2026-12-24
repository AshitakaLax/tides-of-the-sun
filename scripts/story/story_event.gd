class_name StoryEvent
extends Resource
## One scene, or one thing somebody says: what starts it, when, and its steps in order.

@export var id: String = ""
## What starts it, such as `talk npc_wren` or `enter map_odile_cottage`.
@export var on: String = ""
## In the words of `Conditions`.
@export var condition: String = ""
## It plays once per game.
@export var once: bool = false
## Each step is its name followed by its arguments, as `EventPlayer` reads them. Text is a key
## of text/events.po.
@export var steps: Array[PackedStringArray] = []
