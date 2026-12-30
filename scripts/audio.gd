## All sound: one-shots from a pool, loops, music that fades into another track.
extends Node

const DIR := "res://assets/audio/%s.wav"

var sound := 1.0
var music := 0.7
var _cache := {}
var _flat: Array = []
var _near: Array = []
var _fi := 0
var _ni := 0
var _mus: AudioStreamPlayer
var _mus_name := ""
var _last := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in 14:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_flat.append(p)
	for i in 12:
		var p := AudioStreamPlayer3D.new()
		p.unit_size = 9.0
		p.max_distance = 120.0
		p.attenuation_filter_db = -8.0
		add_child(p)
		_near.append(p)
	_mus = AudioStreamPlayer.new()
	add_child(_mus)


func stream(name: String) -> AudioStream:
	if not _cache.has(name):
		_cache[name] = load(DIR % name) if ResourceLoader.exists(DIR % name) else null
	return _cache[name]


func play(name: String, vol := 1.0, pitch := 1.0) -> void:
	var s := stream(name)
	if s == null or sound <= 0.0:
		return
	# The same sound twice in one frame is only louder, not better.
	var t := Time.get_ticks_msec()
	if t - int(_last.get(name, -999)) < 40:
		return
	_last[name] = t
	var p: AudioStreamPlayer = _flat[_fi]
	_fi = (_fi + 1) % _flat.size()
	p.stream = s
	p.volume_db = linear_to_db(maxf(0.001, vol * sound))
	p.pitch_scale = pitch
	p.play()


func at(name: String, pos: Vector3, vol := 1.0, pitch := 1.0) -> void:
	var s := stream(name)
	if s == null or sound <= 0.0:
		return
	var p: AudioStreamPlayer3D = _near[_ni]
	_ni = (_ni + 1) % _near.size()
	p.stream = s
	p.position = pos
	p.volume_db = linear_to_db(maxf(0.001, vol * sound))
	p.pitch_scale = pitch
	p.play()


## A loop the caller controls (engine, skid, nitro) and frees with its own node.
func loop(name: String, owner_node: Node, space := false):
	var s := stream(name)
	var p = AudioStreamPlayer3D.new() if space else AudioStreamPlayer.new()
	if space:
		p.unit_size = 7.0
		p.max_distance = 90.0
	p.stream = s
	p.volume_db = -80.0
	owner_node.add_child(p)
	if s != null:
		p.play()
	return p


func set_loop(p, vol: float, pitch := 1.0) -> void:
	if p == null or p.stream == null:
		return
	p.volume_db = linear_to_db(maxf(0.0001, vol * sound))
	p.pitch_scale = maxf(0.05, pitch)


func play_music(name: String) -> void:
	if _mus_name == name:
		return
	_mus_name = name
	var s := stream(name) if name != "" else null
	if s == null:
		_mus.stop()
		return
	_mus.stream = s
	_mus.volume_db = linear_to_db(maxf(0.0001, music * 0.55))
	if music > 0.0:
		_mus.play()


func levels(s: float, m: float) -> void:
	sound = s
	var was := music
	music = m
	_mus.volume_db = linear_to_db(maxf(0.0001, m * 0.55))
	if m <= 0.0:
		_mus.stop()
	elif was <= 0.0 or not _mus.playing:
		if _mus.stream != null:
			_mus.play()


func duck(k: float) -> void:
	_mus.volume_db = linear_to_db(maxf(0.0001, music * 0.55 * k))
