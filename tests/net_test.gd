## A real server in a separate process and several phones: entry, garage,
## containers, alliance, races, a lost connection, a restart of the server.
extends SceneTree
const Net := preload("res://scripts/net/net.gd")
const Wire := preload("res://scripts/net/wire.gd")
const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")
const Garage := preload("res://scripts/rules/garage.gd")

const URL := "ws://127.0.0.1:8099"
var bad := 0
var good := 0
var pid := 0
var news := {}                     # phone -> list

var stage := ""
func ok(what: String, cond: bool, note := "") -> void:
	stage = what
	if cond: good += 1
	else:
		bad += 1
		print("  FAIL ", what, " ", note)

func serve() -> void:
	pid = OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "res://scripts/server/server.gd"])

func wait(sec: float) -> void:
	await create_timer(sec).timeout

func phone(name: String) -> Object:
	var n := Net.new()
	n.name = name
	root.add_child(n)
	news[n] = []
	n.news.connect(func(m): news[n].append(m))
	n.open(URL, "")
	for i in 80:
		await wait(0.1)
		if n._opened and n.off != 0.0: break
	return n

func last(n, ev: String) -> Dictionary:
	for i in range(news[n].size() - 1, -1, -1):
		if news[n][i]["ev"] == ev: return news[n][i]
	return {}

func until(n, ev: String, sec: float) -> Dictionary:
	for i in int(sec / 0.05):
		var m := last(n, ev)
		if not m.is_empty(): return m
		await wait(0.05)
	return {}

## Drives the whole race through the network like a phone does.
func race(n, sec := 60.0) -> Dictionary:
	var m := await until(n, "race", 12.0)
	if m.is_empty(): return {}
	news[n] = news[n].filter(func(x): return x["ev"] != "race")
	var sim := Sim.new(m["track"], m["entries"], m["seed"], false)
	var me = sim.cars[m["you"]]
	var got := {"snaps": 0, "events": 0, "bytes": 0, "race": m, "off": 0.0}
	var take := func(b: PackedByteArray) -> void:
		var sp := StreamPeerBuffer.new()
		sp.data_array = b
		sp.seek(4)
		sim.unpack(sp)
		for e in Wire.read_events(sp):
			sim.apply_event(e)
			got["events"] += 1
		got["snaps"] += 1
		got["bytes"] += b.size()
		got["left"] = sp.get_size() - sp.get_position()
	n.snapshot.connect(take)
	await n.ask("ready")
	var seq := 0
	for i in int(sec * 30):
		await process_frame
		if sim.tick > 0:
			Bot.think(sim, me)
			seq += 1
			n.input(seq, me.steer, me.btn)
		var r := last(n, "result")
		if not r.is_empty():
			got["result"] = r
			break
	n.snapshot.disconnect(take)
	news[n] = news[n].filter(func(x): return x["ev"] != "result")
	return got

func _init() -> void:
	OS.set_environment("GF_PORT", "8099")
	OS.set_environment("GF_DATA", "/tmp/gf_net_test")
	OS.set_environment("GF_BACKUP", "/tmp/gf_net_test_zip")
	OS.set_environment("GF_DEV", "1")
	OS.set_environment("GF_SPEED", "8")
	OS.execute("rm", ["-rf", "/tmp/gf_net_test", "/tmp/gf_net_test_zip"])
	serve()
	_run.call_deferred()

