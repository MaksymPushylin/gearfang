## Loads every script and reports the broken ones:
## docker compose run --rm godot run tools/check.gd
extends SceneTree

func _init() -> void:
	var n := 0
	var bad := 0
	for f in _all("res://scripts"):
		n += 1
		var s = load(f)
		if s == null or not (s is GDScript and s.can_instantiate()):
			bad += 1
			print("BROKEN ", f)
	print("check: %d scripts, %d broken" % [n, bad])
	quit(1 if bad else 0)

func _all(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"): out.append(dir + "/" + f)
	for d in DirAccess.get_directories_at(dir): out.append_array(_all(dir + "/" + d))
	return out
