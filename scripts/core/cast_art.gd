class_name CastArt
extends RefCounted
## Finds the pictures of people by id, in the look the story gives them now.

const FACES := "res://assets/characters/%s/bust_%s.png"
## Look and when it is worn, in the words of `Conditions`. The first that fits counts.
const LOOKS: Dictionary[String, Array] = {
	"ellie": [["ellie_charm", "charm_given"], ["ellie_default", ""]],
	"champ": [["champ_unlit", "!kindled_verbena"], ["champ_default", ""]],
	"sophie": [["sophie_unlit", "!kindled_verbena"], ["sophie_ironwood", "sq_missing_bone_cracker_done"],
			["sophie_default", ""]],
	"caelen": [["caelen_default", "port_brass_open"], ["caelen_pier", ""]],
	"tessa": [["tessa_default", ""]],
	"corin": [["corin_harbor", ""]],
	"kate": [["kate_default", ""]],
	"levi": [["levi_default", ""]],
	"jen": [["jen_default", ""]],
	"varek": [["varek_lantern", ""]],
}
const SPECIAL := "res://assets/characters/%s/special.png"
## An animation of a later scene has a sheet of its own.
const SPECIAL_ALONE := "res://assets/characters/%s/special_%s.png"
const TALL := Vector2i(32, 48)
const LOW := Vector2i(32, 32)


## Two of the same kind are told apart by a number: `villager_a`, `villager_a-2`.
static func kind_of(id: String) -> String:
	return id.get_slice("-", 0)


static func is_cast(id: String) -> bool:
	return LOOKS.has(id)


static func look_of(id: String) -> String:
	for look: Array in LOOKS[id]:
		if Conditions.met(look[1] as String):
			return look[0]
	return ""


static func field(id: String) -> Texture2D:
	if is_cast(id):
		return load("res://assets/characters/%s/field_%s.png" % [id, look_of(id)])
	return load("res://assets/people/%s.png" % kind_of(id))


static func battle(id: String) -> Texture2D:
	return load("res://assets/characters/%s/battle_%s.png" % [id, look_of(id)])


## The size of a frame in battle. Whoever is larger than the others has a note beside the sheet.
static func battle_frame(id: String) -> Vector2i:
	if not LOOKS.has(id):
		return TALL
	return SheetInfo.of("res://assets/characters/%s/battle_%s.png" % [id, look_of(id)], LOW if ["champ", "sophie"].has(id) else TALL)["frame"]


static func special(id: String, animation: String = "") -> Texture2D:
	return load(_special_path(id, animation))


## The size of a frame of the special animations, which are played on the map.
static func special_frame(id: String, animation: String = "") -> Vector2i:
	return SheetInfo.of(_special_path(id, animation), battle_frame(id))["frame"]


## The row of an animation on its sheet, or -1.
static func special_row(id: String, animation: String) -> int:
	if _special_path(id, animation) != SPECIAL % id:
		return 0
	var row := (SheetInfo.of(SPECIAL % id, battle_frame(id))["states"] as PackedStringArray).find(animation)
	return row if row >= 0 else Content.character(id).special_animations.find(animation)


static func _special_path(id: String, animation: String) -> String:
	return SPECIAL_ALONE % [id, animation] if ResourceLoader.exists(SPECIAL_ALONE % [id, animation]) else SPECIAL % id


## How many frames of a row of special animations are drawn: the filled ones.
static func special_frames(id: String, row: int, animation: String = "") -> int:
	var frame := special_frame(id, animation)
	var image := special(id, animation).get_image()
	var columns := special(id, animation).get_width() / frame.x
	for i: int in range(columns - 1, 0, -1):
		if image != null and not image.get_region(Rect2i(Vector2i(i, row) * frame, frame)).is_invisible():
			return i + 1
	return columns if image == null else 1


## Null for people without a picture of their face.
static func bust(id: String, mood: String) -> Texture2D:
	return load(FACES % [id, mood]) if is_cast(id) and ResourceLoader.exists(FACES % [id, mood]) else null


static func status(id: String) -> Texture2D:
	return load("res://assets/characters/%s/status.png" % id)


## The name shown while somebody speaks. Unnamed villagers are in text/ui.po.
static func name_of(id: String) -> String:
	var kind := kind_of(id)
	if Content.has("characters", kind):
		return Content.character(kind).display_name
	if Content.has("npcs", kind):
		return Content.npc(kind).display_name
	return TranslationServer.translate("speaker." + kind)
