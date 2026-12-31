## Base of a screen: the strip on top with "back", the title and the wallet,
## the safe area around the notch, and a place for the content.
extends Control

const K := preload("res://scripts/ui/kit.gd")
const Items := preload("res://scripts/data/items.gd")
const Cars := preload("res://scripts/data/cars.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Garage := preload("res://scripts/rules/garage.gd")
const Clock := preload("res://scripts/rules/clock.gd")

var app
var args := {}
var frame: MarginContainer         # inside the safe area
var page: VBoxContainer            # strip on top, body under it
var body: Control
var wallet: HBoxContainer
var _keys: Array = []
var _was := {}

var p: Dictionary:
	get: return app.net.profile


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame = MarginContainer.new()
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var side := 22 + int(notch())
	for m in [["left", side], ["right", side], ["top", 14], ["bottom", 14]]:
		frame.add_theme_constant_override("margin_" + m[0], m[1])
	add_child(frame)
	page = K.col(12)
	frame.add_child(page)
	build()


func notch() -> float:
	var win := DisplayServer.window_get_size()
	if not OS.has_feature("mobile") or win.x <= 0:
		return 0.0
	var safe := DisplayServer.get_display_safe_area()
	return maxf(safe.position.x, win.x - safe.end.x) * get_viewport_rect().size.x / win.x


## Screens fill themselves here.
func build() -> void:
	pass


func refresh(_k: Array) -> void:
	_show_wallet()


## Darker edges over the 3D garage, so that the words on them can be read.
func shades() -> void:
	for q in [[Vector2(0, 0), Vector2(0, 0.22), 0.75], [Vector2(0, 1), Vector2(0, 0.62), 0.85]]:
		var s := TextureRect.new()
		var g := GradientTexture2D.new()
		g.gradient = Gradient.new()
		g.gradient.colors = PackedColorArray([Color(0.04, 0.05, 0.07, q[2]), Color(0.04, 0.05, 0.07, 0.0)])
		g.fill_from = q[0]
		g.fill_to = q[1]
		s.texture = g
		s.set_anchors_preset(Control.PRESET_FULL_RECT)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(s)
		move_child(s, 0)


## A finger on the car turns it.
func turntable() -> void:
	var area := Control.new()
	area.set_anchors_preset(Control.PRESET_FULL_RECT)
	area.mouse_filter = Control.MOUSE_FILTER_STOP
	area.gui_input.connect(func(e: InputEvent):
		if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT and app.garage != null:
			app.garage.drag(e.relative.x))
	add_child(area)
	move_child(area, 0)


## Night asphalt behind the screens that do not show the garage.
func curtain() -> void:
	var r := ColorRect.new()
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/back.gdshader")
	r.material = m
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_STOP
	r.resized.connect(func(): m.set_shader_parameter("aspect", r.size.x / maxf(1.0, r.size.y)))
	add_child(r)
	move_child(r, 0)


func top(title: String, keys: Array) -> HBoxContainer:
	var r := K.row(12)
	r.custom_minimum_size.y = 56
	r.add_child(K.tool("ui_back", app.back, 54))
	var t := K.head(title, 34)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	r.add_child(t)
	r.add_child(K.fill(K.gap()))
	_keys = keys
	wallet = K.row(8)
	r.add_child(wallet)
	page.add_child(r)
	_show_wallet()
	return r


func _show_wallet() -> void:
	if wallet == null:
		return
	K.clear(wallet)
	for k in _keys:
		wallet.add_child(chip(k))


## Amount of a currency; a tap tells what it is for.
func chip(key: String) -> Control:
	var n := int(p.get("wallet", {}).get(key, 0))
	var r := K.row(6)
	r.add_child(K.item(key, 32))
	var l := K.head(K.num(n), 21)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	r.add_child(l)
	var b := K.card(r, func(): about(key), Color(K.INK, 0.78), Color.TRANSPARENT, 7, 10)
	b.custom_minimum_size.y = 46
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if _was.has(key) and _was[key] != n:
		l.modulate = Color("8dffb0") if n > int(_was[key]) else Color("ffb0a0")
		create_tween().tween_property(l, "modulate", Color.WHITE, 0.7)
	_was[key] = n
	return b


func about(key: String) -> void:
	var i := Items.info(key)
	var v := K.row(18)
	v.add_child(K.item(key, 96))
	var c := K.col(6)
	c.add_child(K.para(i["desc"], 21, K.PAINT, 380))
	c.add_child(K.text("Сейчас: %s" % K.num(p["wallet"].get(key, 0)), 20, K.DUST))
	v.add_child(c)
	app.window(str(i["name"]).to_upper(), v)


## Square card of a car for lists: picture, level, stars.
func car_card(id: String, cb: Callable, on := false, w := 168.0) -> Button:
	var have: bool = p["cars"].has(id)
	var col := Cars.color(id)
	var v := K.col(2)
	var top_ := K.row(4)
	var nm := K.head(Cars.CARS[id]["name"], 19)
	top_.add_child(K.fill(nm))
	if have and ready_star(id):
		top_.add_child(K.icon("ui_trophy_up", 20, Color("8dffb0")))
	v.add_child(top_)
	var pic := K.thumb(id, w - 20)
	v.add_child(pic)
	if have:
		var c: Dictionary = p["cars"][id]
		var r := K.row(4)
		r.add_child(K.fill(K.stars(int(c["star"]), 1, 15)))
		r.add_child(K.head("УР %d" % int(c["lvl"]), 17, K.DUST))
		v.add_child(r)
	else:
		pic.modulate = Color(0.12, 0.14, 0.18, 0.9)
		v.add_child(K.text("Нет в гараже", 15, Color(K.DUST, 0.7)))
	var b := K.card(v, cb, col.darkened(0.62).lerp(K.ASPHALT, 0.35), K.YELLOW if on else Color(col, 0.75), 9, 12)
	b.custom_minimum_size.x = w
	return b


func ready_star(id: String) -> bool:
	var c: Dictionary = p["cars"][id]
	var cost := Garage.star_cost(id, int(c["star"]))
	return not cost.is_empty() and int(c["dup"]) >= int(cost["copies"]) and int(p["wallet"].get("nuts", 0)) >= int(cost["nuts"])


## A round red mark on a corner of a button: something waits there.
static func badge(b: Control, on: bool, n := 0) -> void:
	var old := b.get_node_or_null("badge")
	if old != null:
		old.free()
	if not on:
		return
	var d := K.panel(K.flat(K.RED, 11, 0, 2, K.PAINT))
	d.name = "badge"
	d.custom_minimum_size = Vector2(22, 22)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	d.position = Vector2(-17, -5)
	if n > 0:
		var l := K.head(str(n), 14)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		d.add_child(l)
	b.add_child(d)


static func empty(s: String) -> Control:
	var l := K.para(s, 21, K.DUST, 420)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var c := K.center(l)
	K.fill(c, true, true)
	return c
