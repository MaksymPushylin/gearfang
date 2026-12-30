## Pickups lying on the road, boosters taken into a race, and car parts.
extends RefCounted

# ---------------------------------------------------------------- pickups --
## Ids are numbers: they travel in race snapshots. Order never changes.
enum {NONE, ROCKET, MINE, REPAIR, SHIELD, NITRO, EMP, GUN, OIL}
const PICKUPS := {
	ROCKET: {"key": "rocket", "name": "Ракета", "color": "e0452f", "desc": "Летит в ближайшего впереди.",
		"dmg": 260.0, "stun": 0.6, "range": 140.0},
	MINE: {"key": "mine", "name": "Мина", "color": "3a3f4a", "desc": "Остаётся на дороге позади.",
		"dmg": 300.0, "stun": 0.9, "r": 2.3, "life": 40.0},
	REPAIR: {"key": "repair", "name": "Ремкомплект", "color": "36a862", "desc": "Сразу чинит 35% прочности.",
		"heal": 0.35},
	SHIELD: {"key": "shield", "name": "Щит", "color": "2f7fe0", "desc": "5 секунд держит удары.",
		"t": 5.0, "absorb": 450.0},
	NITRO: {"key": "nitro", "name": "Нитро", "color": "18b5b0", "desc": "Сразу даёт один заряд нитро.", "add": 1.0},
	EMP: {"key": "emp", "name": "ЭМИ", "color": "8a4be0", "desc": "Глушит оружие и тормозит всех рядом.",
		"range": 50.0, "t": 2.5, "slow": 0.20},
	GUN: {"key": "gun", "name": "Пулемёт", "color": "f0a21a", "desc": "Очередь по тем, кто прямо впереди.",
		"t": 2.6, "dmg": 17.0, "range": 65.0, "every": 0.1},
	OIL: {"key": "oil", "name": "Масло", "color": "5a4a2a", "desc": "Лужа позади: машину разворачивает.",
		"r": 3.2, "life": 18.0, "stun": 0.8},
}
## Taken at once; the others wait in the two weapon slots.
const INSTANT := [REPAIR, NITRO]

# --------------------------------------------------------------- boosters --
const BOOSTERS := {
	"nos": {"name": "Закись", "desc": "Старт с полным баком нитро, нитро работает на 20% дольше.", "cost": {"scrap": 30}},
	"plate": {"name": "Бронелист", "desc": "+20% прочности на гонку.", "cost": {"scrap": 30}},
	"ammo": {"name": "Боекомплект", "desc": "На старте уже есть ракета и мина.", "cost": {"scrap": 40}},
	"grip": {"name": "Мягкая резина", "desc": "+12% управления на гонку.", "cost": {"scrap": 30}},
	"magnet": {"name": "Магнит", "desc": "Подбирает предметы с соседней полосы, +15% гаек за гонку.", "cost": {"scrap": 25, "carbon": 3}},
	"insure": {"name": "Страховка", "desc": "Проигрыш отнимает вдвое меньше рейтинга.", "cost": {"scrap": 20, "carbon": 5}},
}
const BOOSTER_ORDER := ["nos", "plate", "ammo", "grip", "magnet", "insure"]
const BOOSTERS_PER_RACE := 2

