class_name Battle
extends RefCounted
## The rules of a battle, without any picture. The screen calls `tick` with the time that has
## passed, asks `chooser` whose command it needs, and shows the events it gets back.
##
## Nothing outside changes before `finish`, so a lost battle can simply be made again.

var party: Array[Fighter] = []
var enemies: Array[Fighter] = []
## Item id to how many are left. The bag itself is only changed by `finish`.
var items: Dictionary[String, int] = {}
var marks: int = 0
## Wait mode: time stands still while the player chooses.
var wait: bool = true
## The first battle cannot be lost: nobody in the party drops below 1 HP.
var safe: bool = false
## won, lost, escaped, or empty while the battle goes on.
var result: String = ""
var rng := RandomNumberGenerator.new()

var _bag: Bag
var _boss: BossScript
var _choosing: Array[Fighter] = []
var _queue: Array[BattleCommand] = []


static func create(members: Array[PartyMember], groups: Array[EnemyGroup], bag: Bag, has_flag: Callable,
		rng_seed: int) -> Battle:
	var battle := Battle.new()
	battle.rng.seed = rng_seed
	battle._bag = bag
	battle.items = bag.items.duplicate()
	battle.marks = bag.marks
	for member: PartyMember in members:
		battle.party.append(Fighter.from_member(member, has_flag))
	for group: EnemyGroup in groups:
		for i: int in group.count:
			battle.enemies.append(Fighter.from_enemy(Content.enemy(group.enemy), group.level))
	for one: Fighter in battle.enemies:
		if one.is_boss:
			battle._boss = BossScript.of(one)
	if battle._boss != null:
		battle._boss.start(battle)
	# Everyone starts a little apart, so that turns do not all come at once.
	for one: Fighter in battle.everyone():
		one.atb = battle.rng.randf_range(0.0, 40.0)
	return battle


func everyone() -> Array[Fighter]:
	return party + enemies


func standing(side: Array[Fighter]) -> Array[Fighter]:
	return side.filter(func(one: Fighter) -> bool: return not one.is_down())


func side_of(who: Fighter) -> Array[Fighter]:
	return enemies if who.is_enemy else party


## Whom the boss is about to hit, or null.
func boss_aim() -> Fighter:
	return _boss.aimed_at if _boss != null and _boss.shows_aim() else null


func boss_look() -> int:
	return _boss.look() if _boss != null else 0


func pick(from: Array[Fighter]) -> Fighter:
	return from[rng.randi_range(0, from.size() - 1)]


## The party member whose command is needed now, or null.
func chooser() -> Fighter:
	return _choosing[0] if not _choosing.is_empty() else null


## Lets time pass. Returns what happened, at most one action at a time.
func tick(delta: float) -> Array[BattleEvent]:
	var events: Array[BattleEvent] = []
	if result != "" or (wait and chooser() != null):
		return events
	if not _queue.is_empty():
		_queue[0].delay -= delta
		if _queue[0].delay <= 0.0:
			_resolve(_queue.pop_front(), events)
			return events
	for one: Fighter in everyone():
		if one.is_down() or _is_busy(one):
			continue
		one.atb += Balance.atb_gain(one.speed(), delta)
		if one.atb >= Balance.ATB_FULL:
			one.atb = Balance.ATB_FULL
			_begin_turn(one, events)
	_check_end(events)
	return events


## Everything this fighter could aim the command at.
func choices(who: Fighter, target_kind: String, revives: bool = false) -> Array[Fighter]:
	match target_kind:
		"self":
			return [who]
		"one_enemy", "all_enemies", "random_enemies":
			return standing(party if who.is_enemy else enemies)
		"one_ally" when revives:
			return side_of(who).filter(func(one: Fighter) -> bool: return one.is_down())
	return standing(side_of(who))


## Why a command cannot be given, or an empty text when it can.
func problem_with(command: BattleCommand) -> String:
	var who := command.who
	if result != "" or not _choosing.has(who):
		return "not_ready"
	var target_kind := "one_enemy"
	var revives := false
	match command.kind:
		"attack":
			pass
		"defend":
			return ""
		"ability":
			var ability := Content.ability(command.id) if Content.has("abilities", command.id) else null
			if ability == null or not who.abilities.has(command.id) or ["passive", "field"].has(ability.learn_type):
				return "unknown"
			if who.has_status("bound"):
				return "bound"
			if who.mp < ability.mp:
				return "no_mp"
			target_kind = ability.target
		"item":
			if items.get(command.id, 0) < 1:
				return "no_item"
			var item := Content.item(command.id)
			if item.escape:
				return "boss" if enemies.any(func(one: Fighter) -> bool: return one.is_boss) else ""
			target_kind = item.target
			revives = item.revive_percent > 0
		_:
			return "unknown"
	if not target_kind.begins_with("one_"):
		return ""
	if command.targets.size() != 1 or not choices(who, target_kind, revives).has(command.targets[0]):
		return "bad_target"
	return ""


