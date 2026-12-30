## Rating of a race for several drivers: everybody against everybody, Elo-like.
extends RefCounted

const Leagues := preload("res://scripts/data/leagues.gd")
const K := 60.0


## table: ratings in the order of places. Returns the change for each.
static func deltas(table: Array) -> Array:
	var n := table.size()
	var out := []
	for i in n:
		var sum := 0.0
		for j in n:
			if i == j:
				continue
			var e := 1.0 / (1.0 + pow(10.0, (float(table[j]) - float(table[i])) / 400.0))
			sum += (1.0 if i < j else 0.0) - e
		var d := int(round(K * sum / maxf(1.0, n - 1))) + int(Leagues.ALL[Leagues.of(int(table[i]))]["bonus"])
		if i == 0:
			d = maxi(d, 5)
		out.append(d)
	return out
