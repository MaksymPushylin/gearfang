## Rating: the player's league, the season, tables of players and alliances.
extends "res://scripts/ui/screen.gd"

const Leagues := preload("res://scripts/data/leagues.gd")
const Player := preload("res://scripts/ui/player_popup.gd")
const Tracks := preload("res://scripts/data/tracks.gd")

const TABS := ["Игроки", "Альянсы", "Мои гонки"]

var tab := 0
var _tabs: HBoxContainer
var _box: VBoxContainer
var _mine: VBoxContainer
var _side: VBoxContainer
var _data := {}


func build() -> void:
	curtain()
	top("РЕЙТИНГ", ["volts", "key_port"])
	var r := K.row(16)
	K.fill(r, true, true)
	page.add_child(r)
	_side = K.col(8)
	var pn := K.panel(K.flat(K.ASPHALT, 16, 16))
	pn.custom_minimum_size.x = 350
	var ss := K.scroll(_side)
	pn.add_child(ss)
	r.add_child(pn)
	var v := K.col(10)
	K.fill(v, true, true)
	r.add_child(v)
	_tabs = K.row(6)
	v.add_child(_tabs)
	_box = K.col(5)
	var s := K.scroll(_box)
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(s)
	_mine = K.col(0)
	v.add_child(_mine)
	_league()
	_open(0)


func refresh(_k: Array) -> void:
	_show_wallet()


func _league() -> void:
	var m := int(p["mmr"])
	var l := Leagues.of(m)
	var d: Dictionary = Leagues.ALL[l]
	_side.add_child(K.center(K.icon("league_%d" % (l + 1), 108, Color.WHITE)))
	_side.add_child(K.center(K.head("ЛИГА «%s»" % str(d["name"]).to_upper(), 27, Color(d["color"]).lightened(0.3))))
	_side.add_child(K.center(K.head(K.num(m), 42)))
	if l + 1 < Leagues.ALL.size():
		var n: Dictionary = Leagues.ALL[l + 1]
		_side.add_child(K.bar(float(m - int(d["min"])) / float(int(n["min"]) - int(d["min"])), Color(n["color"]), 12))
		_side.add_child(K.text("До лиги «%s»: %d" % [n["name"], int(n["min"]) - m], 18, K.DUST))
		_side.add_child(K.text("Награда за вход:", 18, K.DUST))
		_side.add_child(K.rewards(Leagues.REACH[l + 1], 44))
	var t: int = app.net.now()
	_side.add_child(HSeparator.new())
	_side.add_child(K.head("СЕЗОН %d" % Clock.season(t), 22))
	_side.add_child(K.text("Осталось %s" % Clock.text(Clock.season_left(t)), 18, K.DUST))
	var b := Leagues.of(int(p["best"]))
	_side.add_child(K.para("В конце сезона придёт награда за лучшую лигу. Сейчас это «%s»:" % Leagues.ALL[b]["name"], 17, K.DUST, 300))
	_side.add_child(K.rewards(Leagues.SEASON[b], 44))


func _open(i: int) -> void:
	tab = i
	K.clear(_tabs)
	_tabs.add_child(K.tabs(TABS, tab, func(j: int):
		app.audio.play("tab")
		_open(j)))
	K.clear(_box)
	K.clear(_mine)
	if i == 2:
		_log()
		return
	_box.add_child(empty("Загружаем"))
	var r: Dictionary = await app.net.ask("top", {"kind": "players" if i == 0 else "allies"})
	if not is_inside_tree() or tab != i:
		return
	K.clear(_box)
	if r.has("err"):
		_box.add_child(empty(r["err"]))
		return
	if r["list"].is_empty():
		_box.add_child(empty("Пока никого. Первая рейтинговая гонка откроет таблицу." if i == 0 else "Альянсов пока нет. Создайте первый."))
	for q in r["list"].size():
		_box.add_child(_line(q, r["list"][q], q == int(r["me"])))
	if int(r["me"]) >= 0:
		_mine.add_child(_line(int(r["me"]), r["line"], true))


