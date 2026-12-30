## The whole client against a real server: first launch, every screen and window,
## the buttons on them, a race of each kind. The picture is not checked here,
## script errors are (docker/godot.sh fails the test on any).
extends SceneTree
const App := preload("res://scripts/app.gd")

var port := "8098"
var app
var pid := 0
var good := 0
var bad := 0
var at := ""


func ok(what: String, cond: bool, note := "") -> void:
	at = what
	if cond:
		good += 1
	else:
		bad += 1
		print("  FAIL ", what, " ", note)


func wait(sec: float) -> void:
	await create_timer(sec).timeout


func until(f: Callable, sec := 8.0) -> bool:
	for i in int(sec / 0.05):
		if f.call():
			return true
		await wait(0.05)
	return false


## Every control of a tree that a finger can press.
func buttons(n: Node) -> Array:
	var out := []
	for c in n.get_children():
		if c.is_queued_for_deletion():
			continue
		if c is Button and not c.disabled and c.is_visible_in_tree():
			out.append(c)
		out.append_array(buttons(c))
	return out


func press(n: Node, text: String) -> bool:
	for b in buttons(n):
		if b.text.begins_with(text):
			b.pressed.emit()
			return true
	# Price buttons and cards keep their words inside.
	for b in buttons(n):
		for l in b.find_children("*", "Label", true, false):
			if l.text.begins_with(text):
				b.pressed.emit()
				return true
	return false


## Parts of the walk; tests/play_test.gd takes the races.
func plan() -> Array:
	return [_hub, _garage, _boxes, _parts, _rest, _ally]


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	var todo := plan()
	OS.set_environment("GF_PORT", port)
	OS.set_environment("GF_DATA", "/tmp/gf_ui_%d" % OS.get_process_id())
	OS.set_environment("GF_DEV", "1")
	OS.set_environment("GF_SPEED", "8")
	pid = OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", "res://scripts/server/server.gd"])
	create_timer(70.0).timeout.connect(func():
		print("  FAIL time is over at: ", at)
		_end(1))
	await wait(1.0)
	var c := ConfigFile.new()
	c.set_value("game", "server", "ws://127.0.0.1:%s/ws" % port)
	c.save("user://gearfang.cfg")
	root.size = Vector2i(1280, 720)
	app = App.new()
	root.add_child(app)
	ok("first launch", await until(func(): return app.name_ == "start"))
	for id in ["turtle", "hopper", "hedgehog", "bee"]:
		app.screen._choose(id)
		await wait(0.05)
	# -- the keyboard of a phone, then a break of the line while the name is typed --
	app.screen._choose("hopper")
	var nick: LineEdit = app.screen._name
	app.fake_keys = 430.0
	touch(nick.get_global_rect().get_center())
	await wait(0.6)
	ok("a tap opens the field", nick.has_focus() and nick.is_editing())
	var low: float = nick.get_global_rect().end.y + app.ui.offset.y
	ok("the field is above the keyboard", low <= 290.0 and low > 150.0, str(low))
	type("Я")
	await wait(0.1)
	ok("letters come into it", nick.text == "Я", nick.text)
	touch(app.screen._go.get_global_rect().get_center() + app.ui.offset)
	ok("the button beside it is pressed where it is seen", await until(func(): return app.toasts.get_child_count() > 0))
	var word: float = app.toasts.global_position.y + app.over.offset.y
	ok("the answer is in sight", word > 60.0 and word < 120.0, str(word))
	ok("the field is still open", nick.has_focus() and app.ui.offset.y < 0.0)
	type("щик")
	await wait(0.1)
	ok("typing goes on", nick.text == "Ящик", nick.text)
	app.fake_keys = 0.0
	await wait(0.6)
	ok("and the plates come back", app.ui.offset.y == 0.0 and app.over.offset.y == 0.0, str(app.ui.offset.y))
	app.fake_keys = -1.0
	var was: Control = app.screen
	app.net._ws.close()
	ok("the line is lost", await until(func(): return app._link != null))
	ok("the line is back", await until(func(): return app._link == null))
	ok("the name and the car stay", is_instance_valid(was) and app.screen == was and was.pick == "hopper" and was._name.text == "Ящик")
	app.screen._choose("bee")
	await until(func(): return app.toasts.get_child_count() == 0)
	app.screen._name.text = "Я"
	await app.screen._start()
	ok("short name is refused", app.name_ == "start" and app.toasts.get_child_count() > 0)
	app.screen._name.text = "Тестер"
	app.screen._start()
	ok("the garage opens", await until(func(): return app.name_ == "hub"))
	await wait(0.3)
	for f in todo:
		var from := Time.get_ticks_msec()
		await f.call()
		print("  %s: %.1f s, orphans %d" % [f.get_method(), (Time.get_ticks_msec() - from) / 1000.0, Node.get_orphan_node_ids().size()])
	await wait(0.2)
	ok("no forgotten nodes", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) == 0, str(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)))
	for i in Node.get_orphan_node_ids():
		var x: Node = instance_from_id(i)
		print("  orphan ", x, " ", x.get("text"), " ", x.get("texture").resource_path if x.get("texture") != null else "", " children ", x.get_child_count())
	_end(0)


