## The game on the phone: connection, screens, windows over them, the 3D stage
## behind them, and the way into a race and back.
extends Node

const K := preload("res://scripts/ui/kit.gd")
const Net := preload("res://scripts/net/net.gd")
const Audio := preload("res://scripts/audio.gd")
const Race := preload("res://scripts/view/race.gd")
const Garage := preload("res://scripts/view/garage_view.gd")
const Dock := preload("res://scripts/view/dock_view.gd")
const Rules := preload("res://scripts/rules/garage.gd")
const Cars := preload("res://scripts/data/cars.gd")
const En := preload("res://scripts/data/en.gd")
const Tracks := preload("res://scripts/data/tracks.gd")

const CFG := "user://gearfang.cfg"
const SOURCE := "https://github.com/MaksymPushylin/gearfang"
const SCREENS := {
	"start": "res://scripts/ui/start_screen.gd", "hub": "res://scripts/ui/hub_screen.gd", "garage": "res://scripts/ui/garage_screen.gd",
	"parts": "res://scripts/ui/parts_screen.gd", "boxes": "res://scripts/ui/boxes_screen.gd", "ally": "res://scripts/ui/ally_screen.gd",
	"quests": "res://scripts/ui/quests_screen.gd", "top": "res://scripts/ui/top_screen.gd", "shop": "res://scripts/ui/shop_screen.gd",
	"result": "res://scripts/ui/result_screen.gd", "lobby": "res://scripts/ui/lobby_screen.gd",
	"demo": "res://scripts/ui/demo_screen.gd",
}

var net
var audio
var cfg := ConfigFile.new()
var stage: Node3D
var ui: CanvasLayer
var over: CanvasLayer
var toasts: VBoxContainer
var screen: Control
var name_ := ""
var stack: Array = []
var garage                         # garage_view.gd or null
var dock                           # dock_view.gd or null
var race                           # race.gd or null
var popups: Array = []
var lobby := {}
var build := {}
var demo := false                  # the demo in a browser: races against bots, no server
var trained := ""                  # the car of the last training race
var rivals := 0.62                 # the demo: cars of the bots against yours, 1.0 is as strong
var _link: Control
var _cover: Control
var _busy := 0
var _search: Control
var _auto := 1.0                   # how much automatic quality made the picture smaller
var _slow := 0.0                   # seconds of slow frames, counted against the good ones
var fake_keys := -1.0              # height of the phone's keyboard for tests and ?keys=400
var _up := 0.0                     # how far the plates are raised above it


func _ready() -> void:
	K.app = self
	get_tree().auto_accept_quit = false
	get_tree().quit_on_go_back = false
	cfg.load(CFG)
	var info = JSON.parse_string(FileAccess.get_file_as_string("res://build_info.json")) if FileAccess.file_exists("res://build_info.json") else null
	build = info if info is Dictionary else {}
	demo = demo or build.get("demo", false) or _query("demo") != ""
	if demo:
		En.on()
	stage = Node3D.new()
	add_child(stage)
	ui = CanvasLayer.new()
	ui.layer = 1
	add_child(ui)
	over = CanvasLayer.new()
	over.layer = 5
	add_child(over)
	toasts = K.col(8, BoxContainer.ALIGNMENT_CENTER)
	toasts.set_anchors_preset(Control.PRESET_CENTER_TOP)
	toasts.position = Vector2(-300, 84)
	toasts.custom_minimum_size = Vector2(600, 0)
	over.add_child(toasts)
	audio = Audio.new()
	add_child(audio)
	audio.levels(cfg_get("sound", 0.9), cfg_get("music", 0.6))
	net = Net.new()
	add_child(net)
	net.status.connect(_status)
	net.news.connect(_news)
	net.changed.connect(func(keys: Array):
		if screen != null and screen.has_method("refresh") and _busy == 0:
			screen.refresh(keys))
	picture()
	if _query("stat") != "":
		_stat()
	if _query("keys") != "":
		fake_keys = float(_query("keys"))
	cover("GEARFANG", "Заводим моторы")
	if _query("train") != "":
		# ?train=canyon opens a race against bots without any server.
		train.call_deferred(_query("train"), _query("car"))
		return
	if demo:
		# The plate with the logo is on the screen while the garage is being built.
		await get_tree().process_frame
		await get_tree().process_frame
		go("demo")
		uncover()
		return
	net.open(server_url(), cfg_get("token", ""))


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		back()
	elif what == NOTIFICATION_WM_CLOSE_REQUEST:
		get_tree().quit()
	elif what == NOTIFICATION_APPLICATION_PAUSED and audio != null:
		AudioServer.set_bus_mute(0, true)
	elif what == NOTIFICATION_APPLICATION_RESUMED and audio != null:
		AudioServer.set_bus_mute(0, false)
		net.wake()


