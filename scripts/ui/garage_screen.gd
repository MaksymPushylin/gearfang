## Cars: the list, the car on the turntable, level, stars, abilities, paint.
extends "res://scripts/ui/screen.gd"

const Hub := preload("res://scripts/ui/hub_screen.gd")

const TABS := ["Уровень", "Звёзды", "Навыки", "Краска"]

var id := ""
var tab := 0
var _list: GridContainer
var _head: VBoxContainer
var _tabs: VBoxContainer
var _box: VBoxContainer
var _drag := false
var _hold := 0.0
var _holding := false
var _busy := false


func build() -> void:
	id = args.get("car", p["car"])
	tab = int(args.get("tab", 0))
	app.garage.shot("car")
	var area := Control.new()
	area.set_anchors_preset(Control.PRESET_FULL_RECT)
	area.mouse_filter = Control.MOUSE_FILTER_STOP
	area.gui_input.connect(func(e: InputEvent):
		if e is InputEventMouseButton:
			_drag = e.pressed
		elif e is InputEventMouseMotion and _drag and app.garage != null:
			app.garage.drag(e.relative.x))
	add_child(area)
	move_child(area, 0)
	top("ГАРАЖ", ["nuts", "octane", "blueprint", "volts"])
	var r := K.row(14)
	K.fill(r, true, true)
	page.add_child(r)
	_list = K.grid(2, 8)
	var sc := K.scroll(_list)
	sc.custom_minimum_size.x = 338
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	r.add_child(sc)
	_head = K.col(6, BoxContainer.ALIGNMENT_BEGIN)
	K.fill(_head, true, true)
	r.add_child(_head)
	var pn := K.panel(K.flat(Color(K.ASPHALT, 0.94), 16, 14))
	pn.custom_minimum_size.x = 424
	r.add_child(pn)
	var v := K.col(12)
	pn.add_child(v)
	_tabs = K.col(0)
	v.add_child(_tabs)
	_box = K.col(10)
	var s2 := K.scroll(_box)
	s2.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(s2)
	refresh(["*"])


func refresh(_k: Array) -> void:
	if p.is_empty():
		return
	_show_wallet()
	K.clear(_list)
	var have := []
	var rest := []
	for c in Cars.ORDER:
		(have if p["cars"].has(c) else rest).append(c)
	have.sort_custom(func(a, b): return Garage.power_of(p, a) > Garage.power_of(p, b))
	for c in have + rest:
		_list.add_child(car_card(c, func(): _pick(c), c == id, 162))
	if app.garage != null:
		app.garage.show_car(id, p["cars"][id]["paint"] if p["cars"].has(id) else "", false)
	_top_block()
	_panel()


func _pick(c: String) -> void:
	id = c
	app.audio.play("tab")
	if app.garage != null:
		app.garage.show_car(id, p["cars"][id]["paint"] if p["cars"].has(id) else "")
	refresh(["*"])


func _top_block() -> void:
	K.clear(_head)
	var d: Dictionary = Cars.CARS[id]
	var r := K.row(8)
	r.add_child(K.tag(Cars.RARITY_NAMES[d["rarity"]], Cars.color(id), 16, K.PAINT if d["rarity"] != "legendary" else K.INK))
	r.add_child(K.tag(Cars.CLASS_NAMES[d["cls"]], K.ASPHALT2, 16))
	_head.add_child(r)
	_head.add_child(K.head(d["name"].to_upper(), 46))
	if p["cars"].has(id):
		var c: Dictionary = p["cars"][id]
		var q := K.row(10)
		q.add_child(K.stars(int(c["star"]), 1, 24))
		q.add_child(K.icon("ui_power", 26, K.YELLOW))
		q.add_child(K.head(K.num(Garage.power_of(p, id)), 26, K.YELLOW))
		_head.add_child(q)
	_head.add_child(K.fill(K.gap(), false, true))
	var lore := K.para(d["lore"], 17, K.PAINT, 0)
	var lp := K.panel(K.flat(Color(K.INK, 0.62), 10, 10))
	lp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lp.add_child(lore)
	_head.add_child(lp)
	if p["cars"].has(id):
		var on: bool = p["car"] == id
		var b := K.button("На этой машине вы ездите" if on else "Выбрать для гонок", "dark" if on else "green", func(): app.act("drive", {"car": id}, "equip"), 21)
		b.disabled = on
		_head.add_child(b)


