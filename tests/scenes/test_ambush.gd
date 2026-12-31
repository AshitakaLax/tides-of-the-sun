extends ScreenTest
## In some wild places something jumps out after a while.


func test_somebody_who_waits_long_enough_is_attacked() -> void:
	var world := await _on_the_hill()
	var ambush := Ambush.new()
	for luck: int in 20:
		var waited := 0.0
		while ambush.wait(world.map, world.leader().cell(), 1.0) == "":
			waited += 1.0
			if waited > 1000.0:
				break
		check(waited >= Ambush.SOONEST - 1.0 and waited <= Ambush.LATEST + 1.0, "after %d seconds" % waited)


func test_the_clock_runs_on_the_map_and_opens_a_battle() -> void:
	var world := await _on_the_hill()
	world.strategy = func(battle: Battle, who: Fighter) -> BattleCommand: return SimpleStrategy.choose(battle, who)
	world._ambush._left = 0.3
	await _until(func() -> bool: return world.is_busy())
	await _until(func() -> bool: return world.overlay.get_child_count() == 1)
	check(world.overlay.get_child(0) is BattleScreen, "something jumped out while Ellie stood there")
	check(world._ambush._left >= Ambush.SOONEST - 1.0, "and the next one takes its time")


func test_menus_and_quiet_places_are_safe() -> void:
	var world := await _on_the_hill()
	world._ambush._left = 0.3
	await _press("menu")
	await tree.create_timer(0.6).timeout
	check(world.overlay.get_child(0) is MenuScreen, "nobody attacks while the menu is open")
	world.overlay.get_child(0).free()
	world.set_map("map_lantern_cove", (_spawn("map_lantern_cove")))
	var ambush := Ambush.new()
	equal(ambush.wait(world.map, world.leader().cell(), 10000.0), "", "nor in the village")


func test_a_tired_party_is_left_alone() -> void:
	var world := await _on_the_hill()
	var ambush := Ambush.new()
	for one: PartyMember in GameSession.party.members:
		one.hp = 1
	equal(ambush.wait(world.map, world.leader().cell(), 10000.0), "", "nobody attacks whoever can hardly stand")
	GameSession.party.restore()
	check(ambush.wait(world.map, world.leader().cell(), 1.0) != "", "but they have not forgotten")


func test_half_a_party_is_left_alone() -> void:
	var world := await _on_the_hill()
	var ambush := Ambush.new()
	GameSession.away = {"map": "map_beaker_inn"}
	equal(ambush.wait(world.map, world.leader().cell(), 10000.0), "", "nobody attacks somebody who walks alone")
	GameSession.away.clear()


func test_friends_do_not_attack() -> void:
	var world := await _on_the_hill()
	world.set_map("map_cloud_stair", _spawn("map_cloud_stair"))
	var cell := (world.map.things.filter(func(one: MapThing) -> bool: return one.kind == "ambush")[0] as MapThing).area.get_center()
	equal(Ambush.lurking(world.map, cell), PackedStringArray(["enc_mw_06"]), "strangers do")
	var group := world.map.things.filter(func(one: MapThing) -> bool: return one.kind == "fight")[0] as MapThing
	GameSession.used["friend_" + GameMap.fight_name(group)] = true
	equal(Ambush.lurking(world.map, cell), PackedStringArray(), "Kate's friends keep the others away")


func _on_the_hill() -> WorldScreen:
	var world := await _world()
	world.set_map("map_verbena_hill_road", _spawn("map_verbena_hill_road"))
	world.gather(GameMap.point_of(Vector2i(4, 25)), "down")
	return world


func _spawn(map: String) -> String:
	var scene := (load("res://scenes/maps/%s.tscn" % map) as PackedScene).instantiate()
	var found := scene.get_node("Stands").get_children().filter(func(one: Node) -> bool: return one.get("kind") == "spawn")[0] as MapThing
	var name := found.id
	scene.free()
	return name
