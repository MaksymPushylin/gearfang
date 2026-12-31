## Bricks of the interface: colours, fonts, plates, buttons, chips. Everything
## over the 3D picture looks like road signs and number plates (docs/ART.md).
extends RefCounted

const SignBox := preload("res://scripts/ui/sign_box.gd")
const Items := preload("res://scripts/data/items.gd")
const Cars := preload("res://scripts/data/cars.gd")
const Gear := preload("res://scripts/data/gear.gd")

const INK := Color("14181f")
const ASPHALT := Color("232934")
const ASPHALT2 := Color("313947")
const PAINT := Color("f4f2ea")
const DUST := Color("b9bec6")
const BLUE := Color("1f5fb8")
const GREEN := Color("1e9e5a")
const YELLOW := Color("f5b80a")
const RED := Color("d5342b")

static var app                     # app.gd
static var _tex := {}
static var _plate: Font
static var _body := {}


# ----------------------------------------------------------------- fonts --
static func plate() -> Font:
	if _plate == null:
		var p := "res://assets/fonts/GearfangPlate.ttf"
		_plate = load(p) if ResourceLoader.exists(p) else body(700)
	return _plate


static func body(weight := 450) -> Font:
	if not _body.has(weight):
		var back := FontVariation.new()
		back.base_font = load("res://assets/fonts/commissioner-cyrillic-wght.woff2")
		back.variation_opentype = {"weight": weight}
		var f := FontVariation.new()
		f.base_font = load("res://assets/fonts/commissioner-latin-wght.woff2")
		f.variation_opentype = {"weight": weight}
		f.fallbacks = [back]
		_body[weight] = f
	return _body[weight]


# -------------------------------------------------------------- pictures --
static func tex(path: String) -> Texture2D:
	if not _tex.has(path):
		_tex[path] = load(path) if ResourceLoader.exists(path) else null
	return _tex[path]


## Pictogram: "ui_garage", "ab_boost", "league_1", "em_3", "set_volta".
static func icon(name: String, px := 32.0, c := PAINT) -> TextureRect:
	return picture("res://assets/ui/%s.svg" % name, px, c)


static func picture(path: String, px: float, c := Color.WHITE) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(px, px)
	t.modulate = c
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## Coloured picture of a thing: a currency, a key, a crate, a part.
static func item(key: String, px := 36.0) -> TextureRect:
	return picture("res://assets/items/icons/%s.png" % key, px)


static func thumb(car: String, w := 160.0) -> TextureRect:
	var t := picture("res://assets/cars/thumbs/%s.png" % car, w)
	t.custom_minimum_size = Vector2(w, w * 0.625)
	return t


# ------------------------------------------------------------------ text --
static func text(s: String, size := 20, c := PAINT, weight := 450) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_override("font", body(weight))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func para(s: String, size := 19, c := DUST, width := 0.0) -> Label:
	var l := text(s, size, c)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_constant_override("line_spacing", 1)
	if width > 0.0:
		l.custom_minimum_size.x = width
	return l


## Headlines, numbers, buttons: the plate typeface, capitals.
static func head(s: String, size := 30, c := PAINT) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_override("font", plate())
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func num(n) -> String:
	var v := int(n)
	if v >= 10000000:
		return str(TranslationServer.translate("%dМ")) % (v / 1000000)
	if v >= 100000:
		return str(TranslationServer.translate("%dК")) % (v / 1000)
	var s := str(absi(v))
	var out := ""
	var gap := str(TranslationServer.translate(" ", "number"))
	for i in s.length():
		if i > 0 and (s.length() - i) % 3 == 0:
			out += gap
		out += s[i]
	return ("-" if v < 0 else "") + out


## 1 гонка, 2 гонки, 5 гонок
static func many(n: int, one: String, few: String, lots: String) -> String:
	var a := absi(n) % 100
	var b := a % 10
	if a > 10 and a < 20:
		return lots
	return one if b == 1 else (few if b >= 2 and b <= 4 else lots)


