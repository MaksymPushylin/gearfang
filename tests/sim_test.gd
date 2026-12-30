## The race: same inputs give the same race, the phone's guess matches the judge,
## every weapon and ability works.
extends SceneTree
const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")
const Cars := preload("res://scripts/data/cars.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Tracks := preload("res://scripts/data/tracks.gd")

var bad := 0
var good := 0

func ok(what: String, cond: bool, note := "") -> void:
	if cond: good += 1
	else:
		bad += 1
		print("  FAIL ", what, " ", note)

func entry(id: String, lvl := 1) -> Dictionary:
	var c: Dictionary = Cars.CARS[id]
	var ab := []
	for a in c["ab"]: ab.append([a, lvl])
	return {"pid": id, "nick": c["name"], "model": id, "stats": c["stats"], "ab": ab, "bot": true, "skill": 0.7}

func grid(ids: Array) -> Array:
	return ids.map(func(x): return entry(x))

func roll(sim, sec: float, think := true) -> void:
	for i in int(sec * 30):
		if think:
			for c in sim.cars: Bot.think(sim, c)
		sim.step()

## Two cars on the start straight, the second one g metres behind, both at 30 m/s.
func duel(a: String, b: String, g: float) -> Object:
	var sim := Sim.new("port", grid([a, b]), 3)
	while sim.time < 0.05: sim.step()
	for c in sim.cars:
		c.vf = 30.0; c.lap = 1; c.maxlap = 1; c.d = 0.0; c.yaw = 0.0; c.vl = 0.0
		c.tm[Sim.T.CD1] = 0.0; c.tm[Sim.T.CD2] = 0.0
	sim.cars[0].s = 40.0
	sim.cars[1].s = 40.0 + g
	sim.events.clear()
	return sim

func saw(sim, kind: int) -> bool:
	for e in sim.events:
		if e[0] == kind: return true
	return false

func _init() -> void:
	# -- the same race twice --
	var a := Sim.new("canyon", grid(["bee", "bison", "ray", "kraken", "fenrir", "fox"]), 11)
	var b := Sim.new("canyon", grid(["bee", "bison", "ray", "kraken", "fenrir", "fox"]), 11)
	roll(a, 20); roll(b, 20)
	ok("same inputs, same race", a.pack() == b.pack())
	var cold := Sim.new("port", grid(["scorpion", "rhino"]), 3)
	while cold.time < 0.05: cold.step()
	cold.cars[0].btn = Sim.B_AB1
	cold.step()
	ok("nobody fires from the grid", cold.cars[0].stat["abil"] == 0 and cold.cars[0].tm[Sim.T.CD1] > 3.0, str(cold.cars[0].tm[Sim.T.CD1]))
	# -- the phone's copy --
	var ph := Sim.new("canyon", grid(["bee", "bison", "ray", "kraken", "fenrir", "fox"]), 11, false)
	var bytes := a.pack()
	var sp := StreamPeerBuffer.new()
	sp.data_array = bytes
	ph.unpack(sp)
	ok("snapshot is read to the last byte", sp.get_position() == sp.get_size(), "%d of %d" % [sp.get_position(), sp.get_size()])
	ok("snapshot size", bytes.size() < 480, str(bytes.size()))
	ok("copy packs the same", absf(ph.cars[3].s - a.cars[3].s) < 0.01 and ph.cars[3].place == a.cars[3].place)
	var off := 0.0
	for i in 8:
		for q in 6:
			Bot.think(a, a.cars[q])
			ph.cars[q].steer = a.cars[q].steer
			ph.cars[q].btn = a.cars[q].btn
		a.step(); ph.step()
	for q in 6:
		if not a.cars[q].busy():
			off = maxf(off, absf(a.track.gap(a.cars[q].s, ph.cars[q].s)))
	ok("guess for 8 ticks stays close", off < 1.6, "%.2f m" % off)
	# -- weapons --
	for it in Gear.PICKUPS:
		if it in Gear.INSTANT: continue
		var behind: bool = it in [Gear.MINE, Gear.OIL]
		var s := duel("bee", "turtle", -14.0 if behind else 18.0)
		s.cars[0].slot_a = it
		s.cars[0].btn = Sim.B_FIRE
		var hp0: float = s.cars[1].hp
		roll(s, 2.2, false)
		ok("%s is spent" % Gear.PICKUPS[it]["key"], s.cars[0].slot_a == 0)
		if it == Gear.SHIELD: ok("shield is up", s.cars[0].tm[Sim.T.SHIELD] > 0.0)
		elif it == Gear.EMP: ok("emp empties", saw(s, Sim.E.EMPED))
		elif it == Gear.OIL: ok("oil spins", saw(s, Sim.E.STUN))
		else: ok("%s hurts" % Gear.PICKUPS[it]["key"], s.cars[1].hp < hp0, "%.0f" % (hp0 - s.cars[1].hp))
	# -- abilities --
	for id in Cars.ORDER:
		for i in Cars.CARS[id]["ab"].size():
			var aid: String = Cars.CARS[id]["ab"][i]
			var back: bool = aid in ["smoke", "web", "ink", "firetrail"]
			var near: bool = aid in ["spikes", "stomp", "sandstorm", "charge", "horn", "hunt"]
			var s := duel(id, "turtle", -9.0 if back else (5.5 if near else 20.0))
			s.cars[0].btn = Sim.B_AB1 if i == 0 else Sim.B_AB2
			var t0: float = s.cars[1].hp
			var v0: float = s.cars[0].vf
			roll(s, 0.1, false)
			ok("%s starts its cooldown" % aid, s.cars[0].tm[Sim.T.CD1 + i] > 5.0)
			var slowed: bool = s.cars[1].tm[Sim.T.SLOW] > 0.0
			for q in 4:
				roll(s, 0.5, false)
				slowed = slowed or s.cars[1].tm[Sim.T.SLOW] > 0.0
			var c = s.cars[0]
			var o = s.cars[1]
			match aid:
				"spikes", "stomp", "flock", "sting", "discharge", "tentacle", "charge", "horn", "firetrail", "glacier", "hunt":
					ok("%s hurts" % aid, o.hp < t0 - 5.0, "%.0f" % (t0 - o.hp))
				"buzz", "draft", "glide", "shade", "hop": ok("%s is faster" % aid, c.vf > v0 + 4.0, "%.1f" % c.vf)
				"shell", "hide": ok("%s guards" % aid, c.tm[Sim.T.GUARD] > 0.0)
				"web", "smoke", "howl", "sandstorm": ok("%s slows" % aid, slowed)
				"ink": ok("ink blinds", saw(s, Sim.E.TRIGGER))
				"rebirth":
					c.hp = 1.0
					s._hurt(c, 500.0, 1, Gear.ROCKET)
					ok("rebirth saves", c.hp > c.hpmax * 0.5 and saw(s, Sim.E.REVIVE))
	# -- shield eats a rocket, a guard under horn, a reflected rocket comes back --
	var s2 := duel("bee", "rhino", 25.0)
	s2.cars[1].tm[Sim.T.REFLECT] = 5.0
	s2.cars[0].slot_a = Gear.ROCKET
	s2.cars[0].btn = Sim.B_FIRE
	var h0: float = s2.cars[0].hp
	roll(s2, 2.5, false)
	ok("rocket bounces back", s2.cars[0].hp < h0 and s2.cars[1].hp == s2.cars[1].hpmax)
	# -- wreck and return --
	var s3 := duel("bee", "bison", 10.0)
	s3._hurt(s3.cars[1], 99999.0, 0, Gear.MINE)
	ok("wreck", s3.cars[1].tm[Sim.T.WRECK] > 0.0 and s3.cars[0].stat["wrecks"] == 1)
	roll(s3, 2.6, false)
	ok("back on the road", s3.cars[1].hp > 0.0 and s3.cars[1].tm[Sim.T.WRECK] == 0.0 and s3.cars[1].vf > 10.0)
	# -- whole races --
	for tid in Tracks.ORDER:
		var s := Sim.new(tid, grid(["bee", "turtle", "hopper", "hedgehog", "swift", "raven"]), 21)
		for c in s.cars: c.bot = false
		while not s.over and s.tick < 30 * 200: 
			for c in s.cars: Bot.think(s, c)
			s.step(); s.events.clear()
		var r := s.results()
		ok("%s is finished" % tid, r[0]["time"] > 40.0 and r[0]["time"] < 110.0, str(r[0]["time"]))
		var pl := r.map(func(x): return x["place"])
		ok("%s places" % tid, pl == [1, 2, 3, 4, 5, 6], str(pl))
	print("sim: %d passed, %d failed" % [good, bad])
	quit(1 if bad else 0)
