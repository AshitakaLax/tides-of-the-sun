class_name QuietPeople
extends RefCounted
## Who the Static Quiets while the place they live in is drained. The settlement documents say that
## half of Lantern Cove and two farmhands of Windmill Rise are, and whose lines sound that way. In
## Brass Quay it is the whole Dyers' street, and at the worst hour nearly everybody at the docks and
## on the plaza. Whoever has a name there keeps arguing. In Fernhollow it is six neighbors on their porches.

## Island, or map, to those who are Quieted there. Unnamed villagers are named by their looks.
const IDS: Dictionary[String, PackedStringArray] = {
	"verbena_cay": ["gran_odile", "npc_old_siro", "npc_benno", "npc_philippa", "npc_ines_and_cal", "villager_a", "villager_b"],
	"port_brass": ["odalys", "villager_a", "villager_b", "villager_c", "villager_d", "villager_e", "villager_f", "villager_h"],
	"mistwood_isle": ["villager_i", "villager_j", "villager_k", "villager_l", "villager_m"],
}


static func has(map: String, id: String) -> bool:
	return IDS.get(Content.map(map).island, PackedStringArray()).has(CastArt.kind_of(id))
