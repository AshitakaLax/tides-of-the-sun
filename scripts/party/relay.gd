class_name Relay
extends RefCounted
## Jen's Tide-Core Relay. The canon says that it lets the lent cores work as one, and that b12 teaches core
## switching, but not what a core does for the party. So these gifts are invented: one core leads, and
## helps a little in the way it helped its island. See docs/DECISIONS.md.

const ID: String = "core_relay"
const DIAL: String = "lead_core"
const CORES: PackedStringArray = ["core_verbena", "core_port_brass", "core_mistwood", "core_crownhaven", "core_starlight"]
## Seedlight: percent of HP that everybody gets back after a won battle.
const HEALS: Dictionary[String, int] = {"core_verbena": 10}
## Bellmetal: percent more marks.
const EARNS: Dictionary[String, int] = {"core_port_brass": 15}
## Amber: percent added to the chance that something is left behind.
const FINDS: Dictionary[String, int] = {"core_mistwood": 10}
## Tideglass: how much of the bar is full already when a battle begins.
const HURRIES: Dictionary[String, int] = {"core_crownhaven": 25}


static func is_here() -> bool:
	return GameSession.bag.count_of(ID) > 0


## The cores in the bag that have something to give.
static func cores() -> PackedStringArray:
	var out := PackedStringArray()
	for core: String in CORES:
		if GameSession.bag.count_of(core) > 0 and (HEALS.has(core) or EARNS.has(core) or FINDS.has(core) or HURRIES.has(core)):
			out.append(core)
	return out


## The core that leads now, or nothing while there is no relay.
static func leading() -> String:
	var all := cores()
	if not is_here() or all.is_empty():
		return ""
	return all[(GameSession.dials.get(DIAL, 0) as int) % all.size()]


static func lead_next() -> void:
	GameSession.dials[DIAL] = ((GameSession.dials.get(DIAL, 0) as int) + 1) % cores().size()
