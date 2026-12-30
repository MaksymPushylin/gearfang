## Alliances: people, requests, chat, common quests, the weekly cup, the shop.
extends RefCounted

const Data := preload("res://scripts/data/alliance.gd")
const Words := preload("res://scripts/data/word_filter.gd")
const Clock := preload("res://scripts/rules/clock.gd")

var srv
var store
var ops


func _init(server) -> void:
	srv = server
	store = server.store
	ops = server.ops


func of(p: Dictionary) -> Dictionary:
	return fresh(store.allies.get(p["ally"], {}))


func tag(id: String) -> String:
	return store.allies[id]["tag"] if store.allies.has(id) else ""


func fresh(a: Dictionary) -> Dictionary:
	if a.is_empty():
		return a
	var d := Clock.day(srv.now())
	if int(a["day"]["n"]) != d:
		a["day"] = {"n": d, "q": {}, "by": {}, "got": {}}
		store.touch_ally(a)
	return a


## Once a minute: when the week is over, the best three get prizes.
func tick() -> void:
	var w := Clock.week(srv.now())
	if int(store.meta.get("week", 0)) == w:
		return
	if store.meta.has("week"):
		var list := top()
		for i in mini(Data.CUP_TOP.size(), list.size()):
			if int(list[i]["pts"]) <= 0:
				break
			for pid in store.allies[list[i]["id"]]["members"]:
				var p: Dictionary = store.player(pid)
				if not p.is_empty():
					ops.mail(p, "Кубок альянсов", "«%s» — %d место за неделю." % [list[i]["name"], i + 1], Data.CUP_TOP[i].duplicate())
					store.touch(p)
	store.meta["week"] = w
	for id in store.allies:
		var a: Dictionary = store.allies[id]
		a["week"] = {"n": w, "pts": 0, "got": {}}
		for pid in a["members"]:
			a["members"][pid]["week"] = 0
		store.touch_ally(a)
	store.touch_index()


func top() -> Array:
	var out := []
	for id in store.allies:
		var a: Dictionary = store.allies[id]
		out.append(_card(a))
	out.sort_custom(func(x, y): return x["pts"] > y["pts"] or (x["pts"] == y["pts"] and x["xp"] > y["xp"]))
	return out


func _card(a: Dictionary) -> Dictionary:
	return {"id": a["id"], "name": a["name"], "tag": a["tag"], "emblem": a["emblem"], "color": a["color"], "lvl": a["lvl"], "xp": a["xp"],
		"n": a["members"].size(), "max": Data.slots(int(a["lvl"])), "pts": a["week"]["pts"], "open": a["open"], "min": a["min"], "desc": a["desc"]}


func view(p: Dictionary, a: Dictionary) -> Dictionary:
	var v := _card(a)
	var list := []
	for pid in a["members"]:
		var m: Dictionary = a["members"][pid]
		var x: Dictionary = store.index.get(pid, {})
		list.append({"id": pid, "nick": x.get("nick", "?"), "mmr": x.get("mmr", 0), "power": x.get("power", 0), "car": x.get("car", "bee"),
			"seen": x.get("seen", 0), "online": srv.online.has(pid), "role": m["role"], "week": m["week"]})
	list.sort_custom(func(x, y): return x["week"] > y["week"] or (x["week"] == y["week"] and x["mmr"] > y["mmr"]))
	v["members"] = list
	v["role"] = a["members"].get(p["id"], {}).get("role", "")
	v["chat"] = a["chat"].filter(func(m): return not m.get("pid", "") in p["hidden"])
	v["day"] = {"q": {}, "got": a["day"]["got"].get(p["id"], []), "mine": a["day"]["by"].get(p["id"], {})}
	for k in Data.daily(int(a["day"]["n"])):
		v["day"]["q"][k] = {"n": int(a["day"]["q"].get(k, 0)), "need": Data.need(k, a["members"].size())}
	v["week"] = {"got": a["week"]["got"].get(p["id"], [])}
	if v["role"] in ["boss", "officer"]:
		v["req"] = a["req"].map(func(pid): return {"id": pid, "nick": store.index.get(pid, {}).get("nick", "?"),
			"mmr": store.index.get(pid, {}).get("mmr", 0), "power": store.index.get(pid, {}).get("power", 0), "car": store.index.get(pid, {}).get("car", "bee")})
	return v


