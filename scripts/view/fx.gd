## Explosions, smoke, sparks, waves, skid marks. Everything is taken from pools:
## nothing is created in the middle of a race.
extends Node3D

const Models := preload("res://scripts/view/models.gd")
const RING := preload("res://shaders/ring.gdshader")

## amount, life, speed from/to, size from/to, gravity, spread, colours of the ramp, additive
const KINDS := {
	"boom": {"n": 26, "life": 0.75, "v": [5.0, 15.0], "size": [1.1, 2.6], "g": 2.0, "spread": 180.0, "ramp": ["fff3c0", "ff9a2a", "d5342b00"], "add": true},
	"smoke": {"n": 16, "life": 1.5, "v": [1.5, 5.0], "size": [1.6, 3.6], "g": 1.6, "spread": 180.0, "ramp": ["3a3a40c0", "55555a90", "80808000"], "add": false},
	"spark": {"n": 18, "life": 0.45, "v": [6.0, 17.0], "size": [0.10, 0.24], "g": -16.0, "spread": 70.0, "ramp": ["fffbe0", "ffb52a", "ff5a1a00"], "add": true},
	"star": {"n": 14, "life": 0.6, "v": [3.0, 7.0], "size": [0.22, 0.5], "g": -3.0, "spread": 180.0, "ramp": ["ffffff", "ffffffc0", "ffffff00"], "add": true},
	"dust": {"n": 14, "life": 0.9, "v": [1.5, 4.5], "size": [0.9, 2.0], "g": 0.8, "spread": 180.0, "ramp": ["ffffff90", "ffffff60", "ffffff00"], "add": false},
	"heal": {"n": 16, "life": 0.9, "v": [2.0, 4.0], "size": [0.25, 0.5], "g": 3.0, "spread": 60.0, "ramp": ["8affb0", "36d070", "36a86200"], "add": true},
	"chip": {"n": 14, "life": 0.9, "v": [6.0, 13.0], "size": [0.18, 0.42], "g": -20.0, "spread": 120.0, "ramp": ["ffffff", "ffffff", "ffffff"], "add": false, "solid": true},
}

var _pool := {}
var _at := {}
var _rings: Array = []
var _bolts: Array = []
var _marks: MultiMesh
var _mark_i := 0
static var _dot: GradientTexture2D
static var _mats := {}


static func dot() -> GradientTexture2D:
	if _dot == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		g.add_point(0.55, Color(1, 1, 1, 0.75))
		_dot = GradientTexture2D.new()
		_dot.gradient = g
		_dot.width = 64
		_dot.height = 64
		_dot.fill = GradientTexture2D.FILL_RADIAL
		_dot.fill_from = Vector2(0.5, 0.5)
		_dot.fill_to = Vector2(0.98, 0.5)
	return _dot


static func particle_mat(add: bool) -> StandardMaterial3D:
	if not _mats.has(add):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if add else BaseMaterial3D.BLEND_MODE_MIX
		m.vertex_color_use_as_albedo = true
		m.albedo_texture = dot()
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.billboard_keep_scale = true
		m.disable_receive_shadows = true
		m.no_depth_test = false
		# Nothing may cover the whole screen: close to the camera it all melts away.
		m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
		m.distance_fade_min_distance = 2.0
		m.distance_fade_max_distance = 7.5
		_mats[add] = m
	return _mats[add]


static func emitter(kind: Dictionary, one_shot: bool) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.one_shot = one_shot
	p.amount = kind["n"]
	p.lifetime = kind["life"]
	p.explosiveness = 0.92 if one_shot else 0.0
	p.local_coords = false
	p.direction = Vector3.UP
	p.spread = kind["spread"]
	p.gravity = Vector3(0, kind["g"], 0)
	p.initial_velocity_min = kind["v"][0]
	p.initial_velocity_max = kind["v"][1]
	p.scale_amount_min = kind["size"][0]
	p.scale_amount_max = kind["size"][1]
	p.damping_min = 2.0
	p.damping_max = 5.0
	var g := Gradient.new()
	g.set_color(0, Color(kind["ramp"][0]))
	g.set_color(1, Color(kind["ramp"][2]))
	g.add_point(0.4, Color(kind["ramp"][1]))
	p.color_ramp = g
	if kind.get("solid", false):
		var b := BoxMesh.new()
		b.size = Vector3(1, 0.4, 0.8)
		p.mesh = b
		var sm := StandardMaterial3D.new()
		sm.vertex_color_use_as_albedo = true
		p.material_override = sm
		p.angle_min = 0.0
		p.angle_max = 360.0
	else:
		var q := QuadMesh.new()
		q.size = Vector2.ONE
		p.mesh = q
		p.material_override = particle_mat(kind["add"])
		var c := Curve.new()
		c.add_point(Vector2(0, 0.45))
		c.add_point(Vector2(0.3, 1.0))
		c.add_point(Vector2(1, 0.9 if not kind["add"] else 0.2))
		p.scale_amount_curve = c
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return p


