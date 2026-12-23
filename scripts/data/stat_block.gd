class_name StatBlock
extends Resource
## The seven stats, used for base values, growth per level and gear bonuses.

const NAMES: PackedStringArray = [
	"max_hp", "max_mp", "strength", "magic", "defense", "resistance", "speed",
]

@export var max_hp: float = 0.0
@export var max_mp: float = 0.0
@export var strength: float = 0.0
@export var magic: float = 0.0
@export var defense: float = 0.0
@export var resistance: float = 0.0
@export var speed: float = 0.0


func value(stat: String) -> float:
	return get(stat) as float