func _line(i: int, x: Dictionary, mine: bool) -> Control:
	var r := K.row(12)
	var medal: Color = [Color("f0a21a"), Color("c3ccd6"), Color("c07a45")][i] if i < 3 else Color.TRANSPARENT
	var n := K.head(str(i + 1), 25, medal.lightened(0.2) if i < 3 else (K.INK if mine else K.DUST))
	n.custom_minimum_size.x = 52
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	n.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	r.add_child(n)
	var ink := K.INK if mine else K.PAINT
	var soft := Color(K.INK, 0.7) if mine else K.DUST
	if tab == 0:
		r.add_child(K.thumb(x["car"], 76))
		var t := K.text(("[%s] " % x["tag"] if x["tag"] != "" else "") + str(x["nick"]), 21, ink, 650)
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(K.fill(t))
		var pw := K.row(4)
		pw.add_child(K.icon("ui_power", 22, soft))
		pw.add_child(K.head(K.num(x["power"]), 19, soft))
		pw.custom_minimum_size.x = 96
		r.add_child(pw)
		r.add_child(K.icon("league_%d" % (Leagues.of(int(x["mmr"])) + 1), 38, Color.WHITE))
		var m := K.head(K.num(x["mmr"]), 25, ink)
		m.custom_minimum_size.x = 82
		m.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		m.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(m)
	else:
		r.add_child(emblem(x, 44))
		var t := K.text("%s [%s]" % [x["name"], x["tag"]], 21, ink, 650)
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(K.fill(t))
		var c := K.text("%d/%d" % [int(x["n"]), int(x["max"])], 18, soft)
		c.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(c)
		r.add_child(K.icon("ui_medal", 30, K.YELLOW if not mine else K.INK))
		var m := K.head(K.num(x["pts"]), 25, ink)
		m.custom_minimum_size.x = 82
		m.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		m.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(m)
	return K.card(r, func():
		if tab == 0:
			Player.open(app, x["id"])
		else:
			app.go("ally", {"id": x["id"]}), K.YELLOW if mine else K.ASPHALT2, Color.TRANSPARENT, 6, 10)


## An alliance's sign: emblem on its colour.
static func emblem(x: Dictionary, px: float) -> Control:
	var s := K.panel(K.SignBox.new(Color(x["color"]), K.PAINT, int(px * 0.24), 2, px * 0.07, false))
	s.custom_minimum_size = Vector2(px, px)
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var b: StyleBox = s.get_theme_stylebox("panel")
	for q in ["left", "right", "top", "bottom"]:
		b.set("content_margin_" + q, px * 0.16)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.add_child(K.icon("em_%d" % int(x["emblem"]), px * 0.66))
	return s


func _log() -> void:
	if p["log"].is_empty():
		_box.add_child(empty("Здесь будут последние 20 рейтинговых гонок."))
	for x in p["log"]:
		var r := K.row(12)
		var n := K.head(str(int(x["place"])), 28, K.YELLOW if int(x["place"]) == 1 else K.PAINT)
		n.custom_minimum_size.x = 46
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		r.add_child(n)
		r.add_child(K.thumb(x["car"], 72))
		var t := K.text("%s, «%s»" % [Tracks.TRACKS[x["track"]]["name"], Cars.CARS[x["car"]]["name"]], 20)
		t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(K.fill(t))
		var a := K.text(Clock.ago(app.net.now() - int(x["at"])), 17, K.DUST)
		a.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.add_child(a)
		var d := K.head("%+d" % int(x["d"]), 24, Color("8dffb0") if int(x["d"]) >= 0 else Color("ff9a8f"))
		d.custom_minimum_size.x = 70
		d.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		r.add_child(d)
		var pn := K.panel(K.flat(K.ASPHALT2, 10, 6))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(r)
		_box.add_child(pn)