func tell(a: Dictionary, msg: Dictionary, except := "") -> void:
	for pid in a["members"]:
		if pid != except and srv.online.has(pid):
			srv.send(srv.online[pid], msg)


func _changed(a: Dictionary, except := "") -> void:
	store.touch_ally(a)
	tell(a, {"ev": "ally"}, except)


func say(a: Dictionary, pid: String, nick: String, text: String, extra := {}) -> void:
	var m := {"id": int(a["next"]), "pid": pid, "nick": nick, "text": text, "at": srv.now()}
	m.merge(extra)
	a["next"] = int(a["next"]) + 1
	a["chat"].append(m)
	while a["chat"].size() > Data.CHAT_KEEP:
		a["chat"].pop_front()
	store.touch_ally(a)
	for q in a["members"]:
		if srv.online.has(q) and not pid in store.player(q)["hidden"]:
			srv.send(srv.online[q], {"ev": "chat", "msg": m})


# ------------------------------------------------------------------- ops --
func op_ally(_s, p: Dictionary, a: Dictionary):
	if a.has("id"):
		var o: Dictionary = fresh(store.allies.get(str(a["id"]), {}))
		return {"ally": view(p, o)} if not o.is_empty() else "Альянс не найден"
	var mine := of(p)
	return {"ally": view(p, mine) if not mine.is_empty() else {}}


func op_ally_find(_s, _p: Dictionary, a: Dictionary):
	var q := str(a.get("q", "")).strip_edges().to_lower()
	var out := []
	for x in top():
		if q == "" or str(x["name"]).to_lower().contains(q) or str(x["tag"]).to_lower() == q:
			out.append(x)
		if out.size() >= 40:
			break
	return {"list": out}


func _bad_text(name: String, tg: String) -> String:
	if name.length() < Data.NAME_MIN or name.length() > Data.NAME_MAX:
		return "Название: от %d до %d знаков" % [Data.NAME_MIN, Data.NAME_MAX]
	if tg.length() < Data.TAG_LEN[0] or tg.length() > Data.TAG_LEN[1]:
		return "Тег: от %d до %d знаков" % [Data.TAG_LEN[0], Data.TAG_LEN[1]]
	for ch in name + tg:
		if ch.unicode_at(0) < 32 or ch in "<>[]{}\\":
			return "В названии есть недопустимый знак"
	if Words.is_rude(name) or Words.is_rude(tg):
		return "Такое название не подойдёт"
	return ""


func op_ally_new(_s, p: Dictionary, a: Dictionary):
	if p["ally"] != "":
		return "Вы уже в альянсе"
	var name := str(a.get("name", "")).strip_edges()
	var tg := str(a.get("tag", "")).strip_edges().to_upper()
	var why := _bad_text(name, tg)
	for id in store.allies:
		if str(store.allies[id]["name"]).to_lower() == name.to_lower():
			why = "Такой альянс уже есть"
		elif store.allies[id]["tag"] == tg:
			why = "Тег уже занят"
	if why == "":
		why = ops.pay(p, Data.COST)
	if why != "":
		return why
	var c := str(a.get("color", ""))
	var o := {
		"id": "a" + srv.random_hex(5), "name": name, "tag": tg, "emblem": clampi(int(a.get("emblem", 1)), 1, Data.EMBLEMS),
		"color": c if c in Data.COLORS else Data.COLORS[0], "desc": "", "open": true, "min": 0, "made": srv.now(), "xp": 0, "lvl": 1,
		"members": {}, "req": [], "chat": [], "day": {"n": 0, "q": {}, "by": {}, "got": {}},
		"week": {"n": Clock.week(srv.now()), "pts": 0, "got": {}}, "next": 1,
	}
	store.allies[o["id"]] = o
	_enter(o, p, "boss")
	say(o, "", "", "%s создаёт альянс" % p["nick"])
	return {"ally": view(p, fresh(o))}


