## Who races with whom, rooms with friends, and the races that are running.
extends RefCounted

const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")
const Wire := preload("res://scripts/net/wire.gd")
const Tracks := preload("res://scripts/data/tracks.gd")
const Leagues := preload("res://scripts/data/leagues.gd")
const Garage := preload("res://scripts/rules/garage.gd")
const Rating := preload("res://scripts/rules/rating.gd")
const Rewards := preload("res://scripts/rules/rewards.gd")
const Clock := preload("res://scripts/rules/clock.gd")

const SEATS := 6
const WAIT := 7.0                  # seconds in the queue before bots fill the grid
const LOAD_WAIT := 20.0            # how long the start waits for slow phones
const ROOM_WAIT := 120.0           # how long a place in a room waits for someone without a connection
const BOT_NICKS := ["Gravel", "Turbina", "nitro_kid", "Drifta", "Поворот", "Karbon", "SlowPoke", "Boost77", "Хвостовой", "Apex", "Рулевой",
	"MudLord", "Skid", "Volt9", "Пит-стоп", "Хорнет", "Rustbucket", "Wolfgang", "Koleso", "Zefir", "Obgon", "Piston", "Искра", "Lynx",
	"Подрезов", "Clutch", "Hairpin", "Torque", "Шиномонтаж", "Brix", "Комета", "Slider", "Vantus", "Гайка-13", "Redline", "Marlen", "Oversteer",
	"Прицеп", "Quokka", "Фара", "Bumper", "Zhiga", "Gromozeka", "Лимон", "Vetrolom", "Kerb", "Paddock", "Барсук"]


class Seat:
	var pid := ""
	var sess = null
	var idx := 0
	var ready := false
	var gone := false
	var ack := 0
	var queue: Array = []
	var steer := 0
	var btn := 0
	var heard := 0                 # ticks since the last input
	var emote_at := 0


class Room:
	var id := ""
	var mode := "rank"
	var track := ""
	var seed_ := 0
	var entries: Array = []
	var seats: Array = []
	var sim
	var state := "load"
	var since := 0.0
	var events: Array = []


var srv
var store
var queue := {}                    # pid -> {since, mmr, power}
var lobbies := {}                  # code -> {code, host, track, bots, list}
var rooms := {}                    # id -> Room
var where := {}                    # pid -> room id while the race is on
var rng := RandomNumberGenerator.new()
var _acc := 0.0
var _match_t := 0.0
var steps := 0
var busy_us := 0
var away := {}                     # who of the rooms has no connection -> seconds left
var speed := 1.0                   # tests run races faster


func _init(server) -> void:
	srv = server
	store = server.store
	rng.randomize()
	if server.dev and OS.get_environment("GF_SPEED") != "":
		speed = float(OS.get_environment("GF_SPEED"))


# ----------------------------------------------------------------- queue --
func op_queue(s, p: Dictionary, _a: Dictionary):
	if where.has(p["id"]):
		return "Вы уже в гонке"
	_quit_lobby(p["id"])
	queue[p["id"]] = {"since": 0.0, "mmr": int(p["mmr"]), "power": Garage.power_of(p, p["car"])}
	s.waiting = true
	return {"wait": WAIT}


func op_queue_off(s, p: Dictionary, _a: Dictionary):
	queue.erase(p["id"])
	s.waiting = false
	return {}


func _match() -> void:
	var ids := queue.keys()
	ids.sort_custom(func(a, b): return queue[a]["since"] > queue[b]["since"])
	for id in ids:
		if not queue.has(id):
			continue
		var q: Dictionary = queue[id]
		var p: Dictionary = store.player(id)
		# The first two races are against slow computer drivers only.
		if int(p["total"].get("rank", 0)) < 2:
			if q["since"] > 1.5:
				start([id], "rank", "", true, true)
			continue
		var near := [id]
		var reach: float = 150.0 + float(q["since"]) * 60.0
		for o in ids:
			if o != id and queue.has(o) and near.size() < SEATS and absf(queue[o]["mmr"] - q["mmr"]) <= reach \
					and int(store.player(o)["total"].get("rank", 0)) >= 2:
				near.append(o)
		if near.size() == SEATS or q["since"] >= WAIT:
			start(near, "rank", "", true)


