## Main screen: the current car in the garage, the big "race" sign, what waits
## for the player and the ways to everything else.
extends "res://scripts/ui/screen.gd"

const Quests := preload("res://scripts/data/quests.gd")
const Leagues := preload("res://scripts/data/leagues.gd")
const Boxes := preload("res://scripts/data/containers.gd")
const Ally := preload("res://scripts/data/alliance.gd")
const Settings := preload("res://scripts/ui/settings_popup.gd")
const Mail := preload("res://scripts/ui/mail_popup.gd")
const Player := preload("res://scripts/ui/player_popup.gd")

const NAV := [["garage", "ui_garage", "Гараж"], ["parts", "ui_parts", "Детали"], ["boxes", "ui_container", "Контейнеры"], ["ally", "ui_alliance", "Альянс"],
	["quests", "ui_quests", "Квесты"], ["top", "ui_rating", "Рейтинг"], ["shop", "ui_shop", "Магазин"]]

var _plate: HBoxContainer
var _car: VBoxContainer
var _step: Control
var _boost: HBoxContainer
var _nav := {}
var _mail: Button
var _drag := false


func build() -> void:
	app.garage.shot("hub")
	_shades()
	# A finger on the car turns it.
	var area := Control.new()
	area.set_anchors_preset(Control.PRESET_FULL_RECT)
	area.mouse_filter = Control.MOUSE_FILTER_STOP
	area.gui_input.connect(_turn)
	add_child(area)
	move_child(area, 1)
	var t := K.row(12)
	t.custom_minimum_size.y = 58
	_plate = K.row(12)
	t.add_child(_plate)
	t.add_child(K.fill(K.gap()))
	_keys = ["nuts", "octane", "volts"]
	wallet = K.row(8)
	t.add_child(wallet)
	_mail = K.tool("ui_mail", func(): Mail.new().open(app), 50)
	t.add_child(_mail)
	t.add_child(K.tool("ui_settings", func(): Settings.new().open(app), 50))
	page.add_child(t)
	var mid := K.row(16)
	K.fill(mid, true, true)
	page.add_child(mid)
	_car = K.col(8, BoxContainer.ALIGNMENT_END)
	_car.custom_minimum_size.x = 372
	mid.add_child(_car)
	mid.add_child(K.fill(K.gap()))
	var right := K.col(12, BoxContainer.ALIGNMENT_END)
	right.custom_minimum_size.x = 372
	mid.add_child(right)
	_step = K.col(0)
	right.add_child(_step)
	right.add_child(K.fill(K.gap(), false, true))
	_boost = K.row(8, BoxContainer.ALIGNMENT_END)
	right.add_child(_boost)
	var go := K.button("ГОНКА", "green", app.search, 46, "ui_flag")
	go.custom_minimum_size = Vector2(372, 96)
	right.add_child(go)
	var two := K.row(10)
	two.add_child(K.fill(K.button("С друзьями", "dark", _friends, 21)))
	two.add_child(K.fill(K.button("Тренировка", "dark", _train, 21)))
	right.add_child(two)
	var nav := K.row(8)
	for n in NAV:
		var v := K.col(0, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(K.center(K.icon(n[1], 34)))
		var l := K.text(n[2], 16, K.PAINT, 600)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
		var b := K.card(v, func(): app.go(n[0]), Color(K.INK, 0.86), Color.TRANSPARENT, 7, 12)
		b.custom_minimum_size.y = 72
		K.fill(b)
		nav.add_child(b)
		_nav[n[0]] = b
	page.add_child(nav)
	refresh(["*"])


func _shades() -> void:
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


func _turn(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		_drag = e.pressed
	elif e is InputEventMouseMotion and _drag and app.garage != null:
		app.garage.drag(e.relative.x)


## What is written on the strip of the plate: the alliance, or the game itself.
func _tag() -> String:
	var s := str(p.get("tag", ""))
	return s if s != "" else "GF"


func refresh(_k: Array) -> void:
	if p.is_empty() or not p.has("car"):
		return
	_show_wallet()
	var id: String = p["car"]
	var c: Dictionary = p["cars"][id]
	if app.garage != null:
		app.garage.show_car(id, c["paint"])
	K.clear(_plate)
	var lg := Leagues.of(int(p["mmr"]))
	var who := K.number_plate(p["nick"], Color(Leagues.ALL[lg]["color"]), 26, _tag())
	_plate.add_child(K.card(who, func(): Player.open(app, p["id"]), Color.TRANSPARENT, Color.TRANSPARENT, 0, 8))
	var rate := K.row(6)
	rate.add_child(K.icon("league_%d" % (lg + 1), 44, Color.WHITE))
	var rv := K.col(-4)
	rv.add_child(K.head(K.num(p["mmr"]), 23))
	rv.add_child(K.text(Leagues.ALL[lg]["name"], 15, K.DUST))
	rate.add_child(rv)
	_plate.add_child(K.card(rate, func(): app.go("top"), Color(K.INK, 0.78), Color.TRANSPARENT, 7, 10))
	badge(_mail, p["mail"].any(func(m): return m["new"] or not m["got"]))
	_show_car(id, c)
	_show_step()
	_show_boost()
	var t: int = app.net.now()
	badge(_nav["boxes"], int(p["rust_at"]) <= t or int(p["wallet"].get("key_port", 0)) > 0)
	badge(_nav["quests"], quests_wait())
	badge(_nav["garage"], p["cars"].keys().any(ready_star))
	badge(_nav["parts"], int(p["wallet"].get("crate1", 0)) + int(p["wallet"].get("crate2", 0)) + int(p["wallet"].get("crate3", 0)) > 0)


func quests_wait() -> bool:
	var q: Dictionary = p["quests"]
	for id in q["list"]:
		if not id in q["got"] and int(q["n"].get(id, 0)) >= int(Quests.POOL[id]["need"]):
			return true
	for i in Quests.CHESTS.size():
		if int(q["pts"]) >= int(Quests.CHESTS[i]["at"]) and not i in q["chests"]:
			return true
	return int(p["cal"]["day"]) != Clock.day(app.net.now())


func _show_car(id: String, c: Dictionary) -> void:
	K.clear(_car)
	var d: Dictionary = Cars.CARS[id]
	var top_ := K.row(8)
	top_.add_child(K.tag(Cars.RARITY_NAMES[d["rarity"]], Cars.color(id), 16, K.PAINT if d["rarity"] != "legendary" else K.INK))
	top_.add_child(K.tag(Cars.CLASS_NAMES[d["cls"]], K.ASPHALT2, 16))
	_car.add_child(top_)
	_car.add_child(K.head(d["name"].to_upper(), 58))
	var r := K.row(10)
	r.add_child(K.stars(int(c["star"]), 1, 26))
	r.add_child(K.head("УР %d/%d" % [int(c["lvl"]), Garage.cap(c)], 22, K.DUST))
	_car.add_child(r)
	var pw := K.row(10)
	pw.add_child(K.icon("ui_power", 30, K.YELLOW))
	pw.add_child(K.head(K.num(Garage.power_of(p, id)), 32, K.YELLOW))
	for i in d["ab"].size():
		var open: bool = int(c["lvl"]) >= Abil.UNLOCK[i]
		var ic := K.icon("ab_" + str(Abil.ALL[d["ab"][i]]["icon"]), 34, K.PAINT if open else Color(1, 1, 1, 0.3))
		pw.add_child(ic)
		if not open:
			pw.add_child(K.text("с %d ур." % Abil.UNLOCK[i], 15, K.DUST))
	_car.add_child(pw)
	var cost := Garage.level_cost(int(c["lvl"]))
	var b: Button
	if int(c["lvl"]) >= Garage.cap(c):
		b = K.button("Нужна звезда", "dark", func(): app.go("garage"), 22)
	else:
		b = K.price("УЛУЧШИТЬ", cost, "yellow", func(): _level(id), 24)
	b.custom_minimum_size.x = 240
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_car.add_child(b)


func _level(id: String) -> void:
	var r: Dictionary = await app.act("level", {"car": id, "n": 1}, "level_up")
	if r.get("opened", []).size() > 0:
		opened(app, r["opened"])


## "New ability" window.
static func opened(a, ids: Array) -> void:
	for ab in ids:
		var v := K.row(18)
		v.add_child(K.icon("ab_" + str(Abil.ALL[ab]["icon"]), 120, K.YELLOW))
		var t := K.col(8)
		t.add_child(K.head(str(Abil.ALL[ab]["name"]).to_upper(), 30, K.YELLOW))
		t.add_child(K.para(Abil.text(ab, 1), 21, K.PAINT, 400))
		t.add_child(K.text("Перезарядка: %s с" % Abil.num(Abil.at(ab, 1)["cd"]), 19, K.DUST))
		v.add_child(t)
		a.window("НОВАЯ СПОСОБНОСТЬ", v, [K.button("Отлично", "green", a.close_popup, 24)], 580)
		a.audio.play("star_up")


func _show_step() -> void:
	K.clear(_step)
	var i := int(p["chain"]["i"])
	if i >= Quests.CHAIN.size():
		return
	var s: Dictionary = Quests.CHAIN[i]
	var n := mini(Quests.chain_value(p), int(s["need"]))
	var done := n >= int(s["need"])
	var v := K.col(8)
	var h := K.row(8)
	h.add_child(K.fill(K.head("ШАГ %d ИЗ %d" % [i + 1, Quests.CHAIN.size()], 18, K.YELLOW)))
	h.add_child(K.head("%d/%d" % [n, int(s["need"])], 18, K.DUST))
	v.add_child(h)
	v.add_child(K.para(s["text"], 20, K.PAINT, 330))
	v.add_child(K.bar(float(n) / float(s["need"]), K.GREEN, 8))
	var r := K.row(10)
	for k in s["give"]:
		r.add_child(K.amount(k, s["give"][k], 30, 19))
	r.add_child(K.fill(K.gap()))
	r.add_child(K.button("Забрать" if done else "Перейти", "green" if done else "blue", _claim_step if done else func(): _goto(s["go"]), 19))
	v.add_child(r)
	var pn := K.panel(K.SignBox.new(Color(K.INK, 0.86), Color(K.YELLOW if done else K.PAINT, 0.5), 14, 2, 4.0, false))
	pn.add_child(v)
	_step.add_child(pn)


func _claim_step() -> void:
	var r: Dictionary = await app.act("chain")
	if r.has("got"):
		app.rewards(r["got"])


func _goto(where: String) -> void:
	match where:
		"race": app.search()
		"containers": app.go("boxes")
		"alliance": app.go("ally")
		"rating": app.search()
		_: app.go(where)


func _show_boost() -> void:
	K.clear(_boost)
	var l := K.text("Усилители", 18, K.DUST)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_boost.add_child(l)
	for i in Gear.BOOSTERS_PER_RACE:
		var id: String = p["boost"][i] if i < p["boost"].size() else ""
		var inner: Control = K.item(id, 44) if id != "" else K.icon("ui_plus", 44, Color(1, 1, 1, 0.4))
		var b := K.card(inner, _boosters, Color(K.INK, 0.8), Color(1, 1, 1, 0.25), 7, 12)
		_boost.add_child(b)


## Choosing two boosters for the next race; they are spent when it starts.
func _boosters() -> void:
	var v := K.col(10)
	v.add_child(K.para("До двух на одну гонку. Тратятся на старте рейтинговой гонки.", 18, K.DUST, 700))
	var g := K.grid(2, 10)
	v.add_child(g)
	var fill := func(self_: Callable) -> void:
		K.clear(g)
		for id in Gear.BOOSTER_ORDER:
			var on: bool = id in p["boost"]
			var have := int(p["wallet"].get(id, 0))
			var r := K.row(10)
			r.add_child(K.item(id, 60))
			var t := K.col(2)
			t.custom_minimum_size.x = 205
			t.add_child(K.head("%s  %d" % [Gear.BOOSTERS[id]["name"], have], 19, K.PAINT if have > 0 else K.DUST))
			t.add_child(K.para(Gear.BOOSTERS[id]["desc"], 15, K.DUST, 205))
			r.add_child(K.fill(t))
			var make := K.price("Сделать", Gear.BOOSTERS[id]["cost"], "dark", func():
				await app.act("make", {"id": id, "n": 1}, "upgrade")
				self_.call(self_), 16)
			# All the buttons are of one size and stand in one line.
			make.custom_minimum_size.x = maxf(make.custom_minimum_size.x, 138)
			make.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			r.add_child(make)
			var card := K.card(r, func():
				var l: Array = p["boost"].duplicate()
				if on:
					l.erase(id)
				elif have > 0:
					if l.size() >= Gear.BOOSTERS_PER_RACE:
						l.pop_front()
					l.append(id)
				else:
					app.toast("Сначала сделайте этот усилитель", true)
					return
				await app.act("boost", {"list": l}, "equip")
				self_.call(self_), K.ASPHALT2, K.YELLOW if on else Color(1, 1, 1, 0.08), 9, 12)
			g.add_child(card)
	fill.call(fill)
	app.window("УСИЛИТЕЛИ", v, [], 880)


func _friends() -> void:
	var v := K.col(14)
	v.add_child(K.para("Гонка по коду: рейтинг не меняется, наград нет. До шести игроков, пустые места займут боты.", 20, K.DUST, 520))
	var r := K.row(10)
	var f := K.field("Код комнаты", "", 6)
	f.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
	K.fill(f)
	r.add_child(f)
	r.add_child(K.button("Войти", "blue", func():
		var x: Dictionary = await app.act("lobby_join", {"code": f.text.strip_edges().to_upper()})
		if not x.has("err"):
			app.go("lobby"), 22))
	v.add_child(r)
	app.window("ГОНКА С ДРУЗЬЯМИ", v, [K.button("Создать комнату", "green", func():
		var x: Dictionary = await app.act("lobby_new")
		if not x.has("err"):
			app.go("lobby"), 24)])


func _train() -> void:
	const TR := preload("res://scripts/data/tracks.gd")
	var g := K.grid(2, 12)
	for id in TR.ORDER:
		var v := K.col(4)
		v.add_child(K.head(TR.TRACKS[id]["name"], 24))
		v.add_child(K.para(TR.TRACKS[id]["desc"], 16, K.DUST, 270))
		var b := K.card(v, func(): app.train(id, p["car"]), Color({"port": "24506e", "canyon": "7a4228", "snow": "3a5a7a", "city": "3a2a5e"}[id]), Color(1, 1, 1, 0.3), 14, 14)
		b.custom_minimum_size = Vector2(300, 120)
		g.add_child(b)
	app.window("ТРЕНИРОВКА", g, [], 620)
