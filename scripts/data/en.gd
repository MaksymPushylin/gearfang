## English for the demo. The texts of the game are Russian and stand right where they
## are used; this is what they turn into for a guest of the demo page.
## Labels and buttons translate themselves. What is drawn by hand, put together from
## pieces or written in capitals goes through tr() first.
extends RefCounted

const WORDS := {
	# ---- the first seconds ----
	"Заводим моторы": "Starting the engines",
	"Вы": "You", "Комета": "Comet", "Барсук": "Badger",
	# ---- cars ----
	"Обычная": "Common", "Редкая": "Rare", "Эпическая": "Epic", "Легендарная": "Legendary",
	"Шмель": "Bumblebee",
	"Городская малолитражка. Жужжит громче, чем едет, зато срывается с места первой.":
		"A tiny city car. It buzzes louder than it drives, but it is always first off the line.",
	"Черепаха": "Turtle",
	"Кемпер, переживший три поколения хозяев. Обгоняют его часто, пробивают редко.":
		"A camper that has outlived three generations of owners. Often overtaken, rarely broken.",
	"Кузнечик": "Grasshopper",
	"Лёгкий багги на длинных рычагах. Мины для него — повод подпрыгнуть.":
		"A light buggy on long suspension arms. A mine is just a good reason to jump.",
	"Ёж": "Hedgehog",
	"Угловатый хэтчбек в шипах. Парковаться рядом никто не рискует.":
		"A boxy hatchback covered in spikes. Nobody dares to park next to it.",
	"Лис": "Fox",
	"Раллийный хэтч с большим крылом. Исчезает в собственном дыму.":
		"A rally hatch with a big wing. It vanishes in its own smoke.",
	"Бизон": "Bison",
	"Пикап с кенгурятником. Дорогу уступают даже те, кто впереди.":
		"A pickup with a bull bar. Even the cars ahead get out of its way.",
	"Стриж": "Swift",
	"Родстер без лишнего веса. Садится в чужой воздушный мешок и выстреливает из него.":
		"A roadster with no spare weight. It tucks in behind a rival and shoots out of the slipstream.",
	"Ворон": "Raven",
	"Длинный чёрный универсал. Багажник полон самонаводящихся сюрпризов.":
		"A long black station wagon. The trunk is full of homing surprises.",
	"Скорпион": "Scorpion",
	"Песчаный багги с хвостом-пускачом. Жалит и вперёд, и назад.":
		"A sand buggy with a launcher for a tail. It stings both forwards and backwards.",
	"Носорог": "Rhino",
	"Инкассаторский броневик с рогом. Ракеты отскакивают обратно к отправителю.":
		"An armored cash truck with a horn. Rockets bounce right back to the sender.",
	"Скат": "Stingray",
	"Плоский электрокар с крыльями-плавниками. Скользит над маслом и бьёт током.":
		"A flat electric car with fins for wings. It glides over oil and packs a shock.",
	"Вдова": "Widow",
	"Чёрное купе с красными часами на капоте. Последнее, что видят, — паутина.":
		"A black coupe with a red hourglass on the hood. The web is the last thing they see.",
	"Феникс": "Phoenix",
	"Суперкар, который взрывали уже семь раз. Каждый раз он приезжал первым.":
		"A supercar that has been blown up seven times. It still came first every time.",
	"Мамонт": "Mammoth",
	"Монстр-трак с бивнями. Там, где он проехал, начинается ледниковый период.":
		"A monster truck with tusks. Wherever it has been, an ice age begins.",
	"Кракен": "Kraken",
	"Хот-род с восемью трубами-щупальцами. Хватает лидера и подтягивает к себе.":
		"A hot rod with eight pipes for tentacles. It grabs the leader and reels them in.",
	"Фенрир": "Fenrir",
	"Гран-турер с волчьей хваткой. Сначала вой, потом тишина в зеркалах.":
		"A grand tourer with a wolf's bite. First the howl, then silence in the mirrors.",
	# ---- abilities of the cars ----
	"Жужжание": "Buzz",
	"Рывок: +{spd}% скорости на {t} с.": "A dash: +{spd}% speed for {t} s.",
	"Панцирь": "Shell",
	"{t} с получает на {guard}% меньше урона, взрывы не разворачивают.":
		"For {t} s it takes {guard}% less damage, and explosions do not spin it out.",
	"Скачок": "Hop",
	"Прыжок над минами и ракетами, после приземления +{spd}% скорости на {t} с.":
		"A jump over mines and rockets, then +{spd}% speed for {t} s after landing.",
	"Иголки": "Quills",
	"Залп шипов вокруг, {r} м: {dmg} урона и замедление на {slow}%.":
		"A volley of spikes all around, {r} m: {dmg} damage, and rivals are {slow}% slower.",
	"Дымовой хвост": "Smoke Tail",
	"{t} с пускает дым: ракеты теряют цель, а тех, кто в него въехал, тормозит на {slow}%.":
		"Leaves smoke behind for {t} s: rockets lose their target, and whoever drives into it is slowed by {slow}%.",
	"Таран": "Ram",
	"{t} с несётся на {spd}% быстрее. Столкновение: {dmg} урона, соперника отбрасывает.":
		"Charges for {t} s, {spd}% faster. A crash deals {dmg} damage and throws the rival aside.",
	"Воздушный мешок": "Slipstream",
	"{t} с: +{spd}% скорости, а за чужим бампером +{spd2}%.":
		"For {t} s: +{spd}% speed, or +{spd2}% behind another car.",
	"Стая": "Flock",
	"{n} самонаводящиеся птицы по ближайшим впереди, {dmg} урона каждая.":
		"{n} homing birds fly at the nearest cars ahead, {dmg} damage each.",
	"Жало": "Sting",
	"Бьёт ближайшего спереди или сзади: {dmg} урона и яд, {burn} в секунду на {t} с.":
		"Hits the nearest car ahead or behind: {dmg} damage and poison, {burn} per second for {t} s.",
	"Песчаная буря": "Sandstorm",
	"{t} с вокруг буря, {r} м: соперников тормозит на {slow}%, прицелиться в Скорпиона нельзя.":
		"A storm all around for {t} s, {r} m: rivals are slowed by {slow}%, and nobody can aim at the Scorpion.",
	"Рог": "Horn",
	"{t} с несётся на {spd}% быстрее. Удар рогом: {dmg} урона и разворот.":
		"Charges for {t} s, {spd}% faster. The horn deals {dmg} damage and spins the rival around.",
	"Толстая шкура": "Thick Hide",
	"{t} с получает на {guard}% меньше урона и отбивает ракеты обратно.":
		"For {t} s it takes {guard}% less damage and sends rockets back.",
	"Разряд": "Discharge",
	"Молния по {n} ближайшим, до {range} м: {dmg} урона, оружие отключено на {emp} с.":
		"Lightning hits the {n} nearest cars within {range} m: {dmg} damage, weapons off for {emp} s.",
	"Парение": "Glide",
	"{t} с летит над дорогой: мины и лужи не действуют, +{spd}% скорости.":
		"Flies over the road for {t} s: mines and puddles do nothing, +{spd}% speed.",
	"Паутина": "Web",
	"Паутина поперёк дороги позади: кто въедет, тормозит на {slow}% на {t} с.":
		"A web across the road behind: whoever drives into it is slowed by {slow}% for {t} s.",
	"Тень": "Shadow",
	"{t} с невидима: ракеты не наводятся, +{spd}% скорости.":
		"Invisible for {t} s: rockets cannot lock on, +{spd}% speed.",
	"Огненный след": "Fire Trail",
	"{t} с: +{spd}% скорости, позади горит дорога, {burn} урона в секунду.":
		"For {t} s: +{spd}% speed and a burning road behind, {burn} damage per second.",
	"Возрождение": "Rebirth",
	"Чинит {heal}% прочности. Если за {t} с Феникса разобьют, он сразу вернётся и взорвёт соседей.":
		"Repairs {heal}% of the car. If the Phoenix is wrecked within {t} s, it returns at once and blows up everyone nearby.",
	"Топот": "Stomp",
	"Ударная волна, {r} м: {dmg} урона, соперников подбрасывает.":
		"A shock wave, {r} m: {dmg} damage, and rivals are thrown into the air.",
	"Ледник": "Glacier",
	"Замораживает дорогу впереди на {range} м: {dmg} урона, соперников несёт юзом {life} с.":
		"Freezes {range} m of the road ahead: {dmg} damage, and rivals skid for {life} s.",
	"Щупальце": "Tentacle",
	"Хватает соперника впереди, до {range} м: {dmg} урона, его тормозит на {slow}%, вас подтягивает.":
		"Grabs a rival up to {range} m ahead: {dmg} damage, slows them by {slow}% and pulls you closer.",
	"Чернила": "Ink",
	"{n} лужи позади: машину несёт, а экран залит чернилами {ink} с.":
		"{n} puddles behind: a car skids, and its screen is full of ink for {ink} s.",
	"Вой": "Howl",
	"Все впереди до {range} м тормозят на {slow}% и {emp} с не могут стрелять.":
		"Everyone up to {range} m ahead is slowed by {slow}% and cannot shoot for {emp} s.",
	"Охота": "Hunt",
	"{t} с: +{spd}% скорости, касание бьёт на {dmg}. Каждый обгон продлевает охоту на {ext} с.":
		"For {t} s: +{spd}% speed, and a touch deals {dmg} damage. Every overtake adds {ext} s to the hunt.",
	# ---- tracks ----
	"Порт": "Port",
	"Ровный бетон, длинный причал и два крутых поворота между контейнерами.":
		"Smooth concrete, a long pier and two tight turns between the containers.",
	"Каньон": "Canyon",
	"Подъёмы, спуски и прыжок через ущелье. Песок держит хуже бетона.":
		"Climbs, drops and a jump over the gorge. Sand has less grip than concrete.",
	"Перевал": "Mountain Pass",
	"Серпантин по льду. Машину несёт, зато дрифт копит нитро почти без остановки.":
		"An icy mountain road. The car slides, but the drift fills the nitro almost nonstop.",
	"Ночной город": "Night City",
	"Квартальные повороты под 90 градусов, эстакада и мокрый неоновый проспект.":
		"Square turns around the blocks, an overpass and a wet neon avenue.",
	# ---- things on the road ----
	"Ракета": "Rocket", "Мина": "Mine", "Ремкомплект": "Repair Kit", "Щит": "Shield",
	"Нитро": "Nitro", "ЭМИ": "EMP", "Пулемёт": "Machine Gun", "Масло": "Oil",
	# ---- the race ----
	"НИТРО!": "NITRO!", "ВПЕРЁД!": "GO!", "ИДЕАЛЬНЫЙ СТАРТ": "PERFECT START",
	"КРУГ %d/%d": "LAP %d/%d", "КРУГ %d": "LAP %d", "ПОСЛЕДНИЙ КРУГ": "FINAL LAP",
	"КМ/Ч": "KM/H", "%d М": "%d M", "ПРОБЕЛ": "SPACE",
	"ВЕДИТЕ ПАЛЕЦ ВЛЕВО И ВПРАВО": "SLIDE YOUR FINGER LEFT AND RIGHT",
	"Дрифт-ускорение": "Drift boost", "Отличный дрифт!": "Great drift!",
	"Оружие отключено": "Weapons offline",
	"РАЗБИТ": "WRECKED", "РАЗБИЛ: %s": "TAKEDOWN: %s",
	"ФИНИШ": "FINISH", "ЖДЁМ ОСТАЛЬНЫХ": "WAITING FOR THE OTHERS",
	"1 место": "1st place", "2 место": "2nd place", "3 место": "3rd place",
	"4 место": "4th place", "5 место": "5th place", "6 место": "6th place",
	"1 МЕСТО": "1ST PLACE", "2 МЕСТО": "2ND PLACE", "3 МЕСТО": "3RD PLACE",
	"4 МЕСТО": "4TH PLACE", "5 МЕСТО": "5TH PLACE", "6 МЕСТО": "6TH PLACE",
	"Привет!": "Hello!", "Удачи!": "Good luck!", "Красиво!": "Nice one!",
	"Ой!": "Oops!", "Спасибо!": "Thank you!", "Догоняй!": "Catch me!",
	# ---- the result ----
	"Обгоны": "Overtakes", "Урон": "Damage", "Дрифт, м": "Drift, m",
	"Способности": "Abilities", "Аварии": "Wrecks", "Ещё раз": "Race again",
	# ---- settings ----
	"НАСТРОЙКИ": "SETTINGS", "Звуки": "Sounds", "Музыка": "Music",
	"Руль": "Steering", "Ползунок": "Slider", "Стрелки": "Arrows",
	"Графика": "Graphics", "Авто": "Auto", "Просто": "Low", "Средне": "Medium", "Красиво": "High",
	"Вибрация": "Vibration", "Есть": "On", "Нет": "Off",
	# ---- big numbers ----
	"%dМ": "%dM", "%dК": "%dK",
}

## The same letters with another meaning. They are asked for with the name of the group.
const GROUPS := {
	"class": {"Спринтер": "Sprinter", "Таран": "Bruiser", "Дрифтер": "Drifter", "Стрелок": "Gunner"},
	"number": {" ": ",", ",": "."},
}


## From now on the program speaks English.
static func on() -> void:
	var t := Translation.new()
	t.locale = "en"
	for s in WORDS:
		t.add_message(s, WORDS[s])
	for g in GROUPS:
		for s in GROUPS[g]:
			t.add_message(s, GROUPS[g][s], g)
	TranslationServer.add_translation(t)
	TranslationServer.set_locale("en")
