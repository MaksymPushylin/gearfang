## Alliance: joining or creating one; people, chat, common quests, cup, shop.
extends "res://scripts/ui/screen.gd"

const Data := preload("res://scripts/data/alliance.gd")
const Top := preload("res://scripts/ui/top_screen.gd")
const Player := preload("res://scripts/ui/player_popup.gd")

const TABS := ["Участники", "Чат", "Квесты", "Кубок", "Лавка"]

static var last_tab := 0

var tab := 0
var ally := {}
var found: Array = []
var _box: Control
var _title: HBoxContainer
var _log: VBoxContainer
var _log_scroll: ScrollContainer
var _say: LineEdit
var _loading := false


func build() -> void:
	curtain()
	top("АЛЬЯНС", ["badge", "nuts"])
	tab = last_tab
	_box = K.col(10)
	K.fill(_box, true, true)
	page.add_child(_box)
	_box.add_child(empty("Загружаем"))
	await load_()
	if args.has("id") and args["id"] != p["ally"]:
		other(args["id"])


func load_() -> void:
	if _loading:
		return
	_loading = true
	var r: Dictionary = await app.net.ask("ally")
	_loading = false
	if not is_inside_tree():
		return
	ally = r.get("ally", {})
	draw_()


func refresh(_k: Array) -> void:
	_show_wallet()


func news(m: Dictionary) -> void:
	if m["ev"] == "chat":
		if not ally.is_empty():
			ally["chat"].append(m["msg"])
			if tab == 1 and _log != null and is_instance_valid(_log):
				_line(m["msg"])
				_down()
	else:
		load_()


## An answer that carries the alliance shows it at once.
func act(op: String, a := {}, snd := "") -> Dictionary:
	var r: Dictionary = await app.act(op, a, snd)
	if not is_inside_tree():
		return r
	if r.has("ally"):
		ally = r["ally"]
		draw_()
	if r.has("got"):
		app.rewards(r["got"])
	return r


func draw_() -> void:
	var typed := _say.text if _say != null and is_instance_valid(_say) else ""
	var focus := _say != null and is_instance_valid(_say) and _say.has_focus()
	K.clear(_box)
	_log = null
	_say = null
	if ally.is_empty():
		_outside()
		return
	_head()
	match tab:
		0: _people()
		1:
			_chat()
			_say.text = typed
			if focus:
				_say.grab_focus()
		2: _quests()
		3: _cup()
		4: _shop()


# ---------------------------------------------------------- no alliance --
func _outside() -> void:
	var r := K.row(16)
	K.fill(r, true, true)
	_box.add_child(r)
	var l := K.col(10)
	K.fill(l, true, true)
	r.add_child(l)
	var find := K.row(10)
	var f := K.field("Название или тег", "", 20)
	K.fill(f)
	find.add_child(f)
	var list := K.col(6)
	var go := func():
		var x: Dictionary = await app.net.ask("ally_find", {"q": f.text})
		if not is_instance_valid(list):
			return
		K.clear(list)
		if x.get("list", []).is_empty():
			list.add_child(empty("Альянсов пока нет. Создайте первый, это стоит %d гаек." % int(Data.COST["nuts"]) if f.text == "" else "Ничего не нашлось"))
		for a in x.get("list", []):
			list.add_child(_ally_row(a))
	f.text_submitted.connect(func(_t): go.call())
	find.add_child(K.button("Найти", "blue", go, 21, "ui_search"))
	l.add_child(find)
	var s := K.scroll(list)
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	l.add_child(s)
	go.call()
	var pn := K.panel(K.flat(K.ASPHALT, 16, 18))
	pn.custom_minimum_size.x = 410
	r.add_child(pn)
	var v := K.col(12)
	pn.add_child(v)
	v.add_child(K.head("ЗАЧЕМ АЛЬЯНС", 25, K.YELLOW))
	for q in [["ui_quests", "Три общих квеста каждый день"], ["ui_medal", "Кубок недели: очки за места в гонках"], ["ui_shop", "Лавка с донорами и ключами за жетоны"], ["ui_chat", "Чат и гонки своей компанией"], ["ui_trophy_up", "Уровень альянса даёт до +20% гаек всем"]]:
		var w := K.row(12)
		w.add_child(K.icon(q[0], 32, K.YELLOW))
		w.add_child(K.para(q[1], 19, K.PAINT, 320))
		v.add_child(w)
	v.add_child(K.fill(K.gap(), false, true))
	v.add_child(K.price("СОЗДАТЬ АЛЬЯНС", Data.COST, "green", _create, 25))


