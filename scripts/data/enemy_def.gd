class_name EnemyDef
extends Resource
## An enemy, mini-boss or boss. A battle copies what it needs and never changes this.

@export var id: String = ""
@export var display_name: String = ""
@export var island: String = ""
@export var level: int = 1
@export_enum("swarm", "swift", "grunt", "caster", "tank", "boss") var role: String = "grunt"
@export var max_hp: int = 0
@export var strength: int = 0
@export var magic: int = 0
@export var defense: int = 0
@export var resistance: int = 0
@export var speed: int = 0
@export var attack_element: String = "physical"
@export var weak_to: PackedStringArray = []
@export var resists: PackedStringArray = []
@export var affinity_changes: bool = false
@export var ability_name: String = ""
@export_multiline var ability_text: String = ""
@export var abilities: PackedStringArray = []
@export var drop_item: String = ""
@export var drop_count: int = 0
@export var drop_percent: int = 0
@export var drop_once: bool = false
@export var xp: int = 0
@export var marks: int = 0
@export var phases: Array[BossPhase] = []
@export var ends_at_hp_percent: int = 0
## When this flag is set there is no battle.
@export var friendly_after: String = ""
## What the document says about the fight in prose. The milestone builds it by hand.
@export_multiline var fight_text: String = ""
@export var ends_after_rounds: int = 0
@export var locked_party: PackedStringArray = []
@export var unwinnable: bool = false
@export var can_game_over: bool = true
@export var source: String = ""
