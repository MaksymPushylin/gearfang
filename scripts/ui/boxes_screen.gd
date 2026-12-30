## Containers: choosing one, chances, opening one or ten, what to do with copies.
extends "res://scripts/ui/screen.gd"

const Boxes := preload("res://scripts/data/containers.gd")
const Roll := preload("res://scripts/rules/boxes.gd")

const RANK := {"common": 0, "rare": 1, "epic": 2, "legendary": 3}

var kind := "port"
var _cards: VBoxContainer
var _info: VBoxContainer
var _main: Control
var _stage: Control                # over the 3D while a container is opened
var _skip := false
var _skip_btn: Button
var _opening := false
var _tick := 0.0
signal _next


func build() -> void:
	kind = args.get("box", "port")
	if int(p["rust_at"]) <= app.net.now() and int(p["wallet"].get("key_port", 0)) == 0:
		kind = "rusty"
	top("КОНТЕЙНЕРЫ", ["key_rust", "key_port", "key_named", "volts"])
	_main = K.row(14)
	K.fill(_main, true, true)
	page.add_child(_main)
	_cards = K.col(10)
	_cards.custom_minimum_size.x = 330
	_main.add_child(_cards)
	_main.add_child(K.fill(K.gap()))
	var pn := K.panel(K.flat(Color(K.ASPHALT, 0.93), 16, 16))
	pn.custom_minimum_size.x = 400
	_main.add_child(pn)
	_info = K.col(10)
	pn.add_child(K.scroll(_info))
	refresh(["*"])


func _process(delta: float) -> void:
	_tick -= delta
	if _tick <= 0.0 and not _opening:
		_tick = 30.0
		if _cards != null and not p.is_empty():
			_list()


func refresh(_k: Array) -> void:
	if p.is_empty() or _opening:
		return
	_show_wallet()
	_list()
	_about_box()


func _list() -> void:
	K.clear(_cards)
	var t: int = app.net.now()
	for id in Boxes.ORDER:
		var b: Dictionary = Boxes.ALL[id]
		var v := K.col(4)
		v.add_child(K.head(b["name"], 24))
		v.add_child(K.text(b["code"], 14, Color(1, 1, 1, 0.55), 600))
		var r := K.row(8)
		r.add_child(K.item(b["key"], 36))
		r.add_child(K.head(str(int(p["wallet"].get(b["key"], 0))), 24))
		r.add_child(K.fill(K.gap()))
		if b.has("free_every"):
			var left := int(p["rust_at"]) - t
			r.add_child(K.tag("Бесплатно" if left <= 0 else Clock.text(left), K.GREEN if left <= 0 else Color(0, 0, 0, 0.35), 17))
		if b.get("featured", false):
			r.add_child(K.tag(Cars.CARS[Boxes.featured(Clock.season(t))]["name"], Cars.RARITY_COLORS["legendary"], 17, K.INK))
		v.add_child(r)
		var c := Color(b["color"])
		var cd := K.card(v, func():
			kind = id
			app.audio.play("tab")
			if app.dock != null:
				app.dock.idle(Color(Boxes.ALL[id]["color"]))
			refresh(["*"]), c.darkened(0.1), K.YELLOW if id == kind else Color(1, 1, 1, 0.18), 14, 12)
		cd.custom_minimum_size.y = 124
		_cards.add_child(cd)


