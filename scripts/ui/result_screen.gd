## After the race: the table, what was earned, how the rating moved.
extends "res://scripts/ui/screen.gd"

const Leagues := preload("res://scripts/data/leagues.gd")
const Tracks := preload("res://scripts/data/tracks.gd")
const Player := preload("res://scripts/ui/player_popup.gd")


func build() -> void:
	curtain()
	var x: Dictionary = args
	var local: bool = x.get("local", false)
	var rank: bool = x.get("mode", "") == "rank"
	var place := int(x["place"])
	var r := K.row(22)
	K.fill(r, true, true)
	page.add_child(r)
	# -- left: place, table --
	var l := K.col(8)
	K.fill(l, true, true)
	r.add_child(l)
	var h := K.row(16)
	h.add_child(K.head(tr("%d МЕСТО" % place), 62, K.YELLOW if place == 1 else K.PAINT))
	var hv := K.col(0, BoxContainer.ALIGNMENT_CENTER)
	hv.add_child(K.text(Tracks.TRACKS[x["track"]]["name"], 20, K.DUST))
	hv.add_child(K.text("Demo" if app.demo else "Тренировка" if local else ("Рейтинговая гонка" if rank else "Гонка с друзьями"), 17, K.DUST))
	h.add_child(hv)
	l.add_child(h)
	for q in x["table"]:
		l.add_child(_row(q, int(q["idx"]) == int(x["you"]), local))
	l.add_child(K.fill(K.gap(), false, true))
	l.add_child(_stat(x["stat"]))
	# -- right: rating, rewards, buttons --
	var v := K.col(12)
	v.custom_minimum_size.x = 430
	r.add_child(v)
	if rank:
		v.add_child(_rating(x))
		var g := K.panel(K.flat(K.ASPHALT, 16, 14))
		var gv := K.col(10)
		gv.add_child(K.head("НАГРАДА", 21, K.DUST))
		var f := HFlowContainer.new()
		f.add_theme_constant_override("h_separation", 8)
		f.add_theme_constant_override("v_separation", 8)
		for k in x["give"]:
			f.add_child(K.tile(k, x["give"][k], 50))
		gv.add_child(f)
		if x.has("first_win"):
			var w := K.row(10)
			w.add_child(K.icon("ui_crown", 30, K.YELLOW))
			w.add_child(K.fill(K.text("Первая победа дня", 19, K.YELLOW, 650)))
			for k in x["first_win"]:
				w.add_child(K.amount(k, x["first_win"][k], 28, 19))
			gv.add_child(w)
		g.add_child(gv)
		v.add_child(g)
	elif app.demo:
		v.add_child(K.para("This is a demo: a race against bots, without a server. The full game has car upgrades, containers, rankings, alliances and races against real people.", 19, K.DUST, 420))
		v.add_child(K.button("Code on GitHub", "dark", app.source, 20, "ui_link"))
	else:
		v.add_child(K.para("В тренировке и гонках с друзьями рейтинг и награды не меняются.", 19, K.DUST, 420))
	v.add_child(K.fill(K.gap(), false, true))
	if rank:
		v.add_child(K.button("Ещё гонка", "green", app.search, 34, "ui_flag"))
	elif local:
		v.add_child(K.button("Ещё раз", "green", func(): app.train(x["track"], app.trained), 34, "ui_refresh"))
	elif not app.lobby.is_empty():
		v.add_child(K.button("В комнату", "green", func(): app.go("lobby"), 34))
	v.add_child(K.button("Another car or track" if app.demo else "В гараж", "blue" if rank or local else "dark", app.home, 24))
	app.audio.play("win" if place == 1 else ("podium" if place <= 3 else "lose"))
	if x.has("league"):
		_league.call_deferred(x)


func refresh(_k: Array) -> void:
	pass


