class_name BossPhase
extends Resource
## One phase of a boss. The numbers drive the fight; `behavior` is the design text that the
## hand-written boss script follows.

@export var phase: int = 1
@export var display_name: String = ""
@export var hp_from: int = 100
@export var hp_to: int = 0
## Above 0 only when the phase has its own health bar.
@export var max_hp: int = 0
@export var abilities: PackedStringArray = []
@export_multiline var behavior: String = ""
@export_multiline var lesson: String = ""
@export var event: String = ""
@export var event_at_hp_percent: int = 0