## Escape goes back like the button of a phone; in a race the driver's panel does it.
func _unhandled_key_input(e: InputEvent) -> void:
	if race == null and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_ESCAPE:
		back()


# -------------------------------------------------------------- settings --
func cfg_get(key: String, def):
	return cfg.get_value("game", key, def)


func cfg_set(key: String, v) -> void:
	cfg.set_value("game", key, v)
	cfg.save(CFG)
	if key == "quality":
		_auto = 1.0
		picture()


## A setting from the address of the page, or from the command line: -- --train=port
func _query(key: String) -> String:
	if not OS.has_feature("web"):
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--%s=" % key):
				return a.get_slice("=", 1)
		return ""
	var v = JavaScriptBridge.eval("new URLSearchParams(location.search).get('%s') || ''" % key)
	return str(v) if v != null else ""


## ?stat=1 writes what the picture costs into the log every two seconds.
func _stat() -> void:
	while true:
		await get_tree().create_timer(2.0).timeout
		print("stat: %d fps, %d draws, %dk triangles, %d objects, %.0f MB textures, %.0f MB buffers, %d nodes" % [Engine.get_frames_per_second(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0,
			Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])


func server_url() -> String:
	var own := str(cfg_get("server", ""))
	if own != "":
		return own
	if OS.has_feature("web"):
		return str(JavaScriptBridge.eval("(location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws'"))
	var s := str(build.get("server", ""))
	return s if s != "" else "ws://127.0.0.1:8095/ws"


## A phone or a tablet: the app itself, or a browser on one. An iPad calls itself a
## Mac, but a Mac has no touch screen.
func phone() -> bool:
	return OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios") \
		or (OS.has_feature("web_macos") and DisplayServer.is_touchscreen_available())


## 0 low, 1 middle, 2 high
func quality() -> int:
	var q := int(cfg_get("quality", -1))
	return q if q >= 0 else (1 if phone() else 2)


## Size of the 3D picture against the screen, and smoothing of edges.
func picture() -> void:
	var v := get_viewport()
	v.scaling_3d_scale = [0.65, 0.85, 1.0][quality()] * _auto
	v.msaa_3d = Viewport.MSAA_DISABLED if quality() == 0 else Viewport.MSAA_2X


## Automatic quality: a phone or a browser that cannot keep 42 frames a second in a
## race draws the 3D world smaller, step by step.
func _process(delta: float) -> void:
	_lift(delta)
	if race == null or not (phone() or OS.has_feature("web")) or int(cfg_get("quality", -1)) >= 0:
		_slow = 0.0
		return
	_slow = maxf(0.0, _slow + (minf(delta, 0.1) if delta > 1.0 / 42.0 else -delta))
	if _slow > 3.0 and _auto > 0.62:
		_slow = 0.0
		_auto *= 0.86
		picture()


## The keyboard of the phone in the units of the screen, 0 when it is hidden.
func _keyboard() -> float:
	if fake_keys >= 0.0:
		return fake_keys
	if not DisplayServer.has_feature(DisplayServer.FEATURE_VIRTUAL_KEYBOARD):
		return 0.0
	return DisplayServer.virtual_keyboard_get_height() * get_viewport().get_visible_rect().size.y / maxf(1.0, DisplayServer.window_get_size().y)


## The keyboard covers the lower half of a phone: the plates go up until the field
## that is being filled is above it. While a finger is down they do not go back,
## otherwise a button slips away from under it.
func _lift(delta: float) -> void:
	var up := 0.0
	var h := _keyboard()
	if h > 0.0:
		var f := get_viewport().gui_get_focus_owner()
		if f is LineEdit:
			up = clampf(f.get_global_rect().end.y + 18.0 - (get_viewport().get_visible_rect().size.y - h), 0.0, h)
	if up == _up or (up < _up and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)):
		return
	_up = move_toward(_up, up, delta * 2400.0)
	ui.offset.y = -_up
	over.offset.y = -_up
	toasts.position.y = 84.0 + _up     # words of the game stay in sight


