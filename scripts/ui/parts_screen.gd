## Parts: six slots of the chosen car, the store of parts with filters, one part
## in detail with upgrading, crates, taking apart in bulk.
extends "res://scripts/ui/screen.gd"

const Parts := preload("res://scripts/rules/parts.gd")

const RANK := {"common": 0, "rare": 1, "epic": 2, "legendary": 3}

var id := ""
var slot := ""                     # filter
var brand := ""
var sel := ""                      # uid shown on the right
var marks: Array = []              # chosen for taking apart
var marking := false
var _left: VBoxContainer
var _grid: GridContainer
var _tools: VBoxContainer
var _right: VBoxContainer
var _count: Label

const LEFT := 304.0
const RIGHT := 334.0


func build() -> void:
	curtain()
	id = args.get("car", p["car"])
	var strip := top("ДЕТАЛИ", ["nuts", "scrap", "carbon", "titan"])
	_count = K.text("", 19, K.DUST)
	_count.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	strip.add_child(_count)
	strip.move_child(_count, 2)
	var r := K.row(14)
	K.fill(r, true, true)
	page.add_child(r)
	_left = K.col(8)
	_left.custom_minimum_size.x = LEFT
	r.add_child(_left)
	var mid := K.col(8)
	K.fill(mid, true, true)
	r.add_child(mid)
	_tools = K.col(8)
	mid.add_child(_tools)
	_grid = K.grid(5, 8)
	var sc := K.scroll(_grid)
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid.add_child(sc)
	var pn := K.panel(K.flat(K.ASPHALT, 16, 14))
	pn.custom_minimum_size.x = RIGHT
	r.add_child(pn)
	_right = K.col(9)
	var s2 := K.scroll(_right)
	pn.add_child(s2)
	refresh(["*"])


func refresh(_k: Array) -> void:
	if p.is_empty():
		return
	_show_wallet()
	if not p["parts"].has(sel):
		sel = ""
	marks = marks.filter(func(u): return p["parts"].has(u))
	_count.text = "%d из %d" % [p["parts"].size(), Gear.BAG_MAX]
	_car_side()
	_tool_side()
	_store()
	_detail()


func _car_side() -> void:
	K.clear(_left)
	var h := K.row(8)
	h.add_child(K.tool("ui_arrow_left", func(): _shift(-1), 46))
	var n := K.head(Cars.CARS[id]["name"].to_upper(), 27, Cars.color(id).lightened(0.25))
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	h.add_child(K.fill(n))
	h.add_child(K.tool("ui_arrow_right", func(): _shift(1), 46))
	_left.add_child(h)
	var pic := K.thumb(id, 220)
	pic.custom_minimum_size.y = 112
	_left.add_child(pic)
	var on := {}
	for u in p["parts"]:
		if p["parts"][u]["car"] == id:
			on[p["parts"][u]["slot"]] = u
	var g := K.grid(3, 8)
	for s in Gear.SLOTS:
		if on.has(s):
			g.add_child(_tile(on[s], func():
				sel = on[s]
				slot = s
				refresh(["*"]), sel == on[s], 96))
		else:
			var v := K.col(2, BoxContainer.ALIGNMENT_CENTER)
			v.add_child(K.center(_slot_pic(s, 50, Color(1, 1, 1, 0.35))))
			v.add_child(K.center(K.text(Gear.SLOT_NAMES[s], 14, K.DUST)))
			var b := K.card(v, func():
				slot = s
				refresh(["*"]), Color(1, 1, 1, 0.05), Color(1, 1, 1, 0.16), 6, 10)
			b.custom_minimum_size = Vector2(96, 92)
			g.add_child(b)
	_left.add_child(g)
	var b := Garage.bonus(Garage.parts_of(p, id))
	for br in Gear.SET_ORDER:
		var c := int(b["sets"].get(br, 0))
		if c >= 2:
			var s: Dictionary = Gear.SETS[br]
			var row_ := K.row(6)
			row_.add_child(K.icon("set_" + br, 26, Color(s["color"]).lightened(0.2)))
			row_.add_child(K.para("%s %d/%d: %s" % [s["name"], mini(c, 4), 4, s["two_desc"] + ("; " + s["four_desc"] if c >= 4 else "")], 15, K.PAINT, 262))
			_left.add_child(row_)
	_left.add_child(K.fill(K.gap(), false, true))
	var pw := K.row(8)
	pw.add_child(K.icon("ui_power", 28, K.YELLOW))
	pw.add_child(K.fill(K.head(K.num(Garage.power_of(p, id)), 28, K.YELLOW)))
	pw.add_child(K.button("Поставить лучшее", "blue", func():
		var r: Dictionary = await app.act("fit_best", {"car": id}, "equip")
		if r.get("n", -1) == 0:
			app.toast("Лучшие детали уже стоят"), 17))
	_left.add_child(pw)