func _panel() -> void:
	K.clear(_tabs)
	K.clear(_box)
	if not p["cars"].has(id):
		_missing()
		return
	var t := K.tabs(TABS, tab, func(i: int):
		tab = i
		app.audio.play("tab")
		_panel(), 17)
	_tabs.add_child(t)
	match tab:
		0: _level()
		1: _stars()
		2: _skills()
		3: _paint()


## Five stats: the car itself, what the parts add, what the next step gives.
func _stats(c: Dictionary, next := {}) -> Control:
	var st := Garage.stats(id, c, Garage.parts_of(p, id))
	var nx := Garage.stats(id, next, Garage.parts_of(p, id)) if not next.is_empty() else st
	var v := K.col(5)
	var full := 60.0
	for x in st["total"] + nx["total"]:
		full = maxf(full, x)
	for i in Cars.STATS.size():
		var r := K.row(8)
		r.add_child(K.icon("ui_" + Cars.STATS[i], 24, K.DUST))
		var l := K.text(Cars.STAT_NAMES[Cars.STATS[i]], 18, K.PAINT)
		l.custom_minimum_size.x = 104
		r.add_child(l)
		var st2 := Control.new()
		st2.custom_minimum_size.y = 12
		K.fill(st2)
		st2.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		for q in [[nx["total"][i], Color("8dffb0")], [st["total"][i], K.YELLOW], [st["own"][i], K.PAINT]]:
			var b := ColorRect.new()
			b.color = q[1]
			b.anchor_right = clampf(q[0] / full, 0.0, 1.0)
			b.anchor_bottom = 1.0
			b.mouse_filter = Control.MOUSE_FILTER_IGNORE
			st2.add_child(b)
		r.add_child(st2)
		var add := int(round(nx["total"][i])) - int(round(st["total"][i]))
		var n := K.head(str(int(round(st["total"][i]))), 19)
		n.custom_minimum_size.x = 42
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		r.add_child(n)
		if not next.is_empty():
			var a := K.head("+%d" % add, 17, Color("8dffb0"))
			a.custom_minimum_size.x = 38
			r.add_child(a)
		v.add_child(r)
	return v


func _level() -> void:
	var c: Dictionary = p["cars"][id]
	var lvl := int(c["lvl"])
	var cap := Garage.cap(c)
	var h := K.row(8)
	h.add_child(K.head("УРОВЕНЬ %d" % lvl, 30))
	h.add_child(K.fill(K.gap()))
	h.add_child(K.text("предел %d" % cap, 18, K.DUST))
	_box.add_child(h)
	_box.add_child(K.bar(float(lvl) / cap, K.GREEN, 10))
	var next := c.duplicate()
	next["lvl"] = mini(lvl + 1, cap)
	_box.add_child(_stats(c, next if lvl < cap else {}))
	if lvl >= cap:
		_box.add_child(K.para("Машина дошла до предела для своих звёзд. Следующая звезда поднимет его на 10 уровней.", 18, K.DUST, 380))
		_box.add_child(K.button("К звёздам", "blue", func():
			tab = 1
			_panel(), 22))
		return
	var r := K.row(10)
	var b1 := K.price("+1", Garage.level_cost(lvl), "yellow", func(): _up(1), 24)
	K.fill(b1)
	r.add_child(b1)
	var n := _afford(lvl, cap)
	if n > 1:
		var b2 := K.price("+%d" % n, Garage.levels_cost(lvl, n), "yellow", func(): _up(n), 24)
		K.fill(b2)
		r.add_child(b2)
	_box.add_child(r)
	for i in Cars.CARS[id]["ab"].size():
		if lvl < Abil.UNLOCK[i]:
			var q := K.row(10)
			q.add_child(K.icon("ab_" + str(Abil.ALL[Cars.CARS[id]["ab"][i]]["icon"]), 34, K.YELLOW))
			q.add_child(K.para("На %d уровне откроется способность «%s»" % [Abil.UNLOCK[i], Abil.ALL[Cars.CARS[id]["ab"][i]]["name"]], 17, K.DUST, 330))
			_box.add_child(q)
			break


## How many levels the wallet pays for, ten at most.
func _afford(lvl: int, cap: int) -> int:
	var n := 0
	while n < 10 and lvl + n < cap:
		var cost := Garage.levels_cost(lvl, n + 1)
		if int(p["wallet"].get("nuts", 0)) < cost["nuts"] or int(p["wallet"].get("octane", 0)) < cost["octane"]:
			break
		n += 1
	return n


