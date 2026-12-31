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
## won, lost, escaped, or empty while the battle goes on. `over` when the story ends a battle that nobody could win.
var result: String = ""
var rng := RandomNumberGenerator.new()
## The last ability used by anyone but a parrot, for the parrots to repeat. An enemy move is written
## as its owner's id.
var last_move: String = ""
## Sea-Syncs that are open in this battle whatever the partners' level.
var offered: PackedStringArray = []

## The core that leads in Jen's relay, or nothing.
var lead_core: String = ""

var _bag: Bag
var _boss: BossScript
var _has_flag: Callable
var _choosing: Array[Fighter] = []
var _queue: Array[BattleCommand] = []
## Sea-Syncs that wait for a partner.
var _waiting: Array[BattleCommand] = []
## What happened between two ticks.
var _aside: Array[BattleEvent] = []


static func create(members: Array[PartyMember], groups: Array[EnemyGroup], bag: Bag, has_flag: Callable,
		rng_seed: int) -> Battle:
	var battle := Battle.new()
	battle.rng.seed = rng_seed
	battle._bag = bag
	battle.items = bag.items.duplicate()
	battle.marks = bag.marks
	battle._has_flag = has_flag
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
	battle._say_hello()
	# Everyone starts a little apart, so that turns do not all come at once.
	for one: Fighter in battle.everyone():
		one.atb = battle.rng.randf_range(0.0, 40.0)
	return battle


## Jen's relay: the core that leads helps the party.
func led_by(core: String) -> void:
	lead_core = core
	for one: Fighter in party:
		one.atb = minf(one.atb + Relay.HURRIES.get(core, 0), Balance.ATB_FULL - 1.0)


## Kate's Hi There!: now and then a normal enemy is too surprised to begin.
func _say_hello() -> void:
	var normal := enemies.filter(func(one: Fighter) -> bool: return not one.is_boss and not one.is_part)
	for one: Fighter in party:
		for ability: String in one.abilities:
			var chance: int = AbilityEffects.of(ability).get("greets", 0)
			if chance > 0 and not one.is_down() and not normal.is_empty() and rng.randi_range(1, 100) <= chance:
				pick(normal).greeted = true


func everyone() -> Array[Fighter]:
	return party + enemies


func standing(side: Array[Fighter]) -> Array[Fighter]:
	return side.filter(func(one: Fighter) -> bool: return not one.is_down())


func side_of(who: Fighter) -> Array[Fighter]:
	return enemies if who.is_enemy else party


## Whom the boss is about to hit, or null.
func boss_aim() -> Fighter:
	return _boss.aimed_at if _boss != null and _boss.shows_aim() else null


func lights_are_out() -> bool:
	return _boss != null and _boss.blinds() > 0


func boss_look() -> int:
	return _boss.look() if _boss != null else 0


func pick(from: Array[Fighter]) -> Fighter:
	return from[rng.randi_range(0, from.size() - 1)]


## Without the parts of a boss, unless nothing else is left.
func whole(from: Array[Fighter]) -> Array[Fighter]:
	var out := from.filter(func(one: Fighter) -> bool: return not one.is_part)
	return out if not out.is_empty() else from


## A number the boss counts down, or 0.
func boss_count() -> int:
	return _boss.count() if _boss != null else 0


func parts_behind() -> bool:
	return _boss != null and _boss.parts_behind()


func boss_spot(part: Fighter = null) -> Vector2:
	return Vector2.ZERO if _boss == null else _boss.own_spot() if part == null else _boss.spot_of(part)


## The story ends a battle that nobody could win.
func stop(events: Array[BattleEvent]) -> void:
	result = "over"
	events.append(BattleEvent.make("over", null))


## Takes the party's abilities and empties their bars.
func silence(who: Fighter, events: Array[BattleEvent]) -> void:
	for target: Fighter in standing(party):
		_give_status(who, target, AbilityEffects.of("null_decree"), events)
		drop_turn(target, events)


## Somebody joins while the battle goes on.
func join(member: PartyMember, events: Array[BattleEvent]) -> void:
	var one := Fighter.from_member(member, _has_flag)
	one.atb = Balance.ATB_FULL * 0.5
	party.append(one)
	events.append(BattleEvent.make("join", one, one))