func _slot_pic(s: String, px: float, c := Color.WHITE) -> TextureRect:
	return K.picture("res://assets/items/icons/%s.png" % s, px, c)


func _shift(d: int) -> void:
	var l: Array = Cars.ORDER.filter(func(x): return p["cars"].has(x))
	id = l[posmod(l.find(id) + d, l.size())]
	app.audio.play("tab")
	refresh(["*"])


## A part as a square: picture on its rarity, level, brand mark, who wears it.
func _tile(u: String, cb: Callable, on := false, w := 100.0) -> Button:
	var q: Dictionary = p["parts"][u]
	var col: Color = Cars.RARITY_COLORS[q["rarity"]]
	var box := Control.new()
	box.custom_minimum_size = Vector2(w - 12, 78)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pic := _slot_pic(q["slot"], 60)
	pic.position = Vector2((w - 12 - 60) * 0.5, 8)
	pic.size = Vector2(60, 60)
	box.add_child(pic)
	var br := K.icon("set_" + q["set"], 22, Color(Gear.SETS[q["set"]]["color"]).lightened(0.25))
	br.position = Vector2(0, 0)
	br.size = Vector2(22, 22)
	box.add_child(br)
	var l := K.head("+%d" % int(q["level"]), 18)
	l.position = Vector2(2, 58)
	box.add_child(l)
	if q["lock"]:
		var k := K.icon("ui_lock", 18)
		k.position = Vector2(w - 32, 0)
		k.size = Vector2(18, 18)
		box.add_child(k)
	if q["car"] != "":
		var t := K.thumb(q["car"], 42)
		t.position = Vector2(w - 54, 56)
		t.size = Vector2(42, 26)
		box.add_child(t)
	var marked: bool = u in marks
	var b := K.card(box, cb, col.darkened(0.45), K.RED if marked else (K.YELLOW if on else Color(col, 0.9)), 6, 10)
	b.custom_minimum_size = Vector2(w, 92)
	return b


func _tool_side() -> void:
	K.clear(_tools)
	var r := K.row(6)
	var all := K.button("Все", "yellow" if slot == "" else "dark", func():
		slot = ""
		refresh(["*"]), 17)
	all.custom_minimum_size = Vector2(62, 52)
	r.add_child(all)
	for s in Gear.SLOTS:
		var b := K.card(_slot_pic(s, 38), func():
			slot = "" if slot == s else s
			refresh(["*"]), K.YELLOW.darkened(0.2) if slot == s else K.ASPHALT2, Color.TRANSPARENT, 7, 10)
		b.tooltip_text = Gear.SLOT_NAMES[s]
		r.add_child(b)
	r.add_child(K.fill(K.gap()))
	if not marking:
		r.add_child(K.button("Разобрать", "dark", func():
			marking = true
			marks = p["parts"].keys().filter(func(u): return p["parts"][u]["car"] == "" and not p["parts"][u]["lock"] and p["parts"][u]["rarity"] == "common" and int(p["parts"][u]["level"]) == 0)
			refresh(["*"]), 17))
	_tools.add_child(r)
	var r2 := K.row(6)
	if marking:
		var back := {}
		for u in marks:
			var s := Parts.salvage(p["parts"][u])
			for k in s:
				back[k] = int(back.get(k, 0)) + int(s[k])
		r2.add_child(K.text("Отметьте лишнее", 18, K.DUST))
		for k in back:
			r2.add_child(K.amount(k, back[k], 26, 17))
		r2.add_child(K.fill(K.gap()))
		r2.add_child(K.button("Отмена", "dark", func():
			marking = false
			marks.clear()
			refresh(["*"]), 17))
		var go := K.button("Разобрать %d" % marks.size(), "red", _scrap, 17)
		go.disabled = marks.is_empty()
		r2.add_child(go)
	else:
		for br in Gear.SET_ORDER:
			var b := K.card(K.icon("set_" + br, 32, Color(Gear.SETS[br]["color"]).lightened(0.2)), func():
				brand = "" if brand == br else br
				refresh(["*"]), K.YELLOW.darkened(0.45) if brand == br else K.ASPHALT2, Color.TRANSPARENT, 9, 10)
			b.tooltip_text = Gear.SETS[br]["name"]
			r2.add_child(b)
		r2.add_child(K.fill(K.gap()))
		for c in Gear.CRATES:
			var n := int(p["wallet"].get(c, 0))
			var q := K.row(5)
			q.add_child(K.item(c, 38))
			var l := K.head(str(n), 20, K.PAINT if n > 0 else K.DUST)
			l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			q.add_child(l)
			var b := K.card(q, func(): _crate(c), Color("3a3320") if n > 0 else K.ASPHALT2, K.YELLOW if n > 0 else Color(1, 1, 1, 0.08), 6, 10)
			r2.add_child(b)
	_tools.add_child(r2)