func _enter(a: Dictionary, p: Dictionary, role := "member") -> void:
	a["members"][p["id"]] = {"role": role, "at": srv.now(), "week": 0}
	a["req"].erase(p["id"])
	p["ally"] = a["id"]
	for id in store.allies:
		if p["id"] in store.allies[id]["req"]:
			store.allies[id]["req"].erase(p["id"])
			store.touch_ally(store.allies[id])
	store.touch(p)
	store.touch_ally(a)
	store.note(p)


func op_ally_join(_s, p: Dictionary, x: Dictionary):
	if p["ally"] != "":
		return "Вы уже в альянсе"
	var a: Dictionary = fresh(store.allies.get(str(x.get("id", "")), {}))
	if a.is_empty():
		return "Альянс не найден"
	if a["members"].size() >= Data.slots(int(a["lvl"])):
		return "В альянсе нет мест"
	if int(p["best"]) < int(a["min"]):
		return "Нужен рейтинг от %d" % int(a["min"])
	if a["open"]:
		_enter(a, p)
		say(a, "", "", "%s вступает в альянс" % p["nick"])
		_changed(a, p["id"])
		return {"ally": view(p, a)}
	if not p["id"] in a["req"]:
		if a["req"].size() >= 30:
			return "У альянса слишком много заявок"
		a["req"].append(p["id"])
		_changed(a)
	return {"asked": true}


func _lead(p: Dictionary, need := "officer") -> Array:
	var a := of(p)
	if a.is_empty():
		return [{}, "Вы не в альянсе"]
	var role: String = a["members"][p["id"]]["role"]
	if role == "boss" or (need == "officer" and role == "officer"):
		return [a, ""]
	return [{}, "Это могут только глава и офицеры" if need == "officer" else "Это может только глава"]


func op_ally_answer(_s, p: Dictionary, x: Dictionary):
	var l := _lead(p)
	if l[1] != "":
		return l[1]
	var a: Dictionary = l[0]
	var pid := str(x.get("pid", ""))
	if not pid in a["req"]:
		return "Заявки уже нет"
	a["req"].erase(pid)
	if bool(x.get("yes", false)):
		var o: Dictionary = store.player(pid)
		if o.is_empty() or o["ally"] != "":
			_changed(a)
			return "Игрок уже в другом альянсе"
		if a["members"].size() >= Data.slots(int(a["lvl"])):
			a["req"].append(pid)
			return "В альянсе нет мест"
		_enter(a, o)
		say(a, "", "", "%s вступает в альянс" % o["nick"])
		srv.push_patch(pid)
	_changed(a, p["id"])
	return {"ally": view(p, a)}


func op_ally_leave(_s, p: Dictionary, _x: Dictionary):
	var a := of(p)
	if a.is_empty():
		return "Вы не в альянсе"
	_remove(a, p)
	return {}


func _remove(a: Dictionary, p: Dictionary) -> void:
	var was: String = a["members"].get(p["id"], {}).get("role", "")
	a["members"].erase(p["id"])
	p["ally"] = ""
	store.touch(p)
	store.note(p)
	if a["members"].is_empty():
		store.drop_ally(a["id"])
		return
	if was == "boss":
		# The oldest officer takes over, or the oldest member.
		var best := ""
		for pid in a["members"]:
			var m: Dictionary = a["members"][pid]
			if best == "" or (m["role"] == "officer" and a["members"][best]["role"] != "officer") \
					or (m["role"] == a["members"][best]["role"] and int(m["at"]) < int(a["members"][best]["at"])):
				best = pid
		a["members"][best]["role"] = "boss"
		say(a, "", "", "Новый глава: %s" % store.index[best]["nick"])
	say(a, "", "", "%s покидает альянс" % p["nick"])
	_changed(a)


