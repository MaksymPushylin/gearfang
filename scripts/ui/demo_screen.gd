## The demo in a browser: any car, any track, a race against bots. There is no
## server and no account here; what the whole game has is told after the race.
extends "res://scripts/ui/screen.gd"

const Tracks := preload("res://scripts/data/tracks.gd")
const Settings := preload("res://scripts/ui/settings_popup.gd")

## The choice stays between the races.
static var car := "kraken"
static var track := "port"

var _info: VBoxContainer
var _road: VBoxContainer
var _list: GridContainer


func build() -> void:
	app.garage.shot("demo")
	shades()
	turntable()
	var t := K.row(14)
	t.custom_minimum_size.y = 62
	var logo := K.icon("logo", 60)
	logo.custom_minimum_size = Vector2(240, 60)
	t.add_child(logo)
	var tip := K.para("Demo: a race against five bots. The car accelerates by itself: steer, pick up items on the road and shoot.", 17, K.PAINT, 460)
	tip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.add_child(tip)
	t.add_child(K.fill(K.gap()))
	var code := K.button("Code on GitHub", "dark", app.source, 18, "ui_link")
	code.custom_minimum_size.x = 200
	t.add_child(code)
	t.add_child(K.tool("ui_settings", func(): Settings.new().open(app), 50))
	page.add_child(t)
	var mid := K.row(16)
	K.fill(mid, true, true)
	page.add_child(mid)
	mid.add_child(K.fill(K.gap()))
	var right := K.col(8, BoxContainer.ALIGNMENT_END)
	right.custom_minimum_size.x = 500
	mid.add_child(right)
	_info = K.col(5)
	_road = K.col(5)
	for box in [_info, _road]:
		var pn := K.panel(K.flat(Color(K.ASPHALT, 0.9), 14, 14))
		pn.add_child(box)
		right.add_child(pn)
	var go := K.button("RACE", "green", func(): app.train(track, car), 42, "ui_flag")
	go.custom_minimum_size.y = 72
	right.add_child(go)
	_list = K.grid(8, 8)
	page.add_child(_list)
	_choose(car)
	_drive(track)


func _choose(id: String) -> void:
	car = id
	app.garage.show_car(id)
	K.clear(_list)
	# The best cars come first.
	for i in range(Cars.ORDER.size() - 1, -1, -1):
		_list.add_child(_card(Cars.ORDER[i]))
	K.clear(_info)
	var d: Dictionary = Cars.CARS[id]
	var head := K.row(12)
	head.add_child(K.fill(K.head(tr(d["name"]).to_upper(), 42)))
	for q in [[Cars.RARITY_NAMES[d["rarity"]], Cars.color(id), K.INK if d["rarity"] == "legendary" else K.PAINT], [tr(Cars.CLASS_NAMES[d["cls"]], "class"), K.ASPHALT2, K.PAINT]]:
		var g := K.tag(q[0], q[1], 16, q[2])
		g.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		head.add_child(g)
	_info.add_child(head)
	_info.add_child(K.para(d["lore"], 18, K.PAINT, 460))
	for ab in d["ab"]:
		var r := K.row(10)
		r.add_child(K.icon("ab_" + str(Abil.ALL[ab]["icon"]), 34, K.YELLOW))
		r.add_child(K.fill(K.para("%s. %s" % [tr(Abil.ALL[ab]["name"]), Abil.text(ab, 1)], 17, K.DUST, 410)))
		_info.add_child(r)


func _card(id: String) -> Control:
	var c := Cars.color(id)
	var v := K.col(0)
	v.add_child(K.center(K.thumb(id, 76)))
	var l := K.head(Cars.CARS[id]["name"], 15)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	return K.fill(K.card(v, func(): _choose(id), c.darkened(0.62).lerp(K.ASPHALT, 0.35), K.YELLOW if id == car else Color(c, 0.75), 4, 10))


func _drive(id: String) -> void:
	track = id
	K.clear(_road)
	var names := Tracks.ORDER.map(func(t): return Tracks.TRACKS[t]["name"])
	var tabs := K.tabs(names, Tracks.ORDER.find(id), func(i): _drive(Tracks.ORDER[i]), 18)
	for b in tabs.get_children():
		K.fill(b)
	_road.add_child(tabs)
	_road.add_child(K.para(Tracks.TRACKS[id]["desc"], 16, K.PAINT, 460))


func refresh(_k: Array) -> void:
	pass
