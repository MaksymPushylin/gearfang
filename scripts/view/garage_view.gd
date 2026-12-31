## The garage behind the menus: a car on a turntable, evening light in the gate.
extends Node3D

const Models := preload("res://scripts/view/models.gd")
const CarView := preload("res://scripts/view/car_view.gd")

## Where the camera stands: [position, what it looks at, field of view]
const SHOTS := {
	"hub": [Vector3(-3.3, 1.85, 6.3), Vector3(0.35, 0.95, 0.0), 42.0],
	"car": [Vector3(-3.4, 1.75, 7.0), Vector3(0.42, 0.82, 0.0), 40.0],
	"parts": [Vector3(-3.6, 2.5, 5.0), Vector3(0.9, 0.75, 0.0), 42.0],
	"start": [Vector3(-3.0, 1.55, 6.6), Vector3(2.0, 0.85, 0.0), 42.0],
	"demo": [Vector3(-3.0, 1.75, 6.9), Vector3(1.7, 0.42, 0.0), 42.0],
}

var car: Node3D
var car_id := ""
var plate: Node3D
var cam: Camera3D
var turn := 0.6
var spin := 0.12
var _shot := "hub"
var _pos := Vector3.ZERO
var _look := Vector3.ZERO
var _fov := 42.0
var _drop := 0.0


func _init() -> void:
	var room := Models.prop("garage", "room")
	if room != null:
		add_child(Models.node(room, Models.mat(Color.WHITE, Color.WHITE, 1.9)))
	plate = Node3D.new()
	add_child(plate)
	var pm := Models.prop("garage", "platform")
	if pm != null:
		plate.add_child(Models.node(pm, Models.mat(Color.WHITE, Color.WHITE, 1.9)))
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = preload("res://shaders/studio.gdshader")
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("0b0d12")
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("8a93b8")
	env.ambient_light_energy = 0.55
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var key := SpotLight3D.new()
	key.position = Vector3(-3.4, 4.2, 4.6)
	key.look_at_from_position(key.position, Vector3(0, 0.6, 0))
	key.light_color = Color("fff1da")
	key.light_energy = 5.0
	key.spot_range = 14.0
	key.spot_angle = 38.0
	key.spot_attenuation = 0.8
	key.shadow_enabled = true
	key.shadow_bias = 0.12
	key.shadow_normal_bias = 3.0
	key.shadow_blur = 1.6
	add_child(key)
	var rim := SpotLight3D.new()
	rim.look_at_from_position(Vector3(2.8, 2.6, -5.0), Vector3(0, 0.7, 0))
	rim.light_color = Color("ff9a5a")
	rim.light_energy = 7.0
	rim.spot_range = 13.0
	rim.spot_angle = 40.0
	add_child(rim)
	for x in [-2.6, 2.6]:
		var l := OmniLight3D.new()
		l.position = Vector3(x, 3.5, -1.4)
		l.light_color = Color("cfe0ff")
		l.light_energy = 1.5
		l.omni_range = 8.0
		add_child(l)
	cam = Camera3D.new()
	add_child(cam)
	_pos = SHOTS["hub"][0]
	_look = SHOTS["hub"][1]


func _ready() -> void:
	cam.make_current()
	_aim(1.0)


func show_car(id: String, paint := "", drop := true) -> void:
	if car_id == id and car != null:
		car.repaint(paint)
		return
	if car != null:
		car.queue_free()
	car_id = id
	car = CarView.new(id, paint)
	car.position.y = 0.22
	plate.add_child(car)
	_drop = 0.5 if drop else 0.0


func shot(name: String) -> void:
	_shot = name


## The finger turns the table.
func drag(dx: float) -> void:
	turn += dx * 0.008
	spin = clampf(dx * 0.35, -2.5, 2.5)


func _aim(k: float) -> void:
	var s: Array = SHOTS[_shot]
	var wide := get_viewport().get_visible_rect().size.aspect() / 1.7778
	# A long car is looked at from a little further away.
	var far: float = clampf(car.size.z / 4.0, 1.0, 1.24) if car != null else 1.0
	var at: Vector3 = s[1]
	var from: Vector3 = s[0]
	_pos = _pos.lerp(at + (from - at) * far, k)
	_look = _look.lerp(at, k)
	_fov = lerpf(_fov, s[2] / clampf(wide, 0.85, 1.08), k)
	cam.look_at_from_position(_pos, _look)
	cam.fov = _fov


func _process(delta: float) -> void:
	spin = lerpf(spin, 0.12, minf(1.0, delta * 1.6))
	turn += spin * delta
	plate.rotation.y = turn
	_aim(1.0 - exp(-delta * 5.0))
	if car != null:
		if _drop > 0.0:
			_drop = maxf(0.0, _drop - delta * 2.6)
			car.position.y = 0.22 + _drop * _drop * 2.4
			if _drop == 0.0:
				car.thump(2.2)
		car.drive(delta, 0.0, 0.0, 0.0, 0.0)
