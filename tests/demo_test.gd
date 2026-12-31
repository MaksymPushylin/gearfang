## The demo of the browser page: no server, any car, any track, a race to the
## finish and back to the choice. All of it in English, without a single Russian letter.
extends "res://tests/ui_test.gd"

const Cars := preload("res://scripts/data/cars.gd")
const Tracks := preload("res://scripts/data/tracks.gd")
const Abil := preload("res://scripts/data/abilities.gd")
const En := preload("res://scripts/data/en.gd")
const Gear := preload("res://scripts/data/gear.gd")
const K := preload("res://scripts/ui/kit.gd")

var _ru := RegEx.create_from_string("[А-Яа-яЁё]")


## The same program that can be told it runs on a phone.
class Guest extends "res://scripts/app.gd":
	var touchy := false

	func phone() -> bool:
		return touchy or super()


func _run() -> void:
	create_timer(60.0).timeout.connect(func():
		print("  FAIL time is over at: ", at)
		_done(1))
	root.size = Vector2i(1280, 720)
	ok("the game itself is not translated", tr("ФИНИШ") == "ФИНИШ" and K.num(12345) == "12 345")
	app = Guest.new()
	app.demo = true
	root.add_child(app)
	_english("the first words", app._cover)
	_words()
	ok("the demo opens by itself", await until(func(): return app.name_ == "demo" and app._cover == null))
	ok("nobody calls a server", app.net._ws == null and app.net.url == "")
	await wait(0.2)
	for id in Cars.ORDER:
		app.screen._choose(id)
		await wait(0.03)
		ok("%s fits" % id, _fits(), "%s" % app.screen.page.get_global_rect())
		ok("%s stands in the garage" % id, app.garage.car_id == id)
		_english(id)
	for id in Tracks.ORDER:
		app.screen._drive(id)
		await wait(0.03)
		ok("the words about %s fit" % id, _fits())
		_english(id)
	# -- a finger: the car, the track, the race --
	touch(_place("Fox"))
	await wait(0.1)
	ok("a tap takes a car", app.screen.car == "fox")
	touch(_place("Canyon"))
	await wait(0.1)
	ok("a tap takes a track", app.screen.track == "canyon")
	app.back()
	ok("there is no way back from here", app.name_ == "demo")
	touch(_place("RACE"))
	_english("the words before the race", app._cover)
	ok("the race starts", await until(func(): return app.race != null and app._cover == null, 6.0))
	ok("with this car on this track", app.race.me.model == "fox" and app.race.sim.track.id == "canyon")
	ok("keys are written on the buttons", app.race.hud._caps)
	ok("everybody has an English name", app.race.sim.cars.all(func(c): return _ru.search(c.nick) == null))
	var was: float = app.rivals
	await _finish()
	ok("the result", app.name_ == "result")
	_english("the result")
	var place: int = app.screen.args["place"]
	ok("the next race is as hard as this one was easy", signf(app.rivals - was) == (1.0 if place == 1 else (-1.0 if place > 3 else 0.0)), "place %d, %.2f" % [place, app.rivals])
	await wait(0.2)
	ok("the way to the source", _place("Code on GitHub") != Vector2.ZERO)
	touch(_place("Race again"))
	ok("once more", await until(func(): return app.race != null and app._cover == null, 6.0))
	ok("the car and the track are the same", app.race.me.model == "fox" and app.race.sim.track.id == "canyon")
	app.back()
	ok("leaving the race", await until(func(): return app.race == null and app.name_ == "demo", 3.0), app.name_)
	ok("the choice is kept", app.screen.car == "fox" and app.screen.track == "canyon" and app.garage.car_id == "fox")
	# -- the end of a race leads to the choice too --
	app.train("port", "bee")
	await until(func(): return app.race != null and app._cover == null, 6.0)
	await _finish()
	await wait(0.2)
	touch(_place("Another car"))
	ok("another car or track", await until(func(): return app.name_ == "demo", 3.0), app.name_)
	# -- settings without an account --
	app.screen.Settings.new().open(app)
	await wait(0.1)
	ok("settings", app.popups.size() == 1 and _place("Arrows", app.over) != Vector2.ZERO and _shown(app.over).size() == 11, str(_shown(app.over)))
	_english("the settings", app.over)
	press(app.over, "Стрелки")
	press(app.over, "Ползунок")
	app.close_all()
	app.touchy = true
	app.screen.Settings.new().open(app)
	await wait(0.1)
	ok("a phone can stop shaking", _place("Off", app.over) != Vector2.ZERO)
	_english("the settings of a phone", app.over)
	app.close_all()
	app.touchy = false
	await wait(0.2)
	ok("nobody has called a server", app.net._ws == null)
	ok("no forgotten nodes", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, str(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)))
	_done(0)


