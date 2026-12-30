## What a race pays. The server gives it, the phone shows where it came from.
extends RefCounted

const Leagues := preload("res://scripts/data/leagues.gd")
const Ally := preload("res://scripts/data/alliance.gd")

const NUTS := [450, 360, 300, 250, 210, 180]
const OCTANE := [14, 11, 9, 8, 7, 6]
const SCRAP := [6, 5, 4, 3, 3, 2]
const FIRST_WIN := {"volts": 30, "nuts": 500}
## Extra finds: chance by place.
const FINDS := {
	"crate1": [0.35, 0.25, 0.16, 0.08, 0.08, 0.05],
	"blueprint": [0.16, 0.12, 0.09, 0.06, 0.05, 0.04],
	"key_rust": [0.12, 0.09, 0.07, 0.05, 0.04, 0.03],
	"carbon": [0.20, 0.16, 0.12, 0.08, 0.06, 0.05],
}


static func race(rng: RandomNumberGenerator, place: int, mmr: int, ally_level: int, magnet: bool) -> Dictionary:
	var i := clampi(place - 1, 0, 5)
	var k: float = Leagues.ALL[Leagues.of(mmr)]["nuts"]
	k *= 1.0 + (Ally.nuts_bonus(ally_level) if ally_level > 0 else 0.0)
	if magnet:
		k *= 1.15
	var out := {"nuts": int(round(NUTS[i] * k)), "octane": OCTANE[i], "scrap": SCRAP[i]}
	for f in FINDS:
		if rng.randf() < FINDS[f][i]:
			out[f] = 2 if f == "carbon" else 1
	return out
