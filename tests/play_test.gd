## The race part of the walk through the client (tests/ui_test.gd): a room with
## bots, a ranked race, leaving it, training.
extends "res://tests/ui_test.gd"


func plan() -> Array:
	port = "8097"
	return [_races]
