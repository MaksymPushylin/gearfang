## Light, colours and scenery of the four tracks.
extends RefCounted

const ALL := {
	"port": {
		"sky": [Color("1e4d7a"), Color("f2a065"), Color("ffd9a0")], "sun": Vector3(-34, 118, 0), "sun_c": Color("ffc68a"), "sun_e": 1.55,
		"amb": Color("7f93b8"), "amb_e": 0.75, "fog": Color("eeb387"), "fog_from": 70.0, "fog_to": 330.0,
		"road": Color("6d6f73"), "road2": Color("5b5e64"), "line": Color("f2efe4"), "verge": Color("8d8578"), "kerb": [Color("d5342b"), Color("f1efe6")],
		"ground": Color("8b857b"), "ground2": Color("77736c"), "wall": Color("c9c4b8"), "stripe": Color("f5b80a"), "style": 0, "far": 0.0, "wet": 0.15,
		"dust": Color("c9b9a0"),
	},
	"canyon": {
		"sky": [Color("2a77b8"), Color("9fcbe0"), Color("fbe6c0")], "sun": Vector3(-52, 40, 0), "sun_c": Color("fff0d2"), "sun_e": 1.75,
		"amb": Color("a9b8d6"), "amb_e": 0.8, "fog": Color("eccfa6"), "fog_from": 90.0, "fog_to": 420.0,
		"road": Color("8a6f5c"), "road2": Color("765d4c"), "line": Color("efe3c8"), "verge": Color("c98a55"), "kerb": [Color("c8542e"), Color("f0e2c6")],
		"ground": Color("d1935a"), "ground2": Color("b9743f"), "wall": Color("b9805a"), "stripe": Color("e9dcc0"), "style": 1, "far": 7.0, "wet": 0.0,
		"dust": Color("dba26a"),
	},
	"snow": {
		"sky": [Color("3c6fae"), Color("a9cbe8"), Color("ffdccb")], "sun": Vector3(-28, -52, 0), "sun_c": Color("ffe2c8"), "sun_e": 1.12,
		"amb": Color("9fbbe6"), "amb_e": 0.72, "fog": Color("d4e2f2"), "fog_from": 60.0, "fog_to": 340.0,
		"road": Color("9db6d2"), "road2": Color("82a0c2"), "line": Color("d5342b"), "verge": Color("eef3f8"), "kerb": [Color("1f5fb8"), Color("f3f6fa")],
		"ground": Color("eef3f9"), "ground2": Color("cfdceb"), "wall": Color("e6edf5"), "stripe": Color("d5342b"), "style": 2, "far": 16.0, "wet": 0.55,
		"dust": Color("ffffff"),
	},
	"city": {
		"sky": [Color("070a18"), Color("1d1a44"), Color("5a2a66")], "sun": Vector3(-58, 150, 0), "sun_c": Color("8fa6ff"), "sun_e": 0.55,
		"amb": Color("646cb4"), "amb_e": 0.9, "fog": Color("251c4a"), "fog_from": 50.0, "fog_to": 300.0,
		"road": Color("2e3140"), "road2": Color("232634"), "line": Color("f2efe4"), "verge": Color("565a6e"), "kerb": [Color("e23b7a"), Color("e9e6f2")],
		"ground": Color("2a2d3c"), "ground2": Color("232534"), "wall": Color("6a6f88"), "stripe": Color("2fe0d0"), "style": 3, "far": 0.0, "wet": 0.8,
		"dust": Color("9aa0c0"),
	},
}

## What stands along the road: model, chance per place, nearest and farthest
## distance from the wall, size spread, paints, turn to the road.
const SCENERY := {
	"port": [
		["container", 0.34, 3.0, 26.0, [1.0, 1.0], ["d5342b", "1f5fb8", "1e9e5a", "f5b80a", "e8742c", "8f9aa8"], true],
		["pallets", 0.16, 1.4, 6.0, [0.9, 1.2], [], false],
		["bollard", 0.14, 0.9, 1.4, [1.0, 1.0], [], false],
		["forklift", 0.05, 2.0, 8.0, [1.0, 1.0], [], false],
		["warehouse", 0.05, 16.0, 40.0, [1.0, 1.15], [], true],
		["tank", 0.05, 14.0, 44.0, [1.0, 1.3], [], false],
		["crane", 0.035, 16.0, 40.0, [1.0, 1.1], [], true],
	],
	"canyon": [
		["rock_a", 0.17, 2.0, 24.0, [0.7, 2.2], [], false],
		["rock_b", 0.15, 2.0, 24.0, [0.7, 2.4], [], false],
		["rock_c", 0.12, 1.5, 18.0, [0.6, 1.8], [], false],
		["cactus_a", 0.13, 1.5, 24.0, [0.8, 1.4], [], false],
		["cactus_b", 0.10, 1.5, 24.0, [0.8, 1.4], [], false],
		["bush", 0.22, 1.0, 16.0, [0.7, 1.5], [], false],
		["mesa", 0.05, 34.0, 90.0, [0.9, 1.8], [], false],
		["skull", 0.02, 2.0, 8.0, [1.0, 1.2], [], false],
		["pump", 0.02, 10.0, 26.0, [1.0, 1.0], [], true],
		["tower", 0.02, 10.0, 30.0, [1.0, 1.0], [], true],
		["trailer", 0.02, 6.0, 16.0, [1.0, 1.0], [], true],
	],
	"snow": [
		["pine_a", 0.40, 2.5, 40.0, [0.8, 1.6], [], false],
		["pine_b", 0.36, 2.5, 40.0, [0.8, 1.6], [], false],
		["rock_a", 0.08, 2.0, 22.0, [0.7, 1.8], [], false],
		["rock_b", 0.08, 2.0, 22.0, [0.7, 1.8], [], false],
		["mound", 0.12, 1.4, 10.0, [0.7, 1.6], [], false],
		["cabin", 0.025, 9.0, 24.0, [1.0, 1.1], [], true],
		["pylon", 0.03, 10.0, 30.0, [1.0, 1.0], [], true],
		["peak", 0.03, 60.0, 120.0, [1.0, 1.8], [], false],
	],
	"city": [
		["tower_a", 0.16, 12.0, 60.0, [0.9, 1.5], [], true],
		["tower_b", 0.15, 12.0, 60.0, [0.9, 1.5], [], true],
		["tower_c", 0.13, 14.0, 70.0, [0.9, 1.6], [], true],
		["block", 0.22, 7.0, 24.0, [0.9, 1.15], [], true],
		["shop", 0.18, 5.5, 9.0, [1.0, 1.0], [], true],
		["tree", 0.12, 1.4, 3.0, [0.8, 1.2], [], false],
		["car_parked", 0.12, 2.0, 3.4, [1.0, 1.0], ["c8332b", "2459b5", "e8e6df", "20242c", "f2b705"], true],
		["sign_v", 0.10, 4.0, 6.0, [0.9, 1.2], [], true],
		["kiosk", 0.05, 2.6, 4.0, [1.0, 1.0], [], true],
		["hydrant", 0.10, 0.9, 1.6, [1.0, 1.0], [], false],
	],
}
