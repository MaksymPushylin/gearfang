## Every car in the game: rarity, class, base stats, own abilities, colours.
## Numbers of the abilities live in abilities.gd, growth rules in rules/garage.gd.
extends RefCounted

const RARITIES := ["common", "rare", "epic", "legendary"]
const RARITY_NAMES := {
	"common": "Обычная", "rare": "Редкая", "epic": "Эпическая", "legendary": "Легендарная",
}
const RARITY_COLORS := {
	"common": Color("8f9aa8"), "rare": Color("2f7fe0"), "epic": Color("9a4be0"), "legendary": Color("f0a21a"),
}

const CLASSES := ["sprint", "tank", "drift", "gun"]
const CLASS_NAMES := {"sprint": "Спринтер", "tank": "Таран", "drift": "Дрифтер", "gun": "Стрелок"}
const CLASS_DESC := {
	"sprint": "Выше скорость и разгон, слабее броня.",
	"tank": "Много прочности, тяжёлый: выталкивает соперников.",
	"drift": "Лучше держит повороты и быстрее копит нитро.",
	"gun": "Оружие и способности бьют сильнее.",
}

## Order of the five stats everywhere: tables, bars, snapshots.
const STATS := ["speed", "accel", "handling", "armor", "power"]
const STAT_NAMES := {
	"speed": "Скорость", "accel": "Разгон", "handling": "Управление", "armor": "Броня", "power": "Огонь",
}

## stats: base values at level 1 and the rarity's starting stars, in STATS order.
## ab: own abilities; the first opens at level 5, the second (epic and legendary) at 20.
const CARS := {
	# ---- обычные (сумма 500) ----
	"bee": {
		"name": "Шмель", "rarity": "common", "cls": "sprint", "stats": [114, 112, 100, 84, 90],
		"ab": ["buzz"], "paint": "f3b61f", "paint2": "1d1f26",
		"lore": "Городская малолитражка. Жужжит громче, чем едет, зато срывается с места первой.",
	},
	"turtle": {
		"name": "Черепаха", "rarity": "common", "cls": "tank", "stats": [90, 90, 92, 130, 98],
		"ab": ["shell"], "paint": "5d8a4a", "paint2": "e8dfc4",
		"lore": "Кемпер, переживший три поколения хозяев. Обгоняют его часто, пробивают редко.",
	},
	"hopper": {
		"name": "Кузнечик", "rarity": "common", "cls": "drift", "stats": [98, 106, 118, 88, 90],
		"ab": ["hop"], "paint": "7ac142", "paint2": "f4f1e6",
		"lore": "Лёгкий багги на длинных рычагах. Мины для него — повод подпрыгнуть.",
	},
	"hedgehog": {
		"name": "Ёж", "rarity": "common", "cls": "gun", "stats": [96, 98, 96, 96, 114],
		"ab": ["spikes"], "paint": "a8693f", "paint2": "2a2d35",
		"lore": "Угловатый хэтчбек в шипах. Парковаться рядом никто не рискует.",
	},
	# ---- редкие (540) ----
	"fox": {
		"name": "Лис", "rarity": "rare", "cls": "drift", "stats": [108, 112, 126, 94, 100],
		"ab": ["smoke"], "paint": "f0641e", "paint2": "f6f2e8",
		"lore": "Раллийный хэтч с большим крылом. Исчезает в собственном дыму.",
	},
	"bison": {
		"name": "Бизон", "rarity": "rare", "cls": "tank", "stats": [100, 96, 94, 142, 108],
		"ab": ["charge"], "paint": "7b3a26", "paint2": "e3c28a",
		"lore": "Пикап с кенгурятником. Дорогу уступают даже те, кто впереди.",
	},
	"swift": {
		"name": "Стриж", "rarity": "rare", "cls": "sprint", "stats": [124, 120, 110, 88, 98],
		"ab": ["draft"], "paint": "2b6fd6", "paint2": "f4f6fa",
		"lore": "Родстер без лишнего веса. Садится в чужой воздушный мешок и выстреливает из него.",
	},
	"raven": {
		"name": "Ворон", "rarity": "rare", "cls": "gun", "stats": [106, 102, 102, 102, 128],
		"ab": ["flock"], "paint": "23283a", "paint2": "8fa3c8",
		"lore": "Длинный чёрный универсал. Багажник полон самонаводящихся сюрпризов.",
	},
	# ---- эпические (580) ----
	"scorpion": {
		"name": "Скорпион", "rarity": "epic", "cls": "gun", "stats": [110, 114, 112, 104, 140],
		"ab": ["sting", "sandstorm"], "paint": "d6a343", "paint2": "4a2a5e",
		"lore": "Песчаный багги с хвостом-пускачом. Жалит и вперёд, и назад.",
	},
	"rhino": {
		"name": "Носорог", "rarity": "epic", "cls": "tank", "stats": [106, 102, 98, 156, 118],
		"ab": ["horn", "hide"], "paint": "7d8791", "paint2": "f2c230",
		"lore": "Инкассаторский броневик с рогом. Ракеты отскакивают обратно к отправителю.",
	},
	"ray": {
		"name": "Скат", "rarity": "epic", "cls": "sprint", "stats": [134, 130, 114, 94, 108],
		"ab": ["discharge", "glide"], "paint": "18b5b0", "paint2": "0e2a3d",
		"lore": "Плоский электрокар с крыльями-плавниками. Скользит над маслом и бьёт током.",
	},
	"widow": {
		"name": "Вдова", "rarity": "epic", "cls": "drift", "stats": [116, 120, 134, 100, 110],
		"ab": ["web", "shade"], "paint": "17171c", "paint2": "d3202f",
		"lore": "Чёрное купе с красными часами на капоте. Последнее, что видят, — паутина.",
	},
	# ---- легендарные (620) ----
	"phoenix": {
		"name": "Феникс", "rarity": "legendary", "cls": "sprint", "stats": [144, 134, 120, 102, 120],
		"ab": ["firetrail", "rebirth"], "paint": "d8261c", "paint2": "f7b32b",
		"lore": "Суперкар, который взрывали уже семь раз. Каждый раз он приезжал первым.",
	},
	"mammoth": {
		"name": "Мамонт", "rarity": "legendary", "cls": "tank", "stats": [112, 106, 102, 172, 128],
		"ab": ["stomp", "glacier"], "paint": "e9eef2", "paint2": "6b4a35",
		"lore": "Монстр-трак с бивнями. Там, где он проехал, начинается ледниковый период.",
	},
	"kraken": {
		"name": "Кракен", "rarity": "legendary", "cls": "gun", "stats": [118, 120, 114, 114, 154],
		"ab": ["tentacle", "ink"], "paint": "123f4f", "paint2": "7ff0c8",
		"lore": "Хот-род с восемью трубами-щупальцами. Хватает лидера и подтягивает к себе.",
	},
	"fenrir": {
		"name": "Фенрир", "rarity": "legendary", "cls": "drift", "stats": [124, 130, 146, 104, 116],
		"ab": ["howl", "hunt"], "paint": "39424f", "paint2": "a9e4ff",
		"lore": "Гран-турер с волчьей хваткой. Сначала вой, потом тишина в зеркалах.",
	},
}