func _about_box() -> void:
	K.clear(_info)
	if app.dock != null:
		app.dock.idle(Color(Boxes.ALL[kind]["color"]))
	var b: Dictionary = Boxes.ALL[kind]
	var t: int = app.net.now()
	_info.add_child(K.head(str(b["name"]).to_upper(), 27, K.YELLOW))
	_info.add_child(K.para(b["desc"], 18, K.PAINT, 360))
	if b.get("featured", false):
		var f := Boxes.featured(Clock.season(t))
		var r := K.row(10)
		r.add_child(K.thumb(f, 150))
		var fv := K.col(2)
		fv.add_child(K.head(Cars.CARS[f]["name"], 26, Cars.color(f).lightened(0.2)))
		fv.add_child(K.para("Машина сезона. Осталось %s." % Clock.text(Clock.season_left(t)), 16, K.DUST, 190))
		r.add_child(fv)
		_info.add_child(r)
	var pity: Dictionary = p["pity"].get(kind, {})
	for r in ["legendary", "epic", "rare", "common"]:
		if not b["odds"].has(r):
			continue
		var line := K.row(10)
		line.add_child(K.tag(Cars.RARITY_NAMES[r], Cars.RARITY_COLORS[r], 16, K.INK if r == "legendary" else K.PAINT))
		line.add_child(K.fill(K.gap()))
		var ch: float = Roll.legendary_chance(kind, int(pity.get("leg", 0))) if r == "legendary" else float(b["odds"][r])
		line.add_child(K.head("%s%%" % Gear.pct(ch), 21))
		_info.add_child(line)
	if b.has("hard"):
		var n := int(pity.get("leg", 0))
		_info.add_child(K.para("Легендарная точно будет не позже чем через %d. С %d-го контейнера шанс растёт." % [int(b["hard"]) - n, int(b["soft"])], 16, K.DUST, 360))
		_info.add_child(K.para("До гарантированной эпической: %d." % (int(b["sure"]) - int(pity.get("epic", 0))), 16, K.DUST, 360))
		if bool(pity.get("sure", false)):
			_info.add_child(K.para("Следующая легендарная точно окажется машиной сезона.", 16, Color("8dffb0"), 360))
	_info.add_child(K.gap(0, 4))
	var keys := int(p["wallet"].get(b["key"], 0))
	if b.has("free_every") and int(p["rust_at"]) <= t:
		_info.add_child(K.button("Открыть бесплатно", "green", func(): _open(1, true), 25))
	var one := {b["key"]: 1} if keys > 0 or not b.has("volts") else {"volts": b["volts"]}
	var two := K.row(10)
	two.add_child(K.fill(K.price("ОТКРЫТЬ", one, "yellow", func(): _open(1), 25)))
	var k10 := mini(keys, 10)
	var ten := {}
	if k10 > 0:
		ten[b["key"]] = k10
	if k10 < 10:
		if b.has("volts"):
			ten["volts"] = int(b["volts10"]) if k10 == 0 else int(b["volts"]) * (10 - k10)
		else:
			ten[b["key"]] = 10
	two.add_child(K.fill(K.price("ОТКРЫТЬ 10", ten, "yellow", func(): _open(10), 25)))
	_info.add_child(two)


func _input(e: InputEvent) -> void:
	if not _opening:
		return
	var click: bool = e is InputEventMouseButton and e.pressed
	if not click and not (e is InputEventKey and e.pressed and e.keycode in [KEY_SPACE, KEY_ENTER]):
		return
	if click and is_instance_valid(_skip_btn) and Rect2(Vector2.ZERO, _skip_btn.size).has_point(_skip_btn.make_input_local(e).position):
		_skip = true
		app.audio.play("click")
	# The touch is used up here: the table of ten opens at once and must not catch it.
	get_viewport().set_input_as_handled()
	_next.emit()


func _open(n: int, free := false) -> void:
	if _opening:
		return
	_opening = true
	var r: Dictionary = await app.act("open", {"box": kind, "n": n, "free": free})
	if r.has("err") or not is_inside_tree():
		_opening = false
		refresh(["*"])
		return
	page.visible = false
	_stage = Control.new()
	_stage.set_anchors_preset(Control.PRESET_FULL_RECT)
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stage)
	_skip = false
	var list: Array = r["cars"]
	var col := Color(Boxes.ALL[kind]["color"])
	for i in list.size():
		var id: String = list[i]["car"]
		var rank: int = RANK[Cars.rarity(id)]
		var special: bool = rank == 3 and list[i]["new"]
		if _skip and not special:
			continue
		await app.dock.arrive(col, Cars.color(id), app.audio, i > 0)
		if not is_inside_tree():
			return
		_label(id, list[i], i, list.size())
		await app.dock.reveal(id, Cars.color(id), rank, app.audio, i > 0)
		if not is_inside_tree():
			return
		if list.size() > 1 and (special or not _skip):
			await _next
			if not is_inside_tree():
				return
	_opening = false
	if list.size() == 1:
		_single(list[0])
	else:
		_summary(list)


