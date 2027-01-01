class_name FighterView
extends Node2D
## The body of one fighter on the battle screen. Its position is between its feet.

const FRAME_SECONDS: float = 0.14
## Wings as wide as a square beat slowly.
const SLOWER: Dictionary[String, float] = {"boss_gloam_ray": 0.22}
const HERO_ROWS: PackedStringArray = ["idle", "ready", "attack", "cast", "hurt", "defend", "low", "fallen", "victory"]
const ENEMY_ROWS: PackedStringArray = ["idle", "attack", "hurt", "defeat"]
const SHADOWS := preload("res://assets/ui/battle_shadow.png")
## Seconds for each frame of the row in which a boss changes from one look to the other.
const TURN_SECONDS: float = 0.09
const STATUS_ICONS := "res://assets/icons/statuses/%s.png"
# Fighters are no Controls, so the theme of the screen does not reach what they say.
const THEME: Theme = preload("res://assets/ui/game_theme.tres")

var fighter: Fighter
var home: Vector2
## Added to the row: a boss has four more rows for each later phase.
var phase: int = 0
var hurry: bool = false

var _sprite := Sprite2D.new()
var _icons := Node2D.new()
var _frame := Vector2i(32, 48)
## The rows of its picture, from the top.
var _rows: PackedStringArray = HERO_ROWS
var _pose: String = ""
var _time: float = 0.0
var _held: bool = false
var _special: Sprite2D
## The frame of the last row that is shown while a boss changes its look, or -1.
var _turning: int = -1
## What it says at the moment: labels, some of them gone.
var _words: Array = []
static var _counts: Dictionary[String, int] = {}


func _init(who: Fighter = null) -> void:
	fighter = who
	_sprite.centered = false
	_sprite.region_enabled = true
	add_child(_sprite)
	add_child(_icons)


func _ready() -> void:
	if fighter.id.contains("varek"):
		# He fights with the picture of a character, but has no business on the party's side.
		_sprite.texture = CastArt.battle("varek")
		_frame = CastArt.battle_frame("varek")
	elif fighter.is_enemy:
		var path := "res://assets/enemies/%s.png" % fighter.id
		_sprite.texture = load(path) as Texture2D
		var note := SheetInfo.of(path, Vector2i(_sprite.texture.get_width() / 4, _sprite.texture.get_height() / 4))
		_frame = note["frame"]
		_rows = note["states"] if fighter.is_part else ENEMY_ROWS
	else:
		_sprite.texture = CastArt.battle(fighter.id)
		_frame = CastArt.battle_frame(fighter.id)
	_sprite.offset = Vector2(-_frame.x / 2.0, -_frame.y)
	var shadow := Sprite2D.new()
	shadow.texture = SHADOWS
	shadow.region_enabled = true
	shadow.region_rect = Rect2(0, 16 if _frame.x > 64 else 8 if _frame.x > 40 or CastArt.battle_frame(fighter.id) == CastArt.LOW else 0, 96, 8)
	shadow.position = Vector2(2, -2)
	shadow.show_behind_parent = true
	add_child(shadow)
	move_child(shadow, 0)
	shadow.visible = not fighter.is_part
	show_rest()


func _process(delta: float) -> void:
	_time += delta
	if _special != null:
		return
	if _turning >= 0:
		_sprite.region_rect = Rect2(Vector2(_turning, 2 * ENEMY_ROWS.size()) * Vector2(_frame), _frame)
		return
	var row := maxi(0, _rows.find(_pose)) + phase * ENEMY_ROWS.size()
	var count := _frames_in(row)
	var column := int(_time / SLOWER.get(fighter.id, FRAME_SECONDS))
	column = mini(column, count - 1) if _held else column % count
	_sprite.region_rect = Rect2(Vector2(column, row) * Vector2(_frame), _frame)


func has_pose(name: String) -> bool:
	return _rows.has(name)


## Whether its picture has a row between its two looks.
func can_turn() -> bool:
	return fighter.is_boss and _sprite.texture.get_height() / _frame.y == 2 * ENEMY_ROWS.size() + 1


func turn_to(look: int) -> void:
	if not can_turn() or look == phase:
		return
	var count := 1 if hurry else _frames_in(2 * ENEMY_ROWS.size())
	for i: int in count:
		_turning = i if look > phase else count - 1 - i
		if not hurry:
			await get_tree().create_timer(TURN_SECONDS).timeout
	_turning = -1
	phase = look


func frame_size() -> Vector2i:
	return _frame


## The upper edge of the picture, seen from the feet. The crane reaches out of the screen, so what
## is shown above somebody's head stays below the edge.
func top() -> float:
	return maxf(-_frame.y, 26.0 - home.y)


func middle() -> Vector2:
	return position - Vector2(0, _frame.y / 2.0)


