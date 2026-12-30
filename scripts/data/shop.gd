## The shop. Everything costs in-game currency; there are no payments.
extends RefCounted

## Always there.
const ALWAYS := [
	{"id": "port1", "give": {"key_port": 1}, "cost": {"volts": 150}},
	{"id": "rust5", "give": {"key_rust": 5}, "cost": {"volts": 200}},
	{"id": "nuts1", "give": {"nuts": 6000}, "cost": {"volts": 60}},
	{"id": "nuts2", "give": {"nuts": 36000}, "cost": {"volts": 300}},
	{"id": "octane", "give": {"octane": 60}, "cost": {"volts": 80}},
]
## Six of these a day, each once: different for every player.
const DAILY := [
	{"id": "d_oct", "give": {"octane": 40}, "cost": {"nuts": 3200}},
	{"id": "d_scrap", "give": {"scrap": 60}, "cost": {"nuts": 2400}},
	{"id": "d_carbon", "give": {"carbon": 12}, "cost": {"nuts": 4800}},
	{"id": "d_titan", "give": {"titan": 6}, "cost": {"nuts": 7200}},
	{"id": "d_blue", "give": {"blueprint": 3}, "cost": {"nuts": 5400}},
	{"id": "d_rust", "give": {"key_rust": 2}, "cost": {"nuts": 3600}},
	{"id": "d_crate1", "give": {"crate1": 2}, "cost": {"nuts": 5000}},
	{"id": "d_crate2", "give": {"crate2": 1}, "cost": {"volts": 90}},
	{"id": "d_port", "give": {"key_port": 1}, "cost": {"volts": 100}},
	{"id": "d_donor2", "give": {"donor_rare": 1}, "cost": {"volts": 90}},
	{"id": "d_donor3", "give": {"donor_epic": 1}, "cost": {"volts": 260}},
	{"id": "d_boost", "give": {"nos": 2, "plate": 2}, "cost": {"nuts": 1500}},
	{"id": "d_boost2", "give": {"ammo": 2, "magnet": 1}, "cost": {"nuts": 1800}},
]
const NICK_COST := {"volts": 100}


static func daily(pid: String, day: int) -> Array:
	var r := RandomNumberGenerator.new()
	r.seed = hash("shop:%s:%d" % [pid, day])
	var pool := DAILY.duplicate()
	var out := []
	while out.size() < 6:
		out.append(pool.pop_at(r.randi() % pool.size()))
	return out


static func by_id(id: String, pid: String, day: int) -> Dictionary:
	for x in ALWAYS:
		if x["id"] == id:
			return x
	for x in daily(pid, day):
		if x["id"] == id:
			return x
	return {}
