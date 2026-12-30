## Letters from the game: season results, the cup, the welcome present.
extends RefCounted

const K := preload("res://scripts/ui/kit.gd")
const Clock := preload("res://scripts/rules/clock.gd")

var app
var box: VBoxContainer


func open(a) -> void:
	app = a
	box = K.col(8)
	var s := K.scroll(box)
	s.custom_minimum_size = Vector2(760, 440)
	app.window("ПОЧТА", s, [
		K.button("Удалить прочитанные", "dark", func():
			await app.act("mail_del")
			fill(), 19),
		K.button("Забрать всё", "green", func(): _take("all"), 22)], 760)
	fill()
	# "Read" marks, without touching presents: the badge on the button goes away.


func fill() -> void:
	if not is_instance_valid(box):
		return
	K.clear(box)
	var list: Array = app.net.profile["mail"]
	if list.is_empty():
		box.add_child(K.para("Писем нет.", 21, K.DUST))
	for m in list:
		var r := K.row(12)
		var t := K.col(4)
		t.add_child(K.head(m["title"], 21, K.PAINT if m["new"] or not m["got"] else K.DUST))
		t.add_child(K.para(m["text"], 17, K.DUST, 0))
		t.add_child(K.text(Clock.ago(app.net.now() - int(m["at"])), 14, Color(K.DUST, 0.7)))
		r.add_child(K.fill(t))
		for k in m["give"]:
			var i := K.tile(k, m["give"][k], 40)
			i.modulate.a = 0.4 if m["got"] else 1.0
			r.add_child(i)
		if not m["got"]:
			var b := K.button("Забрать", "green", func(): _take(m["id"]), 19)
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			r.add_child(b)
		var pn := K.panel(K.flat(K.ASPHALT2, 12, 12))
		pn.mouse_filter = Control.MOUSE_FILTER_PASS
		pn.add_child(r)
		box.add_child(pn)


func _take(id: String) -> void:
	var r: Dictionary = await app.act("mail", {"id": id})
	fill()
	if r.has("got") and not r["got"].is_empty():
		app.rewards(r["got"])
