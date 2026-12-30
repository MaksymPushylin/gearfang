## Quests of the day with the activity chests, the first steps, the calendar.
extends "res://scripts/ui/screen.gd"

const Quests := preload("res://scripts/data/quests.gd")
const Hub := preload("res://scripts/ui/hub_screen.gd")

const TABS := ["Сегодня", "Первые шаги", "Подарок дня"]

var tab := 0
var _tabs: HBoxContainer
var _left: Label
var _box: VBoxContainer
var _chests: Control


func build() -> void:
	curtain()
	top("КВЕСТЫ", ["nuts", "volts", "key_port"])
	tab = int(args.get("tab", 0))
	if tab == 0 and int(p["cal"]["day"]) != Clock.day(app.net.now()):
		tab = 2
	var r := K.row(10)
	_tabs = K.row(6)
	r.add_child(_tabs)
	r.add_child(K.fill(K.gap()))
	_left = K.text("", 18, K.DUST)
	r.add_child(_left)
	page.add_child(r)
	_chests = K.col(0)
	page.add_child(_chests)
	_box = K.col(8)
	var s := K.scroll(_box)
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page.add_child(s)
	refresh(["*"])


func refresh(_k: Array) -> void:
	if p.is_empty():
		return
	_show_wallet()
	K.clear(_tabs)
	_tabs.add_child(K.tabs(TABS, tab, func(i: int):
		tab = i
		app.audio.play("tab")
		refresh(["*"])))
	var now: int = app.net.now()
	_left.text = "Новые через %s" % Clock.text(Clock.day_left(now)) if tab == 0 else ""
	K.clear(_box)
	K.clear(_chests)
	match tab:
		0: _today()
		1: _steps()
		2: _calendar()


func _today() -> void:
	var q: Dictionary = p["quests"]
	_chest_line(q)
	for id in q["list"]:
		var d: Dictionary = Quests.POOL[id]
		var n := mini(int(q["n"].get(id, 0)), int(d["need"]))
		var done := n >= int(d["need"])
		var got: bool = id in q["got"]
		var r := K.row(14)
		var t := K.col(5)
		t.custom_minimum_size.x = 430
		t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		t.add_child(K.text(d["text"], 20, K.DUST if got else K.PAINT, 600))
		var b := K.row(10)
		b.add_child(K.fill(K.bar(float(n) / float(d["need"]), K.GREEN, 10)))
		var c := K.head("%s/%s" % [K.num(n), K.num(d["need"])], 17, K.DUST)
		c.custom_minimum_size.x = 100
		b.add_child(c)
		t.add_child(b)
		r.add_child(K.fill(t))
		for k in d["give"]:
			r.add_child(K.tile(k, d["give"][k], 40))
		var pts := K.panel(K.flat(Color(K.YELLOW, 0.16), 10, 6))
		pts.custom_minimum_size.x = 62
		var pv := K.col(0, BoxContainer.ALIGNMENT_CENTER)
		pv.add_child(K.center(K.icon("ui_bolt", 28, K.YELLOW)))
		pv.add_child(K.center(K.head("+%d" % Quests.POINTS, 16, K.YELLOW)))
		pts.add_child(pv)
		r.add_child(pts)
		var go: Button
		if got:
			go = K.button("Получено", "dark", Callable(), 19)
			go.disabled = true
		elif done:
			go = K.button("Забрать", "green", func(): _claim("quest", {"id": id}), 21)
		else:
			go = K.button("Перейти", "blue", func(): _go(d), 19)
		go.custom_minimum_size.x = 140
		go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(go)
		var pn := K.panel(K.flat(Color(K.ASPHALT2, 0.55 if got else 0.95), 12, 10))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(r)
		_box.add_child(pn)