func _ally_row(a: Dictionary) -> Control:
	var r := K.row(12)
	r.add_child(Top.emblem(a, 54))
	var t := K.col(0)
	t.add_child(K.text("%s [%s]" % [a["name"], a["tag"]], 21, K.PAINT, 650))
	t.add_child(K.text("Уровень %d, участников %d/%d%s" % [int(a["lvl"]), int(a["n"]), int(a["max"]), ", рейтинг от %d" % int(a["min"]) if int(a["min"]) > 0 else ""], 16, K.DUST))
	r.add_child(K.fill(t))
	var m := K.row(4)
	m.add_child(K.icon("ui_medal", 26, K.YELLOW))
	m.add_child(K.head(K.num(a["pts"]), 21))
	r.add_child(m)
	return K.card(r, func(): other(a["id"]), K.ASPHALT2, Color.TRANSPARENT, 8, 12)


## Somebody else's alliance in a window.
func other(id: String) -> void:
	var x: Dictionary = await app.net.ask("ally", {"id": id})
	if x.has("err"):
		app.toast(x["err"], true)
		return
	var a: Dictionary = x["ally"]
	var v := K.col(10)
	var r := K.row(14)
	r.add_child(Top.emblem(a, 76))
	var t := K.col(2)
	t.add_child(K.text("Уровень %d, участников %d/%d, кубок %s" % [int(a["lvl"]), int(a["n"]), int(a["max"]), K.num(a["pts"])], 18, K.DUST))
	t.add_child(K.para(a["desc"] if a["desc"] != "" else "Описания пока нет.", 19, K.PAINT, 460))
	r.add_child(t)
	v.add_child(r)
	var l := K.col(5)
	for m in a["members"]:
		l.add_child(_member(m, false))
	var s := K.scroll(l)
	s.custom_minimum_size = Vector2(620, 290)
	v.add_child(s)
	var b := []
	if p["ally"] == "":
		b.append(K.button("Вступить" if a["open"] else "Подать заявку", "green", func():
			app.close_popup()
			var q: Dictionary = await act("ally_join", {"id": id}, "equip")
			if q.has("asked"):
				app.toast("Заявка отправлена"), 23))
	app.window("%s [%s]" % [str(a["name"]).to_upper(), a["tag"]], v, b, 640)


func _create() -> void:
	var st := {"emblem": 1, "color": Data.COLORS[1]}
	var v := K.col(14)
	var top_ := K.row(16)
	var pic := K.center(K.gap(96, 96))
	top_.add_child(pic)
	var f := K.col(8)
	var name_f := K.field("Название", "", Data.NAME_MAX)
	name_f.custom_minimum_size.x = 380
	var tag_f := K.field("Тег, 2–4 знака", "", Data.TAG_LEN[1])
	f.add_child(name_f)
	f.add_child(tag_f)
	top_.add_child(f)
	v.add_child(top_)
	v.add_child(_sign_picker(st, pic))
	app.window("НОВЫЙ АЛЬЯНС", v, [K.price("СОЗДАТЬ", Data.COST, "green", func():
		var r: Dictionary = await act("ally_new", {"name": name_f.text, "tag": tag_f.text, "emblem": st["emblem"], "color": st["color"]}, "star_up")
		if not r.has("err"):
			app.close_all(), 24)], 600)