func _end(code: int) -> void:
	OS.kill(pid)
	print("ui: %d passed, %d failed" % [good, bad])
	quit(1 if bad + code > 0 else 0)


func _hub() -> void:
	var s = app.screen
	await app.act("dev_give", {"what": {"nuts": 900000, "volts": 20000, "octane": 9000, "scrap": 5000, "carbon": 900, "titan": 400, "blueprint": 200, "key_port": 40, "key_named": 12,
		"key_rust": 12, "crate1": 12, "crate2": 10, "crate3": 6, "donor_common": 6, "donor_rare": 6, "donor_epic": 6, "donor_legendary": 6, "badge": 5000}})
	ok("level from the main screen", press(s, "УЛУЧШИТЬ"))
	await wait(0.3)
	ok("level is two", int(app.profile["cars"]["bee"]["lvl"]) == 2, str(app.profile["cars"]["bee"]["lvl"]))
	for w in [func(): s._boosters(), func(): s._friends(), func(): s._train(), func(): s.about("volts"), func(): s.Settings.new().open(app), func(): s.Mail.new().open(app)]:
		w.call()
		await wait(0.12)
		ok("window opens", app.popups.size() == 1)
		app.close_popup()
	s._boosters()
	await wait(0.1)
	ok("a booster is chosen", press(app.over, "Закись"))
	await wait(0.3)
	ok("booster is on the car", "nos" in app.profile["boost"], str(app.profile["boost"]))
	app.close_all()
	s.Mail.new().open(app)
	await wait(0.1)
	press(app.over, "Забрать всё")
	await wait(0.3)
	ok("a letter gives a present", app.popups.size() == 2, str(app.popups.size()))
	app.close_all()
	s.Settings.new().open(app)
	await wait(0.1)
	press(app.over, "Стрелки")
	ok("controls are kept", app.cfg_get("steer", "") == "arrows")
	press(app.over, "Ползунок")
	press(app.over, "Перенести")
	await wait(0.3)
	ok("transfer code", app.popups.size() == 2)
	app.close_all()
	s._claim_step()
	await wait(0.2)
	app.close_all()


func _garage() -> void:
	app.go("garage")
	await wait(0.15)
	var s = app.screen
	for i in 4:
		s.tab = i
		s._panel()
		await wait(0.05)
	s.tab = 0
	s._panel()
	press(s, "+8")
	ok("ten levels need a star", await until(func(): return int(app.profile["cars"]["bee"]["lvl"]) == 10, 2.0), str(app.profile["cars"]["bee"]["lvl"]))
	await wait(0.2)
	ok("new ability is shown", app.popups.size() == 1)
	app.close_all()
	s.tab = 1
	s._panel()
	press(s, "ПОВЫСИТЬ")
	await wait(0.2)
	press(app.over, "Повысить")
	ok("a star for donors", await until(func(): return int(app.profile["cars"]["bee"]["star"]) == 2, 2.0))
	s.tab = 2
	s._panel()
	press(s, "УЛУЧШИТЬ")
	ok("ability grows", await until(func(): return int(app.profile["cars"]["bee"]["ab"][0]) == 2, 2.0))
	s.tab = 3
	s._panel()
	press(s, "Такси")
	ok("new paint", await until(func(): return app.profile["cars"]["bee"]["paint"] == "f2b705", 2.0))
	s._pick("phoenix")
	await wait(0.1)
	ok("a car that is not there", s.id == "phoenix")