static func time(sec: float) -> String:
	return "%d:%05.2f" % [int(sec / 60.0), fmod(sec, 60.0)] if sec > 0.0 else "—"


# ----------------------------------------------------------------- boxes --
static func flat(c: Color, radius := 14, pad := 16, border := 0, bc := Color.WHITE) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(radius)
	s.content_margin_left = pad
	s.content_margin_right = pad
	s.content_margin_top = pad
	s.content_margin_bottom = pad
	if border > 0:
		s.set_border_width_all(border)
		s.border_color = bc
	return s


static func panel(style: StyleBox = null) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", style if style != null else flat(Color(ASPHALT, 0.94)))
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	return p


static func row(sep := 10, align := BoxContainer.ALIGNMENT_BEGIN) -> HBoxContainer:
	var b := HBoxContainer.new()
	b.add_theme_constant_override("separation", sep)
	b.alignment = align
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return b


static func col(sep := 10, align := BoxContainer.ALIGNMENT_BEGIN) -> VBoxContainer:
	var b := VBoxContainer.new()
	b.add_theme_constant_override("separation", sep)
	b.alignment = align
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return b


static func grid(n: int, sep := 10) -> GridContainer:
	var g := GridContainer.new()
	g.columns = n
	g.add_theme_constant_override("h_separation", sep)
	g.add_theme_constant_override("v_separation", sep)
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return g


static func gap(w := 0.0, h := 0.0) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func fill(c: Control, x := true, y := false) -> Control:
	if x:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if y:
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c


static func scroll(inner: Control, across := false) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER if across else ScrollContainer.SCROLL_MODE_DISABLED
	s.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED if across else ScrollContainer.SCROLL_MODE_SHOW_NEVER
	inner.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(inner)
	s.scroll_deadzone = 14
	return s


static func clear(n: Node) -> void:
	for c in n.get_children():
		n.remove_child(c)
		c.queue_free()


static func center(c: Control) -> CenterContainer:
	var b := CenterContainer.new()
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(c)
	return b


# --------------------------------------------------------------- buttons --
const KINDS := {
	"blue": [BLUE, PAINT], "green": [GREEN, PAINT], "yellow": [YELLOW, INK], "red": [RED, PAINT],
	"dark": [ASPHALT2, DUST], "white": [PAINT, INK], "ghost": [Color(1, 1, 1, 0.08), DUST],
}


## A button that looks like a road sign. cb gets nothing.
static func button(s: String, kind := "blue", cb := Callable(), size := 22, ic := "") -> Button:
	var b := Button.new()
	b.text = s
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", plate())
	b.add_theme_font_size_override("font_size", size)
	paint_button(b, kind)
	if ic != "":
		b.icon = tex("res://assets/ui/%s.svg" % ic)
		b.expand_icon = true
		b.add_theme_constant_override("icon_max_width", int(size * 1.35))
		b.add_theme_constant_override("h_separation", 8)
	if cb.is_valid():
		b.pressed.connect(func():
			if app != null:
				app.audio.play("click")
			cb.call())
	return b


static func paint_button(b: Button, kind: String) -> void:
	var c: Color = KINDS[kind][0]
	var ink: Color = KINDS[kind][1]
	var shadow := kind != "ghost"
	b.add_theme_stylebox_override("normal", SignBox.new(c, Color(ink, 0.9 if kind != "dark" else 0.35), 12, 2, 4.0, shadow))
	b.add_theme_stylebox_override("hover", SignBox.new(c.lightened(0.07), Color(ink, 0.95 if kind != "dark" else 0.45), 12, 2, 4.0, shadow))
	b.add_theme_stylebox_override("pressed", SignBox.new(c.darkened(0.16), Color(ink, 0.8 if kind != "dark" else 0.35), 12, 2, 5.0, false))
	b.add_theme_stylebox_override("disabled", SignBox.new(Color("3a414d"), Color(1, 1, 1, 0.12), 12, 2, 4.0, false))
	for n in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color", "icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_focus_color"]:
		b.add_theme_color_override(n, ink if kind != "dark" else PAINT)
	b.add_theme_color_override("font_disabled_color", Color(1, 1, 1, 0.35))
	b.add_theme_color_override("icon_disabled_color", Color(1, 1, 1, 0.35))