## Emblem and colour; st holds the choice, pic shows it.
func _sign_picker(st: Dictionary, pic: Control) -> Control:
	var v := K.col(10)
	var g := K.grid(6, 8)
	var c := K.row(8)
	v.add_child(g)
	v.add_child(c)
	var draw := func(self_: Callable) -> void:
		K.clear(pic)
		pic.add_child(Top.emblem(st, 96))
		K.clear(g)
		for i in Data.EMBLEMS:
			g.add_child(K.card(K.icon("em_%d" % (i + 1), 54), func():
				st["emblem"] = i + 1
				self_.call(self_), Color(st["color"]) if st["emblem"] == i + 1 else K.ASPHALT2, K.PAINT if st["emblem"] == i + 1 else Color.TRANSPARENT, 8, 12))
		K.clear(c)
		for x in Data.COLORS:
			c.add_child(K.card(K.gap(44, 34), func():
				st["color"] = x
				self_.call(self_), Color(x), K.PAINT if st["color"] == x else Color(1, 1, 1, 0.15), 4, 10))
	draw.call(draw)
	return v


# ---------------------------------------------------------- my alliance --
func _head() -> void:
	var r := K.row(14)
	r.add_child(Top.emblem(ally, 62))
	var t := K.col(2)
	t.custom_minimum_size.x = 330
	t.add_child(K.text("%s [%s]" % [ally["name"], ally["tag"]], 24, K.PAINT, 700))
	var x := K.row(10)
	x.add_child(K.head("УР %d" % int(ally["lvl"]), 19, K.YELLOW))
	var top_level := int(ally["lvl"]) >= Data.LEVEL_MAX
	var b := K.bar(1.0 if top_level else float(ally["xp"]) / Data.level_need(int(ally["lvl"])), K.GREEN, 10)
	b.custom_minimum_size.x = 150
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	x.add_child(b)
	x.add_child(K.text("+%d%% гаек" % int(round(Data.nuts_bonus(int(ally["lvl"])) * 100)), 16, K.DUST))
	t.add_child(x)
	r.add_child(t)
	r.add_child(K.fill(K.gap()))
	var tb := K.tabs(TABS, tab, func(i: int):
		tab = i
		last_tab = i
		app.audio.play("tab")
		draw_(), 19)
	tb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	r.add_child(tb)
	_box.add_child(r)


func _member(m: Dictionary, mine_: bool) -> Control:
	var r := K.row(10)
	r.add_child(K.thumb(m["car"], 66))
	var t := K.col(-2)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var n := K.row(6)
	if m["role"] != "member":
		n.add_child(K.icon("ui_crown" if m["role"] == "boss" else "ui_star", 18, K.YELLOW))
	n.add_child(K.text(m["nick"], 20, K.PAINT, 650))
	t.add_child(n)
	t.add_child(K.text("в игре" if m["online"] else Clock.ago(app.net.now() - int(m["seen"])), 14, Color("8dffb0") if m["online"] else K.DUST))
	r.add_child(K.fill(t))
	for q in [["ui_power", m["power"], 84], ["ui_rating", m["mmr"], 84], ["ui_medal", m["week"], 74]]:
		var w := K.row(4)
		w.custom_minimum_size.x = q[2]
		w.add_child(K.icon(q[0], 20, K.DUST))
		w.add_child(K.head(K.num(q[1]), 18))
		r.add_child(w)
	return K.card(r, func(): _card(m) if mine_ else Player.open(app, m["id"]), Color("3d4a3a") if m["id"] == p["id"] else K.ASPHALT2, Color.TRANSPARENT, 6, 10)


func _card(m: Dictionary) -> void:
	var b := []
	var role: String = ally["role"]
	if m["id"] != p["id"]:
		if role == "boss":
			b.append(K.button("Сделать офицером" if m["role"] == "member" else "Снять с офицера", "dark", func():
				app.close_popup()
				act("ally_role", {"pid": m["id"], "role": "officer" if m["role"] == "member" else "member"}), 17))
			b.append(K.button("Передать главенство", "dark", func():
				if await app.confirm("Сделать главой игрока %s? Вы станете офицером." % m["nick"], "Передать", "yellow"):
					app.close_all()
					act("ally_role", {"pid": m["id"], "role": "boss"}), 17))
		if role == "boss" or (role == "officer" and m["role"] == "member"):
			b.append(K.button("Исключить", "red", func():
				if await app.confirm("Исключить игрока %s из альянса?" % m["nick"], "Исключить", "red"):
					app.close_all()
					act("ally_kick", {"pid": m["id"]}), 17))
		var hid: bool = m["id"] in p["hidden"]
		b.append(K.button("Показывать сообщения" if hid else "Скрыть сообщения", "ghost", func():
			app.close_popup()
			await app.act("hide", {"pid": m["id"]})
			load_(), 17))
	Player.open(app, m["id"], b)


