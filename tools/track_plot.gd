## Draws every track from above and prints its numbers:
## docker compose run --rm godot run tools/track_plot.gd
extends SceneTree
const Track := preload("res://scripts/sim/track.gd")
const Data := preload("res://scripts/data/tracks.gd")

func _init() -> void:
	var size := 520
	var img := Image.create(size * 2, size * 2, false, Image.FORMAT_RGB8)
	img.fill(Color("232934"))
	var ix := 0
	for id in Data.ORDER:
		var tr := Track.new(id)
		var lo := Vector2(1e9, 1e9); var hi := Vector2(-1e9, -1e9)
		var kmax := 0.0; var gmax := 0.0; var tight := 0
		for i in tr.n:
			var p := Vector2(tr.pos[i].x, tr.pos[i].z)
			lo = lo.min(p); hi = hi.max(p)
			kmax = maxf(kmax, absf(tr.curv[i])); gmax = maxf(gmax, absf(tr.grade[i]))
			if absf(tr.curv[i]) > 1.0 / 40.0: tight += 1
		# The closest approach of two far-apart parts of the road.
		var near := 1e9
		for i in range(0, tr.n, 3):
			for j in range(0, tr.n, 3):
				if absf(tr.gap(i * tr.step, j * tr.step)) > 70.0:
					near = minf(near, tr.pos[i].distance_to(tr.pos[j]))
		print("%-7s length %4.0f m  min radius %3.0f m  tight %2d%%  max grade %4.1f%%  size %dx%d  nearest parts %3.0f m" % [
			id, tr.length, 1.0 / kmax, tight * 100 / tr.n, gmax * 100, hi.x - lo.x, hi.y - lo.y, near])
		var k := (size - 60) / maxf(hi.x - lo.x, hi.y - lo.y)
		var off := Vector2((ix % 2) * size + 30, (ix / 2) * size + 30)
		for q in range(0, int(tr.length), 1):
			var hw := tr.half_at(q)
			for d in range(-int(hw), int(hw) + 1):
				var w := tr.point(q, d)
				var c := Color("7a8494") if absf(tr.curv_at(q)) < 1.0 / 60.0 else (Color("d8a24a") if absf(tr.curv_at(q)) < 1.0 / 35.0 else Color("d5342b"))
				_dot(img, (Vector2(w.x, w.z) - lo) * k + off, 1, c)
		for sp in tr.spots: _at(img, tr, sp[0], sp[1], lo, k, off, 2, Color("ffffff"))
		for sp in tr.pads: _at(img, tr, sp[0], sp[1], lo, k, off, 4, Color("18b5b0"))
		for sp in tr.ramps: _at(img, tr, sp[0], sp[1], lo, k, off, 6, Color("f5b80a"))
		_at(img, tr, 0.0, 0.0, lo, k, off, 7, Color("1e9e5a"))
		_at(img, tr, 25.0, 0.0, lo, k, off, 4, Color("1e9e5a"))
		ix += 1
	DirAccess.make_dir_recursive_absolute("res://art/out")
	img.save_png("res://art/out/tracks.png")
	quit()

func _at(img: Image, tr, s: float, d: float, lo: Vector2, k: float, off: Vector2, r: int, c: Color) -> void:
	var w: Vector3 = tr.point(s, d)
	_dot(img, (Vector2(w.x, w.z) - lo) * k + off, r, c)

func _dot(img: Image, p: Vector2, r: int, c: Color) -> void:
	for y in range(-r, r + 1):
		for x in range(-r, r + 1):
			var q := Vector2i(int(p.x) + x, int(p.y) + y)
			if q.x >= 0 and q.y >= 0 and q.x < img.get_width() and q.y < img.get_height():
				img.set_pixelv(q, c)