## Roster order: by rarity, then by class.
const ORDER := [
	"bee", "turtle", "hopper", "hedgehog", "swift", "bison", "fox", "raven",
	"ray", "rhino", "widow", "scorpion", "phoenix", "mammoth", "fenrir", "kraken",
]

## A new player picks one of these.
const STARTERS := ["bee", "turtle", "hopper", "hedgehog"]

## Paint shop: the first eight are free, the rest cost volts.
const PAINTS := [
	{"id": "", "name": "Заводской", "volts": 0},
	{"id": "e8e6df", "name": "Мел", "volts": 0},
	{"id": "20242c", "name": "Асфальт", "volts": 0},
	{"id": "c8332b", "name": "Стоп-сигнал", "volts": 0},
	{"id": "2459b5", "name": "Знак", "volts": 0},
	{"id": "2f9e62", "name": "Светофор", "volts": 0},
	{"id": "f2b705", "name": "Такси", "volts": 0},
	{"id": "e8742c", "name": "Конус", "volts": 0},
	{"id": "e85d9e", "name": "Жвачка", "volts": 100},
	{"id": "7b4fd0", "name": "Слива", "volts": 100},
	{"id": "49c5c0", "name": "Бирюза", "volts": 100},
	{"id": "b8c94a", "name": "Лайм", "volts": 100},
	{"id": "8a5a3b", "name": "Ржавчина", "volts": 100},
	{"id": "c9a24b", "name": "Латунь", "volts": 200},
	{"id": "9fb4c9", "name": "Хром", "volts": 200},
	{"id": "5a1f2b", "name": "Вишня", "volts": 200},
]


static func rarity(id: String) -> String:
	return CARS[id]["rarity"]


static func color(id: String) -> Color:
	return RARITY_COLORS[CARS[id]["rarity"]]


static func of_rarity(r: String, exclude := "") -> Array:
	var out := []
	for id in ORDER:
		if CARS[id]["rarity"] == r and id != exclude:
			out.append(id)
	return out


static func paint_by_id(pid: String) -> Dictionary:
	for p in PAINTS:
		if p["id"] == pid:
			return p
	return {}