## The keyboard does not outlive the field it was opened for.
func _hide_keys(inside: Node) -> void:
	var f := get_viewport().gui_get_focus_owner()
	if f is LineEdit and inside.is_ancestor_of(f):
		f.release_focus()


func buzz(ms: int) -> void:
	if cfg_get("vibro", true) and phone():
		Input.vibrate_handheld(ms)


var profile: Dictionary:
	get: return net.profile


# --------------------------------------------------------------- network --
func _status(s: String) -> void:
	match s:
		"online":
			cfg_set("token", net.token)
			_offline(false)
			uncover()
			if race != null:
				# The race ended while there was no connection, or the server was restarted.
				if not race.local and not race.finished and not net.met.get("race", false):
					race.queue_free()
					race = null
					toast("Гонка закончилась, пока не было связи", true)
					go("hub")
			elif screen == null or name_ == "start":
				go("lobby" if str(net.met.get("room", "")) != "" else "hub")
			elif name_ == "lobby" and str(net.met.get("room", "")) == "":
				lobby = {}
				toast("Комната закрылась", true)
				go("hub")
		"new":
			_offline(false)
			uncover()
			# A break of the line must not wipe the name that is being typed.
			if name_ != "start" or screen == null:
				go("start")
		"offline":
			_search_off()
			if screen == null and race == null:
				cover("GEARFANG", "Сервер не отвечает, пробуем ещё раз", true)
			else:
				_offline(true)
		"old":
			cover("НУЖНО ОБНОВЛЕНИЕ", "Вышла новая версия игры. Установите её, и гонки продолжатся", true)
		"bye":
			cover("ВХОД С ДРУГОГО УСТРОЙСТВА", "Аккаунт открыт на другом телефоне", true)


func _offline(on: bool) -> void:
	if on and _link == null:
		var p := K.panel(K.flat(K.RED, 8, 8))
		p.add_child(K.text("Нет связи с сервером, подключаемся", 18, K.PAINT, 600))
		_link = K.center(p)
		_link.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		_link.offset_top = -50
		over.add_child(_link)
	elif not on and _link != null:
		_link.queue_free()
		_link = null


## Asks the server; a refusal is shown to the player. Buttons call it with await.
func act(op: String, args := {}, sound := "") -> Dictionary:
	_busy += 1
	var r: Dictionary = await net.ask(op, args)
	_busy -= 1
	if r.has("err"):
		toast(r["err"], true)
		audio.play("error")
	elif sound != "":
		audio.play(sound)
	if screen != null and screen.has_method("refresh"):
		screen.refresh(["*"])
	return r


func _news(m: Dictionary) -> void:
	match m["ev"]:
		"race": start_race(m)
		"result":
			if m.get("late", false):
				toast("Гонка закончилась: %d место, рейтинг %+d" % [m["place"], int(m.get("delta", 0))])
			else:
				finish_race(m)
		"lobby":
			lobby = m["lobby"]
			if name_ == "lobby" and screen != null:
				if lobby.is_empty():
					go("hub")
				else:
					screen.refresh(["*"])
		"emote":
			if race != null:
				race.hud.emote(m["idx"], m["i"])
		"chat", "ally":
			if m["ev"] == "chat" and str(m["msg"].get("pid", "")) != str(profile.get("id", "")):
				audio.play("chat", 0.5)
			if screen != null and screen.has_method("news"):
				screen.news(m)


