## Growth, parts, containers, rating: prices and chances are what the tables say.
extends SceneTree
const Cars := preload("res://scripts/data/cars.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Items := preload("res://scripts/data/items.gd")
const Quests := preload("res://scripts/data/quests.gd")
const Ally := preload("res://scripts/data/alliance.gd")
const Shop := preload("res://scripts/data/shop.gd")
const Leagues := preload("res://scripts/data/leagues.gd")
const Garage := preload("res://scripts/rules/garage.gd")
const Parts := preload("res://scripts/rules/parts.gd")
const Boxes := preload("res://scripts/rules/boxes.gd")
const Rating := preload("res://scripts/rules/rating.gd")
const Clock := preload("res://scripts/rules/clock.gd")

var bad := 0
var good := 0
func ok(what: String, cond: bool, note := "") -> void:
	if cond: good += 1
	else:
		bad += 1
		print("  FAIL ", what, " ", note)

func _init() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	# -- tables --
	for id in Cars.ORDER:
		var c: Dictionary = Cars.CARS[id]
		var sum := 0
		for v in c["stats"]: sum += v
		ok(id + " sum", sum == {"common": 500, "rare": 540, "epic": 580, "legendary": 620}[c["rarity"]], str(sum))
		ok(id + " abilities", c["ab"].size() == (1 if c["rarity"] in ["common", "rare"] else 2))
		for a in c["ab"]:
			ok(a + " text is filled", not Abil.text(a, 3).contains("{"), Abil.text(a, 3))
	var keys := {}
	for t in [Quests.CHESTS, Quests.CALENDAR, Quests.CHAIN, Ally.CUP_STEPS, Ally.CUP_TOP, Leagues.REACH, Leagues.SEASON, Ally.SHOP, Shop.ALWAYS, Shop.DAILY, Quests.POOL.values()]:
		for x in t:
			var g: Dictionary = x.get("give", x) if x is Dictionary else {}
			for k in g: keys[k] = true
			for k in x.get("cost", {}) if x.get("cost", {}) is Dictionary else {}: keys[k] = true
	for k in keys: ok("item " + k, Items.name_of(k) != k)
	# -- growth --
	var bee := Garage.new_car("bee")
	var pw0 := Garage.power("bee", bee, [])
	ok("power of a new car", pw0 == 500, str(pw0))
	bee["lvl"] = 10
	ok("levels add 3%", absf(Garage.stats("bee", bee, [])["total"][0] - 114 * 1.27) < 0.01)
	ok("ability opens at 5", Garage.open_abilities("bee", bee).size() == 1 and Garage.open_abilities("bee", Garage.new_car("bee")).is_empty())
	ok("five levels cost", Garage.levels_cost(1, 5) == {"nuts": 1200, "octane": 50}, str(Garage.levels_cost(1, 5)))
	for r in ["common", "rare", "epic", "legendary"]:
		ok("stars of " + r, Garage.STAR_COPIES[r].size() == Garage.STAR_MAX - Garage.STAR_BASE[r])
	ok("no seventh star", Garage.star_cost("bee", 6).is_empty())
	# -- parts --
	var seen := {}
	for i in 3000:
		var p := Parts.from_crate(rng, "crate1")
		seen[p["rarity"]] = seen.get(p["rarity"], 0) + 1
	ok("crate odds", absf(seen["common"] / 3000.0 - 0.62) < 0.04 and seen.get("legendary", 0) < 40, str(seen))
	for r in Gear.RARITIES:
		var p := Parts.roll(rng, r, "turbo", "volta")
		ok(r + " starts with secondaries", p["subs"].size() == Gear.SUB_START[r])
		while not Parts.up_cost(p).is_empty(): Parts.up(rng, p)
		ok(r + " top level", p["level"] == Gear.MAX_LEVEL[r])
		var ks := {}
		for s in p["subs"]: ks[s["k"]] = true
		ok(r + " secondaries differ", ks.size() == p["subs"].size() and p["subs"].size() <= 4 and not ks.has("accel"), str(p["subs"]))
		ok(r + " salvage", not Parts.salvage(p).is_empty())
		print("  %s at top: main %s, subs %s, back %s" % [r, Gear.main_text(p), ", ".join(p["subs"].map(func(s): return Gear.sub_text(s))), Parts.salvage(p)])
	var six := []
	for s in Gear.SLOTS: six.append(Parts.roll(rng, "epic", s, "salvo"))
	var b := Garage.bonus(six)
	ok("a full set works", b["fx"] == ["salvo"] and b["add"]["power"] > 0.08 + Gear.MAIN["epic"] - 0.001)
	# -- containers --
	var n := {"rare": 0, "epic": 0, "legendary": 0}
	var pity := {}
	var worst := 0
	var run := 0
	var feat := 0
	for i in 20000:
		var id := Boxes.roll(rng, "named", pity, "phoenix")
		n[Cars.rarity(id)] += 1
		run += 1
		if Cars.rarity(id) == "legendary":
			worst = maxi(worst, run); run = 0
			if id == "phoenix": feat += 1
	ok("legendary comes in time", worst <= 70, str(worst))
	ok("featured at least half", feat >= n["legendary"] * 0.55, "%d of %d" % [feat, n["legendary"]])
	print("  named x20000: %s, longest wait %d, featured %d%%" % [n, worst, 100 * feat / n["legendary"]])
	ok("rusty has no legendary", Boxes.legendary_chance("rusty", 500) == 0.0)
	# -- rating --
	var d := Rating.deltas([500, 500, 500, 500, 500, 500])
	ok("equal drivers", d == [36, 24, 12, 0, -12, -24], str(d))
	var d2 := Rating.deltas([3000, 500, 500, 500, 500, 500])
	ok("a sure win still gives", d2[0] == 5, str(d2))
	# -- quests and time --
	var q := Quests.daily("p1", 20000, false)
	ok("six different quests", q.size() == 6 and not "abil6" in q, str(q))
	ok("weeks start on monday", Clock.week(1798416000 - 86400 * 7) == Clock.week(1798416000) - 1)
	var mon := 1798408800               # 2026-12-28 00:00 +02:00
	ok("monday midnight", Clock.week(mon) == Clock.week(mon - 1) + 1 and Clock.week_left(mon) == 7 * 86400, "%d" % Clock.week_left(mon))
	ok("season length", Clock.season_left(mon) > 0 and Clock.season_left(mon) <= 14 * 86400 and Clock.season(mon) > 0, str(Clock.season(mon)))
	# -- bots as strong as the player --
	for want in [500, 760, 1200, 2100]:
		var e := Garage.bot_entry(rng, want, want, "bot")
		var sum := 0.0
		for v in e["stats"]: sum += v
		ok("bot power %d" % want, sum > want * 0.72 and sum < want * 1.2, "%.0f" % sum)
	print("rules: %d passed, %d failed" % [good, bad])
	quit(1 if bad else 0)