func _row(q: Dictionary, mine: bool, local: bool) -> Control:
	var r := K.row(10)
	var ink := K.INK if mine else K.PAINT
	var n := K.head(str(int(q["place"])), 26, ink)
	n.custom_minimum_size.x = 34
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	r.add_child(n)
	r.add_child(K.thumb(q["model"], 74))
	var t := K.text(("[%s] " % q["tag"] if q.get("tag", "") != "" else "") + str(q["nick"]), 20, ink, 650)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	t.clip_text = true
	r.add_child(K.fill(t))
	if q["bot"]:
		r.add_child(K.icon("ui_bot", 22, Color(ink, 0.55)))
	for s in [["ui_bolt", q.get("hits", q.get("stat", {}).get("hits", 0))], ["ui_skull", q.get("wrecks", q.get("stat", {}).get("wrecks", 0))]]:
		var w := K.row(3)
		w.custom_minimum_size.x = 52
		w.add_child(K.icon(s[0], 20, Color(ink, 0.6)))
		w.add_child(K.head(str(int(s[1])), 19, ink))
		r.add_child(w)
	var tm := K.head(K.time(float(q["time"])), 21, ink)
	tm.custom_minimum_size.x = 92
	tm.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	r.add_child(tm)
	var cb := Callable()
	if not local and not q["bot"] and not mine:
		cb = func(): Player.open(app, q["pid"])
	var b := K.card(r, cb, K.YELLOW if mine else K.ASPHALT2, Color.TRANSPARENT, 5, 10)
	return b


func _stat(s: Dictionary) -> Control:
	var r := K.row(8)
	for q in [["ui_crown", "Обгоны", s["overtakes"]], ["ui_bolt", "Урон", s["dmg"]], ["ui_drift", "Дрифт, м", s["drift"]], ["ui_nitro", "Нитро", s["nitro"]], ["ui_power", "Способности", s["abil"]], ["ui_skull", "Аварии", s["wrecked"]]]:
		var v := K.col(0, BoxContainer.ALIGNMENT_CENTER)
		v.add_child(K.center(K.head(K.num(q[2]), 24)))
		v.add_child(K.center(K.text(q[1], 14, K.DUST)))
		var pn := K.panel(K.flat(Color(K.ASPHALT, 0.9), 10, 8))
		pn.add_child(v)
		K.fill(pn)
		r.add_child(pn)
	return r


## Rating before and after on the scale of the league.
func _rating(x: Dictionary) -> Control:
	var now := int(x["mmr"])
	var d := int(x["delta"])
	var l := Leagues.of(now)
	var pn := K.panel(K.flat(K.ASPHALT, 16, 14))
	var r := K.row(14)
	r.add_child(K.icon("league_%d" % (l + 1), 84, Color.WHITE))
	var v := K.col(5)
	v.add_child(K.text("Лига «%s»" % Leagues.ALL[l]["name"], 18, K.DUST))
	var n := K.row(10)
	var num := K.head(K.num(now - d), 38)
	n.add_child(num)
	n.add_child(K.head("%+d" % d, 28, Color("8dffb0") if d >= 0 else Color("ff9a8f")))
	v.add_child(n)
	var lo := int(Leagues.ALL[l]["min"])
	var hi := int(Leagues.ALL[l + 1]["min"]) if l + 1 < Leagues.ALL.size() else lo + 1000
	var b := K.bar(float(now - d - lo) / float(hi - lo), Color(Leagues.ALL[l]["color"]).lightened(0.1), 12)
	b.custom_minimum_size.x = 280
	v.add_child(b)
	if x.get("insured", false):
		v.add_child(K.text("Страховка: потеря вдвое меньше", 16, Color("8dffb0")))
	elif l + 1 < Leagues.ALL.size():
		v.add_child(K.text("До лиги «%s»: %d" % [Leagues.ALL[l + 1]["name"], hi - now], 16, K.DUST))
	r.add_child(v)
	pn.add_child(r)
	var t := create_tween()
	t.tween_interval(0.5)
	t.tween_method(func(q: float):
		num.text = K.num(int(round(q)))
		b.value = clampf((q - lo) / float(hi - lo), 0.0, 1.0), float(now - d), float(now), 0.9)
	return pn


func _league(x: Dictionary) -> void:
	var l := int(x["league"])
	var v := K.col(14, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(K.center(K.icon("league_%d" % (l + 1), 190, Color.WHITE)))
	v.add_child(K.center(K.head("ЛИГА «%s»" % str(Leagues.ALL[l]["name"]).to_upper(), 40, Color(Leagues.ALL[l]["color"]).lightened(0.3))))
	v.add_child(K.center(K.rewards(x.get("league_give", {}), 64)))
	var opened := []
	for t in Tracks.ORDER:
		if int(Tracks.TRACKS[t]["league"]) == l:
			opened.append("«%s»" % Tracks.TRACKS[t]["name"])
	if not opened.is_empty():
		v.add_child(K.center(K.text("Новая трасса: " + ", ".join(opened), 21, K.PAINT, 600)))
	app.window("НОВАЯ ЛИГА", v, [K.button("Отлично", "green", app.close_popup, 24)], 520)
	app.audio.play("star_up")