func op_ally_kick(_s, p: Dictionary, x: Dictionary):
	var l := _lead(p)
	if l[1] != "":
		return l[1]
	var a: Dictionary = l[0]
	var pid := str(x.get("pid", ""))
	if not a["members"].has(pid) or pid == p["id"]:
		return "Такого участника нет"
	if a["members"][pid]["role"] == "boss" or (a["members"][pid]["role"] == "officer" and a["members"][p["id"]]["role"] != "boss"):
		return "Не хватает прав"
	_remove(a, store.player(pid))
	srv.push_patch(pid)
	return {"ally": view(p, a)}


func op_ally_role(_s, p: Dictionary, x: Dictionary):
	var l := _lead(p, "boss")
	if l[1] != "":
		return l[1]
	var a: Dictionary = l[0]
	var pid := str(x.get("pid", ""))
	var role := str(x.get("role", ""))
	if not a["members"].has(pid) or pid == p["id"] or not Data.ROLES.has(role):
		return "Такого участника нет"
	a["members"][pid]["role"] = role
	if role == "boss":
		a["members"][p["id"]]["role"] = "officer"
	say(a, "", "", "%s: теперь %s" % [store.index[pid]["nick"], str(Data.ROLES[role]).to_lower()])
	_changed(a, p["id"])
	return {"ally": view(p, a)}


func op_ally_edit(_s, p: Dictionary, x: Dictionary):
	var l := _lead(p)
	if l[1] != "":
		return l[1]
	var a: Dictionary = l[0]
	var desc := str(x.get("desc", a["desc"])).strip_edges().substr(0, Data.DESC_MAX)
	if Words.is_rude(desc):
		return "В описании есть грубое слово"
	a["desc"] = desc
	a["open"] = bool(x.get("open", a["open"]))
	a["min"] = clampi(int(x.get("min", a["min"])), 0, 3000)
	a["emblem"] = clampi(int(x.get("emblem", a["emblem"])), 1, Data.EMBLEMS)
	if str(x.get("color", "")) in Data.COLORS:
		a["color"] = str(x["color"])
	_changed(a, p["id"])
	return {"ally": view(p, a)}


func op_chat(s, p: Dictionary, x: Dictionary):
	var a := of(p)
	if a.is_empty():
		return "Вы не в альянсе"
	var text := str(x.get("text", "")).strip_edges().substr(0, Data.CHAT_MAX)
	if text == "":
		return "Пустое сообщение"
	if Time.get_ticks_msec() - s.said < 900:
		return "Не так быстро"
	s.said = Time.get_ticks_msec()
	say(a, p["id"], p["nick"], Words.mask(text))
	return {}


## Hide somebody's messages for yourself, or show them again.
func op_hide(_s, p: Dictionary, x: Dictionary):
	var pid := str(x.get("pid", ""))
	if pid in p["hidden"]:
		p["hidden"].erase(pid)
	elif p["hidden"].size() < 100 and store.index.has(pid):
		p["hidden"].append(pid)
	return {"hidden": p["hidden"]}


func op_report(_s, p: Dictionary, x: Dictionary):
	var a := of(p)
	for m in a.get("chat", []):
		if int(m["id"]) == int(x.get("id", -1)):
			var f := FileAccess.open(store.dir + "/reports.jsonl", FileAccess.READ_WRITE if FileAccess.file_exists(store.dir + "/reports.jsonl") else FileAccess.WRITE)
			f.seek_end()
			f.store_line(JSON.stringify({"at": srv.now(), "by": p["id"], "ally": a["id"], "msg": m}))
			return {}
	return "Сообщение уже удалено"


func op_donate(_s, p: Dictionary, _x: Dictionary):
	var a := of(p)
	if a.is_empty():
		return "Вы не в альянсе"
	var mine: Dictionary = a["day"]["by"].get(p["id"], {})
	if int(mine.get("don", 0)) >= Data.DONATE_PER_DAY:
		return "Сегодня взносов больше нет"
	var why: String = ops.pay(p, Data.DONATE)
	if why != "":
		return why
	mine["don"] = int(mine.get("don", 0)) + 1
	a["day"]["by"][p["id"]] = mine
	ops.give(p, {"badge": Data.DONATE_BADGES})
	ops.count(p, "donate")
	_xp(a, Data.DONATE_XP)
	_changed(a, p["id"])
	return {"ally": view(p, a), "got": {"badge": Data.DONATE_BADGES}}