func _run() -> void:
	create_timer(55.0).timeout.connect(func():
		print("  STUCK after: ", stage)
		if pid > 0: OS.kill(pid)
		print("net: %d passed, %d failed, not finished" % [good, bad + 1])
		quit(1))
	Engine.max_fps = 240
	var a = await phone("a")
	ok("server answers", a.off != 0.0)
	# Someone who chooses the first car for long, and someone who opened a line and is silent.
	var guest = await phone("guest")
	var falls := [0]
	guest.status.connect(func(s): if s == "offline": falls[0] += 1)
	var mute := WebSocketPeer.new()
	mute.connect_to_url(URL)
	for i in 20:
		await wait(0.05)
		mute.poll()
	ok("a silent line is accepted", mute.get_ready_state() == WebSocketPeer.STATE_OPEN)
	var t_mute := Time.get_ticks_msec()
	# -- entry --
	ok("rude nick", (await a.register("хуй", "bee")).has("err"))
	ok("wrong car", (await a.register("Макс", "phoenix")).has("err"))
	ok("no entry without a name", (await a.ask("level", {"car": "bee"})).has("err"))
	var r: Dictionary = await a.register("Гонщик", "bee")
	ok("registered", r.has("ok") and a.profile["nick"] == "Гонщик" and a.profile["cars"].has("bee"), str(r))
	var b = await phone("b")
	ok("same nick", (await b.register("гонщик", "turtle")).has("err"))
	await b.register("Second", "turtle")
	var c = await phone("c")
	await c.register("Third", "hopper")
	# -- garage --
	r = await a.ask("level", {"car": "bee", "n": 5})
	ok("five levels", r.has("ok") and a.profile["cars"]["bee"]["lvl"] == 6 and r["opened"] == ["buzz"], str(r))
	ok("paid for them", a.profile["wallet"]["nuts"] == 8000 - 1200, str(a.profile["wallet"]["nuts"]))
	ok("not above the cap", (await a.ask("level", {"car": "bee", "n": 9})).has("err") or a.profile["cars"]["bee"]["lvl"] <= 10)
	ok("no star without copies", (await a.ask("star", {"car": "bee"})).has("err"))
	ok("foreign car", (await a.ask("level", {"car": "phoenix"})).has("err"))
	r = await a.ask("open", {"box": "port", "n": 10})
	ok("ten containers", r.has("ok") and r["cars"].size() == 10 and a.profile["wallet"]["key_port"] == 0, str(r))
	var eps := 0
	for x in r["cars"]:
		if preload("res://scripts/data/cars.gd").rarity(x["car"]) in ["epic", "legendary"]: eps += 1
	ok("an epic among ten", eps >= 1)
	ok("free container", (await a.ask("open", {"box": "rusty", "free": true})).has("ok") and (await a.ask("open", {"box": "rusty", "free": true})).has("err"))
	var dup := ""
	for id in a.profile["cars"]:
		if a.profile["cars"][id]["dup"] > 0: dup = id
	if dup != "":
		var had: int = a.profile["cars"][dup]["dup"]
		ok("a copy into materials", (await a.ask("salvage", {"car": dup, "n": 1})).has("ok") and a.profile["cars"][dup]["dup"] == had - 1)
	await a.ask("dev_give", {"what": {"donor_common": 2, "nuts": 50000, "crate2": 6, "scrap": 500, "carbon": 200, "titan": 50, "blueprint": 9, "octane": 900}})
	ok("a star with donors", (await a.ask("star", {"car": "bee"})).has("ok") and a.profile["cars"]["bee"]["star"] == 2)
	ok("ability up", (await a.ask("ability", {"car": "bee", "i": 0})).has("ok") and a.profile["cars"]["bee"]["ab"][0] == 2)
	r = await a.ask("crate", {"id": "crate2", "n": 6})
	ok("six parts", r.has("ok") and a.profile["parts"].size() == 6, str(r))
	r = await a.ask("fit_best", {"car": "bee"})
	ok("best parts are fitted", r.has("ok") and r["n"] > 0)
	var fitted := ""
	for u in a.profile["parts"]:
		if a.profile["parts"][u]["car"] == "bee": fitted = u
	r = await a.ask("part_up", {"uid": fitted, "n": 3})
	ok("part up", r.get("n", 0) == 3 and a.profile["parts"][fitted]["level"] == 3, str(r))
	ok("a fitted part is safe", (await a.ask("part_scrap", {"uids": [fitted]})).has("err"))
	ok("paint", (await a.ask("paint", {"car": "bee", "paint": "e85d9e"})).has("ok") and a.profile["paints"] == ["e85d9e"])
	ok("booster made", (await a.ask("make", {"id": "nos", "n": 2})).has("ok") and a.profile["wallet"]["nos"] == 4)
	ok("boosters on", (await a.ask("boost", {"list": ["nos", "insure", "ammo"]})).has("ok") and a.profile["boost"] == ["nos", "insure"])
	ok("calendar once a day", (await a.ask("calendar")).has("ok") and (await a.ask("calendar")).has("err"))
	ok("mail", (await a.ask("mail", {"id": "all"})).has("ok") and a.profile["mail"][0]["got"])
	ok("shop", (await a.ask("buy", {"id": "nuts1"})).has("ok"))
	# -- alliance --
	r = await b.ask("ally_new", {"name": "Северный ветер", "tag": "nord", "emblem": 3, "color": "2459b5"})
	ok("alliance", r.has("ok") and b.profile["ally"] != "", str(r))
	await b.ask("ally_edit", {"open": false, "desc": "Гоняем вечером"})
	ok("a request", (await c.ask("ally_join", {"id": b.profile["ally"]})).get("asked", false))
	r = await b.ask("ally")
	ok("the boss sees it", r["ally"]["req"].size() == 1 and r["ally"]["members"].size() == 1)
	await b.ask("ally_answer", {"pid": c.profile["id"], "yes": true})
	await wait(0.2)
	ok("accepted", c.profile["ally"] == b.profile["ally"])
	news[b].clear()
	await c.ask("chat", {"text": "Привет, бля"})
	var chat := await until(b, "chat", 2.0)
	while chat.get("msg", {}).get("pid", "") != c.profile["id"] and not news[b].is_empty(): news[b].pop_back(); chat = last(b, "chat")
	ok("chat is filtered", chat.get("msg", {}).get("text", "").begins_with("Привет, ") and not "бля" in chat.get("msg", {}).get("text", ""), str(chat))
	ok("donation", (await c.ask("donate")).has("ok") and c.profile["wallet"]["badge"] == 8)
	# -- first race: against bots --
	ok("in the queue", (await a.ask("queue")).has("ok"))
	var g := await race(a)
	ok("a race is played", g.has("result") and g["snaps"] > 100, str(g.get("snaps", 0)))
	if g.has("result"):
		var res: Dictionary = g["result"]
		ok("snapshot is read whole", g["left"] == 0, str(g["left"]))
		ok("the car is known", g["race"]["entries"][g["race"]["you"]]["nick"] == "Гонщик")
		ok("race pays", res["give"]["nuts"] > 0 and a.profile["mmr"] == res["mmr"], str(res["give"]))
		ok("booster is spent", a.profile["wallet"]["nos"] == 3)
		ok("quests count", a.profile["quests"]["n"].get("race3", 0) == 1, str(a.profile["quests"]))
		print("  race: %s, place %d, %+d, %d snaps, %.1f KB, %d events, %d bytes per snap" % [g["race"]["track"], res["place"], res["delta"], g["snaps"], g["bytes"] / 1024.0, g["events"], g["bytes"] / maxi(1, g["snaps"])])
	# -- a race with a friend, one of them loses the connection in the middle --
	r = await b.ask("lobby_new")
	ok("room", r.has("code"))
	ok("wrong code", (await c.ask("lobby_join", {"code": "0001"})).has("err"))
	ok("joined", (await c.ask("lobby_join", {"code": r["code"]})).has("ok"))
	await wait(0.1)
	ok("both are seen", last(b, "lobby").get("lobby", {}).get("seats", []).size() == 2)
	await b.ask("lobby_set", {"track": "canyon", "bots": false})
	news[b].clear(); news[c].clear()
	ok("start", (await b.ask("lobby_go")).has("ok"))
	var gb := [{}]
	var play := func() -> void: gb[0] = await race(b)
	play.call()
	await until(c, "race", 3.0)
	await c.ask("ready")
	await wait(1.5)
	news[c].clear()
	c._ws.close()                   # the tunnel
	await wait(0.3)
	var back := await until(c, "race", 6.0)
	ok("back in the race", back.has("late"), str(back.keys()))
	for i in 600:
		if gb[0].has("result"): break
		await wait(0.05)
	ok("friends finished", gb[0].has("result") and gb[0]["result"]["table"].size() == 2, str(gb[0].keys()))
	ok("no rating for friends", not gb[0].get("result", {}).has("delta"))
	# -- a new day, the end of a season --
	await a.ask("dev_mmr", {"n": 900})
	var day: int = a.profile["quests"]["day"]
	await a.ask("dev_shift", {"sec": 86400 * 15})
	await a.ask("ping")
	await a.ask("drive", {"car": "bee"})
	ok("new day", a.profile["quests"]["day"] == day + 15 and a.profile["quests"]["got"].is_empty())
	ok("season is over", a.profile["mmr"] == 675 and a.profile["mail"][0]["title"] == "Итоги сезона", "%d" % a.profile["mmr"])
	# -- transfer to another phone, tables --
	r = await a.ask("code_new")
	var d = await phone("d")
	ok("bad code", (await d.use_code("AAAA")).has("err"))
	ok("another phone", (await d.use_code(r["code"])).has("ok") and d.profile["nick"] == "Гонщик")
	ok("table", (await d.ask("top", {"kind": "players"}))["me"] >= 0)
	ok("card", (await b.ask("player", {"id": d.profile["id"]}))["player"]["nick"] == "Гонщик")
	# -- a short break in a room, then a restart of the server --
	r = await b.ask("lobby_new")
	news[b] = []
	b._ws.close()
	await wait(0.3)
	for i in 60:
		await wait(0.1)
		if b.online: break
	await wait(0.2)
	ok("the room waits", b.met.get("room", "") == r["code"] and last(b, "lobby").get("lobby", {}).get("code", "") == r["code"], str(b.met))
	# -- the two from the start --
	print("  guests after %.1f s" % ((Time.get_ticks_msec() - t_mute) / 1000.0))
	while Time.get_ticks_msec() - t_mute < 21000: await wait(0.1)
	for i in 10:
		await wait(0.05)
		mute.poll()
	ok("a silent stranger is let go", mute.get_ready_state() == WebSocketPeer.STATE_CLOSED, str(mute.get_ready_state()))
	ok("the one who chooses is not", falls[0] == 0 and guest._opened and not guest.online, str(falls))
	guest.close()
	# -- the line goes silent without any error: the server is frozen for a while --
	b.patience = 3.6
	OS.execute("kill", ["-STOP", str(pid)])
	var fell := false
	for i in 80:
		await wait(0.1)
		if not b.online:
			fell = true
			break
	OS.execute("kill", ["-CONT", str(pid)])
	ok("silence is noticed", fell)
	b.patience = 7.0
	# -- the plug is pulled --
	await wait(5.0)
	OS.kill(pid)
	await wait(0.5)
	serve()
	var t0 := Time.get_ticks_msec()
	for n in [b, c, d]: n.status.connect(func(s): print("  +%d ms %s: %s" % [Time.get_ticks_msec() - t0, n.name, s]))
	for i in 100:
		await wait(0.1)
		if d.online and b.online and i > 5: break
	ok("everybody is back", d.online and b.online, "b %s d %s c %s" % [b.online, d.online, c.online])
	ok("the room is gone", b.met.get("room", "?") == "" and b.met.get("race", true) == false, str(b.met))
	ok("nothing is lost", d.profile["cars"]["bee"]["star"] == 2 and d.profile["parts"].size() == 6 and (await b.ask("ally"))["ally"]["members"].size() == 2)
	ok("a backup is made", DirAccess.get_files_at("/tmp/gf_net_test_zip").size() >= 1)
	OS.kill(pid)
	print("net: %d passed, %d failed" % [good, bad])
	quit(1 if bad else 0)
