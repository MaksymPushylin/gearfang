## Own abilities of the cars. Each has a cooldown in the race ("cd", seconds) and
## numbers the simulation reads by name. "grow": how much a number gains per
## ability level (share of the base); every level also cuts the cooldown by CD_STEP.
extends RefCounted

const MAX_LEVEL := 5
const CD_STEP := 0.04
## Car level that opens the first and the second ability.
const UNLOCK := [5, 20]

const ALL := {
	# ---- обычные ----
	"buzz": {"name": "Жужжание", "cd": 14.0, "icon": "boost",
		"desc": "Рывок: +{spd}% скорости на {t} с.", "t": 2.2, "spd": 0.30, "grow": {"t": 0.10}},
	"shell": {"name": "Панцирь", "cd": 18.0, "icon": "guard",
		"desc": "{t} с получает на {guard}% меньше урона, взрывы не разворачивают.", "t": 4.0, "guard": 0.60, "grow": {"t": 0.10}},
	"hop": {"name": "Скачок", "cd": 12.0, "icon": "hop",
		"desc": "Прыжок над минами и ракетами, после приземления +{spd}% скорости на {t} с.", "t": 1.0, "spd": 0.20, "vz": 8.6, "grow": {"t": 0.15}},
	"spikes": {"name": "Иголки", "cd": 16.0, "icon": "spikes",
		"desc": "Залп шипов вокруг, {r} м: {dmg} урона и замедление на {slow}%.", "r": 10.0, "dmg": 170.0, "slow": 0.25, "t": 1.2, "grow": {"dmg": 0.12}},
	# ---- редкие ----
	"smoke": {"name": "Дымовой хвост", "cd": 15.0, "icon": "smoke",
		"desc": "{t} с пускает дым: ракеты теряют цель, а тех, кто в него въехал, тормозит на {slow}%.", "t": 3.0, "r": 4.6, "life": 4.0, "slow": 0.22, "grow": {"t": 0.10}},
	"charge": {"name": "Таран", "cd": 17.0, "icon": "ram",
		"desc": "{t} с несётся на {spd}% быстрее. Столкновение: {dmg} урона, соперника отбрасывает.", "t": 2.0, "spd": 0.25, "dmg": 280.0, "stun": 0.4, "grow": {"dmg": 0.12, "t": 0.05}},
	"draft": {"name": "Воздушный мешок", "cd": 14.0, "icon": "draft",
		"desc": "{t} с: +{spd}% скорости, а за чужим бампером +{spd2}%.", "t": 4.0, "spd": 0.12, "spd2": 0.26, "range": 45.0, "grow": {"t": 0.10}},
	"flock": {"name": "Стая", "cd": 16.0, "icon": "flock",
		"desc": "{n} самонаводящиеся птицы по ближайшим впереди, {dmg} урона каждая.", "n": 3.0, "dmg": 115.0, "range": 130.0, "stun": 0.25, "grow": {"dmg": 0.12}},
	# ---- эпические ----
	"sting": {"name": "Жало", "cd": 13.0, "icon": "sting",
		"desc": "Бьёт ближайшего спереди или сзади: {dmg} урона и яд, {burn} в секунду на {t} с.", "dmg": 150.0, "burn": 40.0, "t": 4.0, "slow": 0.10, "range": 75.0, "grow": {"dmg": 0.12, "burn": 0.12}},
	"sandstorm": {"name": "Песчаная буря", "cd": 26.0, "icon": "storm",
		"desc": "{t} с вокруг буря, {r} м: соперников тормозит на {slow}%, прицелиться в Скорпиона нельзя.", "t": 5.0, "r": 14.0, "slow": 0.20, "grow": {"t": 0.10}},
	"horn": {"name": "Рог", "cd": 16.0, "icon": "ram",
		"desc": "{t} с несётся на {spd}% быстрее. Удар рогом: {dmg} урона и разворот.", "t": 2.2, "spd": 0.28, "dmg": 380.0, "stun": 0.8, "grow": {"dmg": 0.12, "t": 0.05}},
	"hide": {"name": "Толстая шкура", "cd": 28.0, "icon": "reflect",
		"desc": "{t} с получает на {guard}% меньше урона и отбивает ракеты обратно.", "t": 5.0, "guard": 0.50, "grow": {"t": 0.10}},
	"discharge": {"name": "Разряд", "cd": 15.0, "icon": "bolt",
		"desc": "Молния по {n} ближайшим, до {range} м: {dmg} урона, оружие отключено на {emp} с.", "n": 3.0, "range": 60.0, "dmg": 140.0, "emp": 1.5, "grow": {"dmg": 0.12, "emp": 0.08}},
	"glide": {"name": "Парение", "cd": 24.0, "icon": "glide",
		"desc": "{t} с летит над дорогой: мины и лужи не действуют, +{spd}% скорости.", "t": 3.0, "spd": 0.20, "grow": {"t": 0.10}},
	"web": {"name": "Паутина", "cd": 13.0, "icon": "web",
		"desc": "Паутина поперёк дороги позади: кто въедет, тормозит на {slow}% на {t} с.", "r": 6.5, "slow": 0.55, "t": 2.2, "life": 14.0, "grow": {"t": 0.10}},
	"shade": {"name": "Тень", "cd": 26.0, "icon": "ghost",
		"desc": "{t} с невидима: ракеты не наводятся, +{spd}% скорости.", "t": 4.0, "spd": 0.15, "grow": {"t": 0.10}},
	# ---- легендарные ----
	"firetrail": {"name": "Огненный след", "cd": 15.0, "icon": "fire",
		"desc": "{t} с: +{spd}% скорости, позади горит дорога, {burn} урона в секунду.", "t": 2.5, "spd": 0.30, "burn": 90.0, "life": 5.0, "r": 1.9, "grow": {"t": 0.08, "burn": 0.12}},
	"rebirth": {"name": "Возрождение", "cd": 35.0, "icon": "rebirth",
		"desc": "Чинит {heal}% прочности. Если за {t} с Феникса разобьют, он сразу вернётся и взорвёт соседей.", "heal": 0.45, "t": 6.0, "dmg": 220.0, "r": 12.0, "grow": {"heal": 0.08, "t": 0.08}},
	"stomp": {"name": "Топот", "cd": 17.0, "icon": "stomp",
		"desc": "Ударная волна, {r} м: {dmg} урона, соперников подбрасывает.", "r": 16.0, "dmg": 240.0, "stun": 0.9, "grow": {"dmg": 0.12}},
	"glacier": {"name": "Ледник", "cd": 26.0, "icon": "ice",
		"desc": "Замораживает дорогу впереди на {range} м: {dmg} урона, соперников несёт юзом {life} с.", "range": 70.0, "dmg": 120.0, "life": 6.0, "grow": {"dmg": 0.12, "life": 0.08}},
	"tentacle": {"name": "Щупальце", "cd": 15.0, "icon": "hook",
		"desc": "Хватает соперника впереди, до {range} м: {dmg} урона, его тормозит на {slow}%, вас подтягивает.", "range": 90.0, "dmg": 160.0, "slow": 0.35, "t": 2.0, "spd": 0.35, "grow": {"dmg": 0.12, "t": 0.06}},
	"ink": {"name": "Чернила", "cd": 24.0, "icon": "ink",
		"desc": "{n} лужи позади: машину несёт, а экран залит чернилами {ink} с.", "n": 3.0, "r": 4.4, "life": 10.0, "ink": 3.0, "slip": 1.3, "grow": {"ink": 0.10, "life": 0.10}},
	"howl": {"name": "Вой", "cd": 18.0, "icon": "howl",
		"desc": "Все впереди до {range} м тормозят на {slow}% и {emp} с не могут стрелять.", "range": 90.0, "slow": 0.25, "t": 2.0, "emp": 2.0, "grow": {"emp": 0.10, "t": 0.10}},
	"hunt": {"name": "Охота", "cd": 26.0, "icon": "hunt",
		"desc": "{t} с: +{spd}% скорости, касание бьёт на {dmg}. Каждый обгон продлевает охоту на {ext} с.", "t": 4.0, "spd": 0.18, "dmg": 200.0, "stun": 0.35, "ext": 1.0, "grow": {"dmg": 0.12, "t": 0.06}},
}

