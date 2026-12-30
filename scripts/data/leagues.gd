## Leagues by rating. "bonus": added to every ranked result, so beginners climb.
extends RefCounted

const ALL := [
	{"name": "Жесть", "min": 0, "color": "8b7a68", "bonus": 9, "nuts": 1.0},
	{"name": "Сталь", "min": 400, "color": "8f9aa8", "bonus": 6, "nuts": 1.15},
	{"name": "Хром", "min": 800, "color": "6fa8dc", "bonus": 4, "nuts": 1.3},
	{"name": "Титан", "min": 1300, "color": "18b5b0", "bonus": 2, "nuts": 1.45},
	{"name": "Карбон", "min": 1900, "color": "9a4be0", "bonus": 1, "nuts": 1.6},
	{"name": "Легенда", "min": 2600, "color": "f0a21a", "bonus": 0, "nuts": 1.8},
]
## Paid once, when a league is reached for the first time in a season.
const REACH := [
	{},
	{"volts": 100, "crate1": 2},
	{"volts": 150, "key_port": 2},
	{"volts": 200, "crate2": 2, "key_port": 2},
	{"volts": 300, "key_port": 3, "donor_epic": 1},
	{"volts": 500, "key_port": 5, "crate3": 1},
]
## Mailed when the season ends, by the best league of the season.
const SEASON := [
	{"nuts": 3000, "key_rust": 3},
	{"nuts": 6000, "volts": 100, "key_port": 1},
	{"nuts": 10000, "volts": 200, "key_port": 2, "donor_rare": 1},
	{"nuts": 15000, "volts": 300, "key_port": 4, "donor_epic": 1},
	{"nuts": 22000, "volts": 450, "key_named": 3, "donor_epic": 2},
	{"nuts": 30000, "volts": 700, "key_named": 5, "donor_legendary": 1},
]
const SEASON_DAYS := 14


static func of(mmr: int) -> int:
	var l := 0
	for i in ALL.size():
		if mmr >= int(ALL[i]["min"]):
			l = i
	return l


## Rating at the start of the next season.
static func soft_reset(mmr: int) -> int:
	return mmr if mmr <= 400 else 400 + int((mmr - 400) * 0.55)