# --------------------------------------------------------------- screens --
func go(to: String, args := {}, keep := true) -> void:
	close_all()
	if keep and name_ != "" and name_ != to and name_ in ["hub", "garage", "parts", "boxes", "ally", "quests", "top", "shop", "lobby"] and to != "hub":
		stack.append(name_)
	if to == "hub":
		stack.clear()
		# The garage can be visited from a room; the main screen means leaving it.
		if not lobby.is_empty():
			lobby = {}
			net.ask("lobby_leave")
	if screen != null:
		_hide_keys(screen)
		screen.queue_free()
		screen = null
	name_ = to
	if race == null:
		_scene(to)
	screen = load(SCREENS[to]).new()
	screen.app = self
	screen.args = args
	screen.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(screen)
	audio.play_music("music_menu")


func back() -> void:
	if not popups.is_empty():
		close_popup()
		return
	if race != null:
		_leave_race()
		return
	if _search != null:
		cancel_search()
		return
	if name_ == "hub":
		if OS.has_feature("mobile") and await confirm("Выйти из игры?", "Выйти", "red"):
			get_tree().quit()
		return
	if name_ == "lobby":
		act("lobby_leave")
	if name_ in ["start", "demo", ""]:
		return
	audio.play("back")
	var to: String = stack.pop_back() if not stack.is_empty() else "hub"
	go(to, {}, false)


# --------------------------------------------------------------- windows --
## Shows a control over everything, dimming what is behind.
func popup(c: Control, tap_out := true) -> Control:
	var o := ColorRect.new()
	o.color = Color(0.03, 0.04, 0.06, 0.72)
	o.set_anchors_preset(Control.PRESET_FULL_RECT)
	o.mouse_filter = Control.MOUSE_FILTER_STOP
	var m := K.center(c)
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	o.add_child(m)
	over.add_child(o)
	over.move_child(toasts, -1)
	popups.append(o)
	if tap_out:
		o.gui_input.connect(func(e: InputEvent):
			if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
				close_popup())
	c.pivot_offset = c.size * 0.5
	o.modulate.a = 0.0
	create_tween().tween_property(o, "modulate:a", 1.0, 0.12)
	return o


func close_popup() -> void:
	if popups.is_empty():
		return
	var o: Control = popups.pop_back()
	_hide_keys(o)
	o.emit_signal("closing") if o.has_signal("closing") else null
	o.queue_free()


func close_all() -> void:
	while not popups.is_empty():
		close_popup()


## A window with a headline, a body and buttons under it.
func window(title: String, body: Control, buttons: Array = [], width := 560.0) -> Control:
	var p := K.panel(K.frame(Color(1, 1, 1, 0.22)))
	var v := K.col(16)
	v.custom_minimum_size.x = width
	var top := K.row(10)
	top.add_child(K.fill(K.head(title, 30)))
	top.add_child(K.tool("ui_close", close_popup, 46, "ghost"))
	v.add_child(top)
	v.add_child(body)
	if not buttons.is_empty():
		var r := K.row(12, BoxContainer.ALIGNMENT_CENTER)
		for b in buttons:
			r.add_child(b)
		v.add_child(r)
	p.add_child(v)
	return popup(p)


signal _answer(yes: bool)

func confirm(s: String, yes := "Да", kind := "green", extra: Control = null) -> bool:
	var v := K.col(20)
	v.add_child(K.para(s, 22, K.PAINT, 480))
	if extra != null:
		v.add_child(extra)
	var r := K.row(14, BoxContainer.ALIGNMENT_CENTER)
	r.add_child(K.button("Отмена", "dark", func(): _answer.emit(false), 22))
	r.add_child(K.button(yes, kind, func(): _answer.emit(true), 22))
	v.add_child(r)
	var p := K.panel(K.frame(Color(1, 1, 1, 0.22)))
	p.add_child(v)
	var o := popup(p, false)
	o.tree_exiting.connect(func(): _answer.emit(false), CONNECT_ONE_SHOT)
	var a: bool = await _answer
	if o in popups:
		popups.erase(o)
		o.queue_free()
	return a


func toast(s: String, bad := false) -> void:
	var p := K.panel(K.SignBox.new(K.RED if bad else K.BLUE, K.PAINT, 10, 2, 4.0))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(K.text(s, 20, K.PAINT, 600))
	var c := K.center(p)
	toasts.add_child(c)
	while toasts.get_child_count() > 3:
		toasts.get_child(0).free()
	c.modulate.a = 0.0
	var t := create_tween()
	t.tween_property(c, "modulate:a", 1.0, 0.12)
	t.tween_interval(2.4 if not bad else 3.0)
	t.tween_property(c, "modulate:a", 0.0, 0.25)
	t.tween_callback(c.queue_free)