## Line of activity with five chests on it.
func _chest_line(q: Dictionary) -> void:
	var h := Control.new()
	h.custom_minimum_size.y = 96
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var line := K.bar(int(q["pts"]) / 120.0, K.YELLOW, 14)
	line.set_anchors_preset(Control.PRESET_HCENTER_WIDE)
	line.anchor_left = 0.0
	line.anchor_right = 1.0
	line.offset_top = 6
	line.offset_bottom = 20
	line.offset_left = 74
	h.add_child(line)
	var pt := K.row(2)
	pt.position = Vector2(0, 28)
	pt.add_child(K.icon("ui_bolt", 34, K.YELLOW))
	pt.add_child(K.head(str(int(q["pts"])), 28, K.YELLOW))
	h.add_child(pt)
	for i in Quests.CHESTS.size():
		var c: Dictionary = Quests.CHESTS[i]
		var got: bool = i in q["chests"]
		var ready_: bool = int(q["pts"]) >= int(c["at"]) and not got
		var v := K.col(0, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(K.item("chest_%d" % (i + 1), 54))
		var l := K.head(str(c["at"]), 16, K.DUST)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
		var b := K.card(v, func():
			if ready_:
				_claim("chest", {"i": i})
			else:
				app.window("НАГРАДА ЗА %d" % int(c["at"]), K.rewards(c["give"], 72, 12)), K.GREEN if ready_ else K.ASPHALT2, K.PAINT if ready_ else Color(1, 1, 1, 0.1), 5, 12)
		b.modulate.a = 0.45 if got else 1.0
		b.anchor_left = (int(c["at"]) / 120.0)
		b.anchor_right = b.anchor_left
		b.offset_left = 74.0 * (1.0 - b.anchor_left) - 34
		b.offset_right = b.offset_left + 68
		b.offset_top = 4
		h.add_child(b)
	_chests.add_child(h)


func _go(d: Dictionary) -> void:
	match d["key"]:
		"open": app.go("boxes")
		"lvl": app.go("garage")
		"part": app.go("parts")
		_: app.search()


func _claim(op: String, a := {}) -> void:
	var r: Dictionary = await app.act(op, a)
	if r.has("got"):
		app.rewards(r["got"])


func _steps() -> void:
	var now := int(p["chain"]["i"])
	for i in Quests.CHAIN.size():
		var s: Dictionary = Quests.CHAIN[i]
		var n := mini(Quests.chain_value(p), int(s["need"])) if i == now else (int(s["need"]) if i < now else 0)
		var done := n >= int(s["need"])
		var r := K.row(14)
		var num := K.panel(K.flat(K.GREEN if i < now else (K.YELLOW if i == now else K.ASPHALT), 21, 0))
		num.custom_minimum_size = Vector2(42, 42)
		num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		num.add_child(K.center(K.icon("ui_check", 26) if i < now else K.head(str(i + 1), 21, K.INK if i == now else K.DUST)))
		r.add_child(num)
		var t := K.para(s["text"], 20, K.PAINT if i <= now else K.DUST)
		t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(K.fill(t))
		for k in s["give"]:
			r.add_child(K.tile(k, s["give"][k], 38))
		if i == now:
			var b := K.button("Забрать" if done else "Перейти", "green" if done else "blue", func():
				if done:
					_claim("chain")
				else:
					_goto(s["go"]), 20)
			b.custom_minimum_size.x = 140
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			r.add_child(b)
		else:
			r.add_child(K.gap(140))
		var pn := K.panel(K.flat(Color(K.ASPHALT2, 0.95 if i == now else 0.5), 12, 9))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(r)
		_box.add_child(pn)


func _goto(where: String) -> void:
	match where:
		"race", "rating": app.search()
		"containers": app.go("boxes")
		"alliance": app.go("ally")
		_: app.go(where)


func _calendar() -> void:
	var today := Clock.day(app.net.now())
	var i := int(p["cal"]["i"])
	var taken: bool = int(p["cal"]["day"]) == today
	_box.add_child(K.para("Подарок за каждый день, когда вы заходите в игру. Пропуск ничего не сбрасывает.", 19, K.DUST))
	var g := K.row(10)
	var at := (i - 1 if taken else i) % Quests.CALENDAR.size()
	for d in Quests.CALENDAR.size():
		var give: Dictionary = Quests.CALENDAR[d]
		var got := d < at or (d == at and taken)
		var v := K.col(6, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(K.center(K.head("ДЕНЬ %d" % (d + 1), 19, K.YELLOW if d == at and not taken else K.DUST)))
		for k in give:
			v.add_child(K.center(K.item(k, 78)))
			v.add_child(K.center(K.head(K.num(give[k]), 22)))
		v.add_child(K.fill(K.gap(), false, true))
		if got:
			v.add_child(K.center(K.icon("ui_check", 34, Color("8dffb0"))))
		var b := K.card(v, func():
			if d == at and not taken:
				_claim("calendar"), K.GREEN.darkened(0.35) if d == at and not taken else Color(K.ASPHALT2, 0.5 if got else 0.95), K.PAINT if d == at and not taken else Color(1, 1, 1, 0.08), 10, 14)
		b.custom_minimum_size.y = 392
		K.fill(b)
		g.add_child(b)
	_box.add_child(g)
	var c := K.button("Забрать подарок" if not taken else "Следующий через %s" % Clock.text(Clock.day_left(app.net.now())), "green" if not taken else "dark", func(): _claim("calendar"), 24)
	c.disabled = taken
	_box.add_child(K.center(c))
