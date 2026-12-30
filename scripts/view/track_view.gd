## The world of a track: road, walls, land, scenery, sky and light.
extends Node3D

const Track := preload("res://scripts/sim/track.gd")
const Themes := preload("res://scripts/view/themes.gd")
const Models := preload("res://scripts/view/models.gd")

const CHUNKS := 12                 # the lap is cut so that what is behind is not drawn
const CELL := 6.0
const MARGIN := 110.0

var track: Track
var th := {}
var sun: DirectionalLight3D
var env: Environment
var lamps: Array = []              # start lights: five lenses
var _rng := RandomNumberGenerator.new()
# land
var _x0 := 0.0
var _z0 := 0.0
var _nx := 0
var _nz := 0
var _dist := PackedFloat32Array()  # metres to the centre of the road
var _rh := PackedFloat32Array()    # height of the road there
var _hn := FastNoiseLite.new()


func _init(t: Track, shadows := true) -> void:
	track = t
	th = Themes.ALL[t.id]
	_rng.seed = hash(t.id)
	_light(shadows)
	_road()
	_walls()
	_land()
	_start()
	_features()
	_scenery()


func _light(shadows: bool) -> void:
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = th["sun"]
	sun.light_color = th["sun_c"]
	sun.light_energy = th["sun_e"]
	sun.shadow_enabled = shadows
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 70.0
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.2
	sun.shadow_opacity = 0.85
	add_child(sun)
	env = Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = preload("res://shaders/sky.gdshader")
	sm.set_shader_parameter("top", th["sky"][0])
	sm.set_shader_parameter("mid", th["sky"][1])
	sm.set_shader_parameter("glow", th["sky"][2])
	sm.set_shader_parameter("sun_c", th["sun_c"])
	sm.set_shader_parameter("stars", 1.0 if track.id == "city" else 0.0)
	sm.set_shader_parameter("clouds", 0.0 if track.id == "city" else 1.0)
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = th["amb"]
	env.ambient_light_energy = th["amb_e"]
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = th["fog"]
	env.fog_light_energy = 1.0
	env.fog_sun_scatter = 0.0
	env.fog_density = 0.9
	env.fog_depth_begin = th["fog_from"]
	env.fog_depth_end = th["fog_to"]
	env.fog_depth_curve = 1.0
	env.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)


func _mat(path: String, params: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % path)
	for k in params:
		m.set_shader_parameter(k, params[k])
	return m


## Strips across the road, cut into chunks. cols(i) gives [offset, height, uv, uv2] for station i.
func _ribbon(cols: Callable, mat: Material, shadow := true) -> void:
	var per := int(ceil(track.n / float(CHUNKS)))
	var a := 0
	while a < track.n:
		var b := mini(a + per, track.n)
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var w := 0
		for i in range(a, b + 1):
			var s := i * track.step
			var fr := track.frame(s)
			var row: Array = cols.call(i % track.n, s)
			w = row.size()
			for c in row:
				st.set_normal((fr.basis * c[4]).normalized())
				st.set_uv(c[2])
				st.set_uv2(c[3])
				st.add_vertex(fr * Vector3(c[0], c[1], 0))
		for i in b - a:
			for q in w - 1:
				var v := i * w + q
				st.add_index(v)
				st.add_index(v + w)
				st.add_index(v + 1)
				st.add_index(v + 1)
				st.add_index(v + w)
				st.add_index(v + w + 1)
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		n.material_override = mat
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		a = b


func _road() -> void:
	var m := _mat("road", {"road": th["road"], "road2": th["road2"], "line": th["line"], "verge": th["verge"], "kerb1": th["kerb"][0],
		"kerb2": th["kerb"][1], "wet": th["wet"], "style": th["style"], "lap": track.length})
	_ribbon(func(i: int, s: float) -> Array:
		var h := track.half[i]
		var v := h + Track.VERGE
		var uv2 := Vector2(h, track.curv[i])
		var out := []
		for d in [-v - 0.3, -v, -h - 0.72, -h, -h * 0.5, 0.0, h * 0.5, h, h + 0.72, v, v + 0.3]:
			out.append([d, 0.0, Vector2(d, s), uv2, Vector3.UP])
		return out, m, false)


