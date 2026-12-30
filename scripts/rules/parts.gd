## Car parts: rolling, upgrading, taking apart.
extends RefCounted

const Gear := preload("res://scripts/data/gear.gd")

const NUTS := {"common": 110, "rare": 200, "epic": 340, "legendary": 520}


static func roll(rng: RandomNumberGenerator, rarity: String, slot := "", brand := "") -> Dictionary:
	var p := {
		"slot": slot if slot != "" else Gear.SLOTS[rng.randi() % Gear.SLOTS.size()],
		"set": brand if brand != "" else Gear.SET_ORDER[rng.randi() % Gear.SET_ORDER.size()],
		"rarity": rarity, "level": 0, "subs": [], "lock": false, "car": "",
	}
	for i in Gear.SUB_START[rarity]:
		_new_sub(rng, p)
	return p


static func from_crate(rng: RandomNumberGenerator, crate: String) -> Dictionary:
	var x := rng.randf()
	var odds: Dictionary = Gear.CRATES[crate]["odds"]
	var got: String = odds.keys()[0]
	for r in odds:
		got = r
		x -= odds[r]
		if x < 0.0:
			break
	return roll(rng, got)


static func _new_sub(rng: RandomNumberGenerator, p: Dictionary) -> void:
	var free := []
	for k in Gear.SUB_ROLL:
		if k == Gear.SLOT_STAT[p["slot"]]:
			continue
		var used := false
		for s in p["subs"]:
			used = used or s["k"] == k
		if not used:
			free.append(k)
	var k: String = free[rng.randi() % free.size()]
	p["subs"].append({"k": k, "v": _value(rng, p, k), "n": 1})


static func _value(rng: RandomNumberGenerator, p: Dictionary, k: String) -> float:
	return snappedf(Gear.SUB_ROLL[k] * Gear.SUB_RARITY[p["rarity"]] * rng.randf_range(0.8, 1.2), 0.0001)


static func max_level(p: Dictionary) -> int:
	return Gear.MAX_LEVEL[p["rarity"]]


## {} at the top level.
static func up_cost(p: Dictionary) -> Dictionary:
	var l := int(p["level"])
	if l >= max_level(p):
		return {}
	var out := {"nuts": int(NUTS[p["rarity"]]) * (l + 1)}
	match p["rarity"]:
		"common": out["scrap"] = 3 + l
		"rare":
			out["scrap"] = 5 + l
			out["carbon"] = 1 + l / 3
		"epic":
			out["carbon"] = 3 + l / 2
			if l >= 3: out["titan"] = l / 3
		"legendary":
			out["carbon"] = 4 + l / 2
			out["titan"] = 1 + l / 2
	return out


## Raises the level; every third one adds a secondary stat or makes one stronger.
static func up(rng: RandomNumberGenerator, p: Dictionary) -> void:
	p["level"] = int(p["level"]) + 1
	if int(p["level"]) % Gear.SUB_STEP != 0:
		return
	if p["subs"].size() < Gear.SUB_MAX and (p["subs"].is_empty() or p["subs"].size() < int(Gear.SUB_START[p["rarity"]]) + 2):
		_new_sub(rng, p)
	else:
		var s: Dictionary = p["subs"][rng.randi() % p["subs"].size()]
		s["v"] = snappedf(float(s["v"]) + _value(rng, p, s["k"]), 0.0001)
		s["n"] = int(s.get("n", 1)) + 1


## Materials for taking a part apart: a base by rarity and 60% of what went in.
static func salvage(p: Dictionary) -> Dictionary:
	var out: Dictionary = {
		"common": {"scrap": 6}, "rare": {"scrap": 14, "carbon": 3},
		"epic": {"carbon": 12, "titan": 3}, "legendary": {"carbon": 20, "titan": 12},
	}[p["rarity"]].duplicate()
	var q := p.duplicate()
	for l in int(p["level"]):
		q["level"] = l
		var c := up_cost(q)
		for k in c:
			if k != "nuts":
				out[k] = float(out.get(k, 0)) + c[k] * 0.6
	for k in out:
		out[k] = int(round(out[k]))
	return out


## How good a part is, for sorting and for "fit the best".
static func score(p: Dictionary) -> float:
	var v := Gear.main_value(p) / (Gear.CD_SHARE if Gear.SLOT_STAT[p["slot"]] == "cd" else 1.0)
	for s in p["subs"]:
		v += float(s["v"])
	return v
