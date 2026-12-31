extends TestCase

func test_dev() -> void:
	for slot: String in (["slot_2"] if not OS.get_cmdline_user_args().has("--all") else ["slot_3"]):
		var was := GameSession.save_dir
		GameSession.save_dir = "res://tests/saves/milestone_3"
		check(GameSession.load_save(slot), slot)
		GameSession.save_dir = was
		var player := show(ScriptedPlayer.new()) as ScriptedPlayer
		await player.begin()
		if slot == "slot_3":
			player.larder["it_mango"] = 10
		await CrownhavenRoute.new(self, player, slot == "slot_3").play()
		equal(player.problems, PackedStringArray(), slot)
		print("HOPE ", GameSession.hope(), " marks ", GameSession.bag.marks, " fights ", player.fights)