## A boss calls for help. Whoever comes leaves again when the boss falls.
func call_in(id: String, place: int, events: Array[BattleEvent]) -> void:
	var one := Fighter.from_enemy(Content.enemy(id))
	one.called = place
	enemies.append(one)
	events.append(BattleEvent.make("join", one, one))


## The party member whose command is needed now, or null.
func chooser() -> Fighter:
	return _choosing[0] if not _choosing.is_empty() else null


## Lets time pass. Returns what happened, at most one action at a time.
func tick(delta: float) -> Array[BattleEvent]:
	var events: Array[BattleEvent] = []
	if result != "":
		return events
	if not _aside.is_empty():
		events.append_array(_aside)
		_aside.clear()
		return events
	if wait and chooser() != null:
		return events
	if not _queue.is_empty():
		_queue[0].delay -= delta
		if _queue[0].delay <= 0.0:
			_resolve(_queue.pop_front(), events)
			return events
	for one: Fighter in everyone():
		if one.is_down() or _is_busy(one) or one.held_by != null or (one.is_part and not one.acts):
			continue
		if one.copy_of != null:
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
			if who.mp < who.cost(ability):
				return "no_mp"
			target_kind = ability.target
		"sync":
			var problem := sync_problem(who, command.id)
			if problem != "":
				return problem
			target_kind = Content.sea_sync(command.id).target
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
	if command.kind == "sync":
		_waiting.append(command)
		command.ready.append(command.who)
		for partner: Fighter in partners(command.id):
			if _choosing.has(partner):
				_choosing.erase(partner)
				command.ready.append(partner)
		_begin_syncs(_aside)
		if _waiting.has(command):
			_aside.append(BattleEvent.make("sync_wait", command.who, null, 0, command.id))
		return true
	if command.kind == "ability" and AbilityEffects.of(command.id).get("first", false):
		_queue.push_front(command)
	else:
		_queue.append(command)
	return true


## The members who make a Sea-Sync together, as far as they are here.
func partners(sync: String) -> Array[Fighter]:
	var names := Content.sea_sync(sync).partners
	return party.filter(func(one: Fighter) -> bool: return names.has(one.id))


## The Sea-Syncs a member knows with the others who are here.
func syncs_of(who: Fighter) -> PackedStringArray:
	var out := PackedStringArray()
	for id: String in Content.ids("sea_syncs"):
		var def := Content.sea_sync(id)
		if not def.partners.has(who.id):
			continue
		var all := partners(id)
		if SeaSyncs.is_learned(def, all, _has_flag) or (offered.has(id) and all.size() == def.partners.size()):
			out.append(id)
	return out


## Why a Sea-Sync cannot be begun now, or an empty text.
func sync_problem(who: Fighter, sync: String) -> String:
	if not syncs_of(who).has(sync):
		return "unknown"
	for partner: Fighter in partners(sync):
		if partner.is_down() or partner.held_by != null or _waiting.any(func(one: BattleCommand) -> bool:
				return one.ready.has(partner) or partners(one.id).has(partner)):
			return "no_partner"
		if partner.has_status("bound"):
			return "bound"
		if partner.mp < SeaSyncs.cost(Content.sea_sync(sync), partner):
			return "no_mp"
	return ""


## The Sea-Sync that is waiting and how full the slowest partner's bar is, from 0 to 1. Empty when
## there is none.
func waiting_sync() -> Dictionary:
	if _waiting.is_empty():
		return {}
	var share := 1.0
	for partner: Fighter in partners(_waiting[0].id):
		if not _waiting[0].ready.has(partner):
			share = minf(share, partner.atb / Balance.ATB_FULL)
	return {"id": _waiting[0].id, "share": share}


