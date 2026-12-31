## What lies over the race: place, lap, damage, nitro, weapons, abilities with
## their cooldowns, the map, news; and the touch controls.
extends Control

const K := preload("res://scripts/ui/kit.gd")
const Sim := preload("res://scripts/sim/race_sim.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Abil := preload("res://scripts/data/abilities.gd")

const T := Sim.T

var race
var btns := {}                     # id -> {c, r}
var _touch := {}                   # finger -> button id or "wheel"
var _down := {}                    # button id -> held
var _press := 0                    # presses waiting for the next tick
var _wheel := Vector2.ZERO         # where the steering finger came down
var _pull := 0.0                   # -1..1
var _hint := 3.5
var _says: Array = []              # big words: [text, colour, t]
var _note := ""
var _note_t := 0.0
var _feed: Array = []              # [text a, icon, text b, mine, t]
var _hurt := 0.0
var _hurt_from := ""
var _dealt: Array = []             # numbers over cars: [car, amount, t]
var _place := 0
var _place_t := 0.0
var _map := PackedVector2Array()
var _map_box := Rect2()
var _map_k := 1.0
var _fin := {}
var _pad := 0.0                    # the notch
var _ink := 0.0
var _splats: Array = []
var _em_open := false
var _em: Array = []                # [car, text, t]
var _keys := {}
var _speed := 0.0
var _caps := false

const PHRASES := ["Привет!", "Удачи!", "Красиво!", "Ой!", "Спасибо!", "Догоняй!"]
## Keys of a computer, shown on the buttons they press.
const CAPS := {"drift": "ПРОБЕЛ", "nitro": "W", "fire": "J", "ab1": "K", "ab2": "L", "brake": "S", "left": "A", "right": "D"}


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var safe := DisplayServer.get_display_safe_area()
	var win := DisplayServer.window_get_size()
	if OS.has_feature("mobile") and win.x > 0:
		_pad = maxf(safe.position.x, win.x - safe.end.x) * get_viewport_rect().size.x / win.x
	_caps = (OS.has_feature("web") or race.app.demo) and not race.app.phone()
	_place = race.me.place
	var tr = race.sim.track
	var lo := Vector2(1e9, 1e9)
	var hi := -lo
	for i in range(0, tr.n, 6):
		var p := Vector2(tr.pos[i].x, tr.pos[i].z)
		_map.append(p)
		lo = lo.min(p)
		hi = hi.max(p)
	_map.append(_map[0])
	_map_k = 138.0 / maxf(hi.x - lo.x, hi.y - lo.y)
	_map_box = Rect2(lo, hi - lo)
	for i in 9:
		_splats.append([Vector2(randf(), randf()), randf_range(90, 210), randf() * TAU])
	resized.connect(_lay)
	_lay()


func _lay() -> void:
	var w := size.x - _pad
	var h := size.y
	btns = {
		"drift": {"c": Vector2(w - 108, h - 106), "r": 74.0}, "nitro": {"c": Vector2(w - 262, h - 78), "r": 54.0},
		"fire": {"c": Vector2(w - 256, h - 212), "r": 60.0}, "ab1": {"c": Vector2(w - 108, h - 262), "r": 52.0},
		"ab2": {"c": Vector2(w - 226, h - 346), "r": 50.0}, "brake": {"c": Vector2(w - 390, h - 62), "r": 36.0},
		"exit": {"c": Vector2(_pad + 36, 36), "r": 26.0}, "talk": {"c": Vector2(_pad + 98, 36), "r": 26.0},
	}
	if race.me.ab.size() < 2:
		btns.erase("ab2")
	if race.me.ab.is_empty():
		btns.erase("ab1")
	if race.local:
		btns.erase("talk")
	if race.app.cfg_get("steer", "wheel") == "arrows":
		btns["left"] = {"c": Vector2(_pad + 104, h - 104), "r": 70.0}
		btns["right"] = {"c": Vector2(_pad + 274, h - 104), "r": 70.0}


# -------------------------------------------------------------- controls --
func _input(e: InputEvent) -> void:
	if race == null or not is_visible_in_tree():
		return
	if e is InputEventScreenTouch:
		var p: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if e.pressed:
			_begin(e.index, p)
		else:
			_end(e.index)
	elif e is InputEventScreenDrag and _touch.get(e.index, "") == "wheel":
		var p: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		var x := p.x - _wheel.x
		# The circle follows a finger that went far away.
		if absf(x) > 105.0:
			_wheel.x += x - signf(x) * 105.0
		_pull = clampf((p.x - _wheel.x) / 88.0, -1.0, 1.0)
		_hint = minf(_hint, 0.6)
	elif e is InputEventKey and not e.echo:
		_keys[e.physical_keycode] = e.pressed
		if e.pressed:
			match e.physical_keycode:
				KEY_W, KEY_UP, KEY_N: _press |= Sim.B_NITRO
				KEY_J, KEY_ENTER, KEY_CTRL, KEY_F: _press |= Sim.B_FIRE
				KEY_K, KEY_Q, KEY_1: _press |= Sim.B_AB1
				KEY_L, KEY_E, KEY_2: _press |= Sim.B_AB2
				KEY_ESCAPE: race.app.back()


func _begin(i: int, p: Vector2) -> void:
	if _em_open:
		for q in PHRASES.size():
			if _phrase_rect(q).has_point(p):
				race.net.ask("emote", {"i": q})
				race.audio.play("click")
		_em_open = false
		return
	var best := ""
	var near := 1.28
	for id in btns:
		var k: float = p.distance_to(btns[id]["c"]) / btns[id]["r"]
		if k < near:
			near = k
			best = id
	if best != "":
		_touch[i] = best
		_down[best] = true
		match best:
			"nitro": _press |= Sim.B_NITRO
			"fire": _press |= Sim.B_FIRE
			"ab1": _press |= Sim.B_AB1
			"ab2": _press |= Sim.B_AB2
			"exit": race.app.back()
			"talk": _em_open = true
	elif p.x < size.x * 0.5 and not btns.has("left"):
		_touch[i] = "wheel"
		_wheel = p
		_pull = 0.0


func _end(i: int) -> void:
	var id: String = _touch.get(i, "")
	_touch.erase(i)
	if id == "wheel":
		_pull = 0.0
	elif id != "":
		_down[id] = id in _touch.values()


## Steering and buttons for one tick of the race.
func read() -> Array:
	var x := _pull
	if _down.get("left", false):
		x -= 1.0
	if _down.get("right", false):
		x += 1.0
	if _keys.get(KEY_A, false) or _keys.get(KEY_LEFT, false):
		x -= 1.0
	if _keys.get(KEY_D, false) or _keys.get(KEY_RIGHT, false):
		x += 1.0
	var joy := Input.get_joy_axis(0, JOY_AXIS_LEFT_X) if not Input.get_connected_joypads().is_empty() else 0.0
	if absf(joy) > 0.12:
		x += joy
	var b := _press
	_press = 0
	if _down.get("drift", false) or _keys.get(KEY_SPACE, false) or _keys.get(KEY_SHIFT, false) or Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER):
		b |= Sim.B_DRIFT
	if _down.get("brake", false) or _keys.get(KEY_S, false) or _keys.get(KEY_DOWN, false):
		b |= Sim.B_BRAKE
	return [int(clampf(x, -1.0, 1.0) * 127.0), b]