# ------------------------------------------------------------------ parts --
const SLOTS := ["engine", "turbo", "tires", "armor", "launcher", "chip"]
const SLOT_NAMES := {
	"engine": "Двигатель", "turbo": "Турбина", "tires": "Шины", "armor": "Броня", "launcher": "Пусковая", "chip": "Чип",
}
## Main stat of each slot. "cd": faster cooldown of the car's own abilities.
const SLOT_STAT := {
	"engine": "speed", "turbo": "accel", "tires": "handling", "armor": "armor", "launcher": "power", "chip": "cd",
}
const STAT_NAMES := {
	"speed": "скорость", "accel": "разгон", "handling": "управление", "armor": "броня", "power": "огонь",
	"cd": "перезарядка способностей",
}
const RARITIES := ["common", "rare", "epic", "legendary"]
const RARITY_NAMES := {"common": "Обычная", "rare": "Редкая", "epic": "Эпическая", "legendary": "Легендарная"}
const MAX_LEVEL := {"common": 6, "rare": 9, "epic": 12, "legendary": 15}
## Main stat at level 0 (share of the car's own stat); each level adds PER_LEVEL of it.
const MAIN := {"common": 0.04, "rare": 0.06, "epic": 0.09, "legendary": 0.12}
const CD_SHARE := 0.5
const PER_LEVEL := 0.12
## Secondary stats: how many a new part has, how many it can have, when a roll comes.
const SUB_START := {"common": 0, "rare": 1, "epic": 2, "legendary": 3}
const SUB_MAX := 4
const SUB_STEP := 3
const SUB_ROLL := {"speed": 0.016, "accel": 0.022, "handling": 0.022, "armor": 0.022, "power": 0.022, "cd": 0.012}
const SUB_RARITY := {"common": 0.7, "rare": 0.85, "epic": 1.0, "legendary": 1.2}
const BAG_MAX := 120

## Brands: two parts give a stat, four — an effect in the race.
const SETS := {
	"hornet": {"name": "HORNET", "color": "f2b705", "two": {"speed": 0.05}, "two_desc": "+5% скорости",
		"four": "hornet", "four_desc": "обгон даёт +10% скорости на 2 с"},
	"basalt": {"name": "BASALT", "color": "7d8791", "two": {"armor": 0.08}, "two_desc": "+8% брони",
		"four": "basalt", "four_desc": "5 с без урона — чинится по 2% прочности в секунду"},
	"volta": {"name": "VOLTA", "color": "18b5b0", "two": {"cd": 0.06}, "two_desc": "+6% перезарядки",
		"four": "volta", "four_desc": "нитро работает на 25% дольше"},
	"salvo": {"name": "SALVO", "color": "e0452f", "two": {"power": 0.08}, "two_desc": "+8% огня",
		"four": "salvo", "four_desc": "25% шанс не потратить оружие при выстреле"},
	"gekko": {"name": "GEKKO", "color": "7ac142", "two": {"handling": 0.08}, "two_desc": "+8% управления",
		"four": "gekko", "four_desc": "дрифт копит нитро на 40% быстрее"},
}
const SET_ORDER := ["hornet", "basalt", "volta", "salvo", "gekko"]

## Crates with parts: rarity weights and how many parts are inside.
const CRATES := {
	"crate1": {"name": "Ящик деталей", "n": 1, "odds": {"common": 0.62, "rare": 0.32, "epic": 0.055, "legendary": 0.005}},
	"crate2": {"name": "Заводской ящик", "n": 1, "odds": {"rare": 0.70, "epic": 0.26, "legendary": 0.04}},
	"crate3": {"name": "Гоночный ящик", "n": 1, "odds": {"epic": 0.80, "legendary": 0.20}},
}


static func main_value(p: Dictionary) -> float:
	var v: float = MAIN[p["rarity"]] * (1.0 + PER_LEVEL * int(p["level"]))
	return v * CD_SHARE if SLOT_STAT[p["slot"]] == "cd" else v


static func title(p: Dictionary) -> String:
	return "%s %s" % [SLOT_NAMES[p["slot"]], SETS[p["set"]]["name"]]


static func main_text(p: Dictionary) -> String:
	return "+%s%% %s" % [pct(main_value(p)), STAT_NAMES[SLOT_STAT[p["slot"]]]]


static func sub_text(s: Dictionary) -> String:
	return "+%s%% %s" % [pct(float(s["v"])), STAT_NAMES[s["k"]]]


static func pct(v: float) -> String:
	var p := snappedf(v * 100.0, 0.1)
	return str(int(round(p))) if absf(p - round(p)) < 0.05 else ("%.1f" % p).replace(".", ",")
