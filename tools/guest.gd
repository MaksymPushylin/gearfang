## A second player for trying the network game alone. It enters a room by its
## code (or the common queue), drives by itself and prints what it sees.
##   docker compose run --rm -T godot run tools/guest.gd --code=1234
##   docker compose run --rm -T godot run tools/guest.gd --queue=1 --car=fenrir --lvl=20
## Needs GF_DEV=1 on the server for --car and --lvl.
extends SceneTree

const Net := preload("res://scripts/net/net.gd")
const Wire := preload("res://scripts/net/wire.gd")
const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")

var arg := {}
var net: Node
var news := []


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		var i := a.find("=")
		if i > 0:
			arg[a.substr(0, i).trim_prefix("--")] = a.substr(i + 1)
	_run.call_deferred()


func wait(sec: float) -> void:
	await create_timer(sec).timeout


func got(ev: String) -> Dictionary:
	for i in news.size():
		if news[i]["ev"] == ev:
			return news.pop_at(i)
	return {}


func until(ev: String, sec: float) -> Dictionary:
	for i in int(sec / 0.05):
		var m := got(ev)
		if not m.is_empty():
			return m
		await wait(0.05)
	return {}


func stop(why: String) -> void:
	print("guest: ", why)
	quit()


func _run() -> void:
	Engine.max_fps = 60
	create_timer(float(arg.get("sec", "170"))).timeout.connect(stop.bind("time is up"))
	net = Net.new()
	root.add_child(net)
	net.news.connect(func(m): news.append(m))
	net.open(arg.get("server", "ws://server:8096"), "")
	for i in 100:
		await wait(0.1)
		if net._opened and net.off != 0.0:
			break
	var nick: String = arg.get("nick", "Guest%d" % (randi() % 900 + 100))
	var r: Dictionary = await net.register(nick, "bee")
	if r.has("err"):
		stop(r["err"])
		return
	if arg.has("car"):
		await net.ask("dev_car", {"car": arg["car"]})
		await net.ask("drive", {"car": arg["car"]})
	if arg.has("lvl"):
		await net.ask("dev_level", {"n": int(arg["lvl"])})
	r = await net.ask("lobby_join", {"code": arg["code"]}) if arg.has("code") else await net.ask("queue")
	if r.has("err"):
		stop(r["err"])
		return
	print("guest: %s is in, waiting for the race" % nick)
	var m := await until("race", 150.0)
	if m.is_empty():
		stop("no race")
		return
	await _drive(m)


func _drive(m: Dictionary) -> void:
	var sim := Sim.new(m["track"], m["entries"], m["seed"], false)
	var me = sim.cars[m["you"]]
	print("guest: %s with %s" % [m["track"], ", ".join(m["entries"].map(func(e): return "%s (%s%s)" % [e["nick"], e["model"], ", bot" if e["bot"] else ""]))])
	var snaps := [0]
	net.snapshot.connect(func(b: PackedByteArray):
		var sp := StreamPeerBuffer.new()
		sp.data_array = b
		sp.seek(4)
		sim.unpack(sp)
		for e in Wire.read_events(sp):
			sim.apply_event(e)
		snaps[0] += 1)
	await net.ask("ready")
	var seq := 0
	var said := 0
	while true:
		await create_timer(1.0 / 30.0).timeout
		if sim.tick > 0:
			Bot.think(sim, me)
			seq += 1
			net.input(seq, me.steer, me.btn)
		if snaps[0] / 100 > said:
			said = snaps[0] / 100
			print("guest: ", "  ".join(sim.cars.map(func(c): return "%s %d%%" % [c.nick, int(100.0 * (c.lap * sim.track.length + c.s) / sim.total())])))
		var res := got("result")
		if not res.is_empty():
			for x in res["table"]:
				print("guest: %s" % [x])
			stop("done, my place %d, %d snapshots" % [res["place"], snaps[0]])
			return