## Gives a command to the member who is choosing. Returns false when it is not allowed.
func give(command: BattleCommand) -> bool:
	if problem_with(command) != "":
		return false
	_choosing.erase(command.who)
	if command.kind == "ability" and AbilityEffects.of(command.id).get("first", false):
		_queue.push_front(command)
	else:
		_queue.append(command)
	return true


## Hands the outcome over: HP, MP, items, XP, marks and drops. Call it once, after winning or
## escaping. Returns {"xp", "marks", "drops", "leveled"}.
func finish(whole_party: Party, once_done: Callable = func(_id: String) -> bool: return false) -> Dictionary:
	assert(result == "won" or result == "escaped", "A lost battle changes nothing")
	for one: Fighter in party:
		# Whoever fell gets up again when the danger is over.
		one.member.hp = maxi(1, one.hp)
		one.member.mp = one.mp
	for id: String in _bag.items.keys():
		var gone: int = _bag.count_of(id) - items.get(id, 0)
		if gone > 0:
			_bag.remove(id, gone)
	_bag.marks = marks
	var out := {"xp": 0, "marks": 0, "drops": {} as Dictionary[String, int], "leveled": PackedStringArray()}
	if result == "escaped":
		return out
	for one: Fighter in enemies:
		out["xp"] += one.enemy.xp
		out["marks"] += one.enemy.marks
		var gets := rng.randi_range(1, 100) <= one.enemy.drop_percent
		if one.enemy.drop_item != "" and gets and not (one.enemy.drop_once and once_done.call(one.id)):
			out["drops"][one.enemy.drop_item] = out["drops"].get(one.enemy.drop_item, 0) + maxi(1, one.enemy.drop_count)
	_bag.earn(out["marks"])
	for id: String in out["drops"]:
		_bag.add(id, out["drops"][id])
	out["leveled"] = whole_party.gain_xp(out["xp"])
	return out


# --- Turns ---------------------------------------------------------------------------------


func _is_busy(who: Fighter) -> bool:
	return _choosing.has(who) or _queue.any(func(command: BattleCommand) -> bool: return command.who == who)


func _begin_turn(who: Fighter, events: Array[BattleEvent]) -> void:
	who.defending = false
	who.bracing = 0
	who.covered_this_round = false
	if who.has_status("regen"):
		_heal(who, who, maxi(1, who.stats["max_hp"] * Balance.REGEN_PERCENT / 100), events, "regen")
	if who.mp_regen > 0 and who.mp < who.stats["max_mp"]:
		who.mp = mini(who.mp + maxi(1, who.stats["max_mp"] * who.mp_regen / 100), who.stats["max_mp"])
	for status: String in ["stun", "sleep"]:
		if who.has_status(status):
			events.append(BattleEvent.make("skip", who, who, 0, status))
			_end_turn(who, events)
			return
	if who.is_enemy:
		var command := _boss.choose(self, who) if who.is_boss and _boss != null else EnemyMoves.choose(self, who)
		command.delay = Balance.ENEMY_WINDUP
		_queue.append(command)
	else:
		_choosing.append(who)


func _end_turn(who: Fighter, events: Array[BattleEvent]) -> void:
	who.atb = 0.0
	who.turns_taken += 1
	for status: String in who.statuses.keys():
		who.statuses[status] -= 1
		if who.statuses[status] <= 0:
			who.statuses.erase(status)
			events.append(BattleEvent.make("cured", who, who, 0, status))


func _resolve(command: BattleCommand, events: Array[BattleEvent]) -> void:
	var who := command.who
	if who.is_down():
		return
	var act := BattleEvent.make("act", who, command.targets[0] if not command.targets.is_empty() else null, 0, command.id)
	act.note = command.kind
	events.append(act)
	match command.kind:
		"attack":
			for target: Fighter in _aim(who, command.targets, "one_enemy"):
				_strike(who, target, _attack_stat(who), command.power, who.attack_element, events)
		"defend":
			who.defending = true
		"ability":
			_use_ability(who, Content.ability(command.id), command.targets, events)
		"item":
			_use_item(who, Content.item(command.id), command.targets, events)
		"move":
			_use_move(who, EnemyMoves.TABLE[command.id], command.targets, events)
		"boss":
			_boss.act(self, command, events)
	if result == "":
		_end_turn(who, events)
	_check_end(events)


