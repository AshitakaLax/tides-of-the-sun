extends TestCase

func test_dev() -> void:
	for slot: String in ["slot_2", "slot_3"]:
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_3"
		check(GameSession.load_save(slot), slot)
		GameSession.save_dir = "user://m4"
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		var all := slot == "slot_3"
		if all:
			player.larder["it_mango"] = 10
		var route := CrownhavenRoute.new(self, player, all)
		await route.to_the_throne()
		await route.to_the_study()
		await route.down_the_vault()
		await route.to_the_tide_well()
		if all:
			await route.lost_shanty()
			await route.rogue_blueprint()
			await route.old_friends()
			await route.tangled_aqueduct()
		await route.to_bed()
		if not all:
			await player.use("npc_dean_abernathy-2")
			equal(GameSession.save("slot_1"), OK, "night")
			DirAccess.copy_absolute("user://m4/slot_1.json", "user://m4/night.json")
		await route.through_the_night()
		equal(GameSession.save(slot), OK, slot)
		equal(player.problems, PackedStringArray(), slot)
		player.queue_free()
		await tree.process_frame
		GameSession.save_dir = was
