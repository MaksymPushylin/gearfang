## The game server: one WebSocket per phone. Text frames are JSON requests
## {rq, op, ...} answered with {rq, ok | err, patch}; binary frames belong to races.
## Environment: GF_PORT (8096), GF_DATA, GF_BACKUP, GF_DEV=1 opens test commands.
extends SceneTree

const Store := preload("res://scripts/server/store.gd")
const Ops := preload("res://scripts/server/ops.gd")
const Clans := preload("res://scripts/server/clans.gd")
const Races := preload("res://scripts/server/races.gd")
const Wire := preload("res://scripts/net/wire.gd")
const Garage := preload("res://scripts/rules/garage.gd")
const Cars := preload("res://scripts/data/cars.gd")

## What of the document the phone gets.
const OPEN := ["id", "nick", "wallet", "cars", "parts", "car", "boost", "mmr", "best", "season", "reached", "ally", "quests", "cal", "chain", "pity",
	"rust_at", "mail", "shop", "total", "paints", "log", "week", "win_day", "renamed", "hidden"]


## Someone who has not entered yet and says nothing for so long is gone, ms. The
## start screen itself pings every three seconds: a name can be chosen for an hour.
const SILENT := 20000


class Sess:
	var ws: WebSocketPeer
	var pid := ""
	var room = null
	var seat = null
	var waiting := false
	var heard := 0                 # when the last packet came, ms
	var budget := 40.0
	var said := -9999
	var called := -99999
	var tries := 0
	var seen := {}


var tcp := TCPServer.new()
var crypto := Crypto.new()
var store
var ops
var clans
var races
var sessions: Array = []
var online := {}                   # player id -> Sess
var dev := false
var shift := 0                     # seconds added to the clock (tests)
var _flush_t := 0.0
var _minute_t := 0.0
var _backup_t := 0.0
var _stat_t := 0.0


func _init() -> void:
	Engine.max_fps = 120
	dev = OS.get_environment("GF_DEV") == "1"
	store = Store.new(OS.get_environment("GF_DATA"))
	ops = Ops.new(self)
	clans = Clans.new(self)
	races = Races.new(self)
	var port := int(OS.get_environment("GF_PORT")) if OS.get_environment("GF_PORT") != "" else 8096
	var err := tcp.listen(port, "*")
	if err != OK:
		printerr("server: port %d: %s" % [port, error_string(err)])
		quit(1)
		return
	clans.tick()
	_backup()
	print("server: listening on %d%s" % [port, ", test commands are open" if dev else ""])


func now() -> int:
	return int(Time.get_unix_time_from_system()) + shift


func random_hex(bytes: int) -> String:
	return crypto.generate_random_bytes(bytes).hex_encode()


func _backup() -> void:
	var to := OS.get_environment("GF_BACKUP")
	if to != "":
		store.backup(to, Time.get_datetime_string_from_system(true).replace(":", "").replace("-", ""))


func _process(delta: float) -> bool:
	while tcp.is_connection_available():
		var s := Sess.new()
		s.ws = WebSocketPeer.new()
		s.ws.inbound_buffer_size = 1 << 16
		s.ws.outbound_buffer_size = 1 << 20
		s.ws.max_queued_packets = 512
		s.ws.heartbeat_interval = 15.0
		s.heard = Time.get_ticks_msec()
		var c := tcp.take_connection()
		c.set_no_delay(true)
		if s.ws.accept_stream(c) == OK:
			sessions.append(s)
	for s in sessions.duplicate():
		_poll(s, delta)
	races.process(delta)
	_flush_t += delta
	if _flush_t > 4.0:
		_flush_t = 0.0
		store.flush(online, now())
	_minute_t += delta
	if _minute_t > 60.0:
		_minute_t = 0.0
		clans.tick()
		for pid in online:
			var p: Dictionary = store.player(pid)
			ops.fresh(p)
			store.touch(p)
			push_patch(pid)
	_backup_t += delta
	if _backup_t > 3600.0:
		_backup_t = 0.0
		_backup()
	_stat_t += delta
	if _stat_t > 300.0:
		_stat_t = 0.0
		if races.steps > 0:
			print("server: %d online, %d races, %d us per race step" % [online.size(), races.rooms.size(), races.busy_us / races.steps])
			races.steps = 0
			races.busy_us = 0
	return false


