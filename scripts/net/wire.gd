## Binary messages of a race. Text frames carry JSON; binary ones start with a
## byte: 1 = input from the phone, 2 = snapshot from the server.
extends RefCounted

const Sim := preload("res://scripts/sim/race_sim.gd")
const PROTOCOL := 1
const INPUT := 1
const SNAP := 2

## Fields of every event: u byte, i signed byte, h 16 bits, e half, f float, l list of bytes.
const FMT := {
	Sim.E.GO: "", Sim.E.SHOT: "huuifee", Sim.E.SHOT_END: "hi", Sim.E.HAZ: "huufeeee", Sim.E.HAZ_END: "hi",
	Sim.E.PICK: "uuu", Sim.E.PICKUP: "uu", Sim.E.USE: "uu", Sim.E.ABIL: "uu", Sim.E.HURT: "uiuh", Sim.E.STUN: "ue",
	Sim.E.WRECK: "uiu", Sim.E.RESPAWN: "u", Sim.E.REVIVE: "u", Sim.E.HEAL: "uh", Sim.E.SHIELD_HIT: "u",
	Sim.E.SHIELD_OFF: "u", Sim.E.REFLECT: "uh", Sim.E.CHAIN: "ul", Sim.E.LAP: "uu", Sim.E.FINISH: "uuf",
	Sim.E.BUMP: "uuu", Sim.E.WALL: "uu", Sim.E.PAD: "u", Sim.E.JUMP: "u", Sim.E.LAND: "u", Sim.E.NITRO: "u",
	Sim.E.MINI: "uu", Sim.E.PERFECT: "u", Sim.E.EMPED: "ue", Sim.E.TRIGGER: "huu", Sim.E.GUNHIT: "uu", Sim.E.PLACE: "uu",
}


static func input(seq: int, steer: int, btn: int) -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.put_u8(INPUT)
	b.put_u16(seq & 0xffff)
	b.put_8(clampi(steer, -127, 127))
	b.put_u8(btn & 255)
	return b.data_array


static func events(list: Array) -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.put_u16(list.size())
	for e in list:
		var f: String = FMT[e[0]]
		b.put_u8(e[0])
		for i in f.length():
			var v = e[i + 1]
			match f[i]:
				"u": b.put_u8(clampi(int(v), 0, 255))
				"i": b.put_8(clampi(int(v), -128, 127))
				"h": b.put_u16(int(v) & 0xffff)
				"e": b.put_half(float(v))
				"f": b.put_float(float(v))
				"l":
					b.put_u8(v.size())
					for x in v:
						b.put_u8(int(x))
	return b.data_array


static func read_events(b: StreamPeerBuffer) -> Array:
	var out := []
	for q in b.get_u16():
		var k := b.get_u8()
		var e := [k]
		if not FMT.has(k):
			return out
		var f: String = FMT[k]
		for i in f.length():
			match f[i]:
				"u": e.append(b.get_u8())
				"i": e.append(b.get_8())
				"h": e.append(b.get_u16())
				"e": e.append(b.get_half())
				"f": e.append(b.get_float())
				"l":
					var l := []
					for x in b.get_u8():
						l.append(b.get_u8())
					e.append(l)
		out.append(e)
	return out


## Numbers that JSON turned into floats become whole again.
static func ints(v):
	if v is float:
		return int(v) if v == floorf(v) and absf(v) < 1e15 else v
	if v is Dictionary:
		for k in v:
			v[k] = ints(v[k])
	elif v is Array:
		for i in v.size():
			v[i] = ints(v[i])
	return v
