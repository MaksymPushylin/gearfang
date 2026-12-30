## Night pier: a container comes down on the crane, its doors open and the car
## inside rolls out into the light.
extends Node3D

const Models := preload("res://scripts/view/models.gd")
const CarView := preload("res://scripts/view/car_view.gd")
const Fx := preload("res://scripts/view/fx.gd")

const HOME := Vector3(0, 0, -5.0)
const OUT := 2.0                   # where the car stops
const TOP := 9.0

var cam: Camera3D
var fx: Node3D
var box: Node3D
var door_l: Node3D
var door_r: Node3D
var hook: Node3D
var car: Node3D
var glow: OmniLight3D
var crack: MeshInstance3D
var _paint := Color("2459b5")
var _turn := 0.0
var _show := false
var _roll := 0.0
var _shake := 0.0
var _cam_k := 0.0
var _tw: Tween


func _init() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("0c1224")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("6f82c0")
	env.ambient_light_energy = 0.6
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = preload("res://shaders/studio.gdshader")
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	env.sky = sky
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = Color("141d38")
	env.fog_density = 1.0
	env.fog_depth_begin = 12.0
	env.fog_depth_end = 46.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var key := SpotLight3D.new()
	key.look_at_from_position(Vector3(-5.0, 7.5, 8.5), Vector3(0, 0.4, -0.6))
	key.light_color = Color("ffe6c0")
	key.light_energy = 9.0
	key.spot_range = 24.0
	key.spot_angle = 36.0
	key.spot_attenuation = 0.8
	key.shadow_enabled = true
	key.shadow_bias = 0.35
	key.shadow_normal_bias = 6.0
	key.shadow_blur = 1.6
	add_child(key)
	var rim := SpotLight3D.new()
	rim.look_at_from_position(Vector3(7.0, 5.0, -4.0), Vector3(0, 0.8, 1.6))
	rim.light_color = Color("5fa0ff")
	rim.light_energy = 14.0
	rim.spot_range = 20.0
	rim.spot_angle = 38.0
	add_child(rim)
	var fl := Models.prop("dock", "floor")
	if fl != null:
		add_child(Models.node(fl, Models.mat(Color.WHITE, Color.WHITE, 2.2)))
	else:
		var pm := PlaneMesh.new()
		pm.size = Vector2(60, 60)
		var m := StandardMaterial3D.new()
		m.albedo_color = Color("3a3f4c")
		m.roughness = 0.6
		add_child(Models.node(pm, m))
	# Rows of containers in the dark behind.
	var c := Models.prop("port", "container")
	if c != null:
		for i in 14:
			var col: Color = [Color("a33a2a"), Color("2459b5"), Color("2f7a4e"), Color("b0791c"), Color("5a6272")][i % 5]
			var n := Models.node(c, Models.mat(col))
			n.position = Vector3(-16.5 + (i % 7) * 5.4, 2.62 * (i / 7), -16.5 - (i % 3) * 1.1)
			n.rotation.y = 0.06 * sin(i * 2.3)
			add_child(n)
	box = Node3D.new()
	add_child(box)
	fx = Fx.new()
	add_child(fx)
	glow = OmniLight3D.new()
	glow.position = Vector3(0, 1.3, 0.6)
	glow.omni_range = 11.0
	glow.light_energy = 0.0
	cam = Camera3D.new()
	cam.fov = 42.0
	add_child(cam)
	idle(Color("2459b5"))


func _ready() -> void:
	cam.make_current()


func _build(paint: Color) -> void:
	for n in box.get_children():
		if n == glow:
			box.remove_child(n)
		else:
			n.queue_free()
	_paint = paint
	var mat := Models.mat(paint, paint.lightened(0.3))
	var b := Models.prop("dock", "box")
	door_l = Node3D.new()
	door_r = Node3D.new()
	door_l.position = Vector3(-1.6, 0, 3.25)
	door_r.position = Vector3(1.6, 0, 3.25)
	if b != null:
		box.add_child(Models.node(b, mat))
		door_l.add_child(Models.node(Models.prop("dock", "door_l"), mat))
		door_r.add_child(Models.node(Models.prop("dock", "door_r"), mat))
	else:
		# Until the model is there: walls out of boxes.
		var m := StandardMaterial3D.new()
		m.albedo_color = paint
		for q in [[Vector3(3.3, 0.12, 6.5), Vector3(0, 0.06, 0)], [Vector3(3.3, 0.12, 6.5), Vector3(0, 2.84, 0)], [Vector3(0.1, 2.9, 6.5), Vector3(-1.6, 1.45, 0)],
				[Vector3(0.1, 2.9, 6.5), Vector3(1.6, 1.45, 0)], [Vector3(3.3, 2.9, 0.1), Vector3(0, 1.45, -3.2)]]:
			var bm := BoxMesh.new()
			bm.size = q[0]
			var n := Models.node(bm, m)
			n.position = q[1]
			box.add_child(n)
		for d in [[door_l, 0.8], [door_r, -0.8]]:
			var bm := BoxMesh.new()
			bm.size = Vector3(1.58, 2.8, 0.1)
			var n := Models.node(bm, m)
			n.position = Vector3(d[1], 1.45, 0)
			d[0].add_child(n)
	box.add_child(door_l)
	box.add_child(door_r)
	hook = Node3D.new()
	var hm := Models.prop("dock", "hook")
	if hm != null:
		hook.add_child(Models.node(hm, Models.mat()))
		hook.position.y = 3.42
	box.add_child(hook)
	# Light through the crack between the doors.
	var q := QuadMesh.new()
	q.size = Vector2(0.09, 2.9)
	var cm := StandardMaterial3D.new()
	cm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	cm.albedo_color = Color(1, 1, 1, 0)
	crack = Models.node(q, cm)
	crack.position = Vector3(0, 1.62, 3.42)
	crack.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	box.add_child(crack)
	box.add_child(glow)