## A square button with a pictogram.
static func tool(ic: String, cb: Callable, px := 56.0, kind := "dark") -> Button:
	var b := button("", kind, cb, 20)
	b.custom_minimum_size = Vector2(px, px)
	var i := icon(ic, px * 0.56, KINDS[kind][1] if kind != "dark" else PAINT)
	i.set_anchors_preset(Control.PRESET_CENTER)
	i.offset_left = -px * 0.28
	i.offset_top = -px * 0.28
	i.offset_right = px * 0.28
	i.offset_bottom = px * 0.28
	b.add_child(i)
	return b


## A price button: "Улучшить" with what it costs under it.
static func price(s: String, cost: Dictionary, kind: String, cb: Callable, size := 22, own := {}) -> Button:
	var b := button("", kind, cb, size)
	var v := col(0, BoxContainer.ALIGNMENT_CENTER)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	var h := head(s, size, KINDS[kind][1] if kind != "dark" else PAINT)
	h.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(h)
	var r := row(12, BoxContainer.ALIGNMENT_CENTER)
	var wide := 0.0
	for k in cost:
		var have := int(own.get(k, app.net.profile.get("wallet", {}).get(k, 0) if app != null else 0))
		var p := row(3)
		p.add_child(item(k, 24))
		var t := num(cost[k])
		p.add_child(head(t, 18, (KINDS[kind][1] if kind != "dark" else PAINT) if have >= int(cost[k]) else (Color("a3120a") if kind in ["yellow", "white"] else Color("ff9a8f"))))
		wide += 30.0 + t.length() * 11.0 + 12.0
		r.add_child(p)
	v.add_child(r)
	b.add_child(v)
	b.custom_minimum_size = Vector2(maxf(wide + 34.0, s.length() * size * 0.62 + 44.0), size + 48.0)
	return b


# ---------------------------------------------------------------- pieces --
static func stars(n: int, base := 1, px := 20.0) -> HBoxContainer:
	var r := row(1)
	for i in 6:
		var on := i < n
		var s := icon("ui_star" if on else "ui_star_empty", px, YELLOW if on else Color(1, 1, 1, 0.25))
		r.add_child(s)
	return r


## Rarity on a small coloured plate.
static func tag(s: String, c: Color, size := 16, ink := PAINT) -> PanelContainer:
	var p := panel(flat(c, 6, 0))
	var st: StyleBoxFlat = p.get_theme_stylebox("panel")
	st.content_margin_left = 9
	st.content_margin_right = 9
	st.content_margin_top = 3
	st.content_margin_bottom = 3
	p.add_child(head(s, size, ink))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


## The plate of a window: the same enamel sign, with more air inside than a button has.
static func frame(ink := Color(1, 1, 1, 0.22)) -> SignBox:
	var s := SignBox.new(ASPHALT, ink, 18, 2, 6.0)
	s.content_margin_left = 22
	s.content_margin_right = 22
	s.content_margin_top = 14
	s.content_margin_bottom = 22
	return s


## European number plate: a coloured strip and black characters.
static func number_plate(s: String, strip := BLUE, size := 30, mark := "") -> PanelContainer:
	var p := panel(flat(PAINT, 8, 0, 2, INK))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var r := row(0)
	var st := panel(flat(strip, 5, 0))
	var sb: StyleBoxFlat = st.get_theme_stylebox("panel")
	sb.corner_radius_top_right = 0
	sb.corner_radius_bottom_right = 0
	st.custom_minimum_size = Vector2(size * 0.72, size * 1.45)
	st.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := head(mark, maxi(14, int(size * 0.42)), PAINT)
	m.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	m.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	st.add_child(m)
	r.add_child(st)
	var t := head(s, size, INK)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var pad := MarginContainer.new()
	pad.add_theme_constant_override("margin_left", int(size * 0.35))
	pad.add_theme_constant_override("margin_right", int(size * 0.4))
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pad.add_child(t)
	r.add_child(pad)
	p.add_child(r)
	return p