# ------------------------------------------------------------------ news --
func say(s: String, c := K.PAINT) -> void:
	_says.append([s, c, 0.0])
	if _says.size() > 2:
		_says.pop_front()


func note(s: String) -> void:
	_note = s
	_note_t = 2.2


func got(it: int) -> void:
	note(tr(Gear.PICKUPS[it]["name"]))


func hurt(n: int, src: int, by: int) -> void:
	_hurt = minf(1.0, _hurt + 0.25 + n / 500.0)


func dealt(i: int, n: int) -> void:
	for x in _dealt:
		if x[0] == i and x[2] < 0.5:
			x[1] += n
			x[2] = 0.0
			return
	_dealt.append([i, n, 0.0])


func feed(src: int, dst: int, by: int) -> void:
	var ic := "ab_ram"
	if Gear.PICKUPS.has(by):
		ic = "w_" + Gear.PICKUPS[by]["key"]
	elif by >= Sim.K_ABIL and src >= 0 and by - Sim.K_ABIL < race.sim.cars[src].ab.size():
		ic = "ab_" + str(Abil.ALL[race.sim.cars[src].ab[by - Sim.K_ABIL]["id"]]["icon"])
	_feed.push_front([race.who(src) if src != dst else "", ic, race.who(dst), race.my in [src, dst], 0.0])
	while _feed.size() > 4:
		_feed.pop_back()