## Hands the outcome over: HP, MP, items, XP, marks and drops. Call it once, after winning or
## escaping. Returns {"xp", "marks", "drops", "leveled"}.
func finish(whole_party: Party, once_done: Callable = func(_id: String) -> bool: return false) -> Dictionary:
	assert(["won", "escaped", "over"].has(result), "A lost battle changes nothing")
	for one: Fighter in party:
		# Whoever fell gets up again when the danger is over.
		var gift: int = one.stats["max_hp"] * Relay.HEALS.get(lead_core, 0) / 100 if result == "won" else 0
		one.member.hp = clampi(one.hp + gift, 1, one.stats["max_hp"])
		var light: int = one.stats["max_mp"] * Relay.LIGHTS.get(lead_core, 0) / 100 if result == "won" else 0
		one.member.mp = mini(one.mp + light, one.stats["max_mp"])
	for id: String in _bag.items.keys() if result != "over" else []:
		var gone: int = _bag.count_of(id) - items.get(id, 0)
		if gone > 0:
			_bag.remove(id, gone)
	_bag.marks = marks
	var out := {"xp": 0, "marks": 0, "drops": {} as Dictionary[String, int], "leveled": PackedStringArray()}
	if result != "won":
		return out
	for one: Fighter in enemies:
		if one.is_part or one.gone or one.copy_of != null:
			continue
		out["xp"] += one.enemy.xp
		out["marks"] += one.enemy.marks
		var gets := rng.randi_range(1, 100) <= one.enemy.drop_percent + (Relay.FINDS.get(lead_core, 0) as int)
		if one.enemy.drop_item != "" and gets and not (one.enemy.drop_once and once_done.call(one.id)):
			out["drops"][one.enemy.drop_item] = out["drops"].get(one.enemy.drop_item, 0) + maxi(1, one.enemy.drop_count)
	out["marks"] += out["marks"] * Relay.EARNS.get(lead_core, 0) / 100
	_bag.earn(out["marks"])
	for id: String in out["drops"]:
		_bag.add(id, out["drops"][id])
	out["leveled"] = whole_party.gain_xp(out["xp"])
	return out


# --- Turns ---------------------------------------------------------------------------------


func _is_busy(who: Fighter) -> bool:
	return _choosing.has(who) or (_queue + _waiting).any(func(command: BattleCommand) -> bool:
		return command.who == who or command.ready.has(who))


func _begin_turn(who: Fighter, events: Array[BattleEvent]) -> void:
	who.defending = false
	who.bracing = 0
	who.covered_this_round = false
	who.hp_log.append(who.hp)
	if who.has_status("regen"):
		_heal(who, who, maxi(1, who.stats["max_hp"] * Balance.REGEN_PERCENT / 100), events, "regen")
	var regrows: int = (EnemyMoves.TABLE.get(who.id, {}) as Dictionary).get("regrows", 0) if who.is_enemy else 0
	if regrows > 0 and not who.withered and who.hp < who.stats["max_hp"]:
		_heal(who, who, maxi(1, who.stats["max_hp"] * regrows / 100), events, who.id)
	who.withered = false
	if who.greeted:
		who.greeted = false
		events.append(BattleEvent.make("skip", who, who, 0, "greeted"))
		_end_turn(who, events)
		return
	if who.mp_regen > 0 and who.mp < who.stats["max_mp"]:
		who.mp = mini(who.mp + maxi(1, who.stats["max_mp"] * who.mp_regen / 100), who.stats["max_mp"])
	for status: String in ["stun", "sleep"]:
		if who.has_status(status):
			events.append(BattleEvent.make("skip", who, who, 0, status))
			_end_turn(who, events)
			return
	if who.is_enemy:
		var command := _boss.choose(self, who) if (who.is_boss or who.is_part) and _boss != null else EnemyMoves.choose(self, who)
		command.delay = Balance.ENEMY_WINDUP
		_queue.append(command)
		return
	for command: BattleCommand in _waiting:
		if partners(command.id).has(who):
			command.ready.append(who)
			_begin_syncs(events)
			return
	_choosing.append(who)


## Sends off the Sea-Syncs whose partners are all ready.
func _begin_syncs(events: Array[BattleEvent]) -> void:
	for command: BattleCommand in _waiting.duplicate():
		if command.ready.size() < partners(command.id).size():
			continue
		_waiting.erase(command)
		if command.ready.all(func(one: Fighter) -> bool:
				return one.mp >= SeaSyncs.cost(Content.sea_sync(command.id), one) and not one.has_status("bound")):
			_queue.append(command)
		else:
			_call_off(command, events)


