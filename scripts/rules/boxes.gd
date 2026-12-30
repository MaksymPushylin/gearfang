## Which car comes out of a container. pity: {"epic", "leg", "sure"} of one kind
## of container, kept in the player's document.
extends RefCounted

const Cars := preload("res://scripts/data/cars.gd")
const Boxes := preload("res://scripts/data/containers.gd")


static func legendary_chance(box: String, since: int) -> float:
	var b: Dictionary = Boxes.ALL[box]
	var base: float = b["odds"].get("legendary", 0.0)
	if not b.has("hard"):
		return base
	if since + 1 >= int(b["hard"]):
		return 1.0
	return base + maxf(0.0, since + 1 - int(b["soft"])) * float(b["soft_step"])


static func roll(rng: RandomNumberGenerator, box: String, pity: Dictionary, featured := "") -> String:
	var b: Dictionary = Boxes.ALL[box]
	var leg := int(pity.get("leg", 0))
	var epi := int(pity.get("epic", 0))
	var x := rng.randf()
	var got := ""
	var pl := legendary_chance(box, leg)
	if x < pl:
		got = "legendary"
	elif b.has("sure") and epi + 1 >= int(b["sure"]):
		got = "epic"
	else:
		x = rng.randf()
		var sum := 0.0
		for r in b["odds"]:
			if r != "legendary":
				sum += b["odds"][r]
		x *= sum
		for r in ["epic", "rare", "common"]:
			if not b["odds"].has(r):
				continue
			got = r
			x -= b["odds"][r]
			if x < 0.0:
				break
	pity["leg"] = 0 if got == "legendary" else leg + 1
	pity["epic"] = 0 if got in ["epic", "legendary"] else epi + 1
	if got == "legendary" and featured != "":
		if bool(pity.get("sure", false)) or rng.randf() < 0.5:
			pity["sure"] = false
			return featured
		pity["sure"] = true
		var rest := Cars.of_rarity("legendary", featured)
		return rest[rng.randi() % rest.size()]
	var of := Cars.of_rarity(got)
	return of[rng.randi() % of.size()]
