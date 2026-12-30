## Computer drivers. They press the same buttons as a player and see only what is
## on the road. skill 0..1: how clean the line is, how fast they react, how well
## they use weapons and abilities.
extends RefCounted

const Gear := preload("res://scripts/data/gear.gd")

const B_DRIFT := 1
const B_FIRE := 4
const B_AB1 := 8
const B_AB2 := 16
const B_NITRO := 32

## Sim timers by number (race_sim.gd preloads this file, so not the other way).
const T_NITRO := 0
const T_BOOST := 1
const T_SHIELD := 2
const T_STUN := 9
const T_EMP := 10
const T_WRECK := 15
const T_CD1 := 23


## One decision per tick: sets c.steer and c.btn.
static func think(sim, c) -> void:
	var b: Dictionary = c.brain
	var skill: float = b["skill"]
	c.btn = 0
	if c.tm[T_WRECK] > 0.0:
		return
	if sim.time < 0.0:
		# A good driver catches the green light.
		if not b.has("start"):
			b["start"] = -0.15 if sim.rng.randf() < skill * 0.8 else -2.0
		if absf(sim.time - float(b["start"])) < 0.02:
			c.btn |= B_NITRO
		return
	var tr = sim.track
	var now: float = sim.time
	var look: float = c.s + 6.0 + c.vf * 0.55
	var k: float = tr.curv_at(look)
	var hw: float = tr.half_at(look)

	# -- where to be across the road --
	if now >= float(b.get("next", 0.0)):
		b["next"] = now + lerpf(0.45, 0.18, skill) + sim.rng.randf() * 0.12
		b["to"] = _plan(sim, c, skill, k, hw)
	var to: float = clampf(b.get("to", 0.0), -hw + 1.2, hw - 1.2)
	to += sin(now * 1.3 + float(b["seed"]) * 5.0) * (1.0 - skill) * 1.6
	_steer(c, tr, to, 1.0)

	# -- drift through real corners --
	var bend: float = absf(tr.curv_at(c.s + c.vf * 0.35))
	if skill > 0.35 and bend > 0.0145 and c.vf > 25.0 and absf(c.d) < hw - 1.6 and signf(c.steer) == signf(tr.curv_at(c.s + 8.0)):
		b["dr"] = now + 0.35
	if now < float(b.get("dr", 0.0)) and absf(c.d) < hw - 0.6:
		c.btn |= B_DRIFT

	if c.tm[T_EMP] > 0.0 or c.tm[T_STUN] > 0.0:
		return
	if now < float(b.get("act", 1.5)):
		return
	b["act"] = now + lerpf(0.5, 0.12, skill)

	# -- nitro on the straights --
	if c.nitro >= 1.0 and c.tm[T_NITRO] <= 0.0 and c.tm[T_BOOST] <= 0.2:
		var far := maxf(absf(tr.curv_at(c.s + 25.0)), maxf(absf(tr.curv_at(c.s + 50.0)), absf(tr.curv_at(c.s + 75.0))))
		if far < 0.012 and (c.nitro > 2.0 or sim.rng.randf() < 0.25 + skill * 0.5):
			c.btn |= B_NITRO

	var threat := false
	for p in sim.shots:
		if p.tgt == c.idx and absf(tr.gap(p.s, c.s)) < 45.0:
			threat = true
	if c.slot_a > 0 and _want_fire(sim, c, skill, threat):
		c.btn |= B_FIRE
	for i in c.ab.size():
		if c.tm[T_CD1 + i] <= 0.0 and _want_ability(sim, c, c.ab[i], skill, threat):
			c.btn |= B_AB1 if i == 0 else B_AB2
			break


## After the finish the car rolls on by itself.
static func cruise(sim, c) -> void:
	c.btn = 0
	_steer(c, sim.track, -3.5 if c.idx % 2 == 0 else 3.5, 0.6)


static func _steer(c, tr, to: float, force: float) -> void:
	var want: float = clampf((to - c.d) * 1.9, -13.0, 13.0) * force
	var err: float = want - c.side()
	# Lean into the bend before it pushes the car out.
	var ff: float = tr.curv_at(c.s + c.vf * 0.22) * c.vf * (0.62 if not c.drift else 1.0)
	var x: float = err * 0.13 + ff + c.yaw * 0.55 * (1.0 if absf(want) > 2.0 else 0.3)
	c.steer = int(clampf(x, -1.0, 1.0) * 127.0)


