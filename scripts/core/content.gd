class_name Content
extends RefCounted
## Looks up design data by id. Resources load on first use and are shared, so nothing may
## change them; a battle or a party member copies what it needs.

const INDEX_PATH := "res://data/index.tres"

static var _index: ContentIndex
## Godot forgets a resource when nobody holds it, so everything loaded once is held here.
static var _loaded: Dictionary[String, Resource] = {}


static func index() -> ContentIndex:
	if _index == null:
		_index = load(INDEX_PATH) as ContentIndex
	return _index


static func ids(kind: String) -> PackedStringArray:
	return index().ids.get(kind, PackedStringArray())


static func has(kind: String, id: String) -> bool:
	return ids(kind).has(id)


static func beat(id: String) -> BeatDef:
	return _fetch("beats", id) as BeatDef


static func quest(id: String) -> QuestDef:
	return _fetch("quests", id) as QuestDef


static func character(id: String) -> CharacterDef:
	return _fetch("characters", id) as CharacterDef


static func ability(id: String) -> AbilityDef:
	return _fetch("abilities", id) as AbilityDef


static func sea_sync(id: String) -> SeaSyncDef:
	return _fetch("sea_syncs", id) as SeaSyncDef


static func gear(id: String) -> GearDef:
	return _fetch("gear", id) as GearDef


static func item(id: String) -> ItemDef:
	return _fetch("items", id) as ItemDef


static func key_item(id: String) -> KeyItemDef:
	return _fetch("key_items", id) as KeyItemDef


static func island(id: String) -> IslandDef:
	return _fetch("islands", id) as IslandDef


static func settlement(id: String) -> SettlementDef:
	return _fetch("settlements", id) as SettlementDef


static func map(id: String) -> MapDef:
	return _fetch("maps", id) as MapDef


static func chest(id: String) -> ChestDef:
	return _fetch("chests", id) as ChestDef


static func npc(id: String) -> NpcDef:
	return _fetch("npcs", id) as NpcDef


static func shop(id: String) -> ShopDef:
	return _fetch("shops", id) as ShopDef


static func core(id: String) -> CoreDef:
	return _fetch("cores", id) as CoreDef


static func enemy(id: String) -> EnemyDef:
	return _fetch("enemies", id) as EnemyDef


static func encounter(id: String) -> EncounterDef:
	return _fetch("encounters", id) as EncounterDef


static func _fetch(kind: String, id: String) -> Resource:
	if not has(kind, id):
		push_error("No %s called '%s'" % [kind, id])
		return null
	var path := "res://data/%s/%s.tres" % [kind, id]
	if not _loaded.has(path):
		_loaded[path] = load(path)
	return _loaded[path]
