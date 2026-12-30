## Meshes from the .glb files and their materials, each loaded once.
extends RefCounted

const SHADER := preload("res://shaders/model.gdshader")
const Cars := preload("res://scripts/data/cars.gd")

static var _files := {}
static var _mats := {}
static var _json := {}


static func file(path: String) -> Dictionary:
	if _files.has(path):
		return _files[path]
	var out := {}
	if ResourceLoader.exists(path):
		var root: Node = load(path).instantiate()
		_collect(root, out)
		root.free()
	_files[path] = out
	return out


static func _collect(n: Node, out: Dictionary) -> void:
	if n is MeshInstance3D:
		out[str(n.name)] = n.mesh
	for c in n.get_children():
		_collect(c, out)


## null when the model is not there: the caller simply shows nothing.
static func mesh(path: String, name := "") -> Mesh:
	var f := file(path)
	if name == "":
		return f.values()[0] if not f.is_empty() else null
	return f.get(name)


static func prop(group: String, name: String) -> Mesh:
	return mesh("res://assets/props/%s.glb" % group, name)


static func item(name: String, group := "pickups") -> Mesh:
	return mesh("res://assets/items/%s.glb" % group, name)


static func json(path: String) -> Dictionary:
	if not _json.has(path):
		var v = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		_json[path] = v if v is Dictionary else {}
	return _json[path]


static func car(id: String) -> Dictionary:
	return json("res://assets/cars/cars.json").get(id, {})


## Shared material for a pair of paints.
static func mat(p1 := Color.WHITE, p2 := Color.WHITE, glow := 1.6) -> ShaderMaterial:
	var key := "%s|%s|%.1f" % [p1.to_html(false), p2.to_html(false), glow]
	if not _mats.has(key):
		_mats[key] = new_mat(p1, p2, glow)
	return _mats[key]


static func new_mat(p1 := Color.WHITE, p2 := Color.WHITE, glow := 1.6) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter("paint", p1)
	m.set_shader_parameter("paint2", p2)
	m.set_shader_parameter("glow", glow)
	return m


static func node(m: Mesh, material: Material) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = material
	return n


## Colours of a car: its own or from the paint shop.
static func paints(id: String, paint: String) -> Array:
	var c: Dictionary = Cars.CARS[id]
	return [Color(paint) if paint != "" else Color(c["paint"]), Color(c["paint2"])]