func _store() -> void:
	K.clear(_grid)
	var list: Array = p["parts"].keys().filter(func(u):
		var q: Dictionary = p["parts"][u]
		return (slot == "" or q["slot"] == slot) and (brand == "" or q["set"] == brand) and (not marking or (q["car"] == "" and not q["lock"])))
	list.sort_custom(func(a, b):
		var x: Dictionary = p["parts"][a]
		var y: Dictionary = p["parts"][b]
		if RANK[x["rarity"]] != RANK[y["rarity"]]:
			return RANK[x["rarity"]] > RANK[y["rarity"]]
		return Parts.score(x) > Parts.score(y))
	_grid.columns = maxi(3, int((get_viewport_rect().size.x - 44 - LEFT - RIGHT - 28) / 110.0))
	for u in list:
		_grid.add_child(_tile(u, func():
			if marking:
				if u in marks:
					marks.erase(u)
				else:
					marks.append(u)
			sel = u
			refresh(["*"]), u == sel, 102))
	if list.is_empty():
		_grid.columns = 1
		_grid.add_child(empty("Деталей нет. Откройте ящик: их дают за гонки, квесты и в магазине." if p["parts"].is_empty() else "Таких деталей нет"))


func _detail() -> void:
	K.clear(_right)
	if sel == "":
		_right.add_child(K.para("Нажмите на деталь, чтобы увидеть её свойства.", 19, K.DUST, 294))
		for br in Gear.SET_ORDER:
			var s: Dictionary = Gear.SETS[br]
			var r := K.row(10)
			r.add_child(K.icon("set_" + br, 34, Color(s["color"]).lightened(0.2)))
			var t := K.col(0)
			t.add_child(K.head(s["name"], 19, Color(s["color"]).lightened(0.3)))
			t.add_child(K.para("2 детали: %s. 4 детали: %s." % [s["two_desc"], s["four_desc"]], 15, K.DUST, 252))
			r.add_child(t)
			_right.add_child(r)
		return
	var q: Dictionary = p["parts"][sel]
	var col: Color = Cars.RARITY_COLORS[q["rarity"]]
	var h := K.row(12)
	var pic := K.panel(K.flat(col.darkened(0.45), 12, 6, 3, col))
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.add_child(_slot_pic(q["slot"], 78))
	h.add_child(pic)
	var t := K.col(1)
	t.add_child(K.head(Gear.SLOT_NAMES[q["slot"]], 24))
	t.add_child(K.head(Gear.SETS[q["set"]]["name"], 19, Color(Gear.SETS[q["set"]]["color"]).lightened(0.3)))
	t.add_child(K.text("%s, +%d из %d" % [Gear.RARITY_NAMES[q["rarity"]], int(q["level"]), Parts.max_level(q)], 16, col.lightened(0.35)))
	h.add_child(t)
	_right.add_child(h)
	_right.add_child(K.head(Gear.main_text(q), 22, K.YELLOW))
	for s in q["subs"]:
		var r := K.row(6)
		r.add_child(K.fill(K.text(Gear.sub_text(s), 18, K.PAINT)))
		if int(s["n"]) > 1:
			r.add_child(K.text("×%d" % int(s["n"]), 16, K.DUST))
		_right.add_child(r)
	if q["subs"].size() < Gear.SUB_MAX and int(q["level"]) < Parts.max_level(q):
		_right.add_child(K.para("Каждый третий уровень добавляет свойство или усиливает одно из них.", 15, K.DUST, 294))
	var now := ""
	for u in p["parts"]:
		if u != sel and p["parts"][u]["car"] == id and p["parts"][u]["slot"] == q["slot"]:
			now = u
	if now != "" and q["car"] != id:
		var o: Dictionary = p["parts"][now]
		_right.add_child(K.para("Сейчас стоит: %s, %s, +%d. %s%s" % [Gear.SETS[o["set"]]["name"], str(Gear.RARITY_NAMES[o["rarity"]]).to_lower(), int(o["level"]), Gear.main_text(o), "".join(o["subs"].map(func(s): return ", " + Gear.sub_text(s)))], 15, K.DUST, 294))
	var cost := Parts.up_cost(q)
	if cost.is_empty():
		_right.add_child(K.text("Высший уровень", 19, Color("8dffb0"), 600))
	else:
		_right.add_child(K.price("УЛУЧШИТЬ", cost, "yellow", func(): _up(1), 23))
		var n: int = Gear.SUB_STEP - int(q["level"]) % Gear.SUB_STEP
		if n > 1:
			_right.add_child(K.button("Сразу до +%d" % (int(q["level"]) + n), "dark", func(): _up(n), 18))
	var r3 := K.row(8)
	if q["car"] == id:
		r3.add_child(K.fill(K.button("Снять", "dark", func(): app.act("unfit", {"uid": sel}, "equip"), 20)))
	else:
		r3.add_child(K.fill(K.button("Поставить" if q["car"] == "" else "Забрать у «%s»" % Cars.CARS[q["car"]]["name"], "green", func(): app.act("fit", {"uid": sel, "car": id}, "equip"), 20)))
	r3.add_child(K.tool("ui_unlock" if q["lock"] else "ui_lock", func(): app.act("part_lock", {"uid": sel}), 50))
	_right.add_child(r3)
	if q["car"] == "" and not q["lock"]:
		var s := K.row(8)
		var back := Parts.salvage(q)
		s.add_child(K.button("Разобрать", "ghost", func():
			if q["rarity"] in ["epic", "legendary"] and not await app.confirm("%s деталь. Точно разобрать?" % Gear.RARITY_NAMES[q["rarity"]], "Разобрать", "red"):
				return
			marks = [sel]
			_scrap(), 17))
		for k in back:
			s.add_child(K.amount(k, back[k], 24, 16, K.DUST))
		_right.add_child(s)