## Puts the people on the grid, fills the rest with bots and tells everybody.
func start(pids: Array, mode: String, track := "", bots := true, easy := false) -> void:
	var r := Room.new()
	r.id = srv.random_hex(4)
	r.mode = mode
	r.seed_ = rng.randi() & 0x7fffffff
	var mmr := 0
	var power := 0
	var league := 9
	var last := ""
	for pid in pids:
		var p: Dictionary = store.player(pid)
		mmr += int(p["mmr"])
		power += Garage.power_of(p, p["car"])
		league = mini(league, Leagues.of(int(p["best"])))
		if not p["log"].is_empty():
			last = p["log"][0].get("track", "")
	mmr /= pids.size()
	power /= pids.size()
	if track == "" or not Tracks.TRACKS.has(track):
		var open := Tracks.open_for(league)
		if open.size() > 1:
			open.erase(last)
		track = open[rng.randi() % open.size()]
	r.track = track
	for pid in pids:
		var p: Dictionary = store.player(pid)
		var use := []
		if mode == "rank":
			for b in p["boost"].duplicate():
				if int(p["wallet"].get(b, 0)) > 0:
					p["wallet"][b] = int(p["wallet"][b]) - 1
					use.append(b)
				if int(p["wallet"].get(b, 0)) <= 0:
					p["boost"].erase(b)
			store.touch(p)
		var e := Garage.entry(p, p["car"], use)
		e["tag"] = srv.clans.tag(p["ally"])
		r.entries.append(e)
	if bots:
		var names := BOT_NICKS.duplicate()
		while r.entries.size() < SEATS:
			var nick: String = names.pop_at(rng.randi() % names.size())
			var e := Garage.bot_entry(rng, power, maxi(0, mmr + rng.randi_range(-60, 60)), nick)
			if easy:
				e["skill"] = rng.randf_range(0.10, 0.30)
			r.entries.append(e)
	# The grid is drawn by lot.
	for i in range(r.entries.size() - 1, 0, -1):
		var j := rng.randi() % (i + 1)
		var t: Dictionary = r.entries[i]
		r.entries[i] = r.entries[j]
		r.entries[j] = t
	r.sim = Sim.new(track, r.entries, r.seed_)
	for i in r.entries.size():
		if r.entries[i]["bot"]:
			continue
		var st := Seat.new()
		st.pid = r.entries[i]["pid"]
		st.idx = i
		st.sess = srv.online.get(st.pid)
		r.seats.append(st)
		where[st.pid] = r.id
		queue.erase(st.pid)
		if st.sess != null:
			st.sess.room = r
			st.sess.seat = st
			st.sess.waiting = false
			srv.send(st.sess, hello(r, st))
			srv.push_patch(st.pid)
	rooms[r.id] = r


func hello(r: Room, st: Seat) -> Dictionary:
	var m := {"ev": "race", "id": r.id, "mode": r.mode, "track": r.track, "seed": r.seed_, "you": st.idx, "entries": r.entries}
	if r.state != "load":
		# Somebody comes back into a running race.
		m["late"] = {"pk": Array(r.sim.pk_type), "pt": Array(r.sim.pk_t).map(func(x): return snappedf(x, 0.1)),
			"haz": r.sim.hazs.map(func(h): return [Sim.E.HAZ, h.id & 0xffff, h.kind, h.src, h.s, h.d, h.r, h.half, h.life])}
	return m


func rejoin(s, p: Dictionary) -> bool:
	if not where.has(p["id"]):
		return false
	var r: Room = rooms[where[p["id"]]]
	for st in r.seats:
		if st.pid == p["id"]:
			st.sess = s
			st.gone = false
			st.queue.clear()
			s.room = r
			s.seat = st
			srv.send(s, hello(r, st))
			return true
	return false


func op_ready(s, _p: Dictionary, _a: Dictionary):
	if s.seat != null:
		s.seat.ready = true
	return {}