## A Sea-Sync that cannot happen gives everybody who waited their turn back.
func _call_off(command: BattleCommand, events: Array[BattleEvent]) -> void:
	_waiting.erase(command)
	_queue.erase(command)
	events.append(BattleEvent.make("sync_off", command.who, null, 0, command.id))
	for one: Fighter in command.ready:
		if not one.is_down() and one.held_by == null:
			_choosing.append(one)


## Takes someone out of whatever they were about to do: they fell, or something holds them.
func drop_turn(who: Fighter, events: Array[BattleEvent]) -> void:
	who.atb = 0.0
	who.bracing = 0
	_choosing.erase(who)
	for command: BattleCommand in _waiting + _queue:
		if command.kind == "sync" and partners(command.id).has(who):
			command.ready.erase(who)
			_call_off(command, events)
	_queue = _queue.filter(func(command: BattleCommand) -> bool: return command.who != who)


func _end_turn(who: Fighter, events: Array[BattleEvent]) -> void:
	who.atb = 0.0
	who.turns_taken += 1
	who.bar = who.next_bar
	who.next_bar = 1.0
	if who.lean_turns > 0:
		who.lean_turns -= 1
		if who.lean_turns == 0:
			who.leans_for = null
	for ability: String in who.boosts.keys():
		who.boosts[ability] -= 1
		if who.boosts[ability] <= 0:
			who.boosts.erase(ability)
	for status: String in who.statuses.keys():
		who.statuses[status] -= 1
		if who.statuses[status] <= 0:
			who.statuses.erase(status)
			events.append(BattleEvent.make("cured", who, who, 0, status))


func _resolve(command: BattleCommand, events: Array[BattleEvent]) -> void:
	var who := command.who
	if who.is_down():
		return
	var drawn := _drawn_from(command)
	var act := BattleEvent.make("act", who, command.targets[0] if not command.targets.is_empty() else null, 0, command.id)
	act.note = command.kind
	events.append(act)
	if drawn != null and _boss != null:
		_boss.after_cover(self, drawn, events)
	match command.kind:
		"attack":
			for target: Fighter in _aim(who, command.targets, "one_enemy"):
				_strike(who, target, _attack_stat(who), command.power, who.attack_element, events)
		"defend":
			who.defending = true
		"ability":
			last_move = command.id
			_use_ability(who, Content.ability(command.id), command.targets, events)
		"sync":
			_use_sync(command, events)
		"item":
			_use_item(who, Content.item(command.id), command.targets, events)
		"move":
			last_move = command.id
			_use_move(who, EnemyMoves.TABLE[command.id], command.targets, events)
		"repeat":
			if Content.has("abilities", command.id):
				_use_ability(who, Content.ability(command.id), command.targets, events)
			else:
				_use_move(who, EnemyMoves.TABLE[command.id], command.targets, events)
		"flee":
			who.gone = rng.randi_range(1, 100) <= Balance.FLEE_PERCENT
			events.append(BattleEvent.make("fled" if who.gone else "flee_failed", who, who, who.stolen))
		"boss":
			_boss.act(self, command, events)
	if result == "":
		for one: Fighter in (command.ready if command.kind == "sync" else [who] as Array[Fighter]):
			_end_turn(one, events)
	_check_end(events)


## Over Here!: an enemy that means one person goes for whoever draws it. Returns the friend who is spared.
func _drawn_from(command: BattleCommand) -> Fighter:
	if not command.who.is_enemy or command.targets.size() != 1 or command.targets[0].is_enemy or command.targets[0].draws():
		return null
	for one: Fighter in standing(party):
		if one.draws() and one.held_by == null:
			var spared := command.targets[0]
			command.targets = [one]
			return spared
	return null


## The chosen targets, or another one when the first has fallen in the meantime.
func _aim(who: Fighter, chosen: Array[Fighter], target_kind: String) -> Array[Fighter]:
	var possible := choices(who, target_kind)
	if possible.is_empty():
		return []
	if target_kind.begins_with("all_") or target_kind == "self":
		return possible
	var still_there := chosen.filter(func(one: Fighter) -> bool: return possible.has(one))
	if still_there.is_empty() and target_kind == "one_enemy":
		still_there = [pick(whole(possible))] as Array[Fighter]
	return still_there