func _up(n: int) -> void:
	await app.act("part_up", {"uid": sel, "n": n}, "upgrade")


func _scrap() -> void:
	var hot := marks.filter(func(u): return p["parts"].has(u) and p["parts"][u]["rarity"] in ["epic", "legendary"]).size()
	if marks.size() > 1 and hot > 0 and not await app.confirm("Среди выбранных есть эпические или легендарные: %d. Разобрать?" % hot, "Разобрать", "red"):
		return
	var r: Dictionary = await app.act("part_scrap", {"uids": marks}, "dismantle")
	marks.clear()
	marking = false
	refresh(["*"])
	if r.has("got"):
		app.rewards(r["got"], "РАЗОБРАНО")


func _crate(c: String) -> void:
	var n := int(p["wallet"].get(c, 0))
	if n <= 0:
		about(c)
		return
	var r: Dictionary = await app.act("crate", {"id": c, "n": mini(n, 10)}, "container_open")
	if not r.has("parts"):
		return
	var g := HFlowContainer.new()
	g.alignment = FlowContainer.ALIGNMENT_CENTER
	g.custom_minimum_size.x = minf(560.0, r["parts"].size() * 112.0)
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 10)
	var best := 0
	for u in r["parts"]:
		best = maxi(best, RANK[p["parts"][u]["rarity"]])
		g.add_child(_tile(u, func():
			app.close_popup()
			sel = u
			refresh(["*"]), false, 104))
	app.audio.play("reveal_" + Gear.RARITIES[best])
	app.window(str(Gear.CRATES[c]["name"]).to_upper(), K.center(g), [K.button("Отлично", "green", app.close_popup, 22)], 600)