func op_race_leave(s, p: Dictionary, _a: Dictionary):
	if s.seat != null:
		s.seat.gone = true
		s.seat.ready = true
		s.seat.sess = null
		where.erase(p["id"])
	s.room = null
	s.seat = null
	return {}


func op_emote(s, _p: Dictionary, a: Dictionary):
	if s.room == null or Time.get_ticks_msec() - s.seat.emote_at < 2000:
		return {}
	s.seat.emote_at = Time.get_ticks_msec()
	for st in s.room.seats:
		if st.sess != null:
			srv.send(st.sess, {"ev": "emote", "idx": s.seat.idx, "i": clampi(int(a.get("i", 0)), 0, 11)})
	return {}


func lost(s) -> void:
	if s.seat != null:
		s.seat.sess = null
		s.seat.ready = true
	if s.pid != "":
		queue.erase(s.pid)
		# The place in a room is kept: people leave the game to send the code to a friend.
		if room_code(s.pid) != "":
			away[s.pid] = ROOM_WAIT
			seen_change.call_deferred(s.pid)


func input(s, b: PackedByteArray) -> void:
	if s.seat == null or b.size() != 5 or b[0] != Wire.INPUT:
		return
	var st: Seat = s.seat
	if st.queue.size() < 60:
		var steer := b.decode_s8(3)
		st.queue.append([b.decode_u16(1), steer, b[4]])
	st.heard = 0


# ------------------------------------------------------------------ loop --
func process(delta: float) -> void:
	for pid in away.keys():
		away[pid] -= delta
		if away[pid] <= 0.0:
			_quit_lobby(pid)
	_match_t += delta
	for id in queue:
		queue[id]["since"] += delta
	if _match_t >= 0.4:
		_match_t = 0.0
		if not queue.is_empty():
			_match()
	_acc = minf(_acc + delta * speed, 0.25 * speed)
	while _acc >= Sim.DT:
		_acc -= Sim.DT
		var t0 := Time.get_ticks_usec()
		for id in rooms.keys():
			_step(rooms[id])
		if not rooms.is_empty():
			steps += rooms.size()
			busy_us += Time.get_ticks_usec() - t0


func _step(r: Room) -> void:
	if r.state == "load":
		r.since += Sim.DT
		var all := true
		for st in r.seats:
			all = all and st.ready
		if all or r.since > LOAD_WAIT:
			r.state = "run"
		return
	for c in r.sim.cars:
		if c.bot:
			Bot.think(r.sim, c)
	for st in r.seats:
		var c = r.sim.cars[st.idx]
		st.heard += 1
		if st.gone or st.sess == null or st.heard > 60:
			# Away or silent for two seconds: the computer drives until they are back.
			Bot.think(r.sim, c)
			while not st.queue.is_empty():
				st.ack = st.queue.pop_front()[0]
			continue
		var press := 0
		while st.queue.size() > 5:
			var skip: Array = st.queue.pop_front()
			press |= skip[2] & Sim.B_PRESS
			st.ack = skip[0]
		if not st.queue.is_empty():
			var q: Array = st.queue.pop_front()
			st.ack = q[0]
			st.steer = q[1]
			st.btn = q[2] & ~Sim.B_PRESS
			press |= q[2] & Sim.B_PRESS
		c.steer = st.steer
		c.btn = st.btn | press
	r.sim.step()
	r.events.append_array(r.sim.events)
	r.sim.events.clear()
	if r.sim.tick % 2 == 0 or r.sim.over:
		var body: PackedByteArray = r.sim.pack()
		body.append_array(Wire.events(r.events))
		r.events.clear()
		for st in r.seats:
			if st.sess != null and not st.gone:
				var head := PackedByteArray([Wire.SNAP, 0, 0, mini(255, st.queue.size())])
				head.encode_u16(1, st.ack)
				head.append_array(body)
				st.sess.ws.send(head, WebSocketPeer.WRITE_MODE_BINARY)
	if r.sim.over:
		_finish(r)


