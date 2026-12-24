extends TestCase
## Compares data/ with the design documents, read again here without the converter.

const ISLANDS := "story/islands"
const VILLAGES := "story/islands/villages"
const REGISTRY := "story/characters/01_ability_and_gear_registry.md"
const PROGRESSION := "story/islands/progression.md"


func test_enemies() -> void:
	var rows := _rows(ISLANDS, ["id", "max_hp", "xp"])
	equal(rows.size(), 41, "enemies in the island documents")
	for row: Dictionary in rows:
		var enemy := Content.enemy(row["id"])
		for column: String in ["level", "max_hp", "strength", "magic", "defense", "resistance", "speed", "xp", "marks"]:
			equal(enemy.get(column), int(row[column]), "%s %s" % [enemy.id, column])
		equal(enemy.attack_element, row["attack element"], enemy.id + " attack element")
		check(row["weak to"].contains("each phase") or row["weak to"] == _list(enemy.weak_to), enemy.id + " weakness")
		check(row["resists"].contains("each phase") or row["resists"] == _list(enemy.resists), enemy.id + " resistance")
		_drop(enemy, row["drops"])


func test_encounters_and_level_curve() -> void:
	var rows := _rows(ISLANDS, ["enc_id", "times placed"])
	equal(rows.size(), Content.ids("encounters").size(), "encounters")
	var placed: Dictionary[String, int] = {}
	for row: Dictionary in rows:
		var encounter := Content.encounter(row["enc_id"])
		equal(encounter.times_placed, int(row["times placed"]), encounter.id + " times placed")
		var parts := PackedStringArray()
		for group: EnemyGroup in encounter.groups:
			parts.append("%s x%d" % [group.enemy, group.count])
		equal(", ".join(parts), row["enemies"], encounter.id + " enemies")
		var island := Content.island(Content.map(encounter.map).island).display_name
		placed[island] = placed.get(island, 0) + encounter.times_placed
	for row: Dictionary in DesignDoc.new(PROGRESSION).rows(["island", "battles placed"]):
		equal(placed[row["island"]], int(row["battles placed"]), row["island"] + " battles")


func test_items_and_shared_gear() -> void:
	var doc := DesignDoc.new(PROGRESSION)
	var items := doc.rows(["item_id", "effect", "price"])
	equal(items.size(), Content.ids("items").size(), "consumables")
	for row: Dictionary in items:
		var item := Content.item(row["item_id"])
		equal(item.price, _price(row["price"]), item.id + " price")
		var numbers := _numbers(row["effect"])
		var ours := maxi(maxi(item.heal_hp, item.heal_mp), maxi(item.revive_percent, item.ward_percent))
		equal(ours, numbers[0] if not numbers.is_empty() else 0, item.id + " amount")
	for row: Dictionary in doc.rows(["gear_id", "bonus", "price"]):
		var gear := Content.gear(row["gear_id"])
		equal(gear.price, _price(row["price"]), gear.id + " price")
		equal([gear.slot, gear.tag], [row["slot"], row["tag"]], gear.id + " slot and tag")
		_bonus(gear, row["bonus"])


func test_personal_gear() -> void:
	var rows := DesignDoc.new(REGISTRY).rows(["Character", "Bonus"])
	check(rows.size() > 30, "personal gear rows")
	for row: Dictionary in rows:
		var gear := Content.gear(row["id"])
		equal([gear.slot, gear.tag, gear.wearers[0]], [row["Slot"], row["Tag"], row["Character"]], gear.id)
		_bonus(gear, row["Bonus"])


func test_abilities() -> void:
	var rows := DesignDoc.new(REGISTRY).rows(["id", "Learn", "MP", "Power"])
	equal(rows.size(), Content.ids("abilities").size(), "abilities")
	for row: Dictionary in rows:
		var ability := Content.ability(row["id"])
		equal([ability.mp, ability.power], [int(row["MP"]), int(row["Power"])], ability.id + " cost and power")
		equal([ability.target, ability.element, ability.kind], [row["Target"], row["Element"], row["Kind"]], ability.id)
		if ability.learn_level > 0:
			equal("level %d" % ability.learn_level, row["Learn"], ability.id + " learned at")
	for row: Dictionary in DesignDoc.new(REGISTRY).rows(["id", "Partners", "Power"]):
		var sync := Content.sea_sync(row["id"])
		equal(sync.power, int(row["Power"]), sync.id + " power")
		equal(_list(sync.partners), row["Partners"], sync.id + " partners")


func test_character_stats() -> void:
	for id: String in Content.ids("characters"):
		var who := Content.character(id)
		if who.kind == "boss":
			continue
		var text := FileAccess.get_file_as_string("res://" + who.source)
		var block := text.substr(text.find("base_stats:"))
		var growth_at := block.find("growth_per_level:")
		for stat: String in StatBlock.NAMES:
			near(who.base_stats.value(stat), _yaml_number(block.left(growth_at), stat), "%s base %s" % [id, stat])
			near(who.growth.value(stat), _yaml_number(block.substr(growth_at), stat), "%s growth %s" % [id, stat])


