## Another driver's card: car, power, parts, results.
extends RefCounted

const K := preload("res://scripts/ui/kit.gd")
const Cars := preload("res://scripts/data/cars.gd")
const Gear := preload("res://scripts/data/gear.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const Leagues := preload("res://scripts/data/leagues.gd")
const Clock := preload("res://scripts/rules/clock.gd")


static func open(app, id: String, extra: Array = []) -> void:
	var r: Dictionary = await app.net.ask("player", {"id": id})
	if r.has("err"):
		app.toast(r["err"], true)
		return
	var x: Dictionary = r["player"]
	var c: Dictionary = x["c"]
	var l := Leagues.of(int(x["mmr"]))
	var row := K.row(20)
	var a := K.col(8)
	var pl := K.number_plate(x["nick"], Color(Leagues.ALL[l]["color"]), 30, x["tag"] if x["tag"] != "" else "GF")
	pl.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	a.add_child(pl)
	a.add_child(K.thumb(x["car"], 300))
	var h := K.row(10)
	h.add_child(K.head(Cars.CARS[x["car"]]["name"], 26, Cars.color(x["car"]).lightened(0.2)))
	h.add_child(K.stars(int(c["star"]), 1, 20))
	h.add_child(K.head("УР %d" % int(c["lvl"]), 20, K.DUST))
	a.add_child(h)
	row.add_child(a)
	var b := K.col(9)
	b.custom_minimum_size.x = 290
	var m := K.row(10)
	m.add_child(K.icon("league_%d" % (l + 1), 56, Color.WHITE))
	var mv := K.col(-2)
	mv.add_child(K.head(K.num(x["mmr"]), 28))
	mv.add_child(K.text("лучший %s" % K.num(x["best"]), 16, K.DUST))
	m.add_child(mv)
	b.add_child(m)
	for q in [["ui_power", "Мощь", K.num(x["power"])], ["ui_garage", "Машин в гараже", str(int(x["cars"]))], ["ui_flag", "Гонок", K.num(x["race"])],
			["ui_crown", "Побед", "%s (%d%%)" % [K.num(x["win"]), int(100.0 * int(x["win"]) / maxf(1.0, int(x["race"])))]], ["ui_clock", "В игре", "сейчас" if x["online"] else Clock.ago(app.net.now() - int(x["seen"]))]]:
		var s := K.row(8)
		s.add_child(K.icon(q[0], 24, K.DUST))
		s.add_child(K.fill(K.text(q[1], 18, K.DUST)))
		s.add_child(K.head(q[2], 19))
		b.add_child(s)
	var ps := K.row(6)
	var fitted: Array = x["parts"].duplicate()
	fitted.sort_custom(func(m1, m2): return Gear.SLOTS.find(m1["slot"]) < Gear.SLOTS.find(m2["slot"]))
	for q in fitted:
		var col: Color = Cars.RARITY_COLORS[q["rarity"]]
		var t := K.panel(K.flat(col.darkened(0.45), 8, 3, 2, col))
		t.mouse_filter = Control.MOUSE_FILTER_PASS
		t.tooltip_text = "%s +%d" % [Gear.title(q), int(q["level"])]
		t.add_child(K.item(q["slot"], 36))
		ps.add_child(t)
	b.add_child(ps)
	row.add_child(b)
	app.window("ВОДИТЕЛЬ", row, extra, 640)