func cast(i: int, id: String) -> void:
	var g: float = race.sim.track.gap(race.me.s, race.sim.cars[i].s)
	if absf(g) < 70.0:
		_feed.push_front([race.who(i), "ab_" + str(Abil.ALL[id]["icon"]), tr(Abil.ALL[id]["name"]), false, 1.5])
		while _feed.size() > 4:
			_feed.pop_back()


func finish(place: int, t: float) -> void:
	_fin = {"place": place, "time": t}


func emote(i: int, q: int) -> void:
	_em.append([i, tr(PHRASES[clampi(q, 0, PHRASES.size() - 1)]), 0.0])
	race.audio.play("chat")


func frame(delta: float) -> void:
	_hint = maxf(0.0, _hint - delta) if race.sim.time > 0.0 else _hint
	_hurt = maxf(0.0, _hurt - delta * 1.8)
	_note_t = maxf(0.0, _note_t - delta)
	_place_t = maxf(0.0, _place_t - delta)
	for l in [_says, _dealt, _em]:
		for x in l:
			x[2] += delta
	for x in _feed:
		x[4] += delta
	_says = _says.filter(func(x): return x[2] < 1.7)
	_dealt = _dealt.filter(func(x): return x[2] < 1.1)
	_em = _em.filter(func(x): return x[2] < 2.6)
	_feed = _feed.filter(func(x): return x[4] < 4.5)
	_ink = move_toward(_ink, 1.0 if race.me.tm[T.INK] > 0.25 else 0.0, delta * (6.0 if race.me.tm[T.INK] > 0.25 else 1.6))
	_speed = lerpf(_speed, race.me.vf * 5.5, minf(1.0, delta * 8.0))
	if race.me.place != _place:
		if race.sim.time > 1.0 and not race.finished:
			race.audio.play("overtake" if race.me.place < _place else "overtaken", 0.6)
			_place_t = 0.6
		_place = race.me.place
	queue_redraw()


# --------------------------------------------------------------- drawing --
func _text(p: Vector2, s: String, px: int, c: Color, align := HORIZONTAL_ALIGNMENT_LEFT, outline := 0) -> void:
	var f := K.plate()
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		p.x -= w * 0.5
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		p.x -= w
	if outline > 0:
		draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, outline, Color(0.05, 0.06, 0.09, 0.85 * c.a))
	draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, c)


## Text that grows and shrinks. It is drawn at one size and scaled: every new size
## of letters would cost the phone textures of its own.
func _zoom(p: Vector2, s: String, px: int, k: float, c: Color, align := HORIZONTAL_ALIGNMENT_LEFT, outline := 0) -> void:
	draw_set_transform(p, 0.0, Vector2(k, k))
	_text(Vector2.ZERO, s, px, c, align, outline)
	draw_set_transform(Vector2.ZERO)


func _pic(name: String, c: Vector2, px: float, col := K.PAINT, dir := "ui") -> void:
	var t := K.tex("res://assets/ui/%s.svg" % name) if dir == "ui" else K.tex("res://assets/items/icons/%s.png" % name)
	if t != null:
		draw_texture_rect(t, Rect2(c - Vector2(px, px) * 0.5, Vector2(px, px)), false, col)