func _walls() -> void:
	var m := _mat("wall", {"base": th["wall"], "stripe": th["stripe"], "deep": th["ground2"], "style": th["style"]})
	var tall := 0.95 if track.id != "snow" else 1.25
	for side in [-1.0, 1.0]:
		var sd: float = side
		_ribbon(func(i: int, s: float) -> Array:
			var v := (track.half[i] + Track.VERGE) * sd
			var inn := Vector3(-sd, 0, 0)
			var up := Vector3(0, 1, 0)
			var o := [
				[v, -0.05, Vector2(s, 0.0), Vector2.ZERO, inn], [v + 0.12 * sd, tall, Vector2(s, tall), Vector2.ZERO, inn],
				[v + 0.12 * sd, tall, Vector2(s, tall), Vector2.ZERO, up], [v + 0.45 * sd, tall, Vector2(s, tall), Vector2.ZERO, up],
				[v + 0.45 * sd, tall, Vector2(s, tall), Vector2.ZERO, -inn], [v + 0.9 * sd, -0.4, Vector2(s, -0.4), Vector2.ZERO, -inn],
				[v + 1.6 * sd, -9.0, Vector2(s, -9.0), Vector2.ZERO, -inn],
			]
			if sd < 0.0:
				o.reverse()
			return o, m, track.id != "snow")


# ------------------------------------------------------------------ land --
func _far(x: float, z: float) -> float:
	var h := 0.0
	match track.id:
		"port":
			if x < -15.0:
				return -7.0
			return -0.3
		"canyon":
			h = _hn.get_noise_2d(x, z) * 9.0 + 2.0
			h += smoothstep(0.15, 0.32, _hn.get_noise_2d(x * 0.8 + 500.0, z * 0.8)) * 16.0
		"snow":
			h = 6.0 + _hn.get_noise_2d(x, z) * 16.0 + maxf(0.0, _hn.get_noise_2d(x * 0.6 + 300.0, z * 0.6)) * 34.0
		"city":
			return -0.3
	return h


func _land() -> void:
	_hn.seed = 7
	_hn.frequency = 0.012
	var lo := Vector2(1e9, 1e9)
	var hi := Vector2(-1e9, -1e9)
	for p in track.pos:
		lo = lo.min(Vector2(p.x, p.z))
		hi = hi.max(Vector2(p.x, p.z))
	_x0 = lo.x - MARGIN
	_z0 = lo.y - MARGIN
	_nx = int((hi.x - lo.x + MARGIN * 2.0) / CELL) + 1
	_nz = int((hi.y - lo.y + MARGIN * 2.0) / CELL) + 1
	_dist.resize(_nx * _nz)
	_dist.fill(999.0)
	_rh.resize(_nx * _nz)
	# Every piece of the road tells the cells around it how near it is.
	var reach := 11
	for i in range(0, track.n, 2):
		var p := track.pos[i]
		var cx := int((p.x - _x0) / CELL)
		var cz := int((p.z - _z0) / CELL)
		var low := p.y - absf(track.grade[i]) * CELL * 0.6
		for z in range(maxi(0, cz - reach), mini(_nz, cz + reach + 1)):
			var dz := _z0 + z * CELL - p.z
			for x in range(maxi(0, cx - reach), mini(_nx, cx + reach + 1)):
				var dx := _x0 + x * CELL - p.x
				var q := z * _nx + x
				var d := sqrt(dx * dx + dz * dz)
				if d < _dist[q]:
					_dist[q] = d
					_rh[q] = low
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for z in _nz:
		for x in _nx:
			var wx := _x0 + x * CELL
			var wz := _z0 + z * CELL
			st.set_normal(Vector3.UP)
			st.add_vertex(Vector3(wx, _height(z * _nx + x, wx, wz), wz))
	for z in _nz - 1:
		for x in _nx - 1:
			var v := z * _nx + x
			if (x + z) % 2 == 0:
				for k in [v, v + 1, v + _nx, v + 1, v + _nx + 1, v + _nx]:
					st.add_index(k)
			else:
				for k in [v, v + 1, v + _nx + 1, v, v + _nx + 1, v + _nx]:
					st.add_index(k)
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = _mat("ground", {"a": th["ground"], "b": th["ground2"], "style": th["style"]})
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	if track.id == "port":
		var w := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(900, 1400)
		w.mesh = pm
		w.position = Vector3(-465, -1.7, 0)
		w.material_override = _mat("water", {})
		add_child(w)


