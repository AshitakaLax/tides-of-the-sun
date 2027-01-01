class_name Steps
extends RefCounted
## The steps an event can take, and the words each one needs. A `?` marks a word that may be
## missing. `text` is the rest of the line, which the builder moves to text/events.po.
##
## People are named by id. `party` means everyone who walks with Ellie. Places are cells.

const KNOWN: Dictionary[String, Array] = {
	# Talking
	"say": ["who", "mood", "text"],
	"tell": ["text"],
	"ask": ["who", "mood", "text"],
	"option": ["label", "text"],
	# Order
	"label": ["label"], "jump": ["label"], "end": [],
	"if": ["condition", "label"],
	"wait": ["seconds"],
	# Waits until nobody has touched anything for that long. Any key or tap leads to the label.
	"still": ["seconds", "label"],
	# People
	"place": ["who", "col", "row", "dir"],
	"hide": ["who"],
	"walk": ["who", "col", "row", "speed?"],
	"look": ["who", "dir"],
	"emote": ["who", "emote"],
	"act": ["who", "animation", "seconds?"],
	# A jump in a high arc, over whatever lies between.
	"vault": ["who", "col", "row"],
	"gather": [],
	# The picture
	"camera": ["col", "row", "seconds"],
	"camera_home": ["seconds"],
	# Where the dialogue box stands, `top` or `bottom`, until the scene ends or moves to another map.
	"box": ["edge"],
	"fade": ["way", "seconds?"],
	"shake": ["seconds"],
	"drain": ["amount", "seconds"],
	# 1 is night and 0 is day, until the scene ends.
	"night": ["amount", "seconds"],
	# The same for the last light of the evening.
	"dusk": ["amount", "seconds"],
	"heal_land": ["col", "row", "seconds"],
	"effect": ["effect", "col", "row"],
	"title": ["beat"],
	# A picture over the map, from assets/story. `-` takes it away, and so does the end of the scene.
	"picture": ["picture"],
	# Sound
	"sound": ["sound"], "music": ["music"],
	# The music breaks off in the middle of a bar, always the same one. From the next bar on it plays what it
	# has at second `from`, and stops at second `until`. A bar lasts `bar` seconds.
	"cut_music": ["from", "until", "bar"],
	# The game
	"flag": ["flag"], "beat": ["beat"], "use": ["name"], "join": ["who"],
	# Somebody leaves the party. What they were wearing goes back into the bag, except what they began with.
	"leave": ["who"],
	# No sound at all for so many seconds.
	"hush": ["seconds"],
	# Brings people from the bench among the four who fight: `front caelen,corin`.
	"front": ["who"],
	# Somebody of the active four changes places with the first one on the bench. Seen after the next `gather`.
	"bench": ["who"],
	"turn": ["dial", "value"],
	"give": ["item", "count?"], "take": ["item", "count?"], "earn": ["marks"],
	"pay": ["marks"], "open": ["chest"],
	"quest": ["quest", "steps"],
	"battle": ["fight", "how?"],
	# `dark` leaves the curtain closed, so that a scene can put people in their places first.
	"goto": ["map", "spawn", "how?"],
	"sail": [],
	# The sea chart. The ship goes where the player says; the label is for "nowhere".
	"chart": ["label"],
	# The Great Canopy Race. Leaves its result in the dials `race_seconds` and `race_parcels`.
	"race": [],
	# Two teams. The player says who goes with Ellie; the others wait at a spawn of another map until the
	# menu button leads them. The label is for "not yet".
	"split": ["map", "spawn", "label"],
	# Only these go on, and the menu does not lead the others: `alone corin map_beaker_inn bed`. Until `unite`.
	"alone": ["who", "map", "spawn"],
	# Somebody stays behind and holds something. Three others go on, those who fight now first; everybody else
	# keeps them company at a spawn of another map. Until `unite`.
	"hold": ["who", "map", "spawn"],
	"unite": [],
	# Kate has made friends with the enemies of a `greet` event: they stay, and everybody learns as much
	# as from a fight.
	"befriend": [],
	# A stick for a raptor: who throws, who runs, and where the mark swings, so many cells to each side. The
	# label is for a stick that lands at a cable.
	"fetch": ["who", "raptor", "col", "row", "reach", "label"],
	# A bird sings notes 1 to 3, as in `notes 213`, and the player plays them back, or gives up.
	"notes": ["tune", "label"],
	# Tessa rides line 1, 2 or 3 of Tower Row and strings a wire. The label is for a player who gives up.
	"ride": ["line", "label"],
	# Ellie draws a path into the night sky, and birds and lanterns follow it.
	"sky": [],
	# The lock of the test vault. The label is for a player who gives up.
	"keypad": ["label"],
	# `rest 80` for a hammock: everybody has at least so many percent of HP and MP afterwards.
	"rest": ["percent?"], "tea": ["hp"], "respawn": [],
	"shop": ["shop"], "inn": ["settlement"], "save": [],
	"call": ["event"],
}
## Steps that may run beside the next one, when `with` is written before them.
const BESIDE: PackedStringArray = ["walk", "act", "vault", "emote", "camera", "camera_home", "fade", "shake",
		"drain", "night", "dusk", "heal_land", "effect"]
## With `here` before it a step is only taken while that person is with the party: `here say corin wink ...`.
const PREFIXES: PackedStringArray = ["with", "here"]
const EMOTES: PackedStringArray = ["surprise", "question", "dots", "heart", "sweat", "note", "anger", "sleep"]


## A step without the words before it.
static func bare(step: PackedStringArray) -> PackedStringArray:
	return step.slice(1) if PREFIXES.has(step[0]) else step