func _people() -> void:
	var r := K.row(14)
	K.fill(r, true, true)
	_box.add_child(r)
	var l := K.col(5)
	for m in ally["members"]:
		l.add_child(_member(m, true))
	var s := K.scroll(l)
	K.fill(s, true, true)
	r.add_child(s)
	var pn := K.panel(K.flat(K.ASPHALT, 16, 14))
	pn.custom_minimum_size.x = 370
	r.add_child(pn)
	var v := K.col(10)
	pn.add_child(K.scroll(v))
	v.add_child(K.para(ally["desc"] if ally["desc"] != "" else "Описания пока нет.", 19, K.PAINT, 335))
	v.add_child(K.text("Участников %d из %d" % [int(ally["n"]), int(ally["max"])], 17, K.DUST))
	var lead: bool = ally["role"] in ["boss", "officer"]
	if lead and not ally.get("req", []).is_empty():
		v.add_child(K.head("ЗАЯВКИ", 21, K.YELLOW))
		for q in ally["req"]:
			var w := K.row(8)
			w.add_child(K.fill(K.text("%s, %d" % [q["nick"], int(q["mmr"])], 19)))
			w.add_child(K.tool("ui_check", func(): act("ally_answer", {"pid": q["id"], "yes": true}, "equip"), 46, "green"))
			w.add_child(K.tool("ui_close", func(): act("ally_answer", {"pid": q["id"], "yes": false}), 46))
			v.add_child(w)
	if lead:
		v.add_child(K.button("Настройки альянса", "dark", _edit, 19, "ui_edit"))
	v.add_child(K.button("Выйти из альянса", "ghost", func():
		if await app.confirm("Выйти из альянса «%s»?" % ally["name"], "Выйти", "red"):
			var x: Dictionary = await app.act("ally_leave")
			if not x.has("err"):
				load_(), 17))


func _edit() -> void:
	var st := {"emblem": int(ally["emblem"]), "color": ally["color"], "open": ally["open"]}
	var v := K.col(12)
	var top_ := K.row(16)
	var pic := K.center(K.gap(96, 96))
	top_.add_child(pic)
	var f := K.col(8)
	var d := K.field("Описание", ally["desc"], Data.DESC_MAX)
	d.custom_minimum_size.x = 420
	f.add_child(d)
	var mn := K.row(10)
	mn.add_child(K.text("Рейтинг от", 19, K.DUST))
	var m := K.field("0", str(int(ally["min"])), 4)
	m.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_NUMBER
	m.custom_minimum_size.x = 110
	mn.add_child(m)
	var o := K.button("", "dark", Callable(), 18)
	var show_ := func(): o.text = "Вход свободный" if st["open"] else "Вход по заявке"
	show_.call()
	o.pressed.connect(func():
		st["open"] = not st["open"]
		show_.call())
	mn.add_child(o)
	f.add_child(mn)
	top_.add_child(f)
	v.add_child(top_)
	v.add_child(_sign_picker(st, pic))
	app.window("НАСТРОЙКИ АЛЬЯНСА", v, [K.button("Сохранить", "green", func():
		var r: Dictionary = await act("ally_edit", {"desc": d.text, "min": int(m.text), "open": st["open"], "emblem": st["emblem"], "color": st["color"]}, "equip")
		if not r.has("err"):
			app.close_all(), 23)], 620)


# ------------------------------------------------------------------ chat --
func _chat() -> void:
	_log = K.col(6)
	_log_scroll = K.scroll(_log)
	K.fill(_log_scroll, true, true)
	_box.add_child(_log_scroll)
	for m in ally["chat"]:
		_line(m)
	if ally["chat"].is_empty():
		_log.add_child(empty("Поздоровайтесь первым."))
	var r := K.row(10)
	_say = K.field("Сообщение", "", Data.CHAT_MAX)
	K.fill(_say)
	r.add_child(_say)
	var send := func():
		var t := _say.text.strip_edges()
		if t == "":
			return
		_say.text = ""
		await app.act("chat", {"text": t})
	_say.text_submitted.connect(func(_t): send.call())
	r.add_child(K.tool("ui_send", send, 54, "green"))
	_box.add_child(r)
	_down()


