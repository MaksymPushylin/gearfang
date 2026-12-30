## Alliances: size, levels, common quests, the weekly cup, the badge shop.
extends RefCounted

const COST := {"nuts": 3000}
const NAME_MIN := 3
const NAME_MAX := 20
const TAG_LEN := [2, 4]
const DESC_MAX := 160
const CHAT_MAX := 160
const CHAT_KEEP := 80
const ROLES := {"boss": "Глава", "officer": "Офицер", "member": "Участник"}
const EMBLEMS := 12
const COLORS := ["c8332b", "2459b5", "2f9e62", "f2b705", "7b4fd0", "20242c", "18b5b0", "e8742c"]
const LEVEL_MAX := 10


static func slots(level: int) -> int:
	return mini(30, 19 + level)


static func level_need(level: int) -> int:
	return 600 * level


## Share added to nuts of every race of every member.
static func nuts_bonus(level: int) -> float:
	return 0.02 * level


const DONATE := {"nuts": 1000}
const DONATE_XP := 20
const DONATE_BADGES := 8
const DONATE_PER_DAY := 5

## Three common quests a day; the need grows with the number of members.
const QUESTS := {
	"race": {"text": "Проехать гонки всем альянсом", "each": 3, "min": 5},
	"hits": {"text": "Попасть по соперникам", "each": 14, "min": 25},
	"picks": {"text": "Подобрать предметы на трассах", "each": 30, "min": 60},
	"top3": {"text": "Финишировать в тройке", "each": 2, "min": 3},
	"wrecks": {"text": "Разбить соперников", "each": 3, "min": 5},
	"drift": {"text": "Проехать в дрифте, м", "each": 1500, "min": 3000},
}
const QUESTS_PER_DAY := 3
const QUEST_GIVE := {"badge": 25, "nuts": 1200, "octane": 12}
const QUEST_XP := 60

## The cup: points for places in races, steps of the common reward for a week.
const CUP_POINTS := [10, 7, 5, 4, 3, 2]
const CUP_STEPS := [
	{"at": 100, "give": {"badge": 30, "nuts": 3000}},
	{"at": 300, "give": {"badge": 50, "key_rust": 3}},
	{"at": 700, "give": {"badge": 80, "crate2": 1}},
	{"at": 1400, "give": {"badge": 120, "key_port": 2}},
	{"at": 2500, "give": {"badge": 160, "donor_epic": 1, "volts": 150}},
]
const CUP_TOP := [{"volts": 300, "badge": 200, "key_named": 2}, {"volts": 200, "badge": 150, "key_named": 1}, {"volts": 150, "badge": 100, "key_port": 1}]

## The badge shop: price in badges, how many a player may buy in a week.
const SHOP := [
	{"id": "rust", "give": {"key_rust": 1}, "cost": 30, "limit": 5},
	{"id": "crate1", "give": {"crate1": 1}, "cost": 40, "limit": 5},
	{"id": "blue", "give": {"blueprint": 2}, "cost": 50, "limit": 5},
	{"id": "titan", "give": {"titan": 5}, "cost": 60, "limit": 5},
	{"id": "port", "give": {"key_port": 1}, "cost": 120, "limit": 3},
	{"id": "donor2", "give": {"donor_rare": 1}, "cost": 110, "limit": 2},
	{"id": "donor3", "give": {"donor_epic": 1}, "cost": 320, "limit": 1},
	{"id": "crate3", "give": {"crate3": 1}, "cost": 400, "limit": 1},
]


## The quests of the day are the same for all alliances.
static func daily(day: int) -> Array:
	var keys := QUESTS.keys()
	var r := RandomNumberGenerator.new()
	r.seed = hash("ally:%d" % day)
	for i in range(keys.size() - 1, 0, -1):
		var j := r.randi() % (i + 1)
		var t: String = keys[i]
		keys[i] = keys[j]
		keys[j] = t
	return keys.slice(0, QUESTS_PER_DAY)


static func need(key: String, members: int) -> int:
	return maxi(int(QUESTS[key]["min"]), int(QUESTS[key]["each"]) * members)