func test_maps_and_chests() -> void:
	var rows := _rows(ISLANDS, ["map_id", "size in tiles"]) + _rows(VILLAGES, ["map_id", "size in tiles"])
	equal(rows.size() + 6, Content.ids("maps").size(), "maps, with four treasure cays and two aboard the ship")
	for row: Dictionary in rows:
		var map := Content.map(row["map_id"])
		equal("%dx%d" % [map.width, map.height], row["size in tiles"], map.id + " size")
	var chests := _rows(ISLANDS, ["chest_id", "contents"]) + _rows(VILLAGES, ["chest_id", "contents"])
	equal(chests.size() + 4, Content.ids("chests").size(), "chests, with four treasure cays")
	for row: Dictionary in chests:
		var chest := Content.chest(row["chest_id"])
		var text := chest.item
		if chest.marks > 0:
			text = "%d mark%s" % [chest.marks, "" if chest.marks == 1 else "s"]
		elif chest.count > 1 or row["contents"].ends_with(" x1"):
			text += " x%d" % chest.count
		equal(text if text != "" else "nothing", row["contents"], chest.id)


func test_shops_and_quests() -> void:
	var count := 0
	for file: String in DesignDoc.files(VILLAGES):
		var settlement := file.get_file().trim_suffix(".md")
		for row: Dictionary in DesignDoc.new(file).rows(["item_id", "price", "from"]):
			count += 1
			var found := false
			for id: String in Content.ids("shops"):
				if Content.shop(id).settlement == settlement:
					for entry: ShopEntry in Content.shop(id).stock:
						found = found or (entry.item == row["item_id"] and entry.price == int(row["price"]))
			check(found, "%s sells %s for %s" % [settlement, row["item_id"], row["price"]])
	check(count > 60, "shop rows were read")
	for row: Dictionary in DesignDoc.new(PROGRESSION).rows(["quest_id", "hope"]):
		var quest := Content.quest(row["quest_id"])
		equal(quest.hope, int(row["hope"]), quest.id + " hope")
		if quest.reward_marks > 0:
			check(row["reward"].contains("%d marks" % quest.reward_marks), quest.id + " marks")


func test_marks_table() -> void:
	var earned: Dictionary[String, int] = {}
	for id: String in Content.ids("encounters"):
		var encounter := Content.encounter(id)
		for group: EnemyGroup in encounter.groups:
			var island := Content.map(encounter.map).island
			earned[island] = earned.get(island, 0) \
					+ Content.enemy(group.enemy).marks * group.count * encounter.times_placed
	for id: String in Content.ids("enemies"):
		var enemy := Content.enemy(id)
		if enemy.role == "boss" and enemy.island != "":
			earned[enemy.island] += enemy.marks
	for id: String in Content.ids("chests"):
		var chest := Content.chest(id)
		# The table leaves out Eudora's emergency fund, which is one mark, and the cays.
		if Content.map(chest.map).island != "" and id != "ch_ll_02":
			earned[Content.map(chest.map).island] += chest.marks
	var rows := DesignDoc.new(PROGRESSION).rows(["island", "marks from battles, bosses and chests"])
	equal(rows.size(), 7, "rows")
	for i: int in rows.size():
		equal(earned[Content.ids("islands")[i]], int(rows[i]["marks from battles, bosses and chests"]), rows[i]["island"])


func _rows(dir: String, columns: PackedStringArray) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for file: String in DesignDoc.files(dir):
		if file != PROGRESSION:
			out.append_array(DesignDoc.new(file).rows(columns))
	return out


## A cell such as "it_mango 15%" or "it_storm_broth x2, 100% once".
func _drop(enemy: EnemyDef, cell: String) -> void:
	var found := RegEx.create_from_string("^(it_\\w+)(?: x(\\d+))?,? (\\d+)%( once)?$").search(cell)
	check(found != null, "%s: cannot read the drop '%s'" % [enemy.id, cell])
	if found:
		equal(enemy.drop_item, found.get_string(1), enemy.id + " drop")
		equal(enemy.drop_count, maxi(1, int(found.get_string(2))), enemy.id + " drop count")
		equal(enemy.drop_percent, int(found.get_string(3)), enemy.id + " drop chance")
		equal(enemy.drop_once, found.get_string(4) != "", enemy.id + " drops once")


func _bonus(gear: GearDef, text: String) -> void:
	for part: String in text.split(", "):
		var amount := int(part.get_slice(" ", part.get_slice_count(" ") - 1))
		if part.begins_with("all stats"):
			for stat: String in StatBlock.NAMES:
				near(gear.bonus.value(stat), amount, gear.id + " " + stat)
		elif part.contains(" damage "):
			equal(gear.resist[part.get_slice(" ", 0)], absi(amount), gear.id + " resistance")
		elif part.begins_with("immune to "):
			equal(_list(gear.immune), part.trim_prefix("immune to "), gear.id + " immunity")
		else:
			near(gear.bonus.value(part.get_slice(" ", 0)), amount, "%s %s" % [gear.id, part])


func _yaml_number(block: String, key: String) -> float:
	var found := RegEx.create_from_string("\\b%s: *([0-9.]+)" % key).search(block)
	check(found != null, "no %s in the document" % key)
	return float(found.get_string(1)) if found else -1.0


func _numbers(text: String) -> PackedInt32Array:
	var out := PackedInt32Array()
	for found: RegExMatch in RegEx.create_from_string("\\d+").search_all(text):
		out.append(int(found.get_string()))
	return out


func _price(text: String) -> int:
	return 0 if text == "not sold" else int(text)


func _list(list: PackedStringArray) -> String:
	return "none" if list.is_empty() else ", ".join(list)
