## First launch: a name and one of four cars.
extends "res://scripts/ui/screen.gd"

var pick := "bee"
var _name: LineEdit
var _cards: HBoxContainer
var _info: VBoxContainer
var _go: Button


func build() -> void:
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.colors = PackedColorArray([Color(0.06, 0.07, 0.1, 0.0), Color(0.06, 0.07, 0.1, 0.9)])
	g.fill_from = Vector2(0.35, 0)
	g.fill_to = Vector2(0.75, 0)
	shade.texture = g
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	move_child(shade, 0)
	app.garage.shot("start")
	var r := K.row(0)
	K.fill(r, true, true)
	page.add_child(r)
	var left := K.col(4)
	K.fill(left, true, true)
	var logo := K.icon("logo", 250)
	logo.custom_minimum_size = Vector2(330, 110)
	logo.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	left.add_child(logo)
	r.add_child(left)
	var v := K.col(14)
	v.custom_minimum_size.x = 640
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	r.add_child(v)
	v.add_child(K.head("ВЫБЕРИТЕ ПЕРВУЮ МАШИНУ", 32))
	_cards = K.row(10)
	v.add_child(_cards)
	_info = K.col(8)
	var pn := K.panel(K.flat(Color(K.ASPHALT, 0.9), 14, 16))
	pn.custom_minimum_size.y = 176
	pn.add_child(_info)
	v.add_child(pn)
	v.add_child(K.text("Имя на номерном знаке", 19, K.DUST))
	var line := K.row(12)
	_name = K.field("От 3 до 14 знаков", "", 14)
	K.fill(_name)
	line.add_child(_name)
	_go = K.button("В гараж", "green", _start, 26)
	_go.custom_minimum_size.x = 190
	line.add_child(_go)
	v.add_child(line)
	v.add_child(K.button("У меня уже есть аккаунт", "ghost", _code, 18))
	_choose("bee")


func _choose(id: String) -> void:
	pick = id
	app.garage.show_car(id)
	K.clear(_cards)
	for c in Cars.STARTERS:
		var col := K.col(2)
		col.add_child(K.center(K.head(Cars.CARS[c]["name"], 20)))
		col.add_child(K.thumb(c, 130))
		col.add_child(K.center(K.text(Cars.CLASS_NAMES[Cars.CARS[c]["cls"]], 16, K.DUST)))
		var b := K.card(col, func(): _choose(c), K.ASPHALT2, K.YELLOW if c == id else Color(1, 1, 1, 0.12), 9, 12)
		b.custom_minimum_size.x = 152
		_cards.add_child(b)
	K.clear(_info)
	var d: Dictionary = Cars.CARS[id]
	_info.add_child(K.para(d["lore"], 19, K.PAINT, 590))
	var cls: String = d["cls"]
	var a := K.row(8)
	a.add_child(K.icon({"sprint": "ui_sprint", "tank": "ui_tank", "drift": "ui_drift_class", "gun": "ui_gun_class"}[cls], 26, K.YELLOW))
	a.add_child(K.para(Cars.CLASS_DESC[cls], 18, K.DUST, 540))
	_info.add_child(a)
	var ab: String = d["ab"][0]
	var b2 := K.row(8)
	b2.add_child(K.icon("ab_" + str(Abil.ALL[ab]["icon"]), 26, K.YELLOW))
	b2.add_child(K.para("%s, с 5 уровня. %s" % [Abil.ALL[ab]["name"], Abil.text(ab, 1)], 18, K.DUST, 540))
	_info.add_child(b2)


func _start() -> void:
	_go.disabled = true
	var r: Dictionary = await app.net.register(_name.text.strip_edges(), pick)
	if is_instance_valid(_go):
		_go.disabled = false
	if r.has("err"):
		app.toast(r["err"], true)
		app.audio.play("error")


func _code() -> void:
	var v := K.col(12)
	v.add_child(K.para("Код переноса: на старом телефоне откройте «Настройки», «Перенести аккаунт».", 19, K.DUST, 500))
	var f := K.field("Код из 8 знаков", "", 8)
	v.add_child(f)
	app.window("ВХОД ПО КОДУ", v, [K.button("Войти", "green", func():
		var r: Dictionary = await app.net.use_code(f.text.strip_edges().to_upper())
		if r.has("err"):
			app.toast(r["err"], true), 22)])


func refresh(_k: Array) -> void:
	pass