func _height(q: int, x: float, z: float) -> float:
	var d := _dist[q]
	var far := _far(x, z)
	if d > 900.0:
		return far
	var near := _rh[q] - 0.75
	if track.id == "port" and x < -15.0:
		return far
	var edge := 13.5
	return lerpf(near, far, smoothstep(edge, edge + (16.0 if track.id in ["port", "city"] else 40.0), d))


## Height of the land and the distance to the road at a point.
func ground(x: float, z: float) -> Vector2:
	var fx := clampf((x - _x0) / CELL, 0.0, _nx - 1.01)
	var fz := clampf((z - _z0) / CELL, 0.0, _nz - 1.01)
	var ix := int(fx)
	var iz := int(fz)
	var q := iz * _nx + ix
	var tx := fx - ix
	var tz := fz - iz
	var h := lerpf(lerpf(_height(q, _x0 + ix * CELL, _z0 + iz * CELL), _height(q + 1, _x0 + (ix + 1) * CELL, _z0 + iz * CELL), tx),
		lerpf(_height(q + _nx, _x0 + ix * CELL, _z0 + (iz + 1) * CELL), _height(q + _nx + 1, _x0 + (ix + 1) * CELL, _z0 + (iz + 1) * CELL), tx), tz)
	var d := lerpf(lerpf(_dist[q], _dist[q + 1], tx), lerpf(_dist[q + _nx], _dist[q + _nx + 1], tx), tz)
	return Vector2(h, d)


# ---------------------------------------------------------- start, extras --
func _put(m: Mesh, at: Transform3D, mat: Material, far := 0.0) -> MeshInstance3D:
	if m == null:
		return null
	var n := Models.node(m, mat)
	n.transform = at
	if far > 0.0:
		n.visibility_range_end = far
	add_child(n)
	return n


func _start() -> void:
	var fr := track.frame(3.0)
	var g := _put(Models.prop("common", "gantry"), fr, Models.mat(Color("1f5fb8"), Color("f5b80a")))
	if g != null:
		for x in [-2.1, -1.05, 0.0, 1.05, 2.1]:
			var lens := Models.node(Models.prop("common", "lamp_lens"), Models.new_mat(Color("3a1512"), Color.WHITE, 0.0))
			# The lamps look back at the grid.
			lens.transform = fr * Transform3D(Basis(), Vector3(x, 5.42, 0.8))
			add_child(lens)
			lamps.append(lens)
		var t := Label3D.new()
		t.text = "GEARFANG"
		t.font = load("res://assets/fonts/GearfangPlate.ttf") if ResourceLoader.exists("res://assets/fonts/GearfangPlate.ttf") else null
		t.font_size = 160
		t.pixel_size = 0.0068
		t.outline_size = 0
		t.modulate = Color("f4f2ea")
		t.transform = fr * Transform3D(Basis(), Vector3(0, 6.70, 0.70))
		add_child(t)
	var stand := Models.prop("common", "stand")
	for q in [[24.0, 1.0], [42.0, 1.0], [-16.0, 1.0], [24.0, -1.0] if track.id != "port" else [60.0, 1.0]]:
		var f := track.frame(q[0])
		var side: float = q[1]
		var d: float = (track.half_at(q[0]) + Track.VERGE + 5.2) * side
		_put(stand, f * Transform3D(Basis(Vector3.UP, side * PI * 0.5), Vector3(d, 0, 0)), Models.mat(Color("1f5fb8"), Color("f5b80a")), 240.0)
	for i in 8:
		var s := 8.0 + i * 9.0
		var f := track.frame(s)
		var side := 1.0 if i % 2 == 0 else -1.0
		_put(Models.prop("common", "flag"), f * Transform3D(Basis(), Vector3((track.half_at(s) + Track.VERGE + 1.2) * side, 0, 0)),
			Models.mat(Color(["d5342b", "f5b80a", "1f5fb8", "1e9e5a"][i % 4]), Color.WHITE), 200.0)


