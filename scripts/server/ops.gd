## Everything a player can do outside a race: account, garage, containers, parts,
## quests, shop, mail. Each op_* gets the session, the player's document and the
## arguments; it returns a Dictionary for the answer or a text why not.
extends RefCounted

const Cars := preload("res://scripts/data/cars.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Boxes := preload("res://scripts/data/containers.gd")
const Quests := preload("res://scripts/data/quests.gd")
const Leagues := preload("res://scripts/data/leagues.gd")
const Items := preload("res://scripts/data/items.gd")
const Shop := preload("res://scripts/data/shop.gd")
const Words := preload("res://scripts/data/word_filter.gd")
const Garage := preload("res://scripts/rules/garage.gd")
const Parts := preload("res://scripts/rules/parts.gd")
const Roll := preload("res://scripts/rules/boxes.gd")
const Clock := preload("res://scripts/rules/clock.gd")

const START := {"nuts": 8000, "volts": 1500, "octane": 60, "scrap": 60, "key_rust": 3, "key_port": 10,
	"nos": 2, "plate": 2, "ammo": 2, "grip": 2, "magnet": 1, "insure": 1}
const CODE_LIFE := 900

var srv                            # server.gd
var store
var rng := RandomNumberGenerator.new()
var codes := {}                    # transfer code -> {pid, till}


func _init(server) -> void:
	srv = server
	store = server.store
	rng.randomize()


# ---------------------------------------------------------------- wallet --
func give(p: Dictionary, what: Dictionary) -> Dictionary:
	for k in what:
		p["wallet"][k] = int(p["wallet"].get(k, 0)) + int(what[k])
	return what


func can(p: Dictionary, cost: Dictionary) -> bool:
	for k in cost:
		if int(p["wallet"].get(k, 0)) < int(cost[k]):
			return false
	return true


## "" when paid, otherwise what is missing.
func pay(p: Dictionary, cost: Dictionary) -> String:
	for k in cost:
		if int(p["wallet"].get(k, 0)) < int(cost[k]):
			return "Не хватает: %s" % Items.name_of(k).to_lower()
	for k in cost:
		p["wallet"][k] = int(p["wallet"].get(k, 0)) - int(cost[k])
	return ""


func mail(p: Dictionary, title: String, text: String, what: Dictionary) -> void:
	p["mail"].push_front({"id": "m%d" % p["next"], "title": title, "text": text, "give": what, "at": srv.now(), "got": what.is_empty(), "new": true})
	p["next"] = int(p["next"]) + 1
	while p["mail"].size() > 40:
		p["mail"].pop_back()


# --------------------------------------------------------------- counting --
## Counts something for the daily quests, the first steps and the alliance.
func count(p: Dictionary, key: String, n := 1) -> void:
	if n <= 0:
		return
	p["total"][key] = int(p["total"].get(key, 0)) + n
	var q: Dictionary = p["quests"]
	for id in q["list"]:
		if Quests.POOL[id]["key"] == key:
			q["n"][id] = mini(int(Quests.POOL[id]["need"]), int(q["n"].get(id, 0)) + n)
	if int(p["chain"]["i"]) < Quests.CHAIN.size() and Quests.CHAIN[p["chain"]["i"]].get("key", "") == key:
		p["chain"]["n"] = int(p["chain"]["n"]) + n


func chain_value(p: Dictionary) -> int:
	return Quests.chain_value(p)


# --------------------------------------------------------------- account --
func new_player(nick: String, car: String) -> Dictionary:
	var id: String = "p" + srv.random_hex(6)
	while store.index.has(id):
		id = "p" + srv.random_hex(6)
	var p := {
		"id": id, "nick": nick, "tok": [], "made": srv.now(), "seen": srv.now(), "wallet": START.duplicate(),
		"cars": {car: Garage.new_car(car)}, "parts": {}, "car": car, "boost": [], "mmr": 0, "best": 0,
		"season": Clock.season(srv.now()), "reached": 0, "ally": "", "next": 1, "power": 500,
		"quests": {"day": 0, "list": [], "n": {}, "got": [], "pts": 0, "chests": []},
		"cal": {"i": 0, "day": 0}, "chain": {"i": 0, "n": 0}, "pity": {}, "rust_at": 0, "mail": [],
		"shop": {"day": 0, "got": []}, "win_day": 0, "total": {}, "paints": [], "log": [], "hidden": [], "week": {"n": 0, "got": {}},
	}
	mail(p, "Добро пожаловать в Gearfang", "Десять портовых ключей ждут в контейнерах: в первом десятке точно есть эпическая машина.", {"octane": 40, "crate1": 1})
	fresh(p)
	return p


## Brings day, season and calendar up to date.
func fresh(p: Dictionary) -> void:
	var t: int = srv.now()
	var d := Clock.day(t)
	if int(p["quests"]["day"]) != d:
		var has := false
		for id in p["cars"]:
			has = has or int(p["cars"][id]["lvl"]) >= Abil.UNLOCK[0]
		p["quests"] = {"day": d, "list": Quests.daily(p["id"], d, has), "n": {}, "got": [], "pts": 0, "chests": []}
	if int(p["shop"]["day"]) != d:
		p["shop"] = {"day": d, "got": []}
	if int(p["week"]["n"]) != Clock.week(t):
		p["week"] = {"n": Clock.week(t), "got": {}}
	var s := Clock.season(t)
	if int(p["season"]) != s:
		if int(p["total"].get("rank", 0)) > 0 and int(p["best"]) > 0:
			var l := Leagues.of(int(p["best"]))
			mail(p, "Итоги сезона", "Лучшая лига: «%s», %d очков." % [Leagues.ALL[l]["name"], int(p["best"])], Leagues.SEASON[l].duplicate())
		p["mmr"] = Leagues.soft_reset(int(p["mmr"]))
		p["best"] = p["mmr"]
		p["reached"] = Leagues.of(int(p["mmr"]))
		p["season"] = s


static func bad_nick(nick: String) -> String:
	if nick.length() < 3 or nick.length() > 14:
		return "Имя: от 3 до 14 знаков"
	for ch in nick:
		var c := ch.unicode_at(0)
		if not (ch in " _-" or (c >= 48 and c <= 57) or (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or (c >= 0x400 and c <= 0x52f)):
			return "Можно только буквы, цифры, пробел, _ и -"
	if Words.is_rude(nick):
		return "Такое имя не подойдёт"
	return ""


func op_nick(_s, p: Dictionary, a: Dictionary):
	var nick := str(a.get("nick", "")).strip_edges()
	var why := bad_nick(nick)
	if why == "" and store.nicks.get(nick.to_lower(), p["id"]) != p["id"]:
		why = "Имя уже занято"
	if why == "" and int(p.get("renamed", 0)) > 0:
		why = pay(p, Shop.NICK_COST)
	if why != "":
		return why
	p["renamed"] = int(p.get("renamed", 0)) + 1
	p["nick"] = nick
	store.note(p)
	return {}


func op_code_new(_s, p: Dictionary, _a: Dictionary):
	for c in codes.keys():
		if codes[c]["pid"] == p["id"] or int(codes[c]["till"]) < srv.now():
			codes.erase(c)
	var abc := "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
	var code := ""
	var raw: PackedByteArray = srv.crypto.generate_random_bytes(8)
	for b in raw:
		code += abc[b % abc.length()]
	codes[code] = {"pid": p["id"], "till": srv.now() + CODE_LIFE}
	return {"code": code, "life": CODE_LIFE}


# ---------------------------------------------------------------- garage --
func _car(p: Dictionary, a: Dictionary) -> String:
	var id := str(a.get("car", ""))
	return id if p["cars"].has(id) else ""


func op_drive(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	if id == "":
		return "Этой машины нет в гараже"
	p["car"] = id
	return {}


func op_boost(_s, p: Dictionary, a: Dictionary):
	var out := []
	for b in a.get("list", []) if a.get("list", []) is Array else []:
		if Gear.BOOSTERS.has(b) and not b in out and int(p["wallet"].get(b, 0)) > 0 and out.size() < Gear.BOOSTERS_PER_RACE:
			out.append(b)
	p["boost"] = out
	return {}


func op_level(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	if id == "":
		return "Этой машины нет в гараже"
	var c: Dictionary = p["cars"][id]
	var n := clampi(int(a.get("n", 1)), 1, 60)
	n = mini(n, Garage.cap(c) - int(c["lvl"]))
	if n <= 0:
		return "Предел уровня. Нужна следующая звезда"
	var why := pay(p, Garage.levels_cost(int(c["lvl"]), n))
	if why != "":
		return why
	var was := int(c["lvl"])
	c["lvl"] = was + n
	count(p, "lvl", n)
	var opened := []
	for i in Cars.CARS[id]["ab"].size():
		if was < Abil.UNLOCK[i] and int(c["lvl"]) >= Abil.UNLOCK[i]:
			opened.append(Cars.CARS[id]["ab"][i])
	return {"opened": opened}


func op_star(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	if id == "":
		return "Этой машины нет в гараже"
	var c: Dictionary = p["cars"][id]
	var cost := Garage.star_cost(id, int(c["star"]))
	if cost.is_empty():
		return "Все звёзды уже есть"
	var donor := "donor_" + Cars.rarity(id)
	var own := mini(int(c["dup"]), int(cost["copies"]))
	var need := int(cost["copies"]) - own
	if need > int(p["wallet"].get(donor, 0)):
		return "Нужно копий: %d" % int(cost["copies"])
	var pays := {"nuts": cost["nuts"]}
	if need > 0:
		pays[donor] = need
	var why := pay(p, pays)
	if why != "":
		return why
	c["dup"] = int(c["dup"]) - own
	c["star"] = int(c["star"]) + 1
	count(p, "star")
	return {"star": c["star"]}


func op_ability(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	var i := int(a.get("i", 0))
	if id == "" or i < 0 or i >= Cars.CARS[id]["ab"].size():
		return "Нет такой способности"
	var c: Dictionary = p["cars"][id]
	if int(c["lvl"]) < Abil.UNLOCK[i]:
		return "Откроется на %d уровне" % Abil.UNLOCK[i]
	var cost := Garage.ability_cost(int(c["ab"][i]))
	if cost.is_empty():
		return "Способность уже на высшем уровне"
	var why := pay(p, cost)
	if why != "":
		return why
	c["ab"][i] = int(c["ab"][i]) + 1
	count(p, "ability")
	return {}


## Takes spare copies of a car apart.
func op_salvage(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	if id == "":
		return "Этой машины нет в гараже"
	var c: Dictionary = p["cars"][id]
	var n := clampi(int(a.get("n", 1)), 1, 99)
	if int(c["dup"]) < n:
		return "Столько копий нет"
	c["dup"] = int(c["dup"]) - n
	var got := {}
	for k in Garage.SALVAGE[Cars.rarity(id)]:
		got[k] = int(Garage.SALVAGE[Cars.rarity(id)][k]) * n
	give(p, got)
	return {"got": got}


func op_paint(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	var pt := Cars.paint_by_id(str(a.get("paint", "")))
	if id == "" or pt.is_empty():
		return "Нет такой краски"
	if int(pt["volts"]) > 0 and not pt["id"] in p["paints"]:
		var why := pay(p, {"volts": pt["volts"]})
		if why != "":
			return why
		p["paints"].append(pt["id"])
	p["cars"][id]["paint"] = pt["id"]
	return {}


# ------------------------------------------------------------- containers --
func add_car(p: Dictionary, id: String) -> bool:
	if p["cars"].has(id):
		p["cars"][id]["dup"] = int(p["cars"][id]["dup"]) + 1
		return false
	p["cars"][id] = Garage.new_car(id)
	return true


func op_open(_s, p: Dictionary, a: Dictionary):
	var box := str(a.get("box", ""))
	if not Boxes.ALL.has(box):
		return "Нет такого контейнера"
	var b: Dictionary = Boxes.ALL[box]
	var n := 10 if int(a.get("n", 1)) >= 10 else 1
	var free := false
	if bool(a.get("free", false)):
		if not b.has("free_every") or int(p["rust_at"]) > srv.now():
			return "Бесплатный контейнер ещё не приплыл"
		n = 1
		free = true
		p["rust_at"] = srv.now() + int(b["free_every"])
	else:
		# Keys first, volts for the rest.
		var keys := mini(int(p["wallet"].get(b["key"], 0)), n)
		var cost := {b["key"]: keys}
		if keys < n:
			if not b.has("volts"):
				return "Не хватает: %s" % Items.name_of(b["key"]).to_lower()
			cost["volts"] = int(b["volts10"]) if keys == 0 and n == 10 else int(b["volts"]) * (n - keys)
		var why := pay(p, cost)
		if why != "":
			return why
	if not p["pity"].has(box):
		p["pity"][box] = {}
	var feat := Boxes.featured(Clock.season(srv.now())) if b.get("featured", false) else ""
	var out := []
	for i in n:
		var id := Roll.roll(rng, box, p["pity"][box], feat)
		out.append({"car": id, "new": add_car(p, id)})
	count(p, "open", n)
	if box != "rusty":
		count(p, "open_port", n)
	return {"cars": out, "free": free}


# ----------------------------------------------------------------- parts --
func _part(p: Dictionary, a: Dictionary) -> Dictionary:
	return p["parts"].get(str(a.get("uid", "")), {})


func add_part(p: Dictionary, part: Dictionary) -> String:
	var uid := "g%d" % int(p["next"])
	p["next"] = int(p["next"]) + 1
	p["parts"][uid] = part
	return uid


func op_crate(_s, p: Dictionary, a: Dictionary):
	var id := str(a.get("id", ""))
	if not Gear.CRATES.has(id):
		return "Нет такого ящика"
	var n := clampi(int(a.get("n", 1)), 1, 10)
	if p["parts"].size() + n > Gear.BAG_MAX:
		return "Склад полон: разберите лишние детали"
	var why := pay(p, {id: n})
	if why != "":
		return why
	var out := []
	for i in n:
		out.append(add_part(p, Parts.from_crate(rng, id)))
	count(p, "crate", n)
	return {"parts": out}


func op_fit(_s, p: Dictionary, a: Dictionary):
	var q := _part(p, a)
	var id := _car(p, a)
	if q.is_empty() or id == "":
		return "Нет такой детали"
	for u in p["parts"]:
		var o: Dictionary = p["parts"][u]
		if o["car"] == id and o["slot"] == q["slot"]:
			o["car"] = ""
	q["car"] = id
	return {}


func op_unfit(_s, p: Dictionary, a: Dictionary):
	var q := _part(p, a)
	if q.is_empty():
		return "Нет такой детали"
	q["car"] = ""
	return {}


## Fits the best free parts; whole sets are the player's business.
func op_fit_best(_s, p: Dictionary, a: Dictionary):
	var id := _car(p, a)
	if id == "":
		return "Этой машины нет в гараже"
	var n := 0
	for slot in Gear.SLOTS:
		var best := ""
		var now := ""
		for u in p["parts"]:
			var q: Dictionary = p["parts"][u]
			if q["slot"] != slot or not q["car"] in ["", id]:
				continue
			if q["car"] == id:
				now = u
			if best == "" or Parts.score(q) > Parts.score(p["parts"][best]) + 0.0001:
				best = u
		if best != "" and best != now and (now == "" or Parts.score(p["parts"][best]) > Parts.score(p["parts"][now]) + 0.0001):
			if now != "":
				p["parts"][now]["car"] = ""
			p["parts"][best]["car"] = id
			n += 1
	return {"n": n}


func op_part_up(_s, p: Dictionary, a: Dictionary):
	var q := _part(p, a)
	if q.is_empty():
		return "Нет такой детали"
	var n := clampi(int(a.get("n", 1)), 1, 15)
	var done := 0
	var why := ""
	for i in n:
		var cost := Parts.up_cost(q)
		if cost.is_empty():
			why = "Деталь уже на высшем уровне"
			break
		why = pay(p, cost)
		if why != "":
			break
		Parts.up(rng, q)
		done += 1
	if done == 0:
		return why
	count(p, "part", done)
	return {"n": done}


func op_part_lock(_s, p: Dictionary, a: Dictionary):
	var q := _part(p, a)
	if q.is_empty():
		return "Нет такой детали"
	q["lock"] = not bool(q["lock"])
	return {}


func op_part_scrap(_s, p: Dictionary, a: Dictionary):
	var got := {}
	var n := 0
	for u in a.get("uids", []) if a.get("uids", []) is Array else []:
		var q: Dictionary = p["parts"].get(str(u), {})
		if q.is_empty() or q["lock"] or q["car"] != "":
			continue
		var back := Parts.salvage(q)
		for k in back:
			got[k] = int(got.get(k, 0)) + int(back[k])
		p["parts"].erase(str(u))
		n += 1
	if n == 0:
		return "Эти детали стоят на машине или под замком"
	give(p, got)
	return {"got": got, "n": n}


## Boosters are made of materials.
func op_make(_s, p: Dictionary, a: Dictionary):
	var id := str(a.get("id", ""))
	if not Gear.BOOSTERS.has(id):
		return "Нет такого усилителя"
	var n := clampi(int(a.get("n", 1)), 1, 20)
	var cost := {}
	for k in Gear.BOOSTERS[id]["cost"]:
		cost[k] = int(Gear.BOOSTERS[id]["cost"][k]) * n
	var why := pay(p, cost)
	if why != "":
		return why
	give(p, {id: n})
	return {}


# ---------------------------------------------------------------- quests --
func op_quest(_s, p: Dictionary, a: Dictionary):
	var id := str(a.get("id", ""))
	var q: Dictionary = p["quests"]
	if not id in q["list"] or id in q["got"]:
		return "Награда уже получена"
	if int(q["n"].get(id, 0)) < int(Quests.POOL[id]["need"]):
		return "Квест ещё не выполнен"
	q["got"].append(id)
	q["pts"] = int(q["pts"]) + Quests.POINTS
	return {"got": give(p, Quests.POOL[id]["give"].duplicate())}


func op_chest(_s, p: Dictionary, a: Dictionary):
	var i := int(a.get("i", -1))
	var q: Dictionary = p["quests"]
	if i < 0 or i >= Quests.CHESTS.size() or i in q["chests"]:
		return "Награда уже получена"
	if int(q["pts"]) < int(Quests.CHESTS[i]["at"]):
		return "Не хватает активности"
	q["chests"].append(i)
	return {"got": give(p, Quests.CHESTS[i]["give"].duplicate())}


func op_calendar(_s, p: Dictionary, _a: Dictionary):
	var d := Clock.day(srv.now())
	if int(p["cal"]["day"]) == d:
		return "Следующий подарок завтра"
	var what: Dictionary = Quests.CALENDAR[int(p["cal"]["i"]) % Quests.CALENDAR.size()].duplicate()
	p["cal"] = {"i": int(p["cal"]["i"]) + 1, "day": d}
	return {"got": give(p, what)}


func op_chain(_s, p: Dictionary, _a: Dictionary):
	var i := int(p["chain"]["i"])
	if i >= Quests.CHAIN.size():
		return "Все первые шаги пройдены"
	if chain_value(p) < int(Quests.CHAIN[i]["need"]):
		return "Шаг ещё не выполнен"
	p["chain"] = {"i": i + 1, "n": 0}
	return {"got": give(p, Quests.CHAIN[i]["give"].duplicate())}


# ------------------------------------------------------------ shop, mail --
func op_buy(_s, p: Dictionary, a: Dictionary):
	var id := str(a.get("id", ""))
	var it := Shop.by_id(id, p["id"], Clock.day(srv.now()))
	if it.is_empty():
		return "Этого товара сегодня нет"
	var daily := id.begins_with("d_")
	if daily and id in p["shop"]["got"]:
		return "Уже куплено сегодня"
	var why := pay(p, it["cost"])
	if why != "":
		return why
	if daily:
		p["shop"]["got"].append(id)
	return {"got": give(p, it["give"].duplicate())}


func op_mail(_s, p: Dictionary, a: Dictionary):
	var got := {}
	for m in p["mail"]:
		if a.get("id", "") == m["id"] or a.get("id", "") == "all":
			m["new"] = false
			if not m["got"]:
				m["got"] = true
				give(p, m["give"])
				for k in m["give"]:
					got[k] = int(got.get(k, 0)) + int(m["give"][k])
	return {"got": got}


func op_mail_del(_s, p: Dictionary, _a: Dictionary):
	p["mail"] = p["mail"].filter(func(m): return not m["got"])
	return {}


# ---------------------------------------------------------------- tables --
var _top := {}
var _top_at := {}

func op_top(_s, p: Dictionary, a: Dictionary):
	var kind := str(a.get("kind", "players"))
	if not kind in ["players", "allies"]:
		return "Нет такой таблицы"
	if srv.now() - int(_top_at.get(kind, 0)) > 15:
		_top_at[kind] = srv.now()
		_top[kind] = _players_top() if kind == "players" else srv.clans.top()
	var list: Array = _top[kind]
	var me := -1
	var mine: String = p["id"] if kind == "players" else p["ally"]
	for i in list.size():
		if list[i]["id"] == mine:
			me = i
	return {"list": list.slice(0, 100), "me": me, "line": list[me] if me >= 0 else {}, "of": list.size()}


func _players_top() -> Array:
	var s := Clock.season(srv.now())
	var out := []
	for id in store.index:
		var x: Dictionary = store.index[id]
		if int(x["season"]) == s and int(x["mmr"]) > 0:
			out.append({"id": id, "nick": x["nick"], "mmr": x["mmr"], "car": x["car"], "power": x["power"], "tag": srv.clans.tag(x["ally"])})
	out.sort_custom(func(x, y): return x["mmr"] > y["mmr"] or (x["mmr"] == y["mmr"] and x["power"] > y["power"]))
	return out


## Another player's card.
func op_player(_s, _p: Dictionary, a: Dictionary):
	var o: Dictionary = store.player(str(a.get("id", "")))
	if o.is_empty():
		return "Игрок не найден"
	var car: String = o["car"]
	return {"player": {"id": o["id"], "nick": o["nick"], "mmr": o["mmr"], "best": o["best"], "car": car, "c": o["cars"][car],
		"power": Garage.power_of(o, car), "parts": Garage.parts_of(o, car), "cars": o["cars"].size(),
		"race": o["total"].get("race", 0), "win": o["total"].get("win", 0), "tag": srv.clans.tag(o["ally"]), "seen": o["seen"],
		"online": srv.online.has(o["id"])}}