func _finalize() -> void:
	if store != null:
		store.flush({}, now())


func _poll(s: Sess, delta: float) -> void:
	s.ws.poll()
	var st := s.ws.get_ready_state()
	if st == WebSocketPeer.STATE_CLOSED or (s.pid == "" and Time.get_ticks_msec() - s.heard > SILENT):
		_drop(s)
		return
	s.budget = minf(40.0, s.budget + delta * 12.0)
	while s.ws.get_available_packet_count() > 0:
		var b := s.ws.get_packet()
		s.heard = Time.get_ticks_msec()
		if not s.ws.was_string_packet():
			races.input(s, b)
			continue
		s.budget -= 1.0
		if s.budget < 0.0:
			s.ws.close(1008, "too fast")
			return
		var m = JSON.parse_string(b.get_string_from_utf8())
		if m is Dictionary and m.has("op"):
			_handle(s, Wire.ints(m))


func _drop(s: Sess) -> void:
	races.lost(s)
	sessions.erase(s)
	if s.pid != "" and online.get(s.pid) == s:
		online.erase(s.pid)
		var p: Dictionary = store.player(s.pid)
		p["seen"] = now()
		store.note(p)
		store.touch(p)
	s.ws.close()


func send(s: Sess, m: Dictionary) -> void:
	if s != null and s.ws.get_ready_state() == WebSocketPeer.STATE_OPEN:
		s.ws.send_text(JSON.stringify(m))


## What changed in the player's document since the phone last heard of it.
func patch(s: Sess, p: Dictionary) -> Dictionary:
	var out := {}
	for k in OPEN:
		var v = p.get(k)
		if k == "cars" or k == "parts":
			var was: Dictionary = s.seen.get(k, {})
			var d := {}
			for id in v:
				var h := hash(v[id])
				if was.get(id, 0) != h:
					was[id] = h
					d[id] = v[id]
			for id in was.keys():
				if not v.has(id):
					was.erase(id)
					d[id] = null
			s.seen[k] = was
			if not d.is_empty():
				out[k] = d
		else:
			var h := hash(v)
			if s.seen.get(k, 0) != h:
				s.seen[k] = h
				out[k] = v
	# The letters of the alliance for the number plate; they live in the alliance, not in the player.
	var tg: String = clans.tag(p["ally"])
	if str(s.seen.get("tag", "?")) != tg:
		s.seen["tag"] = tg
		out["tag"] = tg
	return out


func push_patch(pid: String) -> void:
	var s = online.get(pid)
	if s == null:
		return
	var d := patch(s, store.player(pid))
	if not d.is_empty():
		send(s, {"ev": "patch", "patch": d})


func _handle(s: Sess, m: Dictionary) -> void:
	var rq = m.get("rq", 0)
	var op := str(m["op"])
	var res
	if op == "ping":
		send(s, {"rq": rq, "ok": true, "now": now()})
		return
	if op in ["hello", "register", "code_use"]:
		res = call("_" + op, s, m)
	elif s.pid == "":
		res = "Сначала войдите"
	elif op.begins_with("dev_"):
		res = _dev(s, store.player(s.pid), m) if dev else "Нет такой команды"
	else:
		var p: Dictionary = store.player(s.pid)
		ops.fresh(p)
		res = "Нет такой команды"
		for h in [ops, clans, races]:
			if h.has_method("op_" + op):
				res = h.call("op_" + op, s, p, m)
				break
	if res is String:
		var why := {"rq": rq, "err": res}
		if s.pid != "":
			why["patch"] = patch(s, store.player(s.pid))
		send(s, why)
		return
	res["rq"] = rq
	res["ok"] = true
	if s.pid != "":
		var p: Dictionary = store.player(s.pid)
		if p["cars"].has(p["car"]):
			var pw := Garage.power_of(p, p["car"])
			if pw != int(p.get("power", 0)) or op == "drive":
				p["power"] = pw
				store.note(p)
				races.seen_change(p["id"])
		res["patch"] = patch(s, p)
		store.touch(p)
	send(s, res)


