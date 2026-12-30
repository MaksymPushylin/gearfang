## Runs whole races between bots and prints what happened:
## docker compose run --rm godot run tools/race_probe.gd [races per track]
extends SceneTree
const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")
const Cars := preload("res://scripts/data/cars.gd")
const Tracks := preload("res://scripts/data/tracks.gd")

func _init() -> void:
	var n := int(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args().size() > 0 else 3
	var wins := {}
	var starts := {}
	var fired := {}
	for tid in Tracks.ORDER:
		var times := []
		var ev := {}
		var spent := 0
		var steps := 0
		var wall := 0
		for r in n:
			var es := []
			var ids := Cars.ORDER.duplicate()
			seed(r * 77 + tid.length() * 13)
			ids.shuffle()
			for i in 6:
				var c: Dictionary = Cars.CARS[ids[i]]
				var ab := []
				for a in c["ab"]: ab.append([a, 1])
				es.append({"nick": c["name"], "model": ids[i], "bot": true, "stats": c["stats"], "ab": ab, "skill": 0.45 + i * 0.09})
				starts[ids[i]] = starts.get(ids[i], 0) + 1
			var sim := Sim.new(tid, es, r * 1000 + 7)
			for c in sim.cars: c.bot = false
			var t0 := Time.get_ticks_usec()
			while not sim.over and sim.tick < 30 * 300:
				for c in sim.cars: Bot.think(sim, c)
				sim.step()
				steps += 1
				for e in sim.events:
					ev[e[0]] = ev.get(e[0], 0) + 1
					if e[0] == Sim.E.ABIL: 
						var aid: String = sim.cars[e[1]].ab[e[2]]["id"]
						fired[aid] = fired.get(aid, 0) + 1
				sim.events.clear()
				for c in sim.cars:
					if is_nan(c.s) or is_nan(c.d) or absf(c.d) > 13.0: printerr("BROKEN car ", c.nick, " d=", c.d); quit(1); return
			spent += Time.get_ticks_usec() - t0
			var res := sim.results()
			wins[res[0]["model"]] = wins.get(res[0]["model"], 0) + 1
			for x in res: times.append(x["time"])
		var fin := times.filter(func(x): return x > 0.0)
		var per := func(k): return "%.1f" % (float(ev.get(k, 0)) / n)
		print("%-7s finish %.1f..%.1f s, %d/%d finished | per race: hits %s stuns %s wrecks %s picks %s uses %s abil %s walls %s bumps %s nitro %s mini %s pads %s | %.0f us per step" % [
			tid, fin.min(), fin.max(), fin.size(), times.size(), per.call(Sim.E.HURT), per.call(Sim.E.STUN), per.call(Sim.E.WRECK),
			per.call(Sim.E.PICK), per.call(Sim.E.USE), per.call(Sim.E.ABIL), per.call(Sim.E.WALL), per.call(Sim.E.BUMP), per.call(Sim.E.NITRO),
			per.call(Sim.E.MINI), per.call(Sim.E.PAD), float(spent) / steps])
	var w := []
	for id in Cars.ORDER: w.append("%s %d/%d" % [id, wins.get(id, 0), starts.get(id, 0)])
	print("wins/starts: ", ", ".join(w))
	print("abilities used: ", fired)
	quit()
