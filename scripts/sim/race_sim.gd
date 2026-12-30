## The race itself: movement, weapons, abilities, crashes. No engine nodes here:
## the server runs it as the judge, the phone runs the same code to show its own
## car without waiting for the network. One step is 1/30 s.
## auth = true is the judge: only he deals damage, gives pickups, sets places.
extends RefCounted

const Track := preload("res://scripts/sim/track.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Bot := preload("res://scripts/sim/bot.gd")

const HZ := 30
const DT := 1.0 / 30.0
const COUNTDOWN := 4.0             # seconds before the green light
const FINISH_WAIT := 25.0          # how long the rest may drive after the winner
const HARD_LIMIT := 300.0
const PERFECT_WINDOW := 0.35       # nitro pressed this close before the green light
const FIRST_CD := 7.0              # abilities wake up this long after the green light, at the latest

const CAR_L := 4.2
const CAR_W := 2.0
const EDGE := 1.0                  # centre of the car to its side

## Buttons in an input byte. FIRE, AB1, AB2, NITRO are presses, the rest are held.
const B_DRIFT := 1
const B_BRAKE := 2
const B_FIRE := 4
const B_AB1 := 8
const B_AB2 := 16
const B_NITRO := 32
const B_PRESS := B_FIRE | B_AB1 | B_AB2 | B_NITRO

## Everything that lasts some seconds lives in Car.tm[].
enum T {NITRO, BOOST, SHIELD, GUARD, GHOST, REFLECT, RAM, REVIVE, SLOW, STUN, EMP, BURN, SLIP, INK, INV, WRECK,
	GUN, HUNT, GLIDE, SMOKE, FIRE, STORM, DRAFT, CD1, CD2, HURT, COUNT}

## Events for sounds, effects and the feed: [E.X, ...]; view/race.gd reads every one of them.
enum E {GO, SHOT, SHOT_END, HAZ, HAZ_END, PICK, PICKUP, USE, ABIL, HURT, STUN, WRECK, RESPAWN, REVIVE, HEAL,
	SHIELD_HIT, SHIELD_OFF, REFLECT, CHAIN, LAP, FINISH, BUMP, WALL, PAD, JUMP, LAND, NITRO, MINI, PERFECT,
	EMPED, TRIGGER, GUNHIT, PLACE}

## Shots and things on the road.
enum P {ROCKET, BIRD, STING, HOOK}
enum H {MINE, OIL, WEB, FIRE, INK, ICE, SMOKE}
## What hurt a car (for the feed and quests): pickups keep their Gear ids.
const K_BUMP := 20
const K_RAM := 21
const K_ABIL := 30                 # + ability slot of the attacker

# ---- handling ----
const TURN := 1.42                 # rad/s at full lock
const ASSIST := 0.70               # share of the road's bend the car follows by itself
const ALIGN := 3.3                 # how fast the nose returns along the road
const ALIGN_DRIFT := 1.9
const GRIP := 8.6
const DRIFT_GRIP := 0.36
const DRIFT_TURN := 1.5
const NITRO_K := 0.30
const NITRO_T := 1.5               # one charge
const NITRO_MAX := 3.0
const GRAVITY := 19.0


class Car:
	var idx := 0
	var pid := ""
	var nick := ""
	var model := ""
	var paint := ""
	var bot := false
	var info := {}                 # what the clients need to draw it
	var vmax := 46.0
	var acc := 17.0
	var turn := 1.0
	var grip := 1.0
	var mass := 1.0
	var hpmax := 1000.0
	var dmgk := 1.0
	var cdk := 1.0
	var ab: Array = []             # numbers of the open abilities (Abil.at)
	var fx := {}                   # set effects and boosters by name
	# -- state --
	var lap := 0
	var s := 0.0
	var d := 0.0
	var yaw := 0.0                 # nose against the road, > 0 points right
	var vf := 0.0                  # speed along the nose
	var vl := 0.0                  # sideways slip, > 0 to the right
	var z := 0.0
	var vz := 0.0
	var st := 0.0                  # wheel position, follows the input
	var hp := 1000.0
	var nitro := 1.0
	var drift := false
	var dch := 0.0                 # drift charge, seconds
	var slot_a := 0
	var slot_b := 0
	var tm: Array[float] = []
	var boost_k := 0.0
	var slow_k := 0.0
	var fin := 0.0
	var place := 1
	var steer := 0                 # input -127..127
	var btn := 0
	# -- the judge's own notes --
	var guard_k := 0.0
	var solid := false
	var shield_hp := 0.0
	var burn_dps := 0.0
	var burn_src := -1
	var burn_kind := 0
	var ram_dmg := 0.0
	var ram_stun := 0.0
	var land_t := 0.0
	var land_k := 0.0
	var tow := 0.0                 # slipstream 0..1
	var ahead := 999.0             # metres to a car right in front
	var maxlap := 0
	var press_t := -99.0
	var drop_t := 0.0
	var gun_t := 0.0
	var safe_t := -9.0              # until then no new spin-out
	var brain := {}
	var stat := {"hits": 0, "wrecks": 0, "wrecked": 0, "picks": 0, "drift": 0.0, "nitro": 0, "abil": 0, "dmg": 0.0,
		"taken": 0.0, "dist": 0.0, "overtakes": 0}

	func _init() -> void:
		tm.resize(T.COUNT)
		tm.fill(0.0)

	## Speed across the road, > 0 to the right.
	func side() -> float:
		return vf * sin(yaw) + vl * cos(yaw)

	func busy() -> bool:
		return tm[T.STUN] > 0.0 or tm[T.WRECK] > 0.0


class Shot:
	var id := 0
	var kind := 0
	var src := 0
	var tgt := -1
	var s := 0.0
	var d := 0.0
	var v := 70.0
	var life := 4.0
	var dmg := 0.0
	var stun := 0.0
	var ex := {}                   # extra numbers of the ability
	var by := 0                    # K_*: what it was fired with


class Haz:
	var id := 0
	var kind := 0
	var src := 0
	var s := 0.0
	var d := 0.0
	var r := 2.0
	var half := 0.0                # extra half-length along the road
	var life := 10.0
	var age := 0.0
	var dmg := 0.0
	var ex := {}
	var by := 0
	var done := {}                 # cars it has already caught


var track: Track
var auth := true
var laps := 3
var tick := 0
var time := -COUNTDOWN
var cars: Array = []
var shots: Array = []
var hazs: Array = []
var pk_type := PackedInt32Array()
var pk_t := PackedFloat32Array()   # > 0: taken, comes back in so many seconds
var events: Array = []
var over := false
var first_fin := 0.0
var rng := RandomNumberGenerator.new()
var _id := 1
var _last_ram := {}


## entries: see make_car(); order is the starting grid.
func _init(track_id: String, entries: Array, seed_: int, judge := true) -> void:
	track = Track.new(track_id)
	laps = track.laps
	auth = judge
	rng.seed = seed_
	for i in entries.size():
		var c := make_car(entries[i], i)
		cars.append(c)
	# Everybody sees the same pickups: the bag is drawn from the race seed.
	var bag := RandomNumberGenerator.new()
	bag.seed = seed_ ^ 0x5bd1
	for r in track.rows.size():
		pk_type.append_array(_row(bag))
	pk_t.resize(pk_type.size())
	_places()


## A row of four different pickups: always something to shoot and something to live on.
static func _row(r: RandomNumberGenerator) -> PackedInt32Array:
	var attack := [Gear.ROCKET, Gear.ROCKET, Gear.GUN, Gear.MINE, Gear.OIL, Gear.EMP]
	var live := [Gear.REPAIR, Gear.SHIELD, Gear.NITRO, Gear.NITRO]
	var out: Array = [attack[r.randi() % attack.size()], live[r.randi() % live.size()]]
	var rest := [Gear.ROCKET, Gear.MINE, Gear.REPAIR, Gear.SHIELD, Gear.NITRO, Gear.EMP, Gear.GUN, Gear.OIL]
	while out.size() < 4:
		var x: int = rest[r.randi() % rest.size()]
		if not x in out:
			out.append(x)
	for i in range(3, 0, -1):
		var j := r.randi() % (i + 1)
		var t: int = out[i]
		out[i] = out[j]
		out[j] = t
	return PackedInt32Array(out)


## e: {pid, nick, model, paint, bot, stats: [5 totals], cd: share, ab: [[id, level]], fx: [names], ...}
## Totals grow several times over a car's life; log2 keeps the gap in speed small
## and leaves armour and fire power linear.
func make_car(e: Dictionary, i: int) -> Car:
	var c := Car.new()
	c.idx = i
	c.pid = e.get("pid", "")
	c.nick = e.get("nick", "")
	c.model = e["model"]
	c.paint = e.get("paint", "")
	c.bot = e.get("bot", false)
	c.info = e
	for f in e.get("fx", []):
		c.fx[f] = true
	var st: Array = e["stats"]
	c.vmax = 46.0 * (1.0 + 0.10 * _log(st[0]))
	c.acc = 17.0 * (1.0 + 0.22 * _log(st[1]))
	var hk := 1.0 + 0.13 * _log(st[2] * (1.12 if c.fx.has("grip") else 1.0))
	c.turn = hk
	c.grip = hk
	c.hpmax = st[3] * 10.0 * (1.2 if c.fx.has("plate") else 1.0)
	c.hp = c.hpmax
	c.mass = sqrt(maxf(0.25, st[3] / 100.0))
	c.dmgk = st[4] / 100.0
	c.cdk = 1.0 - clampf(float(e.get("cd", 0.0)), 0.0, 0.4)
	for a in e.get("ab", []):
		var x: Dictionary = Abil.at(a[0], int(a[1]))
		# Nobody fires from the grid: the first seconds are for driving.
		c.tm[T.CD1 + c.ab.size()] = minf(x["cd"] * c.cdk * 0.5, FIRST_CD + 3.0 * c.ab.size())
		c.ab.append(x)
	c.nitro = NITRO_MAX if c.fx.has("nos") else 1.0
	if c.fx.has("ammo"):
		c.slot_a = Gear.ROCKET
		c.slot_b = Gear.MINE
	# Grid: two columns behind the line; the race starts by crossing it.
	c.s = track.length - 9.0 - (i / 2) * 9.0 - (i % 2) * 4.0
	c.d = -3.2 if i % 2 == 0 else 3.2
	c.brain = {"skill": float(e.get("skill", 0.6)), "seed": i * 1.7}
	return c


static func _log(x: float) -> float:
	return log(maxf(20.0, x) / 100.0) / log(2.0)


func prog(c: Car) -> float:
	return c.lap * track.length + c.s


func total() -> float:
	return (laps + 1) * track.length


func _emit(e: Array) -> void:
	if auth:
		events.append(e)


# ------------------------------------------------------------------- step --
func step() -> void:
	tick += 1
	var before := time
	time += DT
	if time < 0.0:
		for c: Car in cars:
			c.st = move_toward(c.st, c.steer / 127.0, 8.0 * DT)
			if c.btn & B_NITRO:
				c.press_t = time
			c.btn &= ~B_PRESS
		return
	if before < 0.0:
		_emit([E.GO])
		for c: Car in cars:
			if c.press_t > -PERFECT_WINDOW:
				_boost(c, 1.3, 0.34)
				c.vf = 12.0
				_emit([E.PERFECT, c.idx])
	var lead := -1e9
	for c: Car in cars:
		if c.fin <= 0.0:
			lead = maxf(lead, prog(c))
	for c: Car in cars:
		_car(c, lead)
	_contacts()
	_shots()
	if auth:
		_pickups()
		_hazards()
		_effects()
		_places()
		_check_over()


func _car(c: Car, lead: float) -> void:
	var tm := c.tm
	var was_wreck := tm[T.WRECK] > 0.0
	for i in T.COUNT:
		if tm[i] > 0.0:
			tm[i] = maxf(0.0, tm[i] - DT)
	if was_wreck:
		if tm[T.WRECK] > 0.0:
			c.vf = 0.0
			c.vl = 0.0
			c.btn &= ~B_PRESS
			return
		c.hp = c.hpmax * 0.7
		c.vf = c.vmax * 0.6
		c.vl = 0.0
		c.yaw = 0.0
		c.z = 0.0
		c.vz = 0.0
		c.d = clampf(c.d, -3.5, 3.5)
		tm[T.INV] = 2.2
		_emit([E.RESPAWN, c.idx])
	if c.fin > 0.0:
		Bot.cruise(self, c)

	var stunned := tm[T.STUN] > 0.0
	var air := c.z > 0.02 or c.vz > 0.0
	var k := track.curv_at(c.s)
	var hw := track.half_at(c.s)

	# -- buttons --
	if c.btn & B_PRESS and c.fin <= 0.0:
		if not stunned and tm[T.EMP] <= 0.0:
			if c.btn & B_NITRO and c.nitro >= 1.0 and tm[T.NITRO] <= 0.25:
				c.nitro -= 1.0
				tm[T.NITRO] = NITRO_T * (1.2 if c.fx.has("nos") else 1.0) * (1.25 if c.fx.has("volta") else 1.0)
				c.stat["nitro"] += 1
				_emit([E.NITRO, c.idx])
			if c.btn & B_AB1:
				_ability(c, 0)
			if c.btn & B_AB2:
				_ability(c, 1)
			if c.btn & B_FIRE and c.slot_a > 0:
				_fire(c)
	c.btn &= ~B_PRESS

	# -- drift --
	c.st = move_toward(c.st, 0.0 if stunned else c.steer / 127.0, 8.0 * DT)
	var hold := (c.btn & B_DRIFT) != 0 and not stunned and not air and c.vf > 16.0
	if hold and (c.drift or absf(c.st) > 0.25):
		c.drift = true
		if absf(c.st) > 0.15 or absf(c.vl) > 3.0:
			c.dch = minf(2.6, c.dch + DT)
			c.nitro = minf(NITRO_MAX, c.nitro + 0.24 * DT * (1.4 if c.fx.has("gekko") else 1.0))
			c.stat["drift"] += c.vf * DT
	elif c.drift:
		c.drift = false
		if not stunned and c.dch > 0.8:
			_boost(c, 0.5 + 0.35 * c.dch, 0.24)
			_emit([E.MINI, c.idx, 1 if c.dch < 1.7 else 2])
		c.dch = 0.0
	c.nitro = minf(NITRO_MAX, c.nitro + 0.03 * DT)

	# -- nose and slip --
	var rate := TURN * c.turn * (0.4 + 0.6 * minf(1.0, c.vf / 22.0))
	var sdot := (c.vf * cos(c.yaw) - c.vl * sin(c.yaw)) / maxf(0.35, 1.0 - c.d * k)
	var bend := k * sdot
	var omega := bend
	if not air:
		omega = c.st * rate * (DRIFT_TURN if c.drift else 1.0) + ASSIST * bend - c.yaw * (ALIGN_DRIFT if c.drift else ALIGN)
	c.yaw = clampf(c.yaw + (omega - bend) * DT, -1.15, 1.15)
	if not air:
		c.vl -= c.vf * omega * DT
		var g := GRIP * c.grip * track.grip
		if c.drift:
			g *= DRIFT_GRIP
		if tm[T.SLIP] > 0.0:
			g *= 0.16
		var keep := exp(-g * DT)
		c.vf -= absf(c.vl) * (1.0 - keep) * (0.05 if c.drift else 0.16)
		c.vl *= keep

	# -- speed --
	var m := 1.0 + 0.045 * c.tow
	if tm[T.NITRO] > 0.0:
		m += NITRO_K
	if tm[T.BOOST] > 0.0:
		m += c.boost_k
	if tm[T.DRAFT] > 0.0:
		var dr := _own(c, "draft")
		m += dr["spd2"] if c.ahead < dr["range"] else dr["spd"]
	m = minf(m, 1.62)
	if tm[T.SLOW] > 0.0:
		m *= 1.0 - c.slow_k
	if absf(c.d) > hw and not air:
		m *= 0.84
	if c.fin > 0.0:
		m = 0.62
	else:
		m *= 1.0 + clampf((lead - prog(c) - 15.0) / 350.0, 0.0, 1.0) * 0.06
	var top := c.vmax * m
	if stunned:
		c.vf = maxf(minf(c.vf, 9.0), c.vf - 26.0 * DT)
	elif not air:
		if (c.btn & B_BRAKE) != 0:
			c.vf = maxf(4.0, c.vf - 34.0 * DT)
		elif c.vf < top:
			var a := c.acc * (2.1 if m > 1.15 else 1.0)
			c.vf = minf(top, c.vf + a * (1.03 - pow(c.vf / top, 2.0)) * DT)
		else:
			c.vf = maxf(top, c.vf - 13.0 * DT)
		c.vf -= 5.0 * track.grade_at(c.s) * DT
	c.vf = maxf(0.0, c.vf)

	# -- move --
	var vs := c.vf * cos(c.yaw) - c.vl * sin(c.yaw)
	var ds := vs / maxf(0.35, 1.0 - c.d * k) * DT
	var s0 := c.s
	c.s += ds
	c.d += c.side() * DT
	c.stat["dist"] += ds
	if air:
		c.z += c.vz * DT
		c.vz -= GRAVITY * DT
		if c.z <= 0.0:
			c.z = 0.0
			c.vz = 0.0
			_emit([E.LAND, c.idx])
			if c.land_t > 0.0:
				_boost(c, c.land_t, c.land_k)
			c.land_t = 0.0
	else:
		for r in track.ramps:
			if s0 < r[0] and c.s >= r[0] and absf(c.d - r[1]) < r[2] and c.vf > 18.0:
				c.z = 0.03
				c.vz = 3.4 + c.vf * 0.085
				c.land_t = 0.7
				c.land_k = 0.18
				_emit([E.JUMP, c.idx])
		for p in track.pads:
			if s0 < p[0] + 3.0 and c.s >= p[0] - 3.0 and absf(c.d - p[1]) < 2.1:
				if tm[T.BOOST] <= 0.0 or c.boost_k < 0.28:
					_emit([E.PAD, c.idx])
				_boost(c, 0.9, 0.28)
	_wrap(c)

	# -- walls --
	var lim := hw + Track.VERGE - EDGE
	if absf(c.d) > lim:
		var sg := signf(c.d)
		var into := c.side() * sg
		c.d = sg * lim
		if into > 0.0:
			c.vf *= 1.0 - clampf(into * 0.014, 0.004, 0.30)
			# Slide along the wall: turn the nose away and drop the sideways speed.
			c.yaw = c.yaw * 0.35 if c.yaw * sg > 0.0 else c.yaw
			c.vl = -(c.vf * sin(c.yaw)) - sg * into * 0.22
			if into > 5.0:
				_emit([E.WALL, c.idx, int(into)])
				if auth and into > 9.0 and c.fin <= 0.0:
					_hurt(c, into * 3.0 * c.hpmax / 1000.0, c.idx, K_BUMP)


func _wrap(c: Car) -> void:
	if c.s >= track.length:
		c.s -= track.length
		c.lap += 1
		if c.lap > c.maxlap:
			c.maxlap = c.lap
			if auth and c.lap > laps and c.fin <= 0.0:
				_finish(c)
			elif c.lap > 1:
				_emit([E.LAP, c.idx, c.lap])
	elif c.s < 0.0:
		c.s += track.length
		c.lap -= 1


func _finish(c: Car) -> void:
	c.fin = maxf(0.01, time)
	var n := 0
	for o: Car in cars:
		if o.fin > 0.0:
			n += 1
	c.place = n
	if first_fin <= 0.0:
		first_fin = c.fin
	for i in [T.STUN, T.BURN, T.SLOW, T.EMP, T.SLIP]:
		c.tm[i] = 0.0
	_emit([E.FINISH, c.idx, n, c.fin])


func _boost(c: Car, t: float, k: float) -> void:
	if c.tm[T.BOOST] <= 0.0 or k >= c.boost_k:
		c.boost_k = k
	c.tm[T.BOOST] = maxf(c.tm[T.BOOST], t)


func _slow(c: Car, t: float, k: float) -> void:
	if c.tm[T.INV] > 0.0 or c.fin > 0.0:
		return
	if c.tm[T.SLOW] <= 0.0 or k >= c.slow_k:
		c.slow_k = k
	c.tm[T.SLOW] = maxf(c.tm[T.SLOW], t)


## The numbers of the car's own ability by id ({} if it has none).
func _own(c: Car, id: String) -> Dictionary:
	for a in c.ab:
		if a["id"] == id:
			return a
	return {}


# ---------------------------------------------------------------- contacts --
func _contacts() -> void:
	var m := cars.size()
	for c: Car in cars:
		c.tow = 0.0
		c.ahead = 999.0
	for i in m:
		var a: Car = cars[i]
		if a.tm[T.WRECK] > 0.0:
			continue
		for j in range(i + 1, m):
			var b: Car = cars[j]
			if b.tm[T.WRECK] > 0.0:
				continue
			var g := track.gap(a.s, b.s)
			if absf(g) > 60.0:
				continue
			var dd := b.d - a.d
			if absf(dd) < 2.4:
				var back: Car = a if g > 0.0 else b
				var far := absf(g)
				if far > CAR_L * 0.8:
					back.ahead = minf(back.ahead, far)
					if far < 26.0 and absf(dd) < 1.6:
						back.tow = maxf(back.tow, 1.0 - (far - CAR_L) / 26.0)
			if absf(g) < CAR_L and absf(dd) < CAR_W and absf(a.z - b.z) < 1.1:
				if a.tm[T.INV] <= 0.0 and b.tm[T.INV] <= 0.0:
					_bump(a, b, g, dd)


func _bump(a: Car, b: Car, g: float, dd: float) -> void:
	var ox := CAR_L - absf(g)
	var oy := CAR_W - absf(dd)
	var wa := b.mass / (a.mass + b.mass)
	var wb := 1.0 - wa
	var force := 0.0
	if oy < ox * 0.6:
		var sg := 1.0 if dd >= 0.0 else -1.0
		a.d -= sg * oy * wa
		b.d += sg * oy * wb
		var rel := (a.side() - b.side()) * sg
		if rel > 0.0:
			force = rel
			a.vl -= sg * rel * wa * 1.3
			b.vl += sg * rel * wb * 1.3
	else:
		var sg := 1.0 if g >= 0.0 else -1.0
		a.s -= sg * ox * wa
		b.s += sg * ox * wb
		_wrap(a)
		_wrap(b)
		var rel := (a.vf - b.vf) * sg
		if rel > 0.0:
			force = rel
			a.vf = maxf(0.0, a.vf - sg * rel * wa * 1.15)
			b.vf = maxf(0.0, b.vf + sg * rel * wb * 1.15)
	if not auth:
		return
	if force > 4.0:
		_emit([E.BUMP, a.idx, b.idx, int(force)])
	_ram(a, b, signf(dd) if dd != 0.0 else 1.0)
	_ram(b, a, -signf(dd) if dd != 0.0 else -1.0)


func _ram(a: Car, b: Car, dir: float) -> void:
	if a.tm[T.RAM] <= 0.0 and a.tm[T.HUNT] <= 0.0:
		return
	var key := a.idx * 16 + b.idx
	if time - float(_last_ram.get(key, -9.0)) < 0.9:
		return
	_last_ram[key] = time
	if _hit(b, a.ram_dmg * a.dmgk, a.ram_stun, a.idx, K_RAM):
		b.vl += dir * 9.0


# ----------------------------------------------------------------- damage --
## Damage that a shield, a guard or armour may soften. Returns what went through.
func _hurt(c: Car, dmg: float, src: int, by: int) -> float:
	if not auth or c.tm[T.INV] > 0.0 or c.tm[T.WRECK] > 0.0 or c.fin > 0.0:
		return 0.0
	if c.tm[T.SHIELD] > 0.0:
		var eat := minf(c.shield_hp, dmg)
		c.shield_hp -= eat
		dmg -= eat
		if c.shield_hp <= 0.5:
			c.tm[T.SHIELD] = 0.0
			_emit([E.SHIELD_OFF, c.idx])
		else:
			_emit([E.SHIELD_HIT, c.idx])
	if c.tm[T.GUARD] > 0.0:
		dmg *= 1.0 - c.guard_k
	if dmg < 0.5:
		return 0.0
	c.hp -= dmg
	c.tm[T.HURT] = 5.0
	c.stat["taken"] += dmg
	if src != c.idx and src >= 0:
		cars[src].stat["dmg"] += dmg
	_emit([E.HURT, c.idx, src, by, int(dmg)])
	if c.hp <= 0.0:
		if c.tm[T.REVIVE] > 0.0:
			_revive(c)
		else:
			_wreck(c, src, by)
	return dmg


## A blow: damage plus a spin-out. A shield that holds eats both. True if it landed.
func _hit(c: Car, dmg: float, stun: float, src: int, by: int) -> bool:
	if c.tm[T.INV] > 0.0 or c.tm[T.WRECK] > 0.0 or c.fin > 0.0:
		return false
	var shielded := c.tm[T.SHIELD] > 0.0
	_hurt(c, dmg, src, by)
	if src != c.idx and src >= 0:
		cars[src].stat["hits"] += 1
	if shielded or c.tm[T.WRECK] > 0.0 or c.tm[T.INV] > 0.0:
		return false
	if stun > 0.0 and not (c.solid and c.tm[T.GUARD] > 0.0):
		_stun(c, stun)
	return true


func _stun(c: Car, t: float) -> void:
	if time < c.safe_t:
		c.vf *= 0.85
		return
	c.safe_t = time + t + 1.6
	c.tm[T.STUN] = maxf(c.tm[T.STUN], t)
	c.tm[T.BOOST] = 0.0
	c.tm[T.NITRO] = 0.0
	c.vf *= 0.68
	c.drift = false
	c.dch = 0.0
	_emit([E.STUN, c.idx, t])


func _wreck(c: Car, src: int, by: int) -> void:
	for i in T.COUNT:
		if i != T.CD1 and i != T.CD2:
			c.tm[i] = 0.0
	c.tm[T.WRECK] = 2.3
	c.hp = 0.0
	c.drift = false
	c.dch = 0.0
	c.slot_a = 0
	c.slot_b = 0
	c.stat["wrecked"] += 1
	if src != c.idx and src >= 0:
		cars[src].stat["wrecks"] += 1
	_emit([E.WRECK, c.idx, src, by])


func _revive(c: Car) -> void:
	var a := _own(c, "rebirth")
	c.hp = c.hpmax * 0.6
	c.tm[T.REVIVE] = 0.0
	c.tm[T.INV] = 1.6
	_boost(c, 1.5, 0.3)
	_emit([E.REVIVE, c.idx])
	for o in _near(c, a["r"], a["r"]):
		_hit(o[1], a["dmg"] * c.dmgk, 0.5, c.idx, K_ABIL + 1)


func _heal(c: Car, share: float) -> void:
	var v := minf(c.hpmax - c.hp, c.hpmax * share)
	c.hp += v
	c.tm[T.BURN] = 0.0
	_emit([E.HEAL, c.idx, int(v)])


func _empty(c: Car, t: float) -> void:
	if c.tm[T.INV] > 0.0 or c.fin > 0.0 or c.tm[T.WRECK] > 0.0:
		return
	if c.tm[T.SHIELD] > 0.0:
		_emit([E.SHIELD_HIT, c.idx])
		return
	c.tm[T.EMP] = maxf(c.tm[T.EMP], t)
	c.tm[T.NITRO] = 0.0
	_emit([E.EMPED, c.idx, t])


## Other cars within so many metres ahead and behind, nearest first: [distance, car].
func _near(c: Car, fwd: float, back: float) -> Array:
	var out := []
	for o: Car in cars:
		if o == c or o.tm[T.WRECK] > 0.0 or o.fin > 0.0:
			continue
		var g := track.gap(c.s, o.s)
		if g <= fwd and g >= -back:
			out.append([g, o])
	out.sort_custom(func(x, y): return absf(x[0]) < absf(y[0]))
	return out


func hidden(c: Car) -> bool:
	return c.tm[T.GHOST] > 0.0 or c.tm[T.SMOKE] > 0.0 or c.tm[T.STORM] > 0.0


## The nearest car ahead a rocket may follow (-1: none).
func target_of(c: Car, reach: float) -> int:
	for o in _near(c, reach, 0.0):
		if o[0] > 2.0 and not hidden(o[1]) and o[1].tm[T.INV] <= 0.0:
			return o[1].idx
	return -1


# ---------------------------------------------------------------- weapons --
func _fire(c: Car) -> void:
	var it := c.slot_a
	var w: Dictionary = Gear.PICKUPS[it]
	if not auth:
		# The phone only empties the slot; the judge's answer brings the rest.
		c.slot_a = c.slot_b
		c.slot_b = 0
		return
	if not (c.fx.has("salvo") and rng.randf() < 0.25):
		c.slot_a = c.slot_b
		c.slot_b = 0
	_emit([E.USE, c.idx, it])
	match it:
		Gear.ROCKET:
			_shoot(c, P.ROCKET, target_of(c, w["range"]), 78.0, w["dmg"], w["stun"], it)
		Gear.MINE:
			_drop(c, H.MINE, -3.6, 0.0, w["r"], w["life"], it, w["dmg"], {"stun": w["stun"]})
		Gear.OIL:
			_drop(c, H.OIL, -4.2, 0.0, w["r"], w["life"], it, 0.0, {"stun": w["stun"]})
		Gear.SHIELD:
			c.tm[T.SHIELD] = w["t"]
			c.shield_hp = w["absorb"] * c.hpmax / 1000.0
		Gear.GUN:
			c.tm[T.GUN] = w["t"]
			c.gun_t = 0.0
		Gear.EMP:
			for o in _near(c, w["range"], w["range"]):
				_empty(o[1], w["t"])
				if o[1].tm[T.SHIELD] <= 0.0:
					_slow(o[1], w["t"], w["slow"])
				c.stat["hits"] += 1


func _shoot(c: Car, kind: int, tgt: int, speed: float, dmg: float, stun: float, by: int, ex := {}, dir := 1.0) -> void:
	var p := Shot.new()
	p.id = _id
	_id += 1
	p.kind = kind
	p.src = c.idx
	p.tgt = tgt
	p.s = track.wrap_s(c.s + 2.6 * dir)
	p.d = c.d
	p.v = maxf(speed, c.vf + 30.0) if dir > 0.0 else -maxf(12.0, speed - c.vf)
	p.life = 3.4
	p.dmg = dmg * c.dmgk
	p.stun = stun
	p.by = by
	p.ex = ex
	shots.append(p)
	_emit([E.SHOT, p.id, kind, c.idx, tgt, p.s, p.d, p.v])


func _drop(c: Car, kind: int, ds: float, dd: float, r: float, life: float, by: int, dmg: float, ex := {}, half := 0.0) -> void:
	var h := Haz.new()
	h.id = _id
	_id += 1
	h.kind = kind
	h.src = c.idx
	h.s = track.wrap_s(c.s + ds)
	h.d = clampf(c.d + dd, -track.half_at(h.s), track.half_at(h.s)) if half == 0.0 else 0.0
	h.r = r
	h.half = half
	h.life = life
	h.by = by
	h.dmg = dmg * c.dmgk
	h.ex = ex
	hazs.append(h)
	_emit([E.HAZ, h.id, kind, c.idx, h.s, h.d, r, half, life])


# -------------------------------------------------------------- abilities --
func _ability(c: Car, i: int) -> void:
	if i >= c.ab.size() or c.tm[T.CD1 + i] > 0.0:
		return
	var a: Dictionary = c.ab[i]
	if a["id"] == "hop" and c.z > 0.02:
		return
	c.tm[T.CD1 + i] = a["cd"] * c.cdk
	c.stat["abil"] += 1
	_emit([E.ABIL, c.idx, i])
	var by := K_ABIL + i
	# What the car does to itself happens at once on the phone too.
	match a["id"]:
		"buzz":
			_boost(c, a["t"], a["spd"])
		"shell", "hide":
			c.tm[T.GUARD] = a["t"]
			c.guard_k = a["guard"]
			c.solid = a["id"] == "shell"
			if a["id"] == "hide":
				c.tm[T.REFLECT] = a["t"]
		"hop":
			c.z = 0.03
			c.vz = a["vz"]
			c.land_t = a["t"]
			c.land_k = a["spd"]
		"smoke":
			c.tm[T.SMOKE] = a["t"]
			c.drop_t = 0.0
		"charge", "horn":
			c.tm[T.RAM] = a["t"]
			c.ram_dmg = a["dmg"]
			c.ram_stun = a["stun"]
			_boost(c, a["t"], a["spd"])
		"draft":
			c.tm[T.DRAFT] = a["t"]
		"sandstorm":
			c.tm[T.STORM] = a["t"]
		"glide":
			c.tm[T.GLIDE] = a["t"]
			_boost(c, a["t"], a["spd"])
		"shade":
			c.tm[T.GHOST] = a["t"]
			_boost(c, a["t"], a["spd"])
		"firetrail":
			c.tm[T.FIRE] = a["t"]
			c.drop_t = 0.0
			_boost(c, a["t"], a["spd"])
		"hunt":
			c.tm[T.HUNT] = a["t"]
			c.ram_dmg = a["dmg"]
			c.ram_stun = a["stun"]
			_boost(c, a["t"], a["spd"])
		"rebirth":
			c.tm[T.REVIVE] = a["t"]
	if not auth:
		return
	# What it does to the others is up to the judge.
	match a["id"]:
		"rebirth":
			_heal(c, a["heal"])
		"spikes":
			for o in _near(c, a["r"], a["r"]):
				if _hit(o[1], a["dmg"] * c.dmgk, 0.0, c.idx, by):
					_slow(o[1], a["t"], a["slow"])
		"stomp":
			for o in _near(c, a["r"], a["r"]):
				if _hit(o[1], a["dmg"] * c.dmgk, a["stun"], c.idx, by):
					o[1].z = 0.03
					o[1].vz = 5.0
		"flock":
			var ts := []
			for o in _near(c, a["range"], 0.0):
				if o[0] > 2.0 and not hidden(o[1]):
					ts.append(o[1].idx)
			for q in int(a["n"]):
				var t: int = ts[q % ts.size()] if not ts.is_empty() else -1
				_shoot(c, P.BIRD, t, 72.0 + q * 5.0, a["dmg"], a["stun"], by, {"spread": (q - 1) * 3.0})
		"sting":
			var ns := _near(c, a["range"], a["range"])
			var pick: Array = [30.0, null]
			for o in ns:
				if not hidden(o[1]):
					pick = o
					break
			_shoot(c, P.STING, pick[1].idx if pick[1] != null else -1, 84.0, a["dmg"], 0.0, by,
				{"burn": a["burn"], "t": a["t"], "slow": a["slow"]}, 1.0 if pick[0] >= 0.0 else -1.0)
		"discharge":
			var hits := []
			for o in _near(c, a["range"], a["range"]):
				if hits.size() < int(a["n"]):
					hits.append(o[1].idx)
			_emit([E.CHAIN, c.idx, hits])
			for q in hits:
				if _hit(cars[q], a["dmg"] * c.dmgk, 0.0, c.idx, by):
					_empty(cars[q], a["emp"])
		"web":
			_drop(c, H.WEB, -4.5, 0.0, a["r"], a["life"], by, 0.0, {"slow": a["slow"], "t": a["t"]})
		"glacier":
			var len2: float = a["range"] * 0.5
			for o in _near(c, a["range"], 0.0):
				_hit(o[1], a["dmg"] * c.dmgk, 0.0, c.idx, by)
			_drop(c, H.ICE, len2 + 4.0, 0.0, 11.0, a["life"], by, 0.0, {}, len2)
		"tentacle":
			_shoot(c, P.HOOK, target_of(c, a["range"]), 130.0, a["dmg"], 0.0, by, {"slow": a["slow"], "t": a["t"], "spd": a["spd"]})
		"ink":
			for q in int(a["n"]):
				_drop(c, H.INK, -4.5 - q * 7.0, rng.randf_range(-3.0, 3.0), a["r"], a["life"], by, 0.0, {"ink": a["ink"], "slip": a["slip"]})
		"howl":
			for o in _near(c, a["range"], 25.0):
				_empty(o[1], a["emp"])
				if o[1].tm[T.SHIELD] <= 0.0:
					_slow(o[1], a["t"], a["slow"])
				c.stat["hits"] += 1


# ------------------------------------------------------ shots and hazards --
func _shots() -> void:
	var keep := []
	for p: Shot in shots:
		p.life -= DT
		var k := track.curv_at(p.s)
		p.s = track.wrap_s(p.s + p.v / maxf(0.4, 1.0 - p.d * k) * DT)
		var t: Car = cars[p.tgt] if p.tgt >= 0 else null
		if t != null and (hidden(t) or t.tm[T.WRECK] > 0.0 or t.fin > 0.0):
			p.tgt = -1
			t = null
		if t != null:
			var far := absf(track.gap(p.s, t.s))
			var want := t.d + (float(p.ex.get("spread", 0.0)) if far > 25.0 else 0.0)
			# Homing is strong far away and lazy at the last metres: a sharp move saves.
			var turn := 15.0 if p.kind == P.HOOK else (11.0 if far > 12.0 else 5.0)
			p.d = move_toward(p.d, want, turn * DT)
		p.d = clampf(p.d, -track.half_at(p.s) - 1.0, track.half_at(p.s) + 1.0)
		if not auth:
			keep.append(p)
			continue
		var end := p.life <= 0.0
		if end:
			_emit([E.SHOT_END, p.id, -1])
		else:
			for c: Car in cars:
				if c.idx == p.src or c.tm[T.WRECK] > 0.0 or c.fin > 0.0 or c.tm[T.INV] > 0.0:
					continue
				if absf(track.gap(p.s, c.s)) < 3.0 and absf(p.d - c.d) < 1.7 and c.z < 1.5:
					end = _shot_hits(p, c)
					break
		if not end:
			keep.append(p)
	shots = keep


## True when the shot is spent.
func _shot_hits(p: Shot, c: Car) -> bool:
	if c.tm[T.REFLECT] > 0.0 and p.kind != P.HOOK:
		_emit([E.REFLECT, c.idx, p.id])
		var back := p.src
		p.tgt = back
		p.src = c.idx
		p.v = -maxf(20.0, absf(p.v) * 0.6) if p.v > 0.0 else absf(p.v) + 40.0
		p.life = 3.0
		p.s = track.wrap_s(c.s + signf(p.v) * 3.4)
		_emit([E.SHOT, p.id, p.kind, p.src, p.tgt, p.s, p.d, p.v])
		return false
	_emit([E.SHOT_END, p.id, c.idx])
	var a: Car = cars[p.src]
	if _hit(c, p.dmg, p.stun, p.src, p.by):
		match p.kind:
			P.STING:
				c.tm[T.BURN] = p.ex["t"]
				c.burn_dps = p.ex["burn"] * a.dmgk
				c.burn_src = p.src
				c.burn_kind = p.by
				_slow(c, p.ex["t"], p.ex["slow"])
			P.HOOK:
				_slow(c, p.ex["t"], p.ex["slow"])
				_boost(a, 1.6, p.ex["spd"])
	return true


func _hazards() -> void:
	var keep := []
	for h: Haz in hazs:
		h.age += DT
		h.life -= DT
		if h.life <= 0.0:
			_emit([E.HAZ_END, h.id, -1])
			continue
		var gone := false
		for c: Car in cars:
			if c.z > 0.5 or c.tm[T.WRECK] > 0.0 or c.fin > 0.0 or c.tm[T.INV] > 0.0:
				continue
			# Your own mine wakes up for you after a second and a half, the rest never.
			if c.idx == h.src and not (h.kind == H.MINE and h.age > 1.5):
				continue
			if absf(track.gap(h.s, c.s)) > h.half + h.r + 1.2 or absf(h.d - c.d) > h.r + 0.5:
				continue
			if c.tm[T.GLIDE] > 0.0 and h.kind != H.SMOKE:
				continue
			match h.kind:
				H.MINE:
					gone = true
					_hit(c, h.dmg, h.ex["stun"], h.src, h.by)
				H.FIRE:
					if c.tm[T.SHIELD] <= 0.0:
						c.tm[T.BURN] = maxf(c.tm[T.BURN], 0.35)
						c.burn_dps = h.dmg
						c.burn_src = h.src
						c.burn_kind = h.by
				H.ICE:
					c.tm[T.SLIP] = maxf(c.tm[T.SLIP], 0.25)
				H.SMOKE:
					_slow(c, 0.25, h.ex["slow"])
				_:
					if h.done.has(c.idx):
						continue
					h.done[c.idx] = true
					if h.src != c.idx:
						cars[h.src].stat["hits"] += 1
					if c.tm[T.SHIELD] > 0.0:
						_emit([E.SHIELD_HIT, c.idx])
						continue
					match h.kind:
						H.OIL:
							if not (c.solid and c.tm[T.GUARD] > 0.0):
								_stun(c, h.ex["stun"])
						H.WEB:
							_slow(c, h.ex["t"], h.ex["slow"])
						H.INK:
							c.tm[T.INK] = h.ex["ink"]
							c.tm[T.SLIP] = maxf(c.tm[T.SLIP], h.ex["slip"])
					_emit([E.TRIGGER, h.id, h.kind, c.idx])
			if gone:
				_emit([E.HAZ_END, h.id, c.idx])
				break
		if not gone:
			keep.append(h)
	hazs = keep


## Things that go on by themselves: gun, burning, trails, storm, regeneration.
func _effects() -> void:
	for c: Car in cars:
		if c.tm[T.WRECK] > 0.0:
			continue
		if c.tm[T.BURN] > 0.0:
			_burn(c)
		if c.tm[T.GUN] > 0.0 and c.tm[T.STUN] <= 0.0:
			c.gun_t -= DT
			if c.gun_t <= 0.0:
				var w: Dictionary = Gear.PICKUPS[Gear.GUN]
				c.gun_t = w["every"]
				for o in _near(c, w["range"], 0.0):
					if o[0] > 1.0 and absf(o[1].d - c.d - tan(c.yaw) * o[0] * 0.5) < 1.5 + o[0] * 0.025:
						var dealt := _hurt(o[1], w["dmg"] * c.dmgk, c.idx, Gear.GUN)
						if dealt > 0.0:
							_emit([E.GUNHIT, c.idx, o[1].idx])
							c.brain["gh"] = int(c.brain.get("gh", 0)) + 1
							if int(c.brain["gh"]) % 5 == 0:
								c.stat["hits"] += 1
						break
		if c.tm[T.SMOKE] > 0.0 or c.tm[T.FIRE] > 0.0:
			c.drop_t -= DT
			if c.drop_t <= 0.0 and c.z < 0.5:
				if c.tm[T.FIRE] > 0.0:
					var a := _own(c, "firetrail")
					c.drop_t = 0.11
					_drop(c, H.FIRE, -3.0, 0.0, a["r"], a["life"], K_ABIL, a["burn"])
				else:
					var a := _own(c, "smoke")
					c.drop_t = 0.3
					_drop(c, H.SMOKE, -3.5, 0.0, a["r"], a["life"], K_ABIL, 0.0, {"slow": a["slow"]})
		if c.tm[T.STORM] > 0.0:
			var a := _own(c, "sandstorm")
			for o in _near(c, a["r"], a["r"]):
				_slow(o[1], 0.3, a["slow"])
		if c.fx.has("basalt") and c.tm[T.HURT] <= 0.0 and c.hp < c.hpmax:
			c.hp = minf(c.hpmax, c.hp + c.hpmax * 0.02 * DT)


func _burn(c: Car) -> void:
	# Burning is told in lumps, three times a second, or the feed would drown.
	c.brain["bn"] = float(c.brain.get("bn", 0.0)) + c.burn_dps * DT
	if tick % 10 == 0 or c.tm[T.BURN] <= DT:
		var v: float = c.brain["bn"]
		c.brain["bn"] = 0.0
		if v > 0.0:
			_hurt(c, v, c.burn_src, c.burn_kind)


func _pickups() -> void:
	for i in pk_type.size():
		if pk_t[i] > 0.0:
			pk_t[i] -= DT
			if pk_t[i] <= 0.0:
				pk_t[i] = 0.0
				_emit([E.PICKUP, i, pk_type[i]])
	for c: Car in cars:
		if c.tm[T.WRECK] > 0.0 or c.fin > 0.0 or c.z > 1.6:
			continue
		var reach := 1.9 if not c.fx.has("magnet") else 4.6
		for r in track.rows.size():
			if absf(track.gap(track.rows[r][0], c.s)) > 2.6:
				continue
			for q in 4:
				var i := r * 4 + q
				if pk_t[i] <= 0.0 and absf(track.spots[i][1] - c.d) < reach:
					if _take(c, pk_type[i]):
						_emit([E.PICK, i, c.idx, pk_type[i]])
						pk_t[i] = 5.0
						# Something else grows here next time.
						pk_type[i] = _row(rng)[q]


func _take(c: Car, it: int) -> bool:
	if it == Gear.REPAIR:
		_heal(c, Gear.PICKUPS[it]["heal"])
	elif it == Gear.NITRO:
		c.nitro = minf(NITRO_MAX, c.nitro + 1.0)
	elif c.slot_a == 0:
		c.slot_a = it
	elif c.slot_b == 0:
		c.slot_b = it
	else:
		return false
	c.stat["picks"] += 1
	return true


# ----------------------------------------------------------------- places --
func _places() -> void:
	var order := cars.duplicate()
	order.sort_custom(func(x, y):
		if x.fin > 0.0 or y.fin > 0.0:
			return x.fin > 0.0 and (y.fin <= 0.0 or x.fin < y.fin)
		return prog(x) > prog(y))
	for i in order.size():
		var c: Car = order[i]
		if c.place != i + 1:
			if auth and time > 1.5 and i + 1 < c.place and c.fin <= 0.0:
				c.stat["overtakes"] += c.place - i - 1
				if c.fx.has("hornet"):
					_boost(c, 2.0, 0.10)
				if c.tm[T.HUNT] > 0.0:
					var a := _own(c, "hunt")
					c.tm[T.HUNT] = minf(a["t"] * 2.0, c.tm[T.HUNT] + a["ext"])
					_boost(c, c.tm[T.HUNT], a["spd"])
			c.place = i + 1


func _check_over() -> void:
	var all := true
	var humans := true
	for c: Car in cars:
		if c.fin <= 0.0:
			all = false
			if not c.bot:
				humans = false
	if all or (humans and first_fin > 0.0) or (first_fin > 0.0 and time > first_fin + FINISH_WAIT) or time > HARD_LIMIT:
		over = true


## Final table: finished cars by time, then the others by distance.
func results() -> Array:
	var order := cars.duplicate()
	order.sort_custom(func(x, y): return x.place < y.place)
	var out := []
	for c: Car in order:
		out.append({"idx": c.idx, "pid": c.pid, "nick": c.nick, "model": c.model, "place": c.place,
			"time": snappedf(c.fin, 0.01), "bot": c.bot, "stat": c.stat})
	return out


# -------------------------------------------------------------- snapshots --
## The state of everything that moves, about 45 bytes per car.
func pack() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.put_u32(tick)
	b.put_u8(cars.size())
	for c: Car in cars:
		b.put_u8(c.lap & 255)
		b.put_float(c.s)
		b.put_float(c.d)
		b.put_float(c.yaw)
		b.put_float(c.vf)
		b.put_float(c.vl)
		b.put_half(c.z)
		b.put_half(c.vz)
		b.put_half(c.st)
		b.put_half(c.nitro)
		b.put_half(c.dch)
		b.put_half(c.boost_k)
		b.put_half(c.slow_k)
		b.put_half(c.land_t)
		b.put_half(c.land_k)
		b.put_u16(int(clampf(c.hp / c.hpmax, 0.0, 1.0) * 1000.0))
		b.put_u8(c.slot_a | (c.slot_b << 4))
		b.put_8(c.steer)
		b.put_u8((c.btn & 3) | (4 if c.drift else 0) | (8 if c.fin > 0.0 else 0) | (c.place << 4))
		if c.fin > 0.0:
			b.put_float(c.fin)
		var mask := 0
		for i in T.COUNT:
			if c.tm[i] > 0.0:
				mask |= 1 << i
		b.put_u32(mask)
		for i in T.COUNT:
			if mask & (1 << i):
				b.put_u16(int(c.tm[i] * 1000.0))
	b.put_u8(mini(255, shots.size()))
	for i in mini(255, shots.size()):
		var p: Shot = shots[i]
		b.put_u16(p.id & 0xffff)
		b.put_float(p.s)
		b.put_half(p.d)
	return b.data_array


func unpack(b: StreamPeerBuffer) -> void:
	tick = b.get_u32()
	time = -COUNTDOWN + tick * DT
	for i in b.get_u8():
		var c: Car = cars[i]
		c.lap = b.get_u8()
		if c.lap > 250:
			c.lap -= 256
		c.s = b.get_float()
		c.d = b.get_float()
		c.yaw = b.get_float()
		c.vf = b.get_float()
		c.vl = b.get_float()
		c.z = b.get_half()
		c.vz = b.get_half()
		c.st = b.get_half()
		c.nitro = b.get_half()
		c.dch = b.get_half()
		c.boost_k = b.get_half()
		c.slow_k = b.get_half()
		c.land_t = b.get_half()
		c.land_k = b.get_half()
		c.hp = b.get_u16() / 1000.0 * c.hpmax
		var sl := b.get_u8()
		c.slot_a = sl & 15
		c.slot_b = sl >> 4
		c.steer = b.get_8()
		var fl := b.get_u8()
		c.btn = fl & 3
		c.drift = (fl & 4) != 0
		c.place = fl >> 4
		c.fin = b.get_float() if fl & 8 else 0.0
		var mask := b.get_u32()
		for q in T.COUNT:
			c.tm[q] = b.get_u16() / 1000.0 if mask & (1 << q) else 0.0
	var seen := {}
	for i in b.get_u8():
		var id := b.get_u16()
		var s := b.get_float()
		var d := b.get_half()
		seen[id] = true
		for p: Shot in shots:
			if p.id & 0xffff == id:
				p.s = s
				p.d = d


## The phone keeps shots and hazards from events (it never decides who is hit).
func apply_event(e: Array) -> void:
	match int(e[0]):
		E.SHOT:
			for p: Shot in shots:
				if p.id == e[1]:
					shots.erase(p)
					break
			var p := Shot.new()
			p.id = e[1]
			p.kind = e[2]
			p.src = e[3]
			p.tgt = e[4]
			p.s = e[5]
			p.d = e[6]
			p.v = e[7]
			shots.append(p)
		E.SHOT_END:
			shots = shots.filter(func(p): return p.id != e[1])
		E.HAZ:
			var h := Haz.new()
			h.id = e[1]
			h.kind = e[2]
			h.src = e[3]
			h.s = e[4]
			h.d = e[5]
			h.r = e[6]
			h.half = e[7]
			h.life = e[8]
			hazs.append(h)
		E.HAZ_END:
			hazs = hazs.filter(func(h): return h.id != e[1])
		E.PICK:
			pk_t[e[1]] = 5.0
		E.PICKUP:
			pk_t[e[1]] = 0.0
			pk_type[e[1]] = e[2]
