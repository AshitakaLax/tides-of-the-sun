class_name TeamsPage
extends MenuPage
## Who waits where, while the party is in two teams. Pressing the tab leads the other team.


func build() -> void:
	var there := Content.map(GameSession.away["map"] as String).display_name
	var leader := GameSession.party.others()[0].id
	for id: String in Party.LEADERS:
		if GameSession.party.others().any(func(one: PartyMember) -> bool: return one.id == id):
			leader = id
	add_child(label(tr("teams.switch").format({"name": CastArt.name_of(leader), "place": there}), DIM, true))
	var rows := scroller()
	add_team(self, rows, there, GameSession.party.others())
	add_team(self, rows, Content.map(GameSession.map).display_name, GameSession.party.active())


static func add_team(page: MenuPage, rows: VBoxContainer, title: String, team: Array[PartyMember]) -> void:
	rows.add_child(page.label(title, GOLD))
	for member: PartyMember in team:
		var row := HBoxContainer.new()
		var picture := TextureRect.new()
		picture.texture = face(member.id)
		picture.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
		picture.custom_minimum_size = Vector2(26, 24)
		row.add_child(picture)
		var name := page.label(CastArt.name_of(member.id))
		name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name)
		row.add_child(page.label(gauges(member), DIM))
		rows.add_child(row)