func _clear_car() -> void:
	if car != null:
		car.queue_free()
		car = null
	_show = false


## A closed container standing on the pier.
func idle(paint: Color) -> void:
	if _tw != null:
		_tw.kill()
	_clear_car()
	_build(paint)
	box.position = HOME
	glow.light_energy = 0.0
	_cam_k = 0.0


## Lowers a container; the light in the crack tells the rarity. await done.
func arrive(paint: Color, light: Color, audio, quick := false) -> void:
	idle(paint)
	box.position = HOME + Vector3(0, TOP, 0)
	var t := 0.32 if quick else 0.75
	_tw = create_tween()
	_tw.tween_property(box, "position", HOME, t).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await _tw.finished
	audio.play("container_drop")
	_shake = 1.0
	for i in 6:
		fx.burst("dust", HOME + Vector3(randf_range(-2.2, 2.2), 0.1, randf_range(-3, 4)), Color("8f9ab0"), 1.2)
	_tw = create_tween().set_parallel()
	_tw.tween_property(crack.material_override, "albedo_color", Color(light, 1.0), 0.35)
	_tw.tween_property(glow, "light_energy", 2.5, 0.35)
	glow.light_color = light
	if quick:
		await get_tree().create_timer(0.18).timeout
		return
	for i in 3:
		await get_tree().create_timer(0.24).timeout
		_shake = maxf(_shake, 0.35 + i * 0.15)
		audio.play("bump_1", 0.35 + i * 0.15, 0.8 + i * 0.1)


## Doors open, the car rolls out and turns.
func reveal(id: String, light: Color, rank: int, audio, quick := false) -> void:
	audio.play("container_open")
	audio.play("reveal_" + ["common", "rare", "epic", "legendary"][rank])
	car = CarView.new(id)
	car.position = HOME + Vector3(0, 0.17, -0.1)
	car.rotation.y = PI
	add_child(car)
	glow.light_color = light
	_roll = 0.0
	_turn = 0.0
	_show = true
	var t := 0.4 if quick else 0.8
	_tw = create_tween().set_parallel()
	_tw.tween_property(door_l, "rotation:y", -2.05, t).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tw.tween_property(door_r, "rotation:y", 2.05, t).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tw.tween_property(crack.material_override, "albedo_color:a", 0.0, t * 0.5)
	_tw.tween_property(glow, "light_energy", 9.0 + rank * 5.0, t * 0.4)
	_tw.tween_property(self, "_roll", 1.0, t * 1.7).set_delay(t * 0.25).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_tw.tween_property(self, "_cam_k", 1.0, t * 1.8).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_tw.chain().tween_property(glow, "light_energy", 3.0, 0.8)
	_shake = 0.3 + rank * 0.2
	for i in 5 + rank * 4:
		fx.burst("smoke", HOME + Vector3(randf_range(-1.6, 1.6), 0.3, 3.4), Color("cdd6ea"), 0.8)
	for i in rank * 3:
		fx.burst("star", HOME + Vector3(randf_range(-2, 2), randf_range(0.5, 3.0), 3.6), light.lightened(0.3), 1.5)
	if rank == 3:
		fx.ring(Vector3(0, 0.1, 1.0), 9.0, light, 0.9)
	await get_tree().create_timer(t * 1.6).timeout


func _process(delta: float) -> void:
	_shake = maxf(0.0, _shake - delta * 2.4)
	var j := Vector3(sin(Time.get_ticks_msec() * 0.05), cos(Time.get_ticks_msec() * 0.063), 0) * _shake * _shake * 0.12
	var a := Vector3(-3.4, 2.6, 6.4).lerp(Vector3(-3.4, 1.9, 9.2), _cam_k)
	var b := Vector3(0.85, 1.55, -5.0).lerp(Vector3(-1.25, 1.0, 1.7), _cam_k)
	cam.look_at_from_position(a + j, b + j)
	if car != null:
		var was: float = car.position.z
		car.position.z = lerpf(HOME.z, OUT, _roll)
		if _roll > 0.98:
			_turn += delta * 0.35
		car.rotation.y = PI - smoothstep(0.55, 1.0, _roll) * 0.62 - _turn
		car.drive(delta, (car.position.z - was) / maxf(delta, 0.001), smoothstep(0.4, 0.7, _roll) * (1.0 - smoothstep(0.7, 1.0, _roll)), 0.0, 0.0)
