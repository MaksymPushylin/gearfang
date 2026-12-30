## The phone's side of the connection: requests with answers, news from the
## server, the player's document kept up to date, coming back after a break.
extends Node

const Wire := preload("res://scripts/net/wire.gd")

signal news(m: Dictionary)         # {ev, ...} from the server
signal snapshot(b: PackedByteArray)
signal changed(keys: Array)        # what of the profile is new
signal status(s: String)           # "online", "offline", "new", "old", "bye"

class Req:
	signal done(res: Dictionary)

var url := ""
var token := ""
var profile := {}
var online := false
var dev := false
var met := {}                      # the last answer to our entry: is our race, our room still there
var off := 0.0                     # server clock minus the phone's
var ping := 0                      # ms, smoothed
var keep := true                   # false: do not come back by itself
var patience := 7.0                # seconds without a word from the server: the line is dead
var _ws: WebSocketPeer
var _id := 0
var _wait := {}
var _retry := 0.0
var _delay := 1.0
var _ping_t := 0.0
var _silent := 0.0
var _opened := false
var _entry := 0                    # number of the request that brings the whole profile


func open(to: String, tok: String) -> void:
	url = to
	token = tok
	keep = true
	_delay = 1.0
	_dial()


func close() -> void:
	keep = false
	if _ws != null:
		_ws.close()
	_lost()


func _dial() -> void:
	_ws = WebSocketPeer.new()
	_ws.inbound_buffer_size = 1 << 20
	_ws.outbound_buffer_size = 1 << 16
	_ws.max_queued_packets = 1024
	_opened = false
	_retry = 9.0
	if _ws.connect_to_url(url) != OK:
		_ws = null
		_retry = _delay


func now() -> int:
	return int(Time.get_unix_time_from_system() + off)


func _process(delta: float) -> void:
	if _ws == null:
		if keep and url != "":
			_retry -= delta
			if _retry <= 0.0:
				_dial()
		return
	_ws.poll()
	match _ws.get_ready_state():
		WebSocketPeer.STATE_CONNECTING:
			_retry -= delta
			if _retry <= 0.0:
				_lost()
		WebSocketPeer.STATE_OPEN:
			if not _opened:
				_opened = true
				_silent = 0.0
				_enter()
			while _ws != null and _ws.get_available_packet_count() > 0:
				var b := _ws.get_packet()
				_silent = 0.0
				if _ws.was_string_packet():
					var m = JSON.parse_string(b.get_string_from_utf8())
					if m is Dictionary:
						_take(Wire.ints(m))
				else:
					snapshot.emit(b)
			_ping_t -= delta
			if _ping_t <= 0.0:
				_ping_t = 3.0
				_measure()
			# A phone that has changed its network hears nothing and gets no error.
			# Frozen moments (loading, the app in the background) do not count.
			_silent += minf(delta, 0.1)
			if _ws != null and _silent > patience:
				_ws.close()
				_lost()
		WebSocketPeer.STATE_CLOSED:
			_lost()


## The app is on the screen again: is the line still alive?
func wake() -> void:
	_ping_t = 0.0
	_silent = maxf(_silent, patience - 2.5)


func _measure() -> void:
	var t := Time.get_ticks_msec()
	var r: Dictionary = await ask("ping")
	if r.has("now"):
		var ms := Time.get_ticks_msec() - t
		# The first answers come while the game is still loading: good news is believed sooner.
		ping = ms if ping == 0 else int(lerpf(ping, ms, 0.8 if ms < ping else 0.25))


func _lost() -> void:
	_ws = null
	_retry = _delay
	_delay = minf(3.0, _delay * 1.5)
	var was := online
	online = false
	var all := _wait.values()
	_wait.clear()
	for r in all:
		r.done.emit({"err": "Нет связи с сервером", "offline": true})
	if was or _delay < 3.0:
		status.emit("offline")


func _enter() -> void:
	var r: Dictionary = await ask("hello", {"token": token, "ver": Wire.PROTOCOL})
	if r.has("err"):
		if not r.has("offline"):
			keep = false
			status.emit("old")
		return
	_delay = 1.0
	off = float(r["now"]) - Time.get_unix_time_from_system()
	if r.get("new", false):
		status.emit("new")
		return
	_in(r)


func _in(r: Dictionary) -> void:
	met = r
	dev = r.get("dev", false)
	if r.has("token"):
		token = r["token"]
	online = true
	status.emit("online")


func register(nick: String, car: String) -> Dictionary:
	var r: Dictionary = await ask("register", {"nick": nick, "car": car})
	if r.has("ok"):
		_in(r)
	return r


func use_code(code: String) -> Dictionary:
	var r: Dictionary = await ask("code_use", {"code": code})
	if r.has("ok"):
		_in(r)
	return r


## Sends a request and waits for the answer: {ok: true, ...} or {err: text}.
func ask(op: String, args := {}) -> Dictionary:
	if _ws == null or _ws.get_ready_state() != WebSocketPeer.STATE_OPEN:
		return {"err": "Нет связи с сервером", "offline": true}
	_id += 1
	var m := args.duplicate()
	m["rq"] = _id
	m["op"] = op
	if op in ["hello", "register", "code_use"]:
		_entry = _id
	var r := Req.new()
	_wait[_id] = r
	_ws.send_text(JSON.stringify(m))
	return await r.done


func input(seq: int, steer: int, btn: int) -> void:
	if _ws != null and _ws.get_ready_state() == WebSocketPeer.STATE_OPEN:
		_ws.send(Wire.input(seq, steer, btn), WebSocketPeer.WRITE_MODE_BINARY)


func _take(m: Dictionary) -> void:
	if m.has("patch"):
		if int(m.get("rq", 0)) == _entry and _entry > 0:
			# The answer to an entry holds everything: forget what was here before.
			_entry = 0
			profile = {"cars": {}, "parts": {}}
		_patch(m["patch"])
	if m.has("ev"):
		if m["ev"] == "bye":
			keep = false
			status.emit("bye")
		else:
			news.emit(m)
		return
	var r = _wait.get(int(m.get("rq", 0)))
	if r != null:
		_wait.erase(int(m["rq"]))
		r.done.emit(m)


func _patch(d: Dictionary) -> void:
	for k in d:
		if k in ["cars", "parts"] and d[k] is Dictionary:
			if not profile.has(k):
				profile[k] = {}
			for id in d[k]:
				if d[k][id] == null:
					profile[k].erase(id)
				else:
					profile[k][id] = d[k][id]
		else:
			profile[k] = d[k]
	if not d.is_empty():
		changed.emit(d.keys())
