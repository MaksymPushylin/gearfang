## The demo of the browser page: no server, any car, any track, a race to the
## finish and back to the choice.
extends "res://tests/ui_test.gd"

const Cars := preload("res://scripts/data/cars.gd")
const Tracks := preload("res://scripts/data/tracks.gd")


func _run() -> void:
	create_timer(60.0).timeout.connect(func():
		print("  FAIL time is over at: ", at)
		_done(1))
	root.size = Vector2i(1280, 720)
	app = App.new()
	app.demo = true
	root.add_child(app)
	ok("the demo opens by itself", await until(func(): return app.name_ == "demo" and app._cover == null))
	ok("nobody calls a server", app.net._ws == null and app.net.url == "")
	await wait(0.2)
	for id in Cars.ORDER:
		app.screen._choose(id)
		await wait(0.03)
		ok("%s fits" % id, _fits(), "%s" % app.screen.page.get_global_rect())
		ok("%s stands in the garage" % id, app.garage.car_id == id)
	for id in Tracks.ORDER:
		app.screen._drive(id)
		await wait(0.03)
		ok("the words about %s fit" % id, _fits())
	# -- a finger: the car, the track, the race --
	touch(_place("Лис"))
	await wait(0.1)
	ok("a tap takes a car", app.screen.car == "fox")
	touch(_place("Каньон"))
	await wait(0.1)
	ok("a tap takes a track", app.screen.track == "canyon")
	app.back()
	ok("there is no way back from here", app.name_ == "demo")
	touch(_place("ГОНКА"))
	ok("the race starts", await until(func(): return app.race != null and app._cover == null, 6.0))
	ok("with this car on this track", app.race.me.model == "fox" and app.race.sim.track.id == "canyon")
	ok("keys are written on the buttons", app.race.hud._caps)
	var was: float = app.rivals
	await _finish()
	ok("the result", app.name_ == "result")
	var place: int = app.screen.args["place"]
	ok("the next race is as hard as this one was easy", signf(app.rivals - was) == (1.0 if place == 1 else (-1.0 if place > 3 else 0.0)), "place %d, %.2f" % [place, app.rivals])
	await wait(0.2)
	ok("the way to the source", _place("Код на GitHub") != Vector2.ZERO)
	touch(_place("Ещё раз"))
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
	touch(_place("Другая машина"))
	ok("another car or track", await until(func(): return app.name_ == "demo", 3.0), app.name_)
	# -- settings without an account --
	app.screen.Settings.new().open(app)
	await wait(0.1)
	ok("settings", app.popups.size() == 1 and _place("Перенести", app.over) == Vector2.ZERO and _place("Стрелки", app.over) != Vector2.ZERO)
	press(app.over, "Стрелки")
	press(app.over, "Ползунок")
	app.close_all()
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


## The middle of a button or a card with these words.
func _place(text: String, where: Node = null) -> Vector2:
	for b in buttons(where if where != null else app.screen):
		if b.text.begins_with(text):
			return b.get_global_rect().get_center()
		for l in b.find_children("*", "Label", true, false):
			if l.text.begins_with(text):
				return b.get_global_rect().get_center()
	return Vector2.ZERO