## Letters from the keyboard, to whatever has the focus.
func type(s: String) -> void:
	for c in s:
		var e := InputEventKey.new()
		e.unicode = c.unicode_at(0)
		e.pressed = true
		root.push_input(e, true)


## A real click at a point of the screen.
func touch(at: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = at
		e.global_position = at
		root.push_input(e, true)


func _boxes() -> void:
	app.go("boxes")
	await wait(0.15)
	var s = app.screen
	for k in ["rusty", "named", "port"]:
		s.kind = k
		s.refresh(["*"])
		await wait(0.05)
	s._open(1)
	ok("one container", await until(func(): return not s._opening and s._stage != null, 9.0))
	await wait(0.1)
	if not press(s._stage, "Ещё"):
		press(s._stage, "НА ЗВЁЗДЫ")
	await wait(0.2)
	ok("back to the list", s.page.visible)
	s._open(10)
	# Real touches: a few to go on, then on "Пропустить". The last touch must not
	# close the table that opens under it.
	for i in 160:
		await wait(0.05)
		if not s._opening:
			break
		var at := Vector2(640, 360)
		if i >= 60 and is_instance_valid(s._skip_btn):
			at = s._skip_btn.get_global_rect().get_center()
		touch(at)
	await wait(0.2)
	ok("ten containers", app.popups.size() == 1)
	press(app.over, "Все разобрать")
	await wait(0.1)
	press(app.over, "Готово")
	await wait(0.4)
	app.close_all()
	ok("cars in the garage", app.profile["cars"].size() > 3, str(app.profile["cars"].size()))


func _parts() -> void:
	app.go("parts")
	await wait(0.15)
	var s = app.screen
	for c in ["crate1", "crate2", "crate3"]:
		await s._crate(c)
		await wait(0.1)
		app.close_all()
	ok("parts from crates", app.profile["parts"].size() == 26 or app.profile["parts"].size() > 20, str(app.profile["parts"].size()))
	press(s, "Поставить лучшее")
	ok("parts are fitted", await until(func(): return app.profile["parts"].values().any(func(q): return q["car"] == s.id), 2.0))
	s.sel = app.profile["parts"].keys()[0]
	s.refresh(["*"])
	press(s, "УЛУЧШИТЬ")
	ok("a part grows", await until(func(): return int(app.profile["parts"][s.sel]["level"]) >= 1, 2.0))
	s.slot = "engine"
	s.brand = "volta"
	s.refresh(["*"])
	s.slot = ""
	s.brand = ""
	s.refresh(["*"])
	press(s, "Разобрать")
	await wait(0.05)
	var n: int = app.profile["parts"].size()
	press(s, "Разобрать ")
	await wait(0.4)
	ok("spare parts are taken apart", app.profile["parts"].size() < n or n == 0, "%d of %d" % [app.profile["parts"].size(), n])
	app.close_all()


func _rest() -> void:
	app.go("quests")
	await wait(0.1)
	var s = app.screen
	ok("the present of the day", s.tab == 2)
	press(s, "Забрать подарок")
	await wait(0.3)
	ok("present is taken", int(app.profile["cal"]["i"]) == 1)
	app.close_all()
	for i in 3:
		s.tab = i
		s.refresh(["*"])
		await wait(0.05)
	app.go("shop")
	await wait(0.1)
	press(app.screen, "Купить")
	await wait(0.3)
	ok("bought in the shop", app.popups.size() == 1)
	app.close_all()
	app.go("top")
	for i in 3:
		app.screen._open(i)
		await wait(0.15)


func _ally() -> void:
	app.go("ally")
	await wait(0.4)
	var s = app.screen
	s._create()
	await wait(0.1)
	var f: Array = app.over.find_children("*", "LineEdit", true, false)
	f[0].text = "Тихий ход"
	f[1].text = "ТХД"
	press(app.over, "СОЗДАТЬ")
	ok("an alliance is made", await until(func(): return not s.ally.is_empty(), 3.0))
	await wait(0.2)
	for i in 5:
		s.tab = i
		s.draw_()
		await wait(0.1)
	s.tab = 1
	s.draw_()
	s._say.text = "Всем привет"
	s._say.text_submitted.emit("")
	ok("a message in the chat", await until(func(): return s.ally["chat"].any(func(m): return m["text"] == "Всем привет"), 2.0))
	s.tab = 2
	s.draw_()
	press(s, "Внести")
	ok("a gift to the alliance", await until(func(): return int(s.ally["xp"]) > 0, 2.0))
	app.close_all()
	s.tab = 4
	s.draw_()
	press(s, "Купить")
	await wait(0.3)
	app.close_all()
	s._edit()
	await wait(0.1)
	press(app.over, "Сохранить")
	await wait(0.3)
	s._card(s.ally["members"][0])
	await wait(0.3)
	ok("a member's card", app.popups.size() == 1, str(app.popups.size()))
	app.close_all()


func _races() -> void:
	app.go("hub")
	await wait(0.1)
	await app.act("lobby_new")
	app.go("lobby")
	await wait(0.3)
	ok("a room", not app.lobby.is_empty() and app.name_ == "lobby")
	press(app.screen, "Каньон")
	await wait(0.2)
	press(app.screen, "Позвать")
	await wait(0.2)
	press(app.screen, "НА СТАРТ")
	ok("a race with bots starts", await until(func(): return app.race != null and app.race.started, 9.0))
	await wait(1.0)
	ok("messages move the cars", app.race != null and app.race.sim.tick > 20, str(app.race.sim.tick if app.race else -1))
	app.race.hud._begin(1, app.race.hud.btns["fire"]["c"])
	app.race.hud._begin(2, Vector2(200, 500))
	await wait(0.2)
	app.race.hud._end(1)
	app.race.hud._end(2)
	ok("the result after the finish", await until(func(): return app.name_ == "result", 25.0))
	await wait(0.4)
	app.go("hub")
	await wait(0.2)
	app.search()
	await wait(0.4)
	ok("search is on", app._search != null)
	ok("a ranked race", await until(func(): return app.race != null and app.race.started, 12.0))
	await wait(0.5)
	app.back()
	await wait(0.2)
	press(app.over, "Уйти")
	ok("leaving a race", await until(func(): return app.race == null, 2.0))
	await wait(0.3)
	# The connection breaks, and the server knows nothing about our race and our room any more.
	app.search()
	ok("one more race", await until(func(): return app.race != null and app.race.started, 12.0))
	app.net.ask("race_leave")
	await wait(0.2)
	app.net._ws.close()
	ok("a race that is gone is closed", await until(func(): return app.race == null and app.name_ == "hub", 8.0), app.name_)
	await app.act("lobby_new")
	app.go("lobby")
	await wait(0.2)
	var code: String = app.lobby.get("code", "")
	app.net._ws.close()
	await until(func(): return not app.net.online, 3.0)
	await until(func(): return app.net.online, 8.0)
	await wait(0.3)
	ok("the room waits for us", code != "" and app.name_ == "lobby" and app.lobby.get("code", "") == code, "%s %s" % [app.name_, app.lobby])
	app.go("garage")
	await wait(0.2)
	app.back()
	await wait(0.2)
	ok("from the room to the garage and back", app.name_ == "lobby" and app.lobby.get("code", "") == code)
	app.go("hub")
	await wait(0.2)
	ok("the main screen leaves the room", app.lobby.is_empty() and not (await app.net.ask("lobby_set", {"bots": true})).has("ok"))
	app.lobby = {"code": "1234", "host": app.profile["id"], "track": "port", "bots": true, "seats": []}
	app.go("lobby")
	await wait(0.2)
	app.net._ws.close()
	ok("a room that is gone is closed", await until(func(): return app.name_ == "hub", 8.0), app.name_)
	await wait(0.2)
	app.train("snow", "bee")
	ok("training", await until(func(): return app.race != null and app.race.local, 4.0))
	app.race.auto = true
	for i in 12:
		await wait(0.05)
		for q in 40:
			if app.race != null and not app.race._done:
				app.race._tick()
	ok("training goes on", app.race != null and app.race.sim.time > 5.0, str(app.race.sim.time if app.race else -1))
	app.race.finished = true
	app.back()
	await wait(0.2)