func _done(code: int) -> void:
	print("demo: %d passed, %d failed" % [good, bad])
	quit(1 if bad + code > 0 else 0)


## The computer drives, many times faster than the clock.
func _finish() -> void:
	app.race.auto = true
	for i in 400:
		for q in 60:
			if app.race != null and not app.race._done:
				app.race._tick()
		await process_frame
		if app.race == null or app.race._done:
			break
	ok("the race comes to its end", await until(func(): return app.name_ == "result", 5.0))


## Everything of the screen lies inside 1280 by 720.
func _fits() -> bool:
	return Rect2(0, 0, 1280, 720).encloses(app.screen.page.get_global_rect())


## The middle of a button or a card that shows these words.
func _place(text: String, where: Node = null) -> Vector2:
	for b in buttons(where if where != null else app.screen):
		if b.atr(b.text).begins_with(text):
			return b.get_global_rect().get_center()
		for l in b.find_children("*", "Label", true, false):
			if l.atr(l.text).begins_with(text):
				return b.get_global_rect().get_center()
	return Vector2.ZERO


## Everything a guest can read in a tree.
func _shown(n: Node) -> Array:
	var out := []
	if n.is_queued_for_deletion() or (n is CanvasItem and not n.visible):
		return out
	if (n is Label or n is Button) and n.text != "":
		out.append(n.atr(n.text))
	if n is Control and n.tooltip_text != "":
		out.append(n.atr(n.tooltip_text))
	for c in n.get_children():
		out.append_array(_shown(c))
	return out


func _english(what: String, where: Node = null) -> void:
	var all := _shown(where if where != null else app.screen)
	var left := all.filter(func(s): return _ru.search(s) != null)
	ok("%s: only English" % what, all.size() > 0 and left.is_empty(), str(left))


## The dictionary, and the words that are drawn by hand over the race.
func _words() -> void:
	var signs := RegEx.create_from_string("\\{\\w+\\}|%[ds]")
	var odd := []
	for s in En.WORDS:
		var a := signs.search_all(s).map(func(m): return m.get_string())
		var b := signs.search_all(En.WORDS[s]).map(func(m): return m.get_string())
		a.sort()
		b.sort()
		if a != b or _ru.search(En.WORDS[s]) != null or tr(s) != En.WORDS[s]:
			odd.append(s)
	ok("the numbers of the texts are all in place", odd.is_empty(), str(odd))
	var literal := RegEx.create_from_string("(tr\\()?\"([^\"]*[А-Яа-яЁё][^\"]*)\"")
	for f in ["hud", "race"]:
		for line in FileAccess.get_file_as_string("res://scripts/view/%s.gd" % f).split("\n"):
			for m in literal.search_all(line):
				var s := m.get_string(2)
				if m.get_string(1) == "" and not line.begins_with("const "):
					odd.append(s)
				# Places have an ending of their own each.
				for i in (range(1, 7) if s.to_lower() == "%d место" else [0]):
					if _ru.search(tr(s % i if i > 0 else s)) != null:
						odd.append(s)
	for q in Gear.PICKUPS.values():
		if _ru.search(tr(q["name"])) != null:
			odd.append(q["name"])
	ok("everything drawn over the race is translated", odd.is_empty(), str(odd))
	ok("numbers", K.num(12345) == "12,345" and K.num(250000) == "250K" and Abil.num(2.25) in ["2.2", "2.3"], "%s %s" % [K.num(12345), Abil.num(2.25)])