func _xp(a: Dictionary, n: int) -> void:
	a["xp"] = int(a["xp"]) + n
	while int(a["lvl"]) < Data.LEVEL_MAX and int(a["xp"]) >= Data.level_need(int(a["lvl"])):
		a["xp"] = int(a["xp"]) - Data.level_need(int(a["lvl"]))
		a["lvl"] = int(a["lvl"]) + 1
		say(a, "", "", "Альянс достиг %d уровня" % int(a["lvl"]))


## A member has finished a race.
func raced(p: Dictionary, stat: Dictionary, place: int, ranked: bool) -> int:
	var a := of(p)
	if a.is_empty():
		return 0
	var today := Data.daily(int(a["day"]["n"]))
	var mine: Dictionary = a["day"]["by"].get(p["id"], {})
	for k in today:
		var n := int(stat.get(k, 0))
		if n <= 0:
			continue
		var before := int(a["day"]["q"].get(k, 0))
		var need := Data.need(k, a["members"].size())
		a["day"]["q"][k] = before + n
		mine[k] = int(mine.get(k, 0)) + n
		if before < need and before + n >= need:
			_xp(a, Data.QUEST_XP)
			say(a, "", "", "Квест выполнен: %s" % str(Data.QUESTS[k]["text"]).to_lower())
	a["day"]["by"][p["id"]] = mine
	var pts := 0
	if ranked:
		pts = Data.CUP_POINTS[clampi(place - 1, 0, 5)]
		a["week"]["pts"] = int(a["week"]["pts"]) + pts
		a["members"][p["id"]]["week"] = int(a["members"][p["id"]]["week"]) + pts
		_xp(a, 4)
	_changed(a, p["id"])
	return pts


func op_ally_quest(_s, p: Dictionary, x: Dictionary):
	var a := of(p)
	var k := str(x.get("key", ""))
	if a.is_empty() or not k in Data.daily(int(a["day"]["n"])):
		return "Такого квеста сегодня нет"
	if int(a["day"]["q"].get(k, 0)) < Data.need(k, a["members"].size()):
		return "Квест ещё не выполнен"
	if int(a["day"]["by"].get(p["id"], {}).get(k, 0)) <= 0:
		return "Награда только тем, кто помогал"
	var got: Array = a["day"]["got"].get(p["id"], [])
	if k in got:
		return "Награда уже получена"
	got.append(k)
	a["day"]["got"][p["id"]] = got
	store.touch_ally(a)
	return {"got": ops.give(p, Data.QUEST_GIVE.duplicate()), "ally": view(p, a)}


func op_ally_cup(_s, p: Dictionary, x: Dictionary):
	var a := of(p)
	var i := int(x.get("i", -1))
	if a.is_empty() or i < 0 or i >= Data.CUP_STEPS.size():
		return "Нет такой награды"
	if int(a["week"]["pts"]) < int(Data.CUP_STEPS[i]["at"]):
		return "Альянс ещё не набрал очки"
	if int(a["members"][p["id"]]["week"]) <= 0:
		return "Награда только тем, кто принёс очки"
	var got: Array = a["week"]["got"].get(p["id"], [])
	if i in got:
		return "Награда уже получена"
	got.append(i)
	a["week"]["got"][p["id"]] = got
	store.touch_ally(a)
	return {"got": ops.give(p, Data.CUP_STEPS[i]["give"].duplicate()), "ally": view(p, a)}


func op_ally_buy(_s, p: Dictionary, x: Dictionary):
	if p["ally"] == "":
		return "Лавка работает только для альянса"
	for it in Data.SHOP:
		if it["id"] == str(x.get("id", "")):
			var n := int(p["week"]["got"].get(it["id"], 0))
			if n >= int(it["limit"]):
				return "На этой неделе больше нельзя"
			var why: String = ops.pay(p, {"badge": it["cost"]})
			if why != "":
				return why
			p["week"]["got"][it["id"]] = n + 1
			return {"got": ops.give(p, it["give"].duplicate())}
	return "Нет такого товара"
