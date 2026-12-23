class_name EnemyGroup
extends Resource
## Some number of one enemy inside an encounter.

@export var enemy: String = ""
@export var count: int = 1
## 0 means the enemy's own level.
@export var level: int = 0
