## Everything that lies in a player's wallet: names, what it is for, colours.
## The key is also the name of the picture: assets/items/icons/<key>.png.
extends RefCounted

const Gear := preload("res://scripts/data/gear.gd")

const ALL := {
	"nuts": {"name": "Гайки", "color": "c9ced6", "desc": "Главная валюта: уровни машин и деталей. Дают за каждую гонку."},
	"volts": {"name": "Вольты", "color": "ffd23a", "desc": "Редкая валюта: портовые контейнеры и краска. Дают за активность, лиги и альянс."},
	"octane": {"name": "Октан", "color": "f0641e", "desc": "Топливо для роста уровня машины."},
	"scrap": {"name": "Лом", "color": "a07850", "desc": "Материал для деталей и усилителей. Остаётся от разборки машин и деталей."},
	"carbon": {"name": "Карбон", "color": "4a5568", "desc": "Материал для редких и эпических деталей."},
	"titan": {"name": "Титан", "color": "8fb4d9", "desc": "Материал для эпических и легендарных деталей."},
	"blueprint": {"name": "Чертежи", "color": "3f8fd2", "desc": "Улучшают способности машин."},
	"key_rust": {"name": "Ржавый ключ", "color": "b0643a", "desc": "Открывает ржавый контейнер."},
	"key_port": {"name": "Портовый ключ", "color": "2f7fe0", "desc": "Открывает портовый контейнер: редкие машины и выше."},
	"key_named": {"name": "Именной ключ", "color": "f0a21a", "desc": "Открывает именной контейнер с машиной сезона."},
	"donor_common": {"name": "Обычный донор", "color": "8f9aa8", "desc": "Заменяет копию любой обычной машины, когда повышаешь звёзды."},
	"donor_rare": {"name": "Редкий донор", "color": "2f7fe0", "desc": "Заменяет копию любой редкой машины, когда повышаешь звёзды."},
	"donor_epic": {"name": "Эпический донор", "color": "9a4be0", "desc": "Заменяет копию любой эпической машины, когда повышаешь звёзды."},
	"donor_legendary": {"name": "Легендарный донор", "color": "f0a21a", "desc": "Заменяет копию любой легендарной машины, когда повышаешь звёзды."},
	"badge": {"name": "Жетоны", "color": "36a862", "desc": "Валюта альянса: за квесты альянса и взносы. Тратятся в лавке альянса."},
	"rating": {"name": "Рейтинг", "color": "e0452f", "desc": "Очки за места в рейтинговых гонках. Поднимают лигу."},
}


static func info(key: String) -> Dictionary:
	if ALL.has(key):
		return ALL[key]
	if Gear.CRATES.has(key):
		return {"name": Gear.CRATES[key]["name"], "color": {"crate1": "a07850", "crate2": "2f7fe0", "crate3": "9a4be0"}[key],
			"desc": "Внутри деталь: " + {"crate1": "обычная или редкая, иногда лучше.", "crate2": "редкая и выше.", "crate3": "эпическая и выше."}[key]}
	if Gear.BOOSTERS.has(key):
		return {"name": Gear.BOOSTERS[key]["name"], "color": "18b5b0", "desc": "Усилитель на одну гонку. " + Gear.BOOSTERS[key]["desc"]}
	return {"name": key, "color": "8f9aa8", "desc": ""}


static func name_of(key: String) -> String:
	return info(key)["name"]
