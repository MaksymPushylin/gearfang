## Growth of cars: pure functions over the player's document. The server applies
## them, the phone uses the same ones to show prices and what a step will give.
extends RefCounted

const Cars := preload("res://scripts/data/cars.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Gear := preload("res://scripts/data/gear.gd")

const LEVEL_STEP := 0.03
const STAR_STEP := 0.06
const STAR_BASE := {"common": 1, "rare": 2, "epic": 3, "legendary": 4}
const STAR_MAX := 6
## Copies for the next star, from the starting star on.
const STAR_COPIES := {"common": [2, 3, 5, 8, 12], "rare": [2, 3, 4, 6], "epic": [1, 2, 3], "legendary": [1, 2]}
## What one copy of a car is worth when it is taken apart.
const SALVAGE := {
	"common": {"scrap": 40, "nuts": 200},
	"rare": {"scrap": 60, "carbon": 20, "blueprint": 1},
	"epic": {"carbon": 60, "titan": 15, "blueprint": 3},
	"legendary": {"carbon": 40, "titan": 80, "blueprint": 10},
}


static func new_car(id: String) -> Dictionary:
	var ab := []
	for a in Cars.CARS[id]["ab"]:
		ab.append(1)
	return {"lvl": 1, "star": STAR_BASE[Cars.rarity(id)], "dup": 0, "ab": ab, "paint": "", "races": 0, "wins": 0}


static func cap(c: Dictionary) -> int:
	return int(c["star"]) * 10


static func level_cost(lvl: int) -> Dictionary:
	return {"nuts": 80 * lvl, "octane": 4 + 2 * lvl}


## Cost of n levels in a row.
static func levels_cost(lvl: int, n: int) -> Dictionary:
	var out := {"nuts": 0, "octane": 0}
	for i in n:
		var c := level_cost(lvl + i)
		out["nuts"] += c["nuts"]
		out["octane"] += c["octane"]
	return out


## {} when the car has all the stars.
static func star_cost(id: String, star: int) -> Dictionary:
	if star >= STAR_MAX:
		return {}
	var r := Cars.rarity(id)
	return {"copies": STAR_COPIES[r][star - int(STAR_BASE[r])], "nuts": 3000 * star}


static func ability_cost(level: int) -> Dictionary:
	if level >= Abil.MAX_LEVEL:
		return {}
	return {"blueprint": [2, 4, 7, 11][level - 1], "nuts": 900 * level}


static func parts_of(p: Dictionary, car: String) -> Array:
	var out := []
	for uid in p["parts"]:
		if p["parts"][uid].get("car", "") == car:
			out.append(p["parts"][uid])
	return out


## What the fitted parts add: shares by stat, faster cooldown, effects by name.
static func bonus(parts: Array) -> Dictionary:
	var add := {"speed": 0.0, "accel": 0.0, "handling": 0.0, "armor": 0.0, "power": 0.0, "cd": 0.0}
	var brands := {}
	for q in parts:
		add[Gear.SLOT_STAT[q["slot"]]] += Gear.main_value(q)
		for s in q["subs"]:
			add[s["k"]] += float(s["v"])
		brands[q["set"]] = int(brands.get(q["set"], 0)) + 1
	var fx := []
	for b in brands:
		if brands[b] >= 2:
			for k in Gear.SETS[b]["two"]:
				add[k] += Gear.SETS[b]["two"][k]
		if brands[b] >= 4:
			fx.append(Gear.SETS[b]["four"])
	return {"add": add, "sets": brands, "fx": fx}


## Totals of the five stats in Cars.STATS order, plus cooldown and effects.
static func stats(id: String, c: Dictionary, parts: Array) -> Dictionary:
	var b := bonus(parts)
	var grow := (1.0 + LEVEL_STEP * (int(c["lvl"]) - 1)) * (1.0 + STAR_STEP * (int(c["star"]) - int(STAR_BASE[Cars.rarity(id)])))
	var own := []
	var total := []
	for i in Cars.STATS.size():
		var v: float = Cars.CARS[id]["stats"][i] * grow
		own.append(v)
		total.append(v * (1.0 + b["add"][Cars.STATS[i]]))
	return {"own": own, "total": total, "cd": minf(0.4, b["add"]["cd"]), "fx": b["fx"], "sets": b["sets"]}


static func open_abilities(id: String, c: Dictionary) -> Array:
	var out := []
	var ids: Array = Cars.CARS[id]["ab"]
	for i in ids.size():
		if int(c["lvl"]) >= Abil.UNLOCK[i]:
			out.append([ids[i], int(c["ab"][i])])
	return out


## One number for matchmaking and for the plate on the car's card.
static func power(id: String, c: Dictionary, parts: Array) -> int:
	var st := stats(id, c, parts)
	var sum := 0.0
	for v in st["total"]:
		sum += v
	sum *= 1.0 + float(st["cd"]) * 0.25
	for a in open_abilities(id, c):
		sum += 12.0 + 10.0 * a[1]
	sum += 20.0 * st["fx"].size()
	return int(round(sum))


static func power_of(p: Dictionary, car: String) -> int:
	return power(car, p["cars"][car], parts_of(p, car))


## The car as the race needs it (race_sim.make_car).
static func entry(p: Dictionary, car: String, boosters: Array) -> Dictionary:
	var c: Dictionary = p["cars"][car]
	var st := stats(car, c, parts_of(p, car))
	return {
		"pid": p["id"], "nick": p["nick"], "model": car, "paint": c.get("paint", ""), "bot": false,
		"stats": st["total"], "cd": st["cd"], "ab": open_abilities(car, c), "fx": st["fx"] + boosters,
		"lvl": c["lvl"], "star": c["star"], "power": power_of(p, car), "tag": p.get("tag", ""), "mmr": p.get("mmr", 0),
	}


## A computer driver about as strong as the players: same power, tidy skill.
static func bot_entry(rng: RandomNumberGenerator, want: int, mmr: int, nick: String) -> Dictionary:
	var id: String = Cars.ORDER[rng.randi() % Cars.ORDER.size()]
	# Strong rarities do not show up against beginners.
	while STAR_BASE[Cars.rarity(id)] > 1 + want / 420:
		id = Cars.ORDER[rng.randi() % Cars.ORDER.size()]
	var c := new_car(id)
	var goal := want * rng.randf_range(0.90, 1.04)
	while power(id, c, []) < goal and int(c["lvl"]) < 60:
		c["lvl"] = int(c["lvl"]) + 1
		if int(c["lvl"]) > cap(c):
			c["star"] = int(c["star"]) + 1
		for i in c["ab"].size():
			c["ab"][i] = clampi(int(c["lvl"]) / 12, 1, Abil.MAX_LEVEL)
	var st := stats(id, c, [])
	var sum := 0.0
	for v in st["total"]:
		sum += v
	var k := goal / maxf(1.0, power(id, c, []))
	return {
		"pid": "", "nick": nick, "model": id, "paint": Cars.PAINTS[rng.randi() % Cars.PAINTS.size()]["id"] if rng.randf() < 0.6 else "",
		"bot": true, "stats": st["total"].map(func(v): return v * minf(k, 1.25)), "cd": 0.0, "ab": open_abilities(id, c), "fx": [],
		"lvl": c["lvl"], "star": c["star"], "power": int(goal), "tag": "", "mmr": mmr,
		"skill": clampf(0.28 + mmr / 3200.0 + rng.randf_range(-0.12, 0.16), 0.15, 0.97),
	}
