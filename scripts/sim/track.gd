## A closed road as a ribbon. The centre line is resampled every ~2 m; a place on
## the road is (s, d): metres along the lap and metres to the right of the centre.
## The server and the phone build the same ribbon from data/tracks.gd.
extends RefCounted

const Data := preload("res://scripts/data/tracks.gd")
const STEP := 2.0
const VERGE := 1.7                 # rough strip between the asphalt and the wall

var id := ""
var info := {}
var length := 0.0
var n := 0
var step := STEP
var pos := PackedVector3Array()
var dir := PackedVector3Array()    # unit tangent on the ground plane
var curv := PackedFloat32Array()   # 1/m, > 0 turns right
var half := PackedFloat32Array()   # half-width of the asphalt
var grade := PackedFloat32Array()  # rise per metre
var bank := PackedFloat32Array()   # roll of the road, > 0 leans right
var grip := 1.0
var laps := 3
var rows: Array = []               # [s, [offsets]]
var pads: Array = []               # [s, d]
var ramps: Array = []              # [s, d, half-width]
var spots: Array = []              # every pickup place: [s, d]


func _init(track_id: String) -> void:
	id = track_id
	info = Data.TRACKS[id]
	grip = info["grip"]
	laps = info["laps"]
	_build(info["pts"])
	for f in info["rows"]:
		var s: float = float(f) * length
		var w := half_at(s) - 2.2
		var offs := [-w, -w / 3.0, w / 3.0, w]
		rows.append([s, offs])
		for o in offs:
			spots.append([s, o])
	for p in info["pads"]:
		pads.append([float(p[0]) * length, float(p[1])])
	for r in info["ramps"]:
		ramps.append([float(r[0]) * length, float(r[1]), float(r[2]) * 0.5])


static func _cr(a: float, b: float, c: float, d: float, t: float) -> float:
	return 0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (3.0 * b - a - 3.0 * c + d) * t * t * t)


func _build(pts: Array) -> void:
	# Dense Catmull-Rom curve, then even steps along its length.
	var m := pts.size()
	var fl := -1.0 if info.get("mirror", false) else 1.0
	var dense: Array = []
	for i in m:
		var a: Array = pts[(i - 1 + m) % m]
		var b: Array = pts[i]
		var c: Array = pts[(i + 1) % m]
		var e: Array = pts[(i + 2) % m]
		for j in 40:
			var t := j / 40.0
			dense.append([fl * _cr(a[0], b[0], c[0], e[0], t), _cr(a[1], b[1], c[1], e[1], t),
				_cr(a[2], b[2], c[2], e[2], t), _cr(a[3], b[3], c[3], e[3], t)])
	var acc := [0.0]
	for i in dense.size():
		var p: Array = dense[i]
		var q: Array = dense[(i + 1) % dense.size()]
		acc.append(acc[-1] + Vector2(q[0] - p[0], q[1] - p[1]).length())
	length = acc[-1]
	n = int(round(length / STEP))
	step = length / n
	var hs := PackedFloat32Array()
	var j := 0
	for i in n:
		var want := i * step
		while acc[j + 1] < want:
			j += 1
		var t: float = (want - acc[j]) / maxf(1e-6, acc[j + 1] - acc[j])
		var p: Array = dense[j]
		var q: Array = dense[(j + 1) % dense.size()]
		pos.append(Vector3(lerpf(p[0], q[0], t), lerpf(p[2], q[2], t), lerpf(p[1], q[1], t)))
		half.append(lerpf(p[3], q[3], t))
	for i in n:
		var v := pos[(i + 1) % n] - pos[(i - 1 + n) % n]
		grade.append(v.y / maxf(0.001, Vector2(v.x, v.z).length()))
		dir.append(Vector3(v.x, 0, v.z).normalized())
	var raw := PackedFloat32Array()
	for i in n:
		var a := dir[(i - 1 + n) % n]
		var b := dir[(i + 1) % n]
		# Right-hand normal of a tangent (x, z) is (-z, x).
		raw.append((-a.z * b.x + a.x * b.z) / (2.0 * step))
	# Smooth so that the pull in a corner grows and fades instead of jumping.
	for i in n:
		var sum := 0.0
		for q in range(-4, 5):
			sum += raw[(i + q + n) % n]
		curv.append(sum / 9.0)
	for i in n:
		var sum := 0.0
		for q in range(-6, 7):
			sum += raw[(i + q + n) % n]
		bank.append(clampf(sum / 13.0 * 3.4, -0.11, 0.11))


func wrap_s(s: float) -> float:
	return fposmod(s, length)


## Shortest way from a to b along the loop: > 0 when b is ahead.
func gap(a: float, b: float) -> float:
	var g := b - a
	if g > length * 0.5:
		g -= length
	elif g < -length * 0.5:
		g += length
	return g


func _lerp(arr: PackedFloat32Array, s: float) -> float:
	var x := fposmod(s, length) / step
	var i := int(x)
	var t := x - i
	i = i % n
	return arr[i] + (arr[(i + 1) % n] - arr[i]) * t


func curv_at(s: float) -> float:
	return _lerp(curv, s)


func half_at(s: float) -> float:
	return _lerp(half, s)


func grade_at(s: float) -> float:
	return _lerp(grade, s)


## Frame of the road at s: position of the centre, forward, right, up.
func frame(s: float) -> Transform3D:
	var x := fposmod(s, length) / step
	var i := int(x)
	var t := x - i
	i = i % n
	var k := (i + 1) % n
	var p := pos[i].lerp(pos[k], t)
	var f := dir[i].lerp(dir[k], t)
	f.y = lerpf(grade[i], grade[k], t)
	f = f.normalized()
	var r := Vector3(-f.z, 0, f.x).normalized()
	var b := lerpf(bank[i], bank[k], t)
	r = (r - Vector3(0, tan(b), 0)).normalized()
	var u := r.cross(f).normalized()
	return Transform3D(Basis(r, u, -f), p)


## World point of (s, d) at height h above the road.
func point(s: float, d: float, h := 0.0) -> Vector3:
	var fr := frame(s)
	return fr.origin + fr.basis.x * d + fr.basis.y * h