## Name of the car that has just come out.
func _label(id: String, x: Dictionary, i: int, n: int) -> void:
	K.clear(_stage)
	var v := K.col(6)
	v.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	v.offset_left = 60 + notch()
	v.offset_right = 620
	v.offset_top = 40
	v.offset_bottom = -40
	v.alignment = BoxContainer.ALIGNMENT_END
	var d: Dictionary = Cars.CARS[id]
	var r := K.row(8)
	r.add_child(K.tag(Cars.RARITY_NAMES[d["rarity"]], Cars.color(id), 21, K.INK if d["rarity"] == "legendary" else K.PAINT))
	r.add_child(K.tag(Cars.CLASS_NAMES[d["cls"]], K.ASPHALT2, 21))
	v.add_child(r)
	v.add_child(K.head(str(d["name"]).to_upper(), 84))
	v.add_child(K.head("НОВАЯ МАШИНА" if x["new"] else "КОПИЯ", 28, Color("8dffb0") if x["new"] else K.DUST))
	if x["new"]:
		v.add_child(K.para(d["lore"], 19, K.PAINT, 480))
	_stage.add_child(v)
	v.modulate.a = 0.0
	create_tween().tween_property(v, "modulate:a", 1.0, 0.3).set_delay(0.3)
	if n > 1:
		var t := K.row(12)
		t.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		t.offset_left = -330 - notch()
		t.offset_right = -24 - notch()
		t.offset_top = 22
		t.alignment = BoxContainer.ALIGNMENT_END
		t.add_child(K.head("%d ИЗ %d" % [i + 1, n], 26, K.DUST))
		_skip_btn = K.button("Пропустить", "dark", Callable(), 20)
		t.add_child(_skip_btn)
		_stage.add_child(t)


func _done() -> void:
	if _stage != null:
		_stage.queue_free()
		_stage = null
	page.visible = true
	refresh(["*"])


## What a copy gives for stars, in words.
func _star_line(id: String) -> String:
	var c: Dictionary = p["cars"][id]
	var cost := Garage.star_cost(id, int(c["star"]))
	return "Все звёзды уже есть" if cost.is_empty() else "Копий для %d-й звезды: %d/%d" % [int(c["star"]) + 1, int(c["dup"]), int(cost["copies"])]


## One container: a new car drives off to the garage, a copy waits for a choice.
func _single(x: Dictionary) -> void:
	var id: String = x["car"]
	var r := K.row(14)
	r.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	r.offset_left = -640 - notch()
	r.offset_right = -30 - notch()
	r.offset_top = -190
	r.offset_bottom = -30
	r.alignment = BoxContainer.ALIGNMENT_END
	if x["new"]:
		var a := K.button("Ещё", "dark", _done, 24)
		var b := K.button("В гараж", "green", func(): app.go("garage", {"car": id}), 28)
		for q in [a, b]:
			q.size_flags_vertical = Control.SIZE_SHRINK_END
			q.custom_minimum_size = Vector2(170, 76)
			r.add_child(q)
	else:
		r.add_child(_choice("НА ЗВЁЗДЫ", K.para(_star_line(id), 18, K.PAINT, 240), "blue", func():
			app.audio.play("equip")
			_done()))
		var give := K.row(10)
		for k in Garage.SALVAGE[Cars.rarity(id)]:
			give.add_child(K.amount(k, Garage.SALVAGE[Cars.rarity(id)][k], 30, 19))
		r.add_child(_choice("РАЗОБРАТЬ", give, "red", func():
			var g: Dictionary = await app.act("salvage", {"car": id, "n": 1}, "dismantle")
			_done()
			if g.has("got"):
				app.rewards(g["got"], "РАЗОБРАНО")))
	_stage.add_child(r)
	r.modulate.a = 0.0
	create_tween().tween_property(r, "modulate:a", 1.0, 0.25)