func _box(r: Rect2, c: Color, radius := 10, border := 0, bc := Color.WHITE) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(radius)
	if border > 0:
		s.set_border_width_all(border)
		s.border_color = bc
	draw_style_box(s, r)


func _disc(id: String, c: Color, ic: String, on := true, share := 1.0, dir := "ui", icol := K.PAINT) -> void:
	var b: Dictionary = btns[id]
	var held: bool = _down.get(id, false)
	var r: float = b["r"] * (0.94 if held else 1.0)
	var p: Vector2 = b["c"]
	draw_circle(p + Vector2(0, 3), r + 1.0, Color(0, 0, 0, 0.28))
	draw_circle(p, r, Color(c.darkened(0.15) if held else c, 0.92 if on else 0.42), true, -1.0, true)
	draw_arc(p, r - 5.0, 0, TAU, 48, Color(1, 1, 1, 0.85 if on else 0.3), 2.5, true)
	_pic(ic, p, r * (1.02 if dir == "ui" else 1.3), Color(icol, 1.0 if on else 0.4), dir)
	if share < 1.0:
		# Time that is left: a dark sector going round.
		var pts := PackedVector2Array([p])
		var n := 28
		var a := (1.0 - share) * TAU
		for i in n + 1:
			var q := -PI * 0.5 - a * i / n
			pts.append(p + Vector2(cos(q), sin(q)) * r)
		draw_colored_polygon(pts, Color(0.05, 0.07, 0.1, 0.72))


