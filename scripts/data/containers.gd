## Containers with cars. odds: chance of a rarity for one container; "sure":
## every tenth gives at least an epic; from "soft" on the legendary chance grows
## by soft_step each time, at "hard" it is certain.
extends RefCounted

const ORDER := ["rusty", "port", "named"]
const ALL := {
	"rusty": {
		"name": "Ржавый контейнер", "key": "key_rust", "color": "a3562f", "code": "RSTU 078 193",
		"desc": "Один бесплатный каждые 8 часов.", "free_every": 28800,
		"odds": {"common": 0.78, "rare": 0.19, "epic": 0.03},
	},
	"port": {
		"name": "Портовый контейнер", "key": "key_port", "color": "2459b5", "code": "PORT 086 512",
		"desc": "Редкая машина или лучше. В каждом десятке есть эпическая.",
		"volts": 150, "volts10": 1350, "sure": 10, "soft": 50, "hard": 70, "soft_step": 0.05,
		"odds": {"rare": 0.865, "epic": 0.12, "legendary": 0.015},
	},
	"named": {
		"name": "Именной контейнер", "key": "key_named", "color": "1f2430", "code": "NAMD 050 050",
		"desc": "Легендарная с шансом 50% окажется машиной сезона. Если нет, следующая будет ею точно.",
		"volts": 200, "volts10": 1800, "sure": 10, "soft": 50, "hard": 70, "soft_step": 0.05, "featured": true,
		"odds": {"rare": 0.865, "epic": 0.12, "legendary": 0.015},
	},
}
## The car of the season, one after another.
const FEATURED := ["phoenix", "kraken", "fenrir", "mammoth"]


static func featured(season: int) -> String:
	return FEATURED[posmod(season, FEATURED.size())]
