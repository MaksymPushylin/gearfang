## A race on the screen. Online the phone runs the same simulation as the server:
## its own car answers at once, every message from the server puts all cars where
## they really are and the unanswered steering is played again on top of it.
## In training the simulation here is the only one.
extends Node3D

const Sim := preload("res://scripts/sim/race_sim.gd")
const Bot := preload("res://scripts/sim/bot.gd")
const Wire := preload("res://scripts/net/wire.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Cars := preload("res://scripts/data/cars.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Models := preload("res://scripts/view/models.gd")
const CarView := preload("res://scripts/view/car_view.gd")
const TrackView := preload("res://scripts/view/track_view.gd")
const Fx := preload("res://scripts/view/fx.gd")
const Hud := preload("res://scripts/view/hud.gd")

const T := Sim.T
const E := Sim.E
const ENGINE := {"turtle": "eng_diesel", "bison": "eng_v8", "raven": "eng_v8", "ray": "eng_electric", "rhino": "eng_diesel", "widow": "eng_v8",
	"mammoth": "eng_diesel", "fenrir": "eng_v8", "kraken": "eng_v8", "phoenix": "eng_v8"}
const ABIL_SOUND := {"buzz": "nitro_start", "shell": "shield_on", "hop": "hop", "spikes": "spikes", "smoke": "smoke", "charge": "charge", "draft": "glide",
	"flock": "flock", "sting": "sting", "sandstorm": "storm", "horn": "charge", "hide": "reflect", "discharge": "zap", "glide": "glide", "web": "web",
	"shade": "ghost", "firetrail": "fire", "rebirth": "rebirth", "stomp": "stomp", "glacier": "ice", "tentacle": "hook", "ink": "ink", "howl": "howl", "hunt": "hunt"}

signal ended(result: Dictionary)

var app
var net
var audio
var sim
var me
var my := 0
var local := false
var mode := "rank"
var track_view
var fx
var hud
var cam: Camera3D
var vis: Array = []                # one Dictionary per car
var pick_nodes: Array = []
var shot_nodes := {}
var haz_nodes := {}
var seq := 0
var pending: Array = []
var acc := 0.0
var rate := 1.0
var started := false
var finished := false
var auto := false                  # the computer drives my car (checks of the picture)
var quality := 2                   # 0 low, 1 middle, 2 high
var _cam_d := 0.0
var _cam_yaw := 0.0
var _fov := 66.0
var _shake := 0.0
var _light := -2
var _go_t := 0.0
var _eng
var _eng_n
var _skid
var _wind
var _alarm
var _gun
var _threat := 0.0
var _hold_place := 0
var _last_btn := 0
var _snap_ms := 0
var _done := false


func setup(m: Dictionary, is_local: bool, a) -> void:
	app = a
	net = a.net
	audio = a.audio
	quality = a.quality()
	local = is_local
	mode = m.get("mode", "train")
	my = m["you"]
	sim = Sim.new(m["track"], m["entries"], m["seed"], local)
	me = sim.cars[my]
	track_view = TrackView.new(sim.track, quality > 0)
	add_child(track_view)
	fx = Fx.new()
	add_child(fx)
	for c in sim.cars:
		_add_car(c)
	_add_pickups()
	cam = Camera3D.new()
	cam.fov = 66.0
	cam.near = 0.2
	cam.far = 460.0
	add_child(cam)
	cam.make_current()
	_cam_d = me.d
	hud = Hud.new()
	hud.race = self
	app.ui.add_child(hud)
	_sounds()
	if m.has("late"):
		var l: Dictionary = m["late"]
		for i in l["pk"].size():
			sim.pk_type[i] = l["pk"][i]
			sim.pk_t[i] = l["pt"][i]
		for h in l["haz"]:
			sim.apply_event(h)
			_haz_add(h)
	_camera(0.0, true)
	if local:
		started = true
	else:
		net.snapshot.connect(_on_snap)


func _exit_tree() -> void:
	if not local and net.snapshot.is_connected(_on_snap):
		net.snapshot.disconnect(_on_snap)
	if is_instance_valid(hud):
		hud.queue_free()


func _add_car(c) -> void:
	var v := CarView.new(c.model, c.paint)
	add_child(v)
	var x := {"view": v, "c": c, "prev": _state(c), "cur": _state(c), "err": [0.0, 0.0, 0.0], "spin": 0.0, "v": 0.0, "side": 0.0, "pos": Vector3.ZERO,
		"tf": Transform3D(), "flames": [], "mark": null, "wrecked": false, "loop": null, "power": 0.0, "close": false}
	x["smoke"] = Fx.emitter({"n": 22, "life": 0.75, "v": [0.5, 2.0], "size": [0.7, 1.7], "g": 1.0, "spread": 180.0,
		"ramp": ["ffffff70", "ffffff48", "ffffff00"], "add": false}, false)
	x["smoke"].emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	x["smoke"].emission_box_extents = Vector3(v.size.x * 0.45, 0.1, 0.3)
	x["smoke"].position = Vector3(0, 0.25, v.size.z * 0.36)
	v.add_child(x["smoke"])
	x["fire"] = Fx.emitter({"n": 18, "life": 0.5, "v": [1.0, 3.0], "size": [0.6, 1.3], "g": 5.0, "spread": 40.0,
		"ramp": ["ffe9a0c0", "ff8a2ab0", "d5342b00"], "add": true}, false)
	x["fire"].emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	x["fire"].emission_box_extents = Vector3(v.size.x * 0.4, 0.3, v.size.z * 0.3)
	x["fire"].position.y = v.size.y * 0.7
	v.add_child(x["fire"])
	for p in v.points("exhaust").slice(0, 4 if v.points("exhaust").size() <= 4 else 8):
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = 0.15 if v.points("exhaust").size() <= 2 else 0.10
		cone.height = 1.0
		cone.radial_segments = 8
		cone.rings = 4
		var sm := ShaderMaterial.new()
		sm.shader = preload("res://shaders/flame.gdshader")
		var n := Models.node(cone, sm)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# The tip looks back.
		n.basis = Basis(Vector3.RIGHT, PI * 0.5)
		n.position = p + Vector3(0, 0, 0.5)
		n.visible = false
		v.body.add_child(n)
		x["flames"].append([n, p])
	vis.append(x)


static func _state(c) -> Array:
	return [c.lap, c.s, c.d, c.yaw, c.z]


func _add_pickups() -> void:
	var disc := CylinderMesh.new()
	disc.top_radius = 1.0
	disc.bottom_radius = 1.15
	disc.height = 0.10
	disc.radial_segments = 18
	for i in sim.track.spots.size():
		var sp: Array = sim.track.spots[i]
		var n := Node3D.new()
		n.position = sim.track.point(sp[0], sp[1], 0.0)
		var item := MeshInstance3D.new()
		item.position.y = 1.15
		item.material_override = Models.mat()
		n.add_child(item)
		var base := MeshInstance3D.new()
		base.mesh = disc
		base.position.y = 0.05
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		base.material_override = m
		base.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(base)
		add_child(n)
		pick_nodes.append({"n": n, "item": item, "base": base, "type": -1, "s": sp[0], "k": 1.0})
		_set_pick(i)


func _set_pick(i: int) -> void:
	var p: Dictionary = pick_nodes[i]
	var t: int = sim.pk_type[i]
	if p["type"] == t:
		return
	p["type"] = t
	var g: Dictionary = Gear.PICKUPS[t]
	var m := Models.item(g["key"])
	if m == null:
		m = SphereMesh.new()
		m.radius = 0.5
		m.height = 1.0
	p["item"].mesh = m
	var c := Color(g["color"]).lightened(0.15)
	c.a = 0.75
	p["base"].material_override.albedo_color = c


func _sounds() -> void:
	_eng = audio.loop(ENGINE.get(me.model, "eng_small"), self)
	_eng_n = audio.loop("nitro_loop", self)
	_skid = audio.loop("skid_loop", self)
	_wind = audio.loop("wind_loop", self)
	_alarm = audio.loop("alarm_loop", self)
	_gun = audio.loop("gun_loop", self)
	for x in vis:
		if x["c"] != me:
			x["loop"] = audio.loop(ENGINE.get(x["c"].model, "eng_small"), x["view"], true)


# ------------------------------------------------------------------ time --
func _process(delta: float) -> void:
	if sim == null:
		return
	if started and not _done:
		acc += minf(delta, 0.2) * rate
		while acc >= Sim.DT:
			acc -= Sim.DT
			_tick()
	_draw_cars(delta)
	_draw_things(delta)
	_camera(delta)
	_noise(delta)
	hud.frame(delta)


func _tick() -> void:
	for x in vis:
		x["prev"] = x["cur"]
	var ctl: Array = hud.read()
	var steer: int = ctl[0]
	var btn: int = ctl[1]
	if finished:
		btn = 0
	var cd0: float = me.tm[T.CD1]
	var cd1: float = me.tm[T.CD2]
	var nit: float = me.tm[T.NITRO]
	if local:
		me.steer = steer
		me.btn = btn
		for c in sim.cars:
			if c != me or auto:
				Bot.think(sim, c)
	else:
		seq = (seq + 1) & 0xffff
		net.input(seq, steer, btn)
		pending.append([seq, steer, btn])
		if pending.size() > 90:
			pending.pop_front()
		me.steer = steer
		me.btn = btn
	sim.step()
	# Own actions are heard and seen at once.
	if me.tm[T.CD1] > cd0 + 0.5:
		_ability(my, 0)
	if me.tm[T.CD2] > cd1 + 0.5:
		_ability(my, 1)
	if me.tm[T.NITRO] > nit + 0.5:
		_nitro(my)
	for x in vis:
		x["cur"] = _state(x["c"])
	if local:
		for e in sim.events:
			_event(e)
		sim.events.clear()
		if sim.over and not _done:
			_done = true
			ended.emit({"local": true, "table": sim.results(), "you": my, "place": me.place, "stat": me.stat, "track": sim.track.id})


func _on_snap(b: PackedByteArray) -> void:
	if b.size() < 9 or b[0] != Wire.SNAP:
		return
	var ack := b.decode_u16(1)
	# Too many inputs wait on the server: slow the clock a little, and back.
	rate = clampf(1.0 + (1.6 - b[3]) * 0.02, 0.94, 1.06)
	while not pending.is_empty() and ((ack - int(pending[0][0])) & 0xffff) < 0x8000:
		pending.pop_front()
	var sp := StreamPeerBuffer.new()
	sp.data_array = b
	sp.seek(4)
	var before := []
	for c in sim.cars:
		before.append(_state(c))
	var held := [me.steer, me.btn]
	sim.unpack(sp)
	var evs := Wire.read_events(sp)
	for e in evs:
		sim.apply_event(e)
	if started:
		for p in pending:
			me.steer = p[1]
			me.btn = p[2]
			sim.step()
		me.steer = held[0]
		me.btn = held[1]
	for i in vis.size():
		var x: Dictionary = vis[i]
		var now := _state(x["c"])
		if not started:
			x["cur"] = now
			x["prev"] = now
			continue
		var ds: float = (now[0] - before[i][0]) * sim.track.length + now[1] - before[i][1]
		var dd: float = now[2] - before[i][2]
		var dy: float = now[3] - before[i][3]
		x["cur"] = now
		var pr: Array = x["prev"]
		x["prev"] = [pr[0], pr[1] + ds, pr[2] + dd, pr[3] + dy, now[4] if absf(now[4] - pr[4]) > 1.5 else pr[4]]
		var er: Array = x["err"]
		if absf(ds) > 12.0 or absf(dd) > 7.0:
			x["err"] = [0.0, 0.0, 0.0]
			x["prev"] = now
		else:
			x["err"] = [er[0] - ds, er[1] - dd, er[2] - dy]
	started = true
	_snap_ms = Time.get_ticks_msec()
	for e in evs:
		_event(e)


# ------------------------------------------------------------------ cars --
func _ramp(s: float, d: float) -> float:
	for r in sim.track.ramps:
		var g: float = sim.track.gap(s, r[0])
		if g > 0.0 and g < 5.0 and absf(d - r[1]) < r[2]:
			return 1.0 - g / 5.0
	return 0.0


func _draw_cars(delta: float) -> void:
	var k := clampf(acc / Sim.DT, 0.0, 1.0)
	var calm := exp(-delta * 9.0)
	for x in vis:
		var c = x["c"]
		var v: CarView = x["view"]
		var a: Array = x["prev"]
		var b: Array = x["cur"]
		var er: Array = x["err"]
		er[0] *= calm
		er[1] *= calm
		er[2] *= calm
		var s: float = lerpf(a[1] + (a[0] - b[0]) * sim.track.length, b[1], k) + er[0]
		var d: float = lerpf(a[2], b[2], k) + er[1]
		var yaw: float = lerpf(a[3], b[3], k) + er[2]
		var z: float = lerpf(a[4], b[4], k)
		x["s"] = s
		x["d"] = d
		if z < 0.05:
			z += _ramp(s, d)
		if c.tm[T.GLIDE] > 0.0:
			z += 0.45 + 0.08 * sin(Time.get_ticks_msec() * 0.006)
		var dead: bool = c.tm[T.WRECK] > 0.0
		if dead != x["wrecked"]:
			x["wrecked"] = dead
			v.visible = not dead
		if c.tm[T.STUN] > 0.0:
			x["spin"] += delta * 11.0
		elif x["spin"] != 0.0:
			var left: float = fposmod(-x["spin"], TAU)
			x["spin"] = 0.0 if left < delta * 11.0 else x["spin"] + delta * 11.0
		var fr: Transform3D = sim.track.frame(s)
		var up := fr.basis.y
		var pos := fr.origin + fr.basis.x * d + up * z
		var bas := fr.basis.rotated(up, -yaw - x["spin"])
		if c.z > 0.05:
			bas = bas.rotated(bas.x, clampf(c.vz * 0.022, -0.16, 0.2))
		v.transform = Transform3D(bas, pos)
		x["pos"] = pos
		x["tf"] = v.transform
		# Leaning: sideways force and how the speed changes.
		var push: float = (c.vf - x["v"]) / maxf(delta, 0.001)
		x["v"] = lerpf(x["v"], c.vf, minf(1.0, delta * 9.0))
		var hw: float = sim.track.half_at(s)
		var off: bool = absf(d) > hw - 0.3 and c.z < 0.05
		v.drive(delta, c.vf, c.st, c.vf * (c.st * 1.2 + sim.track.curv_at(s) * c.vf), clampf(push, -30, 30), 0.045 if off else 0.006)
		_look(x, c, v, off, delta)


func _look(x: Dictionary, c, v: CarView, off: bool, delta: float) -> void:
	var tm: Array = c.tm
	var slide: bool = (c.drift or absf(c.vl) > 5.0 or tm[T.STUN] > 0.0) and c.z < 0.05 and c.vf > 6.0
	var th: Dictionary = track_view.th
	x["smoke"].emitting = (slide or off) and quality > 0 and v.visible
	if x["smoke"].emitting:
		x["smoke"].color = Color(th["dust"], 0.9) if off or sim.track.id != "city" and sim.track.id != "port" else Color(0.92, 0.92, 0.95, 0.9)
	if slide and v.visible:
		_scratch(x, c, v)
	else:
		x["mark"] = null
	x["fire"].emitting = tm[T.BURN] > 0.0 and v.visible
	# Flames grow with the boost and flutter.
	var boost := 0.0
	if tm[T.NITRO] > 0.0:
		boost = 1.0
	elif tm[T.BOOST] > 0.0:
		boost = 0.45 + c.boost_k
	x["power"] = move_toward(x["power"], boost, delta * 6.0)
	for f in x["flames"]:
		var n: MeshInstance3D = f[0]
		n.visible = x["power"] > 0.03
		if n.visible:
			var len: float = x["power"] * (1.5 + 0.35 * sin(Time.get_ticks_msec() * 0.05 + f[1].x * 9.0))
			n.scale = Vector3(0.8 + x["power"] * 0.6, len, 0.8 + x["power"] * 0.6)
			n.position = f[1] + Vector3(0, 0, len * 0.5)
			var hot: bool = tm[T.NITRO] > 0.0
			n.material_override.set_shader_parameter("tail", Color("1890ff") if hot else Color("ff5a14"))
			n.material_override.set_shader_parameter("core", Color("d8fbff") if hot else Color("ffe9a0"))
	# A rival between the camera and my car turns to glass: the road must be seen.
	var gap: float = (v.position - cam.position).dot(-cam.basis.z)
	var close: bool = c != me and gap < (5.4 if x["close"] else 4.7) and v.position.distance_to(cam.position) < 9.0
	x["close"] = close
	if tm[T.INV] > 0.0:
		v.ghost(fmod(tm[T.INV], 0.24) > 0.09, Color("b8d8ff"), 1.2)
	elif tm[T.GHOST] > 0.0:
		v.ghost(true, Color("ff4a6a") if c.model == "widow" else Color("9ac8ff"), 0.9 if c == me else 0.22)
	else:
		v.ghost(close, Color("c8d4e6"), 0.3)
	var sh := Color.TRANSPARENT
	if tm[T.SHIELD] > 0.0:
		sh = Color(0.25, 0.6, 1.0)
	elif tm[T.REFLECT] > 0.0:
		sh = Color(0.9, 0.95, 1.0)
	elif tm[T.GUARD] > 0.0:
		sh = Color(1.0, 0.72, 0.2)
	elif tm[T.RAM] > 0.0 or tm[T.HUNT] > 0.0:
		sh = Color(1.0, 0.2, 0.12)
	elif tm[T.REVIVE] > 0.0:
		sh = Color(1.0, 0.55, 0.1)
	elif tm[T.EMP] > 0.0:
		sh = Color(0.65, 0.3, 1.0) if fmod(tm[T.EMP], 0.2) > 0.1 else Color(0.2, 0.05, 0.4)
	v.shield(sh.a > 0.0 and (c == me or gap > 5.8), sh)
	if tm[T.STORM] > 0.0 and quality > 0 and randf() < delta * 26.0:
		var a := randf() * TAU
		fx.burst("dust", v.position + Vector3(cos(a), 0.12, sin(a)) * randf_range(4.0, 13.0), Color("e0b070"), 2.4)


## Two unbroken lines behind a sliding car, whatever the frame rate is.
func _scratch(x: Dictionary, c, v: CarView) -> void:
	var up: Vector3 = v.basis.y
	var now := [v.transform * Vector3(v.size.x * -0.4, 0.025, v.size.z * 0.3), v.transform * Vector3(v.size.x * 0.4, 0.025, v.size.z * 0.3)]
	if x["mark"] == null or now[0].distance_to(x["mark"][0]) > 25.0:
		x["mark"] = now
		return
	var far: float = now[0].distance_to(x["mark"][0])
	if far < 0.6:
		return
	var steps := int(ceil(far / 1.0))
	for w in 2:
		var a: Vector3 = x["mark"][w]
		var b: Vector3 = now[w]
		var dir := (b - a).normalized()
		var bas := Basis(dir.cross(up).normalized(), up, -dir)
		for i in steps:
			fx.mark(Transform3D(bas.scaled_local(Vector3(1, 1, far / steps)), a.lerp(b, (i + 0.5) / steps)))
	x["mark"] = now


# ---------------------------------------------------------------- things --
func _draw_things(delta: float) -> void:
	var t := Time.get_ticks_msec() * 0.001
	for i in pick_nodes.size():
		var p: Dictionary = pick_nodes[i]
		var g: float = sim.track.gap(me.s, p["s"])
		var seen := g > -25.0 and g < 150.0
		p["n"].visible = seen
		if not seen:
			continue
		var there: bool = sim.pk_t[i] <= 0.0
		if there:
			_set_pick(i)
		p["k"] = move_toward(p["k"], 1.0 if there else 0.0, delta * (4.0 if there else 9.0))
		p["item"].visible = p["k"] > 0.02
		p["base"].visible = p["k"] > 0.02
		if p["item"].visible:
			p["item"].rotation.y = t * 1.9 + i
			p["item"].position.y = 1.12 + 0.14 * sin(t * 2.6 + i * 1.3)
			p["item"].scale = Vector3.ONE * (1.25 * p["k"])
	var alive := {}
	for s in sim.shots:
		alive[s.id] = true
		if not shot_nodes.has(s.id):
			_shot_add(s)
		var n: Dictionary = shot_nodes[s.id]
		var at: float = s.s + s.v * acc
		var fr: Transform3D = sim.track.frame(at)
		var want: Vector3 = fr.origin + fr.basis.x * s.d + fr.basis.y * (0.75 if s.kind != Sim.P.BIRD else 1.7 + 0.3 * sin(t * 9.0 + s.id))
		var node: Node3D = n["n"]
		node.position = want if n["new"] else node.position.lerp(want, minf(1.0, delta * 24.0))
		n["new"] = false
		node.basis = fr.basis if s.v > 0.0 else fr.basis.rotated(fr.basis.y, PI)
		if s.kind == Sim.P.HOOK:
			_line(n, vis[s.src]["pos"] + Vector3(0, 0.7, 0), node.position)
	for id in shot_nodes.keys():
		if not alive.has(id):
			shot_nodes[id]["n"].queue_free()
			if shot_nodes[id].has("line"):
				shot_nodes[id]["line"].queue_free()
			shot_nodes.erase(id)
	var live := {}
	for h in sim.hazs:
		live[h.id] = true
		if not local:
			h.life -= delta
			h.age += delta
		if haz_nodes.has(h.id):
			_haz_look(haz_nodes[h.id], h, t)
	for id in haz_nodes.keys():
		if not live.has(id):
			haz_nodes[id]["n"].queue_free()
			haz_nodes.erase(id)


func _shot_add(s) -> void:
	var name: String = ["rocket_fly", "bird", "sting", "hook"][s.kind]
	var n := Node3D.new()
	var m := Models.item(name, "fx")
	if m == null:
		m = BoxMesh.new()
		m.size = Vector3(0.3, 0.3, 1.2)
	n.add_child(Models.node(m, Models.mat(Color.WHITE, Color.WHITE, 2.6)))
	var tr := Fx.emitter({"n": 20, "life": 0.45, "v": [0.0, 0.6], "size": [0.35, 0.8], "g": 0.5, "spread": 180.0,
		"ramp": ["fff0b0d0", "ff9a40a0", "80808000"] if s.kind == Sim.P.ROCKET else ["b8c8ffc0", "8090d080", "8090d000"], "add": s.kind != Sim.P.ROCKET}, false)
	tr.position.z = 0.7
	n.add_child(tr)
	add_child(n)
	# Particles look at where they are in the world: only after they are in the tree.
	tr.emitting = s.kind != Sim.P.HOOK
	shot_nodes[s.id] = {"n": n, "new": true}


func _line(n: Dictionary, a: Vector3, b: Vector3) -> void:
	if not n.has("line"):
		var c := CylinderMesh.new()
		c.top_radius = 0.10
		c.bottom_radius = 0.22
		c.height = 1.0
		c.radial_segments = 6
		var m := StandardMaterial3D.new()
		m.albedo_color = Color("1c6a6a")
		m.roughness = 0.4
		n["line"] = Models.node(c, m)
		add_child(n["line"])
	var len := maxf(0.1, a.distance_to(b))
	var y := (b - a) / len
	var x := y.cross(Vector3.UP).normalized()
	n["line"].transform = Transform3D(Basis(x, y * len, x.cross(y)), (a + b) * 0.5)


func _haz_add(e: Array) -> void:
	var kind: int = e[2]
	var s: float = e[4]
	var d: float = e[5]
	var r: float = e[6]
	var fr: Transform3D = sim.track.frame(s)
	var n := Node3D.new()
	n.transform = Transform3D(fr.basis, fr.origin + fr.basis.x * d + fr.basis.y * 0.04)
	var rec := {"n": n, "kind": kind}
	match kind:
		Sim.H.MINE:
			var m := Models.item("mine_live", "fx")
			if m != null:
				rec["mat"] = Models.new_mat(Color.WHITE, Color.WHITE, 2.0)
				n.add_child(Models.node(m, rec["mat"]))
		Sim.H.FIRE:
			for q in 3:
				var c := CylinderMesh.new()
				c.top_radius = 0.0
				c.bottom_radius = 0.55
				c.height = 1.0
				c.radial_segments = 7
				c.rings = 3
				var sm := ShaderMaterial.new()
				sm.shader = preload("res://shaders/flame.gdshader")
				sm.set_shader_parameter("core", Color("ffe28a"))
				sm.set_shader_parameter("tail", Color("ff4a10"))
				var f := Models.node(c, sm)
				f.position = Vector3((q - 1) * 0.8, 0.5, randf_range(-0.4, 0.4))
				f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				n.add_child(f)
		Sim.H.SMOKE:
			var cl: Array = Fx.cloud(r, Color(0.58, 0.55, 0.55, 0.8))
			n.add_child(cl[0])
			rec["cloud"] = cl[1]
		Sim.H.ICE:
			n.transform = Transform3D.IDENTITY
			var half: float = e[7]
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var cuts := int(half * 2.0 / 3.0)
			for i in cuts + 1:
				var q := s - half + i * half * 2.0 / cuts
				var h: float = sim.track.half_at(q)
				for x in 2:
					st.set_uv(Vector2(i * 3.0 / 10.0, x))
					st.set_normal(Vector3.UP)
					st.add_vertex(sim.track.point(q, (x * 2 - 1) * h, 0.05))
			for i in cuts:
				for k in [i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3]:
					st.add_index(k)
			n.add_child(Models.node(st.commit(), _decal(5, rec)))
			var ice := Models.item("ice", "fx")
			if ice != null:
				for i in int(half / 3.0):
					var q := s - half + i * 6.0
					var c := Models.node(ice, Models.mat(Color.WHITE, Color.WHITE, 1.0))
					c.transform = sim.track.frame(q) * Transform3D(Basis(Vector3.UP, i * 1.7).scaled(Vector3.ONE * randf_range(0.7, 1.3)),
						Vector3((sim.track.half_at(q) + 0.5) * (1 if i % 2 == 0 else -1), 0, 0))
					n.add_child(c)
		_:
			var pm := PlaneMesh.new()
			pm.size = Vector2.ONE * (r * 2.3 if kind != Sim.H.WEB else r * 2.0)
			var k: int = {Sim.H.OIL: 1, Sim.H.WEB: 2, Sim.H.INK: 4}[kind]
			var dn := Models.node(pm, _decal(k, rec))
			dn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n.add_child(dn)
	rec["born"] = Time.get_ticks_msec()
	add_child(n)
	haz_nodes[int(e[1])] = rec


func _decal(kind: int, rec: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/decal.gdshader")
	m.set_shader_parameter("kind", kind)
	m.set_shader_parameter("seed", randf() * 9.0)
	m.set_shader_parameter("age", 0.1)
	rec["decal"] = m
	return m


func _haz_look(rec: Dictionary, h, t: float) -> void:
	var age: float = (Time.get_ticks_msec() - rec["born"]) * 0.001
	var fade := clampf(h.life / 0.8, 0.0, 1.0)
	if rec.has("decal"):
		rec["decal"].set_shader_parameter("age", minf(1.0, 0.25 + age * 2.5) * fade)
	elif rec.has("mat"):
		rec["mat"].set_shader_parameter("glow", 3.2 if fmod(t, 0.5) < 0.25 else 0.4)
	elif rec["kind"] == Sim.H.FIRE:
		rec["n"].scale = Vector3(1, minf(1.0, age * 4.0) * (0.4 + 0.6 * fade) * 1.5, 1)
	elif rec["kind"] == Sim.H.SMOKE:
		rec["n"].scale = Vector3.ONE * (minf(1.0, 0.35 + age * 1.6) * (0.5 + 0.5 * fade))
		rec["cloud"].albedo_color.a = 0.8 * fade


# ---------------------------------------------------------------- events --
func who(i: int) -> String:
	return sim.cars[i].nick if i >= 0 and i < sim.cars.size() else ""


func _event(e: Array) -> void:
	match int(e[0]):
		E.GO:
			audio.play("go")
			_go_t = 1.4
		E.SHOT:
			_note_shot(e)
		E.SHOT_END:
			if shot_nodes.has(e[1]):
				var n: Node3D = shot_nodes[e[1]]["n"]
				if e[2] >= 0:
					fx.explode(n.position, 0.9)
					audio.at("explosion_1", n.position, 1.0, randf_range(0.92, 1.1))
				else:
					fx.burst("smoke", n.position, Color.WHITE, 0.5)
		E.HAZ:
			_haz_add(e)
			var p: Vector3 = sim.track.point(e[4], e[5], 0.3)
			match int(e[2]):
				Sim.H.MINE: audio.at("mine_drop", p)
				Sim.H.OIL: audio.at("oil_drop", p)
		E.HAZ_END:
			if haz_nodes.has(e[1]) and haz_nodes[e[1]]["kind"] == Sim.H.MINE and e[2] >= 0:
				var p: Vector3 = haz_nodes[e[1]]["n"].position
				fx.explode(p, 1.1)
				audio.at("explosion_2", p)
		E.PICK:
			var p: Dictionary = pick_nodes[e[1]]
			fx.burst("star", p["n"].position + Vector3(0, 1, 0), Color(Gear.PICKUPS[e[3]]["color"]).lightened(0.4))
			if e[2] == my:
				audio.play("repair" if e[3] == Gear.REPAIR else "pickup")
				hud.got(e[3])
		E.USE:
			_used(e[1], e[2])
		E.ABIL:
			if e[1] != my or local:
				if not (local and e[1] == my):
					_ability(e[1], e[2])
		E.HURT:
			var x: Dictionary = vis[e[1]]
			x["view"].flash(Color(1.0, 0.25, 0.15), 0.8)
			if e[1] == my:
				hud.hurt(e[4], e[2], e[3])
				_shake = maxf(_shake, clampf(e[4] / 700.0, 0.08, 0.7))
				if e[3] != Gear.GUN:
					app.buzz(35)
			if e[2] == my and e[1] != my:
				hud.dealt(e[1], e[4])
		E.STUN:
			audio.at("spinout", vis[e[1]]["pos"], 1.0 if e[1] == my else 0.7)
			vis[e[1]]["spin"] += 0.01
			if e[1] == my:
				_shake = maxf(_shake, 0.5)
				app.buzz(60)
		E.WRECK:
			var p: Vector3 = vis[e[1]]["pos"]
			fx.explode(p, 1.9, Models.paints(sim.cars[e[1]].model, sim.cars[e[1]].paint)[0])
			audio.at("wreck", p)
			hud.feed(e[2], e[1], e[3])
			if e[1] == my:
				_shake = 1.0
				app.buzz(160)
				hud.say(tr("РАЗБИТ"), Color("d5342b"))
			elif e[2] == my:
				hud.say(tr("РАЗБИЛ: %s") % who(e[1]), Color("f5b80a"))
		E.RESPAWN:
			audio.at("respawn", vis[e[1]]["pos"])
			vis[e[1]]["err"] = [0.0, 0.0, 0.0]
		E.REVIVE:
			fx.explode(vis[e[1]]["pos"], 1.6)
			fx.ring(vis[e[1]]["pos"], 13.0, Color("ff9a2a"), 0.7)
			audio.at("rebirth", vis[e[1]]["pos"])
		E.HEAL:
			fx.burst("heal", vis[e[1]]["pos"] + Vector3(0, 1, 0))
		E.SHIELD_HIT:
			audio.at("shield_hit", vis[e[1]]["pos"])
		E.SHIELD_OFF:
			audio.at("shield_off", vis[e[1]]["pos"])
			fx.burst("star", vis[e[1]]["pos"] + Vector3(0, 1, 0), Color("6ab0ff"), 1.4)
		E.REFLECT:
			audio.at("reflect", vis[e[1]]["pos"])
			fx.ring(vis[e[1]]["pos"], 5.0, Color.WHITE, 0.3)
		E.CHAIN:
			for q in e[2]:
				fx.bolt(vis[e[1]]["pos"] + Vector3(0, 0.9, 0), vis[q]["pos"] + Vector3(0, 0.8, 0))
				fx.burst("spark", vis[q]["pos"] + Vector3(0, 0.8, 0), Color("8fe8ff"))
		E.LAP:
			if e[1] == my:
				var last: bool = e[2] == sim.laps
				hud.say(tr("ПОСЛЕДНИЙ КРУГ") if last else tr("КРУГ %d") % e[2], Color("f5b80a") if last else Color("f4f2ea"))
				audio.play("final_lap" if last else "lap")
		E.FINISH:
			if e[1] == my:
				finished = true
				hud.finish(e[2], e[3])
				audio.play("win" if e[2] == 1 else ("podium" if e[2] <= 3 else "lose"))
			else:
				hud.note("%s: %s" % [who(e[1]), tr("%d место" % e[2])])
		E.BUMP:
			var p: Vector3 = (vis[e[1]]["pos"] + vis[e[2]]["pos"]) * 0.5
			if e[3] > 6:
				fx.burst("spark", p + Vector3(0, 0.5, 0))
			audio.at("bump_1" if randf() < 0.5 else "bump_2", p, clampf(e[3] / 14.0, 0.25, 1.0), randf_range(0.9, 1.1))
			if my in [e[1], e[2]]:
				_shake = maxf(_shake, clampf(e[3] / 40.0, 0.0, 0.4))
		E.WALL:
			var v: Dictionary = vis[e[1]]
			fx.burst("spark", v["pos"] + sim.track.frame(sim.cars[e[1]].s).basis.x * signf(sim.cars[e[1]].d) + Vector3(0, 0.5, 0))
			audio.at("scrape", v["pos"], clampf(e[2] / 12.0, 0.3, 1.0))
			if e[1] == my:
				_shake = maxf(_shake, clampf(e[2] / 30.0, 0.0, 0.5))
				app.buzz(20)
		E.PAD:
			audio.at("boost_pad", vis[e[1]]["pos"], 1.0 if e[1] == my else 0.5)
		E.JUMP:
			audio.at("hop", vis[e[1]]["pos"], 0.6)
		E.LAND:
			vis[e[1]]["view"].thump(1.6)
			fx.burst("dust", vis[e[1]]["pos"], track_view.th["dust"])
			audio.at("land", vis[e[1]]["pos"], 0.8)
			if e[1] == my:
				_shake = maxf(_shake, 0.25)
		E.NITRO:
			if e[1] != my:
				_nitro(e[1])
		E.MINI:
			if e[1] == my:
				audio.play("boost_pad", 0.7, 1.0 if e[2] == 1 else 1.2)
				hud.note(tr("Дрифт-ускорение") if e[2] == 1 else tr("Отличный дрифт!"))
		E.PERFECT:
			if e[1] == my:
				hud.say(tr("ИДЕАЛЬНЫЙ СТАРТ"), Color("1e9e5a"))
				audio.play("nitro_start")
		E.EMPED:
			fx.burst("spark", vis[e[1]]["pos"] + Vector3(0, 1, 0), Color("b070ff"))
			if e[1] == my:
				hud.note(tr("Оружие отключено"))
		E.TRIGGER:
			audio.at({Sim.H.OIL: "spinout", Sim.H.WEB: "web", Sim.H.INK: "ink"}.get(int(e[2]), "land"), vis[e[3]]["pos"])
		E.GUNHIT:
			fx.burst("spark", vis[e[2]]["pos"] + Vector3(randf_range(-0.6, 0.6), 0.7, 0), Color.WHITE, 0.8)


func _note_shot(e: Array) -> void:
	audio.at("rocket_launch" if e[2] == Sim.P.ROCKET else {Sim.P.BIRD: "flock", Sim.P.STING: "sting", Sim.P.HOOK: "hook"}.get(int(e[2]), "sting"), vis[e[3]]["pos"])


func _used(i: int, it: int) -> void:
	var p: Vector3 = vis[i]["pos"]
	match it:
		Gear.SHIELD: audio.at("shield_on", p)
		Gear.EMP:
			audio.at("emp", p)
			fx.ring(p, 50.0, Color("a060ff"), 0.6)


func _nitro(i: int) -> void:
	audio.at("nitro_start", vis[i]["pos"], 1.0 if i == my else 0.6)
	if i == my:
		_shake = maxf(_shake, 0.15)
		app.buzz(25)


func _ability(i: int, slot: int) -> void:
	var c = sim.cars[i]
	if slot >= c.ab.size():
		return
	var a: Dictionary = c.ab[slot]
	var p: Vector3 = vis[i]["pos"]
	audio.at(ABIL_SOUND.get(a["id"], "charge"), p, 1.0 if i == my else 0.85)
	if i != my:
		hud.cast(i, a["id"])
	match a["id"]:
		"spikes":
			fx.ring(p, a["r"], Color("d8b080"), 0.4)
			fx.burst("chip", p + Vector3(0, 0.8, 0), Color("d8c0a0"), 0.8)
		"stomp":
			fx.ring(p, a["r"], Color("bfe4ff"), 0.6)
			fx.burst("dust", p, Color.WHITE, 2.0)
			if vis[i]["pos"].distance_to(vis[my]["pos"]) < a["r"] * 1.5:
				_shake = maxf(_shake, 0.7)
		"howl":
			fx.ring(p, a["range"], Color("a9e4ff"), 0.8)
		"discharge":
			fx.ring(p, 8.0, Color("8fe8ff"), 0.3)
		"rebirth", "hunt", "horn", "charge", "firetrail":
			fx.burst("boom", p + Vector3(0, 0.8, 0), Color.WHITE, 0.6)
		"smoke", "sandstorm":
			fx.burst("smoke", p + Vector3(0, 0.6, 0), Color("c0b0a0"), 1.3)


# ---------------------------------------------------------------- camera --
func _camera(delta: float, cut := false) -> void:
	var x: Dictionary = vis[my]
	var s: float = x.get("s", me.s)
	var d: float = x.get("d", me.d)
	var tr = sim.track
	var k := 1.0 if cut else 1.0 - exp(-delta * 6.5)
	_cam_d = lerpf(_cam_d, d, k)
	var fast := clampf(me.vf / 62.0, 0.0, 1.0)
	var boost: bool = me.tm[T.NITRO] > 0.0 or me.tm[T.BOOST] > 0.0
	_fov = lerpf(_fov, 64.0 + fast * 9.0 + (9.0 if boost else 0.0), 1.0 if cut else 1.0 - exp(-delta * 4.0))
	_cam_yaw = lerpf(_cam_yaw, (me.yaw * 0.35 if me.drift else me.yaw * 0.12), 1.0 if cut else 1.0 - exp(-delta * 5.0))
	var back := 7.4 + fast * 0.6 + (0.5 if boost else 0.0)
	var up := 3.05
	var hw: float = tr.half_at(s - back) + 1.2
	var from: Vector3 = tr.point(s - back, clampf(_cam_d * 0.96 - _cam_yaw * 6.0, -hw, hw), up)
	var to: Vector3 = tr.point(s + 10.0, _cam_d * 0.92 + _cam_yaw * 9.0, 1.1)
	var time: float = sim.time
	if finished:
		# Round the car after the finish.
		var a := Time.get_ticks_msec() * 0.00035
		var p: Vector3 = x["pos"]
		var fr: Transform3D = tr.frame(s)
		from = from.lerp(p + fr.basis.z * -7.0 * cos(a) + fr.basis.x * 5.0 * sin(a) + Vector3(0, 2.2, 0), 0.85)
		to = p + Vector3(0, 0.8, 0)
	elif time < -1.2 and me.lap == 0:
		# Before the start the camera goes round the car.
		var q := smoothstep(-Sim.COUNTDOWN, -1.2, time)
		var fr: Transform3D = tr.frame(s)
		var p: Vector3 = x["pos"] if x["pos"] != Vector3.ZERO else tr.point(s, d)
		var a := lerpf(PI * 0.88, 0.0, q)
		var r := lerpf(5.6, back, q)
		var side := p + fr.basis.z * cos(a) * r + fr.basis.x * sin(a) * r * 0.9 + fr.basis.y * lerpf(1.3, up, q)
		from = side.lerp(from, smoothstep(0.75, 1.0, q))
		to = (p + fr.basis.y * 0.7).lerp(to, smoothstep(0.55, 1.0, q))
	if _shake > 0.001:
		_shake = maxf(0.0, _shake - delta * 1.9)
		var w := _shake * _shake * 0.9
		var ms := Time.get_ticks_msec()
		from += Vector3(sin(ms * 0.071), cos(ms * 0.087), sin(ms * 0.053)) * w
	cam.position = from
	cam.look_at(to, Vector3.UP)
	cam.fov = _fov
	var n := -1
	if time < 0.0 and time > -3.05:
		n = clampi(int(ceil((3.05 + time) * 1.65)), 1, 5)
	elif time >= 0.0 and time < 2.0:
		n = 6
	if n != _light:
		_light = n
		track_view.lights(n)


# ----------------------------------------------------------------- sound --
func _noise(_delta: float) -> void:
	var v: float = me.vf
	var gear := int(v / 13.0)
	var p := 0.62 + fmod(v, 13.0) / 13.0 * 0.42 + gear * 0.09
	if me.model == "ray":
		p = 0.5 + v / 45.0
	var wreck: bool = me.tm[T.WRECK] > 0.0
	audio.set_loop(_eng, 0.0 if wreck else 0.42, p)
	audio.set_loop(_eng_n, 0.6 if me.tm[T.NITRO] > 0.0 else 0.0, 1.0)
	audio.set_loop(_skid, 0.42 if (me.drift or me.tm[T.STUN] > 0.0) and me.z < 0.05 and v > 8.0 else 0.0, 0.9 + v / 200.0)
	audio.set_loop(_wind, clampf((v - 25.0) / 50.0, 0.0, 0.5), 0.8 + v / 120.0)
	audio.set_loop(_gun, 0.0, 1.0)
	for x in vis:
		if x["loop"] != null:
			var c = x["c"]
			audio.set_loop(x["loop"], 0.0 if c.tm[T.WRECK] > 0.0 else 0.55, 0.62 + fmod(c.vf, 13.0) / 13.0 * 0.42 + int(c.vf / 13.0) * 0.09)
		if x["c"].tm[T.GUN] > 0.0:
			audio.set_loop(_gun, 0.7 if x["c"] == me else 0.35, 1.0)
	var near := 999.0
	for s in sim.shots:
		if s.tgt == my:
			near = minf(near, absf(sim.track.gap(s.s, me.s)))
	_threat = near
	audio.set_loop(_alarm, 0.5 if near < 90.0 else 0.0, 1.0 if near > 40.0 else 1.35)


func threat() -> float:
	return _threat