func _draw() -> void:
	if race == null or race.sim == null:
		return
	var me = race.me
	var w := size.x
	var h := size.y
	var L := _pad + 22.0
	var R := w - _pad - 22.0
	if _ink > 0.01:
		for q in _splats:
			var c := Vector2(q[0].x * w, q[0].y * h * 0.8)
			var r: float = q[1] * (0.6 + 0.4 * _ink)
			var pts := PackedVector2Array()
			for i in 22:
				var a := i * TAU / 22.0
				pts.append(c + Vector2(cos(a), sin(a)) * r * (0.82 + 0.18 * sin(a * 4.0 + q[2])))
			draw_colored_polygon(pts, Color(0.01, 0.06, 0.08, 0.93 * _ink))
	_tags()
	if _hurt > 0.01:
		for i in 6:
			draw_rect(Rect2(Vector2(i * 9, i * 9), Vector2(w - i * 18, h - i * 18)), Color(0.85, 0.12, 0.08, _hurt * 0.16), false, 14.0)
	if race.finished:
		_finish_plate()
		return
	# -- place and lap --
	var big := 1.0 + _place_t * 0.54
	_zoom(Vector2(L, 138), str(me.place), 74, big, K.YELLOW if me.place == 1 else K.PAINT, HORIZONTAL_ALIGNMENT_LEFT, 12)
	var fw := K.plate().get_string_size(str(me.place), HORIZONTAL_ALIGNMENT_LEFT, -1, 74).x * big
	_text(Vector2(L + fw + 6, 138), "/%d" % race.sim.cars.size(), 32, K.DUST, HORIZONTAL_ALIGNMENT_LEFT, 8)
	_text(Vector2(L, 176), tr("КРУГ %d/%d") % [clampi(me.lap, 1, race.sim.laps), race.sim.laps], 26, K.PAINT, HORIZONTAL_ALIGNMENT_LEFT, 8)
	if race.sim.time > 0.0:
		_text(Vector2(L, 206), K.time(race.sim.time), 21, K.DUST, HORIZONTAL_ALIGNMENT_LEFT, 7)
	_order(L)
	_mini(Vector2(R - 150, 22))
	# -- plate with the state of the car --
	var cx := w * 0.5
	var y := h - 86.0
	_box(Rect2(cx - 204, y, 380, 72), Color(K.INK, 0.72), 14)
	var hpk: float = clampf(me.hp / me.hpmax, 0.0, 1.0)
	_box(Rect2(cx - 162, y + 12, 324, 14), Color(0, 0, 0, 0.55), 7)
	if hpk > 0.01:
		_box(Rect2(cx - 162, y + 12, maxf(14.0, 324 * hpk), 14), K.GREEN if hpk > 0.5 else (K.YELLOW if hpk > 0.25 else K.RED), 7)
	_pic("ui_armor", Vector2(cx - 183, y + 19), 26)
	_pic("ui_nitro", Vector2(cx - 183, y + 48), 26, Color("22d3ee"))
	for i in 3:
		var part := clampf(me.nitro - i, 0.0, 1.0)
		var rr := Rect2(cx - 162 + i * 66, y + 38, 60, 20)
		_box(rr, Color(0, 0, 0, 0.55), 5)
		if part > 0.02:
			_box(Rect2(rr.position, Vector2(maxf(8.0, 60 * part), 20)), Color("22d3ee") if part >= 1.0 else Color("1b7f95"), 5)
	_text(Vector2(cx + 162, y + 61), str(int(_speed)), 36, K.PAINT, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(Vector2(cx + 50, y + 58), tr("КМ/Ч"), 13, K.DUST)
	# -- buttons --
	_buttons(me)
	_wheel_draw(h)
	if _caps:
		for id in CAPS:
			if btns.has(id):
				_cap(btns[id]["c"] + Vector2(0, btns[id]["r"]), tr(CAPS[id]))
	_warn(cx, h)
	_words(cx, h)
	_feed_draw(cx)
	if _note_t > 0.0:
		_text(Vector2(cx, h - 104), _note, 24, Color(K.PAINT, minf(1.0, _note_t * 2.0)), HORIZONTAL_ALIGNMENT_CENTER, 8)
	_dots()
	if _em_open:
		for q in PHRASES.size():
			var r := _phrase_rect(q)
			_box(r, K.BLUE, 10, 2, K.PAINT)
			_text(r.position + Vector2(14, 31), tr(PHRASES[q]), 22, K.PAINT)


func _dots() -> void:
	for id in ["exit", "talk"]:
		if btns.has(id):
			draw_circle(btns[id]["c"], btns[id]["r"], Color(K.INK, 0.6))
			_pic("ui_close" if id == "exit" else "ui_chat", btns[id]["c"], 30, Color(K.PAINT, 0.9))


func _phrase_rect(q: int) -> Rect2:
	return Rect2(_pad + 60 + (q % 2) * 170, 74 + (q / 2) * 54, 160, 46)


func _buttons(me) -> void:
	var emp: bool = me.tm[T.EMP] > 0.0
	_disc("drift", K.BLUE, "ui_drift")
	if me.drift and me.dch > 0.1:
		var b: Dictionary = btns["drift"]
		var c := Color("ff7a1a") if me.dch > 1.7 else (Color("22d3ee") if me.dch > 0.8 else K.PAINT)
		draw_arc(b["c"], b["r"] + 7.0, -PI * 0.5, -PI * 0.5 + TAU * minf(1.0, me.dch / 1.7), 40, c, 7.0, true)
	_disc("nitro", Color("0f8f9f"), "ui_nitro", me.nitro >= 1.0 and not emp)
	if btns.has("brake"):
		_disc("brake", K.ASPHALT, "ui_brake")
	if me.slot_a > 0:
		var g: Dictionary = Gear.PICKUPS[me.slot_a]
		_disc("fire", K.PAINT, "w_" + g["key"], not emp, 1.0, "item", Color.WHITE)
		var b: Dictionary = btns["fire"]
		draw_arc(b["c"], b["r"] - 5.0, 0, TAU, 48, Color(g["color"]), 4.0, true)
	else:
		_disc("fire", K.ASPHALT, "ui_power", false)
	if me.slot_b > 0:
		var p: Vector2 = btns["fire"]["c"] + Vector2(-62, -46)
		draw_circle(p, 29, Color(K.PAINT, 0.92), true, -1.0, true)
		_pic("w_" + str(Gear.PICKUPS[me.slot_b]["key"]), p, 42, Color.WHITE, "item")
	for i in me.ab.size():
		var id := "ab%d" % (i + 1)
		if not btns.has(id):
			continue
		var a: Dictionary = me.ab[i]
		var left: float = me.tm[T.CD1 + i]
		var full: float = a["cd"] * me.cdk
		var c: Color = Color("7b4fd0") if i == 0 else Color("b0461e")
		_disc(id, c, "ab_" + str(Abil.ALL[a["id"]]["icon"]), left <= 0.0 and not emp, 1.0 - clampf(left / full, 0.0, 1.0))
		if left > 0.0:
			_text(btns[id]["c"] + Vector2(0, 13), str(int(ceil(left))), 36, K.PAINT, HORIZONTAL_ALIGNMENT_CENTER, 8)


func _wheel_draw(h: float) -> void:
	if btns.has("left"):
		_disc("left", K.ASPHALT, "ui_arrow_left")
		_disc("right", K.ASPHALT, "ui_arrow_right")
		return
	var on: bool = "wheel" in _touch.values()
	var p := _wheel if on else Vector2(_pad + 190, h - 118)
	var a := 0.75 if on else clampf(_hint * 0.7, 0.34, 0.6)
	_box(Rect2(p - Vector2(118, 34), Vector2(236, 68)), Color(K.INK, 0.2 + a * 0.4), 34, 2, Color(1, 1, 1, a * 0.6))
	_pic("ui_arrow_left", p - Vector2(88, 0), 34, Color(1, 1, 1, a))
	_pic("ui_arrow_right", p + Vector2(88, 0), 34, Color(1, 1, 1, a))
	draw_circle(p + Vector2(_pull * 84.0, 0), 33, Color(K.INK, 0.3), true, -1.0, true)
	draw_circle(p + Vector2(_pull * 84.0, 0), 30, Color(K.PAINT, 0.45 + a * 0.5), true, -1.0, true)
	if _caps:
		_cap(p + Vector2(-88, -44), CAPS["left"])
		_cap(p + Vector2(88, -44), CAPS["right"])
	elif _hint > 0.6 and not on:
		_text(p - Vector2(0, 52), tr("ВЕДИТЕ ПАЛЕЦ ВЛЕВО И ВПРАВО"), 17, Color(K.PAINT, a * 1.3), HORIZONTAL_ALIGNMENT_CENTER, 6)


## A key of the keyboard: white, with a dark edge.
func _cap(c: Vector2, s: String) -> void:
	var wd := maxf(26.0, K.plate().get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 14.0)
	_box(Rect2(c - Vector2(wd * 0.5, 12), Vector2(wd, 24)), Color(K.PAINT, 0.92), 6, 2, K.INK)
	_text(c + Vector2(0, 5), s, 15, K.INK, HORIZONTAL_ALIGNMENT_CENTER)


func _warn(cx: float, h: float) -> void:
	var g: float = race.threat()
	if g > 90.0:
		return
	var k := 0.5 + 0.5 * sin(Time.get_ticks_msec() * (0.012 if g > 40.0 else 0.024))
	var p := Vector2(cx, h - 150)
	var t := PackedVector2Array([p + Vector2(0, -34), p + Vector2(38, 30), p + Vector2(-38, 30)])
	draw_colored_polygon(t, Color(K.RED, 0.75 + 0.25 * k))
	t.append(t[0])
	draw_polyline(t, K.PAINT, 4.0, true)
	_pic("w_rocket", p + Vector2(0, 8), 34, Color.WHITE, "item")
	_text(p + Vector2(46, 24), tr("%d М") % int(g), 24, K.PAINT, HORIZONTAL_ALIGNMENT_LEFT, 8)


func _words(cx: float, h: float) -> void:
	var t: float = race.sim.time
	if t < 0.0 and t > -3.0:
		var n := int(ceil(-t))
		var k := 1.0 - (n + t)
		_zoom(Vector2(cx, h * 0.42), str(n), 120, 1.42 - 0.42 * k, Color(K.PAINT, 1.0 - k * 0.4), HORIZONTAL_ALIGNMENT_CENTER, 20)
		if n == 1 and t > -0.5:
			_text(Vector2(cx, h * 0.42 + 54), tr("НИТРО!"), 34, Color("22d3ee"), HORIZONTAL_ALIGNMENT_CENTER, 12)
	elif t >= 0.0 and t < 0.9:
		_zoom(Vector2(cx, h * 0.42), tr("ВПЕРЁД!"), 120, 0.92 + t * 0.33, Color(Color("35e07a"), 1.0 - maxf(0.0, t - 0.5) * 2.4), HORIZONTAL_ALIGNMENT_CENTER, 20)
	for i in _says.size():
		var x: Array = _says[_says.size() - 1 - i]
		var a := minf(1.0, (1.7 - x[2]) * 3.0)
		var pop := 1.0 + maxf(0.0, 0.18 - x[2]) * 2.2
		# Under the big word at the start, over the road later.
		_zoom(Vector2(cx, (h * 0.42 + 66 if t < 0.95 else h * 0.27) + i * 56), x[0], 48, pop, Color(x[1], a), HORIZONTAL_ALIGNMENT_CENTER, 14)


func _feed_draw(cx: float) -> void:
	var y := 30.0
	var f := K.body(650)
	for x in _feed:
		var a := minf(1.0, (4.5 - x[4]) * 2.0)
		var wa := f.get_string_size(x[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		var wb := f.get_string_size(x[2], HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		var full := wa + wb + 58.0
		_box(Rect2(cx - full * 0.5 - 10, y - 20, full + 20, 30), Color(K.RED if x[3] else K.INK, (0.8 if x[3] else 0.6) * a), 8)
		draw_string(f, Vector2(cx - full * 0.5, y + 1), x[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(K.PAINT, a))
		var it: bool = str(x[1]).begins_with("w_")
		_pic(x[1], Vector2(cx - full * 0.5 + wa + 29, y - 5), 26, Color(Color.WHITE, a), "item" if it else "ui")
		draw_string(f, Vector2(cx - full * 0.5 + wa + 58, y + 1), x[2], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(K.PAINT, a))
		y += 35.0


## Everybody in order of places.
func _order(L: float) -> void:
	var f := K.body(600)
	var list: Array = race.sim.cars.duplicate()
	list.sort_custom(func(a, b): return a.place < b.place)
	var y := 240.0
	for c in list:
		var mine: bool = c == race.me
		_box(Rect2(L, y - 18, 168, 25), Color(K.YELLOW if mine else K.INK, 0.9 if mine else 0.5), 6)
		var ink := K.INK if mine else K.PAINT
		_text(Vector2(L + 8, y + 1), str(c.place), 17, ink)
		var s: String = c.nick
		draw_string(f, Vector2(L + 26, y), s, HORIZONTAL_ALIGNMENT_LEFT, 112, 16, ink)
		if c.bot:
			_pic("ui_bot", Vector2(L + 154, y - 6), 16, Color(ink, 0.6))
		if c.tm[T.WRECK] > 0.0:
			_pic("ui_skull", Vector2(L + 136, y - 6), 18, K.RED)
		y += 28.0


func _mini(o: Vector2) -> void:
	var box := _map_box.size * _map_k
	var at := o + Vector2(150 - box.x, 0)
	var pts := PackedVector2Array()
	for p in _map:
		pts.append(at + (p - _map_box.position) * _map_k)
	draw_polyline(pts, Color(K.INK, 0.75), 9.0, true)
	draw_polyline(pts, Color(K.PAINT, 0.9), 4.0, true)
	var tr = race.sim.track
	var a: Vector3 = tr.pos[0]
	var q := at + (Vector2(a.x, a.z) - _map_box.position) * _map_k
	draw_line(q - Vector2(7, 0), q + Vector2(7, 0), K.RED, 4.0)
	for i in race.vis.size():
		var x: Dictionary = race.vis[i]
		var p := at + (Vector2(x["pos"].x, x["pos"].z) - _map_box.position) * _map_k
		if x["c"] == race.me:
			continue
		draw_circle(p, 5.5, K.INK)
		draw_circle(p, 4.0, race.Models.paints(x["c"].model, x["c"].paint)[0].lightened(0.1))
	var m: Dictionary = race.vis[race.my]
	var mp := at + (Vector2(m["pos"].x, m["pos"].z) - _map_box.position) * _map_k
	draw_circle(mp, 8.0, K.INK)
	draw_circle(mp, 6.0, K.YELLOW)


## Names and damage over the other cars.
func _tags() -> void:
	var cam: Camera3D = race.cam
	var f := K.body(650)
	for i in race.vis.size():
		var x: Dictionary = race.vis[i]
		var c = x["c"]
		if c == race.me or not x["view"].visible or race.sim.time < -1.0:
			continue
		var p3: Vector3 = x["pos"] + Vector3(0, x["view"].size.y + 0.7, 0)
		var far := cam.position.distance_to(p3)
		if far > 75.0 or cam.is_position_behind(p3):
			continue
		if c.tm[T.GHOST] > 0.0:
			continue
		var p := cam.unproject_position(p3)
		p = get_global_transform_with_canvas().affine_inverse() * p
		var a := clampf((75.0 - far) / 25.0, 0.0, 1.0) * 0.95
		var px := int(clampf(130.0 / far, 6.0, 10.0)) * 2
		var wd := f.get_string_size(c.nick, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		draw_string_outline(f, p - Vector2(wd * 0.5, 8), c.nick, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 6, Color(0, 0, 0, 0.7 * a))
		draw_string(f, p - Vector2(wd * 0.5, 8), c.nick, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(K.PAINT, a))
		var bw := clampf(900.0 / far, 34.0, 74.0)
		var k := clampf(c.hp / c.hpmax, 0.0, 1.0)
		draw_rect(Rect2(p.x - bw * 0.5 - 1, p.y - 3, bw + 2, 7), Color(0, 0, 0, 0.6 * a))
		draw_rect(Rect2(p.x - bw * 0.5, p.y - 2, bw * k, 5), Color(K.GREEN if k > 0.5 else (K.YELLOW if k > 0.25 else K.RED), a))
		for q in _dealt:
			if q[0] == i:
				_text(p + Vector2(0, -26 - q[2] * 34.0), "-%d" % int(q[1]), 26, Color(Color("ffd23a"), 1.1 - q[2]), HORIZONTAL_ALIGNMENT_CENTER, 8)
		for q in _em:
			if q[0] == i:
				var wq := f.get_string_size(q[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
				_box(Rect2(p.x - wq * 0.5 - 12, p.y - 62, wq + 24, 32), K.PAINT, 10)
				draw_string(f, Vector2(p.x - wq * 0.5, p.y - 40), q[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 20, K.INK)
	for q in _em:
		if q[0] == race.my:
			_text(Vector2(size.x * 0.5, size.y - 130), q[1], 24, K.PAINT, HORIZONTAL_ALIGNMENT_CENTER, 8)


func _finish_plate() -> void:
	var cx := size.x * 0.5
	_text(Vector2(cx, 120), tr("ФИНИШ"), 64, K.PAINT, HORIZONTAL_ALIGNMENT_CENTER, 16)
	_text(Vector2(cx, 210), tr("%d МЕСТО" % int(_fin.get("place", race.me.place))), 82, K.YELLOW, HORIZONTAL_ALIGNMENT_CENTER, 18)
	_text(Vector2(cx, 254), K.time(float(_fin.get("time", 0.0))), 30, K.DUST, HORIZONTAL_ALIGNMENT_CENTER, 10)
	_text(Vector2(cx, size.y - 40), tr("ЖДЁМ ОСТАЛЬНЫХ"), 24, Color(K.PAINT, 0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.004)), HORIZONTAL_ALIGNMENT_CENTER, 8)
	_order(_pad + 22.0)