# ----------------------------------------------------------------- entry --
func _login(s: Sess, p: Dictionary) -> Dictionary:
	if online.has(p["id"]) and online[p["id"]] != s:
		var old = online[p["id"]]
		send(old, {"ev": "bye", "why": "Вход с другого устройства"})
		races.lost(old)
		old.pid = ""
		old.ws.close(1000, "another device")
	s.pid = p["id"]
	s.seen = {}
	online[p["id"]] = s
	races.away.erase(p["id"])
	p["seen"] = now()
	ops.fresh(p)
	store.note(p)
	return {"now": now(), "ver": Wire.PROTOCOL, "me": p["id"], "race": races.where.has(p["id"]), "dev": dev}


func _hello(s: Sess, m: Dictionary):
	if int(m.get("ver", 0)) != Wire.PROTOCOL:
		return "Вышла новая версия игры. Обновите приложение"
	var pid: String = store.tokens.get(str(m.get("token", "")).sha256_text(), "")
	if pid == "" or store.player(pid).is_empty():
		return {"new": true, "now": now(), "ver": Wire.PROTOCOL}
	var out := _login(s, store.player(pid))
	# After a break the phone learns from this whether its race and its room are still there.
	out["room"] = races.room_code(pid)
	if out["race"]:
		races.rejoin.call_deferred(s, store.player(pid))
	elif out["room"] != "":
		races.seen_change.call_deferred(pid)
	return out


func _token(p: Dictionary) -> String:
	var t := random_hex(24)
	p["tok"].append(t.sha256_text())
	while p["tok"].size() > 5:
		store.tokens.erase(p["tok"].pop_front())
	return t


func _register(s: Sess, m: Dictionary):
	if s.pid != "":
		return "Вы уже вошли"
	var nick := str(m.get("nick", "")).strip_edges()
	var why: String = ops.bad_nick(nick)
	if why == "" and store.nicks.has(nick.to_lower()):
		why = "Имя уже занято"
	if why != "":
		return why
	var car := str(m.get("car", ""))
	if not car in Cars.STARTERS:
		return "Выберите первую машину"
	var p: Dictionary = ops.new_player(nick, car)
	var t := _token(p)
	store.add_player(p)
	var out := _login(s, p)
	out["token"] = t
	return out


## Another device: the code from the settings of the first one.
func _code_use(s: Sess, m: Dictionary):
	s.tries += 1
	if s.tries > 5:
		return "Слишком много попыток"
	var c: Dictionary = ops.codes.get(str(m.get("code", "")).to_upper().strip_edges(), {})
	if c.is_empty() or int(c["till"]) < now():
		return "Код не подходит или устарел"
	ops.codes.erase(str(m["code"]).to_upper().strip_edges())
	var p: Dictionary = store.player(c["pid"])
	var t := _token(p)
	store.touch(p)
	var out := _login(s, p)
	out["token"] = t
	return out


## Test commands (GF_DEV=1): presents, levels, time.
func _dev(_s: Sess, p: Dictionary, m: Dictionary):
	match str(m["op"]):
		"dev_give": ops.give(p, m.get("what", {}))
		"dev_car": ops.add_car(p, str(m["car"])) if Cars.CARS.has(m.get("car", "")) else false
		"dev_mmr":
			p["mmr"] = int(m["n"])
			p["best"] = maxi(int(p["best"]), int(p["mmr"]))
			store.note(p)
		"dev_level":
			p["cars"][p["car"]]["star"] = clampi((int(m["n"]) + 9) / 10, int(p["cars"][p["car"]]["star"]), 6)
			p["cars"][p["car"]]["lvl"] = clampi(int(m["n"]), 1, 60)
		"dev_count": ops.count(p, str(m["key"]), int(m["n"]))
		"dev_shift":
			shift += int(m["sec"])
			ops.fresh(p)
			clans.tick()
		"dev_total": p["total"][str(m["key"])] = int(m["n"])
		_: return "Нет такой команды"
	return {"now": now()}