func _up(n: int) -> void:
	if _busy:
		return
	_busy = true
	var r: Dictionary = await app.act("level", {"car": id, "n": n}, "level_up")
	_busy = false
	if not r.has("err"):
		_joy(Color("8dffb0"))
	if r.get("opened", []).size() > 0:
		Hub.opened(app, r["opened"])


func _joy(c: Color) -> void:
	if app.garage != null and app.garage.car != null:
		app.garage.car.thump(1.6)
		app.garage.car.flash(c, 0.9)


func _stars() -> void:
	var c: Dictionary = p["cars"][id]
	var rar := Cars.rarity(id)
	var cost := Garage.star_cost(id, int(c["star"]))
	_box.add_child(K.center(K.stars(int(c["star"]), 1, 44)))
	if cost.is_empty():
		_box.add_child(K.para("Все шесть звёзд. Лишние копии можно разобрать на материалы.", 18, K.DUST, 380))
	else:
		_box.add_child(K.para("Звезда поднимает предел уровня на 10 и все показатели на 6%. Нужны копии этой машины.", 18, K.DUST, 380))
		var next := c.duplicate()
		next["star"] = int(c["star"]) + 1
		_box.add_child(_stats(c, next))
		var need := int(cost["copies"])
		var own := mini(int(c["dup"]), need)
		var donor := "donor_" + rar
		var have := int(p["wallet"].get(donor, 0))
		var r := K.row(10)
		r.add_child(K.icon("ui_garage", 32, Cars.color(id)))
		r.add_child(K.text("Копии", 19))
		r.add_child(K.fill(K.bar(float(own) / need, Cars.color(id), 12)))
		r.add_child(K.head("%d/%d" % [int(c["dup"]), need], 21))
		_box.add_child(r)
		var spend := need - own
		if spend > 0:
			var q := K.row(10)
			q.add_child(K.item(donor, 34))
			q.add_child(K.fill(K.text(Items.name_of(donor), 18, K.DUST)))
			q.add_child(K.head("%d/%d" % [have, spend], 20, K.PAINT if have >= spend else Color("ff9a8f")))
			_box.add_child(q)
		var pay := {"nuts": cost["nuts"]}
		if spend > 0:
			pay[donor] = spend
		var b := K.price("ПОВЫСИТЬ", pay, "yellow", func():
			if spend > 0 and have >= spend and not await app.confirm("Не хватает копий, поэтому уйдут доноры: %d. Повысить?" % spend, "Повысить", "yellow"):
				return
			var x: Dictionary = await app.act("star", {"car": id}, "star_up")
			if not x.has("err"):
				_joy(Color("ffd23a")), 24)
		b.disabled = spend > have
		_box.add_child(b)
	_box.add_child(HSeparator.new())
	_box.add_child(K.head("РАЗОБРАТЬ КОПИИ", 21, K.DUST))
	var dup := int(c["dup"])
	if dup == 0:
		_box.add_child(K.para("Лишних копий сейчас нет. Копия появится, когда машина выпадет ещё раз.", 17, K.DUST, 380))
		return
	var give := K.row(12)
	for k in Garage.SALVAGE[rar]:
		give.add_child(K.amount(k, Garage.SALVAGE[rar][k], 28, 18))
	give.add_child(K.text("за одну", 16, K.DUST))
	_box.add_child(give)
	var r2 := K.row(10)
	r2.add_child(K.fill(K.button("Одну", "dark", func(): _scrap(1), 20)))
	if dup > 1:
		r2.add_child(K.fill(K.button("Все: %d" % dup, "dark", func(): _scrap(dup), 20)))
	_box.add_child(r2)


func _scrap(n: int) -> void:
	if not await app.confirm("Разобрать копий: %d? Для звёзд они больше не пригодятся." % n, "Разобрать", "red"):
		return
	var r: Dictionary = await app.act("salvage", {"car": id, "n": n}, "dismantle")
	if r.has("got"):
		app.rewards(r["got"], "РАЗОБРАНО")


