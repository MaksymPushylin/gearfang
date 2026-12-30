## A room for friends: the code, six places, the track, bots.
extends "res://scripts/ui/screen.gd"

const Tracks := preload("res://scripts/data/tracks.gd")

var _box: HBoxContainer


func build() -> void:
	curtain()
	top("КОМНАТА", [])
	_box = K.row(18)
	K.fill(_box, true, true)
	page.add_child(_box)
	refresh(["*"])


func refresh(_k: Array) -> void:
	K.clear(_box)
	var l: Dictionary = app.lobby
	if l.is_empty():
		_box.add_child(empty("Заходим в комнату"))
		return
	var host: bool = l["host"] == p["id"]
	var a := K.col(12)
	a.custom_minimum_size.x = 400
	_box.add_child(a)
	a.add_child(K.text("Код для друзей", 19, K.DUST))
	var cr := K.row(12)
	cr.add_child(K.number_plate(l["code"], K.BLUE, 48, "GF"))
	cr.add_child(K.tool("ui_copy", func():
		DisplayServer.clipboard_set(l["code"])
		app.toast("Код скопирован"), 60))
	a.add_child(cr)
	if p["ally"] != "":
		a.add_child(K.button("Позвать альянс", "blue", func():
			var r: Dictionary = await app.act("lobby_call")
			if not r.has("err"):
				app.toast("Приглашение отправлено в чат"), 21, "ui_alliance"))
	a.add_child(K.para("Награды и рейтинг в этой комнате не меняются.", 17, K.DUST, 380))
	a.add_child(K.fill(K.gap(), false, true))
	if host:
		a.add_child(K.button("НА СТАРТ", "green", func(): app.act("lobby_go"), 38, "ui_flag"))
	else:
		a.add_child(K.para("Гонку начнёт хозяин комнаты.", 21, K.PAINT, 380))
	var b := K.col(12)
	K.fill(b, true, true)
	_box.add_child(b)
	var g := K.grid(3, 10)
	for i in 6:
		var s: Dictionary = l["seats"][i] if i < l["seats"].size() else {}
		var v := K.col(4, BoxContainer.ALIGNMENT_CENTER)
		if s.is_empty():
			v.add_child(K.center(K.icon("ui_bot" if l["bots"] else "ui_plus", 60, Color(1, 1, 1, 0.25))))
			v.add_child(K.center(K.text("Бот" if l["bots"] else "Свободно", 18, K.DUST)))
		else:
			v.add_child(K.center(K.thumb(s["car"], 170)))
			var r := K.row(6, BoxContainer.ALIGNMENT_CENTER)
			if s["id"] == l["host"]:
				r.add_child(K.icon("ui_crown", 22, K.YELLOW))
			r.add_child(K.text(s["nick"], 19, K.PAINT, 650))
			v.add_child(r)
			var q := K.row(4, BoxContainer.ALIGNMENT_CENTER)
			if s.get("away", false):
				q.add_child(K.text("Нет связи", 18, K.RED.lightened(0.25)))
				v.modulate.a = 0.6
			else:
				q.add_child(K.icon("ui_power", 20, K.YELLOW))
				q.add_child(K.head(K.num(s["power"]), 18, K.YELLOW))
			v.add_child(q)
		var pn: Control
		if s.get("id", "") == p["id"]:
			# My own place opens the garage: another car can be taken without leaving the room.
			v.mouse_filter = Control.MOUSE_FILTER_IGNORE
			pn = K.card(v, func(): app.go("garage"), K.ASPHALT2, Color(K.YELLOW, 0.75), 10, 14)
			var ic := K.icon("ui_garage", 26, K.DUST)
			pn.add_child(ic)
			ic.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
			ic.position = Vector2(-38, 10)
		else:
			pn = K.panel(K.flat(K.ASPHALT2 if not s.is_empty() else Color(1, 1, 1, 0.04), 14, 10, 2, Color(1, 1, 1, 0.12)))
			pn.add_child(v)
		pn.custom_minimum_size.y = 178
		K.fill(pn)
		g.add_child(pn)
	b.add_child(g)
	b.add_child(K.text("Трасса", 19, K.DUST))
	var tr := K.row(8)
	for id in Tracks.ORDER:
		var t := K.button(Tracks.TRACKS[id]["name"], "yellow" if l["track"] == id else "dark", func(): app.act("lobby_set", {"track": id}), 20)
		t.disabled = not host and l["track"] != id
		tr.add_child(t)
	b.add_child(tr)
	var bt := K.row(10)
	var on: bool = l["bots"]
	var bb := K.button("Боты на свободных местах: %s" % ("да" if on else "нет"), "dark", func(): app.act("lobby_set", {"bots": not on}), 19)
	bb.disabled = not host
	bt.add_child(bb)
	b.add_child(bt)
