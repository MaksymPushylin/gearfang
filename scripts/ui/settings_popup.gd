## Settings: sound, controls, picture, account transfer, server address.
extends RefCounted

const K := preload("res://scripts/ui/kit.gd")
const Shop := preload("res://scripts/data/shop.gd")

var app


func open(a) -> void:
	app = a
	var l := K.col(12)
	l.custom_minimum_size.x = 390
	l.add_child(_slider("Звуки", "sound", 0.9))
	l.add_child(_slider("Музыка", "music", 0.6))
	l.add_child(_pick("Руль", "steer", [["wheel", "Ползунок"], ["arrows", "Стрелки"]], "wheel"))
	l.add_child(_pick("Графика", "quality", [[-1, "Авто"], [0, "Просто"], [1, "Средне"], [2, "Красиво"]], -1))
	if app.phone():
		l.add_child(_pick("Вибрация", "vibro", [[true, "Есть"], [false, "Нет"]], true))
	if app.demo:
		app.window("НАСТРОЙКИ", l, [], 420)
		return
	var two := K.row(26)
	two.add_child(l)
	var r := K.col(12)
	r.custom_minimum_size.x = 390
	two.add_child(r)
	var me: Dictionary = app.net.profile
	r.add_child(K.text("Ваш номерной знак", 18, K.DUST))
	r.add_child(K.number_plate(me["nick"], K.BLUE, 28, "GF"))
	r.add_child(K.button("Сменить имя" + ("" if int(me.get("renamed", 0)) == 0 else ": %d вольт" % int(Shop.NICK_COST["volts"])), "dark", _nick, 19))
	r.add_child(K.button("Перенести аккаунт", "dark", _code, 19))
	r.add_child(K.button("Адрес сервера", "dark", app.ask_server, 19))
	r.add_child(K.text("Версия %s, связь %d мс" % [str(app.build.get("version", "для разработки")), app.net.ping], 16, K.DUST))
	if app.net.dev:
		var d := HFlowContainer.new()
		d.add_theme_constant_override("h_separation", 6)
		d.add_theme_constant_override("v_separation", 6)
		for x in [["+ всё", "dev_give", {"what": {"nuts": 100000, "volts": 5000, "octane": 2000, "scrap": 2000, "carbon": 400, "titan": 200, "blueprint": 60, "key_port": 20, "key_named": 20, "key_rust": 20, "crate1": 10, "crate2": 10, "crate3": 5, "donor_common": 5, "donor_rare": 5, "donor_epic": 5, "donor_legendary": 3, "badge": 500}}],
				["Рейтинг +400", "dev_mmr", {"n": int(me["mmr"]) + 400}], ["Уровень 20", "dev_level", {"n": 20}], ["+1 день", "dev_shift", {"sec": 86400}]]:
			d.add_child(K.button(x[0], "ghost", func():
				await app.act(x[1], x[2], "reward")
				app.toast("Готово"), 15))
		r.add_child(K.text("Кнопки для проверки игры", 16, K.DUST))
		r.add_child(d)
	app.window("НАСТРОЙКИ", two, [], 830)


func _slider(name: String, key: String, def: float) -> Control:
	var r := K.row(14)
	var t := K.text(name, 20)
	t.custom_minimum_size.x = 100
	r.add_child(t)
	var s := HSlider.new()
	s.max_value = 1.0
	s.step = 0.05
	s.value = app.cfg_get(key, def)
	s.custom_minimum_size = Vector2(250, 40)
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var bg := K.flat(Color(0, 0, 0, 0.45), 6, 0)
	bg.content_margin_top = 6
	bg.content_margin_bottom = 6
	var on := K.flat(K.YELLOW, 6, 0)
	s.add_theme_stylebox_override("slider", bg)
	s.add_theme_stylebox_override("grabber_area", on)
	s.add_theme_stylebox_override("grabber_area_highlight", on)
	var g := GradientTexture2D.new()
	g.width = 34
	g.height = 34
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	g.gradient = Gradient.new()
	g.gradient.offsets = PackedFloat32Array([0.0, 0.88, 1.0])
	g.gradient.colors = PackedColorArray([K.PAINT, K.PAINT, Color(K.PAINT, 0.0)])
	s.add_theme_icon_override("grabber", g)
	s.add_theme_icon_override("grabber_highlight", g)
	s.value_changed.connect(func(v: float):
		app.cfg_set(key, v)
		app.audio.levels(app.cfg_get("sound", 0.9), app.cfg_get("music", 0.6)))
	s.drag_ended.connect(func(_c): app.audio.play("click"))
	r.add_child(s)
	return r


func _pick(name: String, key: String, of: Array, def) -> Control:
	var v := K.col(6)
	v.add_child(K.text(name, 20))
	var r := K.row(6)
	v.add_child(r)
	var draw := func(self_: Callable) -> void:
		K.clear(r)
		for x in of:
			r.add_child(K.button(x[1], "yellow" if app.cfg_get(key, def) == x[0] else "dark", func():
				app.cfg_set(key, x[0])
				self_.call(self_), 18))
	draw.call(draw)
	return v


func _nick() -> void:
	var f := K.field("От 3 до 14 знаков", app.net.profile["nick"], 14)
	app.window("НОВОЕ ИМЯ", f, [K.button("Сохранить", "green", func():
		var r: Dictionary = await app.act("nick", {"nick": f.text}, "equip")
		if not r.has("err"):
			app.close_all()
			app.toast("Имя изменено"), 22)])


func _code() -> void:
	var r: Dictionary = await app.act("code_new")
	if r.has("err"):
		return
	var v := K.col(14)
	v.add_child(K.center(K.head(r["code"], 64, K.YELLOW)))
	v.add_child(K.para("На новом телефоне выберите «У меня уже есть аккаунт» и введите этот код. Он действует 15 минут и только один раз.", 20, K.PAINT, 500))
	app.window("ПЕРЕНОС АККАУНТА", v, [K.button("Скопировать", "blue", func():
		DisplayServer.clipboard_set(r["code"])
		app.toast("Код скопирован"), 22)])
