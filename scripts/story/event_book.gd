class_name EventBook
extends Resource
## All events of one island, in the order they were written. Built by tools/events.

@export var events: Array[StoryEvent] = []


## The first event that starts this way and may play now, or null.
func find(on: String) -> StoryEvent:
	for event: StoryEvent in events:
		if event.on == on and can_play(event):
			return event
	return null


## Whether anything would start this way now, for the prompt over Ellie's head.
func has_any(on: String) -> bool:
	return find(on) != null


func event(id: String) -> StoryEvent:
	for one: StoryEvent in events:
		if one.id == id:
			return one
	return null


static func can_play(event: StoryEvent) -> bool:
	return not (event.once and GameSession.used.has(event.id)) and Conditions.met(event.condition)
