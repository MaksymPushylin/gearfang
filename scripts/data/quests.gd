## Daily quests, activity chests, the login calendar and the first steps.
## key: what is counted (race results and garage actions report the same keys).
extends RefCounted

const POOL := {
	"race3": {"key": "race", "need": 3, "text": "Проехать гонки", "give": {"nuts": 600, "octane": 10}, "group": "base"},
	"open1": {"key": "open", "need": 1, "text": "Открыть контейнер", "give": {"nuts": 400, "scrap": 10}, "group": "base"},
	"top3": {"key": "top3", "need": 2, "text": "Финишировать в тройке", "give": {"nuts": 600, "octane": 12}, "group": "race"},
	"win1": {"key": "win", "need": 1, "text": "Выиграть гонку", "give": {"nuts": 800, "octane": 12}, "group": "race"},
	"clean1": {"key": "clean", "need": 1, "text": "Финишировать без единой аварии", "give": {"nuts": 600, "scrap": 12}, "group": "race"},
	"over8": {"key": "overtakes", "need": 8, "text": "Обогнать соперников", "give": {"nuts": 500, "octane": 10}, "group": "race"},
	"hits10": {"key": "hits", "need": 10, "text": "Попасть по соперникам", "give": {"nuts": 600, "scrap": 12}, "group": "fight"},
	"wreck2": {"key": "wrecks", "need": 2, "text": "Разбить соперников", "give": {"nuts": 700, "scrap": 15}, "group": "fight"},
	"picks20": {"key": "picks", "need": 20, "text": "Подобрать предметы на трассе", "give": {"nuts": 500, "octane": 8}, "group": "fight"},
	"abil6": {"key": "abil", "need": 6, "text": "Применить способности машины", "give": {"nuts": 600, "blueprint": 1}, "group": "fight"},
	"drift1200": {"key": "drift", "need": 1200, "text": "Проехать в дрифте, м", "give": {"nuts": 500, "octane": 10}, "group": "drive"},
	"nitro10": {"key": "nitro", "need": 10, "text": "Включить нитро", "give": {"nuts": 500, "octane": 10}, "group": "drive"},
	"lvl2": {"key": "lvl", "need": 2, "text": "Поднять уровень машины", "give": {"scrap": 15, "octane": 8}, "group": "garage"},
	"part2": {"key": "part", "need": 2, "text": "Улучшить детали", "give": {"scrap": 20, "carbon": 2}, "group": "garage"},
}
const GROUPS := ["race", "fight", "drive", "garage"]
const POINTS := 20
const CHESTS := [
	{"at": 20, "give": {"nuts": 1000, "octane": 10}},
	{"at": 40, "give": {"scrap": 30, "blueprint": 1}},
	{"at": 60, "give": {"key_rust": 1, "crate1": 1}},
	{"at": 80, "give": {"volts": 60, "carbon": 5}},
	{"at": 100, "give": {"key_port": 1, "volts": 40}},
]
const CALENDAR := [
	{"nuts": 2000, "octane": 20},
	{"key_rust": 2, "scrap": 30},
	{"octane": 50, "blueprint": 2},
	{"crate2": 1},
	{"volts": 100, "nos": 2, "plate": 2},
	{"donor_rare": 1, "blueprint": 4},
	{"key_port": 3},
]
## First steps: one after another; "now": the state is checked, not counted.
const CHAIN := [
	{"text": "Проехать первую гонку", "key": "race", "need": 1, "give": {"nuts": 1500, "octane": 20}, "go": "race"},
	{"text": "Поднять машину до 3 уровня", "now": "level", "need": 3, "give": {"crate1": 2}, "go": "garage"},
	{"text": "Открыть ящик и поставить деталь", "now": "fitted", "need": 1, "give": {"scrap": 60, "nuts": 1500}, "go": "parts"},
	{"text": "Открыть портовый контейнер", "key": "open_port", "need": 1, "give": {"octane": 60}, "go": "containers"},
	{"text": "Поднять машину до 5 уровня: откроется её способность", "now": "level", "need": 5, "give": {"blueprint": 4}, "go": "garage"},
	{"text": "Применить способность в гонке 3 раза", "key": "abil", "need": 3, "give": {"volts": 100}, "go": "race"},
	{"text": "Вступить в альянс или создать свой", "now": "ally", "need": 1, "give": {"volts": 150, "badge": 30}, "go": "alliance"},
	{"text": "Дойти до лиги «Сталь»", "now": "league", "need": 1, "give": {"key_port": 5}, "go": "rating"},
]


## The six quests of a player for a day.
static func daily(pid: String, day: int, has_ability: bool) -> Array:
	var r := RandomNumberGenerator.new()
	r.seed = hash("%s:%d" % [pid, day])
	var out := ["race3", "open1"]
	for g in GROUPS:
		var of := []
		for id in POOL:
			if POOL[id]["group"] == g and (id != "abil6" or has_ability):
				of.append(id)
		out.append(of[r.randi() % of.size()])
	return out


## How far the current first step is (for steps that look at the state).
static func chain_value(p: Dictionary) -> int:
	var i := int(p["chain"]["i"])
	if i >= CHAIN.size():
		return 0
	match CHAIN[i].get("now", ""):
		"level":
			var m := 0
			for id in p["cars"]:
				m = maxi(m, int(p["cars"][id]["lvl"]))
			return m
		"fitted":
			for u in p["parts"]:
				if p["parts"][u]["car"] != "":
					return 1
			return 0
		"ally":
			return 1 if p["ally"] != "" else 0
		"league":
			return 1 if int(p["best"]) >= 400 else 0
	return int(p["chain"]["n"])