## The chosen targets, or another one when the first has fallen in the meantime.
func _aim(who: Fighter, chosen: Array[Fighter], target_kind: String) -> Array[Fighter]:
	var possible := choices(who, target_kind)
	if possible.is_empty():
		return []
	if target_kind.begins_with("all_"):
		return possible
	var still_there := chosen.filter(func(one: Fighter) -> bool: return possible.has(one))
	if still_there.is_empty() and target_kind == "one_enemy":
		still_there = [pick(possible)] as Array[Fighter]
	return still_there


func _check_end(events: Array[BattleEvent]) -> void:
	if result != "":
		return
	if standing(enemies).is_empty():
		result = "won"
		for one: Fighter in enemies:
			marks += one.stolen
			one.stolen = 0
	elif standing(party).is_empty():
		result = "lost"
	if result != "":
		events.append(BattleEvent.make(result, null))


# --- What actions do -----------------------------------------------------------------------


func _use_ability(who: Fighter, ability: AbilityDef, chosen: Array[Fighter], events: Array[BattleEvent]) -> void:
	who.mp -= ability.mp
	var effect := AbilityEffects.of(ability.id)
	if effect.has("brace"):
		who.bracing = effect["brace"]
	var targets := _aim(who, chosen, ability.target)
	if targets.is_empty():
		events.append(BattleEvent.make("no_effect", who, null, 0, ability.id))
	for target: Fighter in targets:
		var landed := true
		match ability.kind:
			"physical", "magic":
				var stat_name := "strength" if ability.kind == "physical" else "magic"
				var power := ability.power
				if target.has_status(effect.get("double_on", "")):
					power *= 2
				landed = _strike(who, target, stat_name, power, ability.element, events)
			"heal":
				var amount := Balance.healing(who.stats["magic"], ability.power)
				_heal(who, target, roundi(amount * (100 + who.healing_bonus) / 100.0), events, ability.id)
		if effect.has("shield"):
			target.shield = maxi(target.shield, roundi(who.stats["magic"] * float(effect["shield"])))
			events.append(BattleEvent.make("shield", who, target, target.shield, ability.id))
		if landed and effect.has("status"):
			_give_status(who, target, effect, events)


func _use_item(who: Fighter, item: ItemDef, chosen: Array[Fighter], events: Array[BattleEvent]) -> void:
	if item.escape:
		items[item.id] -= 1
		result = "escaped"
		events.append(BattleEvent.make("escaped", who))
		return
	var targets := chosen if item.target.begins_with("one_") else standing(side_of(who))
	var helped := targets.filter(func(one: Fighter) -> bool: return one.is_down() == (item.revive_percent > 0))
	if helped.is_empty():
		events.append(BattleEvent.make("no_effect", who, null, 0, item.id))
		return
	items[item.id] -= 1
	for target: Fighter in helped:
		if item.revive_percent > 0:
			target.hp = maxi(1, target.stats["max_hp"] * item.revive_percent / 100)
			target.atb = 0.0
			events.append(BattleEvent.make("revive", who, target, target.hp, item.id))
		if item.heal_hp > 0 or item.full_restore:
			_heal(who, target, target.stats["max_hp"] if item.full_restore else item.heal_hp, events, item.id)
		if item.heal_mp > 0 or item.full_restore:
			var before := target.mp
			target.mp = target.stats["max_mp"] if item.full_restore else mini(target.mp + item.heal_mp, target.stats["max_mp"])
			events.append(BattleEvent.make("mp", who, target, target.mp - before, item.id))
		for status: String in item.cures:
			if target.statuses.erase(status):
				events.append(BattleEvent.make("cured", who, target, 0, status))


func _use_move(who: Fighter, move: Dictionary, chosen: Array[Fighter], events: Array[BattleEvent]) -> void:
	for target: Fighter in _aim(who, chosen, "one_enemy"):
		var landed := true
		if move["power"] > 0:
			landed = _strike(who, target, _attack_stat(who), move["power"], who.attack_element, events)
		if landed and move.has("status"):
			_give_status(who, target, move, events)
		if move.has("steal"):
			var taken := mini(marks, move["steal"])
			marks -= taken
			who.stolen += taken
			events.append(BattleEvent.make("steal", who, target, taken))


