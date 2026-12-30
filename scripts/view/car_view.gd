## A car as it is seen: body, wheels, lean, lights, what is burning on it.
extends Node3D

const Models := preload("res://scripts/view/models.gd")
const GHOST := preload("res://shaders/ghost.gdshader")
const BUBBLE := preload("res://shaders/bubble.gdshader")

## How far the front wheels turn before they touch the body, radians.
const LOCK := {"turtle": 0.26, "mammoth": 0.24}

var id := ""
var body: Node3D                   # leans on the springs, wheels do not
var mesh: MeshInstance3D
var mat: ShaderMaterial
var wheels: Array = []             # {node, spin, r, steer}
var size := Vector3(1.8, 1.4, 3.9)
var info := {}
var bubble: MeshInstance3D
var _ghost: ShaderMaterial
var _lean := Vector2.ZERO
var _lean_v := Vector2.ZERO
var _lift := 0.0
var _lift_v := 0.0
var _flash := 0.0
var _flash_c := Color.WHITE
var _spin := 0.0


func _init(car: String, paint := "") -> void:
	id = car
	info = Models.car(car)
	var c := Models.paints(car, paint)
	mat = Models.new_mat(c[0], c[1])
	body = Node3D.new()
	add_child(body)
	var m := Models.mesh("res://assets/cars/%s.glb" % car)
	if m == null:
		# The model is not drawn yet: a plain box keeps the game playable.
		var b := BoxMesh.new()
		b.size = Vector3(1.8, 1.0, 3.9)
		m = b
		mesh = MeshInstance3D.new()
		mesh.mesh = m
		mesh.position.y = 0.75
		var sm := StandardMaterial3D.new()
		sm.albedo_color = c[0]
		mesh.material_override = sm
	else:
		mesh = Models.node(m, mat)
	body.add_child(mesh)
	if info.has("size"):
		size = Vector3(info["size"][0], info["size"][1], info["size"][2])
	for w in info.get("wheels", []):
		var wm := Models.mesh("res://assets/cars/wheels.glb", w["style"])
		if wm == null:
			continue
		var hub := Node3D.new()
		var p: Array = w["pos"]
		hub.position = Vector3(p[0], p[1], p[2])
		var n := Models.node(wm, mat)
		var r: float = w["r"]
		var k: float = w["w"]
		# The outer face looks away from the car on both sides.
		n.scale = Vector3(k, r, r)
		if p[0] < 0.0:
			n.rotation.y = PI
		var axle := Node3D.new()
		axle.add_child(n)
		hub.add_child(axle)
		add_child(hub)
		wheels.append({"node": hub, "axle": axle, "r": r, "steer": w.get("steer", p[2] < 0.0), "y": p[1]})


func repaint(paint: String) -> void:
	var c := Models.paints(id, paint)
	mat.set_shader_parameter("paint", c[0])
	mat.set_shader_parameter("paint2", c[1])


func point(name: String) -> Vector3:
	var v = info.get(name)
	if v is Array and not v.is_empty():
		if v[0] is Array:
			v = v[0]
		return Vector3(v[0], v[1], v[2])
	return {"exhaust": Vector3(0, 0.4, size.z * 0.5), "mount": Vector3(0, size.y, 0), "muzzle": Vector3(0, 0.6, -size.z * 0.5)}.get(name, Vector3.ZERO)


func points(name: String) -> Array:
	var out := []
	var v = info.get(name)
	if v is Array:
		for p in v:
			if p is Array:
				out.append(Vector3(p[0], p[1], p[2]))
	if out.is_empty():
		out.append(point(name))
	return out


## speed m/s, steer -1..1, side and push: accelerations that lean the body.
func drive(delta: float, speed: float, steer: float, side: float, push: float, rough := 0.0) -> void:
	_spin += speed * delta
	for w in wheels:
		w["axle"].rotation.x = -fmod(_spin / w["r"], TAU)
		if w["steer"]:
			w["node"].rotation.y = lerpf(w["node"].rotation.y, -steer * LOCK.get(id, 0.38), minf(1.0, delta * 14.0))
	# A long frame would blow the springs up.
	delta = minf(delta, 0.033)
	var want := Vector2(clampf(side * 0.006, -0.11, 0.11), clampf(push * 0.0032, -0.07, 0.06))
	_lean_v += ((want - _lean) * 150.0 - _lean_v * 13.0) * delta
	_lean += _lean_v * delta
	var bump := (sin(_spin * 2.1) + sin(_spin * 3.7)) * rough
	_lift_v += ((bump - _lift) * 260.0 - _lift_v * 17.0) * delta
	_lift += _lift_v * delta
	body.rotation = Vector3(_lean.y, 0, _lean.x)
	body.position.y = _lift
	if _flash > 0.0:
		_flash = maxf(0.0, _flash - delta * 4.0)
		mat.set_shader_parameter("tint", Color(_flash_c, _flash * 0.8))


func thump(v: float) -> void:
	_lift_v -= v


func flash(c: Color, k := 1.0) -> void:
	_flash = k
	_flash_c = c


## Half-seen: hidden from rockets or untouchable for a moment.
func ghost(on: bool, c := Color(0.6, 0.8, 1.0), power := 1.0) -> void:
	if on == (_ghost != null and mesh.material_override == _ghost):
		return
	if on:
		if _ghost == null:
			_ghost = ShaderMaterial.new()
			_ghost.shader = GHOST
		_ghost.set_shader_parameter("color", c)
		_ghost.set_shader_parameter("power", power)
	for n in [mesh] + wheels.map(func(w): return w["axle"].get_child(0)):
		n.material_override = _ghost if on else mat


func shield(on: bool, c := Color(0.25, 0.6, 1.0)) -> void:
	if on and bubble == null:
		var s := SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 24
		s.rings = 12
		var m := ShaderMaterial.new()
		m.shader = BUBBLE
		bubble = Models.node(s, m)
		bubble.scale = Vector3(size.x * 0.82, size.y * 0.95, size.z * 0.62)
		bubble.position.y = size.y * 0.45
		bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(bubble)
	if bubble != null:
		bubble.visible = on
		if on:
			bubble.material_override.set_shader_parameter("color", c)
