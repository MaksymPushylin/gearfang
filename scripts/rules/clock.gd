## Days, weeks and seasons. The game day starts at midnight in Kyiv winter time.
extends RefCounted

const SHIFT := 7200
const DAY := 86400
const SEASON_DAYS := 14
const SEASON_FROM := 20815         # season 1 starts on Monday, 28 December 2026


static func day(unix: int) -> int:
	return (unix + SHIFT) / DAY


static func day_left(unix: int) -> int:
	return DAY - (unix + SHIFT) % DAY


## Weeks start on Monday.
static func week(unix: int) -> int:
	return (day(unix) + 3) / 7


static func week_left(unix: int) -> int:
	return ((week(unix) + 1) * 7 - 3) * DAY - SHIFT - unix


static func season(unix: int) -> int:
	return (day(unix) - SEASON_FROM) / SEASON_DAYS + 1


static func season_left(unix: int) -> int:
	return (SEASON_FROM + season(unix) * SEASON_DAYS) * DAY - SHIFT - unix


## "2 д 5 ч", "3 ч 12 мин", "4 мин"
static func text(sec: int) -> String:
	if sec >= DAY:
		return "%d д %d ч" % [sec / DAY, sec % DAY / 3600]
	if sec >= 3600:
		return "%d ч %d мин" % [sec / 3600, sec % 3600 / 60]
	return "%d мин" % maxi(1, sec / 60)


## How long ago: "сейчас", "4 мин назад".
static func ago(sec: int) -> String:
	return "сейчас" if sec < 60 else text(sec) + " назад"