func _choice(title: String, body: Control, kind_: String, cb: Callable) -> Button:
	var v := K.col(8)
	v.add_child(K.head(title, 26))
	v.add_child(body)
	var b := K.card(v, cb, K.KINDS[kind_][0], K.PAINT, 16, 14)
	b.custom_minimum_size = Vector2(290, 124)
	b.size_flags_vertical = Control.SIZE_SHRINK_END
	return b


## Ten containers: all cars at once; every copy is set to stars or to parts.
func _summary(list: Array) -> void:
	_stage.queue_free()
	_stage = null
	page.visible = true
	refresh(["*"])
	var scrap := {}                # index -> to be dismantled
	var g := K.grid(5, 10)
	var v := K.col(12)
	v.add_child(g)
	var copies := list.filter(func(x): return not x["new"]).size()
	var foot := K.row(12)
	v.add_child(foot)
	var draw := func(self_: Callable) -> void:
		K.clear(g)
		for i in list.size():
			var x: Dictionary = list[i]
			var id: String = x["car"]
			var c := K.col(3)
			c.add_child(K.head(Cars.CARS[id]["name"], 18))
			c.add_child(K.thumb(id, 142))
			var cut: bool = scrap.has(i)
			c.add_child(K.tag("Новая" if x["new"] else ("Разобрать" if cut else "На звёзды"), K.GREEN if x["new"] else (K.RED if cut else K.BLUE), 16))
			var b := K.card(c, func():
				if x["new"]:
					return
				if scrap.has(i):
					scrap.erase(i)
				else:
					scrap[i] = true
				self_.call(self_), Cars.color(id).darkened(0.6), Color(Cars.color(id), 0.9), 8, 12)
			b.custom_minimum_size.x = 160
			g.add_child(b)
		K.clear(foot)
		var give := {}
		for i in scrap:
			var s: Dictionary = Garage.SALVAGE[Cars.rarity(list[i]["car"])]
			for k in s:
				give[k] = int(give.get(k, 0)) + int(s[k])
		if give.is_empty():
			foot.add_child(K.fill(K.para("Нажмите на копию, чтобы разобрать её на материалы вместо звёзд." if copies > 0 else "Все машины новые!", 18, K.DUST)))
		else:
			for k in give:
				foot.add_child(K.amount(k, give[k], 32, 20))
			foot.add_child(K.fill(K.gap()))
		if copies > 0:
			foot.add_child(K.button("Все на звёзды" if scrap.size() == copies else "Все разобрать", "dark", func():
				if scrap.size() == copies:
					scrap.clear()
				else:
					for i in list.size():
						if not list[i]["new"]:
							scrap[i] = true
				self_.call(self_), 19))
		foot.add_child(K.button("Готово", "green", func():
			app.close_popup()
			var by := {}
			for i in scrap:
				by[list[i]["car"]] = int(by.get(list[i]["car"], 0)) + 1
			var got := {}
			for id in by:
				var r: Dictionary = await app.act("salvage", {"car": id, "n": by[id]}, "dismantle")
				for k in r.get("got", {}):
					got[k] = int(got.get(k, 0)) + int(r["got"][k])
			if not got.is_empty():
				app.rewards(got, "РАЗОБРАНО"), 23))
	draw.call(draw)
	app.window("ДЕСЯТЬ КОНТЕЙНЕРОВ", v, [], 850)
