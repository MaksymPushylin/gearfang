## How the car feels in numbers: one car alone, different ways to hold the wheel.
## docker compose run --rm godot run tools/hands_probe.gd
extends SceneTree
const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")
const Tracks := preload("res://scripts/data/tracks.gd")

func _init() -> void:
	for tid in Tracks.ORDER:
		var line := "%-7s" % tid
		for mode in ["hands off", "follow", "taps", "bot 0.3", "bot 0.9"]:
			var sim := Sim.new(tid, [{"model": "bee", "stats": [100, 100, 100, 100, 100], "ab": [], "skill": 0.9 if mode == "bot 0.9" else 0.3}], 5)
			var c = sim.cars[0]
			c.bot = false
			var walls := 0
			var maxd := 0.0
			var maxv := 0.0
			var side := 0.0
			while not sim.over and sim.tick < 30 * 200:
				if mode.begins_with("bot"):
					Bot.think(sim, c)
				elif mode == "follow":
					# a thumb that only pulls the car back to the middle, a little late
					c.steer = int(clampf(-c.d * 0.22 - c.side() * 0.06, -1, 1) * 127)
				elif mode == "taps":
					# full lock or nothing, decided four times a second
					if sim.tick % 7 == 0:
						c.steer = 0 if absf(c.d) < 2.0 else int(-signf(c.d) * 127)
				sim.step()
				for e in sim.events:
					if e[0] == Sim.E.WALL: walls += 1
				sim.events.clear()
				maxd = maxf(maxd, absf(c.d)); maxv = maxf(maxv, c.vf); side = maxf(side, absf(c.side()))
			line += " | %s %.1f s, walls %d, |d| %.1f, top %d km/h, side %.0f" % [mode, c.fin, walls, maxd, maxv * 5.5, side]
		print(line)
	# reaction of the car to a full lock on a straight
	var sim := Sim.new("port", [{"model": "bee", "stats": [100, 100, 100, 100, 100], "ab": []}], 5)
	var c = sim.cars[0]
	while sim.time < 3.4: sim.step()
	var d0: float = c.d
	var out := "lane change at full lock, metres after 0.1 s steps:"
	c.steer = 127
	for i in 24:
		sim.step()
		if i % 3 == 2: out += " %.1f" % (c.d - d0)
	print(out)
	quit()