func _down() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	if _log_scroll != null and is_instance_valid(_log_scroll):
		_log_scroll.scroll_vertical = int(_log_scroll.get_v_scroll_bar().max_value)


func _line(m: Dictionary) -> void:
	if m["pid"] == "":
		var l := K.text(m["text"], 17, K.DUST)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_log.add_child(K.fill(l))
		return
	var r := K.row(10)
	var mine: bool = m["pid"] == p["id"]
	var v := K.col(0)
	var h := K.row(10)
	h.add_child(K.text(m["nick"], 16, K.YELLOW if mine else Color("8fc0ff"), 650))
	h.add_child(K.text(Clock.ago(app.net.now() - int(m["at"])), 13, Color(K.DUST, 0.6)))
	v.add_child(h)
	var t := K.para(m["text"], 19, K.PAINT)
	t.custom_minimum_size.x = 520
	v.add_child(t)
	if m.has("room"):
		v.add_child(K.button("В комнату %s" % m["room"], "green", func():
			var x: Dictionary = await app.act("lobby_join", {"code": m["room"]})
			if not x.has("err"):
				app.go("lobby"), 18))
	var b := K.card(v, func():
		if not mine:
			_about(m), Color("33402f") if mine else K.ASPHALT2, Color.TRANSPARENT, 10, 12)
	if mine:
		r.add_child(K.fill(K.gap()))
	r.add_child(b)
	_log.add_child(r)


func _about(m: Dictionary) -> void:
	var v := K.col(10)
	v.add_child(K.para("%s: %s" % [m["nick"], m["text"]], 19, K.PAINT, 460))
	app.window("СООБЩЕНИЕ", v, [
		K.button("Карточка игрока", "blue", func(): Player.open(app, m["pid"]), 18),
		K.button("Скрыть автора", "dark", func():
			app.close_popup()
			await app.act("hide", {"pid": m["pid"]})
			load_(), 18),
		K.button("Пожаловаться", "red", func():
			app.close_popup()
			var r: Dictionary = await app.act("report", {"id": m["id"]})
			if not r.has("err"):
				app.toast("Жалоба записана"), 18)], 560)


# -------------------------------------------------------- quests and cup --
func _quests() -> void:
	var l := K.col(8)
	var s := K.scroll(l)
	K.fill(s, true, true)
	_box.add_child(s)
	l.add_child(K.para("Общие квесты дня. Засчитываются гонки всех участников; награду получает каждый, кто помогал. Новые через %s." % Clock.text(Clock.day_left(app.net.now())), 18, K.DUST))
	for k in ally["day"]["q"]:
		var q: Dictionary = ally["day"]["q"][k]
		var n := mini(int(q["n"]), int(q["need"]))
		var done := n >= int(q["need"])
		var mine := int(ally["day"]["mine"].get(k, 0))
		var got: bool = k in ally["day"]["got"]
		var r := K.row(12)
		var t := K.col(5)
		t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		t.add_child(K.text(Data.QUESTS[k]["text"], 20, K.PAINT, 600))
		var b := K.row(10)
		b.add_child(K.fill(K.bar(float(n) / int(q["need"]), K.GREEN, 11)))
		b.add_child(K.head("%s/%s" % [K.num(n), K.num(q["need"])], 18, K.DUST))
		t.add_child(b)
		t.add_child(K.text("Ваш вклад: %s" % K.num(mine), 16, K.DUST))
		r.add_child(K.fill(t))
		for g in Data.QUEST_GIVE:
			r.add_child(K.tile(g, Data.QUEST_GIVE[g], 42))
		var go := K.button("Получено" if got else ("Забрать" if done else "Гонка"), "dark" if got else ("green" if done else "blue"), func():
			if done:
				act("ally_quest", {"key": k})
			else:
				app.search(), 20)
		go.disabled = got or (done and mine <= 0)
		go.custom_minimum_size.x = 140
		go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(go)
		var pn := K.panel(K.flat(K.ASPHALT2, 12, 12))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(r)
		l.add_child(pn)
	var don := int(ally["day"]["mine"].get("don", 0))
	var d := K.row(12)
	d.add_child(K.icon("ui_donate", 46, K.YELLOW))
	var dt := K.col(2)
	dt.add_child(K.text("Взнос в альянс", 20, K.PAINT, 600))
	dt.add_child(K.text("Опыт альянсу +%d, вам %d жетонов. Сегодня %d из %d." % [Data.DONATE_XP, Data.DONATE_BADGES, don, Data.DONATE_PER_DAY], 16, K.DUST))
	d.add_child(K.fill(dt))
	var db := K.price("Внести", Data.DONATE, "yellow", func(): act("donate", {}, "buy"), 19)
	db.disabled = don >= Data.DONATE_PER_DAY
	d.add_child(db)
	var dp := K.panel(K.flat(K.ASPHALT, 12, 12))
	dp.mouse_filter = Control.MOUSE_FILTER_PASS
	dp.add_child(d)
	l.add_child(dp)


