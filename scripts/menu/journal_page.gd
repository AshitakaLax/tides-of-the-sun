class_name JournalPage
extends MenuPage
## Where the story stands, the quests, and the Hope Gauge.

const GAUGE := preload("res://assets/ui/hope_gauge.png")
## What stands here before a beat has begun whose goal would tell too much: the beat, and until when.
const BEFORE: Dictionary[String, String] = {"b13": "!used:red_lantern"}


func build() -> void:
	var goal := current_beat()
	add_child(label(tr("journal.now"), GOLD))
	var text := goal.objective if goal != null else ""
	if goal != null and BEFORE.has(goal.id) and Conditions.met(BEFORE[goal.id]):
		text = tr("goal.before." + goal.id)
	add_child(label(text, Color.TRANSPARENT, true))
	add_child(label(tr("journal.quests"), GOLD))
	var rows := scroller()
	var none := true
	for id: String in Content.ids("quests"):
		if GameSession.quest_steps.has(id):
			none = false
			var quest := Content.quest(id)
			var done: int = GameSession.quest_steps[id]
			var over := done >= quest.steps.size()
			rows.add_child(label(quest.display_name + ("  " + tr("journal.done") if over else ""), DIM if over else Color.TRANSPARENT))
			if not over:
				rows.add_child(label(tr("goal.%s.%d" % [id, done]), DIM, true))
	if none:
		rows.add_child(label(tr("journal.none"), DIM, true))
	add_child(label(tr("journal.hope").format({"points": GameSession.hope()}), GOLD))
	var gauge := HopeGauge.new()
	add_child(gauge)


## The first beat of the story that has not run yet.
static func current_beat() -> BeatDef:
	for id: String in Content.ids("beats"):
		if not GameSession.has_flag(Content.beat(id).sets[-1]):
			return Content.beat(id)
	return null


class HopeGauge extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(128, 12)

	func _draw() -> void:
		var filled := roundf(124.0 * GameSession.hope() / Balance.HOPE_MAX)
		draw_texture_rect_region(GAUGE, Rect2(0, 0, 128, 12), Rect2(0, 0, 128, 12))
		if filled > 0.0:
			draw_texture_rect_region(GAUGE, Rect2(2, 0, filled, 12), Rect2(2, 12, filled, 12))