func _check_end(events: Array[BattleEvent]) -> void:
	if result != "":
		return
	for one: Fighter in standing(enemies):
		if one.copy_of != null and one.copy_of.is_down():
			_dissolve(one, events)
	if standing(enemies).all(func(one: Fighter) -> bool: return one.is_part or one.called > 0):
		result = "won"
		for one: Fighter in standing(enemies):
			if one.called > 0:
				one.gone = true
				events.append(BattleEvent.make("fled", one, one))
		for one: Fighter in enemies:
			if not one.gone:
				marks += one.stolen
				one.stolen = 0
	elif standing(party).is_empty():
		result = "lost"
	if result != "":
		events.append(BattleEvent.make(result, null))


# --- What actions do -----------------------------------------------------------------------


func _use_ability(who: Fighter, ability: AbilityDef, chosen: Array[Fighter], events: Array[BattleEvent]) -> void:
	# A parrot that repeats an ability has no MP to pay with.
	who.mp = maxi(0, who.mp - who.cost(ability))
	who.free_spell = false
	var effect := AbilityEffects.of(ability.id)
	who.next_bar = effect.get("next_bar", 1.0)
	if effect.has("brace"):
		who.bracing = effect["brace"]
	var hits: int = effect.get("hits", 1)
	if ability.target == "random_enemies":
		for i: int in hits:
			var left := choices(who, ability.target)
			if left.is_empty():
				break
			_use_on(who, ability, effect, pick(whole(left)), events)
		return
	var targets := _aim(who, chosen, ability.target)
	if targets.is_empty():
		events.append(BattleEvent.make("no_effect", who, null, 0, ability.id))
	for target: Fighter in targets:
		for i: int in hits:
			if i == 0 or not target.is_down():
				_use_on(who, ability, effect, target, events)
	if ability.element == "light" and not who.is_enemy and _boss != null:
		_boss.after_light(self, events)
	who.next_blow = maxi(who.next_blow, effect.get("next_blow", 0))
	if effect.has("self_status"):
		_give_status(who, who, effect["self_status"], events)
	if ability.id.begins_with("dino_call_") and who.worn.has(AbilityEffects.WHISTLE):
		for one: Fighter in standing(side_of(who)):
			_give_status(who, one, AbilityEffects.WHISTLE_STATUS, events)


## One hit, or one share of the help.
func _use_on(who: Fighter, ability: AbilityDef, effect: Dictionary, target: Fighter, events: Array[BattleEvent]) -> void:
	var landed := true
	if target.copy_of != null and target.is_enemy != who.is_enemy:
		_dissolve(target, events)
		return
	if effect.has("breaks_shield") and target.shield > 0:
		target.shield = 0
		events.append(BattleEvent.make("shield_gone", who, target))
	match ability.kind:
		"physical", "magic":
			var stat_name := "strength" if ability.kind == "physical" else "magic"
			var power := ability.power
			if target.has_status(effect.get("double_on", "")):
				power *= 2
			landed = _strike(who, target, stat_name, power, ability.element, events, effect.get("sure", false))
		"heal" when effect.has("gives_back"):
			var then: int = target.hp_log[maxi(0, target.hp_log.size() - int(effect["gives_back"]))]
			if then <= target.hp:
				events.append(BattleEvent.make("no_effect", who, null, 0, ability.id))
			else:
				_heal(who, target, then - target.hp, events, ability.id)
		"heal":
			var amount := Balance.healing(who.force("magic"), ability.power)
			_heal(who, target, roundi(amount * (100 + who.healing_bonus) / 100.0), events, ability.id)
	if effect.has("shield"):
		target.shield = maxi(target.shield, roundi(who.force("magic") * float(effect["shield"])))
		events.append(BattleEvent.make("shield", who, target, target.shield, ability.id))
	if landed and effect.has("status"):
		_give_status(who, target, effect, events)
	if landed and effect.has("boost") and not target.is_part:
		# As with statuses, the turn in which somebody helps themselves does not count.
		target.boosts[ability.id] = int(effect["turns"]) + (1 if target == who else 0)
		events.append(BattleEvent.make("boost", who, target, 0, ability.id))
	if effect.has("reads"):
		target.known = true
		events.append(BattleEvent.make("read", who, target, 0, ability.id))
	if effect.has("lean") and target != who:
		who.leans_for = target
		who.lean_turns = int(effect["lean"]) + 1
		events.append(BattleEvent.make("boost", who, target, 0, ability.id))
	for status: String in effect.get("cures", []):
		if target.statuses.erase(status):
			events.append(BattleEvent.make("cured", who, target, 0, status))


