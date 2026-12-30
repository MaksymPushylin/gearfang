## Everything the server remembers: one JSON file per player and per alliance.
## Files are replaced by renaming, the previous version stays as .bak, so a
## power cut in the middle of a write loses seconds, not the player.
extends RefCounted

const Wire := preload("res://scripts/net/wire.gd")

var dir := "/data"
var players := {}                  # id -> document (loaded when needed)
var allies := {}                   # id -> document (all of them)
var index := {}                    # id -> {nick, mmr, best, car, power, ally, season, seen}
var tokens := {}                   # sha256 of a device token -> player id
var nicks := {}                    # nick in lower case -> player id
var meta := {}
var _dirty := {}
var _dirty_ally := {}
var _dirty_index := false


func _init(path: String) -> void:
	dir = path if path != "" else OS.get_user_data_dir() + "/server"
	for d in ["players", "allies"]:
		DirAccess.make_dir_recursive_absolute(dir + "/" + d)
	meta = _read(dir + "/meta.json", {})
	for f in DirAccess.get_files_at(dir + "/allies"):
		if f.ends_with(".json"):
			var a: Dictionary = _read(dir + "/allies/" + f, {})
			if a.has("id"):
				allies[a["id"]] = a
	index = _read(dir + "/index.json", {})
	var rebuilt := 0
	for f in DirAccess.get_files_at(dir + "/players"):
		var id := f.get_basename()
		if f.ends_with(".json") and not index.has(id):
			var p := player(id)
			if not p.is_empty():
				note(p)
				rebuilt += 1
	for id in index:
		nicks[str(index[id].get("nick", "")).to_lower()] = id
		for t in index[id].get("tok", []):
			tokens[t] = id
	print("store: %d players, %d alliances%s" % [index.size(), allies.size(), ", index rebuilt for %d" % rebuilt if rebuilt else ""])


static func _read(path: String, def):
	for p in [path, path + ".bak"]:
		if not FileAccess.file_exists(p):
			continue
		var v = JSON.parse_string(FileAccess.get_file_as_string(p))
		if v != null and typeof(v) == typeof(def):
			if p != path:
				printerr("store: took the spare copy of ", path)
			return Wire.ints(v)
	return def


static func _write(path: String, v) -> bool:
	var f := FileAccess.open(path + ".tmp", FileAccess.WRITE)
	if f == null:
		printerr("store: cannot write ", path)
		return false
	f.store_string(JSON.stringify(v))
	f.flush()
	f.close()
	if FileAccess.file_exists(path):
		DirAccess.rename_absolute(path, path + ".bak")
	return DirAccess.rename_absolute(path + ".tmp", path) == OK


func player(id: String) -> Dictionary:
	if players.has(id):
		return players[id]
	if not id.is_valid_ascii_identifier():
		return {}
	var p: Dictionary = _read("%s/players/%s.json" % [dir, id], {})
	if not p.is_empty():
		players[id] = p
	return p


func touch(p: Dictionary) -> void:
	_dirty[p["id"]] = true


func touch_ally(a: Dictionary) -> void:
	_dirty_ally[a["id"]] = true


func add_player(p: Dictionary) -> void:
	players[p["id"]] = p
	touch(p)
	note(p)


## Refreshes the player's line in the index (search, tables, alliances).
func note(p: Dictionary) -> void:
	var old: Dictionary = index.get(p["id"], {})
	if old.has("nick"):
		nicks.erase(str(old["nick"]).to_lower())
	index[p["id"]] = {"nick": p["nick"], "mmr": p["mmr"], "best": p["best"], "car": p["car"], "power": p.get("power", 0),
		"ally": p["ally"], "season": p["season"], "seen": p["seen"], "tok": p["tok"]}
	nicks[str(p["nick"]).to_lower()] = p["id"]
	for t in p["tok"]:
		tokens[t] = p["id"]
	_dirty_index = true


func drop_ally(id: String) -> void:
	allies.erase(id)
	_dirty_ally.erase(id)
	DirAccess.remove_absolute("%s/allies/%s.json" % [dir, id])


## Writes what has changed; online: ids that must stay in memory.
func flush(online: Dictionary, now: int) -> int:
	var n := 0
	for id in _dirty.keys():
		if players.has(id) and _write("%s/players/%s.json" % [dir, id], players[id]):
			_dirty.erase(id)
			n += 1
	for id in _dirty_ally.keys():
		if allies.has(id) and _write("%s/allies/%s.json" % [dir, id], allies[id]):
			_dirty_ally.erase(id)
			n += 1
	if _dirty_index and _write(dir + "/index.json", index):
		_dirty_index = false
		_write(dir + "/meta.json", meta)
	if players.size() > 500:
		for id in players.keys():
			if not online.has(id) and not _dirty.has(id) and now - int(players[id]["seen"]) > 900:
				players.erase(id)
	return n


## A zip of all data; the newest 48 are kept.
func backup(to: String, stamp: String) -> void:
	DirAccess.make_dir_recursive_absolute(to)
	var z := ZIPPacker.new()
	var path := "%s/gearfang-%s.zip" % [to, stamp]
	if z.open(path + ".tmp") != OK:
		printerr("backup: cannot write to ", to)
		return
	var n := 0
	for d in ["", "/players", "/allies"]:
		for f in DirAccess.get_files_at(dir + d):
			if f.ends_with(".json"):
				z.start_file((d + "/" + f).trim_prefix("/"))
				z.write_file(FileAccess.get_file_as_bytes(dir + d + "/" + f))
				z.close_file()
				n += 1
	z.close()
	DirAccess.rename_absolute(path + ".tmp", path)
	var all := Array(DirAccess.get_files_at(to)).filter(func(f): return f.begins_with("gearfang-") and f.ends_with(".zip"))
	all.sort()
	while all.size() > 48:
		DirAccess.remove_absolute(to + "/" + all.pop_front())
	print("backup: %d files -> %s" % [n, path])


func touch_index() -> void:
	_dirty_index = true