## A blow that a boss script decided on.
func strike_for_boss(who: Fighter, chosen: Array[Fighter], power: int, target_kind: String,
		events: Array[BattleEvent]) -> void:
	for target: Fighter in _aim(who, chosen, target_kind):
		_strike(who, target, "strength", power, who.attack_element, events)


func _attack_stat(who: Fighter) -> String:
	return "magic" if who.is_enemy and who.enemy.role == "caster" else "strength"


## One blow. Returns false when it misses.
func _strike(who: Fighter, target: Fighter, stat_name: String, power: int, element: String,
		events: Array[BattleEvent]) -> bool:
	target = _covered(who, target, events)
	if stat_name == "strength":
		var miss := target.evasion + (Balance.BLIND_MISS_PERCENT if who.has_status("blind") else 0)
		if not target.has_status("sleep") and rng.randi_range(1, 100) <= miss:
			events.append(BattleEvent.make("miss", who, target))
			return false
	var guard_stat := "defense" if stat_name == "strength" else "resistance"
	var damage := float(Balance.damage(who.stats[stat_name], power, target.guard(guard_stat)))
	var note := ""
	if target.weak_to.has(element):
		damage *= Balance.WEAK
		note = "weak"
	elif target.resists.has(element):
		damage *= Balance.RESISTED
		note = "resisted"
	damage *= rng.randf_range(1.0 - Balance.SPREAD, 1.0 + Balance.SPREAD)
	damage *= 1.0 - target.wards.get(element, 0) / 100.0
	if target.defending:
		damage *= Balance.DEFENDING
	for ability: String in target.abilities:
		damage *= AbilityEffects.of(ability).get("damage_taken", 1.0) as float
	if stat_name == "strength":
		for ally: Fighter in standing(side_of(target)):
			damage *= 1.0 - ally.bracing / 100.0
	if target.is_boss and _boss != null:
		damage *= _boss.damage_taken(target)
	_hurt(who, target, maxi(1, roundi(damage)), note, events)
	return true


func _hurt(who: Fighter, target: Fighter, amount: int, note: String, events: Array[BattleEvent]) -> void:
	var soaked := mini(target.shield, amount)
	target.shield -= soaked
	target.hp = maxi(1 if safe and not target.is_enemy else 0, target.hp - (amount - soaked))
	var event := BattleEvent.make("damage", who, target, amount - soaked)
	event.note = note if soaked == 0 or amount > soaked else "shielded"
	events.append(event)
	if target.statuses.erase("sleep"):
		events.append(BattleEvent.make("cured", who, target, 0, "sleep"))
	if target.is_down():
		target.statuses.clear()
		target.shield = 0
		target.atb = 0.0
		target.bracing = 0
		_choosing.erase(target)
		_queue = _queue.filter(func(command: BattleCommand) -> bool: return command.who != target)
		events.append(BattleEvent.make("fall", who, target))
	elif target.is_boss and _boss != null:
		_boss.after_hit(self, target, events)


## Guardian's Cover: once per round, Caelen takes a blow meant for a badly hurt friend.
func _covered(who: Fighter, target: Fighter, events: Array[BattleEvent]) -> Fighter:
	if target.is_enemy == who.is_enemy or target.hp_percent() >= 30.0:
		return target
	for ally: Fighter in standing(side_of(target)):
		if (ally != target and ally.abilities.has("guardians_cover") and not ally.covered_this_round
				and not ally.has_status("stun") and not ally.has_status("sleep")):
			ally.covered_this_round = true
			events.append(BattleEvent.make("cover", ally, target))
			return ally
	return target


func _heal(who: Fighter, target: Fighter, amount: int, events: Array[BattleEvent], from: String) -> void:
	var gained := mini(amount, target.stats["max_hp"] - target.hp)
	target.hp += gained
	events.append(BattleEvent.make("heal", who, target, gained, from))


func _give_status(who: Fighter, target: Fighter, effect: Dictionary, events: Array[BattleEvent]) -> void:
	var status: String = effect["status"]
	if target.is_down() or target.immune.has(status):
		return
	var chance := float(effect.get("chance", 100))
	if target.is_boss and ["stun", "sleep", "slow", "blind"].has(status):
		chance *= Balance.BOSS_STATUS_CHANCE
	if rng.randf_range(0.0, 100.0) >= chance:
		return
	# The turn in which a fighter gives itself something does not count.
	var turns: int = effect.get("turns", Balance.STATUS_TURNS)
	target.statuses[status] = maxi(target.statuses.get(status, 0), turns + (1 if target == who else 0))
	events.append(BattleEvent.make("status", who, target, turns, status))
	if target.is_boss and _boss != null:
		_boss.after_status(self, target, status, events)
