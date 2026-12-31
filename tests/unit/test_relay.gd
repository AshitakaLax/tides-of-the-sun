extends BattleCase
## What came with Jen's relay and with scenes in which somebody walks alone: cores that lead, and teams that
## the player cannot leave.


func test_a_core_leads_only_with_the_relay() -> void:
	GameSession.new_game()
	GameSession.bag.add("core_verbena")
	GameSession.bag.add("core_crownhaven")
	equal(Relay.leading(), "", "without the relay each core is only light in a jar")
	GameSession.bag.add(Relay.ID)
	equal(Relay.leading(), "core_verbena", "the first one leads")
	Relay.lead_next()
	equal(Relay.leading(), "core_crownhaven", "then the next")
	Relay.lead_next()
	equal(Relay.leading(), "core_verbena", "and around again")
	for core: String in Relay.CORES:
		if core != "core_starlight":
			check(TranslationServer.translate("relay." + core) != "relay." + core, "the menu tells what %s does" % core)


func test_what_the_cores_give() -> void:
	var battle := _won_by("")
	var plain := battle.finish(Party.new())
	var tired := battle.party[0].member.hp
	battle = _won_by("core_verbena")
	battle.finish(Party.new())
	equal(battle.party[0].member.hp, tired + battle.party[0].stats["max_hp"] / 10, "Seedlight heals")
	battle = _won_by("core_port_brass")
	equal(battle.finish(Party.new())["marks"], plain["marks"] + plain["marks"] * 15 / 100, "Bellmetal pays")
	battle = _battle({"ellie": 18}, {"en_brass_sentry": 1})
	var before := battle.party[0].atb
	battle.led_by("core_crownhaven")
	equal(battle.party[0].atb, before + 25.0, "Tideglass hurries")
	var found := [0, 0]
	for run: int in 600:
		for i: int in 2:
			battle = _battle({"ellie": 18}, {"en_brass_sentry": 1}, run)
			battle.led_by(["", "core_mistwood"][i])
			battle.enemies[0].hp = 0
			battle.result = "won"
			found[i] += battle.finish(Party.new())["drops"].size()
	check(found[1] > found[0] + 30, "Amber finds more: %s" % [found])


func test_walking_alone() -> void:
	GameSession.new_game()
	for id: String in ["caelen", "corin", "jen"]:
		GameSession.party.join(id)
	var player := EventPlayer.new()
	player._go_on(PackedStringArray(["corin"]), "map_beaker_inn", "door")
	equal(GameSession.party.walkers().map(func(one: PartyMember) -> String: return one.id), ["corin"], "Corin is alone")
	check(GameSession.away["locked"], "and stays so")
	GameSession.save_dir = "user://test_saves"
	GameSession.save("slot_1")
	GameSession.new_game()
	check(GameSession.load_save("slot_1"), "in a save too")
	equal([GameSession.party.active().size(), GameSession.away["locked"]], [1, true], "alone and locked")
	GameSession.party.unite()
	equal(GameSession.party.members[0].id, "ellie", "until everybody is together again")
	player.free()


func _won_by(core: String) -> Battle:
	var battle := _battle({"ellie": 18}, {"en_brass_sentry": 2})
	battle.led_by(core)
	battle.party[0].hp = 20
	for one: Fighter in battle.enemies:
		one.hp = 0
	battle.result = "won"
	return battle