func _cup() -> void:
	var l := K.col(8)
	var s := K.scroll(l)
	K.fill(s, true, true)
	_box.add_child(s)
	var h := K.row(14)
	h.add_child(K.icon("ui_medal", 56, K.YELLOW))
	var t := K.col(0)
	t.add_child(K.head("%s ОЧКОВ ЗА НЕДЕЛЮ" % K.num(ally["pts"]), 28))
	var me := 0
	for m in ally["members"]:
		if m["id"] == p["id"]:
			me = int(m["week"])
	t.add_child(K.text("Ваших %s. За места в рейтинговых гонках: %s. До конца %s." % [K.num(me), ", ".join(Data.CUP_POINTS.map(func(x): return str(x))), Clock.text(Clock.week_left(app.net.now()))], 17, K.DUST))
	h.add_child(t)
	l.add_child(h)
	for i in Data.CUP_STEPS.size():
		var c: Dictionary = Data.CUP_STEPS[i]
		var done: bool = int(ally["pts"]) >= int(c["at"])
		var got: bool = i in ally["week"]["got"]
		var r := K.row(12)
		var n := K.head(K.num(c["at"]), 26, K.YELLOW if done else K.PAINT)
		n.custom_minimum_size.x = 90
		n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(n)
		var b := K.bar(float(ally["pts"]) / int(c["at"]), K.YELLOW, 11)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(K.fill(b))
		for g in c["give"]:
			r.add_child(K.tile(g, c["give"][g], 40))
		var go := K.button("Получено" if got else "Забрать", "green" if done and not got else "dark", func(): act("ally_cup", {"i": i}), 19)
		go.disabled = got or not done or me <= 0
		go.custom_minimum_size.x = 132
		go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(go)
		var pn := K.panel(K.flat(K.ASPHALT2, 12, 9))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(r)
		l.add_child(pn)
	l.add_child(K.para("Три лучших альянса недели получают письмо с призами: вольты, жетоны и именные ключи.", 17, K.DUST))


func _shop() -> void:
	var g := K.grid(4, 10)
	var s := K.scroll(g)
	K.fill(s, true, true)
	_box.add_child(K.text("Обновится через %s" % Clock.text(Clock.week_left(app.net.now())), 17, K.DUST))
	_box.add_child(s)
	for x in Data.SHOP:
		var key: String = x["give"].keys()[0]
		var n := int(p["week"]["got"].get(x["id"], 0))
		var v := K.col(4, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(K.center(K.item(key, 76)))
		v.add_child(K.center(K.text("%s ×%d" % [Items.name_of(key), int(x["give"][key])], 17, K.PAINT, 600)))
		v.add_child(K.center(K.text("Осталось %d из %d" % [int(x["limit"]) - n, int(x["limit"])], 15, K.DUST)))
		var b := K.price("Купить", {"badge": x["cost"]}, "yellow", func():
			await act("ally_buy", {"id": x["id"]}, "buy")
			draw_(), 18)
		b.disabled = n >= int(x["limit"])
		v.add_child(b)
		var pn := K.panel(K.flat(K.ASPHALT2, 14, 10))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(v)
		K.fill(pn)
		g.add_child(pn)
