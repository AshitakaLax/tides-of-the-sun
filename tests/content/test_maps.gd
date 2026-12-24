extends TestCase
## The world as a graph. The maps themselves are checked when their scenes are built.


func test_there_are_114_maps() -> void:
	equal(Content.ids("maps").size(), 114, "112 in the documents and two aboard the Windrunner")
	for id: String in Content.ids("maps"):
		var map := Content.map(id)
		check(map.width >= 10 and map.height >= 10, id + " has a size")
		check(not map.links.is_empty(), id + " leads somewhere")


func test_every_way_leads_back() -> void:
	for id: String in Content.ids("maps"):
		for link: MapLink in Content.map(id).links:
			if link.map == "world_chart":
				continue
			check(Content.has("maps", link.map), "%s leads to unknown %s" % [id, link.map])
			var back := Content.map(link.map).links.any(func(l: MapLink) -> bool: return l.map == id)
			check(back, "%s leads to %s, but not back" % [id, link.map])


func test_every_map_is_reached_from_its_island() -> void:
	for island: String in Content.ids("islands"):
		var all := PackedStringArray()
		for id: String in Content.ids("maps"):
			if Content.map(id).island == island:
				all.append(id)
		var seen: Dictionary[String, bool] = {all[0]: true}
		var queue: Array[String] = [all[0]]
		while not queue.is_empty():
			for link: MapLink in Content.map(queue.pop_back()).links:
				if link.map != "world_chart" and not seen.has(link.map):
					seen[link.map] = true
					queue.append(link.map)
		for id: String in all:
			check(seen.has(id), "%s cannot be reached on %s" % [id, island])