static func _plan(sim, c, skill: float, k: float, hw: float) -> float:
	var tr = sim.track
	# The racing line: inside of the bend, otherwise stay about where we are.
	var line: float = clampf(k * 55.0, -1.0, 1.0) * (hw - 2.6) if absf(k) > 0.005 else c.d * 0.8
	var best := line
	var score := 0.35
	var full: bool = c.slot_a > 0 and c.slot_b > 0
	var hurt: float = 1.0 - c.hp / c.hpmax
	for r in tr.rows.size():
		var g: float = tr.gap(c.s, tr.rows[r][0])
		if g < 8.0 or g > 62.0:
			continue
		for q in 4:
			var i: int = r * 4 + q
			if sim.pk_t[i] > 0.0:
				continue
			var v := 0.0
			match sim.pk_type[i]:
				Gear.REPAIR: v = hurt * 2.4
				Gear.NITRO: v = 0.9 if c.nitro < 2.2 else 0.1
				Gear.ROCKET: v = 0.0 if full else (1.1 if c.place > 1 else 0.3)
				Gear.GUN: v = 0.0 if full else (0.8 if c.place > 1 else 0.2)
				Gear.SHIELD: v = 0.0 if full else 0.9
				_: v = 0.0 if full else (0.9 if c.place < sim.cars.size() else 0.4)
			v -= absf(tr.spots[i][1] - c.d) * 0.09 * (30.0 / g) + sim.rng.randf() * (1.0 - skill) * 0.6
			if v > score:
				score = v
				best = tr.spots[i][1]
	for p in tr.pads:
		var g: float = tr.gap(c.s, p[0])
		if g > 8.0 and g < 55.0:
			var v: float = 1.0 - absf(p[1] - c.d) * 0.09 * (30.0 / g)
			if v > score:
				score = v
				best = p[1]
	# Go round what lies on the road; a weak driver often notices it too late.
	var see := lerpf(16.0, 52.0, skill)
	for h in sim.hazs:
		if h.src == c.idx and h.kind != 0:
			continue
		var g: float = tr.gap(c.s, h.s) - h.half
		if g < 2.0 or g > see or h.half > 5.0:
			continue
		if absf(best - h.d) < h.r + 1.6:
			var left: float = h.d - h.r - 1.9
			var right: float = h.d + h.r + 1.9
			best = left if (absf(left - c.d) < absf(right - c.d) and left > -hw + 1.0) or right > hw - 1.0 else right
	# Do not sit on somebody's bumper: pull out to pass.
	for o in sim.cars:
		if o == c or o.tm[T_WRECK] > 0.0:
			continue
		var g: float = tr.gap(c.s, o.s)
		if g > 3.0 and g < 13.0 and c.vf > o.vf + 1.0 and absf(best - o.d) < 2.2:
			best = o.d + (2.9 if o.d < 0.0 else -2.9)
	return best


static func _ahead(sim, c, reach: float, side := 99.0) -> bool:
	for o in sim._near(c, reach, 0.0):
		if o[0] > 3.0 and absf(o[1].d - c.d) < side and not sim.hidden(o[1]):
			return true
	return false


static func _behind(sim, c, reach: float, side := 99.0) -> bool:
	for o in sim._near(c, 0.0, reach):
		if absf(o[1].d - c.d) < side:
			return true
	return false


static func _want_fire(sim, c, skill: float, threat: bool) -> bool:
	match c.slot_a:
		Gear.ROCKET:
			return _ahead(sim, c, 105.0)
		Gear.GUN:
			return _ahead(sim, c, 40.0, 2.0)
		Gear.MINE, Gear.OIL:
			return _behind(sim, c, 24.0, 4.0) or (threat and skill > 0.6)
		Gear.SHIELD:
			return threat or (c.hp < c.hpmax * 0.4 and skill > 0.5) or c.slot_b == Gear.SHIELD
		Gear.EMP:
			return sim._near(c, 42.0, 42.0).size() >= (2 if skill > 0.6 else 1)
	return false


static func _want_ability(sim, c, a: Dictionary, skill: float, threat: bool) -> bool:
	if sim.rng.randf() > 0.25 + skill * 0.6:
		return false
	match a["id"]:
		"buzz", "firetrail", "glide", "shade", "hunt":
			return absf(sim.track.curv_at(c.s + 35.0)) < 0.013 and c.tm[T_BOOST] <= 0.1
		"draft":
			return c.ahead < 40.0
		"shell", "hide":
			return threat or c.hp < c.hpmax * 0.5
		"rebirth":
			return c.hp < c.hpmax * 0.45
		"hop":
			for h in sim.hazs:
				var g: float = sim.track.gap(c.s, h.s)
				if g > 6.0 and g < 22.0 and absf(h.d - c.d) < h.r + 1.0 and h.src != c.idx:
					return true
			return threat
		"spikes", "stomp":
			return not sim._near(c, a["r"] * 0.8, a["r"] * 0.8).is_empty()
		"sandstorm":
			return threat or not sim._near(c, 12.0, 12.0).is_empty()
		"charge", "horn":
			return _ahead(sim, c, 26.0, 2.6)
		"flock", "tentacle", "howl", "glacier":
			return _ahead(sim, c, a["range"] * 0.8)
		"sting", "discharge":
			return not sim._near(c, a["range"] * 0.8, a["range"] * 0.8).is_empty()
		"smoke", "web", "ink":
			return _behind(sim, c, 28.0)
	return false