## What has been received, big.
func rewards(give: Dictionary, title := "ПОЛУЧЕНО") -> void:
	if give.is_empty():
		return
	audio.play("reward")
	var v := K.col(18, BoxContainer.ALIGNMENT_CENTER)
	var h := K.head(title, 34, K.YELLOW)
	h.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(h)
	var g := HFlowContainer.new()
	g.alignment = FlowContainer.ALIGNMENT_CENTER
	g.custom_minimum_size.x = minf(640.0, give.size() * 104.0)
	g.add_theme_constant_override("h_separation", 12)
	g.add_theme_constant_override("v_separation", 12)
	for k in give:
		g.add_child(K.tile(k, give[k], 72))
	v.add_child(g)
	var b := K.button("Отлично", "green", close_popup, 24)
	v.add_child(K.center(b))
	var p := K.panel(K.frame(K.YELLOW))
	p.add_child(v)
	popup(p)


## The full-screen plate while there is nothing to show yet.
func cover(title: String, text: String, tools := false) -> void:
	uncover()
	_cover = ColorRect.new()
	_cover.color = Color("14181f")
	_cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	var v := K.col(18, BoxContainer.ALIGNMENT_CENTER)
	if title == "GEARFANG":
		if K.tex("res://assets/ui/logo.svg") != null:
			var logo := K.icon("logo", 420)
			logo.custom_minimum_size = Vector2(520, 200)
			v.add_child(K.center(logo))
		else:
			v.add_child(K.center(K.head(title, 72, K.YELLOW)))
	else:
		v.add_child(K.center(K.head(title, 40, K.YELLOW)))
	v.add_child(K.center(K.text(text, 22, K.DUST)))
	if tools:
		v.add_child(K.center(K.button("Адрес сервера", "dark", ask_server, 20)))
	var c := K.center(v)
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	_cover.add_child(c)
	over.add_child(_cover)
	over.move_child(_cover, 0)


func uncover() -> void:
	if _cover != null:
		_cover.queue_free()
		_cover = null


func ask_server() -> void:
	var v := K.col(12)
	v.add_child(K.para("Адрес игрового сервера. Телефон и компьютер должны быть в одной сети Wi-Fi.", 19, K.DUST, 520))
	var f := K.field("ws://192.168.0.10:8095/ws", server_url(), 120)
	f.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_URL
	v.add_child(f)
	window("СЕРВЕР", v, [
		K.button("Как в приложении", "dark", func(): _set_server(""), 20),
		K.button("Подключиться", "green", func(): _set_server(f.text.strip_edges()), 20)])


func _set_server(s: String) -> void:
	if s != "" and not s.begins_with("ws"):
		s = "ws://" + s + ("" if s.contains("/") else (":8095/ws" if not s.contains(":") else "/ws"))
	cfg_set("server", s)
	close_all()
	net.close()
	net.open(server_url(), cfg_get("token", ""))


# ------------------------------------------------------------------ race --
func search() -> void:
	var r := await act("queue")
	if r.has("err"):
		return
	var v := K.col(16, BoxContainer.ALIGNMENT_CENTER)
	v.add_child(K.center(K.head("ИЩЕМ СОПЕРНИКОВ", 34, K.YELLOW)))
	var t := K.head("0", 54)
	v.add_child(K.center(t))
	v.add_child(K.center(K.text("Свободные места займут боты", 19, K.DUST)))
	v.add_child(K.center(K.button("Отменить", "dark", cancel_search, 22)))
	var p := K.panel(K.frame(K.YELLOW))
	v.custom_minimum_size.x = 420
	p.add_child(v)
	_search = popup(p, false)
	popups.erase(_search)
	var from := Time.get_ticks_msec()
	while _search != null and is_instance_valid(t):
		t.text = "%d С" % ((Time.get_ticks_msec() - from) / 1000)
		await get_tree().create_timer(0.25).timeout


