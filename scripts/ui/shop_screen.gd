## The shop: six offers of the day and what is always there. In-game currency only.
extends "res://scripts/ui/screen.gd"

const Shop := preload("res://scripts/data/shop.gd")

var _box: VBoxContainer


func build() -> void:
	curtain()
	top("МАГАЗИН", ["nuts", "volts", "octane", "scrap"])
	_box = K.col(10)
	var s := K.scroll(_box)
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page.add_child(s)
	refresh(["*"])


func refresh(_k: Array) -> void:
	if p.is_empty():
		return
	_show_wallet()
	K.clear(_box)
	var t: int = app.net.now()
	var h := K.row(12)
	h.add_child(K.head("ПРЕДЛОЖЕНИЯ ДНЯ", 24, K.YELLOW))
	h.add_child(K.text("обновятся через %s" % Clock.text(Clock.day_left(t)), 18, K.DUST))
	_box.add_child(h)
	var day: Array = Shop.daily(p["id"], Clock.day(t))
	_box.add_child(_shelf(day, true))
	_box.add_child(K.head("ВСЕГДА ЕСТЬ", 24, K.PAINT))
	_box.add_child(_shelf(Shop.ALWAYS, false))
	_box.add_child(K.para("Платежей в игре нет: вольты дают за квесты, лиги, альянс и первую победу дня.", 17, K.DUST))


func _shelf(list: Array, once: bool) -> Control:
	var g := K.row(10)
	for x in list:
		var sold: bool = once and x["id"] in p["shop"]["got"]
		var v := K.col(6, BoxContainer.ALIGNMENT_CENTER)
		var pics := K.row(4, BoxContainer.ALIGNMENT_CENTER)
		for k in x["give"]:
			pics.add_child(K.item(k, 78 if x["give"].size() == 1 else 58))
		pics.custom_minimum_size.y = 80
		v.add_child(pics)
		if x["give"].size() == 1:
			var l := K.head(K.num(x["give"].values()[0]), 24)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			v.add_child(l)
		var names: Array = x["give"].keys().map(func(k): return Items.name_of(k) + (" ×%d" % int(x["give"][k]) if x["give"].size() > 1 else ""))
		var nm := K.para(", ".join(names), 16, K.DUST)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nm.custom_minimum_size.y = 42
		v.add_child(nm)
		var b: Button
		if sold:
			b = K.button("Куплено", "dark", Callable(), 18)
			b.disabled = true
			b.custom_minimum_size.y = 64
		else:
			b = K.price("Купить", x["cost"], "yellow", func():
				var r: Dictionary = await app.act("buy", {"id": x["id"]}, "buy")
				if r.has("got"):
					app.rewards(r["got"], "КУПЛЕНО"), 18)
		b.custom_minimum_size.x = 0
		v.add_child(K.fill(K.gap(), false, true))
		v.add_child(b)
		var pn := K.panel(K.flat(K.ASPHALT2, 14, 10))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.modulate.a = 0.55 if sold else 1.0
		pn.add_child(v)
		K.fill(pn)
		g.add_child(pn)
	return g