const _PCT := ["spd", "spd2", "slow", "guard", "heal"]
const _WHOLE := ["n", "dmg", "burn", "range", "r"]


## All numbers of an ability at a level (1..MAX_LEVEL), "cd" included.
static func at(id: String, level: int) -> Dictionary:
	var a: Dictionary = ALL[id]
	var l := clampi(level, 1, MAX_LEVEL) - 1
	var out := {"id": id, "level": l + 1}
	for k in a:
		if a[k] is float:
			out[k] = a[k] * (1.0 + float(a["grow"].get(k, 0.0)) * l)
	out["cd"] = float(a["cd"]) * (1.0 - CD_STEP * l)
	return out


## The description with the numbers of the level filled in.
static func text(id: String, level: int) -> String:
	var v := at(id, level)
	var f := {}
	for k in v:
		if not v[k] is float:
			continue
		if k in _PCT:
			f[k] = str(int(round(v[k] * 100.0)))
		elif k in _WHOLE:
			f[k] = str(int(round(v[k])))
		else:
			f[k] = num(v[k])
	return str(TranslationServer.translate(ALL[id]["desc"])).format(f)


static func num(x: float) -> String:
	var r := snappedf(x, 0.1)
	return str(int(round(r))) if absf(r - round(r)) < 0.05 else ("%.1f" % r).replace(".", TranslationServer.translate(",", "number"))