## All partners at once. See `SeaSyncs` for how their strength adds up.
func _use_sync(command: BattleCommand, events: Array[BattleEvent]) -> void:
	var def := Content.sea_sync(command.id)
	var effect := SeaSyncs.of(command.id)
	var magic := 0
	for one: Fighter in command.ready:
		one.mp -= SeaSyncs.cost(def, one)
		magic += one.force("magic")
	if effect.has("hits"):
		for i: int in int(effect["hits"]):
			var left := choices(command.who, def.target)
			if not left.is_empty():
				var one := command.ready[i % command.ready.size()]
				_strike(one, pick(whole(left)), _better_stat(one), def.power, SeaSyncs.element(def.id, one), events, true)
		return
	if _boss != null and command.ready.any(func(one: Fighter) -> bool: return SeaSyncs.element(def.id, one) == "light"):
		_boss.after_light(self, events)
	for target: Fighter in _aim(command.who, command.targets, def.target):
		if def.target.ends_with("allies"):
			_heal(command.who, target, Balance.healing(magic, def.power), events, def.id)
		else:
			for one: Fighter in command.ready:
				if not target.is_down():
					_strike(one, target, _better_stat(one), def.power, SeaSyncs.element(def.id, one), events, true)
		if effect.has("status"):
			_give_status(command.who, target, effect, events)


func _better_stat(who: Fighter) -> String:
	return "strength" if who.force("strength") >= who.force("magic") else "magic"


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
	if move.has("guards"):
		if not chosen.is_empty() and chosen[0].is_enemy == who.is_enemy and not chosen[0].is_down():
			chosen[0].guarded_by = who
			events.append(BattleEvent.make("guard", who, chosen[0]))
		return
	if move.has("shield"):
		who.shield = maxi(who.shield, roundi(who.force("strength") * float(move["shield"])))
		events.append(BattleEvent.make("shield", who, who, who.shield))
		return
	if move.has("copies"):
		_mirror(who, move["copies"], events)
		return
	if move.has("refracts"):
		who.refracts = true
		events.append(BattleEvent.make("refracts", who, who))
		return
	for target: Fighter in _aim(who, chosen, "all_enemies" if move.get("all", false) else "one_enemy"):
		var landed := true
		if move.has("scans"):
			target.scanned = true
			events.append(BattleEvent.make("scan", who, target))
		if move.has("drains"):
			var sipped := mini(target.mp, move["drains"])
			target.mp -= sipped
			events.append(BattleEvent.make("drain", who, target, sipped))
		if move["power"] > 0:
			landed = _strike(who, target, _attack_stat(who), move["power"], who.attack_element, events)
		if landed and move.has("status"):
			_give_status(who, target, move, events)
		if move.has("steal"):
			var taken := mini(marks, move["steal"])
			marks -= taken
			who.stolen += taken
			events.append(BattleEvent.make("steal", who, target, taken))
		if landed and move.has("shove") and not target.is_down():
			_send_to_the_end(target, events)


## Mirage: false ones of itself stand beside it.
func _mirror(who: Fighter, count: int, events: Array[BattleEvent]) -> void:
	for i: int in count:
		enemies.append(Fighter.make_copy(who))
	events.append(BattleEvent.make("mirage", who, who, count))


## A mirage that is struck, or whose owner has fallen, was never there.
func _dissolve(copy: Fighter, events: Array[BattleEvent]) -> void:
	copy.gone = true
	events.append(BattleEvent.make("mirage_gone", copy, copy))


## After you, please: everybody else comes first now.
func _send_to_the_end(who: Fighter, events: Array[BattleEvent]) -> void:
	for one: Fighter in everyone():
		if one != who and not one.is_down():
			who.atb = minf(who.atb, one.atb)
	var waiting := _queue.filter(func(command: BattleCommand) -> bool: return command.who == who)
	_queue = _queue.filter(func(command: BattleCommand) -> bool: return command.who != who)
	_queue.append_array(waiting)
	events.append(BattleEvent.make("shove", who, who))


