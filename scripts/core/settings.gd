class_name Settings
extends RefCounted
## What the player likes, kept apart from the saves so that it holds for all of them.

const PATH := "user://settings.cfg"
const BUSES: Dictionary[String, String] = {"music": "Music", "effects": "Effects"}

static var wait_mode: bool = true
## 1 is normal. The options offer 0.75, 1 and 1.5.
static var battle_speed: float = 1.0
## 0 to 10 for each bus.
static var volumes: Dictionary[String, int] = {"music": 8, "effects": 8}


static func load_all() -> void:
	var file := ConfigFile.new()
	if file.load(PATH) == OK:
		wait_mode = file.get_value("battle", "wait_mode", true) as bool
		battle_speed = clampf(file.get_value("battle", "speed", 1.0) as float, 0.5, 2.0)
		for name: String in volumes:
			volumes[name] = clampi(file.get_value("sound", name, 8) as int, 0, 10)
	apply()


static func save_all() -> void:
	var file := ConfigFile.new()
	file.set_value("battle", "wait_mode", wait_mode)
	file.set_value("battle", "speed", battle_speed)
	for name: String in volumes:
		file.set_value("sound", name, volumes[name])
	file.save(PATH)
	apply()


static func apply() -> void:
	for name: String in volumes:
		var bus := AudioServer.get_bus_index(BUSES[name])
		AudioServer.set_bus_mute(bus, volumes[name] == 0)
		AudioServer.set_bus_volume_db(bus, linear_to_db(volumes[name] / 8.0) if volumes[name] > 0 else -80.0)