func _skills() -> void:
	var c: Dictionary = p["cars"][id]
	for i in Cars.CARS[id]["ab"].size():
		var ab: String = Cars.CARS[id]["ab"][i]
		var l := int(c["ab"][i])
		var open: bool = int(c["lvl"]) >= Abil.UNLOCK[i]
		var v := K.col(8)
		var h := K.row(10)
		h.add_child(K.icon("ab_" + str(Abil.ALL[ab]["icon"]), 58, K.YELLOW if open else Color(1, 1, 1, 0.35)))
		var t := K.col(0)
		t.add_child(K.head(Abil.ALL[ab]["name"], 23))
		t.add_child(K.text("Уровень %d из %d" % [l, Abil.MAX_LEVEL] if open else "Откроется на %d уровне машины" % Abil.UNLOCK[i], 16, K.DUST))
		h.add_child(t)
		v.add_child(h)
		v.add_child(K.para(Abil.text(ab, l), 18, K.PAINT, 360))
		var cd := float(Abil.at(ab, l)["cd"]) * (1.0 - float(Garage.stats(id, c, Garage.parts_of(p, id))["cd"]))
		var q := K.row(6)
		q.add_child(K.icon("ui_clock", 22, K.DUST))
		q.add_child(K.text("Перезарядка %s с" % Abil.num(cd), 17, K.DUST))
		v.add_child(q)
		if open:
			var cost := Garage.ability_cost(l)
			if cost.is_empty():
				v.add_child(K.text("Высший уровень", 18, Color("8dffb0"), 600))
			else:
				v.add_child(K.para("Дальше: %s Перезарядка %s с." % [Abil.text(ab, l + 1), Abil.num(Abil.at(ab, l + 1)["cd"])], 16, Color("9fe8b8"), 360))
				v.add_child(K.price("УЛУЧШИТЬ", cost, "yellow", func(): app.act("ability", {"car": id, "i": i}, "upgrade"), 21))
		var pn := K.panel(K.flat(K.ASPHALT2, 12, 12))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(v)
		_box.add_child(pn)
	if Cars.CARS[id]["ab"].size() == 1:
		_box.add_child(K.para("Две способности бывают у эпических и легендарных машин.", 16, K.DUST, 380))


func _paint() -> void:
	var c: Dictionary = p["cars"][id]
	_box.add_child(K.para("Купленный цвет подходит всем машинам.", 17, K.DUST, 380))
	var g := K.grid(4, 8)
	for pt in Cars.PAINTS:
		var col := Color(pt["id"]) if pt["id"] != "" else Color(Cars.CARS[id]["paint"])
		var mine: bool = int(pt["volts"]) == 0 or pt["id"] in p["paints"]
		var v := K.col(2, BoxContainer.ALIGNMENT_CENTER)
		var sw := K.panel(K.flat(col, 8, 0, 2, Color(1, 1, 1, 0.3)))
		sw.custom_minimum_size = Vector2(76, 44)
		sw.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(sw)
		if mine:
			var n := K.text(pt["name"], 14, K.PAINT)
			n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			n.clip_text = true
			v.add_child(n)
		else:
			v.add_child(K.center(K.amount("volts", pt["volts"], 18, 14)))
		var on: bool = c["paint"] == pt["id"]
		g.add_child(K.fill(K.card(v, func():
			if not mine and not await app.confirm("Купить цвет «%s» за %d вольт?" % [pt["name"], int(pt["volts"])], "Купить", "yellow"):
				return
			var r: Dictionary = await app.act("paint", {"car": id, "paint": pt["id"]}, "equip" if mine else "buy")
			if not r.has("err"):
				_joy(Color.WHITE), K.ASPHALT2, K.YELLOW if on else Color(1, 1, 1, 0.06), 7, 10)))
	_box.add_child(K.fill(g))


func _missing() -> void:
	var d: Dictionary = Cars.CARS[id]
	_box.add_child(K.head("ЭТОЙ МАШИНЫ ЕЩЁ НЕТ", 24, K.YELLOW))
	_box.add_child(K.para("Она может выпасть в контейнере." + (" Обычные и редкие есть в ржавом." if d["rarity"] in ["common", "rare"] else (" Эпические чаще всего в портовом: одна в каждом десятке." if d["rarity"] == "epic" else " Легендарные бывают в портовом и именном.")), 18, K.DUST, 380))
	_box.add_child(_stats(Garage.new_car(id)))
	for i in d["ab"].size():
		var ab: String = d["ab"][i]
		var r := K.row(10)
		r.add_child(K.icon("ab_" + str(Abil.ALL[ab]["icon"]), 46, K.YELLOW))
		var t := K.col(2)
		t.add_child(K.head(Abil.ALL[ab]["name"], 20))
		t.add_child(K.para(Abil.text(ab, 1), 16, K.DUST, 320))
		r.add_child(t)
		_box.add_child(r)
	_box.add_child(K.button("К контейнерам", "blue", func(): app.go("boxes"), 22))