func _search_off() -> void:
	if _search != null:
		_search.queue_free()
		_search = null


func cancel_search() -> void:
	_search_off()
	act("queue_off")


func start_race(m: Dictionary, local := false) -> void:
	_search_off()
	close_all()
	audio.play("match_found")
	cover(tr(Tracks.TRACKS[m["track"]]["name"]).to_upper(), str(Tracks.TRACKS[m["track"]]["desc"]))
	if race != null:
		race.queue_free()
		race = null
	if screen != null:
		screen.queue_free()
		screen = null
	_scene("race")
	name_ = "race"
	await get_tree().process_frame
	await get_tree().process_frame
	audio.play_music("music_race")
	race = Race.new()
	stage.add_child(race)
	race.setup(m, local, self)
	race.auto = local and _query("auto") != ""
	race.ended.connect(finish_race)
	await get_tree().process_frame
	await get_tree().process_frame
	uncover()
	if not local:
		net.ask("ready")


func finish_race(res: Dictionary) -> void:
	if demo:
		# A win makes the next race harder, a place at the end makes it easier.
		rivals = clampf(rivals + (0.12 if res["place"] == 1 else (-0.08 if res["place"] > 3 else 0.0)), 0.46, 1.0)
	if race != null:
		await get_tree().create_timer(1.2).timeout
	if race != null:
		race.queue_free()
		race = null
	go("result", res, false)


func _leave_race() -> void:
	if race.finished or race.local or await confirm("Покинуть гонку? Машину доведёт компьютер, рейтинг зачтётся по её месту.", "Уйти", "red"):
		if race == null:
			return
		if not race.local:
			net.ask("race_leave")
		race.queue_free()
		race = null
		home()


## The main screen of what is running: the game, the demo, or the first screen again.
func home() -> void:
	if net.online:
		go("hub")
	elif demo:
		go("demo")
	else:
		get_tree().reload_current_scene()


func source() -> void:
	OS.shell_open(SOURCE)


## A race against bots without the server: the track and the car can be tried.
func train(track: String, car := "") -> void:
	trained = car
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var es := []
	var mine: Dictionary
	if not profile.is_empty() and profile.has("cars"):
		mine = Rules.entry(profile, car if profile["cars"].has(car) else profile["car"], [])
	else:
		var id := car if Cars.CARS.has(car) else "bee"
		var c := Rules.new_car(id)
		c["lvl"] = 20
		mine = {"pid": "me", "nick": tr("Вы"), "model": id, "paint": "", "bot": false, "stats": Rules.stats(id, c, [])["total"], "cd": 0.0,
			"ab": Rules.open_abilities(id, c), "fx": [], "lvl": 20, "star": c["star"], "power": Rules.power(id, c, []), "mmr": 0}
	for i in 5:
		var e := Rules.bot_entry(rng, int(mine["power"]), int(profile.get("mmr", 300)), tr(["Gravel", "Комета", "Apex", "Барсук", "Redline"][i]))
		if demo:
			# A guest who only learns to steer has rivals of the same speed.
			e["stats"] = e["stats"].map(func(v): return v * rivals)
			e["skill"] = rng.randf_range(0.1, 0.3) + maxf(0.0, rivals - 0.62)
		es.append(e)
	var at := rng.randi() % 6
	es.insert(at, mine)
	start_race({"track": track if Tracks.TRACKS.has(track) else "port", "seed": rng.randi() & 0x7fffffff, "you": at, "entries": es, "mode": "train"}, true)


## What stands behind a screen: the garage, the pier, or nothing at all, so the
## phone does not draw a room nobody sees.
func _scene(to: String) -> void:
	var want := "garage" if to in ["hub", "garage", "start", "demo"] else ("dock" if to == "boxes" else "")
	if want != "garage" and garage != null:
		garage.queue_free()
		garage = null
	if want != "dock" and dock != null:
		dock.queue_free()
		dock = null
	if want == "garage" and garage == null:
		garage = Garage.new()
		stage.add_child(garage)
	elif want == "dock" and dock == null:
		dock = Dock.new()
		stage.add_child(dock)
	get_viewport().disable_3d = want == "" and to != "race"