## State of the start lights: 0..5 red ones, 6 = green, -1 = off.
func lights(n: int) -> void:
	for i in lamps.size():
		var on := n == 6 or i < n
		var m: ShaderMaterial = lamps[i].material_override
		m.set_shader_parameter("paint", (Color("35ff7a") if n == 6 else Color("ff2a1c")) if on else Color("2a1210"))
		m.set_shader_parameter("tint", Color((Color("35ff7a") if n == 6 else Color("ff3a28")), 0.9 if on else 0.0))


func _features() -> void:
	var pad := _mat("pad", {"color": Color("18e0c8")})
	for p in track.pads:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 5:
			for x in 2:
				st.set_uv(Vector2(x, i / 4.0))
				st.set_normal(Vector3.UP)
				st.add_vertex(track.point(p[0] - 3.0 + i * 1.5, p[1] + (x * 2 - 1) * 2.1, 0.035))
		for i in 4:
			for k in [i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3]:
				st.add_index(k)
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		n.material_override = pad
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
	for r in track.ramps:
		var f := track.frame(r[0] - 2.5)
		_put(Models.prop("common", "ramp"), f * Transform3D(Basis().scaled(Vector3(r[2] * 2.0 / 6.0, 1, 1)), Vector3(r[1], 0, 0)),
			Models.mat(Color("f5b80a"), Color("14181f")), 220.0)
	# Signs before real corners, on the outside.
	var i := 0
	while i < track.n:
		var k := track.curv_at(i * track.step + 14.0)
		if absf(k) > 0.0155:
			for q in 3:
				var s := i * track.step + 4.0 + q * 9.0
				var f := track.frame(s)
				var side := -signf(k)
				_put(Models.prop("common", "chevron_r" if k > 0.0 else "chevron_l"),
					f * Transform3D(Basis(Vector3.UP, 0.0), Vector3((track.half_at(s) + Track.VERGE + 1.5) * side, 0, 0)), Models.mat(Color("d5342b"), Color.WHITE), 170.0)
			i += int(46.0 / track.step)
		else:
			i += 3
	if track.id == "city":
		for q in int(track.length / 34.0):
			var s := q * 34.0
			var side := 1.0 if q % 2 == 0 else -1.0
			_put(Models.prop("common", "lamp"), track.frame(s) * Transform3D(Basis(Vector3.UP, 0.0 if side < 0.0 else PI), Vector3((track.half_at(s) + Track.VERGE + 0.9) * side, 0, 0)),
				Models.mat(Color.WHITE, Color.WHITE, 2.4), 190.0)
	for q in 5:
		var s := track.length * (0.12 + q * 0.19)
		var side := 1.0 if q % 2 == 0 else -1.0
		_put(Models.prop("common", "billboard"), track.frame(s) * Transform3D(Basis(Vector3.UP, -0.35 * side), Vector3((track.half_at(s) + Track.VERGE + 5.0) * side, 0, 0)),
			Models.mat(Color(["f5b80a", "d5342b", "18b5b0", "e8742c", "7b4fd0"][q]), Color("f4f2ea")), 230.0)