## A blow that a boss script decided on.
func strike_for_boss(who: Fighter, chosen: Array[Fighter], power: int, target_kind: String,
		events: Array[BattleEvent], stat_name: String = "strength", element: String = who.attack_element,
		effect: Dictionary = {}) -> void:
	for target: Fighter in _aim(who, chosen, target_kind):
		if _strike(who, target, stat_name, power, element, events) and effect.has("status"):
			_give_status(who, target, effect, events)


func heal_boss(who: Fighter, amount: int, events: Array[BattleEvent]) -> void:
	if who.hp < who.stats["max_hp"]:
		_heal(who, who, amount, events, who.id)


func _attack_stat(who: Fighter) -> String:
	return "magic" if who.enemy != null and who.enemy.role == "caster" else "strength"


## One blow. Returns false when it misses. A `sure` one cannot. Nobody answers an `answer`, or two who both
## strike back could go on for ever.
func _strike(who: Fighter, target: Fighter, stat_name: String, power: int, element: String,
		events: Array[BattleEvent], sure: bool = false, answer: bool = false) -> bool:
	target = _covered(who, target, events)
	if target.copy_of != null and who.is_enemy != target.is_enemy:
		_dissolve(target, events)
		return false
	if target.refracts and stat_name == "magic" and element == "light" and who != target:
		target.refracts = false
		events.append(BattleEvent.make("refracted", target, who))
		_strike(who, who, stat_name, power, element, events, true, true)
		return false
	sure = sure or target.scanned
	target.scanned = false
	if _boss != null and _boss.blinds() > 0 and not who.is_enemy and not sure and element != "light" and rng.randi_range(1, 100) <= _boss.blinds():
		events.append(BattleEvent.make("miss", who, target))
		return false
	if stat_name == "strength" and not sure and not target.is_part:
		var miss := target.dodges() + (Balance.BLIND_MISS_PERCENT if who.has_status("blind") else 0)
		if not target.has_status("sleep") and rng.randi_range(1, 100) <= miss:
			events.append(BattleEvent.make("miss", who, target))
			if not answer:
				_counter(target, who, events)
			return false
	var guard_stat := "defense" if stat_name == "strength" else "resistance"
	var damage := float(Balance.damage(who.force(stat_name), power, target.guard(guard_stat)))
	damage *= 1.0 + who.next_blow / 100.0
	who.next_blow = 0
	var note := ""
	if target.weak_to.has(element):
		damage *= Balance.WEAK
		note = "weak"
	elif target.resists.has(element):
		damage *= Balance.RESISTED
		note = "resisted"
	damage *= rng.randf_range(1.0 - Balance.SPREAD, 1.0 + Balance.SPREAD)
	damage *= 1.0 - target.wards.get(element, 0) / 100.0
	damage *= 1.0 + target.boosted("taken") / 100.0
	if target.defending:
		damage *= Balance.DEFENDING
	for ability: String in target.abilities:
		damage *= AbilityEffects.of(ability).get("damage_taken", 1.0) as float
	if stat_name == "strength":
		for ally: Fighter in standing(side_of(target)):
			damage *= 1.0 - ally.bracing / 100.0
	if target.is_boss and _boss != null:
		damage *= _boss.damage_taken(target)
		if _boss.damage_taken(target) < 1.0 and _boss.shrug() != "":
			note = _boss.shrug()
	if who.is_enemy and _boss != null:
		damage *= _boss.damage_dealt(target)
	if ["fire", "wind"].has(element):
		target.withered = true
	_hurt(who, target, maxi(1, roundi(damage)), note, events, stat_name == "strength")
	if _boss != null and (target.is_boss or target.is_part) and not target.is_down():
		_boss.after_blow(self, who, target, element, events)
	return true


## Brindle Blur: whoever misses is struck back.
func _counter(who: Fighter, missed_by: Fighter, events: Array[BattleEvent]) -> void:
	if who.boosts.keys().any(func(ability: String) -> bool: return AbilityEffects.of(ability).has("counter")):
		events.append(BattleEvent.make("counter", who, missed_by))
		_strike(who, missed_by, _attack_stat(who), Balance.BASIC_ATTACK_POWER, who.attack_element, events, false, true)