# --------------------------------------------------------------- results --
func _finish(r: Room) -> void:
	rooms.erase(r.id)
	var res: Array = r.sim.results()
	var deltas := Rating.deltas(res.map(func(x): return r.entries[x["idx"]]["mmr"]))
	var table := []
	for i in res.size():
		var x: Dictionary = res[i]
		var e: Dictionary = r.entries[x["idx"]]
		table.append({"idx": x["idx"], "pid": x["pid"], "nick": x["nick"], "tag": e.get("tag", ""), "model": x["model"], "paint": e["paint"], "bot": x["bot"],
			"place": x["place"], "time": x["time"], "hits": x["stat"]["hits"], "wrecks": x["stat"]["wrecks"], "mmr": e["mmr"]})
	for i in res.size():
		var x: Dictionary = res[i]
		if x["bot"]:
			continue
		var p: Dictionary = store.player(x["pid"])
		var e: Dictionary = r.entries[x["idx"]]
		var out := {"ev": "result", "mode": r.mode, "track": r.track, "place": x["place"], "table": table, "you": x["idx"], "stat": x["stat"]}
		var st: Dictionary = x["stat"].duplicate()
		st.merge({"race": 1, "win": 1 if x["place"] == 1 else 0, "top3": 1 if x["place"] <= 3 else 0,
			"clean": 1 if int(x["stat"]["wrecked"]) == 0 and x["time"] > 0.0 else 0})
		if r.mode == "rank":
			_rank(p, x, e, int(deltas[i]), st, out)
		srv.clans.raced(p, st, int(x["place"]), r.mode == "rank")
		store.touch(p)
		where.erase(p["id"])
		var s = srv.online.get(p["id"])
		if s != null:
			if s.room == r:
				s.room = null
				s.seat = null
			else:
				out["late"] = true
			srv.send(s, out)
			srv.push_patch(p["id"])


func _rank(p: Dictionary, x: Dictionary, e: Dictionary, d: int, st: Dictionary, out: Dictionary) -> void:
	for k in ["race", "win", "top3", "clean", "hits", "wrecks", "picks", "nitro", "abil", "overtakes", "drift"]:
		srv.ops.count(p, k, int(st[k]))
	p["total"]["rank"] = int(p["total"].get("rank", 0)) + 1
	if d < 0 and "insure" in e["fx"]:
		d = int(d / 2.0)
		out["insured"] = true
	var was := int(p["mmr"])
	p["mmr"] = maxi(0, was + d)
	p["best"] = maxi(int(p["best"]), int(p["mmr"]))
	out["mmr"] = p["mmr"]
	out["delta"] = int(p["mmr"]) - was
	var ally: Dictionary = store.allies.get(p["ally"], {})
	out["give"] = srv.ops.give(p, Rewards.race(rng, int(x["place"]), was, int(ally.get("lvl", 0)), "magnet" in e["fx"]))
	var l := Leagues.of(int(p["best"]))
	while int(p["reached"]) < l:
		p["reached"] = int(p["reached"]) + 1
		out["league"] = p["reached"]
		var g: Dictionary = Leagues.REACH[p["reached"]].duplicate()
		srv.ops.give(p, g)
		out["league_give"] = g
	var day := Clock.day(srv.now())
	if int(x["place"]) == 1 and int(p["win_day"]) != day:
		p["win_day"] = day
		out["first_win"] = srv.ops.give(p, Rewards.FIRST_WIN.duplicate())
	var c: Dictionary = p["cars"].get(x["model"], {})
	if not c.is_empty():
		c["races"] = int(c["races"]) + 1
		c["wins"] = int(c["wins"]) + (1 if x["place"] == 1 else 0)
	p["log"].push_front({"at": srv.now(), "track": out["track"], "place": x["place"], "d": out["delta"], "car": x["model"]})
	while p["log"].size() > 20:
		p["log"].pop_back()
	store.note(p)


# --------------------------------------------------------------- lobbies --
func _lobby_of(pid: String) -> Dictionary:
	for c in lobbies:
		if pid in lobbies[c]["list"]:
			return lobbies[c]
	return {}


func room_code(pid: String) -> String:
	return str(_lobby_of(pid).get("code", ""))