# --------------------------------------------------------------- scenery --
func _scenery() -> void:
	var rules: Array = Themes.SCENERY[track.id]
	var put := {}                  # chunk|model|paint -> [Transform3D]
	var taken: Array = []          # [x, z, radius]
	var step := 5.0
	var count := int(track.length / step)
	for i in count:
		var s := i * step
		for side in [-1.0, 1.0]:
			var x := _rng.randf()
			for r in rules:
				x -= r[1]
				if x >= 0.0:
					continue
				var m := Models.prop(track.id, r[0])
				if m == null:
					break
				var box := m.get_aabb()
				var k := _rng.randf_range(r[4][0], r[4][1])
				var rad := Vector2(box.size.x, box.size.z).length() * 0.5 * k
				var flat: float = (box.size.z if r[6] else maxf(box.size.x, box.size.z)) * 0.5 * k
				var away: float = _rng.randf_range(r[2], r[3]) + flat
				var d: float = (track.half_at(s) + Track.VERGE + 0.6 + away) * side
				var fr := track.frame(s)
				var p := fr.origin + Vector3(fr.basis.x.x, 0, fr.basis.x.z).normalized() * d
				var g := ground(p.x, p.z)
				# Not on another piece of the road, not into a neighbour, not into the sea.
				if g.y < 11.5 + flat or g.x < -2.0:
					break
				var free := true
				for t in taken:
					if Vector2(p.x - t[0], p.z - t[1]).length() < (rad + t[2]) * 0.82:
						free = false
						break
				if not free:
					break
				taken.append([p.x, p.z, rad])
				if taken.size() > 60:
					taken.pop_front()
				var yaw: float
				if r[6]:
					yaw = atan2(-fr.basis.x.x * side, -fr.basis.x.z * side) + (_rng.randf_range(-0.08, 0.08) if r[0] != "container" else (PI * 0.5 if _rng.randf() < 0.3 else 0.0))
				else:
					yaw = _rng.randf() * TAU
				var paint: String = r[5][_rng.randi() % r[5].size()] if not r[5].is_empty() else ""
				var tf := Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(k, k, k)), Vector3(p.x, g.x - 0.06, p.z))
				_note(put, i, count, r[0], paint, tf)
				# Containers stand in stacks.
				if r[0] == "container" and _rng.randf() < 0.55:
					var c2: String = r[5][_rng.randi() % r[5].size()]
					_note(put, i, count, r[0], c2, Transform3D(tf.basis, tf.origin + Vector3(0, box.size.y, 0)))
				break
	for key in put:
		var part: PackedStringArray = key.split("|")
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Models.prop(track.id, part[1])
		mm.instance_count = put[key].size()
		for i in put[key].size():
			mm.set_instance_transform(i, put[key][i])
		var n := MultiMeshInstance3D.new()
		n.multimesh = mm
		n.material_override = Models.mat(Color(part[2]) if part[2] != "" else Color.WHITE, Color.WHITE, 2.2 if track.id == "city" else 1.6)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		add_child(n)
	if track.id == "port":
		_put(Models.prop("port", "ship"), Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(-44, -1.7, -20)), Models.mat(Color("b5332b"), Color("f4f2ea")))
		for z in [70.0, 0.0, -80.0]:
			_put(Models.prop("port", "crane"), Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(-20, -0.3, z)), Models.mat(Color("f5b80a"), Color.WHITE))
	elif track.id == "city":
		var s := track.length * 0.72
		_put(Models.prop("city", "overpass"), track.frame(s), Models.mat())
	elif track.id == "canyon":
		var s := track.length * 0.565
		_put(Models.prop("canyon", "arch"), track.frame(s), Models.mat())
	elif track.id == "snow":
		var s := track.length * 0.415
		_put(Models.prop("snow", "tunnel"), track.frame(s), Models.mat())


func _note(put: Dictionary, i: int, count: int, name: String, paint: String, tf: Transform3D) -> void:
	var key := "%d|%s|%s" % [i * CHUNKS / count, name, paint]
	if not put.has(key):
		put[key] = []
	put[key].append(tf)