## Changes the pose. A held pose stops on its last frame.
func pose(name: String, held: bool = false) -> void:
	if name != _pose:
		_time = 0.0
	_pose = name
	_held = held


## The pose between actions, which tells how the fighter is.
func show_rest() -> void:
	if fighter.is_part:
		pose(fighter.look)
		visible = not fighter.gone
		return
	if fighter.id.contains("varek"):
		pose("idle")
	elif fighter.held_by != null:
		pose("hurt", true)
	elif fighter.is_down():
		pose("defeat" if fighter.is_enemy else "fallen", true)
	elif fighter.is_enemy:
		pose("idle")
	elif fighter.defending or fighter.bracing > 0:
		pose("defend")
	elif fighter.hp_percent() < 25.0:
		pose("low")
	else:
		pose("idle")
	_show_statuses()


func play(name: String, seconds: float) -> void:
	pose(name, true)
	if not hurry:
		await get_tree().create_timer(seconds).timeout


## Plays a sheet of its own once, a row of frames as wide as they are high.
func play_sheet(path: String, seconds_each: float = 0.1) -> void:
	if hurry or not ResourceLoader.exists(path):
		return
	_special = Sprite2D.new()
	_special.texture = load(path) as Texture2D
	_special.region_enabled = true
	_special.centered = false
	var side := _special.texture.get_height()
	_special.offset = Vector2(-side / 2.0, -side)
	add_child(_special)
	_sprite.hide()
	for i: int in _special.texture.get_width() / side:
		_special.region_rect = Rect2(i * side, 0, side, side)
		await get_tree().create_timer(seconds_each).timeout
	_special.queue_free()
	_special = null
	_sprite.show()


func step_to(point: Vector2, seconds: float) -> void:
	if hurry:
		position = point
		return
	var tween := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "position", point, seconds)
	await tween.finished


func flash(color: Color) -> void:
	if hurry:
		return
	_sprite.modulate = color
	create_tween().tween_property(_sprite, "modulate", Color.WHITE, 0.3)


## A beaten enemy fades away; a fallen friend stays.
func vanish() -> void:
	if hurry:
		visible = false
		return
	var tween := create_tween()
	tween.tween_property(self, "modulate:a", 0.0, 0.5)
	await tween.finished
	visible = false


## A number or word that jumps up and fades. One that comes while another is there stands above it.
func show_text(text: String, color: Color) -> void:
	if hurry:
		return
	_words = _words.filter(func(one: Variant) -> bool: return is_instance_valid(one))
	var label := _word(text, color)
	# The pixel font has no outline of its own.
	for side: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN, Vector2.ONE]:
		var line := _word(text, Color("#0B1328"))
		line.show_behind_parent = true
		line.position = side
		label.add_child(line)
	label.z_index = 20
	get_parent().add_child(label)
	label.position = (middle() - label.get_minimum_size() / 2.0 - Vector2(0, 11 * _words.size())).round()
	_words.append(label)
	var tween := label.create_tween()
	tween.tween_property(label, "position:y", label.position.y - 18.0, 0.25).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "position:y", label.position.y - 12.0, 0.15)
	tween.tween_interval(0.35)
	tween.tween_property(label, "modulate:a", 0.0, 0.2)
	tween.tween_callback(label.queue_free)


func _word(text: String, color: Color) -> Label:
	var label := Label.new()
	label.theme = THEME
	label.text = text
	label.add_theme_color_override("font_color", color)
	return label


func _show_statuses() -> void:
	for icon: Node in _icons.get_children():
		icon.queue_free()
	var names := fighter.statuses.keys()
	if fighter.shield > 0 and not names.has("shielded"):
		names.append("shielded")
	if fighter.refracts:
		names.append("shielded")
	for ability: String in fighter.boosts:
		var arrow := "drop" if AbilityEffects.lowers(ability) else "boost"
		if not names.has(arrow):
			names.append(arrow)
	for i: int in names.size():
		var icon := Sprite2D.new()
		icon.texture = load(STATUS_ICONS % names[i]) as Texture2D
		icon.position = Vector2((i - (names.size() - 1) / 2.0) * 13.0, top() - 6)
		_icons.add_child(icon)


## How many frames of a row are drawn. Empty ones stand at its end.
func _frames_in(row: int) -> int:
	var key := "%s:%d" % [_sprite.texture.resource_path, row]
	if not _counts.has(key):
		var image := _sprite.texture.get_image()
		var columns := _sprite.texture.get_width() / _frame.x
		var count := columns
		if image != null:
			while count > 1 and image.get_region(Rect2i(Vector2i(count - 1, row) * _frame, _frame)).is_invisible():
				count -= 1
		_counts[key] = count
	return _counts[key]