static func bar(v: float, c := GREEN, h := 12.0, back := Color(0, 0, 0, 0.4)) -> ProgressBar:
	var b := ProgressBar.new()
	b.show_percentage = false
	b.max_value = 1.0
	b.step = 0.001
	b.value = clampf(v, 0.0, 1.0)
	b.custom_minimum_size.y = h
	var f := flat(c, int(h * 0.5), 0)
	var g := flat(back, int(h * 0.5), 0)
	b.add_theme_stylebox_override("fill", f)
	b.add_theme_stylebox_override("background", g)
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return b


## Icon with an amount: a chip of the wallet, a reward, a price.
static func amount(key: String, n, px := 34.0, size := 22, c := PAINT) -> HBoxContainer:
	var r := row(5)
	r.add_child(item(key, px))
	var l := head(num(n), size, c)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	r.add_child(l)
	return r


## A row of rewards; every one is a small tile with the amount under it.
static func rewards(give: Dictionary, px := 52.0, sep := 8) -> HBoxContainer:
	var r := row(sep, BoxContainer.ALIGNMENT_CENTER)
	for k in give:
		r.add_child(tile(k, give[k], px))
	return r


static func tile(key: String, n, px := 52.0) -> Control:
	var p := panel(flat(Color(ASPHALT2, 0.95), 10, 5))
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	p.tooltip_text = Items.name_of(key)
	var v := col(0, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(center(item(key, px)))
	var l := head(num(n), int(px * 0.34), PAINT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	p.add_child(v)
	p.custom_minimum_size.x = px + 16
	return p


## A line of text on a button that reacts to touch: cards in lists.
static func card(inner: Control, cb := Callable(), c := ASPHALT2, border := Color.TRANSPARENT, pad := 10, radius := 12) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	for st in ["normal", "hover", "pressed", "disabled"]:
		var f := flat({"normal": c, "hover": c.lightened(0.05), "pressed": c.darkened(0.12), "disabled": c}[st], radius, pad, 3 if border.a > 0.0 else 0, border)
		b.add_theme_stylebox_override(st, f)
	var m := MarginContainer.new()
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		m.add_theme_constant_override("margin_" + side, pad)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(inner)
	b.add_child(m)
	# A Button does not grow with its children by itself.
	var fit := func() -> void: b.custom_minimum_size = b.custom_minimum_size.max(m.get_combined_minimum_size())
	m.minimum_size_changed.connect(fit)
	b.ready.connect(fit)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	if cb.is_valid():
		b.pressed.connect(func():
			if app != null:
				app.audio.play("click")
			cb.call())
	else:
		b.disabled = true
	return b


## Tabs as a row of signs. cb(i)
static func tabs(names: Array, now: int, cb: Callable, size := 20) -> HBoxContainer:
	var r := row(6)
	for i in names.size():
		var b := button(names[i], "yellow" if i == now else "dark", func(): cb.call(i), size)
		r.add_child(b)
	return r


static func field(hint: String, value := "", max_len := 20) -> LineEdit:
	var e := LineEdit.new()
	e.placeholder_text = hint
	e.text = value
	e.max_length = max_len
	e.add_theme_font_override("font", body(550))
	e.add_theme_font_size_override("font_size", 24)
	e.add_theme_color_override("font_color", INK)
	e.add_theme_color_override("caret_color", INK)
	e.add_theme_color_override("font_placeholder_color", Color(INK, 0.45))
	var s := flat(PAINT, 8, 12, 2, INK)
	e.add_theme_stylebox_override("normal", s)
	e.add_theme_stylebox_override("focus", flat(PAINT, 8, 12, 3, BLUE))
	e.custom_minimum_size.y = 52
	return e


static func rarity_color(r: String) -> Color:
	return Cars.RARITY_COLORS[r]