func _tell_lobby(l: Dictionary) -> void:
	var seats := []
	for pid in l["list"]:
		var p: Dictionary = store.player(pid)
		seats.append({"id": pid, "nick": p["nick"], "car": p["car"], "paint": p["cars"][p["car"]]["paint"], "power": Garage.power_of(p, p["car"]), "tag": srv.clans.tag(p["ally"]),
			"away": not srv.online.has(pid)})
	for pid in l["list"]:
		if srv.online.has(pid):
			srv.send(srv.online[pid], {"ev": "lobby", "lobby": {"code": l["code"], "host": l["host"], "track": l["track"], "bots": l["bots"], "seats": seats}})


func _quit_lobby(pid: String) -> void:
	away.erase(pid)
	var l := _lobby_of(pid)
	if l.is_empty():
		return
	l["list"].erase(pid)
	if srv.online.has(pid):
		srv.send(srv.online[pid], {"ev": "lobby", "lobby": {}})
	if l["list"].is_empty():
		lobbies.erase(l["code"])
		return
	if l["host"] == pid:
		l["host"] = l["list"][0]
	_tell_lobby(l)


func op_lobby_new(_s, p: Dictionary, _a: Dictionary):
	if where.has(p["id"]):
		return "Вы уже в гонке"
	queue.erase(p["id"])
	_quit_lobby(p["id"])
	var code := ""
	while code == "" or lobbies.has(code):
		code = "%04d" % rng.randi_range(1000, 9999)
	lobbies[code] = {"code": code, "host": p["id"], "track": "port", "bots": true, "list": [p["id"]]}
	_tell_lobby(lobbies[code])
	return {"code": code}


func op_lobby_join(_s, p: Dictionary, a: Dictionary):
	var l: Dictionary = lobbies.get(str(a.get("code", "")), {})
	if l.is_empty():
		return "Комнаты с таким кодом нет"
	if p["id"] in l["list"]:
		return {}
	if where.has(p["id"]):
		return "Вы уже в гонке"
	if l["list"].size() >= SEATS:
		return "В комнате нет мест"
	queue.erase(p["id"])
	_quit_lobby(p["id"])
	l["list"].append(p["id"])
	_tell_lobby(l)
	return {}


func op_lobby_leave(_s, p: Dictionary, _a: Dictionary):
	_quit_lobby(p["id"])
	return {}


func op_lobby_set(_s, p: Dictionary, a: Dictionary):
	var l := _lobby_of(p["id"])
	if l.is_empty() or l["host"] != p["id"]:
		return "Настройки меняет хозяин комнаты"
	if Tracks.TRACKS.has(a.get("track", "")):
		l["track"] = a["track"]
	l["bots"] = bool(a.get("bots", l["bots"]))
	_tell_lobby(l)
	return {}


func op_lobby_go(_s, p: Dictionary, _a: Dictionary):
	var l := _lobby_of(p["id"])
	if l.is_empty() or l["host"] != p["id"]:
		return "Старт даёт хозяин комнаты"
	var here: Array = l["list"].filter(func(x): return srv.online.has(x))
	if here.size() < 2 and not l["bots"]:
		return "Нужен хотя бы один соперник"
	start(here, "friend", l["track"], l["bots"])
	return {}


## Calls the alliance into the room: a message with a button.
func op_lobby_call(s, p: Dictionary, _a: Dictionary):
	var l := _lobby_of(p["id"])
	var a: Dictionary = srv.clans.of(p)
	if l.is_empty() or a.is_empty():
		return "Нужны комната и альянс"
	if Time.get_ticks_msec() - s.called < 20000:
		return "Приглашение уже отправлено"
	s.called = Time.get_ticks_msec()
	srv.clans.say(a, p["id"], p["nick"], "Зову в заезд: %s" % Tracks.TRACKS[l["track"]]["name"], {"room": l["code"]})
	return {}


## The car changed: the room must see it.
func seen_change(pid: String) -> void:
	var l := _lobby_of(pid)
	if not l.is_empty():
		_tell_lobby(l)
