class_name QuietPeople
extends RefCounted
## Who the Static Quiets while the place they live in is drained. The settlement documents say that
## half of Lantern Cove and two farmhands of Windmill Rise are, and whose lines sound that way. In
## Brass Quay it is the whole Dyers' street, and at the worst hour nearly everybody at the docks and
## on the plaza. Whoever has a name there keeps arguing. In Fernhollow it is six neighbors on their porches.
## In Kingsreach it is the guards on the stairs, who were told to stand still anyway.

## Island, or map, to those who are Quieted there. Unnamed villagers are named by their looks.
const IDS: Dictionary[String, PackedStringArray] = {
	"verbena_cay": ["gran_odile", "npc_old_siro", "npc_benno", "npc_philippa", "npc_ines_and_cal", "villager_a", "villager_b"],
	"port_brass": ["odalys", "villager_a", "villager_b", "villager_c", "villager_d", "villager_e", "villager_f", "villager_h"],
	"mistwood_isle": ["villager_i", "villager_j", "villager_k", "villager_l", "villager_m"],
	"crownhaven_atoll": ["villager_n", "villager_q"],
}
## The King and the Queen of Crownhaven take turns, an hour on and an hour off: who, and when.
const BY_TURNS: Dictionary[String, String] = {
	"king_alaric": "dial:royal_hour=1",
	"queen_seraphine": "dial:royal_hour=0",
}


static func has(map: String, id: String) -> bool:
	if BY_TURNS.has(CastArt.kind_of(id)):
		return Conditions.met(BY_TURNS[CastArt.kind_of(id)])
	return IDS.get(Content.map(map).island, PackedStringArray()).has(CastArt.kind_of(id))