func _hurt(who: Fighter, target: Fighter, amount: int, note: String, events: Array[BattleEvent], by_hand: bool = false) -> void:
	var soaked := mini(target.shield, amount)
	target.shield -= soaked
	var kept := target.hp - (amount - soaked) <= 0 and target.boosted("vow") > 0
	target.hp = maxi(1 if kept or (safe and not target.is_enemy) else 0, target.hp - (amount - soaked))
	var event := BattleEvent.make("damage", who, target, amount - soaked)
	event.note = note if soaked == 0 or amount > soaked else "shielded"
	events.append(event)
	if kept:
		events.append(BattleEvent.make("vow", target, target))
	if target.statuses.erase("sleep"):
		events.append(BattleEvent.make("cured", who, target, 0, "sleep"))
	if target.is_part:
		_boss.after_hit(self, target, events)
	elif target.is_down():
		target.statuses.clear()
		target.boosts.clear()
		target.shield = 0
		target.next_blow = 0
		target.leans_for = null
		drop_turn(target, events)
		var shock: int = (EnemyMoves.TABLE.get(target.id, {}) as Dictionary).get("discharge", 0) if target.is_enemy and by_hand else 0
		if shock > 0:
			events.append(BattleEvent.make("burst", target, who))
		events.append(BattleEvent.make("fall", who, target))
		if shock > 0:
			for one: Fighter in standing(party):
				_strike(target, one, "magic", shock, target.attack_element, events)
	elif target.is_boss and _boss != null:
		_boss.after_hit(self, target, events)


## Shell Guard takes the next hit, whatever it is. Big Lean takes every blow meant for one friend. Guardian's Cover: once per round, Caelen takes a
## blow meant for a badly hurt friend.
func _covered(who: Fighter, target: Fighter, events: Array[BattleEvent]) -> Fighter:
	if target.is_enemy == who.is_enemy:
		return target
	var able := standing(side_of(target)).filter(func(one: Fighter) -> bool:
		return one != target and one.held_by == null and not one.has_status("stun") and not one.has_status("sleep"))
	var guard := target.guarded_by
	target.guarded_by = null
	if able.has(guard):
		return _cover(guard, target, events)
	for ally: Fighter in able:
		if ally.leans_for == target:
			return _cover(ally, target, events)
	if target.hp_percent() >= 30.0:
		return target
	for ally: Fighter in able:
		if ally.abilities.has("guardians_cover") and not ally.covered_this_round:
			ally.covered_this_round = true
			return _cover(ally, target, events)
	return target


func _cover(ally: Fighter, friend: Fighter, events: Array[BattleEvent]) -> Fighter:
	events.append(BattleEvent.make("cover", ally, friend))
	if _boss != null and not friend.is_enemy:
		_boss.after_cover(self, friend, events)
	return ally


func _heal(who: Fighter, target: Fighter, amount: int, events: Array[BattleEvent], from: String) -> void:
	var gained := mini(amount, target.stats["max_hp"] - target.hp)
	target.hp += gained
	events.append(BattleEvent.make("heal", who, target, gained, from))


func _give_status(who: Fighter, target: Fighter, effect: Dictionary, events: Array[BattleEvent]) -> void:
	var status: String = effect["status"]
	if target.is_down() or target.is_immune(status):
		return
	var chance := float(effect.get("chance", 100))
	if target.is_boss and ["stun", "sleep", "slow", "blind"].has(status):
		chance *= Balance.BOSS_STATUS_CHANCE
	if rng.randf_range(0.0, 100.0) >= chance:
		return
	# The turn in which a fighter gives itself something does not count.
	var turns: int = (effect.get("turns_on", {}) as Dictionary).get(target.id, effect.get("turns", Balance.STATUS_TURNS))
	target.statuses[status] = maxi(target.statuses.get(status, 0), turns + (1 if target == who else 0))
	events.append(BattleEvent.make("status", who, target, turns, status))
	if target.is_boss and _boss != null:
		_boss.after_status(self, target, status, events)