func _init() -> void:
	for k in KINDS:
		_pool[k] = []
		_at[k] = 0
		for i in 5:
			var p := emitter(KINDS[k], true)
			add_child(p)
			_pool[k].append(p)
	for i in 8:
		var m := PlaneMesh.new()
		m.size = Vector2(2, 2)
		var sm := ShaderMaterial.new()
		sm.shader = RING
		var n := Models.node(m, sm)
		n.visible = false
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(n)
		_rings.append({"n": n, "t": 0.0, "life": 1.0, "r": 1.0})
	_marks = MultiMesh.new()
	_marks.transform_format = MultiMesh.TRANSFORM_3D
	var q := PlaneMesh.new()
	q.size = Vector2(0.30, 1.02)
	_marks.mesh = q
	_marks.instance_count = 700
	for i in 700:
		_marks.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ZERO), Vector3(0, -50, 0)))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = _marks
	var mm := StandardMaterial3D.new()
	mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mm.albedo_color = Color(0.03, 0.03, 0.04, 0.42)
	mi.material_override = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-900, -100, -900), Vector3(1800, 200, 1800))
	add_child(mi)


func burst(kind: String, at: Vector3, c := Color.WHITE, k := 1.0) -> void:
	var list: Array = _pool[kind]
	var p: CPUParticles3D = list[_at[kind]]
	_at[kind] = (int(_at[kind]) + 1) % list.size()
	p.position = at
	p.color = c
	p.scale_amount_min = KINDS[kind]["size"][0] * k
	p.scale_amount_max = KINDS[kind]["size"][1] * k
	p.restart()
	p.emitting = true


func explode(at: Vector3, k := 1.0, c := Color.WHITE) -> void:
	burst("boom", at + Vector3(0, 0.6, 0), Color.WHITE, k)
	burst("smoke", at + Vector3(0, 0.8, 0), Color.WHITE, k)
	burst("spark", at + Vector3(0, 0.4, 0))
	burst("chip", at + Vector3(0, 0.5, 0), c, k)
	ring(at, 6.0 * k, Color("ffb050"), 0.35)


## A wave r metres wide.
func ring(at: Vector3, r: float, c: Color, life := 0.5) -> void:
	var best: Dictionary = _rings[0]
	for x in _rings:
		if x["t"] <= 0.0:
			best = x
			break
		if x["t"] < best["t"]:
			best = x
	best["t"] = life
	best["life"] = life
	best["r"] = r
	best["n"].position = at + Vector3(0, 0.12, 0)
	best["n"].material_override.set_shader_parameter("color", c)
	best["n"].visible = true


## Lightning between two points.
func bolt(a: Vector3, b: Vector3, c := Color("8fe8ff")) -> void:
	var m := ImmediateMesh.new()
	var n := MeshInstance3D.new()
	n.mesh = m
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	sm.albedo_color = c
	n.material_override = sm
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	var pts := [a]
	var steps := 7
	for i in range(1, steps):
		pts.append(a.lerp(b, i / float(steps)) + Vector3(randf_range(-0.8, 0.8), randf_range(-0.4, 0.9), randf_range(-0.8, 0.8)))
	pts.append(b)
	m.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in pts.size():
		var w := 0.16 * (1.0 - absf(i / float(pts.size() - 1) - 0.5))
		m.surface_add_vertex(pts[i] + Vector3(0, w, 0))
		m.surface_add_vertex(pts[i] - Vector3(0, w, 0))
	m.surface_end()
	_bolts.append([n, 0.22])


## A cloud that stays on the road: a few soft balls with one material of their own.
static func cloud(r: float, c: Color) -> Array:
	var m: StandardMaterial3D = particle_mat(false).duplicate()
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.vertex_color_use_as_albedo = false
	m.albedo_color = c
	m.distance_fade_min_distance = 5.5
	m.distance_fade_max_distance = 13.0
	var n := Node3D.new()
	for i in 3:
		var q := QuadMesh.new()
		q.size = Vector2.ONE * r * randf_range(1.5, 2.1)
		var b := Models.node(q, m)
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		b.position = Vector3(randf_range(-0.45, 0.45) * r, 0.7 + i * 0.55, randf_range(-0.4, 0.4) * r)
		n.add_child(b)
	return [n, m]


func mark(t: Transform3D) -> void:
	_marks.set_instance_transform(_mark_i, t)
	_mark_i = (_mark_i + 1) % _marks.instance_count


func _process(delta: float) -> void:
	for x in _rings:
		if x["t"] > 0.0:
			x["t"] -= delta
			var k: float = 1.0 - maxf(0.0, x["t"]) / x["life"]
			var r: float = x["r"] * (0.2 + 0.8 * sqrt(k))
			x["n"].scale = Vector3(r, 1, r)
			x["n"].material_override.set_shader_parameter("power", (1.0 - k) * 1.6)
			x["n"].visible = x["t"] > 0.0
	for i in range(_bolts.size() - 1, -1, -1):
		_bolts[i][1] -= delta
		if _bolts[i][1] <= 0.0:
			_bolts[i][0].queue_free()
			_bolts.remove_at(i)
