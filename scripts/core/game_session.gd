extends Node
## The current run: what has happened and where the player is. The only autoload.

signal flag_set(flag: String)

## Flags are set once and never unset.
var flags: Dictionary[String, bool] = {}
var playtime: float = 0.0
## Tests point this at a folder of their own.
var save_dir: String = "user://saves"


func new_game() -> void:
	flags.clear()
	playtime = 0.0


func has_flag(flag: String) -> bool:
	assert(Content.index().flags.has(flag), "Unknown flag " + flag)
	return flags.has(flag)


func set_flag(flag: String) -> void:
	assert(Content.index().flags.has(flag), "Unknown flag " + flag)
	if not flags.has(flag):
		flags[flag] = true
		flag_set.emit(flag)


## True when every flag the beat needs is set and the beat has not run yet.
func can_start(beat: BeatDef) -> bool:
	for flag: String in beat.needs:
		if not has_flag(flag):
			return false
	return not has_flag(beat.sets[0])


## Points on the Hope Gauge: ten for each First Voice, and each finished quest's own.
func hope() -> int:
	var total := 0
	for flag: String in flags:
		if flag.begins_with("voice_"):
			total += Balance.HOPE_PER_FIRST_VOICE
	for id: String in Content.ids("quests"):
		var quest := Content.quest(id)
		if has_flag(quest.done_flag):
			total += quest.hope
	return mini(total, Balance.HOPE_MAX)


func has_save() -> bool:
	if not DirAccess.dir_exists_absolute(save_dir):
		return false
	for file: String in DirAccess.get_files_at(save_dir):
		if file.get_extension() == "json":
			return true
	return false
